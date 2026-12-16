# Evaluation report final pass: checklist (due 2026-12-01)

*Drafted 2026-11-11 (from the read-only project audit, `docs/audits/2026-11-11-project-audit.md`; the list of items was set by the owner at the audit triage). A plan, not a decision: nothing here has been done.*

*2026-11-30 (the final pass, trimmed; owner-decided 2026-11-30; assistant-drafted).* **The pass ran as a docs-only change** (branch `docs/final-pass-2026-12-01`), plus one `.gitattributes` line.
- **Done:**
  - The full traceability re-read ("Also check", 2026-11-23): NFR-5 is now met; met 15, partly met 8, not yet built 0, open 1, optional 3.
  - Item 1: the report's body brought up to the current build (§1, §4, §4.6, §8 and §10), and the 16 body-section status lines marked final.
  - From item 3: a fresh GCP total in the report body (§4.7, from the owner's 2026-11-23 reading in the sprint log), and the `.gitattributes` line `web/data/results.json text eol=lf`.
  - §7 of the report: ADR-125.
  - Limitations L-111 and L-112 appended.
- **Deferred to after 12-05, owner-decided, not done:** item 2 (the CI counts in three documents), item 4 (the Sprint 6.5 summary row) and item 5 (link or copy the audit tables). Reason: repository housekeeping that no grader-facing document or slide depends on, with four evenings before the final.
- **Decided, no change:** the results page keeps its fixed strings ("Current build, 2026-10-28", "Whole project, 2026-10-01 to 10-28") and its pinned GCP quote. It describes what was measured on that build (report §10). Changing them is a spec change and a redeploy, which the code freeze rules out. The fresh total is in the report body only, so `scripts/build_results_data.py`, `web/data/results.json` and `tests/unit/test_results_data.py` are unchanged.
- **Not changed:** `deploy/RUNBOOK_DEMO.md:481` is left for the runbook rewrite after the deck (owner-decided 2026-11-30).

**The pass is one planned pull request,** because the report, the results page's data and a test that pins it must change together (item 3 below); done piecemeal, CI fails between the pieces. The final submission with the documentation packet is 2026-12-05 (ADR-117). Window B, the grading window, is 2026-12-01 to 12-12 (ADR-107, ADR-118).

**Rules that apply while doing it.** Dated entries in the risk register, sprint log and decisions log are append-only (`CLAUDE.md`), so items that touch them are new dated notes, not edits. The evaluation report's body sections are a draft until this pass and may be edited; its Limitations log entries are append-only. `docs/academic/` is the owner's and is not touched.

Each item cites the audit finding it comes from.

## 1. Bring the report's body up to the current build (F-07)

The header notes at `docs/evaluation-report.md:12` and `:14` record builds `9599bae` (2026-10-30) and `8ec22db` (2026-11-11). The body sections, drafted 2026-10-28 or earlier, do not carry them:

- **§4.6 cold starts** (`docs/evaluation-report.md:198`): says "every reading stayed inside the 120 s ceiling". Add the failed cold starts of 2026-10-30 (L-106) and the 2026-11-11 result: not reproduced on either configuration; ADR-120 deployed and untested against the failure (L-106 status line, owner-decided 2026-11-11).
- **§10 cold-start line** (`:394`): "at most 61.2 s in the browser" is the 2026-10-28 reading; say which build it was taken on.
- **§8** (`:355`): "to be fixed before Window B" for the L-105 traffic pin. It was fixed and deployed on 2026-10-30 (`docs/production-grade-audit.md`, note of 2026-10-30).
- **§10 change table** (`:383-388`): it stops at the 2026-10-28 build (`b6fa907`). Add the 2026-10-30 build (`9599bae`: cache headers and redirect, explicit traffic blocks, the results page) and the 2026-11-11 build (`8ec22db`: ADR-120's deploy settings, the liveness handler change, ADR-121's pinned step images; the application images were rebuilt from unpinned `FROM` lines).
- **Check the change table against the build that is deployed on the day.** If anything deploys after `8ec22db` and before 12-01, the table is out of date again.

## 2. Refresh the CI counts in three documents (F-20)

The row "CI green on `fa2c7cd`: 2722 unit and 1096 integration passed" appears in `docs/evaluation-report.md:340`, `docs/production-grade-audit.md:21` and `docs/architecture.md:285`. On 2026-11-11, CI on `main` at `0bab705` ran 3068 unit passed with 3 skipped, and integration 1096 passed with 31 skipped (audit F-20). Refresh with the commit and counts of the day. In the audit and architecture documents the row is a dated record, so add a dated note beneath it rather than editing it. Check the final-pass commit's own CI run for the numbers; do not copy these.

## 3. Change the results page's figures together (F-21)

`web/data/results.json` is generated from the report and committed, and `tests/unit/test_results_data.py` pins the figure strings. If any pinned figure changes, **all of these change in the same pull request:**

1. the report text (`docs/evaluation-report.md`);
2. `scripts/build_results_data.py` (its quote constants: `GCP_QUOTE` at line 51, `AUDIT_QUOTE`, `FR03_ROW`, `NO_GO`);
3. `web/data/results.json`, regenerated by the script, never edited by hand;
4. the expected figures in `tests/unit/test_results_data.py` (for example `"cost_gcp": "$8.79"` at line 171 and `"production_grade": "11 of 12"` at line 168).

**Add the line-ending root fix in the same pull request (owner-decided 2026-11-11, from F-11):** a `web/data/results.json text eol=lf` line in `.gitattributes`, so the file is LF in every checkout. On Windows with the system `core.autocrlf=true`, the working copy of `results.json` is CRLF (481 CR bytes on 2026-11-11) although the committed blob is LF with none, which is why `tests/unit/test_results_data.py` normalises CRLF before its newline and UTF-8 check. This pass edits `results.json` anyway, so the attribute rides with it. The tests that normalise (`text_of`, and the check above) can stay.

The figure that is certainly stale is **the GCP cost**: the pinned quote is "GCP cost from 2026-10-01 to 10-28" (`docs/sprint-log.md`, the 2026-10-28 note), which predates the deploy sessions of 2026-10-28, 10-30, 11-10 and 11-11. Get a fresh owner reading from the billing console, record it as a new dated sprint-log note (append-only), and point `GCP_QUOTE` at it. A quote must appear on exactly one line of its source file (`build_results_data.py`, `quoted_line`), so a new note must not repeat the old quote.

**The results page's fixed strings** (data dictionary §6 rule 11, `docs/data-dictionary.md:587-591`): "Current build, 2026-10-28" and "Whole project, 2026-10-01 to 10-28". They are fixed strings by rule, and `tests/unit/test_ui_source.py:326` pins "Current build, 2026-10-28". **Changing either is a spec change, not a copy edit:** it needs a dated note on rule 11 and the matching test change, and it changes the gateway's UI, so it is a redeploy, which the owner's code-freeze rule (sprint log, 2026-11-11) covers until after the demonstration. Decide before 12-01 whether the page keeps describing the 2026-10-28 build (true of what was measured, per the report's §10) or moves.

