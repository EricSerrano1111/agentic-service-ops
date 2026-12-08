# D7: the 12-04 check (evening; owner present): plan, written before the first question

Written: 2026-12-04 20:33 Central (2026-12-05 02:33 UTC), at G0, before `ops-db` is started and before any question.

ADR-123's short check, held at about 20:30 Central instead of 09:00 (owner-decided 2026-12-04). No warm instances. The demonstration is 2026-12-05 at 14:00 Central.

## Hard rules
- No AI attribution anywhere.
- Never paste invite links, tokens or ids. The invite is `owner-laptop-6`, expiring 2026-12-07. **No new invite is created.**
- Temporary files in `.local\d7\` only. **No commit tonight.** The records go in a PR after the demonstration.
- **The owner runs every state-changing GCP command** at `!` (Git Bash), with the runbook line printed verbatim from `deploy/RUNBOOK_DEMO.md` or `deploy/RUNBOOK_GRADING.md`. Don't compose commands yourself. You may run read-only `describe`, `list` and `logging read` commands.
- **No minimums are raised tonight.** Trigger disabled. The code freeze holds. Nothing deploys.
- This PC resets some IPv6 connections to `run.app`. A reset is not "not found".
- Stop at each gate (G0 to G2) for the owner's `go`.

## Rules written before the run (owner-decided 2026-12-04)
- **Cap: at most 9 questions,** as listed below. One retry is allowed **only** for a transport error (a reset or timeout before any answer), and it counts toward the 9. Never retry because an answer looked wrong.
- **Stop rule:** if any serving revision differs from the expected list, or a minimum is set anywhere, stop and report.
- **Every question is an observation,** with its expectation written below **before** it is asked. A different outcome is recorded, not retried. The owner decides at G1 whether it stays in tomorrow's live block.
- **The first question is the cold observation** (L-106): record it, and carry on whatever happens. Tomorrow relies on warm instances.

## The 9 questions (in this order; typed by the owner in the browser, signed in with `owner-laptop-6`)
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

## Facts fixed at G0, before any question (read-only)
- Q6's expected names, from the generator run offline (`generate.generate()` on the committed corpus, default parameters; no DB, no network): **Priya Castillo** and **Priya Kim**. No other technician has the first name Priya. Method check: the same run gives Diego Ellis and Diego Hughes, the names the live system showed on 2026-11-23 (`evals/results/rehearsal/2026-11-23/summary.md`, T1), so the offline run reproduces the loaded data.
- All nine count on the Pacific-time day 2026-12-04 (20:30 Central is 18:30 Pacific; the daily cap of 50 is global). Tomorrow's questions count on 2026-12-05 Pacific, a fresh day.

## Owner's G0 answers (2026-12-04, before any question)
- Paid Gemini balance: $6.12 (console, owner-read). Floor $5: passed.
- Deprecation page: owner-confirmed, no shutdown date for `gemini-3.5-flash-lite` (the assistant's runbook read also passed).
- Q9 wording: the same as Q8.
- Q7 wording, fixed before asking: "What is the SLA compliance for technician Priya Kim?"
- `ops-db` start command run by the owner at 20:34 Central (02:34Z).

## Owner's amendment during G1 (2026-12-04 21:02 Central, after Q2 and before Q2.5)
- **Cap raised from 9 to 10** (owner-decided). The transport-retry rule is unchanged and counts toward the 10.
- **Q2.5 inserted after Q2** (owner-decided); then Q3 to Q9 as planned.
- A valid reporting date-range question was considered first and dropped: the data window is 2023-09-04 to 2026-08-30 (`packages/schemas/src/schemas/reporting.py:53-54`), so "from September 2023" parses to 2023-09-01 and is refused at the start as well (`services/mcp_incidents/src/mcp_incidents/queries.py:93`).

| # | Question | Purpose | Expected (written before asking) |
|---|---|---|---|
| 2.5 | "Show examples of negative comments from last month." | A sentiment question with quoted examples (data dictionary example question) | Routed to sentiment, answered, verified. "Interpreted as" July 2026 (2026-07-01 to 2026-07-31; "last month" as of 2026-08-30). Up to 3 quoted negative comments with the negative share. The sentiment service starts cold here (first sentiment question tonight). QA was last used at 20:50 and may also have shut down (about 15 min idle), so a degraded "Not verified" (QA unavailable, as on 2026-10-28, L-106) is possible: recorded, not retried. |

## Owner's G1 decisions (2026-12-04 21:22 Central, after Q9)
- Q2.5 is recorded as an **owner-added question during the session** (the cap raised from 9 to 10 mid-session, owner-decided), not as pre-planned.
- Q&A lines, the owner's wording, no internal ids:
  - Refused: "The data covers September 2023 to 30 August 2026. When a question runs past that, the system refuses rather than quietly trimming the range. The weakness is that the message doesn't say what the data covers, so it reads like the user's mistake. It's a recorded limitation, with the fix planned. 'Last quarter' works."
  - Wrong period: "The 'Interpreted as' line shows what happened. It read 'full history' as no dates, so it assumed July. 'Verified' means the figures are right for the period shown. The date check did flag the mismatch, but it's advisory only. It's a recorded limitation, and it's why that line is on every answer."
- Priya pair kept as tested (Priya, then Priya Kim); "too few to compare reliably" and "assumed: the question named no dates" presented as features.
- Weather joins revenue. Live block, in order: SLA Northeast; S1; forecast (8 weeks); Southeast; revenue next quarter; Priya; Priya Kim; weather in Chicago. Q2.5 is a backup.
- Whole-monitor sharing stands; the conflict with `RUNBOOK_DEMO.md:168-171` (browser window only) goes to the post-demo PR.
