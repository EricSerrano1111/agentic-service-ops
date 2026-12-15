"""The extra UI pages (/how-it-works/, /faq/) are served by the same static mount as the main page,
under the same access rule: public files, with the API behind the session (ADR-097, ADR-117)."""

from __future__ import annotations

import json
import os
import re
from html import unescape
from pathlib import Path

import pytest
from api_gateway import csp
from gateway_testkit import JSON_HEADERS, Kit, require_real_export

PAGE = """<!DOCTYPE html><html><head><title>t</title>
<script>self.__next_f=self.__next_f||[];self.__next_f.push([0])</script>
</head><body>{name}</body></html>
"""
PAGES = {
    "index.html": "ask",
    "how-it-works/index.html": "how",
    "faq/index.html": "faq",
    "results/index.html": "results",
    "data-and-models/index.html": "datamodels",
}


@pytest.fixture
def export(tmp_path) -> Path:
    out = tmp_path / "out"
    for name, body in PAGES.items():
        target = out / name
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(PAGE.format(name=body), encoding="utf-8")
    (out / "404.html").write_text(PAGE.format(name="404"), encoding="utf-8")
    return out


@pytest.fixture
def kit(tmp_path, export) -> Kit:
    csp.main(["csp", str(export)])  # the image build step
    return Kit(tmp_path, static_dir=export)


@pytest.mark.parametrize("path", ["/", "/how-it-works/", "/faq/", "/results/", "/data-and-models/"])
def test_each_page_is_served_without_a_session_with_the_same_policy(kit, path):
    r = kit.client.get(path)
    assert r.status_code == 200
    assert (
        r.headers["content-security-policy"]
        == kit.client.get("/").headers["content-security-policy"]
    )
    assert "script-src 'self' 'sha256-" in r.headers["content-security-policy"]


def test_the_pages_are_static_files_and_the_api_stays_behind_the_session(kit):
    assert kit.client.get("/api/session").status_code == 401
    assert "<body>how</body>" in kit.client.get("/how-it-works/").text
    assert "<body>faq</body>" in kit.client.get("/faq/").text
    assert "<body>results</body>" in kit.client.get("/results/").text
    assert "<body>datamodels</body>" in kit.client.get("/data-and-models/").text
    kit.sign_in()
    assert kit.client.get("/api/session").status_code == 200
    assert kit.client.get("/faq/").status_code == 200  # the same file signed in or out
    assert kit.client.get("/results/").status_code == 200
    assert kit.client.get("/data-and-models/").status_code == 200


def test_a_path_without_the_trailing_slash_redirects_to_the_page(kit):
    for page in ("how-it-works", "faq", "results"):
        r = kit.client.get(f"/{page}", follow_redirects=False)
        assert r.status_code == 307
        assert r.headers["location"] == f"/{page}/"  # path only: never a scheme (L-105)


def test_the_redirect_keeps_the_query_string_and_is_never_absolute(kit):
    r = kit.client.get("/faq?a=1&b=two", follow_redirects=False)
    assert r.status_code == 307 and r.headers["location"] == "/faq/?a=1&b=two"
    for path in ("/faq", "/how-it-works", "/faq?x=y"):
        location = kit.client.get(path, follow_redirects=False).headers["location"]
        assert location.startswith("/") and not location.startswith("//")
        assert "://" not in location


def test_the_gateway_still_runs_with_proxy_headers_off(monkeypatch):
    from api_gateway import __main__ as entry

    seen = {}
    monkeypatch.setattr(entry.uvicorn, "run", lambda app, **kw: seen.update(kw))
    monkeypatch.setattr(entry, "build_app", lambda: (None, type("S", (), {"port": 1})()))
    monkeypatch.setattr(entry, "configure_logging", lambda *a: None)
    assert entry.main(["serve"]) == 0
    assert seen["proxy_headers"] is False  # the forwarded-for rule is applied in code


