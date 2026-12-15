# D15 session plan: deploy ADR-130 and the small-fix batch, warm, with a screen-share demo (assistant-drafted 2026-12-15; written before any live question)

Deploy target: `main` HEAD `fc6f7d32cbcdf248af9a6ef9ba37de09f2dd3521` (PR #117 merged). Deployed now: commit `41a511b1403eec2d3fc9f6b861a1b9892f7dd0a4` (D12).
Owner session (ADR-110, ADR-122, ADR-127). The owner runs every command that changes GCP state, at `!`. The assistant runs reads only.
Contents: PR #116 (ADR-130: `qa_interp_v4c`, legend, chip relabel) and PR #117 (L-108, L-109, L-110, singular counts, "Interpreted as" on degraded period declines, `robots.txt`, Next.js 16.4.5).

## Caps (live questions)

14 questions, 55 model calls, $0.10 at list price. Counted in `.local/d15/ledger.jsonl` (one line per question). Model calls per
ask, from D12: 3 for an answered question (route, parse, QA interpretation); a period decline uses 2. M1 to M10 are about
6 x 3 + 3 x 2 + (1 or 2 or 3 for M10) = 25 to 27 calls, so a retake or two fits. `verify.py` and the pipeline's `verify` step make their own
calls: outside the caps, listed in the ledger. The screen-share demo's questions are outside the caps (the gateway's caps bound them).

A = 2026-08-30 (as-of). E = 2023-09-04 to 2026-08-30 (effective window).

## Live questions (each asked once, typed exactly as written)

Expected figures are D12's (`evals/results/deploy/2026-12-14/plan.md` and `summary.md`; same questions, same data, fingerprint
7,521 rows `a340b82d...e259f` read locally today and equal to D12's).

| id | Question | Expected |
|---|---|---|
| M1 | What was SLA compliance in the Northeast last month? | as D12 L1: reporting; answered; verified; 141 of 160, 88.13%; Period 2026-07-01 to 2026-07-31; no trim marker, no trim sentence |
| M2 | What was the overall incident rate from September 2023 through August 2026? | as D12 L2: reporting; answered; verified; 2,067 incidents over 18,063 completed requests, 11.4433 per 100; trim sentence exactly "The data covers 2023-09-04 to 2026-08-30, so this answer covers 2023-09-04 to 2026-08-30."; Period followed by "(trimmed: the data covers 2023-09-04 to 2026-08-30)" |
| M3 | Break down incidents by region for the full history. | as D12 L3: reporting; answered; verified; Period 2023-09-04 to 2026-08-30; not "(assumed...)"; no trim marker; northeast 595, southeast 563, central 504, west 405 (sum 2,067) |
| M4 | Has customer sentiment in the southeast gotten worse over the past six months? | as D12 L4: sentiment; answered; verified; Period 2026-03-01 to 2026-08-30; 340 comments: positive 180 (52.9%), neutral 79 (23.2%), negative 65 (19.1%), mixed 16 (4.7%); 3 flagged; trend: no clear change; 2026-08: 10 of 37 negative (27.0%) vs 55 of 303 (18.2%); p = 0.1950 |
| M5 | How was sentiment in August? | as D12 L10: sentiment; answered; verified; Period "2026-08-01 to 2026-08-30" followed by "(trimmed: the data covers 2023-09-04 to 2026-08-30)"; exact sentence "The data covers 2023-09-04 to 2026-08-30, so this answer covers 2026-08-01 to 2026-08-30."; 173 comments: positive 99 (57.2%), neutral 31 (17.9%), negative 29 (16.8%), mixed 14 (8.1%); **the flagged sentence reads "1 comment (0.6%) is low-confidence and flagged for review"** (F4; D12 read "1 comments ... are") |
| M6 | What was SLA compliance from August 2026 to January 2026? | as D12 L5: reporting; declined (`not_available`); `range_backwards`; no figures; no verification line; text "That period ends before it starts: the question asks for 2026-08-01 to 2026-01-31. Please ask again with the earlier date first."; Period "2026-08-01 to 2026-01-31 (end before start)" |
| M7 | What was the incident rate in 2022? | as D12 L6: reporting; declined; `range_outside_data`; no figures; no verification line; "The data covers 2023-09-04 to 2026-08-30, and the question asks for 2022-01-01 to 2022-12-31, which falls outside it. Please ask about a period inside that range."; Period followed by "(outside the data)" |
| M8 | What was the incident rate since the app update? | as D12 L7: reporting; declined; `period_not_supported`; no figures; no verification line; the "not supported" template ("I can't tie that period to dates on the calendar. ...Please ask again with calendar wording."); no Period part |
| M9 | What weekly request volume should we expect for the next 8 weeks? | as D12 L9: forecast; answered; verified; 8-week forecast; unchanged behaviour |
| M10 | What was technician utilization last month? | if routed to reporting: declined, with the "Interpreted as" line reading "Measure: not recognised" and no "measure" twice (F2). If routed out of scope, F2 is not reached: recorded as **not reached, not a failure** |

Also expected on every answered question (M1 to M5, M9):
- the interpretation chip reads "Interpretation check (advisory): <word>";
- the legend appears directly under the chips with the text of data dictionary section 6 rule 10 (its latest note, 2026-12-14, "amended again": the "Interpretation check" bullet says that for questions about past figures or customer feedback it doesn't judge the period; the rest as the first legend note). The exact string is read from the shipped code (`web/app/lib/journey.mjs`) and compared with the owner's paste.

## The point of ADR-130 (recorded per question, not a stop)

On M2 to M5 the chip should read "faithful". The actual `faithful` and `differs_in` are recorded for each. A "not faithful" is
reported with its `differs_in`; the check is advisory, so it is not a deploy failure. **A `dates` in `differs_in` on any reporting or
sentiment answer is a finding** (v4c must never emit it). D12 (v2) flagged `["dates"]` on L2, L3, L4 and L10.

## Rules

- A routing outcome (`split_required`, `multi_domain`, other) is a routing result (L-58), not one of this deploy's: one retake, counted in the caps, both runs recorded.
- A provider error (429, 503, degraded result with a model error in the logs) gets one retry.
- Not-met on M1 to M8, other than a routing outcome or the advisory chip: stop asking; GATE D (owner decides rollback or keep).
- Not-met on M9 or M10: reported; the owner decides whether to continue.
- Up to 4 extra questions at the owner's request, each with its expectation appended here (dated) before it is asked.
- The first answer should take under 10 s (RUNBOOK_DEMO H4). Over that means an instance is not warm: re-read H3 before continuing.

## Not testable live (recorded as such)

F1 (a non-JSON reply), F3 (enforce mode only) and F5 (a degraded period decline). Their evidence is PR #117's tests.

## Notes written at plan time

- The warm period is at most 4 hours from the first raise call (about $2.50 at ADR-122's $0.6156 an hour); `ops-db` at most 6 hours from its start command.
- Local checks before any GCP step: integration suite 1127 passed, 0 skipped (`REQUIRE_INTEGRATION_DB=1`); predictions fingerprint 7,521 rows, `a340b82d...e259f`, equal before and after; `git status` clean.
