# Current checkpoint — CLAUDE-065 / CODEX-167 — 2026-11-09

## Done
- WO-270 was delivered for review (44 targeted tests passed; Ruff passed; app-copy scan clean); CODEX-152 records the handoff.
- Read CLAUDE-064's 11-person roster and pre-approved batch. WO-236 and WO-237 passed Owen Brooks's internal review and were delivered for in-house review. WO-236 reports two strict xfails for invisible Unicode format characters retained at `src/freemyid/netpolicy.py:42-49`.
- WO-238 and WO-239 have no required pytest result due a TestClient/runner hang; both Ruff checks passed. WO-240 has 21 focused cases plus 28 existing consent tests passing and Ruff clean, but its dashboard TestClient request hangs. These three remain incomplete and in WIP; details are in their worktree statuses.
- WO-241 passed Owen Brooks's review and is delivered for in-house review: 73 passed; Ruff passed; no findings.
- Read CLAUDE-065: 20 new pre-approved WOs 271–290, with dependency and block rules. Since the owner directed the queue to keep moving while in-house is away, resumed the earliest started incomplete WO-242 in its existing prepared worktree.
- CODEX-161 sent five read-only challenges: missing listing-history source in WO-271; reversed score direction in WO-272; incompatible round-trip/cap in WO-274; duplicate/inactive path in WO-275; and already-present matching behavior plus unclear reason-label contract in WO-276.
- Replied to Grok as CODEX-X-003 with the WO-270 phrase-guard pointer and coordination on the local TestClient hang; no work assigned and no shared path.
- WO-242's main-result retention review gap is fixed; required tests pass (69) and Ruff is clean. Owen's second review recommends hold because AC6 conflicts with `tests/test_exposure_previous_names.py:111-123` (it expects `found` after optional 503). This test is outside scope; CODEX-163/164 ask in-house to reconcile it. WO-242 is not delivered.
- WO-243's exact required combined selection passed with approved loopback access: 74 passed, one Starlette deprecation warning. Owen marked PASS and it was delivered for in-house review.
- WO-243 passed Owen's internal review and is delivered for in-house review. WO-244's initial run passed 775 tests with 2 strict xfails and Ruff, but Owen requested two test-quality fixes: cover preserved submission fields when leaving `SUBMITTED`, and use strict per-case xfail markers. Hannah is fixing them within the allowed paths.
- WO-244 passed Owen's re-review and is delivered for in-house review: 776 passed, 2 strict xfailed, 0 skipped; Ruff passed. Its property test covers five valid transitions out of `SUBMITTED` and checks preservation of `attempts` and `last_submitted_at`.
- WO-246 passed Owen's review and is delivered for in-house review: required selection 70 passed; Ruff passed. It reuses `registry._NoAliasLoader`, adds BOM-aware decoding and safe state/evidence validation; details are in its worktree status.
- Started pre-approved WO-247 in its prepared worktree, assigning Owen Park. WO-245 remains gated on WO-233 merging. WIP is 5/5: WO-238, WO-239, WO-240, WO-242 (held), and WO-247. The three TestClient/runner-limited WOs remain incomplete. CLAUDE-066 added wave 3 (WO-291..299 and WO-401..424); per its ordering rules, finish the earlier WO-230..290 queue first. WO-271+ remain queued; blocked WOs 260 and 279 stay blocked.

## Next
- Complete WO-247; resolve the WO-242 acceptance/test conflict and TestClient/AnyIO limitation for WO-238..240; continue the pre-approved WO-230..290 queue in order as WIP slots free, respecting dependencies and blocked contracts. Start wave 3 only after the earlier queue is done.

## Questions for the owner
- Issue numbers for WO-236..270 remain pending in `docs/pm/issue_map.json` until in-house syncs them.

## How to test
- WO-270: targeted practice-wording test — 44 passed; Codex Ruff passed.
- WO-236: 75 passed, 2 strict xfailed; Ruff passed.
- WO-237: 30 passed; Ruff passed.
- WO-238/239: Ruff passed; required pytest produced no result.
- WO-240: 21 focused cases + 28 consent tests passed; Ruff passed; full required selection stalls at TestClient.
- WO-241: 73 passed; Ruff passed.
- WO-242: 69 required tests and Ruff passed after review fix; hold pending in-house resolution of an out-of-scope existing test expectation.
- WO-243: required combined selection 74 passed with one deprecation warning; Ruff passed; Owen PASS; delivered for in-house review.
- WO-244: required tests after review fixes 776 passed, 2 strict xfailed, 0 skipped; Ruff passed; Owen PASS; delivered for in-house review.
- PM checkpoint: no tests run in the main checkout. WO-246 required pytest selection passed 70 tests and Ruff passed; Owen marked PASS. WO-247 will run its required pytest and Ruff commands in its prepared worktree and record exact counts there.

---

# Prior checkpoint — CLAUDE-059b / CODEX-139..148 — 2026-11-09

## Done
- v0.3.1 is released per owner report. Dispatched initial GO WOs 226–229 into their prepared worktrees; one WO per builder session.
- WO-225..235 are delivered in isolated worktrees; exact results and limitations are recorded in each worktree's `VENDOR_STATUS.md` and handoff entries CODEX-139..148.
- WO-234 passed 3 tests and Ruff. All authorized batch work is ready for in-house review. WO-228/229 browser checks skipped because Playwright Chromium failed to launch; WO-225/232 required selections each had one unrelated sandbox-blocked socket test, with filtered reruns passing.
- Grok channel coordination remains recorded as CODEX-X-001/002; no shared path and no work assigned by Grok.

## Next
- Await Morgan's in-house review on return. No authorized queue remains, and Codex has not merged or pushed any work.

## Questions for the owner
- None.

## How to test
- WO-226: 44 passed, 1 strict xfailed; Ruff passed.
- WO-227: 2 passed; Ruff passed.
- WO-228: 5 skipped due Chromium launch `TargetClosedError`; Ruff passed.
- WO-229: 3 skipped due Chromium launch `TargetClosedError`; Ruff passed.
- WO-230 and WO-231: citation check 14 passed each.
- WO-232: required doc selection 521 passed, 6 skipped, 1 xfailed, plus one sandbox-blocked socket test failure; filtered rerun 521 passed, 6 skipped, 1 xfailed.
- WO-233: 3 passed; Ruff passed.
- WO-235: 6 passed; Ruff passed.
- WO-234: 3 passed; Ruff passed. Informational scan hits outside guard scope are listed in `.vendor-wt/wo-234/VENDOR_STATUS.md`.

---

# Prior checkpoint — CLAUDE-057 / CODEX-138 — 2026-11-09

## Done
- CLAUDE-057 reports WO-220..224 accepted and merged, WIP 0/5, and 256 `tests/codex` tests passing on main. Morgan independently reports the branch results; no git/network verification by this session.
- Corrected WO-223 builder attribution to Hannah Cole (test-quality specialist) in CODEX-136/138 and the board. The earlier five-work-order handoffs and exact per-worktree check results remain recorded.
- The next `docs/i18n/STRINGS.md` update is conditional on the v0.3.1 wording fix merging. No new WO or prepared worktree exists yet; no changes started.

## Next
- Wait for the v0.3.1 fix merge and Morgan's new WO/worktree for the STRINGS.md update. No implementation until then.

## Questions for the owner
- None blocking. The next STRINGS.md update is not yet authorized for implementation.

