"""The UI's source against data dictionary section 6, "Answer display (UI)".

There is no browser in the unit suite, so these read the source files. What they prove: every
user-facing string in rules 1 and 3 to 9 is in the source exactly as the dictionary writes it, the
timer is fed only by the browser's own clock, an example click only fills and focuses the input,
and the export's rules (no inline styles, no new packages, one live region) hold in the source.
What they do not prove: that the page renders as intended. The built export is checked by the
`ui-build` job (Docker build and the `web/tests` helper tests), and the pages by eye
(`docs/screenshots/`).
"""

from __future__ import annotations

import json
import re
from pathlib import Path

import pytest
from api_gateway.app import DEADLINE_MESSAGE, UNKNOWN_UPSTREAM, UPSTREAM_MESSAGES
from api_gateway.interpret import QA_WORDS

ROOT = Path(__file__).resolve().parents[2]
WEB = ROOT / "web" / "app"
DICTIONARY = (ROOT / "docs" / "data-dictionary.md").read_text(encoding="utf-8")
SECTION = DICTIONARY.split("### Answer display (UI)", 1)[1].split("### Forecast target", 1)[0]


def source(*parts: str) -> str:
    return (WEB.joinpath(*parts)).read_text(encoding="utf-8")


def rule(number: int) -> str:
    """The text of one numbered rule of section 6."""
    start = SECTION.index(f"**{number}. ")
    following = re.search(r"\n\*\*\d+\. ", SECTION[start + 3 :])
    return SECTION[start : start + 3 + following.start()] if following else SECTION[start:]


# ---------------------------------------------------------------- rules 1, 3, 4, 5


def test_rule_3_words_are_the_gateways_exact_words():
    table = rule(3)
    for status, words in QA_WORDS.items():
        assert f'| `{status}` | "{words}" |' in table


def test_rule_5_messages_are_the_gateways_exact_sentences():
    text = rule(5)
    for _, message in UPSTREAM_MESSAGES.values():
        assert f'"{message}"' in text
    assert f'"{UNKNOWN_UPSTREAM}"' in text
    assert f'"{DEADLINE_MESSAGE}"' in text


def test_the_page_shows_the_labels_of_rules_1_and_4():
    page = source("page.jsx")
    assert "Interpreted as:" in page
    assert "Sent for follow-up. {result.warning}" in page
    # rule 1's order: answer, Interpreted as, verification line, follow-up flag
    order = [page.index(token) for token in ("answer-text", "interpreted", "qa_text", "escalate")]
    assert order == sorted(order)


def test_the_ui_fallback_sentences_are_unchanged():
    page = source("page.jsx")
    for sentence in (
        "An invite link is required. Open the link you were sent to sign in.",
        "The request could not be completed. Please try again.",
        "The service could not be reached. Please try again.",
        "{question.length} of {MAX_QUESTION} characters. Answers can take up to two minutes.",
    ):
        assert sentence in page


# ---------------------------------------------------------------- rule 6


def test_the_notice_is_in_one_component_that_the_layout_puts_on_every_page():
    """Rule 6 (TS-20-E). The built `index.html` carries the same string."""
    text = (
        "Demonstration system: all data here is synthetic, generated for this project, and "
        "describes no real company, customer, technician or operation. The sentiment model was "
        "trained on synthetically written customer feedback, so its results may not reflect how "
        "real customers write."
    )
    component = source("components", "Notice.jsx")
    joined = "".join(re.findall(r'"([^"\n]*)"', component.split("export default")[0]))
    assert text in joined
    assert 'id="synthetic-notice"' in component and 'data-testid="synthetic-notice"' in component
    layout = source("layout.jsx")
    assert layout.count("<Notice />") == 1 and "{children}" in layout
    assert "Notice" not in source("page.jsx")  # shown once, by the layout, never twice
    assert text in SECTION  # the revised notice, as the dictionary now writes it


# ---------------------------------------------------------------- rule 7


