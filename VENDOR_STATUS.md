# WO-116 vendor status

## Done
- Added only `tests/test_wizard_summary_print_layout.py`, `docs/vendor/summary-print-qa.md` and this status file.
- Owner update from CLAUDE-021: in-house fixed SUM-320 in commit 76410e6 (Nina); Morgan reports the unchanged 48-case WO-116 test passes all 48 cases against the fix with no xfails. This is an owner-reported rerun; Nora did not rerun the test.
- Offline Chromium matrix covers fake empty, single-site and 48-site summaries with long fake labels/site names; screen 320/640px and modeled A4/US Letter print content areas, light/dark.
- Verified distinct counts/status wording, visible screen print controls, hidden print controls/header, print text color, wrapping/geometry, computed row-break avoidance and many-site content exceeding one modeled sheet height.
- Found four consistent 320px table overflow cases. Assertions remain strict; no product edits or expected-failure markers were applied.
- No borrowed dependency links, app servers or stores were used. Browser contexts are closed and all commands have completed.

## Next
- Deliver WO-116 with the four pre-fix overflow failures documented; SUM-320 is fixed in-house per CLAUDE-021.
- Owner/reviewer completes actual print-preview pagination checks; computed print media is not physical-sheet verification.

## Questions for the owner
- The pre-fix single/many-site 320px overflow (322px document width; 305px summary scroll width vs 286px client width) was assigned and fixed as SUM-320, commit 76410e6, per CLAUDE-021. No xfails were added.
- Actual page boundaries, repeated column headings, orphans and printer output remain unverified. The QA document specifies a manual follow-up and does not claim PDF support.

## How to test
From `.vendor-wt/wo-116`:
- Pre-fix result: `PYTHONPATH=src ../../.venv/bin/pytest -q tests/test_wizard_summary_print_layout.py`: **44 passed, 4 failed, 1 warning in 3.86s**, with approved browser execution outside the sandbox. Morgan reports the same 48 cases pass after SUM-320 (76410e6); Nora did not rerun.
- Failing IDs: `test_summary_content_fits_without_horizontal_clipping[screen-narrow-light-single]`, `[screen-narrow-light-many]`, `[screen-narrow-dark-single]`, `[screen-narrow-dark-many]` in the new file.
- `../../.venv/bin/ruff check src tests`: **All checks passed**.
- Initial sandbox run skipped 48 cases because Chromium could not launch; not counted as verification. Existing Starlette/httpx deprecation warning remains.
- Browser: headless Playwright Chromium; JavaScript disabled. Print content boxes: A4 680 × 1009px, US Letter 703 × 943px, approximating 1.5cm margins. These are emulated print-media dimensions, not actual selected paper or a PDF feature.
- No build or dependency link needed. No git, package installs, external network, product edits, existing-test edits or shared-file writes.
