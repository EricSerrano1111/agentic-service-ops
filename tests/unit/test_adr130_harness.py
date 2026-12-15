"""ADR-130's pairs, overlap check, scoring and harness, all offline: no model is called.

Assertions about the pairs never print a question: the confirmation material includes a
generated set (ADR-094) that no prompt-revision session reads."""

from __future__ import annotations

import asyncio
import importlib.util
import json
import logging
import sys
from argparse import Namespace
from pathlib import Path
from types import SimpleNamespace

import periods
import pytest

ROOT = Path(__file__).resolve().parents[2]
QA_INTERP = ROOT / "evals" / "qa_interp"
sys.path.insert(0, str(ROOT / "services" / "agent_qa" / "src"))


def load(name: str):
    spec = importlib.util.spec_from_file_location(f"adr130_test_{name}", QA_INTERP / f"{name}.py")
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


builder = load("build_sets_v2")
gate = load("gate")
harness = load("run")
overlap = load("check_overlap_v4")


def committed(path: Path) -> list[dict]:
    return [json.loads(x) for x in path.read_text("utf-8").splitlines() if x]


DEV = committed(builder.DEV_OUT)
CONFIRM = committed(builder.CONFIRM_OUT)


def mine(pairs: list[dict]) -> list[dict]:
    """The pairs ADR-130 builds (the forecast lines are pairs_v1's, unchanged)."""
    return [p for p in pairs if p["domain"] != "forecast"]


# --------------------------------------------------------------------------- the pairs


@pytest.mark.parametrize(
    ("path", "build"),
    [(builder.DEV_OUT, builder.build_dev), (builder.CONFIRM_OUT, builder.build_confirm)],
    ids=["development", "confirmation"],
)
def test_a_committed_pairs_file_is_what_the_builder_builds(path, build):
    same = path.read_text("utf-8").replace("\r\n", "\n") == builder.render(build()[0])
    assert same, f"{path.name} is stale"


def test_the_forecast_lines_are_pairs_v1s_unchanged():
    old = [r for r in committed(QA_INTERP / "pairs_v1.jsonl") if r["domain"] == "forecast"]
    assert [p for p in DEV if p["domain"] == "forecast"] == old
    assert (len(old), len({r["source_id"] for r in old})) == (28, 14)


def test_the_built_counts_are_adr_130s_as_the_owner_corrected_them():
    dev_pairs, dev_report = builder.build_dev()
    confirm_pairs, confirm_report = builder.build_confirm()
    dev = builder.counts(dev_pairs, dev_report)
    confirm = builder.counts(confirm_pairs, confirm_report)
    assert builder.differences(confirm, dev, dev_report) == []
    assert (confirm["correct"], confirm["period"], confirm["other"]) == (24, 24, 24)
    assert confirm["answer_correct_by_domain"] == {"reporting": 8, "sentiment": 11}
    assert confirm["decline_items"] == ["FIL-09", "FIL-20", "p10", "p11", "p12"]
    assert confirm["other_by_domain"] == {"reporting": 10, "sentiment": 14}
    assert (dev["items"], dev["correct"], dev["period"], dev["other"]) == (66, 66, 63, 66)
    assert [x["source_id"] for x in confirm_report["excluded"]] == ["FIL-04", "p13"]


def test_a_declined_sentiment_items_wrong_pair_stays_declined_and_contradicts_the_question():
    correct = {p["source_id"]: p for p in CONFIRM if p["role"] == "correct"}
    others = {p["source_id"]: p for p in CONFIRM if p["role"] == "other"}
    for source_id in ("p10", "p11", "p12"):
        base, wrong = correct[source_id]["request"], others[source_id]["request"]
        assert base["unsupported"] and base["region"] is None
        assert wrong["unsupported"]
        changed = {k for k in wrong if wrong[k] != base.get(k)}
        assert changed in ({"region"}, {"unsupported"}), source_id
        if changed == {"unsupported"}:
            assert wrong["unsupported"] in builder.NAMED_DIMENSIONS


