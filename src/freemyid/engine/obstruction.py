"""BlockDetector (WO-621, docs/EVIDENCE_ENGINE.md section 5): obstruction or ordinary error?

A block is evidence, never something to work around (shared rule 5, section 1). This module
only READS what a site or a reply already gave us, the same way `browser.detect_challenge`
does. It has no page interaction of any kind and no second attempt with a changed request:
a transient failure is simply tried again on the next run, unchanged, by the runner.

* `classify_obstruction(surface, observation)` is pure: it returns a `Classification`.
  Rule 1: only a request surface can be an obstruction; the caller always names the
  surface and a "search" surface is never one (it goes to the search router).
* `record_sighting(...)` stores one sighting: the encrypted Evidence (HTML, SCREENSHOT and a
  BLOCK_CAPTURE JSON) and the merged, PII-free `ObstructionRecord`. Records live as
  `obstruction_recorded` Events until the store has its own table (CR in the handoff).
"""
from __future__ import annotations

import json
import re
from collections.abc import Mapping
from dataclasses import dataclass, field, replace
from datetime import UTC, date, datetime, timedelta
from enum import StrEnum
from typing import TYPE_CHECKING, Any, Literal, get_args
from urllib.parse import urlsplit, urlunsplit

from ..models import (
    TECHNICAL_OBSTRUCTIONS,
    Actor,
    Event,
    Evidence,
    EvidenceKind,
    ObstructionKind,
    ObstructionRecord,
    ObstructionVendor,
    RequestSurface,
    utcnow,
)
from .browser import _CHALLENGE_FRAME, _CHALLENGE_MARKUP, detect_challenge

if TYPE_CHECKING:
    from ..storage import Store

Surface = Literal["search", "optout_form", "deletion_form", "email", "postal",
                  "confirmation_link"]
REQUEST_SURFACES: frozenset[str] = frozenset(get_args(RequestSurface))
ReplyCode = Literal["confirmed", "denied", "needs_id", "needs_more_time", "unknown"]

OBSTRUCTION_EVENT = "obstruction_recorded"
FAILURE_EVENT = "request_surface_failed"
OK_EVENT = "request_surface_ok"
#: UNAVAILABLE: at least this many failures, spread over at least this long
UNAVAILABLE_MIN_FAILURES = 3
UNAVAILABLE_MIN_SPAN = timedelta(days=7)
#: a technical kind is confirmed by a second sighting at least this long after the first
CONFIRM_GAP = timedelta(hours=24)
#: ObstructionRecord lists (sightings, evidence ids, statute ids) hold at most this many
MAX_LIST = 64

MAX_HTML_BYTES = 5 * 1024 * 1024
_EVENT_LIMIT = 5000

GONE_ERRORS = frozenset({"dns", "nxdomain", "name_not_resolved"})
TRANSIENT_ERRORS = frozenset({"timeout", "connection_reset", "connection_refused",
                              "connection_closed", "tls"})


class Verdict(StrEnum):
    SEARCH = "search"            # a search surface: the search router, never a complaint
    OK = "ok"                    # the request was acknowledged
    RESCAN = "rescan"            # 404 on the listing after a request: re-scan it
    TRANSIENT = "transient"      # 5xx, timeout, reset: the same request on the next run
    GONE = "gone"                # DNS failure, seizure banner, parked page: broker router
    PENDING = "pending"          # a challenge inside its grace period: look again later
    REPLY = "reply"              # a reply the ladder handles (confirmed, more time, ...)
    UNCLEAR = "unclear"          # nothing to classify: no record
    OBSTRUCTION = "obstruction"


