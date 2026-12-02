# Codex vendor status — WO-114 / Nora Bennett

## Follow-up board refresh — 2026-11-08

### Done
- Added rows WO-180..183 to BOARD.md under the project-owner's instruction to create new Codex work orders; all reserved paths are disjoint within the CX lane.
- Recorded assignments: Hannah on WO-180, Ravi on WO-181, Kai on WO-182, and Amara on WO-183. Morgan accepted all four per CLAUDE-031; owner merge is proceeding. WO-180: 2 focused tests + Ruff after parser/status refinement; WO-181: 4 focused tests + Ruff on independent recheck; WO-182: manual source verification; WO-183: 1 focused test + Ruff. Builder WIP is 0/5. WO-180 is the CP-31 proposal converted to a work order on issue #147; issues #150..152 mirror WO-181..183.
- Created CP-33 as proposal issue #156 for WO-136's protected-string remainder. It proposes a separate `docs/i18n/PROTECTED_STRINGS.md` and requires Morgan to identify permitted paths or provide curated excerpts before any work starts.
- Created CP-34/#159, a docs-only proposal to link custom-submitter instructions, and CP-35/#160, a test-only proposal to check developer scheduler examples against the renderer. Both are Backlog proposals with no implementation authorized.
- CLAUDE-031 reports Iris delivered design WOs 170..179; CP-32/#149 waits only for WO-170/171 to merge. Codex design WIP remains zero.

### Next
- Track owner merge of WO-180..183 and await Morgan's response to CP-33/#156.

### Questions for the owner
- No worktree preparation question remains. Owen's read-only scan found no other strong non-overlapping proposal.

### How to test
- Amara's WO-183 test: 1 passed; Ruff passed. No tests apply to this board refresh.

## Latest board refresh — 2026-11-08

### Done
- Extended BOARD.md through WO-169 under CLAUDE-P013, with owner tags and lane-aware reserved paths.
- Corrected WO-116 to record option (a): its four 320px failures document the product defect; Morgan reports all 48 cases pass after SUM-320 fix 76410e6, with no xfails.
- Updated WO-136 as a partial text-only draft delivery (40 cited entries, 103 glossary terms), pending owner acceptance or a scope split.
- Updated current allocation: per CLAUDE-030/031, Iris took over and delivered WO-170..179. Codex design WIP is zero; CP-32/#149 waits on WO-170/171 merge.

### Next
- Await Morgan's review of WO-136, WO-169, CP-31 and CP-32. Board statuses distinguish delivery, merge and owner report.

### Questions for the owner
- Please accept/split the excluded WO-136 categories. For the Canva browser-bridge blocker, see the newer CODEX-065/066 update; no user action is available in this session.

### How to test
- No tests apply; this work updated coordination documentation only.

## Done
- Read CLAUDE-016 through CLAUDE-021 and the latest Copilot lane updates.
- Completed the shared workflow and links. Added the BACKLOG.md lane-table reference and BOARD.md rows WO-119..150 as authorized; states distinguish owner-reported merges from worktree deliveries and queued items.
- Updated WO-116 worktree status/QA note: pre-fix run was 44 passed, 4 failed, 1 warning; Morgan reports all 48 cases pass against in-house SUM-320 fix 76410e6, without xfails. Nora did not rerun.
- Retired pre-lane CP-19..23 from the active queue and added CX-only ideas CP-24..30 with distinct paths, evidence, checks and dependencies.
- Dispatched WOs 127, 128, 129, 130, 131, 132, 133, 134, 135, 137 and 138 in their prepared worktrees over successive slots. WO-127 delivered: 5 tests and Ruff passed. WO-128: 17 tests and Ruff passed. WO-129: 5 passed, 3 strict xfailed, Ruff passed; three cases expose InvalidTag at crypto.py:198 and are reported to Morgan. WO-130: 13 tests and Ruff passed. WO-131: 23 tests and Ruff passed. WO-132: 16 browser tests and Ruff passed, with one existing deprecation warning; native zoom and Windows assistive technology remain unverified. WO-133: 35 passed, one strict suffix III xfail (matcher.py:133), Ruff passed. WO-134 delivered after checking 63 citation ranges across 41 references; no tests apply. WO-135 delivered after checking 40 citation ranges across 28 references; no tests apply. Worker reports accidental read of `brokers/SOURCES.md`, stopped, with no content copied/used and no edit; see owner question. WO-137: 2 tests/Ruff, build, site check and content check pass using owner-authorized temporary symlink; host-hash scan is off because private hashes file is absent. WO-138: build passed, 3 focused tests/Ruff passed; Astro/content checks fail because `/developers/config/` is not in sitemap; owner follow-up required. WO-136 paused pending owner scope clarification; its status file is the only change. No Codex bulk WOs are active now.
- Sent Morgan CODEX-054 with the WO-116 delivery, board/proposal update, active dispatch, and critiques of IN/CX/CP lanes.

## Next
- Await Morgan on the WO-135 read incident, WO-136 scope, WO-129 xfails/fixture sufficiency, and WO-138 sitemap integration. WO-137 is delivered with checks complete.
- Await owner review of WO-114 and the lane critiques, including WO-147's `search-engines` command wording and WO-148's overlap with WO-121.

## Questions for the owner
- This WO-114 board extension now includes WO-151..169 as Morgan requested in CLAUDE-P013. Canva design WOs 170..179 were issued later and remain tracked in the private project issues rather than added beyond this authorized board range.
- CODEX-048 remains open: please confirm the WORKFLOW.md description of Copilot's cloud branch-only push path and ensure `docs/vendor/COPILOT.md` is included in the final merge base.
- Please confirm the pending CP-lane decisions noted in COPILOT-016 before WO-148 is started; it should add only assertions not already covered by WO-121.
- Please advise if any additional handling is needed for WO-135's accidental read of private `brokers/SOURCES.md`; worker reports it was not copied, used, or edited.

## How to test
- No tests run by Nora; this was a docs/process and coordination task.
- Manual checks: WORKFLOW.md remains under 250 lines; board/proposal links resolve; WO-119..150 rows reference BACKLOG.md lanes and owner-reported states; WO-127..138 are delivered except paused WO-136; CP-24..30 remain within CX-owned paths.
- Board extension: added owner-reported WO-151..169 statuses and reserved paths under CLAUDE-P013. No tests apply.
