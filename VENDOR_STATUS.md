# VENDOR_STATUS

## WO-240 (issue pending)

### Done
- Added `tests/codex/test_cx_sec_consent_gates.py` with seven invalid-consent profiles.
- The exposure scan gate tests verify that fake HTTP and browser fetch callbacks are never
  called for any invalid profile. The async listing-finder and fill-for-me cases verify refusal
  before the browser factory is invoked.
- Added the stored-authorized-agent dashboard regression test with a strict xfail. Current code
  at `src/freemyid/wizard/server.py:88` calls `consent_ok(p)` without the store. Since the
  signed authorization is stored, the consent gate can verify it, but the dashboard reports it
  missing. The test is ready but could not reach the route in this environment (see below).
- No consent-gate finding was observed in `src/freemyid/engine/exposure.py`; all seven invalid
  profile cases refused before the injected callbacks ran.

### Next
- Re-run the complete required selection when the local Starlette TestClient runtime is usable.
- Keep WO-240 in progress; it is not delivered because the required combined test command did
  not finish.

### Questions for the owner
- The installed Starlette/FastAPI TestClient hangs on any ASGI request in this environment,
  including a minimal one-route FastAPI app. The wizard xfail is therefore unexecuted; no
  package installation or harness workaround was attempted.
- Tracker issue number is pending in `docs/pm/issue_map.json`.

### Findings
- Security / in-house follow-up candidate: `src/freemyid/wizard/server.py:88` omits the store
  when calling `consent_ok`, so an AUTHORIZED_AGENT profile with a valid stored authorization
  is displayed as not ready. The strict xfail is present, but the required TestClient command
  stalls before this route executes; confirm after the harness is repaired.
- No finding in the Codex code-lane `src/freemyid/engine/exposure.py` was found by the seven
  consent-refusal cases.

### How to test
- Required command attempted:
  `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_sec_consent_gates.py tests/test_consent.py`
  — it reached 21 test dots, then hung on the TestClient request in
  `test_dashboard_accepts_stored_agent_authorization`. Interrupted rather than report a pass.
- Diagnostic command:
  `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_sec_consent_gates.py -k 'not test_dashboard_accepts_stored_agent_authorization'`
  — 21 passed, 1 deselected.
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/test_consent.py` — 28 passed.
- `../../.venv/bin/ruff check tests/codex` — all checks passed.

### Path and data checks
- Only `tests/codex/test_cx_sec_consent_gates.py` and this status file were changed; both are
  allowed by WO-240.
- All test identities, addresses, authorization content and session tokens are synthetic.
- The wizard code and all other product modules remain unchanged.
