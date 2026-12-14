# Runbook: open and close a grading window (ADR-107, extends ADR-105)

*2026-12-08 (owner-decided 2026-12-06; assistant-drafted.)* **Grading windows ended on 2026-12-06 (ADR-127).** The opening steps for the balance, `ops-db` and the smoke check, and the closing steps, remain the procedure for an owner session (ADR-110). The grader-invite steps no longer apply. At `!`, commands use the literal project id, no shell variables and `--quiet` on Cloud SQL patches, each confirmed by a read-back (ADR-127).
*2026-12-08 (owner-decided 2026-12-08; assistant-drafted.)* **A database state change is confirmed only by a new operation, started after the command, that reads `DONE`, followed by two consistent state reads.** A command's own return, or an older operation, is never the confirmation (`evals/results/demo/2026-12-05/summary.md`; `evals/results/check/2026-12-04/`).
*2026-12-14 (ADR-129; owner-decided 2026-12-14; assistant-drafted.)* **The paid-balance floor is $1.50, not $5.** Wherever this file says to top up to $5 or more ("Open the window", step 1, and the notes above), the console read before the session still applies and the minimum is now $1.50 or more. Auto-reload stays off.

Written 2026-10-14 (Z1). Owner-decided 2026-10-14; assistant-drafted. Not yet run: the first use is
Window A (2026-10-31 to 2026-11-09). Windows PowerShell 5.1, from the repo root, with `.venv` built.
Every `gcloud` command carries `--project`. Every comma list is quoted (an unquoted comma is an array in
5.1; it broke `--update-env-vars` on 2026-10-13, `docs/deploy-window-log.md`).

> **Hard rule (Z2a, 2026-10-14): the build trigger may be enabled only after the paid-mode YAML sync (ADR-104 note of 2026-10-14) is merged to `main`.** Until then the repo definitions and the deployed services differ, and the first deploy would revert five services to the free key.
>
> **Warning: never enable the build trigger `deploy-reporting-slice` while `deploy/cloudrun/*.yaml` still
> say `LLM_MODE: free`.** The first deploy after an enable would redeploy the five model-calling
> services on the free key and silently revert ADR-104. The order is fixed in Z2: sync the YAML to paid
> first, then enable. This runbook never enables the trigger. Check it is still disabled (below).

```powershell
$P  = 'a2a-agentic-service-ops-gcp'
$R  = 'us-central1'
$N  = '587647038690'
$G  = "https://ops-gateway-$N.$R.run.app"   # the deterministic host: the only one invites may carry
$S  = "projects/$N/secrets/gateway-invites"
```

The windows (ADR-107): **A** 2026-10-31 to 2026-11-09; **B** 2026-12-01 to 2026-12-12.

*2026-11-12 (audit finding F-14; ADR-118; owner-decided; assistant-drafted.)* **Window B: what to use in place of this file's Window A text.** Window A was never opened (ADR-118), and this file is still written for it.
- **`$end`:** `[datetime]'2026-12-12 23:59'` (step 3). The default in the file, `2026-11-09`, gives a negative `--days`, which `scripts/invites.py` refuses with `error: --days must be positive` (`scripts/invites.py:127-128`), so it fails safe.
- **The grader's label:** `grader-B` (the file hard-codes `grader-A` in step 3 and in "Close the window", step 1).
- **The owner's invite:** step 4 names `owner-laptop`, "created 2026-10-13". The current one is `owner-laptop-5`, expiring 2026-11-13 (owner-stated; `evals/results/l106/2026-11-11/summary.md`, "Rulings and disclosures"), so Window B needs a new one, made as step 4 says. The label is free text (`scripts/invites.py:107`); `owner-laptop-6` follows the pattern.
- **The banner at the top is satisfied.** All five model-calling YAMLs say `LLM_MODE: paid` (`deploy/cloudrun/forecast.yaml:43`, `orchestrator.yaml:49`, `qa.yaml:51`, `reporting.yaml:53`, `sentiment.yaml:46`; read 2026-11-12). The trigger stays disabled, and step 5's read still expects `True` (read 2026-11-12: `True`).
- **30 an hour per invite is now deployed,** not "15 until Z2b deploys" (the line under "Reference"): the live gateway revision `ops-gateway-00005-m67` has `GATEWAY_ASKS_PER_SESSION_HOUR` at `'30'` (`describe`, read 2026-11-12), and `deploy/cloudrun/gateway.yaml:46-47` says the same. The daily cap stays 50.
- **Warm instances for the live run** are not part of opening or closing the window: `deploy/RUNBOOK_DEMO.md`, section H (ADR-122).

