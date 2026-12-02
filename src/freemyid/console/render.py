"""Rich text and the words on screen. This module does not import Textual."""

from __future__ import annotations

from dataclasses import dataclass

from rich.text import Text

from .engine import STATE_WORD, BrokerRow, ExposureCard, PersonCard, SiteRow, Snapshot

SUMMARY_BG_DARK = "#162543"
SUMMARY_BG_LIGHT = "#1b2f5b"
SUMMARY_INK = "#eef1f6"

PRACTICE = (
    "Practice run. Free My ID is looking for your listings, "
    "but no removal requests go out until you say so."
)
RUN_REAL = "This checks the sites and may send the requests you already turned on."
APPROVE = "This sends one email from your mailbox."
FILL = (
    "This opens the site's form in a window on this computer "
    "and fills in what the site already shows."
)
EXPOSURE_ACT = "This updates the score from listings already saved on this computer."
TODO_DONE = "This marks the step done on this computer."
TODO_UNDO = "This marks the step not done again."
NO_MONITOR = "No saved monitor report."
NO_SCORE = "No exposure score yet."

GLYPH = {
    "confirmed": "✓",
    "requested": "●",
    "needs you": "▲",
    "listed again": "↺",
    "can't reach": "✗",
    "found": "●",
    "not listed now": "·",
    "not found": "·",
    "not checked yet": "·",
}

KIND_WORD = {
    "opt_out": "removal request",
    "resubmit": "asking again",
    "follow_up": "follow-up",
    "legal_demand": "firmer letter",
}

SOURCE_WORD = {
    "sample": "Sample list",
    "full": "Full list",
    "family": "Family list",
    "update": "Updated list",
}

_SECRET_WORDS = {
    "keyring": "kept in the system keychain",
    "passphrase": "kept with a passphrase",
    "systemd-creds": "kept with systemd credentials",
}

MENU: tuple[tuple[str, str], ...] = (
    ("Watch people and requests", "status"),
    ("Watch what needs you", "todo"),
    ("Watch the outbox", "outbox"),
    ("See exposure scores", "exposure"),
    ("Watch checklists", "checklists"),
    ("Broker list", "registry"),
    ("Run a check now…", "run"),
    ("Approve an email…", "approve"),
    ("Mark a to-do done…", "todo-done"),
    ("Open a filled form…", "fill"),
    ("Check this computer", "doctor"),
    ("Theme", "theme"),
    ("Keys and help…", "help"),
    ("Quit", "quit"),
)

VIEWS = ("status", "todo", "outbox", "exposure", "checklists", "registry", "doctor")

HELP = """\
Everywhere
  up and down, or j and k    move
  enter                      choose
  esc                        back
  ?                          this list
  f                          read everything again
  ctrl+t                     dark or light theme (remembered on this computer)
  ctrl+c                     quit

People and requests
  o    open that site's form, filled in, for you to submit

What needs you
  d    mark the step done
  o    open that site's form

Emails waiting
  enter    read that one email
  a        approve and send that one email

Exposure
  r    update the score from what is already saved (offline)

Checklists
  d    mark the step done
  u    mark the step not done

The menu does not turn on real requests, wipe this computer, or move the key.
A step that needs the command line says so, and names the command.
"""


@dataclass(frozen=True)
class Palette:
    accent: str
    foreground: str
    muted: str
    ok: str
    warn: str
    crit: str
    background: str
    surface: str
    panel: str
    dark: bool = True

    def color_for(self, word: str) -> str:
        if word == "can't reach":
            return self.crit
        if word in {"needs you", "listed again"}:
            return self.warn
        if word == "confirmed":
            return self.ok
        if word in {"requested", "found"}:
            return self.accent
        return self.muted


DARK_PALETTE = Palette(
    accent="#f5a3ab", foreground="#F4F1EA", muted="#9A978F", ok="#9DDBB4",
    warn="#E6C07B", crit="#FFB4A8", background="#16171A", surface="#1E1F23",
    panel="#2A2C31", dark=True,
)
LIGHT_PALETTE = Palette(
    accent="#a3202e", foreground="#1A1C1F", muted="#4A433A", ok="#1D6B3A",
    warn="#8A5A00", crit="#9D2A22", background="#F7F4EE", surface="#FFFDF8",
    panel="#E7E1D6", dark=False,
)


@dataclass(frozen=True)
class Row:
    kind: str
    text: Text
    profile_id: str = ""
    broker_id: str = ""
    item_id: str = ""
    label: str = ""
    search: bool = False


def secrets_line(backend: str) -> str:
    return _SECRET_WORDS.get(backend, "Key status not read")


def outcome(code: int) -> str:
    if code == 0:
        return "Done."
    if code == 3:
        return "Needs you. A person has a step to do."
    if code == 4:
        return "Not configured yet."
    if code == 2:
        return "That command was not accepted."
    return "That step did not finish."


