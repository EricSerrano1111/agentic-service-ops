# ADR-130 confirmation gate: results

Written by the assistant in session D14b from the committed `gate.py`'s scoring, with no manual override. The pre-registration is [`plan.md`](plan.md). Raw results (ids, verdicts and field names only): [v2](../confirm/qa_interp_v2_k3.json), [B](../confirm/qa_interp_v4_k3.json), [C](../confirm/qa_interp_v4c_k3.json). Full `gate.py` output: [B](scores_b.txt), [C](scores_c.txt). Every pair in every run: [`pairs.md`](pairs.md).

## Outcome: B fails, C passes

**B = `qa_interp_v4` fails. C = `qa_interp_v4c` passes. The QA default is `qa_interp_v4c`.**

## Disclosures

- Nothing here is blind.
- The design is paired: `qa_interp_v2` ran on the same pairs, interleaved with B. C was not interleaved with `v2`; it ran after B and is compared with the same `v2` runs.
- The criteria were amended after the development results were seen and before any confirmation call (ADR-130).
- The run was moved to the paid key before any confirmation call (ADR-130, D14b note).
- Partial results were visible at each of the three interruptions below. Nothing could be changed by then: prompts, pairs, scoring and criteria were frozen.

## B = `qa_interp_v4` against `v2`

### (a) Answer correct pairs judged `faithful: false` (limit 1 in every run, of 19)

| Run | v2 | B | B's margin to the limit |
|---|---|---|---|
| 1 | 3 | 2 | -1 |
| 2 | 1 | 2 | -1 |
| 3 | 4 | 2 | -1 |

**(a): not met.**

### Decline correct pairs judged `faithful: false` (diagnostic, of 5)

| Run | v2 | B |
|---|---|---|
| 1 | 3 | 3 |
| 2 | 2 | 2 |
| 3 | 2 | 1 |

### (c) Other-field catches for the right reason (summed; floor is v2's minus 2)

| Run | v2 | B | reporting, v2 / B | sentiment, v2 / B |
|---|---|---|---|---|
| 1 | 18 of 24 | 18 of 24 | 10 / 9 of 10 | 8 / 9 of 14 |
| 2 | 17 of 24 | 18 of 24 | 10 / 10 of 10 | 7 / 8 of 14 |
| 3 | 18 of 24 | 19 of 24 | 10 / 10 of 10 | 8 / 9 of 14 |
| **sum** | **53 of 72** | **55 of 72** | 30 / 29 of 30 | 23 / 26 of 42 |

Floor 51; B has 55: margin +4. **(c): met.**

### Forecast (catches at least v2's minus 2; false rejects at most v2's plus 2)

| Run | caught, v2 | caught, B | false rejects, v2 | false rejects, B |
|---|---|---|---|---|
| 1 | 10 of 14 | 9 of 14 | 2 of 14 | 3 of 14 |
| 2 | 9 of 14 | 9 of 14 | 1 of 14 | 2 of 14 |
| 3 | 10 of 14 | 9 of 14 | 2 of 14 | 1 of 14 |
| **sum** | **29** | **27** | **5** | **6** |

Catches: floor 27, B has 27, margin +0. False rejects: ceiling 7, B has 6, margin +1. **Forecast: met.**

### (b) Wrong periods caught for the right reason (reported; claim needs 21 of 24 in every run)

| Run | v2 | B |
|---|---|---|
| 1 | 16 of 24 | 16 of 24 |
| 2 | 17 of 24 | 17 of 24 |
| 3 | 16 of 24 | 17 of 24 |

Claim floor 21 of 24. **The claim that the check catches wrong period kinds is not allowed.**

## C = `qa_interp_v4c` against `v2` (period pairs dropped from both)

### (a) Answer correct pairs judged `faithful: false` (limit 1 in every run, of 19)

| Run | v2 | C | C's margin to the limit |
|---|---|---|---|
| 1 | 3 | 0 | +1 |
| 2 | 1 | 0 | +1 |
| 3 | 4 | 0 | +1 |

**(a): met.**

### Decline correct pairs judged `faithful: false` (diagnostic, of 5)