@pytest.mark.parametrize("pairs", [DEV, CONFIRM], ids=["development", "confirmation"])
def test_each_wrong_pair_changes_exactly_one_thing(pairs):
    correct = {p["source_id"]: p for p in mine(pairs) if p["role"] == "correct"}
    for pair in mine(pairs):
        if pair["role"] == "correct":
            assert pair["label"] == "matches" and pair["mutation"] is None
            continue
        base = correct[pair["source_id"]]["request"]
        changed = {k for k in pair["request"] if pair["request"][k] != base.get(k)}
        assert pair["label"] == "mismatch" and changed, pair["id"]
        if pair["role"] == "period":
            assert changed == {"period"}, pair["id"]
        else:
            assert "period" not in changed, pair["id"]
            # measure_swap is one change of measure: it moves the trend and example flags
            assert len(changed) == 1 or pair["mutation"]["operator"] == "measure_swap"


@pytest.mark.parametrize("pairs", [DEV, CONFIRM], ids=["development", "confirmation"])
def test_no_item_is_a_period_decline_and_both_resolvers_agree_on_every_pair(pairs):
    for pair in mine(pairs):
        request = builder.parsed(pair["domain"], pair["request"])
        got = builder.outcome(pair["domain"], request)
        theirs = periods.resolve_period(
            request.period,
            window_start=builder.DATASET_WINDOW_START,
            as_of=builder.AS_OF,
            domain=pair["domain"],
            want_trend=getattr(request, "want_trend", False),
        )
        assert not isinstance(got, builder.PeriodDecline), pair["id"]
        assert (got.start, got.end, got.trimmed) == (
            theirs.start,
            theirs.end,
            theirs.range_trimmed,
        ), pair["id"]


@pytest.mark.parametrize(
    ("label", "mutated"),
    [
        ({"kind": "none"}, {"kind": "all_time"}),
        ({"kind": "all_time"}, {"kind": "none"}),
        ({"kind": "previous", "unit": "week"}, {"kind": "current", "unit": "week"}),
        ({"kind": "current", "unit": "year"}, {"kind": "previous", "unit": "year"}),
        ({"kind": "past", "unit": "month", "n": 6}, {"kind": "past", "unit": "month", "n": 12}),
        (
            {"kind": "named", "unit": "month", "month": 7, "year": 2026},
            {"kind": "named", "unit": "month", "month": 7, "year": 2025},
        ),
        (
            {"kind": "named", "unit": "month", "month": 1},
            {"kind": "named", "unit": "month", "month": 12},
        ),
        (
            {"kind": "named", "unit": "quarter", "quarter": 1, "year": None},
            {"kind": "named", "unit": "quarter", "quarter": 4, "year": None},
        ),
        (
            {
                "kind": "range",
                "start": {"granularity": "month", "year": 2026, "month": 1},
                "end": {"granularity": "month", "year": 2026, "month": 6},
            },
            {
                "kind": "range",
                "start": {"granularity": "month", "year": 2025, "month": 12},
                "end": {"granularity": "month", "year": 2026, "month": 6},
            },
        ),
        ({"kind": "range", "end": {"granularity": "year", "year": 2025}}, None),
    ],
)
def test_the_period_map(label, mutated):
    assert builder.mutate_expression(label) == mutated


@pytest.mark.parametrize("name", ["qa_interp_v4", "qa_interp_v5", "qa_interp_v4c"])
def test_no_prompt_example_overlaps_a_parse_prompt_or_a_set_question(name):
    parse_texts, sets = overlap.inputs()
    text = (ROOT / "services" / "agent_qa" / "prompts" / f"{name}.md").read_text("utf-8")
    assert overlap.check(text, parse_texts, sets)["hits"] == []


