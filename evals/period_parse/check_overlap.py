# ruff: noqa: E501
"""Overlap check for the ADR-128 development set and the new parse prompts (build step 11).

    .venv\Scripts\python evals/period_parse/check_overlap.py [--prompts-only]

1. No dev question may equal, or nearly equal, any question in G2's seven cases (nine asks), the
   two G3 sets, or `parse_filters_v1`. Equal: the same after lower-casing and stripping
   punctuation. Nearly equal (a paraphrase screen, not a proof): similarity ratio at least 0.75.
2. No example the parse prompts quote may be a question from those sets, or a dev question.
Prints counts, and, for a hit, the dev or prompt id and the set it hit: never question text from
`parse_filters_v1` (a spent-on-use held-out set, ADR-094). Exit status 1 on any hit.
"""

from __future__ import annotations

import difflib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

#: G2's seven cases and the TS-05-D repeats, as written in
#: evals/results/local-tests/2026-12-01/plan.md.
G2 = {
    "TS-01-B": "Has customer sentiment in the southeast gotten worse over the past six months?",
    "TS-05-A": "What was the overall incident rate from September 2023 through August 2026?",
    "TS-05-C": "What was the first-time fix rate from September 2023 through August 2026?",
    "TS-05-D-1": "Break down incidents by region for the full history.",
    "TS-05-D-2": "Break down incidents by service type for the full history.",
    "TS-05-D-3": "Break down incidents by account for the full history.",
    "TS-06-A": (
        "Which incident types are most associated with repeat visits from September 2025 "
        "through August 2026?"
    ),
    "TS-06-B": "Which service types have the highest repeat-visit rate over the full history?",
    "TS-07-B": "Is sentiment in the northeast getting worse over the past six months?",
}
NEAR = 0.75
PROMPTS = {
    "reporting parse_v5": ROOT / "services/agent_reporting/prompts/parse_v5.md",
    "sentiment parse_v2": ROOT / "services/agent_sentiment/prompts/parse_v2.md",
}
MIN_WORDS = 4  # a quoted example shorter than this is generic wording, not a question


def norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text.lower()).split())


def load(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text("utf-8").splitlines() if x]


def reference_sets() -> dict[str, list[tuple[str, str]]]:
    return {
        "G2": list(G2.items()),
        "G3 reporting": [
            (i["id"], i["question"]) for i in load(ROOT / "evals/reporting_parse/parse_v4.jsonl")
        ],
        "G3 sentiment": [
            (i["id"], i["question"]) for i in load(ROOT / "evals/sentiment_parse/parse_v1.jsonl")
        ],
        "G4 parse_filters_v1": [
            (r["item"]["id"], r["item"]["question"])
            for r in load(ROOT / "evals/generated/sets/parse_filters_v1.jsonl")
        ],
    }


def main(argv: list[str]) -> int:
    sets = reference_sets()
    dev = load(ROOT / "evals/datasets/period_dev_v1.jsonl")
    print(
        f"dev items: {len(dev)} ({sum(d['domain'] == 'reporting' for d in dev)} reporting, "
        f"{sum(d['domain'] == 'sentiment' for d in dev)} sentiment)"
    )
    print("reference questions: " + ", ".join(f"{k} {len(v)}" for k, v in sets.items()))
    hits = 0
    if "--prompts-only" not in argv:
        ids = [d["id"] for d in dev]
        assert len(set(ids)) == len(ids), "duplicate dev ids"
        for name, refs in sets.items():
            exact, near = [], []
            for d in dev:
                for rid_, q in refs:
                    a, b = norm(d["question"]), norm(q)
                    if a == b:
                        exact.append(d["id"])
                    elif difflib.SequenceMatcher(None, a, b).ratio() >= NEAR:
                        # the matched id only, never the text of a held-out question
                        near.append(f"{d['id']}~{rid_ if name != 'G4 parse_filters_v1' else 'FIL'}")
            print(
                f"dev vs {name}: exact matches {len(exact)} {sorted(set(exact))}, "
                f"near matches (ratio >= {NEAR}) {len(near)} {sorted(set(near))}"
            )
            hits += len(exact) + len(near)
    for pname, path in PROMPTS.items():
        text = path.read_text("utf-8")
        # snake_case identifiers (metric and field names) are not examples of wording
        quoted = {norm(m) for m in re.findall(r'"([^"\n]{12,})"', text) if "_" not in m}
        quoted = {q for q in quoted if len(q.split()) >= MIN_WORDS}
        found = []
        pool = {k: [(i, norm(q)) for i, q in v] for k, v in sets.items()}
        pool["dev"] = [(d["id"], norm(d["question"])) for d in dev]
        for q in quoted:
            for setname, refs in pool.items():
                for rid, rq in refs:
                    if q == rq or q in rq or rq in q:
                        found.append((setname, rid, q))
        print(
            f"{pname}: {len(quoted)} quoted examples of >= {MIN_WORDS} words; "
            f"hits against the sets and the dev set: {len(found)} {sorted(set(found))}"
        )
        hits += len(found)
    print("RESULT:", "no overlap" if hits == 0 else f"{hits} hit(s)")
    return 1 if hits else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