| Run | v2 | C |
|---|---|---|
| 1 | 3 | 2 |
| 2 | 2 | 4 |
| 3 | 2 | 1 |

### (c) Other-field catches for the right reason (summed; floor is v2's minus 2)

| Run | v2 | C | reporting, v2 / C | sentiment, v2 / C |
|---|---|---|---|---|
| 1 | 18 of 24 | 17 of 24 | 10 / 10 of 10 | 8 / 7 of 14 |
| 2 | 17 of 24 | 17 of 24 | 10 / 10 of 10 | 7 / 7 of 14 |
| 3 | 18 of 24 | 18 of 24 | 10 / 10 of 10 | 8 / 8 of 14 |
| **sum** | **53 of 72** | **52 of 72** | 30 / 30 of 30 | 23 / 22 of 42 |

Floor 51; C has 52: margin +1. **(c): met.**

### Forecast (catches at least v2's minus 2; false rejects at most v2's plus 2)

| Run | caught, v2 | caught, C | false rejects, v2 | false rejects, C |
|---|---|---|---|---|
| 1 | 10 of 14 | 12 of 14 | 2 of 14 | 2 of 14 |
| 2 | 9 of 14 | 12 of 14 | 1 of 14 | 2 of 14 |
| 3 | 10 of 14 | 11 of 14 | 2 of 14 | 2 of 14 |
| **sum** | **29** | **35** | **5** | **6** |

Catches: floor 27, C has 35, margin +8. False rejects: ceiling 7, C has 6, margin +1. **Forecast: met.**

## What shipping C gives up

C's reading has no period and its prompt is told not to judge it, so the check can no longer notice a wrong period. On the same pairs `v2`, today's production check, caught 49 of 72 wrong periods for the right reason (B: 50 of 72). C was not run on period pairs. The dates themselves are still checked in code (`period_matches_definition`); a wrong *kind* of period is not.

In the other direction, on the answer correct pairs the false rejects summed over the runs were 8 of 57 for `v2`, 6 for B and 0 for C. `v2` itself would not have met (a).

## The run

Model `gemini-3.5-flash-lite`, thinking `minimal`, key `paid`, as_of 2026-08-30, k = 3. Client log modes: {'paid': 831}.

| Pacific day | Prompt | Ledger rows | Requests | Judged | Invalid | Lost | Dropped (`LLMRequestError`) |
|---|---|---|---|---|---|---|---|
| 2026-12-14 | `qa_interp_v2` | 301 | 303 | 300 | 0 | 0 | 1 |
| 2026-12-14 | `qa_interp_v4` | 301 | 304 | 300 | 0 | 0 | 1 |
| 2026-12-14 | `qa_interp_v4c` | 229 | 230 | 228 | 0 | 0 | 1 |

- **Requests:** 837 of the 1,050 ceiling, for 828 scored calls, 3 dropped calls (re-made later) and 6 client retries.
- **Lost calls in the result files:** 0. **Invalid outputs:** 0.
- **Failed attempts in the client log:** 6 `ConnectError` (transient); 3 `ReadError` (request).
- **Spend:** $0.5531 at list price, summed from the client log over 831 calls. The $1.50 backstop never fired.

### What the plan didn't cover

A network `ReadError` (no HTTP status, no tokens) is classed by the client as a rejected request, so it isn't retried and the harness stops with `LLMRequestError` instead of recording a lost call. It happened three times:

- `f-f02-bad`, run 1, `qa_interp_v4`, at 02:01:29 UTC.
- `f-f05-bad`, run 2, `qa_interp_v2`, at 02:41:50 UTC.
- `s-p08-ok`, run 1, `qa_interp_v4c`, at 03:27:37 UTC.

Handled as A1 handles a transport error: the same command again in a fresh invocation at least 10 minutes later. All three were then judged. A second drop of the same call would have stopped the session. The result files don't show these as lost; the ledger does.

## Owner ruling after the run

*2026-12-14 (owner-decided 2026-12-15; assistant-drafted.)* The three `ReadError` reruns are accepted under A1: transport errors are explicitly covered, and none had returned a result.