def test_the_overlap_check_catches_an_example_that_is_a_question():
    parse_texts = {"reporting parse_v5": 'Example: "how many jobs did we lose in the far north"'}
    sets = {"s": [("x1", "how many jobs did we lose in the far north")]}
    got = overlap.check(
        'Such as "How many jobs did we lose, in the far North?".', parse_texts, sets
    )
    assert len(got["hits"]) == 2 and got["examples_sharing_a_phrase"]


# --------------------------------------------------------------------------- scoring


def pair(i: int, role: str, *, decline: bool = False, domain: str = "reporting") -> dict:
    label = "matches" if role == "correct" else "mismatch"
    return {
        "id": f"{role}-{i}",
        "role": role,
        "label": label,
        "domain": domain,
        "decline": decline,
        "kind": "none",
        "mutation": None,
    }


def forecast_pair(i: int, label: str) -> dict:
    return {
        "id": f"f-{i}-{label}",
        "label": label,
        "domain": "forecast",
        "mutation": None,
    }


PAIRS = (
    [pair(i, "correct") for i in range(19)]
    + [pair(100, "correct", decline=True)]
    + [pair(i, "period") for i in range(24)]
    + [pair(i, "other", domain="sentiment" if i % 2 else "reporting") for i in range(21)]
    + [forecast_pair(i, label) for i in range(14) for label in ("matches", "mismatch")]
)


def judged(p: dict, faithful: bool | None = None, differs=("dates",), outcome="judged") -> dict:
    right = p["label"] == "matches"
    faithful = right if faithful is None and outcome == "judged" else faithful
    return {
        "id": p["id"],
        "outcome": outcome,
        "faithful": faithful,
        "differs_in": [] if faithful else list(differs),
    }


def cells(**wrong: dict) -> list[dict]:
    """A perfect run with the given ids overridden (hyphens written as underscores)."""
    changes = {k.replace("_", "-"): v for k, v in wrong.items()}
    return [judged(p, **changes.get(p["id"], {})) for p in PAIRS]


def test_the_thresholds_are_adr_130s():
    assert (gate.MAX_ANSWER_FALSE_REJECTS, gate.PERIOD_PERCENT, gate.OTHER_PERCENT) == (1, 85, 80)
    assert (gate.V2_FORECAST_FALSE_REJECTS, gate.V2_FORECAST_CAUGHT) == (3, 12)
    assert [gate.catch_floor(85, 24), gate.catch_floor(80, 24), gate.catch_floor(80, 21)] == [
        21,
        20,
        17,
    ]


def test_a_perfect_run_passes_everything():
    got = gate.score_130(cells(), PAIRS)
    assert got["complete"] and got["misses"] == []
    assert got["a_ok"] and got["b_ok"] and got["c_ok"] and got["forecast_ok"]
    assert (got["a"]["of"], got["decline_correct"]["of"], got["b"]["of"], got["c"]["of"]) == (
        19,
        1,
        24,
        21,
    )


def test_one_answer_false_reject_passes_and_two_fail_and_a_decline_is_beside_a():
    reject = {"faithful": False}
    assert gate.score_130(cells(correct_0=reject, correct_100=reject), PAIRS)["a_ok"]
    got = gate.score_130(cells(correct_0=reject, correct_1=reject), PAIRS)
    assert not got["a_ok"] and got["a"]["false_rejects"] == 2


def test_a_period_catch_needs_dates_in_differs_in():
    got = gate.score_130(cells(period_0={"faithful": False, "differs": ("metric",)}), PAIRS)
    assert got["b"]["caught"] == 23 and [m["id"] for m in got["misses"]] == ["period-0"]


def test_an_invalid_output_counts_against_the_pair():
    bad = {"outcome": "invalid_output"}
    got = gate.score_130(cells(correct_0=bad, period_0=bad, other_0=bad), PAIRS)
    assert got["complete"] and got["invalid_outputs"] == 3
    assert (got["a"]["false_rejects"], got["b"]["caught"], got["c"]["caught"]) == (1, 23, 20)