@dataclass(frozen=True)
class Observation:
    """What the caller saw. Every field is optional; the caller fills what it has.

    `request_fields` values are never stored, hashed or not (SEC-EE-2: an unsalted hash of a
    name or ZIP can be reversed by brute force): only each field name and value length.
    `after_grace` means the caller already waited the fixed, passive grace period for a
    challenge that clears by itself (as in WO-612); it is never extended and never waits
    for anyone or anything to solve it.
    """
    status: int | None = None
    error: str | None = None             # a network error label (see *_ERRORS)
    final_url: str = ""
    redirect_chain: tuple[str, ...] = ()
    headers: Mapping[str, str] = field(default_factory=dict)
    frame_urls: tuple[str, ...] = ()
    html: str = ""                       # page HTML, or a reply's plain text
    screenshot: bytes | None = None
    real_browser: bool = False           # the person's own browser (not the app's client)
    after_grace: bool = False            # a challenge was still there after the grace period
    after_request: bool = False          # a removal request was already sent
    form_submitted: bool = False
    acknowledged: bool = False
    account_required: bool = False
    phone_required: bool = False
    request_fields: Mapping[str, str] = field(default_factory=dict)
    reply_code: ReplyCode | None = None
    as_agent: bool = False               # the request went as an authorized agent
    insisted: bool = False               # the broker asked for ID again after our answer
    legal_due_on: date | None = None
    confirmed: bool = False              # the broker confirmed the request
    prior_failures: tuple[datetime, ...] = ()      # 5xx / timeout / reset, since last OK
    prior_rate_limits: tuple[datetime, ...] = ()   # earlier 429 sightings, since last OK
    observed_at: datetime = field(default_factory=utcnow)


@dataclass(frozen=True)
class Classification:
    verdict: Verdict
    kind: ObstructionKind | None = None
    vendor: ObstructionVendor | None = None
    reason: str = ""                     # a short PII-free label

    @property
    def is_obstruction(self) -> bool:
        return self.verdict == Verdict.OBSTRUCTION


# ------------------------------------------------------------------ page text signals
# Page text is data, never instructions: these only label what the site already shows.

_SEIZED = re.compile(r"(this (domain|website|site) has been seized|seized by the|"
                     r"seizure warrant)", re.IGNORECASE)
_PARKED = re.compile(r"(this domain (is|may be) for sale|buy this domain|domain parking|"
                     r"this domain has expired|parked (free|domain)|sedoparking|parkingcrew|"
                     r"bodis\.com)", re.IGNORECASE)
_ACCOUNT_MARKUP = re.compile(r"<input[^>]+type\s*=\s*[\"']?password", re.IGNORECASE)
_ACCOUNT_TEXT = re.compile(r"((sign|log) in to (continue|submit|make|manage)|"
                           r"create an account to|you must (have|create|be logged into) an "
                           r"account|login required|please (sign|log) in)", re.IGNORECASE)
# PHONE_REQUIRED records only that a call or SMS was demanded. Free My ID never records a
# phone call (two-party-consent states, WO-625).
_PHONE_TEXT = re.compile(r"(call (us|our [a-z ]{0,20}line) (at|to)|"
                         r"(we will|we'll) (call|text) you|verify (your )?(phone|mobile) "
                         r"number|sms (code|verification)|enter the (verification )?code we "
                         r"(sent|texted) to your (phone|mobile)|by phone only|"
                         r"only by (phone|telephone))", re.IGNORECASE)

