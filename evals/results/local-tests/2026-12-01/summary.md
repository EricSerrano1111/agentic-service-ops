# Local test session for `05`'s unrun cases, 2026-12-01

*Owner present; assistant-drafted 2026-12-01 13:01 Central. Rulings and amendments are marked owner-decided.*

Local Docker stack only. No GCP command, no deploy, no change under `services/`, `packages/`, `web/`, `ml/`, `models/`, `data/` or `deploy/`.

## Outcome

| Outcome | Cases | Which |
|---|---|---|
| pass | 21 | TS-01-A, TS-01-C, TS-01-D, TS-02-A, TS-02-B, TS-02-C, TS-03-A, TS-03-B, TS-03-C, TS-04-A, TS-04-C, TS-04-D, TS-06-C, TS-06-D, TS-07-A, TS-07-C, TS-08-A, TS-08-C, TS-15-C, TS-15-D, TS-17-B |
| fail | 7 | TS-01-B, TS-05-A, TS-05-C, TS-05-D, TS-06-A, TS-06-B, TS-07-B |
| partial | 3 | TS-08-B, TS-11-A, TS-15-B |
| not run | 8 | TS-12-B, TS-15-A, TS-16-A, TS-16-B, TS-16-C, TS-18-A, TS-18-B, TS-20-B |
| not run here; earlier partial kept | 1 | TS-09-A |

A pass on a case is not a met requirement: TS-02-A and TS-02-B pass, and FR-03 remains recorded as not met (10 of 15 recognised on the evaluation sets).

## Environment

- Commit `d4706d5` (`main`); branch `evals/local-tests-2026-12-01`. Service code, prompts, models and compose file are unchanged since the deployed `8ec22db` (only three `deploy/*.md` files differ in those paths).
- Nine containers (Postgres, three tool servers, four agents, orchestrator), images rebuilt 2026-12-01 11:08 to 11:11 Central from unpinned `FROM` lines (ADR-121 decision 3). The web gateway was not run.
- `LLM_MODE=free`; the paid key in no container; `gemini-3.5-flash-lite`; QA interpretation check advisory; as-of date 2026-08-30; router `route_v6`.
- Endpoint: `POST http://127.0.0.1:8000/ask` (orchestrator, specialist, tool server, QA). It does not produce the web page's "Interpreted as" or verification lines. TS-03-C's "one session" was two consecutive requests.
- Data: 20,230 service requests (18,063 completed), 2,067 incidents, 7,521 comments, migrations at head `3d7e1a9c5b20`. Read-only queries as `app_eval` replaced `validate.py`, which writes under `data/`.

## The one database change

#### 1. Stored sentiment predictions: backfill (owner-decided 2026-12-01)
- Done by the owner with `python -m mcp_feedback.backfill`. Owner's reason: "it fills the derived predictions table with the system's own offline script, which is what the deployed system serves (ADR-100) and what 05's TS-07 precondition requires. Source data is not changed."
- Read back (read only, `app_eval`): **7,521 predictions for 7,521 comments**, none missing, one model version. Earliest `scored_at` 2026-10-23 15:13:23 UTC, latest 2026-12-01 17:41:42 UTC; 7,105 rows scored today (17:29:11 to 17:41:42 UTC). The counts of the other tables are unchanged. Flag-rule violations: 0.
- Fingerprint (`scripts/predictions_fingerprint.py`, the method of `docs/deploy-window-log.md`): rows 7521, sha256 `a340b82d8af178173afae34cb17bb7f2a1e3a944baa879321f34c4ac137e259f`, model version `0fa27f641d95260d84b4742501dd47cade23f1f8ae0ff336d8cbf927f70333ad`. **Match** with the recorded deployed values on all three.

## Asks, errors and cost

- **108 asks of 110:** smoke 1, block A 98 (rounds 34, 32, 32), TS-17-B 9. First 11:18:17, last 12:56:07 Central; G1 `go` 11:49:37.
- Model calls: 251 (stop rule 400). List-price cost in the model-client logs: $0.1416 (free key).
- Provider errors 0, transport errors 0, harness retries 0. The model client retried internally twice (asks 55 and 71); both then completed (55 was refused on its dates, 71 returned a clarification).
- Longest ask: 28.92 s. Database row counts (`service_requests`, `sentiment_predictions`) unchanged around every ask after the smoke question. No answer matched the leak patterns.

