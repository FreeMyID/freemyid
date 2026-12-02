# WO-113 — Checklist parser boundary types

## Done
- Changed only web/src/lib/protect.ts and this VENDOR_STATUS.md. No tests, YAML/data, scripts, packages, configuration or shared components edited.
- Parsed YAML enters as unknown. Document and checklist rows narrow to records before property access; checklist collections and string-list values narrow to unknown arrays before mapping. ID and verification narrow before returning the typed Checklist.
- Removed the explicit any parameter and any[] assertion. Existing size cap, field lists, duplicate/group checks, string/list/URL/date checks and transformations remain in place.
- Malformed structural inputs now get local expected-object/expected-list errors instead of incidental JavaScript errors. Existing named validation errors remain where applicable.
- Preserved optional notes/status_note pass-through policy. Their existing string|null declarations are retained via narrowly documented compatibility assertions; they are not newly validated. Tightening that existing typing debt needs a separate validation-policy decision.
- Built the unmodified baseline first and captured a complete relative-path/SHA-256 manifest of web/dist/protect. Rebuilt after edits and compared the file sets and bytes' SHA-256 digests: 17 files before and after, zero added, removed or changed. All /protect/ HTML output is identical.
- Removed borrowed node_modules symlink after validation. No git, network, package installs or private-data access.

## Next
- Owner tooling commits this worktree, opens the PR and obtains in-house review.
- Reviewer can consider the explicitly retained optional-field typing debt without silently changing validation policy in this work order.

## Questions for the owner
- No existing parser-specific no-install test harness was found in the website tests/package scripts. No fixture/harness added because those paths are excluded. Current public checklist data is exercised by both builds; the existing built-site suite passes.
- No local web/node_modules/.bin/tsc executable or configured typecheck script exists. TypeScript-only checking was not run, no tooling installed and no config changed. Astro build transpilation passed; it is not reported as a full type check.

## How to test
From .vendor-wt/wo-113:
- pnpm --dir web build, before and after: PASS, 57 static pages / 62 HTML after postprocessing. Existing Shiki/CSP configuration warning remains.
- /protect/ comparison artifacts (generated/ignored): web/.astro/wo113-qa/protect-before-sha256.json and protect-byte-comparison.json. Result: 17 vs 17 files; added=[], removed=[], changed=[], byte_identical=true. No output differences to accept or waive.
- pnpm --dir web check: PASS, 62 HTML / 56 indexable.
- python web/scripts/content_check.py web/dist: PASS; private host-hash scan unavailable in this worktree.
- PYTHONPATH=src ../../.venv/bin/pytest -q tests/test_web_*.py: 71 passed in 7.98s, no skips/xfails. Existing offline Chromium cases used approved browser execution outside the sandbox.
- ../../.venv/bin/ruff check tests/test_web_*.py: PASS. No Python files changed.

To rebuild, from the worktree root borrow existing dependencies with ln -s ../../../web/node_modules web/node_modules and remove only that symlink afterward. It is removed now.
