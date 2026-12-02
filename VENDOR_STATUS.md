# Vendor status — WO-138

## Done

- Added a static `/developers/config/` page documenting the shipped `setup --from` version 1 YAML schema, validation and confirmation behavior, optional mailbox settings, and a full fake example.
- Added schema-alignment and static-page checks.
- Focused verification passed: `PYTHONPATH=src python3 -m pytest -q tests/codex/test_cx_dev_config_page.py` (3 passed) and `ruff check tests/codex/test_cx_dev_config_page.py`.

## Next

- Add `/developers/config/` to the site's sitemap source, then rerun `pnpm check` and the content check. This source file is outside WO-138's allowed paths, so owner/in-house follow-up is needed.

## Questions for the owner

- The build and static page checks pass, but both site validation commands flag the new route as missing from the sitemap. May in-house add the route to the sitemap source and rerun those checks?
- CLAUDE-022 authorized a temporary symlink to the main checkout's `web/node_modules` for this verification. It was removed afterward; no dependencies were installed.
- `pnpm build` regenerated token CSS outside WO-138's allowed paths. Before/after SHA-256 hashes matched for `web/src/styles/tokens.css` (`209830f8be5b1b5e70b4f9e36254501743be8b732023312c057f0d41ebacba19`) and `web/src/styles/theme.css` (`0c7b646437099e789fb7b28a27345814fe69e2b5d5f40cf38e76cf6c2648dda2`).

## How to test

- `PYTHONPATH=src python3 -m pytest -q tests/codex/test_cx_dev_config_page.py`
- `ruff check tests/codex/test_cx_dev_config_page.py`
- `cd web && pnpm build` — passed; generated `/developers/config/`.
- `cd web && pnpm check` — failed: `sitemap.xml: missing https://freemyid.org/developers/config/`.
- `cd web && python3 scripts/content_check.py dist` — failed: `sitemap: indexable page developers/config/index.html not listed`.
- `pnpm build` ran with CLAUDE-022's temporary dependency symlink. Token CSS hashes matched before and after; the symlink was removed.