## 4. Add a Sprint 6.5 row to the sprint log's Cumulative Summary (F-41)

The summary table (`docs/sprint-log.md`, "Cumulative Summary") ends at Sprint 6; the 6.5 work is recorded only as dated notes under Sprint 6. Append a 6.5 row at the 6.5 close, as a dated addition, and add the "closed 2026-10-13" that rows 4 and 6 carry to the §10 Sprint 5 row in `docs/architecture.md` (a dated note).

## 5. Option: link the audit tables in §8 instead of copying them

§8, "Production-grade status", reproduces the item table. The audit's own tables (`docs/production-grade-audit.md`, and now `docs/audits/2026-11-11-project-audit.md`) are the evidence. Linking them keeps one copy to maintain, and avoids a fourth place for item 2's counts to go stale. Copying keeps the report self-contained for a grader who reads only the report. Decide at the pass; this checklist does not.

## Also check at the pass

- The report's header notes (`docs/evaluation-report.md:12-14`) name the current build. If a build deploys after `8ec22db`, add a note rather than assume.
- The Limitations log: L-108, L-109 and L-110 are open and record F-12, F-13 and F-24. If any is fixed after the demonstration, close it with a dated note.
- `docs/requirements-traceability.md` counts against its rows, if any requirement's status changes.
- *2026-11-23 (owner-decided).* A full re-read of every row and the counts in `docs/requirements-traceability.md` before 12-05. The 2026-10-18 notes predate the 6.5 deploy (e.g. the synthetic-data notice and the liveness probes were fixed then); the Part 1 scorecard quotes these counts.

## After the demonstration (code)

*Added 2026-11-11 (owner-decided 2026-11-11).* These are not part of the 12-01 pass. **Service code is frozen until after the demonstration** (owner-decided 2026-11-11), so that `main` keeps matching the deployed commit `8ec22db`. Each item that changes a service is a code change with a redeploy of that service, under its own decision and the deploy runbooks; none is scheduled. Findings are in `docs/audits/2026-11-11-project-audit.md`.

**Code fixes recorded as limitations (evaluation report):**

