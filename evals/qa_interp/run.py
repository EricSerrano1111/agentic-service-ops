# ruff: noqa: E501
"""Run ADR-130's interpretation pairs through QA's interpretation call. Live: calls Gemini.

    .venv\\Scripts\\python evals/qa_interp/run.py --phase smoke --prompt qa_interp_v4 --session D14a --ids ID,ID,ID
    .venv\\Scripts\\python evals/qa_interp/run.py --phase dev --prompt qa_interp_v4 --session D14a
    .venv\\Scripts\\python evals/qa_interp/run.py --phase confirm --prompt qa_interp_v4 --session D14b

Uses `agent_qa.interpretation.Interpreter`, the prompt file and `agent_qa.verify`'s readings, on
the QA role's model, so it measures what ships (ADR-130, decision 6). One call per (run, pair);
the judgement is taken as the model gave it, never retried for being wrong. `smoke` and `dev`
judge `pairs_dev_v2.jsonl` only (k = 1). `confirm` judges `pairs_confirm_v2.jsonl` and
`pairs_v1.jsonl`'s forecast lines, k = 3, and refuses to start unless every file in
`evals/results/adr130/gate/freeze.json` still has its recorded hash.

- **Free key only** (ADR-048): the paid key is removed from the environment after `.env` is
  loaded, and its absence is asserted before the client is built.
- **Pacing:** at least 8.5 s between calls, across invocations.
- **Ledger:** one line per call in `--ledger`; requests are counted with retries. A session stops
  at its cap (450; 560 for `confirm`), and no pair is started once 380 requests have been made on
  one Pacific day.
- **Lost calls** (ADR-130, amendment A1): a provider error that persists after the client's own
  one retry is not scored. The pair gets one more attempt in a later invocation at least 10
  minutes on; a second loss stops the session with the pair unresolved.
- **Stops** also on an invalid output in `smoke`, a rejected request, an auth failure, the open circuit breaker, a daily-quota
  429 and three lost calls in a row. A stopped run resumes from its result file.

The result file (`evals/results/adr130/<phase>/`) holds ids, verdicts and field names only: no
question, no `meaning` and no `note`, which can echo the question. Not a test; never in CI.
"""

from __future__ import annotations

import argparse
import asyncio
import datetime as dt
import hashlib
import importlib.util
import json
import logging
import os
import sys
import time
from pathlib import Path
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
RESULTS = ROOT / "evals" / "results" / "adr130"
FREEZE = RESULTS / "gate" / "freeze.json"
DEV_PAIRS = "evals/qa_interp/pairs_dev_v2.jsonl"
CONFIRM_PAIRS = "evals/qa_interp/pairs_confirm_v2.jsonl"
FORECAST_PAIRS = "evals/qa_interp/pairs_v1.jsonl"  # its forecast lines only
PAID_KEY_VAR = "GOOGLE_AI_API_KEY_PAID"
AS_OF = dt.date(2026, 8, 30)
GAP_S = 8.5
LOST_WAIT_S = 600
DAY_STOP = 380
SESSION_CAP = {"smoke": 450, "dev": 450, "confirm": 560}
RUNS = {"smoke": 1, "dev": 1, "confirm": 3}
PROMPTS = ("qa_interp_v4", "qa_interp_v4c", "qa_interp_v5")


