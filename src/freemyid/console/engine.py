"""Snapshots for the console. Reads the same documents as ``--json``. No Textual."""

from __future__ import annotations

import contextlib
import io
import re
import time
from collections import Counter
from dataclasses import dataclass
from typing import Any

from .. import __version__

# Console words. The window's chips use a different set on purpose.
STATE_WORD = {
    "submitted": "requested",
    "awaiting_verification": "requested",
    "confirmed": "confirmed",
    "needs_human": "needs you",
    "reappeared": "listed again",
    "error": "can't reach",
    "removed": "not listed now",
    "found": "found",
    "unknown": "not checked yet",
    "not_found": "not found",
}

SECRET_BACKENDS = frozenset({"keyring", "passphrase", "systemd-creds"})
REGISTRY_SOURCES = frozenset({"sample", "full", "family", "update"})
SCHEMAS = {
    "status": "status/1",
    "profiles": "profiles/1",
    "todos": "todos/1",
    "outbox": "outbox/1",
    "exposure": "exposure/1",
    "schedule": "schedule/1",
    "secrets": "secrets/1",
    "doctor": "doctor/1",
    "registry": "registry/1",
    "registry_source": "registry-source/1",
    "checklists": "checklists/1",
    "checklist": "checklist/1",
    "search_engines": "search_engines/1",
}

_DAY = re.compile(r"^(\d{4}-\d{2}-\d{2})")
_CACHE_S = 30.0
_cache: dict[str, tuple[float, dict[str, Any]]] = {}


class SchemaError(ValueError):
    """A document's schema string is not the one the console knows."""


def clear_caches() -> None:
    """Drop the short schedule and doctor cache. Tests call this."""
    _cache.clear()


@dataclass(frozen=True)
class SiteRow:
    broker_id: str
    broker_name: str
    state: str
    checked: str


@dataclass(frozen=True)
class PersonCard:
    profile_id: str
    label: str
    requested: int
    confirmed: int
    needs_you: int
    listed_again: int
    cant_reach: int
    open_todos: int
    sites: tuple[SiteRow, ...]


@dataclass(frozen=True)
class TodoRow:
    todo_id: str
    profile_id: str
    label: str
    broker_id: str
    broker_name: str
    kind: str
    title: str


@dataclass(frozen=True)
class MailRow:
    request_id: str
    profile_id: str
    label: str
    broker_id: str
    broker_name: str
    kind: str


@dataclass(frozen=True)
class CheckRow:
    profile_id: str
    label: str
    item_id: str
    title: str
    done: bool
    search: bool
    status_text: str


@dataclass(frozen=True)
class ExposureCard:
    profile_id: str
    label: str
    score: int | None
    headline: str
    drivers: tuple[tuple[int, str], ...]
    sites: tuple[str, ...]


@dataclass(frozen=True)
class DoctorRow:
    check_id: str
    status: str
    title: str
    detail: str


@dataclass(frozen=True)
class BrokerRow:
    broker_id: str
    name: str
    method: str
    verification_status: str
    enabled: bool


@dataclass(frozen=True)
class Snapshot:
    version: str
    practice: bool
    loading: bool
    not_configured: str | None
    people: tuple[PersonCard, ...]
    todos: tuple[TodoRow, ...]
    mail: tuple[MailRow, ...]
    checks: tuple[CheckRow, ...]
    exposure: tuple[ExposureCard, ...]
    doctor: tuple[DoctorRow, ...]
    brokers: tuple[BrokerRow, ...]
    registry_source: str
    registry_version: str
    schedule_installed: bool
    schedule_detail: str
    secrets_backend: str
    skipped: int

    @staticmethod
    def empty(*, loading: bool = False, not_configured: str | None = None) -> Snapshot:
        return Snapshot(
            version=__version__, practice=True, loading=loading,
            not_configured=not_configured, people=(), todos=(), mail=(), checks=(),
            exposure=(), doctor=(), brokers=(), registry_source="", registry_version="",
            schedule_installed=False, schedule_detail="", secrets_backend="", skipped=0,
        )


