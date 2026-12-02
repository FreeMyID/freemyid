# Codex vendor status — WO-132 / Hannah Cole

## Done
- Added `tests/codex/test_cx_app_a11y_sweep.py` only. It covers screens missing from the existing browser checks: profile summary, mailbox settings, new-draft mailbox, and wizard finish.
- Uses the existing fake profile/browser fixtures and local-only routing. The new-draft path uses fake values and advances to the finish screen without saving the profile, connecting a mailbox, or sending anything.
- Checks one h1, visible form labels, no positive `tabindex`, horizontal overflow, traversal of visible keyboard stops, and a visible 3px focus outline at 320px and 640px in both themes. 640 CSS pixels models 200% reflow from 1280; it is not an actual browser or OS zoom test.
- Focused browser test after approved execution: **16 passed, 1 existing Starlette/httpx deprecation warning in 17.82s**. The initial sandbox run skipped all 16 cases because Chromium raised `TargetClosedError`; the same test command succeeded outside the sandbox. No expected failures or product edits.
- Ruff passed for the new test file.

## Next
- Owner review. Actual Windows high-contrast, assistive-technology, and native 200% zoom behavior remain unverified.

## Questions for the owner
- None.

## How to test
- `PYTHONPATH=src python3 -m pytest -q -rs tests/codex/test_cx_app_a11y_sweep.py` — 16 passed, 1 warning (approved browser execution).
- `ruff check tests/codex/test_cx_app_a11y_sweep.py` — passed.
- Initial sandbox pytest attempt: 16 skipped because Playwright Chromium raised `TargetClosedError`; not counted as a pass.
