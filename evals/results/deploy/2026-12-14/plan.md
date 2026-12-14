# D12 session plan: deploy ADR-128 (assistant-drafted 2026-12-14; written before any live question)

Deploy target: `main` HEAD `41a511b1403eec2d3fc9f6b861a1b9892f7dd0a4` (PR #113 merged). Deployed now: commit `8ec22db`.
Owner session (ADR-110, ADR-127). The owner runs every command that changes GCP state, at `!`.

## Caps (live questions)

12 questions, 50 model calls, $0.10 at list price. Counted in `.local/d12/ledger.jsonl` (one line per
question). Model calls per ask from the G2 records: 3 for an answered question (route, parse, QA
interpretation); a period decline uses 2 (QA's period check calls no model). Nine questions are about
3x6 + 2x3 = 24 calls plus a retake or two. `verify.py` and the pipeline's verify step make their own
calls: outside the caps, listed in the ledger.

A = 2026-08-30 (as-of). E = 2023-09-04 to 2026-08-30 (effective window).

## Live questions (each asked once, typed exactly as written)

Expected figures are transcribed from `evals/results/adr128/gate/plan.md` (section 5, G2's quoted
figures) and `g2.md`; L1's figures are from the D12 prompt.

| id | Question | Expected |
|---|---|---|
| L1 | What was SLA compliance in the Northeast last month? | reporting; answered; verified; 141 of 160, 88.13%; Period 2026-07-01 to 2026-07-31; no trim marker, no trim sentence (regression) |
| L2 | What was the overall incident rate from September 2023 through August 2026? | reporting; answered; verified; 2,067 incidents over 18,063 completed requests, 11.4433 per 100 (gate TS-05-A); **trim sentence present, exactly** "The data covers 2023-09-04 to 2026-08-30, so this answer covers 2023-09-04 to 2026-08-30."; Period followed by "(trimmed: the data covers 2023-09-04 to 2026-08-30)" |
| L3 | Break down incidents by region for the full history. | reporting; answered; verified; Period 2023-09-04 to 2026-08-30; **not** "(assumed…)"; no trim marker; 4 groups summing to 2,067: northeast 595, southeast 563, central 504, west 405 (gate TS-05-D) |
| L4 | Has customer sentiment in the southeast gotten worse over the past six months? | sentiment; answered; verified; Period 2026-03-01 to 2026-08-30; 340 comments: positive 180 (52.9%), neutral 79 (23.2%), negative 65 (19.1%), mixed 16 (4.7%); 3 flagged; trend: no clear change; 2026-08: 10 of 37 negative (27.0%) vs 55 of 303 (18.2%); p = 0.1950 (`g2.md` TS-01-B) |
| L5 | What was SLA compliance from August 2026 to January 2026? | reporting; declined (`not_available`); `range_backwards`; no figures; **no verification line**; text is the R7 template: "That period ends before it starts: the question asks for 2026-08-01 to 2026-01-31. Please ask again with the earlier date first."; Period "2026-08-01 to 2026-01-31 (end before start)" |
| L6 | What was the incident rate in 2022? | reporting; declined; `range_outside_data`; no figures; no verification line; text states 2023-09-04 to 2026-08-30 and asks for 2022-01-01 to 2022-12-31 ("The data covers 2023-09-04 to 2026-08-30, and the question asks for 2022-01-01 to 2022-12-31, which falls outside it. Please ask about a period inside that range."); Period followed by "(outside the data)" |
| L7 | What was the incident rate since the app update? | reporting; declined; `period_not_supported`; no figures; no verification line; the R7 "not supported" template ("I can't tie that period to dates on the calendar. …Please ask again with calendar wording."); **no Period part** |
| L8 | Show examples of negative comments from last month | sentiment; answered; verified; Period 2026-07-01 to 2026-07-31 (regression) |
| L9 | What weekly request volume should we expect for the next 8 weeks? | forecast; answered; verified; unchanged behaviour (regression) |

## Rules

- A routing outcome (`split_required`, `multi_domain`, other) is a routing result (L-58), not a period
  result: one retake, counted in the caps, both runs recorded.
- A provider error (429, 503, degraded result with a model error in the logs) gets one retry.
- Not-met on L1 to L7, other than a routing outcome: stop asking; GATE D (owner decides rollback or keep).
- Not-met on L8 or L9: reported; the owner decides whether to continue.
- At most 3 extra owner-requested questions, each with its expectation appended here (dated) first.

## Notes written at plan time

- L4 and L8 read stored sentiment predictions on the cloud database. The expected L4 figures need
  7,521 of 7,521 predictions there. The cloud fingerprint was last read on 2026-11-11 (rows 7521,
  sha256 `a340b82d…e259f`, `docs/deploy-window-log.md`); it is not re-read in this session (the prompt
  has no such step). A mismatch on L4 would be traced to that first.
- Local checks before the deploy: integration suite 1127 passed, 0 skipped; predictions fingerprint
  7,521 rows, `a340b82d…e259f`, unchanged before and after.

## Extra question L10 (owner-decided 2026-12-14; assistant-drafted; appended after L1 to L9 and before it was asked)

L1 to L9 were all met (nine questions, 24 model calls, $0.015467). One extra question, owner-requested
(the first of the three the rules allow). Its expectation, written before it is asked:

| id | Question | Expected |
|---|---|---|
| L10 | How was sentiment in August? | sentiment; answered; verified; Period "2026-08-01 to 2026-08-30" followed by "(trimmed: the data covers 2023-09-04 to 2026-08-30)"; the answer contains exactly "The data covers 2023-09-04 to 2026-08-30, so this answer covers 2026-08-01 to 2026-08-30."; counts equal the pre-computed ones below |

Pre-computed counts (local database, fingerprint equal to the cloud one, 7,521 predictions, one stored
model version; the plan's fixed method, data dictionary section 6, sentiment rules 4 and 6, as in
`.local/d11b/expected_resolved.py`'s `comments` and `summary`; range 2026-08-01 to 2026-08-30, all
regions, comments with text): **173 comments, all 173 scored**: positive 99 (57.2%), neutral 31
(17.9%), negative 29 (16.8%), mixed 14 (8.1%); **1 flagged** (0.6%). The four counts sum to 173.

Caps after L10: 10 of 12 questions; calls 27 of 50 at most (3 for an answered question).