def test_the_timer_wording_is_rule_7s():
    timer = (WEB / "lib" / "timer.mjs").read_text(encoding="utf-8")
    for fragment in ("Working… ${", "Answered in ${", "Ended after ${", "toFixed(1)", "Math.floor"):
        assert fragment in timer
    assert '"Working… N s"' in rule(7) and '"Answered in N.N s"' in rule(7)
    assert '"Ended after N.N s"' in rule(7)


def test_the_timer_reads_no_response_field():
    timer = (WEB / "lib" / "timer.mjs").read_text(encoding="utf-8")
    code = re.sub(r"/\*.*?\*/|//.*", "", timer, flags=re.DOTALL)
    assert "import" not in code
    for word in ("result", "body", "response", "res.", "trace", "json", "headers"):
        assert word not in code
    page = source("page.jsx")
    # the only value that reaches the labels is the browser's own clock reading
    assigned = re.findall(r"\bms(?::| =) ([^,;\n]+)", page)
    assert assigned and all(a.strip() == "performance.now() - sentAt.current" for a in assigned)
    assert "workingLabel(elapsed)" in page and "finishedLabel(run.ms," in page
    assert "setElapsed(performance.now() - sentAt.current)" in page


def test_the_timer_sits_outside_the_live_region_and_there_is_one_live_region():
    page = source("page.jsx")
    assert page.count("aria-live") == 1
    assert page.index('data-testid="timer"') < page.index("aria-live")
    others = [p for p in WEB.rglob("*.jsx") if p != WEB / "page.jsx"]
    assert all("aria-live" not in p.read_text(encoding="utf-8") for p in others)


# ---------------------------------------------------------------- rule 9


def _quoted(text: str) -> list[str]:
    return re.findall(r'"([^"]+)"', text)


def test_rule_9_examples_are_in_the_source_exactly():
    text = rule(9)
    examples = (WEB / "lib" / "examples.mjs").read_text(encoding="utf-8")
    questions = [q for q in _quoted(text) if q.endswith("?") or q.startswith("Show examples")]
    assert len(questions) == 7
    for question in questions:
        assert json.dumps(question) in examples or f'"{question}"' in examples
    for caption in ("too open: it asks you to choose", "out of scope: it declines"):
        assert f'"{caption}"' in text and f'"{caption}"' in examples


def test_clicking_an_example_fills_and_focuses_and_never_submits():
    page = source("page.jsx")
    assert re.search(r'<button\s+key=\{item\.q\}\s+type="button"', page)
    body = re.search(r"function fillExample\(text\) \{(.*?)\n  \}", page, re.DOTALL).group(1)
    assert "setQuestion(text)" in body and "inputRef.current?.focus()" in body
    for forbidden in ("submit", "requestSubmit", "postJson", "fetch", "setRun"):
        assert forbidden not in body
    assert "onClick={() => fillExample(item.q)}" in page


# ---------------------------------------------------------------- the pages and the export rules


def test_the_nav_has_four_links_including_evaluation_results():
    header = source("components", "SiteHeader.jsx")
    for href, label in (
        ("/", "Ask"),
        ("/how-it-works/", "How it works"),
        ("/faq/", "FAQ"),
        ("/results/", "Evaluation results"),
    ):
        assert f'{{ href: "{href}", label: "{label}" }}' in header
    assert 'href="/results/"' in source("how-it-works", "page.jsx")


def test_the_recomputed_line_of_the_first_mockup_is_not_in_the_source():
    everything = "".join(p.read_text(encoding="utf-8") for p in WEB.rglob("*.jsx"))
    assert "QA recomputed" not in everything


# ---------------------------------------------------------------- rule 10 (the answer journey)


def _code(*parts: str) -> str:
    """A source file without its comments."""
    return re.sub(r"/\*.*?\*/|//[^\n]*", "", source(*parts), flags=re.S)


def test_rule_10_button_and_panel_words_are_in_the_source():
    page, panel = source("page.jsx"), source("components", "JourneyPanel.jsx")
    assert "Show the answer journey" in page and "Hide the answer journey" in page
    assert "aria-expanded={showJourney}" in page and 'aria-controls="journey-panel"' in page
    assert 'id="journey-panel"' in panel and "Answer journey" in panel
    where = source("lib", "journey.mjs") + source("components", "ArchitectureDiagram.jsx")
    for words in (
        "Server time",
        "in your browser",
        "Model calls:",
        "Estimated cost:",
        "(list price)",
        "QA figures check:",
        "Interpretation check:",
        "not called",
    ):
        assert words in where, words


