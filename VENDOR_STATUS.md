# Vendor status — WO-219

## Done
- Updated review-card English copy to “In practice mode no removal requests go out.” and explained to translators that practice mode still searches sites.
- Added Spanish suggestion “En el modo de práctica no se envían solicitudes de eliminación.” with usted-form guidance for surrounding instructions.
- Reviewed all 20 dashboard.py citations in STRINGS.md against source sections and checked their bounds. Updated stale ranges, affected action/navigation labels and the status sentence to match current source.
- Changed only STRINGS.md, GLOSSARY_ES.md and this worktree status. No WO-217 tests or product source changed.

## Next
- Owner review/merge and rerun the complete required selection where socket creation is permitted.

## Questions for the owner
- Required selection has one environment failure: tests/test_cli_doctor.py:171 creates a socket; sandbox raises PermissionError (Operation not permitted). This is not a clean full required-check pass.

## How to test
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "i18n or doc"` — 1 failed, 475 passed, 6 skipped, 2104 deselected, 1 xfailed, 1 warning in 4.68s. Failure is the socket-denied probe above.
- After final citation refinements: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "i18n or doc" --deselect tests/test_cli_doctor.py::test_real_probe_reports_instead_of_raising` — 475 passed, 6 skipped, 2105 deselected, 1 xfailed, 1 warning in 4.68s.
- Manual dashboard citation review plus local bounds check: 20 references valid. Citation existence does not prove translation accuracy; Spanish remains a suggestion for human review, not a shipped Spanish interface.
