# Runbook: the live demonstration (ADR-117 item 6)

*2026-12-14 (ADR-129; owner-decided 2026-12-14; assistant-drafted.)* **The paid-balance floor is $1.50, not $5.** The lines below that say "$5 or more" (the preconditions and the 2026-11-23 preflight) are left as written; for any owner session the minimum is now $1.50 or more, read in the console first.

*2026-12-08 (owner-decided 2026-12-06; assistant-drafted.)* **Historical from 2026-12-06 (ADR-127).** The demonstration ran on 2026-12-05 (`evals/results/demo/2026-12-05/`). This runbook is no longer maintained, and its superseded lines are left as written, including "No slides", the "browser window only" sharing lines, the tab list and segment 6a (ADR-125, ADR-126). **Still true for any future session:**
- Section H's warm-instance procedure, as observed on 2026-11-23 (section H's note of that date) and 2026-12-05 (`evals/results/demo/2026-12-05/summary.md`).
- How long instances take to start. 2026-11-23: 72 to 92 s after each service's own `--min` call (`evals/results/rehearsal/2026-11-23/summary.md`). 2026-12-05: 86 s after the first call, with all probes passing about 2 minutes after it (`evals/results/demo/2026-12-05/summary.md`).

**Superseded:** section H's `!` forms set shell variables (`P=...`). Since 2026-12-04, `!` commands use the literal project id, no shell variables and `--quiet` on Cloud SQL patches, each confirmed by a read-back (ADR-127).

Written 2026-10-29 (ADR-117 item 6; owner inputs 2026-10-29; assistant-drafted). Not yet run. Windows
PowerShell 5.1, from the repo root, with `.venv` built. Every `gcloud` command carries `--project`.

*2026-11-30 (ADR-125; owner-decided 2026-11-30; assistant-drafted.)* **ADR-125 (2026-11-30): a PowerPoint deck replaces the repository tabs for the framing parts of Part 1; the walk-through stays live.** The tab list, segment 6a and the related Q&A guidance are superseded and will be rewritten when the deck is final. On 12-04, test sharing a whole monitor, and skip the tab click-through.

**Owner inputs, 2026-10-29.**
- **Format:** live over Zoom, the owner sharing the screen.
- **Slot:** 60 minutes. Part 1 is a 30-minute overview. Part 2 is 10 to 20 minutes of instructor questions. The
  instructor holds the remaining 10 to 20 minutes as a buffer. **This plan does not use the buffer;** it is
  there only for recovering when something goes wrong.
- **No recording** (owner, 2026-10-29; ADR-119). The demonstration runs live, and nothing stands in for it.
- **Date and time:** Saturday 2026-12-05, 14:00 to 15:00 US Central (ADR-123). Slots are announced about 11-15 to 11-22 and the owner chooses. **Prefer a slot
  inside Window B** (2026-12-01 to 12-12, ADR-107). A slot outside it means a new ADR to move the window.
  - *2026-11-12 (ADR-122; owner-decided; assistant-drafted.)* The warm instances of section H apply whatever the slot's date. A slot before 2026-12-01 still needs its own window ADR before section A's day-before steps are run (note under A1).
- **No slides** (ADR-117). The visual aids are the system's own pages (landing, How it works, Evaluation
  results), the public repository and the evaluation report.
- **Rehearsal:** the narration is rehearsed offline with the tabs. The only live run-through is A3, the day
  before.

*2026-11-23 (ADR-123, ADR-124; owner-decided 2026-11-23; assistant-drafted.)* **The slot is set, and it changes what the lines above say.**
- **Slot:** Saturday 2026-12-05, 14:00 to 15:00 US Central, the only date offered. It is inside Window B, so no window ADR is needed (ADR-107; ADR-119 item 5). The final package (code, documentation packet and demonstration) is due 2026-12-05 at 23:59 Central.
- **Format (owner):** one hour. Part 1 is a presentation of at most 30 minutes. Then come 10 to 20 minutes of instructor questions or requested demonstrations of features not covered in Part 1. This is the owner's latest statement of the slot. The lines above, from 2026-10-29, call the instructor's remaining time a buffer, and are not edited.
- **Part 1 must cover (the course agenda, as the owner gave it):** an overview of the project and its objectives; key design decisions; the success criteria; a walk-through of the application covering all features promised at the start of the term; key metrics that prove the success criteria were met.
- **Evaluation criteria (as the owner gave them):** knowledge of the project as a whole; answers questions effectively; presents with confidence; delivery of all promised features as agreed in the detailed requirements analysis (group-level grade); quality of the presentation per the rubric (group-level); quality of each student's presentation (individual-level). The project is solo, so the group-level grades rest on the owner.
- **What the grader reviews (owner-stated):** the live presentation, followed by the code, the revised project documents and a "final risk management assessment". **The "final risk management assessment" is the risk content of the weekly status reports; there is no separate submission (owner, from the instructor, 2026-11-23).**
- **Rehearsal and check:** the full rehearsal is 2026-11-23, and the day before has a short check (ADR-123; the note under A3).
- **No grader invite** for Window B (ADR-124). A1's grader-invite bullet and A5's "ask the grader" line no longer apply. `ops-db` is not run for the whole window: it is started and stopped in two sittings, 2026-12-04 and 2026-12-05. A1 ("Open Window B") and G ("Close the window") are read with that and with the note of 2026-11-23 in `RUNBOOK_GRADING.md`.
- **The owner invite** is `owner-laptop-6`, created 2026-11-23, expiring 2026-12-07 (owner-reported; the link is held by the owner and is not recorded here).
- **Segment timings are provisional.** They are set from the timed rehearsal of 2026-11-23 (the note under D).
- **Clock times for demonstration day, 2026-12-05** (T = 14:00 Central; the offsets are those of section H and the A5 note):

  | Offset | Central | What |
  |---|---|---|
  | T−75 | 12:45 | `ops-db` read, and started if it is not running (H1; `RUNNABLE ALWAYS` read 6 min 47 s after the start on 2026-11-11, the operation `DONE` after 9 min 29 s); the paid balance (A1); the cap headroom read (A5 note) |
  | T−60 | 13:00 | capture the state, raise `--min=1` (H2) |
  | T−55 | 13:05 | the readback, four reads (H3) |
  | about T−35 | 13:25 | the second cap headroom read (A5 note: again before the T−30 smoke check) |
  | T−30 | 13:30 | the smoke check, three questions, before joining Zoom or sharing (H4) |
  | T | 14:00 | Part 1 starts (at most 30 minutes) |
  | about T+30 | 14:30 | Part 1 ends; the instructor's questions begin (10 to 20 minutes) |
  | after the questions | about 14:40 to 14:50; not a fixed time | lower to default and read back (H5), then stop `ops-db` (ADR-124). Lower only after the instructor ends the questions. |
  | T+60 | 15:00 | the slot ends |

**Deadline:** one owner deploy session before 2026-11-09 (Preconditions).

```powershell
$P  = 'a2a-agentic-service-ops-gcp'
$R  = 'us-central1'
$N  = '587647038690'
$G  = "https://ops-gateway-$N.$R.run.app"   # the deterministic host: the only one invites may carry
$S  = "projects/$N/secrets/gateway-invites"
```

**Sources used.** Every figure below is copied from a document named beside it. A fact the documents do not
hold is `[TBD]`, and a thing only the owner can say is `[OWNER]`. Nothing here comes from memory.

---

## Preconditions: read this before anything else

The plan below needs a live system that the records say does not yet exist. **One owner deploy session, before
2026-11-09,** puts it right. There is no recording and no rehearsal session (owner, 2026-10-29).

1. **The session uses the `owner-laptop-3` invite.** It expires 2026-11-09 23:59 (ADR-118,
   `docs/sprint-log.md`), so the session must end before then. Window B needs a new owner invite and the grader's
   (`RUNBOOK_GRADING.md`, "Open the window", steps 3 and 4).
2. **What the session does.**
   - **Deploys the L-105 fixes and the Evaluation results page.** Build `0b96ca2a` (commit `b6fa907`) deployed on
     2026-10-28 without them (`docs/sprint-log.md`, 2026-10-28: "The evaluation-results page and the
     demonstration runbook ... were not part of this deploy"; 2026-10-29: "merged, not deployed"; L-105,
     2026-10-29: "Deploys in the next window"). ADR-117 allows it: "Item 4 may deploy in a second small window if
     it misses the first." The deploy follows `RUNBOOK_V.md` and the 2026-10-28 procedure in
     `docs/deploy-window-log.md`. It ran on 2026-10-30 (`docs/deploy-window-log.md`, 2026-10-30). This runbook does not run it.
   - **Takes a current screenshot of each live example,** in light theme, at the browser zoom chosen in A4, from
     the signed-in page: the SLA answer, the answer journey, the sentiment answer, the forecast answer, the
     clarification ("How's the Southeast doing?") and the revenue decline. Save them under
     `docs/screenshots/demo-session-2026-10-30/`, one file per example. They replace the 2026-10-23 screenshots,
     which predate the deploy. They are committed in a later change.