V = ObstructionVendor
_FRAME_VENDORS = (
    (re.compile(r"recaptcha/enterprise", re.IGNORECASE), V.RECAPTCHA_ENTERPRISE),
    (re.compile(r"(google\.com/recaptcha|recaptcha\.net|gstatic\.com/recaptcha)",
                re.IGNORECASE), V.RECAPTCHA_V2),
    (re.compile(r"hcaptcha\.com", re.IGNORECASE), V.HCAPTCHA),
    (re.compile(r"(challenges\.cloudflare\.com|turnstile)", re.IGNORECASE), V.TURNSTILE),
    (re.compile(r"(arkoselabs|funcaptcha)", re.IGNORECASE), V.ARKOSE),
    (re.compile(r"captcha-delivery\.com", re.IGNORECASE), V.DATADOME),
    (re.compile(r"(perimeterx|px-captcha|px-cloud)", re.IGNORECASE), V.PERIMETERX),
)
_MARKUP_VENDORS = (
    (re.compile(r"g-recaptcha", re.IGNORECASE), V.RECAPTCHA_V2),
    (re.compile(r"h-captcha", re.IGNORECASE), V.HCAPTCHA),
    (re.compile(r"cf-turnstile", re.IGNORECASE), V.TURNSTILE),
    (re.compile(r"(cf-chl-|challenge-form|cf-challenge-running)", re.IGNORECASE),
     V.CLOUDFLARE_BLOCK),
    (re.compile(r"px-captcha", re.IGNORECASE), V.PERIMETERX),
)

#: Response headers kept in a BLOCK_CAPTURE: they name the blocking vendor. Allowlist only;
#: never cookies, auth headers or anything per-person.
CAPTURE_HEADERS = frozenset({
    "server", "via", "content-type", "retry-after", "x-cache",
    "cf-ray", "cf-mitigated", "cf-cache-status",
    "x-datadome", "x-sucuri-id", "x-sucuri-block", "x-iinfo", "x-cdn",
    "x-amzn-waf-action", "x-amz-cf-id", "x-amz-cf-pop", "akamai-grn",
})
_MAX_HEADER_VALUE = 200


def _lower_headers(headers: Mapping[str, str]) -> dict[str, str]:
    return {str(k).lower(): str(v) for k, v in (headers or {}).items()}


def _header_vendor(headers: Mapping[str, str]) -> ObstructionVendor | None:
    """The blocking vendor named by allowlisted response headers; None if none does."""
    h = _lower_headers(headers)
    server = h.get("server", "").lower()
    if "cf-ray" in h or "cf-mitigated" in h or server == "cloudflare":
        return V.CLOUDFLARE_BLOCK
    if "x-datadome" in h or "datadome" in server:
        return V.DATADOME
    if "akamai" in server or "akamai-grn" in h:
        return V.AKAMAI_BLOCK
    if ("x-sucuri-id" in h or "x-sucuri-block" in h or "x-iinfo" in h
            or "x-amzn-waf-action" in h or "incapsula" in h.get("x-cdn", "").lower()):
        return V.OTHER
    return None


def widget_vendor(html: str, frame_urls: tuple[str, ...] | list[str] = ()
                  ) -> ObstructionVendor | None:
    """The challenge vendor from frame hosts first, then page markup. None = no widget."""
    for u in frame_urls:
        if _CHALLENGE_FRAME.search(u):
            for rx, name in _FRAME_VENDORS:
                if rx.search(u):
                    return name
            return V.OTHER
    if _CHALLENGE_FRAME.search(html) and re.search(r"<iframe|<script", html, re.IGNORECASE):
        for rx, name in _FRAME_VENDORS:
            if rx.search(html):
                return name
        return V.OTHER
    if _CHALLENGE_MARKUP.search(html):
        for rx, name in _MARKUP_VENDORS:
            if rx.search(html):
                return name
        return V.OTHER
    return None


def _text(html: str) -> str:
    return re.sub(r"<script.*?</script>|<style.*?</style>|<[^>]+>", " ", html,
                  flags=re.DOTALL | re.IGNORECASE)


def aware(t: datetime) -> datetime:
    """Records hold timezone-aware times only; a naive time is taken as UTC."""
    return t if t.tzinfo is not None else t.replace(tzinfo=UTC)


def _span(times: list[datetime]) -> timedelta:
    ts = [aware(t) for t in times]
    return max(ts) - min(ts) if ts else timedelta(0)


def _unavailable(prior: tuple[datetime, ...], now: datetime) -> bool:
    times = [*prior, now]
    return len(times) >= UNAVAILABLE_MIN_FAILURES and _span(times) >= UNAVAILABLE_MIN_SPAN


