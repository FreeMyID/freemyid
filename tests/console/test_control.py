"""Console actions build argv and do not run it unless asked."""

from __future__ import annotations

import logging
import os
import subprocess

import pytest

from freemyid.console import control


def test_commands_match_the_cli_and_refuse_dangerous_ones() -> None:
    assert control.command_for("run", practice=True) == ["run", "--headless", "--dry-run"]
    assert control.command_for("run", practice=False) == ["run", "--headless"]
    assert control.command_for("approve", request_id="mail-1") == ["outbox", "approve", "mail-1"]
    assert control.command_for("todo-done", todo_id="todo-1") == ["todo", "done", "todo-1"]
    assert control.command_for(
        "checklist-done", checklist_id="credit_freeze", profile_id="pid-jane",
    ) == ["checklist", "done", "credit_freeze", "-p", "pid-jane"]
    assert control.command_for(
        "search-undo", checklist_id="google_results_about_you", profile_id="pid-jane",
    ) == ["search-engines", "undo", "google_results_about_you", "-p", "pid-jane"]
    assert control.command_for("fill", broker_id="spokeo", profile_id="pid-jane") == [
        "fill", "spokeo", "-p", "pid-jane",
    ]
    assert control.command_for("exposure", profile_id="pid-jane") == [
        "exposure", "--offline", "-p", "pid-jane",
    ]
    for blocked in ("wipe", "enable-submissions", "secrets-migrate"):
        with pytest.raises(control.ControlError):
            control.command_for(blocked)


def test_timeouts() -> None:
    assert control.timeout_for(["run", "--headless"]) == 3600
    assert control.timeout_for(["fill", "spokeo"]) == 3600
    assert control.timeout_for(["outbox", "approve", "mail-1"]) == 60


def test_log_names_the_action_and_the_code_only(caplog: pytest.LogCaptureFixture) -> None:
    caplog.set_level(logging.INFO, logger="freemyid.console")
    seen: list[list[str]] = []

    def runner(argv: list[str], timeout: float) -> int:
        seen.append(argv)
        assert timeout == 60
        return 3

    assert control.run_argv(["outbox", "approve", "mail-1"], runner=runner) == 3
    assert seen == [["outbox", "approve", "mail-1"]]
    assert "console action outbox approve exit 3" in caplog.text
    assert "mail-1" not in caplog.text


def test_child_process_is_the_cli_module(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("FREEMYID_HOME", str(tmp_path))
    captured: dict[str, object] = {}

    def fake_run(argv, **kwargs):
        captured["argv"] = argv
        captured["env"] = kwargs["env"]
        captured["capture"] = kwargs["capture_output"]

        class Done:
            returncode = 4

        return Done()

    monkeypatch.setattr(control.subprocess, "run", fake_run)
    assert control.default_runner(["status"], 60) == 4
    argv = captured["argv"]
    assert isinstance(argv, list)
    assert argv[1:3] == ["-m", "freemyid.cli"]
    assert argv[-1] == "status"
    env = captured["env"]
    assert isinstance(env, dict)
    assert env["FREEMYID_HOME"] == str(tmp_path)
    assert captured["capture"] is True


def test_timeout_is_a_plain_error(monkeypatch) -> None:
    def fake_run(*_args, **_kwargs):
        raise subprocess.TimeoutExpired(["freemyid"], 60)

    monkeypatch.setattr(control.subprocess, "run", fake_run)
    with pytest.raises(control.ControlError, match="too long"):
        control.default_runner(["run", "--headless"], 3600)


def test_theme_file_is_private_and_ignores_unknown_names(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("FREEMYID_HOME", str(tmp_path))
    control.save_theme_name("freemyid-light")
    path = tmp_path / "console" / "settings.json"
    assert path.is_file()
    assert control.load_theme_name() == "freemyid-light"
    if os.name == "posix":
        assert path.stat().st_mode & 0o777 == 0o600
        assert path.parent.stat().st_mode & 0o777 == 0o700
    path.write_text('{"theme": "not-a-theme"}\n', encoding="utf-8")
    assert control.load_theme_name() == "freemyid-dark"
    control.save_theme_name("nope")
    assert "nope" not in path.read_text(encoding="utf-8")
