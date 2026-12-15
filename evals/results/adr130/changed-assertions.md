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
