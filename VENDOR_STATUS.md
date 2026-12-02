# WO-121 status (Malik Johnson, test-quality)

## Done
- `tests/test_cli_docs_match_source.py` fixed per the owner check-in:
  - No `click` import. Groups are found by duck typing (`commands` + `list_commands`); hidden flags
    are read with `getattr(cmd, "hidden", False)`. This removes the module-level `isinstance`
    assert that broke collection.
  - Ruff: `re.DOTALL | re.MULTILINE` instead of `re.S | re.M` (FURB167); nested ifs in
    `_resolve` combined (SIM102).
- Only allowed paths changed (see the stray-files note below).

## Next
- Owner: run the commands below. If a real docs-vs-code mismatch shows up, tell me the case and I
  will add a strict xfail on that one case.

## Questions for the owner
- **Unverified.** The shell is blocked again in this session (bubblewrap needs `slirp4netns`), so
  I could not run pytest or ruff after these edits. No xfail added: I have no failing case to cite.
- **Stray files to delete:** by mistake I created three scratch files in the repo root, and could
  not remove them (no shell): `VENDOR_STATUS.md.new`, `VENDOR_STATUS.md.tmp`, `VENDOR_STATUS.md.2`.
  They are outside the allowed paths; please delete them before committing.

## How to test
```
PYTHONPATH=src /home/geekedsilicon/Documents/CODE/Data_Removal/.venv/bin/pytest -q tests/test_cli_docs_match_source.py
/home/geekedsilicon/Documents/CODE/Data_Removal/.venv/bin/ruff check tests/test_cli_docs_match_source.py
```
Results: **unverified** (not run; the previous run by the owner hit the collection error fixed above).
