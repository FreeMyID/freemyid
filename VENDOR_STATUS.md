# WO-115 vendor status

## Done
- Added only `tests/test_web_header_navigation.py` and this worktree status. No header, product, styles, scripts, existing tests or `tools/site_shots.py` edits.
- Added eight phone-menu cases at 320/360/390/414px, light/dark, plus two desktop-navigation cases at 1280px, light/dark.
- Tests use existing offline built-file serving/browser and keyboard helpers with JavaScript disabled. External requests are aborted; no localhost server or package installation is needed.
- Phone cases verify native popover support, visible toggle, hidden fallback, Enter and Space opening, visible links staying inside the viewport, no horizontal scrolling, sequential keyboard access to each link, visible keyboard focus, Escape closing and return of focus to the toggle. Mobile link labels/targets match the built desktop navigation.
- Desktop cases verify visible inline navigation, keyboard reachability/focus and hidden phone controls/panel.
- No real product defects found and no expected-failure markers added. The accepted tab-out closure limitation was intentionally not asserted.
- Removed the borrowed main dependency symlink and verified its absence. All commands finished; browser contexts were closed by fixtures.

## Next
- Owen/Nora review the two allowed paths and post one delivery handoff for owner commit, PR and in-house review.

## Questions for the owner
- None blocking. These checks exercise native Chromium popovers; older browsers' details fallback, screen-reader announcements and actual browser-chrome zoom were not verified or simulated.

## How to test
From `.vendor-wt/wo-115`:
- `pnpm --dir web build`: PASS; 57 generated pages, CSP tightened on 62 HTML files. Existing Shiki/CSP configuration warning remains.
- `pnpm --dir web check`: PASS; 62 HTML files, 56 indexable; CSP/link/budget checks passed.
- `python3 web/scripts/content_check.py web/dist`: PASS; private host-hash scan unavailable because its private input is absent in the worktree.
- `PYTHONPATH=src ../../.venv/bin/pytest -q tests/test_web_header_navigation.py`: **10 passed in 2.55s** with approved browser execution outside the sandbox.
- `../../.venv/bin/ruff check src tests`: **All checks passed**.
- Initial sandbox execution of the same pytest command produced 10 setup errors at Chromium launch (`Operation not permitted`), before any UI assertion ran. The exact command passed after approved escalation; no assertion or product changes were needed.
- Existing suites were not rerun broadly for this isolated new test file. No git, network access to services, dependency installation, protected-area edits or shared status/channel writes were performed.

To rebuild, borrow main-checkout `web/node_modules` through a symlink resolving inside the main repository, then remove only that borrowed link afterward.
