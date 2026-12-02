# Vendor status

## Done

- Added source citation checks for the four WO-217 developer and localization documents.
- The check validates repository-relative file references and line bounds, and reports document and citation for malformed or unresolved references.
- Citation validity confirms only that the file and lines exist; it does not establish semantic accuracy.

## Next

- Ready for owner review and delivery.

## Questions for the owner

- None.

## How to test

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_dev_source_citations.py` — 14 passed.
- `../../.venv/bin/ruff check tests/codex` — passed.
