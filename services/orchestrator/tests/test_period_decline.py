"""Period declines through the orchestrator (ADR-128; owner ruling R1, data dictionary section 6,
rule 7): the specialist's `period_decline` is validated by the orchestrator's own model and passed
on beside `parsed_request`; QA is asked to check it (figures only; the orchestrator sends no
answer), and a failed or missing check follows the existing paths."""

from __future__ import annotations

from pathlib import Path

import pytest
from a2a.types import TaskState
from orchestrator.period_decline import validated_period_decline
from test_orchestrator import failing_verdict, qa_failed_task, verdict_task
from test_qa_loop import PARSED, Hop, ask, routed

BACKWARDS = {
    "reason": "range_backwards",
    "requested_start": "2026-08-01",
    "requested_end": "2026-01-01",
}
OUTSIDE = {
    "reason": "range_outside_data",
    "requested_start": "2019-01-01",
    "requested_end": "2019-12-31",
}
UNSUPPORTED = {"reason": "period_not_supported", "requested_start": None, "requested_end": None}
TEXT = "That period ends before it starts."


def period_declined(decline: dict | None = BACKWARDS, parsed: dict | None = PARSED):
    from a2a.helpers.proto_helpers import new_text_part
    from a2a.types import Message, Role, Task, TaskStatus

    metadata = {"error_code": "not_supported"}
    if parsed is not None:
        metadata["parsed_request"] = parsed
    if decline is not None:
        metadata["period_decline"] = decline
    status = TaskStatus(state=TaskState.TASK_STATE_FAILED)
    status.message.CopyFrom(
        Message(
            message_id="m", role=Role.ROLE_AGENT, parts=[new_text_part(TEXT)], metadata=metadata
        )
    )
    return Task(id="task-1", context_id="ctx", status=status)


@pytest.mark.parametrize("decline", [BACKWARDS, OUTSIDE, UNSUPPORTED])
def test_a_period_decline_is_passed_on_beside_the_parsed_request(monkeypatch, decline):
    hop = Hop(lambda n: period_declined(decline))
    body = ask(routed(monkeypatch, "reporting", hop)).json()
    assert body["outcome"] == "not_available" and body["qa_status"] == "verified"
    assert body["period_decline"] == decline and body["parsed_request"] == PARSED
    assert body["answer"] == TEXT


@pytest.mark.parametrize("decline", [BACKWARDS, OUTSIDE, UNSUPPORTED])
def test_qa_is_sent_the_period_decline_and_no_answer(monkeypatch, decline):
    hop = Hop(lambda n: period_declined(decline))
    ask(routed(monkeypatch, "reporting", hop))
    [call] = hop.qa_calls
    sent = call["data"]
    assert sent["kind"] == "decline" and sent["error_code"] == "not_supported"
    assert sent["period_decline"] == decline and sent["parsed_request"] == PARSED
    assert "answer" not in sent and sent["text"] == TEXT


def test_an_invalid_period_decline_is_not_passed_on(monkeypatch):
    for bad in (
        {"reason": "made_up", "requested_start": None, "requested_end": None},
        {**BACKWARDS, "requested_start": "not a date"},
        {**BACKWARDS, "surprise": 1},
    ):
        hop = Hop(lambda n, d=bad: period_declined(d))
        body = ask(routed(monkeypatch, "reporting", hop)).json()
        assert body["period_decline"] is None, bad


def test_an_ordinary_decline_has_no_period_decline(monkeypatch):
    hop = Hop(lambda n: period_declined(None))
    body = ask(routed(monkeypatch, "reporting", hop)).json()
    assert body["outcome"] == "not_available" and body["period_decline"] is None


def test_the_orchestrator_validates_with_its_own_model_not_the_contract_package():
    import orchestrator.period_decline as module

    lines = Path(module.__file__).read_text(encoding="utf-8").splitlines()
    assert "schemas" not in {
        line.split()[1].split(".")[0] for line in lines if line.startswith(("import ", "from "))
    }
    assert validated_period_decline(BACKWARDS) == BACKWARDS
    assert validated_period_decline("nonsense") is None and validated_period_decline(None) is None


def test_a_period_decline_that_fails_qas_check_is_never_shown(monkeypatch):
    hop = Hop(
        lambda n: period_declined(BACKWARDS),
        qa=lambda n: verdict_task(failing_verdict("period_matches_definition")),
    )
    body = ask(routed(monkeypatch, "reporting", hop)).json()
    assert body["outcome"] == "degraded" and body["qa_status"] == "failed"
    assert body["escalate"] is True and "period_matches_definition" in body["warning"]
    assert TEXT not in body["answer"]
    assert len(hop.calls) == 1 and len(hop.qa_calls) == 1  # a figures failure is not re-asked
    # D15a: the failed decline's text is hidden, but the request and decline still go to the UI.
    assert body["period_decline"] == BACKWARDS and body["parsed_request"] == PARSED


