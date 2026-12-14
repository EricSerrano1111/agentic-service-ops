# ADR-130 confirmation gate: pre-registration

Written by the assistant in session D14a, 2026-12-14, from owner rulings of the same day.
**No confirmation call has been made.** ADR-130 and its dated notes are the spec; where this file
and the ADR differ, the ADR wins.

## Disclosed before anything else

- The criteria below were **amended after the development results were seen** and before any
  confirmation call (ADR-130, "Amendment after development, before confirmation"). Why: (c) as
  first written would fail today's production check too, since `qa_interp_v2` has no sentiment
  rules (expected from the prompts, not measured); and the old forecast bar compared one `v4` run
  with one recorded `v2` run.
- Nothing here is blind. Session D14a read the sentiment confirmation questions before writing
  `v4` (the overlap check found no shared example).
- Sentiment trend, example and bucket fields have no rules in `v2`, `v4` or `v4c`. That gap
  predates ADR-130 and is a roadmap item, as is testing a higher thinking level.

## What runs

- **B = `qa_interp_v4`.** Fallback **C = `qa_interp_v4c`**. Compared against `qa_interp_v2`.
- `qa_interp_v5` is rejected and unused.
- Model `gemini-3.5-flash-lite`, thinking `minimal`, free key, `as_of` 2026-08-30, k = 3.
- Client retry once (`MAX_TRANSIENT_RETRIES = 1`), at least 8.5 s between calls.

## Owner rulings, verbatim

> B is qa_interp_v4. Reason: v5 scored worse on the same pairs (81 against 86 of 110), adds wording no spec supplies, and changes shared judging steps against ADR-130 decision 3. v4 was written before any result was seen. v5 stays in the repo, unused, recorded as rejected. Pass 2 isn't finished.
> qa_interp_v4c stays as built from v4.

## Criteria, verbatim

> Paired design: qa_interp_v2 (its own date reading) and B both run on pairs_confirm_v2.jsonl and the forecast pairs, k = 3 each, in the same session.
> Correct-reason catches: a wrong pair counts as caught only when faithful is false and differs_in contains the mutated field's category (dates for period pairs). This applies to both prompts.
> (a) is unchanged: B judges at most 1 of the 19 answer correct pairs faithful: false in each run. v2's false rejects on the same pairs are reported beside it.
> (c) becomes no-regression: B's correct-reason other-field catches, summed over 3 runs (72 judgements), are at least v2's minus 2. Also report by domain.
> Forecast becomes no-regression on the same runs: B's forecast catches summed over 3 runs are at least v2's minus 2, and its forecast false rejects are at most v2's plus 2.
> (b) is reported only: B's correct-reason period catches, with the claim rule unchanged (85%).
> Fallback C is judged by the same paired rules if B fails. If C fails, v2 stays and the legend ships.

> Budget for D14b: count requests, including retries. The ceiling is 760 and the per-day stop 380. B with v2 is about 600 calls before retries, so it may span two days; resume from the ledger with A1 applying.

**Categories.**

> Map by §6 rule 10's "Interpreted as" table: want_trend and want_examples (and example_label) → metric; bucket → breakdown; unsupported (sentiment's unsupported dimension) → unsupported or breakdown. Either counts, because the reading field is unsupported_breakdown and both categories name it. The rule is the same for v2 and B. Record the mapping in the amendment note, with this reason, before the freeze.

**Run order.**

> Interleave pair by pair within each run, alternating the order: v2 then B on odd-numbered pairs, B then v2 on even. A day stop falls at a pair boundary, so both prompts are always equally far along. Record it in plan.md before the freeze.

**Fallback C (this supersedes the ceiling of 760 above).**

> Option 3. Fallback C runs in D14b only if B fails, after B's runs, on the correct and other-field pairs plus the forecast pairs: 228 calls, k = 3. Its period pairs are dropped because their input is identical to the correct pairs' once the period is removed, and (b) isn't judged for C. C is compared with D14b's v2 runs. Disclose that C isn't interleaved with v2 and may run on a different day. D14b's ceiling is 960 requests; the per-day stop stays at 380. Record it in plan.md before the freeze.

## Lost calls and the fallback, verbatim from ADR-130