def test_a_lost_call_is_not_scored_and_leaves_the_run_unresolved():
    got = gate.score_130(cells(correct_0={"outcome": "lost"}), PAIRS)
    assert not got["complete"] and got["unresolved"] == ["correct-0"]
    assert got["a"]["false_rejects"] == 0 and got["a"]["of"] == 19


def test_b_does_not_decide_what_ships():
    missed = {f"period_{i}": {"faithful": True} for i in range(4)}
    result = {"prompt": "qa_interp_v4", "k": 3, "runs": [cells(**missed)] * 3}
    verdict = gate.evaluate_130(result, PAIRS)
    assert verdict["ships"] and not verdict["b_holds"] and not verdict["failed"]
    assert "period caught with `dates`: 20 of 24 (at least 21) FAIL" in gate.table_130(verdict)


def test_one_failing_run_fails_and_two_runs_are_undecided():
    reject = {"faithful": False}
    failing = cells(correct_0=reject, correct_1=reject)
    result = {"prompt": "p", "k": 3, "runs": [cells(), failing, cells()]}
    assert gate.evaluate_130(result, PAIRS)["failed"]
    short = gate.evaluate_130({"prompt": "p", "k": 3, "runs": [cells()] * 2}, PAIRS)
    assert not short["ships"] and not short["failed"]


# --------------------------------------------------------------------------- the harness


def test_a_lost_call_is_retried_after_ten_minutes_and_twice_lost_is_unresolved():
    def lost(times, session="D14a"):
        return {
            "id": "a",
            "outcome": "lost",
            "lost": [{"session": session, "t": t} for t in times],
        }

    pairs = [{"id": "a"}]
    assert harness.plan([[lost([1000])]], pairs, "D14a", 1500)[1] == [(1, "a")]
    assert harness.plan([[lost([1000])]], pairs, "D14a", 1600)[0] == [(1, pairs[0])]
    assert harness.plan([[lost([1000, 1700])]], pairs, "D14a", 9999)[2] == [(1, "a")]
    # a later session may try again
    assert harness.plan([[lost([1000, 1700])]], pairs, "D14b", 1701)[0] == [(1, pairs[0])]


class FakeClient:
    """`LLMClient` for the harness: answers every call, or raises what it is given. `verdict`
    maps a call's trace id to `(faithful, differs_in)`."""

    @property
    def settings(self):  # the mode the harness set for this run
        mode = harness.os.environ["LLM_MODE"]
        return SimpleNamespace(mode=mode, default_model="gemini-3.5-flash-lite")

    def __init__(self, errors: dict[int, Exception] | None = None, verdict=None):
        self.verdict = verdict or (lambda _trace: (True, []))
        self.traces: list[str] = []
        self.totals = SimpleNamespace(requests=0, calls=0)
        self.errors = errors or {}

    def thinking_level_for(self, _model):
        return "minimal"

    async def generate(self, prompt, *, model=None, response_model=None, trace_id):
        self.totals.calls += 1
        self.totals.requests += 1
        self.traces.append(trace_id)
        if error := self.errors.get(self.totals.calls):
            raise error
        faithful, differs_in = self.verdict(trace_id)
        parsed = response_model(
            meaning="secret words", faithful=faithful, differs_in=differs_in, note="more words"
        )
        return SimpleNamespace(parsed=parsed, model="gemini-3.5-flash-lite")


