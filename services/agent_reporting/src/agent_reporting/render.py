"""Template-rendered answers, one template per metric. No model writes prose around the
figures (ADR-046). Every answer states the as-of date and the range (ADR-050); every
rate is shown with the counts behind it (ADR-033); grouped answers rank the worst
`TEXT_GROUPS` groups that have enough cases, with the full list in the data part.

ADR-073: incident counts by breakdown list the highest counts; incident types show as
display labels; a single technician's
figure says how many cases it rests on, and flags fewer than the group minimum as too
few to compare reliably; repeat-visit drivers open with the repeat count and rate and
the fact that every repeat is recorded through a repeat-visit-required incident, then
say which groups stand out (or that none does), worst first.

ADR-086: a region and/or account filter is stated in the text ("For the west region, ...", "for
Bluewater Energy Inc. in the west region"), a filtered rate states the cases it rests on, and
fewer than the group minimum is flagged as too few to compare reliably, as for a technician.
"""

from __future__ import annotations

from decimal import Decimal

from periods import trim_sentence
from schemas import (
    DATASET_WINDOW_START,
    MIN_GROUP_JOBS,
    UNATTRIBUTED,
    GroupRate,
    IncidentRateResult,
    IncidentSummary,
    RepeatDriversResult,
    RepeatGroup,
    ReportingAnswer,
    SlaComplianceResult,
)

TEXT_GROUPS = 5
#: Groups with fewer cases than this are left out of the ranked text (not the data).
#: Configurable per deployment: REPORTING_MIN_GROUP_DENOMINATOR.
DEFAULT_MIN_GROUP_DENOMINATOR = 20

_DIMENSION = {
    "account": "account",
    "region": "region",
    "service_type": "service type",
    "technician": "technician",
    "incident_type": "incident type",
    "severity": "severity",
}
COHERENCE = (
    "Every repeat visit is recorded through a repeat-visit-required incident on the original job."
)
TOO_FEW = "too few to compare reliably"


#: Display labels for incident types; a unit test holds the keys to `db_models.IncidentType`.
INCIDENT_TYPE_LABELS = {
    "missed_sla": "missed SLA",
    "wrong_dispatch_info": "wrong dispatch info",
    "repeat_visit_required": "repeat visit required",
    "technician_conduct": "technician conduct",
    "equipment_damage": "equipment damage",
    "billing_dispute": "billing dispute",
    "other": "other",
}


def _label(group: str, group_by: str | None) -> str:
    """Vocabulary values as display labels ("missed_sla" -> "missed SLA")."""
    if group_by == "incident_type":
        return INCIDENT_TYPE_LABELS.get(group, group.replace("_", " "))
    return group.replace("_", " ") if group_by == "severity" else group


def _plural(n: int, word: str) -> str:
    return f"{n:,} {word}" + ("" if n == 1 else "s")


def _s(n: int) -> str:
    """ "s" for every count but 1 (data dictionary section 6, "Answer text", note of 2026-12-15)."""
    return "" if n == 1 else "s"


def _span(start, end) -> str:
    return f"from {start.isoformat()} to {end.isoformat()} (inclusive, UTC)"


def _percent(rate: str) -> str:
    """A 4-place fraction as a 2-place percentage, exactly: "0.8881" -> "88.81%"."""
    return f"{Decimal(rate) * 100:.2f}%"


def render_incident_summary(summary: IncidentSummary) -> str:
    s = summary.by_severity
    whose = ""
    if summary.technician_name is not None:
        # No denominator: the count attributed to the technician is the whole answer.
        whose = f" attributed to {summary.technician_name}"
    if summary.account_name is not None:
        whose += f" for {summary.account_name}"
    if summary.region is not None:
        whose += f" in the {summary.region} region"
    text = (
        f"{_plural(summary.incident_count, 'incident')}{whose} reported "
        f"{_span(summary.start, summary.end)}: "
        f"{s.high:,} high, {s.medium:,} medium, {s.low:,} low severity."
    )
    if summary.groups is not None:
        text += _count_groups(summary)
    return text


def _count_groups(summary: IncidentSummary) -> str:
    dimension = _DIMENSION[summary.group_by]
    shown = summary.groups[:TEXT_GROUPS]
    listed = "; ".join(f"{_label(g.group, summary.group_by)} {g.count:,}" for g in shown)
    text = f" By {dimension}, highest first: {listed}."
    rest = summary.group_count - len(shown)
    if rest > 0:
        text += f" {rest} more {dimension} group{' is' if rest == 1 else 's are'} in the data."
    if summary.truncated:
        text += (
            f" {summary.group_count} groups in total; the top {len(summary.groups)} are in "
            "the data, so their counts don't sum to the total."
        )
    if summary.group_by == "technician" and any(g.group == UNATTRIBUTED for g in summary.groups):
        text += " Incidents attributed to no technician are counted as unattributed."
    return text


# --------------------------------------------------------------------------- per metric