> *A1, lost calls (replaces "a failed call counts against the pair" for D14b's confirmation runs).* A call is lost only when a provider error (429, 503 or transport) persists after the client's own retry. A lost call isn't scored. It gets one more attempt later in the same session, in a fresh invocation, at least 10 minutes later. If that attempt is lost too, the session stops: the pair is unresolved, and the gate isn't declared until a later session resolves it. Invalid model output, a schema failure and a wrong judgement are results, never lost. Reason: with (a) at 1, an outage at Google could fail the gate on something unrelated to the check (the same rule as ADR-128's gate, D11b plan section 13).

> *A2, fallback C is written and frozen now.* `qa_interp_v4c` ("`qa_interp_v4` with the period removed from the reading and the prompt told not to judge the period") is written in session D14a from `qa_interp_v4`. It is frozen by hash with B before any confirmation run and gets no development pass, only a schema smoke of at most 3 calls. That way it can't be shaped by B's confirmation results.

## Counts (printed by `build_sets_v2.py`)

| Confirmation | Count |
|---|---|
| Items | 24 (reporting 10, sentiment 14) |
| Correct pairs | 24: answer 19 (reporting 8, sentiment 11), decline 5 (FIL-09, FIL-20, p10, p11, p12) |
| Period pairs | 24 |
| Other-field pairs | 24 (reporting 10, sentiment 14) |
| Forecast pairs | 28 (14 correct, 14 wrong) |
| Excluded | FIL-04, p13 |

Calls: B and `v2` are 100 pairs x 3 runs x 2 = **600**. C is 76 pairs x 3 = **228**. At D14a's
retry rate (380 requests for 342 calls) that is about 667, then about 920 with C: under the 960
ceiling with little room. If the ceiling stops a run, the gate is undecided and the owner rules.

## How the harness applies them

- **Order.** Pairs are numbered from 1 in file order: `pairs_confirm_v2.jsonl`, then the forecast
  lines of `pairs_v1.jsonl`. In each run, odd numbers call `v2` then B, even numbers B then `v2`.
  A day or ceiling stop falls between pairs; a provider error can leave one arm a call behind
  until the lost call's retry. The two calls of a pair share no state, so order isn't balanced by
  pair role.
- **Three runs each, no early stop,** even if (a) has already failed.
- **Mutated field.** The fields that differ from the same item's correct pair, not the operator's
  list (a `horizon` mutation restates an empty period, which must not make `dates` a right
  reason). `f-f07-bad` and `f-f13-bad` change the horizon and the period: either counts.
- **Invalid output** is a result: a false reject on a correct pair, not a catch on a wrong one,
  for either prompt.
- **`v2`'s reading** is built by the service's `reading_*` functions from QA's own period
  resolver, byte-equal to the pinned pre-ADR-130 readings. In production an answer shows the
  specialist's dates, which the figures check requires to equal QA's.
- **No verdict** while any pair of either prompt is unresolved.

## D14b

```text
.venv/Scripts/python evals/qa_interp/run.py --phase confirm --prompt qa_interp_v4 --session D14b
# rerun the same command after a day stop, or 10 minutes after a lost call, until complete
.venv/Scripts/python evals/qa_interp/gate.py evals/results/adr130/confirm/qa_interp_v2_k3.json evals/results/adr130/confirm/qa_interp_v4_k3.json
# only if B fails:
.venv/Scripts/python evals/qa_interp/run.py --phase confirm --prompt qa_interp_v4c --session D14b
.venv/Scripts/python evals/qa_interp/gate.py evals/results/adr130/confirm/qa_interp_v2_k3.json evals/results/adr130/confirm/qa_interp_v4c_k3.json
```

Keep `.local/d14/ledger.jsonl` (the day count and the session count come from it). Recompute
every hash below first; the harness also refuses to start if one differs.

## Records D14b writes, by outcome

| Outcome | Default `QA_INTERP_PROMPT` | Records |
|---|---|---|
| B passes | `qa_interp_v4` | ADR-130 Status cell; L-74 note with every figure, and the (b) claim only if it holds in every run |
| B fails, C passes | `qa_interp_v4c` | ADR-130 Status cell; L-74 note |
| C fails | stays `qa_interp_v2` | ADR-130 Status cell; L-74 note; the legend ships |

The default is the one code change, with its test. **`tests/unit/test_eval_freeze.py` pins
`shipped_interpretation_prompt` = `qa_interp_v2` against `interpretation.PROMPT_NAME`. D14b's
change of default must not re-record `evals/freeze_s5.json`:** it adds an allowance in that test
naming ADR-130 and the prompt's sha, as `POST_FREEZE_DEFAULT_ROUTERS` does for the router. Change
`PROMPT_NAME` itself; changing only the config default would leave the test passing while
production differs from what it checks.

For the deploy session: live check of the L2, L3, L4 and L10 questions, and the legend on screen.

## Frozen (SHA-256, CRLF read as LF)

| File | SHA-256 |
|---|---|
| `services/agent_qa/prompts/qa_interp_v2.md` | `5199ef6684d50bfd6d50a48d3d9a3ab32fbdce1da940442e04aca352856fdc10` |
| `services/agent_qa/prompts/qa_interp_v4.md` | `cfa2079a80bd558ea01487926c71f66f0c2da3dc9b9836e399d091b22e4490a8` |
| `services/agent_qa/prompts/qa_interp_v4c.md` | `41c00d8b2de4cf3c2a9865dead41238d21e5dceeb3f8bab0f118414ff4d25b80` |
| `services/agent_qa/src/agent_qa/interpretation.py` | `a986f19c4048e534306797466d5dd000ef124971d728cbff2ccb06bd8d337e95` |
| `services/agent_qa/src/agent_qa/verify.py` | `37e58382461bdac10c1cadc9b18c7bc31ba49f82a10ab139774d6cd12192595a` |
| `services/agent_qa/src/agent_qa/period.py` | `f8b6d35c4f6e32151975d732c2030cc4a4926169db06ce42d10e611231e2fa04` |
| `services/agent_qa/src/agent_qa/sentiment.py` | `b7835c312a25af71f4e798b4249c9a787fd82236366f1faccafd8dd38ed4fcda` |
| `services/agent_qa/src/agent_qa/reporting.py` | `610135573320bb8ed9be21cbbf258b9930adb1b102ebe1eeecebf57c5c3ca7d6` |
| `packages/schemas/src/schemas/period.py` | `496bd2e97fc6ac9efaea4b37b27eab06e1bd4150210ad0c68be05b3fb78c91ca` |
| `packages/schemas/src/schemas/reporting.py` | `c054458df705242781161e949df14e8d8363939d6435fabdad8fb16f1b02187d` |
| `packages/schemas/src/schemas/sentiment.py` | `35b7fc383a20ff15af19e26f5535c40c8d886f9650304ef5ca1c3af2d23e45ce` |
| `packages/schemas/src/schemas/forecast.py` | `95fb5473e9a1a54eae763c1e4ee10f27caaab39d83c4e5de8dce42af43253d01` |
| `evals/qa_interp/build_sets_v2.py` | `5bd2857bfe342362875e8e9d1c4225c54cb80321587f3194696a6232cac7bf9c` |
| `evals/qa_interp/pairs_confirm_v2.jsonl` | `13d4b21257e0ae3057521c536439afdab4fff867853b360af1182b1a136ff41e` |
| `evals/qa_interp/pairs_dev_v2.jsonl` | `e5fce5281a33a136a42c853276434011ae3b9bcd09511d9689dac942eee71353` |
| `evals/qa_interp/pairs_v1.jsonl` | `871f52d9b94e92e07968c23178897a21575b584a70f37a927e8b8ce1a62e8321` |
| `evals/qa_interp/run.py` | `cefc684a9fb0b497fde6a9f61e9500b6c5536fdfe6e7fea05a847818fc54168f` |
| `evals/qa_interp/gate.py` | `db93a250e6f9fa4567da80ca5d8a77031fc7cca08f2ba3d3c68780ee1714e8fb` |
| `evals/qa_interp/check_overlap_v4.py` | `b9903e08a1095aa1d59efa2df9acc59873a904fd8c055323fdc2c3018f86f34e` |

Readings digests (every confirmation and forecast pair's id and rendered model input):

| Prompt | SHA-256 |
|---|---|
| `qa_interp_v2` | `46be720d95452bc151e841437b58757e8172c2e84f5ce0b23e10a6173c647f0c` |
| `qa_interp_v4` | `93e47807b86e3360fc2a6295bd405cf36e74ebb2120e2ba4a14520c1c8dac9b4` |
| `qa_interp_v4c` | `a57f84182ae7560a916ba80cae2851731a20b7790e5b1b4b239284e5d813a437` |

The same values are in `freeze.json`, which the harness reads.