@pytest.fixture
def offline(monkeypatch, tmp_path):
    """The harness with no `.env`, no key, no pause and its files under a temporary folder."""
    import dotenv
    import llm
    from llm import client as client_mod

    monkeypatch.setattr(dotenv, "load_dotenv", lambda *a, **k: None)
    monkeypatch.setattr(client_mod, "MAX_TRANSIENT_RETRIES", client_mod.MAX_TRANSIENT_RETRIES)
    monkeypatch.setenv("LLM_MODE", "free")
    monkeypatch.setenv("LLM_MAX_REQUESTS", "1000")
    monkeypatch.setenv(harness.PAID_KEY_VAR, "must-not-survive")
    monkeypatch.setattr(harness, "RESULTS", tmp_path / "results")
    monkeypatch.setattr(harness, "GAP_S", 0)
    log = logging.getLogger("llm")
    handlers, level, propagate = list(log.handlers), log.level, log.propagate

    def run(
        client: FakeClient, ids: list[str], phase: str = "smoke", prompt: str = "qa_interp_v4"
    ) -> int:
        monkeypatch.setattr(llm.LLMClient, "from_env", classmethod(lambda cls, role: client))
        args = Namespace(
            phase=phase,
            prompt=prompt,
            session="T",
            ids=",".join(ids),
            ledger=str(tmp_path / "ledger.jsonl"),
        )
        return asyncio.run(harness.run(args))

    yield SimpleNamespace(run=run, tmp=tmp_path)
    for handler in log.handlers[len(handlers) :]:
        handler.close()
    log.handlers, log.level, log.propagate = handlers, level, propagate


def smoke_ids() -> list[str]:
    return [DEV[0]["id"], DEV[1]["id"], DEV[-1]["id"]]


def test_the_harness_writes_verdicts_and_a_ledger_and_no_question_or_model_text(offline):
    import os

    assert offline.run(FakeClient(), smoke_ids()) == 0
    assert harness.PAID_KEY_VAR not in os.environ
    text = (offline.tmp / "results" / "dev" / "smoke_qa_interp_v4.json").read_text("utf-8")
    assert "secret words" not in text and "more words" not in text
    assert all(p["question"] not in text for p in DEV)
    cells_ = json.loads(text)["runs"][0]
    assert [c["id"] for c in cells_] == smoke_ids() and {c["outcome"] for c in cells_} == {"judged"}
    ledger = committed(offline.tmp / "ledger.jsonl")
    assert [x["requests"] for x in ledger] == [1, 1, 1] and harness.used(ledger, session="T") == 3


def test_a_provider_error_is_lost_and_invalid_output_is_a_result(offline):
    from llm import LLMOutputInvalid, LLMUnavailable

    client = FakeClient({1: LLMUnavailable("503"), 2: LLMOutputInvalid("bad", raw_text="x")})
    assert offline.run(client, smoke_ids()) == 2  # incomplete: one lost
    got = json.loads(
        (offline.tmp / "results" / "dev" / "smoke_qa_interp_v4.json").read_text("utf-8")
    )["runs"][0]
    assert [c["outcome"] for c in got] == ["lost", "invalid_output"]  # smoke stops there
    assert got[0]["lost"][0]["session"] == "T" and got[0]["faithful"] is None


def test_an_invalid_output_stops_the_smoke(offline):
    from llm import LLMOutputInvalid

    client = FakeClient({1: LLMOutputInvalid("bad", raw_text="x")})
    assert offline.run(client, smoke_ids()) == 2 and client.totals.calls == 1


def test_the_readings_digest_moves_with_the_variant():
    pairs = gate.read_pairs(harness.pairs_files("confirm"))
    assert len(pairs) == 72 + 28
    digests = {harness.readings_digest(v, pairs) for v in ("period", "no_period")}
    assert len(digests) == 2 and harness.readings_digest("period", pairs) in digests


def test_a_rejected_request_stops_at_once_and_is_not_recorded_as_a_result(offline):
    from llm.errors import LLMRequestError

    client = FakeClient({1: LLMRequestError("400")})
    assert offline.run(client, smoke_ids()) == 2
    assert client.totals.calls == 1
    assert not (offline.tmp / "results" / "dev" / "smoke_qa_interp_v4.json").exists()


