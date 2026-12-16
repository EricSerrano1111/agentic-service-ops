"""web/data/data_models.json against its sources and the page (data dictionary rule 12).

The page shows only figures read from committed files, each with its path, hash and locator. These
tests fail CI if a source changes, if the file is stale, if an access claim stops being true, or
if an internal ID gets into text the page shows. The checks below do not call the script's own
readers (they re-read each source another way), so a bug there cannot hide itself.
"""

from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest
from db_models import access_matrix as matrix

ROOT = Path(__file__).resolve().parents[2]
PAGE = ROOT / "web" / "app" / "data-and-models" / "page.jsx"
LINE_HASHED = {
    "docs/data-dictionary.md",
    "packages/schemas/src/schemas/reporting.py",
    "deploy/trigger_full.yaml",
}


def _load_script():
    spec = importlib.util.spec_from_file_location(
        "build_data_models_data", ROOT / "scripts" / "build_data_models_data.py"
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def text_of(path: str) -> str:
    return (ROOT / path).read_bytes().decode("utf-8").replace("\r\n", "\n")


def digest(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


COMMITTED = text_of("web/data/data_models.json")
DOCUMENT = json.loads(COMMITTED)
FIGURES = DOCUMENT["figures"]
IDS = sorted(FIGURES)


def test_running_the_script_reproduces_the_committed_file_byte_for_byte():
    assert _load_script().build() == COMMITTED


def test_the_generators_check_reports_no_change(capsys):
    script = _load_script()
    assert script.main(["build_data_models_data.py", "--check"]) == 0
    assert "data_models.json is current" in capsys.readouterr().out


def test_the_file_is_sorted_ends_with_a_newline_and_the_build_is_deterministic():
    raw = (ROOT / "web" / "data" / "data_models.json").read_bytes().replace(b"\r\n", b"\n")
    assert raw.endswith(b"\n")
    raw.decode("utf-8")
    assert list(FIGURES) == sorted(FIGURES)
    assert _load_script().build() == _load_script().build()


# ---------------------------------------------------------------- the figures and their sources


def _resolve(document, pointer: str):
    node = document
    for part in pointer.lstrip("/").split("/"):
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def _lines_with(body: str, quote: str) -> list[str]:
    return [line for line in body.split("\n") if quote in line]


@pytest.mark.parametrize("fid", IDS)
def test_every_source_hash_matches(fid):
    entry = FIGURES[fid]
    body = text_of(entry["source"])
    if entry["source"] in LINE_HASHED:
        assert entry["hashed"] == "line"
        lines = []
        for quote in entry["locator"]["quotes"]:
            found = _lines_with(body, quote)
            assert len(found) == 1, f"{quote!r} must be on exactly one line"
            lines.append(found[0])
        assert entry["sha256"] == digest("\n".join(lines))
    else:
        assert entry["hashed"] == "file"
        assert entry["sha256"] == digest(body)


def _python_literal(path: str, cls: str, field: str, key: str):
    """Another reading of the script's `V({...}, ...)`: walk every call node in the class."""
    tree = ast.parse(text_of(path))
    for klass in ast.walk(tree):
        if isinstance(klass, ast.ClassDef) and klass.name == cls:
            for node in ast.walk(klass):
                if (
                    isinstance(node, ast.AnnAssign)
                    and isinstance(node.target, ast.Name)
                    and node.target.id == field
                ):
                    mapping = node.value.args[0]
                    for k, v in zip(mapping.keys, mapping.values, strict=True):
                        if ast.literal_eval(k) == key:
                            return ast.literal_eval(v)
    raise AssertionError(f"{cls}.{field}[{key!r}] not found in {path}")


@pytest.mark.parametrize("fid", IDS)
def test_every_locator_finds_its_value(fid):
    entry = FIGURES[fid]
    locator, body = entry["locator"], text_of(entry["source"])
    kind = locator["kind"]
    if kind == "json_pointer":
        document = json.loads(body)
        assert [_resolve(document, p) for p in locator["pointers"]] == entry["located"]
        if "check_id" in locator:
            # a check is found by its id, and the pointers recorded are the ones it sits at
            found = [i for i, c in enumerate(document["checks"]) if c["id"] == locator["check_id"]]
            assert len(found) == 1, locator["check_id"]
            for pointer in locator["pointers"]:
                assert pointer.startswith(f"/checks/{found[0]}/"), pointer
    elif kind == "json_count":
        slices = _resolve(json.loads(body), locator["container"])
        hits = [b[locator["field"]] for s in slices.values() for b in s.values()]
        assert [hits.count(locator["equals"]), len(hits)] == entry["located"]
    elif kind == "python_literal":
        value = _python_literal(entry["source"], locator["class"], locator["field"], locator["key"])
        assert [value] == entry["located"]
    elif kind == "text_lines":
        for quote in locator["quotes"]:
            assert len(_lines_with(body, quote)) == 1, quote
    else:
        pytest.fail(f"unknown locator kind {kind!r}")


def test_the_window_is_read_from_the_two_lines_and_its_size_is_counted():
    import datetime as dt

    entry = FIGURES["data_window"]
    body = text_of(entry["source"])
    found = [
        dt.date(*map(int, re.search(r"dt\.date\((\d+), (\d+), (\d+)\)", line).groups()))
        for q in ("DATASET_WINDOW_START = dt.date(", "DATASET_WINDOW_END = dt.date(")
        for line in _lines_with(body, q)
    ]
    start, end = found
    days = (end - start).days + 1
    assert entry["located"] == [str(start), str(end), days, days // 7]
    assert (days, days // 7) == (1092, 156)  # the number the dictionary and the data state


def test_the_reference_counts_are_read_from_the_realised_line():
    line = _lines_with(text_of("docs/data-dictionary.md"), "**Realised (loaded 2026-09-25")[0]
    assert FIGURES["rows_contacts"]["located"] == [int(re.search(r"(\d+) contacts", line)[1])]
    assert FIGURES["rows_technicians"]["located"] == [int(re.search(r"(\d+) technicians", line)[1])]
    assert FIGURES["rows_technician_skills"]["located"] == [
        int(re.search(r"\((\d+) skill rows\)", line)[1])
    ]
    assert FIGURES["rows_internal_users"]["located"] == [
        int(re.search(r"(\d+) internal users", line)[1])
    ]


def test_the_three_roles_share_the_language_model_the_page_names():
    body = text_of("deploy/trigger_full.yaml")
    values = {
        re.search(rf"^\s*{name}:\s*(\S+)\s*$", body, re.M)[1]
        for name in ("_GEMINI_MODEL_ORCHESTRATOR", "_GEMINI_MODEL_SPECIALIST", "_GEMINI_MODEL_QA")
    }
    assert values == {FIGURES["lm_name"]["text"]} == {"gemini-3.5-flash-lite"}


def test_the_figures_the_page_names_have_the_values_the_decision_records():
    expect = {
        "data_window": "2023-09-04 to 2026-08-30, 1,092 days, 156 weeks",
        "rows_accounts": "50",
        "rows_locations": "197",
        "rows_service_requests": "20,230",
        "rows_archived_requests": "18,063",
        "rows_incidents": "2,067",
        "rows_service_feedback": "7,521",
        "rows_sentiment_labels": "7,521",
        "rows_generation_parameters": "140",
        "rows_contacts": "198",
        "rows_technicians": "32",
        "rows_technician_skills": "63",
        "rows_internal_users": "15",
        "made_seed": "20260923",
        "made_generator": "gemini-3.5-flash-lite",
        "made_judge": "gemma-4-31b-it",
        "made_accepted": "13,184",
        "made_rejected": "6,315",
        "growth_recovered": "8.5% a year",
        "growth_designed": "8% a year",
        "season_recovered": "0.39",
        "season_designed": "0.42",
        "noise_recovered": "11.7%",
        "noise_pass": "8% to 13%",
        "account_recovered": "93%",
        "account_designed": "90%",
        "account_pass": "at least 80%",
        "regional_recovered": "3.53",
        "regional_designed": "85%",
        "regional_pass": "z of at least 3",
        "billing_recovered": "150 invoices at the surcharge inside the window, 0 outside",
        "billing_designed": "0.10",
        "mix_positive_recovered": "50.2%",
        "mix_neutral_recovered": "22.4%",
        "mix_negative_recovered": "19.6%",
        "mix_mixed_recovered": "7.8%",
        "mix_positive_designed": "50%",
        "mix_neutral_designed": "22%",
        "mix_negative_designed": "20%",
        "mix_mixed_designed": "8%",
        "mix_positive_pass": "within 1.5 points",
        "mix_neutral_pass": "within 1.5 points",
        "mix_negative_pass": "within 1.5 points",
        "mix_mixed_pass": "within 1.5 points",
        "lm_name": "gemini-3.5-flash-lite",
        "clf_name": "google-bert/bert-base-uncased",
        "clf_test_n": "1,128",
        "clf_macro_f1": "0.9713",
        "clf_baseline_f1": "0.9431",
        "clf_calibration": "0.0106 before, 0.0094 after",
        "clf_threshold": "0.8408",
        "clf_flagged": "1.4% of the test comments (16 of 1,128)",
        "clf_accuracy_unflagged": "98.7%",
        "clf_accuracy_flagged": "50%",
        "fc_error": "8.8%",
        "fc_baseline_error": "14.8%",
        "fc_weeks": "26",
        "fc_ceiling": "20%",
        "fc_served": "5 of 18",
        "fc_served_total_1_4": "13.6% error shown",
        "fc_served_total_5_13": "5.5% error shown",
        "fc_served_total_14_26": "11.5% error shown",
        "fc_served_install_5_13": "18.0% error shown",
        "fc_served_repair_5_13": "10.8% error shown",
    }
    shown = {k: v["text"] for k, v in FIGURES.items() if k != "fc_form"}
    assert shown == expect


def test_the_displayed_values_follow_from_the_located_ones():
    """The text is the located value, rounded half-up as the page says (no UI computation)."""
    f = FIGURES
    assert f["clf_macro_f1"]["located"] == [0.9713] and f["clf_baseline_f1"]["located"] == [0.9431]
    assert f["clf_flagged"]["located"] == [0.0142, 16, 1128]
    assert f["clf_accuracy_unflagged"]["located"] == [0.9865]  # 98.65 rounds half-up to 98.7
    assert f["fc_error"]["located"][0] == pytest.approx(8.8089, abs=1e-4)
    assert f["fc_baseline_error"]["located"][0] == pytest.approx(14.8049, abs=1e-4)
    assert f["fc_ceiling"]["located"] == [20.0]
    assert f["season_designed"]["located"][0].startswith("0.423 (designed")
    assert f["growth_designed"]["located"] == ["0.08 ± 3 pp"]


def test_the_designed_values_are_labelled_apart_from_the_pass_marks():
    roles = {k: v["role"] for k, v in FIGURES.items()}
    assert {k for k, r in roles.items() if r == "pass_mark"} == {
        "noise_pass",
        "account_pass",
        "regional_pass",
        "mix_positive_pass",
        "mix_neutral_pass",
        "mix_negative_pass",
        "mix_mixed_pass",
    }
    # noise has no designed value on the page: the generator's 6% is not comparable
    noise = next(row for row in DOCUMENT["signals"] if row["id"] == "noise")
    assert noise["designed"] is None and noise["pass_mark"] == "noise_pass"
    # a designed value from the parameters is a Python literal; from the check, its tolerance
    for fid in ("account_designed", "regional_designed", "billing_designed"):
        assert FIGURES[fid]["locator"]["kind"] == "python_literal", fid
    for fid in ("growth_designed", "season_designed", "mix_positive_designed"):
        assert FIGURES[fid]["locator"]["pointers"][0].endswith("/tolerance"), fid
    for row in DOCUMENT["signals"]:
        assert FIGURES[row["recovered"]]["role"] == "recovered"
        assert row["designed"] is None or FIGURES[row["designed"]]["role"] == "designed"
        assert row["pass_mark"] is None or FIGURES[row["pass_mark"]]["role"] == "pass_mark"


def test_every_figure_of_a_group_has_one_scope_and_the_page_has_a_tag_for_it():
    scopes = {s["scope"] for s in FIGURES.values()} | {DOCUMENT["access"]["scope"]}
    assert scopes == {"data", "access", "classifier", "forecast", "deployed"}
    # the language model's name is the one deployed setting: rule 12's fifth tag (D17 note)
    assert {k for k, v in FIGURES.items() if v["scope"] == "deployed"} == {"lm_name"}
    page = PAGE.read_text(encoding="utf-8")
    for scope in scopes:
        assert re.search(rf"^\s*{scope}: \"", page, re.M), scope


# ---------------------------------------------------------------- the access section


def _readable(role: str) -> set[str]:
    """Every table the role may read, in full or by column, from the matrix's own dicts."""
    return (
        set(matrix.SELECT_GRANTS.get(role, ()))
        | set(matrix.COLUMN_SELECT_GRANTS.get(role, {}))
        | set(matrix.ALL_GRANTS.get(role, ()))
    )


def test_the_access_section_is_the_matrix():
    access = DOCUMENT["access"]
    assert access["source"] == "packages/db_models/src/db_models/access_matrix.py"
    assert access["sha256"] == digest(text_of(access["source"]))
    assert [a["key"] for a in access["agents"]] == ["reporting", "sentiment", "forecast", "qa"]
    for agent in access["agents"]:
        role = f"app_{agent['key']}"
        assert agent["reads_in_full"] == sorted(matrix.SELECT_GRANTS[role])
        assert agent["reads_by_column"] == {
            t: list(c) for t, c in sorted(matrix.COLUMN_SELECT_GRANTS.get(role, {}).items())
        }
        assert agent["writes"] == sorted(matrix.INSERT_GRANTS.get(role, ()))
    # the one write any agent holds is the sentiment agent's own predictions
    assert {a["key"]: a["writes"] for a in access["agents"] if a["writes"]} == {
        "sentiment": ["sentiment_predictions"]
    }


def test_the_three_access_claims_hold_in_the_matrix():
    runtime = ["app_reporting", "app_sentiment", "app_forecast", "app_qa"]
    # (a) no agent can read the table of customer contacts
    assert all("contacts" not in _readable(r) for r in runtime)
    assert all("contacts" not in matrix.INSERT_GRANTS.get(r, ()) for r in runtime)
    # (b) the sentiment agent can't see star ratings, the true labels or the generator's settings
    sentiment = matrix.COLUMN_SELECT_GRANTS["app_sentiment"]["service_feedback"]
    assert (
        "rating" not in sentiment
        and "service_feedback" not in matrix.SELECT_GRANTS["app_sentiment"]
    )
    assert not {"sentiment_labels", "generation_parameters"} & _readable("app_sentiment")
    # (c) QA can't read the true labels or the generator's settings
    assert not {"sentiment_labels", "generation_parameters"} & _readable("app_qa")
    assert [c["id"] for c in DOCUMENT["access"]["claims"]] == [
        "contacts",
        "sentiment_answer_key",
        "qa_answer_key",
    ]
    assert all(c["holds"] for c in DOCUMENT["access"]["claims"])


@pytest.mark.parametrize(
    ("role", "table", "claim"),
    [
        ("ROLE_QA", "sentiment_labels", "qa_answer_key"),
        ("ROLE_QA", "generation_parameters", "qa_answer_key"),
        ("ROLE_SENTIMENT", "sentiment_labels", "sentiment_answer_key"),
        ("ROLE_SENTIMENT", "generation_parameters", "sentiment_answer_key"),
        ("ROLE_REPORTING", "contacts", "contacts"),
        ("ROLE_FORECAST", "contacts", "contacts"),
    ],
)
def test_the_build_fails_if_the_matrix_stops_saying_a_claim(monkeypatch, role, table, claim):
    script = _load_script()
    name = getattr(matrix, role)
    monkeypatch.setitem(matrix.SELECT_GRANTS, name, frozenset(matrix.SELECT_GRANTS[name]) | {table})
    with pytest.raises(AssertionError):
        script.access_section()


def test_the_build_fails_if_the_sentiment_agent_can_read_ratings(monkeypatch):
    script = _load_script()
    columns = dict(matrix.COLUMN_SELECT_GRANTS["app_sentiment"])
    columns["service_feedback"] = (*columns["service_feedback"], "rating")
    monkeypatch.setitem(matrix.COLUMN_SELECT_GRANTS, "app_sentiment", columns)
    with pytest.raises(AssertionError):
        script.access_section()


# ---------------------------------------------------------------- a changed source is caught


def test_a_changed_source_would_be_caught(tmp_path, monkeypatch):
    """Point the script at a copy of the tree with one result altered: the output must differ."""
    script = _load_script()
    altered = json.loads(text_of(script.BERT_METRICS))
    altered["macro_f1"] = 0.5
    root = tmp_path / "tree"
    sources = {f["source"] for f in FIGURES.values()} | {script.ACCESS_MATRIX}
    for rel in sources:
        target = root / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes((ROOT / rel).read_bytes())
    (root / script.BERT_METRICS).write_text(json.dumps(altered), encoding="utf-8")
    monkeypatch.setattr(script, "ROOT", root)
    assert script.build() != COMMITTED


# ---------------------------------------------------------------- no internal IDs (rule 12)

#: Owner rule, 2026-12-06: no internal ID in any text a public page shows.
INTERNAL_ID = re.compile(r"\b(?:ADR|L|R|F|FR|NFR)-\d|route_v|parse_v|qa_interp")


def _strings(node):
    """Every string in the JSON that the page can show: text, labels, claim and agent names."""
    if isinstance(node, dict):
        for key, value in node.items():
            if key in {"text", "label", "name", "source", "sources"} and isinstance(
                value, (str, list)
            ):
                yield from [value] if isinstance(value, str) else value
            else:
                yield from _strings(value)
    elif isinstance(node, list):
        for value in node:
            yield from _strings(value)


def test_no_internal_id_appears_in_any_text_or_source_path_the_page_shows():
    shown = [s for s in _strings(DOCUMENT) if isinstance(s, str)]
    shown += [t for a in DOCUMENT["access"]["agents"] for t in a["reads_in_full"]]
    shown += [
        c
        for a in DOCUMENT["access"]["agents"]
        for cols in a["reads_by_column"].values()
        for c in cols
    ]
    # `fc_form` is a locator target, not shown: the page shows the plain-words string instead
    shown.remove(FIGURES["fc_form"]["text"])
    assert len(shown) > 100
    for text in shown:
        assert not INTERNAL_ID.search(text), text
    assert not INTERNAL_ID.search(re.sub(r"//.*|/\*.*?\*/", "", PAGE.read_text(encoding="utf-8")))


def test_the_internal_id_pattern_catches_what_it_should():
    for bad in ("ADR-133", "L-114", "R-07", "F-22", "FR-03", "NFR-04", "route_v6", "parse_v2"):
        assert INTERNAL_ID.search(f"see {bad} here"), bad
    for fine in ("Macro F1 score", "bert_v1", "volume_v2", "2026-10-08", "gemini-3.5-flash-lite"):
        assert not INTERNAL_ID.search(fine), fine


def test_the_readme_has_no_internal_id():
    """Owner rule, 2026-12-06, extended to the README on 2026-12-16: it is public-facing, so no
    decision, limitation, risk, finding or requirement number and no prompt name anywhere in its
    text (code blocks, the diagram and link targets included). It links to the documents instead."""
    text = (ROOT / "README.md").read_text(encoding="utf-8")
    assert len(text.splitlines()) > 100
    hits = [m.group(0) for m in INTERNAL_ID.finditer(text)]
    assert not hits, hits