- **L-108 (F-12):** a non-JSON reply from the orchestrator is shown as "unreachable" (503), not as `upstream_error` (502). Fix: treat a non-JSON body as `(status, {})` in `services/api_gateway/src/api_gateway/upstream.py:91-98`, or record the behaviour in data dictionary §6 rule 5. Gateway redeploy.
- **L-109 (F-13):** latent, only with `QA_INTERP_MODE=enforce`. Fix: do not attach `best_answer` when `state.qa_failed` is set (`services/orchestrator/src/orchestrator/app.py:799-800`), or return `not_checked` for the second attempt (`degraded.py:61-62`). Orchestrator redeploy.
- **L-110 (F-24):** the "Interpreted as" line reads "Measure: measure not recognised". Fix: change `METRICS["unsupported"]` to "not recognised" (`services/api_gateway/src/api_gateway/interpret.py:38`) and add a test, or amend rule 2 with a dated note. Gateway redeploy.

**The seven findings the triage left for after the demonstration:**

- **F-22:** `tests/live/test_llm_roles_live.py:77-79` is a permanent skip, "no QA call exists until the Sprint 4 QA agent". The QA agent exists. Add the QA smoke test or delete the placeholder. Test only.
- **F-26:** stale in-code statements: `services/orchestrator/src/orchestrator/config.py:3-8` gives "30 + 60 = 90 s" and "30 + 85 = 115 s" worst cases and omits the 50 s QA hop; "PROVISIONAL … decided in Sprint 5" on the request shape (`app.py:125`, `:131`, `:560`, `result.py:115`); "only the reporting agent is routed to today"; the gateway's public-route list (`services/api_gateway/src/api_gateway/app.py:5`) omits `/health`. Comments only; the lines are the audit's and should be re-read before editing.
- **F-32:** `.github/workflows/ci.yml:139` runs `ui-build` on pull requests only. `main` is now protected with `ui-build` required (`docs/production-grade-audit.md`, note of 2026-11-11), which covers it for pull requests. Decide whether to also run it on pushes to `main`.
- **F-33:** `tests/unit/test_results_data.py:66` is named "the ten figure groups" and asserts nine. Reconcile the name with the set against the results page. Test only; it touches the file the 12-01 pass edits, so do it there if that pass comes first.
- **F-34:** skip guards with false reasons ("volume_v2 … gitignored", "not in git") although the six files are tracked: `services/mcp_volume/tests/test_mcp_volume.py:224, 242`, `tests/unit/test_qa_forecast_equivalence.py:80`, `tests/integration/test_golden_oracles.py:93`. Remove the guards or correct the reason.
- **F-35:** the two "real export" tests always skip in CI (`services/api_gateway/tests/test_ui_pages.py:138`, `test_gateway_security.py:114`) because `ui-build` stops at `--target ui` (`ci.yml:144`), so the CSP hashing step first runs in Cloud Build at deploy time. Build `--target build` in `ui-build`. Marked Plausible in the audit: the gateway Dockerfile line was not opened.
- **F-42:** dead code in `services/orchestrator/src/orchestrator/app.py`: the rate-limit, quota and outage branches of `_llm_error` (`:233-274`) are unreachable since ADR-089, and the "reporting is also the fallback" line (`:647-648`) is unreachable because all six routes are handled above it. Delete the dead branches; make the fallback an explicit error.

**Optional, from F-36:** pin the CI workflow's actions by commit SHA (`.github/workflows/ci.yml:23, 24, 27` and the same three in each job). Accepted as is for now (note under ADR-121, 2026-11-11).

- *2026-11-23 (owner-decided 2026-11-23; assistant-drafted.)* **A `robots.txt` that disallows crawlers, on the gateway's public host.** During the rehearsal's idle wait nine requests arrived at 19:12:09 to 19:12:11 Central with a self-declared crawler user agent (`meta-webindexer/1.1`, unverified); no invite was involved. It is a gateway change, so a service change under the code freeze: **after the demonstration,** with a gateway redeploy under its own decision and the deploy runbooks. Not scheduled.

*2026-12-15 (session D15a; assistant-drafted.)* **Done in PR #117 (closes on deploy):** L-108, L-109 and L-110, and the `robots.txt` item above (`web/public/robots.txt`, with `X-Robots-Tag: noindex` on HTML). **Still to do:** F-22, F-26, F-32, F-33, F-34, F-35, F-42, and the optional F-36. The line numbers cited for L-108 to L-110 above had moved by then (`app.py:809-810`, `interpret.py:42`); they are not edited.