def test_the_day_stop_holds_across_invocations(offline, monkeypatch):
    monkeypatch.setattr(harness, "DAY_STOP", 2)
    client = FakeClient()
    assert offline.run(client, smoke_ids()) == 2
    assert client.totals.calls == 2
    again = FakeClient()
    assert offline.run(again, smoke_ids()) == 2 and again.totals.calls == 0


def test_a_confirmation_run_needs_the_freeze_to_match(offline, monkeypatch):
    frozen = offline.tmp / "freeze.json"
    monkeypatch.setattr(harness, "FREEZE", frozen)
    with pytest.raises(SystemExit, match="no freeze.json"):
        offline.run(FakeClient(), [], phase="confirm")
    frozen.write_text(
        json.dumps(
            {
                "model": "gemini-3.5-flash-lite",
                "thinking_level": "minimal",
                "files": {harness.DEV_PAIRS: "0" * 64},
            }
        ),
        "utf-8",
    )
    client = FakeClient()
    with pytest.raises(SystemExit, match="differ from the freeze"):
        offline.run(client, [], phase="confirm")
    assert client.totals.calls == 0


# --------------------------------------------------------------------------- v2's reading


def test_the_harness_builds_v2s_reading_as_the_service_did_before_adr_130(monkeypatch):
    """The pinned strings were captured from the pre-ADR-130 service code."""
    monkeypatch.syspath_prepend(str(ROOT / "services" / "agent_qa" / "tests"))
    import qa_reading_cases

    pinned = json.loads(
        (ROOT / "services" / "agent_qa" / "tests" / "qa_v2_readings.json").read_text("utf-8")
    )
    cases = {n: c for n, c in qa_reading_cases.CASES.items() if c[0] != "forecast"}
    assert len(cases) == 11
    for name, (domain, _kind, request, _answer) in cases.items():
        assert harness.v2_reading(domain, request) == pinned[name], name


# --------------------------------------------------------------------------- the paired gate

CONFIRM_ALL = gate.read_pairs(harness.pairs_files("confirm"))


def wanted(p: dict, pairs: list[dict] = CONFIRM_ALL) -> set[str]:
    base = gate.correct_requests(pairs)[gate.item_key(p)]
    return gate.categories(p["domain"], gate.mutated_fields(p, base))


@pytest.mark.parametrize("phase", ["dev", "confirm"])
def test_the_mutated_fields_are_taken_from_the_items_own_correct_pair(phase):
    """Reporting and forecast source ids collide in the development pairs."""
    pairs = gate.read_pairs(harness.pairs_files(phase))
    base = gate.correct_requests(pairs)
    for p in pairs:
        if p["label"] != "matches":
            changed = gate.mutated_fields(p, base[gate.item_key(p)])
            assert changed and changed <= set(p["mutation"]["change"]), p["id"]


def test_every_wrong_confirmation_pair_has_a_category_for_what_it_mutated():
    by_id = {p["id"]: p for p in CONFIRM_ALL}
    assert all(wanted(p) for p in CONFIRM_ALL if p["label"] != "matches")
    # a horizon mutation that restates an empty period must not accept `dates`
    assert wanted(by_id["f-f04-bad"]) == {"horizon"}
    assert wanted(by_id["f-f07-bad"]) == {"horizon", "dates"}


@pytest.mark.parametrize(
    ("domain", "fields", "expected"),
    [
        ("sentiment", {"want_trend", "want_examples", "example_label"}, {"metric"}),
        ("sentiment", {"bucket"}, {"breakdown"}),
        ("sentiment", {"unsupported"}, {"unsupported", "breakdown"}),
        ("forecast", {"unsupported"}, {"unsupported"}),
        ("reporting", {"group_by"}, {"breakdown"}),
        ("reporting", {"account_name"}, {"account"}),
        ("reporting", {"technician_name"}, {"technician"}),
        ("reporting", {"period"}, {"dates"}),
        ("forecast", {"horizon_weeks", "period_start", "period_end"}, {"horizon", "dates"}),
    ],
)
def test_the_category_mapping(domain, fields, expected):
    assert gate.categories(domain, fields) == expected