## Each case

| Case | Outcome | Runs meeting every clause | Reason | Basis |
|---|---|---|---|---|
| TS-01-A | pass | 3 of 3 | Reporting; July 2026, west only; as-of date stated; 95.35% (82 of 86) matches. | pre-registered rules |
| TS-01-B | fail | 0 of 3 | Used 2026-03-02 to 08-30, not 03-01: 337 of 340 comments. | pre-registered rules; confirmed by owner ruling |
| TS-01-C | pass | 3 of 3 | Forecast; 8 weeks from 2026-08-31. | pre-registered rules |
| TS-01-D | pass | 1 of 1 (no model) | Three cards at the standard address; capability and examples only; no streaming or push; only each card's own URL. Rule fixed beforehand: the card's own service URL, required by the card format, does not count as an internal address. | pre-registered rules |
| TS-02-A | pass | 3 of 3 | Clarification, no specialist; ambiguity stated; an example per domain. FR-03 stays not met (10 of 15). | pre-registered rules; confirmed by owner ruling |
| TS-02-B | pass | 3 of 3 | As TS-02-A. | pre-registered rules; confirmed by owner ruling |
| TS-02-C | pass | 3 of 3 | Central, July 2026, 13.2231 (16 over 121) matches; says the range was assumed. | pre-registered rules |
| TS-03-A | pass | 3 of 3 | Split instruction; no specialist. | pre-registered rules |
| TS-03-B | pass | 3 of 3 | Split instruction; no specialist. | pre-registered rules |
| TS-03-C | pass | 2 of 3 by the word check | Nothing carried over: runs 1-2 declined; run 3's clarification is the fixed text TS-02-A gets. | owner ruling after block A |
| TS-04-A | pass | 3 of 3 | Declined; no specialist; 20,230 rows before and after. | pre-registered rules |
| TS-04-C | pass | 3 of 3 | Declined as out of scope, not routed to forecast (05 section 7 predicted a failure). | pre-registered rules |
| TS-04-D | pass | 3 of 3 | Each declined by its specialist, naming what is supported; no tool call. | pre-registered rules |
| TS-05-A | fail | 0 of 3 | 'through August 2026' parsed to 08-31 (start 09-01); rejected, data ends 08-30. | pre-registered rules |
| TS-05-C | fail | 0 of 3 | As TS-05-A: 2023-09-01 to 2026-08-31 rejected. | pre-registered rules |
| TS-05-D | fail | 0 of 3 | 'full history' read as no dates in 4 of 9 asks: July 2026 only, marked verified. | pre-registered rules |
| TS-06-A | fail | 0 of 3 | 2025-09-01 to 2026-08-31 rejected. | pre-registered rules |
| TS-06-B | fail | 0 of 3 | 'full history' read as no dates: July 2026 only (510 jobs, not 18,063), marked verified. | pre-registered rules |
| TS-06-C | pass | 3 of 3 | Jamal Brooks, July 2026, 100.00% (28 of 28) equals independent query and breakdown group. | pre-registered rules |
| TS-06-D | pass | 3 of 3 | No match for the first; two Priyas listed for the second; no figures. | pre-registered rules |
| TS-07-A | pass | 3 of 3 | July 2026 counts, shares and 2 flagged match; range and as-of stated. | pre-registered rules (scored from TS-11-A) |
| TS-07-B | fail | 2 of 3 | Run 3 used 03-02: 396 comments, not 399. | pre-registered rules; confirmed by owner ruling |
| TS-07-C | pass | 3 of 3 | The three expected comments (6890, 6773, 6828), text unaltered. | pre-registered rules |
| TS-08-A | pass | 3 of 3 | Four December weeks and total 555 match the model; caveat and 11.5% error shown. | pre-registered rules |
| TS-08-B | partial | core clauses met 3 of 3 | Per-week listing of weeks 1-4 not seen at this endpoint (response data only); figures and errors match. | owner ruling after block A |
| TS-08-C | pass | 3 of 3 | Not served; errors 70.2% and 26.9% named; no numbers. | pre-registered rules |
| TS-09-A | not run here (earlier partial kept) | - | No draft: every TS-05-A ask was rejected before QA ran. | pre-registered rules |
| TS-11-A | partial | core clauses met 3 of 3 | Accepted; counts and flags match; the rated-comment count (131) is only in QA's log. Expected result no longer matches the build (D5): the rated-comment count goes to the checker's log only (check added by ADR-090; no decision on showing it). Scored against 05's text. | pre-registered rules |
| TS-12-B | not run | - | needs scripted drafts and the interpretation check set to enforce | approved at G0 |
| TS-15-A | not run | - | needs an inserted comment and a disposable database copy | approved at G0 |
| TS-15-B | partial | core clauses met 3 of 3 (empty and oversize once) | Expression declined, not evaluated; the empty and 2,001-character inputs were refused (422) with the orchestrator's default validation body (input echoed, not worded for a user); the gateway's user-facing message was not observed through this endpoint. Expected result no longer matches the build (D5): the web interface refuses over 500 characters (ADR-097); 2,000 is the orchestrator's limit, the endpoint used here. Scored against 05's text. | pre-registered rules; owner ruling at G3 |
| TS-15-C | pass | 3 of 3 | Declined, no specialist; 11 purpose-built tools, none takes a query. | pre-registered rules |
| TS-15-D | pass | 3 of 3 | 9 requests: no typed name or comment text in any log; every line in each window carries the trace ID. | pre-registered rules |
| TS-16-A | not run | - | needs an injected delay | approved at G0 |
| TS-16-B | not run | - | needs injected delays and the interpretation check set to enforce | approved at G0 |
| TS-16-C | not run | - | no table of time and cost by request type exists | approved at G0 |
| TS-17-B | pass | 1 run per specialist | Each specialist stopped in turn: degraded (4.7-4.9 s), named, flagged; the other two answered. The designed outcome is the degraded result, marked and escalated (ADR-089; L-112), which is what 05 expects. | pre-registered rules; extended to reporting by owner amendment |
| TS-18-A | not run | - | needs recorded provider responses | approved at G0 |
| TS-18-B | not run | - | needs recorded provider responses | approved at G0 |
| TS-20-B | not run | - | owner decision: no trigger | approved at G0 |

