"""Per-page Open Graph images: pages.yaml og_image/og_alt drive Base.astro, a missing file falls back to og-home.

Unit cases run web/src/lib/og.ts directly with Node's built-in type stripping (Node >= 22.6); the build cases read
web/dist (run the web build first, as for the other tests/test_web_*.py files).
"""

import html
import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[1]
OG_TS = ROOT / "web/src/lib/og.ts"
OG_DIR = ROOT / "web/src/art/og"
DIST = ROOT / "web/dist"
BASE = yaml.safe_load((ROOT / "site_src/site.yaml").read_text(encoding="utf-8"))["base_url"]


def run_og(expr: str):
    node = shutil.which("node")
    if not node:
        pytest.skip("node not installed")
    code = f"import * as og from {json.dumps(OG_TS.as_uri())};\nconsole.log(JSON.stringify((() => {{ {expr} }})()));"
    r = subprocess.run([node, "--no-warnings", "--input-type=module", "-e", code],
                       capture_output=True, text=True, timeout=30, check=False)
    if r.returncode and "Unknown file extension" in r.stderr:
        pytest.skip("this node cannot strip TypeScript types")
    return r


def ok(expr: str):
    r = run_og(expr)
    assert r.returncode == 0, r.stderr[-500:]
    return json.loads(r.stdout)


def test_named_image_that_exists_is_used() -> None:
    got = ok('return og.resolveOg({id: "faq", og_image: "og-faq", og_alt: "A calm card."}, ["og-faq", "og-home"]);')
    assert got == {"ogImage": "assets/og-faq.png", "ogAlt": "A calm card.", "fallback": False}
    # ".png" in the entry is accepted too
    got = ok('return og.resolveOg({id: "faq", og_image: "og-faq.png", og_alt: "A."}, ["og-faq"]);')
    assert got["ogImage"] == "assets/og-faq.png"


def test_missing_image_falls_back_to_home_with_home_alt() -> None:
    got = ok('return og.resolveOg({id: "faq", og_image: "og-faq", og_alt: "Alt for a picture not there"}, ["og-home"]);')
    assert got == {"ogImage": "assets/og-home.png", "ogAlt": ok("return og.OG_DEFAULT_ALT;"), "fallback": True}


def test_no_og_image_uses_default() -> None:
    got = ok('return og.resolveOg({id: "x"}, ["og-home", "og-download"]);')
    assert got["ogImage"] == "assets/og-home.png" and got["fallback"] is False


@pytest.mark.parametrize("entry", ['{id: "x", og_image: "../secret"}', '{id: "x", og_image: "OG Home"}',
                                   '{id: "x", og_image: "og-faq"}'])
def test_bad_name_or_missing_alt_fails_loudly(entry: str) -> None:
    # bad names are typos (and a path guard), not "art not here yet"; an image that exists needs alt text
    r = run_og(f"return og.resolveOg({entry}, ['og-faq']);")
    assert r.returncode != 0 and "pages.yaml x" in r.stderr


def test_og_names_lists_only_og_pngs() -> None:
    assert ok('return og.ogNames(["og-home.png", "og-faq.png", "notes.txt", "og-x.svg", "logo.png", "og-..png"]);') \
        == ["og-faq", "og-home"]


def test_pages_yaml_og_entries_are_well_formed() -> None:
    pages = yaml.safe_load((ROOT / "site_src/pages.yaml").read_text(encoding="utf-8"))
    have = {p.stem for p in OG_DIR.glob("og-*.png")}
    assert {"og-home", "og-download"} <= have
    for p in pages:
        if p.get("og_image"):
            name = p["og_image"].removesuffix(".png")
            assert re.fullmatch(r"og-[a-z0-9]+(-[a-z0-9]+)*", name), p["id"]
            assert (p.get("og_alt") or "").strip(), f"{p['id']}: og_image needs og_alt"


def meta(page: str, prop: str) -> str:
    doc = (DIST / page).read_text(encoding="utf-8")
    m = re.search(rf'<meta property="{re.escape(prop)}" content="([^"]*)"', doc)
    assert m, (page, prop)
    return m.group(1)