def test_the_button_is_shown_only_when_the_response_carries_a_journey():
    page = source("page.jsx")
    assert page.count("hasJourney(run.result)") == 2  # the button and the panel
    assert 'run.status === "done" && hasJourney(run.result)' in page
    assert "export function hasJourney" in source("lib", "journey.mjs")


def test_the_journey_is_drawn_from_journey_fields_only():
    code = _code("components", "JourneyPanel.jsx")
    assert not re.search(r"result\.(answer|headline|interpreted_as|qa_text)", code)
    assert "journey.hops" in code
    # the routed line takes the journey, never the answer text
    assert "routedLine(run.result.journey)" in _code("page.jsx")


def test_bar_positions_come_from_start_and_duration_only():
    lib = _code("lib", "journey.mjs")
    layout = lib.split("export function barLayout", 1)[1].split("\n}\n", 1)[0]
    assert "h.start_ms" in layout and "h.duration_ms" in layout
    for forbidden in ("h.service", "h.step", "h.status", "answer", "question"):
        assert forbidden not in layout, forbidden


def test_the_replay_respects_reduced_motion_and_the_panel_is_not_a_live_region():
    panel = source("components", "JourneyPanel.jsx")
    assert "prefersReducedMotion()" in panel
    assert "if (reduced || replays === 0) return undefined;" in panel
    assert "{!reduced && (" in panel  # no Replay button without motion
    assert "aria-live" not in panel
    assert "prefers-reduced-motion: reduce" in source("lib", "journey.mjs")
    assert ".dg-box { transition: none; }" in source("globals.css")


def test_the_replay_takes_about_a_second_and_a_half():
    assert "REPLAY_TOTAL_MS = 1500" in source("lib", "journey.mjs")


def test_the_faq_has_8_to_10_entries_and_how_it_works_has_its_diagram():
    faq = source("faq", "page.jsx")
    assert 8 <= faq.count("    q: ") <= 10
    how = source("how-it-works", "page.jsx")
    diagram = source("components", "ArchitectureDiagram.jsx")
    assert "<ArchitectureDiagram />" in how and "<ol" in how
    assert 'role="img"' in diagram and "aria-label=" in diagram


def test_no_inline_styles_and_no_new_packages():
    for path in WEB.rglob("*.jsx"):
        assert "style=" not in path.read_text(encoding="utf-8"), path
    package = json.loads((ROOT / "web" / "package.json").read_text(encoding="utf-8"))
    assert set(package["dependencies"]) == {"next", "react", "react-dom"}
    assert "devDependencies" not in package


@pytest.mark.parametrize("token", ["prefers-color-scheme: dark", "prefers-reduced-motion"])
def test_the_stylesheet_has_the_dark_scheme_and_respects_reduced_motion(token):
    assert token in source("globals.css")


# ---------------------------------------------------------------- rule 11: the results page

RESULTS_PAGE = ROOT / "web" / "app" / "results" / "page.jsx"


def rule_11_after_the_2026_12_15_note() -> tuple[list[str], list[str]]:
    """(caveats, fixed strings) of rule 11: the lists as written, with the two strings that the
    dated note of 2026-12-15 replaces (no internal IDs on a public page). The note quotes them
    with curly quotes on purpose, so the lists above it stay as the earlier text and this reads
    the replacements from the note, with its curly apostrophes straightened."""
    text = rule(11)
    note = text.split("Two strings of this rule lose their internal IDs", 1)[1]
    old_tag, new_tag, new_caveat = re.search(
        r"The tag \u2018(.+?)\u2019 becomes \u2018(.+?)\u2019\."
        r".*? becomes \u2018(.+?)\u2019 Until the build",
        note,
        re.S,
    ).groups()
    new_caveat = new_caveat.replace("\u2019", "'")
    caveats = re.findall(
        r'^- "(.+)"$',
        text.split("**The page states these caveats", 1)[1].split("**The page also states", 1)[0],
        re.M,
    )
    fixed = re.findall(
        r'^- .*?"([^"]+)"[;.]?$',
        text.split("**The page also states these fixed strings:**", 1)[1].split(
            "The page links to", 1
        )[0],
        re.M,
    )
    assert [c for c in caveats if c.startswith("`route_v6`")] != [] and old_tag in fixed
    caveats = [new_caveat if c.startswith("`route_v6`") else c for c in caveats]
    fixed = [new_tag if f == old_tag else f for f in fixed]
    return caveats, fixed