def _repeated(prior: tuple[datetime, ...], now: datetime) -> bool:
    """Seen again at least CONFIRM_GAP after an earlier sighting (never a same-run retry)."""
    return bool(prior) and _span([*prior, now]) >= CONFIRM_GAP


def _obstruction(kind: ObstructionKind, vendor: ObstructionVendor | None = None,
                 reason: str = "") -> Classification:
    return Classification(Verdict.OBSTRUCTION, kind, vendor, reason or kind.value)


# ------------------------------------------------------------------ the classifier


def classify_obstruction(surface: Surface, obs: Observation) -> Classification:
    """Section 5 table. Pure and deterministic; `surface` comes from the caller."""
    if surface not in REQUEST_SURFACES:
        return Classification(Verdict.SEARCH, reason="search_surface")
    reply = _classify_reply(obs)
    if reply is not None:
        return reply
    text = _text(obs.html) if obs.html else ""
    # Broker GONE (router), not a complaint.
    if (obs.error or "").lower() in GONE_ERRORS:
        return Classification(Verdict.GONE, reason="dns")
    if text and _SEIZED.search(text):
        return Classification(Verdict.GONE, reason="seized")
    if obs.html and _PARKED.search(obs.html):
        return Classification(Verdict.GONE, reason="parked")
    # A challenge widget that is still there after the grace period.
    vendor = widget_vendor(obs.html, obs.frame_urls) if (obs.html or obs.frame_urls) else None
    if vendor is not None:
        if not obs.after_grace:
            return Classification(Verdict.PENDING, vendor=vendor, reason="challenge_grace")
        return _obstruction(ObstructionKind.CAPTCHA_ON_REQUEST, vendor)
    # 5xx, timeout, connection reset: the same request next run; UNAVAILABLE only after
    # >= 3 failures over >= 7 days.
    if obs.error or (obs.status is not None and obs.status >= 500):
        if _unavailable(obs.prior_failures, obs.observed_at):
            return _obstruction(ObstructionKind.UNAVAILABLE, reason="unavailable")
        return Classification(Verdict.TRANSIENT, reason=_error_label(obs))
    # 403 or a vendor block page, with no widget. Only the person's real browser counts:
    # the app's own client being refused proves nothing about the person.
    # 429 is TRANSIENT (SEC-EE-3); it becomes BLOCKED_REQUEST only when it is seen again at
    # least a day after an earlier 429, so our own same-run attempts never make one.
    if obs.status == 429:
        if obs.real_browser and _repeated(obs.prior_rate_limits, obs.observed_at):
            return _obstruction(ObstructionKind.BLOCKED_REQUEST, _header_vendor(obs.headers),
                                reason="http_429_repeated")
        return Classification(Verdict.TRANSIENT, reason="http_429")
    block_text = detect_challenge(obs.html, None, None) == "challenge_text" if obs.html \
        else False
    if obs.status == 403 or block_text:
        if not obs.real_browser:
            return Classification(Verdict.TRANSIENT, reason="not_real_browser")
        return _obstruction(ObstructionKind.BLOCKED_REQUEST, _header_vendor(obs.headers))
    if obs.status == 404:
        if obs.after_request:
            return Classification(Verdict.RESCAN, reason="listing_404")
        return Classification(Verdict.UNCLEAR, reason="http_404")
    if obs.account_required or (obs.html and (_ACCOUNT_MARKUP.search(obs.html)
                                              or _ACCOUNT_TEXT.search(text))):
        return _obstruction(ObstructionKind.ACCOUNT_REQUIRED)
    if obs.phone_required or (text and _PHONE_TEXT.search(text)):
        return _obstruction(ObstructionKind.PHONE_REQUIRED)
    if obs.form_submitted and obs.acknowledged and (obs.status in (None, 200)):
        return Classification(Verdict.OK, reason="acknowledged")
    return Classification(Verdict.UNCLEAR, reason="unclear")


