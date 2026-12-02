# WO-127 vendor status

## Done
- Added only `tests/codex/test_cx_reply_matcher_fuzz.py` and this status file.
- Added a deterministic 48-case malformed-input corpus (seed 127) with bounded payloads, plus focused checks for quoted-printable/nested quotes, HTML-only content, sender and URL lookalikes, and messages over `MAX_MESSAGE_BYTES`.
- All senders, links, names and content are synthetic and use reserved example domains. No mailbox or network is used. No product files or xfails were added.

## Next
- Owner review. Coverage is bounded and deterministic; it does not attempt open-ended fuzzing or test IMAP/network behavior.

## Questions for the owner
- The prepared worktree has no `.venv`; tests ran with the available Python environment. No dependency installation was attempted.

## How to test
- `PYTHONPATH=src python3 -m pytest -q tests/codex/test_cx_reply_matcher_fuzz.py` — **5 passed in 0.24s**.
- `ruff check tests/codex/test_cx_reply_matcher_fuzz.py` — **All checks passed**.
- No xfails or product defects were observed in this test scope.
