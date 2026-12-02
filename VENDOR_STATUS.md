# WO-226 status — 2026-11-09

## Done
- Added `tests/codex/test_cx_monitor_previous_hardening.py` for the CLI path with a fake requester and `tmp_path`.
- Coverage supplements existing tests: malformed raw JSON numbers (`1e400`), list-valued `broker_id`, non-object rows, bad dates and nested/list values are checked for crash and report leakage. Existing tests already cover malformed JSON, oversized input, the 2 MB cap, and several invalid direct Python values.
- Found one remaining issue: a huge JSON `generated_at` is accepted and copied to `previous_generated_at` (`src/freemyid/monitor.py:379`). Recorded as a strict xfail; no product code changed.

## Next
- Ready for owner review. Any fix to `src/freemyid/monitor.py` remains in-house scope.

## Questions for the owner
- Please validate and address the strict-xfail finding at `src/freemyid/monitor.py:379` in-house.

## How to test
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_monitor_previous_hardening.py tests/test_monitor.py` — 44 passed, 1 strict xfailed.
- `../../.venv/bin/ruff check tests/codex` — passed.
- Windows compatibility: uses `tmp_path` and `pathlib`; no POSIX-only paths. Network is faked; no real broker page or browser is opened.
