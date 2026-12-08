# Demonstration day, 2026-12-05 (D8)

*2026-12-08 (assistant-drafted; facts from `summary.md`).*

The ADR-122 warm-instance procedure on the day of the live demonstration. The owner was present
throughout and ran every state-changing command; the assistant ran only read-only `describe`,
`list`, `operations list` and `logging read` commands.

Copied from the owner's local session folder on 2026-12-08, unchanged. A scan of all 47 files for
`remoteIp`, `userAgent` and IP addresses found none.

| File | What it holds |
|---|---|
| `summary.md` | The session's summary: gates, warm period and cost, questions, final state |
| `g0.txt` | Preflight (G0) |
| `before/` | Each service's export and revision list at G0 |
| `g1-dbstart.txt`, `poll_db.sh` | The `ops-db` start (G1) and the read-only database poll script |
| `t0.txt` | The warm period's start time |
| `g2.txt`, `readback_g2.sh` | Raising the minimums (G2) and the read-only read-back script |
| `raised/` | Each service's export and revision list with the minimums raised |
| `g3.txt` | The smoke check (G3) |
| `g4-lower.txt` | Lowering the minimums |
| `after/` | Each service's export and revision list after lowering |
| `g4-dbstop.txt` | The `ops-db` stop |
| `g4-final.txt` | The final state |
