"""Run the v2 checker (tools/site_check.py) on the v3 build: copy rules (POSITIONING banned phrases),
private-registry leak scans, links, meta, CSP presence, img attributes.

    python web/scripts/content_check.py web/dist [--tools DIR]

The one v2 rule v3 knowingly differs on: v2 has no JavaScript at all, so it flags every inline
<script>. v3 pages with islands carry Astro's inline island bootstrap, which check-site.mjs verifies
is covered by a sha256 hash in that page's CSP. Only that message is filtered, and only on pages
that load an island (astro-island element present).
--tools points at another checkout's tools/ (for example the main checkout, which has the
private host-hash list and the full registry for the leak scan). Stdlib only.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


ADSENSE_SRC = (
    "https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-1256414073678403"
)


def _csp(page: Path) -> str:
    m = re.search(r'http-equiv="Content-Security-Policy" content="([^"]*)"', page.read_text("utf-8"))
    return m.group(1) if m else ""


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("dist", type=Path)
    ap.add_argument("--tools", type=Path, default=ROOT / "tools")
    a = ap.parse_args()
    sys.path.insert(0, str(a.tools.resolve()))
    import site_check

    cfg = (ROOT / "site_src" / "site.yaml").read_text(encoding="utf-8")
    base_url = re.search(r"^base_url:\s*(\S+)", cfg, re.MULTILINE).group(1)  # type: ignore[union-attr]
    base_path = re.search(r"^base_path:\s*(\S+)", cfg, re.MULTILINE).group(1)  # type: ignore[union-attr]
    errors = site_check.check_site(a.dist, base_url, base_path)
    kept = []
    ad_notes = 0
    for e in errors:
        page, _, msg = e.partition(": ")
        # Second knowing difference: pages carry Google AdSense (web/scripts/ads.mjs,
        # owner decision 2026-11-30). check-site.mjs checks its exact script URL and CSP; here only the
        # AdSense loader and the ad page's inline-style allowance are let through, nothing else.
        if ADSENSE_SRC in (a.dist / page).read_text("utf-8") and (
            msg == f"asset from another origin: {ADSENSE_SRC}"
            or msg == "CSP must not allow unsafe-inline/unsafe-eval"
            and "unsafe-" not in re.sub(r"style-src [^;]*", "", _csp(a.dist / page))
        ):
            ad_notes += 1
            continue
        if msg == "inline <script> that is not JSON-LD":
            html = (a.dist / page).read_text(encoding="utf-8")
            if "<astro-island" in html:
                continue
        kept.append(e)
    for e in kept:
        print("ERROR:", e)
    leak_scan = "on" if site_check.private_host_hashes() else "OFF (no tools/private_host_hashes.txt here)"
    print(f"site_check on {a.dist}: {len(errors) - len(kept) - ad_notes} island-script notes and "
          f"{ad_notes} AdSense loader/style notes filtered, "
          f"host-hash leak scan {leak_scan}. {'OK' if not kept else str(len(kept)) + ' problem(s)'}")
    return 1 if kept else 0


if __name__ == "__main__":
    raise SystemExit(main())
