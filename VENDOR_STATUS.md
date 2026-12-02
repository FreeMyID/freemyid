# WO-112 vendor status

## Done
- Added only `tests/test_wizard_flow_a11y_browser.py` and this status file. Existing accessibility tests and all product files remain unchanged.
- Reused the existing Chromium, local server, navigation and local-only request-routing helpers. Fake Pat Testperson draft values only; tests never finish/save a profile, set up mail, test connections, install background jobs or submit to brokers.
- Added 12 real-browser cases across 320px and 640px effective viewports, each in light and dark modes. A 640px viewport represents reflow of a 1280px window at 200%; actual OS/browser zoom was not manipulated.
- All eight reflow/label/target and keyboard/focus cases pass in the final required suite. Four invalid-name error-association cases expose the confirmed in-house defect SEC-98 and are now strict expected failures, explicitly authorized in CLAUDE-014 and the main-checkout WO-112 amendment.
- Applied the exact authorized `pytest.mark.xfail(strict=True, reason="SEC-98: wizard field errors lack aria-invalid/aria-describedby")` to only `test_wizard_validation_error_is_associated_with_its_field`. Its assertions remain intact; no other test has an expected-failure marker added.
- No dependencies or symlinks were needed or borrowed. All test commands have finished; browser contexts and local servers were stopped by their fixture cleanup.

## Coverage matrix

| Check | Representative steps | Themes/viewports | Final result |
| --- | --- | --- | --- |
| No sideways scrolling; labels connected to inputs; non-inline controls at least 44px wide/tall | consent, name, address, about; optional disclosures expanded and collapsed | light/dark, 320/640 | Four parametrized cases passed |
| Skip link reaches main; expected form tab order; nontransparent focus outline at least 3px | name, address, about; disclosures closed | light/dark, 320/640 | Four parametrized cases passed |
| Server validation returns visible alert and marks/references invalid field | name, first name containing only a space; fake last name | light/dark, 320/640 | Four strict expected failures for SEC-98: missing `aria-invalid` |

## Next
- Owen/Nora review this test-only delivery and hand it to the owner for commit/PR/in-house review.
- In-house wizard-packager fixes SEC-98 and removes the authorized strict expected-failure marker so the test becomes the permanent regression guard. No product fix was attempted under this work order.

## Questions for the owner
- None blocking. Real Chromium confirms an invalid-name POST returns HTTP 400 and a visible `role=alert`, while `#first` has no `aria-invalid` attribute. Source inspection also shows generic error alerts are not linked to fields through `aria-describedby` or `aria-errormessage`. Owner confirmed this as SEC-98 and assigned its product fix in-house.

## How to test
From `.vendor-wt/wo-112`:
- Final exact required command: `PYTHONPATH=src ../../.venv/bin/pytest -q tests -k wizard` — **183 passed, 1124 deselected, 4 xfailed, 1 warning in 31.26s**, with approved execution outside the sandbox for Chromium and localhost fixtures. Exit 0; no setup errors or unexpected passes.
- Prior exact required run before the owner-authorized marker: **4 failed, 183 passed, 1124 deselected, 1 warning in 37.63s**. The expected-failure IDs are `tests/test_wizard_flow_a11y_browser.py::test_wizard_validation_error_is_associated_with_its_field[light-320]`, `[dark-320]`, `[light-640]`, `[dark-640]`. Each fails at `aria-invalid` being absent rather than `true`, after its HTTP 400 and visible-alert assertions pass.
- `../../.venv/bin/ruff check src tests` — **All checks passed**.
- Initial sandbox targeted command: `PYTHONPATH=src ../../.venv/bin/pytest -q tests/test_wizard_flow_a11y_browser.py` — 12 skipped because Chromium could not launch in the sandbox. Skips are not reported as successful browser verification.
- Approved targeted run of that command — 4 failed, 7 passed, 1 setup error, 1 warning in 115.20s. The lone setup error was the existing `_open` helper's first light/320 page navigation timing out after 30s. That case passed in the final exact suite; no extra rerun or helper modification was needed.
- Existing Starlette/httpx deprecation warning remains. No screen reader, actual desktop zoom, color-contrast measurement or inline-text-link 44px audit was performed. Focus checks inspect computed outlines and tab order, not assistive-technology announcements.
- No build required for this test-only local wizard task; no git, network to external services, installs, product edits or shared-file writes performed.
