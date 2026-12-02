# Vendor status

## Done
- WO-133: added table-driven nickname, surname punctuation, diacritic, apostrophe, initial, suffix, and SEC-103 matcher tests using fake names.
- One strict xfail records suffix III matching: `src/freemyid/engine/matcher.py:133` builds name variants from first and last names without the suffix, leaving this identical-name case at 87.5, below the 88 threshold.

## Next
- Owner review and integration; the suffix xfail should be removed after matcher support is added.

## Questions for the owner
- Please decide whether the matcher should treat a suffix such as III as part of the name variant.

## How to test
- `PYTHONPATH=src python3 -m pytest -q -rs tests/codex/test_cx_name_variants.py` — 35 passed, 1 strict xfailed.
- `python3 -m ruff check tests/codex/test_cx_name_variants.py` — all checks passed.
- All names and contact details are fabricated; tests use local matcher code only.
