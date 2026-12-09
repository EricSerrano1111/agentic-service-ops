"""Convert the two frozen parse sets' expected dates to period expressions (ADR-128, step 10).

    .venv\\Scripts\\python evals/period_parse/convert_sets.py

Writes NEW files next to the originals (the originals and `evals/freeze_s5.json` are untouched):
`evals/reporting_parse/reporting_parse_v4_period.jsonl`,
`evals/sentiment_parse/sentiment_parse_v1_period.jsonl`, and the table
`evals/results/adr128/conversion.md`. Each item's expected `start` and `end` become the period
expression its question's wording calls for under data dictionary section 6, rule 3; every other
expected field is unchanged. An item whose wording does not map to exactly one kind is not given
an expression: it is listed as a spec gap for the owner. Prints a summary only.
"""

# ruff: noqa: E501
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import score  # noqa: E402

NONE = {"kind": "none"}


def previous(unit):
    return {"kind": "previous", "unit": unit}


def current(unit):
    return {"kind": "current", "unit": unit}


def past(unit, n):
    return {"kind": "past", "unit": unit, "n": n}


def month(m, year=None):
    return {"kind": "named", "unit": "month", "month": m, "year": year}


def quarter(q, year=None):
    return {"kind": "named", "unit": "quarter", "quarter": q, "year": year}


def year(y):
    return {"kind": "named", "unit": "year", "year": y}


def point(granularity, y=None, m=None):
    return {"granularity": granularity, "year": y, "month": m}


def span(start, end):
    return {"kind": "range", "start": start, "end": end}


#: id -> (expression, why that kind). `None` for an expression marks a spec gap.
REPORTING = {
    "m01": (previous("month"), '"last month": `previous`'),
    "m02": (quarter(2, 2026), '"Q2 2026": `named` quarter'),
    "m03": (year(2025), '"in 2025": `named` year'),
    "m04": (current("year"), '"this year": `current`'),
    "c01": (month(7, 2026), '"July 2026": `named` month'),
    "c02": (previous("month"), '"last month\'s": `previous`'),
    "c03": (past("day", 30), '"the past 30 days": `past` day 30'),
    "t01": (current("year"), '"this year": `current`'),
    "t02": (previous("month"), '"last month": `previous`'),
    "t03": (month(7, 2026), '"July 2026": `named` month'),
    "d01": (current("quarter"), '"this quarter": `current`'),
    "d02": (
        span(point("month", 2026, 1), point("month", 2026, 6)),
        '"the first half of 2026": a `range` of months, January to June 2026 (a range of '
        "quarters, Q1 to Q2, gives the same dates)",
    ),
    "q01": (previous("quarter"), '"last quarter": `previous`'),
    "q02": (month(3), '"in March", no year: `named` month'),
    "r15": (NONE, "no period named: `none`"),
    "r17": (past("week", 2), '"the last two weeks": `past` (a number is given)'),
    "f01": (previous("month"), '"last month": `previous`'),
    "f02": (quarter(2, 2026), '"Q2 2026": `named` quarter'),
    "f03": (NONE, "no period named: `none`"),
    "f04": (year(2025), '"in 2025": `named` year'),
    "f05": (previous("month"), '"last month": `previous`'),
    "f06": (quarter(1, 2026), '"Q1 2026": `named` quarter'),
    "f07": (past("day", 30), '"the past 30 days": `past` day 30'),
    "f08": (previous("month"), '"last month": `previous`'),
    "f09": (previous("month"), '"last month": `previous`'),
    "f10": (year(2025), '"for 2025": `named` year'),
    "f11": (previous("month"), '"last month": `previous`'),
    "f12": (quarter(2, 2026), '"Q2 2026": `named` quarter'),
}
SENTIMENT = {
    "p01": (NONE, "no period named (a trend question): `none`"),
    "p02": (current("year"), '"this year": `current`'),
    "p03": (year(2025), '"over 2025": `named` year'),
    "p04": (
        span(point("month", None, 3), point("month", 2026, 6)),
        '"from March to June 2026": a `range` of months; the start has no year (R2)',
    ),
    "p05": (previous("quarter"), '"last quarter": `previous`'),
    "p06": (current("year"), '"this year": `current`'),
    "p07": (month(7), '"in July", no year: `named` month'),
    "p08": (previous("month"), '"last month": `previous`'),
    "p09": (month(6), '"in June", no year: `named` month'),
    "p10": (NONE, "no period named: `none`"),
    "p11": (current("year"), '"this year": `current`'),
    "p12": (NONE, "no period named: `none`"),
    "p13": (None, '"in the spring": see the spec gap below'),
    "p14": (month(8), '"in August", no year: `named` month'),
}
GAPS = {
    "p13": (
        '"in the spring" is not a wording rule 3 lists, and it fits two readings: `unrecognised` '
        "(no kind expresses a season, so it declines as `period_not_supported`), or a `range` of "
        "March to May (the original label's meteorological spring; the spec does not define "
        "seasons or a hemisphere). The two score differently, so the build does not choose."
    )
}
REASONS = {
    "p14": (
        "`named` month with no year takes the most recent occurrence whose first day is on or "
        "before A. August 2026 starts on 2026-08-01, so it is August 2026, trimmed to A "
        "(2026-08-30, asked to 2026-08-31). The original label used the rule of the "
        "superseded parse_v1 prompt (a month that ends on or before the as-of date), "
        "which gave August 2025."
    )
}


def load(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line]


