# Terminal console plan (`freemyid console`)

Status: **built in source** (2026-11-30). The menu is `src/freemyid/console/`, with tests in
`tests/console/`. It follows the workspace's terminal design system
(`~/Documents/CODE/TUI-DESIGN-SYSTEM.md`, "the design system" below) at the **CLI + TUI** tier,
and `docs/POSITIONING.md` for every word on screen.

Not wired yet: the `console` command on the `freemyid` program, the `tui` extra, adding
`console` to `paths.OWNED_ENTRIES`, the Windows build skipping `freemyid.console` and
excluding Textual, and the Linux test job installing that extra with `FMID_REQUIRE_TUI`.
Those files were blocked when this was built. Until the command exists, do not document
`freemyid console` in `docs/CLI.md`, `README.md`, or `docs/USER_GUIDE.md`. Open the menu
from a checkout with `python -m freemyid.console` once Textual is installed. The Windows
installer still must not ship Textual.

## 1. Why, and for whom

Free My ID's people are older, non-technical relatives on Windows. They use the wizard and the
dashboard, never a terminal, and that stays true (ROADMAP principle 2: grandma-proof first,
power-user second). The console is for the **second** audience the roadmap already names:

| Who | Where | Need |
| --- | --- | --- |
| **Sam, the Linux homelab user** (ROADMAP persona, Developer/Pro tier) | SSH into a home server, Docker, cron | Watch scheduled runs, approve outbox mail, clear to-dos, without a browser or a desktop |
| **The helper** who set Free My ID up for a parent (HELPER_GUIDE.md) and is comfortable in a terminal | SSH into the parent's Linux box or their own machine | One screen: who is set up, what is requested, what needs a person |
| **Maintainers** | Terminal | Registry health, `monitor` results, `doctor`, the schedule |

What it is **not**: a replacement for the wizard or the dashboard, and never part of the Windows
installer. `FreeMyID.exe` does not ship Textual. Setting a person up stays in the wizard (or
`setup --from FILE`); the console never collects personal details.

## 2. What exists today (verified against `origin/main`, 2026-11-30)

The CLI is already complete and headless (`docs/CLI.md`, Typer + Rich). Every view the console
needs has a `--json` command with a versioned schema, and the exit codes are stable:

| Console view | Command it reads | Schema |
| --- | --- | --- |
| Monitor summary | `status --json`, `schedule status --json`, `secrets status --json` | `status/1`, `schedule/1`, `secrets/1` |
| People | `profile list --json` | `profiles/1` |
| Requests per site | `status -p ID --json` | `status/1` |
| Needs a person | `todo list --json` | `todos/1` |
| Outbox | `outbox list --json` | `outbox/1` |
| Exposure | `exposure -p ID --json` (reads only) | `exposure/1` |
| Checklists | `checklist list/show --json` | `checklists/1`, `checklist/1` |
| Readiness | `doctor --json` | `doctor/1` |
| Broker list | `registry show/source --json`, `monitor --json` | `registry/1`, `registry-source/1`, `monitor/1` |

Exit codes 0 ok, 1 error, 2 usage, 3 needs a person, 4 not configured (`cli_json.py`). The console
treats 3 and 4 as states to show, not crashes.

So the console needs **no new engine code**. It is a new front end over existing contracts, which
keeps it in-house (front end) and out of the vendors' lanes (§7).

## 3. Shape

```
freemyid console            the TUI (optional extra: pip install 'freemyid[tui]')
freemyid console status     open straight to a view
```

Views: status, todo, outbox, exposure, checklists, registry, doctor. The Typer command
above is the intended entry and is not registered yet. `python -m freemyid.console` is
the entry that exists in this tree.

- If Textual is missing: print `pip install 'freemyid[tui]'` and exit 2. Without a TTY: exit 2 and
  name `freemyid status --json`.
- Every action is an existing CLI verb run as a child process (`outbox approve ID`, `todo done ID`,
  `checklist done ID`, `search-engines done ID`, `run --headless`). The console reads its JSON and
  the exit code. No new write paths.
- Reads go through the same functions the CLI's `--json` uses (`cli_json`), in-process, so the
  console never parses human text.

## 4. The console

Textual, on the design system's layers: `engine` (snapshots built from the `--json` readers),
`control` (actions = CLI verbs), `render` (Rich), `theme`, `app`, `modals`. Location:
`src/freemyid/console/` (new, in-house).

### Dashboard monitor

```
Free My ID 0.3.1 · 1 person · practice mode · 18:35:44
Practice run. Free My ID is looking for your listings, but no removal requests go out until you say so.
Jane Q Testperson · 2 requested · 1 confirmed · 1 needs you
schedule · systemd timer: active, enabled
outbox · 1 email waiting for your OK
key · kept in the system keychain
No saved monitor report.
```

There is no live "site N of M", and no saved monitor report. The schedule line is the
real `detail` string from `schedule/1`, not an invented clock time.

- **Practice mode is loud.** When real submissions are off, the summary says `practice mode` and
  the line under it is the same sentence as the window: "Practice run. Free My ID is looking
  for your listings, but no removal requests go out until you say so." Keep "practice mode" and
  that full sentence in separate strings. A practice run still looks people up.
- Counts use POSITIONING words: "requested", "confirmed", "need you". Never "removed",
  "erased", "deleted from the internet", "guaranteed" or "100%".

### Menu (design system §5 order)

```
Watch people and requests
Watch what needs you
Watch the outbox
See exposure scores
Watch checklists
Broker list
Run a check now…
Approve an email…
Mark a to-do done…
Open a filled form…
Check this computer
Theme
Keys and help…
Quit
```

