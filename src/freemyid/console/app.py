"""Full-screen menu. Reads happen in a thread. Actions are ``freemyid`` commands."""

from __future__ import annotations

from collections.abc import Callable
from datetime import datetime
from typing import ClassVar

from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.reactive import reactive
from textual.screen import Screen
from textual.widgets import Footer, OptionList, Static
from textual.widgets.option_list import Option
from textual.worker import Worker, WorkerState

from . import control, engine, render
from .modals import CSS as MODAL_CSS
from .modals import ConfirmModal, TextModal
from .render import SUMMARY_BG_DARK, SUMMARY_BG_LIGHT, SUMMARY_INK
from .theme import DARK, LIGHT

CSS = MODAL_CSS + f"""
Screen {{ background: $background; }}
#summary {{
    height: auto;
    padding: 0 2;
    background: {SUMMARY_BG_DARK};
    color: {SUMMARY_INK};
    text-overflow: fold;
}}
Screen.-dark-mode #summary {{ background: {SUMMARY_BG_DARK}; color: {SUMMARY_INK}; }}
Screen.-light-mode #summary {{ background: {SUMMARY_BG_LIGHT}; color: {SUMMARY_INK}; }}
#practice {{
    height: auto;
    max-height: 4;
    padding: 0 2;
    color: $warning;
    text-overflow: fold;
}}
#monitor {{
    height: auto;
    max-height: 12;
    padding: 0 2 1 2;
    text-overflow: fold;
}}
#menu-title, #list-title {{
    height: auto;
    padding: 0 2;
    color: $secondary;
    text-overflow: fold;
}}
#menu, #items {{
    height: 1fr;
    border: none;
    background: $background;
    padding: 0 1 1 1;
}}
"""


def _note(app: FreeMyIDConsole, message: str, *, severity: str = "information") -> None:
    app.notify(message, severity=severity, markup=False)


class Monitor(Static):
    def on_mount(self) -> None:
        self.watch(self.app, "generation", self._redraw)

    def _redraw(self, _generation: int) -> None:
        self.refresh()

    def render(self) -> Text:
        app: FreeMyIDConsole = self.app  # type: ignore[assignment]
        return render.monitor(app.snap, app.palette)


class HomeScreen(Screen):
    BINDINGS: ClassVar[list[Binding]] = [
        Binding("q", "app.quit", "Quit"),
        Binding("j", "cursor('down')", show=False),
        Binding("k", "cursor('up')", show=False),
    ]

    def compose(self) -> ComposeResult:
        yield Static("", id="summary", shrink=True)
        yield Static("", id="practice", shrink=True)
        yield Monitor(id="monitor", shrink=True)
        yield Static("Choose one", id="menu-title", shrink=True)
        yield OptionList(id="menu", markup=False, compact=True)
        yield Footer()

    def on_mount(self) -> None:
        menu = self.query_one("#menu", OptionList)
        for label, action in render.MENU:
            menu.add_option(Option(label, id=action))
        if menu.option_count:
            menu.highlighted = 0
        self.app.paint_chrome()  # type: ignore[attr-defined]
        menu.focus()

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        if event.option_list.id != "menu" or not event.option.id:
            return
        event.stop()
        self.app.choose(event.option.id)  # type: ignore[attr-defined]

    def action_cursor(self, direction: str) -> None:
        menu = self.query_one("#menu", OptionList)
        if direction == "down":
            menu.action_cursor_down()
        else:
            menu.action_cursor_up()


