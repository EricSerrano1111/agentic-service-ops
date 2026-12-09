# ADR-128 development set: results (D11a, 2026-12-09)

Assistant-drafted, not frozen: `evals/datasets/period_dev_v1.jsonl` (47 items: 26 reporting
`dr01`-`dr26`, 21 sentiment `ds01`-`ds21`; every one of the nine kinds, every unit, R2's
yearless ranges, backwards and outside-the-data ranges, and `unrecognised`).
Contamination check: `overlap_check.txt` (no dev question equals or nearly equals any question in
G2, the two G3 sets or `parse_filters_v1`; no example quoted in either new prompt does either).
Model `gemini-3.5-flash-lite`, free key, parse only, `evals/period_parse/run.py`. Scored the R3
way (the resolved outcome, `evals/period_parse/score.py`).

| | prompt | items | exact | period correct | errors |
|---|---|---|---|---|---|
| reporting, pass 1 | `parse_v5` | 26 | 25 | 25 | 0 |
| sentiment, pass 1 | `parse_v2` | 21 | 19 | 19 | 2 |

Smoke (one call each, schema acceptance): both agents' response schema (a discriminated union
of nine kinds) was accepted by the provider.

## Every miss
- **dr21** (reporting, `backwards`), "December 2026 back to October 2026": the model wrote the
  range as October to December (start October, end December), which resolves to
  `range_outside_data`; expected `range_backwards` (December first, then October). The model
  reordered the ends. The wording is itself ambiguous ("back to"), and the item is the author's,
  so this is reported as a miss, not repaired.
- **ds07** (sentiment, `previous_examples`), "Quote a couple of positive comments from last
  year.": `output_invalid` (the client's validation failed; one request). The raw output was not
  captured in this pass (the runner kept only the exception class), so the cause is unknown.
- **ds11** (sentiment, `current`), "What did customers say this month?": a provider error (HTTP
  503 on both attempts; the client's one retry used). Not a model result: unscored.

## The one revision per agent: not used
Neither agent's prompt was revised, and there was no pass 2.
- Reporting: the only miss is an ambiguous dev item; one reordered-range case does not justify a
  rule that could shift other wordings.
- Sentiment: one provider 503, and one invalid output whose cause was not captured. Revising a
  prompt without knowing the failure would be guessing, and re-asking the item with the same
  prompt would be a second try for a non-provider failure ("anything else is a result").
  The gate runs (D11b) capture the raw output of an invalid response; they will show whether
  `ds07` was a one-off.

## Ledger
`ledger.jsonl` (one line per item, with the requests it used): 49 lines (47 items and 2 smoke calls), 50 requests (the extra
one is `ds11`'s retry). The model client's
own log (`.local/d11/client.log`, not committed) has 49 "llm call" lines whose `attempts` sum to
50, plus two "attempt failed" lines (HTTP 503, `ds11`). Harness 50 = client 50. Cap 120: 70 left,
unspent.
