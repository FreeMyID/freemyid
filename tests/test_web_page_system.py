"""The 2026 refresh lives in the main design system: no staging namespace, one page scope on <main>."""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
DIST = WEB / "dist"

# The ten refreshed pages plus the four guide samples the WO-204 audit covered.
PAGE_SYSTEM_ROUTES = [
    "", "how-it-works/", "safety/", "download/", "families/", "faq/", "guides/", "developers/",
    "developers/cli/", "developers/config/", "guides/spokeo/", "guides/beenverified/",
    "guides/help-a-parent-remove-their-information/",
    "guides/get-your-phone-number-off-people-search-sites/",
]
# Published id from the staging era (anchors, aria-labelledby): frozen, so the one allowed mention.
FROZEN_ID = "site-refresh-hero-title"
MAIN = re.compile(r"<main\b[^>]*>")


def _html(route: str) -> str:
    path = DIST / route / "index.html"
    assert path.is_file(), "Run pnpm build before these built-output checks"
    return path.read_text(encoding="utf-8")


def test_audited_routes_use_the_page_system_on_main() -> None:
    for route in PAGE_SYSTEM_ROUTES:
        mains = MAIN.findall(_html(route))
        assert mains == ['<main id="main" tabindex="-1" class="fmi-page">'], (route, mains)


def test_no_built_page_carries_the_staging_namespace() -> None:
    pages = sorted(DIST.rglob("*.html"))
    assert pages, "Run pnpm build before these built-output checks"
    for page in pages:
        html = page.read_text(encoding="utf-8").replace(FROZEN_ID, "")
        assert "site-refresh" not in html, page.relative_to(DIST)
        assert not re.search(r'class="[^"]*\brefresh-', html), page.relative_to(DIST)
    assert not list((DIST / "_assets").glob("site-refresh*")), "staging stylesheet is back"


def test_source_has_no_staging_layer() -> None:
    src = WEB / "src"
    assert not (src / "styles/site-refresh.css").exists()
    assert not (src / "components/site-refresh").exists()
    assert not (src / "art/site-refresh").exists()
    for path in src.rglob("*"):
        if path.suffix in {".astro", ".css", ".ts", ".mjs"}:
            text = path.read_text(encoding="utf-8").replace(FROZEN_ID, "")
            assert "site-refresh" not in text, path.relative_to(ROOT)
    for name in ("PageHero", "PageSection", "ContentCard", "StepList", "Callout", "ButtonLink"):
        assert (src / f"components/{name}.astro").is_file(), name