def outcome_severity(code: int) -> str:
    if code == 0:
        return "information"
    if code in {3, 4}:
        return "warning"
    return "error"


def refusal(command: str) -> str:
    return f"That needs the command: freemyid {command}"


def summary_line(snap: Snapshot, clock: str) -> str:
    if snap.loading:
        return f"Free My ID {snap.version} · reading… · {clock}"
    count = len(snap.people)
    who = "1 person" if count == 1 else f"{count} people"
    mode = "practice mode" if snap.practice else "real requests on"
    return f"Free My ID {snap.version} · {who} · {mode} · {clock}"


def person_line(person: PersonCard) -> str:
    parts = [
        person.label,
        f"{person.requested} requested",
        f"{person.confirmed} confirmed",
    ]
    if person.needs_you:
        parts.append(f"{person.needs_you} needs you")
    if person.listed_again:
        parts.append(f"{person.listed_again} listed again")
    if person.cant_reach:
        parts.append(f"{person.cant_reach} can't reach")
    if person.open_todos:
        parts.append(f"{person.open_todos} to-dos")
    return " · ".join(parts)


def _state_word(state: str) -> str:
    return STATE_WORD.get(state, "not checked yet")


def site_text(site: SiteRow, palette: Palette) -> Text:
    word = _state_word(site.state)
    text = Text()
    text.append(f"{GLYPH.get(word, '·')} {word}", style=palette.color_for(word))
    text.append(f" · {site.broker_name}", style=palette.foreground)
    if site.checked:
        text.append(f" · checked {site.checked}", style=palette.muted)
    return text


def _plain(kind: str, line: str, **kw: str) -> Row:
    search = kw.pop("search", "") == "yes"
    return Row(kind, Text(line), search=search, **kw)


def _safe_detail(detail: str) -> str:
    if not detail or "/" in detail or "\\" in detail:
        return ""
    return detail


def monitor(snap: Snapshot, palette: Palette) -> Text:
    text = Text()
    if snap.loading:
        text.append("Reading this computer.", style=palette.muted)
        return text
    if snap.not_configured:
        text.append(snap.not_configured + "\n", style=palette.warn)
    if not snap.people:
        text.append("Nobody is set up yet.\n", style=palette.muted)
    for person in snap.people:
        text.append(person_line(person) + "\n", style=palette.foreground)
    if snap.schedule_installed:
        detail = snap.schedule_detail or "Installed."
        text.append(f"schedule · {detail}\n", style=palette.foreground)
    else:
        text.append("schedule · not installed\n", style=palette.muted)
    waiting = len(snap.mail)
    if waiting == 0:
        mail = "outbox · no emails waiting"
    elif waiting == 1:
        mail = "outbox · 1 email waiting for your OK"
    else:
        mail = f"outbox · {waiting} emails waiting for your OK"
    text.append(mail + "\n", style=palette.foreground)
    text.append(f"key · {secrets_line(snap.secrets_backend)}\n", style=palette.muted)
    if snap.skipped:
        text.append(f"{snap.skipped} not shown\n", style=palette.muted)
    text.append(NO_MONITOR, style=palette.muted)
    return text


def _empty(line: str) -> list[Row]:
    return [_plain("back", line)]


def rows_for(view: str, snap: Snapshot, palette: Palette) -> tuple[str, list[Row]]:
    """Title and rows for one view. Personal details are not on these rows."""
    titles = {
        "status": "People and requests    o opens a form",
        "todo": "What needs you    d done · o opens a form",
        "outbox": "Emails waiting    a approve · enter reads one",
        "exposure": "Exposure    r updates the score offline",
        "checklists": "Checklists    d done · u undo",
        "registry": "Broker list",
        "doctor": "This computer",
    }
    title = titles.get(view, "Free My ID")
    if snap.not_configured and not snap.people and not snap.todos and not snap.mail:
        return title, _empty(snap.not_configured)
    if view == "status":
        return title, _status_rows(snap, palette)
    if view == "todo":
        return title, _todo_rows(snap)
    if view == "outbox":
        return title, _mail_rows(snap, palette)
    if view == "exposure":
        return title, _exposure_rows(snap, palette)
    if view == "checklists":
        return title, _check_rows(snap)
    if view == "registry":
        return title, _registry_rows(snap)
    if view == "doctor":
        return title, _doctor_rows(snap)
    return title, _empty("That view is not on this menu.")


def _status_rows(snap: Snapshot, palette: Palette) -> list[Row]:
    if not snap.people:
        return _empty("Nobody is set up yet.")
    rows: list[Row] = []
    for person in snap.people:
        rows.append(_plain(
            "person", person_line(person), profile_id=person.profile_id, label=person.label,
        ))
        for site in person.sites:
            rows.append(Row(
                "site", site_text(site, palette), profile_id=person.profile_id,
                broker_id=site.broker_id, label=site.broker_name,
            ))
    return rows