def sha256(path: Path) -> str:
    """As the freeze tests hash: CRLF read as LF."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load_gate():
    spec = importlib.util.spec_from_file_location("adr130_gate", HERE / "gate.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def pairs_files(phase: str) -> list[str]:
    return [CONFIRM_PAIRS, FORECAST_PAIRS] if phase == "confirm" else [DEV_PAIRS]


def reading_for(pair: dict, variant: str) -> str:
    """The model's input for a pair: the service's own reading of its request (never the label)."""
    from agent_qa.verify import reading_for_request
    from schemas import ForecastRequest, ReportingRequest, SentimentRequest

    model = {
        "reporting": ReportingRequest,
        "sentiment": SentimentRequest,
        "forecast": ForecastRequest,
    }[pair["domain"]]
    return reading_for_request(variant, pair["domain"], model(**pair["request"]), as_of=AS_OF)


def readings_digest(variant: str, pairs: list[dict]) -> str:
    """SHA-256 of every pair's id and rendered reading: it moves with anything that changes
    what the model is shown, whichever module that lives in. No model call."""
    text = "".join(f"{p['id']}\n{reading_for(p, variant)}\n" for p in pairs)
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def check_freeze(prompt: str, variant: str, model: str, thinking: str) -> None:
    if not FREEZE.exists():
        raise SystemExit("stop: no freeze.json; a confirmation run needs the pre-registration")
    frozen = json.loads(FREEZE.read_text("utf-8"))
    bad = [name for name, digest in frozen["files"].items() if sha256(ROOT / name) != digest]
    if bad:
        raise SystemExit(f"stop: these files differ from the freeze: {', '.join(bad)}")
    if (model, thinking) != (frozen["model"], frozen["thinking_level"]):
        raise SystemExit(
            f"stop: model or thinking level differs from the freeze: {model}, {thinking}"
        )
    confirm = load_gate().read_pairs(pairs_files("confirm"))
    if frozen.get("readings_sha256", {}).get(prompt) != readings_digest(variant, confirm):
        raise SystemExit(f"stop: the readings for {prompt} differ from the freeze")


# --------------------------------------------------------------------------- ledger


def today() -> str:
    """The quota's day: Pacific time (the free tier resets at its midnight)."""
    return dt.datetime.now(ZoneInfo("America/Los_Angeles")).date().isoformat()


def ledger_lines(path: Path) -> list[dict]:
    if not path.exists():
        return []
    return [json.loads(x) for x in path.read_text("utf-8").splitlines() if x]


def used(lines: list[dict], **match: str) -> int:
    return sum(x["requests"] for x in lines if all(x.get(k) == v for k, v in match.items()))


