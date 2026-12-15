# D15: ADR-130 and the small-fix batch deployed, warm, with a screen-share demo (2026-12-15; owner session, ADR-110, ADR-122, ADR-127; assistant-drafted)

Owner present throughout. The owner ran every command that changed GCP state, at `!`, with the literal
project id. The assistant ran reads only. Times are UTC (the owner's machine is UTC-6). Plan: `plan.md`
(committed before the first live question). Ledger: `ledger.jsonl`.

## Result

**ADR-130 and PR #117 are deployed and live-checked. M1 to M10 all met their written expectations. No
rollback, no retake, no retry, no GATE D.** Build `669a7545-0abd-45ab-9384-726d2d08b5a5`, commit
`fc6f7d32cbcdf248af9a6ef9ba37de09f2dd3521` (PR #117's merge), `SUCCESS`, 17 of 17 steps. Pipeline `verify` 35 PASS,
0 FAIL; `verify.py --ipv4` from the owner's machine 35 PASS, 0 FAIL, 21 INFO, exit 0.

## Phase 0

- `main` clean and equal to `origin/main`; PRs #114 to #117 merged. The code diff `41a511b..HEAD` has 38 paths, all from PR #116
  or #117 except `deploy/RUNBOOK_DEMO.md` and `deploy/RUNBOOK_GRADING.md` (allowed: `deploy/**/*.md`).
- No deploy file sets `QA_INTERP_PROMPT` (so `qa_interp_v4c` is the code default); `QA_INTERP_MODE` is `advisory`; no
  `REPORTING_AS_OF_DATE` or `DATASET_WINDOW_*`; `web/package.json` pins `next` `16.4.5`; `web/public/robots.txt` exists.
- Model status: the `gemini-3.5-flash-lite` row on Google's deprecations page (the old URL answers 301 to
  `aistudio.google.com/docs/deprecations`; read through a fetch subagent, so model-extracted text): release July 21, 2026,
  shutdown "No shutdown date announced". The page says dates in the table are the earliest possible. Not a stop.
- Next.js: the newest advisory in `vercel/next.js` is dated 2026-11-03 and names `16.4.5`; none was published after 2026-12-15.
- Integration suite on the local database: 1127 passed, 0 skipped (`REQUIRE_INTEGRATION_DB=1`, `-rs`). Predictions fingerprint
  7,521 rows, `a340b82d…e259f`, equal before and after; `git status` clean.
- Trigger `disabled: true` and equal to the repo file; `ops-db` `STOPPED NEVER`. Rollback targets as expected: gateway `00006-9g9`,
  orchestrator `00013-4zd`, reporting `00011-6d5`, sentiment `00007-48n`, forecast `00007-svv`, QA `00008-p9l`
  (each 100%, `latestRevision` true, image tag `41a511b…`, no minimum). Retry log (`llm attempt failed`, 7 days): 0.

## `ops-db`, trigger, build

- `ops-db` start: operation 16:53:40Z to `DONE` 17:03:08Z (9 min 28 s); `RUNNABLE ALWAYS` on two reads (17:03:29Z, 17:04:46Z).
  Stop: operation 18:38:21Z to `DONE` 18:39:04Z; `STOPPED NEVER` on two reads (18:39:17Z, 18:40:35Z). **It ran
  1 h 45 min 24 s** from the start operation to the stop's `DONE`, against the 6-hour limit.
- Trigger enabled 17:06:18Z, run 17:07:27Z (build created 17:07:26Z), build finished 17:15:24Z, trigger disabled 17:16:08Z
  (audit log): enabled 9 min 50 s. Read back `disabled: true`, filters and substitutions equal to the repo.
- Build steps (`SUCCESS`, started 17:08:33Z): eight image builds (17:08:42 to 17:10:15), push to 17:11:20, render, deploys
  QA, sentiment, forecast, reporting, orchestrator, gateway (17:11:27 to 17:14:52), `verify` 17:14:52 to 17:15:24.
  `results.buildStepImages`: docker `sha256:fbc05705…`, python `sha256:5e2bdb1b…`, cloud-sdk `sha256:b38f2881…`, equal to ADR-121's pins.
- New revisions, each at 100%, `latestRevision` true, image tag `fc6f7d3…`, no minimum, `Ready=True`: gateway `00007-dcp`,
  orchestrator `00014-ffw`, reporting `00012-gz5`, sentiment `00008-xdw`, forecast `00008-9nk`, QA `00009-x8j`.
  `QA_INTERP_PROMPT` is not set in QA's environment. No `ERROR` or higher line from 17:06Z to the close; no start-up refusal; eight
  WARNING lines, all the `verify` runs' deliberate unauthenticated probes being refused.
- Public checks: `GET /robots.txt` on the gateway's deterministic host: 200, `text/plain`, body byte-identical to
  `web/public/robots.txt` (`User-agent: *`, `Disallow: /`). `GET /`: `x-robots-tag: noindex`.

## Warm period (ADR-122, RUNBOOK_DEMO section H)

Raised by the owner at 17:26:55Z (gateway) to about 17:27:15Z (QA) (audit log). H3 at 17:29Z to 17:31Z: (a) every service shows
`run.googleapis.com/minScale: '1'` and the template's `autoscaling.knative.dev/minScale: '0'` unchanged; (b) **no
`MANUAL_OR_CUSTOMER_MIN_INSTANCE` line for any service**: each service had its `DEPLOYMENT_ROLLOUT` instance (started 17:12:03Z to
17:14:42Z) still running with no shutdown line, which H3 (b) allows, and which is the first observation of what the runbook called
unobserved; (c) all nine containers' startup probes succeeded (from those rollout starts), none failed; (d) no `Shutting down` line;
no new revision (revision lists and `spec.traffic` equal the "before" state). First answer 2.9 s (H4 threshold 10 s).
Lowered 18:26:10Z (gateway) to 18:26:31Z (QA). H5 at 18:27:56Z: no service-level minimum; all six `Ready=True`; revision lists,
`spec.traffic` and `--format export` identical to the "before" state. **Warm duration 59 min 36 s** (first raise call to last
lowering call), about **$0.61** at $0.6156 an hour. The 4-hour limit was not close.

## Live questions (paid key; the owner typed each once)

Sign-in: gateway `POST /auth/exchange` 200 at 17:32:02Z (no id or link recorded). All routing `route_v6`; QA prompt
`qa_interp_v4c` on every judged answer. Interpretation columns are from the QA service's log (`interpretation judged`).

| id | Route | Outcome | Card | Interpretation (`faithful`, `differs_in`) | Calls | Cost | Browser time | Expectations |
|---|---|---|---|---|---|---|---|---|
| M1 | reporting | answered | verification line shown | true, [] | 3 | $0.001820 | 2.9 s | **met** (141 of 160, 88.13%, 2026-07-01 to 2026-07-31; no trim) |
| M2 | reporting | answered | verification line shown | true, [] | 3 | $0.001982 | 2.9 s | **met** (2,067 / 18,063, 11.4433; exact trim sentence; Period "(trimmed: …)") |
| M3 | reporting | answered | verification line shown | true, [] | 3 | $0.001803 | 2.8 s | **met** (northeast 595, southeast 563, central 504, west 405; no "assumed"; no trim) |
| M4 | sentiment | answered | verification line shown | true, [] | 3 | $0.001714 | 3.3 s | **met** (2026-03-01 to 2026-08-30; 340 comments; 3 flagged; p = 0.1950) |
| M5 | sentiment | answered | verification line shown | true, [] | 3 | $0.001699 | 2.8 s | **met** (173 comments; exact trim sentence; **"1 comment (0.6%) is low-confidence and flagged for review"**, F4) |
| M6 | reporting | `not_available` | no verification line | not run (no model call) | 2 | $0.001439 | 1.9 s | **met** (backwards template; "(end before start)") |
| M7 | reporting | `not_available` | no verification line | not run (no model call) | 2 | $0.001352 | 1.8 s | **met** (outside-data template; "(outside the data)") |
| M8 | reporting | `not_available` | no verification line | not run (no model call) | 2 | $0.001293 | 1.9 s | **met** (text equals `NOT_SUPPORTED_TEXT`; no Period part) |
| M9 | forecast | answered | verification line shown | true, [] | 3 | $0.001445 | 3.0 s | **met** (8-week forecast, unchanged; no cold start) |
| M10 | reporting | `not_available` | no verification line | true, [] | 3 | $0.001752 | 2.6 s | **met** (F2: "Interpreted as: Area: incident reporting · Measure: not recognised · Region: all regions"; "measure" once) |

- **"Card" column:** whether the card showed its verification line ("Figures checked for the request as interpreted…"). The `qa_status` field itself was not read in this session; the QA verdict in the logs was `pass` on every one of these.
- **ADR-130's point.** M2 to M5 read `faithful` with an empty `differs_in`; `qa_interp_v2` flagged `["dates"]` on all four of the same questions on 2026-12-14.
  No `dates` appeared on any reporting or sentiment answer. This says v2's false `dates` flag is gone on four correct answers (one run each).
  It is not evidence that the check catches a wrong period: v4c does not judge the period for past figures or customer feedback (L-74's claim rule).
  M9 (a forecast, where the period and horizon are judged) is the one judged-period result.
- **Legend and chip:** the chip read "Interpretation check (advisory): <word>" on every answered question and on M10; the legend, pasted
  on M2 and M3, equals the shipped text (`web/app/lib/journey.mjs`) and the data dictionary's latest note word for word; the owner
  reported that it also showed on M1. Not pasted on M4 to M10 (the owner was asked to skip it).
- **F4:** M5's flagged sentence is singular. **F2:** M10's line reads "Measure: not recognised" once.
- **Not testable live:** F1 (a non-JSON reply), F3 (enforce mode only), F5 (a degraded period decline). Evidence is PR #117's tests.
- **M10 and the legend (owner-decided 2026-12-15):** M10 was a decline for an unsupported measure, and the interpretation check ran
  on it (`faithful: true`, 3 calls). The legend's "not run" example ("for example because the question was declined or needed
  clarifying") is therefore inaccurate. Recorded as a known wording error under data dictionary §6 rule 10; the UI is unchanged.
- **Caps:** 10 of 14 questions, 27 of 55 model calls, $0.016299 of $0.10 at list price. The two `verify` runs, outside the caps:
  6 calls, $0.003664 (pipeline $0.001856, local $0.001808).

## The owner's screen-share demo (owner-decided; counts only)

The owner reported the start as 12:00 local, which is 18:00Z, to the hour only. The first `/api/ask` request in the gateway log is
18:04:13Z and the last 18:20:40Z. The owner's "close" arrived before 18:25:16Z, the assistant's first clock read after it (the
assistant had told the owner "about 18:20Z" without reading the clock). Signed in as `owner-laptop-7`; no one else signed in
and no invite was created. The assistant made no model call and ran no read during the demo, and did not read or record its questions or answers.
- **10 `/api/ask` requests**, all HTTP 200 at the gateway. Orchestrator outcomes: 6 answered (2 reporting, 2 sentiment, 2 forecast),
  2 `needs_clarification`, 2 `declined` out of scope.
- **`qa_status` is not in the gateway or orchestrator logs** (the gateway line carries only the HTTP status; the orchestrator's carries
  the outcome and route). The QA service's log shows 7 verdicts `pass` and 7 interpretations judged, all `faithful`; the other 3 requests
  (the two out-of-scope declines and one ambiguous clarification, 1 call each) never reached QA, so their `qa_status` is the code default
  `not_applicable`: their response paths pass none (`services/orchestrator/src/orchestrator/app.py:168` and `:646-653`); the value was read from the code, not from a log. The 7th verdict is inferred to be the other
  clarification (route reporting, 3 calls), which therefore ran the interpretation check.
- **24 model calls, $0.013207** at list price (orchestrator log totals). No `ERROR` line.
- Gateway caps: 10 requests before the demo (this session's) and 10 during, 20 of the 50 a day by the gateway's in-process count
  (per instance, reset on a restart, L-88). Per-invite: 30 an hour; the demo's 10 asks plus the session's 10 in the hour from 17:32Z stayed under it.

## Deviations and slips

- **A write attempt by mistake:** `gh api … -f per_page=5` without `-X GET` became a POST to create a repository security advisory on `vercel/next.js`; GitHub refused it (403), nothing was created. It was re-run as an explicit GET.
- **A mistaken tool call:** while writing the window-log entry the assistant called an unrelated artifacts tool (`edit_version`) with a placeholder slug and no edits, instead of the file-edit tool. The server rejected it (HTTP 400, invalid slug); no artifact was read, created or changed. Nothing in this repository or in GCP was involved.
- **A denied shell call:** the first attempt to append the window-log entry through a shell heredoc was denied by the auto-mode check, which gave no reason; the text quoted the owner's `gcloud sql instances patch` commands, which that check's rules name. The command ran nothing. The entry was then written with the file-edit tool; no gcloud command was involved.
- `verify.py`'s first run lacked its environment (`FAIL configuration`, no check ran); the `sed` CRLF slip on the enabled trigger file (remade byte-exactly); the "before" state captured before Gate W's "go"; Gate W's "go" given by running the command; the demo-close time stated without a clock read; `plan.md` committed before the scan; the deprecations page read through a fetch subagent; the stale `qa.yaml` comment (not changed). Detail: `docs/deploy-window-log.md`, 2026-12-15.

## Close

Retry log (`llm attempt failed`), 1 day: 0. Closing state read 18:40Z: six services on the new revisions at 100%, `latestRevision`
true, no minimum; trigger `disabled: True`; `ops-db` `STOPPED NEVER`. Paid balance **$5.52 before** (owner-read, Gate A) and
**$5.48 after** (owner-read, 2026-12-15): a $0.04 fall against $0.033 at list price for everything the key was used for (27 + 6 + 24 = 57 calls).
The invite `owner-laptop-7` expires on its own tomorrow; revoking it earlier is the owner's choice, in the owner's own terminal.
