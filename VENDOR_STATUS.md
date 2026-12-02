# WO-274 (issue pending) — Official search-engine link characterization

## Done

- **Partial delivery only.** The existing module has no name/query/result-link builder.
  `src/freemyid/engine/search_engines.py:1–18` describes guided official checklist pages;
  `official_url` at lines 87–94 validates an existing URL, and `open_step` at lines
  141–157 opens it and logs only the checklist ID. No production source changed.
- Added only `tests/codex/test_cx_search_engine_links.py` and this status.
- Added 34 focused tests: synthetic pre-encoded query fixture values roundtrip through
  existing validation/opening, stay on permitted engine hosts, contain no raw spaces,
  quotes or ASCII controls, and never enter event details. Cases include apostrophe,
  accents, hyphen, ampersand, quotes, a 300-character value and hostile-looking input.
- Raw malformed checklist URL cases bypass model validation deliberately to check that
  off-host/userinfo-host attacks, backslashes, HTTP and raw whitespace cannot reach
  the opener or write an event. All browser actions use an injected list appender.
- Checked existing engine/CLI/WO-227 guards first. These new tests extend query
  preservation and adversarial URL coverage; they do not claim a name builder exists.
- Acceptance checklist:
  - [ ] AC1: new name-builder roundtrip blocked: no such API exists. Fixture query
    roundtrip characterizes the supported existing validator/opener only.
  - [ ] AC2: no raw dangerous characters in supported test outputs verified, but a new
    truncation contract is unresolved. Arbitrarily truncating an existing official URL
    could change its destination/path/query meaning. No truncation added.
  - [x] AC3: existing allowed-host gate characterized, including query/authority attacks.
  - [ ] AC4: existing engine/CLI/WO-227 selection passes; broad wizard-inclusive required
    command remains incomplete due local TestClient stall.
- Before/after SHA-256 scope inventory: 1,351 regular non-cache files outside the allowed
  paths, identical digest `f73e082114f9cf0fe3e06b1dae7668205bd5897aa1d0fd6372c578f5f3bd129b`.
  No outside-scope changes/additions detected. No git, installs, network or personal data.

## Next

- Ready for independent delivery review as a partial characterization/test delivery.
- In-house must resolve the absent name-builder premise before implementing the original
  feature. No production link, profile-data flow or engine host policy was invented.

## Questions for the owner

- Specify the intended API and official endpoint for any proposed name-bearing link,
  including whether/when names may be shared and an explicit size/truncation rule.
  Existing API only opens public checklist URLs; adding name sharing would change that
  documented behavior. AC1 and full AC2 remain unmet.
- Rerun wizard-inclusive required selection in a runtime where TestClient completes.
  Native Windows and full integration were not exercised.

## How to test

From `.vendor-wt/wo-274`:

- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/codex/test_cx_search_engine_links.py`
  — **34 passed in 0.17s**, no skips/xfails.
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests -k "search_engines"`
  — **incomplete**, interrupted with exit 130 after 22 progress dots and no further
  output. No final pytest count/pass claimed. Collection order places
  `tests/test_wizard_search_engines.py::test_group_is_first_and_complete` next; the
  nonverbose run did not independently print its active node. No hanging rerun made.
- Diagnostic supported existing selection:
  `PYTHONPATH=$PWD/src ../../.venv/bin/pytest -q tests/test_search_engines.py tests/test_cli_search_engines.py tests/codex/test_cx_cli_search_engines.py`
  — **22 passed in 0.70s**, no skips/xfails. This does not replace the incomplete
  required wizard-inclusive command.
- `PYTHONPATH=$PWD/src ../../.venv/bin/pytest --collect-only -q tests -k 'search_engines'`
  — **29 selected, 2704 deselected**. Seven selected wizard tests remain unverified;
  a Starlette TestClient deprecation warning occurred during collection.
- `../../.venv/bin/ruff check tests/codex src/freemyid/engine/search_engines.py`
  — **all checks passed**.
- An initial fixture run failed because the synthetic profile ID did not satisfy the
  existing 32-hex-character contract; corrected the fixture, no product change.
