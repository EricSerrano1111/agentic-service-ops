# ADR-130: changed test assertions

Assertions changed in existing tests, dated. Written from 2026-12-14 (session D14b).

## 2026-12-14: one from session D14a that its report missed

`tests/unit/test_adr130_harness.py`, `test_a_provider_error_is_lost_and_invalid_output_is_a_result`:

- Before (commit `dc6de29`): the outcomes are `["lost", "invalid_output", "judged"]`.
- After (commit `de5d2ad`): `["lost", "invalid_output"]`.
- Why: the smoke now stops on an invalid output, so the third pair is not called.

## 2026-12-14: session D14b, the paid key

`tests/unit/test_adr130_harness.py`, `FakeClient` (the stub client). No assertion text changed.

- Before: `settings.mode` was the constant `"free"`.
- After: a property reporting the mode the harness set in `LLM_MODE` for the run.
- Why: a confirmation run now asks for paid mode and refuses any other; with the constant, the
  four confirmation-run tests stopped at that guard. The test that a development run removes the
  paid key is unchanged.

## 2026-12-14: the stub change accepted

The `FakeClient` change above is 4 lines in and 1 out, not the one line the ruling allowed.
Accepted and recorded as a changed assertion (owner-decided 2026-12-15).

## 2026-12-14: session D14b, the default switch (commit `7f0bbed`)

| Test | Before | After | Why |
|---|---|---|---|
| `test_qa_interpretation.py`, shipped prompt (renamed `..._v2_...` to `..._v4c_...`) | version and `PROMPT_NAME` are `qa_interp_v2` | `qa_interp_v4c` | the new default |
| `test_qa_readings.py`, default (renamed `..._v2_...` to `..._v4c_...`) | `PROMPT_NAME` and `Settings.interp_prompt` are `qa_interp_v2` | `qa_interp_v4c` | the new default |
| `test_eval_freeze.py`, default router and prompt | the freeze's `shipped_interpretation_prompt` equals `PROMPT_NAME` | the frozen value is `qa_interp_v2`; `PROMPT_NAME` is that, or `qa_interp_v4c` with sha `41c00d8b2de4` | the ADR-130 allowance |
| `test_qa_service.py`, what the model sees | the metric is in the prompt | the metric is in the reading | checks what is sent as the reading |
| same | the prompt holds `"start": "2026-07-01"` | removed | `v4c` sends no dates |
| same | | added: no answer figure and no date string in the reading | ADR-130, decision 1 |

## 2026-12-14: session D14b, the amended legend

`tests/unit/test_ui_source.py`, rule 10's legend. The equality with the source is unchanged.

- Before: the expected text was the legend block of section 6 rule 10.
- After: that block with the two lines of its dated amendment in place of the ones they replace;
  an added assertion requires the amendment to replace exactly those two.
- Why: records are append-only, so the dictionary keeps the old lines and adds the new ones.

The same day, the legend was amended a second time. The test now takes the latest amendment's
lines (before: the only amendment's). It still requires that the amendment replace exactly the
"Interpretation check" bullet and the "not faithful" line.