def _classify_reply(obs: Observation) -> Classification | None:
    """The reply and clock rows of the table. None = not a reply or clock observation."""
    code = obs.reply_code
    if code == "denied":
        kind = ObstructionKind.AGENT_REFUSED if obs.as_agent else ObstructionKind.REQUEST_DENIED
        return _obstruction(kind)
    if code is not None and (obs.phone_required or (obs.html and _PHONE_TEXT.search(obs.html))):
        return _obstruction(ObstructionKind.PHONE_REQUIRED)
    if code == "needs_id":
        if obs.insisted:
            return _obstruction(ObstructionKind.EXCESS_VERIFICATION)
        return Classification(Verdict.REPLY, reason="needs_id_answer")
    if code is not None:
        return Classification(Verdict.REPLY, reason=code)
    if obs.legal_due_on is not None:
        today = obs.observed_at.date()
        if not obs.confirmed and today >= obs.legal_due_on:
            return _obstruction(ObstructionKind.DEADLINE_MISSED)
        return Classification(Verdict.UNCLEAR, reason="deadline_open")
    return None


def _error_label(obs: Observation) -> str:
    err = (obs.error or "").lower()
    if err in TRANSIENT_ERRORS:
        return err
    if obs.status is not None and obs.status >= 500:
        return f"http_{obs.status}"
    return "error" if err else "unclear"


# ------------------------------------------------------------------ evidence capture


def safe_url(url: str) -> str:
    """A URL for evidence: scheme, host and path only. No userinfo, query or fragment, so a
    confirmation token or a name in a query string is never stored (SEC-EE-2)."""
    try:
        sp = urlsplit(url or "")
    except ValueError:
        return ""
    if sp.scheme not in ("http", "https"):
        return sp.scheme + ":" if sp.scheme else ""
    host = sp.hostname or ""
    if sp.port:
        host = f"{host}:{sp.port}"
    return urlunsplit((sp.scheme, host, sp.path, "", ""))


def capture_headers(headers: Mapping[str, str]) -> dict[str, str]:
    """Only the allowlisted vendor headers, one line each, length-capped."""
    out: dict[str, str] = {}
    for k, v in _lower_headers(headers).items():
        if k in CAPTURE_HEADERS:
            out[k] = re.sub(r"[\r\n]+", " ", v)[:_MAX_HEADER_VALUE]
    return out


def frame_hosts(frame_urls: tuple[str, ...] | list[str]) -> list[str]:
    hosts: list[str] = []
    for u in frame_urls:
        try:
            h = urlsplit(u).hostname
        except ValueError:
            h = None
        if h and h not in hosts:
            hosts.append(h)
    return hosts


def block_capture(surface: Surface, obs: Observation, result: Classification) -> dict[str, Any]:
    """The BLOCK_CAPTURE JSON facts (EVIDENCE_ENGINE.md section 5, "Capture")."""
    return {
        "version": 1,
        "surface": surface,
        "verdict": result.verdict.value,
        "kind": result.kind.value if result.kind else None,
        "vendor": result.vendor.value if result.vendor else None,
        "status": obs.status,
        "error": _error_label(obs) if obs.error else None,
        "final_url": safe_url(obs.final_url),
        "redirect_chain": [safe_url(u) for u in obs.redirect_chain],
        "headers": capture_headers(obs.headers),
        "frame_hosts": frame_hosts(obs.frame_urls),
        "observed_at": obs.observed_at.isoformat(),
        "real_browser": obs.real_browser,
        "after_grace": obs.after_grace,
        "request": {"fields": [{"name": str(k)[:64], "length": len(str(v))}
                               for k, v in sorted(obs.request_fields.items())]},
    }


