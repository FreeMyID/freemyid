"""``python -m freemyid.console`` opens the same menu as ``freemyid console``."""

from __future__ import annotations

import sys

from . import VIEWS, main


def _from_argv(argv: list[str]) -> int:
    view: str | None = None
    no_mouse = False
    for token in argv:
        if token == "--no-mouse":
            no_mouse = True
            continue
        if token.startswith("-") or view is not None:
            names = ", ".join(VIEWS)
            print(f"Usage: python -m freemyid.console [{names}] [--no-mouse]", file=sys.stderr)
            return 2
        view = token
    return main(view=view, no_mouse=no_mouse)


if __name__ == "__main__":
    sys.exit(_from_argv(sys.argv[1:]))
