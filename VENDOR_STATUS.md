# Vendor status

## Done
- WO-131: added Click-introspected JSON command discovery, usage-error stdout/exit-code checks for every discovered JSON command, and success JSON object checks for isolated read-only commands.

## Next
- Owner review and integration.

## Questions for the owner
- None.

## How to test
- `PYTHONPATH=src python3 -m pytest -q tests/codex/test_cx_cli_json_contract.py` — 23 passed.
- `python3 -m ruff check tests/codex/test_cx_cli_json_contract.py` — all checks passed.
- Success checks use fake/deterministic scheduler data; no live browser, network, or scheduler interaction.
