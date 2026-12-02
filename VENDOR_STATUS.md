# WO-117 vendor status

## Done
- Added docs/vendor/v02-cli-doc-audit.md with a source-linked command/options/schema/exit-code matrix across CLI.md, README, USER_GUIDE and the developer page.
- Included freemyid search-engines listing/actions, aliases, schema, state and exit-code evidence from CLI source and existing tests.
- Reported five prioritized documentation or contract findings, suggested corrections, and responsible in-house/documentation owners; separately flagged the UTC-normalization invariant as unverified.
- Changed only the new audit document and this worktree status. Existing docs, source and tests remain unchanged.

## Next
- Owen/Nora review the static findings and pass them to Morgan for owner assignment.
- In-house CLI owner decides JSON error-contract and prefill wiring questions before documentation/product follow-ups.

## Questions for the owner
- Should JSON-mode usage/selection failures always emit error/1, or should docs explicitly permit empty stdout? Existing tests currently require empty stdout in one case.
- Should setup --prefill feed the default web flow, or should docs direct family prefill to the terminal variants currently wired in source?
- Is UTC guaranteed before values reach cli_json._ts? Its own implementation preserves supplied offsets rather than normalizing them.

## How to test
- Documentation/static audit only; no help/feature commands, tests or builds were executed, per WO-117.
- Read the matrix and inspect each linked repository source/test location in this worktree. Referenced tests were read, not rerun or claimed green.
- No git, network, package installs, real personal data, shared-document edits or protected implementation changes.
