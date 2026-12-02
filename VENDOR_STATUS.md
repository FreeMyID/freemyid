# WO-197 — delivered for owner review — 2026-11-08

## Done
- CLAUDE-040 GO; completed developer hub in the owner-prepared worktree, within assigned page/test/status paths.
- Preserved platform readiness, examples, section anchors and meaningful illustration alternatives; qualified once-a-day checks with computer-on and signed-in conditions.
- Imported the reviewed scoped foundation; replaced gradient headers and reveal decoration with calm sections. Shared Header/Footer/Base, tokens and components remain untouched.
- Frontmatter fences preserved. Compared refreshed output against main: existing IDs, hrefs, approved content and script payloads remain. The only copy change is WO-197's authorized daily-check qualifier; guide step numerals become native list markers.
- Added the approved refresh button class at page call sites to prevent scoped link color from overriding CTA ink. Existing CTA labels/destinations remain. Existing tokens provide badge ink; no new color literals or claims.
- D8: approved source-cited copy retained under CLAUDE-040; no new product claims. Article text and source notes are unchanged.

## Next
- Owner reviews and merges. WO-204 opens after all five page WOs merge. No git, push, package installation, external network, merge or publication performed.

## Questions for the owner
- No implementation blocker. Manual visual review/screenshots, actual Windows display settings, browser chrome zoom and screen-reader speech remain unverified. Browser cases emulate widths/scales, not actual OS controls.

## How to test
From `.vendor-wt/wo-197`:
- `(cd web && pnpm build && pnpm check)` — PASS: 62 generated routes, CSP tightened on 67 HTML files, site checker OK. Existing Shiki CSP configuration warning emitted; final CSP/site checks pass.
- `PYTHONPATH=src FREEMYID_REQUIRE_WEB_DIST=1 ../../.venv/bin/pytest -q tests/codex/test_cx_developer_hub_refresh.py` — 15 passed.
- `../../.venv/bin/ruff check tests/codex/test_cx_developer_hub_refresh.py` — PASS in final five-file Ruff run.
- `PYTHONPATH=src FREEMYID_REQUIRE_WEB_DIST=1 ../../.venv/bin/pytest -q tests/test_web_developer_release_status.py tests/test_web_developer_first_run.py` — 13 passed.
- Chromium browser cases use the project's hermetic route handler: local build files only; other requests aborted; JavaScript disabled. Both themes, 320/360/768/1280 CSS px, 1024 at 1.25x, 1280 at 1.5x, 640 at 2x. Checks cover page overflow, >=20px body text, >=44px visible targets, keyboard focus/disclosure behavior and computed contrast >=7:1 body / >=4.5:1 headings/controls. FAQ answers opened for contrast and target checks.
- Chromium could not launch inside the sandbox; user-approved outside-sandbox test commands passed.
- Dependency symlink is absent at final verification; build output remains locally. Rebuilds need the owner-approved dependency link again. No dependency installation.