*2026-12-15 (session D15; assistant-drafted.)* **Deployed:** L-108, L-109 and L-110, and the `robots.txt` item, are live in build `669a7545-0abd-45ab-9384-726d2d08b5a5` (`docs/deploy-window-log.md`, 2026-12-15); the limitations are closed by dated notes in the evaluation report (L-109's wording gap stays open).

**Add to this list (owner-decided 2026-12-15; found at the D15 deploy):** the legend's "not run" example in the UI (data dictionary §6 rule 10: "no check was needed, for example because the question was declined or needed clarifying") is inaccurate. A decline for an unsupported measure runs the check (M10: `faithful: true`, three calls); the check is skipped for period declines, out-of-scope questions and questions too ambiguous to route. Change the legend's example (and its exact-text test, `web/tests/journey.test.mjs`) with the next UI batch. *Assistant's addition, for the owner to accept or not:* a clarification that reaches a specialist also ran the check in the owner's demo (a request with route `reporting` and three model calls had a QA verdict and an interpretation result, inferred from the log counts), so "or needed clarifying" is wrong for that case too. Not changed in the UI here.

*2026-12-15 (D15; assistant-drafted; owner-confirmed 2026-12-15.)* **The clarification addition stands.** The assistant's addition above (a clarification that reaches a specialist also runs the interpretation check) is owner-confirmed, so the legend's "or needed clarifying" is wrong for that case as well as for a decline for an unsupported measure. Add "or needed clarifying" to the legend change above. Evidence: the 2026-10-28 deploy-window entry (`docs/deploy-window-log.md`, Q8): a clarification on which QA ran, with a third model call, QA's task kind `decline`, and the advisory interpretation check run (`faithful=False`, `differs_in=dates` under the earlier prompt; the verdict stayed `pass`). The D15 demo's counts are consistent with it and are not the evidence. The UI is unchanged.

**Standing rule for the next batch (owner-decided 2026-12-15, after the D15 session's mistaken `gh api` write):** GitHub API reads use `gh api --method GET`; no tool outside the session's listed reads.

*2026-12-15 (session D17; assistant-drafted.)* **Done in PR #120** (the changes under `services/**` and `deploy/**` ship at the next deploy; the comment changes alter nothing at run time):
- **F-22:** deleted. The placeholder `test_qa_call` is gone from `tests/live/test_llm_roles_live.py`; a QA smoke test would be a model call that could not be run or checked in the session. The module docstring says the QA role's call is made for real by `evals/qa_interp/run.py` (the ADR-130 gate).
- **F-26:** the comments the item lists are corrected: the orchestrator's timeout paragraph (`config.py`: it now says the caps add up to more than 120 s, the 50 s QA hop included, and that the request deadline is the bound), the three "PROVISIONAL" docstrings in `app.py`, the "only the reporting agent is routed to today" comment in `result.py`, the gateway's public-route list (`/health` added), and the stale `QA_INTERP_MODE` comment in `deploy/cloudrun/qa.yaml` that D15 found. Comments only; each was re-read at its lines first.
- **F-32:** `ui-build` runs on pushes to `main` as well as on pull requests. (A change to what CI runs.)
- **F-33:** the test is named for the nine groups it asserts, and now also asserts each group has a figure on the results page.
- **F-34:** the four skip guards are removed; the six `volume_v2` files are tracked.
- **F-35:** `ui-build` builds `--target build`, copies the export out, and runs `services/api_gateway/tests` with `REQUIRE_UI_EXPORT=1`, so a missing export fails instead of skipping. On the PR's `ui-build` run the gateway tests read `195 passed` with that flag set and the CSP step wrote 8 inline-script hashes. (A change to what CI runs.)
- **F-36:** the three actions are pinned by commit SHA, the tag in a comment.
- **F-42:** the unreachable branches of `_llm_error` are removed (nothing imports or tests them). **One behaviour change:** the route fallback, which sent an unnamed route to the reporting agent, is now an explicit `AssertionError` (a 500 if it were ever reached; the route type admits only the six handled ones, so it is not).
- **The legend's "not run" line** (data dictionary §6 rule 10 note) is in `web/app/lib/journey.mjs` with its exact-text test; it ships with the next deploy.

*2026-12-15 (session D18; owner-decided 2026-12-15; assistant-drafted.)* **The legend's "not run" item (added above, 2026-12-15): Closed 2026-12-15: deployed (build `3068ff8a-ddf6-4c1e-b2f3-b41cb4069b22`); verified live on N6.** The journey's legend on the live N6 answer (the backwards period decline) carries the corrected line, word for word as in `web/app/lib/journey.mjs`, and the chip reads "Interpretation check (advisory): not run". Record: `docs/deploy-window-log.md` (D18 entry).

## Close-out

*2026-12-08 (owner-decided 2026-12-06; assistant-drafted).*
- **Items 2, 4 and 5 are done** in the course close-out pull request (branch `docs/d9-course-close-out`): dated CI-count notes in the three documents; a Sprint 6.5 row and the Sprint 5 close date; and, for item 5, the audit documents named as authoritative in the report's §8, with the copy kept.
- **Earlier items, as this file records them (2026-11-30 note above):** item 1 done; from item 3, the fresh GCP total and the `.gitattributes` line done, with the results page's fixed strings and pinned quote kept unchanged by decision.
- **"After the demonstration (code)":** no longer blocked by the freeze (ADR-127). Nothing is scheduled here.
