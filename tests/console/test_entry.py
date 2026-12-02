"""Starting the console: missing Textual and a non-interactive terminal both exit 2."""

from __future__ import annotations

import os

import pytest

from freemyid.console import NO_TTY, VIEWS, main


def test_missing_textual_exits_2(monkeypatch, capsys) -> None:
    def missing():
        raise ImportError("textual")

    monkeypatch.setattr("freemyid.console._load_app", missing)
    assert main() == 2
    assert "freemyid[tui]" in capsys.readouterr().err


def test_unknown_view_exits_2(capsys) -> None:
    assert main(view="nope") == 2
    err = capsys.readouterr().err
    assert "Unknown view" in err
    assert "status" in err


def test_views_match_the_menu() -> None:
    assert VIEWS == ("status", "todo", "outbox", "exposure", "checklists", "registry", "doctor")


def test_no_tty_names_the_plain_command(monkeypatch, capsys) -> None:
    try:
        import textual  # noqa: F401
    except ImportError:
        if os.environ.get("FMID_REQUIRE_TUI") == "1":
            pytest.fail("FMID_REQUIRE_TUI=1 but textual is not installed")
        pytest.skip("textual extra is not installed")
    monkeypatch.setattr("sys.stdin.isatty", lambda: False)
    monkeypatch.setattr("sys.stdout.isatty", lambda: False)
    assert main() == 2
    assert "freemyid status --json" in capsys.readouterr().err
    assert NO_TTY.startswith("freemyid console needs")