class RowsScreen(Screen):
    BINDINGS: ClassVar[list[Binding]] = [
        Binding("escape", "back", "Back"),
        Binding("j", "cursor('down')", show=False),
        Binding("k", "cursor('up')", show=False),
        Binding("d", "mark_done", show=False),
        Binding("u", "mark_undo", show=False),
        Binding("a", "approve", show=False),
        Binding("o", "open_form", show=False),
        Binding("r", "rescan", show=False),
    ]

    def __init__(self, view: str) -> None:
        super().__init__()
        self.view = view
        self._rows: list[render.Row] = []

    def compose(self) -> ComposeResult:
        yield Static("", id="summary", shrink=True)
        yield Static("", id="practice", shrink=True)
        yield Static("", id="list-title", shrink=True)
        yield OptionList(id="items", markup=False, compact=True)
        yield Footer()

    def on_mount(self) -> None:
        self.watch(self.app, "generation", self._on_generation)
        self._fill()

    def _on_generation(self, _generation: int) -> None:
        self._fill()

    def _fill(self) -> None:
        app: FreeMyIDConsole = self.app  # type: ignore[assignment]
        title, rows = render.rows_for(self.view, app.snap, app.palette)
        self._rows = rows
        self.query_one("#list-title", Static).update(title)
        listed = self.query_one("#items", OptionList)
        previous = listed.highlighted
        listed.clear_options()
        for index, row in enumerate(rows):
            listed.add_option(Option(row.text, id=f"r{index}"))
        if rows:
            listed.highlighted = 0 if previous is None else min(previous, len(rows) - 1)
        app.paint_chrome()
        if self.app.screen is self:
            listed.focus()

    def _current(self) -> render.Row | None:
        listed = self.query_one("#items", OptionList)
        if listed.highlighted is None:
            return None
        index = listed.highlighted
        if index < 0 or index >= len(self._rows):
            return None
        return self._rows[index]

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        if event.option_list.id != "items":
            return
        event.stop()
        self._open(self._current())

    def _open(self, row: render.Row | None) -> None:
        app: FreeMyIDConsole = self.app  # type: ignore[assignment]
        if row is None or row.kind == "back":
            self.action_back()
            return
        if row.kind == "mail":
            app.show_letter(row.item_id)
            return

    def action_back(self) -> None:
        self.app.pop_screen()

    def action_cursor(self, direction: str) -> None:
        listed = self.query_one("#items", OptionList)
        if direction == "down":
            listed.action_cursor_down()
        else:
            listed.action_cursor_up()

    def action_mark_done(self) -> None:
        row = self._current()
        app: FreeMyIDConsole = self.app  # type: ignore[assignment]
        if row is None or row.kind not in {"todo", "check", "search"}:
            _note(app, render.refusal("todo done ID"), severity="warning")
            return
        app.confirm_done(row)

    def action_mark_undo(self) -> None:
        row = self._current()
        app: FreeMyIDConsole = self.app  # type: ignore[assignment]
        if row is None or row.kind not in {"check", "search"}:
            _note(app, render.refusal("checklist undo ID"), severity="warning")
            return
        app.confirm_undo(row)

    def action_approve(self) -> None:
        row = self._current()
        app: FreeMyIDConsole = self.app  # type: ignore[assignment]
        if row is None or row.kind != "mail":
            _note(app, render.refusal("outbox approve ID"), severity="warning")
            return
        app.confirm_approve(row)

    def action_open_form(self) -> None:
        row = self._current()
        app: FreeMyIDConsole = self.app  # type: ignore[assignment]
        if row is None or not row.broker_id or not row.profile_id:
            _note(app, render.refusal("fill BROKER -p PERSON"), severity="warning")
            return
        app.confirm_fill(row)

    def action_rescan(self) -> None:
        row = self._current()
        app: FreeMyIDConsole = self.app  # type: ignore[assignment]
        app.confirm_exposure(row.profile_id if row is not None else "")