def _incident_rate_overall(r: IncidentRateResult) -> str:
    if r.rate is None:
        return (
            f"No requests were completed {_span(r.start, r.end)}, so there is no incident "
            f"rate ({_plural(r.numerator, 'incident')} reported)."
        )
    return (
        f"{r.rate} incidents per 100 completed requests {_span(r.start, r.end)}: "
        f"{_plural(r.numerator, 'incident')} over "
        f"{_plural(r.denominator, 'completed request')}."
    )


def _incident_rate_group(g: GroupRate) -> str:
    if g.rate is None:
        return f"{g.group}: no completed jobs ({_plural(g.numerator, 'incident')})"
    counts = f"{_plural(g.numerator, 'incident')} / {_plural(g.denominator, 'completed job')}"
    return f"{g.group} {g.rate} per 100 ({counts})"


def _share_overall(r, what: str, over: tuple[str, str], success: tuple[str, str], none: str) -> str:
    """`over` and `success` are (plural, singular): the singular goes with a denominator of 1."""
    if r.rate is None:
        return f"{none} {_span(r.start, r.end)}, so there is no {what} figure."
    i = 1 if r.denominator == 1 else 0
    return (
        f"{what[0].upper()}{what[1:]} was {_percent(r.rate)} {_span(r.start, r.end)}: "
        f"{r.numerator:,} of {r.denominator:,} {over[i]} {success[i]}."
    )


def _share_group(g: GroupRate) -> str:
    if g.rate is None:
        return f"{g.group}: no qualifying requests"
    return f"{g.group} {_percent(g.rate)} ({g.numerator:,} of {g.denominator:,})"


def _overall(figures) -> str:
    if isinstance(figures, IncidentRateResult):
        return _incident_rate_overall(figures)
    if isinstance(figures, SlaComplianceResult):
        return _share_overall(
            figures,
            "SLA compliance",
            ("dispatched requests", "dispatched request"),
            ("were completed within their SLA window", "was completed within its SLA window"),
            "No dispatched requests were completed",
        )
    return _share_overall(
        figures,
        "first-time fix rate",
        ("completed requests", "completed request"),
        ("needed no return visit", "needed no return visit"),
        "No requests were completed",
    )


def _groups(figures, min_denominator: int) -> str:
    """Rank the worst groups with enough cases; say how many were left out.

    A presentation rule, not a metric definition: a group with fewer than
    `min_denominator` cases (completed jobs, dispatched requests) can top the ranking
    on one incident. It is left out of the text only; the data part keeps every group
    the tool returned, with its counts.
    """
    dimension = _DIMENSION[figures.group_by]
    eligible = [g for g in figures.groups if g.denominator >= min_denominator]
    left_out = len(figures.groups) - len(eligible)
    fmt = _incident_rate_group if isinstance(figures, IncidentRateResult) else _share_group
    if eligible:
        listed = "; ".join(fmt(g) for g in eligible[:TEXT_GROUPS])
        text = f" By {dimension}, worst first: {listed}."
    else:
        text = (
            f" By {dimension}: no {dimension} has at least {min_denominator} "
            f"case{_s(min_denominator)} to rank."
        )
    if left_out:
        noun = dimension if left_out == 1 else f"{dimension}s"
        text += (
            f" {left_out} {noun} left out of the ranking for fewer than {min_denominator} "
            f"case{_s(min_denominator)}; {'it is' if left_out == 1 else 'all are'} in the data."
        )
    if figures.truncated:
        text += (
            f" {figures.group_count} {dimension}s in total; the worst "
            f"{len(figures.groups)} are in the data."
        )
    if isinstance(figures, IncidentRateResult) and figures.group_by == "technician":
        text += (
            " Technician incident counts cover attributable incidents only (ADR-033), so "
            "they don't sum to the total."
        )
    return text


# --------------------------------------------------------------------------- one subject


def subject_of(figures) -> str | None:
    """Who a filtered figure is about, in words: "Priya Kim", "Bluewater Energy Inc. in the
    west region", "the west region"; None when nothing is filtered (ADR-073, ADR-086)."""
    names = [n for n in (figures.technician_name, figures.account_name) if n]
    who = " and ".join(names)
    if figures.region is not None:
        where = f"the {figures.region} region"
        return f"{who} in {where}" if who else where
    return who or None


def _for_subject(figures, min_denominator: int) -> str:
    """A metric filtered to a technician, an account and/or a region: the figure and the
    cases it rests on."""
    name, span, n = subject_of(figures), _span(figures.start, figures.end), figures.denominator
    if isinstance(figures, IncidentRateResult):
        noun = "completed request"
        if figures.rate is None:
            return f"{name} completed no requests {span}, so there is no incident rate."
        text = (
            f"For {name}, {figures.rate} incidents per 100 completed requests {span}: "
            f"{_plural(figures.numerator, 'attributed incident')}, based on {_plural(n, noun)}."
        )
    elif isinstance(figures, SlaComplianceResult):
        noun = "dispatched request"
        if figures.rate is None:
            return f"{name} completed no dispatched requests {span}, so there is no SLA figure."
        text = (
            f"For {name}, SLA compliance was {_percent(figures.rate)} {span}, based on "
            f"{_plural(n, noun)}: {figures.numerator:,} completed within "
            f"{'its' if n == 1 else 'their'} SLA window."
        )
    else:
        noun = "completed request"
        if figures.rate is None:
            return f"{name} completed no requests {span}, so there is no first-time fix rate."
        text = (
            f"For {name}, the first-time fix rate was {_percent(figures.rate)} {span}, based "
            f"on {_plural(n, noun)}: {figures.numerator:,} needed no return visit."
        )
    if n < min_denominator:
        text += f" That is {TOO_FEW}."
    return text


