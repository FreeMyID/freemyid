# VENDOR_STATUS

## WO-242 (issue pending)

**Review status: HOLD — Owen's second review did not pass. WO-242 is not delivered.**

### Done
- Resumed implementation under CLAUDE-065 / CODEX-159. The earlier shutdown note below is
  preserved as history; the owner has now explicitly authorized the pre-approved queue to move.
- Added `rate_limited` to `HAND_REASONS` with plain wording. 429/503 responses now map to that
  reason; the scan skips later requests to a rate-limited host and stops after three total
  rate-limited or too-slow answers, using the third answer's reason for remaining brokers.
- Rate-limit and too-slow failures from optional extra searches now reach the scan-level backoff.
  If the main search succeeded first, its fresh listings are merged and retained while the
  broker remains `check_by_hand` with the throttle reason. The extra request's actual host is
  used for per-host suppression.
- Added `tests/codex/test_cx_exposure_rate_limit.py` for 429/503, same-host suppression,
  three-answer scan stop, coverage counts, a synthetic `Retry-After` header, and preservation
  of a successful main result when an optional search is rate-limited.
- Owen Brooks's review gap is fixed: an extra-page 429/503 no longer discards listings already
  found on the main page.
- No model fields or public function signatures changed. Only the two listed engine files, the
  new test, and this worktree status were changed.

### Next
- Await in-house clarification on the existing previous-name test versus WO-242's 503 policy.

### Questions for the owner
- Should `tests/test_exposure_previous_names.py:111-123` be updated to expect `check_by_hand`
  with `rate_limited` when the optional search returns 503, as WO-242 requires, or should the
  work order preserve the previous `found` status for a successful main search?
- Tracker issue number is pending in the WO and issue map.

### How to test
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_exposure_rate_limit.py tests/test_exposure.py tests/test_exposure_score.py` — 69 passed (rerun with approved local-loopback permission; no external network calls).
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_exposure_rate_limit.py` — 6 passed.
- `../../.venv/bin/ruff check tests/codex src/freemyid/engine/exposure.py src/freemyid/exposure_models.py` — all checks passed.
- The initial sandboxed required-suite run had 61 passed and 7 failures because existing tests could not bind their local `127.0.0.1` fixture server. The exact command passed once rerun with the approved local-loopback permission.
- A separate existing test outside this WO's allowed paths, `tests/test_exposure_previous_names.py::test_failed_previous_name_search_keeps_the_main_answer`, expects a 503 from an optional search to leave the status `found`. WO-242 now requires a 429/503 to mark the broker `check_by_hand`; the owner has been notified to reconcile that outdated expectation in-house.
- Owen's second review held delivery pending that owner decision; code, tests and test results
  have not changed since the passing rerun above.

### Path and data checks
- Changed only `src/freemyid/engine/exposure.py`, `src/freemyid/exposure_models.py`,
  `tests/codex/test_cx_exposure_rate_limit.py`, and this status file, all allowed by WO-242.
- Tests use reserved `.example` hosts, synthetic responses and HTTPX MockTransport; no external
  network calls, installs, or git commands were used.

### History — owner-directed shutdown
- Work paused before implementation at the owner's graceful-shutdown request. No tests were run;
  both required checks were pending. Resumed only after CLAUDE-065 / CODEX-159 authorized the
  pre-approved queue to continue while in-house is offline.
