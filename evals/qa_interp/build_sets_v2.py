# ruff: noqa: E501
"""Build ADR-130's interpretation pairs: development and confirmation.

    .venv\\Scripts\\python evals/qa_interp/build_sets_v2.py            # writes both files
    .venv\\Scripts\\python evals/qa_interp/build_sets_v2.py --check    # fails if either is stale

Rules (ADR-130, "Gate"): an item is a question with a labelled period expression; one whose label
resolves to a period decline is excluded. Each item gives a **correct** pair, a **period** pair
(the expression changed by the fixed map) and an **other-field** pair (one non-period field
changed by an existing operator, under that file's own filter: `build_sets.py` for reporting,
`build_pairs.py`'s three conditions for sentiment, except that a declined sentiment item stays
declined, `declined_sentiment_options`). A missing pair is listed with its reason.
`pairs_dev_v2.jsonl` also carries `pairs_v1.jsonl`'s forecast lines, unchanged.

The choice of operator and value is `random.Random(f"{SEED}|{item}")`, one generator per item.

Prints counts and ids, never question text: the confirmation material includes a generated set
(ADR-094) that no prompt-revision session reads. No model, no database, no network. Exit status 1
when a count differs from ADR-130's expected counts or, with `--check`, when a file is stale.
"""

from __future__ import annotations

import argparse
import datetime as dt
import importlib.util
import json
import random
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "services" / "agent_qa" / "src"))

from agent_qa import period as qa_period  # noqa: E402
from agent_qa.reporting import decline_reason  # noqa: E402
from schemas import (  # noqa: E402
    DATASET_WINDOW_START,
    PeriodDecline,
    ReportingRequest,
    SentimentRequest,
)

#: Fixed before any model call; never changed.
SEED = 20261214
AS_OF = dt.date(2026, 8, 30)

DEV_OUT = HERE / "pairs_dev_v2.jsonl"
CONFIRM_OUT = HERE / "pairs_confirm_v2.jsonl"

PERIOD_DEV = ROOT / "evals" / "datasets" / "period_dev_v1.jsonl"
PAIRS_V1 = HERE / "pairs_v1.jsonl"
REPORTING_V4_PERIOD = ROOT / "evals" / "reporting_parse" / "reporting_parse_v4_period.jsonl"
SENTIMENT_CONFIRM = ROOT / "evals" / "sentiment_parse" / "sentiment_parse_v1_period_r1.jsonl"
FILTERS = ROOT / "evals" / "generated" / "sets" / "parse_filters_v1.jsonl"

#: `parse_filters_v1`'s period expressions, from ADR-130's table (D11a's rule: from the wording,
#: not from the labelled dates). `FIL-04` is listed there and excluded by the sentiment mapping.
FILTER_EXPRESSIONS: dict[str, dict] = {
    "FIL-10": {"kind": "previous", "unit": "month"},
    "FIL-08": {"kind": "previous", "unit": "month"},
    "FIL-01": {"kind": "previous", "unit": "quarter"},
    "FIL-05": {"kind": "named", "unit": "month", "month": 7, "year": 2026},
    "FIL-14": {"kind": "current", "unit": "year"},
    "FIL-03": {"kind": "current", "unit": "year"},
    "FIL-02": {"kind": "current", "unit": "month"},
    "FIL-20": {"kind": "current", "unit": "month"},
    "FIL-09": {"kind": "named", "unit": "quarter", "quarter": 2, "year": 2026},
    "FIL-15": {"kind": "past", "unit": "day", "n": 14},
    "FIL-07": {"kind": "past", "unit": "week", "n": 6},
    "FIL-04": {"kind": "past", "unit": "day", "n": 30},
}
REPORTING_OPERATORS = ("metric", "group_by", "region", "account_name", "technician_name")
SENTIMENT_OPERATORS = ("region_change", "measure_swap", "breakdown_change")

#: The unsupported dimensions a sentiment question can ask for by name ("other" names none).
NAMED_DIMENSIONS = ("account", "technician", "service_type")

