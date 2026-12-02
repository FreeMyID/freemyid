# WO-286 (issue pending) — Bounded nickname expansion

## Done

- Existing `_index()` already used `functools.cache`; retained that implementation rather
  than adding a second index. Captured 200 existing public nickname-table tokens and their
  expansion sets before editing; the frozen results live in the new test file.
- Added `MAX_VARIANTS = 32`. Index membership keeps its own lookup token, then at most 31
  alternatives selected in lexical order. Current table maximum is 11, so its expansion
  results are unchanged. Public `expand(first) -> set[str]` and `groups_of` remain unchanged.
- Acceptance checklist:
  - [x] 200 frozen pre-change expansion sets pass.
  - [x] A counting `GROUPS` wrapper proves one index traversal and one cache miss across
    1,000 lookups, followed by 999 hits.
  - [x] Synthetic 100-token groups, in forward and reverse order, produce the same capped
    membership, keep the requested token, and return exactly 32 variants.
  - [x] Every current table token remains bounded; unknown/blank and no-chaining behavior
    is preserved.
  - [x] All 623 unchanged predecessor table-integrity cases pass against this source.
  - [ ] Literal deterministic **iteration order** is not provided: existing public output
    is a set. Deterministic selected membership is implemented without a return-type change.
- Only the nickname module, new test and this status were written. No new dependencies,
  real personal data, network, Git or installations. Common given-name tokens are existing
  public table data; no personal profiles or listing data are used.
- Scope baseline captured 1,352 regular files. Audit before status creation found exactly
  the allowed source/test changes, no removals and no outside-scope change. Final audit
  includes this status as the third allowed path.

## Next

- Ready for Owen Brooks's independent review as a partial/spec-exception delivery.
- In-house retains acceptance and merge control.

## Questions for the owner

- Confirm deterministic membership satisfies the ordering intention; providing ordered
  iteration requires changing the existing set return contract and is outside this WO.
- Local prepared base already has the cached index. The source nickname table is AST-identical
  to delivered WO-245, so no predecessor source copy was needed. Its test file is absent in
  this old base: reran it read-only without copying it outside the exact allowed paths.
- Native Windows/full integration remain unverified. Tracker issue is pending locally.

## How to test

From `.vendor-wt/wo-286`:

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_nickname_index.py`
  — **203 passed in 0.26s**, zero skips/xfails.
- Required `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "nicknames"`
  — **1 passed, 2,901 deselected**, one existing Starlette deprecation warning, in 3.17s.
  This plural selector covers only one existing test; it does not select the new singular
  `nickname_index` file. The explicit focused command above supplies its actual coverage.
- `../../.venv/bin/ruff check tests/codex src/freemyid/engine/nicknames.py`
  — **All checks passed**.
- Supplemental unchanged matcher cases:
  `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/test_matcher_variants.py tests/codex/test_cx_name_variants.py`
  — **68 passed in 0.21s**.
- Read-only predecessor test execution:
  `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q --noconftest ../wo-245/tests/codex/test_cx_nickname_table.py`
  — **623 passed in 0.14s**. These are pure table tests; `--noconftest` avoids loading the
  sibling worktree's package-path guard. Imports use this worktree's explicit `PYTHONPATH`.
- Before the source cap, the new suite reported **201 passed, 2 failed** for the absent
  cap constant. No skips or expected failures conceal a defect.
