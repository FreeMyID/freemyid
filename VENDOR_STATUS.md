# WO-225 status — 2026-11-09

## Done
- Updated `docs/i18n/STRINGS.md` with the revised setup-screen and dashboard practice-mode wording, plus first-start splash and installer completion/launch text.
- Updated `docs/i18n/GLOSSARY_ES.md` with safety-preserving practice-mode explanations and usted-form Spanish suggestions for practice and Windows startup messages. These are translator suggestions only; Spanish UI is not shipped.
- Rechecked source citations through the required documentation selection.

## Next
- Ready for owner review and merge. No product code changed.

## Questions for the owner
- None.

## How to test
- Required: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_dev_source_citations.py tests -k "i18n or doc or citation"` — 521 passed, 6 skipped, 2,147 deselected, 1 xfailed; one failure in unrelated `tests/test_cli_doctor.py::test_real_probe_reports_instead_of_raising`, where creating a socket is blocked by the sandbox (`PermissionError: Operation not permitted`).
- Rerun excluding that environment-dependent socket test: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_dev_source_citations.py tests -k "(i18n or doc or citation) and not real_probe"` — 521 passed, 6 skipped, 2,148 deselected, 1 xfailed.
