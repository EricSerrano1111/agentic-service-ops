# D18 summary: the Editor-role removal (ADR-132) and the D17 batch deploy (ADR-131, ADR-133), 2026-12-15 (assistant-drafted)

Plan: `plan.md` (written before any live question). Ledger: `ledger.jsonl` (the `verify` runs and six questions; the first line of each is a trace id, not a secret). The full record is the entry "The D17 batch deploy and the Editor-role removal, 2026-12-15 (D18…)" in `docs/deploy-window-log.md`; this file is the short form.

**Result.** Everything planned was met; nothing was rolled back.

| Step | Result |
|---|---|
| Phase 0 | `main` at `fb544f9f10bb67941bba86317971db1e9ba255fa`, clean; the 23 changed paths all from PR #120; integration suite 1131 passed, 0 skipped; fingerprint `a340b82d…e259f` equal before and after; rollback targets as expected; the trigger disabled; `ops-db` stopped; retry log 0 |
| `ops-db` | start operation 00:39:52Z to `DONE` 00:49:20Z; stop 01:33:03Z to `DONE` 01:33:46Z; ran 53 min 54 s (limit 4 h) |
| Editor removal (ADR-132) | `SetIamPolicy` 00:54:51Z; policy 13 bindings to 12; only `roles/editor` differs; the compute account holds no binding; also equal at the close |
| Build `3068ff8a-ddf6-4c1e-b2f3-b41cb4069b22` | `SUCCESS`, 17 of 17 steps, step images equal the ADR-121 pins, `verify` step 35 PASS, 0 FAIL, 21 INFO; trigger enabled 01:02:45Z, disabled 01:11:42Z |
| `verify.py --ipv4` (owner's machine) | run 1: 34 PASS, 1 FAIL (the assistant's `CALLER_SA` slip; no request, no model call); run 2: **35 PASS, 0 FAIL**, exit 0 |
| Logs since the removal | no ERROR or higher on the Cloud Run revisions, no permission denial, no start-up refusal; the only entry naming the compute account is the removal's audit record |
| Public checks | `/data-and-models/` 200; `robots.txt` byte-equal; the committed all-pages no-IDs check on live HTML: 0 hits on all five pages (`/results/` was 10) |
| Live questions | N1 to N6 all **met** (below) |
| Page checks | P1 and P2 **met** (owner in the browser; the assistant's read of the live HTML agrees) |

**Live questions** (route `route_v6`, QA `qa_interp_v4c`):

| id | Route | Outcome | Faithful | Calls | Cost | Server time | Figures |
|---|---|---|---|---|---|---|---|
| N1 | reporting | answered, verified | true | 3 | $0.001770 | 2.43 s | 141 of 160, 88.13% |
| N2 | sentiment | answered, verified | true | 3 | $0.001649 | 3.12 s | 7,521 comments: 3,771 / 1,685 / 1,464 / 601; 54 flagged (equal to the pre-computed independent count) |
| N3 | sentiment | answered, verified | true | 3 | $0.001636 | 2.54 s | 29 of 173 vs 1,435 of 7,348; p = 0.3637; no clear change (equal to the pre-computed figures) |
| N4 | reporting | answered, verified | true | 3 | $0.001837 | 2.44 s | 595 / 563 / 504 / 405 (2,067) |
| N5 | forecast | answered, verified | true | 3 | $0.001432 | 2.91 s | 8 weeks, total about 1,322 |
| N6 | reporting | `not_available` | not run | 2 | $0.001471 | 1.73 s | backwards template; the legend's new "not run" line exact |

**ADR-131's live timing (no threshold).** N2, the first full-window request live: 3.12 s server time; the sentiment tool's read 174.7 ms (N3's second request, 90.4 ms). Locally: 0.363 s (median of 3).

**Caps.** 6 of 10 questions, 17 of 40 model calls, $0.009795 of $0.10 at list price. The `verify` runs, outside the caps: 6 calls, $0.003609. Paid balance: $5.48 before; $5.47 after.

**Not an expectation, recorded.** Seven Next.js advisories dated 2026-12-15 name `16.5.2` against the deployed `16.4.5`; the owner ruled it not a blocker (static export, no Node runtime, ADR-080; our pages do not use `next/link`). The upgrade goes in the next small PR.
