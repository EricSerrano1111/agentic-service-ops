"""Build web/data/data_models.json: the figures on the /data-and-models/ page, each read from a
committed file.

Data dictionary section 6, rule 12 (the page), built as the results page is (rule 11, and
`scripts/build_results_data.py`). Every figure carries its source path, the source's SHA-256, a
locator and a scope. Nothing here touches the network, a database or a model, and the output is
deterministic (sorted keys, LF line endings).

    python scripts/build_data_models_data.py            # rewrite web/data/data_models.json
    python scripts/build_data_models_data.py --check    # exit 1 if the committed file is stale

A SHA-256 is taken over the file with CRLF turned into LF. For three files that change for other
reasons (`docs/data-dictionary.md`, `packages/schemas/src/schemas/reporting.py` and
`deploy/trigger_full.yaml`) it is taken over the quoted line or lines instead (rule 12), joined
with LF, so an unrelated edit does not break the build.

The access section is not typed in: it is derived from `db_models.access_matrix`, and each of the
three claims the page makes about it is asserted here. The build fails if the matrix stops saying
what a claim says.
"""

from __future__ import annotations

import ast
import datetime as dt
import hashlib
import json
import re
import sys
from decimal import ROUND_HALF_UP, Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "web" / "data" / "data_models.json"
LINE_HASHED = {
    "docs/data-dictionary.md",
    "packages/schemas/src/schemas/reporting.py",
    "deploy/trigger_full.yaml",
}

VALIDATION = "data/generator/validation/2026-10-08/report.json"
PROVENANCE = "data/generator/corpus/provenance.json"
PARAMETERS = "data/generator/parameters.py"
WINDOW_SOURCE = "packages/schemas/src/schemas/reporting.py"
DICTIONARY = "docs/data-dictionary.md"
ACCESS_MATRIX = "packages/db_models/src/db_models/access_matrix.py"
TRIGGER = "deploy/trigger_full.yaml"
BERT_MANIFEST = "ml/sentiment/artifacts/bert_v1.manifest.json"
BERT_METRICS = "evals/results/sentiment/2026-10-01_bert_v1/bert_v1.test.metrics.json"
TFIDF_METRICS = "evals/results/sentiment/2026-10-01_baselines/tfidf_logreg.test.metrics.json"
VOLUME_MANIFEST = "ml/forecast/artifacts/volume_v2.manifest.json"
HOLDOUT = "evals/results/forecast/2026-10-02_holdout/holdout.json"

WINDOW_QUOTES = ["DATASET_WINDOW_START = dt.date(", "DATASET_WINDOW_END = dt.date("]
REALISED_QUOTE = "**Realised (loaded 2026-09-25, seed 20260923):**"
MODEL_QUOTES = [
    "_GEMINI_MODEL_ORCHESTRATOR:",
    "_GEMINI_MODEL_SPECIALIST:",
    "_GEMINI_MODEL_QA:",
]
HOLDOUT_MODEL = "/models/loglinear_robust_v2/total/model/overall"
HOLDOUT_NAIVE = "/models/loglinear_robust_v2/total/baseline/overall"

#: The four runtime agents of the access section, in page order: (key, name, role).
AGENTS = (
    ("reporting", "Reporting agent", "ROLE_REPORTING"),
    ("sentiment", "Sentiment agent", "ROLE_SENTIMENT"),
    ("forecast", "Forecast agent", "ROLE_FORECAST"),
    ("qa", "QA agent", "ROLE_QA"),
)

SLICE_NAMES = {"total": "All service types", "install": "Installs", "repair": "Repairs"}


# ---------------------------------------------------------------------------- reading files


def read_text(path: str) -> str:
    return (ROOT / path).read_bytes().decode("utf-8").replace("\r\n", "\n")


def sha256(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def pointer(document, ptr: str):
    """RFC 6901 for the subset used here: `/a/0/b`."""
    node = document
    for part in ptr.lstrip("/").split("/"):
        node = node[int(part)] if isinstance(node, list) else node[part]
    return node


def quoted_line(text: str, quote: str) -> str:
    lines = [line for line in text.split("\n") if quote in line]
    if len(lines) != 1:
        raise ValueError(f"expected exactly one line containing {quote!r}, found {len(lines)}")
    return lines[0]


def check_index(report: dict, check_id: str) -> int:
    hits = [i for i, c in enumerate(report["checks"]) if c["id"] == check_id]
    if len(hits) != 1:
        raise ValueError(f"expected exactly one check with id {check_id!r}, found {len(hits)}")
    return hits[0]


def python_literal(path: str, cls: str, field: str, key: str):
    """The value of `key` in the dict literal that is the first argument of `V(...)`, the value
    of field `field` of class `cls` in a Python file. Read with `ast`; nothing is imported."""
    tree = ast.parse(read_text(path))
    (klass,) = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls]
    (assign,) = [
        n
        for n in klass.body
        if isinstance(n, ast.AnnAssign) and getattr(n.target, "id", None) == field
    ]
    first = assign.value.args[0]
    (node,) = [v for k, v in zip(first.keys, first.values, strict=True) if k.value == key]
    return ast.literal_eval(node)


