# ADR-128 gate results (session D11b, 2026-12-09)

Pre-registration: `plan.md` (sections 1 to 14; sections 12 to 14 are the owner's rulings and a correction, appended before and during the run). Prompts frozen by hash and unchanged; every hashed file was recomputed before the first model call and again before commit A (all match). Model `gemini-3.5-flash-lite` for all roles, free key only, as-of 2026-08-30. **Order: G3, G4, G2. All three passed.**

| gate | threshold (strict reading: every one of 3 runs) | result | file |
|---|---|---|---|
| G3 reporting | 15/16 on the old items and 12/12 on the new, every run | run 1: 16/16 and 12/12; run 2: 15/16 and 12/12; run 3: 16/16 and 12/12. **Pass** | `g3.md` |
| G3 sentiment (r1 set: p13 `unrecognised`; 14 scorable) | 13/14, every run | 14/14, 14/14, 14/14. **Pass** | `g3.md` |
| G4 (`parse_filters_v1`, 12 items, period only) | every item matches in 3 of 3 runs | 12/12 items in 3 of 3 runs. **Pass** | `g4.md` |
| G2 (7 cases, local stack) | every case passes in 3 of 3 runs | TS-01-B, 05-A, 05-C, 05-D, 06-A, 06-B, 07-B: all pass 3 of 3. **Pass** | `g2.md`, `g2_asks.json` |

**G4, the three relabelled items** (labels not edited, ADR-094): FIL-04 label start 2026-07-31, §6 start 2026-08-01; FIL-07 2026-07-19 and 2026-07-20; FIL-15 2026-08-16 and 2026-08-17 (ends 2026-08-30 for all). The model's expression resolved to §6's dates in all 3 runs of each; none matches the label start (the compared dates are §6's, as the plan says).

**G3 misses:** one, in run 2 of the reporting set: `r17` ("Is Sarah's average resolution time improving over the last two weeks?"), field `technician_name` expected "Sarah", got null; the period was correct. Details in `g3.md`.

## Lost items, errors and the assistant's slip

- **Lost item:** G3 reporting run 1, `t01`: 503 on both attempts (client retry included). Under the owner ruling of 2026-12-09 (plan section 13) it was not scored, and was re-attempted 16 minutes later in a fresh invocation, where it was exact. **No other item was lost** (G3 runs 2 and 3, G3 sentiment, G4, G2).
- **429:** one, at `q01` (G3 reporting run 1), with no client retry; the invocation stopped. The resumed invocation was its retry, and it was exact. The 429's body is redacted in the log, so per-minute against per-day is not known; no `daily_quota_exhausted` was seen.
- **503s:** 12 failed attempts in the parse runs (10 on items whose client retry then succeeded, and the 2 on `t01`), 3 in G2 (retried inside successful calls). The model was noticeably flaky early in the session (4 of the first 8 reporting items needed a retry).
- **Assistant slip, disclosed:** resuming reporting run 1, I left `q02` out of the item list. It was never attempted (not a lost item), was caught by the per-run item count in the report, and was run as a normal first attempt afterwards. Both the original and the omitted-item files are kept (`g3/`).
- **Invalid model output:** none in any run (no `raw_text` to report).

## Ledger and call counts

`.local/d11b/ledger.jsonl` (scratch, not committed) holds one line per parse item or ask.
- **Parse calls (G3 and G4):** ledger 164 lines, **175 requests** (G3 128 lines and 138 requests; G4 36 lines and 37 requests). Model-client log: 162 `llm call ok` + 1 `LLMUnavailable` + 1 `LLMRateLimited` = 164 call lines (one per item line), and 13 failed attempts (12 x 503, 1 x 429); 162 + 13 = 175 requests. The ledger and the log agree.
- **G2:** 28 asks (1 smoke, 27 scored). Journey `model_calls` **84** (3 per ask); model-client log lines **87**; the plan's per-ask larger-of-the-two count **87**.
- **Total model requests this session: 262** (175 + 87), against the 450 ceiling and the 400 per-day stop (the day also holds D11a's 50 development calls: 312). The plan's estimate was 261.
- Provider-error retries by the runner: none. Retries inside the client: as above.

## Row counts

`service_requests` and `sentiment_predictions`, read before and after every G2 ask: **20,230 and 7,521 throughout, unchanged**. Before the backfill the predictions table held 0 rows; after it, 7,521 (fingerprint equal to the 2026-12-01 value). See `g2.md`, section 1.

## What the plan did not cover (each handled by an owner ruling or noted)

1. A G3 or G4 item lost to a provider error: owner ruling, plan section 13.
2. The empty predictions table before G2: owner ruling, plan section 13; the backfill and fingerprint are in `g2.md`. What emptied it is inferred (a data reload before this session), not observed.
3. `run.py` could not run G4 items and is hashed: `evals/period_parse/run_g4.py` was added (plan section 12).
4. The gateway container does not start on this machine (no `GATEWAY_SESSION_KEY` in `.env`); not part of the gate path.
5. Claude Code stopped my foreground backfill command for low memory; the container finished on its own (`g2.md`).
6. A transcription error of mine in plan section 13 (the 2026-12-01 fingerprint), corrected by plan section 14.

## Reader judgements

None. Every G2 clause was scored by the committed 2026-12-01 rules (string and figure matches against the response data and answer text); the answer text of each ask is quoted in `g2.md`.
