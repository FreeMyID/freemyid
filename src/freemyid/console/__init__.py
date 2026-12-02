"""``freemyid console``: a full-screen menu. Textual stays out of this file."""

from __future__ import annotations

import os
import sys

INSTALL_HINT = (
    "The Free My ID console needs Textual. Install it with\n"
    "  pip install 'freemyid[tui]'"
)
NO_TTY = (
    "freemyid console needs an interactive terminal. "
    "Use freemyid status --json for plain output."
)
VIEWS = ("status", "todo", "outbox", "exposure", "checklists", "registry", "doctor")


def _load_app():
    from .app import FreeMyIDConsole
    return FreeMyIDConsole


def main(view: str | None = None, no_mouse: bool = False) -> int:
    if view is not None and view not in VIEWS:
        names = ", ".join(VIEWS)
        print(f"Unknown view {view!r}. Use one of: {names}.", file=sys.stderr)
        return 2
    try:
        console_cls = _load_app()
    except ImportError:
        print(INSTALL_HINT, file=sys.stderr)
        return 2
    if not (sys.stdin.isatty() and sys.stdout.isatty()):
        print(NO_TTY, file=sys.stderr)
        return 2
    mouse = not no_mouse and os.environ.get("FREEMYID_CONSOLE_MOUSE") != "0"
    console_cls(open_view=view).run(mouse=mouse)
    return 0
