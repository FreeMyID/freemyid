# WO-204R status

## Done

- Re-ran the WO-204 embedded measurement runner unchanged against the owner-prepared, already-built `web/dist` in this worktree. Did not rebuild.
- No P1/P2 findings were emitted across 196 browser route/theme/width-scale states. The prior A01–A11 CTA, target-size, and safety/families gutter findings were not reproduced.
- The only emitted finding is A12: five eyebrow labels at 6.919:1 in light theme, already accepted by CLAUDE-042 as other text (above 4.5:1).
- WO-210's focused SmartScreen browser test passed: 4 passed at 320/360/390/1280 CSS px; computed labels are at least 20px, fit inside the illustrations, and do not cause horizontal overflow.
- Static output scan: 67 HTML documents; no inline styles, duplicate IDs, or CSP hash differences against the compared main build. The existing external CopyHash module is the only executable script reported.
- `pnpm check` from `web/` — passed, 67 HTML / 61 indexable. `PYTHONPATH=src ../../.venv/bin/python tools/site_check.py web/dist` — passed, 67 pages.
- Updated `docs/vendor/site-refresh/QA_REPORT.md` with the delta, current evidence, limitations, and refreshed raw runner output. No source, tests, assets, or styles changed.

## Next

- Owner to run the final leak scan and full suite on the exact final commit, then make the publication decision. This audit does not authorize publishing.
- If needed, run the retained screenshot overview runner; it was not rerun in this re-audit. Windows 125%/150% scaling and 200% browser zoom were emulated, not verified on physical Windows hardware.

## Questions for the owner

- None blocking re-audit delivery. Please record the final exact-commit full-suite and leak-scan outcomes before publication.

## How to test

- Measurement runner: unchanged `AUDIT_RUNNER` embedded in `docs/vendor/site-refresh/QA_REPORT.md`; run from this worktree using the approved embedded-runner command. Chromium required elevated execution because sandbox browser launch is denied; all site requests are local or aborted.
- WO-210 focused test: `PYTHONPATH=src FREEMYID_REQUIRE_WEB_DIST=1 ../../.venv/bin/pytest -q tests/codex/test_cx_audit_download_followup.py` — 4 passed.
- `pnpm check` — passed, 67 HTML / 61 indexable.
- `PYTHONPATH=src ../../.venv/bin/python tools/site_check.py web/dist` — passed, 67 HTML pages.
- The screenshot overview runner remains available unchanged in the report but was not run here. No external URLs were opened; no build, git, network, package install, merge, push, or publication was performed.
