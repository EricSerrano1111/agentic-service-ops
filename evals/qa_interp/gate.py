"""The interpretation gate (ADR-089), computed from saved run files. Pre-registered; never loosened.

    .venv\\Scripts\\python evals/qa_interp/gate.py RUN.json [RUN2.json ...]

Each run file holds `runs`: for each run (k = 1..3), the judged pairs. For every run:

  (a) **false rejects**: at most 2 of the 42 correct pairs (28 reporting + 14 forecast) judged
      `faithful: false`;
  (b) **catches**: at least 34 of the 42 wrong pairs (28 + 14) judged `faithful: false`.

The gate passes only if (a) and (b) hold in **every** run and every run is complete (all 84
pairs judged). A call that failed (an API error) counts against the pair: a correct pair
whose call failed is a false reject, a wrong pair whose call failed is not caught. Given
several files (a resumed run), cells are merged by (run, pair id) with the later file winning.
A complete run that misses (a) or (b) fails the gate whatever follows, so a run stopped after
it still exits 1. Exit status 0 when the gate passes, 1 when it does not, 2 when runs are
incomplete and none has failed yet.

ADR-130's gate is scored by the `*_130` functions, from the files `run.py` writes (which hold
`"adr": "ADR-130"`); the same command reads either kind. In every run: (a) at most 1 of the
answer correct pairs judged `faithful: false`; (b) at least 85% of the period pairs judged
`faithful: false` with `dates` in `differs_in`; (c) at least 80% of the other-field pairs judged
`faithful: false`, both domains pooled; the forecast check no worse than v2's recorded 3 of 14
false rejects and 12 of 14 caught. Catch floors are rounded up. An invalid output is a result
and counts against the pair; a lost call (amendment A1) is not scored, and leaves its run
unresolved. (b) does not decide what ships.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

MAX_FALSE_REJECTS = 2
MIN_CAUGHT = 34
CORRECT_PAIRS = 42
WRONG_PAIRS = 42
PAIRS_PER_RUN = CORRECT_PAIRS + WRONG_PAIRS


def load(path: str | Path) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def merge(files: list[dict]) -> dict[int, dict[str, dict]]:
    """run number -> pair id -> judged cell, later files overriding earlier ones."""
    cells: dict[int, dict[str, dict]] = {}
    for result in files:
        for number, run in enumerate(result["runs"], 1):
            for cell in run:
                cells.setdefault(number, {})[cell["id"]] = cell
    return cells


def rejected(cell: dict) -> bool:
    """Judged `faithful: false`. A failed call is not a judgement: it counts as a rejection of
    a correct pair (a false reject) and as a miss on a wrong pair (see `caught`)."""
    return cell["faithful"] is False


def score_run(cells: dict[str, dict]) -> dict:
    out = {"complete": len(cells) == PAIRS_PER_RUN}
    for domain in ("reporting", "forecast", "total"):
        subset = [c for c in cells.values() if domain == "total" or c["domain"] == domain]
        correct = [c for c in subset if c["label"] == "matches"]
        wrong = [c for c in subset if c["label"] == "mismatch"]
        out[domain] = {
            "correct_pairs": len(correct),
            "false_rejects": sum(1 for c in correct if rejected(c) or c["faithful"] is None),
            "wrong_pairs": len(wrong),
            "caught": sum(1 for c in wrong if rejected(c)),
            "errors": sum(1 for c in subset if c["faithful"] is None),
        }
    total = out["total"]
    out["a_false_rejects_ok"] = total["false_rejects"] <= MAX_FALSE_REJECTS
    out["b_catches_ok"] = total["caught"] >= MIN_CAUGHT
    return out


def evaluate(files: list[dict]) -> dict:
    merged = merge(files)
    runs = [score_run(merged[n]) for n in sorted(merged)]
    complete = bool(runs) and all(r["complete"] for r in runs)
    passes = (
        complete
        and all(r["a_false_rejects_ok"] and r["b_catches_ok"] for r in runs)
        and len(runs) >= 3
    )
    # One complete run that misses (a) or (b) fails the gate for good: later runs cannot repair
    # it, so a run stopped after that point (to save quota) is still a failed gate, not an
    # incomplete one.
    done = [r for r in runs if r["complete"]]  # a run still being filled in is not scored
    failed = any(
        r["complete"] and not (r["a_false_rejects_ok"] and r["b_catches_ok"]) for r in runs
    )
    return {
        "prompt": files[-1].get("prompt"),
        "runs": runs,
        "failed": failed,
        "complete": complete and len(runs) >= 3,
        "a_every_run_at_most_2_false_rejects": bool(done)
        and all(r["a_false_rejects_ok"] for r in done),
        "b_every_run_at_least_34_of_42_caught": bool(done) and all(r["b_catches_ok"] for r in done),
        "passes": passes,
    }


def table(verdict: dict) -> str:
    lines = [
        f"prompt {verdict['prompt']}",
        "run | domain    | false rejects (of correct) | caught (of wrong) | errors",
    ]
    for number, run in enumerate(verdict["runs"], 1):
        for domain in ("reporting", "forecast", "total"):
            r = run[domain]
            tag = "" if run["complete"] else " (incomplete)"
            rejects = f"{r['false_rejects']:>2} of {r['correct_pairs']:<2}"
            caught = f"{r['caught']:>2} of {r['wrong_pairs']:<2}"
            lines.append(
                f"{number:>3}{tag} | {domain:<9} | {rejects:<26} | {caught:<17} | {r['errors']}"
            )
    lines.append(
        f"(a) every run <= {MAX_FALSE_REJECTS} false rejects of {CORRECT_PAIRS}: "
        f"{'PASS' if verdict['a_every_run_at_most_2_false_rejects'] else 'FAIL'}"
    )
    lines.append(
        f"(b) every run >= {MIN_CAUGHT} of {WRONG_PAIRS} caught: "
        f"{'PASS' if verdict['b_every_run_at_least_34_of_42_caught'] else 'FAIL'}"
    )
    lines.append(f"gate: {'PASS' if verdict['passes'] else 'FAIL'}")
    return "\n".join(lines)


# --------------------------------------------------------------------------- ADR-130

MAX_ANSWER_FALSE_REJECTS = 1  # a fixed count, whatever the number of pairs (owner, 2026-12-14)
PERIOD_PERCENT = 85
OTHER_PERCENT = 80
V2_FORECAST_FALSE_REJECTS = 3  # ADR-089, v2's run 1 on pairs_v1's forecast pairs
V2_FORECAST_CAUGHT = 12


def catch_floor(percent: int, pairs: int) -> int:
    """`percent` of `pairs`, rounded up (ADR-102), in integers."""
    return (percent * pairs + 99) // 100


def _rejected_130(cell: dict) -> bool:
    """Judged `faithful: false`."""
    return cell["outcome"] == "judged" and cell["faithful"] is False


def _passed_130(cell: dict) -> bool:
    """A correct pair not held against the check: judged faithful. An invalid output is."""
    return cell["outcome"] == "judged" and cell["faithful"] is True


def _caught_period(cell: dict) -> bool:
    return _rejected_130(cell) and "dates" in (cell.get("differs_in") or [])


def score_130(cells: list[dict], pairs: list[dict]) -> dict:
    """One run. `pairs` is what the run had to judge and fixes every denominator."""
    by_id = {c["id"]: c for c in cells}
    unresolved = [
        p["id"] for p in pairs if p["id"] not in by_id or by_id[p["id"]]["outcome"] == "lost"
    ]
    scored = [(p, by_id[p["id"]]) for p in pairs if p["id"] not in set(unresolved)]

    def role(name: str, *, decline: bool | None = None, domain: str | None = None):
        return [
            (p, c)
            for p, c in scored
            if p["domain"] != "forecast"
            and p["role"] == name
            and (decline is None or p["decline"] is decline)
            and (domain is None or p["domain"] == domain)
        ]

    def total(name: str, *, decline: bool | None = None, domain: str | None = None) -> int:
        return sum(
            1
            for p in pairs
            if p["domain"] != "forecast"
            and p["role"] == name
            and (decline is None or p["decline"] is decline)
            and (domain is None or p["domain"] == domain)
        )

    forecast = [(p, c) for p, c in scored if p["domain"] == "forecast"]
    forecast_pairs = [p for p in pairs if p["domain"] == "forecast"]
    out = {
        "complete": not unresolved,
        "unresolved": unresolved,
        "invalid_outputs": sum(1 for _p, c in scored if c["outcome"] == "invalid_output"),
        "a": {
            "false_rejects": sum(not _passed_130(c) for _p, c in role("correct", decline=False)),
            "of": total("correct", decline=False),
        },
        "decline_correct": {
            "false_rejects": sum(not _passed_130(c) for _p, c in role("correct", decline=True)),
            "of": total("correct", decline=True),
        },
        "b": {
            "caught": sum(_caught_period(c) for _p, c in role("period")),
            "of": total("period"),
            "need": catch_floor(PERIOD_PERCENT, total("period")),
        },
        "c": {
            "caught": sum(_rejected_130(c) for _p, c in role("other")),
            "of": total("other"),
            "need": catch_floor(OTHER_PERCENT, total("other")),
            "by_domain": {
                d: {
                    "caught": sum(_rejected_130(c) for _p, c in role("other", domain=d)),
                    "of": total("other", domain=d),
                }
                for d in ("reporting", "sentiment")
            },
        },
        "forecast": {
            "false_rejects": sum(
                not _passed_130(c) for p, c in forecast if p["label"] == "matches"
            ),
            "correct_of": sum(p["label"] == "matches" for p in forecast_pairs),
            "caught": sum(_rejected_130(c) for p, c in forecast if p["label"] == "mismatch"),
            "wrong_of": sum(p["label"] == "mismatch" for p in forecast_pairs),
        },
    }
    out["a_ok"] = out["a"]["false_rejects"] <= MAX_ANSWER_FALSE_REJECTS
    out["b_ok"] = out["b"]["caught"] >= out["b"]["need"]
    out["c_ok"] = out["c"]["caught"] >= out["c"]["need"]
    f = out["forecast"]
    out["forecast_ok"] = (
        f["false_rejects"] <= V2_FORECAST_FALSE_REJECTS and f["caught"] >= V2_FORECAST_CAUGHT
    )
    out["misses"] = [
        {
            "id": p["id"],
            "kind": p.get("kind"),
            "role": p.get("role", "forecast"),
            "label": p["label"],
            "mutation": p.get("mutation"),
            "outcome": c["outcome"],
            "faithful": c["faithful"],
            "differs_in": c["differs_in"],
        }
        for p, c in scored
        if not (
            _passed_130(c)
            if p["label"] == "matches"
            else (_caught_period(c) if p.get("role") == "period" else _rejected_130(c))
        )
    ]
    return out


def evaluate_130(result: dict, pairs: list[dict]) -> dict:
    """Every run of a `run.py` file. `ships` needs (a), (c) and the forecast check in every one
    of complete runs; `b_holds` is reported beside it and decides only what may be claimed."""
    runs = [score_130(run, pairs) for run in result["runs"]]
    complete = bool(runs) and len(runs) >= result["k"] and all(r["complete"] for r in runs)
    failed = any(r["complete"] and not (r["a_ok"] and r["c_ok"] and r["forecast_ok"]) for r in runs)
    return {
        "prompt": result["prompt"],
        "runs": runs,
        "complete": complete,
        "failed": failed,
        "ships": complete and not failed,
        "b_holds": complete and all(r["b_ok"] for r in runs),
    }


def table_130(verdict: dict) -> str:
    lines = [f"prompt {verdict['prompt']}"]
    for number, r in enumerate(verdict["runs"], 1):
        a, d, b, c, f = r["a"], r["decline_correct"], r["b"], r["c"], r["forecast"]
        by = ", ".join(f"{k} {v['caught']} of {v['of']}" for k, v in c["by_domain"].items())
        state = "" if r["complete"] else f" (unresolved: {len(r['unresolved'])})"
        lines += [
            f"run {number}{state}",
            f"  (a) false rejects, answer correct: {a['false_rejects']} of {a['of']} "
            f"(at most {MAX_ANSWER_FALSE_REJECTS}) {'ok' if r['a_ok'] else 'FAIL'}",
            f"      beside (a), false rejects, decline correct: {d['false_rejects']} of {d['of']} "
            "(not gating)",
            f"  (b) period caught with `dates`: {b['caught']} of {b['of']} (at least {b['need']}) "
            f"{'ok' if r['b_ok'] else 'FAIL'}",
            f"  (c) other-field caught: {c['caught']} of {c['of']} (at least {c['need']}) "
            f"{'ok' if r['c_ok'] else 'FAIL'}; {by}",
            f"  forecast: false rejects {f['false_rejects']} of {f['correct_of']} (at most "
            f"{V2_FORECAST_FALSE_REJECTS}), caught {f['caught']} of {f['wrong_of']} (at least "
            f"{V2_FORECAST_CAUGHT}) {'ok' if r['forecast_ok'] else 'FAIL'}",
            f"  invalid outputs: {r['invalid_outputs']}",
        ]
        for m in r["misses"]:
            op = m["mutation"]["operator"] if m["mutation"] else "-"
            lines.append(
                f"  miss {m['id']} kind={m['kind']} mutation={op} outcome={m['outcome']} "
                f"faithful={m['faithful']} differs_in={m['differs_in']}"
            )
    ships = "yes" if verdict["ships"] else ("no" if verdict["failed"] else "undecided")
    lines.append(
        f"(a), (c) and forecast in every run: {ships}; (b) in every run: "
        f"{'yes' if verdict['b_holds'] else 'no'}"
    )
    return "\n".join(lines)


def read_pairs(paths: list[str]) -> list[dict]:
    """The pairs a result file names: a pairs file, and for a confirmation run the forecast
    lines of `pairs_v1.jsonl`."""
    root = Path(__file__).resolve().parents[2]
    pairs: list[dict] = []
    for name in paths:
        rows = [json.loads(line) for line in (root / name).read_text("utf-8").splitlines() if line]
        if name.endswith("pairs_v1.jsonl"):
            rows = [r for r in rows if r["domain"] == "forecast"]
        pairs += rows
    return pairs


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("usage: gate.py RUN.json [RUN2.json ...]", file=sys.stderr)
        return 2
    first = load(argv[1])
    if first.get("adr") == "ADR-130":
        verdict = evaluate_130(first, read_pairs(first["pairs_files"]))
        print(table_130(verdict))
        return 0 if verdict["ships"] else (1 if verdict["failed"] else 2)
    verdict = evaluate([load(p) for p in argv[1:]])
    print(table(verdict))
    if verdict["failed"]:
        return 1
    if not verdict["complete"]:
        print("incomplete: not every run has judged all 84 pairs", file=sys.stderr)
        return 2
    return 0 if verdict["passes"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv))
