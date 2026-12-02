# WO-227 status — 2026-11-09

## Done
- Added `tests/codex/test_cx_cli_search_engines.py` with multi-profile state-isolation checks for list, done, undo, and open. It verifies ambiguous profile selection exits with usage code 2 without changing state.
- Stubbed the browser opener and verified Google/Bing open calls use only their expected official HTTPS checklist URLs. The unrelated checklist entry is excluded from guided output by checking the exact step IDs.
- Reviewed existing `tests/test_cli_search_engines.py` and `tests/test_search_engines.py` plus Codex search-engine references; they already cover individual text/JSON actions, round trips, aliases, exit codes and official URL filtering. This work adds the missing CLI per-profile contract without duplicating those guards.
- Only fake profile labels and synthetic checklist entries are used. No product code changed and no real browser or network was used.

## Next
- Ready for in-house review. No implementation beyond the assigned test suite.

## Questions for the owner
- None.

## How to test
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_cli_search_engines.py` — 2 passed.
- `../../.venv/bin/ruff check tests/codex` — passed.
- Tests were run from `.vendor-wt/wo-227`; no Windows runner was available here. The tests use the project's isolated temporary store fixture and contain no hard-coded filesystem paths; owner CI should confirm Windows compatibility.