def convert(items, table, domain, out: Path):
    rows, md = [], []
    changed, gaps, unmapped = [], [], []
    for item in items:
        expected = dict(item["expected"])
        old_start, old_end = expected.pop("start", None), expected.pop("end", None)
        expression, why = table[item["id"]]
        converted = dict(item)
        if expression is None:
            converted["expected"] = expected | {"period": None, "spec_gap": GAPS[item["id"]]}
            gaps.append(item["id"])
            new = None
        else:
            converted["expected"] = expected | {"period": expression}
            new = score.outcome(
                expression, domain=domain, want_trend=bool(expected.get("want_trend", False))
            )
        rows.append(converted)
        old = "(no dates named)" if old_start is None else f"{old_start} to {old_end}"
        if new is None:
            now, verdict = "(none: spec gap)", "**gap**"
        elif new["reason"]:
            now = f"declined, `{new['reason']}`"
            verdict = "**changes**"
            changed.append(item["id"])
        else:
            tail = []
            if new["range_assumed"]:
                tail.append("assumed")
            if new["range_trimmed"]:
                tail.append(f"trimmed, asked {new['requested_start']} to {new['requested_end']}")
            now = f"{new['start']} to {new['end']}" + (f" ({', '.join(tail)})" if tail else "")
            if old_start is None:
                same = new["range_assumed"]
            else:
                same = (new["start"], new["end"]) == (old_start, old_end) and not new[
                    "range_trimmed"
                ]
            verdict = "unchanged" if same else "**changes**"
            if not same:
                changed.append(item["id"])
        reason = REASONS.get(item["id"], "")
        expr_text = (
            "—" if expression is None else f"`{json.dumps(expression, separators=(',', ':'))}`"
        )
        md.append(
            f"| {item['id']} | {item['question']} | {old} | {expr_text} | {now} | {verdict} | "
            f"{why}{'; ' + reason if reason else ''} |"
        )
    out.write_text(
        "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows),
        encoding="utf-8",
        newline="\n",
    )
    return md, changed, gaps, unmapped


def main() -> int:
    rep_items = load(ROOT / "evals" / "reporting_parse" / "parse_v4.jsonl")
    sen_items = load(ROOT / "evals" / "sentiment_parse" / "parse_v1.jsonl")
    assert {i["id"] for i in rep_items} == set(REPORTING) and {i["id"] for i in sen_items} == set(
        SENTIMENT
    )
    rep_md, rep_changed, rep_gaps, _ = convert(
        rep_items,
        REPORTING,
        "reporting",
        ROOT / "evals/reporting_parse/reporting_parse_v4_period.jsonl",
    )
    sen_md, sen_changed, sen_gaps, _ = convert(
        sen_items,
        SENTIMENT,
        "sentiment",
        ROOT / "evals/sentiment_parse/sentiment_parse_v1_period.jsonl",
    )
    head = (
        "| id | question | old expected dates | new expression | resolves to (A = 2026-08-30) | "
        "dates | kind, and the reason for any change |\n|---|---|---|---|---|---|---|\n"
    )
    text = f"""# ADR-128: the G3 parse sets, converted to period expressions

Written 2026-12-09 (assistant-drafted, for owner review) by `evals/period_parse/convert_sets.py`.
The originals (`evals/reporting_parse/parse_v4.jsonl`, `evals/sentiment_parse/parse_v1.jsonl`) and
`evals/freeze_s5.json` are untouched. The new files are
`evals/reporting_parse/reporting_parse_v4_period.jsonl` and
`evals/sentiment_parse/sentiment_parse_v1_period.jsonl`. Each item's expected `start` and `end`
are replaced by the period expression its question's wording calls for under data dictionary
section 6, rule 3; every other expected field is unchanged. "Resolves to" is the agents' resolver
with A = 2026-08-30 and W = 2023-09-04.

## Counts

- Reporting `parse_v4`: {len(rep_items)} items (16 old `m`/`c`/`t`/`d`/`q`/`r`, 12 new `f`), {len(rep_items) - len(rep_changed) - len(rep_gaps)} unchanged, {len(rep_changed)} change, {len(rep_gaps)} spec gaps.
- Sentiment `parse_v1`: {len(sen_items)} items, {len(sen_items) - len(sen_changed) - len(sen_gaps)} unchanged, {len(sen_changed)} change ({", ".join(sen_changed) or "none"}), {len(sen_gaps)} spec gap ({", ".join(sen_gaps) or "none"}).

## Items whose expected dates change

{chr(10).join("- " + i + (": see the row") for i in rep_changed + sen_changed) or "None."}

## Spec gaps for the owner (not chosen)

- **p13**: {GAPS["p13"]} The converted file keeps the item with `period: null` and a `spec_gap` note. Until the owner rules, it cannot be scored, so the sentiment gate has 13 scorable items.

## Judgement notes (a mapping was made; the owner may disagree)

- **d02** ("the first half of 2026") has no kind of its own. It is expressible as a `range` (months January to June, or quarters Q1 to Q2: the same dates), so it is mapped, not declined as `unrecognised`.
- **p04** ("from March to June 2026") gives the year once. The start point has none; R2 resolves it to March 2026.
- **r17** and **c03**, **f07** ("the last two weeks", "the past 30 days") map to `past`; their old labels agree with §6's dates. The three held-out items with a different counting rule are in G4, not here.

## Reporting

{head}{chr(10).join(rep_md)}

## Sentiment

{head}{chr(10).join(sen_md)}
"""
    outp = ROOT / "evals" / "results" / "adr128" / "conversion.md"
    outp.parent.mkdir(parents=True, exist_ok=True)
    outp.write_text(text, encoding="utf-8", newline="\n")
    print(
        f"reporting: {len(rep_items)} items, {len(rep_changed)} changed {rep_changed}, "
        f"{len(rep_gaps)} gaps\nsentiment: {len(sen_items)} items, {len(sen_changed)} changed "
        f"{sen_changed}, {len(sen_gaps)} gaps {sen_gaps}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
