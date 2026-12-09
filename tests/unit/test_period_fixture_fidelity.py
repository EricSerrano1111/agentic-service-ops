"""The worked-example fixture cannot drift from the spec (ADR-128, G1).

Reads the table in data dictionary section 6 ("Resolving the question's period", rule 9) and
asserts that every row's wording is in the fixture and that the fixture's dates and flags equal the
table's. The fixture's extra rows (`source` R2, spec rule 4) are not in the table and are not
checked here; they have to follow the rules, which the resolvers' tests enforce.
"""

from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DICTIONARY = (ROOT / "docs" / "data-dictionary.md").read_text("utf-8")
FIXTURE = json.loads(
    (ROOT / "tests" / "fixtures" / "period_worked_examples.json").read_text("utf-8")
)
TABLE_SOURCE = "data dictionary section 6, rule 9 table"
DATE = r"\d{4}-\d{2}-\d{2}"


def table_rows() -> list[tuple[str, str, str, str]]:
    """(wording, expression, resolved, flag) for each row of the worked-examples table."""
    start = DICTIONARY.index("**9. Worked examples**")
    end = DICTIONARY.index("The worked examples do not change under E", start)
    rows = []
    for line in DICTIONARY[start:end].splitlines():
        if not line.startswith("|") or line.startswith("|---") or line.startswith("| Wording"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        assert len(cells) == 4, line
        rows.append((cells[0], cells[1], cells[2], cells[3]))
    return rows


def fixture_rows() -> list[dict]:
    return [r for r in FIXTURE["rows"] if r["source"] == TABLE_SOURCE]


def expected_from_table(resolved: str, flag: str) -> dict:
    """The table's result as the fixture records it. A trimmed flag gives the requested dates
    as the part the table states ("asked to 08-31") plus the resolved date it leaves unchanged,
    in the year of the resolved date."""
    declined = re.match(rf"declined, `(\w+)`(?: \(requested ({DATE}) to ({DATE})\))?", resolved)
    if declined:
        return {
            "outcome": "declined",
            "reason": declined.group(1),
            "requested_start": declined.group(2),
            "requested_end": declined.group(3),
        }
    start, end = re.fullmatch(rf"({DATE}) to ({DATE})", resolved).groups()
    want = {
        "outcome": "resolved",
        "start": start,
        "end": end,
        "range_assumed": flag == "assumed",
        "range_trimmed": flag.startswith("trimmed"),
        "requested_start": None,
        "requested_end": None,
    }
    if want["range_trimmed"]:
        asked = re.fullmatch(
            r"trimmed \(asked (?:(?:(\d\d-\d\d) )?to (\d\d-\d\d)|from (\d\d-\d\d))\)", flag
        )
        assert asked, f"a trimmed flag this test cannot read: {flag}"
        first, last, from_ = asked.groups()
        if from_:  # "asked from 01-01": the end is unchanged
            want["requested_start"], want["requested_end"] = f"{start[:4]}-{from_}", end
        else:  # "asked to 08-31" or "asked 09-01 to 08-31"
            want["requested_start"] = f"{start[:4]}-{first}" if first else start
            want["requested_end"] = f"{end[:4]}-{last}"
    return want


def test_the_table_has_26_rows_and_the_fixture_has_one_per_row():
    assert len(table_rows()) == 26
    assert len(fixture_rows()) == 26


def test_every_table_row_is_in_the_fixture_with_the_same_dates_and_flags():
    fixture = fixture_rows()
    for (wording, expression, resolved, flag), row in zip(table_rows(), fixture, strict=True):
        assert [w.strip() for w in wording.split(" / ")] == row["wordings"], wording
        kind = re.match(r"`(\w+)`", expression).group(1)
        assert row["expression"]["kind"] == kind, wording
        want = expected_from_table(resolved, flag)
        got = row["expected"]
        derived = got.get("derived_from_rules", [])
        for key, value in want.items():
            if key in derived:  # the table lists no requested dates for this row
                assert value is None, (wording, key)
                continue
            assert got[key] == value, (wording, key)
        for key in got:  # nothing in the fixture the table does not say, unless marked derived
            if key not in want and key != "derived_from_rules":
                raise AssertionError((wording, key))
        # backwards / outside-data rows that list no requested dates: the fixture fills them
        # from rules 4 and 5, and must say so.
        if (
            got["outcome"] == "declined"
            and want["requested_start"] is None
            and got["reason"] != "period_not_supported"
        ):
            assert got["derived_from_rules"] == ["requested_start", "requested_end"], wording


def test_the_table_is_the_one_the_resolvers_are_tested_against():
    """Worked examples are given for A = 2026-08-30 and W = 2023-09-04 to 2026-08-30."""
    assert "A = 2026-08-30, a Sunday; W = 2023-09-04 to 2026-08-30" in DICTIONARY
    assert (FIXTURE["as_of"], FIXTURE["window_start"], FIXTURE["window_end"]) == (
        "2026-08-30",
        "2023-09-04",
        "2026-08-30",
    )