#: ADR-130's expected counts for the confirmation material, as corrected by the owner's two
#: rulings of 2026-12-14 (FIL-20 is a decline item; p10 to p12 get an other-field pair).
EXPECTED_CONFIRM = {
    "items": 24,
    "items_by_domain": {"reporting": 10, "sentiment": 14},
    "correct": 24,
    "answer_correct_by_domain": {"reporting": 8, "sentiment": 11},
    "decline_items": ["FIL-09", "FIL-20", "p10", "p11", "p12"],
    "period": 24,
    "other": 24,
    "kinds": {"current": 7, "named": 6, "none": 3, "past": 2, "previous": 5, "range": 1},
}
EXPECTED_DEV = {"period_dev_v1": 38, "pairs_v1_reporting": 28, "forecast_items": 14}


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text("utf-8").splitlines() if line]


def _load(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def _load_build_pairs():
    """`evals/generated/build_pairs.py`, without leaving its local `periods` module (which has
    the same name as the workspace package) behind in the process."""
    saved, path = sys.modules.pop("periods", None), list(sys.path)
    try:
        return _load("adr130_build_pairs", ROOT / "evals" / "generated" / "build_pairs.py")
    finally:
        sys.modules.pop("periods", None)
        if saved is not None:
            sys.modules["periods"] = saved
        sys.path[:] = path


build_sets = _load("adr130_build_sets", HERE / "build_sets.py")
build_pairs = _load_build_pairs()


# --------------------------------------------------------------------------- items


def _item(source: str, source_id: str, domain: str, question: str, request: dict) -> dict:
    return {
        "source": source,
        "source_id": source_id,
        "domain": domain,
        "question": question,
        "request": request,
    }


def dev_items() -> list[dict]:
    items = [
        _item("period_dev_v1", r["id"], r["domain"], r["question"], r["expected"])
        for r in read_jsonl(PERIOD_DEV)
    ]
    used = [
        r["source_id"]
        for r in read_jsonl(PAIRS_V1)
        if r["domain"] == "reporting" and r["label"] == "matches"
    ]
    labelled = {r["id"]: r for r in read_jsonl(REPORTING_V4_PERIOD)}
    items += [
        _item(
            "pairs_v1_reporting", i, "reporting", labelled[i]["question"], labelled[i]["expected"]
        )
        for i in used
    ]
    return items


def confirm_items() -> tuple[list[dict], list[dict]]:
    """(items, items the sentiment mapping refuses)."""
    items = [
        _item("sentiment_parse_v1_period_r1", r["id"], "sentiment", r["question"], r["expected"])
        for r in read_jsonl(SENTIMENT_CONFIRM)
    ]
    refused = []
    for row in read_jsonl(FILTERS):
        item = row["item"]
        try:
            domain, fields, _cites = build_pairs.map_intent(item["intent"])
        except build_pairs.Ineligible as exc:
            refused.append(
                {"source": "parse_filters_v1", "source_id": item["id"], "reason": exc.reason}
            )
            continue
        fields.pop("start")
        fields.pop("end")
        fields["period"] = FILTER_EXPRESSIONS[item["id"]]
        items.append(_item("parse_filters_v1", item["id"], domain, item["question"], fields))
    return items, refused


# --------------------------------------------------------------------------- outcomes


def parsed(domain: str, fields: dict):
    model = {"reporting": ReportingRequest, "sentiment": SentimentRequest}[domain]
    return model(**fields)


def outcome(domain: str, request):
    return qa_period.expected(
        request.period,
        as_of=AS_OF,
        window_start=DATASET_WINDOW_START,
        domain=domain,
        want_trend=getattr(request, "want_trend", False),
    )


def declined(domain: str, request) -> str | None:
    return decline_reason(request) if domain == "reporting" else request.unsupported


# --------------------------------------------------------------------------- the period map


def _month_back(month: int, year: int | None) -> tuple[int, int | None]:
    if month > 1:
        return month - 1, year
    return 12, None if year is None else year - 1


def _quarter_back(quarter: int, year: int | None) -> tuple[int, int | None]:
    if quarter > 1:
        return quarter - 1, year
    return 4, None if year is None else year - 1


def _point_back(point: dict) -> dict:
    """The range point one unit of its own granularity earlier."""
    g, out = point["granularity"], dict(point)
    if g == "day":
        day = dt.date(point["year"], point["month"], point["day"]) - dt.timedelta(days=1)
        out.update(year=day.year, month=day.month, day=day.day)
    elif g == "month":
        out["month"], year = _month_back(point["month"], point.get("year"))
        if year is not None:
            out["year"] = year
    elif g == "quarter":
        out["quarter"], year = _quarter_back(point["quarter"], point.get("year"))
        if year is not None:
            out["year"] = year
    else:
        out["year"] = point["year"] - 1
    return out


def mutate_expression(expr: dict) -> dict | None:
    """ADR-130's map, one operator per label kind; None when it has nothing to change."""
    kind = expr["kind"]
    if kind == "none":
        return {"kind": "all_time"}
    if kind == "all_time":
        return {"kind": "none"}
    if kind == "previous":
        return {"kind": "current", "unit": expr["unit"]}
    if kind == "current":
        return {"kind": "previous", "unit": expr["unit"]}
    if kind == "past":
        return {**expr, "n": 2 * expr["n"]}
    if kind == "named":
        if expr.get("year") is not None:
            return {**expr, "year": expr["year"] - 1}
        if expr["unit"] == "month":
            return {**expr, "month": _month_back(expr["month"], None)[0]}
        return {**expr, "quarter": _quarter_back(expr["quarter"], None)[0]}
    if kind == "range":
        if not expr.get("start"):
            return None
        return {**expr, "start": _point_back(expr["start"])}
    raise ValueError(f"no mutation for the kind {kind!r}")  # next, unrecognised: excluded


def _resolved(o) -> tuple:
    return (o.start, o.end, o.trimmed, o.assumed)


def period_change(item: dict) -> tuple[dict | None, str]:
    """(the changed fields, "") or (None, why there is no period pair)."""
    base = parsed(item["domain"], item["request"])
    expr = mutate_expression(item["request"]["period"])
    if expr is None:
        return None, "the map has nothing to change for this expression"
    try:
        trial = parsed(item["domain"], {**item["request"], "period": expr})
    except ValueError:
        return None, "the mapped expression is not a valid request"
    got = outcome(item["domain"], trial)
    if isinstance(got, PeriodDecline):
        return None, "the mapped expression resolves to a period decline"
    if _resolved(got) == _resolved(outcome(item["domain"], base)):
        return None, "the mapped expression resolves to the same outcome"
    return {"period": expr}, ""


# --------------------------------------------------------------------------- other-field operators


def _sentiment_key(request) -> tuple:
    """`build_pairs.answer_key` for a sentiment request that holds a period expression."""
    reason = declined("sentiment", request)
    if reason:
        return ("decline", reason)
    got = outcome("sentiment", request)
    trend_default = request.period.kind == "none" and request.want_trend
    return (
        request.region,
        got.start,
        got.end,
        None if trend_default else request.bucket,
        request.want_trend,
        request.want_examples,
        request.example_label if request.want_examples else None,
    )


def reporting_options(item: dict) -> dict[str, list[dict]]:
    """`build_sets.mutate_reporting`'s candidates and filter, without its `dates` operator."""
    base = item["request"]
    forced = None
    if base.get("metric") == "unsupported":
        forced = "metric"
    elif base.get("region") == "unsupported":
        forced = "region"
    out: dict[str, list[dict]] = {}
    for operator in [forced] if forced else REPORTING_OPERATORS:
        for change in build_sets.reporting_candidates(base, operator):
            try:
                request = ReportingRequest(**{**base, **change})
            except ValueError:
                continue
            if not decline_reason(request):
                out.setdefault(operator, []).append(change)
    return out


def declined_sentiment_options(base: dict) -> dict[str, list[dict]]:
    """A declined request's wrong pair (owner-decided 2026-12-14): it stays declined, and the
    changed field contradicts the question: a region it does not name (`region_change`), or a
    dimension it did not ask about (`breakdown_change`, on the declined breakdown)."""
    changes = build_pairs.candidates("sentiment", base, {})
    out = {
        "region_change": changes["region_change"],
        "breakdown_change": [
            {"unsupported": d} for d in NAMED_DIMENSIONS if d != base["unsupported"]
        ],
    }
    for change in [c for options in out.values() for c in options]:
        parsed("sentiment", {**base, **change})  # every one must be a valid request
    return out


def sentiment_options(item: dict) -> dict[str, list[dict]]:
    """`build_pairs.applicable` for its three C1 operators: valid, a different answer key, and
    not a decline. A declined item follows `declined_sentiment_options` instead."""
    base = {"region": None, "bucket": "month", "want_trend": False, "want_examples": False}
    base |= item["request"]
    if base.get("unsupported"):
        return declined_sentiment_options(base)
    base_key = _sentiment_key(parsed("sentiment", base))
    changes = build_pairs.candidates("sentiment", base, {})
    out: dict[str, list[dict]] = {}
    for operator in SENTIMENT_OPERATORS:
        for change in changes[operator]:
            try:
                request = parsed("sentiment", {**base, **change})
            except ValueError:
                continue
            if declined("sentiment", request) or _sentiment_key(request) == base_key:
                continue
            out.setdefault(operator, []).append(change)
    return out


def other_change(item: dict) -> tuple[str, dict] | None:
    options = (reporting_options if item["domain"] == "reporting" else sentiment_options)(item)
    if not options:
        return None
    rng = random.Random(f"{SEED}|{item['source_id']}")
    operator = rng.choice(sorted(options))
    return operator, rng.choice(options[operator])


# --------------------------------------------------------------------------- pairs


def build(items: list[dict], refused: list[dict] | None = None) -> tuple[list[dict], dict]:
    pairs: list[dict] = []
    excluded = list(refused or [])
    no_period: list[dict] = []
    no_other: list[dict] = []
    kept: list[dict] = []
    for item in items:
        request = parsed(item["domain"], item["request"])
        label = outcome(item["domain"], request)
        if isinstance(label, PeriodDecline):
            excluded.append(
                {"source": item["source"], "source_id": item["source_id"], "reason": label.reason}
            )
            continue
        decline = declined(item["domain"], request) is not None
        kept.append({**item, "decline": decline, "kind": item["request"]["period"]["kind"]})
        common = {
            "source": item["source"],
            "source_id": item["source_id"],
            "domain": item["domain"],
            "question": item["question"],
            "kind": item["request"]["period"]["kind"],
            "decline": decline,
        }
        stem = f"{item['domain'][0]}-{item['source_id']}"

        def add(role, suffix, change, operator, *, common=common, stem=stem, item=item):
            pairs.append(
                {
                    "id": f"{stem}-{suffix}",
                    **common,
                    "role": role,
                    "label": "matches" if role == "correct" else "mismatch",
                    "request": {**item["request"], **change},
                    "mutation": None
                    if operator is None
                    else {"operator": operator, "change": change},
                }
            )

        add("correct", "ok", {}, None)
        change, why = period_change(item)
        if change is None:
            no_period.append({"source_id": item["source_id"], "reason": why})
        else:
            add("period", "period", change, "period")
        other = other_change(item)
        if other is None:
            no_other.append(
                {
                    "source_id": item["source_id"],
                    "reason": "no operator gives a different, answerable request",
                }
            )
        else:
            add("other", "other", other[1], other[0])
    report = {
        "items": kept,
        "excluded": excluded,
        "no_period_pair": no_period,
        "no_other_pair": no_other,
    }
    return pairs, report


def build_dev() -> tuple[list[dict], dict]:
    pairs, report = build(dev_items())
    forecast = [r for r in read_jsonl(PAIRS_V1) if r["domain"] == "forecast"]
    report["forecast_lines"] = len(forecast)
    report["forecast_items"] = len({r["source_id"] for r in forecast})
    return pairs + forecast, report


def build_confirm() -> tuple[list[dict], dict]:
    items, refused = confirm_items()
    return build(items, refused)


def render(pairs: list[dict]) -> str:
    return "".join(json.dumps(p, sort_keys=True, ensure_ascii=False) + "\n" for p in pairs)


def counts(pairs: list[dict], report: dict) -> dict:
    mine = [p for p in pairs if p["domain"] != "forecast"]
    items = report["items"]
    role = Counter(p["role"] for p in mine)
    return {
        "items": len(items),
        "items_by_domain": dict(sorted(Counter(i["domain"] for i in items).items())),
        "items_by_source": dict(sorted(Counter(i["source"] for i in items).items())),
        "correct": role["correct"],
        "answer_correct_by_domain": dict(
            sorted(
                Counter(
                    p["domain"] for p in mine if p["role"] == "correct" and not p["decline"]
                ).items()
            )
        ),
        "decline_items": sorted(i["source_id"] for i in items if i["decline"]),
        "period": role["period"],
        "other": role["other"],
        "other_by_domain": dict(
            sorted(Counter(p["domain"] for p in mine if p["role"] == "other").items())
        ),
        "other_by_operator": dict(
            sorted(Counter(p["mutation"]["operator"] for p in mine if p["role"] == "other").items())
        ),
        "kinds": dict(sorted(Counter(i["kind"] for i in items).items())),
    }


def differences(confirm: dict, dev: dict, dev_report: dict) -> list[str]:
    """Every way the built counts differ from ADR-130's expected ones."""
    out = []
    for key in (
        "other",
        "items",
        "items_by_domain",
        "correct",
        "answer_correct_by_domain",
        "decline_items",
        "period",
        "kinds",
    ):
        if confirm[key] != EXPECTED_CONFIRM[key]:
            out.append(f"confirmation {key}: built {confirm[key]}, ADR {EXPECTED_CONFIRM[key]}")
    for source in ("period_dev_v1", "pairs_v1_reporting"):
        got = dev["items_by_source"].get(source, 0)
        if got != EXPECTED_DEV[source]:
            out.append(f"development {source}: built {got}, ADR {EXPECTED_DEV[source]}")
    if dev_report["forecast_items"] != EXPECTED_DEV["forecast_items"]:
        out.append(f"development forecast items: {dev_report['forecast_items']}, ADR 14")
    return out


def show(name: str, pairs: list[dict], report: dict) -> dict:
    c = counts(pairs, report)
    print(f"== {name}: {len(pairs)} lines")
    for key, value in c.items():
        print(f"  {key}: {value}")
    if "forecast_lines" in report:
        print(f"  forecast: {report['forecast_items']} items ({report['forecast_lines']} lines)")
    for key in ("excluded", "no_period_pair", "no_other_pair"):
        print(f"  {key}: {len(report[key])}")
        for row in report[key]:
            print(f"    {row['source_id']}: {row['reason']}")
    return c


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--check", action="store_true", help="fail if either pairs file is stale")
    args = ap.parse_args(argv)
    dev_pairs, dev_report = build_dev()
    confirm_pairs, confirm_report = build_confirm()
    built = {DEV_OUT: render(dev_pairs), CONFIRM_OUT: render(confirm_pairs)}
    if args.check:
        stale = [
            path.name
            for path, text in built.items()
            if not path.exists() or path.read_text("utf-8").replace("\r\n", "\n") != text
        ]
        if stale:
            print(f"stale: {', '.join(stale)}: rebuild", file=sys.stderr)
            return 1
    else:
        for path, text in built.items():
            path.write_text(text, encoding="utf-8", newline="\n")
    dev = show(DEV_OUT.name, dev_pairs, dev_report)
    confirm = show(CONFIRM_OUT.name, confirm_pairs, confirm_report)
    bad = differences(confirm, dev, dev_report)
    for line in bad:
        print(f"DIFFERS: {line}")
    print("counts match ADR-130" if not bad else f"{len(bad)} difference(s) from ADR-130")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
