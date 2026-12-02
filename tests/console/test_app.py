"""The menu, confirms, and the one-email view. Needs the optional Textual extra."""

from __future__ import annotations

import os

import pytest

from tests.console.sample import EMAIL, LETTER, STREET, jane_snapshot


def _need_textual() -> None:
    try:
        import textual  # noqa: F401
    except ImportError:
        if os.environ.get("FMID_REQUIRE_TUI") == "1":
            pytest.fail("FMID_REQUIRE_TUI=1 but textual is not installed")
        pytest.skip("textual extra is not installed")


def _notes(app) -> str:
    return "\n".join(item.message for item in app._notifications)


# Box drawing sits between wrapped lines. It is not part of the sentence.
_DECOR = set("│╭╮╰╯─┌┐└┘├┤┬┴┼═║╔╗╚╝╠╣╦╩╬▏▕")


def _visible(app) -> str:
    """Plain text of the painted screen. SVG export splits styled runs."""
    import io

    from rich.console import Console

    console = Console(
        width=app.size.width,
        height=app.size.height,
        file=io.StringIO(),
        force_terminal=False,
        color_system=None,
        record=True,
        legacy_windows=False,
        safe_box=False,
    )
    painted = app.screen._compositor.render_update(
        full=True, screen_stack=app._background_screens, simplify=True,
    )
    console.print(painted)
    raw = console.export_text(clear=False)
    cleaned = "".join(" " if ch in _DECOR else ch for ch in raw)
    return " ".join(cleaned.split())


async def _settle(pilot) -> None:
    for _ in range(8):
        await pilot.pause()
        if not pilot.app.snap.loading:
            return


async def _until(pilot, ready) -> None:
    for _ in range(30):
        await pilot.pause()
        if ready():
            return
    raise AssertionError("the console did not reach the expected state")


def _app(snap, runner, letter=None):
    from freemyid.console.app import FreeMyIDConsole
    return FreeMyIDConsole(
        loader=lambda: snap, runner=runner, snap=snap, frozen_clock="18:35:44",
        letter_opener=letter or (lambda _request: (EMAIL, "Please remove this listing", LETTER)),
    )


def _runner(calls: list[tuple[list[str], float]], code: int = 0):
    def run(argv: list[str], timeout: float) -> int:
        calls.append((list(argv), timeout))
        return code
    return run


async def test_home_shows_practice_and_hides_personal_details() -> None:
    _need_textual()
    snap = jane_snapshot()
    calls: list[tuple[list[str], float]] = []
    app = _app(snap, _runner(calls))
    async with app.run_test(size=(100, 40)) as pilot:
        await _settle(pilot)
        text = _visible(pilot.app)
        assert "practice mode" in text
        assert "Practice run. Free My ID is looking for your listings" in text
        assert "Watch people and requests" in text
        assert "Run a check now" in text
        assert STREET not in text
        assert EMAIL not in text
        assert LETTER not in text
        assert calls == []


async def test_people_view_uses_the_console_words() -> None:
    _need_textual()
    app = _app(jane_snapshot(), _runner([]))
    async with app.run_test(size=(110, 42)) as pilot:
        await _settle(pilot)
        await pilot.press("enter")
        await pilot.pause()
        text = _visible(pilot.app)
        assert "requested" in text
        assert "Spokeo" in text
        assert "needs you" in text
        assert STREET not in text


async def test_run_confirm_starts_on_cancel_and_practice_uses_dry_run() -> None:
    _need_textual()
    from textual.widgets import Button
    calls: list[tuple[list[str], float]] = []
    app = _app(jane_snapshot(), _runner(calls))
    async with app.run_test(size=(100, 40)) as pilot:
        await _settle(pilot)
        pilot.app.action_run_check()
        await pilot.pause()
        assert pilot.app.focused.id == "no"
        assert isinstance(pilot.app.focused, Button)
        await pilot.press("enter")
        await pilot.pause()
        assert calls == []
        pilot.app.action_run_check()
        await pilot.pause()
        await pilot.press("y")
        await _until(pilot, lambda: calls == [(["run", "--headless", "--dry-run"], 3600)])