# ---------------------------------------------------------------------------- formatting


def num(value, places: int, trim: bool = False) -> str:
    """Half-up to `places`; `trim` drops a zero fraction ("50.0" becomes "50")."""
    text = str((Decimal(str(value))).quantize(Decimal(1).scaleb(-places), rounding=ROUND_HALF_UP))
    return text.rstrip("0").rstrip(".") if trim and "." in text else text


def pct(value, places: int = 1, trim: bool = False) -> str:
    return num(Decimal(str(value)) * 100, places, trim) + "%"


def thousands(n: int) -> str:
    return f"{n:,}"


# ---------------------------------------------------------------------------- entries


def figure(
    group,
    label,
    text,
    source,
    locator,
    located,
    scope,
    role="figure",
    number=None,
    quotes=None,
):
    """One entry. `located` is what the locator finds in `source`; the tests find it again.

    For a source in LINE_HASHED the hash is over the quoted lines (`quotes`), joined with LF."""
    body = read_text(source)
    if source in LINE_HASHED:
        hashed = "line"
        digest = sha256("\n".join(quoted_line(body, q) for q in quotes))
    else:
        hashed, digest = "file", sha256(body)
    entry = {
        "group": group,
        "label": label,
        "text": text,
        "role": role,
        "source": source,
        "sha256": digest,
        "hashed": hashed,
        "locator": locator,
        "located": located,
        "scope": scope,
    }
    if number is not None:
        entry["number"] = number
    return entry


def json_figure(
    group, label, text, source, pointers, scope, role="figure", number=None, extra=None
):
    document = json.loads(read_text(source))
    located = [pointer(document, p) for p in pointers]
    locator = {"kind": "json_pointer", "pointers": pointers, **(extra or {})}
    return figure(group, label, text(located), source, locator, located, scope, role, number)


def check_figure(group, label, report, check_id, fields, text, scope, role):
    """A figure read from one validation check, found by its `id`. The locator records the
    pointers it found (`/checks/<i>/<field>`), and the tests find the check again by id."""
    i = check_index(report, check_id)
    pointers = [f"/checks/{i}/{f}" for f in fields]
    located = [pointer(report, p) for p in pointers]
    locator = {"kind": "json_pointer", "pointers": pointers, "check_id": check_id}
    return figure(group, label, text(located), VALIDATION, locator, located, scope, role)


def literal_figure(group, label, text, cls, field, key, scope="data", role="designed"):
    value = python_literal(PARAMETERS, cls, field, key)
    locator = {"kind": "python_literal", "class": cls, "field": field, "key": key}
    return figure(group, label, text(value), PARAMETERS, locator, [value], scope, role)


def lines_figure(group, label, text, source, quotes, located, scope, role="figure"):
    body = read_text(source)
    for q in quotes:
        quoted_line(body, q)  # exactly one line each, or the build stops
    locator = {"kind": "text_lines", "quotes": quotes}
    return figure(group, label, text, source, locator, located, scope, role, quotes=quotes)


# ---------------------------------------------------------------------------- the access section


