# Codex vendor status — WO-201 — Kai Nakamura

## Done
- Refreshed `web/src/pages/how-it-works/index.astro` with the route-scoped refresh layer and `.site-refresh` wrapper. Kept the page title/lead, four-step order, three request-method descriptions, safeguards, guides link, and download CTA.
- Replaced the Aceternity timeline imports with a semantic ordered list. Added accessible breadcrumb navigation with 44px minimum rows, two conceptual illustrations, clearer cards, and a calm practice-mode callout.
- Updated the daily-check sentence with D8's condition: the PC is on and the user is signed in. No guarantee or absolute-outcome language was introduced.
- Added `tests/codex/test_cx_how_it_works_refresh.py` for built route presence, H1, ordered steps, key process details, image alternatives, guides link, request methods, and practice guidance.
- Manual source review confirms the new layout is one column at narrow widths and two columns from 56.25em, uses existing design tokens, and has text-bearing keyboard links. Rendered contrast, 200% zoom, Windows scaling, and real keyboard interaction could not be verified without a successful build/browser preview.

## D8 copy review
- The once-daily check qualifier and printable report wording align with D8.
- Existing process/safeguard statements are preserved with their source comments, but several are not stated in D8's explicit allowed-claims list: personal-detail fields collected, no SSN/bank/card details, per-site data/mailbox scope, three request methods and their behavior, practice-mode behavior, email approval defaults, CAPTCHA handoff, and site-specific status. Flag these existing claims for owner review against their cited sources; this WO added no new claims beyond the D8 qualifier.

## Next
- Morgan to run `tools/vendor.sh webcheck` or provide a worktree with dependencies/build output so the required built-page test and rendered QA can run.
- Owner review/merge for issue #184. No changes were made outside the WO's three allowed paths.

## Questions for the owner
- Please confirm whether the preserved, source-cited process/safeguard claims listed above are acceptable under the D8 copy gate or need a later copy work order.
- Please run the site build/check once dependencies are available; no packages were installed.

## How to test
- `cd web && pnpm build` — blocked: `ERR_MODULE_NOT_FOUND`, package `yaml` missing from `web/node_modules`.
- `PYTHONPATH=src FREEMYID_REQUIRE_WEB_DIST=1 ../../.venv/bin/pytest -q tests/codex/test_cx_how_it_works_refresh.py` — 4 setup errors because `web/dist/how-it-works/index.html` does not exist after the blocked build.
- `../../.venv/bin/ruff check tests/codex/test_cx_how_it_works_refresh.py` — passed.
- `cd web && pnpm check` — blocked: `ENOENT`, `web/dist` is absent.
- No browser screenshot/manual rendered checks could run. No dependencies were installed; no network, git, push, merge, or publishing was used.

Issue: #184. WIP: 1/5.
