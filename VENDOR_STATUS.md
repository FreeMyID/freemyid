# Codex vendor status — WO-205 — Kai Nakamura

## Done
- Rebuilt `/safety/` as a calm, readable page using `site-refresh.css` and `.site-refresh`; the existing Base, header, footer, sources, approved copy, anchors, and destination links remain in place.
- Used the merged conceptual `local-computer.svg` in the hero. It illustrates an idea and does not depict the app.
- Added `tests/codex/test_cx_safety_refresh.py` to guard the built route's scoped refresh, anchor order, key safety explanations, and developer/download navigation.
- No new product claims were added; the existing approved copy and source notes were carried forward. No security/privacy behavior or shared styles changed.

## Next
- Morgan should run `tools/vendor.sh webcheck` after dependencies are available, then the focused pytest can run against `web/dist` and the page can receive browser/keyboard/zoom review.
- Return issue #188 for Morgan's review; no changes outside the WO paths were made.

## Questions for the owner
- Please run the offered `webcheck`; `web/node_modules` and `web/dist` are absent in this worktree.
- Visual contrast, target-size, Windows scaling, 200% zoom, and keyboard checks remain unverified until the page can be built and opened.

## How to test
- `cd web && pnpm build`: blocked; `ERR_MODULE_NOT_FOUND` for package `yaml` imported by `web/scripts/gen-tokens.mjs` because `web/node_modules` is absent. No packages were installed.
- `PYTHONPATH=src FREEMYID_REQUIRE_WEB_DIST=1 ../../.venv/bin/pytest -q tests/codex/test_cx_safety_refresh.py`: 2 failures because `web/dist/safety/index.html` does not exist after the blocked build.
- `ruff check tests/codex/test_cx_safety_refresh.py`: passed after import-order correction.
- `pnpm check`: blocked; `ENOENT` scanning `web/dist` because the build could not produce it.
- Manual source review confirmed existing copy/anchor destinations and use of token-backed refresh components. Browser-level checks were not possible without build output.
