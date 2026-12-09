# ruff: noqa: E501
"""Run a period-expression parse set through an agent's own parser. Live: calls Gemini.

    .venv\\Scripts\\python evals/period_parse/run.py --domain reporting --file evals/datasets/period_dev_v1.jsonl --pass 1

Parse-only (no tools, no QA), through the agent's `Parser` and its prompt, on the specialist model
and the FREE key. Scores with `score.py` (R3). Rules this runner enforces (ADR-128 build, D11a):

- The paid key is never passed to this process: it is removed from the environment after `.env` is
  loaded and its absence is asserted before the client is built (ADR-048).
- A ledger line per model call in `--ledger` (timestamp, agent, item id, pass, outcome, retry flag,
  requests). The total request cap (`--cap`, default 120) counts every request the client makes,
  retries included, across every invocation that shares the ledger.
- At least 4 seconds between calls. No runner retry: the client's own bounded retry (one, set
  here) is the only one, and only for a provider error (429, 5xx, transport).
- Stops on: the cap, `daily_quota_exhausted`, a 429 that persists after its retry, or a request the
  provider rejects (for example the response schema): that is a result to report, not to retry.
- Writes the client's own log lines to `--client-log`, so the ledger can be cross-checked.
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

PAID_KEY_VAR = "GOOGLE_AI_API_KEY_PAID"
GAP_S = 4.5


def load_items(path: Path, domain: str, only: list[str] | None) -> list[dict]:
    rows = [json.loads(x) for x in path.read_text("utf-8").splitlines() if x]
    rows = [r for r in rows if r.get("domain", domain) == domain]
    if only:
        rows = [r for r in rows if r["id"] in only]
    # the harness's G3 sets carry the question and `expected`; the dev set adds `domain`
    return rows


def used_requests(ledger: Path) -> int:
    if not ledger.exists():
        return 0
    return sum(
        json.loads(x).get("requests", 0) for x in ledger.read_text("utf-8").splitlines() if x
    )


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
    if args.domain == "reporting":
        import agent_reporting.parsing as parsing_mod
        from agent_reporting.parsing import Parser
    else:
        import agent_sentiment.parsing as parsing_mod
        from agent_sentiment.parsing import Parser
    from llm.prompts import load_prompt

    package = "agent_reporting" if args.domain == "reporting" else "agent_sentiment"
    prompt = load_prompt(package, args.prompt, parsing_mod.__file__)
    parser = Parser(client, score.AS_OF, prompt)
    items = load_items(Path(args.file), args.domain, args.only)
    if args.smoke:
        items = items[:1]
    print(
        f"{args.domain}: {len(items)} items from {args.file}, model {model} (free key), prompt "
        f"{prompt.version} ({prompt.sha}), as-of {score.AS_OF}, pass {args.pass_}, "
        f"{used_requests(ledger)} of {args.cap} requests already used"
    )
    rows, stopped, last, consecutive_provider_errors = [], None, 0.0, 0
    for item in items:
        wait = last + GAP_S - time.monotonic()
        if wait > 0:
            await asyncio.sleep(wait)
        last = time.monotonic()
        before = client.totals.requests
        got, error, outcome, raw_text = None, None, "ok", None
        try:
            resolved = await parser.parse(item["question"], trace_id=f"d11-{item['id']}")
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
        consecutive_provider_errors = (
            consecutive_provider_errors + 1 if outcome == "provider_error" else 0
        )
        if consecutive_provider_errors >= 3:
            stopped = "3 consecutive provider errors"
        requests = client.totals.requests - before
        with ledger.open("a", encoding="utf-8", newline="\n") as f:
            f.write(
                json.dumps(
                    {
                        "ts": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
                        "agent": args.domain,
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
        expected = item["expected"]
        row = {
            "id": item["id"],
            "category": item.get("category"),
            "question": item["question"],
            "outcome": outcome,
            "error": error,
            "raw_text": raw_text,
            "got": got,
        }
        if expected.get("period") is not None:
            row["score"] = score.score_g3(args.domain, expected, got)
            want_trend = bool(expected.get("want_trend", False))
            row["expected_resolves_to"] = score.outcome(
                expected["period"], domain=args.domain, want_trend=want_trend
            )
            row["got_resolves_to"] = (
                None
                if got is None
                else score.outcome(got.get("period"), domain=args.domain, want_trend=want_trend)
            )
        rows.append(row)
        s = row.get("score")
        mark = "ok  " if s and s["exact"] else "MISS"
        extra = ""
        if s and not s["exact"]:
            extra = (
                f"period={'ok' if s['period'] else 'WRONG'} fields_wrong="
                f"{[f for f, ok in s['fields'].items() if not ok]}"
            )
        print(f"  {mark} {item['id']} [{item.get('category')}] {outcome} {extra}")

    scored = [r["score"] for r in rows if "score" in r]
    summary = {
        "n": len(rows),
        "exact": sum(s["exact"] for s in scored),
        "period_correct": sum(s["period"] for s in scored),
        "fields_correct": {
            f: sum(s["fields"][f] for s in scored) for f in score.FIELDS[args.domain]
        },
        "errors": sum(r["outcome"] != "ok" for r in rows),
    }
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(
            {
                "evidence": "observed",
                "domain": args.domain,
                "set": Path(args.file).name,
                "model": model,
                "key": "free",
                "prompt": prompt.version,
                "prompt_sha": prompt.sha,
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
    ap.add_argument("--domain", choices=["reporting", "sentiment"], required=True)
    ap.add_argument("--file", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--pass", dest="pass_", default="1")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--smoke", action="store_true", help="the first item only")
    ap.add_argument("--cap", type=int, default=120)
    ap.add_argument("--ledger", default=str(ROOT / ".local" / "d11" / "ledger.jsonl"))
    ap.add_argument("--client-log", default=str(ROOT / ".local" / "d11" / "client.log"))
    ap.add_argument("--out", required=True)
    return asyncio.run(run(ap.parse_args(argv)))


if __name__ == "__main__":
    sys.exit(main())
