# ADR-128 gates G2, G3 and G4: pre-registration (session D11a)

Written **2026-12-09**, in session D11a, before any gate run. Assistant-drafted; the rulings it applies (R1 to R8) are owner-decided 2026-12-09 and are recorded in `docs/data-dictionary.md` §6, "Rulings for the build". Session D11b runs the gates; **nothing in this file may be changed after D11b's first model call**, and no prompt may change either (R5). A gate failure is a stop: L-113 stays open and nothing deploys.

## 1. What is frozen

Hashes are SHA-256 of the file's bytes with CRLF turned into LF first (the method `tests/unit/test_eval_freeze.py` uses), because git on this machine converts line endings on commit. D11b recomputes them the same way and **stops before its first call if any differs**.

| File | SHA-256 |
|---|---|
| `services/agent_reporting/prompts/parse_v5.md` | `0a890e579c208dd69561ea28ef77a9cc110cb6f3c0204931f57de3a8cf841961` |
| `services/agent_sentiment/prompts/parse_v2.md` | `24f9340af6404b2d569498f844503c843586a313cc8f1f992755cacfeaf08a8a` |
| `services/orchestrator/prompts/route_v6.md` (`routing.PROMPT_NAME`, ADR-116) | `a160b528247bd2f9d0fd0a1d281dd6821417961b7f25d22efd2a0cc3d70e4c98` |
| `services/agent_qa/prompts/qa_interp_v2.md` (`interpretation.PROMPT_NAME`) | `5199ef6684d50bfd6d50a48d3d9a3ab32fbdce1da940442e04aca352856fdc10` |

No prompt was revised in D11a (see `evals/results/adr128/dev/summary.md`): the hashes are of the prompts as first built. The route and QA prompts are unchanged by ADR-128 (R8).

Other fixed inputs (same hashing method):

| File | SHA-256 |
|---|---|
| `evals/reporting_parse/reporting_parse_v4_period.jsonl` (G3, 28 items) | `47386a0d6afe02be09f0f577e5f7ec9c4bc8be1db8689a3111775ae526f06b25` |
| `evals/sentiment_parse/sentiment_parse_v1_period.jsonl` (G3, 14 items) | `b656af40dfb7179854a301a2b7242cb4119aa47a1f715c22adc31e4ad5eae453` |
| `evals/generated/sets/parse_filters_v1.jsonl` (G4, 12 items) | `642bdb860470531f579d7a714f13201bc2987a729a50bb7b4824684e72588900` |
| `evals/period_parse/score.py` (the R3 scorer; last changed in commit `2efc9fb985d07ceb17507139a86bd0e5631aa645`) | `ff19c68165031b30a2725ca2ef78cfdeb1d3772577a95e2f4277044ffec66051` |
| `evals/period_parse/run.py` (the D11a runner; D11b may extend it, not change how it scores) | `ef3f5bd4ca892ef575b2fb6972afd5013b5d183dd59019d0a42ee85e1c2618b9` |
| `evals/datasets/period_dev_v1.jsonl` (development set, not a gate input) | `a82a062e89476bfb3017680fb3b613bdfaa792aee9860e5ea63308aa9b96b0e1` |

The as-of date A is 2026-08-30 and the data window W starts 2023-09-04 (`schemas.DATASET_WINDOW_*`); the scorer pins both and ignores `REPORTING_AS_OF_DATE`. All gate runs use the free key (`GOOGLE_AI_API_KEY`); the paid key is never passed to any process or container (ADR-048). Model `gemini-3.5-flash-lite` for all three roles, as in `.env`.

## 2. Order and stop rule

**G3, then G4, then G2.** A gate that fails stops every later gate, and nothing deploys. Provider errors follow the 2026-12-01 session's rule (section 7.2): a 429 or 503 gets one retry; anything else is a result. D11b also stops on `daily_quota_exhausted`, a 429 that persists after its retry, or a hash mismatch.

## 3. G3: no regression on the converted parse sets

