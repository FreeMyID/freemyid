"""Drive the Free My ID wizard/dashboard in headless Chromium.

Starts the real FastAPI app (wizard.server.start_background) in-process against a throwaway
FREEMYID_HOME, opens it in Playwright's headless Chromium (token URL -> session cookie), then
runs the commands given on the command line, in order, and exits.

Usage (from Data_Removal/):
  .venv/bin/python .claude/skills/run-freemyid/driver.py [--seed] [--home DIR] [--keep] CMD...

  --seed   pre-create fake person Jane Q Testperson + fixture registry -> app opens the
           dashboard instead of the wizard
  --site DIR  serve a static folder (web/dist) instead of the app, e.g. to screenshot pages
  --home   reuse a FREEMYID_HOME (kept afterwards); --keep keeps the temp one

Commands (each one argv item; quote it):
  goto /wizard/1         open a path on the running app
  ss NAME                screenshot -> $SHOTS/NAME.png (default /tmp/freemyid-shots)
  click SELECTOR         Playwright selector: 'text=Next', 'role=button[name="Next"]', '#id'
  fill SELECTOR=VALUE    type into a field (split at the first '=' after the selector)
  check SELECTOR         tick a checkbox/radio
  text [SELECTOR]        print visible text (default: body), trimmed to 3000 chars
  url                    print current path
  fields                 list form fields (name, type, label) on the page
  wait MS                sleep
  eval JS                run JS in the page, print the result
Exit code 1 if a command fails; a screenshot named "error" is taken first.
"""
from __future__ import annotations

import os
import sys
import tempfile
import time
from pathlib import Path
from typing import ClassVar


def main(argv: list[str]) -> int:
    keep = False
    home = None
    seed = False
    site = None
    while argv and argv[0].startswith("--"):
        flag = argv.pop(0)
        if flag == "--site":
            site = argv.pop(0)
        elif flag == "--seed":
            seed = True
        elif flag == "--keep":
            keep = True
        elif flag == "--home":
            home = argv.pop(0)
        else:
            print(f"unknown flag {flag}", file=sys.stderr)
            return 2
    # Must be set before freemyid imports touch paths.home().
    os.environ["FREEMYID_HOME"] = home or tempfile.mkdtemp(prefix="freemyid-drive-")
    shots = Path(os.environ.get("SHOTS", "/tmp/freemyid-shots"))
    shots.mkdir(parents=True, exist_ok=True)
    print(f"FREEMYID_HOME={os.environ['FREEMYID_HOME']}  shots={shots}")

    # Never touch the real OS keychain: weak test key + in-memory keyring (fake data only).
    os.environ.setdefault("FREEMYID_TEST_KEY", "driver-weak-key-fake-data-only")
    os.environ["FREEMYID_ALLOW_TEST_KEY"] = "1"
    import keyring
    from keyring.backend import KeyringBackend

    class _MemKeyring(KeyringBackend):
        priority = 1  # type: ignore[assignment]
        _d: ClassVar[dict[tuple[str, str], str]] = {}

        def get_password(self, s: str, u: str) -> str | None:
            return self._d.get((s, u))

        def set_password(self, s: str, u: str, p: str) -> None:
            self._d[(s, u)] = p

        def delete_password(self, s: str, u: str) -> None:
            self._d.pop((s, u), None)

    keyring.set_keyring(_MemKeyring())
    if seed:  # Jane Q Testperson + the offline fixture registry, as devrun does
        from freemyid.engine._dev.devrun import _setup_home
        _setup_home(Path(os.environ["FREEMYID_HOME"]), mailbox=True, submit=False)
        print("seeded: Jane Q Testperson (label Tester), fixture registry")

    from playwright.sync_api import sync_playwright

    if site:  # static website build (web/dist) on a local http.server instead of the app
        import functools
        import http.server
        import threading

        class _Quiet(http.server.SimpleHTTPRequestHandler):
            def log_message(self, *a: object) -> None:
                pass

        handler = functools.partial(_Quiet, directory=site)
        httpd = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()

        class _Static:
            port = httpd.server_address[1]
            url = f"http://127.0.0.1:{port}/"

            def stop(self) -> None:
                httpd.shutdown()

        srv = _Static()
    else:
        from freemyid.wizard.server import start_background

        srv = start_background()
    base = f"http://127.0.0.1:{srv.port}"
    print(f"app: {srv.url}")
    rc = 0
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        # reduced motion: the website's .reveal sections use CSS scroll-driven animations
        # (animation-timeline: view()) and stay opacity 0 below the fold in full-page shots.
        page = browser.new_page(viewport={"width": 1280, "height": 900},
                                reduced_motion="reduce")
        page.goto(srv.url)  # exchanges ?t= for the session cookie
        for cmd in argv:
            verb, _, arg = cmd.partition(" ")
            print(f"> {cmd}")
            try:
                if verb == "goto":
                    page.goto(base + arg)
                elif verb == "ss":
                    out = shots / f"{arg or 'shot'}.png"
                    page.screenshot(path=str(out), full_page=True)
                    print(f"  saved {out}")
                elif verb == "click":
                    page.click(arg, timeout=5000)
                    page.wait_for_load_state()
                elif verb == "fill":
                    sel, _, val = arg.partition("=")
                    # Allow selectors with '=' (e.g. [name=x]) by splitting on the LAST '=' then.
                    if "[" in sel and "]" not in sel:
                        sel, _, val = arg.rpartition("=")
                    page.fill(sel, val, timeout=5000)
                elif verb == "check":
                    page.check(arg, timeout=5000)
                elif verb == "text":
                    print(page.inner_text(arg or "body")[:3000])
                elif verb == "url":
                    print(" ", page.url.replace(base, ""))
                elif verb == "fields":
                    for f in page.eval_on_selector_all(
                        "input,select,textarea",
                        """els => els.map(e => [e.name, e.type, e.id,
                            (e.labels && e.labels[0] ? e.labels[0].innerText : '')
                            .trim().slice(0, 60)])""",
                    ):
                        print("  ", f)
                elif verb == "wait":
                    time.sleep(int(arg) / 1000)
                elif verb == "eval":
                    print(" ", page.evaluate(arg))
                else:
                    raise ValueError(f"unknown command {verb!r}")
            except Exception as e:  # noqa: BLE001 - report and stop
                print(f"  FAILED: {e}", file=sys.stderr)
                page.screenshot(path=str(shots / "error.png"), full_page=True)
                print(f"  saved {shots / 'error.png'}")
                rc = 1
                break
        browser.close()
    srv.stop()
    if not keep and not home:
        import shutil
        shutil.rmtree(os.environ["FREEMYID_HOME"], ignore_errors=True)
    return rc


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
