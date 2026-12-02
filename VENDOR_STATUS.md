# WO-229 status — 2026-11-09

## Done
- Added `tests/codex/test_cx_large_text_pages.py` to cover the acceptance gaps beyond the existing `tests/test_wizard_large_text.py` guard: narrow dark mode, 1024px light and dark modes, and persistence through a page reload. Each mode checks Today, More, profile, and profile-site pages.
- No product code changed. No overflow finding was observed because the browser tests could not launch Chromium in this environment.

## Next
- Ready for owner review and execution in CI or an environment where Playwright Chromium launches. The visual/layout assertions are not verified locally because all three parameter cases skipped.

## Questions for the owner
- The required browser verification is pending an environment with working Playwright Chromium; the runner returned `TargetClosedError` at launch.

## How to test
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_large_text_pages.py` — 3 skipped because Playwright Chromium was unavailable (`TargetClosedError: BrowserType.launch: Target page, context or browser has been closed`); one Starlette/httpx deprecation warning.
- `../../.venv/bin/ruff check tests/codex` — passed.