def _schema(doc: dict[str, Any] | None, key: str) -> dict[str, Any] | None:
    if doc is None:
        return None
    expected = SCHEMAS[key]
    if not isinstance(doc, dict) or doc.get("schema") != expected:
        got = doc.get("schema") if isinstance(doc, dict) else type(doc).__name__
        raise SchemaError(f"{key} schema is {got!r}, expected {expected}")
    return doc


def _day(value: object) -> str:
    if not isinstance(value, str):
        return ""
    match = _DAY.match(value)
    return match.group(1) if match else ""


def _text(value: object) -> str:
    return value if isinstance(value, str) else ""


def _names(registry: dict[str, Any] | None, status: dict[str, Any] | None) -> dict[str, str]:
    names: dict[str, str] = {}
    if registry:
        for broker in registry.get("brokers") or []:
            if isinstance(broker, dict) and broker.get("id"):
                names[str(broker["id"])] = _text(broker.get("name")) or str(broker["id"])
    if status:
        for person in status.get("profiles") or []:
            if not isinstance(person, dict):
                continue
            for broker in person.get("brokers") or []:
                if isinstance(broker, dict) and broker.get("broker_id"):
                    bid = str(broker["broker_id"])
                    names.setdefault(bid, _text(broker.get("broker_name")) or bid)
    return names


def _labels(profiles: dict[str, Any] | None, status: dict[str, Any] | None) -> dict[str, str]:
    labels: dict[str, str] = {}
    if profiles:
        for person in profiles.get("profiles") or []:
            if isinstance(person, dict) and person.get("id"):
                labels[str(person["id"])] = _text(person.get("label")) or "Someone"
    if status:
        for person in status.get("profiles") or []:
            if isinstance(person, dict) and person.get("profile_id"):
                pid = str(person["profile_id"])
                labels.setdefault(pid, _text(person.get("label")) or "Someone")
    return labels


def _people(status: dict[str, Any] | None, profiles: dict[str, Any] | None,
            labels: dict[str, str]) -> tuple[PersonCard, ...]:
    by_id: dict[str, dict[str, Any]] = {}
    if status:
        for person in status.get("profiles") or []:
            if isinstance(person, dict) and person.get("profile_id"):
                by_id[str(person["profile_id"])] = person
    order: list[str] = []
    if profiles:
        for person in profiles.get("profiles") or []:
            if isinstance(person, dict) and person.get("id"):
                order.append(str(person["id"]))
    for pid in by_id:
        if pid not in order:
            order.append(pid)
    cards: list[PersonCard] = []
    for pid in order:
        raw = by_id.get(pid, {})
        sites: list[SiteRow] = []
        for broker in raw.get("brokers") or []:
            if not isinstance(broker, dict) or not broker.get("broker_id"):
                continue
            bid = str(broker["broker_id"])
            checked = _day(broker.get("last_scan_at")) or _day(broker.get("updated_at"))
            sites.append(SiteRow(
                broker_id=bid,
                broker_name=_text(broker.get("broker_name")) or bid,
                state=_text(broker.get("state")) or "unknown",
                checked=checked,
            ))
        words = Counter(STATE_WORD.get(site.state, "not checked yet") for site in sites)
        todos = raw.get("open_todos")
        cards.append(PersonCard(
            profile_id=pid,
            label=labels.get(pid, "Someone"),
            requested=words["requested"],
            confirmed=words["confirmed"],
            needs_you=words["needs you"],
            listed_again=words["listed again"],
            cant_reach=words["can't reach"],
            open_todos=todos if isinstance(todos, int) else 0,
            sites=tuple(sites),
        ))
    return tuple(cards)


def _todos(doc: dict[str, Any] | None, labels: dict[str, str],
           names: dict[str, str]) -> tuple[TodoRow, ...]:
    if not doc:
        return ()
    rows: list[TodoRow] = []
    for item in doc.get("todos") or []:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        bid = _text(item.get("broker_id"))
        pid = _text(item.get("profile_id"))
        rows.append(TodoRow(
            todo_id=str(item["id"]), profile_id=pid,
            label=labels.get(pid) or _text(item.get("label")) or "Someone",
            broker_id=bid, broker_name=names.get(bid, bid),
            kind=_text(item.get("kind")), title=_text(item.get("title")),
        ))
    return tuple(rows)