3. **The session is an ADR-110 owner verification session.** `ops-db` is started and stopped in one sitting, with
   no grader invite and the paid balance at **$5 or more**, checked in the console (ADR-110). It gets a dated
   entry in `docs/deploy-window-log.md`. Run `RUNBOOK_GRADING.md`, "Open the window" steps 1 and 2 and the smoke
   check (step 5), and "Close the window" steps 2 to 4. Steps 3 and 4 of opening (a grader invite; renewing the
   owner's) are skipped: `owner-laptop-3` is the invite.
4. **Check whether the deploy has happened** (read-only; also a quick check before Window B):
   ```powershell
   curl.exe -4 -s -o NUL -w "%{http_code}`n" "$G/results/"
   gcloud run services describe ops-gateway --region $R --project $P --format "value(status.latestReadyRevisionName)"
   ```
   `200` from the first line means the page is served. The second line read `ops-gateway-00003-fgd` after the
   2026-10-28 deploy (`docs/deploy-window-log.md`, phase 2); the same name now means nothing newer has deployed.
   The trailing slash matters: the gateway redirects `/results` (L-105).
5. **If the deploy has not happened by the demonstration,** tab 3 does not exist. Show
   `docs/screenshots/results-page-2026-10-29/results-light-1280.png` and the report on GitHub (tab 5), and say so.

*2026-10-30 (deploy session; owner present; assistant-drafted.)* The deploy session ran on 2026-10-30 (`docs/deploy-window-log.md`, 2026-10-30): `/results/` is served, the L-105 fixes are live, and the screenshots are in `docs/screenshots/demo-session-2026-10-30/`. Item 2 is done; item 4's check now reads `ops-gateway-00004-zqw` (and `/results/` answers 200); item 5 applies only if the deploy is rolled back. **The system as left has an open failure (L-106): after an idle gap, a cold start of the reporting service or of QA can fail. Read section F before relying on a live run.** `owner-laptop-3` expires 2026-11-09 23:59.

*2026-11-12 (audit finding F-04, `docs/audits/2026-11-11-project-audit.md`; owner-decided; assistant-drafted.)* **The state as of 2026-11-11, replacing the stale lines above** (the audit's line numbers, at `0bab705`: the deadline at 19, the invite and revision names at 36-40, 64-65, 70 and 72, and, further down, the L-106 note and the ADR-120 note under section F).
- **The deploy sessions are over.** The ADR-120 deploy ran on 2026-11-11 as build `8b6493d8-5004-4e9a-9627-4e68a9dab296` at commit `8ec22db` (all 17 steps `SUCCESS`; ADR-121's pinned step images passed their first live run; `docs/deploy-window-log.md`, 2026-11-11; `evals/results/l106/2026-11-11/summary.md`). The 2026-11-09 deadline and the `owner-laptop-3` invite are history. Service code is frozen until after the demonstration (owner-decided 2026-11-11, `docs/sprint-log.md`), so `main` keeps matching `8ec22db`.
- **The six serving revisions, each at 100%:** gateway `ops-gateway-00005-m67`, orchestrator `ops-orchestrator-00012-t27`, reporting `ops-reporting-00010-xtq`, sentiment `ops-sentiment-00006-8jp`, forecast `ops-forecast-00006-nsf`, QA `ops-qa-00007-w9l` (read from the live services on 2026-11-12; the same names as `summary.md`). So item 4's gateway check now reads `ops-gateway-00005-m67`; a different name means something deployed after this note.
- **ADR-120 is deployed, and L-106 is open.** The owner-decided status line (2026-11-11): "Open; not reproduced on either configuration. … 0 of 8 starts of the pair failed … P2 (a retry after a degraded first answer) was not exercised. L-106 is neither reproduced, nor mitigated, nor fixed; ADR-120 is deployed and untested against the failure." So the "Not yet verified" in the ADR-120 note under section F is superseded: the cold-start test ran and passed its pre-registered verdict, and a retry after a degraded answer has still never run. **Read section F's L-106 guidance with that status, and section H for what ADR-122 does about it.**
- **Minimum instances are not set** (the "No minimum instances are set" line in section C and the L-106 note under section F say so, the latter with "listed for the next session"). ADR-122 sets them for the rehearsal and the demonstration only (section H).
- **The owner invite `owner-laptop-5` expires 2026-11-13** (17:10:59Z, as the owner read it; `summary.md`, "Rulings and disclosures"). No rehearsal or slot can fall before then (slots are announced about 11-15 to 11-22), so **a new owner invite must be made before the rehearsal:** on the rehearsal day, as step 4 of "Open the window" in `RUNBOOK_GRADING.md`. The expired one needs no revoke. No invite link or id is written here.

**Order:** deploy session (before 11-09) → Window B (grader invite, owner invite) → demonstration. The
demonstration's date is 2026-12-05, 14:00 Central (ADR-123). The slots are announced about 11-15 to 11-22 and the owner chooses. **Prefer a
slot inside Window B (ADR-107).** A slot outside it means a new ADR to move the window.

---

## A. The day before

1. **Open Window B** with `RUNBOOK_GRADING.md`, "Open the window", or confirm it is already open. Use
   `$end = [datetime]'2026-12-12 23:59'` (the file's own note for Window B).
   - Paid balance at **$5 or more**, read in the console (step 1; there is no API).
   - `ops-db` started and `RUNNABLE ALWAYS` (step 2).
   - The grader's invite, expiring 12-12 (step 3).
   - The owner's invite (step 4).
   - The smoke check (step 5). It also confirms the trigger is still disabled.

   *2026-11-12 (ADR-122; assistant-drafted.)* **A slot before 2026-12-01.** This step opens Window B, which ADR-107 puts at 12-01 to 12-12. A slot outside it needs its own window ADR first (ADR-119 item 5; the note at the top), and none exists. Do not run this step early on the strength of this runbook. ADR-122 itself (section H) applies whatever the date, but it needs `ops-db` running, so an earlier slot's window ADR must also cover starting it.
2. **Check the deprecations page for `gemini-3.5-flash-lite`** (L-104, R-15). The 2026-10-28 reading was the
   table row `gemini-3.5-flash-lite | July 21, 2026 | No shutdown date announced`, fetched with `curl`, the row
   itself and not a summary (`docs/deploy-window-log.md`, phase 0).
   ```powershell
   curl.exe -s -o "$env:TEMP\deprecations.html" https://ai.google.dev/gemini-api/docs/deprecations
   Select-String -Path "$env:TEMP\deprecations.html" -Pattern 'gemini-3.5-flash-lite' | Select-Object -First 3
   Remove-Item "$env:TEMP\deprecations.html"
   ```
   Read the row. **If it now names a shutdown date before the demonstration, stop.** Changing the model is a new
   decision (L-104: "This must be done before any role moves to a model newer than 3.5 Flash-Lite", and the
   evaluated system includes `temperature=0.0`). Do not change a model in the days before a demonstration.

   *2026-11-12 (audit finding F-01; owner-decided; assistant-drafted.)* **Use the new address, and treat "no row found" as a failed check.** `https://ai.google.dev/gemini-api/docs/deprecations` now answers `301` to `https://aistudio.google.com/docs/deprecations` (read 2026-11-12 with `curl -s -o /dev/null -w "%{http_code} -> %{redirect_url}"`). The `curl.exe -s` above, with no `-L`, saves a page with no table, so `Select-String` prints nothing, which reads like "no shutdown date". Fetch the new address with `-L` and read the row itself, not a summary:
   ```powershell
   curl.exe -sL -o "$env:TEMP\deprecations.html" https://aistudio.google.com/docs/deprecations
   Select-String -Path "$env:TEMP\deprecations.html" -Pattern 'gemini-3.5-flash-lite' -Context 0,3 | Select-Object -First 1
   Remove-Item "$env:TEMP\deprecations.html"
   ```
   **Expected** (assistant, `curl -sL` returned 200 with the table as raw text, 2026-11-12): the first match is the model's row, with the next lines "July 21, 2026" and "No shutdown date announced". Owner-read 2026-11-11: no shutdown date for `gemini-3.5-flash-lite`, listed as active. **The check fails if nothing prints, and it fails if the second line after the model name is not "No shutdown date announced".** Later matches on that page are other models' replacement columns and a notice about `gemini-2.5-flash`, not this row. If a shutdown date appears before the demonstration, the stop rule above applies unchanged.
3. **Run the whole of Part 1 once on the live system, timed** (the same signed-in browser, the same order as
   section D). **This is the only live run-through.** The narration is rehearsed offline with the tabs.
   - Write down the elapsed time the page shows for each question ("Answered in N.N s", data dictionary §6
     rule 7) and which questions were cold.
   - Note any example that misbehaves (rule 9: replace or remove it, and add a dated note there).
   - Part 1 asks 5 questions (A5). Do the two examples Part 1 does not use ("Which incident types were most
     common in July 2026?" and "Show examples of negative comments from last month") only if you want them ready
     for the instructor's questions.

   *2026-11-12 (ADR-122; owner-decided at gate W-G2; assistant-drafted.)* **This day is also the rehearsal of the warm-instance procedure (section H),** so demo day is not its first run. Run it for real, by the person who will run it on demo day, in this order, so L-106's next cold-start observation is kept (`docs/evaluation-report.md`, L-106, "Next step"; R-05, update 2026-11-11):
   1. `ops-db` up (H1), the minimums still at 0, and the services idle for 20 minutes or more.
   2. **Part 1 as written above, cold and timed.** This is the observation L-106 and R-05 name: record each "Answered in N.N s", which questions were cold, and any degraded answer.
   3. **Wait until every service has gone cold again:** about 15 minutes after the last Part 1 request each instance shuts down (`summary.md`, "Idle shutdowns"), so wait 20 minutes, and confirm with H3 (d)'s read (`Shutting down`, each service) using the time Part 1 began in place of `$t0`. **Without this wait the minimums are raised on services that are still running,** and H3 (b) may show no start line with the minimum's reason (the caveat in H3 (b)), so demo day would be the first observation of it, which defeats the rehearsal.
   4. Then H2 to H5 in full: capture, raise, readback, the three-question smoke check, **a 20-minute wait and one reporting question** (it must answer in seconds: a warm instance has to outlive the idle shutdown of about 15 minutes that every instance hit on 2026-11-11, `summary.md`, "Idle shutdowns"), lower, readback. **Record how long the six `--min` updates take** (on 2026-10-14 each `gcloud` call took 1 to 4 minutes, as noted in F) and what the `describe` shows, so the annotation name and the no-new-revision claim are observed, not assumed (ADR-122, Consequences).
   The rehearsal's warm period is about 1.5 hours, about $1 at list price; the wait in step 3 adds about 20 minutes of the evening, and no cost.
   *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **The full rehearsal is today, 2026-11-23, and the day before gets a short check.** "The day before" and "the only live run-through" in this step, and in the lines above it, are superseded.
   - **2026-11-23, in the afternoon, after the pull request that records ADR-123 is merged:** the sequence of the 2026-11-12 note above (Part 1 cold and timed; wait until every service has gone cold; then H2 to H5), run by the person who will run it on demonstration day. **It is an owner verification session under ADR-110, not Window B.** The paid balance is checked first (read 2026-11-23: $6.15, owner-reported; $5 or more is needed). `ops-db` is started first (H1) and **stopped after the minimums are lowered and read back.** No grader invite is created. The session gets an entry in `docs/deploy-window-log.md`. A1's steps for opening Window B are not run. The owner invite `owner-laptop-6` is the invite. The rehearsal also clicks through segment 6a's tabs for real, times each segment of Part 1 to set the provisional timings (the note under D), and records the zoom for A4.
   - **Friday 2026-12-04, 09:00 Central, about an hour, with no warm instances:**
     1. Start `ops-db` first (H1; allow about 7 to 10 minutes, as on 2026-11-11), and stop it after the check (ADR-124).
     2. **Preflight, read-only:** the six serving revisions against the list in the 2026-11-12 note under Preconditions (a different name means something deployed); the paid balance, in the console ($5 or more, A1); the owner invite's expiry (`owner-laptop-6`, 12-07; `scripts\invites.py --secret $S list` prints no hashes); and the model deprecations page for `gemini-3.5-flash-lite` (A2's `curl.exe -sL` read; it fails if nothing prints).
     3. **One cold question,** once `ops-db` is up and the services have been idle for 20 minutes or more: one reporting question, timed. Record "Answered in N.N s" and any degraded answer. This is the L-106 observation of that day (R-05 and L-106, notes of 2026-11-23).
     4. **A click-through of the "What's behind the agents" tabs** (B2, tabs 7 to 15, shown ones and shown-only-if-asked ones alike): each opens, and each anchor lands on its heading.
     The minimums are not raised on 12-04, and its questions count on its own Pacific-time day (A5).

*2026-11-23 (owner-decided 2026-11-23; assistant-drafted.)* **Add to the 12-04 check: a timed solo run-through of Part 1, with segment splits, and no warm instances.** The rehearsal of 2026-11-23 recorded no splits, so its P-E was not scored. **Order matters:** run it after step 3 above (the one cold question) and the step 4 tab click-through. Its own live questions would warm reporting, QA and the orchestrator and lose L-106's cold observation if they came first. Its sentiment and forecast questions will still start cold, so those segments will read longer than on demonstration day. Its five live questions count toward 12-04's Pacific-day cap (A5), and `ops-db` is already up for the check. Start a stopwatch or a phone timer at each segment and send the splits, **and note each cold wait in the splits** (a live question that starts a cold service), so the talking time can be read net of it.

*2026-11-23 (owner-decided 2026-11-23; assistant-drafted.)* **Also add to the 12-04 check: a screen-share test on Zoom.** The demonstration is on a Zoom call hosted by the instructor, and the owner joins as a guest, not the host. Test three things: sharing the browser window only (not the whole screen); setting the browser zoom for readability on a shared screen (A4's `[TBD]`); and that the session survives, signed in before sharing (B1: redeem the invite first and check the address bar shows no `#invite=...`).
4. **Zoom check.**
   - Join a test meeting from a second device (a phone is enough).
   - Share the browser **window**, not the whole screen.
   - On the second device, confirm the code-style text and the source paths on the results page are readable.
     Set the browser zoom to what makes them readable (125% is a starting point). `[TBD]`: the zoom that worked.
   - **Use light theme.** The UI has no theme switch: `web/app/globals.css` follows `prefers-color-scheme`, so set
     Windows (and the browser, if it overrides) to light. Light holds up better under video compression (owner
     input).

*2026-11-23 (owner-reported 2026-11-23; assistant-drafted.)* **Zoom: not recorded.** The rehearsal did not run the zoom check. The demonstration is on a Zoom call hosted by the instructor, and the owner joins as a guest, not the host. A4's browser-zoom `[TBD]` stays open, to be set at the 12-04 check (the note under A3).
5. **Count the model questions** against the daily cap. **ADR-097's cap is global, not per invite.**
   - **The daily cap** is **50 questions, counted by Pacific-time day, shared by every invite** (ADR-097; ADR-107
     keeps it at 50). **So the grader's questions on the same day do draw on the owner's 50.** If the grader works
     on the day of the demonstration, the demonstration can hit the cap. The grading is expected around 12-05
     (ADR-110, ADR-107).
   - **Every accepted question counts toward the 50, including a clarification, a decline and an error.** The
     gateway calls `daily_cap.take()` before it forwards the question, and nothing refunds it afterwards
     (`services/api_gateway/src/api_gateway/app.py`, the `ask` route). "Accepted" means it passed the session
     check, the body check and the hourly check, which run first.
   - **The per-invite cap** is **30 an hour** (ADR-107; the pre-6.5 build already carries it, evaluation report
     §2). It is keyed by invite id (ADR-097, note of 2026-10-12), so the grader's use does not touch the owner's
     hourly count. The hourly check runs before the daily one, so a question the daily cap refuses has already
     counted toward the hour. The sources do not say how the hour is measured, so this runbook does not either.
   - **Both counters are per instance and reset on a cold start** (L-88), so the cap is approximate. It is not an
     exact ceiling in either direction.
   - **The count for the demonstration day**, using the per-question model calls of 2026-10-28
     (`docs/deploy-window-log.md`, phase 4: 3 calls for an answer, 1 for a clarification or a decline):

     | Item | Questions | Model calls |
     |---|---|---|
     | Warm-up (C): reporting, sentiment, forecast | 3 | 9 |
     | Re-warm at segment 3 (C): the same three | 3 | 9 |
     | Part 1 live: SLA, sentiment trend, forecast, "How's the Southeast doing?", "What will revenue be next quarter?" | 5 | 11 |
     | **Part 1 with both warm-ups** | **11** | **29** |
     | Instructor's own questions, margin (my assumption: up to 10) | 10 | up to 30 |
     | **Total** | **21 of 50** | **about 59** |

     The "Show the answer journey" panel reuses the SLA answer and asks nothing. The list-price cost of Part 1 is
     about $0.006 (the five 2026-10-28 costs summed: $0.001792 + $0.001589 + $0.001516 + $0.000562 +
     $0.000507). The per-request cap is $0.02 (evaluation report §4.7). At 21 questions the hourly cap of 30 is
     not reached if they fall inside one hour.
   - **The day-before run** (5 questions) falls on a different Pacific-time day, so it does not draw on the
     demonstration day's 50.
   - **Before the demonstration:** `[OWNER]` ask the grader whether they plan to use the system that day, or
     choose a day they have said they will not.

*2026-11-12 (audit finding F-39; ADR-122; assistant-drafted.)* **The cap table above omits three questions the runbooks prescribe, and ADR-122 removes one.**

| Item | Questions | Model calls | Source |
|---|---|---|---|
| The table above, as written | 21 | about 59 | this step |
| + the idle-gap reporting question | 1 | 3 | the note at F, "ask one reporting question after a quiet period" |
| + the smoke check "How many incidents last quarter?" | 1 | 3 | `RUNBOOK_GRADING.md`, "Open the window", step 5 (counts toward the day only if Window B is opened that Pacific day) |
| + the recovery sequence's smoke check | 1 | 3 | F, recovery step 4 (only if recovery runs) |
| **As written, worst case** | **24 of 50** | **about 68** | |
| − the segment-3 re-warm (ADR-122 replaces it, the minimums being raised, H; owner-decided at gate W-G2) | −3 | −9 | C |
| **With ADR-122, worst case** | **21 of 50** | **about 59** | H4's smoke check keeps the warm-up's three |

Per question: 3 model calls for an answer, 1 for a clarification or a decline (as above). The idle-gap question cannot run cold while the minimums are 1 (note at F), so on demo day it is not asked; it is kept in the worst case as margin.

**Reading the headroom, read-only (no model call).** The gateway's counter is in process and cannot be read (L-88). The request log gives an upper bound: POST requests to `/api/ask` since Pacific midnight. It over-counts, because requests refused before the cap (no session, a bad body, the hourly cap) are logged too. **Validated 2026-11-12 against 2026-11-11:** the filter returned 18 requests, all HTTP 200, and `summary.md` ("Spend against the caps") records 18 questions through the gateway that day. Pacific midnight is 08:00Z under PST (2026-11-01 to 2027-03-14). Headroom is 50 minus the count; if it is below the worst case above, the cap, not the services, is today's risk (F, "The daily cap is reached"). Run it at T−75 and again before the T−30 smoke check (H).

PowerShell, the owner's terminal (read-only; the assistant may run it too):
```powershell
$pac   = [TimeZoneInfo]::FindSystemTimeZoneById('Pacific Standard Time')
$today = [TimeZoneInfo]::ConvertTimeFromUtc((Get-Date).ToUniversalTime(), $pac).Date
$since = [TimeZoneInfo]::ConvertTimeToUtc($today, $pac).ToString('yyyy-MM-ddTHH:mm:ssZ')
$f = 'resource.type="cloud_run_revision" AND resource.labels.service_name="ops-gateway" AND log_id("run.googleapis.com/requests") AND httpRequest.requestMethod="POST" AND httpRequest.requestUrl:"/api/ask" AND timestamp>="' + $since + '"'
(gcloud logging read ($f -replace '"','\"') --project $P --limit 500 '--format=value(timestamp,httpRequest.status)' | Measure-Object -Line).Lines
```
One line for the `!` prompt (Git Bash; `TZ=PST8` is the fixed UTC−8 that holds from 2026-11-01 to 2027-03-14):
```
SINCE=$(date -u -d "$(TZ=PST8 date +%Y-%m-%d) 08:00" +%Y-%m-%dT%H:%M:%SZ); gcloud logging read "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"ops-gateway\" AND log_id(\"run.googleapis.com/requests\") AND httpRequest.requestMethod=\"POST\" AND httpRequest.requestUrl:\"/api/ask\" AND timestamp>=\"$SINCE\"" --project a2a-agentic-service-ops-gcp --limit 500 '--format=value(timestamp,httpRequest.status)' | wc -l
```

## B. 30 minutes before

1. **The browser.**
   - A fresh profile, or a hard reload (L-105: until the fix is deployed a returning browser can show the
     pre-deploy UI; the owner saw exactly that on 2026-10-28).
   - **Redeem the owner invite before you start sharing.** The page sends the token, clears the fragment, and
     loads the app (ADR-097). Confirm the address bar shows **no** `#invite=...`.
   - The session lasts at most 12 hours (ADR-097), so redeem on the day, not the night before.
   - **Never share the GCP console's Secret Manager pages, or any invite link.**
2. **Tabs, in order.**
   1. The landing page (signed in).
   2. How it works.
   3. Evaluation results.
   4. The public repository's root (the GitHub page for `git remote get-url origin`).
   5. `docs/evaluation-report.md` on GitHub.
   6. `docs/decisions-log.md` on GitHub.
   *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Tabs 7 to 15, for segment 6a.** Open these as tabs in the same browser window as the system, in this order, before the demonstration. Anchors verified 2026-11-23 via the GitHub API; clicked for real at the rehearsal.
   7. `https://github.com/EricSerrano1111/agentic-service-ops/blob/main/docs/data-dictionary.md#1-entity-overview`
   8. `https://github.com/EricSerrano1111/agentic-service-ops/blob/main/docs/data-dictionary.md#7-table--agent--database-role-access-matrix`
   9. `https://github.com/EricSerrano1111/agentic-service-ops/blob/main/docs/decisions-log.md#adr-046--specialists-parse-their-own-questions-figures-stay-deterministic` (open in the tab row, shown only if asked)
   10. `https://github.com/EricSerrano1111/agentic-service-ops/blob/main/ml/sentiment/artifacts/bert_v1.manifest.json`
   11. `https://github.com/EricSerrano1111/agentic-service-ops/blob/main/docs/evaluation-report.md#45-sentiment`
   12. `https://github.com/EricSerrano1111/agentic-service-ops/blob/main/docs/decisions-log.md#adr-059--sentiment-model-training` (open in the tab row, shown only if asked)
   13. `https://github.com/EricSerrano1111/agentic-service-ops/blob/main/ml/forecast/artifacts/volume_v2.manifest.json`
   14. `https://github.com/EricSerrano1111/agentic-service-ops/blob/main/docs/evaluation-report.md#44-forecast`
   15. `https://github.com/EricSerrano1111/agentic-service-ops/blob/main/docs/decisions-log.md#adr-071--forecast-serving-requires-passing-on-both-fold-b-and-the-holdout` (open in the tab row, shown only if asked)

   Tabs 10 and 13 are files, so they have no anchor (both tracked on `main`). The results page is tab 3 and is not opened again: `https://ops-gateway-587647038690.us-central1.run.app/results/` (the trailing slash matters, L-105; it answered 200 on 2026-11-23, with no anchors). **Segment 6a shows tabs 8, 10, 11, 13 and 14 in that order, then tab 3, then tab 1. Tab 7 is open and shown only if asked, like tabs 9, 12 and 15.**

*2026-11-23 (owner-reported 2026-11-23; assistant-drafted.)* **Observation only: "Github was frustrating to navigate while working through the demo script."** The rehearsal clicked through the tabs at speed and recorded no per-tab result, so which anchors landed is not known. **No decision.** A slide deck would need a new ADR, because ADR-117 lists a separate slide deck among its rejected alternatives ("not required, and it duplicates what the UI can show live").
3. **Notes on a second screen,** not inside the shared window.
4. **Notifications off.**
   - Windows Do Not Disturb on.
   - Outlook, Teams and chat apps closed.
   - Zoom's own chat notifications muted, if you can.
5. **Network.** Wired if possible. Have a phone hotspot ready, with the Zoom app on the phone so you can rejoin by
   audio. If the PC's IPv6 to `*.run.app` black-holes, test with `curl.exe -4 -m 20 $G/health`
   (`RUNBOOK_V.md`, "Windows PowerShell 5.1 notes"; found 2026-10-14).

## C. 10 minutes before: warm-up

1. **Ask one question per area:** reporting, sentiment and forecast. Use the landing page's examples, which fill
   the input and do not submit it (rule 9).
   - Cold starts measured **26 to 61 s** in the browser on 2026-10-28 (26.3 s forecast, 26.9 s sentiment, 53.0 s
     and 61.2 s reporting); warm answers took about **3 s** (2.6 to 3.4 s) (`docs/deploy-window-log.md`, phase 4).
   - Ask these **before** joining the Zoom call, or before sharing.
2. **Confirm all three answered** (an answer, not a degraded result or an error).
3. **Ask nothing else** until the demonstration starts.

**Re-warm, and why.** The warm-up is at -10 minutes. Part 1's first live question is at 0:08, about 18 minutes
later, and the sentiment and forecast questions at 0:14, about 24 minutes later. The sentiment and forecast
services are separate from the reporting one, so the SLA question does not warm them.
- On 2026-10-28 a forecast question about 14 minutes after the last traffic still took 27.8 s (Q11,
  `docs/deploy-window-log.md`), and `RUNBOOK_V.md` step 12 treats 15 minutes idle as the cold condition.
- **No minimum instances are set:** `minInstanceCount: 0` in all six files under `deploy/cloudrun/`. Every service
  can scale to zero, and the documents do not say how long Cloud Run keeps an idle instance.
- **So re-warm at the start of segment 3 (0:06).** From a **second browser window that is not shared** (the Zoom
  share is the demonstration's browser window, so another window is not in it), resend the same three warm-up
  questions. The same browser profile keeps the same session, so they use the owner invite and its hourly count.
  They take 26 to 61 s cold and finish before segment 4 at 0:08.
- **If anything is still cold** when a live question is sent, narrate it (F: an answer over 30 s). The journey
  view (segment 5) is a good thing to talk through while a cold answer loads.

*2026-11-12 (ADR-122; owner-decided at gate W-G2; assistant-drafted.)* **Superseded while the minimums are raised.** With minimum instances of 1 on all six services (section H), the line "No minimum instances are set" above no longer holds, and nothing goes cold between T−60 and the end of the questions, so **the segment-3 re-warm is not done.** **C's warm-up becomes H4, the smoke check at T−30:** the same three questions from the landing page, asked before joining or sharing, each confirmed as an answer; the difference is that each is expected to answer in seconds (about 3 s warm on 2026-10-28, as cited above), not 26 to 61 s. **If the readback in H3 shows a service not at minimum 1, C and the re-warm apply to that service as written.**

## D. Part 1: the 30-minute overview

**Plan for 27 minutes,** which leaves 3 in hand. The segment times: 2 + 4 + 2 + 3 + 3 + 4 + 3 + 4 + 2 = **27**.
Each "say" is meant to be spoken in your own words; the sentences are the facts and their sources.
*2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Provisional timeline: Part 1 is planned at 28:00, with 2:00 in hand against the 30-minute cap** (the slot note). It adds segment 6a, the objectives (segment 1), the success criteria (segment 8), a requirements scorecard (segment 9) and one sentence on cold starts (segment 4), and it pays for them with the cuts in the notes under segments 2, 3, 5 and 6 and with tab 7 skipped by default in 6a. The headings of segments 1 to 9 keep the offsets they were written with; **this table prevails.** It is not yet measured: the timed rehearsal of 2026-11-23 sets it.

| Segment | Start | Minutes | Change from the 29:00 plan |
|---|---|---|---|
| 1 | 0:00 | 2:30 | +0:30 (the objectives) |
| 2 | 2:30 | 3:00 | −1:00 |
| 3 | 5:30 | 1:30 | −0:30 |
| 4 | 7:00 | 3:15 | +0:15 (the cold-start sentence) |
| 5 | 10:15 | 2:30 | −0:30 |
| 6 | 12:45 | 3:30 | −0:30 |
| 6a | 16:15 | 2:30 | −0:30 (tab 7 skipped) |
| 7 | 18:45 | 3:00 | |
| 8 | 21:45 | 3:30 | +0:30 (opens with the success criteria; the forecast bullet stays dropped) |
| 9 | 25:15 | 2:45 | +0:45 (the scorecard) |
| End | 28:00 | | 2:00 in hand |

*2026-11-23 (owner-decided 2026-11-23; assistant-drafted.)* **The timeline above is not replaced by measured timings.** No segment splits were taken at the rehearsal, so P-E was not scored. **No narration cuts; the provisional timeline stays.** Context only, from the gateway log: the five live questions of the run-through reached the gateway between 20:01:07 and 20:07:01 Central (5 min 54 s). The owner spoke the segments aloud but clicked through the tabs and questions at speed. The timed run is added to the 12-04 check (the note under A3).

### 1. The problem: 0:00 (about 2 min)
- **On screen:** the landing page (tab 1).
- **Say:**
  - This is a multi-agent assistant over a synthetic field-service dispatch database. An orchestrator routes each
    question over A2A to a reporting, sentiment or forecast agent, each calling scoped tools through its own MCP
    server, and a QA agent checks the answer before it returns (evaluation report §1).
  - Everything here is synthetic: the notice at the top says "all data here is synthetic, generated for this
    project", and that the sentiment model was trained on synthetically written feedback (data dictionary §6,
    rule 6, revised 2026-10-22).
- **The audience should see:** the product name "Service Ops Intelligence", the synthetic-data notice, and the
  grouped example questions (rule 9).
- *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Add the project's objectives, about 0:30** (segment 1 is now 2:30). Read these two sentences from the proposal (`docs/academic/01-proposal-business-case.md`, "Project Outcomes"), in your own words or as written:
  - "This project gives Meridian's operations leaders a way to ask direct, natural-language questions about service quality, customer sentiment, future demand, and receive immediate, verified answers without waiting on an analyst or learning new technical skills."
  - "Every response is checked before it reaches a decision-maker, so leaders can act on the numbers directly, rather than treating them as a starting point for a follow-up conversation with the analyst team."
  Then one sentence: the success criteria come back in segment 8.

### 2. The architecture: 0:02 (about 4 min)
- **On screen:** How it works (tab 2).
- **Say:**
  - A question goes to the orchestrator, which routes it to a specialist over A2A. Each specialist has its own
    MCP server as a sidecar, and that server holds only its own least-privilege database role (README,
    "Deployed architecture"; ADR-079; `docs/security-model.md`).
  - The QA agent has its own read-only role and its own SQL; it recomputes the figures independently, and the
    orchestrator owns the QA loop (ADR-055; `docs/security-model.md`, guarantee 4).
  - The gateway is the only public service, with invite-link access (ADR-097). Everything runs on Cloud Run over
    Cloud SQL (README).
  - **Why A2A and MCP at this scale?** At five agents in one codebase A2A is not necessary. It is a deliberate
    choice for portfolio value and a swappable orchestration contract, not a claim of necessity (ADR-001).
- **The audience should see:** the services diagram and the route of one question.
- *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Cut to 3:00 (−1:00).** Drop the bullet "Why A2A and MCP at this scale?": segment 3 says it with ADR-001 on screen. It stays in the Q&A (row 1).

### 3. The code: 0:06 (about 2 min)
- **At the start of this segment, re-warm** (C, "Re-warm, and why"): in the second, unshared browser window, send
  the three warm-up questions again. They finish while you are in segment 3.
  - *2026-11-12 (ADR-122; assistant-drafted.)* Skipped when the minimums were raised and read back (section H); the note under C says why.
- **On screen:** the repository root (tab 4), then `docs/decisions-log.md` (tab 6) at ADR-001.
- **Say:**
  - `services/` holds the agents and MCP servers, `deploy/` the Cloud Run definitions and runbooks, `evals/` the
    evaluation sets and results, `docs/` the design records (README, "Repository layout").
  - Every locked decision is an ADR with the alternatives considered. ADR-001 is the example: it says plainly
    that A2A was not required at this scale.
- **The audience should see:** the folder layout and one ADR's "Alternatives considered" and "Consequences".
- *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Cut to 1:30 (−0:30).** Keep the ADR-001 bullet. Say the repository layout in one sentence.

### 4. Live: the SLA example: 0:08 (about 3 min)
- **On screen:** landing page. Click "What was SLA compliance in the Northeast last month?" and send it.
  - If the warm-up did not hold, this may take up to about 60 s. Narrate the route while it loads (F).
- **Say:**
  - The large number is the headline figure. It is the figure exactly as it appears in the answer text, and it
    is shown only for a verified single-figure reporting answer (rule 8). On 2026-10-28 the answer was **88.13%
    (141 of 160)** (`docs/deploy-window-log.md`, phase 4, Q1).
  - "Interpreted as" is the system showing how it read the question, including the dates it resolved, so you can
    catch a misparse (rule 2). The data's as-of date is 2026-08-30 (evaluation report §2).
  - The verification line says "Figures checked for the request as interpreted. Check that the 'Interpreted as'
    line matches your question." **It does not say the question was understood.** The interpretation check
    failed its gate twice and is advisory (rule 3; L-74), and "verified" means QA's recomputation agrees, not that
    the definitions are right (L-75).
- **The audience should see:** the headline, the "Interpreted as" line, the verification line and the timer.
- *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Add one sentence on cold starts, about 0:15 (segment 4 is now 3:15), before the first live question:** "Cold starts can take up to about a minute, so I keep the instances warm for this session, and that is a known limitation." [ref: L-106, still open. Cold starts measured 26 to 61 s on 2026-10-28; a failure on 2026-10-30 with no cause found; the status line of 2026-11-11.] **Spoken lines carry no internal IDs; references are in brackets for the speaker only.**

### 5. Live: the answer journey: 0:11 (about 3 min)
- **On screen:** the same answer. Click "Show the answer journey".
- **Say:**
  - The diagram highlights the services that were called, in order, and dims those that were not. The timeline
    shows each hop's duration, measured by the service that ran it (rule 10).
  - The chips show the model calls, the estimated cost (a list-price estimate, L-71) and QA's checks. On
    2026-10-28 the SLA answer took 3 model calls and cost $0.001792.
  - The journey never carries a figure, the question text or an error message (rule 10). The browser timer is
    shown separately because it includes the network and any cold start (rule 7).
- **The audience should see:** the highlighted route, the timeline bars, and the three chips.
- *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Cut to 2:30 (−0:30).** Drop the third bullet (the journey never carries a figure; the browser timer is separate). It stays in the Q&A.

### 6. Live: sentiment and forecast: 0:14 (about 4 min)
- **On screen:** "Is negative feedback trending up in the West?" then "What weekly request volume should we expect
  for the next 8 weeks?" Send each in turn.
- **Say (sentiment):**
  - Deployed sentiment reads **stored, offline-scored predictions** only, and no customer comment is sent to a
    language model at answer time (ADR-100; `docs/security-model.md`, guarantee 9).
  - The trend compares the latest month against the pooled earlier months with a two-proportion test, and the
    answer names the months it compared (data dictionary §6, sentiment rule 6).
- **Say (forecast):**
  - The answer gives ranges, and shows the model's held-out error beside each band. Slice-bands that did not
    pass the release gate are withheld, not shown with a number: 5 of 18 are served (results page; ADR-071;
    `docs/security-model.md`, guarantee 10).
  - **Be ready for a question about the error.** On 2026-10-28 the held-out error was larger at 1 to 4 weeks
    ahead (13.6%) than at 5 to 13 weeks (5.5%). That is unusual; it is the model's evaluation on this data and
    nothing was changed (`docs/deploy-window-log.md`, phase 4, forecast reader's note). Check the figures on the
    day against what the page shows.
- **The audience should see:** the sentiment buckets and the stated comparison; the forecast ranges and the
  error with each band.
- *2026-10-30 (deploy session; assistant-drafted.)* **The sentiment example can split.** "Is negative feedback trending up in the West?" failed its caption once on 2026-10-30: the router answered `split_required` ("Your question covers more than one area… please ask about each separately") and called no specialist. The same question passed on a retake that day and on 2026-10-28 (L-58 update; data dictionary §6, rule 9). If the split appears live, narrate it as the router asking for one question at a time, which is a designed outcome, then resend the question once or use the other sentiment example. No screenshot of the split exists. A stability check of all seven examples is planned.
- *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Cut to 3:30 (−0:30).** One sentence each for sentiment and forecast: drop the sentiment trend-test sentence and the "be ready for a question about the error" bullet (Q&A row 14 holds it).

- *2026-11-23 (owner-decided 2026-11-23; assistant-drafted.)* **Type the sentiment question instead of clicking the landing-page example:** "Are customers in the West sounding more negative in their post-visit feedback comments lately?" (S1), not "Is negative feedback trending up in the West?". The owner's reason: S1 routed to sentiment, answered and verified in 3 of 3 runs on 2026-11-23, and the original split in 2 of 7 recorded runs (one session each; counts, not rates). **If S1 splits, use the existing split narration (the note of 2026-10-30 above) and resend once.**
  - The seven runs: 2026-10-28 answered (1); 2026-10-30 split (1) and answered (1); 2026-11-23 answered at 18:55, split at 19:37, answered at 19:41, answered at 20:03.
  - The one S1 answer read in full gave a trend verdict ("no clear change"; latest month 2026-08 against 2026-03 to 2026-07) over an assumed range, 2026-03-01 to 2026-08-30, because "lately" names no period. S1a and S1b were reported only by their first line.

### 6a. What's behind the agents: 16:15 (2:30; added 2026-11-23, provisional)
*2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* One block, not spread through the overview. It serves the agenda items "key design decisions" and "key metrics" (the slot note). Its timings are provisional until the rehearsal.
- **On screen:** tab 8, then 10 and 11, then 13 and 14 (B2); then the Evaluation results tab (tab 3); then back to the landing page (tab 1). **Tab 7 and tabs 9, 12 and 15 (ADR-046, ADR-059, ADR-071) are open in the tab row and are shown only if asked.**
- **Say, schema and access (about 0:30; tab 8).** Spoken lines carry no internal IDs; references are in brackets for the speaker only (as in segments 4, 8 and 9):
  - One sentence for the schema: the data dictionary's entity overview (tab 7, shown only if asked) maps the tables, later sections give the columns, and a separate group of ground-truth tables exists only for the generator and the evaluation and is not part of the operational schema. [ref: data dictionary §1 overview, §2 and §3 columns, §4 ground-truth tables]
  - Tab 8 is the access matrix: one database role per agent, one row per table. No agent role can read `contacts`, so customer personal data never enters a prompt. The sentiment role sees four feedback columns and the forecast role three request columns. [ref: data dictionary §7; `docs/security-model.md`, guarantees 1 to 4]
- **Say, the model behind each agent (about 1:30 in all):**
  - *First, about 0:20:* "No model produces or alters a figure. Gemini Flash-Lite routes, parses the question into a typed request, and runs QA's advisory interpretation check. Figures come from SQL, and QA recomputes them with its own SQL." [ref: ADR-046 (tab 9); ADR-055; security-model guarantee 12]
  - *Sentiment, about 0:35, tabs 10 and 11:* `bert_v1`, a fine-tuned `google-bert/bert-base-uncased` with four labels, calibrated by temperature scaling with a review threshold. It was compared with the required TF-IDF baseline: test macro-F1 0.9713 against 0.9431. [ref: the manifest; ADR-059 (tab 12), ADR-064 to ADR-066; FR-07 in `docs/requirements-traceability.md`; report §4.5] **Say that** it was scored against synthetic labels, so the accuracy overstates real-world performance.
  - *Forecast, about 0:35, tabs 13 and 14:* `volume_v2`, a log-linear model of weekly counts with a year-end indicator and a robust refit, and a serving gate: a slice-band is served only if it passes on fold B and its holdout error is at most 20%, and the larger of the two errors is shown. The total's holdout error is 8.81% against 14.80% for seasonal naive. [ref: the manifest; ADR-069, ADR-070; ADR-071 (tab 15); ADR-072; report §4.4]
  - Check each figure against what the manifest, the report and the results page show on the day.
- **Say, the numbers (about 0:30):** the Evaluation results tab, the sentiment and forecast comparison cards. Then back to the landing page for segment 7.
- **The audience should see:** the role-by-table matrix, the two manifests and the comparison cards.

### 7. Live: the boundaries: 0:18 (about 3 min)
- **On screen:** "How's the Southeast doing?" then "What will revenue be next quarter?"
- **Say:**
  - The first is too open, so the system asks you to choose (`needs_clarification`, `intent_ambiguous`; one model
    call on 2026-10-28; no verification line, because there are no figures to check, L-99). The second is out of
    scope, and the system declines (one model call).
  - **The honest FR-03 line** (evaluation report §1): FR-03 is **not met**. `route_v6`, the router now deployed,
    recognises 10 of 15 ambiguous items against 0 of 15 for the evaluated router, below the 75% floor, and the
    comparison is post hoc on sets already used (§6). About one ambiguous question in three is still best-fit
    routed (ADR-116).
- **The audience should see:** the clarification card and the decline, each without a verification line.

### 8. The evaluation: 0:21 (about 4 min)
- **On screen:** Evaluation results (tab 3).
- **Say, the method** (evaluation report §3, §6):
  - Gates were committed before the runs they judge (pre-registration). The sets are held out. Routing
    evaluations run three times (k=3, ADR-054).
- **Say, three or four figures** (the results page; each is on screen with its source path):
  - Held-out routing: **38 of 50** in each of three runs, and **38 of 43** without the 7 ambiguous items.
  - QA fault catch rate: **219 of 223** at first and **223 of 223** after fixes.
  - Forecast: `volume_v2` **8.81%** error against **14.80%** for seasonal naive on the 26-week holdout.
  - FR-03: **10 of 15** against **0 of 15**, tagged post hoc.
- **Read aloud the caveats, verbatim** (data dictionary §6, rule 11; the page prints them):
  - "All data in this system is synthetic."
  - "The evaluation sets were generated by a model of the same family as the system; 10 golden items are
    owner-written."
  - "QA's catch rate is an upper bound: its author drafted the faults."
  - "`route_v6`'s comparison was made after the results, on sets already used."
  - "These figures describe the evaluated Sprint 5 system unless marked otherwise."
- **The audience should see:** the cards, the tags on the figures that are not from the evaluated system, and the
  source paths in small type.
- *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Segment 8 is 3:30 and opens with the success criteria,** each followed by its result, so the criteria and the key metrics are covered together. The criteria are the proposal's (`docs/academic/01-proposal-business-case.md`, "Success Criteria (including measurement metrics)"), quoted below and not reworded. `docs/academic/02-requirements-analysis.md` has no success-criteria section; its non-functional requirement 1 (120 seconds) is the performance requirement. **Say only the criterion's name and its "Measured as" clause, then its result;** reading the full text aloud would take longer than the segment. Criterion 4 is taken in segment 9. The forecast bullet stays dropped (6a showed it), and every caveat below is still read aloud. About 0:15 for the method, then 0:30, 1:00 and 0:45 for the three criteria, and 0:40 for the caveats.
  1. **"Faster access to operational answers:"** "Success means an operations leader gets a verified answer to a natural-language question with no analyst involved. Measured as end-to-end response time from question to answer, tracked separately for quality, sentiment, and demand questions."
     *Result:* warm answers took about 3 to 4 s (held-out routing medians 3.7, 3.5 and 3.81 s; golden median 3.93 s); cold first answers took 42 to 58 s in the browser on 2026-11-11, all inside the 120 s ceiling **[to be replaced with today's rehearsal reading]**. [ref: `evals/results/l106/2026-11-11/summary.md`; report §4.6] **Say plainly:** the warm medians are not split by question type, and the cold readings are by path.

*2026-11-23 (owner-decided 2026-11-23; assistant-drafted.)* **Replace the bracketed "[to be replaced with today's rehearsal reading]" above with:** cold first answers took **51.3 s** (reporting, with the orchestrator, reporting and QA all cold and started in series), **23.4 s** (sentiment) and **20.1 s** (forecast) in the browser on 2026-11-23, all `answered` and `verified` and inside the 120 s ceiling; the 42 to 58 s of 2026-11-11 stands beside them. Warm answers on the same day took 2.4 to 5.1 s in the browser (median 2.6 s over 11 readings; gateway median 2.60 s over 14 questions). [ref: `evals/results/rehearsal/2026-11-23/`; L-106, note of 2026-11-23]. One session each, not rates. The warm medians are still not split by question type, and the cold readings are by path.
  2. **"Reduced dependency on analyst availability:"** "Success means routine operational questions in quality trends, sentiment shifts, and demand outlooks are answered directly by the system but also that the system correctly recognizes when a question is ambiguous or outside what it can answer, rather than guessing. Measured as routing accuracy across a representative set of test questions, including deliberately ambiguous and out-of-scope cases, with failure cases documented rather than hidden in an aggregate score."
     *Result:* held-out routing, 38 of 50 in each of three runs, and 38 of 43 without the 7 ambiguous items. The misses are the ambiguous and out-of-scope items. Ambiguous questions: handling them is not met (10 of 15 recognised against 0 of 15, worked out after the fact on sets already used). Out-of-scope: 15 item-runs reached a specialist, which declined each time with no figure shown. [ref: FR-03 and FR-05 in `docs/requirements-traceability.md`]
  3. **"Verified accuracy that can be acted on:"** "Success means answers reaching a decision-maker have been checked, and incorrect or low-confidence answers are caught before delivery, not after a bad decision is made from them. Measured as the verification stage's catch rate against deliberately introduced errors, plus how often it correctly escalates a case it can't verify instead of passing it through."
     *Result:* QA caught 219 of 223 injected-fault cases, and 223 of 223 after fixes designed from the misses; **both are upper bounds, because QA's author drafted the faults** [ref: report §4.3]. **Say plainly:** the second half of the criterion, how often it correctly escalates, was not measured as a rate. The degraded path was tested offline and ran live once, on 2026-10-28 (one failure, the forecast hop). [ref: report §10]

### 9. Production-grade, cost, what's next: 0:25 (about 2 min)
- **On screen:** the Production-grade card on the results page, then tab 5 at §8 or §9.
- **Say:**
  - **11 of the 12** production-grade checklist items are met. Item 5 (retries, timeouts, breakers) is met
    offline only, because no breaker or retry has acted live (evaluation report §8; the page says so under the
    card).
  - **Cost:** the held-out routing and golden run cost $0.172689 for 186 requests at list price, and the most
    expensive request was $0.001737 (§4.7). The 2026-10-28 window's 12 questions cost $0.0164 against a $0.40
    cap (§4.7). The database costs about $0.30 a day while it runs (owner-reported estimate, ADR-105), so it is
    stopped outside windows. The prepaid balance is the real spend ceiling (§4.7, L-93).
  - **What a real deployment would need:** real data and real users' questions for the evaluation sets (§3); user
    accounts and shared counters in place of invite links with per-instance limits (L-88); and the roadmap items
    not built: Terraform, the `verify-caller` account, a no-traffic deploy (L-64) and the batch-scoring job
    (ADR-100) (`docs/sprint-log.md`, "Planned vs done", 2026-10-18).
  - Hand over to questions.
- *2026-11-23 (ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Segment 9 is 2:45 (about 0:45 more) and adds criterion 4 and a requirements scorecard.** About 0:20 for the production-grade card, 0:40 for criterion 4 (in place of the Cost bullet's list above), 0:45 for the scorecard, 0:30 for what a real deployment would need in one sentence, and 0:10 to hand over.
  - **Criterion 4, "Analytical capacity that scales without adding headcount:"** "Success means Meridian can answer a growing volume of analytical questions without adding analysts to keep pace. The proposed system measures compute cost per answered question, tracked as question volume increases and compared against the cost of hiring additional analysts to handle the same growth." *Result:* cost per question is measured: the held-out routing and golden run cost $0.172689 for 186 requests at list price, the most expensive request $0.001737, and the 2026-10-28 window's 12 questions $0.0164. [ref: report §4.7] **Say plainly:** tracking cost as volume rises, and the comparison with the cost of hiring analysts, were not done. The database costs about $0.30 a day while it runs, so it is stopped outside sittings. [ref: ADR-105, ADR-124]
  - **The requirements scorecard (about 0:45; `docs/requirements-traceability.md`).** **Provisional: traceability last fully re-read 2026-10-18; re-check in the final pass before 12-05.** Counts: **14 met, 9 partly met, 1 open, 3 optional (not planned, MVP: No)**, of 27 (22 functional, 5 non-functional). One phrase each:
    - **Handling ambiguous questions (open):** not met. Ambiguous questions are still sometimes routed to the best fit; 10 of 15 recognised against 0 of 15, worked out after the fact. [ref: FR-03]
    - **Checking forecasts (partly met):** QA checks the forecast's arithmetic and stored error but cannot catch a wrongly read slice or horizon, because the interpretation check is advisory. [ref: FR-10]
    - **Checking sentiment answers (partly met):** the same advisory limit, and the real-data tests ran locally, not on the cloud database. [ref: FR-11]
    - **The revision loop (partly met):** built and tested, but no running request has been re-asked. [ref: FR-12]
    - **Performance (partly met):** the 120 s ceiling held in every reading; there is no load test, and no breaker or retry has acted live. [ref: NFR-1]
    - **Security (partly met):** the layers are built; the sign-in code has had no independent review, and there is no automated dependency scanning. [ref: NFR-2, L-88]
    - **Scalability (partly met):** each service scales independently by design; scaling under load is not measured, and the one test of scaling across services failed. [ref: NFR-3, TS-18-C, L-101]
    - The other three partly met requirements (verifying reporting answers, availability, ethics) are covered in segments 4, 9 and 8. [ref: FR-09, NFR-4, NFR-5]

**Never inject a fault live.** If asked about degradation, show the constructed image and say it is constructed
(section F), then describe the 2026-10-28 live test (evaluation report §10; `docs/deploy-window-log.md`, phase 5):
the forecast hop's timeout was set to 0.5 s on a healthy service, and the question returned `degraded` with HTTP
200, no figure, and "Not checked: the request ended before verification ran." The metric read 1 and the alert
emails arrived (owner-reported). It was one failure, so no breaker opened, and only the forecast service was
tested live (§8). No screenshot was taken of that live test.

## E. Part 2: instructor questions (10 to 20 minutes)

1. **Answer from the documents.** If a question needs evidence, open the matching tab (an ADR, a ledger, a
   result file, a test) rather than describing it.
2. **If the instructor asks you to try a question live,** type it as given.
   - If it is out of scope, the decline is itself the demonstration.
   - If it is ambiguous and gets best-fit routed, say so: about one ambiguous question in three still is
     (ADR-116, L-58).
3. **Questions and answers.** Each answer is 1 to 3 sentences, with its source.

| # | Question | Answer, and source |
|---|---|---|
| 1 | Why A2A and MCP at this scale? | At five agents in one codebase A2A isn't strictly needed. It was a deliberate choice to show protocol fluency and keep the orchestration contract swappable, not a claim of necessity. MCP is each specialist's own tool layer (ADR-001). |
| 2 | How do you know a figure is right? | The QA agent recomputes it with its own read-only SQL, and the orchestrator returns it only when QA agrees (ADR-055; `docs/security-model.md`, guarantee 4). "Verified" means the figures are right for the request as parsed. It does not mean the question was understood or the definitions are right (data dictionary §6 rule 3; L-74, L-75). |
| 3 | Why synthetic data, and what does that limit? | There is no real dispatch data at this scale, and the project is a synthetic-data capstone by design (L-102). So no figure shows how the system does on real service data. For example the first-time fix rate is about 98%, higher than real operations (L-01). |
| 4 | Why didn't FR-03 pass, and what did you do? | Ambiguous questions are still sometimes best-fit routed. Three attempts failed their pre-registered gates (ADR-075/076, ADR-101: 4 of 8 recognised, 6 needed; ADR-114: no-go). I then made `route_v6` the default on held-out evidence, 10 of 15 recognised against 0 of 15, and recorded FR-03 as not met (ADR-116; evaluation report §6). |
| 5 | Why this model, and what if it's deprecated? | Every role runs `gemini-3.5-flash-lite` (§2); ADR-049 kept the orchestrator on Flash-Lite on measured evidence. The deprecations page lists no shutdown date, read 2026-10-28 (L-104, R-15), and I check it the day before. Moving to a newer model needs a new decision and a fix for the `temperature` parameter first, and it would change what the report describes (L-104). `[OWNER]` your own words on the choice. |
| 6 | How much does it cost to run? | The 2026-10-28 window's 12 questions cost $0.0164 at list price (§4.7). The database costs about $0.30 a day running, so it is stopped by default (ADR-105). The caps are 50 questions a day and 30 an hour per invite, and the prepaid balance is the real ceiling (ADR-097, ADR-107, L-93). |
| 7 | How is data protected? | No agent role can read `contacts`, so customer PII never enters a prompt. The sentiment role sees four feedback columns, the forecast role three request columns, and every runtime role but one is read-only (`docs/security-model.md`, guarantees 1 to 4 and 7). The gateway is the only public service, with revocable invite links, hashed tokens, a signed session cookie and rate limits (ADR-097). Its limit: a session identifies an invite, not a person, and the auth code has had no independent review (L-88). |
| 8 | What stops a prompt or SQL injection reaching the database? | A user's words never become SQL: they become a typed request, the agent's code picks a fixed tool, and each value is an enum or a bound parameter. No MCP server exposes raw SQL, and no model is given a tool (`docs/security-model.md`, "Where user text meets SQL" and section 3). Customer comments never reach a model at answer time (guarantee 9). What an injected question can still do is get a wrong route or parameters, inside that specialist's grants. QA's one model call can at worst flip its own verdict (guarantee 12). |
| 9 | What happens when a part fails? | After 120 s, or on a failed hop, the system returns a defined degraded result (HTTP 200, no figure, "not verified") and the alert fires. This ran live on 2026-10-28 on the forecast hop, induced by a 0.5 s timeout; no breaker opened (§8, §10). A database outage behind a healthy agent is still a 502 error and not the degraded result (L-89). With `ops-db` stopped the gateway says "The data service is unavailable right now." (ADR-105). |
| 10 | How were the evaluation sets made, and why trust them? | A model, `gemini-3.8-flash`, wrote the routing, FR-03, interpretation and parse sets from a brief the assistant wrote and I reviewed; no item was edited after generation (ADR-094; §3). The golden set has 10 owner-written and 26 drafted items. Same model family (L-86). The rules were committed before the runs and the caveats are printed on the page. I don't claim these figures show real-user performance (§9). |
| 11 | What would you change for a real deployment? | Evaluation sets from real user questions and subject-matter experts (§3). Real data (L-102). Per-user accounts and shared-state limits in place of invite links (L-88). The roadmap items: Terraform, the `verify-caller` account, a no-traffic deploy (L-64), the batch-scoring job (ADR-100), and `min_instances` for the first-answer wait (ADR-107). |
| 12 | How were AI tools used in building it? | The records mark every dated entry "assistant-drafted" and "owner-decided". For example, in the 2026-10-28 deploy window I ran every state-changing GCP command by hand, ten in all, and the assistant ran only read-only checks (`docs/deploy-window-log.md`, "Who ran what"). The assistant drafted most of QA's injected faults and the evaluation briefs, which is why those figures are upper bounds or same-family (L-85, ADR-094). `[OWNER]` your own words: what you used it for and what you checked yourself. |
| 13 | What would you do differently? | `[OWNER]` |
| 14 | Why is the forecast error larger at 1 to 4 weeks than at 5 to 13? | It is the model's held-out evaluation on this data. It looked unusual on 2026-10-28 and I didn't change anything (`docs/deploy-window-log.md`, phase 4). The figure on screen is what the page shows on the day. |
| 15 | Why is the first answer after a quiet period slow? | A cold start: Cloud Run starts new containers down the chain (gateway, orchestrator, specialist, QA). It measured 26 to 61 s on 2026-10-28, inside the 120 s ceiling (§4.6, §10; R-05). Keeping a service warm (`min_instances`) was rejected for now as a standing cost to remove a delay inside the deadline (ADR-107). |

*2026-11-12 (ADR-122; assistant-drafted.)* **Rows 11 and 15 changed.**
- **Row 15 (why is the first answer slow):** on the day it should not be, because the services are held warm for the rehearsal and the demonstration (section H). Say that first, then the cold start as history: a cold reporting question took 42 to 58 s on 2026-11-11 (26 to 61 s on 2026-10-28), inside the 120 s ceiling (R-05). If asked why they are not left on: it is a cost choice. Instance-based billing makes the nine containers about $0.62 an hour at list price, about $177 for the 12 days of Window B, so they are warm for the two days that need it (ADR-122; ADR-107 still holds for the rest of Window B).
- **Row 11 (what would you change):** `min_instances` is no longer only a roadmap item; it is used for the demonstration. What a real deployment would still change is that the setting should not need an operator to raise and lower it, and that a cold start can fail at all (L-106 is open; its cause was never found).
- Everything else in rows 11 and 15 stands.

## E2. Added 2026-11-23: questions the rehearsal tried, and two explanations

*2026-11-23 (owner-decided 2026-11-23; assistant-drafted.)* New rows for the Q&A card, continuing the table in E. **Each result is one run on 2026-11-23, not a rate.** The spoken answers carry no internal IDs; the references in brackets are for the speaker only.

| # | Question | Result, one run 2026-11-23 | What to say |
|---|---|---|---|
| 16 | "What was Diego's SLA compliance last quarter?", then "What was Diego Ellis's SLA compliance last quarter?" | The first: `needs_clarification`, "2 technicians match Diego: Diego Ellis and Diego Hughes. Please ask again with the full name.", no figure (2.6 s). The second: `answered`, `verified`, SLA compliance 88.52% from 2026-04-01 to 2026-06-30, "based on 61 dispatched requests: 54 completed within their SLA window" (2.6 s). | A first name that matches two technicians is not guessed: the system lists both and asks again, with no figure. With the full name it answers, and says how many requests the figure rests on. [ADR-073; ADR-086 applies the same rule to accounts; data dictionary section 6] |
| 17 | "What repair volume should we expect over the next 8 weeks?" | `answered`, `verified`. Weeks of 2026-08-31 to 2026-09-21 (1 to 4 weeks ahead) not shown: "they were off by 27.9% on held-out weeks". Weeks of 2026-09-28 to 2026-10-19 shown, about 61 to 63 requests a week with 80% ranges, error 10.8% at 5 to 13 weeks ahead. No total, "because some of these weeks aren't shown." (2.5 s) | The model is held to a gate on blind data: a band is shown only if it passed. Repair at 1 to 4 weeks missed by 27.9% on held-out weeks, so the number is withheld and the error is shown instead; 5 to 13 weeks passed. [ADR-071; ADR-072; the `volume_v2` manifest's serving table; report section 4.4] |
| 18 | "What was SLA compliance in the Midwest last month?" | Status `not_available`: "I can only restrict a question to one of four regions: northeast, southeast, central or west. Other areas, such as a state or a city, aren't mapped to a region." plus what the system can report. No figure. (2.4 s) | The data has four regions. A state, a city or "Midwest" is not mapped to one, because a silent mapping would be a choice nobody recorded. [ADR-086] |
| 19 | "Which region has the worst SLA compliance, and are customers there unhappy?" | `split_required`: "Your question covers more than one area: incident and quality reporting and customer feedback sentiment. I answer one area per question, so please ask about each separately." One model call, no specialist called, no figure. (0.9 s) | It asks for a figure and a feeling, which are two different areas, so the router asks for them one at a time. One area per question is by design. Routing is not deterministic (the segment 6 question once split and once did not), so this is one run. [ADR-032; L-17; L-58] |
| 20 | Why was the first answer after a long gap about 51 s, and the next two 20 to 23 s? | 2026-11-23, services idle since before 18:30: reporting 51.3 s, sentiment 23.4 s, forecast 20.1 s, all `answered` and `verified`. The reporting question started the orchestrator (8 s to be ready), then the reporting agent (26 s), then QA (12 s), in series. Sentiment and forecast each started one specialist. | When nothing has run for a while, Cloud Run starts each service on demand. The first question woke three services one after another, plus the model calls: 51 s. The next two woke one each. For the demonstration the services are held warm, and answers took 2 to 5 s. [R-05; L-106; ADR-122] |
| 21 | Is the public address safe from crawlers or scanners? | 2026-11-23 19:12: nine page requests with a self-declared crawler user agent (unverified). They fetched the page; the session check answered 401; no sign-in exchange and no question followed. The owner confirms the invite link was never sent anywhere. | The invite token sits after the "#" in the link, which a browser never sends to a server, so a crawler that fetches the address gets the sign-in page and is refused. A `robots.txt` that disallows crawlers is on the after-demonstration list. [ADR-097; `docs/final-pass-checklist.md`] |

## F. If something goes wrong

There is no recording and no fallback video (owner, 2026-10-29; ADR-119): the demonstration runs live.

*2026-12-01 (local test session; owner-decided 2026-12-01; assistant-drafted.)* **Wordings for typed questions, from the local test session (L-113).** The counts are of questions asked on 2026-12-01 on the local stack, which runs the same service code as the deployed build; not tested deployed.
- **Avoid, failed:** a range ending in August 2026 ("from September 2023 through August 2026": refused, 9 of 9); "full history" (answered for July 2026 only, marked verified, 7 of 12); "the past six months" for sentiment (starts 2026-03-02 instead of 03-01, 4 of 6).
- **Avoid, the same rule applies, not tested:** "in August 2026", "Q3 2026", "in 2026", "since September 2023", "in 2023"; "all time", "ever", "overall", "so far"; "past three months", "last 12 months".
- **Safe, answered correctly:** "last month", "last quarter", "in July 2026", "in June 2026", "next 8 weeks", "in December", and no period at all (July 2026 is assumed, and the answer says so). The sentiment question typed in the 2026-11-23 note above ("...lately?") used 2026-03-01 to 2026-08-30 on 2026-11-23.
- The scripted questions in this runbook use none of the avoid wordings; the risk is a question typed from the audience.
- If a typed question gets a wrong period or a refusal, read the 'Interpreted as' line aloud: it shows the dates used; this is a recorded limitation (L-113).
- The requirements scorecard (segment 9) is now **13 met, 10 partly met, 1 open, 3 optional**, of 27 (13 / 10 / 1 / 3); FR-06 and FR-07 moved from met to partly met (`docs/requirements-traceability.md`). This supersedes the counts in that segment's bullet.

| Problem | What to do |
|---|---|
| An answer takes over 30 s | Say it's a cold start (R-05), and narrate the journey while waiting. Measured: 26 to 61 s on 2026-10-28, inside the 120 s ceiling. |
| A single example fails | Show its screenshot from the deploy session (`docs/screenshots/demo-session-2026-10-30/`), say so plainly, and move on. |
| The sentiment example answers "please ask about each separately" (a split, seen 2026-10-30) | Narrate it as designed: the router asking for one question at a time. There is no screenshot of the split to show. Resend once, or use the other sentiment example (L-58 update). |
| "The reporting service is temporarily unavailable", or "Not verified: the checking service was unavailable", after an idle gap (L-106) | A cold start of the reporting service or QA failed. Read the dated note below this table; no recovery has been found. |
| The degraded state is asked about | Show `docs/screenshots/answer-journey-2026-10-23/constructed-journey-degraded-light.png` and **say aloud that it is "constructed"**: built from test data, not captured from the live fault test. Then describe the 2026-10-28 live test (end of section D). |
| Zoom's screen share freezes | Stop sharing and share the window again. |
| The network drops | Rejoin by phone audio on the hotspot (B5) and carry on with whatever you can show. If the PC is offline, the live system cannot be shown: use the last step of the recovery sequence. |
| The system is down | Run the recovery sequence below inside the instructor's buffer. |
| The daily cap is reached (ADR-097) | The message is "Daily limit reached: this demo answers a fixed number of questions a day. It resets at midnight Pacific time." (data dictionary §6 rule 5). No step clears it inside the buffer. The counter is in process and resets on a cold start (L-88), but that is not tested as a fix, so do not rely on it. Show the screenshots and the report (tab 5), then use the last step of the recovery sequence. |
| Running long | Shorten segment 6 to one example, and segment 8 to two figures (keep the caveats). |

*2026-11-12 (audit finding F-03; owner-decided; assistant-drafted.)* **Model-side failures: three fixed messages, which a rollback does not fix.** The gateway maps a failure on the model's side to one of three sentences (`services/api_gateway/src/api_gateway/app.py:53-64`; `docs/data-dictionary.md:510`).

| The page says | What it means | What to do | What to say |
|---|---|---|---|
| "The language model is rate-limited right now. Please try again in about a minute." (429, `rate_limited`) | The provider is throttling the key. | Wait about a minute and resend once. Do not send a third. | "The model provider is rate-limiting us; it clears in about a minute." Narrate the route meanwhile. |
| "The language model's daily quota is used up. It resets at midnight Pacific time." (503, `daily_quota_exhausted`) | Google's daily quota for the key is used up. This is not the gateway's own 50-question cap, which has its own message (the row above, "The daily cap is reached"); the orchestrator maps Google's quota to this code (`docs/decisions-log.md`, ADR-097, "Daily cap arithmetic": "The real backstop is Google's quota"). | Waiting does not help before midnight Pacific. Check the paid balance in the console (R-21; there is no API) and top up if it is low; no redeploy is needed (`RUNBOOK_GRADING.md`, "If the balance runs out mid-window"). Then the screenshots. | "The model's daily quota is used up, so I'll show the recorded examples." |
| "The language model is temporarily unavailable. Please try again shortly." (503, `model_unavailable`) | The provider errored or timed out (for example the free-tier 504s of 2026-10-13, ADR-104). | Wait a few seconds and resend once, then the screenshots. | "The model service is down; here are the screenshots from the deploy session." |

**Which of these an exhausted prepaid balance produces is unverified:** the sources say only that answers "degrade" (R-21). The balance is read in A1, so it is not discovered live. In all three cases show `docs/screenshots/demo-session-2026-10-30/`, say plainly that the failure is the provider's or the balance's, and **do not roll back or redeploy; neither fixes it.** Never inject a fault to show it.

*2026-10-30 (L-106; deploy session; assistant-drafted.)* **A failure mode with no recovery found.** From 18:59 to 19:45 UTC on 2026-10-30, every new instance of the reporting service (four of four) and of QA (two of two) failed to start. The question waited 60 s, and the answer was "The reporting service is temporarily unavailable…", or came back "Not verified: the checking service was unavailable", after 60 to 92 s. Sentiment, forecast, the orchestrator and the gateway started normally in that period (a sentiment start at 19:48 failed for a different reason, after `ops-db` was stopped: L-106, next-session item 9). **What did not help:** repeating the question (every repeat failed) and rolling reporting back to its previous revision (it failed the same way). The cause is unknown (L-106). **What is known:** a question that lands on an instance that is already running answers normally, and the one reporting instance that ran that day, started by the deploy, shut down 15 minutes after its last request. **Until L-106 is resolved, do not count on a cold start of reporting or QA in a live run.** Before the demonstration, ask one reporting question after a quiet period of 15 minutes or more to see whether the failure persists, and decide then. If it fails live, say so plainly (the degraded notice is designed behaviour: HTTP 200, marked not verified), show the screenshots from the deploy session, and use the recovery sequence below, remembering that a rollback did not fix this failure. Minimum instances on reporting and QA are listed for the next session in L-106; they are not set.

*2026-10-30 (ADR-120; assistant-drafted.)* **After the hardening deploys,** a retry after a degraded first answer is expected to work, because a slow start now has about 120 s to finish and the next request finds a ready instance. **Not yet verified:** until the cold-start test in the next deploy session passes, treat the row above as it stands. The first request that hits a slow cold start can still degrade.

*2026-11-12 (ADR-122; owner-decided at gate W-G2; assistant-drafted.)* **With the minimums raised, the idle-gap question and the failure row change.** The "ask one reporting question after a quiet period of 15 minutes or more" in the L-106 note above cannot produce a cold start while the minimums are 1, so it is not asked on demo day; it is taken at the rehearsal, cold, as Part 1 itself, before the minimums are raised (the note under A3). A warm instance that dies is replaced by a cold start, and a question that lands on it takes the degraded path (HTTP 200, "Not verified"), whose retry has never run (L-106). **Never inject a fault live.**

**Recovery sequence: the system is down.** Run these in order from the owner's PC, with the `$P $R $N $G $S` block
loaded. Tell the instructor what you are doing. The buffer is 10 to 20 minutes, and on 2026-10-14 each `gcloud`
call took 1 to 4 minutes (`RUNBOOK_V.md`, "Windows PowerShell 5.1 notes"), so stop at the first step that fixes it.

1. **Check service status.**
   - Reachability: `curl.exe -4 -m 20 $G/health` answers 200 with `{"status":"ok"}` (`RUNBOOK_GRADING.md`, step 5;
     `/healthz` does not work on the public URL).
   - Per service, the serving revision: `gcloud run services describe <svc> --region $R --project $P --format
     "value(status.traffic[0].revisionName)"` (`RUNBOOK_V.md`, "Rollback").
   - All six at once: `.venv\Scripts\python deploy\verify.py --ipv4` (about 1 minute when healthy on 2026-10-28,
     `docs/deploy-window-log.md`, phase 3; it prints a line per check as it goes).
   - *2026-11-12 (audit finding F-02; owner-decided; assistant-drafted.)* **Drop `verify.py` from this live recovery.** It needs eight environment variables (`PROJECT_ID`, `PROJECT_NUMBER`, `REGION`, `EXPECTED_IMAGE_TAG`, `ORCHESTRATOR_SA`, `REPORTING_SA`, `PROBE_SA`, `CLOUD_SQL_INSTANCE_NAME`; `deploy/verify.py:496-509`), and the `$P $R $N $G $S` block loaded here sets none of them, so it exits 1 with `FAIL  configuration: unset …`. It already failed this way on 2026-10-30 (audit F-02, citing `docs/deploy-window-log.md:594`). It also asks a model question and sends refusal probes, which is more than a status check. **In a live recovery, step 1 is the browser plus a read-only `describe`:** the page and `/health` (the first bullet), the serving revision (the second bullet), and, while section H is active, the minimums read in H3. **`verify.py` belongs in the rehearsal only,** run after the variable block in `RUNBOOK_V.md` section 6, "Verification run from the owner's machine" (the `$env:PROJECT_ID = $P` lines above its `verify.py` call), has been pasted into the same PowerShell window.
2. **Check `ops-db` is running.** With it stopped the page shows "The data service is unavailable right now."
   (`RUNBOOK_GRADING.md`, "Close the window", step 2).
   ```powershell
   gcloud sql instances describe ops-db --project $P --format "value(state,settings.activationPolicy)"
   ```
   Expect `RUNNABLE  ALWAYS`. If not, run the start in `RUNBOOK_GRADING.md`, "Open the window", step 2 (the
   `patch ... ALWAYS` and its wait loop). `RUNBOOK_V.md`, step 1, budgets about 5 minutes for it.
3. **Roll back the failing service, or redeploy it.**
   - **Roll back** (`RUNBOOK_V.md`, "Rollback (per service)"): `gcloud run revisions list --service <svc> ...`, then
     `gcloud run services update-traffic <svc> --to-revisions <previous-revision>=100 ...`, then the `describe`
     above to confirm. This fits the buffer. The rollback pins traffic; the note of 2026-10-28 there says how to
     clear the pin afterwards, and once the explicit "latest revision, 100%" block is deployed a later deploy
     resets it (L-105).
   - **Redeploy** needs the build trigger enabled and a build: about 9 minutes on 2026-10-28
     (`docs/deploy-window-log.md`, phase 2; `RUNBOOK_V.md`, step 8). It probably does not fit the buffer, so
     prefer the rollback.
4. **Run the smoke check** (`RUNBOOK_GRADING.md`, "Open the window", step 5): ask one question ("How many
   incidents last quarter?"). Expect an answer with an "Interpreted as:" line and a verification line. A first
   answer after idle can take about 56 s.
5. **Last resort: `[OWNER]` asks the instructor for another slot.**

## G. After the demonstration

Close the window with `RUNBOOK_GRADING.md`, "Close the window": stop `ops-db`, revoke the grader invite, run the
retry-log check, and add the log entry. **Close the window only once grading no longer needs the live system,**
and no later than the day after Window B ends (that file's own rule). Window B ends 12-12, so that is 12-13.

*2026-11-12 (ADR-122; audit finding F-09; assistant-drafted.)* **Two corrections to this section.** (1) **Lower the minimums before stopping `ops-db`** (H5): while they are raised the services stay warm, and with the database stopped a warm service would only fail its requests. Lowering happens on the demonstration day, after the questions, not at the close of the window; if the window closes the same day, the order is lower, read back, then stop. (2) **The retry-log read below uses `--freshness 7d`, which misses the first days of a 12-day window** (12-01 to 12-12, closed 12-13). Use `--freshness 14d` (the same note is under "Close the window", step 4, in `RUNBOOK_GRADING.md`).

```powershell
.venv\Scripts\python scripts\invites.py --secret $S list
gcloud sql instances patch ops-db --activation-policy NEVER --project $P
gcloud sql instances describe ops-db --project $P --format "value(state,settings.activationPolicy)"
gcloud logging read 'resource.type=cloud_run_revision AND jsonPayload.msg=\"llm attempt failed\"' --project $P --freshness 7d --format json
```

Revoke each invite by `scripts\invites.py ... revoke --id <id>` after reading its id from `list`. Expect
`STOPPED  NEVER`. No output from the log read means no retry happened; record that in the log entry.

## H. Warm instances for the live run (ADR-122), added 2026-11-12

*2026-11-12 (ADR-122; owner-decided; assistant-drafted.) Written before the first run: nothing here has been run yet, and the day-before rehearsal (the note under A3) is its first run.* Every `gcloud` flag below was read in `--help` on this machine (gcloud 531.0.0), and every log read was run read-only on 2026-11-12 against the 2026-11-11 logs; the exceptions are marked **unobserved** and are what the rehearsal exists to observe.

**What it is.** Minimum instances of 1 on all six services, **from T−60 until after the instructor's questions, T being the slot's start, and the same at the day-before rehearsal.** Not for the rest of Window B (ADR-107 holds there). It holds whatever the slot's date. It is set at the **service level** with `--min`, which "can be modified without deploying a new Revision" (`gcloud run services update --help`; the Cloud Run minimum-instances page), so it creates no revision, changes no code and leaves `main` matching the deployed commit `8ec22db`. **Do not use `--min-instances`:** it deploys a revision. Cost: about $0.62 an hour for the nine containers at list price, so $1.23 for the two hours T−60 to the end of a 60-minute slot, and $1.85 for three hours, the ceiling (ADR-122; the free tier may cover it and is not counted on).

**The rules.**
- **`ops-db` first, minimums off first.** Start `ops-db` before raising; lower before stopping it (ADR-122, decision 3).
- **No pipeline deploy while the minimums are raised** (the code freeze already holds). **Re-read the minimums after any deploy:** `deploy/deploy_service.py:73-74` sends a PATCH with no update mask, and whether that clears a service-level minimum is **unverified**.
- **The service-level annotation's name is unobserved** (today's `describe` shows only `run.googleapis.com/maxScale` at the service level). H3 prints every `Scale` line so the new one is read, not assumed.
- **Never inject a fault live.** If a warm instance dies, its replacement starts cold and a question on it takes the degraded path (F).
- **Who runs what.** The owner runs every state-changing command (the `ops-db` start, the `--min` updates, the stop). The reads (`describe`, `revisions list`, `gcloud logging read`) are read-only and may be run by the owner or by the assistant.

The PowerShell block (the owner's terminal) extends the one at the top of this file; keep it in the same window for H2 to H5. The `!` forms are one line each, in Git Bash (use forward slashes), from the repo root; they start with their own variables because each `!` line is a fresh shell.

```powershell
$P = 'a2a-agentic-service-ops-gcp'; $R = 'us-central1'
$svc = 'ops-gateway','ops-orchestrator','ops-reporting','ops-sentiment','ops-forecast','ops-qa'
New-Item -ItemType Directory -Force .local\w1 | Out-Null    # .local/ is gitignored
```

| When | What | Who | Section |
|---|---|---|---|
| T−75 | `ops-db` running (start it if not); the cap headroom read | Owner starts; reads by either | H1; A5 note |
| T−60 | capture the state, then raise to 1 | Owner | H2 |
| T−55 | readback: each service at 1, a running instance shown from the system log | Either (read-only) | H3 |
| T−30 | smoke check: one question per area, each answering in seconds | Owner, in the browser | H4 |
| After the questions | lower to default, then readback | Owner, then either | H5 |

### H1. T−75: `ops-db` running

Read first. Expect `RUNNABLE  ALWAYS`. If it is not, start it with `RUNBOOK_GRADING.md`, "Open the window", step 2 (the `patch ... ALWAYS` and its wait loop). On 2026-11-11 `ops-db` read `RUNNABLE ALWAYS` 6 min 47 s after the start command, and the start operation read `DONE` after 9 min 29 s (`summary.md`, "What happened, in order"), so T−75 leaves room.

PowerShell (read; the start is the file step above):
```powershell
gcloud sql instances describe ops-db --project $P --format "value(state,settings.activationPolicy)"
```
`!` form, the read, then the start (owner) only if the read does not say `RUNNABLE  ALWAYS`:
```
gcloud sql instances describe ops-db --project a2a-agentic-service-ops-gcp --format "value(state,settings.activationPolicy)"
gcloud sql instances patch ops-db --activation-policy ALWAYS --project a2a-agentic-service-ops-gcp
```
Then read the headroom (the A5 note) and the paid balance (A1).

### H2. T−60: capture, then raise (owner)

The capture is read-only and is what H5 compares against. **Write down `$t0`:** the readback filters on it. **Capture and compare in the same shell** (PowerShell for both, or Git Bash for both): checked read-only on 2026-11-12, a capture written by PowerShell (`Out-File -Encoding utf8` adds a byte-order mark and CRLF line endings) and compared from Git Bash read `DIFFERENT` for all six services with nothing changed, and both shells read `same` when used alone.

PowerShell:
```powershell
foreach ($s in $svc) {
  gcloud run services describe $s --region $R --project $P --format export | Out-File -Encoding utf8 ".local\w1\$s-before.yaml"
  gcloud run revisions list --service $s --region $R --project $P --format "value(metadata.name)" | Out-File -Encoding utf8 ".local\w1\$s-revs-before.txt"
}
$t0 = (Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ'); $t0 | Out-File -Encoding ascii .local\w1\t0.txt; "raising at $t0"
foreach ($s in $svc) { gcloud run services update $s --region $R --project $P --min=1 --async }
```
`!` form, two lines (the capture and the time, then the raise):
```
P=a2a-agentic-service-ops-gcp; R=us-central1; mkdir -p .local/w1; for s in ops-gateway ops-orchestrator ops-reporting ops-sentiment ops-forecast ops-qa; do gcloud run services describe $s --region $R --project $P --format export > .local/w1/$s-before.yaml; gcloud run revisions list --service $s --region $R --project $P --format "value(metadata.name)" > .local/w1/$s-revs-before.txt; done; date -u +%Y-%m-%dT%H:%M:%SZ | tee .local/w1/t0.txt
P=a2a-agentic-service-ops-gcp; R=us-central1; for s in ops-gateway ops-orchestrator ops-reporting ops-sentiment ops-forecast ops-qa; do gcloud run services update $s --region $R --project $P --min=1 --async; done
```
`--async` returns at once (`--help`); without it each call may take minutes (on 2026-10-14 each `gcloud` call took 1 to 4 minutes, see F), and six in series could run past T−55. **Record, at the rehearsal, how long the six updates take to take effect.** An `--async` error is not shown: H3 is what finds it.

### H3. T−55: readback (either; read-only)

Four reads. **Done means all four hold for every service:** the setting shows 1; a start line with the reason; a startup probe success for every container; no shutdown.

Setup for the PowerShell reads below. It is safe to run in a window that did not run H2, because it reads `$t0` back from the file H2 wrote (the `!` forms already do):
```powershell
$P = 'a2a-agentic-service-ops-gcp'; $R = 'us-central1'
$svc = 'ops-gateway','ops-orchestrator','ops-reporting','ops-sentiment','ops-forecast','ops-qa'
$t0 = (Get-Content .local\w1\t0.txt).Trim()
$sys = 'resource.type="cloud_run_revision" AND log_id("run.googleapis.com/varlog/system") AND timestamp>="' + $t0 + '" AND '
```

**(a) The setting.** Each service must show a service-level minimum of 1 (the key name is **unobserved**) and its template `autoscaling.knative.dev/minScale: '0'` unchanged.
```powershell
foreach ($s in $svc) { "=== $s"; gcloud run services describe $s --region $R --project $P --format "yaml(metadata.annotations,spec.template.metadata.annotations)" | Select-String -Pattern 'scale' }
```
```
P=a2a-agentic-service-ops-gcp; R=us-central1; for s in ops-gateway ops-orchestrator ops-reporting ops-sentiment ops-forecast ops-qa; do echo "=== $s"; gcloud run services describe $s --region $R --project $P --format "yaml(metadata.annotations,spec.template.metadata.annotations)" | grep -i scale; done
```

**(b) A start with the minimum's reason, per service.** Cloud Run logs each start as `Starting new instance. Reason: REASON - DESCRIPTION`, and an instance started for a minimum carries `MANUAL_OR_CUSTOMER_MIN_INSTANCE` (`https://docs.cloud.google.com/run/docs/logging`, read 2026-11-12, which lists it beside `AUTOSCALING` and `DEPLOYMENT_ROLLOUT`). **Expect six lines, one per service. The reason line itself is unobserved** until the rehearsal; the same read for `AUTOSCALING` was observed on 2026-11-11 and prints `Starting new instance. Reason: AUTOSCALING - Instance started due to configured scaling factors …`. If a service shows no line with the minimum's reason, read its newest `Starting new instance` line of any reason: **a service that already had a running instance when the minimum was raised may not start a second one (unobserved)**, and an instance that started earlier and has not shut down (the read in (d)) satisfies the minimum. A reason other than the two above is a new observation: record it.
```powershell
$f = $sys + 'textPayload:"MANUAL_OR_CUSTOMER_MIN_INSTANCE"'
gcloud logging read ($f -replace '"','\"') --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name,labels.instanceId,textPayload)'
```
```
P=a2a-agentic-service-ops-gcp; T0=$(tr -d '\r' < .local/w1/t0.txt); gcloud logging read "resource.type=\"cloud_run_revision\" AND log_id(\"run.googleapis.com/varlog/system\") AND textPayload:\"MANUAL_OR_CUSTOMER_MIN_INSTANCE\" AND timestamp>=\"$T0\"" --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name,labels.instanceId,textPayload)' | cut -c1-200
```

**(c) A startup probe success for every container: nine lines** (gateway, orchestrator, `agent-reporting` and `mcp-incidents`, `agent-sentiment` and `mcp-feedback`, `agent-forecast` and `mcp-volume`, `agent-qa`), shaped `STARTUP HTTP probe succeeded after N attempts for container "<name>" on port <p> path "<path>".` (observed 2026-11-11; that wording is not in Google's documentation, only in this project's logs). **A line that says `STARTUP HTTP probe failed` means that start failed:** do not go on to H4; see "If a readback fails" below.
```powershell
$f = $sys + 'textPayload:"STARTUP HTTP probe succeeded"'
gcloud logging read ($f -replace '"','\"') --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name,textPayload)'
$f = $sys + 'textPayload:"STARTUP HTTP probe failed"'
gcloud logging read ($f -replace '"','\"') --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name,textPayload)'
```
```
P=a2a-agentic-service-ops-gcp; T0=$(tr -d '\r' < .local/w1/t0.txt); for w in succeeded failed; do echo "--- probe $w"; gcloud logging read "resource.type=\"cloud_run_revision\" AND log_id(\"run.googleapis.com/varlog/system\") AND textPayload:\"STARTUP HTTP probe $w\" AND timestamp>=\"$T0\"" --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name,textPayload)' | cut -c1-200; done
```
The second read (`failed`) must print nothing.

**(d) No shutdown line.** An instance's shutdown is logged on its stdout, not in the system log: the uvicorn line `Shutting down` in `jsonPayload.msg` (observed 2026-11-11, sentiment, 20:08:57Z). It carries the same `labels.instanceId` as the instance's start line (compare the last ten characters). **Expect nothing.** A line here means an instance went away after the raise: match its id to the start lines in (b) and (c); a shutdown of an instance that started before the raise, with a minimum instance still running, is not a failure.
```powershell
$f = 'resource.type="cloud_run_revision" AND jsonPayload.msg="Shutting down" AND timestamp>="' + $t0 + '"'
gcloud logging read ($f -replace '"','\"') --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name,labels.instanceId)'
```
```
P=a2a-agentic-service-ops-gcp; T0=$(tr -d '\r' < .local/w1/t0.txt); gcloud logging read "resource.type=\"cloud_run_revision\" AND jsonPayload.msg=\"Shutting down\" AND timestamp>=\"$T0\"" --project $P --order asc --limit 50 '--format=value(timestamp,resource.labels.service_name,labels.instanceId)' | cut -c1-120
```

**If a readback fails.** A service shows no minimum: run its update once more (`--min=1`) and read again. A start line is missing or a probe failed: do not raise again blindly; read that service's system log since `$t0` (the `--order asc` read above without the text filter), and decide at T−30 whether the demonstration runs on that service cold (C and the re-warm of C apply to it as written, F covers a failed start). The rehearsal is the day this is found, not the demonstration.

### H4. T−30: the smoke check (owner, in the browser)

Count first: the headroom read (A5 note) must leave room for the worst case there. Then, **before joining Zoom or sharing,** ask one question per area from the landing page's examples (they fill the input and do not submit): reporting, sentiment, forecast (C, steps 1 and 2; it is the same warm-up). **Each is expected to answer in seconds** (about 3 s, 2.6 to 3.4 s, warm on 2026-10-28; `docs/deploy-window-log.md`, phase 4, as cited in C), and each must be an answer, not a degraded result or an error. **A first answer that takes over about 10 s** (assistant-proposed, not a measured threshold and not owner-decided) means an instance was not warm: stop and run H3 (b) to (d) again before going on. Three questions, 9 model calls (A5 note).

*2026-11-23 (owner-decided 2026-11-23, from the rehearsal; assistant-drafted.)* **The H4 threshold is 10 s,** set by the owner from the day's measurements: warm maximum 5.1 s (the first answer after the raise), warm median 2.6 s, cold minimum 20.1 s. It replaces "assistant-proposed, not a measured threshold and not owner-decided" above and keeps the same number. A first answer over 10 s means an instance was not warm: stop and run H3 (b) to (d) again.

### H5. After the questions: lower, then read back (owner, then either)

Do not lower while the instructor may still ask for a live question. Lower only after the instructor ends the questions (or, at the rehearsal, after H4's wait and its last question). `--min=default` removes the service-level minimum (`--help`: "or 'default' to remove"), which returns each service to its state of 2026-11-12.

PowerShell:
```powershell
foreach ($s in $svc) { gcloud run services update $s --region $R --project $P --min=default --async }
```
```
P=a2a-agentic-service-ops-gcp; R=us-central1; for s in ops-gateway ops-orchestrator ops-reporting ops-sentiment ops-forecast ops-qa; do gcloud run services update $s --region $R --project $P --min=default --async; done
```
**Then read back (read-only), once the updates have taken effect.** Expected: `describe` shows **no service-level minimum** (the `Scale` lines of H3 (a) are back to today's: `run.googleapis.com/maxScale` and the template's `minScale: '0'`), **`revisions list` is the same as before** (no new revision from raising or lowering), and the `--format export` is the same as before (it proves the template did not change, not only the revision names; it is the C4 comparison of `evals/l106/README.md`).
```powershell
foreach ($s in $svc) {
  gcloud run revisions list --service $s --region $R --project $P --format "value(metadata.name)" | Out-File -Encoding utf8 ".local\w1\$s-revs-after.txt"
  gcloud run services describe $s --region $R --project $P --format export | Out-File -Encoding utf8 ".local\w1\$s-after.yaml"
  "{0}: revisions {1}; export {2}" -f $s,
    $(if (Compare-Object (Get-Content ".local\w1\$s-revs-before.txt") (Get-Content ".local\w1\$s-revs-after.txt")) {'DIFFERENT'} else {'same'}),
    $(if (Compare-Object (Get-Content ".local\w1\$s-before.yaml") (Get-Content ".local\w1\$s-after.yaml")) {'DIFFERENT'} else {'same'})
  gcloud run services describe $s --region $R --project $P --format "yaml(metadata.annotations,spec.template.metadata.annotations)" | Select-String -Pattern 'scale'
}
```
```
P=a2a-agentic-service-ops-gcp; R=us-central1; for s in ops-gateway ops-orchestrator ops-reporting ops-sentiment ops-forecast ops-qa; do gcloud run revisions list --service $s --region $R --project $P --format "value(metadata.name)" > .local/w1/$s-revs-after.txt; gcloud run services describe $s --region $R --project $P --format export > .local/w1/$s-after.yaml; echo "$s: revisions $(diff -q .local/w1/$s-revs-before.txt .local/w1/$s-revs-after.txt >/dev/null && echo same || echo DIFFERENT); export $(diff -q .local/w1/$s-before.yaml .local/w1/$s-after.yaml >/dev/null && echo same || echo DIFFERENT)"; gcloud run services describe $s --region $R --project $P --format "yaml(metadata.annotations,spec.template.metadata.annotations)" | grep -i scale; done
```
If the export shows `DIFFERENT`, read the differing lines (`Compare-Object` or `diff` on the two files). The export leaves out the volatile fields: read 2026-11-12, it holds no `operation-id`, no `lastModifier`, no `generation` and no `status`, so after lowering a `DIFFERENT` is a real difference, most likely a minimum annotation that was not removed. (Between H2 and the lowering, with the minimums raised, the only expected difference is the added service-level minimum.) **Only after this readback** stop `ops-db`, if the window is closing (G; the order is lower, read back, then stop). Record in the window log (`docs/deploy-window-log.md`): the time raised and lowered, the minutes the updates took, the six-by-nine readback results, and any shutdown line.

*2026-11-23 (the first run of section H; owner present; assistant-drafted; evidence in `evals/results/rehearsal/2026-11-23/` and the note under ADR-122.)* **What the run read, against what H marked unobserved.**
- **The annotation** is `run.googleapis.com/minScale: '1'` at the service level (H3 (a) printed it), the template's `autoscaling.knative.dev/minScale: '0'` unchanged. **No revision was created:** the revision list, `spec.traffic` and the `--format export` (apart from that one added line) were identical before and after on all six services, compared in Git Bash for both.
- **The start line** is `Starting new instance. Reason: MANUAL_OR_CUSTOMER_MIN_INSTANCE - Instance started because of customer-configured min-instances or manual scaling.` H3 (b) printed six, one per service, within 50 ms of each other. H3 (c) printed nine probe successes and no failure; H3 (d) printed nothing until after the lowering.
- **Timing:** the six `--min=1 --async` calls were made 19:30:57 to 19:31:17 Central (the Cloud Audit Log), the instances started at 19:32:29, the last probe passed at 19:32:56, so about 2 minutes. `--async` printed "is updating asynchronously" and nothing else; the readback found no failure. The six `--min=default` calls were made 20:47:03 to 20:47:24; the readback at 20:48 showed no service-level minimum, the exports, revision lists and `spec.traffic` identical to the start, all six `Ready=True`.
- **The H3 (b) case of a service that already has a running instance** was not observed: all six were cold at the raise. **Whether a deploy's PATCH clears the minimum** was not observed: nothing deployed.
- **After lowering,** the instances shut down on their own idle timers (20:49:12 to 20:58:29), not at the lowering.
