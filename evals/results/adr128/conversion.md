# ADR-128: the G3 parse sets, converted to period expressions

Written 2026-12-09 (assistant-drafted, for owner review) by `evals/period_parse/convert_sets.py`.
The originals (`evals/reporting_parse/parse_v4.jsonl`, `evals/sentiment_parse/parse_v1.jsonl`) and
`evals/freeze_s5.json` are untouched. The new files are
`evals/reporting_parse/reporting_parse_v4_period.jsonl` and
`evals/sentiment_parse/sentiment_parse_v1_period.jsonl`. Each item's expected `start` and `end`
are replaced by the period expression its question's wording calls for under data dictionary
section 6, rule 3; every other expected field is unchanged. "Resolves to" is the agents' resolver
with A = 2026-08-30 and W = 2023-09-04.

## Counts

- Reporting `parse_v4`: 28 items (16 old `m`/`c`/`t`/`d`/`q`/`r`, 12 new `f`), 28 unchanged, 0 change, 0 spec gaps.
- Sentiment `parse_v1`: 14 items, 12 unchanged, 1 change (p14), 1 spec gap (p13).

## Items whose expected dates change

- p14: see the row

## Spec gaps for the owner (not chosen)

- **p13**: "in the spring" is not a wording rule 3 lists, and it fits two readings: `unrecognised` (no kind expresses a season, so it declines as `period_not_supported`), or a `range` of March to May (the original label's meteorological spring; the spec does not define seasons or a hemisphere). The two score differently, so the build does not choose. The converted file keeps the item with `period: null` and a `spec_gap` note. Until the owner rules, it cannot be scored, so the sentiment gate has 13 scorable items.

## Judgement notes (a mapping was made; the owner may disagree)

- **d02** ("the first half of 2026") has no kind of its own. It is expressible as a `range` (months January to June, or quarters Q1 to Q2: the same dates), so it is mapped, not declined as `unrecognised`.
- **p04** ("from March to June 2026") gives the year once. The start point has none; R2 resolves it to March 2026.
- **r17** and **c03**, **f07** ("the last two weeks", "the past 30 days") map to `past`; their old labels agree with §6's dates. The three held-out items with a different counting rule are in G4, not here.

## Reporting

| id | question | old expected dates | new expression | resolves to (A = 2026-08-30) | dates | kind, and the reason for any change |
|---|---|---|---|---|---|---|
| m01 | What was our SLA compliance last month? | 2026-07-01 to 2026-07-31 | `{"kind":"previous","unit":"month"}` | 2026-07-01 to 2026-07-31 | unchanged | "last month": `previous` |
| m02 | Show the incident rate by region for Q2 2026. | 2026-04-01 to 2026-06-30 | `{"kind":"named","unit":"quarter","quarter":2,"year":2026}` | 2026-04-01 to 2026-06-30 | unchanged | "Q2 2026": `named` quarter |
| m03 | What was the first-time fix rate in 2025? | 2025-01-01 to 2025-12-31 | `{"kind":"named","unit":"year","year":2025}` | 2025-01-01 to 2025-12-31 | unchanged | "in 2025": `named` year |
| m04 | How many incidents have been reported this year? | 2026-01-01 to 2026-08-30 | `{"kind":"current","unit":"year"}` | 2026-01-01 to 2026-08-30 | unchanged | "this year": `current` |
| c01 | Incident counts by account for July 2026 | 2026-07-01 to 2026-07-31 | `{"kind":"named","unit":"month","month":7,"year":2026}` | 2026-07-01 to 2026-07-31 | unchanged | "July 2026": `named` month |
| c02 | Break down last month's incidents by severity. | 2026-07-01 to 2026-07-31 | `{"kind":"previous","unit":"month"}` | 2026-07-01 to 2026-07-31 | unchanged | "last month's": `previous` |
| c03 | Which incident types were reported most often in the past 30 days? | 2026-08-01 to 2026-08-30 | `{"kind":"past","unit":"day","n":30}` | 2026-08-01 to 2026-08-30 | unchanged | "the past 30 days": `past` day 30 |
| t01 | What is Ben Okafor's first-time fix rate this year? | 2026-01-01 to 2026-08-30 | `{"kind":"current","unit":"year"}` | 2026-01-01 to 2026-08-30 | unchanged | "this year": `current` |
| t02 | How many incidents were attributed to Priya last month? | 2026-07-01 to 2026-07-31 | `{"kind":"previous","unit":"month"}` | 2026-07-01 to 2026-07-31 | unchanged | "last month": `previous` |
| t03 | What was Marcus's SLA compliance in July 2026? | 2026-07-01 to 2026-07-31 | `{"kind":"named","unit":"month","month":7,"year":2026}` | 2026-07-01 to 2026-07-31 | unchanged | "July 2026": `named` month |
| d01 | Which incident types are driving the most repeat visits this quarter? | 2026-07-01 to 2026-08-30 | `{"kind":"current","unit":"quarter"}` | 2026-07-01 to 2026-08-30 | unchanged | "this quarter": `current` |
| d02 | Are repeat visits concentrated in any region in the first half of 2026? | 2026-01-01 to 2026-06-30 | `{"kind":"range","start":{"granularity":"month","year":2026,"month":1},"end":{"granularity":"month","year":2026,"month":6}}` | 2026-01-01 to 2026-06-30 | unchanged | "the first half of 2026": a `range` of months, January to June 2026 (a range of quarters, Q1 to Q2, gives the same dates) |
| q01 | What was the incident rate last quarter? | 2026-04-01 to 2026-06-30 | `{"kind":"previous","unit":"quarter"}` | 2026-04-01 to 2026-06-30 | unchanged | "last quarter": `previous` |
| q02 | SLA compliance by service type in March | 2026-03-01 to 2026-03-31 | `{"kind":"named","unit":"month","month":3,"year":null}` | 2026-03-01 to 2026-03-31 | unchanged | "in March", no year: `named` month |
| r15 | How is Dave doing with meeting his appointment windows? | (no dates named) | `{"kind":"none"}` | 2026-07-01 to 2026-07-31 (assumed) | unchanged | no period named: `none` |
| r17 | Is Sarah's average resolution time improving over the last two weeks? | 2026-08-17 to 2026-08-30 | `{"kind":"past","unit":"week","n":2}` | 2026-08-17 to 2026-08-30 | unchanged | "the last two weeks": `past` (a number is given) |
| f01 | How many incidents were reported in the west last month? | 2026-07-01 to 2026-07-31 | `{"kind":"previous","unit":"month"}` | 2026-07-01 to 2026-07-31 | unchanged | "last month": `previous` |
| f02 | What was the first-time fix rate for the southeast region in Q2 2026? | 2026-04-01 to 2026-06-30 | `{"kind":"named","unit":"quarter","quarter":2,"year":2026}` | 2026-04-01 to 2026-06-30 | unchanged | "Q2 2026": `named` quarter |
| f03 | What's the incident rate in the central region? | (no dates named) | `{"kind":"none"}` | 2026-07-01 to 2026-07-31 (assumed) | unchanged | no period named: `none` |
| f04 | SLA compliance for the northeast region in 2025 | 2025-01-01 to 2025-12-31 | `{"kind":"named","unit":"year","year":2025}` | 2025-01-01 to 2025-12-31 | unchanged | "in 2025": `named` year |
| f05 | How many incidents did Cedar Ridge Retail have last month? | 2026-07-01 to 2026-07-31 | `{"kind":"previous","unit":"month"}` | 2026-07-01 to 2026-07-31 | unchanged | "last month": `previous` |
| f06 | What was SLA compliance for Meridian Foods in Q1 2026? | 2026-01-01 to 2026-03-31 | `{"kind":"named","unit":"quarter","quarter":1,"year":2026}` | 2026-01-01 to 2026-03-31 | unchanged | "Q1 2026": `named` quarter |
| f07 | What is the first-time fix rate for Silver Creek over the past 30 days? | 2026-08-01 to 2026-08-30 | `{"kind":"past","unit":"day","n":30}` | 2026-08-01 to 2026-08-30 | unchanged | "the past 30 days": `past` day 30 |
| f08 | Incident rate for Acme Corp last month | 2026-07-01 to 2026-07-31 | `{"kind":"previous","unit":"month"}` | 2026-07-01 to 2026-07-31 | unchanged | "last month": `previous` |
| f09 | SLA compliance for Summit Distribution in the west last month | 2026-07-01 to 2026-07-31 | `{"kind":"previous","unit":"month"}` | 2026-07-01 to 2026-07-31 | unchanged | "last month": `previous` |
| f10 | Break down the west region's incidents by account for 2025 | 2025-01-01 to 2025-12-31 | `{"kind":"named","unit":"year","year":2025}` | 2025-01-01 to 2025-12-31 | unchanged | "for 2025": `named` year |
| f11 | What was SLA compliance in Texas last month? | 2026-07-01 to 2026-07-31 | `{"kind":"previous","unit":"month"}` | 2026-07-01 to 2026-07-31 | unchanged | "last month": `previous` |
| f12 | How many incidents were reported in the Midwest in Q2 2026? | 2026-04-01 to 2026-06-30 | `{"kind":"named","unit":"quarter","quarter":2,"year":2026}` | 2026-04-01 to 2026-06-30 | unchanged | "Q2 2026": `named` quarter |

## Sentiment

| id | question | old expected dates | new expression | resolves to (A = 2026-08-30) | dates | kind, and the reason for any change |
|---|---|---|---|---|---|---|
| p01 | Is sentiment trending down in the West? | (no dates named) | `{"kind":"none"}` | 2026-03-01 to 2026-08-30 (assumed) | unchanged | no period named (a trend question): `none` |
| p02 | Did negative feedback in the Central region rise this year, month by month? | 2026-01-01 to 2026-08-30 | `{"kind":"current","unit":"year"}` | 2026-01-01 to 2026-08-30 | unchanged | "this year": `current` |
| p03 | Compare sentiment in the Southeast quarter by quarter over 2025. | 2025-01-01 to 2025-12-31 | `{"kind":"named","unit":"year","year":2025}` | 2025-01-01 to 2025-12-31 | unchanged | "over 2025": `named` year |
| p04 | Is customer sentiment in the Northeast getting worse from March to June 2026? | 2026-03-01 to 2026-06-30 | `{"kind":"range","start":{"granularity":"month","year":null,"month":3},"end":{"granularity":"month","year":2026,"month":6}}` | 2026-03-01 to 2026-06-30 | unchanged | "from March to June 2026": a `range` of months; the start has no year (R2) |
| p05 | How did customers feel last quarter? | 2026-04-01 to 2026-06-30 | `{"kind":"previous","unit":"quarter"}` | 2026-04-01 to 2026-06-30 | unchanged | "last quarter": `previous` |
| p06 | What's customer sentiment this year? | 2026-01-01 to 2026-08-30 | `{"kind":"current","unit":"year"}` | 2026-01-01 to 2026-08-30 | unchanged | "this year": `current` |
| p07 | What was feedback sentiment like in July? | 2026-07-01 to 2026-07-31 | `{"kind":"named","unit":"month","month":7,"year":null}` | 2026-07-01 to 2026-07-31 | unchanged | "in July", no year: `named` month |
| p08 | Show me some negative comments from last month. | 2026-07-01 to 2026-07-31 | `{"kind":"previous","unit":"month"}` | 2026-07-01 to 2026-07-31 | unchanged | "last month": `previous` |
| p09 | Can you quote a few mixed comments from the West in June? | 2026-06-01 to 2026-06-30 | `{"kind":"named","unit":"month","month":6,"year":null}` | 2026-06-01 to 2026-06-30 | unchanged | "in June", no year: `named` month |
| p10 | What's sentiment for our largest account? | (no dates named) | `{"kind":"none"}` | 2026-07-01 to 2026-07-31 (assumed) | unchanged | no period named: `none` |
| p11 | Which technicians get the most negative feedback this year? | 2026-01-01 to 2026-08-30 | `{"kind":"current","unit":"year"}` | 2026-01-01 to 2026-08-30 | unchanged | "this year": `current` |
| p12 | How does sentiment differ between repair and install jobs? | (no dates named) | `{"kind":"none"}` | 2026-07-01 to 2026-07-31 (assumed) | unchanged | no period named: `none` |
| p13 | What did customers think in the spring? | 2026-03-01 to 2026-05-31 | — | (none: spec gap) | **gap** | "in the spring": see the spec gap below |
| p14 | How was sentiment in August? | 2025-08-01 to 2025-08-31 | `{"kind":"named","unit":"month","month":8,"year":null}` | 2026-08-01 to 2026-08-30 (trimmed, asked 2026-08-01 to 2026-08-31) | **changes** | "in August", no year: `named` month; `named` month with no year takes the most recent occurrence whose first day is on or before A. August 2026 starts on 2026-08-01, so it is August 2026, trimmed to A (2026-08-30, asked to 2026-08-31). The original label used the rule of the superseded parse_v1 prompt (a month that ends on or before the as-of date), which gave August 2025. |

## Addendum 2026-12-09 (session D11b; owner-decided 2026-12-09; assistant-drafted)

The table above is as D11a wrote it and is not edited. The owner ruled on the spec gap before the gate:

| id | question | old expected dates | new expression | resolves to (A = 2026-08-30) | dates | kind, and the reason for any change |
|---|---|---|---|---|---|---|
| p13 | What did customers think in the spring? | 2026-03-01 to 2026-05-31 | `{"kind":"unrecognised"}` | declined, `period_not_supported` | **changes** | "in the spring": section 6 rule 2 defines the units (calendar month, quarter, year, ISO week, UTC day) and a season is not one; rule 3's `unrecognised` covers "a period none of the kinds can express". Mapping a season to March to May would be a convention chosen by someone other than the user. A deliberate change of expected behaviour: the old label answered for 2026-03-01 to 2026-05-31. |

The new file is `evals/sentiment_parse/sentiment_parse_v1_period_r1.jsonl` (SHA-256, CRLF turned into LF: `3ff1cbe9fde0222bd8e3fb8391c07d730dbc8c10e353c6ff3a721bf7541d9dc3`). It is identical to `sentiment_parse_v1_period.jsonl` except for `p13`, whose `period` is the expression above and whose `spec_gap` note is removed. The hashed original is not edited. The sentiment gate runs on the r1 file: 14 scorable items, threshold 13/14.