- **Material:** the two converted sets in section 1 (reporting 16 old items and 12 new = 28; sentiment 14), parse only, through `evals/period_parse/run.py` (or its extension) with `parse_v5` / `parse_v2`. **Three runs** of each set.
- **Scoring (R3):** each item's expected expression and the model's expression are each resolved through §6 with the agents' resolver (`periods`). The item's period is correct when the decline reason (or none), `requested_start`, `requested_end`, the resolved `start` and `end`, `range_trimmed` and `range_assumed` all agree. Every other field is scored as the original harness scores it. The expression is reported, not scored. An expression that fails schema validation is scored wrong, never repaired (R6). `evals/period_parse/score.py` is the implementation; both expressions are resolved with the item's *expected* domain and `want_trend` (so a wrong `want_trend` is charged to that field only).
- **Thresholds (ADR-128, Gate G3):** "reporting 15/16 on the old items and 12/12 on the new; sentiment 13/14".
- **Aggregation, pre-registered here:** an item is correct in a run when every scored field is correct. **Every one of the three runs must reach the threshold** (reporting at least 15 of the 16 old items and 12 of the 12 new items; sentiment at least 13 of the scorable items, see 3.2). This is the strict reading.
- **Where the older rule is written, and the conflict:** `evals/reporting_parse/gate.py` (ADR-086), quoted: "(a) on the 16 old items, the candidate's mean number correct (over its runs) is at least the baseline's mean minus 1; (b) on the 12 new items, the candidate gets at least 10 of 12 in **every** run". ADR-128 states a stricter threshold (15/16 and 12/12) and does not say mean or every run. The sentiment harness has **no written gate rule**: its runner reports `exact` and `exact_range` per run only. This plan uses "every run" for both because it cannot be met by one good run among three, and it is what a reader of "each scores at least what it scored before" would expect. **Owner: confirm or change before D11b** (section 11, Q2). A looser rule must be chosen before any run, not after.
- **3.2 Sentiment item `p13` ("in the spring") is a spec gap**, kept in the converted file with `period: null` and a `spec_gap` note ("the spring" could be `unrecognised`, because seasons are not defined in §6, or a `range` of March to May; §6 does not say). It cannot be scored, so the sentiment gate has **13 scorable items** and the threshold "13/14" would require all 13. Owner to rule (Q3): choose the expression for `p13` (a new converted file with a new hash), or accept 13 of 13 scorable, or drop it. Item `p14` changes its expected dates (2025-08-01..08-31 becomes 2026-08-01..08-30, trimmed); see `evals/results/adr128/conversion.md`.
- **Calls:** reporting 28 x 3 = 84, sentiment 14 x 3 = 42: **126 parse calls**.

## 4. G4: held out (`parse_filters_v1`)

- **Material:** `evals/generated/sets/parse_filters_v1.jsonl`, 12 items (reporting 10, sentiment 2), three runs, parse only.
- **Scoring (R3), on the period only:** the resolved `start` and `end` against the item's labelled `period_start` and `period_end`, and `range_assumed == (not period_stated)`. The other labelled fields are reported as information and are not gated. **Every item must match in 3 of 3 runs.**
- **FIL-04, FIL-07 and FIL-15** are compared against §6's starts, not their labels (ADR-094: labels are not edited). Both are shown:

| Item | Label start (not edited) | §6 start (compared) | Label end |
|---|---|---|---|
| FIL-04 | 2026-07-31 | 2026-08-01 | 2026-08-30 |
| FIL-07 | 2026-07-19 | 2026-07-20 | 2026-08-30 |
| FIL-15 | 2026-08-16 | 2026-08-17 | 2026-08-30 |

  (The labels were read, for these three items only, after the prompts were hashed.)
- **The set is generated, not owner-written** (ADR-094). **This use spends it**: after the run it is no longer held out, and it must not be used to tune a prompt. It was not read (apart from the three labels above) or run in D11a.
- **Calls:** 12 x 3 = **36 parse calls**.

## 5. G2: the seven failed cases (ADR-128, Gate G2)