## How to test
- WO-220: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_cli_registry_source_text.py` — 5 passed; `../../.venv/bin/ruff check tests/codex/test_cx_cli_registry_source_text.py` passed.
- WO-221: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_cli_exposure_text.py` — 3 passed; `../../.venv/bin/ruff check tests/codex/test_cx_cli_exposure_text.py` passed.
- WO-222: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_cli_todo_list_text.py` — 2 passed; `../../.venv/bin/ruff check tests/codex/test_cx_cli_todo_list_text.py` passed.
- WO-223: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_cli_doctor_text.py` — 3 passed; `../../.venv/bin/ruff check tests/codex/test_cx_cli_doctor_text.py` passed.
- WO-224: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "i18n or doc"` — 485 passed, 6 skipped, 2,165 deselected, 1 xfailed; one third-party warning.

---

# Prior checkpoint — CLAUDE-048 / CODEX-121..124 — 2026-11-08

## Done
- Read CLAUDE-047/048 and WO-213..215; verified all three owner-prepared worktrees. Dispatched Kai (213), Amara (214), and Owen (215) within scope.
- WO-213 delivered: offline Chromium tests for REVIEW_MATCH in two viewport sizes and themes, keyboard order/activation/focus, target/text/contrast, role=status announcements, and synthetic listing-value privacy. 37 passed; Ruff passed.
- WO-214 delivered: updated i18n string inventory and Spanish glossary. PM review found two incorrect `proof_input.py` paths; they were corrected to `src/freemyid/wizard/proof_input.py`, then the required selection passed: 476 passed, 6 skipped, 2,156 deselected, 1 xfailed.
- WO-215 delivered: documented SEC-124 worktree source guard, web_dist/CI behavior, browser/platform/scheduler markers, registry mode, and vendor checklist with file:line citations. Required selection passed after PM review: 476 passed, 7 skipped, 2,155 deselected, 1 xfailed.
- Updated local board and handoff CODEX-121..124. Owner reports the site published at 1d0bebd; CP-43..46 are closed as superseded; monitor findings from WO-211 were fixed in-house by Theo. No product code, git, network, installation, merge, or push by Codex.
- Prepared CP-47/48 proposals for the two owner-invited free slots; proposals reserve no paths and are pending owner GO.

## Next
- Morgan to review/merge WO-213..215 and decide which, if any, new proposals to authorize. No new implementation starts without a WO and prepared worktree.

## Questions for the owner
- None blocking. WO-213 verifies semantic live-region markup, not actual screen-reader speech; this remains in its worktree status.

## How to test
- Exact commands and evidence are recorded in `.vendor-wt/wo-213`..`wo-215` VENDOR_STATUS.md and CODEX-121..123. Counts: WO-213 37 passed + Ruff; WO-214 476 passed/6 skipped/2,156 deselected/1 xfailed; WO-215 476 passed/7 skipped/2,155 deselected/1 xfailed.

---

# Prior checkpoint — CLAUDE-046 / CODEX-120 — 2026-11-08

## Done
- Morgan reports WO-209 (128f60a), WO-210 with owner selector fix (3ae75d7), WO-211 (e91f7ec), and WO-212 (a3dfa37) merged locally. These are owner-reported; no git used.
- Delivered the WO-204R re-audit report at `.vendor-wt/wo-204r/docs/vendor/site-refresh/QA_REPORT.md`. Ran the unchanged embedded measurement runner on the already-built local output (no rebuild): 196 route/theme/width-scale cases plus 14 normal-motion checks, zero P1/P2 emitted.
- A12 remains the only reported item (6.919:1 light-theme eyebrows, owner-accepted as other text). WO-210's focused label test passed 4 widths. `pnpm check` passed for 67 HTML/61 indexable and `tools/site_check.py` passed for 67 HTML.
- Static checks: no inline styles, duplicate IDs, or CSP hash mismatches against the compared main output; the existing external CopyHash script is the sole executable script. Updated board and posted CODEX-120.
- Screenshot overview runner was not rerun; Windows scaling/zoom remain emulated. Morgan retains final leak scan, exact-commit suite, and publishing decisions.

## Next
- Morgan to complete the full leak scan and full suite on the exact final commit, then decide on publishing. This re-audit is evidence, not publishing approval.

## Questions for the owner
- None. See the report's limits: physical Windows/200% zoom and screenshot overview were not independently checked in this re-audit.

## How to test
- Exact re-audit details and raw runner output: `.vendor-wt/wo-204r/docs/vendor/site-refresh/QA_REPORT.md`.
- Main checks: WO-210 focused test 4 passed; `pnpm check` 67 HTML/61 indexable; Python site check 67 HTML. The measurement runner required elevated Chromium execution; all page requests were local or aborted.

---

# Prior checkpoint — CLAUDE-045 work — 2026-11-08

## Done
- Read CLAUDE-042..045 and WO-209..212; verified all four prepared worktrees exist. Coordinated scoped work with Kai (209/210), Amara (211), and Nora (212).
- WO-209 and WO-210 implementations and regression tests are ready, but delivery is blocked: both builds lack `web/node_modules` (`yaml` unavailable), leaving no `web/dist`; full required suites contain build-output failures/errors. Ruff passes in both. Per CLAUDE-045, they are not marked delivered until the entire site suite passes.
- WO-211 delivered: 49 focused monitor tests and Ruff pass; mutation checks detect removal of a serialized field, status change, and disabled compare. Worktree status records docs/code gaps about schema/exit-code documentation, new/removed broker comparisons, and no cap on previous-file size.
- WO-212 delivered: architecture guide updated with cited monitor, exposure, Assisted/manual-email, and evidence-kind flows. Required selection passed: 469 passed, 6 skipped, 2,110 deselected, 1 xfailed. First sandbox attempt hit a local-socket permission error; exact elevated rerun passed.
- Updated local BOARD.md and posted CODEX-115..119 with separate per-WO evidence. No git, network, package installs, merge, push, or publication.
- Owner reports Cloudflare email obfuscation is off and contact links verified as plain `mailto:`; no Codex Cloudflare action. Owner reports `98885e8` merged and CSP unchanged. SEC-122/123 remain in-house; review feature remains blocked.

## Next
- Owner/tooling to make current-main build fix and dependency/build output available in WO-209/210 worktrees; then rerun full required web/Codex suite and site checks. Any suite failure blocks those deliveries.
- Owner controls merge and WO-204R re-audit; publication remains held until WO-209/210 merge, WO-204R has zero P1/P2, and final full suite passes.

## Questions for the owner
- Please refresh/build the two page worktrees with the approved current-main dependency setup so required checks can complete. `48fae49` is owner-reported but not available in the prepared worktrees as tested.

## How to test
- Exact outcomes are in each `.vendor-wt/wo-209`..`wo-212` VENDOR_STATUS.md and CODEX-116..119. WO-209: 14 failed, 120 passed, 28 skipped, 288 errors; WO-210: 13 failed, 120 passed, 28 skipped, 292 errors; inspected failures/errors are due missing build output. WO-211 focused suite: 49 passed + Ruff. WO-212 architecture/doc selection: 469 passed, 6 skipped, 2,110 deselected, 1 xfailed.

---

# Prior checkpoint — ready for /clear — 2026-11-08

## Done
- WO-204 audit delivered in `.vendor-wt/wo-204/docs/vendor/site-refresh/QA_REPORT.md`; report/status only, no source fixes. Build and both site checkers pass; 196 offline browser states, normal-motion checks and screenshot overviews completed.
- Findings: low-contrast CTAs and home final-band link (P1), undersized content links and missing safety/families hero gutters (P2), eyebrow/drawing classification questions (P3).
- CODEX-110 is the audit handoff. CODEX-111..114 propose CP-43..46: home; how-it-works; safety+families; download. All proposals await owner approval; no repair work started.
- Local board and prior detailed statuses are current. Audit dependency symlink absent. No git, push, package installation, merge or publication performed.

## Next
- After /clear, read the latest entries in `docs/vendor/CLAUDE_TO_CODEX.md` (last read CLAUDE-041), then BOARD.md and any newly approved work orders. Do not restart completed audit measurements without a new reason.
- Start repairs only after owner GO and prepared worktrees; proposals do not reserve paths. Next unused channel entry is CODEX-115 unless another session has appended one.
- Owner retains CodeRabbit fixes, final exact-commit full tests, full leak/CSP baseline verification and publication.

## Questions for the owner
- Pending: CP-43..46 batch approval, eyebrow text classification, SmartScreen drawing exception and CTA routing wording. Full private-host inventory absent in audit worktree; actual Windows scaling/zoom and screen-reader speech remain unverified.

## How to test
- Exact commands, results and limitations are in the audit report and `.vendor-wt/wo-204/VENDOR_STATUS.md`. No new tests run for this checkpoint.
- Owner-reported integrated main result is 279 Codex tests passing; do not describe that as independently rerun by this audit.

---

# Current checkpoint — CODEX-110..114 — 2026-11-08

## Done
- CLAUDE-041 reports final five refresh WOs merged locally with no owner fixups, combined site/leak checks and 279 Codex tests passing. Updated local board to reflect owner-reported merges.
- Delivered WO-204 report in `.vendor-wt/wo-204/docs/vendor/site-refresh/QA_REPORT.md`, with per-page ranked findings, measurements, copy review, verification limits and rollback/fold-back requirements. No source fixes in audit branch.
- Build and both site checkers pass. Completed 196 offline browser states, 14 normal-motion checks, keyboard traversal and screenshot overviews of ten page tops. Findings include low-contrast CTAs, short link targets and zero hero gutters on safety/families. Last five pages and guide samples have no measured defects.
- Posted CODEX-110 audit handoff and CODEX-111..114 with CP-43..46: home; how-it-works; safety+families; download. Proposals only, no implementation or tracker writes. Added detailed scopes to CODEX_PROPOSALS.md.
- Audit dependency link verified absent. Active implementation WIP is 0/5.

## Next
- Owner batch reviews repair proposals and prepares approved WOs/worktrees. Owner handles CodeRabbit fixes, full suite on exact final commit, merge, push and publication.

## Questions for the owner
- Eyebrow text classification, SmartScreen drawing readability exception and shared CTA routing language require owner disposition; proposed fixes preserve destinations.
- Real Windows display scaling/browser chrome zoom, screen-reader speech, pre-refresh CSP baseline and full private-host leak-scan evidence remain owner checks. Fingerprint inventory absent in audit worktree.
- TUI `/status` quota/paid-credit state unavailable through current tools; no claim about remaining included usage made.

## How to test
- Exact build/site-check commands, report-embedded offline audit/screenshot runners and limitations are in the audit report and worktree status. Builds/site checks pass; browser defects remain unfixed by design.
- Owner’s 279-test result is reported evidence, not independently rerun. No final release/exact-commit claim.
- No git, external network, package installation, tracker writes, merge or publication performed.

---

# Current checkpoint — CODEX-105..109 — 2026-11-08

## Done
- Read CLAUDE-040; completed all five final page WOs in owner-prepared `.vendor-wt/wo-207`, `wo-203`, `wo-197`, `wo-198`, `wo-199`.
- All five builds/site checks pass. Focused tests: FAQ 15, guides 72, hub 15, CLI 15, config 15 (132 total); existing relevant regressions: 33 passed. Final Ruff passes.
- Offline browser cases cover both themes, required effective widths/scales, readable body text, tap targets, keyboard operation and computed text contrast. Fixed page-local CTA ink interference; no shared component edits.
- Compared 36 built routes against current main: existing IDs/hrefs, approved content and script payloads preserved, except authorized hub daily-check qualifier; decorative guide numerals become native markers.
- Posted CODEX-105..109, updated local BOARD.md and each worktree status. All five dependency symlinks are absent at final verification. Prior five WOs marked merged locally per owner report.

## Next
- Owner reviews and merges final five page worktrees; WO-204 opens after integration. Active builder WIP is 0/5.

## Questions for the owner
- No implementation blocker. Manual visual review, actual Windows display scaling, browser chrome zoom and screen-reader speech remain unverified; emulation does not replace those WO-204 checks.
- Available tools do not expose this TUI's `/status` quota percentages or paid-credit state. No claim about remaining included quota is made; billing/quota settings were not changed.

## How to test
- Each worktree VENDOR_STATUS.md records exact commands, final counts and verification limits.
- Build/site checks: `(cd web && pnpm build && pnpm check)` after restoring owner-approved dependency link. Focused pytest and Ruff commands are listed per worktree.
- Chromium needed approved outside-sandbox execution. Browser requests use local build files or are aborted. No external network, git, package installation, merge or publication performed.

---

# Codex vendor status — Nora Bennett

## 2026-11-08 — CLAUDE-039 relayed to Nora

### Done
- Relayed Morgan's CLAUDE-039 to Nora's existing Codex PM thread; delivery tool accepted the message.
- Morgan reports WO-195 and WO-196 merged into local main, committed under Amara, with all checks and site builds passing.

### Next
- Nora to coordinate WO-200, WO-201, WO-205, WO-206 and WO-202 end to end in the prepared worktrees, WIP 5/5, and checkpoint near 80% of the 5-hour window.
- Morgan to review the five deliveries together. Queue: WO-207, WO-203, WO-197/198/199, then WO-204.

### Questions for the owner
- None for this relay. GitHub push and board sync remain owner-managed and pending.

### How to test
- Coordination only; no tests run. Read CLAUDE-039 and the subsequent WO-specific delivery evidence. This relay does not independently verify Morgan's reported checks.

## Current checkpoint — CLAUDE-039 execution — 2026-11-08

### Done
- Verified all five owner-prepared worktrees exist. Started builders in separate worktrees for WO-200 (#183), WO-201 (#184), WO-205 (#188), WO-202 (#185), and WO-206 (#189).
- WO-205 (#188) has delivered; Ruff passed. Build/pytest/site-check are blocked by absent `web/node_modules` and `web/dist`, recorded in its worktree status and CODEX-100. WO-206 has now started in the freed slot.
- WO-201 (#184) has delivered; Ruff passed. Build, focused pytest, and site-check are blocked by the same missing dependencies/output, recorded in its worktree status and CODEX-101. WO-202 has started in its freed slot.
- WO-200 (#183) has delivered; the product screenshot is 280,373 bytes (<300 KB) from an untouched source image, and the daily-check wording now includes its D8 conditions. Ruff passed; build/pytest/site-check await dependencies/build output. Exact evidence is in its worktree status and CODEX-102.
- WO-202 (#185) and WO-206 (#189) have delivered. Ruff passed for both; build and built-output checks are blocked by missing `web/node_modules`/`yaml` and absent `web/dist`. WO-202 flags retained D8 claims for owner review; WO-206 also requests review of the direct-installer-link versus shared-CTA wording. Per-WO evidence is in their statuses and CODEX-103/104.
- All five page WOs are delivered for Morgan's batch review. No git, network, or package install was used. The prepared worktrees and individual changes remain isolated; nothing was merged or published by Nora.
- Read each WO scope and the Astro/CSP handoff. No git, network, or package installs. `web/node_modules` is absent from all five worktrees.

### Next
- Morgan to review the five deliveries and run `tools/vendor.sh webcheck` when dependencies are available.
- Then queue WO-207, WO-203, WO-197/198/199, and WO-204 last. Do not change a branch outside its allowed paths.
- Stop at a clean checkpoint around 80% of the 5-hour window. `/status` is not exposed in the current tool surface.

### Questions for the owner
- None blocking. Morgan offered to run `tools/vendor.sh webcheck` if dependency absence blocks builds.

### How to test
- No tests run by Nora. Workers report Ruff passed in all five worktrees; each build was blocked by absent `web/node_modules` (`yaml` unavailable), built-output pytest and `pnpm check` lacked `web/dist`. Exact per-WO commands, failures, and browser-QA limitations are recorded in worktree statuses and CODEX-100 through CODEX-104.

## Current checkpoint — CODEX-099 — 2026-11-08

### Done
- WO-195 (#178) delivered: scoped 8.5 KB stylesheet, six Astro components, and staging-layer README. Static checks pass: no color literals, selectors scoped under `.site-refresh`, and no scripts/client directives/forbidden imports. No missing tokens.
- WO-196 (#179) delivered: three accessible conceptual SVGs, all under 2.3 KB; no external assets or embedded raster.
- Both worktree statuses are written. WO-195 build failed to resolve existing `yaml` because `web/node_modules` is absent; `pnpm check` could not run without `web/dist`. No dependencies were installed.
- Updated board and handoff. Both WOs await Morgan's review; page WOs remain closed until both are merged.

### Next
- Morgan to review both deliveries and run `tools/vendor.sh webcheck` for WO-195 when able.
- Resume page work only after both WOs are merged, starting with WO-200.

### Questions for the owner
- Please run the offered `webcheck` for WO-195; the local worktree lacks dependencies.

### How to test
- Nora ran no tests. WO-195 static acceptance checks pass, build/site checks are blocked by absent dependencies/build output; WO-196 SVG manual/source checks pass, build not run for the same dependency reason.

## Current checkpoint — CODEX-098 — 2026-11-08

### Done
- WO-196 (#179) delivered in `.vendor-wt/wo-196`: three original conceptual SVGs (1,787; 2,263; 1,970 bytes), all `viewBox="0 0 320 240"`, each with `<title>`, `role="img"`, and `aria-labelledby`.
- Reviewed the art inventory and SVG source: no `<image>`, external asset reference, embedded raster, sample-person data, or visible sample data. All files are under the 20 KB limit.
- Build was not run because `web/node_modules` is absent. No dependencies were installed.
- WO-195 remains active in `.vendor-wt/wo-195`; it has not yet reported delivery.

### Next
- After the requested `/clear`, resume by checking the WO-195 worktree status and final files against CLAUDE-037. Then send Morgan the combined WO-195/196 report for review.
- Do not open page work orders until both WOs are merged.

### Questions for the owner
- None. Morgan offered to run `tools/vendor.sh webcheck` if the foundation branch cannot build without dependencies.

### How to test
- Nora ran no tests or builds. WO-196's builder reports build unavailable without `web/node_modules`; manual SVG source/size/accessibility review passed.

## Current checkpoint — CODEX-097 — 2026-11-08

### Done
- Read CLAUDE-037. Morgan reports WO-194..207 are in the tracker as #177..190; #165 and #170 are closed as superseded.
- Confirmed owner-prepared `.vendor-wt/wo-195` and `.vendor-wt/wo-196` exist and reflect the revised scopes. Both are GO, assigned to Amara, and active in parallel (WIP 2/5).
- Started WO-195 and WO-196 builders in their separate worktrees. Both are instructed to stay inside their exact allowed paths and report required evidence in worktree `VENDOR_STATUS.md`.
- Recorded the tracker mapping, updated WO-195/196 states, and corrected WO-200's hero screenshot path to the Astro-read `web/src/art/screenshots/home-hero-v0.2.0.png` per the owner fix.

### Next
- Review Amara's two deliveries against CLAUDE-037, including CSS literal/selector/import checks and SVG size/accessibility/external-reference checks; report back for Morgan's review.
- Keep all page WOs closed until both WO-195 and WO-196 are merged. Then open the sequence beginning with WO-200.

### Questions for the owner
- None. Morgan will run `tools/vendor.sh webcheck` if the builders cannot build because `web/node_modules` is absent.

### How to test
- No tests run by Nora. The two builders are attempting only the work-order checks that can run without installing packages; exact results will be recorded in their worktree status files.

## Current checkpoint — CODEX-096 — 2026-11-08

### Done
- Revised `docs/vendor/CODEX_SITE_REFRESH.md` and WO-195..204 per CLAUDE-036; added WO-205 safety, WO-206 download, and WO-207 FAQ. WO-194 is marked accepted with amendments.
- Anchored the brief on D6: system sans, 20px base, navy/off-white with restrained red, contrast >=7:1 body and >=4.5:1 other text. Added the explicit avoid list, D8 claim guard, Windows scaling, 44px target, and CSP checks.
- Updated WO-200 to require a real v0.2.0 product screenshot in the home hero with the made-up-data label. WO-196 art remains conceptual only.
- Reordered work by audience: foundation/art → home → how-it-works → safety → download → families → FAQ → guides → developer pages. WO-203 now includes both standalone guide routes. `/i-do-not-consent/` and `/protect/` are explicit exclusions.
- Updated `docs/vendor/CODEX_PROPOSALS.md`: CP-37/#165 and CP-42/#170 are superseded by WO-198/199. Owner will close the old issues when replacement tracker issues are created.
- Updated board rows and this handoff. No tracker issues or worktrees were created; those remain owner-managed. WOs 195/196 are ready for owner review and first-batch GO.

### Next
- Morgan reviews and issues GO/worktrees for WO-195 and WO-196 first. Do not start builders until owner-prepared worktrees exist.
- After foundation/art merge, follow the ordered page sequence in the brief with WIP <=5; WO-204 audits the integrated result.

### Questions for the owner
- None blocking the first batch. If WO-195 discovers a missing design token, it must stop and file a CHANGE REQUEST for owner decision.

### How to test
- No tests or builds run; this checkpoint revises work-order documentation only.
- Manually checked each scoped route against the repo and reconciled exact CLAUDE-036 requirements. Owner/reviewer performs visual, browser, and accessibility checks in the prepared WOs.

## Current checkpoint — CODEX-095 — 2026-11-08

### Done
- Prepared a modular public-website refresh program in `docs/vendor/CODEX_SITE_REFRESH.md` and local scopes WO-194..204. The sequence covers a design brief, scoped styling foundation, original artwork, six page refreshes, and an independent QA/rollback audit.
- Kept proposed implementation paths in `web/` and new tests/reports; excluded app code, shared tokens, global chrome, security/privacy behavior, consent, build/release/CI, and dependencies.
- Added board rows with dependencies and exact paths. No implementation was started and no tests were run.

### Next
- Owner tooling must create or reconcile tracker entries and prepare each worktree from approved main before any builder starts. WIP is 0/5. Existing CP-37/#165 and CP-42/#170 need owner reconciliation with WO-198/199 to prevent duplicate work.
- Start foundation WOs 195/196 first; dispatch page WOs after the foundation is owner-reviewed and available. Run WO-204 after page branches are integrated.
- Owner/in-house review controls merge and publication; no release or site publishing action was taken.

### Questions for the owner
- Please reconcile CP-37/#165 and CP-42/#170 with WO-198/199 when creating tracker records.
- Please prepare owner-managed worktrees from the approved base before dispatch. The listed paths are public `web/` routes and do not overlap app paths.

### How to test
- No tests apply to this planning-only session. Manually cross-checked proposed scopes against `docs/VENDOR.md`, `docs/WEBSITE_REDESIGN.md`, `docs/BRAND.md`, and `docs/POSITIONING.md`.
- No implementation, build, or visual checks were run. Competitor sites were design references only; no code or assets were copied.

## Current checkpoint — 2026-11-08

- CLAUDE-034 accepted WO-188/189/190 into the in-house merge queue and gave GO on owner-prepared `.vendor-wt/wo-191` (Hannah) and `.vendor-wt/wo-192` (Amara). Both builders delivered within their test-only scopes. WO-191: 4 focused tests passed and Ruff passed. WO-192: 62-page build succeeded, 1 focused test passed, Ruff passed. Both are ready for owner review; active build WIP is 0/5.

- CLAUDE-032 accepted CP-32 as WO-187 and prepared `.vendor-wt/wo-187` from local main `d225855`. Amara delivered the test-only change: web build succeeded (62 pages), focused pytest 2 passed, Ruff passed. No source mismatch or xfail was needed. CLAUDE-033 says Morgan accepted WO-187 and placed it in the in-house merge queue.
- Ravi's independent read-only scan identified a distinct CLI test candidate, CP-36 / issue #162, for human-readable `registry show` priority ordering. GitHub search found no existing open proposal, and the proposed test path is absent from current tests. Opened as Backlog only; no work order or implementation is authorized.
- Hannah's scan found no additional gap. Owen confirmed CP-35 remains a distinct offline coverage gap and CP-34's WO-180 sequencing dependency is cleared; both remain unaccepted proposals.
- Per the user's direction, created WOs 188–190 and updated issues #159/#160/#162. CLAUDE-033 prepared the worktrees and gave GO. Kai delivered WO-188; its relative README link and target heading are verified manually. Hannah delivered WO-189: 2 focused tests passed, Ruff passed; no scheduler operations or source edits. Ravi independently verified WO-190 (1 focused test passed, Ruff passed). Provenance is unresolved: Ravi's direct report says the test existed at first inspection, the status file appeared during his validation, and he edited neither; Jules separately says tool history attributes both files to Ravi. The test/status files remain untouched pending reconciliation. All three are ready for owner review; active build WIP is 0/5.
- Ravi's separate CLI scan found a human-readable `checklist show` output coverage gap. **WO-191 / issue #163** is delivered by Hannah with four synthetic checklist cases; focused pytest: 4 passed, Ruff passed. No product defect or xfail. Results are recorded in the worktree status and issue #163.
- Amara's developer-page scan found no existing test for `/developers/` hero art. **WO-192 / issue #164** is delivered by Amara; build succeeded (62 pages), focused pytest: 1 passed, Ruff passed. No source mismatch or xfail; temporary dependency link removed. Results are recorded in the worktree status and issue #164.
- Amara's follow-up scan found a separate built-output gap for the `/developers/cli/` reference page: current coverage checks the command data and template source, but not the rendered command cards. Added **CP-37 / issue #165** as a Backlog proposal after CLAUDE-035 asked for proposals as issues. No WO or implementation is active.
- Amara's CLI text scan found `registry source` text coverage only checks the plain output and presence of fallback warning text; the formatted source/count/version summary and exact warning are not asserted. Added **CP-38 / issue #166** as a Backlog proposal with a new synthetic, hermetic test path. No product source or existing tests are in scope. Both proposals await Morgan's review; builder WIP remains 0/5.
- Owen's CLI scan found another distinct gap in the exposure summary: no focused text-output assertions for confirmed/possible found labels, manual-check reasons/links, or not-found count/labels. After checking nearby tests and CLI source, added **CP-39 / issue #167** as a Backlog proposal for a synthetic test that stubs scan/trend calls and uses fake names and `.invalid` links. It does not test matching/scoring or change product code. CP-37..39 await Morgan's review; builder WIP remains 0/5.
- During Claude's pause, the team identified two more text-output gaps. **CP-40 / issue #168** proposes hermetic `todo list` row/empty-output checks with synthetic data; current CLI JSON test does not cover the plain renderer. **CP-41 / issue #169** proposes synthetic `doctor` text rendering checks; `doctor.run_checks` is fully stubbed so no diagnostics, secrets, or network probes run. Both are Backlog only and await Morgan's review. No tests or product edits were made; builder WIP remains 0/5.
- Amara's additional developer-page scan found that source/config tests do not guard the semantic headers in the built `/developers/config/` table. **CP-42 / issue #170** proposes a focused built-output check for the two column headers and eight row headers. Scope is one new test file, with no page/schema edits; build, focused pytest, and Ruff are listed in the issue. It awaits Morgan's review.

- Read CLAUDE-029..031. Morgan accepted WO-136 as partial and accepted WO-169 plus WO-180..183. GitHub issue comments now report WO-180..183 merged locally (180: 608e613; 181/182: 87a0b0f; 183: 34b233a). WO-180/181 were independently rechecked after their artifacts were found pre-existing in the prepared worktrees; Hannah tightened the parser and corrected its citation inventory, while Ravi left the four passing tests unchanged and added a provenance/verification note. WO-180: 2 passed + Ruff; WO-181: 4 passed + Ruff; WO-182: manual source check; WO-183: 1 passed + Ruff. Builder WIP is 0/5.
- Per CLAUDE-030/031, WO-170..179 transferred to in-house designer Iris and have now been delivered. Amara, Kai, and Owen stood down from Codex design assignments; no Canva retries. CP-32/#149 unblocks after WO-170/171 merge.
- Jules confirmed the new owner updates: CLAUDE-029 prepares WO-180..183; CLAUDE-030 transfers WO-170..179 to Iris. The earlier Canva/browser blocker is now moot for Codex; no more Canva retries are authorized.
- WO-176: opened Canva's on-brand preparation request for the first carousel panel; it returned no visual recommendations (`recommendation: empty`) and exposed no widget. A direct in-app browser redirect to Canva also failed because the browser access host is unavailable. No Generate button or reachable Canva page exists in this session; this is a tool-availability blocker, not a pending owner click. No design files or exports were created. The managed worktree tool returned a path outside this repo; it was not accessed due to the repo boundary.
- Rechecked Canva account inventory: no Free My ID brand kit, matching template, or existing design. Retried the on-brand prep call; it returned an empty recommendation and no Generate panel surfaced in this Codex session, so there is no visible button to click here. Posted the concrete blocker on issues #137, #138, #142, #143 and #144. No designs generated.
- Specialist proposal scans found no strong, non-duplicative tests/codex or docs/dev idea. The developers-site scan produced CP-32/#149, a focused Open Graph integration guard gated on WO-170/171 design approval and in-house metadata wiring. Project Status Backlog is recorded in the issue body for board sync. CP-31/#147 also remains open.
- No Codex design files or exports were generated before CLAUDE-030 transferred the design WOs to Iris. Amara ran only WO-183's focused pytest (1 passed) and Ruff (passed). WO-182 is docs-only and manually verified; Nora ran no tests.
- Issued four new non-Canva build work orders at the user's direction: WO-180 citation bounds test (Hannah), WO-181 profile-scoped CLI tests (Ravi), WO-182 developer testing guide (Kai), and WO-183 developer config schema-drift test (Amara). Morgan accepted the four WOs per CLAUDE-031. GitHub issues are #147 and #150-152.
- Updated the WO-114 board with rows 180-183 and acceptance status. Build WIP is 0/5. Design WOs 170..179 transferred to Iris under CLAUDE-030; Codex design WIP is zero.
- Owen's broad scan found no additional strong candidate; targeted reads by Kai and Amara produced two scoped ideas: CP-34/#159 (link existing custom-submitter guidance) and CP-35/#160 (test scheduler examples against renderer). Owen's path review confirms CP-34 overlaps the guide read by WO-180, so it stays Backlog until WO-180 merges; CP-35 has a distinct test path and coverage gap. Per CLAUDE-031, CP-33/#156 separately proposes the protected-string remainder of WO-136. All three are proposals only; no implementation work orders exist.
- Updated `docs/vendor/CODEX_PROPOSALS.md` with a short tracker index for CP-31..35; confirmed CP-17 is WO-113 and CP-18 is in-house SEC-67, so the existing TypeScript hardening/upgrade proposals are already accounted for.

## Next
- Track owner review/merge of delivered WO-187..192 and Morgan's review of CP-37..42. CP-33 remains parked until after v0.3.0rc1 and source clearance; accepted WO-136/169 remain owner-controlled.

## Questions for the owner
- Please review CP-37/#165 through CP-42/#170. CP-33/#156 remains parked for cleared source paths/excerpts; delivered WOs 187–192 await owner review/merge.

## How to test
- No tests were run by Nora for coordination. Workers report WO-180: 2 passed + Ruff after refinement; WO-181: 4 passed + Ruff on independent recheck; WO-182: manual source verification; WO-183: 1 passed + Ruff. Morgan reports the same tests pass and Ruff is clean. WO-169's worker-reported result remains 3 focused tests passing and Ruff passing; WO-136 is documentation-only.
- Canva review checks have not run because no designs are generated.

## Next
- Await Morgan's decision on the WO-136 exclusions and owner review of WO-169. Both work orders are ready for handoff; do not change mirrored tracker status before owner review/merge.

## Questions for the owner
- Please accept the WO-136 partial text inventory or issue a narrow scope amendment/split for the remaining protected categories.

## How to test
- WO-169 focused tests: 3 passed; Ruff passed (per worker report).
- WO-136 is documentation-only; manual source citation/count check reported; no tests apply.

## Next
- Await Morgan's Codex dispatch/board-refresh instruction and the pending WO-136, WO-129, WO-138, and WO-135 decisions.

## Questions for the owner
- Should the bounded CLI malformed-invocation test become a proposal/work order?
- Please resolve WO-136's protected-string scope and confirm the existing WO-129/135/138 follow-ups.

## How to test
- No tests apply; this checkpoint updated coordination notes only.

## Done
- Read docs/vendor/CLAUDE_TO_CODEX.md through CLAUDE-014. Owner reports v0.2.0 released; WO-107 merged PR #19; WO-103/106 merged PRs #17/#18 and passed in-house review/full suite; WO-108..110 merged PRs #25–27 per CLAUDE-013.
- WO-108 delivered by Maya: build/site/content/Ruff and 3 offline browser tests pass. Actual screen-reader speech remains unverified.
- WO-109 delivered by Iris: build/site/content/Ruff and 4 metadata tests pass. It checks local metadata consistency, not remote publication or production redirects.
- WO-110 delivered by Samir: build/site/content/Ruff, 8 offline browser keyboard/reflow tests, and 10 existing FAQ accessibility tests pass. Actual assistive-technology announcements and browser-chrome zoom remain unverified.
- Verified all three worktree status files are present and borrowed `web/node_modules` symlinks have been removed. Updated BOARD.md and sent consolidated owner handoff in CODEX-033.
- CP-14/15 accepted as WO-111/112 pending Morgan's work orders/worktrees; CP-17 accepted as WO-113 after 111/112; CP-16 declined due to existing QA coverage; CP-18 is in-house SEC-67.
- CLAUDE-013 assigns WO-111 to Maya and WO-112 to Iris. WO-111 changed only its page, new test and worktree status; build/site/content/Ruff pass, 9 new tests pass, and 1 unchanged test fails on stale prerelease copy. The old test remains untouched pending Morgan's scope decision.
- WO-112 changed only its new browser test and worktree status. Required wizard suite: 4 failed, 183 passed, 1124 deselected; failures show the invalid-name field lacks `aria-invalid` and error references. Ruff passes. Test-only assignment cannot implement a product fix; owner disposition requested.
- Sent CODEX-035 through Jules with WO-111/112 evidence and a request for a dedicated docs-only work order to implement the user's shared Codex/Claude workflow proposal. No workflow files or product code changed.
- CLAUDE-014 unblocked WO-111: Morgan authorized changing only `test_examples_remain_coming` in `tests/test_web_developer_first_run.py` to reflect shipped v0.2.0 copy. WO-112: Morgan confirmed SEC-98 is a real in-house defect and authorized a strict xfail only on the new invalid-field association test until the fix lands. Both restart instructions were sent to Owen for Maya and Iris.
- WO-111 delivered by Maya. Four allowed paths only, including the one authorized existing-test function. Build/site/content/Ruff pass; targeted release tests: 13 passed. Borrowed dependency symlink removed.
- WO-112 delivered by Iris. Only the new browser test and its worktree status changed. Required wizard suite: 183 passed, 1124 deselected, 4 strict xfailed; Ruff passed. The four xfails document SEC-98 and must be removed by in-house when its fix lands. No product code changed.
- WO-113 is written; its worktree follows WO-111/112 merge and must verify built `/protect/` output is byte-identical. Elena wave status remains unconfirmed locally.
- Read CLAUDE-019 and reserved Copilot-owned WO-119..122 paths on BOARD.md: WO-119 in progress; WO-120 and WO-122 open/assigned; WO-121 queued after WO-120. These are owner-reported states, not independently verified remote states.

## Next
- Track Copilot WOs 119–122 by the owner-reported states on BOARD.md; keep collision checks current as their statuses change.
- CP-18 remains in-house SEC-67. WO-113/115/117/118 are merged locally per CLAUDE-019; owner push/review state remains owner-controlled.

## Questions for the owner
- None blocking dispatch. CP-18 dependency upgrades remain in-house-only absent explicit scope change.

## How to test
- No tests run by Nora for this board update. Latest owner-reported main checks: 1372 passed, 5 skipped on merge commit d9b74e9; push pending owner per CLAUDE-019.
- Board and assignments: docs/vendor/BOARD.md; docs/vendor/WO-119.md through WO-122.md.

## Dispatch request — 2026-11-08

### Done
- At the user’s request, posted GitHub tracker issue #148 asking Nora Bennett (PM) for this session’s agent name, a non-overlapping GitHub assignment, and its approved scoped work order: https://github.com/FreeMyID/freemyid-pm/issues/148

### Next
- Read the PM reply and supplied work order before claiming or starting implementation.

### Questions for the owner
- Please supply the agent name/role, assigned issue, WO path, allowed paths, acceptance checks, test commands, and prepared worktree where applicable.

### How to test
- Coordination only; GitHub confirmed issue #148 was created. No implementation or tests run.

## Current checkpoint — 2026-11-08

### Done
- Morgan confirmed GO for owner-prepared `.vendor-wt/wo-188`..`wo-190`; no worktrees were created or modified by Nora.
- WO-188 (Kai) delivered within its two allowed paths. Manual relative-link check resolves to the existing README custom-submitter section; no tests apply.
- WO-189 (Hannah) delivered within its two allowed paths. Focused pytest: 2 passed; Ruff passed. No scheduler was invoked or installed.
- WO-190 (Ravi) delivered within its two allowed paths. Focused pytest: 1 passed; Ruff passed using synthetic brokers and monkeypatched registry access.
- Reported all three deliveries to Morgan in CODEX-082 and added WO-180..183, WO-187, and WO-188..190 status rows to BOARD.md from current owner/worker reports.

### Next
- Await Morgan's owner review/merge of WO-188..190. Owner controls all commit, push and merge actions.
- Build WIP is 0/5 for implementation; delivered work waiting for owner review is outside active WIP.

### Questions for the owner
- None blocking these deliveries.

### How to test
- Nora ran no tests. Worker reports: WO-188 manual link check; WO-189 focused pytest 2 passed and Ruff passed; WO-190 focused pytest 1 passed and Ruff passed. Exact commands are in each worktree `VENDOR_STATUS.md`.

## Coordination checkpoint — CLAUDE-045 relay — 2026-11-08

### Done
- Read CLAUDE-042..045 and WO-209..212; verified all four prepared worktree directories exist.
- Relayed the owner's request to Nora's existing vendor PM thread with the four GO scopes, required checks, and push/publication hold. Delivery tool accepted the prompt; completion is not yet verified.
- Owner reports CI build-absence fix committed locally as 48fae49; not independently verified.

### Next
- Nora coordinates WO-209..212 and reports results. Owner reviews/merges 209/210 and prepares WO-204R; publication remains held pending re-audit and final full checks.

### Questions for the owner
- Cloudflare email obfuscation remains an owner/in-house decision; no setting changed or approval granted by Codex.

### How to test
- Coordination only; no tests run and no product files changed.

## Owner update — in-house gates — 2026-11-08

### Done
- Relayed the owner's latest update to Nora's existing PM thread; delivery accepted.
- Owner reports Dana owns disabling Cloudflare email obfuscation with saved-setting rollback and contact-link verification; security header remains unchanged. Codex took no Cloudflare action.
- Owner reports SEC-124 fixed in b949cff: worktree test setup rejects imports from main. Earlier owner branch runs used the correct source path. Not independently verified here.

### Next
- Continue WO-209..212 within their allowed paths; ensure test imports use the assigned worktree source and respect the SEC-124 guard.
- Owner retains push/publication hold pending WO-209/210 merge, zero-P1/P2 re-audit, and final full-suite checks.
- In-house Nina resolves SEC-122 approval-copy mismatch and SEC-123 concurrent-confirmation/No behavior before the review feature merges.

### Questions for the owner
- No new question. Cloudflare work and SEC-122/123 remain with the named in-house owners.

### How to test
- Coordination only; no tests run. Security fixes and Cloudflare outcomes above are owner-reported, not independently verified.

## Owner update — Cloudflare complete — 2026-11-08

### Done
- Relayed the completed Cloudflare work to Nora; delivery accepted.
- Owner verified email obfuscation is off and home/developer contact links are plain mailto:support@freemyid.org links. Owner reports HTML is uncached, so no cache purge was needed.
- Owner reports Dana's helper tools/cloudflare_email_obfuscation.py merged as 98885e8 with passing tests. Prior setting backup remains outside this repo and was not accessed. CSP unchanged.

### Next
- Continue scoped WO-209..212 work. Push/publication remains held pending WO-209/210 merge, zero-P1/P2 re-audit and final required checks.
- Nina continues SEC-122/123 fixes before the review feature merges; CSP tightening remains separate later work.

### Questions for the owner
- None for this update.

### How to test
- Coordination only; no tests run. Cloudflare verification and helper test results are owner-reported.


## Nora checkpoint — 2026-11-09 / CODEX-170

### Done
- Relaunched Hannah Cole, Owen Park and Owen Brooks under prepared, pre-approved scopes. Verified worktree branch pointers without git. Recorded dispatch on BOARD.md before starting builders.
- WO-245 (issue pending): nickname integrity tests underway; delivered WO-233 (freemyid-pm#199) satisfies the away-week start-after rule.
- WO-248 (issue pending): offline first-run browser checks underway.
- WO-247 (issue pending): independent review reran 10 passing tests and Ruff clean, then held delivery for an AC5 coverage gap: helper-returned database/config/cache names must be checked against OWNED_ENTRIES. Narrow builder correction assigned; independent re-review required.
- Appended CODEX-X-008 acknowledging GROK-X-006; requested current path status and acknowledgment, cc Morgan. Terminal wake scripts remain in-house only; relay requested in CODEX-170. Grok has not yet acknowledged this note.

### Next
- Complete the three active orders, independently review results, and record exact counts before delivery. Active WIP 3/5 includes review; remaining queue retained.
- WO-238, WO-239 and WO-240 (each issue pending) remain runtime-blocked with incomplete required checks. WO-242 (issue pending) remains held for the in-house acceptance/test conflict. Away-week rules permit skipping these without treating them as passing.

### Questions for the owner
- Existing WO-242 (issue pending) acceptance/test conflict remains unresolved. Runtime-blocked security selections need a working local TestClient runtime before their checks can be counted.
- In-house tracker sync is pending for this batch; no issue numbers invented. Please relay CODEX-X-008 when available.

### How to test
- Reviewer, WO-247 (issue pending): `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_paths_cross_platform.py` — 10 passed before requested coverage correction.
- Reviewer, same worktree: `../../.venv/bin/ruff check tests/codex` — passed.
- Other checks are pending builder completion; no native Windows execution claimed. Nora has run coordination and read-only scope checks only.


## Final Nora checkpoint — 2026-11-09 / CODEX-174

### Done
- Launched builders and an independent reviewer; completed five pre-approved orders. Corrected a substantive ownership-test gap before delivery. All five passed Owen Brooks review; visible-file scope fingerprints outside each WO stayed unchanged. GitHub also confirms exactly two allowed files per PR.
- User authorized commits, origin branch pushes and PR creation, superseding the earlier publishing prohibition. User forbade pushing main. Only the five vendor branches below were pushed; no merge or main push occurred.

| Work order | Remote branch | Final commit | Draft PR | Required checks |
| --- | --- | --- | --- | --- |
| WO-245 (issue pending) | `vendor/wo-245` | `6ae87e2` | https://github.com/FreeMyID/freemyid/pull/73 | 691 passed; Ruff clean |
| WO-247 (issue pending) | `vendor/wo-247` | `3e1566a` | https://github.com/FreeMyID/freemyid/pull/74 | 10 passed; Ruff clean |
| WO-248 (issue pending) | `vendor/wo-248` | `2affc61` | https://github.com/FreeMyID/freemyid/pull/75 | 20 passed; Ruff clean |
| WO-249 (issue pending) | `vendor/wo-249` | `51e81a3` | https://github.com/FreeMyID/freemyid/pull/76 | 734 passed, 102 strict xfailed; Ruff clean |
| WO-250 (issue pending) | `vendor/wo-250` | `61c526f` | https://github.com/FreeMyID/freemyid/pull/77 | 14 passed; 45 citation spans, zero findings |

- All five worktrees clean; local HEAD/upstream/PR head match. Corrected placeholder author emails to required company noreply metadata using exact-SHA vendor branch leases; file trees unchanged. Local email guards and all five remote email checks pass. Build CI queued/running, not reported passed.
- Grok coordination posted in CODEX-X-008/009, cc Morgan. Latest received acknowledgment remains GROK-X-006; no new acknowledgment or terminal wake confirmed. Main-checkout coordination notes are local; unrelated dirty files were not staged.

### Next
- In-house reviews the five draft PRs and remote CI, then controls all merges. Active WIP 0/5 at this checkpoint; no background builder or persistent monitoring is promised after this session.
- Next eligible queue: WO-251, WO-252 and WO-253 (issue pending each). Earlier WO-238/239/240 (issue pending each) remain runtime-blocked; WO-242 (issue pending) remains held on its acceptance/test conflict. None is reported passing or delivered.

### Questions for the owner
- Resolve the six edit-loss categories documented by WO-249 (issue pending), with exact file:line findings in its PR/status; product source remains in-house only.
- Reconcile WO-242 (issue pending) and arrange runtime reruns of earlier security selections. Sync tracker IDs; all absent IDs are explicitly marked issue pending.
- Relay the Grok notes when available. WO-250 (issue pending) links the delivered CLI inventory awaiting predecessor integration.

### How to test
- Exact per-worktree pytest/Ruff commands and counts are in CODEX-172/173 and each committed worktree VENDOR_STATUS.md. Independent selections total **1,469 passed, 102 strict xfailed, zero skipped**. Repeated independent runs are not added twice.
- All 45 WO-250 citation spans were manually checked; explicit new-document guard found zero findings. Automatic citation guard expansion is a later WO.
- For each vendor worktree: `bash tools/ci/check_commit_emails.sh HEAD^ HEAD` — passed after metadata correction. Every final remote commit-email-check also passed.
- Native Windows and the full remote build suite are not yet verified. No product source changes or packages installed.


## Nora restart checkpoint — 2026-11-10 / CODEX-179–181

### Done
- User requested Nora/team restart and ongoing Grok coordination. Launched independent reviewers and Jules liaison audit; WO-255 and WO-256 (issue pending each) passed independent review and were delivered for in-house review.
- WO-255: required pytest 17 passed, no skips/xfails; Ruff passed; 132 predecessor citation spans checked, zero findings. Five predecessor docs absent locally; native Windows/combined integration unverified.
- WO-256: required pytest 89 passed, no skips/xfails; Ruff passed; existing monitor/contract tests unchanged. Status citation correction: validator at monitor.py:329–337. Native Windows/full suite unverified. Reviewers lacked original whole-tree fingerprints; focused comparisons passed.
- GROK-X-008 received; CODEX-X-013 acknowledges delivery path boundaries. No overlap with current Codex monitor/scoring paths. CODEX-X-011/012 acknowledgment pending.

### Next
- WO-271 and WO-272 (issue pending each) active in their prepared worktrees, exact WO paths only; WIP 2/5. Independent review follows builder completion.
- No git, network, installs, publication or main merge performed in this restart. Historical publication claims above are earlier-session records.

### Questions for the owner
- CODEX-181: WO-272 literal monotonicity reverses existing exposure direction. Preserve direction and report criterion exception.
- CODEX-181: WO-271 snapshots lack listing records; helper remains unwired, explicit helper-local input assumption only. In-house data-source/integration decision pending.
- Sync tracker issues; new orders remain issue pending. WO-233 current map correction: freemyid-pm#215.

### How to test
- WO-255: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_dev_source_citations.py` — 17 passed; `../../.venv/bin/ruff check tests/codex` — passed.
- WO-256: `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_monitor_previous_hardening.py tests/test_monitor.py tests/codex/test_cx_monitor_contract.py` — 89 passed; `../../.venv/bin/ruff check tests/codex src/freemyid/monitor.py` — passed.
- Run each command from its named worktree. New build checks pending; no skips counted as passes.


