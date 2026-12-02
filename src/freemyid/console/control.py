"""Actions are existing ``freemyid`` commands, run as a child process and waited on."""

from __future__ import annotations

import json
import logging
import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

from .. import paths

log = logging.getLogger("freemyid.console")

Runner = Callable[[list[str], float], int]
THEMES = frozenset({"freemyid-dark", "freemyid-light"})
_LONG = frozenset({"fill", "run"})


class ControlError(Exception):
    """The console will not do this, or the command did not start. The message is safe to show."""

    def __init__(self, message: str, command: str = "") -> None:
        super().__init__(message)
        self.command = command


def settings_dir() -> Path:
    directory = paths.home() / "console"
    directory.mkdir(mode=0o700, exist_ok=True)
    try:
        directory.chmod(0o700)
    except OSError:
        pass
    return directory


def settings_path() -> Path:
    return settings_dir() / "settings.json"


def load_theme_name() -> str:
    try:
        raw = json.loads(settings_path().read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError, UnicodeError):
        return "freemyid-dark"
    name = raw.get("theme") if isinstance(raw, dict) else None
    if name in THEMES:
        return str(name)
    return "freemyid-dark"


def save_theme_name(name: str) -> None:
    if name not in THEMES:
        return
    path = settings_path()
    path.write_text(json.dumps({"theme": name}) + "\n", encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass


def _need(values: dict[str, str], name: str) -> str:
    value = values.get(name, "")
    if not value:
        raise ControlError("That step needs a choice first.", name)
    return value


def command_for(action: str, **values: str | bool) -> list[str]:
    """Argv for one existing command, without running it. Refuses wipe and real-request switches."""
    if action in {"wipe", "enable-submissions", "secrets-migrate"}:
        raise ControlError("The console does not do that.", action)
    text = {key: val for key, val in values.items() if isinstance(val, str)}
    if action == "run":
        practice = values.get("practice", True)
        if practice:
            return ["run", "--headless", "--dry-run"]
        return ["run", "--headless"]
    if action == "approve":
        return ["outbox", "approve", _need(text, "request_id")]
    if action == "todo-done":
        return ["todo", "done", _need(text, "todo_id")]
    if action == "checklist-done":
        return ["checklist", "done", _need(text, "checklist_id"), "-p", _need(text, "profile_id")]
    if action == "checklist-undo":
        return ["checklist", "undo", _need(text, "checklist_id"), "-p", _need(text, "profile_id")]
    if action == "search-done":
        return ["search-engines", "done", _need(text, "checklist_id"), "-p",
                _need(text, "profile_id")]
    if action == "search-undo":
        return ["search-engines", "undo", _need(text, "checklist_id"), "-p",
                _need(text, "profile_id")]
    if action == "fill":
        return ["fill", _need(text, "broker_id"), "-p", _need(text, "profile_id")]
    if action == "exposure":
        argv = ["exposure", "--offline"]
        if text.get("profile_id"):
            argv.extend(["-p", text["profile_id"]])
        return argv
    raise ControlError("That step is not on this menu.", action)


def timeout_for(argv: list[str]) -> float:
    if argv and argv[0] in _LONG:
        return 3600
    return 60


def _action_name(argv: list[str]) -> str:
    if not argv:
        return "?"
    if argv[0] in {"outbox", "todo", "checklist", "search-engines"} and len(argv) > 1:
        return f"{argv[0]} {argv[1]}"
    return argv[0]


def default_runner(argv: list[str], timeout: float) -> int:
    """Run ``python -m freemyid.cli``. Stdout is discarded so a letter cannot land in a toast."""
    try:
        proc = subprocess.run(
            [sys.executable, "-m", "freemyid.cli", *argv],
            timeout=timeout,
            capture_output=True,
            env=os.environ.copy(),
            check=False,
        )
    except subprocess.TimeoutExpired as exc:
        raise ControlError("That step took too long.", _action_name(argv)) from exc
    except OSError as exc:
        raise ControlError("That step did not finish.", _action_name(argv)) from exc
    return proc.returncode


def run_argv(argv: list[str], runner: Runner | None = None) -> int:
    fn = runner or default_runner
    code = fn(argv, timeout_for(argv))
    log.info("console action %s exit %s", _action_name(argv), code)
    return code


def open_letter(request_id: str) -> tuple[str, str, str] | None:
    """Load one queued letter. Show it only after Enter, and do not show the address."""
    from ..crypto import KeyUnavailable
    from ..engine.outbox import letter_for
    from ..models import RequestStatus
    from ..storage import Store

    try:
        store = Store()
        queued = store.list_requests(status=RequestStatus.QUEUED_FOR_APPROVAL)
    except (KeyUnavailable, OSError):
        return None
    except Exception:  # noqa: BLE001 - the toast stays generic
        return None
    req = next((item for item in queued if item.id == request_id), None)
    if req is None:
        return None
    try:
        return letter_for(store, req)
    except Exception:  # noqa: BLE001
        return None
