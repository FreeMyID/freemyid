# WO-129 status

## Done
- Added only `tests/codex/test_cx_bundle_robustness.py` and this status file.
- Used the public family-bundle exporter to make an opaque, fake-data bundle; no crypto implementation was inspected or changed.
- Added strict xfails for wrong passphrase, truncated ciphertext, and modified ciphertext. All three expose `cryptography.exceptions.InvalidTag` rather than a calm bundle-import error; the traceback points to `src/freemyid/crypto.py:198`, which is in-house-only.
- Tested a 10 MiB + 1 malformed blob; it is rejected. This does not establish a documented size limit.
- Checked unsupported-version handling and mailbox-field exclusion at the post-decryption `flows.load_bundle` seam by stubbing only the already-imported decrypt function. Those two cases do not exercise encryption/decryption.
- A malformed CLI prefill is rejected before the fake store receives any profile save call.
- Fake names and values only; no real mail account, personal data, storage, keyring or broker submission used.

## Next
- In-house should normalize wrong-passphrase and damaged-ciphertext errors at the protected import boundary; remove the three xfails only after that fix is reviewed.
- Owner may add an approved high-level test fixture seam if end-to-end encrypted unsupported-version and forged-mailbox fixtures are required without vendors calling crypto helpers directly.

## Questions for the owner
- The unsupported-version and malicious-mailbox tests validate post-decryption handling using a stub because the worktree's policy marks `src/freemyid/crypto.py` in-house-only. Is this boundary sufficient, or should in-house provide a permitted encrypted-fixture helper?

## How to test
- `PYTHONPATH=src python3 -m pytest -q tests/codex/test_cx_bundle_robustness.py` — **5 passed, 3 xfailed**.
- `python3 -m ruff check tests/codex/test_cx_bundle_robustness.py` — **All checks passed**.
- The three strict xfails are only the wrong-passphrase, truncated, and tampered encrypted input cases. Reason: `src/freemyid/crypto.py:198` leaks `InvalidTag`.