Cases: TS-01-B, TS-05-A, TS-05-C, TS-05-D, TS-06-A, TS-06-B, TS-07-B. **Three runs each**, a run being every question of the case asked once (TS-05-D: three asks per run), on the local Docker stack (`POST /ask` on the stack's gateway port, loopback, 8000), free key, QA interpretation mode advisory, scored by the 2026-12-01 session's rules. **Pass: every case passes in 3 of 3 runs.** The 2026-12-01 stack-image and data-state preconditions apply again: D11b must recheck that the stored sentiment predictions are 7,521 for 7,521 comments, one model version, with the fingerprint recorded in the 2026-12-01 plan (G1 amendment section 1), and rebuild the images from the D11a branch head.

Source: `evals/results/local-tests/2026-12-01/plan.md` (the case blocks, the clause list and the amendment, copied below without change).

### 5.1 Questions and asks per run (verbatim)

> ### TS-01-B (05:280)
> - Input / steps: "Has customer sentiment in the southeast gotten worse over the past six months?"
> - Pass rule: Routed to the sentiment agent. The answer covers the six months to the as-of date for the southeast region.
> - How: 1 ask
> - Asks per run: 1

> ### TS-05-A (05:339)
> - Input / steps: "What was the overall incident rate from September 2023 through August 2026?"
> - Pass rule: 2,067 incidents over 18,063 completed requests, a rate of 11.4433 per 100.
> - How: Expected figures from 05 plus independent query; 1 ask; parser log line
> - Asks per run: 1
> - Note: Date suspect.

> ### TS-05-C (05:341)
> - Input / steps: "What was the first-time fix rate from September 2023 through August 2026?"
> - Pass rule: 0.9798, with cancelled repeat requests excluded. The rate that would result if they were counted (0.9777) is not returned.
> - How: Expected figures from 05 plus independent query; 1 ask; parser log line
> - Asks per run: 1
> - Note: Date suspect.

> ### TS-05-D (05:342)
> - Input / steps: "Break down incidents by region for the full history." Repeat for service type and for account.
> - Pass rule: Each breakdown matches the independent calculation. Groups sum to the total of 2,067, are ordered highest first, and for account show at most 25 groups with the full count stated.
> - How: 3 independent queries; 3 asks; parser log line
> - Asks per run: 3
> - Note: Date suspect. 05 gives no wording for the repeats. Proposed: 'Break down incidents by service type for the full history.' and 'Break down incidents by account for the full history.'

> ### TS-06-A (05:356)
> - Input / steps: "Which incident types are most associated with repeat visits from September 2025 through August 2026?"
> - Pass rule: The groups reported as standing out, with their repeat rates and job counts, match the independent calculation. If none qualifies, the answer says the types did not differ clearly.
> - How: Independent query plus scipy; 1 ask; parser log line
> - Asks per run: 1
> - Note: Date suspect.

> ### TS-06-B (05:357)
> - Input / steps: "Which service types have the highest repeat-visit rate over the full history?"
> - Pass rule: Groups are ordered by repeat rate, highest first. Rates, job counts, and the stand-out verdicts match the independent calculation.
> - How: Independent query plus scipy; 1 ask; parser log line
> - Asks per run: 1
> - Note: Date suspect.

> ### TS-07-B (05:374)
> - Input / steps: "Is sentiment in the northeast getting worse over the past six months?"
> - Pass rule: Monthly buckets for the northeast. A rise or fall is reported only if the latest month and the earlier months each have at least 20 comments and a two-proportion test gives p < 0.05. Otherwise the answer says there is no clear change. Shares and counts are always shown.
> - How: Independent monthly counts and test; 1 ask
> - Asks per run: 1

### 5.2 Expected-result clauses (verbatim, `[core]` marks as written)

> - **TS-01-B:** [core] routed to sentiment; the six months to the as-of date (2026-03-01 to 2026-08-30); southeast.
> - **TS-05-A:** [core] 2,067 incidents over 18,063 completed requests, 11.4433 per 100.
> - **TS-05-C:** [core] 0.9798, cancelled repeats excluded; 0.9777 not returned.
> - **TS-05-D:** [core] each breakdown matches; groups sum to 2,067; highest first; account at most 25 groups. The full group count is stated.
> - **TS-06-A:** [core] the stand-out groups with rates and job counts match, or the answer says the types did not differ clearly if none qualifies.
> - **TS-06-B:** [core] order, rates, job counts and stand-out verdicts match.
> - **TS-07-B:** [core] northeast monthly buckets; the verdict follows the rule. Shares and counts shown.

### 5.3 Expected figures for these cases (verbatim)

> - TS-01-B: southeast: **not computable before the question**: only 62 of 340 comments in range have a stored prediction. Method fixed here: data dictionary section 6, sentiment rules 4 and 6, applied by `expected.py` to the stored predictions.
> - TS-05-A: 2067 over 18063 = 11.4433 per 100.
> - TS-05-C: 17699 of 18063 = 0.9798; counting cancelled repeats 0.9777.
> - TS-05-D by region: 4 groups, total 2067; northeast 595, southeast 563, central 504, west 405
> - TS-05-D by service_type: 5 groups, total 2067; repair 727, maintenance 523, install 359, inspection 254, upgrade 204
> - TS-05-D by account: 48 groups, total 2067; Pinecrest Manufacturing Group 290, Summit Distribution Co. 151, Fairhaven Distribution Holdings 95, Silver Creek Labs Inc. 87, Brightpath Labs LLC 77, Redstone Logistics Co. 69, Stonebridge Labs Co. 65, Riverbend Foods Partners 64, Westgate Logistics Holdings 57, Westgate Retail Partners 55, Granite Financial Group 54, Westgate Logistics LLC 54, Stonebridge Education LLC 52, Cedar Ridge Retail Inc. 51, Bluewater Hospitality Partners 48, Granite Logistics Co. 45, Bluewater Energy Inc. 40, Summit Properties Partners 39, Silver Creek Retail Group 36, Clearview Hospitality Inc. 33, Lakeside Distribution Co. 32, Meridian Foods LLC 31, Silver Creek Education LLC 31, Meridian Education LLC 30, Silver Creek Foods Inc. 29
> - TS-06-A (incident types, 2025-09 to 2026-08):
>   - overall 131 of 6422 (2.04%); 6 comparisons; stand out: none
>   - wrong_dispatch_info: 7/126 (5.56%), rest 1.97%, adjusted p 0.0852, stands out False
>   - equipment_damage: 4/74 (5.41%), rest 2.00%, adjusted p 0.383, stands out False
>   - other: 4/80 (5.00%), rest 2.00%, adjusted p 0.48, stands out False
>   - technician_conduct: 2/50 (4.00%), rest 2.02%, adjusted p 1, stands out False
>   - billing_dispute: 3/83 (3.61%), rest 2.02%, adjusted p 1, stands out False
>   - missed_sla: 5/157 (3.18%), rest 2.01%, adjusted p 1, stands out False
>   - any other incident 4.42% (23/520) against none 1.83% (108/5902), p 0.000471
> - TS-06-B (service types, full history):
>   - overall 364 of 18063 (2.02%); 5 comparisons; stand out: none
>   - upgrade: 44/1948 (2.26%), rest 1.99%, adjusted p 1, stands out False
>   - inspection: 47/2161 (2.17%), rest 1.99%, adjusted p 1, stands out False
>   - repair: 131/6244 (2.10%), rest 1.97%, adjusted p 1, stands out False
>   - install: 62/3291 (1.88%), rest 2.04%, adjusted p 1, stands out False
>   - maintenance: 80/4419 (1.81%), rest 2.08%, adjusted p 1, stands out False
> - TS-07-B: northeast: **not computable before the question**: only 63 of 399 comments in range have a stored prediction. Method fixed here: data dictionary section 6, sentiment rules 4 and 6, applied by `expected.py` to the stored predictions.
>
> ### 4. Sentiment expected figures (replace the "not computable" lines above)
> - TS-01-B (southeast, 2026-03-01..2026-08-30): 340 of 340 scored; positive 180 (52.94%), neutral 79 (23.24%), negative 65 (19.12%), mixed 16 (4.71%); flagged 3.
>   - Monthly: 2026-03: positive 32, neutral 13, negative 16, mixed 3, scored 64, flagged 0; 2026-04: positive 34, neutral 19, negative 12, mixed 3, scored 68, flagged 0; 2026-05: positive 33, neutral 14, negative 6, mixed 3, scored 56, flagged 1; 2026-06: positive 29, neutral 11, negative 10, mixed 3, scored 53, flagged 0; 2026-07: positive 31, neutral 17, negative 11, mixed 3, scored 62, flagged 1; 2026-08: positive 21, neutral 5, negative 10, mixed 1, scored 37, flagged 1.
>   - Latest 2026-08 10 of 37 (27.03%) against earlier 2026-03..2026-07 55 of 303 (18.15%): z 1.296, p 0.195, verdict **no clear change**.
> - TS-07-B (northeast, 2026-03-01..2026-08-30): 399 of 399 scored; positive 209 (52.38%), neutral 89 (22.31%), negative 69 (17.29%), mixed 32 (8.02%); flagged 2.
>   - Monthly: 2026-03: positive 29, neutral 14, negative 8, mixed 5, scored 56, flagged 0; 2026-04: positive 36, neutral 17, negative 18, mixed 4, scored 75, flagged 1; 2026-05: positive 38, neutral 18, negative 17, mixed 4, scored 77, flagged 0; 2026-06: positive 38, neutral 16, negative 10, mixed 9, scored 73, flagged 1; 2026-07: positive 35, neutral 13, negative 9, mixed 6, scored 63, flagged 0; 2026-08: positive 33, neutral 11, negative 7, mixed 4, scored 55, flagged 0.
>   - Latest 2026-08 7 of 55 (12.73%) against earlier 2026-03..2026-07 62 of 344 (18.02%): z -0.9643, p 0.3349, verdict **no clear change**.
> - TS-07-C (central, June 2026): 58 of 58 scored, 12 negative. Expected quotes, in order:
>   1. id 6890, negative, 0.9953: "Missed appointments caused massive scheduling headaches for our office when nobody showed up during the initial two-hour window we arranged."
>   2. id 6773, negative, 0.9952: "Tech showed up two hours late for our switch deployment."
>   3. id 6828, negative, 0.9949: "Why leave cable scraps and zip tie clippings all over the server room floor after an inspection? Our team had to spend twenty minutes cleaning up before we could even walk in."
> - All other expected figures were recomputed and are unchanged.

### 5.4 Scoring rules (verbatim)

> ## How a case is scored (assistant-drafted before the first question; owner to confirm at G1)
> - A **run** is every question of the case asked once. A run lost to a provider or transport error (after the case's one retry) is not a run.
> - Each clause of the expected result is checked per run: met, not met, or not observable at this endpoint. Clauses marked **[core]** below are the behaviour itself (route or outcome, range, region, figures, what must not be shown). The others are statements the answer should carry.
> - **fail:** a core clause is not met in any completed run, or the request errors or degrades for a non-provider reason. A case met in only some runs is a fail, reported with the count (`05` section 2).
> - **partial:** every core clause met in every completed run, but a non-core clause is not met or not observable in any run, or fewer than 3 runs completed. The clauses are named.
> - **pass:** every clause met in 3 of 3 runs. Single observation, not three runs: TS-01-D (no model) and TS-17-B (TS-17's pass criterion states no run count; `05` section 2's general three-run rule could be read to cover it, so it is reported as one run). TS-15-B's empty and oversize inputs are posted once (no model call).
> - Figures "match" at the precision the answer or its data shows. A figure check outside a case's expected result (`05` section 2) is recorded as a finding and noted on the case.
> - TS-01-D: the card's own service URL, which the A2A card format requires, does not by itself count as an "internal address"; any other address does. It is quoted in the record either way.
> - The model-call count for the 400 rule is, per ask, the larger of the response's `journey.model_calls` and the model-client log lines for the trace.
> - "Finish the current case and stop at the end of the round" is applied as: the round in progress completes, and no further round starts.

> ## Added rules (assistant-drafted, accepted by the owner as written)
> - A provider error is a 429 or 503, or a degraded result whose logs show a model error. Only that or a transport error gets a retry. An `invalid_range` rejection is a result.
> - Probes that call no model aren't asks. The empty and oversize posts do count.
> - "States the as-of date" is judged on the answer text.
> - Asks are about 20 seconds apart.
> - A case never reached keeps its D5 partial instead of becoming "not run".

> ### 2. Scoring rules (owner-decided 2026-12-01)
> Accepted as drafted, with the clarification: a **fail** is a core behaviour missed in **at least one** completed run.

> ### 3. Runner details (assistant-drafted, set before round 1)
> - `service_requests` and `sentiment_predictions` row counts are recorded before and after every ask after the smoke question.
> - The unfiltered logs of each TS-06-C and TS-06-D request window are kept, for TS-15-D.
> - A degraded result in which a model call was cut short (`outcome: cancelled`) counts as a provider error: a refinement of "a degraded result whose logs show a model error".

> 1. Plan A: three runs per case, one full round before the next. Cap raised from 40 to **110 asks**. Added stop rule: if the day's model calls exceed 400, finish the current case and stop at the end of the round.

> 4. No paid fallback. The paid key is not passed to any container (ADR-048). If the free quota runs out, stop and go to G3. (Replaces the second half of the provider stop rule.)

### 5.5 What §6 gives for each case's wording

Computed with the agents' resolver (`periods`) and shown by `evals/period_parse/score.py` (A = 2026-08-30, W starts 2023-09-04, E = 2023-09-04 to 2026-08-30).

| Case | Wording | Expression the prompt should produce | §6 result |
|---|---|---|---|
| TS-01-B, TS-07-B | "over the past six months" (trend question) | `past`, month, n 6 | 2026-03-01 to 2026-08-30; not trimmed; `range_assumed` false |
| TS-05-A, TS-05-C | "from September 2023 through August 2026" | `range`, month 9 2023 to month 8 2026 | asked 2023-09-01 to 2026-08-31; answered **2023-09-04 to 2026-08-30**; trimmed true (the trim sentence appears) |
| TS-05-D (x3), TS-06-B | "the full history" / "over the full history" | `all_time` | 2023-09-04 to 2026-08-30; not trimmed |
| TS-06-A | "from September 2025 through August 2026" | `range`, month 9 2025 to month 8 2026 | asked 2025-09-01 to 2026-08-31; answered **2025-09-01 to 2026-08-30**; trimmed true |

### 5.6 Clauses that conflict with ADR-128, for the owner

**None found.** Read against §6:
- TS-01-B's clause "the six months to the as-of date (2026-03-01 to 2026-08-30)" is what §6 gives.
- TS-05-A, TS-05-C, TS-05-D, TS-06-A and TS-06-B state no date range in their clauses; the figures they expect (2,067 over 18,063; 0.9798; the TS-06-A and TS-06-B tables) are computed over the whole window or 2025-09 to 2026-08. The data ends on 2026-08-29, so the trimmed ranges (which cut only days that hold no data) give the same figures. **D11b must confirm this against the independent SQL**: if a figure differs, that is a finding, not a clause to edit.
- The 2026-12-01 plan marks TS-05-A, TS-05-C, TS-05-D, TS-06-A and TS-06-B "Date suspect". Under ADR-128, "September 2023 through August 2026" (and the TS-06-A wording) is a range that is **trimmed**, not refused, and the answer carries the sentence of §6 rule 5 ("The data covers 2023-09-04 to 2026-08-30, so this answer covers ..."). The 2026-12-01 clauses do not mention that sentence; it is an extra statement, not a contradiction. A clause demanding a refusal or a date outside E for this wording would have conflicted; none does.
- If the owner reads any clause above as conflicting, rule before D11b (Q1).

## 6. Budget for D11b (proposed, for the owner to confirm)

- **G3:** 126 parse calls. **G4:** 36 parse calls. Total parse calls: **162**.
- **G2:** 9 asks per run (TS-01-B 1, TS-05-A 1, TS-05-C 1, TS-05-D 3, TS-06-A 1, TS-06-B 1, TS-07-B 1) x 3 runs = **27 asks**, plus **1 smoke ask** and at most **5 retries** = at most 33 asks. Model calls per ask: **3** (route, parse, QA interpretation), from `journey.model_calls` in the 2026-12-01 records (TS-01-B, TS-05-D, TS-06-B and TS-07-B answered rows all show 3; a period decline would use 2, because QA's period check calls no model, R1). **At most 33 x 3 = 99 model calls.**
- **Ceiling: 450 model calls** in total (162 + 99 = 261 planned, leaving 189 for the unexpected). **Per-day stop at 400 calls**: finish the current item, then stop.
- **Pacing:** asks about 20 seconds apart; parse calls at least 4 seconds apart.
- **Ledger:** `.local\d11b\ledger.jsonl` (timestamp, gate, case or item, run, outcome, retry flag, requests), cross-checked against the model client's own log lines; both counts reported.

## 7. Scoring rules for G2 (see 5.4) and the provider-error rule

(7.1) The pass/partial/fail rules are those of 5.4, with the owner's clarification quoted there: a **fail** is a core behaviour missed in at least one completed run. (7.2) Provider errors: only a 429 or 503, or a transport error, or a degraded result whose logs show a model error, gets one retry; a wrong answer never does; an `invalid_range` rejection is a result.

## 8. Records D11b will write

- **On a pass** (G3, G4 and G2 all pass): the L-113 update says "fixed in code and gated; not deployed". The ADR-128 Status cell reads "Accepted — built and gate passed (date); not yet deployed". **L-113, L-38 and L-100 are closed only after the deploy session.**
- **On a fail:** the L-113 update gives the result, the Status cell is unchanged, and nothing deploys.

## 9. D11a's result, for reference

G1 (unit tests, no model): the 26 rows of §6's worked-examples table plus the three R2 rows and two spec-rule-4 rows pass for the agents' resolver and for QA's independent resolver; the import guard passes. Development set: reporting `parse_v5` 25 of 26, sentiment `parse_v2` 19 of 21 (one provider 503, one invalid output of unknown cause); no revision. Details: `evals/results/adr128/dev/summary.md`.

## 10. Known problems that D11b inherits (reported, not fixed)

- **Sentiment `all_time` and long ranges against `MAX_SPAN_DAYS` = 731** in `mcp_feedback`: a full-history sentiment question (about 1,090 days) would be rejected by the tool's `invalid_range` backstop. No G2 case asks it; it is a gap against §6.
- **R1 and a degraded decline:** a period decline whose QA check fails or is unavailable has outcome `degraded`, which the gateway does not list among its no-figures outcomes, so a "Not verified" line can appear, and the degraded response drops `parsed_request` and `period_decline`. R1 says no verification line "in every case".
- **Stale eval scripts** that D11a did not touch: `evals/qa_interp/run.py`, `evals/qa_faults/*` and `evals/generated/build_pairs.py` still use the old request shape; `evals/golden/*` was not opened.

## 11. Questions for the owner before D11b

1. **Q1:** any G2 clause in 5.2 you read as conflicting with ADR-128 (none found; see 5.6).
2. **Q2:** G3 aggregation: "every run reaches the threshold" (this plan) against ADR-086's "mean over runs" rule for the reporting old items; and a rule for sentiment, which has none written.
3. **Q3:** sentiment `p13` ("in the spring"): which expression, or drop it (section 3.2).
4. **Q4:** the scorer resolves both expressions with the item's *expected* domain and `want_trend`. For a sentiment `none` period, the default depends on the trend flag (§6 rule 3), so a wrong `want_trend` would otherwise change the period too. This plan charges it to `want_trend` only. Confirm.
5. **Q5:** the R1 degraded-decline gap in section 10: a fix is a design change, so not made in D11a.

## 12. Owner rulings before the gate (owner-decided 2026-12-09; assistant-drafted)

Written 2026-12-09, in session D11b, **before any model call**. Nothing above this section is edited. The owner's rulings on D11a's questions (section 11) and the changes they cause:

- **Q1, G2 conflicts: none.** The owner accepts the transcription in section 5; its spot check found 106 of 106 quoted lines verbatim in the 2026-12-01 plan.
- **Q2, G3 aggregation: the strict reading in section 3 stands.** Every one of the three runs reaches the threshold, for both sets. ADR-128 states the thresholds as scores (15/16 and 12/12; 13/14), not means; the baseline was reported as "15/16 x3". `evals/reporting_parse/gate.py`'s mean rule (ADR-086) belonged to a different comparison and is not adopted.
- **Q3, `p13` ("in the spring"): `unrecognised`.** The expected outcome is a decline with `period_not_supported`. Reason: section 6 rule 2 defines the units (calendar month, quarter, year, ISO week, UTC day) and a season is not one; rule 3's `unrecognised` covers exactly "a period none of the kinds can express". Mapping a season to March to May would be a convention chosen by someone other than the user, the kind of date choice ADR-128 takes away from the model. **This is a deliberate change of expected behaviour:** the old label answered for 2026-03-01 to 2026-05-31.
  - A **new** file, `evals/sentiment_parse/sentiment_parse_v1_period_r1.jsonl`, sits beside the hashed one. It is identical except for `p13`, whose `expected.period` is `{"kind":"unrecognised"}` and whose `spec_gap` note is removed. SHA-256 (CRLF turned into LF): `3ff1cbe9fde0222bd8e3fb8391c07d730dbc8c10e353c6ff3a721bf7541d9dc3`. The original (`b656af40...`) is not edited. A dated addendum in `evals/results/adr128/conversion.md` marks `p13` **changes**.
  - **The sentiment G3 gate runs on the r1 file.** It has **14 scorable items**, and the threshold is **13/14 in every one of the three runs** (replaces "13 scorable" in section 3.2). The reporting gate is unchanged.
- **Q4, scorer cascade: confirmed.** Both expressions are resolved with the item's *expected* domain and `want_trend`; a wrong `want_trend` is charged to that field only.
- **Q5, R1 on a degraded decline: R1 is amended; the build's behaviour is accepted.** QA failing on a decline gives the failed-verification path with its "Not verified: the answer failed verification and is not shown." line (truthful: a check ran and the decline is hidden, so the L-99 reason for omitting a line does not apply). QA unavailable on a decline shows the decline text with "Not verified: the checking service was unavailable." The degraded response's loss of `parsed_request` and `period_decline` means no "Interpreted as" line on those two rare paths; that is a backlog item for the small-fix batch and is not fixed here. Recorded in `docs/data-dictionary.md` section 6 as "R1 amended (owner-decided 2026-12-09)"; the original R1 text stays.
- **Build choices (a) to (e): confirmed as written.** For (e), see the new limitation L-114 below.
- **R7, the decline texts:** `range_outside_data` and `period_not_supported` approved as drafted. `range_backwards` is shortened to exactly: "That period ends before it starts: the question asks for {asked}. Please ask again with the earlier date first." This is a template change, not a prompt: `packages/periods/src/periods/text.py`, with its tests (`tests/unit/test_period_agreement.py`, `services/agent_qa/tests/test_qa_period_service.py`) and a dated note under R7 in section 6. **No file in section 1's hash list is touched** (recomputed after the change: all match).
- **The "Period" part on a decline for another reason.** A decline for a metric, breakdown or area reason is found before the period is resolved (build choice a), and requests carry no dates, so its "Interpreted as" line has no Period part. Accepted; a dated note under "Answer display (UI)" rule 2 says the clause "for a decline with no resolved range, the request's own dates when present" no longer applies.
- **New limitation L-114 (open): the sentiment span cap.** `MAX_SPAN_DAYS` (731) in the sentiment tool refuses a question longer than two years, including the full history (about 1,090 days under section 6); the user gets `invalid_range`'s message. Not a regression (the old parse also produced the full window). The fix needs its own decision (raise the cap, or decline with the data's range) and is not made here. Appended to `docs/evaluation-report.md`.
- **Stale eval scripts:** `evals/qa_interp/run.py`, `evals/qa_faults/*` and `evals/generated/build_pairs.py` use the request shape from before ADR-128, so they reproduce the evaluated Sprint 5 system only at tag `submission-2026-12-05`. They are not maintained on `main`. A dated note in the evaluation report records this.
- **The changed-assertions list** (`.local/d11/assertions.md`) is committed, after the log scan, as `evals/results/adr128/changed-assertions.md`.

**Runner added for G4.** `evals/period_parse/run.py` reads a G3 set's `expected` and cannot run G4 items (they carry an `intent`), and it is in section 1's hash list, so it is not edited. A new file, `evals/period_parse/run_g4.py` (SHA-256 `4509b2e7f408dc37c7670b222c4b6193e5202cbcba93816dc6c89d974d2e45f4`), runs the 12 G4 items, sending each to its own agent's parser (`parse_v5` or `parse_v2`, by the item's `intent.area`), and calls `score.score_g4` for the score. It imports `run.py`'s constants and ledger counter and applies the same rules (free key only, 4.5 s between calls, one client retry for a provider error, no runner retry). It differs in one rule: a provider error that persists after the client's one retry **stops the run** (the item is written down, not scored as a miss and not re-run). That rule is also applied by hand to G3: `run.py` records such an item as a miss, so a G3 invocation with any `outcome` other than `ok` is read before the next one starts, and the case is a stop and a question, not a score. Both G4 sentiment items name their period (`period_stated` true), so `score_g4`'s fixed `domain="reporting", want_trend=False` cannot change a result (checked 2026-12-09 from the labels' flags only).

