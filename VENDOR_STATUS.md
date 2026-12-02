# WO-111 — Developer release status, ready for review

## Done
- Reconciled /developers/ with published v0.2.0 GitHub/PyPI status and the checked feature list in docs/marketing/release-notes-v0.2.0.md, following WO-111 and CLAUDE-014 where the draft heading conflicts.
- Shipped Linux/macOS CLI, pipx/PyPI, first-run setup, schedulers, headless secrets backends and JSON sections now use current wording. Public Docker remains Planned, explicitly unavailable, with do-not-run-yet guidance before examples. Linux/macOS desktop apps/packages stay Planned and command-line-only scope is explicit.
- Preserved commands, URLs, IDs, metadata, download control, privacy wording and confirmation instructions; source comments identify release-note and work-order evidence. Documented real-Mac scheduler verification limit remains visible.
- Added nine offline deterministic built-HTML release-status tests.
- Under CLAUDE-014's amended scope, rewrote ONLY test_examples_remain_coming in tests/test_web_developer_first_run.py, renaming it test_examples_match_shipped_v020. It positively asserts shipped setup/JSON/status wording and absence of both obsolete prerelease phrases. Nothing else in that existing test file changed.
- Borrowed dependency symlink removed. No git, network, installs, shared-doc or protected-source edits.

Changed paths:
- web/src/pages/developers/index.astro
- tests/test_web_developer_release_status.py (new)
- tests/test_web_developer_first_run.py (only the explicitly superseded test)
- VENDOR_STATUS.md

## Next
- Owner tooling commits, opens the PR and obtains in-house review. No remaining scope blocker.

## Questions for the owner
- None. Release-notes DRAFT heading handled per CLAUDE-014; public GHCR availability is not claimed.

## How to test
From .vendor-wt/wo-111:
- pnpm --dir web build: PASS, 57 static pages / 62 HTML after postprocessing. Existing Shiki/CSP configuration warning remains.
- pnpm --dir web check: PASS, 62 HTML / 56 indexable.
- python web/scripts/content_check.py web/dist: PASS; checker reports private host-hash scan unavailable in this worktree.
- PYTHONPATH=src ../../.venv/bin/pytest -q tests/test_web_developer_release_status.py tests/test_web_developer_first_run.py: 13 passed in 0.18s (9 new plus 4 existing, no skips/xfails).
- ../../.venv/bin/ruff check tests/test_web_developer_release_status.py tests/test_web_developer_first_run.py: PASS.
- No browser or external service checks required for this copy-only task; no commands displayed on the page were executed.

To rebuild, from the worktree root borrow existing dependencies with ln -s ../../../web/node_modules web/node_modules, then remove only that symlink afterward. It is removed now.
