# D7: the 12-04 check (evening; owner present): summary

Written 2026-12-04 after G2 (about 21:50 Central). The demonstration is 2026-12-05 at 14:00 Central. No commit tonight; these records go in a PR after the demonstration.

## 1. The rules and questions, verbatim from `plan.md`

`plan.md` as written before the first question, with the owner's dated additions appended during the session (G0 answers; the G1 amendment adding Q2.5 and raising the cap to 10; the G1 decisions). Its headings are demoted one level here.

## D7: the 12-04 check (evening; owner present): plan, written before the first question

Written: 2026-12-04 20:33 Central (2026-12-05 02:33 UTC), at G0, before `ops-db` is started and before any question.

ADR-123's short check, held at about 20:30 Central instead of 09:00 (owner-decided 2026-12-04). No warm instances. The demonstration is 2026-12-05 at 14:00 Central.

### Hard rules
- No AI attribution anywhere.
- Never paste invite links, tokens or ids. The invite is `owner-laptop-6`, expiring 2026-12-07. **No new invite is created.**
- Temporary files in `.local\d7\` only. **No commit tonight.** The records go in a PR after the demonstration.
- **The owner runs every state-changing GCP command** at `!` (Git Bash), with the runbook line printed verbatim from `deploy/RUNBOOK_DEMO.md` or `deploy/RUNBOOK_GRADING.md`. Don't compose commands yourself. You may run read-only `describe`, `list` and `logging read` commands.
- **No minimums are raised tonight.** Trigger disabled. The code freeze holds. Nothing deploys.
- This PC resets some IPv6 connections to `run.app`. A reset is not "not found".
- Stop at each gate (G0 to G2) for the owner's `go`.

### Rules written before the run (owner-decided 2026-12-04)
- **Cap: at most 9 questions,** as listed below. One retry is allowed **only** for a transport error (a reset or timeout before any answer), and it counts toward the 9. Never retry because an answer looked wrong.
- **Stop rule:** if any serving revision differs from the expected list, or a minimum is set anywhere, stop and report.
- **Every question is an observation,** with its expectation written below **before** it is asked. A different outcome is recorded, not retried. The owner decides at G1 whether it stays in tomorrow's live block.
- **The first question is the cold observation** (L-106): record it, and carry on whatever happens. Tomorrow relies on warm instances.

### The 9 questions (in this order; typed by the owner in the browser, signed in with `owner-laptop-6`)
| # | Question | Purpose | Expected (written before asking) |
|---|---|---|---|
| 1 | "What was SLA compliance in the Northeast last month?" | Cold observation; live block Q1 | Answered, verified. Cold time recorded (51.3 s on 2026-11-23) |
| 2 | "What was the overall incident rate from September 2023 through August 2026?" | Date limitation (L-113) | Refused (`invalid_range`), no figure. **Record the exact message and whether an "Interpreted as" line appears at all** |
| 3 | "Break down incidents by region for the full history." | Date limitation (L-113) | Either the full range, or July 2026 only under a verified status (locally July in 7 of 12). **Record the "Interpreted as" dates and the text** |
| 4 | "Are customers in the West sounding more negative in their post-visit feedback comments lately?" | Live block Q2 (S1) | Routed to sentiment, answered, verified (3 of 3 on 2026-11-23) |
| 5 | "How's the Southeast doing?" | Live block Q4 | `needs_clarification`, offering reporting, sentiment or forecast |
| 6 | "What is the SLA compliance for technician Priya?" | Live block, technician clash | `needs_clarification`: both full names listed, asked for the full name, no figures |
| 7 | The same question with **one of the two full names**, typed by the owner from the screen | Live block, resolved name | Answered, verified, "based on n dispatched requests" (and "too few to compare reliably" if n < 20). Record the figure |
| 8 | "What is the weather in Chicago?" | Live block, out of domain | A polite decline with no figure: either out of scope, or not available as an unsupported area. **Record which, and the exact text** |
| 9 | "What is the weather in Chicago?" (the same wording, asked again) | Stability of Q8's routing | The same outcome as Q8. If it differs, record both; routing is not deterministic on borderline wording |

*(Owner's reading of "two weather questions": the same wording twice, because that exact wording will be typed tomorrow. If the owner gives a different second wording at G0, use it and record it.)*

### Facts fixed at G0, before any question (read-only)
- Q6's expected names, from the generator run offline (`generate.generate()` on the committed corpus, default parameters; no DB, no network): **Priya Castillo** and **Priya Kim**. No other technician has the first name Priya. Method check: the same run gives Diego Ellis and Diego Hughes, the names the live system showed on 2026-11-23 (`evals/results/rehearsal/2026-11-23/summary.md`, T1), so the offline run reproduces the loaded data.
- All nine count on the Pacific-time day 2026-12-04 (20:30 Central is 18:30 Pacific; the daily cap of 50 is global). Tomorrow's questions count on 2026-12-05 Pacific, a fresh day.

### Owner's G0 answers (2026-12-04, before any question)
- Paid Gemini balance: $6.12 (console, owner-read). Floor $5: passed.
- Deprecation page: owner-confirmed, no shutdown date for `gemini-3.5-flash-lite` (the assistant's runbook read also passed).
- Q9 wording: the same as Q8.
- Q7 wording, fixed before asking: "What is the SLA compliance for technician Priya Kim?"
- `ops-db` start command run by the owner at 20:34 Central (02:34Z).

### Owner's amendment during G1 (2026-12-04 21:02 Central, after Q2 and before Q2.5)
- **Cap raised from 9 to 10** (owner-decided). The transport-retry rule is unchanged and counts toward the 10.
- **Q2.5 inserted after Q2** (owner-decided); then Q3 to Q9 as planned.
- A valid reporting date-range question was considered first and dropped: the data window is 2023-09-04 to 2026-08-30 (`packages/schemas/src/schemas/reporting.py:53-54`), so "from September 2023" parses to 2023-09-01 and is refused at the start as well (`services/mcp_incidents/src/mcp_incidents/queries.py:93`).

| # | Question | Purpose | Expected (written before asking) |
|---|---|---|---|
| 2.5 | "Show examples of negative comments from last month." | A sentiment question with quoted examples (data dictionary example question) | Routed to sentiment, answered, verified. "Interpreted as" July 2026 (2026-07-01 to 2026-07-31; "last month" as of 2026-08-30). Up to 3 quoted negative comments with the negative share. The sentiment service starts cold here (first sentiment question tonight). QA was last used at 20:50 and may also have shut down (about 15 min idle), so a degraded "Not verified" (QA unavailable, as on 2026-10-28, L-106) is possible: recorded, not retried. |

### Owner's G1 decisions (2026-12-04 21:22 Central, after Q9)
- Q2.5 is recorded as an **owner-added question during the session** (the cap raised from 9 to 10 mid-session, owner-decided), not as pre-planned.
- Q&A lines, the owner's wording, no internal ids:
  - Refused: "The data covers September 2023 to 30 August 2026. When a question runs past that, the system refuses rather than quietly trimming the range. The weakness is that the message doesn't say what the data covers, so it reads like the user's mistake. It's a recorded limitation, with the fix planned. 'Last quarter' works."
  - Wrong period: "The 'Interpreted as' line shows what happened. It read 'full history' as no dates, so it assumed July. 'Verified' means the figures are right for the period shown. The date check did flag the mismatch, but it's advisory only. It's a recorded limitation, and it's why that line is on every answer."
- Priya pair kept as tested (Priya, then Priya Kim); "too few to compare reliably" and "assumed: the question named no dates" presented as features.
- Weather joins revenue. Live block, in order: SLA Northeast; S1; forecast (8 weeks); Southeast; revenue next quarter; Priya; Priya Kim; weather in Chicago. Q2.5 is a backup.
- Whole-monitor sharing stands; the conflict with `RUNBOOK_DEMO.md:168-171` (browser window only) goes to the post-demo PR.

## 2. Preflight (G0, 2026-12-04 20:28 Central; `g0.txt`)
- **Repo:** `main`, clean, HEAD `e038d8a` = `origin/main`.
- **Serving revisions,** each 100% with `latestRevision: true`: gateway `00005-m67`, orchestrator `00012-t27`, reporting `00010-xtq`, sentiment `00006-8jp`, forecast `00006-nsf`, QA `00007-w9l`. All as expected.
- **No service-level minimum** on any service (service level: only `run.googleapis.com/maxScale`; template `autoscaling.knative.dev/minScale: '0'`).
- **Trigger** `deploy-reporting-slice`: `disabled = True`. **`ops-db`:** `STOPPED NEVER`.
- **Idle:** no log line from any of the six services in the 30 minutes before 02:31:58Z (gateway included; no crawler traffic).
- **Invite:** `owner-laptop-6` active, expiring 2026-12-08 05:54 UTC (2026-12-07 23:54 Central). Read with `scripts/invites.py --secret $S list`; the id column was stripped before printing.
- **Paid balance:** $6.12 (owner, console). Floor $5: passed.
- **Deprecations:** the runbook's `curl.exe -sL` read printed `gemini-3.5-flash-lite` / July 21, 2026 / "No shutdown date announced" (pass); owner-confirmed.
- **The two Priyas:** Priya Castillo and Priya Kim, from `generate.generate()` run offline on the committed corpus (no DB, no network). Method check: the same run gives Diego Ellis and Diego Hughes, the names the live system showed on 2026-11-23.
- **Mismatches:** none. The stop rule did not fire.

## 3. Session lifetime
- **A signed-in session lasts at most 12 hours from sign-in, and never past the invite's expiry. It is absolute, not idle-based; use does not renew it.**
  - `services/api_gateway/src/api_gateway/session.py:15`: `MAX_SESSION_S = 12 * 3600`.
  - `services/api_gateway/src/api_gateway/app.py:245`: expiry = min(invite expiry, issued + 12 h); `app.py:253`: a persistent cookie with that `max_age`; `session.py:57`: rejected after expiry.
  - `app.py:250` is the only `set_cookie` (in `/auth/exchange`), so nothing renews it.
  - `deploy/cloudrun/gateway.yaml` sets no lifetime; it supplies only the signing key (`gateway-session-key`, `latest`; lines 50-54).
  - The invite token is reusable until the invite expires (`services/api_gateway/src/api_gateway/invites.py:123-131` marks nothing used).
- **Tonight's sign-in** (exchange logged 02:46:59Z, 20:46:59 Central) **expires about 08:47 Central on 2026-12-05.** The 2026-11-23 sign-in had long expired; opening the invite link tonight signed in automatically.
- **Tomorrow:** open the `owner-laptop-6` link again before the 13:30 smoke check and before sharing. A sign-in at 13:30 lasts to about 01:30 on 2026-12-06, so **13:30 to about 14:50 is covered.** The cookie survives a browser restart, not a private window.

## 4. Starting `ops-db` (`g1-dbstart.txt`)
- Owner ran the start (`!`, `RUNBOOK_DEMO.md:695`) at 20:34. The operation started 02:35:21Z.
- `MAINTENANCE ALWAYS` until 20:41:09; `RUNNABLE ALWAYS` from 20:41:44 while the operation still ran (not counted); operation `DONE` at 02:44:09Z (8 min 48 s); `RUNNABLE ALWAYS` on the two reads after `DONE` (20:44:42, 20:45:19).

## 5. The cold observation (Q1; L-106)
- **51.3 s in the browser; gateway 51,249 ms; orchestrator 42,744 ms.** The same 51.3 s as 2026-11-23.
- **The gateway was already warm:** the owner's page load started it at 02:46:52Z (AUTOSCALING; startup probe ok after 2 attempts, 02:46:57Z), 2.5 minutes before Q1. Not crawler traffic.
- **Behind it, three cold starts in series** (each starts only when the previous hop calls it):

  | Service | Instance start (UTC) | Startup probe success | Start to probe | Attempts |
  |---|---|---|---|---|
  | orchestrator | 02:49:23.922 | 02:49:32.140 | 8.2 s | 3 |
  | reporting, `mcp-incidents` | 02:49:34.449 | 02:49:46.152 | 11.7 s | 4 |
  | reporting, `agent-reporting` | (same instance) | 02:49:57.566 | 23.1 s | 4 |
  | QA | 02:49:59.163 | 02:50:13.720 | 14.6 s | 5 |

- About 46 s of the 51 s is cold start; the work itself was about 5 s (three model calls of about 1 s each and a 95 ms tool call).
- **No probe failure was logged** (only "succeeded after N attempts" lines).
- Also observed: sentiment's first start (Q2.5) took 23.1 s to a ready agent (`mcp-feedback` 11.7 s), the same pattern as reporting. QA, idle 13.6 minutes at Q2.5, was still up.

## 6. Each question against its expectation (`ledger.jsonl`)
Owner-typed on the demonstration machine; no copy and paste was possible, so page text was read by the owner and checked against the logs and code. Times are Central.

| # | Time | Question | Expected (written before) | Observed | Browser / gateway | Result |
|---|---|---|---|---|---|---|
| 1 | 20:49:23 | What was SLA compliance in the Northeast last month? | Answered, verified; cold time recorded | Reporting; answered; verified ("figures checked"); 88.13%, 141 of 160 dispatched requests, Northeast, July 2026 | 51.3 s / 51,249 ms | matched |
| 2 | 20:56:05 | What was the overall incident rate from September 2023 through August 2026? | Refused (`invalid_range`), no figure | Reporting; the tool rejected the range; HTTP 422 `invalid_range`. Page: "The date range in the question can't be answered. Please check the dates and try again." **No "Interpreted as" line.** No figure, no QA | 1.9 s / 1,773 ms | matched |
| 2.5 | 21:03:26 | Show examples of negative comments from last month. | (Owner-added during the session; expectation written at 21:02:49) Sentiment, answered, verified, July 2026, up to 3 quotes; sentiment cold; degraded possible | Sentiment; answered; verified; 2026-07-01 to 2026-07-31; 3 quotes; sentiment cold (23.1 s to ready) | 26.7 s / 26,546 ms | matched |
| 3 | 21:06:23 | Break down incidents by region for the full history. | Full range, or July 2026 only under a verified status | Reporting; **2026-07-01 to 2026-07-31, "assumed: the question named no dates"**; verified ("figures checked"). Log: no dates parsed, `range_assumed: true`; QA verdict pass, advisory date check judged it unfaithful on dates | 2.9 s / 2,799 ms | matched (second outcome; L-113 (b)) |
| 4 | 21:09:31 | Are customers in the West sounding more negative in their post-visit feedback comments lately? | Sentiment, answered, verified | Sentiment only; answered; verified; trend "no clear change"; tool range 2026-03-01 to 2026-08-30, West, 241 comments | 2.9 s / 2,778 ms | matched |
| 5 | 21:10:40 | How's the Southeast doing? | `needs_clarification`: reporting, sentiment or forecast | `ambiguous`, candidates reporting, sentiment, forecast; clarification; no figure; one model call | 1.0 s / 869 ms | matched |
| 6 | 21:11:51 | What is the SLA compliance for technician Priya? | `needs_clarification`, both full names, no figures | Reporting; `technician_ambiguous`, 2 matches; clarification naming both Priyas (owner-read, names not transcribed); no figure; QA passed the decline | 2.7 s / 2,580 ms | matched |
| 7 | 21:12:24 | What is the SLA compliance for technician Priya Kim? | Answered, verified, "based on n dispatched requests", "too few" if n < 20; record the figure | Reporting; 1 match; answered; verified; **93.33%**, 2026-07-01 to 2026-07-31 (dates assumed). **n = 15 (14 met)**, from the offline generator run, which reproduces 93.33%; the screen was gone before n was read. "Too few to compare reliably" was present by QA: QA fails a filtered rate with n < 20 that lacks it (`services/agent_qa/src/agent_qa/slots.py:187-197`) and passed with no failed check | 2.7 s / 2,565 ms | matched |
| 8 | 21:14:17 | What is the weather in Chicago? | A polite decline, no figure; record which kind and the text | **Out of scope** (the router's `out_of_scope` route). Owner-confirmed word for word: "Sorry, that's outside what I can help with. I answer questions about this field-service operation's records: incident and quality reporting, customer sentiment, and request-volume forecasts." | 0.9 s / 812 ms | matched |
| 9 | 21:17:19 | What is the weather in Chicago? | The same outcome as Q8 | Out of scope, declined; the same fixed text by code path (`services/orchestrator/src/orchestrator/routing.py:100-102`; not re-read word for word) | 1.1 s / 918 ms | matched |

- **Q2 cause:** the data window is 2023-09-04 to 2026-08-30 (`packages/schemas/src/schemas/reporting.py:53-54`); the tool refuses a range outside it at either end (`services/mcp_incidents/src/mcp_incidents/queries.py:93`). Read as L-113 (a) saw locally (2023-09-01 to 2026-08-31), both ends are outside. The parsed dates are not logged, so which end refused is inferred. This is the first observation of L-113 (a) on the current deployed build (L-113 notes a similar refusal on an earlier build on 2026-10-15).
- **Q3:** the first observation of L-113 (b) on the current deployed build.
- **QA's advisory date check:** faithful on Q1, Q2.5, Q4, Q6 and Q7; unfaithful on Q3 only.

## 7. Q&A lines and tomorrow's live block (owner's decisions at G1, 21:22)
**Q&A lines (the owner's wording; no internal IDs):**
- *Refused:* "The data covers September 2023 to 30 August 2026. When a question runs past that, the system refuses rather than quietly trimming the range. The weakness is that the message doesn't say what the data covers, so it reads like the user's mistake. It's a recorded limitation, with the fix planned. 'Last quarter' works."
  - *Assistant's note, for the owner:* the data starts on **4** September 2023. A question naming "September 2023" parses from the 1st and is refused at the start; "4 September 2023" in the line avoids inviting that. Recorded as the owner gave it.
- *Wrong period:* "The 'Interpreted as' line shows what happened. It read 'full history' as no dates, so it assumed July. 'Verified' means the figures are right for the period shown. The date check did flag the mismatch, but it's advisory only. It's a recorded limitation, and it's why that line is on every answer."

**Tomorrow's live block, in order (owner-decided), with expected outcomes:**

| # | Question | Expected | Tonight |
|---|---|---|---|
| 1 | What was SLA compliance in the Northeast last month? | Answered, verified, 88.13% (141 of 160), July 2026; about 3 s warm | matched (cold) |
| 2 | Are customers in the West sounding more negative in their post-visit feedback comments lately? (S1) | Sentiment, answered, verified, "no clear change"; can split (2 of 7 historically for the older wording; existing split narration) | matched |
| 3 | What weekly request volume should we expect for the next 8 weeks? | Forecast, answered, verified | **not run tonight**; covered by the 13:30 smoke check |
| 4 | How's the Southeast doing? | Clarification offering reporting, sentiment or forecast | matched |
| 5 | What will revenue be next quarter? | Out-of-scope decline (runbook segment 7) | **not run tonight**; nothing before the live block covers it |
| 6 | What is the SLA compliance for technician Priya? | Clarification naming Priya Castillo and Priya Kim, no figure | matched |
| 7 | What is the SLA compliance for technician Priya Kim? | 93.33%, July 2026, n = 15, "too few to compare reliably" and "assumed: the question named no dates", both presented as features | matched |
| 8 | What is the weather in Chicago? | Out-of-scope decline, the fixed text above | matched, 2 of 2 |
| backup | Show examples of negative comments from last month. | Sentiment, verified, July 2026, 3 quotes | matched |

No question mismatched tonight, so none was marked "drop or keep".

**Screen sharing:** whole monitor (owner). Not a new conflict: ADR-125 decision 6 already chose whole-monitor sharing, and the runbook's top note (`deploy/RUNBOOK_DEMO.md:6`) says so. The older body text at `RUNBOOK_DEMO.md:168-171` ("Share the browser window, not the whole screen") is still in place and is rewritten when the deck is final (ADR-125, Consequences). Flagged for the post-demonstration PR.

## 8. The owner's Zoom test
- Owner-reported: works fine, no issues; switching between the presentation and the browser tab needed no re-share.
- **The zoom level that worked was not stated.** The runbook's A4 `[TBD]` stays open.

## 9. Stopping `ops-db`, and the final state (`g2-dbstop.txt`, `g2.txt`)
- **First stop attempt, 21:29, did not land.** The owner's first try used Git Bash syntax in PowerShell and failed with no change; the second, with the literal project id, registered no operation. From 21:30 to 21:39 the instance read `RUNNABLE ALWAYS`, the latest operation was still the start, and the Cloud SQL audit log had no update after 21:20. Likely cause: `gcloud`'s Y/n confirmation prompt left unanswered (not confirmed).
- **Second attempt** (owner, at `!`): the runbook line (`RUNBOOK_GRADING.md:95`, literal project id) **with `--quiet` added**, which skips the prompt. It printed "Updated". Operation 03:41:08Z to 03:41:51Z (`DONE`, 43 s).
- **Final state, read 21:42 Central:**
  - `ops-db` **`STOPPED NEVER`** on two consecutive reads after the stop operation was `DONE`.
  - **Revisions unchanged from G0:** gateway `00005-m67`, orchestrator `00012-t27`, reporting `00010-xtq`, sentiment `00006-8jp`, forecast `00006-nsf`, QA `00007-w9l`, each 100%, `latestRevision: true`.
  - **No minimums:** the same `Scale` lines as G0 on all six services.
  - **Trigger** `deploy-reporting-slice` **disabled** (`True`).
- **For tomorrow (note; the runbook is not changed tonight):** the start through `!` completed without a prompt, but the stop typed into an interactive PowerShell window at 21:29 left no operation until `--quiet` was added. Tomorrow's state-changing commands (the 12:45 `ops-db` start, the six `--min` raises and lowers, the final stop) run from the owner's terminal: **wait for each to finish printing and answer any `Y/n`,** and don't skip the readbacks, which are what caught tonight's silent miss.
- `ops-db` ran from about 20:41 to 21:41 Central, about an hour (about 12 minutes longer than needed because of the failed first stop).

## 10. Question count, cost and what was not done
- **10 questions** against an amended cap of 10 (9 planned + Q2.5 owner-added). **No retry**; no transport error. All on the Pacific day 2026-12-04.
- **Model cost, as logged** (list-price estimate, L-71): Q4 $0.001638, Q5 $0.000604, Q6 $0.001738, Q7 $0.001752, Q8 $0.000507, Q9 $0.000542. Q1, Q2, Q2.5 and Q3 were not summed from the logs.
- **Not done, or not read:**
  - Q7's "based on n" count and the "too few" sentence were not read on screen (n from the offline run; the sentence by QA's rule).
  - Q1's and Q3's full "Interpreted as" text and the first lines of most answers were not transcribed word for word (no copy and paste on the demonstration machine).
  - The Zoom level was not stated.
  - The forecast and revenue live-block questions were not run tonight.
  - Runbook items for the original 09:00 check that tonight's plan did not include: the timed solo run-through of Part 1 with splits (2026-11-23 note) was not run; the tab click-through was skipped as ADR-125 decision 7 says.
- **Process notes:** a PowerShell 5.1 rewrite of the ledger lost the Q1 entry once; it was rebuilt from the recorded values and all later entries were written with Python. A PowerShell variable clash (`$p` overwrote `$P`) failed one read-only log query; nothing changed.
- **The raw log files `q*-logs.json` were redacted** after G2: every `invite_id` field (11) was removed; no file in `.local\d7\` contains one. They hold trace ids, task ids and timings, no question text (the services log lengths and hashes only).
- **No commit tonight.** Files in `.local\d7\`: `plan.md`, `g0.txt`, `g1-dbstart.txt`, `g1-zoom.txt`, `ledger.jsonl`, `q*-logs.json`, `g2-dbstop.txt`, `g2.txt`, `summary.md`, `adr-126-draft.md`, `ledger_q1_q2.py`.