@pytest.mark.parametrize("failure", [qa_failed_task("qa_unavailable"), TimeoutError()])
def test_qa_unavailable_still_shows_the_decline_marked_not_verified(monkeypatch, failure):
    hop = Hop(lambda n: period_declined(OUTSIDE), qa=lambda n: failure)
    body = ask(routed(monkeypatch, "reporting", hop)).json()
    assert body["qa_status"] == "unavailable"
    assert body["outcome"] == "degraded" and TEXT in body["answer"]
    # D15a (data dictionary section 6, rule 2, note of 2026-12-15): a period decline whose QA
    # check was unavailable still carries the validated request and decline, so the UI can show
    # "Interpreted as". Before, the degraded response dropped both.
    assert body["period_decline"] == OUTSIDE and body["parsed_request"] == PARSED
    qa_hops = [h for h in body["journey"]["hops"] if h["service"] == "qa"]
    assert [h["status"] for h in qa_hops] in (["failed"], ["timeout"])  # the hop is on record


def test_the_journey_records_the_qa_hop_on_a_period_decline(monkeypatch):
    hop = Hop(lambda n: period_declined(BACKWARDS))
    body = ask(routed(monkeypatch, "reporting", hop)).json()
    steps = {(h["service"], h["step"]) for h in body["journey"]["hops"]}
    assert any(service == "qa" for service, _ in steps), steps


# ------------------------------------------------ "Interpreted as" on a degraded period decline
# D15a (data dictionary section 6, "Answer display (UI)", rule 2, note of 2026-12-15): the two
# paths where QA's check failed or was unavailable carry the validated `parsed_request` and
# `period_decline`. Every other degraded response carries neither.


@pytest.mark.parametrize("decline", [BACKWARDS, OUTSIDE, UNSUPPORTED])
def test_a_failed_period_decline_carries_its_request_and_decline(monkeypatch, decline):
    hop = Hop(
        lambda n: period_declined(decline),
        qa=lambda n: verdict_task(failing_verdict("period_matches_definition")),
    )
    body = ask(routed(monkeypatch, "reporting", hop)).json()
    assert body["outcome"] == "degraded" and body["qa_status"] == "failed"
    assert body["period_decline"] == decline and body["parsed_request"] == PARSED
    assert TEXT not in body["answer"]  # no figures, and the failed decline is never shown


@pytest.mark.parametrize("decline", [BACKWARDS, OUTSIDE, UNSUPPORTED])
def test_an_unverified_period_decline_carries_its_request_and_decline(monkeypatch, decline):
    hop = Hop(lambda n: period_declined(decline), qa=lambda n: qa_failed_task("qa_unavailable"))
    body = ask(routed(monkeypatch, "reporting", hop)).json()
    assert body["outcome"] == "degraded" and body["qa_status"] == "unavailable"
    assert body["period_decline"] == decline and body["parsed_request"] == PARSED
    assert f"Not verified: {TEXT}" in body["answer"]


def test_a_decline_that_is_not_a_period_decline_carries_neither(monkeypatch):
    """A decline for another reason (here, no `period_decline`), QA unavailable or failed."""
    for qa in (
        lambda n: qa_failed_task("qa_unavailable"),
        lambda n: verdict_task(failing_verdict("decline_matches_request")),
    ):
        hop = Hop(lambda n: period_declined(None), qa=qa)
        body = ask(routed(monkeypatch, "reporting", hop)).json()
        assert body["outcome"] == "degraded"
        assert body["period_decline"] is None and body["parsed_request"] is None


def test_a_degraded_answer_carries_neither(monkeypatch):
    for qa in (
        lambda n: qa_failed_task("qa_unavailable"),
        lambda n: verdict_task(failing_verdict("figures_match_database")),
    ):
        hop = Hop(qa=qa)
        body = ask(routed(monkeypatch, "reporting", hop)).json()
        assert body["outcome"] == "degraded"
        assert body["period_decline"] is None and body["parsed_request"] is None


def test_a_period_decline_cut_short_by_the_deadline_in_the_qa_hop_carries_neither(monkeypatch):
    """Only the two QA paths carry the fields: a deadline that ends the request in the QA hop is
    a third degraded path and stays as it was."""
    hop = Hop(
        lambda n: period_declined(BACKWARDS), qa=lambda n: qa_failed_task("deadline_exceeded")
    )
    body = ask(routed(monkeypatch, "reporting", hop)).json()
    assert body["outcome"] == "degraded" and "Time limit reached" in body["warning"]
    assert body["period_decline"] is None and body["parsed_request"] is None


def test_an_invalid_period_decline_on_a_degraded_path_carries_neither(monkeypatch):
    bad = {"reason": "made_up", "requested_start": None, "requested_end": None}
    hop = Hop(lambda n: period_declined(bad), qa=lambda n: qa_failed_task("qa_unavailable"))
    body = ask(routed(monkeypatch, "reporting", hop)).json()
    assert body["outcome"] == "degraded"
    assert body["period_decline"] is None and body["parsed_request"] is None