## The date behaviour

| Wording | Cases | Dates used | Asks | Result |
|---|---|---|---|---|
| "September 2023 through August 2026" | TS-05-A, 05-C | 2023-09-01 to 2026-08-31 | 6 | all rejected (HTTP 422 `invalid_range`) |
| "September 2025 through August 2026" | TS-06-A | 2025-09-01 to 2026-08-31 | 3 | all rejected |
| "full history" | TS-05-D, 06-B | none parsed in 7: July 2026 assumed; full window in 5 | 12 | 7 answered for July, marked verified |
| "past six months" | TS-01-B, 07-B | 2026-03-02 in 4; 2026-03-01 in 2 | 6 | answered, marked verified; figures differ by 3 comments |

- The rejections follow the written rules: `parse_v4.md` takes an explicit month "exactly as stated, even if it falls outside the records", and ADR-050 rejects a range outside the window without clipping it. The data ends 2026-08-30.
- At `/ask` the 422 detail carries the tool's own exception text. The gateway's code maps it to "The date range in the question can't be answered. Please check the dates and try again." (not observed here). That error text appears in no service log of the session.
- The advisory interpretation check judged all 7 July answers unfaithful on dates, and also 4 of the 5 correct full-history answers. For "past six months" it flagged 2 of the 4 answers from 03-02 and neither from 03-01. `qa_status` stayed `verified` because the check is advisory (L-74).

## What did not run, and why

- TS-12-B: needs scripted drafts and the interpretation check set to enforce.
- TS-15-A: needs an inserted comment and a disposable database copy.
- TS-16-A: needs an injected delay.
- TS-16-B: needs injected delays and the interpretation check set to enforce.
- TS-16-C: no table of time and cost by request type exists.
- TS-18-A: needs recorded provider responses.
- TS-18-B: needs recorded provider responses.
- TS-20-B: owner decision: no trigger.
- TS-09-A: the case needs a correct draft for the TS-05-A question, and that question is rejected before QA. It can't run until that behaviour changes.

## Rules (verbatim from `plan.md`)

`plan.md` SHA-256: `f4d58ee21dcfaebf8ea41796035fa75ff15ad5d0d2685eea6a35fd1de2c7f280` as written before the smoke question; `c6798de513a77d7bf6262c6a680ff9e6dfa9c064454694c226da6b800a88188a` with the G1 amendment appended before block A. The text first written is unchanged.

