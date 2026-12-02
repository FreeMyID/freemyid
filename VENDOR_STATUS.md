# WO-272 (issue pending) — Exposure-score edge cases

## Done

- Modified only `src/freemyid/engine/exposure_score.py`, the new
  `tests/codex/test_cx_exposure_score_edges.py`, and this status.
- Acceptance checklist:
  - [x] Empty registries and unchecked manual-only sets retain score 0 with the existing
    `not_checked` band and explicit unavailable wording; no new JSON sentinel or shape.
  - [x] All-uncertain sets disclose possible matches in headline, coverage and explanation.
    Unknown match levels with no conclusive results use the existing unavailable band
    instead of `none_found`. Mixed clear/unknown sets say no *confirmed* listings.
  - [ ] Literal AC3 reverses the published score direction; see Questions below. Tests
    instead preserve the existing exposure direction across all categories, possible
    counts, confirmed counts, ordering and the cap at 100.
  - [x] Negative, missing, boolean or nonnumeric injected relative counts cannot subtract
    exposure, crash summation, or disagree between score lines and drivers. Counts are
    normalized per listing so a negative count cannot cancel another listing's count.
    An injected `None` listing collection retains the site's confirmed evidence.
  - [ ] All existing exposure score tests pass: four integration tests cannot open the
    fixture server in this sandbox. All other selected existing tests passed unchanged.
- Added 28 focused test cases. Before implementation, the initial 27-case regression
  file produced **11 failed, 16 passed**. The failures demonstrated unknown-match
  misleading text, missing uncertainty guidance, negative-count subtraction, and
  `None`/nonnumeric count or missing collection exceptions. One mixed uncertainty case
  was added afterward.
- Source/API contracts, score version, valid count arithmetic and documented score
  direction are preserved. The score remains an integer within 0..100; no in-house
  model or coverage helper was edited.
- Compared all **1,351** visible regular files outside allowed scope to pre-build SHA256
  fingerprints: zero changed files. Excluded caches, dependencies, Git metadata and
  symlinks. No Git, installs, network access or real personal data was used.

## Next

- Ready for Owen Brooks independent review; this is a partial/spec-exception delivery
  candidate, not a claim that every acceptance criterion or required check passed.
- In-house reruns four fixture-server integration cases in a socket-capable environment
  and decides AC3 wording. No merge or publication performed by this builder.

## Questions for the owner

- **AC3 contradiction:** the work order says adding a confirmed listing must never raise
  the score, but existing module documentation at
  `src/freemyid/engine/exposure_score.py:7-17` defines exposure points added by confirmed
  listings, and `tests/test_exposure_score.py:41-75` fixes those positive weights.
  Reversing the direction would violate existing tests and the instruction to preserve
  public behavior. Conservative choice, coordinated with Nora: adding exposure cannot
  lower the score; removing it cannot raise the score. Literal AC3 remains unmet pending
  in-house clarification; no safety-style score or coverage-based numerical rescaling
  was introduced.
- Numeric score 0 without conclusive results remains accompanied by the existing
  unavailable sentinel band, rather than replacing the integer with `None` (a contract
  change outside this WO).
- The prepared worktree lacks a local `docs/vendor/WO-272.md`; the authoritative scope
  and full criteria were supplied in the parent session and dispatch. No WO/rules file
  was created or modified, and no branch refresh was attempted under command bounds.
- Tracker issue remains pending. Native Windows and full application suite unverified.

## How to test

From `.vendor-wt/wo-272`:

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_exposure_score_edges.py`
  — **28 passed in 0.19s**, zero skips or xfails.
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "exposure_score"`
  — initial required run **64 passed, 4 failed, 2,658 deselected** before the final mixed
  uncertainty test was added. All four failures are socket sandbox errors below.
- Final expanded selection:
  `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q --tb=short tests -k "exposure_score"`
  — **65 passed, 4 failed, 2,658 deselected**, one Starlette deprecation warning, in 3.16s.
  No skipped tests were counted as passes. The four failures occur before scoring at
  `src/freemyid/engine/_dev/__init__.py:87`, creating `ThreadingHTTPServer`:
  `PermissionError: [Errno 1] Operation not permitted`.
  - `tests/test_exposure_score.py::test_zero_score_always_comes_with_coverage`
  - `tests/test_exposure_score.py::test_scan_stores_score_version_drivers_and_category`
  - `tests/test_exposure_score.py::test_older_v1_scan_still_reads_and_trend_flags_formula_change`
  - `tests/test_exposure_score.py::test_cli_exposure_json_score_fields`
  These integration checks are **unverified in this sandbox, need in-house rerun**;
  they failed here, rather than being automatically skipped.
- `../../.venv/bin/ruff check tests/codex src/freemyid/engine/exposure_score.py`
  — **all checks passed**.
- Tests use synthetic reserved `.example` hosts and in-memory models; no browser/native
  Windows/full-suite or remote CI pass is claimed.