def access_section() -> dict:
    """Derived from `db_models.access_matrix` (never typed in), with each claim asserted."""
    sys.path.insert(0, str(ROOT / "packages" / "db_models" / "src"))
    from db_models import access_matrix as m

    agents = []
    for key, name, role_const in AGENTS:
        role = getattr(m, role_const)
        in_full = sorted(m.SELECT_GRANTS.get(role, frozenset()))
        by_column = {
            t: list(cols) for t, cols in sorted(m.COLUMN_SELECT_GRANTS.get(role, {}).items())
        }
        writes = sorted(m.INSERT_GRANTS.get(role, frozenset()))
        assert role not in m.ALL_GRANTS, f"{role} holds ALL on a table"
        assert not set(in_full) & set(by_column), f"{role}: a table is read in full and by column"
        agents.append(
            {
                "key": key,
                "name": name,
                "reads_in_full": in_full,
                "reads_by_column": by_column,
                "writes": writes,
            }
        )

    runtime = [getattr(m, c) for _, _, c in AGENTS]
    claims = []

    # (a) no agent can read the table of customer contacts.
    for role in runtime:
        assert "contacts" not in m.tables_readable_by(role), f"{role} can read contacts"
        assert "contacts" not in m.INSERT_GRANTS.get(role, frozenset())
    claims.append({"id": "contacts", "holds": True, "checked": "the four runtime roles"})

    # (b) the sentiment agent can't read star ratings, the true labels or the generator's settings.
    s = m.ROLE_SENTIMENT
    assert "service_feedback" not in m.SELECT_GRANTS.get(s, frozenset())
    assert "rating" not in m.COLUMN_SELECT_GRANTS[s]["service_feedback"]
    for table in ("sentiment_labels", "generation_parameters"):
        assert table not in m.tables_readable_by(s), f"the sentiment role can read {table}"
    claims.append({"id": "sentiment_answer_key", "holds": True, "checked": "the sentiment role"})

    # (c) QA can't read the true labels or the generator's settings.
    for table in ("sentiment_labels", "generation_parameters"):
        assert table not in m.tables_readable_by(m.ROLE_QA), f"the QA role can read {table}"
    claims.append({"id": "qa_answer_key", "holds": True, "checked": "the QA role"})

    body = read_text(ACCESS_MATRIX)
    return {
        "source": ACCESS_MATRIX,
        "sha256": sha256(body),
        "hashed": "file",
        "locator": {
            "kind": "derived",
            "module": "db_models.access_matrix",
            "reads": [
                "SELECT_GRANTS",
                "COLUMN_SELECT_GRANTS",
                "INSERT_GRANTS",
                "ALL_GRANTS",
                "tables_readable_by",
            ],
        },
        "scope": "access",
        "agents": agents,
        "claims": claims,
    }


# ---------------------------------------------------------------------------- the figures