def _filtered(figures, min_denominator: int) -> str:
    """A filtered figure, then its breakdown by a different dimension when one was asked."""
    text = _for_subject(figures, min_denominator)
    if figures.group_by is not None:
        text += _groups(figures, min_denominator)
    return text


# --------------------------------------------------------------------------- repeat drivers


def _repeat_group(g: RepeatGroup, group_by: str) -> str:
    return (
        f"{_label(g.group, group_by)} {_percent(g.this.rate)} "
        f"({g.this.repeated:,} of {_plural(g.this.jobs, 'job')})"
    )


def render_repeat_drivers(r: RepeatDriversResult, min_denominator: int) -> str:
    span = _span(r.start, r.end)
    if r.overall.jobs == 0:
        return f"No jobs were completed {span}, so there are no repeat visits to compare."
    text = (
        f"{r.overall.repeated:,} of {_plural(r.overall.jobs, 'job')} completed {span} "
        f"needed a repeat visit ({_percent(r.overall.rate)}). {COHERENCE}"
    )
    dimension = _DIMENSION[r.group_by]
    if r.group_by == "incident_type":
        dimension = "other incident type"
    standouts = [g for g in r.groups if g.stands_out]
    if standouts:
        named = "; ".join(
            f"{_repeat_group(g, r.group_by)}, against {_percent(g.rest.rate)} for the rest"
            for g in standouts
        )
        text += f" Higher than the rest, beyond what chance explains: {named}."
    else:
        text += (
            f" No {dimension} stands out: no difference is larger than chance would explain "
            f"(Fisher's exact test, Bonferroni-corrected, groups with at least "
            f"{MIN_GROUP_JOBS} jobs)."
        )
    eligible = [g for g in r.groups if g.this.jobs >= min_denominator]
    if eligible:
        listed = "; ".join(_repeat_group(g, r.group_by) for g in eligible[:TEXT_GROUPS])
        text += f" By {dimension}, worst first: {listed}."
    left_out = len(r.groups) - len(eligible)
    if left_out:
        text += (
            f" {left_out} with fewer than {min_denominator} job{_s(min_denominator)} left out "
            f"of the list; {'it is' if left_out == 1 else 'all are'} in the data."
        )
    if r.truncated:
        text += f" {r.group_count} groups in total; the worst {len(r.groups)} are in the data."
    if r.group_by == "incident_type":
        a, n = r.any_other_incident, r.no_other_incident
        text += (
            f" Jobs with any other incident: {_rate_or_none(a)}; jobs with none: "
            f"{_rate_or_none(n)}. {_other_incident_sentence(r)}"
        )
    return text


def _other_incident_sentence(r: RepeatDriversResult) -> str:
    """ADR-073: the association is stated only when the any-other rate is higher and
    Fisher's p < 0.05 with at least 20 jobs on each side (a single comparison)."""
    x = _percent(r.any_other_incident.rate) if r.any_other_incident.rate else "no jobs"
    y = _percent(r.no_other_incident.rate) if r.no_other_incident.rate else "no jobs"
    if r.other_incident_higher:
        return (
            "In this period, jobs with another incident needed a repeat visit more often "
            f"({x} vs {y}); this shows association, not cause."
        )
    return (
        "In this period, jobs with another incident and jobs without didn't differ clearly "
        f"({x} vs {y})."
    )


def _rate_or_none(j) -> str:
    if j.rate is None:
        return "no jobs"
    return f"{_percent(j.rate)} ({j.repeated:,} of {_plural(j.jobs, 'job')})"


def render_answer(
    answer: ReportingAnswer, min_denominator: int = DEFAULT_MIN_GROUP_DENOMINATOR
) -> str:
    """The as-of date is always stated; an assumed range says so (ADR-050), and a trimmed one
    states what the data covers (ADR-128, data dictionary section 6, rule 7). "No dates named"
    is said only for the period kind `none`, which is what `range_assumed` means now."""
    lead = f"As of {answer.as_of.isoformat()}: "
    if answer.range_assumed:
        lead += (
            "the question named no dates, so this covers the last full calendar month, "
            f"{answer.start.isoformat()} to {answer.end.isoformat()}. "
        )
    if answer.range_trimmed:
        lead += trim_sentence(DATASET_WINDOW_START, answer.as_of, answer.start, answer.end) + " "
    figures = answer.figures
    if isinstance(figures, IncidentSummary):
        return lead + render_incident_summary(figures)
    if isinstance(figures, RepeatDriversResult):
        return lead + render_repeat_drivers(figures, min_denominator)
    if subject_of(figures) is not None:
        return lead + _filtered(figures, min_denominator)
    body = _overall(figures)
    if figures.group_by is not None:
        body += _groups(figures, min_denominator)
    return lead + body
