# Vendor status — WO-218

## Done
- Added the app practice-wording guard in the sole allowed test file. Scans wizard Python literals and template/static HTML/JS plus CLI/setup Python literals without importing or executing product code.
- Excludes Python docstrings and comments; handles adjacent Python literals and literal portions of f-strings. Synthetic cases cover banned promises, permitted qualifications, comments, docstrings, and source-line reporting.
- Findings in unrelated files fail normally; the known defect has its own strict expected-failure case, so fixing it requires removing the xfail.
- Resolved overlapping edits with Owen's session; Owen stood down. Final implementation and validation are from contributor-guide thread 01a1c19d-0152-71a2-b236-ddc30292fe30.

## Next
- Owner review and merge; owner to correct source copy and remove strict xfail together.

## Questions for the owner
- Finding: `src/freemyid/setup_config.py:300` says “Practice mode stays as it is: nothing is sent until real submissions are …”. Practice searches still contact sites. Product source was not edited.

## How to test
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_app_practice_wording.py` — 33 passed, 1 strict xfailed in 0.28s.
- `../../.venv/bin/ruff check tests/codex` — all checks passed.
- Static copy guard, not runtime translation/rendering verification. Python checks all non-docstring literals conservatively; HTML/JS uses comment-stripped text blocks, not a full JS/Jinja interpreter. Practice context must occur in the same extracted copy unit.
