# WO-214 status

## Done

- Added the CLAUDE-048 review-card strings and outcome flashes to `docs/i18n/STRINGS.md`, including conditional Yes/No consequences, the stale-answer message, and the mismatched-answer no-change error.
- Added Assisted-card and proof-input copy, including optional local call notes and encrypted postal receipts, exact file types/size limits, manual-email context, and the no-send/no-change practice and fill messages.
- Added monitor command help, guardrail, previous-file/registry errors, plain-text summary and row formats, health tokens, dynamic detail templates, and new/removed broker labels.
- Added concise Latin-American Spanish suggestions for a possible match, review questions and answers, identity confirmation, practice mode, approval, mailing receipts, and call notes. Notes preserve uncertainty, consent and no-send meaning, using the established usted register.
- Corrected the two proof-input citations to `src/freemyid/wizard/proof_input.py` after review.
- Source citations were checked against this worktree. No product code changed; dynamic person/listing/profile values and registry-authored broker instructions remain excluded or represented as placeholders.

## Next

- Owner review; recheck file:line citations if source moves before merge.

## Questions for the owner

- None.

## How to test

- Final required rerun: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "i18n or doc"` — **476 passed, 6 skipped, 2,156 deselected, 1 xfailed**, 1 warning.
- The sandbox denied an unrelated local socket in `tests/test_cli_doctor.py::test_real_probe_reports_instead_of_raising`; the elevated rerun passed.
- No packages installed; no git or network use.
