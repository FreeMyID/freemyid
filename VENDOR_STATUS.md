# WO-128 vendor status

## Done
- Added `tests/codex/test_cx_registry_properties.py` only. It uses the repository's clearly fake `registry_min.yaml` fixture and temporary files; no full/private registry or network access.
- Added deterministic validation cases for the fake fixture, unknown fields, wrong root/broker types, malformed YAML/root shapes, duplicate IDs, invalid URLs/hosts, the file-size cap, and preservation of the working cache when an invalid install is rejected.
- No product files changed and no xfails were needed.

## Next
- Ready for owner review.

## Questions for the owner
- None.

## How to test
- `PYTHONPATH=src ../../.venv/bin/pytest -q tests/codex/test_cx_registry_properties.py` — **17 passed in 0.43s**.
- `../../.venv/bin/ruff check tests/codex/test_cx_registry_properties.py` — **All checks passed**.
- No network, package installs, git operations, or full-registry reads were used.
