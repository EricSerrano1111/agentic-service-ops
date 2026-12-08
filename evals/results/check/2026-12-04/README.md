# The 2026-12-04 check (D7)

*2026-12-08 (assistant-drafted; facts from `summary.md`).*

The short check before the demonstration (ADR-123), held on the evening of 2026-12-04 on the
deployed system, with no warm instances. The owner ran every state-changing GCP command and typed
the questions; the assistant ran read-only `describe`, `list` and `logging read` commands.

Copied from the owner's local session folder on 2026-12-08. The ADR-126 draft from the same folder
is not here: it is in `docs/decisions-log.md`.

**Redaction (owner-decided 2026-12-08).** In `q1-logs.json` and `q2_5-logs.json`, `httpRequest.remoteIp` and
`httpRequest.userAgent` read `redacted` on the 14 request entries that came from the owner's
browser (13 and 1). The keys are kept. Service-to-service entries, from Google Cloud addresses,
are unchanged. Separately, `invite_id` fields were removed from the raw logs on 2026-12-04
(`summary.md`, section 10). Nothing else differs from the session's files.

| File | What it holds |
|---|---|
| `summary.md` | The session's summary: rules, preflight, each question against its expectation, close |
| `plan.md` | The rules and questions, written before the first question, with the owner's additions |
| `ledger.jsonl` | One row per question (10 rows) |
| `ledger_q1_q2.py` | The script that rewrote the ledger's first two rows. Row 2 was updated afterwards. **Do not run it:** it overwrites `ledger.jsonl` beside it with those two rows only |
| `ruff.toml` | Added 2026-12-08, not a session record: it lets CI's lint pass over the script's long lines |
| `g0.txt` | Preflight reads |
| `g1-dbstart.txt` | The `ops-db` start and its read-backs |
| `g1-zoom.txt` | The owner's Zoom test |
| `g2-dbstop.txt` | The `ops-db` stop, both attempts, and the read-backs |
| `g2.txt` | The final state |
| `q1-logs.json` to `q9-logs.json`, `q2_5-logs.json` | Log reads for each question (trace ids, task ids, timings; no question text) |