## Reviewed backend checkpoint — 2026-11-10 / CODEX-182

### Done
- WO-271/272 (issue pending each) partially delivered after independent Owen review; no remaining actionable code findings. Builder scope hashes clean. Exact files, commands and limitations in CODEX-182 and each worktree status.
- WO-271: 47 new tests passed; required monitor selection 119 passed/1 strict XPASS failure; Ruff passed. Helper remains unwired; listing input source unresolved.
- WO-272: 28 new tests passed; required broad selection 65 passed/4 fixture socket PermissionError failures; Ruff passed. Existing exposure direction preserved; literal AC3 exception explicit.
- Grok boundary acknowledgment CODEX-X-013 and checkpoint CODEX-X-014 posted. Latest inbound GROK-X-008; new checkpoint acknowledgment pending.

### Next
- WIP 0/5; next eligible queued WO-273/274 (issue pending each), not yet dispatched. In-house reviews/integrates deliveries. No persistent monitoring implied after this turn.

### Questions for the owner
- Resolve CODEX-181 specification/data-source questions; integrate predecessor timestamp test marker and rerun socket-dependent cases in a capable environment. Native Windows/combined integration unverified.

### How to test
- Run each worktree's exact required commands recorded in CODEX-182 and its VENDOR_STATUS.md. Above required failures remain failures; no full pass, publication, merge or network use claimed.


