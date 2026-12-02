# Codex vendor status — WO-169

## Done
- Read WO-169's instructions supplied by Nora. Its work-order file is not present inside this prepared worktree; implementation follows the exact allowed paths and acceptance criteria supplied in the dispatch.
- Reviewed existing CLI error coverage in `tests/test_cli*.py` and `tests/codex/test_cx_cli_json_contract.py` before writing tests.
- Existing coverage includes: JSON-enabled leaves reject unknown options with exit 2 and empty stdout in `test_cx_cli_json_contract.py`; setup prefill rejects `--web` plus `--prefill`; setup-from covers invalid import data; search-engines covers unknown nested actions, missing IDs, and profile-related usage errors. WO-169 therefore skips unknown-option and `--json` usage-error cases, plus those setup/import/search-engines shapes.
- Added a table-driven contract for an unknown root command, missing required `fill` broker argument, and invalid integer `fill --timeout` value. Each invocation uses Click's in-process runner and an isolated temporary `FREEMYID_HOME`; no store is opened.
- Focused test: `PYTHONPATH=src python3 -m pytest -q tests/codex/test_cx_cli_malformed.py` — 3 passed.
- Ruff: `ruff check tests/codex/test_cx_cli_malformed.py` — passed.

## Next
- Ready for Nora's review and owner handoff.

## Questions for the owner
- `docs/vendor/WO-169.md` is absent from this worktree; Nora dispatched the full acceptance criteria and allowed paths. Please include the work-order file in this export if a local copy is required for review.

## How to test
- `PYTHONPATH=src python3 -m pytest -q tests/codex/test_cx_cli_malformed.py`
- `ruff check tests/codex/test_cx_cli_malformed.py`
