# WO-213 status

## Done

- Added `tests/codex/test_cx_review_card_a11y.py`, an offline real-Chromium suite for the `REVIEW_MATCH` dashboard card using only Jane Q Testperson and synthetic listing marker values.
- At 1024×768 and 1280×800 in light and dark themes, tests check sensible Tab order for “Open the page”, “Yes, this is me”, and “No, this is not me”; visible 3px keyboard focus; targets at least 44px; card body text at least 20px with 7:1 contrast; and headings/buttons with at least 4.5:1 contrast.
- Tests assert synthetic listing URL/name/location/relative/age values never appear in rendered page text. Yes/No actions are exercised with Enter and Space; each resulting flash is verified in a `role="status"` region. The page-open action is also exercised with both keys; its opener is stubbed so the external URL is never opened.
- Required pytest command — **37 passed**: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_review_card_a11y.py tests/test_wizard_review_match.py`.
- `ruff check tests/codex` — **passed**.
- No source defects found in the assigned behavior; existing flash markup uses `role="status"` (`src/freemyid/wizard/dashboard.py:357-358`).

## Next

- Owner review and merge.
- Physical assistive-technology announcement behavior is not measured; the test verifies the semantic live region in rendered browser output.

## Questions for the owner

- None.

## How to test

- Run from this worktree with `PYTHONPATH=$PWD/src` to satisfy SEC-124. The focused pytest command above used real Chromium and passed 37 tests; Ruff passed across `tests/codex`.
- Chromium required elevated execution in this environment because browser launch is denied by the sandbox. The test fixture aborts non-local requests and the opener is stubbed; no network or package installation was used.
