# D18 session plan: remove Editor from the default compute account (ADR-132), then deploy the D17 batch (ADR-131, ADR-133, the strings, the tidy-up) (assistant-drafted 2026-12-15; written before any live question)

Deploy target: `main` HEAD `fb544f9f10bb67941bba86317971db1e9ba255fa` (PR #120 merged 2026-12-15T21:45:11Z). Deployed now: commit `fc6f7d32cbcdf248af9a6ef9ba37de09f2dd3521` (D15).
Owner session. The owner runs every command that changes GCP state, at `!`. The assistant runs reads only. Order: `ops-db` start, ADR-132's removal, a 5-minute wait, the build, live checks, close.

The results folder is `evals/results/deploy/2026-12-15-d18/`, not `2026-12-15/`: D15's files (`plan.md`, `ledger.jsonl`, `summary.md`) already sit under the date folder, and the brief's `<today>` path would overwrite them.

## Phase 0 results (local and read-only; read 2026-12-15)

- **Repo.** `main` clean, equal to `origin/main`, HEAD as above. PR #120 `MERGED`. `git diff --stat fc6f7d3..HEAD -- services packages web deploy ml models data pyproject.toml uv.lock .github`: 23 files; compared with PR #120's file list (`gh api --method GET`), none is outside it. The one non-Markdown deploy file is `deploy/cloudrun/qa.yaml` (a comment on `QA_INTERP_MODE`); `.github/workflows/ci.yml` is in the PR.
- **Index cells.** ADR-131 "Accepted — built; not yet deployed"; ADR-133 "Accepted — built; not yet deployed (strings reviewed 2026-12-15)"; ADR-132 "Accepted — not yet in effect".
- **Configuration.** No file under `deploy/` sets `QA_INTERP_PROMPT`, `REPORTING_AS_OF_DATE` or `DATASET_WINDOW_*`. `QA_INTERP_MODE` is `advisory` (`deploy/cloudrun/qa.yaml:48-49`). `scripts/build_data_models_data.py --check`: "data_models.json is current".
- **Integration suite.** `REQUIRE_INTEGRATION_DB=1 pytest tests/integration -q -rs`: 1131 passed, 0 skipped, 288.5 s. Fingerprint before and after: 7,521 rows, `a340b82d8af178173afae34cb17bb7f2a1e3a944baa879321f34c4ac137e259f` (model version `0fa27f64…`). `git status` clean.
- **Gemini deprecations** (`https://aistudio.google.com/docs/deprecations`, redirected from the `ai.google.dev` address; read by a fetch agent): `gemini-3.5-flash-lite`, stable table, release "July 21, 2026", shutdown "No shutdown date announced". Not a stop. (`gemma-4-31b-it` is not on the page.)
- **Next.js advisories: reported to the owner for a ruling at Gate A.** None is dated after 2026-12-15, so the brief's literal condition is not met. But **seven advisories were published today, 2026-12-15 21:24Z, all naming 16.5.2 (and 15.5.31) as the fix; the deployed and committed version is 16.4.5**: GHSA-7v27-pfr2-q832 (high, image-optimization DoS), GHSA-8887-pcm3-cj28 (high, TIFF DoS), GHSA-88fg-wmqf-r2vf (high, HEAD handling DoS), GHSA-rq6j-fh97-5944 (high, `distDir`), GHSA-4f2j-f7g9-g3gf (high, Server Action redirect chains), GHSA-ccxq-p9j9-rxm5 and GHSA-v7pf-f7p7-pj9g and GHSA-v3w4-h9c5-whmh (moderate). Read directly with `gh api --method GET repos/vercel/next.js/security-advisories`. The brief forbids a code change in this session; the choice is the owner's.
- **Rollback targets (read).** gateway `00007-dcp`, orchestrator `00014-ffw`, reporting `00012-gz5`, sentiment `00008-xdw`, forecast `00008-9nk`, QA `00009-x8j`; each at 100%, `latestRevision` true, image tag `fc6f7d32cb…`, `minScale` 0. As expected.
- **IAM (read).** The policy equals ADR-132's table: `roles/editor` held by `587647038690-compute@developer.gserviceaccount.com` only, nothing else changed (saved to `.local/d18/iam_before.json`). **`gcloud builds get-default-service-account` returns that same compute account**, so a manual `gcloud builds submit` without `--service-account` would run as it; after removal it has no role (intended, ADR-132 item 5). The trigger names `build-deploy`.
- **Trigger** `disabled: True`. **`ops-db`** `STOPPED NEVER`. **Retry log** (`jsonPayload.msg="llm attempt failed"`, 7 days): 0 entries.
- **Baseline of the live no-IDs check** (`.local/d18/live_ids.py`, which applies the committed `_visible_text` and `INTERNAL_ID` of `test_ui_pages.py` to live HTML): `/` 0, `/how-it-works/` 0, `/faq/` 0, `/results/` 10, `/data-and-models/` 404. After the deploy every page must read 0.

## Pre-computed expectations for N2 and N3 (independent SQL, role `app_qa`, section 6 sentiment rules 1 to 6; window 2023-09-04 to 2026-08-30; fingerprint-equal data)

`.local/d18/precompute.py` (aggregates only). 7,521 comments, 7,521 scored, 36 monthly buckets (2023-09 to 2026-08).
- **N2.** Counts: positive 3,771 (50.14%), neutral 1,685 (22.40%), negative 1,464 (19.47%), mixed 601 (7.99%); sum 7,521. Flagged: 54 (0.72%); the flag rule `flagged == (confidence < tau)` has 0 violations. At one decimal the renderer should read 50.1%, 22.4%, 19.5%, 8.0%, and the flagged sentence "54 comments (0.7%) are low-confidence and flagged for review."
- **N3.** Latest bucket 2026-08: 29 of 173 negative (16.76%); earlier buckets 2023-09 to 2026-07: 1,435 of 7,348 (19.53%). z = -0.9083, p = 0.3637, not small. Verdict: "no clear change".

## Live questions (each asked once, typed exactly as written; paid key)

Caps: 10 questions, 40 model calls, $0.10 at list price, counted in `.local/d18/ledger.jsonl`. `verify.py` and the pipeline's verify step go in the ledger, outside the caps. Model calls: 3 for an answered question, 2 for a period decline. Expected figures for N1, N4, N5 and N6 are D15's M1, M3, M9 and M6 (`evals/results/deploy/2026-12-15/plan.md` and `summary.md`; same data).

| id | Question | Expected |
|---|---|---|
| N1 | What was SLA compliance in the Northeast last month? | reporting; answered; verified; 141 of 160, 88.13%; Period 2026-07-01 to 2026-07-31; no trim marker |
| N2 | What was customer sentiment over the full history? | sentiment; answered (no `invalid_range`); verified; Period 2023-09-04 to 2026-08-30, no trim marker; the counts, shares and flagged count above; record the server time (ADR-131's one live timing) |
| N3 | Has negative feedback changed over the full history? | sentiment, trend; answered; verified; Period 2023-09-04 to 2026-08-30; latest bucket 2026-08 against the earlier buckets; 29 of 173 vs 1,435 of 7,348; p = 0.3637; "no clear change" |
| N4 | Break down incidents by region for the full history. | as D15's M3: reporting; answered; verified; Period 2023-09-04 to 2026-08-30; not "(assumed...)"; no trim marker; northeast 595, southeast 563, central 504, west 405 (sum 2,067) |
| N5 | What weekly request volume should we expect for the next 8 weeks? | as D15's M9: forecast; answered; verified; 8-week forecast |
| N6 | What was SLA compliance from August 2026 to January 2026? | as D15's M6: reporting; declined (`not_available`); `range_backwards`; no figures; no verification line; text "That period ends before it starts: the question asks for 2026-08-01 to 2026-01-31. Please ask again with the earlier date first."; Period "2026-08-01 to 2026-01-31 (end before start)". **The journey's chip reads "Interpretation check (advisory): not run", and the legend's "not run" line reads exactly:** `"not run": no check was needed, for example because the question was outside the system's scope, too vague to route, or asked about a period the data can't answer.` (`web/app/lib/journey.mjs:165`) |

Also expected on N1 to N5: the chip reads "Interpretation check (advisory): <word>" and the legend sits under the chips. The advisory word is recorded, not a stop.

## Page checks (owner in the browser; no model calls)

- **P1, `/data-and-models/`:** the four sections render (The data; Who can read what; The models; Caveats and links); the nav link "Data and models" sits beside "Evaluation results"; the first line reads "All data in this system is synthetic."; two figures the owner picks equal `web/data/data_models.json`; no internal IDs visible.
- **P2, `/results/`:** the tag "After the evaluation, post hoc", "the final router" and "handling ambiguous questions" appear; no `route_v`, ADR or FR text.

## Rules

- A routing outcome gets one retake; a provider error one retry. Not-met on N1 to N6, P1 or P2 (other than a routing outcome or the advisory chip) means stop: GATE D.
- At most 4 extra questions, each with its expectation appended here before it is asked.
- IAM rollback (only if the cause was the IAM change): `gcloud projects add-iam-policy-binding a2a-agentic-service-ops-gcp --member=serviceAccount:587647038690-compute@developer.gserviceaccount.com --role=roles/editor --condition=None`.
- `ops-db` runs at most 4 hours. Paid balance floor $1.50 (ADR-129).
