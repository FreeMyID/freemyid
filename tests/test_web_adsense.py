"""Google AdSense auto ads on every site page (owner decision 2026-11-30; web/scripts/ads.mjs).

Ads pay for development; site-wide for a baseline while traffic is low. They must be explained on
/download/ and /safety/, never claimed to be in the app, and redirect stubs stay strict.
"""

import re
from pathlib import Path

import pytest

from tests.test_web_privacy_wording import text_of

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "web" / "dist"
LOADER = "pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1256414073678403"

pytestmark = pytest.mark.web_dist


def built(rel: str) -> str:
    path = DIST / rel
    assert path.is_file(), "Build web/dist with pnpm build before running this suite"
    return path.read_text(encoding="utf-8")


def pages() -> list[Path]:
    found = sorted(DIST.rglob("*.html"))
    assert found, "Build web/dist with pnpm build before running this suite"
    return found


def test_every_site_page_loads_adsense_but_redirect_stubs_do_not() -> None:
    for page in pages():
        html = page.read_text(encoding="utf-8")
        redirect = 'http-equiv="refresh"' in html
        assert (LOADER in html) != redirect, page.relative_to(DIST)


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
    assert "Ads appear only on our website, never in the app." in text
    assert "Don't click \"Download\" buttons inside an ad." in text


def test_safety_page_discloses_google_cookies() -> None:
    text = text_of(built("safety/index.html"))
    assert "Ads on this website" in text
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
    assert "our website shows ads from Google" in text


def test_every_link_on_ad_pages_opts_out_of_vignette_ads() -> None:
    for page in pages():
        html = page.read_text(encoding="utf-8")
        if LOADER not in html:
            continue
        for link in re.findall(r"<a(?=[\s>])[^>]*>", html):
            assert 'data-google-vignette="false"' in link, (page, link)