def append(path: Path, line: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8", newline="\n") as f:
        f.write(json.dumps(line) + "\n")


# --------------------------------------------------------------------------- lost calls (A1)


def losses(cell: dict | None, session: str) -> list[float]:
    return [x["t"] for x in (cell or {}).get("lost", []) if x["session"] == session]


def plan(runs: list[list[dict]], pairs: list[dict], session: str, now: float):
    """(calls to make, lost cells whose retry is not yet due, unresolved cells)."""
    todo, waiting, unresolved = [], [], []
    for number, run in enumerate(runs, 1):
        cells = {c["id"]: c for c in run}
        for pair in pairs:
            cell = cells.get(pair["id"])
            if cell is not None and cell["outcome"] != "lost":
                continue
            times = losses(cell, session)
            if len(times) >= 2:
                unresolved.append((number, pair["id"]))
            elif times and now - times[-1] < LOST_WAIT_S:
                waiting.append((number, pair["id"]))
            else:
                todo.append((number, pair))
    return todo, waiting, unresolved


# --------------------------------------------------------------------------- the run


def write(path: Path, result: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(result, indent=1) + "\n", encoding="utf-8", newline="\n")


async def run(args: argparse.Namespace) -> int:
    from dotenv import load_dotenv

    load_dotenv(ROOT / ".env", override=False)
    os.environ.pop(PAID_KEY_VAR, None)  # ADR-048: never in this process
    assert PAID_KEY_VAR not in os.environ
    os.environ["LLM_MODE"] = "free"

    ledger = Path(args.ledger)
    lines = ledger_lines(ledger)
    cap = SESSION_CAP[args.phase]
    remaining = cap - used(lines, session=args.session)
    if remaining <= 0:
        raise SystemExit(f"stop: the session's cap of {cap} requests is used")
    os.environ["LLM_MAX_REQUESTS"] = str(remaining)

    from agent_qa.interpretation import Interpreter, load_interp_prompt
    from common import JsonFormatter
    from llm import LLMClient, LLMDailyQuotaExhausted, LLMError, LLMOutputInvalid
    from llm import client as client_mod

    client_mod.MAX_TRANSIENT_RETRIES = 1  # the client's own retry, once (amendment A1)
    log_path = ledger.parent / f"client_{args.session}.log"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    handler = logging.FileHandler(log_path, encoding="utf-8")
    handler.setFormatter(JsonFormatter("llm"))
    llm_log = logging.getLogger("llm")
    llm_log.addHandler(handler)
    llm_log.setLevel(logging.INFO)
    llm_log.propagate = False

    client = LLMClient.from_env("qa")
    if client.settings.mode != "free":
        raise SystemExit("free key only")
    model = client.settings.default_model
    thinking = client.thinking_level_for(model)
    interpreter = Interpreter(client, load_interp_prompt(args.prompt))
    if interpreter.variant == "dates":
        raise SystemExit("this harness runs ADR-130's prompts; v2's figures are recorded")
    if args.phase == "confirm":
        check_freeze(args.prompt, interpreter.variant, model, thinking)

    gate = load_gate()
    files = pairs_files(args.phase)
    pairs = gate.read_pairs(files)
    if args.phase == "smoke":
        wanted = args.ids.split(",") if args.ids else []
        pairs = [p for p in pairs if p["id"] in wanted]
        if not wanted or len(wanted) > 3 or len(pairs) != len(wanted):
            raise SystemExit("smoke takes --ids: one to three pair ids of the development file")
    k = RUNS[args.phase]
    name = f"smoke_{args.prompt}" if args.phase == "smoke" else f"{args.prompt}_k{k}"
    path = RESULTS / ("confirm" if args.phase == "confirm" else "dev") / f"{name}.json"
    meta = {
        "adr": "ADR-130",
        "phase": args.phase,
        "evidence": "observed",
        "not_blind": "no set is blind; see ADR-130's gate",
        "prompt": interpreter.prompt.version,
        "prompt_sha": interpreter.prompt.sha,
        "reading_variant": interpreter.variant,
        "model": model,
        "thinking_level": thinking,
        "key": "free",
        "as_of": AS_OF.isoformat(),
        "k": k,
        "pairs_files": files,
        "pairs_sha256": {f: sha256(ROOT / f) for f in files},
    }
    if path.exists():
        result = json.loads(path.read_text("utf-8"))
        changed = [
            x
            for x in ("prompt_sha", "pairs_sha256", "model", "thinking_level")
            if result[x] != meta[x]
        ]
        if changed and args.phase != "smoke":
            raise SystemExit(f"stop: {path.name} was made with another {', '.join(changed)}")
        if args.phase == "smoke":
            result = {**meta, "runs": [[]]}
    else:
        result = {**meta, "runs": [[] for _ in range(k)]}
    runs = result["runs"]

    todo, waiting, unresolved = plan(runs, pairs, args.session, time.time())
    if unresolved:
        raise SystemExit(f"stop: unresolved after two lost calls in this session: {unresolved}")
    print(
        f"{args.phase}: {len(pairs)} pairs x k={k}, {len(todo)} calls to make, "
        f"{len(waiting)} lost awaiting their retry; model {model} (free key), thinking {thinking}, "
        f"prompt {interpreter.prompt.version} ({interpreter.prompt.sha}); session {args.session}: "
        f"{used(lines, session=args.session)} of {cap} requests used, {used(lines, date=today())} today"
    )

    stopped, consecutive_lost = None, 0
    last = lines[-1]["t"] if lines else 0.0
    for number, pair in todo:
        lines = ledger_lines(ledger)
        if used(lines, date=today()) >= DAY_STOP:
            stopped = f"day stop: {DAY_STOP} requests made today"
            break
        if used(lines, session=args.session) >= cap:
            stopped = f"session cap of {cap} requests reached"
            break
        wait = last + GAP_S - time.time()
        if wait > 0:
            await asyncio.sleep(wait)
        last = time.time()
        previous = next((c for c in runs[number - 1] if c["id"] == pair["id"]), None)
        cell = {
            "id": pair["id"],
            "domain": pair["domain"],
            "role": pair.get("role", "forecast"),
            "label": pair["label"],
            "outcome": "judged",
            "faithful": None,
            "differs_in": None,
            "error_class": None,
            "lost": (previous or {}).get("lost", []),
        }
        before = client.totals.requests
        record = True
        try:
            judgement = await interpreter.judge(
                pair["domain"],
                pair["question"],
                reading_for(pair, interpreter.variant),
                trace_id=f"adr130-{pair['id']}-k{number}",
            )
            cell["faithful"] = judgement.faithful
            cell["differs_in"] = list(judgement.differs_in)
        except LLMOutputInvalid:
            cell["outcome"], cell["error_class"] = "invalid_output", "LLMOutputInvalid"
            if args.phase == "smoke":  # the schema smoke: no pass is started on it
                stopped = "the smoke output did not validate"
        except LLMError as exc:
            cell["error_class"] = type(exc).__name__
            if client_mod.counts_against_gemini(exc):
                cell["outcome"] = "lost"
                cell["lost"] = [*cell["lost"], {"session": args.session, "t": time.time()}]
                if isinstance(exc, LLMDailyQuotaExhausted):
                    stopped = "daily quota exhausted"
            else:  # a rejected request, auth, cap or open breaker: not a result, not a loss
                record, stopped = False, f"{type(exc).__name__}: not retried, report it"
        requests = client.totals.requests - before
        if requests or record:
            append(
                ledger,
                {
                    "ts": dt.datetime.now(dt.UTC).isoformat(timespec="seconds"),
                    "t": time.time(),
                    "date": today(),
                    "session": args.session,
                    "phase": args.phase,
                    "prompt": args.prompt,
                    "run": number,
                    "id": pair["id"],
                    "outcome": cell["outcome"] if record else cell["error_class"],
                    "requests": requests,
                },
            )
        if record:
            cells = [c for c in runs[number - 1] if c["id"] != pair["id"]] + [cell]
            order = {p["id"]: i for i, p in enumerate(pairs)}
            runs[number - 1] = sorted(cells, key=lambda c: order[c["id"]])
            write(path, result)
            print(
                f"  k{number} {pair['id']} [{cell['role']}] {cell['outcome']} "
                f"faithful={cell['faithful']} differs_in={cell['differs_in']}"
            )
            consecutive_lost = consecutive_lost + 1 if cell["outcome"] == "lost" else 0
            if cell["outcome"] == "lost" and len(losses(cell, args.session)) >= 2:
                stopped = f"unresolved: {pair['id']} was lost twice in this session"
            elif consecutive_lost >= 3:
                stopped = stopped or "3 lost calls in a row"
        if stopped:
            break

    print(f"requests this invocation {client.totals.requests}, calls {client.totals.calls}")
    print(f"session {args.session}: {used(ledger_lines(ledger), session=args.session)} requests")
    if stopped:
        print(f"stopped: {stopped}")
    if not path.exists():
        return 2
    print(f"wrote {path.relative_to(ROOT).as_posix() if path.is_relative_to(ROOT) else path}")
    lost = sum(c["outcome"] == "lost" for r in runs for c in r)
    missing = sum(len(pairs) - len(r) for r in runs)
    if lost or missing:
        print(f"incomplete: {missing} pairs not judged, {lost} lost")
        return 2
    if args.phase != "smoke":
        print(gate.table_130(gate.evaluate_130(result, pairs)))
        if args.phase == "dev":
            print("development pass: not a gate")
    return 0


def main(argv: list[str] | None = None) -> int:
    sys.stdout.reconfigure(encoding="utf-8", errors="backslashreplace")
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--phase", required=True, choices=sorted(RUNS))
    ap.add_argument("--prompt", required=True, choices=PROMPTS)
    ap.add_argument(
        "--session", required=True, help="e.g. D14a; caps and lost calls are per session"
    )
    ap.add_argument("--ids", default=None, help="smoke only: comma-separated pair ids")
    ap.add_argument("--ledger", default=str(ROOT / ".local" / "d14" / "ledger.jsonl"))
    return asyncio.run(run(ap.parse_args(argv)))


if __name__ == "__main__":
    sys.exit(main())
