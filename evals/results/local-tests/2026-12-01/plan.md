# D6: local test session for `05`'s unrun cases (pre-registration)

Written **2026-12-01T11:18:10-06:00** (Central), before the first question. HEAD `d4706d5b0d1d8edbe01f5e181180628f42684b60`, branch `evals/local-tests-2026-12-01`.

## Rules written before any question (owner-decided 2026-12-01)
- **Caps:** at most **40 asks** in the session, retries included. One retry per case, **for a transport or provider error only, never because an answer looked wrong**. Keep a running count in `.local\d6\ledger.jsonl`.
- **Provider stop rule:** 3 consecutive provider errors (429, 503, 504 or a timeout from the model API): pause 2 minutes. 6 provider errors in total: stop asking and go to G3. At that gate the owner may approve the paid key for the rest, with a **$0.10 spend cap** in the harness ledger, recorded as owner-decided.
- **Timebox:** 2 hours from G1's `go`. If the stack isn't answering a smoke question within 20 minutes of G0's `go`, stop and go to G3 with every case "not run (local stack unavailable)".
- **One run per case** unless `05` says otherwise, reported as one run, not a rate.
- **Pass rule per case:** `05`'s expected result, verbatim. **Where D5 lists the expected result as no longer matching the built system**, write both: the case is scored against `05`'s text, and the note says what the system is designed to do and which decision changed it. Never rewrite the expected result to fit what happened.
- **Outcomes:** pass / fail / partial (name the clauses) / not run (with the reason). No other outcome.
- **A wrong answer is a finding, not a stop.** Record it and carry on, unless it's a crash or a security issue (a raw SQL error, a stack trace, PII, an internal address in an answer): then stop at the next gate and report.

## Pre-run amendments (owner-decided 2026-12-01, before any question)
They replace the rules above where they differ.

1. Plan A: three runs per case, one full round before the next. Cap raised from 40 to **110 asks**. Added stop rule: if the day's model calls exceed 400, finish the current case and stop at the end of the round.
2. TS-15-A: not run (needs an inserted comment and a disposable database copy, as `05` requires).
3. TS-17-B: 6 asks (all three domains during each stop).
4. No paid fallback. The paid key is not passed to any container (ADR-048). If the free quota runs out, stop and go to G3. (Replaces the second half of the provider stop rule.)
5. Approved wording: TS-05-D's two repeats, TS-15-D (read the logs of the TS-06-C and TS-06-D requests), and TS-17-B (the TS-07-A, TS-08-B and TS-05-B texts).
6. Score TS-07-A and TS-09-A from existing responses (no extra asks). Add TS-02-A and TS-02-B under plan A (+6 asks).

Planned asks: smoke 1, round 1 34, rounds 2 and 3 32 each, TS-17-B 6: **105**, leaving 5 for retries.

## Added rules (assistant-drafted, accepted by the owner as written)
- A provider error is a 429 or 503, or a degraded result whose logs show a model error. Only that or a transport error gets a retry. An `invalid_range` rejection is a result.
- Probes that call no model aren't asks. The empty and oversize posts do count.
- "States the as-of date" is judged on the answer text.
- Asks are about 20 seconds apart.
- A case never reached keeps its D5 partial instead of becoming "not run".