def right_cells(pairs: list[dict], **changes) -> list[dict]:
    """Every pair judged correctly and for the right reason, `changes[id]` overriding."""
    out = []
    for p in pairs:
        wrong = p["label"] != "matches"
        cell = {
            "id": p["id"],
            "outcome": "judged",
            "faithful": not wrong,
            "differs_in": sorted(wanted(p))[:1] if wrong else [],
        }
        out.append(cell | changes.get(p["id"], {}))
    return out


def arm(prompt: str, *runs: list[dict]) -> dict:
    return {"prompt": prompt, "k": 3, "runs": list(runs)}


def paired(new_runs: list[list[dict]], v2_runs=None, prompt="qa_interp_v4") -> dict:
    perfect = right_cells(CONFIRM_ALL)
    return gate.evaluate_paired(
        arm("qa_interp_v2", *(v2_runs or [perfect] * 3)), arm(prompt, *new_runs), CONFIRM_ALL
    )


def ids(role: str, n: int) -> list[str]:
    return [p["id"] for p in CONFIRM_ALL if p.get("role") == role and not p.get("decline")][:n]


def forecasts(label: str, n: int) -> list[str]:
    return [p["id"] for p in CONFIRM_ALL if p["domain"] == "forecast" and p["label"] == label][:n]


def missed(*names: str) -> list[dict]:
    """A run in which those pairs are judged the wrong way round."""
    by_id = {p["id"]: p for p in CONFIRM_ALL}
    flip = {n: {"faithful": by_id[n]["label"] != "matches", "differs_in": []} for n in names}
    return right_cells(CONFIRM_ALL, **flip)


def test_two_perfect_arms_pass_with_the_expected_denominators():
    got = paired([right_cells(CONFIRM_ALL)] * 3)
    run = got["new"][0]
    assert got["passes"] and got["b_claim"] and got["arm"] == "B"
    assert [run[k]["of"] for k in ("a", "decline_correct", "b", "c")] == [19, 5, 24, 24]
    assert got["sums"]["c"] == {"v2": 72, "new": 72}
    assert "B passes: yes" in gate.table_paired(got)


def test_a_is_at_most_one_false_reject_in_every_run():
    a, b = ids("correct", 2)
    perfect = right_cells(CONFIRM_ALL)
    assert paired([missed(a), perfect, perfect])["a_ok"]
    got = paired([perfect, missed(a, b), perfect])
    assert not got["a_ok"] and got["failed"]


def test_c_and_forecast_allow_two_below_v2_summed_over_the_runs():
    perfect = right_cells(CONFIRM_ALL)
    other, wrong = ids("other", 3), forecasts("mismatch", 3)
    right = forecasts("matches", 3)
    two = [missed(other[0], wrong[0], right[0]), missed(other[1], wrong[1], right[1]), perfect]
    assert paired(two)["passes"]
    third = missed(other[2], wrong[2], right[2])
    three = [two[0], two[1], third]
    got = paired(three)
    assert (got["c_ok"], got["forecast_ok"], got["passes"]) == (False, False, False)
    assert got["sums"]["forecast_false_rejects"] == {"v2": 0, "new": 3}
    # the same three misses by v2 as well is no regression
    assert paired(three, v2_runs=three)["passes"]


def test_a_catch_needs_the_mutated_field_named():
    other, period = ids("other", 1)[0], ids("period", 1)[0]
    vague = {"faithful": False, "differs_in": ["technician", "history"]}
    pairs_by_id = {p["id"]: p for p in CONFIRM_ALL}
    assert not wanted(pairs_by_id[other]) & set(vague["differs_in"])
    run = right_cells(CONFIRM_ALL, **{other: vague, period: vague})
    got = paired([run] * 3)
    assert (got["new"][0]["c"]["n"], got["new"][0]["b"]["n"]) == (23, 23)