def _mail(doc: dict[str, Any] | None, labels: dict[str, str],
          names: dict[str, str]) -> tuple[MailRow, ...]:
    if not doc:
        return ()
    rows: list[MailRow] = []
    for item in doc.get("requests") or []:
        if not isinstance(item, dict) or not item.get("id"):
            continue
        bid = _text(item.get("broker_id"))
        pid = _text(item.get("profile_id"))
        rows.append(MailRow(
            request_id=str(item["id"]), profile_id=pid,
            label=labels.get(pid, "Someone"), broker_id=bid,
            broker_name=names.get(bid, bid) or "This site", kind=_text(item.get("kind")),
        ))
    return tuple(rows)


def _checks(lists: list[dict[str, Any]] | None, searches: list[dict[str, Any]] | None,
            labels: dict[str, str]) -> tuple[CheckRow, ...]:
    rows: list[CheckRow] = []
    for doc in lists or []:
        pid = _text(doc.get("profile_id"))
        label = labels.get(pid, "Someone")
        for item in doc.get("checklists") or []:
            if not isinstance(item, dict) or not item.get("id"):
                continue
            rows.append(CheckRow(
                profile_id=pid, label=label, item_id=str(item["id"]),
                title=_text(item.get("title")) or str(item["id"]),
                done=bool(item.get("done")), search=False, status_text="",
            ))
    for doc in searches or []:
        pid = _text(doc.get("profile_id"))
        label = labels.get(pid, "Someone")
        for item in doc.get("steps") or []:
            if not isinstance(item, dict) or not item.get("id"):
                continue
            rows.append(CheckRow(
                profile_id=pid, label=label, item_id=str(item["id"]),
                title=_text(item.get("title")) or _text(item.get("engine")) or str(item["id"]),
                done=_text(item.get("status")) == "done", search=True,
                status_text=_text(item.get("status_text")),
            ))
    return tuple(rows)


def _exposure(doc: dict[str, Any] | None,
              people: tuple[PersonCard, ...]) -> tuple[ExposureCard, ...]:
    found: dict[str, dict[str, Any]] = {}
    if doc:
        for person in doc.get("profiles") or []:
            if isinstance(person, dict) and person.get("profile_id"):
                found[str(person["profile_id"])] = person
    cards: list[ExposureCard] = []
    ordered = [(p.profile_id, p.label) for p in people]
    for pid, raw in found.items():
        if pid not in {p for p, _ in ordered}:
            ordered.append((pid, _text(raw.get("label")) or "Someone"))
    for pid, label in ordered:
        raw = found.get(pid)
        if raw is None or "score" not in raw or not isinstance(raw.get("score"), int):
            cards.append(ExposureCard(pid, label, None, "", (), ()))
            continue
        drivers: list[tuple[int, str]] = []
        for driver in raw.get("drivers") or []:
            if isinstance(driver, dict) and isinstance(driver.get("text"), str):
                points = driver.get("points")
                drivers.append((points if isinstance(points, int) else 0, driver["text"]))
        sites: list[str] = []
        for entry in raw.get("entries") or []:
            if not isinstance(entry, dict):
                continue
            if entry.get("status") == "not_found":
                continue
            name = _text(entry.get("broker_name"))
            if name and name not in sites:
                sites.append(name)
        cards.append(ExposureCard(
            pid, _text(raw.get("label")) or label, raw["score"],
            _text(raw.get("headline")), tuple(drivers), tuple(sites),
        ))
    return tuple(cards)


def _doctor(doc: dict[str, Any] | None) -> tuple[DoctorRow, ...]:
    if not doc:
        return ()
    rows: list[DoctorRow] = []
    for check in doc.get("checks") or []:
        if not isinstance(check, dict):
            continue
        rows.append(DoctorRow(
            check_id=_text(check.get("id")) or _text(check.get("title")),
            status=_text(check.get("status")),
            title=_text(check.get("title")),
            detail=_text(check.get("detail")),
        ))
    return tuple(rows)