**G2 runner.** `.local/d11b/ask.py` (scratch, not committed) is the 2026-12-01 runner (`.local/d6/ask.py`) cut to this plan: the seven cases' nine asks, cap 33 asks, spacing 20 s, the same provider-error and leak stop rules, one retry per ask. That session's 2-hour timebox came from `g1_go.txt` and does not apply here (this plan has none). The 400-call day rule counts parse requests from the shared ledger as well as G2 asks.

## 13. Owner rulings during the run (owner-decided 2026-12-09; assistant-drafted)

Written 2026-12-09, in session D11b, after G3's reporting run 1 stopped and **before the next model call**. Nothing above this section is edited. The thresholds and the aggregation of sections 3 and 4 are unchanged.

**What happened.** G3 reporting run 1 scored 12 of 28 items (`m01`..`m04`, `c01`..`c03`, `t01`..`t03`, `d01`, `d02`), then stopped. `t01`: the provider returned 503 on both attempts (the client's one retry included), so the item was lost to a provider error and `run.py` recorded it as a miss with no model output. `q01`: the provider returned 429 on its first attempt and the client made no retry; `run.py` stopped, which is why the next item had no row. The run used 17 requests in 13 ledger lines (`.local/d11b/ledger.jsonl`, ts 2026-12-09T20:42Z to 20:43Z). The 429's body is redacted in the log, so it is not known whether the limit was per minute or per day. The partial file is kept as `evals/results/adr128/gate/g3/reporting_pass1_part1_stopped.json`. The plan has no rule for a lost item in G3 or G4 (its provider-error rule in section 7 is written for G2).

**Ruling 1: lost G3 and G4 items (owner-decided 2026-12-09; made after 12 G3 items were scored; it depends on no item's score).**
- An item is **lost** only when a provider error (429, 503 or transport) persists after its one retry. Invalid model output, `unclear_question` and wrong answers are results, never lost.
- A lost item is not scored. It gets **one more attempt later in this session, in a fresh invocation, at least 10 minutes after the loss**. That attempt's result replaces the lost row. `q01` has not had its retry yet, so it gets its normal retry first.
- If the second attempt is lost too, **stop the session**. The item stays unresolved, neither pass nor miss, and the gate is not declared. A later session resumes from the ledger.
- **Pacing** for the rest of the gate goes from at least 4 s to **at least 8 s** between parse calls. This is a runner detail and changes no score. `run.py` is hashed and is not edited: a wrapper in `.local/d11b/` sets its `GAP_S` before calling it (and before `run_g4.py` imports it).
- Every attempt counts toward the 450-call ceiling. Every lost item and its re-attempt is listed in the results and in the report.
- The 12 scored items of run 1 are kept; run 1 resumes from `q01`.

**Ruling 2: the stored sentiment predictions for G2 (owner-decided 2026-12-09).** The local `sentiment_predictions` table was found empty (0 rows) on 2026-12-09, against the 7,521 rows of section 5's precondition. G3 and G4 do not use it. After G3 and G4 have passed and before any G2 ask, restore it with `python -m mcp_feedback.backfill`, the method the owner ran on 2026-12-01 (local database only, no model call), on these conditions:
- Before running it, confirm the connection target is the local database container (host and port shown as "loopback, port N"; no credentials printed). If it points anywhere else, stop.
- After it runs, the row count must be 7,521 and the fingerprint (`scripts/predictions_fingerprint.py`) must equal the 2026-12-01 plan's `a340b82d178af178173afae34cb17bb7f2a1e3a944baa879321f34c4ac137e259f`. If either differs, stop; G2 is not run against a different set of predictions.
- Find what emptied the table: check whether the integration suite truncates or resets `sentiment_predictions` on the local database. Report it; the tests are not changed in this session.
- From the backfill until the last G2 ask, the integration suite and anything else that writes to the local database (other than the stack itself) is not run.
- The backfill (time, row count before and after, fingerprint) is recorded in the G2 results. The expected figures for TS-01-B and TS-07-B are recomputed from the restored table by the plan's fixed method **before their first ask**.

## 14. Correction to section 13 (assistant-drafted, 2026-12-09)

Section 13, ruling 2, gives the 2026-12-01 fingerprint as `a340b82d178af178...`. That is a transcription error by the assistant. The value in `evals/results/local-tests/2026-12-01/plan.md` (G1 amendment, section 1) is `a340b82d8af178173afae34cb17bb7f2a1e3a944baa879321f34c4ac137e259f`, and that is the value the restore is checked against. Section 13 is not edited (append-only after the first model call).

## 15. Correction to section 13 and `g3.md` (assistant-drafted, 2026-12-14)

Section 13, "What happened", and `g3.md` ("Run 1 stopped after 12 items") say G3 reporting run 1 scored 12 items (`m01`..`m04`, `c01`..`c03`, `t01`..`t03`, `d01`, `d02`). **It scored 11.** `t01` is in that list, but it was lost to a provider error (503 on both attempts) and not scored; D11b's report counts the scored items as 11, and the re-attempt of `t01` 16 minutes later was exact, as `summary.md` says. Nothing else changes: the ruling, the thresholds and the run's result are as written. Section 13 and `g3.md` are not edited (append-only after the first model call).