@pytest.mark.parametrize("path", ["/", "/faq/", "/how-it-works/", "/results/"])
def test_html_pages_are_revalidated_on_every_load(kit, path):
    r = kit.client.get(path)
    assert r.status_code == 200 and r.headers["cache-control"] == "no-cache"
    assert r.headers["etag"] and r.headers["last-modified"]


def test_hashed_next_files_are_immutable_and_other_static_files_revalidate(kit, export):
    chunk = export / "_next" / "static" / "chunks" / "app-abc123.js"
    chunk.parent.mkdir(parents=True)
    chunk.write_text("console.log(1)", encoding="utf-8")
    (export / "favicon.ico").write_bytes(b"\x00\x00")
    r = kit.client.get("/_next/static/chunks/app-abc123.js")
    assert r.status_code == 200
    assert r.headers["cache-control"] == "public, max-age=31536000, immutable"
    assert r.headers["etag"] and r.headers["last-modified"]
    assert kit.client.get("/favicon.ico").headers["cache-control"] == "no-cache"
    # A conditional request is answered 304 and keeps the same policy.
    again = kit.client.get(
        "/_next/static/chunks/app-abc123.js", headers={"If-None-Match": r.headers["etag"]}
    )
    assert again.status_code == 304
    assert again.headers["cache-control"] == "public, max-age=31536000, immutable"
    # A missing hashed file is the 404 page, which must not be cached as immutable.
    missing = kit.client.get("/_next/static/chunks/gone.js")
    assert missing.status_code == 404 and missing.headers["cache-control"] == "no-cache"


def test_api_session_and_health_routes_keep_their_own_headers(kit):
    assert kit.client.get("/api/session").headers["cache-control"] == "no-store"  # 401 error
    kit.sign_in()
    assert kit.client.get("/api/session").headers["cache-control"] == "no-store"
    ask = kit.client.post("/api/ask", json={"question": ""}, headers=JSON_HEADERS)
    assert ask.status_code == 422 and ask.headers["cache-control"] == "no-store"
    health = kit.client.get("/health")
    assert health.status_code == 200 and "cache-control" not in health.headers
    assert "cache-control" not in kit.client.get("/healthz").headers


def test_an_unknown_path_is_a_404_carrying_the_export_page_and_the_policy(kit):
    r = kit.client.get("/no-such-page/")
    assert r.status_code == 404 and "<body>404</body>" in r.text
    assert "script-src" in r.headers["content-security-policy"]


def test_the_real_export_if_built_has_the_pages_and_no_inline_styles():
    real = require_real_export()
    assert (real / "faq" / "index.html").exists()
    assert csp.scan(real)["inline_style_attributes"] == 0


REAL_ROOT = Path(__file__).resolve().parents[3]


def _visible_text(html: str) -> str:
    """What a reader sees: no scripts, styles, comments or tags, entities decoded."""
    html = re.sub(r"<(script|style)\b.*?</\1>|<!--.*?-->", "", html, flags=re.S)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", html)).split())


def test_the_real_export_if_built_renders_the_data_and_models_page():
    export = require_real_export()
    page = export / "data-and-models" / "index.html"
    assert page.exists(), "the export has no /data-and-models/ page"
    html = page.read_text(encoding="utf-8")
    shown = _visible_text(html)
    figures = json.loads((REAL_ROOT / "web/data/data_models.json").read_text(encoding="utf-8"))
    for fid in ("data_window", "rows_service_requests", "clf_macro_f1", "fc_served", "lm_name"):
        assert figures["figures"][fid]["text"] in shown, fid
    for heading in ("The data", "Who can read what", "The models", "Caveats and links"):
        assert heading in shown, heading
    assert "All data in this system is synthetic." in shown
    assert "Every evaluation figure, with its source, is on the Evaluation results page." in shown
    assert 'href="/results/"' in html
    nav = (export / "index.html").read_text(encoding="utf-8")
    assert 'href="/data-and-models/"' in nav and "Data and models" in _visible_text(nav)


