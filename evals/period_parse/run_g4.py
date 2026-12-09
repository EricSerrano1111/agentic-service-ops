# ruff: noqa: E501
"""Run gate G4 (`parse_filters_v1`) through each item's own agent parser. Live: calls Gemini.

    .venv\\Scripts\\python evals/period_parse/run_g4.py --pass 1 --out <path> --ledger <path> --client-log <path>

Written in session D11b because `run.py` (hashed in the pre-registration) reads the G3 sets'
`expected` and cannot run G4 items, which carry an `intent`. It reuses `run.py`'s constants and
ledger counter and applies the same rules; it does not change how anything is scored: it calls
`score.score_g4` (R3, hashed) and nothing else.

- Parse-only (no tools, no QA), through the agent's `Parser` and its prompt: reporting items to
  `parse_v5`, sentiment items to `parse_v2`, chosen by the item's own `intent.area`.
- The paid key is never passed to this process (ADR-048). Free key only.
- A ledger line per item (timestamp, agent, item, pass, outcome, retry flag, requests). The client
  retries a provider error once (429, 5xx, transport); the runner never retries.
- At least 4 seconds between calls.
- Stops on the cap, `daily_quota_exhausted`, a 429 that persists after its retry, a request the
  provider rejects, or 3 consecutive provider errors. A provider error that is still an error after
  the client's one retry stops the run with the item written down; it is not scored as a miss.
- G4 scores the period only: the resolved `start` and `end`, and `range_assumed == (not
  period_stated)`. Every other labelled field is written beside the model's value as information.
Not a test; never in CI.
"""

from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import json
import logging
import os
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score  # noqa: E402
from run import GAP_S, PAID_KEY_VAR, used_requests  # noqa: E402

PROMPTS = {"reporting": "parse_v5", "sentiment": "parse_v2"}
SET = ROOT / "evals" / "generated" / "sets" / "parse_filters_v1.jsonl"


def load_items(path: Path) -> list[dict]:
    rows = [json.loads(x) for x in path.read_text("utf-8").splitlines() if x]
    return [
        {
            "id": r["item"]["id"],
            "question": r["item"]["question"],
            "intent": r["item"]["intent"],
            "domain": r["item"]["intent"]["area"],
        }
        for r in rows
    ]


