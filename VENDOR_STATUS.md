# Vendor status

## Done

- Added offline regression coverage for `freemyid registry source`'s human-readable summary across `update`, `family`, `full`, and `sample` sources.
- Added exact output checks for ordered warning lines after the summary, using short synthetic warning messages so assertions do not depend on terminal wrapping.
- The registry loader, source, warning list, and root callback's `_harden_home()` and logging setup are monkeypatched. The tests do not touch the store, keyring, user files, or network. The existing `--plain` behavior was not changed.
- No product code or pre-existing tests were changed.

## Next

- Ready for owner review and merge.

## Questions for the owner

- None.

## How to test

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_cli_registry_source_text.py` — 5 passed.
- `../../.venv/bin/ruff check tests/codex/test_cx_cli_registry_source_text.py` — passed.