def _brokers(doc: dict[str, Any] | None) -> tuple[BrokerRow, ...]:
    if not doc:
        return ()
    rows: list[BrokerRow] = []
    for broker in doc.get("brokers") or []:
        if not isinstance(broker, dict) or not broker.get("id"):
            continue
        rows.append(BrokerRow(
            broker_id=str(broker["id"]),
            name=_text(broker.get("name")) or str(broker["id"]),
            method=_text(broker.get("method")),
            verification_status=_text(broker.get("verification_status")),
            enabled=bool(broker.get("enabled", True)),
        ))
    return tuple(rows)


def _skipped(*docs: dict[str, Any] | None) -> int:
    total = 0
    for doc in docs:
        if not doc:
            continue
        skipped = doc.get("skipped")
        if isinstance(skipped, list):
            total += len(skipped)
    return total


def _detail(detail: object, installed: bool) -> str:
    text = detail if isinstance(detail, str) else ""
    if not text or "/" in text or "\\" in text:
        return "Installed." if installed else "not installed"
    return text


def snapshot_from_docs(
    *,
    status: dict[str, Any] | None = None,
    profiles: dict[str, Any] | None = None,
    todos: dict[str, Any] | None = None,
    outbox: dict[str, Any] | None = None,
    exposure: dict[str, Any] | None = None,
    schedule: dict[str, Any] | None = None,
    secrets: dict[str, Any] | None = None,
    doctor: dict[str, Any] | None = None,
    registry: dict[str, Any] | None = None,
    registry_source: dict[str, Any] | None = None,
    checklists: list[dict[str, Any]] | None = None,
    search_engines: list[dict[str, Any]] | None = None,
    practice: bool = True,
    version: str = __version__,
    not_configured: str | None = None,
) -> Snapshot:
    """Build a snapshot. A missing document is an empty section. A wrong schema raises."""
    status = _schema(status, "status")
    profiles = _schema(profiles, "profiles")
    todos = _schema(todos, "todos")
    outbox = _schema(outbox, "outbox")
    exposure = _schema(exposure, "exposure")
    schedule = _schema(schedule, "schedule")
    secrets = _schema(secrets, "secrets")
    doctor = _schema(doctor, "doctor")
    registry = _schema(registry, "registry")
    registry_source = _schema(registry_source, "registry_source")
    for doc in checklists or []:
        _schema(doc, "checklists")
    for doc in search_engines or []:
        _schema(doc, "search_engines")
    labels = _labels(profiles, status)
    names = _names(registry, status)
    people = _people(status, profiles, labels)
    installed = bool(schedule and schedule.get("installed"))
    detail = _detail(schedule.get("detail") if schedule else "", installed)
    backend = _text(secrets.get("backend")) if secrets else ""
    if backend not in SECRET_BACKENDS or (secrets and secrets.get("usable") is False):
        backend = ""
    source = _text(registry_source.get("source")) if registry_source else ""
    if source not in REGISTRY_SOURCES:
        source = ""
    version_text = ""
    if registry and registry.get("version") is not None:
        version_text = str(registry["version"])
    elif registry_source and registry_source.get("version") is not None:
        version_text = str(registry_source["version"])
    return Snapshot(
        version=version, practice=practice, loading=False, not_configured=not_configured,
        people=people, todos=_todos(todos, labels, names), mail=_mail(outbox, labels, names),
        checks=_checks(checklists, search_engines, labels),
        exposure=_exposure(exposure, people), doctor=_doctor(doctor), brokers=_brokers(registry),
        registry_source=source, registry_version=version_text,
        schedule_installed=installed and detail != "not installed",
        schedule_detail=detail, secrets_backend=backend,
        skipped=_skipped(status, todos, exposure),
    )


def _cached(key: str, build: Any) -> dict[str, Any]:
    now = time.monotonic()
    hit = _cache.get(key)
    if hit is not None and now - hit[0] < _CACHE_S:
        return hit[1]
    doc = build()
    _cache[key] = (now, doc)
    return doc


def _not_ready(exc: BaseException) -> Snapshot:
    return Snapshot.empty(not_configured=f"Not configured yet ({type(exc).__name__}).")