def test_rule_11_caveats_are_on_the_page_exactly():
    caveats, _ = rule_11_after_the_2026_12_15_note()
    assert len(caveats) == 5
    assert (
        caveats[3]
        == "The router's final comparison was made after the results, on sets already used."
    )
    page = RESULTS_PAGE.read_text(encoding="utf-8")
    for caveat in caveats:
        assert f'  "{caveat}",\n' in page, caveat


def test_the_results_page_reads_figures_only_from_results_json():
    page = RESULTS_PAGE.read_text(encoding="utf-8")
    assert 'import results from "../../data/results.json";' in page
    imports = re.findall(r'^import .+ from "(.+)";$', page, re.M)
    assert sorted(imports) == ["../../data/results.json", "../components/Bar"]
    assert "fetch(" not in page and "useState" not in page


def _code_without_text(path: Path) -> str:
    """The source with comments, string literals and JSX text taken out."""
    code = path.read_text(encoding="utf-8")
    token = re.compile(r'"(?:[^"\\\n]|\\.)*"|`[^`]*`|/\*.*?\*/|//[^\n]*', re.S)
    code = token.sub(lambda m: '""' if m.group()[0] in '"`' else "", code)
    return re.sub(r"(?<=[>}])[^<>{}]+(?=[<{])", "", code)


@pytest.mark.parametrize("path", [RESULTS_PAGE, WEB / "components" / "Bar.jsx"])
def test_the_results_page_has_no_numeric_literals_but_layout_constants(path):
    numbers = re.findall(r"(?<![\w.$])\d+(?:\.\d+)?(?![\w.])", _code_without_text(path))
    assert set(numbers) <= {"0", "1", "10", "100"}, numbers


def test_every_figure_on_the_results_page_shows_its_source_path():
    page = RESULTS_PAGE.read_text(encoding="utf-8")
    bar = source("components", "Bar.jsx")
    assert '<code className="src">{f.source}</code>' in page  # a stat row
    assert '<code className="src">{F[headline].source}</code>' in page  # a summary card
    assert '<code className="src">{F.fr03_route_v6.source}</code>' in page  # the FR-03 text
    assert '<code className="src">{source}</code>' in bar  # a bar
    assert page.count("source={") == 6  # every bar is given one


def test_the_results_page_links_the_report_and_draws_bars_without_inline_styles():
    page = RESULTS_PAGE.read_text(encoding="utf-8")
    report = json.loads((ROOT / "web" / "data" / "results.json").read_text(encoding="utf-8"))
    assert report["report"] == "docs/evaluation-report.md"
    assert "github.com/EricSerrano1111/agentic-service-ops/blob/main/" in page
    bar = source("components", "Bar.jsx")
    assert "<svg" in bar and "style=" not in page + bar
    assert "<strong" in bar  # the number is written beside the bar


def test_rule_11_tag_strings_are_in_the_page_once_each_and_in_the_dictionary():
    page = RESULTS_PAGE.read_text(encoding="utf-8")
    _, strings = rule_11_after_the_2026_12_15_note()
    assert strings == [
        "Current build, 2026-10-28",
        "After the evaluation, post hoc",
        "Whole project, 2026-10-01 to 10-28",
        "Item 5 (retries, timeouts, breakers) is met offline only.",
    ]
    for string in strings:
        assert page.count(f'"{string}"') == 1, string


