# VENDOR_STATUS: WO-123 (Malik Johnson, Copilot test-quality)

## Done
- Added `tests/test_web_release_claims.py` (only file changed besides this one).
  - Scans every built page in `web/dist` against `site_src/data/release.yaml` (version read from the file, never hard-coded).
  - Fails if any page (except release-notes/changelog history pages) shows "version X.Y.Z", "vX.Y.Z" or a `/releases/tag/vX.Y.Z` link that differs from the release version.
  - With no published version: fails on any "Available now" badge, "Download FreeMyIDSetup" text or `.exe` link. This branch is tested on small synthetic pages, so no data is edited; the real-site test only exercises the current (published) branch.
  - Download page: no other version number appears there.
  - Two self-tests prove the checker catches mismatches in both branches.
- No per-page assertions from existing tests were copied.

- **Check-in fixes (after owner run: 3 passed, 2 failed):**
  1. `test_built_pages_state_only_the_published_version`: the matcher now ignores date-shaped versions (first part >= 2000, e.g. `2026.11.06`), which are broker registry/checklist data versions, not app versions. Only "version X.Y.Z", "vX.Y.Z" and `/releases/tag/` links are still checked. Added `test_checker_ignores_date_shaped_data_versions`.
  2. `test_checker_flags_download_and_badge_without_published_version`: I deduped in the checker (in the test file; no `web/` change). One finding per page for the download problem (the "Download FreeMyIDSetup" text and the `.exe` link are the same problem), so the expectation is now `["download/index.html", "home/index.html"]`.

## Next
- Owner reruns the tests below against `web/dist`. If a real mismatch shows up, mark only that case strict xfail.

## Questions for the owner
- **UNVERIFIED:** my sandbox still cannot start a shell (bubblewrap needs `slirp4netns`), so I could not rerun pytest or ruff after these edits. Please run the commands below and send me the result.
- No product bug found.

## How to test
```
cd web && pnpm build && cd ..
PYTHONPATH=src /home/geekedsilicon/Documents/CODE/Data_Removal/.venv/bin/pytest -q tests/test_web_release_claims.py
/home/geekedsilicon/Documents/CODE/Data_Removal/.venv/bin/ruff check tests/test_web_release_claims.py
```
Results: owner's earlier run was 3 passed, 2 failed (before these fixes). After the fixes: not run by me (see above), unverified.