def test_the_real_export_if_hashed_lists_every_inline_script_of_the_new_page():
    export = require_real_export()
    hashes = export / csp.HASHES_FILE
    if not hashes.exists():
        if os.environ.get("REQUIRE_UI_EXPORT") == "1":
            pytest.fail("REQUIRE_UI_EXPORT=1 but the export has no csp-hashes.json")
        pytest.skip("the export has not been through the image's CSP step (build stage)")
    listed = json.loads(hashes.read_text(encoding="utf-8"))["script_hashes"]
    page = export / "data-and-models" / "index.html"
    assert page.exists()
    own = csp.scan(page.parent)  # the page's own inline scripts
    assert own["script_hashes"] and set(own["script_hashes"]) <= set(listed)


# ------------------------------------------------------- no internal IDs (owner rule, 2026-12-06)

#: An ADR, limitation, risk, finding or requirement number, or a prompt or router version name.
INTERNAL_ID = re.compile(r"\b(?:ADR|L|R|F|FR|NFR)-\d|route_v|parse_v|qa_interp")


def test_the_shown_text_helper_keeps_text_and_drops_scripts_and_attributes():
    html = '<p title="ADR-1">shown <b>FR-03</b></p><script>route_v6</script><!-- R-07 -->'
    assert _visible_text(html) == "shown FR-03"
    assert INTERNAL_ID.search(_visible_text(html)) and not INTERNAL_ID.search("Macro F1, volume_v2")


def test_no_internal_id_appears_in_the_shown_text_of_any_public_page_of_the_export():
    """Every page the export holds (the ask page, the three prose pages, the two data pages and
    the 404): scripts, styles, comments and attributes are not shown text, so they are not read."""
    export = require_real_export()
    pages = sorted(export.rglob("*.html"))
    assert {p.relative_to(export).as_posix() for p in pages} >= {
        "index.html",
        "how-it-works/index.html",
        "faq/index.html",
        "results/index.html",
        "data-and-models/index.html",
        "404.html",
    }
    hits = {}
    for page in pages:
        shown = _visible_text(page.read_text(encoding="utf-8"))
        found = [shown[max(0, m.start() - 30) : m.end() + 30] for m in INTERNAL_ID.finditer(shown)]
        if found:
            hits[page.relative_to(export).as_posix()] = found
    assert hits == {}, hits


# ---------------------------------------------------------------- robots.txt (D15a, F6)

ROBOTS = "User-agent: *\nDisallow: /\n"
REAL_PUBLIC = Path(__file__).resolve().parents[3] / "web" / "public"


def test_the_robots_file_in_the_ui_source_asks_every_crawler_to_stay_out():
    assert (REAL_PUBLIC / "robots.txt").read_bytes() == ROBOTS.encode("ascii")


def test_robots_txt_is_public_and_served_as_text(tmp_path, export):
    """Next.js copies `web/public/` into the export; the static mount then serves it, with no
    session, beside the pages (docs/security-model.md, note of 2026-12-15)."""
    (export / "robots.txt").write_bytes((REAL_PUBLIC / "robots.txt").read_bytes())
    csp.main(["csp", str(export)])
    client = Kit(tmp_path, static_dir=export).client
    r = client.get("/robots.txt")
    assert r.status_code == 200 and r.text == ROBOTS
    assert r.headers["content-type"].startswith("text/plain")
    assert "x-robots-tag" not in r.headers


def test_the_real_export_if_built_carries_robots_txt():
    real = require_real_export()
    assert (real / "robots.txt").read_bytes() == ROBOTS.encode("ascii")


def test_html_responses_ask_not_to_be_indexed_and_nothing_else_does(kit):
    for path in ("/", "/faq/", "/no-such-page/"):
        assert kit.client.get(path).headers["x-robots-tag"] == "noindex", path
    kit.sign_in()
    for path in ("/health", "/healthz", "/api/session"):
        assert "x-robots-tag" not in kit.client.get(path).headers, path