*2026-11-23 (ADR-124, ADR-123; owner-decided 2026-11-23; assistant-drafted.)* **Window B is not opened as a standing window, and no grader invite is made for it.**
- **The owner invite** is `owner-laptop-6`, created 2026-11-23, expiring 2026-12-07 (owner-reported; the link is held by the owner and is not recorded). It replaces `owner-laptop-5` (the note above). Step 4 is done.
- **No grader invite for Window B** (ADR-124). Step 3 is not run, and the grader parts of "Close the window", step 1, have nothing to revoke. The owner's reason is in ADR-124.
- **`ops-db` runs in two sittings,** the short check on 2026-12-04 and demonstration day, 2026-12-05, each started and stopped in one sitting (ADR-124; ADR-110's pattern). Steps 1 and 2 of "Open the window" (the paid balance, the start) apply to each sitting, and step 5's smoke check applies when a question is asked. ADR-107's balance check and deprecation check stand unless the owner decides otherwise.
- **The 2026-11-23 rehearsal is an ADR-110 owner verification session** (ADR-123), not Window B: the same balance check and `ops-db` start, no grader invite, `ops-db` stopped after the minimums are lowered and read back.
- **Closing.** After the 12-05 sitting, "Close the window" steps 2 to 4 apply (stop `ops-db`; the retry-log read; the log entry). Step 4's `--freshness 14d` reaches back to 11-21, which covers the rehearsal and both sittings.

## Open the window (do it the day before, or the morning of the start)

1. **Check the paid balance (owner, in the console; there is no API).** Billing > the paid project's
   prepaid balance. If under $5, top up to $5 or more. Auto-reload stays off (ADR-105). Note the balance
   and the date for the log (step 3 of closing).

2. **Start `ops-db` and wait for `RUNNABLE ALWAYS`.**
   ```powershell
   gcloud sql instances patch ops-db --activation-policy ALWAYS --project $P
   do {
     $state = gcloud sql instances describe ops-db --project $P --format "value(state,settings.activationPolicy)"
     $state
     if ($state -notmatch 'RUNNABLE') { Start-Sleep -Seconds 15 }
   } while ($state -notmatch 'RUNNABLE')
   ```
   Expect `RUNNABLE  ALWAYS`.

3. **Create the grader's invite, expiring at the window's end.** `--base-url` is the deterministic host
   (`$G`), never `status.url`. `--days` may be fractional; compute it to the end of the window's last day:
   ```powershell
   $end  = [datetime]'2026-11-09 23:59'                 # Window A; Window B: '2026-12-12 23:59'
   $days = [math]::Round(($end - (Get-Date)).TotalDays, 2)
   .venv\Scripts\python scripts\invites.py --secret $S create --label grader-A --days $days --base-url $G
   ```
   The link prints **once**. Copy it to a password manager. Never paste it into a chat, a commit or a
   document. Send it to the grader together with the window's start and end (ADR-105).

4. **Renew the owner's invite.** `owner-laptop` was created 2026-10-13 for 14 days (about 10-27). Create a
   new one covering the window, then revoke the old one by id from `list`:
   ```powershell
   .venv\Scripts\python scripts\invites.py --secret $S create --label owner-laptop --days $days --base-url $G
   .venv\Scripts\python scripts\invites.py --secret $S list
   .venv\Scripts\python scripts\invites.py --secret $S revoke --id <the old owner-laptop id>
   ```

5. **Smoke check.** In the browser, open the owner link and ask one question (for example "How many
   incidents last quarter?"). Expect an answer with an "Interpreted as:" line and a verification line. A
   first answer after idle can take about 56 s (cold start, 55.87 s on 2026-10-13; the deadline is 120 s).
   Reachability alone is `Invoke-WebRequest "$G/health" -UseBasicParsing` (200, `{"status":"ok"}`).
   `/healthz` does not work on the public URL: Cloud Run's front end reserves it.
   Also confirm the trigger is still disabled (expect `True`):
   ```powershell
   gcloud builds triggers describe deploy-reporting-slice --region $R --project $P --format "value(disabled)"
   ```

## Close the window (the day after the end, no later)

1. **Revoke the grader's invite.** Find its id with `list` (labels, expiry and status; no hashes):
   ```powershell
   .venv\Scripts\python scripts\invites.py --secret $S list
   .venv\Scripts\python scripts\invites.py --secret $S revoke --id <the grader-A id>
   ```

2. **Stop `ops-db`.**
   ```powershell
   gcloud sql instances patch ops-db --activation-policy NEVER --project $P
   gcloud sql instances describe ops-db --project $P --format "value(state,settings.activationPolicy)"
   ```
   Expect `STOPPED  NEVER`. Outside a window the system answers every data question with "The data
   service is unavailable right now." That is the intended state (ADR-105), not a fault.

3. **Record the dates** in `docs/deploy-window-log.md`: the window's start and end, the paid balance at
   opening, when `ops-db` was started and stopped, and the invite ids opened and revoked (ids and
   labels only; never a link or a token).

4. **Read the logs for a failed model-call attempt** (read-only, no model call; S6-A1, 2026-10-16). Retry logging stays unverified on the deployed system until a natural retry happens (ADR-108), so look at every close. The message is `llm attempt failed`. PowerShell 5.1 needs the inner quotes escaped with a backslash (checked 2026-10-16: a backtick escape splits the filter at its spaces):
   ```powershell
   gcloud logging read 'resource.type=cloud_run_revision AND jsonPayload.msg=\"llm attempt failed\"' --project $P --freshness 7d --format json
   ```
   No output means no retry happened; record that in the window log. A line shows `attempt`, `http_status`, `kind`, `next_wait_s` and `elapsed_s`; if one appears, copy its trace id and tick the sprint-log item "Still not verified deployed".

   *2026-11-12 (audit finding F-09; owner-decided; assistant-drafted.)* **The read above covers only 7 days; Window B is 12** (12-01 to 12-12, closed by 12-13), so about 12-01 to 12-05, the expected grading days, are never read, and "no output means no retry happened" would be recorded for days the read did not cover. Use `--freshness 14d`, the window's length plus a day (`--freshness` is in `gcloud logging read --help`, default `1d`):
   ```powershell
   gcloud logging read 'resource.type=cloud_run_revision AND jsonPayload.msg=\"llm attempt failed\"' --project $P --freshness 14d --format json
   ```
   (`evals/l106/README.md` lists "`--freshness` ignored when the filter has a timestamp" as unverified; this filter has no timestamp, so the flag applies.)

## Reference

- **List the active invites, without hashes:**
  `.venv\Scripts\python scripts\invites.py --secret $S list`
- **Why the host matters:** `status.url` reports the legacy host `ops-gateway-vszrpegifq-uc.a.run.app`.
  Both hosts serve, but the gateway's Origin check accepts only the deterministic one, so a link built on
  the legacy host would load the page and fail the exchange (ADR-107; deploy-window log, 2026-10-13).
- **Caps (ADR-097, ADR-107):** 50 questions a day globally; per invite, 30 an hour (ADR-107; 15 in the revision deployed on 2026-10-13, until Z2b deploys this change).
  The counters are in process and reset on a cold start (L-88).
- **Reading one request's logs (confirmed 2026-10-14, Z2b):** take the `X-Trace-Id` response header, then
  `gcloud logging read "resource.type=cloud_run_revision AND jsonPayload.trace_id=`"<id>`"" --project $P --freshness 1h --format json`.
  *Quoting, 2026-10-16 (S6-A1):* the backtick-quote form works only when the quoted value has no space
  (a trace id, or `request`): PowerShell 5.1 drops the quotes, and a value with a space splits the filter into
  several arguments. For a value with a space, such as `llm attempt failed`, use single quotes and a backslash
  before each inner quote, as in "Close the window", step 4.
  Fields: `jsonPayload.trace_id`, `.service`, `.logger`, `.msg`, `.level`, `.ts`; access lines are
  `.msg=request` with `.path`, `.status`, `.duration_ms`; answers carry `.outcome` and `.route`; a failed
  agent task carries `.code`. Questions and route reasons are logged as `.question_chars`,
  `.reason_chars` and `.reason_sha` only. The trace ID is empty on start-up lines. `verify.py` calls the
  orchestrator directly, so the gateway is on a trace only for a question asked through the UI. Run it
  from the owner's PC with `--ipv4`, because the PC's IPv6 to `*.run.app` black-holes (Windows PowerShell
  notes in `RUNBOOK_V.md`):
  `.venv\Scripts\python deploy\verify.py --ipv4` (*updated 2026-10-15, S6-T1*).
  *2026-11-12 (audit finding F-02; owner-decided; assistant-drafted.)* **That `verify.py` line is not a recovery step.** `verify.py` needs eight environment variables (`PROJECT_ID`, `PROJECT_NUMBER`, `REGION`, `EXPECTED_IMAGE_TAG`, `ORCHESTRATOR_SA`, `REPORTING_SA`, `PROBE_SA`, `CLOUD_SQL_INSTANCE_NAME`; `deploy/verify.py:496-509`) and exits 1 with `FAIL  configuration: unset …` if any is missing; this file's block sets only `$P $R $N $G $S`. In a live "system is down" recovery, use the browser plus a read-only `describe`; `verify.py` belongs in a rehearsal, after the variable block in `RUNBOOK_V.md` section 6, "Verification run from the owner's machine" (the `$env:PROJECT_ID = $P` lines above its `verify.py` call), has been pasted into the same window (`deploy/RUNBOOK_DEMO.md`, the note under recovery step 1).
- **Spend ceiling:** the prepaid balance and the daily cap. The per-process caps are not one (L-93).
- **If the balance runs out mid-window:** the paid key fails closed and answers degrade (R-21). Top up in
  the console; no redeploy is needed.
