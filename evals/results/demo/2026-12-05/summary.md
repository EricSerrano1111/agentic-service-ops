# D8: demonstration day, 2026-12-05: warm-instance procedure (ADR-122, `deploy/RUNBOOK_DEMO.md` H)

Owner present throughout. The owner ran every state-changing command; the assistant ran only read-only
`describe`, `list`, `operations list` and `logging read` commands. Times are Central unless marked Z.
Evidence in this folder: `g0.txt`, `before/`, `g1-dbstart.txt`, `t0.txt`, `g2.txt`, `raised/`, `g3.txt`,
`g4-lower.txt`, `after/`, `g4-dbstop.txt`, `g4-final.txt`, and the two read-only scripts `poll_db.sh` and
`readback_g2.sh`. No commit. The post-demonstration PR collects `.local\d7\`, `.local\d8\`, ADR-126 and the
runbook notes.

## Gates

| Gate | Time | Result |
|---|---|---|
| G0 preflight | 12:23–12:30 | Everything as expected. Repo `main`, clean, `e038d8a`. Six serving revisions as expected, each 100%, `latestRevision`. No service-level minimum. Trigger disabled. `ops-db` `STOPPED NEVER`. Invite `owner-laptop-6` active to 2026-12-07 23:54. `/api/ask` today: 0. Paid balance $6.11 (owner, console; floor $5). |
| G1 database | 12:32–12:41 | Start operation 18:32:09Z, `DONE` 18:40:36Z (8 min 27 s). `RUNNABLE ALWAYS` on two consecutive reads after `DONE` (18:40:58Z, 18:41:35Z). |
| G2 warm instances | 13:01–13:04 | Six `--min=1 --async` calls 19:01:58Z–19:02:19Z (audit log). Six `MANUAL_OR_CUSTOMER_MIN_INSTANCE` starts at 19:03:24Z (86 s after the first call). Nine probe successes 19:03:30Z–19:04:00Z, no probe failure, no shutdown. Each service: service-level `run.googleapis.com/minScale: '1'`, template `minScale: '0'`, revision list and `spec.traffic` the same as G0. The only export difference was the added minimum line. |
| G3 smoke check | 13:07–13:14 | Sign-in 13:07 in a normal window. Q1 reporting 5.4 s UI / 5.34 s gateway. Q2 sentiment 3.3 s / 3.20 s. Q3 forecast 3.1 s / 3.00 s. All answered and verified. No instance start beyond the six minimum starts. Warm and ready. Stop rules did not fire. |
| G4 lower | 15:10–15:12 | Owner said "done" at about 15:10. Six `--min=default --async` calls 21:11:11Z–21:11:32Z (audit log). Readback 21:11:37Z: no service-level minimum, scale lines as at G0. Revision lists, `spec.traffic` and exports identical to G0 on all six. All `Ready=True`. |
| G4 stop | 15:14–15:16 | Stop operation 21:14:08Z, `DONE` 21:14:50Z (42 s). `STOPPED NEVER` on two consecutive reads after `DONE` (21:15:05Z, 21:15:42Z). Trigger `disabled = True` (21:15:59Z). |

## Warm period and cost

- **Warm period:** from the first raise call (19:01:58Z, 13:01:58) to the last lower call (21:11:32Z,
  15:11:32): **2 h 9 min 34 s (2.159 h)**.
- **List-price estimate:** 2.159 h × $0.6156 an hour (ADR-122) = **about $1.33**. That is close to ADR-122's two-hour
  figure ($1.23) and under its $1.85 three-hour ceiling. The free tier may cover it, but this
  estimate doesn't count on it.
- The instances themselves logged `Shutting down` (nine containers) at 21:12:41Z–21:12:48Z, about 70 to 95 s after
  the lowering. On 11-23 they had idled 2 to 11 minutes after it. This is a new observation, not a problem.
- `ops-db` ran from 18:32:09Z to 21:14:50Z, **2 h 42 min** (not part of the ADR-122 estimate).
- The minimums were down by 15:11, inside the 17:00 ceiling.

## Questions, from the logs only

- **`/api/ask` POSTs at the gateway today (since 08:00Z, Pacific midnight): 12**, all HTTP 200. Of the 50-a-day
  cap, 38 remain.
  - 3: the G3 smoke check, 19:08–19:11Z.
  - 1: at 19:15:53Z (13:15:53), after the G3 readback and before the presentation (sentiment, answered,
    2.71 s).
  - 8: during the presentation, 20:34:02Z–20:38:08Z (14:34–14:38).
- **None took over 10 s.** The slowest gateway time was 5.34 s (Q1 of the smoke check). During the
  presentation, times ran from 0.62 s to 2.87 s.
- **Nothing degraded.** There were no errors, no `llm attempt failed` retries, no probe failures, and no instance start
  other than the six minimum starts at 19:03:24Z, so every question was served warm.
- **The presentation's eight outcomes:**
  - 4 answered: reporting, sentiment, forecast, reporting.
  - 2 `needs_clarification`:
    - one routed `ambiguous`;
    - one routed `reporting`, with the reporting agent returning `technician_ambiguous`.
  - 2 `declined`: `out_of_scope`.

  Clarifications and declines are designed paths, not degradations. `technician_ambiguous` is the reporting
  agent's intended no-figures result when a named technician matches more than one person
  (`services/agent_reporting/src/agent_reporting/executor.py:9-12`, ADR-073), so the `.code` on that line is not
  a failure.

## What went off-script, and what was done

1. **An invite id was printed (G0).** A header read of `scripts/invites.py list`, done before the id column was
   stripped, printed one invite's id in a tool result. That invite expired on 2026-10-13. Per the owner,
   this is recorded here as a slip, with no other action. The id is not reproduced anywhere, and every later
   invite read stripped the id column first.
2. **The `ops-db` start ran in a separate PowerShell window, not at `!` (G1).** That was the same setting where the stop
   silently failed on 12-04. The assistant read back at once: the new operation had registered (18:32:09Z),
   and G1's readback confirmed it. No other effect.
3. **The raise ran before t0 was recorded (G2).** t0 was taken from the Cloud Audit Log instead (first
   `ReplaceService` 19:01:58Z). It covers the same period. No other effect.
4. **The commands differed from the runbook (owner-decided at G0, for the post-demonstration runbook note):**
   - **Raise and lower:** the literal form, with the project id and region written out, in place of the runbook's
     `P=…; R=…;` form (`RUNBOOK_DEMO.md:715`, `:786`). They are identical once expanded.
   - **Start:** `--quiet` was added (`RUNBOOK_DEMO.md:695` has none). It ran without a prompt.
   - **Stop:** `RUNBOOK_GRADING.md:95` (PowerShell, `$P`, no `--quiet`) was run at `!` with the literal project id
     and `--quiet`. It printed `Updated`, and the readback confirmed it.
   - **Recommended runbook note:** give the start and stop at `!` with the literal id and `--quiet`. A database
     readback should accept only an operation that started after the command and reads `DONE`, followed by two
     consecutive expected-state reads. The newest operation listed at the time of the command is the previous one,
     and a plain "`DONE`" check would pass on it.

## Final state (read 21:11:37Z to 21:15:59Z)

- **Minimums removed** on all six services. The service-level scale lines are as they were at G0. The readback
  ran 5 s after the last lower call, so it shows the accepted spec. **That the change took effect is shown by the
  shutdowns:** all nine containers logged `Shutting down` at 21:12:41Z–21:12:48Z, about 70 to 95 s after the lower
  calls, and no instance started after them.
- **Revisions unchanged:** gateway `00005-m67`, orchestrator `00012-t27`, reporting `00010-xtq`, sentiment
  `00006-8jp`, forecast `00006-nsf`, QA `00007-w9l`, each at 100%, `latestRevision`. The revision lists and
  `--format export` match G0 byte for byte.
- **`ops-db` `STOPPED NEVER`**, on two consecutive reads after the stop operation was `DONE`.
- **Trigger `deploy-reporting-slice` disabled** (`True`).
- The invite `owner-laptop-6` was not touched. It expires 2026-12-07 23:54. No new invite was made.

## Checks on this folder before the PR

- **No invite id, token or link** is in any file under `.local\d8\`. A grep for `invite_id`, `token` and invite-link
  shapes matched only the auth-mode values `GATEWAY_AUTH` / `A2A_AUTH` in the exported service specs. Those are
  15-character mode words (`google_id_token`, as in the committed `deploy/cloudrun/orchestrator.yaml:2`), not
  secrets. The log reads stored only narrow `value(...)` fields, with no question text.
- `git status` is clean. Nothing outside `.local\` changed, and there was no commit.
