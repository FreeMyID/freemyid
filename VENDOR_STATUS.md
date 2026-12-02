# Vendor status

## Done

- Added `docs/i18n/TRANSLATION_GUIDE.md` as a future translator handoff, grounded in the existing string inventory and Spanish glossary.
- Covered placeholders and plural/count meaning; possible-match uncertainty; practice mode still searching; per-site scope and conditions; excluded credential/security material; native-speaker and product-owner review; and the fact that Spanish UI is not shipped.
- Checked the guide's file:line citations against the current inventory/glossary. No existing docs, UI translations, product code, or source strings changed.

## Next

- Ready for owner review.

## Questions for the owner

- None blocking. Native Latin-American Spanish and product-owner review are required before translated copy is adopted.

## How to test

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "i18n or doc"` — 485 passed, 6 skipped, 2,165 deselected, 1 xfailed; one third-party deprecation warning. The repository link audit reported six external links not fetched (offline).
