---
name: run-freemyid
description: Run, start, drive and screenshot Free My ID - the local wizard/dashboard (FastAPI on 127.0.0.1) in headless Chromium, the freemyid CLI, the offline end-to-end dev loop, and the Astro website build. Use when asked to run the app, click through the wizard, screenshot a screen or site page, or check that a change works in the real app rather than only in tests.
---

# Run Free My ID

Paths are relative to `Data_Removal/`. The app is a Python CLI whose UI is a local web app
(wizard on first launch, dashboard after). The agent path is
`.claude/skills/run-freemyid/driver.py`: it starts the real app in-process against a
throwaway `FREEMYID_HOME`, opens it in Playwright's headless Chromium, runs the commands you
pass on the command line in order, and exits. No tmux and no display are needed.

## Prerequisites

Already present on this machine: `.venv/` (with Playwright, uvicorn and keyring) and
Playwright Chromium in `~/.cache/ms-playwright`. `chromium-cli` and `xvfb-run` are **not**
installed and aren't needed.

## Run (agent path): the driver

```bash
# Wizard (fresh home): walk step 1 -> step 2 with a fake person, then screenshot
SHOTS=/tmp/fmid .venv/bin/python .claude/skills/run-freemyid/driver.py \
  "check input[name=basis] >> nth=0" "fill #attested_by=Jane Q Testperson" \
  "check input[name=ack]" "click role=button[name=\"Next\"]" "url" "fields" "ss step2"

# Dashboard: --seed pre-creates Jane Q Testperson + the offline fixture registry
SHOTS=/tmp/fmid .venv/bin/python .claude/skills/run-freemyid/driver.py --seed \
  "url" "ss dashboard" "goto /settings" "ss settings" "text h1"

# Website: serve the built web/dist and screenshot a page
SHOTS=/tmp/fmid .venv/bin/python .claude/skills/run-freemyid/driver.py --site web/dist \
  "ss site-home" "goto /guides/" "text h1"
```

Commands: `goto PATH`, `ss NAME` (full-page PNG saved to `$SHOTS/NAME.png`, default
`/tmp/freemyid-shots`), `click SEL`, `fill SEL=VALUE`, `check SEL`, `text [SEL]`, `url`,
`fields` (lists form inputs with their labels, the fastest way to learn a wizard step), `wait MS`,
`eval JS`. Selectors are Playwright selectors. When a command fails, the driver saves
`error.png` and exits 1. Flags: `--seed`, `--site DIR`, `--home DIR` (reuse and keep a
home), `--keep`.

Wizard routes: `/wizard/consent` -> `/wizard/name` -> ... (6 steps); app routes are in
`src/freemyid/wizard/server.py` (`@app.get`).

## CLI and the offline end-to-end loop

```bash
export FREEMYID_HOME=$(mktemp -d)        # ALWAYS: otherwise it uses ~/.freemyid
.venv/bin/freemyid doctor                # readiness; WARNs on an empty home are expected
.venv/bin/freemyid status
unset FREEMYID_HOME

.venv/bin/python -m freemyid.engine._dev.devrun   # scan, draft and to-dos against local fixture brokers
```

`devrun` builds its own throwaway home with a weak test key, uses the fixture registry (devauto,
devmail, devweb...) and a local fixture server, and prints statuses, to-dos, requests and
evidence. It needs no network and sends no mail.

## Website (`web/`)

```bash
cd web && pnpm build && pnpm check      # ~7 s, 62 pages; check prints "67 HTML files, 61 indexable. OK"
```

Then screenshot it with `--site web/dist` (above).

## Run (human path)

`.venv/bin/freemyid app` / `freemyid setup` / `freemyid dashboard` open a browser window
and block. They're useless headless, and they write to the real `~/.freemyid` and the OS keychain.

## Gotchas

- **The keychain.** Saving a person creates an encryption key in the OS keyring (Secret
  Service). The driver swaps in an in-memory keyring and sets `FREEMYID_TEST_KEY` +
  `FREEMYID_ALLOW_TEST_KEY=1` (the key is refused without the second variable outside pytest). Don't
  drive the app any other way unless you want test keys in the real keychain.
- **The token URL.** The server prints `/?t=<token>`; the first visit swaps it for an HttpOnly
  cookie, and Host/Origin/CSRF checks reject anything else. That's why the driver uses
  `start_background()` in-process (it exposes `.url`) rather than scraping `freemyid setup` output.
- **Where you land.** An empty home redirects `/` to `/wizard/consent?new=1`; a seeded home shows the
  dashboard ("Practice mode" banner, because real submissions are off).
- **Website screenshots come out blank without reduced motion.** `.reveal` sections use CSS
  scroll-driven animations (`animation-timeline: view()`), so anything below the fold stays at
  opacity 0 in a full-page shot, and scrolling first does not help. The driver opens pages with
  `reduced_motion="reduce"`, which turns them off.
- **Unresolved:** some site images (hero art, sample screenshots) are still blank in full-page shots,
  most likely `loading="lazy"`. Take a viewport shot after `goto`, or `eval` to set
  `loading="eager"` on the images and `wait 1000` before `ss`.
- `fill SEL=VALUE` splits at the first `=`. When the selector contains `[name=x]` it splits at the last
  `=` instead, so don't put `=` in a value used with such a selector.
- Lanes: this skill is in-house tooling (`.claude/`). Vendors (Codex/Grok) must not run it from
  their worktrees for product changes; see `AGENTS.md`.

## Troubleshooting

- `RUF012 Mutable default value` from ruff on the driver: the keyring dict needs `ClassVar` (fixed).
- Blank bands in website screenshots: see reduced motion above.
