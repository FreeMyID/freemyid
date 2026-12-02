# WO-271 (issue pending) — Monitor relist helper

## Done

- Added pure, unwired `relisted_listings(previous, current)` in `src/freemyid/monitor.py`.
- Copied delivered WO-256 (issue pending) monitor source first under the away-week predecessor rule. Preserved its timestamp hardening. Predecessor test updates were not copied because those paths are outside this WO.
- Acceptance checklist:
  - [x] Removed/not_found to found/reappeared yields a relist; never-seen, already-present, uncertain, failed, request-acknowledged and newly absent records do not.
  - [x] Broker-qualified Listing `id` takes priority, then broker and normalized URL. Case, trailing slash, fragment and known tracking parameters normalize; meaningful query values/ports distinguish records. Malformed URLs are rejected.
  - [x] Empty, malformed and existing broker-health-only snapshots return an empty result without inferring listing absence.
  - [x] Deterministic broker/id/URL ordering; exact duplicate current records deduplicate. Conflicting current records for one identity and conflicting previous presence states suppress relists conservatively.
  - [x] Existing monitor signatures, output keys, monitor/1 schema and CLI wiring unchanged beyond carried-forward WO-256 timestamp fix.
  - [ ] Required existing-monitor selection is not clean in this old base: one predecessor strict xfail now XPASSes after its delivered source fix.
- Added 47 offline regression cases with synthetic identifiers and reserved example.test URLs. No source outside the allowed module or existing tests were changed.
- Compared visible regular-file hashes before/after: 1,352 baseline files; zero outside-scope changes/additions (excluding test caches). No git, network, installs or real requests.

## Next

- Ready for Owen independent review as partial delivery with the integration limitations below. In-house owns acceptance and merging.
- Integrate WO-256 test changes before rerunning the required complete monitor selection.

## Questions for the owner

- Existing monitor/1 contains only broker health and no listing records. This helper therefore defines an explicit helper-local input: `{"listings": [...]}`; each mapping uses Listing's optional `id`, `broker_id`, `url`, plus a separately supplied ListingState `state`. This is not a persisted schema, does not change Listing, and is not called by existing monitoring. In-house must decide the future data source/integration; no working relist scan is claimed.
- Conservative ambiguity choices: only explicit removed/not_found then found/reappeared counts, unknown prior observations never count, IDs are broker scoped, ambiguous duplicates yield no result. URL identity case-folds path/query as requested and removes only utm_* / gclid / fbclid / msclkid tracking keys.
- This prepared worktree is older than the current main-checkout work orders/channel. No git/rebase was performed under command restrictions. Current WO scope/away-week override came from Nora's dispatch; delivered predecessor source was inspected read-only.
- WO-256 fixed the timestamp bug but its corresponding marker-removal test file is outside this WO's allowed writes. The old `tests/codex/test_cx_monitor_previous_hardening.py::test_cli_drops_huge_previous_generated_at_instead_of_copying_it` consequently strict-XPASSes. Do not count the required selection as passing.
- Tracker issue pending. No native Windows, browser, full-suite or serialized listing-snapshot integration run performed.

## How to test

From `.vendor-wt/wo-271`:

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_monitor_relist.py` — **47 passed in 0.19s**, no skips/xfails.
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "monitor"` — **1 failed (known strict XPASS), 119 passed, 2626 deselected**, one unrelated Starlette deprecation warning, in 4.56s. Failure is the predecessor integration issue described above; no other failures.
- `../../.venv/bin/ruff check tests/codex src/freemyid/monitor.py` — **all checks passed**.
- Tests use only helper inputs/fakes, preserve input records and verify sorted results under reordered inputs. Source tests import this worktree's `src` via PYTHONPATH.
