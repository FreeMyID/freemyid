# Vendor status

## Done

- Added a synthetic, offline guard for the human-readable exposure output: confirmed and possible labels, listing URLs, the manual-check heading/reason/URL, and not-found counts for one and multiple sites.
- Stubbed home hardening, logging setup, store access, profile selection, registry access, scanning, trend lookup, and search-engine footer. No network, keyring, user files, or real broker data are used.
- No product source changes or defects found.

## Next

- Ready for owner review.

## Questions for the owner

- None.

## How to test

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_cli_exposure_text.py` — 3 passed.
- `../../.venv/bin/ruff check tests/codex/test_cx_cli_exposure_text.py` — passed.
