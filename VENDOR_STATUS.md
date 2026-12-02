# VENDOR_STATUS

## WO-238 (issue pending)

### Done
- Added `tests/codex/test_cx_sec_wizard_post_guard.py` to enumerate every POST route and check missing/wrong CSRF, hostile origins, a bad Host, missing session, POST query-token login refusal, unchanged store counts, and the GET query-token cookie attributes.
- The test blocks mailbox, browser, scheduler, fill and send helpers so a refused request cannot perform those actions unnoticed. It uses seeded synthetic profile, to-do, request and event records.
- No application code changed. No strict xfail or product finding has been established because the required test command did not produce a test result.

### Next
- Rerun the required pytest command once the execution-session issue is resolved. Then review the full result and update this status.

### Questions for the owner
- None. The pytest execution issue is reported to Nora for investigation.

### How to test
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_sec_wizard_post_guard.py tests/test_wizard_server.py` — no result: repeated executions stayed open without output; no pytest or Python child process appeared in `ps`. Interrupted after confirming no child; tool returned exit 130. This is not a pass or a test failure result.
- `../../.venv/bin/ruff check tests/codex` — all checks passed.

### Path and data checks
- Changed only `tests/codex/test_cx_sec_wizard_post_guard.py` and this status file, both allowed by WO-238.
- Fixtures use synthetic profile and broker values only; no real personal data or network access was used.
