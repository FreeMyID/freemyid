# Vendor status

## Done

- Drafted `docs/dev/ARCHITECTURE.md` with a cited module map, high-level Mermaid flow, data-location and encryption summary, trust boundaries, and vendor/in-house ownership boundary.
- Every product fact in the guide has a repository-relative source path and line reference. The example convention uses the fake person specified by WO-134.
- Kept security implementation details high level; no key, password, cipher, or secret-handling details are included (`docs/VENDOR.md:13-17`).

## Next

- Owner review and any requested revisions.

## Questions for the owner

- None.

## How to test

- Documentation-only change; no automated tests run.
- Manual checks: checked all 63 cited line ranges across 41 source references against this worktree; corrected the scheduler renderer range to its 93-line file. Reviewed the Mermaid flow against the cited wizard, runner, consent, network policy, outbox, and submitter code. Only the two WO-134 allowed paths were edited.