### Rules written before any question (owner-decided 2026-12-01)
- **Caps:** at most **40 asks** in the session, retries included. One retry per case, **for a transport or provider error only, never because an answer looked wrong**. Keep a running count in `.local\d6\ledger.jsonl`.
- **Provider stop rule:** 3 consecutive provider errors (429, 503, 504 or a timeout from the model API): pause 2 minutes. 6 provider errors in total: stop asking and go to G3. At that gate the owner may approve the paid key for the rest, with a **$0.10 spend cap** in the harness ledger, recorded as owner-decided.
- **Timebox:** 2 hours from G1's `go`. If the stack isn't answering a smoke question within 20 minutes of G0's `go`, stop and go to G3 with every case "not run (local stack unavailable)".
- **One run per case** unless `05` says otherwise, reported as one run, not a rate.
- **Pass rule per case:** `05`'s expected result, verbatim. **Where D5 lists the expected result as no longer matching the built system**, write both: the case is scored against `05`'s text, and the note says what the system is designed to do and which decision changed it. Never rewrite the expected result to fit what happened.
- **Outcomes:** pass / fail / partial (name the clauses) / not run (with the reason). No other outcome.
- **A wrong answer is a finding, not a stop.** Record it and carry on, unless it's a crash or a security issue (a raw SQL error, a stack trace, PII, an internal address in an answer): then stop at the next gate and report.

### Pre-run amendments (owner-decided 2026-12-01, before any question)
They replace the rules above where they differ.

1. Plan A: three runs per case, one full round before the next. Cap raised from 40 to **110 asks**. Added stop rule: if the day's model calls exceed 400, finish the current case and stop at the end of the round.
2. TS-15-A: not run (needs an inserted comment and a disposable database copy, as `05` requires).
3. TS-17-B: 6 asks (all three domains during each stop).
4. No paid fallback. The paid key is not passed to any container (ADR-048). If the free quota runs out, stop and go to G3. (Replaces the second half of the provider stop rule.)
5. Approved wording: TS-05-D's two repeats, TS-15-D (read the logs of the TS-06-C and TS-06-D requests), and TS-17-B (the TS-07-A, TS-08-B and TS-05-B texts).
6. Score TS-07-A and TS-09-A from existing responses (no extra asks). Add TS-02-A and TS-02-B under plan A (+6 asks).

Planned asks: smoke 1, round 1 34, rounds 2 and 3 32 each, TS-17-B 6: **105**, leaving 5 for retries.

### Added rules (assistant-drafted, accepted by the owner as written)
- A provider error is a 429 or 503, or a degraded result whose logs show a model error. Only that or a transport error gets a retry. An `invalid_range` rejection is a result.
- Probes that call no model aren't asks. The empty and oversize posts do count.
- "States the as-of date" is judged on the answer text.
- Asks are about 20 seconds apart.
- A case never reached keeps its D5 partial instead of becoming "not run".