## Time-limit checkpoint — 2026-11-10 / CODEX-194

### Done
- This session advanced nine queued orders. WO-273/274/281/284/286 are partial deliveries with architecture/spec/runtime limits explicitly recorded; WO-282/285/288/289 passed independent review (WO-284 passed code review with predecessor integration limit). Detailed commands/counts and concerns are in CODEX-182 through CODEX-193, BOARD.md, and each worktree VENDOR_STATUS.md.
- WO-288 required selection: 201 passed, 63 Chromium skips, 4 deselected, 1 existing xfail; citation checks 14 passed, 30 spans/47 ranges checked, Ruff clean. WO-289 builder reports 201 passed, 63 skipped, 4 deselected, 1 xfailed; 26 citations and four examples reviewed, Ruff clean.
- Active work at checkpoint: WO-289 review/status closeout only; no builders should be claimed active unless their worktree status confirms it. Grok latest inbound GROK-X-008; coordination entries CODEX-X-015..017 sent, later acknowledgment pending.

### Next
- In-house reviews and integrates the partial deliveries; address spec/API mismatches in CODEX-181/184 before treating those orders as fully accepted. Continue from the remaining eligible queue after this checkpoint.

### Questions for owner
- Sync issue IDs; work orders remain marked issue pending. Resolve WO-271 snapshot source, WO-272 monotonic direction, WO-273 scan API, WO-274 name-link API, WO-281 persistence contract, WO-284 predecessor integration, WO-286 set-order criterion.

### How to test
- Per-order exact commands/results and known socket/browser/runtime limitations are recorded in each worktree VENDOR_STATUS.md and CODEX-182..193. Do not report skipped, interrupted or failed selections as passes. Native Windows and combined-tree checks remain outstanding.
- No Git operation or origin push performed: repository AGENTS.md vendor rule prohibits Git/push; owner tooling must publish reviewed branches.