async def test_real_run_omits_dry_run() -> None:
    _need_textual()
    calls: list[tuple[list[str], float]] = []
    app = _app(jane_snapshot(practice=False), _runner(calls))
    async with app.run_test(size=(100, 40)) as pilot:
        await _settle(pilot)
        pilot.app.action_run_check()
        await pilot.pause()
        text = _visible(pilot.app)
        assert "may send the requests you already turned on" in text
        await pilot.press("y")
        await _until(pilot, lambda: calls == [(["run", "--headless"], 3600)])


async def test_approve_names_the_site_and_not_the_address() -> None:
    _need_textual()
    calls: list[tuple[list[str], float]] = []
    app = _app(jane_snapshot(), _runner(calls, code=3))
    async with app.run_test(size=(100, 40)) as pilot:
        await _settle(pilot)
        pilot.app._approve_menu()
        await pilot.pause()
        text = _visible(pilot.app)
        assert "Spokeo" in text
        assert "This sends one email from your mailbox." in text
        assert EMAIL not in text
        assert pilot.app.focused.id == "no"
        await pilot.press("y")
        await _until(pilot, lambda: calls == [(["outbox", "approve", "mail-1"], 60)])
        assert "Needs you. A person has a step to do." in _notes(pilot.app)


async def test_letter_appears_only_after_enter() -> None:
    _need_textual()
    from freemyid.console.app import RowsScreen
    opened: list[str] = []

    def letter(request_id: str):
        opened.append(request_id)
        return (EMAIL, "Please remove this listing", LETTER)

    app = _app(jane_snapshot(), _runner([]), letter=letter)
    async with app.run_test(size=(110, 42)) as pilot:
        await _settle(pilot)
        pilot.app.push_screen(RowsScreen("outbox"))
        await pilot.pause()
        before = _visible(pilot.app)
        assert LETTER not in before
        assert opened == []
        await pilot.press("enter")
        await _until(pilot, lambda: LETTER in _visible(pilot.app))
        after = _visible(pilot.app)
        assert EMAIL not in after
        assert opened == ["mail-1"]


async def test_fill_uses_the_highlighted_site() -> None:
    _need_textual()
    from freemyid.console.app import RowsScreen
    calls: list[tuple[list[str], float]] = []
    app = _app(jane_snapshot(), _runner(calls))
    async with app.run_test(size=(110, 42)) as pilot:
        await _settle(pilot)
        pilot.app.push_screen(RowsScreen("status"))
        await pilot.pause()
        await pilot.press("down")  # person line, then the first site
        await pilot.press("o")
        await pilot.pause()
        assert pilot.app.focused.id == "no"
        await pilot.press("y")
        await _until(pilot, lambda: calls == [(["fill", "spokeo", "-p", "pid-jane"], 3600)])


async def test_theme_toggle_is_saved() -> None:
    _need_textual()
    app = _app(jane_snapshot(), _runner([]))
    async with app.run_test(size=(80, 24)) as pilot:
        await _settle(pilot)
        assert pilot.app.theme == "freemyid-dark"
        pilot.app.action_theme_toggle()
        await pilot.pause()
        assert pilot.app.theme == "freemyid-light"
        from freemyid.console import control
        assert control.load_theme_name() == "freemyid-light"


async def test_refresh_reads_again() -> None:
    _need_textual()
    snap = jane_snapshot()
    loads = {"n": 0}

    def loader():
        loads["n"] += 1
        return snap

    from freemyid.console.app import FreeMyIDConsole
    app = FreeMyIDConsole(loader=loader, runner=_runner([]), snap=snap, frozen_clock="18:35:44")
    async with app.run_test(size=(80, 24)) as pilot:
        await _settle(pilot)
        first = loads["n"]
        assert first >= 1
        await pilot.press("f")
        await _settle(pilot)
        assert loads["n"] > first
