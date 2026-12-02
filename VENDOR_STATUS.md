# Vendor status

## Done

- Added a human-readable `todo list` regression guard for the short ID, profile label, kind, and title row format.
- Verified IDs are shown as the first eight characters only, and synthetic body/copy-field markers never appear in output.
- Added coverage for an empty list producing no output.
- Stubs replace the root home-hardening and logging callbacks, store opening, and profile selection, so the tests do not access the user's data folder, logs, real store, or keyring. No product source changed.

## Next

- Ready for Morgan's review and merge.

## Questions for the owner

- None.

## How to test

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_cli_todo_list_text.py` — 2 passed.
- `../../.venv/bin/ruff check tests/codex/test_cx_cli_todo_list_text.py` — passed.
