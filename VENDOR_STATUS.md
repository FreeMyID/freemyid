# Codex vendor status — WO-130 / Hannah Cole

## Done
- Added `tests/codex/test_cx_setup_from_yaml.py` only.
- Added four successful `setup --from ... --check` fixtures covering the documented name, person, address, permissions, mailbox, email-mode and schedule fields; a file-based password reference; the Proton fingerprint field; and a fake authorized-agent attachment. Every value is obviously fake.
- Added nine malformed/secret-field cases. They assert usage exit 2, a field/message, no secret-value echo, and no database created in the temporary `FREEMYID_HOME`.
- No profile was saved, no scheduler was installed, and no product/schema files changed.
- Focused pytest: **13 passed in 0.37s**. Ruff passed.

## Next
- Owner review.

## Questions for the owner
- None.

## How to test
- `PYTHONPATH=src python3 -m pytest -q tests/codex/test_cx_setup_from_yaml.py` — 13 passed.
- `ruff check tests/codex/test_cx_setup_from_yaml.py` — passed.