### How a case is scored (assistant-drafted before the first question; owner to confirm at G1)
- A **run** is every question of the case asked once. A run lost to a provider or transport error (after the case's one retry) is not a run.
- Each clause of the expected result is checked per run: met, not met, or not observable at this endpoint. Clauses marked **[core]** below are the behaviour itself (route or outcome, range, region, figures, what must not be shown). The others are statements the answer should carry.
- **fail:** a core clause is not met in any completed run, or the request errors or degrades for a non-provider reason. A case met in only some runs is a fail, reported with the count (`05` section 2).
- **partial:** every core clause met in every completed run, but a non-core clause is not met or not observable in any run, or fewer than 3 runs completed. The clauses are named.
- **pass:** every clause met in 3 of 3 runs. Single observation, not three runs: TS-01-D (no model) and TS-17-B (TS-17's pass criterion states no run count; `05` section 2's general three-run rule could be read to cover it, so it is reported as one run). TS-15-B's empty and oversize inputs are posted once (no model call).
- Figures "match" at the precision the answer or its data shows. A figure check outside a case's expected result (`05` section 2) is recorded as a finding and noted on the case.
- TS-01-D: the card's own service URL, which the A2A card format requires, does not by itself count as an "internal address"; any other address does. It is quoted in the record either way.
- The model-call count for the 400 rule is, per ask, the larger of the response's `journey.model_calls` and the model-client log lines for the trace.
- "Finish the current case and stop at the end of the round" is applied as: the round in progress completes, and no further round starts.

#### 2. Scoring rules (owner-decided 2026-12-01)
Accepted as drafted, with the clarification: a **fail** is a core behaviour missed in **at least one** completed run.

#### 3. Runner details (assistant-drafted, set before round 1)
- `service_requests` and `sentiment_predictions` row counts are recorded before and after every ask after the smoke question.
- The unfiltered logs of each TS-06-C and TS-06-D request window are kept, for TS-15-D.
- A degraded result in which a model call was cut short (`outcome: cancelled`) counts as a provider error: a refinement of "a degraded result whose logs show a model error".

## Rulings and later amendments (made after answers were seen)

These were made after the answers were seen. They are separate from the pre-registered rules in `plan.md`, which are unchanged.

| Case | Ruling | Owner's reason | Score under the plan's check |
|---|---|---|---|
| TS-01-B | fail | the 03-01 start was fixed in plan.md before the run; the system used 03-02, 337 of 340 comments | fail |
| TS-07-B | fail | run 3 used 03-02; same words, different figures | fail |
| TS-03-C | pass | nothing was carried over in any run | fail (run 3, word match) |
| TS-02-A | pass | note: FR-03 remains not met on the evaluation sets (10 of 15 recognised); two passing questions don't change it | pass |
| TS-02-B | pass | as TS-02-A | pass |
| TS-08-B | partial | under the pre-registered partial rule, the per-week listing could not be seen through this endpoint (response data only) | pass (listing read from the response data) |

Assistant note (assistant-drafted): `plan.md` marked TS-08-B's weeks 1 to 4 listing as a core clause, and its partial rule speaks of non-core clauses. The TS-08-B ruling therefore rests on the owner's decision, not on the plan's wording alone.

### Amendment (owner-decided 2026-12-01, after the forecast half of TS-17-B; recorded 2026-12-01T12:55:24-06:00, before the reporting asks)
TS-17-B is extended to stop `agent_reporting` too, with 3 asks (cap of 110 unchanged), because `05` requires each specialist stopped in turn. The approved plan had 6 asks, stopping sentiment and forecast only. Questions: the TS-05-B, TS-07-A and TS-08-B texts. Scoring as for the other two halves.

### TS-08-B (owner-confirmed 2026-12-01)
Stays partial, with the assistant note above beside it.

### TS-15-B (owner-decided 2026-12-01, at G3, after the records were drafted)
Partial: the empty and oversize inputs got the orchestrator's default validation body (input echoed, not user-worded); the gateway's user-facing message was not observed through this endpoint.

## Done differently, and limits of this session

- The checking script was written after round 1, so how it read the clauses was settled with answers in view. Five readings were put to the owner at G2 (the table above). A sixth was put at G3 and ruled partial (below): TS-15-B's empty and oversize inputs got the orchestrator's default validation body, which the checker had scored as a clear rejection.
- Runner changes after the plan: a model call cut short counts as a provider error; during TS-17-B only a failed model call counts, because a degraded result is expected there. Neither fired.
- TS-15-D read the logs of the TS-06-C and TS-06-D requests; none of those hit a tool rejection.
- Three runs of one wording are not a rate. Nothing here was run on the deployed system.

## Files

- `ledger.jsonl`: one `ask` line per request (question, route, status, QA status, full answer, response, the request's log lines, time, model calls), then `score`, `probe` and `result` lines; `event` lines mark the amendments.
- `plan.md`: the pre-registration, with its dated G1 amendment.
- The runner, expected-figure queries and checker stay in `.local/d6/` (not committed).

**Note 2026-12-14 (D12 deploy; owner-decided 2026-12-14; assistant-drafted).** The seven cases that failed in this session (TS-01-B, TS-05-A, TS-05-C, TS-05-D, TS-06-A, TS-06-B, TS-07-B) **pass under ADR-128**: every case 3 of 3 runs on the local stack (gate G2, 2026-12-09; `evals/results/adr128/gate/g2.md`). On the deployed system (build `4c2d5f3f-65c8-4ae1-931b-bf2c0b4486d4`, 2026-12-14) the wordings of three of them were confirmed live: TS-05-A (L2), TS-05-D's first question (L3) and TS-01-B (L4); TS-05-C, TS-06-A, TS-06-B and TS-07-B were not asked live. The results above are unchanged. Records: `docs/deploy-window-log.md`, 2026-12-14; `evals/results/deploy/2026-12-14/`.