def _load_snapshot() -> Snapshot:
    from .. import checklist_state as cs
    from .. import cli_json as cj
    from .. import config as cfgmod
    from .. import doctor as doctor_mod
    from .. import secret_backends
    from ..consent import consent_ok
    from ..engine import exposure as exposure_mod
    from ..engine import search_engines as search_mod
    from ..models import RequestStatus
    from ..registry import load_registry, load_warnings, registry_source
    from ..storage import Store

    try:
        practice = not cfgmod.load().real_submissions_enabled
    except Exception:  # noqa: BLE001 - a broken config stays in practice mode
        practice = True
    try:
        store = Store()
    except Exception as exc:  # noqa: BLE001 - show the type, never the message (it can name a path)
        return _not_ready(exc)
    try:
        reg = load_registry()
    except Exception as exc:  # noqa: BLE001
        return _not_ready(exc)
    names = {b.id: b.name for b in reg.brokers}
    ok: list[Any] = []
    skipped: list[dict[str, Any]] = []
    try:
        listed = store.list_profiles()
    except Exception as exc:  # noqa: BLE001
        return _not_ready(exc)
    for person in listed:
        good, why = consent_ok(person, store)
        if good:
            ok.append(person)
        else:
            skipped.append(cj.skipped_entry(person, why))
    status = cj.status_doc(
        [(p, store.list_statuses(p.id), len(store.list_todos(p.id))) for p in ok],
        names, skipped,
    )
    profiles = cj.profiles_doc([(p, True) for p in ok])
    todos = cj.todos_doc(
        [(p, t) for p in ok for t in store.list_todos(p.id)], skipped,
    )
    mail = cj.outbox_doc(store.list_requests(status=RequestStatus.QUEUED_FOR_APPROVAL))
    exposure_rows = []
    for person in ok:
        result = exposure_mod.latest_exposure(store, person, reg)
        if result is not None:
            exposure_rows.append((person, result))
    exposure = cj.exposure_doc(
        exposure_rows, offline=True, headless=True, exit_code=0, skipped=skipped,
    ) if exposure_rows else None
    lists: list[dict[str, Any]] = []
    searches: list[dict[str, Any]] = []
    cf = cs.load_checklists()
    if cf is not None:
        for person in ok:
            ticks = cs.ticks(store, person.id)
            lists.append(cs.list_doc(cf, ticks, person.id))
            steps = search_mod.guided_steps(store, person.id, cf)
            searches.append(search_mod.doc(steps, person.id))

    def schedule_doc() -> dict[str, Any]:
        from .. import scheduler
        try:
            detail = scheduler.status()
        except Exception:  # noqa: BLE001 - the scheduler shell-out can fail closed
            detail = "not installed"
        try:
            plat: str | None = scheduler.platform_name()
        except Exception:  # noqa: BLE001
            plat = None
        if not isinstance(detail, str):
            detail = "not installed"
        return cj.schedule_doc(plat, detail)

    def doctor_doc() -> dict[str, Any]:
        return doctor_mod.doc(doctor_mod.run_checks(network=False))

    def secrets_doc() -> dict[str, Any]:
        try:
            backend = secret_backends.select()
            name = backend.name if getattr(backend, "name", None) in SECRET_BACKENDS else ""
            usable = bool(backend.usable()) if name else False
            return cj.secrets_doc(name or "unknown", None, usable, False)
        except Exception:  # noqa: BLE001 - never surface the exception text
            return cj.secrets_doc("unknown", None, False, False)

    try:
        source_name = registry_source()
    except Exception:  # noqa: BLE001
        source_name = ""
    return snapshot_from_docs(
        status=status, profiles=profiles, todos=todos, outbox=mail, exposure=exposure,
        schedule=_cached("schedule", schedule_doc), secrets=_cached("secrets", secrets_doc),
        doctor=_cached("doctor", doctor_doc),
        registry=cj.registry_doc(reg, source_name if isinstance(source_name, str) else "",
                                 list(load_warnings)),
        registry_source=cj.registry_source_doc(
            reg, source_name if isinstance(source_name, str) else "", list(load_warnings),
        ),
        checklists=lists, search_engines=searches, practice=practice,
    )


def load_snapshot() -> Snapshot:
    """Read this computer. A failure becomes "Not configured yet", with the exception type only."""
    sink = io.StringIO()
    try:
        with contextlib.redirect_stdout(sink), contextlib.redirect_stderr(sink):
            return _load_snapshot()
    except Exception as exc:  # noqa: BLE001
        return _not_ready(exc)
