# WO-215 status

## Done

- Clarified in `docs/dev/TESTING.md` that SEC-124 rejects imports from another checkout's `src/`, allows site-packages, and requires `PYTHONPATH="$PWD/src"`; added the exact shared-venv command from a `.vendor-wt/wo-NNN` root (`tests/conftest.py:27-36`).
- Documented browser requirements and fail-on-missing mode, OS markers, real-scheduler CI/OS gate, and local scheduler block (`tests/conftest.py:51-126,157-184,346-357`; `pyproject.toml:80-92`).
- Made explicit that `tests/test_web_*.py` always get `web_dist`; Codex/Copilot tests get it when source matches built-output paths or imports a `test_web_` helper. Explained build.yml default skips versus pages.yml strict tests, with direct file:line citations (`tests/conftest.py:129-180`; `.github/workflows/build.yml:17-40,79-84`; `.github/workflows/pages.yml:74-101`).
- Added local web build/check and public sample-registry instructions with citations (`web/package.json:12-16`; `docs/handoff/web-v3.md:39-48`; `tests/conftest.py:38-49,368-375`).
- Added explicit file:line citations for the local test environment and vendor checklist (`README.md:61-68`; `docs/vendor/CLAUDE_TO_CODEX.md:705-708,731`).

## Next

- Owner review and merge.
- Recheck citations if source or workflow line numbers change.

## Questions for the owner

- None.

## How to test

- After the documentation clarification, `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "doc or testing"` — **476 passed, 7 skipped, 2,155 deselected, 1 xfailed** (one warning). An earlier sandboxed run had an unrelated local-socket permission failure; its elevated rerun passed, and this final rerun passed in the default sandbox.
- No product code changed. No git, network, or package installation used.
