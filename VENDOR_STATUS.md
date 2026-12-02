# Vendor status — WO-137

## Done
- Added a static, no-client-JavaScript CLI reference at `/developers/cli/`.
- Generated `_commands.json` from the visible Typer/Click command tree. Every command, summary, argument, option and root option includes a `src/freemyid/cli.py` line reference; the test keeps the data synchronized with the registered CLI.
- The reference lists `search-engines` as a bare command, matching the registered command tree; there is no `search-engines list` subcommand in the source.
- Focused test: `python3 -m pytest -q tests/codex/test_cx_dev_cli_page.py` — 2 passed.
- Ruff: `ruff check tests/codex/test_cx_dev_cli_page.py` — passed.

## Next
- In-house owner to add the link from `web/src/pages/developers/index.astro` and decide whether to add the route to `site_src/pages.yaml`; both are outside this work order's allowed paths. The route is currently `noindex` until that owner decision.

## Questions for the owner
- Please confirm the intended publication/indexing path for this new reference (navigation link and sitemap manifest). The work order assigns the developers page link to in-house.
- The CLI source has no `search-engines list` subcommand. If documentation intends such a command, it needs a separate CLI change/work order; this page reflects current source behavior.

## How to test
- Passed: `python3 -m pytest -q tests/codex/test_cx_dev_cli_page.py` (2 passed).
- Passed: `ruff check tests/codex/test_cx_dev_cli_page.py`.
- Passed: `cd web && pnpm build` using the owner-authorized temporary symlink to the main checkout's `web/node_modules`. Astro built 60 pages; CSP tightening processed 65 pages. It emitted the existing Shiki/CSP warning.
- Passed: `cd web && pnpm check` — 65 HTML files checked; 58 indexable; OK.
- Passed: `cd web && python3 scripts/content_check.py dist` — OK; host-hash leak scan was OFF because `tools/private_host_hashes.txt` is absent.
- CSS safety check: `web/src/styles/tokens.css` and `theme.css` SHA-256 hashes were unchanged by the build/token generation.
- The temporary `web/node_modules` symlink and generated `web/dist` were removed after checks; no packages were installed.
