# D12: ADR-128 deployed (2026-12-14; owner session, ADR-110 and ADR-127; assistant-drafted)

Owner present throughout. The owner ran every command that changed GCP state, at `!`, with the literal
project id. The assistant ran reads only (`describe`, `list`, `logging read`, `builds log`, `verify.py`, `git`,
`gh`). Times are UTC (the owner's machine is UTC-6). Plan: `plan.md` (committed before the first live
question; L10 appended and committed before it was asked). Ledger: `ledger.jsonl`.

## Result

**ADR-128 is deployed and live-checked. L1 to L7 all met (and L8, L9, L10). No rollback.** Build
`4c2d5f3f-65c8-4ae1-931b-bf2c0b4486d4`, commit `41a511b1403eec2d3fc9f6b861a1b9892f7dd0a4` (PR #113's merge),
`SUCCESS`, 17 of 17 steps. Pipeline `verify` 35 PASS, 0 FAIL; `verify.py --ipv4` from the owner's machine
35 PASS, 0 FAIL, 21 INFO, exit 0.

## Phase 0

- `main` clean, equal to `origin/main`; code diff `8ec22db..HEAD` is PR #113's commits plus three
  `deploy/RUNBOOK_*.md` files. No `REPORTING_AS_OF_DATE` or `DATASET_WINDOW_*` in any deploy file; the
  constants apply, so the R4 start-up checks could not refuse.
- Deviation from the prompt's wording (owner accepted): every Dockerfile runs `COPY packages packages`,
  QA's included. `periods` is installed only where the service declares it (reporting, sentiment); QA's
  venv, and so its image, excludes it, which keeps QA's period resolution independent.
- Model status: `gemini-3.5-flash-lite` row on Google's deprecations page, read through a fetch tool
  (clean markdown): release July 21, 2026, "No shutdown date announced". Not a stop.
- Next.js: pin `16.4.1`. Seven published advisories (all medium, 2026-11-03) name `16.4.5` as the fix:
  GHSA-pc58-hwjq-p385, GHSA-rhh4-g77r-r9qj, GHSA-vvgp-ww4w-46vf, GHSA-7qx7-33qx-rqx2, GHSA-mfr8-8qww-v76h,
  GHSA-vc7v-qv4w-wrv8, GHSA-f3mh-rxg3-f5g2. Stop under the prompt's rule; **owner ruling 2026-12-14: not a
  blocker** (static export served by FastAPI, no Node runtime, ADR-080; every advisory needs a Next.js
  server runtime; the deployed gateway already ships 16.4.1). The upgrade to 16.4.5 goes to the small-fix
  batch.
- The 31 skipped tests: integration suite on the local database, 1127 passed, 0 failed, 0 skipped. Predictions
  fingerprint 7,521 rows, `a340b82d…e259f`, equal before and after; `git status` clean.
- Rollback targets read as expected: gateway `00005-m67`, orchestrator `00012-t27`, reporting `00010-xtq`,
  sentiment `00006-8jp`, forecast `00006-nsf`, QA `00007-w9l`. Trigger disabled and equal to the repo file;
  `ops-db` `STOPPED NEVER`. Retry log, 7 days: 0.

## `ops-db`, trigger, build

- `ops-db` start: operation 17:17:22Z to `DONE` 17:28:13Z (10 min 51 s); `RUNNABLE ALWAYS` on two reads
  (17:28:21Z, 17:29:37Z). The CLI printed an error after its 120 s wait ("taking longer than expected",
  exit 1); the operation list showed `RUNNING`, then `DONE`. Stop: operation 18:27:12Z to `DONE` 18:27:55Z;
  `STOPPED NEVER` on two reads (18:28:07Z, 18:29:22Z). Total 1 h 10 min 33 s from the start operation to the
  stop's `DONE`, against the 4-hour limit.
- Trigger enabled 17:35:13Z, build run 17:35:55Z, build finished 17:42:39Z, trigger disabled 17:43:24Z
  (audit log). Enabled 8 min 10 s. Read back `disabled: True`, filters and substitutions equal to the repo.
- Build steps: eight image builds (17:37:03 to 17:38:14), push 17:38:14 to 17:39:11, render, then deploys QA,
  sentiment, forecast, reporting, orchestrator, gateway (17:39:16 to 17:42:16), `verify` 17:42:16 to
  17:42:39. `results.buildStepImages`: docker `sha256:fbc05705…`, python `sha256:5e2bdb1b…`, cloud-sdk
  `sha256:b38f2881…`, equal to the pins in `deploy/cloudbuild.yaml` and ADR-121.
- New revisions, each at 100% and `latestRevision: true`, image tag `41a511b…`, minScale 0: gateway
  `00006-9g9`, orchestrator `00013-4zd`, reporting `00011-6d5`, sentiment `00007-48n`, forecast `00007-svv`,
  QA `00008-p9l`. No `ERROR` or higher log line on any revision from 17:35Z to close; no start-up refusal.
  Eight WARNING lines, all the `verify` runs' deliberate unauthenticated probes being refused.

## Live questions (paid key; the owner typed each once)

Sign-in: gateway `POST /auth/exchange` 200 at 18:06:14Z (no id or link recorded). Model calls: 3 for an
answered question, 2 for a period decline (QA's period check calls no model). All routing `route_v6`;
parse `parse_v5` (reporting), `parse_v2` (sentiment), `parse_v1` (forecast); QA `qa_interp_v2`.

| id | Route | Outcome | `qa_status` | QA interpretation | Calls | Cost | Expectations |
|---|---|---|---|---|---|---|---|
| L1 | reporting | answered | verified | no flag | 3 | $0.001899 | met (141 of 160, 88.13%, 2026-07-01 to 2026-07-31; no trim) |
| L2 | reporting | answered | verified | `faithful` false, `differs_in` ["dates"] (advisory) | 3 | $0.002148 | met (2,067 / 18,063, 11.4433; exact trim sentence; Period "(trimmed: …)") |
| L3 | reporting | answered | verified | `faithful` false, `differs_in` ["dates"] (advisory) | 3 | $0.002011 | met (northeast 595, southeast 563, central 504, west 405 = 2,067; no "assumed", no trim) |
| L4 | sentiment | answered | verified | `faithful` false, `differs_in` ["dates"] (advisory) | 3 | $0.001925 | met (2026-03-01 to 2026-08-30; 340 comments; figures equal `g2.md`) |
| L5 | reporting | `not_available` | gateway `verified`; no line shown | no model call | 2 | $0.001471 | met (range_backwards template; "(end before start)") |
| L6 | reporting | `not_available` | gateway `verified`; no line shown | no model call | 2 | $0.001352 | met (range_outside_data template; "(outside the data)") |
| L7 | reporting | `not_available` | gateway `verified`; no line shown | no model call | 2 | $0.001346 | met (text equals `NOT_SUPPORTED_TEXT`; no Period part) |
| L8 | sentiment | answered | verified | no flag | 3 | $0.001801 | met (212 comments, 2026-07-01 to 2026-07-31) |
| L9 | forecast | answered | verified | no flag | 3 | $0.001514 | met (8-week forecast; unchanged) |
| L10 (extra) | sentiment | answered | verified | `faithful` false, `differs_in` ["dates"] (advisory) | 3 | $0.001913 | met (173 comments; 99 / 31 / 29 / 14; 1 flagged; exact trim sentence) |

L-74 (owner-decided 2026-12-14): the interpretation check flagged `faithful` false, `differs_in` ["dates"] on all four answers whose period kind was not `previous` (L2 `range`, L3 `all_time`, L4 `past`, L10 `named`), including L4, which was not trimmed; L1 and L8 (kind `previous`) were not flagged, and on 2026-12-01 the same check did not flag the 2026-03-01 "past six months" answers. The cause is not trimming alone; the likely cause is what the check receives after ADR-128's request change (R8), not yet verified against the code.

Notes. The reason of a decline (L5 to L7) is not in the logs (redacted to a length and a hash, code
`not_supported`); it is read from the card's text, which is the template for that reason, and its length
equals the log's `reason_chars` (128 for L5, 162 for L6; L7's text equals the template byte for byte). L1's
paste had no verification line; the log verdict is `pass`. L9's weekly values displayed sum to 1,323 and the
total reads 1,322: correct by data dictionary section 6, "Answer text", rule 2 (the total is rounded from the
exact sum). L10's card reads "1 comments" (a count of 1 in the plural form): cosmetic, to the small-fix batch.

## Caps and cost

10 of 12 questions, 27 of 50 model calls, $0.017380 at list price. No retake and no retry. The two `verify`
runs (outside the caps): 2 questions, 6 calls, $0.003854. Together $0.021234 at list price. Paid balance
$6.09 before and $6.07 after (owner-read, console).

## Close

Retry log (`llm attempt failed`), 1 day: 0. Closing state read 18:29Z: six services on the new revisions at
100%, no minimum instances; trigger `disabled: True`; `ops-db` `STOPPED NEVER`. The invite `owner-laptop-7`
expires on its own.