class FreeMyIDConsole(App[None]):
    """Menu for people, requests, and mail waiting for your OK."""

    TITLE = "Free My ID"
    CSS = CSS
    ENABLE_COMMAND_PALETTE: ClassVar[bool] = False
    BINDINGS: ClassVar[list[Binding]] = [
        Binding("f", "refresh_view", "Refresh"),
        Binding("question_mark", "help", "Help"),
        Binding("ctrl+t", "theme_toggle", "Theme"),
        Binding("ctrl+c", "quit", "Quit"),
    ]

    generation: reactive[int] = reactive(0)

    def __init__(
        self,
        open_view: str | None = None,
        *,
        loader: Callable[[], engine.Snapshot] | None = None,
        runner: control.Runner | None = None,
        letter_opener: Callable[[str], tuple[str, str, str] | None] | None = None,
        snap: engine.Snapshot | None = None,
        frozen_clock: str | None = None,
    ) -> None:
        super().__init__()
        self.open_view = open_view
        self._loader = loader if loader is not None else engine.load_snapshot
        self._runner = runner if runner is not None else control.default_runner
        self._letter = letter_opener if letter_opener is not None else control.open_letter
        self.snap = snap if snap is not None else engine.Snapshot.empty(loading=True)
        self.frozen_clock = frozen_clock

    def on_mount(self) -> None:
        self.register_theme(DARK)
        self.register_theme(LIGHT)
        try:
            chosen = control.load_theme_name()
        except OSError:
            chosen = "freemyid-dark"
        self.theme = chosen if chosen in {"freemyid-dark", "freemyid-light"} else "freemyid-dark"
        self.push_screen(HomeScreen())
        if self.open_view:
            self.push_screen(RowsScreen(self.open_view))
        self.set_interval(1, self.paint_chrome)
        self.action_refresh_view()

    @property
    def palette(self) -> render.Palette:
        try:
            dark = bool(self.current_theme.dark)
        except Exception:  # noqa: BLE001 - before a theme is registered
            dark = self.theme != "freemyid-light"
        return render.DARK_PALETTE if dark else render.LIGHT_PALETTE

    def clock_now(self) -> str:
        if self.frozen_clock:
            return self.frozen_clock
        return datetime.now().strftime("%H:%M:%S")

    def paint_chrome(self) -> None:
        line = render.summary_line(self.snap, self.clock_now())
        practice = ""
        if self.snap.practice and not self.snap.loading:
            practice = render.PRACTICE
        for screen in self.screen_stack:
            summary = screen.query("#summary")
            if not summary:
                continue
            summary.first().update(line)
            bar = screen.query("#practice")
            if not bar:
                continue
            widget = bar.first()
            widget.update(practice)
            widget.display = bool(practice)

    def action_refresh_view(self) -> None:
        loader = self._loader
        self.run_worker(
            loader, thread=True, name="load", group="load",
            exclusive=True, exit_on_error=False,
        )

    def action_help(self) -> None:
        self.push_screen(TextModal("Keys", render.HELP))

    def action_theme_toggle(self) -> None:
        nxt = "freemyid-light" if self.theme == "freemyid-dark" else "freemyid-dark"
        self.theme = nxt
        try:
            control.save_theme_name(nxt)
        except OSError:
            _note(self, "The theme was changed for this visit only.", severity="warning")
        self.generation += 1
        self.paint_chrome()

    def action_run_check(self) -> None:
        if self.snap.practice:
            self._ask("Look now", render.PRACTICE, "Look now",
                      control.command_for("run", practice=True))
            return
        self._ask("Run the check", render.RUN_REAL, "Run the check",
                  control.command_for("run", practice=False))

    def confirm_approve(self, row: render.Row) -> None:
        self._ask(row.label or "This site", render.APPROVE, "Send it",
                  control.command_for("approve", request_id=row.item_id))

    def confirm_fill(self, row: render.Row) -> None:
        self._ask(row.label or "This site", render.FILL, "Open it",
                  control.command_for("fill", broker_id=row.broker_id, profile_id=row.profile_id))

    def confirm_done(self, row: render.Row) -> None:
        self._ask(row.label or "This step", render.TODO_DONE, "Mark done", self._done_argv(row))

    def confirm_undo(self, row: render.Row) -> None:
        self._ask(row.label or "This step", render.TODO_UNDO, "Undo", self._undo_argv(row))

    def confirm_exposure(self, profile_id: str = "") -> None:
        values: dict[str, str] = {}
        if profile_id:
            values["profile_id"] = profile_id
        self._ask("Update the score", render.EXPOSURE_ACT, "Update the score",
                  control.command_for("exposure", **values))

    def _done_argv(self, row: render.Row) -> list[str]:
        if row.kind == "todo":
            return control.command_for("todo-done", todo_id=row.item_id)
        action = "search-done" if row.search else "checklist-done"
        return control.command_for(
            action, checklist_id=row.item_id, profile_id=row.profile_id,
        )

    def _undo_argv(self, row: render.Row) -> list[str]:
        action = "search-undo" if row.search else "checklist-undo"
        return control.command_for(action, checklist_id=row.item_id, profile_id=row.profile_id)

    def choose(self, action: str) -> None:
        if action in render.VIEWS:
            self.push_screen(RowsScreen(action))
            return
        if action == "run":
            self.action_run_check()
            return
        if action == "approve":
            self._approve_menu()
            return
        if action == "todo-done":
            self._todo_menu()
            return
        if action == "fill":
            self.push_screen(RowsScreen("status"))
            _note(self, "Choose a site, then press o.")
            return
        if action == "theme":
            self.action_theme_toggle()
            return
        if action == "help":
            self.action_help()
            return
        if action == "quit":
            self.exit()

    def _approve_menu(self) -> None:
        if not self.snap.mail:
            _note(self, "Nothing is waiting.")
            return
        if len(self.snap.mail) == 1:
            item = self.snap.mail[0]
            row = render.Row(
                "mail", Text(""), profile_id=item.profile_id, broker_id=item.broker_id,
                item_id=item.request_id, label=item.broker_name,
            )
            self.confirm_approve(row)
            return
        self.push_screen(RowsScreen("outbox"))

    def _todo_menu(self) -> None:
        if not self.snap.todos:
            _note(self, "Nothing needs you.")
            return
        if len(self.snap.todos) == 1:
            item = self.snap.todos[0]
            row = render.Row(
                "todo", Text(""), profile_id=item.profile_id, broker_id=item.broker_id,
                item_id=item.todo_id, label=item.broker_name or item.title,
            )
            self.confirm_done(row)
            return
        self.push_screen(RowsScreen("todo"))

    def show_letter(self, request_id: str) -> None:
        opener = self._letter

        def work() -> tuple[str, str, str] | None:
            try:
                return opener(request_id)
            except Exception:  # noqa: BLE001 - the toast stays generic
                return None

        self.run_worker(
            work, thread=True, name="letter", group="letter",
            exclusive=True, exit_on_error=False,
        )

    def _ask(self, title: str, message: str, yes: str, argv: list[str]) -> None:
        def done(ok: bool) -> None:
            if ok:
                self._start(argv)

        self.push_screen(ConfirmModal(title, message, yes), done)

    def _start(self, argv: list[str]) -> None:
        runner = self._runner

        def work() -> tuple[str, object]:
            try:
                code = control.run_argv(argv, runner=runner)
            except control.ControlError as exc:
                return ("err", str(exc))
            return ("ok", code)

        self.run_worker(
            work, thread=True, name="action", group="action",
            exclusive=True, exit_on_error=False,
        )

    def on_worker_state_changed(self, event: Worker.StateChanged) -> None:
        if event.state == WorkerState.CANCELLED:
            return
        if event.state == WorkerState.ERROR:
            _note(self, render.outcome(1), severity="error")
            return
        if event.state != WorkerState.SUCCESS:
            return
        name = event.worker.name
        if name == "load":
            result = event.worker.result
            if isinstance(result, engine.Snapshot):
                self.snap = result
                self.generation += 1
                self.paint_chrome()
            return
        if name == "letter":
            self._show_letter(event.worker.result)
            return
        if name == "action":
            self._show_action(event.worker.result)

    def _show_letter(self, result: object) -> None:
        if not isinstance(result, tuple) or len(result) != 3:
            _note(self, "That email could not be read.", severity="warning")
            return
        _to, subject, body = result
        title = subject if isinstance(subject, str) and subject else "Email"
        text = body if isinstance(body, str) else ""
        self.push_screen(TextModal(title, text))

    def _show_action(self, result: object) -> None:
        if not isinstance(result, tuple) or len(result) != 2:
            _note(self, render.outcome(1), severity="error")
            return
        kind, payload = result
        if kind == "err":
            _note(self, str(payload), severity="warning")
            return
        code = payload if isinstance(payload, int) else 1
        _note(self, render.outcome(code), severity=render.outcome_severity(code))
        self.action_refresh_view()
