# Changed assertions (ADR-128 build, D11a): file, test, before -> after, why
(kept as the session goes; the report's item 7 is built from this)


## services/agent_reporting/tests/test_agent_reporting.py
- `req()` helper: before `ReportingRequest(metric, **fields)` with start/end kwargs -> now builds `period` (`PeriodRange.of_days(start, end)`, or `PeriodNone` with neither). Why: the request holds a period expression, not dates (ADR-128). Call sites unchanged.
- `test_default_range_is_the_previous_calendar_month`: before `previous_month(as_of) == expected` -> `resolve(req(), as_of)` gives (start, end, assumed True) equal to expected. Why: `previous_month` moved into the resolver package; the same four cases are kept.
- `test_parsed_request_needs_both_dates_or_neither` -> `test_a_parsed_request_must_carry_a_period_expression`: before a lone `start` raises -> a request with no `period`, and one with start/end, raise. Why: start/end no longer exist; period is required.
- `test_question_and_as_of_date_reach_the_parsing_prompt`: before `"2025-03-15" in prompt` -> `not in prompt`. Why: parse_v5 holds no as-of date or window (ADR-128).
- `test_out_of_window_range_fails_with_a_clear_message`: before a 2027 range, tool rejects -> a July request, tool rejects; same assertions (`invalid_range`, message). Why: a 2027 range is now declined before any query (new tests below); the tool's rejection is the backstop.
- `test_prompt_version_is_logged_with_the_parse`: before `parse_v4` -> `parse_v5`. Why: PROMPT_NAME.
- `test_prompt_json_template_keys_follow_the_schema_property_order`: before all quoted keys of the template line == schema properties -> keys before the nested `period` object, plus `period`; version `parse_v5`. Why: `period` is a nested object whose own keys (`kind`, ...) are not schema properties of the request.

## services/agent_reporting/tests/test_reporting_qa_hooks.py
- `test_a_not_supported_decline_carries_the_parsed_request`: before `parsed["start"] == "2026-07-01"` -> `parsed["period"]["kind"] == "range"` and its start point is month 7 day 1. Why: the parsed request holds a period expression, not dates (ADR-128).

## services/agent_sentiment/tests/test_agent_sentiment.py
- `test_request_defaults_and_vocabularies`: before `r.start is None` -> `r.period.kind == "none"`. Why: no `start` field (ADR-128). The "bad value" cases now each carry a valid `period` so each still fails for its own value (without it they would all fail for the missing period). `{"start": "2026-07-31", "end": "2026-07-01"}` (backwards pair) replaced by `{"period": {"kind": "past", "unit": "month", "n": 0}}` (a bound violation); a backwards range is now a decline, tested in the resolver tests. Added: a request with no `period` fails.
- `test_answer_rejects_inconsistent_parts`: `_dates()` helper -> `_period()` helper (a day-range period) in the two request overrides; same `match=` texts. Why: requests no longer carry dates.
- `test_dateless_trend_defaults_to_six_months_monthly` / `test_dateless_summary_defaults_to_the_previous_month`: before `trend_default(...)` / `previous_month(...)` helper calls -> `resolve(...)` for the same as-of dates, same expected dates. Why: the helpers moved into the resolver package.
- `test_as_of_date_and_question_reach_the_parsing_prompt`: before `"2026-08-30" in prompt` -> `not in prompt`. Why: parse_v2 holds no as-of date or window (ADR-128).
- `test_prompt_json_template_keys_follow_the_schema_property_order`: before all quoted keys of the template == schema properties -> the same after the nested period object is blanked. Why: `period` holds a nested object.

## services/agent_qa/tests/test_qa_sentiment_checks.py
- `test_default_ranges_follow_adr_068`: before `trend_default(AS_OF)`, `previous_month(AS_OF)` and `resolved_range(...) == (start, end, bucket, assumed)` tuples -> the same dates and assumed flags read off `resolved_range(...)` (now QA's period resolver result) and the bucket asserted separately through `expected_bucket(...)` ("month" for a dateless trend whatever was asked; the requested bucket otherwise). Why: QA resolves periods with its own module (ADR-128); `trend_default` and `previous_month` no longer exist as separate helpers.
- `World.answer` helper: reads `start/end/assumed` from the resolver result and the bucket from `expected_bucket`. Why: same.

## services/agent_qa/tests/test_qa_reporting_checks.py
- Three `ReportingRequest(**fields)` constructions (decline_reason table, no-decline table, decline-text table): before no period -> `period=PeriodNone(kind="none")` added. Why: `period` is required (ADR-128); the rule under test does not depend on the period. No assertion changed.
- `test_a_correct_incident_count_passes_every_check`: before `len(checks) == 5` -> `== 6`. Why: the new check `period_matches_definition` (ADR-128). `failed(checks) == set()` unchanged.
- `test_a_range_that_differs_from_the_request_fails`, `test_an_assumed_range_must_be_the_last_full_month_of_the_as_of_date`: before `"range_matches_request" in failed(...)` -> `"period_matches_definition" in failed(...)`. Why: the date arithmetic moved to the new check; `range_matches_request` keeps the as-of and window checks (still asserted by `test_a_different_as_of_date_fails` and `test_a_range_outside_the_dataset_window_fails`, unchanged).

## services/agent_qa/tests/test_qa_sentiment_checks.py (continued)
- `test_a_wrong_range_as_of_or_assumed_flag_is_caught`: before every case expects `range_matches_request` -> a wrong as-of still expects `range_matches_request`; a wrong assumed flag and a wrong start expect `period_matches_definition`. Why: the date arithmetic and the assumed flag moved to the new check (ADR-128).

## services/agent_qa/tests/test_qa_service.py
- `test_a_decline_is_checked_and_judged_without_a_database_read`: before the parsed request is the literal dict `{"metric": "unsupported", "start": ..., "end": ...}` -> the same request built as `ReportingRequest(metric="unsupported", period=<July range>)` and dumped. Assertions unchanged. Why: dates are no longer request fields.
- Source fix found by `test_a_forecast_answer_is_verified_against_the_manifest` (no test change): `verify._reading_of` read `range_trimmed` from a forecast answer, which has no such field; it now returns the forecast reading before touching period fields.

## services/orchestrator/tests/test_orchestrator.py, test_qa_loop.py
- Fixtures `ANSWER`, `SLA_BY_REGION` (request part): `"start"`/`"end"` strings -> `"period"` July day-range expression. `SENTIMENT_ANSWER` request: added `"period": {"kind": "none"}` (its answer's `range_assumed` is true). `PARSED` (qa_loop): start/end -> period. Why: request shape (ADR-128). No assertion changed; `test_answer_whose_figures_cover_another_range_is_rejected` is unchanged (it edits the answer's own `start`, which still exists).

## services/api_gateway/tests
- `test_gateway_display.py::test_a_decline_with_an_unsupported_region_says_region_not_recognised`: before the request has start/end and the line ends "Period: 2026-08-01 to 2026-08-31 · Region: not recognised" -> the request has a period expression and the line has no Period part. Why: the spec's own rule ("for a decline with no resolved range, the request's own dates when present, else omitted"); the request no longer holds dates (ADR-128).
- `test_gateway_journey.py::test_the_displayed_fields_of_the_recorded_responses_are_byte_identical`: before every field of G11 and G16 byte-identical to the pre-journey view -> unchanged for G11 (an answer); for G16 (a clarification) the "Period: ..." part of the recorded line is dropped from the expectation and the test asserts it is absent; all other fields still byte-identical. Why: the recorded G16 request holds request-level dates, which the new request shape no longer has (ADR-128). The fixture file is not edited.

## tests/unit/test_eval_freeze.py
- `test_every_prompt_file_hash_is_the_frozen_one`: before the set of current prompt files == the frozen set (so any added prompt fails), and each hash equal -> every frozen file is present and its hash equal; files not in the freeze are allowed. Why: the prompt for this build ("assert every file in freeze_s5.json is still present with its recorded hash; new files elsewhere allowed"); ADR-128 adds two prompts. The "added file" check is the only thing dropped. `evals/freeze_s5.json` is not edited.

## tests/unit/test_reporting_parse_v4.py (each change carries an ADR-128 comment)
- `test_every_label_is_a_valid_reporting_request`: before `ReportingRequest.model_validate(expected)` -> the same label with `start`/`end` turned into a day-range `period` (or `none`) before validating; the `set(expected) <= FIELDS` assertion unchanged. Why: the request has no start/end; the frozen labels are untouched.
- `test_parse_v4_template_keys_follow_the_schema_property_order_exactly`: before keys == the live schema's property order -> keys == the literal old order `[metric, group_by, technician_name, region, account_name, start, end]`. Why: the live schema changed (period); the v4 prompt is compared with the schema it was written for. The same L-51 check for parse_v5 is `test_prompt_json_template_keys_follow_the_schema_property_order` in the agent's tests.

## tests/unit/test_qa_interp_gate.py (+ evals/qa_interp/build_sets.py helper)
- `test_a_labelled_decline_is_mutated_into_something_that_looks_answerable`, `test_no_wrong_reporting_pair_is_a_request_the_agent_would_decline`, `test_the_mutation_values_are_valid_requests`: before `ReportingRequest(**pair["request"])` -> `build_sets.reporting_request(pair["request"])`, which reads the pair's start/end as the day range they name. Assertions unchanged. Why: the spent S5 pairs (ADR-089) hold `start`/`end`; `pairs_v1.jsonl` is not rewritten. `build_sets.reporting_request` is the one helper changed in the eval code (the committed pairs must still rebuild identically: `test_the_committed_pairs_are_what_the_seed_builds` unchanged).
- `gateway_testkit.answered()`: the request's `start: None, end: None` -> `period` (August 2026 named month); the answer part gains `range_trimmed`/`requested_*`. `test_resolved_dates_come_from_the_answer_not_the_requests_null_dates` renamed `..._not_the_requests_period_expression`: before `request["start"] is None` -> `"start" not in request`; the Period assertion unchanged. Why: request shape (ADR-128).

## tests/integration (request construction rewritten by script in test_agent_sentiment_figures.py, test_qa_agrees_with_tools.py, test_qa_sentiment_agrees.py, test_section6_rulings_figures.py)
- `test_agent_sentiment_figures.py::test_answer_figures_match_independent_sql`: before the SQL params read `request_.start`/`request_.end` -> read the day points of the request's period range (`day(...)` helper). Assertions unchanged. Why: no `start`/`end` on the request (ADR-128); the independent SQL still uses the dates the request names.
- The other three files: `start=`/`end=` keyword pairs became `period=PeriodRange.of_days(start, end)`; no assertion changed.

## D11b additions (2026-12-09)
- `services/agent_qa/tests/test_qa_period_service.py`, `TEXT_BACKWARDS`: before "That period ends before it starts: the question asks for 2026-08-01 to 2026-01-01, and the end date is earlier than the start date. Please ask again with the earlier date first." -> "That period ends before it starts: the question asks for 2026-08-01 to 2026-01-01. Please ask again with the earlier date first." Why: the owner approved the shortened `range_backwards` text (R7, 2026-12-09); the fixture mirrors the template.
- `tests/unit/test_period_agreement.py`: new `test_the_backwards_decline_text_is_the_approved_wording` (exact text). No existing assertion changed.
- `tests/unit/test_period_parse_sets.py`: new `test_the_r1_sentiment_set_changes_only_p13_to_unrecognised`. No existing assertion changed.