def test_every_card_headline_renders_its_label():
    page = RESULTS_PAGE.read_text(encoding="utf-8")
    assert "{inline(F[headline].label)}" in page
    figures = json.loads((ROOT / "web" / "data" / "results.json").read_text(encoding="utf-8"))
    headlines = re.findall(r'headline="(\w+)"', page)
    assert len(headlines) == 6
    for fid in headlines:
        assert figures["figures"][fid]["label"], fid


def test_a_figure_not_from_the_evaluated_system_is_tagged_where_it_is_shown():
    page = RESULTS_PAGE.read_text(encoding="utf-8")
    assert "tagOf(headline)" in page and "tagOf(id)" in page
    assert page.count("tag={tagOf(") == 2  # the two FR-03 bars
    assert "tag" in source("components", "Bar.jsx")


# ---------------------------------------------------------------- rule 10: chip and legend


def legend_in_the_dictionary() -> tuple[str, list[tuple[str, str]], list[str]]:
    """(title, [(term, text)], the interpretation words), from rule 10's quoted block, with the
    lines of its latest dated amendment (ADR-130, `qa_interp_v4c`) in place of the ones they
    replace, and the "not run" line from the inline note that corrects it (D16, ADR-130's known
    wording error). Each amendment restates every line that differs from the block."""
    original, *amendments = rule(10).split("**Legend.**", 1)[1].split("**Legend, amended")
    amendment = amendments[-1]

    def quoted(text: str) -> list[str]:
        return [line for line in text.splitlines() if line[:1] == ">"]

    def parse(lines: list[str]) -> tuple[dict[str, str], dict[str, str]]:
        """{term: text} and {interpretation word: its whole line}."""
        entries, words = {}, {}
        for line in lines:
            if entry := re.fullmatch(r"> - \*\*(.+?):\*\* (.+)", line):
                entries[entry.group(1)] = entry.group(2)
            else:
                word = re.fullmatch(r">   - (.+)", line).group(1)
                words[word.split(":")[0]] = word
        return entries, words

    title = re.fullmatch(r"> \*\*(.+)\*\*", quoted(original)[0]).group(1)
    entries, words = parse(quoted(original)[1:])
    new_entries, new_words = parse(quoted(amendment))
    assert list(new_entries) == ["Interpretation check"] and list(new_words) == ['"not faithful"']
    entries |= new_entries
    words |= new_words
    # The correction is an inline note, not a block quote, so the legend test does not read it as
    # the legend itself: its replacement line is the one in bold after "by this line:".
    (corrected,) = re.findall(r"by this line: \*\*(.+?)\*\*", rule(10))
    assert corrected.startswith('"not run": ')
    words['"not run"'] = corrected
    return title, list(entries.items()), list(words.values())


def test_rule_10s_legend_is_in_the_source_exactly_as_the_dictionary_writes_it():
    title, entries, words = legend_in_the_dictionary()
    lib = source("lib", "journey.mjs")
    assert (len(entries), len(words)) == (4, 4)
    assert f"LEGEND_TITLE = `{title}`" in lib
    block = lib.split("export const LEGEND = [", 1)[1].split("\n];", 1)[0]
    literals = re.findall(r"`([^`]*)`", block)
    expected = [part for entry in entries for part in entry] + words
    assert literals == expected


def test_rule_10s_legend_is_always_shown_under_the_chips():
    panel = source("components", "JourneyPanel.jsx")
    assert panel.index('className="chips"') < panel.index('className="legend"')
    legend = panel.split('className="legend"', 1)[1].split("</section>", 1)[0]
    for token in (
        "{LEGEND_TITLE}",
        "LEGEND.map",
        "{entry.term}:",
        "{entry.text}",
        "entry.words.map",
    ):
        assert token in legend
    assert "title=" not in panel and "<details" not in panel  # no tooltip, nothing to open


def test_rule_10s_chip_reads_as_the_dictionary_says():
    assert '"Interpretation check (advisory): <word>"' in rule(10)
    lib = source("lib", "journey.mjs")
    assert '"Interpretation check:" : "Interpretation check (advisory):"' in lib
    assert "Interpretation check: ${mode" not in lib


# ---------------------------------------------------------------- rule 12: the data and models page

