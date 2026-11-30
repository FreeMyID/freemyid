"""Google AdSense on the download page only (owner decision 2026-11-30; web/scripts/ads.mjs).

Ads pay for development. They must stay on the download page, be explained there and on /safety/,
and every other page must keep the strict no-third-party policy.
"""

import re
from pathlib import Path

import pytest

from tests.test_web_privacy_wording import text_of

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "web" / "dist"
LOADER = "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1256414073678403"
AD_PAGE = re.compile(r"^(x/[a-z]+/)?download/index\.html$")

pytestmark = pytest.mark.web_dist


def built(rel: str) -> str:
    path = DIST / rel
    assert path.is_file(), "Build web/dist with pnpm build before running this suite"
    return path.read_text(encoding="utf-8")


def test_ad_code_only_on_the_download_page() -> None:
    pages = sorted(DIST.rglob("*.html"))
    assert pages, "Build web/dist with pnpm build before running this suite"
    for page in pages:
        rel = page.relative_to(DIST).as_posix()
        html = page.read_text(encoding="utf-8")
        has_ads = "googlesyndication" in html or "doubleclick" in html
        assert has_ads == bool(AD_PAGE.match(rel)), rel


def test_download_page_loads_adsense_and_asks_for_non_personalized_ads() -> None:
    html = built("download/index.html")
    assert LOADER in html
    assert html.index("ads-config.js") < html.index(LOADER)
    assert "requestNonPersonalizedAds = 1" in (DIST / "ads-config.js").read_text(encoding="utf-8")
    # the real download button area is kept free of auto-placed ads
    assert "google-auto-ads-ignore" in html


def test_download_page_explains_the_ads() -> None:
    text = text_of(built("download/index.html"))
    assert "Why there are ads on this page" in text
    assert "The Free My ID app has no ads" in text
    assert "Don't click \"Download\" buttons inside an ad." in text


def test_safety_page_discloses_google_cookies() -> None:
    text = text_of(built("safety/index.html"))
    assert "Ads on the download page" in text
    assert "Google and its partners may use cookies" in text
    assert "The Free My ID app itself has no ads." in text
    assert "policies.google.com/technologies/partner-sites" in built("safety/index.html")


def test_ads_txt_and_account_meta() -> None:
    assert built("ads.txt").strip() == "google.com, pub-1256414073678403, DIRECT, f08c47fec0942fa0"
    assert '<meta name="google-adsense-account" content="ca-pub-1256414073678403">' in built("index.html")


def test_old_blanket_no_cookies_footer_claim_is_gone() -> None:
    assert "No tracking, no cookies." not in text_of(built("index.html"))


@pytest.mark.parametrize("page", ["index.html", "faq/index.html"])
def test_free_answer_says_the_app_has_no_ads(page: str) -> None:
    text = text_of(built(page))
    assert "The app is free and open source, and it has no ads." in text
    assert "our download page shows ads from Google" in text


def test_every_link_on_ad_pages_opts_out_of_vignette_ads() -> None:
    for page in sorted(DIST.rglob("download/index.html")):
        links = re.findall(r"<a(?=[\s>])[^>]*>", page.read_text(encoding="utf-8"))
        assert links, page
        for link in links:
            assert 'data-google-vignette="false"' in link, (page, link)
    assert 'data-google-vignette' not in built("index.html")