def build_figures() -> tuple[dict[str, dict], list[dict], list[str]]:
    figs: dict[str, dict] = {}
    report = json.loads(read_text(VALIDATION))

    # -- 1. the data: window and size
    body = read_text(WINDOW_SOURCE)
    start, end = (
        dt.date(
            *(
                int(x)
                for x in re.search(
                    r"dt\.date\((\d+), (\d+), (\d+)\)", quoted_line(body, q)
                ).groups()
            )
        )
        for q in WINDOW_QUOTES
    )
    days = (end - start).days + 1
    assert days % 7 == 0, "the window is not a whole number of weeks"
    weeks = days // 7
    figs["data_window"] = lines_figure(
        "data",
        "Window and size",
        f"{start} to {end}, {thousands(days)} days, {weeks} weeks",
        WINDOW_SOURCE,
        WINDOW_QUOTES,
        [str(start), str(end), days, weeks],
        "data",
    )

    # -- 1. the data: row counts, from the validation report
    for table, label in (
        ("accounts", "Accounts"),
        ("locations", "Locations"),
        ("service_requests", "Service requests"),
        ("archived_requests", "Completed-request archive"),
        ("incidents", "Incidents"),
        ("service_feedback", "Feedback comments"),
        ("sentiment_labels", "True labels (answer key)"),
        ("generation_parameters", "Generator settings (answer key)"),
    ):
        n = report["meta"]["rows"][table]
        figs[f"rows_{table}"] = json_figure(
            "rows",
            label,
            lambda v: thousands(v[0]),
            VALIDATION,
            [f"/meta/rows/{table}"],
            "data",
            number=n,
        )

    # -- 1. the data: four reference tables the report lacks, from the dictionary's "Realised" line
    line = quoted_line(read_text(DICTIONARY), REALISED_QUOTE)
    for key, label, pattern in (
        ("contacts", "Contacts", r"(\d+) contacts"),
        ("technicians", "Technicians", r"(\d+) technicians"),
        ("technician_skills", "Technician skills", r"\((\d+) skill rows\)"),
        ("internal_users", "Internal users", r"(\d+) internal users"),
    ):
        n = int(re.search(pattern, line).group(1))
        figs[f"rows_{key}"] = lines_figure(
            "rows",
            label,
            thousands(n),
            DICTIONARY,
            [REALISED_QUOTE],
            [n],
            "data",
        )
        figs[f"rows_{key}"]["locator"]["count_of"] = pattern
        figs[f"rows_{key}"]["number"] = n

    # -- 1. the data: how it was made
    figs["made_seed"] = json_figure(
        "made", "Random seed", lambda v: str(v[0]), PROVENANCE, ["/master_seed"], "data"
    )
    figs["made_generator"] = json_figure(
        "made", "Comments written by", lambda v: v[0], PROVENANCE, ["/models/generator"], "data"
    )
    figs["made_judge"] = json_figure(
        "made", "Most comments checked by", lambda v: v[0], PROVENANCE, ["/models/judge"], "data"
    )
    figs["made_accepted"] = json_figure(
        "made",
        "Comments accepted",
        lambda v: thousands(v[0]),
        PROVENANCE,
        ["/accepted"],
        "data",
    )
    figs["made_rejected"] = json_figure(
        "made",
        "Comments rejected",
        lambda v: thousands(v[0]),
        PROVENANCE,
        ["/rejected"],
        "data",
    )

    # -- 1. the data: designed against recovered
    def tolerance_designed(check_id, label, text):
        return check_figure(
            "signal", label, report, check_id, ["tolerance"], text, "data", "designed"
        )

    def lead(tolerance: str) -> Decimal:
        return Decimal(re.match(r"([\d.]+)", tolerance).group(1))

    figs["growth_recovered"] = check_figure(
        "signal",
        "Annual growth, recovered",
        report,
        "C-trend",
        ["value"],
        lambda v: pct(v[0]) + " a year",
        "data",
        "recovered",
    )
    figs["growth_designed"] = tolerance_designed(
        "C-trend", "Annual growth, designed", lambda v: pct(lead(v[0]), 0, True) + " a year"
    )
    figs["season_recovered"] = check_figure(
        "signal",
        "Seasonal swing, recovered",
        report,
        "C-season",
        ["value"],
        lambda v: num(v[0], 2),
        "data",
        "recovered",
    )
    figs["season_designed"] = tolerance_designed(
        "C-season", "Seasonal swing, designed", lambda v: num(lead(v[0]), 2)
    )
    figs["noise_recovered"] = check_figure(
        "signal",
        "Weekly noise, recovered",
        report,
        "C-noise",
        ["value"],
        lambda v: pct(v[0]),
        "data",
        "recovered",
    )
    figs["noise_pass"] = check_figure(
        "signal",
        "Weekly noise, pass range",
        report,
        "C-noise",
        ["tolerance"],
        lambda v: " to ".join(pct(x, 0, True) for x in v[0].split("-")),
        "data",
        "pass_mark",
    )
    figs["account_recovered"] = check_figure(
        "signal",
        "Account drop, recovered",
        report,
        "D-account",
        ["value"],
        lambda v: pct(v[0], 0),
        "data",
        "recovered",
    )
    figs["account_designed"] = literal_figure(
        "signal",
        "Account drop, designed",
        lambda v: pct(v, 0, True),
        "Anomalies",
        "volume_drop",
        "drop",
    )
    figs["account_pass"] = check_figure(
        "signal",
        "Account drop, pass mark",
        report,
        "D-account",
        ["tolerance"],
        lambda v: "at least " + pct(re.search(r">= ([\d.]+)", v[0]).group(1), 0, True),
        "data",
        "pass_mark",
    )
    figs["regional_recovered"] = check_figure(
        "signal",
        "Regional drop, recovered",
        report,
        "D-regional",
        ["value"],
        lambda v: num(v[0], 2),
        "data",
        "recovered",
    )
    figs["regional_designed"] = literal_figure(
        "signal",
        "Regional drop, designed",
        lambda v: pct(v, 0, True),
        "Anomalies",
        "regional_drop",
        "drop",
    )
    figs["regional_pass"] = check_figure(
        "signal",
        "Regional drop, pass mark",
        report,
        "D-regional",
        ["tolerance"],
        lambda v: "z of at least " + re.search(r">= ([\d.]+)", v[0]).group(1),
        "data",
        "pass_mark",
    )
    figs["billing_recovered"] = check_figure(
        "signal",
        "Billing surcharge, recovered",
        report,
        "D-billing",
        ["detail/inside", "detail/outside"],
        lambda v: f"{thousands(v[0])} invoices at the surcharge inside the window, {v[1]} outside",
        "data",
        "recovered",
    )
    figs["billing_designed"] = literal_figure(
        "signal",
        "Billing surcharge, designed",
        lambda v: num(v, 2),
        "Anomalies",
        "billing_surcharge",
        "surcharge_rate",
    )
    for label_id, label in (
        ("positive", "Positive"),
        ("neutral", "Neutral"),
        ("negative", "Negative"),
        ("mixed", "Mixed"),
    ):
        cid = f"B-sent-{label_id}"
        figs[f"mix_{label_id}_recovered"] = check_figure(
            "signal",
            f"{label} comments, recovered",
            report,
            cid,
            ["value"],
            lambda v: pct(v[0]),
            "data",
            "recovered",
        )
        figs[f"mix_{label_id}_designed"] = tolerance_designed(
            cid, f"{label} comments, designed", lambda v: pct(lead(v[0]), 0, True)
        )
        figs[f"mix_{label_id}_pass"] = check_figure(
            "signal",
            f"{label} comments, pass mark",
            report,
            cid,
            ["tolerance"],
            lambda v: "within " + re.search(r"± ([\d.]+) pp", v[0]).group(1) + " points",
            "data",
            "pass_mark",
        )

    signals = []
    for sid, label, parts in (
        ("growth", "Annual growth", ("growth_recovered", "growth_designed", None)),
        ("season", "Seasonal swing, peak to trough", ("season_recovered", "season_designed", None)),
        ("noise", "Weekly noise", ("noise_recovered", None, "noise_pass")),
        (
            "account",
            "Largest account's drop",
            ("account_recovered", "account_designed", "account_pass"),
        ),
        (
            "regional",
            "Largest region's drop",
            ("regional_recovered", "regional_designed", "regional_pass"),
        ),
        ("billing", "Billing surcharge", ("billing_recovered", "billing_designed", None)),
        *(
            (
                f"mix_{k}",
                f"Share of {k} comments",
                (f"mix_{k}_recovered", f"mix_{k}_designed", f"mix_{k}_pass"),
            )
            for k in ("positive", "neutral", "negative", "mixed")
        ),
    ):
        recovered, designed, passed = parts
        used = [p for p in parts if p]
        signals.append(
            {
                "id": sid,
                "label": label,
                "recovered": recovered,
                "designed": designed,
                "pass_mark": passed,
                "sources": sorted({figs[p]["source"] for p in used}),
            }
        )

    # -- 3. the models: the language model, from the deploy configuration
    trigger = read_text(TRIGGER)
    names = [quoted_line(trigger, q).split(":", 1)[1].strip() for q in MODEL_QUOTES]
    assert len(set(names)) == 1, f"the three roles do not share one model: {names}"
    figs["lm_name"] = lines_figure(
        "language_model",
        "Language model",
        names[0],
        TRIGGER,
        MODEL_QUOTES,
        names,
        "deployed",
    )

    # -- 3. the models: the sentiment classifier
    figs["clf_name"] = json_figure(
        "classifier", "Model", lambda v: v[0], BERT_MANIFEST, ["/model_id"], "classifier"
    )
    n_test = json.loads(read_text(BERT_METRICS))["n"]
    assert json.loads(read_text(TFIDF_METRICS))["n"] == n_test, "the baseline used another test set"
    figs["clf_test_n"] = json_figure(
        "classifier",
        "Held-out test comments",
        lambda v: thousands(v[0]),
        BERT_METRICS,
        ["/n"],
        "classifier",
        number=n_test,
    )
    figs["clf_macro_f1"] = json_figure(
        "classifier",
        "Macro F1 score",
        lambda v: num(v[0], 4),
        BERT_METRICS,
        ["/macro_f1"],
        "classifier",
    )
    figs["clf_baseline_f1"] = json_figure(
        "classifier",
        "Macro F1 score, simple baseline (TF-IDF and logistic regression)",
        lambda v: num(v[0], 4),
        TFIDF_METRICS,
        ["/macro_f1"],
        "classifier",
    )
    figs["clf_calibration"] = json_figure(
        "classifier",
        "Calibration error (temperature scaling)",
        lambda v: f"{num(v[0], 4)} before, {num(v[1], 4)} after",
        BERT_METRICS,
        ["/calibration/ece_raw", "/calibration/ece_calibrated"],
        "classifier",
    )
    figs["clf_threshold"] = json_figure(
        "classifier",
        "Review threshold",
        lambda v: num(v[0], 4),
        BERT_MANIFEST,
        ["/calibration/threshold"],
        "classifier",
    )
    figs["clf_flagged"] = json_figure(
        "classifier",
        "Flagged for human review",
        lambda v: f"{pct(v[0])} of the test comments ({v[1]} of {thousands(v[2])})",
        BERT_METRICS,
        ["/calibration/flag_rate", "/calibration/n_flagged", "/n"],
        "classifier",
    )
    figs["clf_accuracy_unflagged"] = json_figure(
        "classifier",
        "Accuracy on the unflagged comments",
        lambda v: pct(v[0], 1, True),
        BERT_METRICS,
        ["/calibration/accuracy_unflagged"],
        "classifier",
    )
    figs["clf_accuracy_flagged"] = json_figure(
        "classifier",
        "Accuracy on the flagged comments",
        lambda v: pct(v[0], 1, True),
        BERT_METRICS,
        ["/calibration/accuracy_flagged"],
        "classifier",
    )

    # -- 3. the models: the volume forecast
    manifest = json.loads(read_text(VOLUME_MANIFEST))
    form = manifest["model"]["form"]
    for phrase in ("log weekly count", "linear trend", "sine/cosine", "year-end", "robust refit"):
        assert phrase in form, f"the forecast's form no longer says {phrase!r}"
    figs["fc_form"] = json_figure(
        "forecast", "Form", lambda v: v[0], VOLUME_MANIFEST, ["/model/form"], "forecast"
    )
    figs["fc_error"] = json_figure(
        "forecast",
        "Holdout error (MAPE), volume forecast",
        lambda v: num(v[0], 1) + "%",
        HOLDOUT,
        [HOLDOUT_MODEL + "/mape"],
        "forecast",
    )
    figs["fc_baseline_error"] = json_figure(
        "forecast",
        "Holdout error (MAPE), seasonal naive",
        lambda v: num(v[0], 1) + "%",
        HOLDOUT,
        [HOLDOUT_NAIVE + "/mape"],
        "forecast",
    )
    n_weeks = pointer(json.loads(read_text(HOLDOUT)), HOLDOUT_MODEL + "/n")
    assert pointer(json.loads(read_text(HOLDOUT)), HOLDOUT_NAIVE + "/n") == n_weeks
    figs["fc_weeks"] = json_figure(
        "forecast",
        "Weeks held out",
        lambda v: str(v[0]),
        HOLDOUT,
        [HOLDOUT_MODEL + "/n"],
        "forecast",
        number=n_weeks,
    )
    figs["fc_ceiling"] = json_figure(
        "forecast",
        "Largest holdout error at which a forecast is shown",
        lambda v: num(v[0], 0) + "%",
        VOLUME_MANIFEST,
        ["/serving/ceiling_mape"],
        "forecast",
    )
    bands = [
        (s, b, v)
        for s, by_band in manifest["serving"]["slices"].items()
        for b, v in by_band.items()
    ]
    served = [(s, b, v) for s, b, v in bands if v["served"]]
    figs["fc_served"] = figure(
        "forecast",
        "Type-and-horizon combinations served",
        f"{len(served)} of {len(bands)}",
        VOLUME_MANIFEST,
        {"kind": "json_count", "container": "/serving/slices", "field": "served", "equals": True},
        [len(served), len(bands)],
        "forecast",
        number=len(served),
    )
    served_ids = []
    for s, b, _v in served:
        fid = f"fc_served_{s}_{b.replace('-', '_')}"
        lo, _, hi = b.partition("-")
        figs[fid] = json_figure(
            "forecast",
            f"{SLICE_NAMES[s]}, {lo} to {hi} weeks ahead",
            lambda x: num(x[1], 1) + "% error shown",
            VOLUME_MANIFEST,
            [f"/serving/slices/{s}/{b}/served", f"/serving/slices/{s}/{b}/shown_error"],
            "forecast",
        )
        served_ids.append(fid)
    return figs, signals, served_ids


def build() -> str:
    figures, signals, served = build_figures()
    document = {
        "note": (
            "Generated by scripts/build_data_models_data.py (data dictionary section 6, rule 12)."
        ),
        "figures": figures,
        "signals": signals,
        "served": served,
        "access": access_section(),
    }
    return json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False) + "\n"


def main(argv: list[str]) -> int:
    text = build()
    if argv[1:] == ["--check"]:
        current = OUT.read_bytes().decode("utf-8").replace("\r\n", "\n") if OUT.exists() else ""
        if current != text:
            print(f"{OUT.relative_to(ROOT)} is stale: run scripts/build_data_models_data.py")
            return 1
        print("data_models.json is current")
        return 0
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_bytes(text.encode("utf-8"))
    print(f"wrote {OUT.relative_to(ROOT)}: {len(json.loads(text)['figures'])} figures")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