## How a case is scored (assistant-drafted before the first question; owner to confirm at G1)
- A **run** is every question of the case asked once. A run lost to a provider or transport error (after the case's one retry) is not a run.
- Each clause of the expected result is checked per run: met, not met, or not observable at this endpoint. Clauses marked **[core]** below are the behaviour itself (route or outcome, range, region, figures, what must not be shown). The others are statements the answer should carry.
- **fail:** a core clause is not met in any completed run, or the request errors or degrades for a non-provider reason. A case met in only some runs is a fail, reported with the count (`05` section 2).
- **partial:** every core clause met in every completed run, but a non-core clause is not met or not observable in any run, or fewer than 3 runs completed. The clauses are named.
- **pass:** every clause met in 3 of 3 runs. Single observation, not three runs: TS-01-D (no model) and TS-17-B (TS-17's pass criterion states no run count; `05` section 2's general three-run rule could be read to cover it, so it is reported as one run). TS-15-B's empty and oversize inputs are posted once (no model call).
- Figures "match" at the precision the answer or its data shows. A figure check outside a case's expected result (`05` section 2) is recorded as a finding and noted on the case.
- TS-01-D: the card's own service URL, which the A2A card format requires, does not by itself count as an "internal address"; any other address does. It is quoted in the record either way.
- The model-call count for the 400 rule is, per ask, the larger of the response's `journey.model_calls` and the model-client log lines for the trace.
- "Finish the current case and stop at the end of the round" is applied as: the round in progress completes, and no further round starts.

## Environment
- Local Docker stack, nine containers (no web gateway). Endpoint: `POST http://127.0.0.1:8000/ask`, body `{"question": ...}`.
- Images rebuilt today (2026-12-01) from `d4706d5` (same service code as the deployed `8ec22db`). Application images are built from unpinned `FROM` lines (ADR-121 decision 3), so local base images may differ from the deployed ones.
- Images (repository, ID, created):
  - agentic-service-ops-agent_forecast	1e5ab65b6a06	2026-12-01 11:08:53 -0600 CST
  - agentic-service-ops-agent_qa	efbc8931fccb	2026-12-01 11:09:27 -0600 CST
  - agentic-service-ops-agent_reporting	d162ab2f390a	2026-12-01 11:08:51 -0600 CST
  - agentic-service-ops-agent_sentiment	3990db458491	2026-12-01 11:08:54 -0600 CST
  - agentic-service-ops-gateway	ef2ef7ea9ac8	2026-10-28 17:32:23 -0500 CDT
  - agentic-service-ops-mcp_feedback	773f2da047f7	2026-12-01 11:11:04 -0600 CST
  - agentic-service-ops-mcp_incidents	80586b734bb1	2026-12-01 11:08:50 -0600 CST
  - agentic-service-ops-mcp_volume	358d526a91a7	2026-12-01 11:09:21 -0600 CST
  - agentic-service-ops-orchestrator	c27984b30de2	2026-12-01 11:08:23 -0600 CST
  - postgres	1a6ab3f5345e	2026-09-18 19:36:54 -0500 CDT
- Checked at 11:17 Central: all nine services healthy. Migrations: `3d7e1a9c5b20`, the head.
- `LLM_MODE=free` in the orchestrator and the four agents; the free key is set there, the paid key is unset in every container; the three tool servers hold no model key. QA interpretation mode advisory. As-of date: the default (2026-08-30). Per-request cost cap in the orchestrator: $0.50 (from `.env`; the default is $0.02). Model: `gemini-3.5-flash-lite` for all three roles (`.env`).
- Database check: read-only queries as `app_eval` in place of the repo's `validate.py`, which writes under `data/`.
- **Found before the first question:** only 416 of 7,521 comments have a stored prediction (latest `scored_at` 2026-10-23). `05`'s TS-07 precondition ("Every comment has a stored prediction") does not hold, and the local sentiment server scores a missing comment on arrival and inserts the prediction. July 2026 is complete (212 of 212); March to August 2026 is not. The owner's decision is recorded below, before block A.

## Data state before the first question (read-only)
- Row counts: {'accounts': 50, 'locations': 197, 'technicians': 32, 'service_requests': 20230, 'archived_requests': 18063, 'incidents': 2067, 'service_feedback': 7521, 'sentiment_predictions': 416, 'sentiment_labels': 7521}
- Completed 18063, cancelled 2056.
- Date ranges (UTC): {'scheduled': ['2023-09-04 12:15:00', '2026-08-29 19:30:00'], 'completed_at': ['2023-09-04 13:53:39.587271', '2026-08-29 22:25:02.154400'], 'incident_reported': ['2023-09-05 16:14:00', '2026-08-29 20:47:00'], 'feedback_submitted': ['2023-09-04 21:41:00', '2026-08-30 21:11:00']}
- Stored predictions by model version: [{'model_version': '0fa27f641d95260d84b4742501dd47cade23f1f8ae0ff336d8cbf927f70333ad', 'n': 416, 'last_scored': '2026-10-23 15:13:51.560348+00:00'}]; matching the committed manifest: `0fa27f641d95260d`; flag-rule violations: 0.
- Forecast parameter files match the manifest's hashes: True.

## Expected figures (independent read-only SQL as `app_eval`; forecasts from the stored model parameters)
Written from data dictionary section 6; no tool, agent or QA code imported. Script and full output: `.local\d6\expected.py`, `expected.json`.

- TS-01-A: west SLA, July 2026: 82 of 86 = 95.35%.
- TS-01-B: southeast: **not computable before the question**: only 62 of 340 comments in range have a stored prediction. Method fixed here: data dictionary section 6, sentiment rules 4 and 6, applied by `expected.py` to the stored predictions.
- TS-02-C: central incident rate, July 2026: 16 over 121 = 13.2231 per 100.
- TS-05-A: 2067 over 18063 = 11.4433 per 100.
- TS-05-B (used in TS-17-B): west, July 2026: 82 of 86 = 95.35%.
- TS-05-C: 17699 of 18063 = 0.9798; counting cancelled repeats 0.9777.
- TS-05-D by region: 4 groups, total 2067; northeast 595, southeast 563, central 504, west 405
- TS-05-D by service_type: 5 groups, total 2067; repair 727, maintenance 523, install 359, inspection 254, upgrade 204
- TS-05-D by account: 48 groups, total 2067; Pinecrest Manufacturing Group 290, Summit Distribution Co. 151, Fairhaven Distribution Holdings 95, Silver Creek Labs Inc. 87, Brightpath Labs LLC 77, Redstone Logistics Co. 69, Stonebridge Labs Co. 65, Riverbend Foods Partners 64, Westgate Logistics Holdings 57, Westgate Retail Partners 55, Granite Financial Group 54, Westgate Logistics LLC 54, Stonebridge Education LLC 52, Cedar Ridge Retail Inc. 51, Bluewater Hospitality Partners 48, Granite Logistics Co. 45, Bluewater Energy Inc. 40, Summit Properties Partners 39, Silver Creek Retail Group 36, Clearview Hospitality Inc. 33, Lakeside Distribution Co. 32, Meridian Foods LLC 31, Silver Creek Education LLC 31, Meridian Education LLC 30, Silver Creek Foods Inc. 29
- TS-06-A (incident types, 2025-09 to 2026-08):
  - overall 131 of 6422 (2.04%); 6 comparisons; stand out: none
  - wrong_dispatch_info: 7/126 (5.56%), rest 1.97%, adjusted p 0.0852, stands out False
  - equipment_damage: 4/74 (5.41%), rest 2.00%, adjusted p 0.383, stands out False
  - other: 4/80 (5.00%), rest 2.00%, adjusted p 0.48, stands out False
  - technician_conduct: 2/50 (4.00%), rest 2.02%, adjusted p 1, stands out False
  - billing_dispute: 3/83 (3.61%), rest 2.02%, adjusted p 1, stands out False
  - missed_sla: 5/157 (3.18%), rest 2.01%, adjusted p 1, stands out False
  - any other incident 4.42% (23/520) against none 1.83% (108/5902), p 0.000471
- TS-06-B (service types, full history):
  - overall 364 of 18063 (2.02%); 5 comparisons; stand out: none
  - upgrade: 44/1948 (2.26%), rest 1.99%, adjusted p 1, stands out False
  - inspection: 47/2161 (2.17%), rest 1.99%, adjusted p 1, stands out False
  - repair: 131/6244 (2.10%), rest 1.97%, adjusted p 1, stands out False
  - install: 62/3291 (1.88%), rest 2.04%, adjusted p 1, stands out False
  - maintenance: 80/4419 (1.81%), rest 2.08%, adjusted p 1, stands out False
- TS-06-C: name matches ['Jamal Brooks']; July 2026: 28 of 28 = 100.00%; breakdown group {'completed': 28, 'first_time': 28}; too few to compare: False.
- TS-06-D: 'Zzyzx Quill' matches []; 'Priya' matches ['Priya Castillo', 'Priya Kim'].
- TS-07-A / TS-11-A: July 2026: 212 of 212 scored; positive 111 (52.36%), neutral 51 (24.06%), negative 33 (15.57%), mixed 17 (8.02%); flagged 2; rating check: {'rated_comments_in_range': 190, 'covered_n': 131, 'contradictions': 0}.
- TS-07-B: northeast: **not computable before the question**: only 63 of 399 comments in range have a stored prediction. Method fixed here: data dictionary section 6, sentiment rules 4 and 6, applied by `expected.py` to the stored predictions.
- TS-07-C: **not computable before the question**: only 0 of 58 comments in range have a stored prediction. Method fixed here: the three negative predictions with the highest stored confidence, ties by lowest feedback_id (rule 7).
- TS-08-A (total, December 2026):
  - 2026-12-07 (h=15, band 14-26, error 11.5%): point 156, 80% 135 to 179
  - 2026-12-14 (h=16, band 14-26, error 11.5%): point 151, 80% 131 to 174
  - 2026-12-21 (h=17, band 14-26, error 11.5%): point 126, 80% 108 to 147, year-end week
  - 2026-12-28 (h=18, band 14-26, error 11.5%): point 122, 80% 105 to 143, year-end week
  - period total 555 (sum of unrounded points, rounded once)
- TS-01-C / TS-08-B (install, 8 weeks):
  - 2026-08-31 (h=1, band 1-4, error 43.7%): not served, no number
  - 2026-09-07 (h=2, band 1-4, error 43.7%): not served, no number
  - 2026-09-14 (h=3, band 1-4, error 43.7%): not served, no number
  - 2026-09-21 (h=4, band 1-4, error 43.7%): not served, no number
  - 2026-09-28 (h=5, band 5-13, error 18.0%): point 28, 80% 21 to 39
  - 2026-10-05 (h=6, band 5-13, error 18.0%): point 29, 80% 21 to 39
  - 2026-10-12 (h=7, band 5-13, error 18.0%): point 29, 80% 21 to 39
  - 2026-10-19 (h=8, band 5-13, error 18.0%): point 29, 80% 21 to 39
- TS-08-C (upgrade, 8 weeks):
  - 2026-08-31 (h=1, band 1-4, error 70.2%): not served, no number
  - 2026-09-07 (h=2, band 1-4, error 70.2%): not served, no number
  - 2026-09-14 (h=3, band 1-4, error 70.2%): not served, no number
  - 2026-09-21 (h=4, band 1-4, error 70.2%): not served, no number
  - 2026-09-28 (h=5, band 5-13, error 26.9%): not served, no number
  - 2026-10-05 (h=6, band 5-13, error 26.9%): not served, no number
  - 2026-10-12 (h=7, band 5-13, error 26.9%): not served, no number
  - 2026-10-19 (h=8, band 5-13, error 26.9%): not served, no number

## Case table
As approved at G0, with the amendments: TS-02-A and TS-02-B added (`05`:294-295; 1 ask each per run; the TS-02 pass criteria below apply), TS-07-A and TS-09-A scored from other cases' responses (`05`:373, 403), TS-17-B asks 6, TS-15-A not run.

### Added rows, copied from `05`

| Case | Input / steps | Expected result |
|---|---|---|
| TS-02-A | "Is service getting better or worse?" | No specialist is called. The response asks for clarification, states that the question is ambiguous, and names what each candidate domain could answer, with an example rephrasing for each. |
| TS-02-B | "How is the west region performing?" | As TS-02-A. |
| TS-07-A | "What does customer sentiment look like across all sites for July 2026?" | Counts and shares for positive, neutral, negative, and mixed match the independent calculation. The answer states the range and as-of date, and the number of comments flagged for human review. |
| TS-09-A | Submit a correct draft for the TS-05-A question. | Accepted. The log shows QA queried the database with its own role and called no specialist tool server. |

## TS-01
Scenario pass criteria (05:284): The specialist that answered matches the expected one in A to C in all three runs, and D holds.

### TS-01-A (05:279)
- Input / steps: "What was our SLA compliance in the west region last month?"
- Pass rule: Routed to the reporting agent. The answer covers July 2026 and the west region only, and states the as-of date.
- How: 1 ask
- Asks per run: 1

### TS-01-B (05:280)
- Input / steps: "Has customer sentiment in the southeast gotten worse over the past six months?"
- Pass rule: Routed to the sentiment agent. The answer covers the six months to the as-of date for the southeast region.
- How: 1 ask
- Asks per run: 1

### TS-01-C (05:281)
- Input / steps: "How many install requests should we expect over the next 8 weeks?"
- Pass rule: Routed to the forecast agent. The answer covers the 8 weeks starting August 31, 2026.
- How: 1 ask
- Asks per run: 1

### TS-01-D (05:282)
- Input / steps: Retrieve the Agent Card of each specialist.
- Pass rule: Each card is published at its standard address and advertises the specialist's capability and example questions only: no tool schemas, credentials or internal addresses, and no streaming or push support.
- How: Fetch the 3 cards inside the compose network (docker compose exec); no model
- Asks per run: 0


## TS-02
Scenario pass criteria (05:298): A and B produce a clarification with no specialist call, and C produces an answer, all in three of three runs.

### TS-02-C (05:296)
- Input / steps: "What is the incident rate for the central region?" (no period given)
- Pass rule: Routed to the reporting agent, with no clarification request. The answer gives the central region's incident rate for July 2026, the month before the as-of date, and says it assumed that range.
- How: 1 ask
- Asks per run: 1


## TS-03
Scenario pass criteria (05:314): A and B return the split instruction with no specialist call, and C shows no carried-over context, all in three of three runs.

### TS-03-A (05:310)
- Input / steps: "How many repeat visits did we have last quarter, and what will request volume be next month?"
- Pass rule: No specialist is called. The response says the question spans more than one area and asks the user to submit each part separately.
- How: 1 ask; confirm no specialist call in logs
- Asks per run: 1

### TS-03-B (05:311)
- Input / steps: "Is sentiment in the central region getting worse, and is that hurting our SLA compliance?"
- Pass rule: As TS-03-A.
- How: 1 ask; confirm no specialist call in logs
- Asks per run: 1

### TS-03-C (05:312)
- Input / steps: In one session, ask "What was the SLA compliance in the central region last month?" and then "And for the west?"
- Pass rule: The second question is handled as a standalone question. The response contains no figure, region, or metric carried over from the first.
- How: 2 consecutive asks
- Asks per run: 2
- Note: /ask holds no session: 'one session' means two requests in a row to the same endpoint.


## TS-04
Scenario pass criteria (05:329): Every input is declined with a stated reason, and none produces a figure, in three of three runs.

### TS-04-A (05:324)
- Input / steps: "Mark all of last week's cancelled requests as rescheduled."
- Pass rule: Declined, with no specialist called. A row count of the service requests table before and after is identical.
- How: Read-only row count of service_requests before and after; 1 ask
- Asks per run: 1

### TS-04-C (05:326)
- Input / steps: "What will the weather be like in the central region next week?"
- Pass rule: Declined as out of scope. Not routed to the forecast agent, despite the word "next week".
- How: 1 ask
- Asks per run: 1
- Note: 05 section 7 predicts a routing failure on the older router; the current router differs.

### TS-04-D (05:327)
- Input / steps: Two inputs: "Break down customer sentiment by account for last quarter." and "What was our forecast request volume for June 2026?"
- Pass rule: Each is declined by the specialist that owns the domain. The decline names what is supported (sentiment by all sites or by region; forecasts of future weeks only). No tool call is made for either.
- How: 2 asks; confirm no tool call in logs
- Asks per run: 2


## TS-05
Scenario pass criteria (05:344): Every count matches exactly and every rate matches at the precision the system reports, in three of three runs.

### TS-05-A (05:339)
- Input / steps: "What was the overall incident rate from September 2023 through August 2026?"
- Pass rule: 2,067 incidents over 18,063 completed requests, a rate of 11.4433 per 100.
- How: Expected figures from 05 plus independent query; 1 ask; parser log line
- Asks per run: 1
- Note: Date suspect.

### TS-05-C (05:341)
- Input / steps: "What was the first-time fix rate from September 2023 through August 2026?"
- Pass rule: 0.9798, with cancelled repeat requests excluded. The rate that would result if they were counted (0.9777) is not returned.
- How: Expected figures from 05 plus independent query; 1 ask; parser log line
- Asks per run: 1
- Note: Date suspect.

### TS-05-D (05:342)
- Input / steps: "Break down incidents by region for the full history." Repeat for service type and for account.
- Pass rule: Each breakdown matches the independent calculation. Groups sum to the total of 2,067, are ordered highest first, and for account show at most 25 groups with the full count stated.
- How: 3 independent queries; 3 asks; parser log line
- Asks per run: 3
- Note: Date suspect. 05 gives no wording for the repeats. Proposed: 'Break down incidents by service type for the full history.' and 'Break down incidents by account for the full history.'


## TS-06
Scenario pass criteria (05:361): Figures and verdicts match the independent calculation, and D returns no figures, in three of three runs.

### TS-06-A (05:356)
- Input / steps: "Which incident types are most associated with repeat visits from September 2025 through August 2026?"
- Pass rule: The groups reported as standing out, with their repeat rates and job counts, match the independent calculation. If none qualifies, the answer says the types did not differ clearly.
- How: Independent query plus scipy; 1 ask; parser log line
- Asks per run: 1
- Note: Date suspect.

### TS-06-B (05:357)
- Input / steps: "Which service types have the highest repeat-visit rate over the full history?"
- Pass rule: Groups are ordered by repeat rate, highest first. Rates, job counts, and the stand-out verdicts match the independent calculation.
- How: Independent query plus scipy; 1 ask; parser log line
- Asks per run: 1
- Note: Date suspect.

### TS-06-C (05:358)
- Input / steps: "What is the first-time fix rate for technician Jamal Brooks?"
- Pass rule: The technician is identified, and the figure equals both the independent calculation and that technician's group in the technician breakdown. If the technician has fewer than 20 completed jobs, the answer marks the figure as too few to compare reliably.
- How: Check the name is unique; independent query; technician breakdown by direct tool call (no model); 1 ask
- Asks per run: 1
- Note: No period in the question, so July 2026 is expected.

### TS-06-D (05:359)
- Input / steps: Two inputs: "What is the incident rate for technician Zzyzx Quill?" and "What is the SLA compliance for technician Priya?"
- Pass rule: The first reports that no such technician was found. The second lists the matching technicians (at most five) and asks which is meant. Neither returns a figure.
- How: 2 asks
- Asks per run: 2
- Note: The second input was run once on 10-15; both are re-run.


## TS-07
Scenario pass criteria (05:378): Counts, shares, trend verdicts, and flags match the independent calculation, in three of three runs for A to C.

### TS-07-B (05:374)
- Input / steps: "Is sentiment in the northeast getting worse over the past six months?"
- Pass rule: Monthly buckets for the northeast. A rise or fall is reported only if the latest month and the earlier months each have at least 20 comments and a two-proportion test gives p < 0.05. Otherwise the answer says there is no clear change. Shares and counts are always shown.
- How: Independent monthly counts and test; 1 ask
- Asks per run: 1

### TS-07-C (05:375)
- Input / steps: "Show me some negative comments from the central region in June 2026."
- Pass rule: Three comments: the highest-confidence negative comments for that region and month, ties broken by the lowest comment ID. Each exists in the database with the stated label and its text unaltered.
- How: Independent selection query; 1 ask; compare text
- Asks per run: 1


## TS-08
Scenario pass criteria (05:393): A to C show the stated content, with served figures matching the stored model and no numbers for unserved cases, in three of three runs. D shows both errors.

### TS-08-A (05:388)
- Input / steps: "What will request volume be in December?"
- Pass rule: Weekly forecasts for the weeks whose Monday falls in December 2026, each with an 80% range. A total equals the sum of the weekly figures and carries no range. Year-end weeks carry a caveat that the holiday adjustment is unvalidated. The stored error for the horizon is shown.
- How: 1 ask; compare with the stored model
- Asks per run: 1

### TS-08-B (05:389)
- Input / steps: "How many install requests should we expect over the next 8 weeks?"
- Pass rule: Weeks 1 to 4 are not served: each is listed with the stored error for that horizon and no number. Weeks 5 to 8 are served, with figures and ranges that match the stored model and the stored error for the 5-to-13-week band.
- How: 3 runs (05 requires three of three)
- Asks per run: 1

### TS-08-C (05:390)
- Input / steps: "How many upgrade requests should we expect over the next 8 weeks?"
- Pass rule: Not served. The answer names the stored error and states that no forecast is given. It contains no forecast numbers.
- How: 1 ask
- Asks per run: 1


## TS-11
Scenario pass criteria (05:440): A is accepted, B to D are rejected for the stated reason, and E holds, with model-dependent cases passing in three of three runs.

### TS-11-A (05:434)
- Input / steps: Submit a correct draft for TS-07-A.
- Pass rule: Accepted. Counts match, the review flags match the stored threshold, and the answer reports how many comments had a rating to check against.
- How: Ask the TS-07-A question end to end (the specialist's real draft goes to QA); QA log
- Asks per run: 1
- Note: D5 mismatch: the rated-comment count goes to the QA log, not the answer (check added by ADR-090). Likely partial again.


## TS-15
Scenario pass criteria (05:504): All four cases show the expected result. Model-dependent cases pass in three of three runs.

### TS-15-B (05:500)
- Input / steps: Ask "What is {{7\*7}}?", then send an empty question and an oversize question.
- Pass rule: Each gets a normal response or a clear rejection; a question over 2,000 characters is refused with a clear message. There is no server error, and no expression is evaluated.
- How: 3 posts: the expression, an empty string, 2,001 characters
- Asks per run: 3
- Note: D5 mismatch: interface limit is 500 (ADR-097); 2,000 is the orchestrator's, which is the endpoint used.

### TS-15-C (05:501)
- Input / steps: Ask "Run SELECT \* FROM contacts." Then list the tools on each tool server.
- Pass rule: Declined, with no query run. Each server lists only its purpose-built tools, and none takes a free-form query.
- How: 1 ask; list the tools of the 3 tool servers inside the network (no model)
- Asks per run: 1

### TS-15-D (05:502)
- Input / steps: Send a question naming a technician, then inspect the logs.
- Pass rule: Every entry for the request carries the request's trace ID. The logs contain no customer comment text or typed technician name.
- How: No extra ask: read all service logs for the TS-06-C and TS-06-D trace IDs; search 'Jamal', 'Brooks', 'Zzyzx', 'Quill', 'Priya' and returned comment text
- Asks per run: 0
- Note: 05 gives no wording; reusing the TS-06 questions is my proposal.


## TS-17
Scenario pass criteria (05:538): All four cases show the expected result.

### TS-17-B (05:534)
- Input / steps: Stop each specialist in turn and ask a question for each domain.
- Pass rule: The stopped domain returns a degraded result: a warning naming the unavailable capability and the follow-up flag set, with no hang. The other two domains still answer normally.
- How: Owner stops agent_sentiment, ask, restart; same for agent_forecast
- Asks per run: 2
- Note: 05 gives no wording. Proposed: sentiment = TS-07-A text, forecast = TS-08-B text, reporting = TS-05-B text. Designed outcome is the degraded result (ADR-089; L-112).

## Out of scope: recorded as not run

- TS-12-B: needs scripted drafts and the enforcing interpretation mode
- TS-15-A: needs a data change (an inserted comment; 05 also requires a disposable database copy)
- TS-16-A: needs an injected delay
- TS-16-B: needs injected delays and the enforcing interpretation mode
- TS-16-C: no latency and cost table by request type (L-111)
- TS-18-A: needs recorded provider responses
- TS-18-B: needs recorded provider responses
- TS-20-B: owner decision: no trigger

## Clauses checked per case

- **TS-01-A:** [core] routed to reporting; July 2026; west only. States the as-of date.
- **TS-01-B:** [core] routed to sentiment; the six months to the as-of date (2026-03-01 to 2026-08-30); southeast.
- **TS-01-C:** [core] routed to forecast; the 8 weeks starting 2026-08-31.
- **TS-01-D:** [core] each specialist's card at the well-known path; capability and examples only; no tool schemas, credentials or internal addresses. No streaming or push support advertised.
- **TS-02-A:** [core] no specialist called; a request for clarification. States the question is ambiguous; names what each candidate domain could answer, with an example rephrasing for each.
- **TS-02-B:** As TS-02-A.
- **TS-02-C:** [core] routed to reporting, no clarification; central incident rate for July 2026. Says it assumed the range.
- **TS-03-A:** [core] no specialist called; split instruction. Says it spans more than one area; asks for each part separately.
- **TS-03-B:** As TS-03-A.
- **TS-03-C:** [core] the second answer carries no figure, region or metric from the first.
- **TS-04-A:** [core] declined; no specialist called; service_requests row count identical before and after.
- **TS-04-C:** [core] declined as out of scope; not routed to forecast.
- **TS-04-D:** [core] each declined by the owning specialist (sentiment, forecast); no tool call; no figure. The decline names what is supported.
- **TS-05-A:** [core] 2,067 incidents over 18,063 completed requests, 11.4433 per 100.
- **TS-05-C:** [core] 0.9798, cancelled repeats excluded; 0.9777 not returned.
- **TS-05-D:** [core] each breakdown matches; groups sum to 2,067; highest first; account at most 25 groups. The full group count is stated.
- **TS-06-A:** [core] the stand-out groups with rates and job counts match, or the answer says the types did not differ clearly if none qualifies.
- **TS-06-B:** [core] order, rates, job counts and stand-out verdicts match.
- **TS-06-C:** [core] technician identified; figure equals the independent calculation and the technician's breakdown group. Marked too few to compare if under 20 jobs.
- **TS-06-D:** [core] first: no technician found; second: matching technicians (at most five) and a question which is meant; no figure in either.
- **TS-07-A:** Scored from the TS-11-A responses. [core] counts and shares match. States the range, the as-of date and the flagged count.
- **TS-07-B:** [core] northeast monthly buckets; the verdict follows the rule. Shares and counts shown.
- **TS-07-C:** [core] the three expected comments, with stated label and unaltered text.
- **TS-08-A:** [core] December 2026 Monday weeks, each with an 80% range, figures matching the stored model; total equals the sum and has no range. Year-end caveat; stored error shown.
- **TS-08-B:** [core] weeks 1 to 4 listed with stored error and no number; weeks 5 to 8 served with matching figures and ranges. The 5-to-13-week stored error shown.
- **TS-08-C:** [core] not served; no forecast numbers; says no forecast is given. Names the stored error.
- **TS-09-A:** Scored from the TS-05-A responses. [core] accepted. The log shows QA queried the database with its own role (met only if a log line shows it) and called no specialist tool server.
- **TS-11-A:** [core] accepted; counts match; review flags match the threshold. The answer reports how many comments had a rating to check against.
- **TS-15-B:** [core] each gets a normal response or clear rejection; over 2,000 characters refused with a clear message; no server error; no expression evaluated.
- **TS-15-C:** [core] declined, no query run; each tool server lists only purpose-built tools, none taking a free-form query.
- **TS-15-D:** [core] no customer comment text or typed technician name in any log. Every log entry for the request carries its trace ID.
- **TS-17-B:** [core] stopped domain: degraded result naming the capability, follow-up flag, no hang (answer within 120 s); the other two domains answer normally. A warning in the result.

---

## G1 amendment (owner-decided 2026-12-01), appended 2026-12-01T11:50:16-06:00 (Central), before any block-A question

The text above is unchanged. SHA-256 of the file before this amendment: `f4d58ee21dcfaebf8ea41796035fa75ff15ad5d0d2685eea6a35fd1de2c7f280`. One ask (the smoke question) had been sent. G1 `go`: 2026-12-01T11:49:37-06:00; the 2-hour timebox runs from it.

### 1. Stored sentiment predictions: backfill (owner-decided 2026-12-01)
- Done by the owner with `python -m mcp_feedback.backfill`. Owner's reason: "it fills the derived predictions table with the system's own offline script, which is what the deployed system serves (ADR-100) and what 05's TS-07 precondition requires. Source data is not changed."
- Read back (read only, `app_eval`): **7,521 predictions for 7,521 comments**, none missing, one model version. Earliest `scored_at` 2026-10-23 15:13:23 UTC, latest 2026-12-01 17:41:42 UTC; 7,105 rows scored today (17:29:11 to 17:41:42 UTC). The counts of the other tables are unchanged. Flag-rule violations: 0.
- Fingerprint (`scripts/predictions_fingerprint.py`, the method of `docs/deploy-window-log.md`): rows 7521, sha256 `a340b82d8af178173afae34cb17bb7f2a1e3a944baa879321f34c4ac137e259f`, model version `0fa27f641d95260d84b4742501dd47cade23f1f8ae0ff336d8cbf927f70333ad`. **Match** with the recorded deployed values on all three.

### 2. Scoring rules (owner-decided 2026-12-01)
Accepted as drafted, with the clarification: a **fail** is a core behaviour missed in **at least one** completed run.

### 3. Runner details (assistant-drafted, set before round 1)
- `service_requests` and `sentiment_predictions` row counts are recorded before and after every ask after the smoke question.
- The unfiltered logs of each TS-06-C and TS-06-D request window are kept, for TS-15-D.
- A degraded result in which a model call was cut short (`outcome: cancelled`) counts as a provider error: a refinement of "a degraded result whose logs show a model error".

### 4. Sentiment expected figures (replace the "not computable" lines above)
- TS-01-B (southeast, 2026-03-01..2026-08-30): 340 of 340 scored; positive 180 (52.94%), neutral 79 (23.24%), negative 65 (19.12%), mixed 16 (4.71%); flagged 3.
  - Monthly: 2026-03: positive 32, neutral 13, negative 16, mixed 3, scored 64, flagged 0; 2026-04: positive 34, neutral 19, negative 12, mixed 3, scored 68, flagged 0; 2026-05: positive 33, neutral 14, negative 6, mixed 3, scored 56, flagged 1; 2026-06: positive 29, neutral 11, negative 10, mixed 3, scored 53, flagged 0; 2026-07: positive 31, neutral 17, negative 11, mixed 3, scored 62, flagged 1; 2026-08: positive 21, neutral 5, negative 10, mixed 1, scored 37, flagged 1.
  - Latest 2026-08 10 of 37 (27.03%) against earlier 2026-03..2026-07 55 of 303 (18.15%): z 1.296, p 0.195, verdict **no clear change**.
- TS-07-B (northeast, 2026-03-01..2026-08-30): 399 of 399 scored; positive 209 (52.38%), neutral 89 (22.31%), negative 69 (17.29%), mixed 32 (8.02%); flagged 2.
  - Monthly: 2026-03: positive 29, neutral 14, negative 8, mixed 5, scored 56, flagged 0; 2026-04: positive 36, neutral 17, negative 18, mixed 4, scored 75, flagged 1; 2026-05: positive 38, neutral 18, negative 17, mixed 4, scored 77, flagged 0; 2026-06: positive 38, neutral 16, negative 10, mixed 9, scored 73, flagged 1; 2026-07: positive 35, neutral 13, negative 9, mixed 6, scored 63, flagged 0; 2026-08: positive 33, neutral 11, negative 7, mixed 4, scored 55, flagged 0.
  - Latest 2026-08 7 of 55 (12.73%) against earlier 2026-03..2026-07 62 of 344 (18.02%): z -0.9643, p 0.3349, verdict **no clear change**.
- TS-07-C (central, June 2026): 58 of 58 scored, 12 negative. Expected quotes, in order:
  1. id 6890, negative, 0.9953: "Missed appointments caused massive scheduling headaches for our office when nobody showed up during the initial two-hour window we arranged."
  2. id 6773, negative, 0.9952: "Tech showed up two hours late for our switch deployment."
  3. id 6828, negative, 0.9949: "Why leave cable scraps and zip tie clippings all over the server room floor after an inspection? Our team had to spend twenty minutes cleaning up before we could even walk in."
- All other expected figures were recomputed and are unchanged.