### Live views

| View | Rows | Row actions |
| --- | --- | --- |
| People and requests | One card per person: sites by state word (requested, confirmed, needs you, listed again, can't reach), last checked | `enter` per-site list for that person |
| Needs you | To-dos with the site and the plain step ("Tick the box and press Submit") | `o` open the site's form filled in (`fill BROKER`, a visible browser window), `d` mark done (confirm). `f` is refresh on every screen |
| Outbox | Waiting emails: site, person, reason | `enter` read that one email (the letter is loaded only then), `a` approve and send. The confirm names the site and says "This sends one email from your mailbox". It does not show the address. Focus starts on Cancel |
| Exposure | Score per person and the drivers. No score is not shown as 0 | `r` updates the score from listings already saved (`exposure --offline`) |
| Checklists | Identity-safety checklists and progress | `enter` steps, `d` done / `u` undo |
| Broker list | Registry source, broker count, the last `monitor` result per site | maintainers only; read-only |

## 5. Rules specific to Free My ID

1. **Personal details are never shown in full.** The console shows names as the user set them, and
   nothing else from a profile: no addresses, phone numbers, emails or birth years on screen. Email
   previews in the outbox show the site and the reason, with the person's details masked until the
   user presses `enter` on that one email.
2. **Sending is the only serious action.** Approving an outbox email sends real mail. The confirm
   names the recipient site and says "This sends one email from your mailbox". Default focus is
   Cancel. Bulk approve is not offered.
3. **Real runs** need `config enable-submissions` already done in the CLI. The console never flips
   that switch, and never offers `wipe` or `secrets migrate` (CLI only, design system §9).
4. **No secrets.** Mailbox passwords, the encryption key and session cookies are never read by the
   console. `secrets status` shows only which backend holds the key.
5. **Network policy.** The console adds no network calls of its own. Everything that touches a site
   goes through the existing CLI verbs and `netpolicy`.
6. **Logs** follow `logging_setup`: no personal details. The console's own log keeps actions and
   exit codes only.
7. **Words for people:** plain, short, no fear selling, per `docs/POSITIONING.md`. Run every
   user-facing string past the same copy check the wizard uses.

## 6. Look

- Neutrals from the design system for the dark theme; **accent = Free My ID's brand red**, dark
  `#F5A3AB` and light `#A3202E` (`wizard/static/tokens.css`, verified), with the brand navy band
  (`#162543` dark, `#1B2F5B` light) as the summary line's background. Confirm both against
  `docs/BRAND.md` before building; brand v3 work may move them.
- Status words and glyphs from the design system §8, mapped to Free My ID's states (proposed;
  check each against the state names in `state.py` and the dashboard's words): `✓ confirmed`,
  `● requested`, `▲ needs you`, `↺ listed again`, `✗ can't reach`.
- **Optional polish, last:** the brand's shield or flag motif as a small pixel mascot for the README
  and the stage. No broker avatars: site logos are other companies' marks.

## 7. Lanes and process

- **In-house only:** `src/freemyid/console/`, the `tui` extra in `pyproject.toml`, `cli.py` (one new
  `console` command), tests under `tests/console/`, and this plan. Front end and contracts are
  in-house (AGENTS.md "Your lane").
- **Vendors:** no work orders for the console itself. If a view needs a reader that does not exist
  yet, that reader is a backend WO in the owning vendor's lane (for example a `cli_json` envelope
  for Grok), written against the contracts and reviewed as usual.
- **Packaging:** the Windows build excludes the `tui` extra (`packaging/`); a test fails if Textual
  appears in the PyInstaller analysis.
- Commits under in-house staff names, no AI attribution (CLAUDE.md).

## 8. Phases

| Phase | Delivers | Size | Depends on |
| --- | --- | --- | --- |
| **C0** | This plan accepted; `tui` extra declared; `freemyid console` stub with the extra and TTY checks; packaging exclusion test | S | — |
| **C1** | Engine over the `--json` readers, render (status words, cards), monitor, menu, People and Needs-you views, read-only. `run_test` tests on synthetic profiles | M | C0 |
| **C2** | Actions through CLI verbs: to-do done, checklist done/undo, search-engines done, `fill`, run a check now; confirm flows; practice-mode banner | M | C1 |
| **C3** | Outbox view and approve-and-send with the masked preview | M | C2, a Bulwark-style security review in-house |
| **C4** | Exposure and Broker list (maintainer) views | S | C1 |
| **C5** | Docs: `docs/CLI.md` row (Grok lane, by WO), USER_GUIDE "for terminal users" section, README screenshots from synthetic state | S | C2 |
| **C6** | Optional polish: mascot, banner, stage | S | C1 |

## 9. Tests and acceptance

- Engine and render tests without Textual: every schema version parsed, exit codes 3 and 4 shown
  as states, masking (no address, phone or email from a synthetic profile ever appears in rendered
  text), and a banned-words test over every user-facing string (`guarantee`, `erase`, `100%`).
- App tests with `run_test`, synthetic people only (the "Jane Q Testperson" fixtures), a
  required-TUI CI leg on Linux.
- Acceptance: Sam can SSH into the homelab box and, in one screen, see each person's requests, clear
  what needs them and approve the outbox, and nothing on screen exposes a personal detail beyond the
  name.

## 10. Open questions

1. Ship in 0.4 alongside "Set it up for someone else", or after 1.0?
2. Should the helper's console eventually read a relative's progress over the end-to-end relay
   (ROADMAP 3.7, 0.5) instead of SSH? The console's engine layer is where that would plug in.
