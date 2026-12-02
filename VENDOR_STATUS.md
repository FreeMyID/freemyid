# WO-228 status — 2026-11-09

## Done
- Added `tests/codex/test_cx_proof_note_a11y.py` for the optional call note on a fake phone-call to-do. It reuses the Chromium fixture and navigation helper from the review-card test.
- Coverage checks the visible label/input association, keyboard order, 44px targets, 20px minimum label/control/button text, light/dark contrast, completion announcement through `role="status"`, and seeded-value privacy.
- Added a strict xfail for the existing call-note safety hint below 20px. Finding: `.hint` is `0.9rem` in `src/freemyid/wizard/static/style.css:98` (18px at the default 20px root font).
- No product code changed; fake values use synthetic markers and example.invalid.

## Next
- Ready for owner review. Rerun the required browser suite in an environment where Playwright Chromium launches; this worktree's browser fixture returned `TargetClosedError`, so the browser assertions and strict xfail were skipped locally, not verified.

## Questions for the owner
- Can in-house run the required browser suite in the review environment? Local Playwright Chromium launch returns `TargetClosedError`.

## How to test
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_proof_note_a11y.py` — exit 0; 5 skipped because Playwright Chromium was unavailable (`TargetClosedError`); one third-party deprecation warning. No test was counted as passing.
- Diagnostic: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q -rs tests/codex/test_cx_proof_note_a11y.py` — 5 skipped, same reason.
- `../../.venv/bin/ruff check tests/codex` — passed.