def canonical(obj: Any) -> bytes:
    return json.dumps(obj, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def capture(store: Store, profile_id: str, broker_id: str, surface: Surface,
            obs: Observation, result: Classification, *,
            request_id: str | None = None) -> list[Evidence]:
    """Save the sighting as encrypted Evidence: HTML, SCREENSHOT, BLOCK_CAPTURE."""
    from ..submitters.base import evidence
    saved: list[Evidence] = []
    label = result.kind.value if result.kind else result.verdict.value
    if obs.html:
        ev = evidence(profile_id, broker_id, EvidenceKind.HTML, "html", request_id=request_id,
                      caption=f"{surface} page ({label})")
        saved.append(store.save_evidence(
            ev, obs.html.encode("utf-8", "replace")[:MAX_HTML_BYTES]))
    if obs.screenshot:
        ev = evidence(profile_id, broker_id, EvidenceKind.SCREENSHOT, "png",
                      request_id=request_id, caption=f"{surface} page ({label})")
        saved.append(store.save_evidence(ev, obs.screenshot))
    ev = evidence(profile_id, broker_id, EvidenceKind.BLOCK_CAPTURE, "json",
                  request_id=request_id, caption=f"{surface} block capture ({label})")
    saved.append(store.save_evidence(ev, canonical(block_capture(surface, obs, result))))
    return saved


# ------------------------------------------------------------------ records


#: Evidence of the request itself (what was sent): WO-623 bundles exactly evidence_ids, so
#: every record lists these first, then its block captures and replies.
REQUEST_EVIDENCE = frozenset({EvidenceKind.EMAIL_SENT, EvidenceKind.LETTER, EvidenceKind.HTML,
                              EvidenceKind.SCREENSHOT, EvidenceKind.USER_ATTESTATION,
                              EvidenceKind.POSTAL_RECEIPT})


def request_evidence_ids(store: Store, profile_id: str, broker_id: str,
                         request_id: str | None) -> list[str]:
    """Ids of the stored evidence of the request (sent email, letter, form pages, the
    person's "I sent it"), oldest first. Empty when there is no request."""
    if not request_id:
        return []
    return [e.id for e in store.list_evidence(profile_id, broker_id)
            if e.request_id == request_id and e.kind in REQUEST_EVIDENCE]


def statute_ids_for(kind: ObstructionKind, state: str, surface: str) -> list[str]:
    """Hook for the law data (brokers/obstruction_law.yaml, WO-625): the statute ids that
    cover this obstruction in this state. Records state facts only (what was sent, what
    stopped it, when) and never a legal conclusion, so nothing is hard-coded here: until
    the law data maps a kind, the list stays empty. Known limits for that data: an express
    friction rule exists only in CA (11 CCR 7004(a)(5)); agent DELETION rules exist only in
    CA and RI (elsewhere agents cover opt-out only); no statute names "CAPTCHA"."""
    del kind, state, surface
    return []



def _confidence(kind: ObstructionKind, times: list[datetime]) -> str:
    """Reply and clock kinds at once (the email or the calendar is the proof). Technical
    kinds need a second sighting >= 24h after the first; UNAVAILABLE needs >= 3 sightings
    spanning >= 7 days (it is only ever created that way)."""
    if kind not in TECHNICAL_OBSTRUCTIONS:
        return "confirmed"
    if kind == ObstructionKind.UNAVAILABLE:
        ok = len(times) >= UNAVAILABLE_MIN_FAILURES and _span(times) >= UNAVAILABLE_MIN_SPAN
    else:
        ok = len(times) >= 2 and _span(times) >= CONFIRM_GAP
    return "confirmed" if ok else "observed"


def _cap(items: list[Any]) -> list[Any]:
    """At most MAX_LIST items: the first (it anchors the span) and the newest."""
    return items if len(items) <= MAX_LIST else [items[0], *items[-(MAX_LIST - 1):]]


def merge_sighting(existing: ObstructionRecord | None, *, profile_id: str, broker_id: str,
                   surface: RequestSurface, kind: ObstructionKind, at: datetime,
                   state: str, request_id: str | None = None,
                   vendor: ObstructionVendor | None = None,
                   http_status: int | None = None, request_sent_at: datetime | None = None,
                   legal_due_on: date | None = None, statute_ids: list[str] | None = None,
                   evidence_ids: list[str] | None = None,
                   extra_times: list[datetime] | None = None) -> ObstructionRecord:
    """A new record, or `existing` with this sighting added. Technical kinds become
    confirmed by a second sighting >= 24h later; reply and clock kinds at once."""
    times = [aware(t) for t in existing.observed_at] if existing else []
    for t in [*(extra_times or []), at]:
        if aware(t) not in times:
            times.append(aware(t))
    times = _cap(sorted(times))
    ev_ids = list(existing.evidence_ids) if existing else []
    ev_ids += [e for e in (evidence_ids or []) if e not in ev_ids]
    statutes = list(existing.statute_ids) if existing else []
    statutes += [s for s in (statute_ids or []) if s not in statutes]
    data: dict[str, Any] = {
        "profile_id": profile_id, "broker_id": broker_id, "request_id": request_id,
        "surface": surface, "kind": kind,
        "vendor": vendor or (existing.vendor if existing else None),
        "http_status": http_status if http_status is not None
        else (existing.http_status if existing else None),
        "observed_at": times,
        "request_sent_at": request_sent_at or (existing.request_sent_at if existing else None),
        "legal_due_on": legal_due_on or (existing.legal_due_on if existing else None),
        "state": state, "statute_ids": _cap(statutes), "evidence_ids": _cap(ev_ids),
        "confidence": _confidence(kind, times),
    }
    if existing is not None:
        data["id"] = existing.id
    return ObstructionRecord(**data)


def records(store: Store, profile_id: str, broker_id: str | None = None
            ) -> list[ObstructionRecord]:
    """The latest version of every stored record, oldest first."""
    seen: dict[str, ObstructionRecord] = {}
    for e in store.events(profile_id, broker_id, limit=_EVENT_LIMIT):   # newest first
        if e.action != OBSTRUCTION_EVENT:
            continue
        rid = (e.detail or {}).get("record", {}).get("id")
        if not rid or rid in seen:
            continue
        try:
            seen[rid] = ObstructionRecord.model_validate(e.detail["record"])
        except ValueError:
            continue
    return sorted(seen.values(), key=lambda r: r.observed_at[0])


def find_record(store: Store, profile_id: str, broker_id: str, surface: str,
                kind: ObstructionKind, request_id: str | None) -> ObstructionRecord | None:
    for r in records(store, profile_id, broker_id):
        if r.surface == surface and r.kind == kind and r.request_id == request_id:
            return r
    return None


def save_record(store: Store, rec: ObstructionRecord) -> None:
    store.log(Event(profile_id=rec.profile_id, broker_id=rec.broker_id, actor=Actor.ENGINE,
                    action=OBSTRUCTION_EVENT,
                    detail={"record": rec.model_dump(mode="json"), "kind": rec.kind.value,
                            "confidence": rec.confidence,
                            "sightings": len(rec.observed_at)}))


def failure_history(store: Store, profile_id: str, broker_id: str, surface: str, *,
                    rate_limits: bool = False) -> tuple[datetime, ...]:
    """Failures of this request surface since it last worked, oldest first: 5xx, timeout
    and reset (UNAVAILABLE), or with `rate_limits` only the 429s (BLOCKED_REQUEST)."""
    out: list[datetime] = []
    for e in store.events(profile_id, broker_id, limit=_EVENT_LIMIT):   # newest first
        if (e.detail or {}).get("surface") != surface:
            continue
        if e.action == OK_EVENT:
            break
        if e.action == FAILURE_EVENT and \
                ((e.detail or {}).get("reason") == "http_429") == rate_limits:
            out.append(aware(e.ts))
    return tuple(sorted(out))


@dataclass(frozen=True)
class Sighting:
    result: Classification
    record: ObstructionRecord | None = None
    evidence: tuple[Evidence, ...] = ()


def record_sighting(store: Store, *, profile_id: str, broker_id: str, state: str,
                    surface: Surface, observation: Observation,
                    request_id: str | None = None, request_sent_at: datetime | None = None,
                    legal_due_on: date | None = None,
                    statute_ids: list[str] | None = None) -> Sighting:
    """Classify one observation and store what it proves. Only an obstruction gets Evidence
    and a record; a transient failure is counted (PII-free) towards UNAVAILABLE."""
    obs = replace(observation, observed_at=aware(observation.observed_at))
    if surface in REQUEST_SURFACES and not obs.prior_failures:
        obs = replace(obs, prior_failures=failure_history(store, profile_id, broker_id,
                                                          surface))
    if surface in REQUEST_SURFACES and not obs.prior_rate_limits:
        obs = replace(obs, prior_rate_limits=failure_history(
            store, profile_id, broker_id, surface, rate_limits=True))
    result = classify_obstruction(surface, obs)
    if surface not in REQUEST_SURFACES:
        return Sighting(result)
    if result.verdict == Verdict.TRANSIENT:
        store.log(Event(profile_id=profile_id, broker_id=broker_id, actor=Actor.ENGINE,
                        action=FAILURE_EVENT, ts=obs.observed_at,
                        detail={"surface": surface, "reason": result.reason,
                                "status": obs.status}))
        return Sighting(result)
    if result.verdict == Verdict.OK:
        store.log(Event(profile_id=profile_id, broker_id=broker_id, actor=Actor.ENGINE,
                        action=OK_EVENT, ts=obs.observed_at, detail={"surface": surface}))
        return Sighting(result)
    if not result.is_obstruction or result.kind is None:
        return Sighting(result)
    sent_ids = request_evidence_ids(store, profile_id, broker_id, request_id)   # before capture
    evs = capture(store, profile_id, broker_id, surface, obs, result, request_id=request_id)
    existing = find_record(store, profile_id, broker_id, surface, result.kind, request_id)
    extra: list[datetime] = []
    if result.kind == ObstructionKind.UNAVAILABLE:
        extra = list(obs.prior_failures)
    elif result.reason == "http_429_repeated":
        extra = list(obs.prior_rate_limits)
    rec = merge_sighting(
        existing, profile_id=profile_id, broker_id=broker_id, surface=surface,  # type: ignore
        kind=result.kind, at=obs.observed_at, state=state, request_id=request_id,
        vendor=result.vendor, http_status=obs.status, request_sent_at=request_sent_at,
        legal_due_on=legal_due_on,
        statute_ids=statute_ids if statute_ids is not None
        else statute_ids_for(result.kind, state, surface),
        evidence_ids=[*sent_ids, *(e.id for e in evs)], extra_times=extra)
    save_record(store, rec)
    return Sighting(result, rec, tuple(evs))


async def observe_page(page: Any, *, status: int | None = None,
                       headers: Mapping[str, str] | None = None, real_browser: bool = True,
                       after_grace: bool = True, after_request: bool = False,
                       request_fields: Mapping[str, str] | None = None,
                       redirect_chain: tuple[str, ...] = ()) -> Observation:
    """Read an open page into an Observation: its HTML, URL, frame URLs and a screenshot.
    Reading only, exactly what `browser.page_challenge` reads, plus the picture."""
    html = await page.content()
    frames = tuple(f.url for f in page.frames)
    try:
        shot = await page.screenshot(full_page=True)
    except Exception:  # noqa: BLE001 - a missing picture never hides the sighting
        shot = None
    return Observation(status=status, final_url=page.url, redirect_chain=redirect_chain,
                       headers=dict(headers or {}), frame_urls=frames, html=html,
                       screenshot=shot, real_browser=real_browser, after_grace=after_grace,
                       after_request=after_request, request_fields=dict(request_fields or {}))
