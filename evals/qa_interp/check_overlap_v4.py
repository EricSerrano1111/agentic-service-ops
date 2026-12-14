# ruff: noqa: E501
"""Overlap check for ADR-130's interpretation prompts (`qa_interp_v4`, `v4c`, `v5`).

    .venv\\Scripts\\python evals/qa_interp/check_overlap_v4.py

Fails (exit 1) when an example a prompt quotes equals, after case and punctuation are dropped,
an example the parse prompts `parse_v5` (reporting) and `parse_v2` (sentiment) quote, or any
question of the development and gate sets; or when a set question appears anywhere in a prompt.

Reports, without failing, any quoted example sharing a phrase of 6 words or more with
`parse_v5`, and the number of 6-word phrases the whole prompt shares with it.

Prints ids and counts, and a prompt's own words; never a set's question text (the sets include
generated ones no prompt-revision session reads, ADR-094).
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QA_PROMPTS = ROOT / "services" / "agent_qa" / "prompts"
CHECKED = ("qa_interp_v4", "qa_interp_v4c", "qa_interp_v5")
PARSE_PROMPTS = {
    "reporting parse_v5": ROOT / "services" / "agent_reporting" / "prompts" / "parse_v5.md",
    "sentiment parse_v2": ROOT / "services" / "agent_sentiment" / "prompts" / "parse_v2.md",
}
SETS = {
    "period_dev_v1": "evals/datasets/period_dev_v1.jsonl",
    "pairs_v1": "evals/qa_interp/pairs_v1.jsonl",
    "interp_pairs_v1": "evals/generated/sets/interp_pairs_v1.jsonl",
    "sentiment_parse_v1_period_r1": "evals/sentiment_parse/sentiment_parse_v1_period_r1.jsonl",
    "parse_filters_v1": "evals/generated/sets/parse_filters_v1.jsonl",
}
PHRASE_WORDS = 6


def norm(text: str) -> str:
    return " ".join(re.sub(r"[^a-z0-9]+", " ", text.lower()).split())


def quoted(text: str) -> list[str]:
    """Every double-quoted string of a prompt, line breaks inside it read as spaces."""
    flat = " ".join(text.split())
    return sorted({norm(m) for m in re.findall(r'"([^"]*)"', flat)} - {""})


def phrases(text: str) -> set[str]:
    words = norm(text).split()
    return {" ".join(words[i : i + PHRASE_WORDS]) for i in range(len(words) - PHRASE_WORDS + 1)}


def questions(path: Path) -> list[tuple[str, str]]:
    out = []
    for line in path.read_text("utf-8").splitlines():
        if not line:
            continue
        row = json.loads(line)
        row = row.get("item", row)  # the generated sets wrap each question
        out.append((str(row.get("id")), norm(row["question"])))
    return out


def check(prompt_text: str, parse_texts: dict[str, str], sets: dict[str, list]) -> dict:
    mine = quoted(prompt_text)
    body = f" {norm(prompt_text)} "
    hits: list[str] = []
    for name, text in parse_texts.items():
        theirs = set(quoted(text))
        hits += [
            f"example also in {name}: {e!r}" for e in mine if len(e.split()) >= 4 and e in theirs
        ]
    for name, rows in sets.items():
        for rid, question in rows:
            if question in mine:
                hits.append(f"example equals a question of {name}: id {rid}")
            elif f" {question} " in body:
                hits.append(f"a question of {name} is in the prompt: id {rid}")
    parse_v5 = phrases(parse_texts["reporting parse_v5"])
    shared = sorted(e for e in mine if phrases(e) & parse_v5)
    return {
        "examples": len(mine),
        "hits": hits,
        "examples_sharing_a_phrase": shared,
        "shared_phrases_whole_prompt": len(phrases(prompt_text) & parse_v5),
    }


def inputs() -> tuple[dict[str, str], dict[str, list]]:
    parse_texts = {name: path.read_text("utf-8") for name, path in PARSE_PROMPTS.items()}
    return parse_texts, {name: questions(ROOT / path) for name, path in SETS.items()}


def main() -> int:
    parse_texts, sets = inputs()
    print("questions: " + ", ".join(f"{name} {len(rows)}" for name, rows in sets.items()))
    failed = 0
    for name in CHECKED:
        path = QA_PROMPTS / f"{name}.md"
        if not path.exists():
            print(f"{name}: not present")
            continue
        got = check(path.read_text("utf-8"), parse_texts, sets)
        print(
            f"{name}: {got['examples']} quoted examples, {len(got['hits'])} hit(s); examples sharing a "
            f"{PHRASE_WORDS}-word phrase with parse_v5: {len(got['examples_sharing_a_phrase'])}; "
            f"{PHRASE_WORDS}-word phrases the whole prompt shares with parse_v5: "
            f"{got['shared_phrases_whole_prompt']}"
        )
        for line in got["hits"]:
            print(f"  HIT {line}")
        for phrase in got["examples_sharing_a_phrase"]:
            print(f"  shared: {phrase!r}")
        failed += len(got["hits"])
    print("RESULT:", "no overlap" if not failed else f"{failed} hit(s)")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