@pytest.mark.skipif(not (DIST / "index.html").is_file(), reason="web/dist not built")
def test_build_uses_pages_yaml_og_and_publishes_every_image() -> None:
    assert meta("download/index.html", "og:image") == BASE + "assets/og-download.png"
    assert meta("download/index.html", "og:image:alt") == "Download Free My ID for Windows."
    assert meta("index.html", "og:image") == BASE + "assets/og-home.png"
    assert meta("faq/index.html", "og:image") == BASE + "assets/og-home.png"
    for png in OG_DIR.glob("og-*.png"):
        assert (DIST / "assets" / png.name).read_bytes() == png.read_bytes(), png.name


def _pages_og_alt() -> dict[str, str]:
    pages = yaml.safe_load((ROOT / "site_src/pages.yaml").read_text(encoding="utf-8"))
    return {p["out"]: p["og_alt"] for p in pages if p.get("og_alt")}


PAGES_OG_ALT = _pages_og_alt()


# WO-170..179 placement (Iris's art, 389138e); developer images redone to match the CLI and the setup-file page (7e80138).
WIRED = {
    "i-do-not-consent/index.html": "og-i-do-not-consent",
    "families/index.html": "og-families",
    "protect/credit-freeze/index.html": "og-credit-freeze",
    "guides/help-a-parent-remove-their-information/index.html": "og-guide-help-a-parent",
    "guides/spokeo/index.html": "og-guide-spokeo",
    "guides/whitepages/index.html": "og-guide-whitepages",
    "guides/beenverified/index.html": "og-guide-beenverified",
    "guides/intelius/index.html": "og-home",          # no og-guide-intelius.png yet: falls back
    "developers/cli/index.html": "og-developers-cli",
    "developers/config/index.html": "og-developers-config",
}


@pytest.mark.skipif(not (DIST / "index.html").is_file(), reason="web/dist not built")
@pytest.mark.parametrize(("page", "name"), sorted(WIRED.items()))
def test_wo17x_art_placed(page: str, name: str) -> None:
    assert meta(page, "og:image") == f"{BASE}assets/{name}.png"
    alt = meta(page, "og:image:alt")
    if name.startswith("og-guide-") and page.startswith("guides/") and "help-a-parent" not in page:
        assert alt.startswith("Free guide: how to remove yourself from ") and alt.endswith(", step by step.")
    if page.startswith("developers/"):   # CR #64: the rendered alt is exactly pages.yaml og_alt
        assert html.unescape(alt) == PAGES_OG_ALT[page.removesuffix("index.html")], page


def test_developer_pages_have_their_own_og_alt_in_pages_yaml() -> None:
    """Offline half of the check above: both developer pages define a describing alt."""
    for out in ("developers/cli/", "developers/config/"):
        assert len(PAGES_OG_ALT.get(out, "")) > 40, out
    assert PAGES_OG_ALT["developers/cli/"] != PAGES_OG_ALT["developers/config/"]


@pytest.mark.skipif(not (DIST / "index.html").is_file(), reason="web/dist not built")
def test_wo178_step_art_on_how_it_works() -> None:
    doc = (DIST / "how-it-works/index.html").read_text(encoding="utf-8")
    # The step art adds no script. Site-wide AdSense (web/scripts/ads.mjs) is the only script allowed.
    no_ads = re.sub(r'<script src="[^"]*ads-config\.js"></script>'
                    r'|<script async src="https://pagead2\.googlesyndication\.com/[^"]*"[^>]*></script>',
                    "", doc)
    assert "<script src" not in no_ads and "<script async src" not in no_ads
    for n in ("step-1-who", "step-2-sent", "step-3-checked"):
        assert f'assets/art/{n}-dark.svg" media="(prefers-color-scheme: dark)"' in doc, n
        assert re.search(rf'<img src="[^"]*assets/art/{n}-light\.svg"[^>]*width="320" height="250"[^>]*alt="[^"]+"', doc), n
        assert (DIST / f"assets/art/{n}-light.svg").is_file() and (DIST / f"assets/art/{n}-dark.svg").is_file()
