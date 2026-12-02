# WO-281 (issue pending) — Checklist-state recovery: partial delivery

## Done

- Added only `tests/codex/test_cx_checklist_state_recovery.py` and this status.
  No product-code change was warranted by the valid-interface tests.
- Added 13 focused checks proving that malformed checklist-id values and unknown
  detail fields leave readable ticks intact, removed-item ticks remain readable
  without inflating current checklist counts, and an injected failed event append
  leaves the previous tick and event list intact.
- Existing checklist-state tests pass unchanged in a direct offline selection.
- All events satisfy the existing `Event.detail: dict[str, Any]` model contract.
  Tests do not bypass validation to manufacture impossible event instances.
- Scope fingerprint covers 1,352 original regular files, excluding Git metadata,
  caches and generated dependency/output folders. No outside-scope change or
  addition was found; the module and existing tests are unchanged.
- Synthetic IDs only; existing isolated store fixture supplies temporary storage.
  No new path construction, network access, installs or Git commands.

## Acceptance checklist

- [partial] AC1: malformed tick-id values, unknown fields and removed-item ticks
  covered through the real event interface. Empty/truncated/list/BOM-CRLF JSON
  state files cannot be exercised because no such state file interface exists.
- [blocked] AC2: same-directory temporary-file/replace writes are absent from this
  module. The injected append-failure check is explicitly not a proof of atomic
  replace, database transaction durability or recovery from corrupted storage.
- [x] AC3: no platform-specific paths; tests use the existing temporary store fixture.
- [partial] AC4: all existing `tests/test_checklist_state.py` tests pass unchanged.
  The broader required keyword selection remains incomplete on a wizard
  TestClient test; it is not reported as passing.

## Next

- Ready for Owen Brooks's independent review as a partial/blocker delivery.
- In-house retains acceptance and any scope/model/storage changes.

## Questions for the owner

- WO-281 assumes a JSON checklist-state file, but `checklist_state.py:5-10,68-78`
  reads append-only encrypted audit Events, and `checklist_state.py:86-94` appends
  through `store.log`. `storage/db.py:363-385` implements persistence in the
  in-house storage layer. No JSON state file reader/writer exists in the allowed
  module; the JSON documents at `checklist_state.py:106` are CLI output shapes.
- Please rewrite AC1/AC2 around the current event-backed model or provide an
  in-house storage work order. Introducing an alternate JSON tick store would
  change the persistence/security contract and is not attempted.
- Required keyword selection includes
  `tests/test_wizard_protect_tips.py::test_ticks_app_and_checklist_state_agree`.
  It stalled after the other 24 test completion markers; interrupted with exit
  130, without a pytest summary. This matches the known local TestClient symptom,
  but no underlying runtime cause is established here. Needs in-house rerun.

## How to test

Run from `.vendor-wt/wo-281`:

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_checklist_state_recovery.py`
  — **13 passed in 0.19s**, no skips or xfails.
- Required command:
  `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "checklist_state"`
  — **incomplete**, interrupted with exit 130 after 24 completion markers; no
  full pass claimed. Read-only collection confirms 25 selected, 2,687 deselected.
- Additional direct selection:
  `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/test_checklist_state.py tests/codex/test_cx_checklist_state_recovery.py`
  — **24 passed in 0.70s**, no skips or xfails. This does not substitute for the
  required wizard-inclusive selection.
- `../../.venv/bin/ruff check tests/codex src/freemyid/checklist_state.py`
  — **all checks passed**.
- Native Windows, database crash/corruption recovery and full integration suite
  were not performed. No skipped test is counted as passing.