def test_b_is_reported_only_and_the_claim_needs_21_of_24_in_every_run():
    perfect = right_cells(CONFIRM_ALL)
    got = paired([perfect, missed(*ids("period", 4)), perfect])
    assert got["passes"] and not got["b_claim"]


def test_an_unresolved_pair_leaves_no_verdict():
    lost = {ids("other", 1)[0]: {"outcome": "lost", "faithful": None, "differs_in": None}}
    perfect = right_cells(CONFIRM_ALL)
    got = paired([perfect, right_cells(CONFIRM_ALL, **lost), perfect])
    assert not got["passes"] and not got["failed"]


def test_c_is_judged_without_the_period_pairs():
    pairs = [p for p in CONFIRM_ALL if p.get("role") != "period"]
    got = paired([right_cells(pairs)] * 3, prompt="qa_interp_v4c")
    assert got["passes"] and got["arm"] == "C" and not got["b_claim"]
    assert len(pairs) == 76 and "period caught" not in gate.table_paired(got)


# --------------------------------------------------------------------------- the paired run


@pytest.fixture
def paired_run(offline, monkeypatch):
    monkeypatch.setattr(harness, "check_freeze", lambda *a: None)
    monkeypatch.setattr(harness, "DAY_STOP", 10_000)

    def run(client, prompt="qa_interp_v4"):
        return offline.run(client, [], phase="confirm", prompt=prompt)

    yield SimpleNamespace(run=run, tmp=offline.tmp)


def arms_of(traces: list[str]) -> list[str]:
    return [t.split("-")[1] for t in traces]


def test_the_paired_run_alternates_which_prompt_goes_first(paired_run, monkeypatch):
    monkeypatch.setattr(harness, "DAY_STOP", 5)
    client = FakeClient()
    assert paired_run.run(client) == 2
    # a day stop falls between pairs: three whole pairs, not five calls
    assert arms_of(client.traces) == [
        "qa_interp_v2",
        "qa_interp_v4",
        "qa_interp_v4",
        "qa_interp_v2",
        "qa_interp_v2",
        "qa_interp_v4",
    ]
    assert [t.split("-", 2)[2] for t in client.traces[::2]] == [
        f"{p['id']}-k1" for p in CONFIRM_ALL[:3]
    ]


def test_only_b_or_c_can_be_asked_for_in_a_confirmation_run(paired_run):
    client = FakeClient()
    for prompt in ("qa_interp_v5", "qa_interp_v2"):
        with pytest.raises(SystemExit, match="a confirmation run is"):
            paired_run.run(client, prompt)
    assert client.totals.calls == 0


def test_the_fallback_waits_for_b_to_fail_and_then_runs_without_period_pairs(paired_run):
    with pytest.raises(SystemExit, match="results are missing"):
        paired_run.run(FakeClient(), "qa_interp_v4c")

    # B calls everything unfaithful, so (a) fails; v2 calls everything faithful
    client = FakeClient(
        verdict=lambda t: (False, ["dates"]) if "-qa_interp_v4-" in t else (True, [])
    )
    assert paired_run.run(client) == 0 and client.totals.calls == 600
    confirm = paired_run.tmp / "results" / "confirm"
    files = [str(confirm / f"qa_interp_{v}_k3.json") for v in ("v2", "v4")]
    assert gate.main(["gate.py", *files]) == 1  # the paired table: B failed
    fallback = FakeClient()
    assert paired_run.run(fallback, "qa_interp_v4c") == 0
    assert fallback.totals.calls == 228 and set(arms_of(fallback.traces)) == {"qa_interp_v4c"}
    assert not any("-period-" in t for t in fallback.traces)


def test_the_fallback_is_refused_when_b_passes(paired_run):
    assert paired_run.run(FakeClient()) == 0
    fallback = FakeClient()
    with pytest.raises(SystemExit, match="only if B fails"):
        paired_run.run(fallback, "qa_interp_v4c")
    assert fallback.totals.calls == 0