DATA_PAGE = ROOT / "web" / "app" / "data-and-models" / "page.jsx"
REPO_URL = "https://github.com/EricSerrano1111/agentic-service-ops"


def rule_12_strings() -> tuple[list[str], list[str]]:
    """(the fixed strings, the scope tags), each as rule 12 quotes them; the fifth tag is the one
    the dated note of 2026-12-15 (D17) adds, for the language model's deployed setting."""
    text = rule(12)
    (fifth,) = re.findall(r'it carries a fifth fixed string, the tag: "(.+?)"', text)
    fixed = text.split("**The page states these fixed strings verbatim**", 1)[1]
    fixed, rest = fixed.split("**The scope tags, fixed strings**", 1)
    tags = rest.split("**Links:**", 1)[0]
    return (
        re.findall(r'^- [^"\n]*?: "(.+)"$', fixed, re.M),
        [*re.findall(r'^- [^"\n]*?: "(.+)"$', tags, re.M), fifth],
    )


def test_rule_12_fixed_strings_and_tags_are_on_the_page_exactly():
    strings, tags = rule_12_strings()
    assert (len(strings), len(tags)) == (13, 5)
    page = DATA_PAGE.read_text(encoding="utf-8")
    for string in [*strings, *tags]:
        assert page.count(f'"{string}"') == 1, string
    # the first string is also the first line of the page and the first caveat
    assert "{S.synthetic}" in page and page.count("<li>{S.synthetic}</li>") == 1


def test_rule_12_links_are_the_two_it_lists_and_the_sentence_is_exact():
    text = rule(12).split("**Links:**", 1)[1]
    sentence = re.search(r'sentence "(.+?)"\)', text).group(1)
    page = DATA_PAGE.read_text(encoding="utf-8")
    parts = re.search(r"evaluationLink: \[(.+?)\],\n", page).group(1)
    assert "".join(re.findall(r'"([^"]*)"', parts)) == sentence
    assert (
        sentence == "Every evaluation figure, with its source, is on the Evaluation results page."
    )
    assert re.findall(r"href=(\S+?)>", page) == ['"/results/"', "{REPO_URL}"]
    assert f'REPO_URL = "{REPO_URL}"' in page and ">Repository</a>" in page
    assert page.count("<a ") == 2  # the page links nothing else


def test_the_data_page_reads_figures_only_from_its_json_and_shows_every_source_path():
    page = DATA_PAGE.read_text(encoding="utf-8")
    assert 'import data from "../../data/data_models.json";' in page
    assert re.findall(r'^import .+ from "(.+)";$', page, re.M) == ["../../data/data_models.json"]
    assert "fetch(" not in page and "useState" not in page and "style=" not in page
    assert '<code className="src">{f.source}</code>' in page  # every stat
    assert "{row.sources.map" in page  # every signal row
    assert '<code className="src">{access.source}</code>' in page  # the access section
    for token in ("F.lm_name.source", "F.clf_name.source", "F.fc_form.source"):
        assert f'<code className="src">{{{token}}}</code>' in page


def test_the_data_page_has_no_numeric_literals_but_layout_constants():
    numbers = re.findall(r"(?<![\w.$])\d+(?:\.\d+)?(?![\w.])", _code_without_text(DATA_PAGE))
    assert set(numbers) <= {"0", "1", "10", "100"}, numbers


def test_the_data_page_has_its_four_sections_in_order_and_the_designed_labels():
    page = DATA_PAGE.read_text(encoding="utf-8")
    headings = re.findall(r"<h2>(.+?)</h2>", page)
    assert headings == ["The data", "Who can read what", "The models", "Caveats and links"]
    assert page.index("<h1>Data and models</h1>") < page.index('className="lede"')
    for column in ("Signal", "Designed", "Recovered", "Validation pass mark"):
        assert f'<th scope="col">{column}</th>' in page


def test_the_nav_has_a_data_and_models_link_beside_evaluation_results():
    header = source("components", "SiteHeader.jsx")
    links = re.findall(r'\{ href: "(.+?)", label: "(.+?)" \}', header)
    assert links[-2:] == [
        ("/results/", "Evaluation results"),
        ("/data-and-models/", "Data and models"),
    ]
