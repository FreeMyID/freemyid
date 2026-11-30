"""Let Google AdSense run on the download page only (owner decision 2026-11-30; web/scripts/ads.mjs).

The zone's response-header transform rule sets a strict Content-Security-Policy on every path
(tools/cloudflare_headers.py). Browsers enforce the header and the page's meta CSP together, so the
header alone would block the ad code. This script:
  1. narrows the existing security-header rule to every path EXCEPT the download page, unchanged;
  2. adds a second rule for the download page with the same headers, but a CSP that keeps only the
     rules a meta tag can't set (frame-ancestors) plus object/base/form. Script, frame, image and
     style rules for that page come from its meta CSP (web/scripts/tighten-csp.mjs + ads.mjs).

Usage: python tools/cloudflare_ads_headers.py            dry run (prints the change, writes nothing)
       python tools/cloudflare_ads_headers.py --apply    save a backup, then PUT the rules
       add --everywhere for site-wide auto ads (owner, 2026-11-30): one rule on every path with the
       ad-page header CSP; run again without it to go back to download-page-only ads
       python tools/cloudflare_headers.py --rollback FILE   PUT the rules saved in FILE back
Idempotent: re-running updates the download rule in place. Token handling as in cloudflare_headers.py.
"""
import copy
import json
import os
import sys
import time

from cloudflare_headers import CFG, PHASE, ZONE, api, errs
from cloudflare_headers import CSP as STRICT_CSP

# /download/ and the A/B/C test arm copies /x/<arm>/download/ (free-plan functions only, no regex)
DOWNLOAD = ('(http.request.uri.path in {"/download" "/download/" "/download/index.html"} or '
            '(starts_with(http.request.uri.path, "/x/") and ends_with(http.request.uri.path, "/download/")))')
AD_CSP = "object-src 'none'; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
AD_DESC = "Free My ID security headers (download page, AdSense)"


def main() -> None:
    apply = "--apply" in sys.argv
    z = api("GET", f"/zones?name={ZONE}")
    if not z.get("success") or not z["result"]:
        sys.exit(f"cannot read zone: {errs(z)}")
    path = f"/zones/{z['result'][0]['id']}/rulesets/phases/{PHASE}/entrypoint"
    cur = api("GET", path)
    if not cur.get("success"):
        sys.exit(f"cannot read ruleset: {errs(cur)}")
    old = cur["result"].get("rules", [])
    keep = ("id", "expression", "description", "action", "action_parameters", "enabled")
    new = [{k: r[k] for k in keep if k in r} for r in old if r.get("description") != AD_DESC]
    base = [r for r in new if "X-Frame-Options" in r.get("action_parameters", {}).get("headers", {})]
    if len(base) != 1:
        sys.exit(f"expected exactly one security-header rule, found {len(base)}; not changing anything")
    base = base[0]
    if "--everywhere" in sys.argv:
        # every page loads AdSense: its meta CSP does the work; the header keeps frame-ancestors etc.
        base["expression"] = "true"
        base["action_parameters"]["headers"]["Content-Security-Policy"] = {"operation": "set", "value": AD_CSP}
    else:
        base["expression"] = f"not {DOWNLOAD}"
        base["action_parameters"]["headers"]["Content-Security-Policy"] = {"operation": "set", "value": STRICT_CSP}
        ad = copy.deepcopy(base)
        ad.pop("id", None)
        ad["description"] = AD_DESC
        ad["expression"] = DOWNLOAD
        ad["action_parameters"]["headers"]["Content-Security-Policy"] = {"operation": "set", "value": AD_CSP}
        new.append(ad)
    for r in new:
        hdrs = r["action_parameters"]["headers"]
        print(f"rule: {r.get('description')}\n  when: {r['expression']}\n  CSP: "
              f"{hdrs.get('Content-Security-Policy', {}).get('value')}")
    if not apply:
        print("dry run; nothing written")
        return
    os.makedirs(CFG, exist_ok=True)
    bak = os.path.join(CFG, f"cf_headers_backup_{time.strftime('%Y%m%d-%H%M%S')}.json")
    fd = os.open(bak, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
    with os.fdopen(fd, "w") as f:
        json.dump(old, f)
    print("backup saved:", bak, "(rollback: python tools/cloudflare_headers.py --rollback FILE)")
    r = api("PUT", path, {"rules": new})
    print("applied" if r.get("success") else f"FAILED: {errs(r)}")
    sys.exit(0 if r.get("success") else 1)


if __name__ == "__main__":
    main()
