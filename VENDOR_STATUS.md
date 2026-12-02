# VENDOR_STATUS

## WO-239 (issue pending)

### Done
- Added `tests/codex/test_cx_sec_wizard_headers.py` to check all registered GET routes and
  representative authentication, CSRF, redirect, static-file, 404, and login responses.
- The guard asserts all five security headers and exact values, including CSP directives.
- Checks HTML bodies for session-token leakage and limits Set-Cookie names to the session cookie.
- The bad-Host branch at `src/freemyid/wizard/server.py:176` currently omits the headers; a
  strict xfail records the finding as required. The separate leak/cookie assertion still runs.

### Next
- Re-run the required pytest selection in a runtime where FastAPI TestClient requests complete,
  then request Owen Brooks internal review and in-house security fix/tracker sync.

### Questions for the owner
- The current runtime hangs on the first TestClient request. Please arrange a CI or local run in
  a working TestClient runtime before treating this test selection as passed.

### How to test
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_sec_wizard_headers.py tests/test_wizard_server.py` — did not complete in this runtime. Two attempts stalled without output; a `pytest -vv -s` diagnostic collected 9 tests and stalled at the first TestClient request before a response. Interrupted the runs; no pass/fail count is available. A scheduler stub was added to the new test fixture, and `PATH`/`XDG_CONFIG_HOME` were confined to the worktree during the diagnostic rerun. No alternate transport was used.
- `../../.venv/bin/ruff check tests/codex` — all checks passed.

### Findings
- Security: bad-Host 403 response misses the standard security headers at
  `src/freemyid/wizard/server.py:176`.

### Path and data checks
- Changed only `tests/codex/test_cx_sec_wizard_headers.py` and this status file, both allowed by
  WO-239.
- Uses synthetic tokens and fake route identifiers only; no network or sockets.