def _todo_rows(snap: Snapshot) -> list[Row]:
    if not snap.todos:
        return _empty("Nothing needs you.")
    rows: list[Row] = []
    for item in snap.todos:
        kind = KIND_WORD.get(item.kind, "step")
        site = f" · {item.broker_name}" if item.broker_name else ""
        line = f"▲ {item.label} · {kind}{site}"
        if item.title:
            line += f" · {item.title}"
        rows.append(_plain(
            "todo", line, profile_id=item.profile_id, broker_id=item.broker_id,
            item_id=item.todo_id, label=item.broker_name or item.label,
        ))
    return rows


def _mail_rows(snap: Snapshot, palette: Palette) -> list[Row]:
    if not snap.mail:
        return _empty("No emails are waiting.")
    rows: list[Row] = []
    for item in snap.mail:
        kind = KIND_WORD.get(item.kind, "email")
        text = Text()
        text.append("● ", style=palette.accent)
        text.append(
            f"{kind} · {item.broker_name} · {item.label} · waiting for your OK",
            style=palette.foreground,
        )
        rows.append(Row(
            "mail", text, profile_id=item.profile_id, broker_id=item.broker_id,
            item_id=item.request_id, label=item.broker_name or "This site",
        ))
    return rows


def _exposure_rows(snap: Snapshot, palette: Palette) -> list[Row]:
    if not snap.exposure:
        return _empty(NO_SCORE)
    rows: list[Row] = []
    for card in snap.exposure:
        rows.extend(_one_exposure(card, palette))
    return rows or _empty(NO_SCORE)


def _one_exposure(card: ExposureCard, palette: Palette) -> list[Row]:
    if card.score is None:
        return [_plain(
            "expo", f"{card.label} · {NO_SCORE}", profile_id=card.profile_id, label=card.label,
        )]
    rows = [_plain(
        "expo", f"{card.label} · score {card.score}", profile_id=card.profile_id, label=card.label,
    )]
    if card.headline:
        rows.append(_plain("info", card.headline, profile_id=card.profile_id))
    for points, driver in card.drivers:
        rows.append(_plain("info", f"{points} · {driver}", profile_id=card.profile_id))
    for name in card.sites:
        line = Text()
        line.append("● ", style=palette.accent)
        line.append(name, style=palette.foreground)
        rows.append(Row("info", line, profile_id=card.profile_id, label=name))
    return rows


def _check_rows(snap: Snapshot) -> list[Row]:
    if not snap.checks:
        return _empty("No checklists are available.")
    rows: list[Row] = []
    for item in snap.checks:
        if item.search:
            state = item.status_text or ("done" if item.done else "to do")
            kind = "search"
        else:
            state = "done" if item.done else "to do"
            kind = "check"
        rows.append(Row(
            kind, Text(f"{item.label} · {item.title} · {state}"),
            profile_id=item.profile_id, item_id=item.item_id, label=item.title,
            search=item.search,
        ))
    return rows


def _registry_rows(snap: Snapshot) -> list[Row]:
    source = SOURCE_WORD.get(snap.registry_source, "Broker list")
    version = f" · version {snap.registry_version}" if snap.registry_version else ""
    rows = [_plain("info", f"{source}{version}")]
    if not snap.brokers:
        rows.append(_plain("back", "No broker list is loaded."))
    for broker in snap.brokers:
        rows.append(_broker_row(broker))
    rows.append(_plain("info", NO_MONITOR))
    return rows


def _broker_row(broker: BrokerRow) -> Row:
    bits = [broker.name]
    if broker.method:
        bits.append(broker.method)
    if broker.verification_status:
        bits.append(broker.verification_status)
    if not broker.enabled:
        bits.append("off")
    return _plain("broker", " · ".join(bits), broker_id=broker.broker_id, label=broker.name)


def _doctor_rows(snap: Snapshot) -> list[Row]:
    if not snap.doctor:
        return _empty("Readiness was not read.")
    words = {"ok": "ok", "warn": "check", "fail": "problem"}
    rows: list[Row] = []
    for check in snap.doctor:
        word = words.get(check.status, "check")
        detail = _safe_detail(check.detail)
        line = f"{word} · {check.title}"
        if detail:
            line += f" · {detail}"
        rows.append(_plain("doctor", line, item_id=check.check_id, label=check.title))
    return rows


def all_text(snap: Snapshot, clock: str = "18:35:44") -> str:
    """Every default screen, for tests. The letter is not included."""
    palette = DARK_PALETTE
    parts = [
        summary_line(snap, clock), PRACTICE, RUN_REAL, APPROVE, FILL, EXPOSURE_ACT,
        TODO_DONE, TODO_UNDO, HELP, outcome(0), outcome(2), outcome(3), outcome(4),
        monitor(snap, palette).plain,
    ]
    for label, _action in MENU:
        parts.append(label)
    for view in VIEWS:
        title, rows = rows_for(view, snap, palette)
        parts.append(title)
        parts.extend(row.text.plain for row in rows)
    return "\n".join(parts)