async def run(args: argparse.Namespace) -> int:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env", override=False)
    os.environ.pop(PAID_KEY_VAR, None)  # ADR-048: never in this process
    assert PAID_KEY_VAR not in os.environ
    os.environ["LLM_MODE"] = "free"
    ledger = Path(args.ledger)
    ledger.parent.mkdir(parents=True, exist_ok=True)
    remaining = args.cap - used_requests(ledger)
    if remaining <= 0:
        raise SystemExit(f"stop: the cap of {args.cap} requests is already used ({ledger})")
    os.environ["LLM_MAX_REQUESTS"] = str(remaining)

    from common import JsonFormatter
    from llm import LLMClient, LLMDailyQuotaExhausted, LLMError, LLMOutputInvalid, LLMRateLimited
    from llm import client as client_mod
    from llm.errors import LLMRequestCapReached, LLMRequestError
    from llm.prompts import load_prompt

    client_mod.MAX_TRANSIENT_RETRIES = 1  # one retry for a provider error, never more
    handler = logging.FileHandler(args.client_log, encoding="utf-8")
    handler.setFormatter(JsonFormatter("llm"))
    llm_log = logging.getLogger("llm")
    llm_log.addHandler(handler)
    llm_log.setLevel(logging.INFO)
    llm_log.propagate = False

    client = LLMClient.from_env("specialist")
    if client.settings.mode != "free":
        raise SystemExit("free key only")
    model = client.settings.default_model

    import agent_reporting.parsing as reporting_mod
    import agent_sentiment.parsing as sentiment_mod

    parsers = {}
    for domain, mod, package in (
        ("reporting", reporting_mod, "agent_reporting"),
        ("sentiment", sentiment_mod, "agent_sentiment"),
    ):
        prompt = load_prompt(package, PROMPTS[domain], mod.__file__)
        parsers[domain] = (mod.Parser(client, score.AS_OF, prompt), prompt)
    items = load_items(SET)
    if args.only:
        items = [i for i in items if i["id"] in args.only]
    print(
        f"G4: {len(items)} items from {SET.name}, model {model} (free key), prompts "
        + ", ".join(f"{d} {p.version} ({p.sha})" for d, (_, p) in parsers.items())
        + f", as-of {score.AS_OF}, pass {args.pass_}, {used_requests(ledger)} of {args.cap} requests used"
    )
    rows, stopped, last, consecutive = [], None, 0.0, 0
    for item in items:
        wait = last + GAP_S - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        last = time.monotonic()
        before = client.totals.requests
        got, error, outcome, raw_text = None, None, "ok", None
        parser, _ = parsers[item["domain"]]
        try:
            resolved = await parser.parse(item["question"], trace_id=f"d11b-{item['id']}")
            got = resolved.request.model_dump(mode="json")
        except LLMDailyQuotaExhausted:
            outcome, stopped = "daily_quota_exhausted", "daily_quota_exhausted"
        except LLMRateLimited:
            outcome, stopped = "rate_limited_after_retry", "a 429 persisted after its retry"
        except LLMRequestCapReached:
            outcome, stopped = "cap_reached", "request cap reached"
        except LLMRequestError as exc:
            outcome, error = "request_rejected", f"{type(exc).__name__}"
            stopped = "the provider rejected the request (not retried)"
        except LLMOutputInvalid as exc:
            outcome, error = "output_invalid", "LLMOutputInvalid"
            raw_text = str(getattr(exc, "raw_text", "") or "")[:600]  # the model's own output
        except LLMError as exc:
            outcome, error = "provider_error", type(exc).__name__
            stopped = "a provider error persisted after the client's one retry"
        consecutive = consecutive + 1 if outcome == "provider_error" else 0
        requests = client.totals.requests - before
        with ledger.open("a", encoding="utf-8", newline="\n") as f:
            f.write(
                json.dumps(
                    {
                        "ts": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
                        "gate": "G4",
                        "agent": item["domain"],
                        "item": item["id"],
                        "pass": args.pass_,
                        "outcome": outcome,
                        "retry": requests > 1,
                        "requests": requests,
                    }
                )
                + "\n"
            )
        if stopped:
            print(f"  {item['id']}: {outcome}")
            print(f"stopped: {stopped}")
            break
        intent = item["intent"]
        row = {
            "id": item["id"],
            "domain": item["domain"],
            "question": item["question"],
            "outcome": outcome,
            "error": error,
            "raw_text": raw_text,
            "got_period": None if got is None else got.get("period"),
            "label": {
                k: intent[k] for k in ("period_text", "period_start", "period_end", "period_stated")
            },
        }
        # wrong on an output the model could not give; scored as the plan's R3 says for a failed parse
        row["score"] = score.score_g4(
            item["id"], intent, None if got is None else got.get("period")
        )
        # information only (not gated): the other labelled fields beside the model's
        row["information"] = {
            "label": {k: v for k, v in intent.items() if not k.startswith("period")},
            "got": None
            if got is None
            else {k: v for k, v in got.items() if k not in ("period", "start", "end")},
        }
        rows.append(row)
        s = row["score"]
        print(f"  {'ok  ' if s['ok'] else 'MISS'} {item['id']} [{item['domain']}] {outcome}")

    summary = {
        "n": len(rows),
        "ok": sum(r["score"]["ok"] for r in rows),
        "errors": sum(r["outcome"] != "ok" for r in rows),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(
            {
                "evidence": "observed",
                "gate": "G4",
                "set": SET.name,
                "model": model,
                "key": "free",
                "prompts": {
                    d: {"version": p.version, "sha": p.sha} for d, (_, p) in parsers.items()
                },
                "as_of": score.AS_OF.isoformat(),
                "pass": args.pass_,
                "stopped": stopped,
                "requests": client.totals.requests,
                "calls": client.totals.calls,
                "summary": summary,
                "rows": rows,
            },
            indent=2,
            ensure_ascii=False,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps(summary))
    print(f"requests this run {client.totals.requests}, calls {client.totals.calls}")
    print(f"wrote {out}")
    return 1 if stopped else 0


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--pass", dest="pass_", default="1")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--cap", type=int, default=450)
    ap.add_argument("--ledger", required=True)
    ap.add_argument("--client-log", required=True)
    ap.add_argument("--out", required=True)
    return asyncio.run(run(ap.parse_args(argv)))


if __name__ == "__main__":
    sys.exit(main())
