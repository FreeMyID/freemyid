# VENDOR_STATUS: WO-120 (CLI documentation fixes, GP-01)

## Done
Docs only (docs/CLI.md, README.md, docs/USER_GUIDE.md). No code or tests changed.

- **CLI-A03:** docs/CLI.md command table now lists `checklist list`, `checklist show ID`, `checklist done ID`,
  `checklist undo ID` with `-p/--profile`, linking the `checklists/1` and `checklist/1` sections.
  Source: `cli.py` lines 793-794 (list), 818-819 (show), 857-858 (done), 864-865 (undo); `ChecklistProfileOpt`
  defines `--profile/-p`; schema names from the existing sections.
- **CLI-A05:** README Commands section and USER_GUIDE "For helpers" section link to docs/CLI.md. README also
  gains rows for `doctor [--offline]` (`cli.py` 173-174), `setup --from FILE [--check] [--yes] [--update]`
  (148-159, 161-163), `search-engines [open|done|undo ID]` (881-882; opens guided steps, does not search the
  engines) and `checklist`.
- **CLI-A04:** documented `freemyid setup --no-web --prefill BUNDLE` (`cli.py` 148-150, 167-169: prefill is
  only passed on the `--no-web` branch) and `freemyid profile add --prefill BUNDLE` (514-516:
  `setup(prefill=prefill, web=prefill is None)`). Docs now say plain `setup --prefill BUNDLE` opens the web
  wizard and ignores the bundle (164-166). README's old "profile add: Same as setup" row corrected.
- **CLI-A02:** docs/CLI.md `--json` rules now say: success prints exactly one JSON object; failure exits
  nonzero; most failures print `error/1`, some usage/selection errors (exit 2) print nothing on stdout and a
  message on stderr; check the exit code first. Basis: `_pick_one` (`cli.py` 70-90) prints to stderr and exits
  2 without emitting JSON; `_fail` (`cli.py` ~203) emits `error/1`.

Line numbers were counted by hand from the file view (the shell and grep were unavailable in my sandbox), so
they may be off by one or two.

## Next
Nothing for this work order.

## Questions for the owner
- Plain `setup --prefill BUNDLE` silently ignores the bundle (web branch). You chose docs-only; a code fix or
  warning could follow as a separate work order (`cli.py` is in-house).

## How to test
**Unverified:** I could not run `pytest -q tests/test_cli*.py` or `ruff check`: every shell and grep call failed
with a sandbox error (Bubblewrap needs `slirp4netns`). No `.py` file was touched, so these results should be
unchanged. Please run:

```
PYTHONPATH=src /home/geekedsilicon/Documents/CODE/Data_Removal/.venv/bin/pytest -q tests/test_cli*.py
```

Also check by hand that each spelling above matches `freemyid <command> --help`.
