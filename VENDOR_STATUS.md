# WO-202 status

## Done

- Refreshed the families page with the shared `site-refresh.css` layer, readable sections, and ordered setup steps.
- Kept the families audience, core guidance, and existing routes; added the once-daily check qualifier that the PC must be on and the user signed in.
- Added a focused built-output regression test for page structure, heading and step order, key guidance, links, and the illustration's accessible text and dimensions.

## Next

- Run the required checks again after dependencies/build output are available.
- Complete rendered viewport, zoom, keyboard, contrast, and tap-target QA in a browser.
- In-house owner review of claims flagged below against D8.

## Questions for the owner

- D8 audit: this page retains source-backed existing claims that appear outside the narrow D8 allowed marketing claims list. Please review especially setup duration; state-law coverage and broker response timing; Windows certificate/SmartScreen behavior; email-provider setup; personal-data handling and disclosure; practice mode, human approval, notifications, receipts, and stopping/deletion behavior; safety/never-asks statements; and local-only/no-account/open-source statements. Existing source comments identify the cited product/docs sources. These are flagged for review, not independently reworded or presented as newly verified D8 claims.
- Browser QA and contrast ratios remain unverified because the build could not run and no rendered page was available.

## How to test

- `cd web && pnpm build` — blocked: `web/node_modules` is absent; token generation failed with `Error [ERR_MODULE_NOT_FOUND]: Cannot find package 'yaml' imported from .../web/scripts/gen-tokens.mjs`; pnpm warned that `node_modules` is missing. No install/network action was taken.
- `PYTHONPATH=src FREEMYID_REQUIRE_WEB_DIST=1 ../../.venv/bin/pytest -q tests/codex/test_cx_families_refresh.py` — attempted; 2 failed because `web/dist/families/index.html` does not exist (build unavailable).
- `ruff check tests/codex/test_cx_families_refresh.py` — passed: `All checks passed!`.
- `pnpm check` from `web/` — attempted; failed because `dist` does not exist (`ENOENT: no such file or directory, scandir 'dist'`); pnpm also warned `node_modules` is missing.

Manual source audit: refreshed page imports only the route-scoped refresh stylesheet; no inline script or client directive was added. Ordered steps are semantic `<ol>/<li>` markup. Shared CSS sets CTA buttons to at least 44px and uses existing tokens. Physical checks at 320/360/768/1280 CSS px, Windows 125%/150%, 200% zoom, keyboard focus, rendered contrast ratios, and actual tap-target dimensions could not be completed without the build/browser output.
