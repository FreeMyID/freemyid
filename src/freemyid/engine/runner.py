"""The removal loop (interfaces.py entry point `run`). PLAN_V1 D1-D4.

For each consenting profile (the consent gate is re-checked here):
  0. CA resident -> California DROP GOVERNMENT_PORTAL to-do first (D3).
  For each enabled broker, highest priority first, one at a time:
  1. load BrokerStatus; with only_due skip brokers whose next_check_at is in the future
     (an IMAP confirmation check still runs for submitted ones: it is cheap);
  2. compute the tier (tiers.tier_for) and store it on the status;
  3. scan if the broker is scannable (verified search spec), else treat it as "blind":
     never-contacted brokers count as FOUND so a request can go out;
  4. submit if state.should_submit and not scan_only. covered_by brokers go through the
     parent once; dry runs never send or submit (email -> DRAFT, automatic -> logged only);
  5. IMAP: confirmation links on confirmation_domains only, clicked in the allowlisted
     browser (never in dry runs);
  6. escalation ladder (state.next_escalation): resubmit, follow-up letter, legal demand
     (always queued for approval), COMPLAINT to-do with AG/CPPA links;
  7. next_check_at.
One broker's failure never stops the run. Events hold ids/enums/counts only.
At the end: ONE PII-free notification if anything needs the person (D4).
"""
from __future__ import annotations

import asyncio
import logging
from collections import Counter
from dataclasses import dataclass, field
from datetime import UTC, date, datetime, timedelta
from typing import TYPE_CHECKING, Any

from .. import config as cfgmod
from ..consent import consent_ok
from ..interfaces import RunContext
from ..models import (
    Actor,
    Broker,
    ConsentBasis,
    Event,
    EvidenceKind,
    Listing,
    ListingState,
    MatchLevel,
    Method,
    ObstructionKind,
    Profile,
    Registry,
    Request,
    RequestKind,
    RequestStatus,
    StateLaw,
    SubmitOutcome,
    Tier,
    Todo,
    TodoKind,
    utcnow,
)
from ..models import ListingState as S
from ..state import (
    Escalation,
    EscalationDecision,
    after_scan,
    can_transition,
    mark_submitted,
    next_check_at,
    next_escalation,
    should_submit,
    transition,
)
from ..submitters import assisted
from ..submitters import base as sbase
from ..submitters.email import NOT_SENT
from . import handoff as hmod
from . import matcher, plugins, tiers
from . import obstruction as obmod
from .mail import DATE_SLACK, ReplyScan, asks_for_id, classify_reply, reports_suppression
from .outbox import OutboxError, dev_fixture_base

if TYPE_CHECKING:
    from ..storage import Store
    from .browser import BrowserManager

log = logging.getLogger(__name__)

#: BL-IN-10: the statutory response window (days from the first request) and the one
#: extension a broker may claim, used when no verified state-law figure is available.
LEGAL_WINDOW_DAYS = 45
LEGAL_EXTENSION_DAYS = 45
#: A stated deadline shorter than the standard state-law window (calendar days).
SHORT_DEADLINE_DAYS = 15
EXTENSION_EVENT = "broker_extension"
_EPOCH = datetime.min.replace(tzinfo=UTC)
_SUBMITTED_STATES = (S.SUBMITTED, S.AWAITING_VERIFICATION, S.CONFIRMED)
ID_REQUEST_REASON = "id_requested"
CPPA_COMPLAINT_URL = "https://cppa.ca.gov/webapplications/complaint"
AG_DIRECTORY_URL = "https://www.usa.gov/state-attorney-general"
#: WO-622: confirmed obstructions that make the COMPLAINT rung due at once. A denial goes
#: to the legal-demand rung first; DEADLINE_MISSED follows the existing ladder window.
COMPLAINT_NOW = frozenset(ObstructionKind) - {
    ObstructionKind.REQUEST_DENIED, ObstructionKind.AGENT_REFUSED,
    ObstructionKind.DEADLINE_MISSED}
DENIALS = frozenset({ObstructionKind.REQUEST_DENIED, ObstructionKind.AGENT_REFUSED})
_LEGAL_DEMAND_LEVEL = 3          # escalation_level once the legal demand rung is done
_COMPLAINT_LEVEL = 4
_SURFACE_OF: dict[Method, str] = {Method.EMAIL: "email", Method.WEB_FORM: "optout_form",
                                  Method.POSTAL: "postal"}


@dataclass(frozen=True)
class RequestDeadline:
    """Calendar due day of one sent removal request. `due_on` is None if it was never sent."""

    overdue: bool
    due_on: date | None


def _calendar_date(moment: datetime) -> date:
    """Date fields of `moment`. The clock and any DST offset are ignored."""
    return moment.date()


def request_deadline(
    sent_at: datetime | None,
    now: datetime,
    *,
    shorter_deadline: bool = False,
    extension_days: int = 0,
) -> RequestDeadline:
    """When a sent removal request is overdue.

    A standard state-law request is due 45 calendar days after the send date. A stated
    shorter deadline is due in 15. Days the broker claimed as an extension are added.
    Nothing sent is never overdue. Leap days and DST changes do not move the due day,
    because the count is dates, not elapsed hours.
    """
    if sent_at is None:
        return RequestDeadline(False, None)
    extra = max(0, extension_days)
    base = SHORT_DEADLINE_DAYS if shorter_deadline else LEGAL_WINDOW_DAYS
    due_on = _calendar_date(sent_at) + timedelta(days=base + extra)
    return RequestDeadline(_calendar_date(now) >= due_on, due_on)


#: WO-602: plain words for the run summary (no state names). FOUND is split in two below.
_PLAIN: dict[ListingState, str] = {
    S.FOUND: "found on the site",
    S.REAPPEARED: "listed again",
    S.NEEDS_HUMAN: "need you",
    S.SUBMITTED: "request sent",
    S.AWAITING_VERIFICATION: "waiting for a confirmation email",
    S.CONFIRMED: "site confirmed the request",
    S.REMOVED: "removed",
    S.NOT_FOUND: "not on the site when we looked",
    S.UNKNOWN: "not checked yet",
    S.ERROR: "could not be checked (will retry)",
}
PRESUMED_WORDS = "not checked, we will ask anyway"
NO_SEARCH_LINE = "No site could be searched automatically; requests will still be sent."
#: WO-609: more open "send it yourself" letters than this (no removal mailbox) -> the run
#: summary leads with MAILBOX_LINE and the end-of-run notice names that one next step
MAILBOX_HINT_MIN = 10
MAILBOX_LINE = ("Add a removal mailbox: then Free My ID can send the {n} letters for you, "
                "instead of you sending each one yourself.")
#: WO-609: up to this many open items the end-of-run notice keeps its friendly line
SMALL_NOTICE_MAX = 10


def presumed_listed(store: Store, st: Any) -> bool:
    """WO-602: FOUND only because the site was never searched (a blind broker presumed to
    hold data so a request can go out), not because a matching listing was seen. A FOUND
    status with a still-shown CONFIRMED listing stored is a real "found on the site"."""
    if st.state != S.FOUND:
        return False
    return not any(li.gone_since is None and li.match_level == MatchLevel.CONFIRMED
                   for li in store.list_listings(st.profile_id, st.broker_id))


@dataclass
class RunReport:
    per_profile: dict[str, dict[ListingState, int]] = field(default_factory=dict)
    needs_human: int = 0
    errors: int = 0
    tiers: dict[str, dict[Tier, int]] = field(default_factory=dict)
    skipped_not_due: int = 0
    queued_emails: int = 0
    drafted_emails: int = 0
    submitted: int = 0
    open_todos: int = 0
    skipped_profiles: int = 0
    labels: dict[str, str] = field(default_factory=dict)
    dry_run: bool = False
    #: WO-602, per profile: FOUND sites that were never searched (included in per_profile's
    #: FOUND count), sites searched this run, and sites that could not be searched this run
    presumed: dict[str, int] = field(default_factory=dict)
    searched: dict[str, int] = field(default_factory=dict)
    blind: dict[str, int] = field(default_factory=dict)
    #: WO-609: "send it yourself" letters made this run (no removal mailbox; dry or real).
    #: Not in drafted_emails, which counts dry-run copies of emails Free My ID would send.
    drafted_letters: int = 0
    #: WO-609: open "send it yourself" letters for people with no removal mailbox (set at
    #: the end of the run); above MAILBOX_HINT_MIN the summary leads with MAILBOX_LINE
    letters_need_mailbox: int = 0

    def _profile_parts(self, pid: str, counts: dict[ListingState, int]) -> list[str]:
        presumed = min(self.presumed.get(pid, 0), counts.get(S.FOUND, 0))
        parts: list[str] = []
        for state, words in _PLAIN.items():
            n = counts.get(state, 0) - (presumed if state == S.FOUND else 0)
            if n > 0:
                parts.append(f"{words}: {n}")
            if state == S.FOUND and presumed:
                parts.append(f"{PRESUMED_WORDS}: {presumed}")
        return parts

    def summary_lines(self) -> list[str]:
        """PII-free (profile labels like 'Mom' are user-chosen display names). Plain words,
        no state names; never-searched sites are not called "found" (WO-602)."""
        out = ["Dry run: nothing was sent or submitted." if self.dry_run else "Run finished."]
        if self.letters_need_mailbox > MAILBOX_HINT_MIN:
            out.insert(0, MAILBOX_LINE.format(n=self.letters_need_mailbox))
        if sum(self.blind.values()) and not sum(self.searched.values()):
            out.append(NO_SEARCH_LINE)
        for pid, counts in self.per_profile.items():
            label = self.labels.get(pid, pid[:8])
            parts = ", ".join(self._profile_parts(pid, counts))
            tc = self.tiers.get(pid, {})
            tparts = ", ".join(f"{t.value}: {n}" for t, n in sorted(tc.items()))
            out.append(f"{label}: {parts or 'nothing to do'}")
            if tparts:
                out.append(f"  how: {tparts}")
        if self.skipped_profiles:
            out.append(f"{self.skipped_profiles} profile(s) skipped (consent check).")
        if self.skipped_not_due:
            out.append(f"{self.skipped_not_due} site(s) not due for a check yet.")
        if self.submitted:
            out.append(f"{self.submitted} removal request(s) sent.")
        if self.queued_emails:
            out.append(f"{self.queued_emails} email(s) waiting for your approval.")
        if self.drafted_emails:
            out.append(f"{self.drafted_emails} email(s) drafted (dry run, not sent).")
        if self.drafted_letters:
            out.append(f"{self.drafted_letters} letter(s) written for you to send yourself.")
        if self.open_todos:
            out.append(f"{self.open_todos} thing(s) need you. Open the dashboard to see them.")
        if self.errors:
            out.append(f"{self.errors} site(s) had errors; they will be retried next run.")
        return out


class NullNotifier:
    def notify(self, title: str, body: str, url: str | None = None) -> None:
        return None


# --------------------------------------------------------------------------- entry point


def run(store: Store, registry: Registry, profiles: list[Profile], *, scan_only: bool,
        dry_run: bool, interactive: bool = True, broker_ids: list[str] | None = None,
        only_due: bool = False, scheduled: bool | None = None, mailer: Any = None,
        notifier: Any = None, browser: BrowserManager | None = None,
        state_laws: dict[str, StateLaw] | None = None, now: datetime | None = None,
        cfg: cfgmod.Config | None = None) -> RunReport:
    """Run the loop. `scheduled=True` == quiet, headless, non-blocking, only_due.
    A dry run's notices are titled "Practice run: ..." (WO-609)."""
    if scheduled:
        interactive, only_due = False, True
    r = Runner(store, registry, scan_only=scan_only, dry_run=dry_run, interactive=interactive,
               broker_ids=broker_ids, only_due=only_due, mailer=mailer, notifier=notifier,
               browser=browser, state_laws=state_laws, now=now, cfg=cfg,
               practice_notices=dry_run)
    return asyncio.run(r.run(profiles))


def merge_listings(store: Store, profile: Profile, broker: Broker, found: list[Listing],
                   now: datetime) -> list[Listing]:
    """Save a clean search's listings. Keeps ids/first_seen and the user's REVIEW_MATCH
    answers across re-scans; listings no longer shown get `gone_since`. Returns the
    non-NO_MATCH listings. Shared by the runner scan and the exposure scan."""
    old = {li.url: li for li in store.list_listings(profile.id, broker.id)}
    out: list[Listing] = []
    seen = set()
    for li in found:
        prev = old.get(li.url)
        if prev is not None:
            upd: dict[str, Any] = {"id": prev.id, "first_seen": prev.first_seen,
                                   "gone_since": None}
            if "user_confirmed" in prev.match_reasons:
                upd.update(match_level=MatchLevel.CONFIRMED,
                           match_reasons=sorted({*li.match_reasons, "user_confirmed"}))
            elif "user_rejected" in prev.match_reasons:
                upd.update(match_level=MatchLevel.NO_MATCH, match_reasons=["user_rejected"])
            li = li.model_copy(update=upd)
        seen.add(li.url)
        store.save_listing(li)
        if li.match_level != MatchLevel.NO_MATCH:
            out.append(li)
    for url, prev in old.items():
        if url not in seen and prev.gone_since is None:
            store.save_listing(prev.model_copy(update={"gone_since": now}))
    return out


def keep_unchecked(store: Store, profile: Profile, broker: Broker,
                   found: list[Listing]) -> list[Listing]:
    """`found` plus the stored, still-shown listings it lacks. Use when an extra search page
    (old address / previous name) could not be read: a listing seen only on that page is
    unknown now, not gone, so merge_listings must not stamp it `gone_since`."""
    have = {li.url for li in found}
    # SEC-104: kept listings are re-scored with the current rules (never raised)
    return [*found, *(matcher.rescore(profile, li)
                      for li in store.list_listings(profile.id, broker.id)
                      if li.gone_since is None and li.url not in have)]


def answered_request(store: Store, profile_id: str, broker_id: str,
                     at: datetime | None) -> Request | None:
    """The request a broker message (or confirmation page) dated `at` answers: the latest
    real (not dry-run) SENT request sent at or before `at`; the latest one if `at` is None."""
    sent = [r for r in store.list_requests(profile_id, broker_id, status=RequestStatus.SENT)
            if r.sent_at is not None and not r.dry_run]
    if at is not None:
        ref = at if at.tzinfo else at.replace(tzinfo=UTC)
        sent = [r for r in sent if r.sent_at is not None and r.sent_at <= ref + DATE_SLACK]
    return max(sent, key=lambda r: r.sent_at or _EPOCH, default=None)


def save_replies(store: Store, profile_id: str, broker_id: str,
                 replies: list[tuple[datetime | None, bytes]], now: datetime) -> int:
    """Proof vault: each matched broker reply as encrypted EMAIL_RECEIVED evidence, tied to
    the request it answers. The same message is saved once (by content hash). Returns how
    many were new."""
    import hashlib
    have = {e.sha256 for e in store.list_evidence(profile_id, broker_id)
            if e.kind == EvidenceKind.EMAIL_RECEIVED}
    n = 0
    for when, raw in replies:
        if hashlib.sha256(raw).hexdigest() in have:
            continue
        req = answered_request(store, profile_id, broker_id, when or now)
        ev = sbase.evidence(profile_id, broker_id, EvidenceKind.EMAIL_RECEIVED, "eml",
                            request_id=req.id if req else None, caption="reply from the site")
        saved = store.save_evidence(ev, raw)
        have.add(saved.sha256)
        n += 1
    return n


def rescore_stored(store: Store, profile: Profile, broker: Broker, now: datetime) -> int:
    """SEC-104: re-score this broker's stored listings with the current matcher, so one saved
    under older, looser rules is not escalated or re-sent. Only lowers levels; the person's
    own answers are kept. If that leaves no CONFIRMED listing, the best downgraded one gets
    an 'Is this you?' to-do. Returns how many listings were lowered."""
    stored = [li for li in store.list_listings(profile.id, broker.id) if li.gone_since is None]
    lowered: list[Listing] = []
    live: list[Listing] = []
    for li in stored:
        new = matcher.rescore(profile, li, now.date())
        if new is not li:
            store.save_listing(new)
            lowered.append(new)
        live.append(new)
    if lowered:
        possible = [li for li in lowered if li.match_level == MatchLevel.POSSIBLE]
        if possible and not any(li.match_level == MatchLevel.CONFIRMED for li in live):
            review_todo(store, profile, broker, possible[0], len(possible))
    return len(lowered)


def search_variants(cfg: cfgmod.Config) -> dict[str, bool]:
    """Which extra search pages a broker search reads (config flags, off by default). The
    runner scan and the exposure scan use the same flags, so a listing found on an extra
    page is not marked gone by the other scan."""
    return {"old_addresses": bool(getattr(cfg, "exposure_old_addresses", False)),
            "previous_names": bool(getattr(cfg, "exposure_previous_names", False))}


class Runner:
    def __init__(self, store: Store, registry: Registry, *, scan_only: bool, dry_run: bool,
                 interactive: bool, broker_ids: list[str] | None, only_due: bool,
                 mailer: Any = None, notifier: Any = None,
                 browser: BrowserManager | None = None,
                 state_laws: dict[str, StateLaw] | None = None, now: datetime | None = None,
                 cfg: cfgmod.Config | None = None, practice_notices: bool = False) -> None:
        self.store, self.registry = store, registry
        #: WO-609: label every notice "Practice run: ..." (run() sets it for dry runs)
        self.practice_notices = practice_notices
        if practice_notices and notifier is not None:
            from ..notify import practice
            notifier = practice(notifier)
        self.cfg = cfg or cfgmod.load()
        self.fixture_base = dev_fixture_base()
        # defence in depth: the CLI also refuses, but never submit for real unless enabled
        self.dry_run = dry_run or scan_only or (
            not self.cfg.real_submissions_enabled and not self.fixture_base)
        self.scan_only = scan_only
        self.interactive = interactive
        self.broker_ids = set(broker_ids) if broker_ids else None
        self.only_due = only_due
        self._mailer = mailer
        self.notifier = notifier
        self._browser = browser
        self._browser_failed = False
        self._own_browser = browser is None
        self.state_laws = state_laws if state_laws is not None else self._load_laws()
        self.now = now or utcnow()
        self.report = RunReport(dry_run=self.dry_run)
        # (profile_id, target_id) -> outcome this run: sent | queued | draft | human
        self._target_outcome: dict[tuple[str, str], str] = {}

    # ------------------------------------------------------------------ services
    @staticmethod
    def _load_laws() -> dict[str, StateLaw]:
        try:
            from ..registry import load_state_laws
            return load_state_laws()
        except Exception as e:  # noqa: BLE001 - missing/invalid file: generic letters
            log.info("state laws unavailable: %s", type(e).__name__)
            return {}

    def mailer_for(self, profile: Profile) -> Any:
        if self._mailer is not None:
            return self._mailer
        from .mail import FakeMailer, SmtpImapMailer
        if self.dry_run or self.fixture_base or profile.mailbox is None:
            self._mailer = FakeMailer(inbox=self._fixture_inbox())
            return self._mailer
        from ..netpolicy import NetPolicy
        return SmtpImapMailer(NetPolicy(self.registry, [profile]))

    def _fixture_inbox(self) -> dict[str, list[bytes]]:
        if not self.fixture_base:
            return {}
        try:
            from . import _dev
            return _dev.fixture_inbox()
        except Exception:  # noqa: BLE001
            return {}

    async def browser(self) -> BrowserManager | None:
        if self._browser is not None:
            return self._browser
        if self._browser_failed or not tiers.browser_automation_allowed(self.cfg):
            return None
        bm = None
        try:
            from ..netpolicy import NetPolicy
            from .browser import BrowserManager
            pol = NetPolicy(self.registry)
            bm = BrowserManager(pol, headless=True if not self.interactive else None,
                                cfg=self.cfg, fixture_base=self.fixture_base)
            await bm.start()
            self._browser = bm
            return bm
        except Exception as e:  # noqa: BLE001 - no browser: Automatic drops to Assisted
            if bm is not None:        # SEC-26: never leak the Playwright driver
                try:
                    await bm.close()
                except Exception as ce:  # noqa: BLE001
                    log.debug("browser cleanup failed: %s", type(ce).__name__)
            log.warning("browser unavailable (%s); automatic sites become assisted",
                        type(e).__name__)
            self._browser_failed = True
            return None

    def _notifier(self) -> Any:
        if self.notifier is None:
            self.notifier = hmod.get_notifier()
            if self.practice_notices:
                from ..notify import practice
                self.notifier = practice(self.notifier)
        return self.notifier

    def _handoff(self, profile: Profile) -> Any:
        if self.interactive:
            return hmod.make_handoff(self.store, self._notifier(), True, self._browser,
                                     profile.label)
        return hmod.QueuedHandoff(self.store, NullNotifier(), profile.label)

    def _law(self, profile: Profile) -> StateLaw | None:
        return self.state_laws.get(profile.state_of_residence)

    def _event(self, profile: Profile, broker_id: str | None, action: str,
               frm: S | None = None, to: S | None = None, **detail: Any) -> None:
        self.store.log(Event(profile_id=profile.id, broker_id=broker_id, actor=Actor.ENGINE,
                             action=action, from_state=frm, to_state=to, detail=detail))

    # ------------------------------------------------------------------ main loop
    async def run(self, profiles: list[Profile]) -> RunReport:
        finished = False
        try:
            try:
                for p in profiles:
                    ok, _why = consent_ok(p, self.store)
                    if not ok:
                        self.report.skipped_profiles += 1
                        self.store.log(Event(profile_id=p.id, actor=Actor.ENGINE,
                                             action="profile_skipped_consent"))
                        continue
                    self.report.labels[p.id] = p.label
                    await self.run_profile(p)
            finally:
                if self._browser is not None and self._own_browser:
                    try:
                        await self._browser.close()
                    except Exception as e:  # noqa: BLE001
                        log.debug("browser close failed: %s", type(e).__name__)
            self._finish(profiles)
            finished = True
        finally:
            if not finished:    # a failed run still shows the count it held back (WO-333)
                self._close_notices()
        return self.report

    def brokers(self) -> list[Broker]:
        bs = [b for b in self.registry.brokers if b.enabled and
              (self.broker_ids is None or b.id in self.broker_ids)]
        return sorted(bs, key=lambda b: (-b.priority, b.id))

    async def run_profile(self, profile: Profile) -> None:
        counts: Counter[ListingState] = Counter()
        tcounts: Counter[Tier] = Counter()
        presumed = 0
        if not self.scan_only:
            self._drop_first(profile)
        for broker in self.brokers():
            if broker.id == assisted.DROP_BROKER_ID:
                # handled by the GOVERNMENT_PORTAL to-do (CA only); record the tier only
                dst = self.store.get_status(profile.id, broker.id)
                if dst.tier != Tier.ASSISTED:
                    self.store.save_status(dst.model_copy(update={"tier": Tier.ASSISTED}))
                continue
            try:
                st = await self.process(profile, broker)
            except Exception as e:
                self.report.errors += 1
                log.warning("broker %s failed: %s", broker.id, type(e).__name__)
                log.debug("broker failure detail", exc_info=True)
                st = self._mark_error(profile, broker, type(e).__name__)
            if st is None:
                continue
            counts[st.state] += 1
            if st.state == S.FOUND and presumed_listed(self.store, st):
                presumed += 1
            if st.tier:
                tcounts[st.tier] += 1
            if st.state == S.NEEDS_HUMAN:
                self.report.needs_human += 1
        self.report.per_profile[profile.id] = dict(counts)
        self.report.tiers[profile.id] = dict(tcounts)
        self.report.presumed[profile.id] = presumed

    def _mark_error(self, profile: Profile, broker: Broker, err: str) -> Any:
        try:
            st = self.store.get_status(profile.id, broker.id)
            new = transition(st, S.ERROR, self.now)
            new.next_check_at = next_check_at(broker, S.ERROR, self.now)
            self.store.save_status(new)
            self._event(profile, broker.id, "error", st.state, S.ERROR, error=err)
            return new
        except Exception:  # noqa: BLE001
            return None

    def _drop_first(self, profile: Profile) -> None:
        """D3: California DROP first for CA residents (current address)."""
        if profile.state_of_residence != "CA":
            return
        broker = None
        try:
            broker = self.registry.get(assisted.DROP_BROKER_ID)
        except KeyError:
            pass
        for t in self.store.list_todos(profile.id, open_only=False):
            if t.kind == TodoKind.GOVERNMENT_PORTAL and t.resume_token == "gov:ca_drop":
                return      # open or already done: never nag twice
        todo = assisted.drop_todo(profile, broker)
        self.store.save_todo(todo)
        self._event(profile, todo.broker_id, "todo_created", todo_kind=todo.kind.value)

    # ------------------------------------------------------------------ one broker
    async def process(self, profile: Profile, broker: Broker) -> Any:
        if profile.value_only and not tiers.value_applicable(broker, profile, self.registry):
            return self.store.get_status(profile.id, broker.id)    # BL-IN-08: not for this
        n = rescore_stored(self.store, profile, broker, self.now)
        if n:
            self._event(profile, broker.id, "rescored", downgraded=n)
        st = self.store.get_status(profile.id, broker.id)
        tier = tiers.tier_for(broker, profile, self.cfg, registry=self.registry)
        target = tiers.submit_target(broker, self.registry)
        if self.only_due and st.next_check_at and st.next_check_at > self.now:
            self.report.skipped_not_due += 1
            st = st.model_copy(update={"tier": tier})
            if st.state in (S.SUBMITTED, S.AWAITING_VERIFICATION):
                st = await self._verify(profile, broker, target, st, tier)
                self.store.save_status(st)
            return st
        st = st.model_copy(update={"tier": tier})
        was = st.state
        st = self._manual_to_email(profile, broker, st, tier)
        retired = was == S.NEEDS_HUMAN and st.state == S.FOUND
        ctx = self._ctx(profile, broker)

        # 3. scan (or blind)
        listings, scanned = await self._scan(ctx, st, tier)
        tally = self.report.searched if scanned else self.report.blind
        tally[profile.id] = tally.get(profile.id, 0) + 1
        st = self._apply_scan(profile, broker, st, listings, scanned)

        # 4. submit (paused while the site's request for ID waits on a person)
        if should_submit(st.state) and not self.scan_only and self._id_hold(profile, target):
            st = self._set(profile, st, S.NEEDS_HUMAN, "id_request_open")
            st = st.model_copy(update={"needs_human_reason": ID_REQUEST_REASON})
        if should_submit(st.state) and not self.scan_only:
            # SEC-104: a listing only kept because an extra page was unreadable is never a
            # new send target; wait for a clean scan instead
            unchecked = ctx.scratch.get("unchecked_urls") or set()
            conf = sbase.confirmed(listings)
            fresh = [li for li in conf if li.url not in unchecked]
            if scanned and conf and not fresh:
                self._event(profile, broker.id, "submit_deferred", why="unchecked_page")
            else:
                st = await self._submit(profile, broker, target, st, tier,
                                        fresh or ([] if scanned else listings))
        if retired:
            self._drop_manual_draft(profile, broker)

        # 5. verification mail
        if st.state in (S.SUBMITTED, S.AWAITING_VERIFICATION):
            st = await self._verify(profile, broker, target, st, tier)

        # 6. escalation
        if not self.scan_only:
            st = await self._escalate(profile, broker, target, st, tier, scanned)

        # 7. next check
        st = st.model_copy(update={"next_check_at": next_check_at(
            broker, st.state, self.now, weekly=profile.schedule.weekly_recheck)})
        self.store.save_status(st)
        return st

    def _manual_to_email(self, profile: Profile, broker: Broker, st: Any, tier: Tier) -> Any:
        """SEC-117: a mailbox was added after a "send it yourself" opt-out letter was made.
        If the person hasn't sent it yet (nothing submitted), retire that to-do and put the
        site back to FOUND, so this run queues the real email for approval (queue_email
        then cancels the old DRAFT copy). Only the plain opt-out letter to-do; any other
        open human to-do for the site keeps it waiting."""
        if tier != Tier.EMAIL or st.state != S.NEEDS_HUMAN or st.last_submitted_at:
            return st
        if self.dry_run:
            # SEC-118: scan-only, dry-run and practice runs (all set self.dry_run) can't
            # queue the real email, so the letter the person can send stays put
            return st
        tok = assisted.manual_email_token(broker.id)
        mine = [t for t in self.store.list_todos(profile.id)
                if t.broker_id == broker.id and t.kind != TodoKind.REVIEW_MATCH]
        manual = [t for t in mine if t.resume_token == tok]
        if not manual or len(manual) != len(mine):
            return st
        for t in manual:
            self.store.complete_todo(t.id)
        new = self._set(profile, st, S.FOUND, "manual_letter_superseded")
        return new.model_copy(update={"needs_human_reason": None})

    def _ctx(self, profile: Profile, broker: Broker, **scratch: Any) -> RunContext:
        from ..netpolicy import NetPolicy
        return RunContext(profile=profile, broker=broker, store=self.store,
                          netpolicy=NetPolicy(self.registry), handoff=self._handoff(profile),
                          notifier=NullNotifier(), mailer=self.mailer_for(profile),
                          dry_run=self.dry_run, interactive=self.interactive,
                          state_law=self._law(profile), now=self.now,
                          scratch={"search_variants": search_variants(self.cfg), **scratch})

    def _set(self, profile: Profile, st: Any, dst: S, action: str, **detail: Any) -> Any:
        if st.state == dst:
            return st
        if not can_transition(st.state, dst):
            self._event(profile, st.broker_id, "transition_skipped", st.state, dst, **detail)
            return st
        new = transition(st, dst, self.now)
        self._event(profile, st.broker_id, action, st.state, dst, **detail)
        return new

    # ------------------------------------------------------------------ scan
    async def _scan(self, ctx: RunContext, st: Any, tier: Tier) -> tuple[list[Listing], bool]:
        scannable = (tiers.can_scan_value(ctx.broker, ctx.profile, self.cfg)
                     if ctx.profile.value_only else tiers.can_scan(ctx.broker, self.cfg))
        if not scannable:
            return [], False
        from .search_session import session_only
        if session_only(self.store, ctx.profile.id, ctx.broker):
            # WO-612: never searched headless; the home-browser session's read stands in
            return self._session_listings(ctx.profile, ctx.broker)
        bm = await self.browser()
        if bm is None:
            return [], False
        from ..submitters.web_form import search_listings
        ctx.scratch["browser"] = bm
        try:
            found = await search_listings(ctx)
        except Exception as e:  # noqa: BLE001 - challenge/unexpected page: treat as blind
            self._event(ctx.profile, ctx.broker.id, "scan_failed", error=type(e).__name__)
            return [], False
        listings = self._merge_listings(ctx.profile, ctx.broker, found)
        shot = ctx.scratch.pop("search_screenshot", None)
        if shot and listings:
            ev = sbase.evidence(ctx.profile.id, ctx.broker.id, EvidenceKind.SCREENSHOT, "png",
                                listing_id=listings[0].id, caption="search results")
            self.store.save_evidence(ev, shot)
        return listings, True

    def _session_listings(self, profile: Profile,
                          broker: Broker) -> tuple[list[Listing], bool]:
        """A session-only site (WO-612): scanned when the home-browser window read it in
        the last day (its listings are already merged), blind otherwise."""
        from .search_session import fresh_read
        if not fresh_read(self.store, profile.id, broker.id, self.now):
            return [], False
        return [li for li in self.store.list_listings(profile.id, broker.id)
                if li.gone_since is None and li.match_level != MatchLevel.NO_MATCH], True

    def _merge_listings(self, profile: Profile, broker: Broker,
                        found: list[Listing]) -> list[Listing]:
        return merge_listings(self.store, profile, broker, found, self.now)

    def _apply_scan(self, profile: Profile, broker: Broker, st: Any, listings: list[Listing],
                    scanned: bool) -> Any:
        if scanned:
            conf = sbase.confirmed(listings)
            possible = [li for li in listings if li.match_level == MatchLevel.POSSIBLE]
            if st.state == S.NEEDS_HUMAN and st.last_submitted_at is None and \
                    self._open_manual_letter(profile, broker):
                # the "send it yourself" letter is still the person's to send (SEC-118 kept
                # it on a non-real run): stay NEEDS_HUMAN so a later real run retires it via
                # _manual_to_email (SEC-117) and "I sent it" can still record the submission
                self._event(profile, broker.id, "scanned", confirmed=len(conf),
                            possible=len(possible), kept="manual_letter")
                if possible and not conf:   # still ask "Is this you?" (rule 7)
                    self._review_todo(profile, broker, possible[0], len(possible))
                return st.model_copy(update={"last_scan_at": self.now})
            new_state = after_scan(st, bool(conf), self.now)
            st = self._set(profile, st, new_state, "scanned", confirmed=len(conf),
                           possible=len(possible))
            st = st.model_copy(update={"last_scan_at": self.now})
            if possible and not conf:
                self._review_todo(profile, broker, possible[0], len(possible))
            return st
        # blind broker: no search. A broker we never contacted is presumed to hold data.
        if st.last_submitted_at is None and st.state in (S.UNKNOWN, S.ERROR, S.NOT_FOUND):
            return self._set(profile, st, S.FOUND, "presumed_listed", blind=True)
        if st.state == S.NEEDS_HUMAN and st.last_submitted_at is None and \
                not self._open_human_todo(profile, broker):
            return self._set(profile, st, S.FOUND, "presumed_listed", blind=True)
        return st

    def _drop_manual_draft(self, profile: Profile, broker: Broker) -> None:
        """The letter's to-do was retired this run (SEC-117). If no real email replaced it
        (queue_email cancels it when it does), cancel its DRAFT: no one will send it."""
        from .outbox import _open_manual
        draft = _open_manual(self.store, profile.id, broker.id, RequestKind.OPT_OUT, False)
        if draft is None:
            return
        self.store.save_request(draft.model_copy(update={"status": RequestStatus.CANCELLED}))
        self._event(profile, broker.id, "manual_letter_retired", request_id=draft.id,
                    why="nothing_to_send")

    def _open_manual_letter(self, profile: Profile, broker: Broker) -> bool:
        tok = assisted.manual_email_token(broker.id)
        return any(t.broker_id == broker.id and t.resume_token == tok
                   for t in self.store.list_todos(profile.id))

    def _open_human_todo(self, profile: Profile, broker: Broker) -> bool:
        target = tiers.submit_target(broker, self.registry)
        ids = {broker.id, target.id}
        return any(t.broker_id in ids and t.kind != TodoKind.REVIEW_MATCH
                   for t in self.store.list_todos(profile.id))

    def _review_todo(self, profile: Profile, broker: Broker, li: Listing, n: int) -> None:
        review_todo(self.store, profile, broker, li, n)

    # ------------------------------------------------------------------ submit
    async def _dispatch(self, profile: Profile, target: Broker, tier: Tier,
                        listings: list[Listing], **scratch: Any) -> SubmitOutcome:
        """Run the tier's submitter against `target`. AUTOMATIC falls back to ASSISTED when
        the browser is unavailable. In dry runs AUTOMATIC submits nothing."""
        ctx = self._ctx(profile, target, **scratch)
        if tier == Tier.AUTOMATIC:
            if self.dry_run:
                return SubmitOutcome(new_state=S.FOUND, message="dry_run_would_submit")
            bm = await self.browser()
            if bm is None:
                tier = Tier.ASSISTED
                ctx.scratch["reason"] = "error"
            else:
                ctx.scratch["browser"] = bm
        sub = plugins.get_submitter(target, tier)
        return await sub.submit(ctx, listings)

    async def _submit(self, profile: Profile, broker: Broker, target: Broker, st: Any,
                      tier: Tier, listings: list[Listing]) -> Any:
        key = (profile.id, target.id)
        if target.id != broker.id:
            # covered_by: one submission to the parent covers this site (PLAN_V1)
            pst = self.store.get_status(profile.id, target.id)
            done = self._target_outcome.get(key)
            if done is None and pst.state in _SUBMITTED_STATES:
                done = "sent"
            if done is None and self._open_human_todo(profile, target):
                done = "human"
            if done == "sent" and not self.dry_run:
                new = mark_submitted(st, self.now)
                self._event(profile, broker.id, "covered_by_parent", st.state, new.state,
                            parent=target.id)
                return new
            if done == "human":
                new = self._set(profile, st, S.NEEDS_HUMAN, "covered_by_parent",
                                parent=target.id)
                return new.model_copy(update={"needs_human_reason": f"via:{target.id}"})
            if done is not None:
                return st
        elif key in self._target_outcome:
            return st
        out = await self._dispatch(profile, target, tier, listings)
        return self._apply_outcome(profile, broker, st, out, key)

    def _apply_outcome(self, profile: Profile, broker: Broker, st: Any, out: SubmitOutcome,
                       key: tuple[str, str]) -> Any:
        for t in out.todos:
            hmod.persist_todo(self.store, t)
            self._event(profile, t.broker_id, "todo_created", todo_kind=t.kind.value)
            if t.kind == TodoKind.SEND_EMAIL_MANUALLY:
                self.report.drafted_letters += 1
        req = out.request
        if req is not None and req.status == RequestStatus.SENT:
            self._target_outcome[key] = "sent"
            self.report.submitted += 1
            new = mark_submitted(st, self.now)
            if out.new_state == S.AWAITING_VERIFICATION:
                new = transition(new, S.AWAITING_VERIFICATION, self.now)
            self._event(profile, broker.id, "submitted", st.state, new.state,
                        request_id=req.id, method=req.method.value)
            self._mirror_parent(profile, broker, key, new)
            return new
        if req is not None:
            if req.status == RequestStatus.QUEUED_FOR_APPROVAL:
                self.report.queued_emails += 1
            elif req.dry_run:
                self.report.drafted_emails += 1
            self._target_outcome[key] = "draft" if req.dry_run else "queued"
            return st
        if out.new_state == S.NEEDS_HUMAN:
            self._target_outcome[key] = "human"
            new = self._set(profile, st, S.NEEDS_HUMAN, "needs_human", why=out.message[:60])
            return new.model_copy(update={"needs_human_reason": out.message[:60]})
        if out.message:
            self._event(profile, broker.id, out.message[:60])
        return st

    def _mirror_parent(self, profile: Profile, broker: Broker, key: tuple[str, str],
                       child_new: Any) -> None:
        """A child's submission went to the parent: record it on the parent too."""
        if key[1] == broker.id:
            return
        pst = self.store.get_status(profile.id, key[1])
        if pst.state in _SUBMITTED_STATES:
            return
        if pst.state in (S.UNKNOWN, S.NOT_FOUND, S.ERROR):
            pst = transition(pst, S.FOUND, self.now)
        if can_transition(pst.state, S.SUBMITTED):
            self.store.save_status(mark_submitted(pst, self.now))

    # ------------------------------------------------------------------ verify (IMAP)
    async def _verify(self, profile: Profile, broker: Broker, target: Broker, st: Any,
                      tier: Tier) -> Any:
        if profile.mailbox is None or st.last_submitted_at is None:
            return st
        if not (target.needs_email_verification or tier == Tier.EMAIL):
            return st
        if target.id != broker.id:
            return st         # the parent's own status handles its confirmation mail
        mailer = self.mailer_for(profile)
        try:
            if hasattr(mailer, "scan_replies"):
                scan = await mailer.scan_replies(profile, target, st.last_submitted_at,
                                                 timeout_s=0)
            else:   # a Mailer that only implements the interfaces.py protocol
                scan = ReplyScan(links=await mailer.wait_for_confirmation(
                    profile, target, st.last_submitted_at, timeout_s=0))
        except Exception as e:  # noqa: BLE001
            self._event(profile, broker.id, "mail_check_failed", error=type(e).__name__)
            return st
        known = self._reply_shas(profile, target)
        n = save_replies(self.store, profile.id, target.id, scan.replies, self.now)
        if n:
            self._event(profile, broker.id, "replies_saved", count=n)
        if scan.duplicates or scan.stale:
            self._event(profile, broker.id, "mail_replies_skipped",
                        duplicates=scan.duplicates, stale=scan.stale)
        if scan.extension_claimed and not self._extension_claimed(profile, broker):
            self._event(profile, broker.id, EXTENSION_EVENT)
        st, id_step = self._apply_replies(profile, broker, st, scan, known)
        if id_step == "ask":
            return self._id_requested(profile, broker, st)
        if id_step == "insisted":
            return st
        links = scan.links
        if not links:
            return st
        if self.dry_run:
            self._event(profile, broker.id, "confirmation_link_found", links=len(links),
                        clicked=False)
            return st
        clicked = 0
        for u in links[:1]:       # SEC-18: only the best-ranked confirm link
            if await self._click(profile, target, u):
                clicked += 1
        if clicked:
            return self._set(profile, st, S.CONFIRMED, "confirmed", links=len(links),
                             clicked=clicked)
        return self._set(profile, st, S.AWAITING_VERIFICATION, "confirmation_pending")

    def _id_requested(self, profile: Profile, broker: Broker, st: Any) -> Any:
        """The broker's reply asks for an ID document. Free My ID never sends ID and never
        clicks anything in that mail: a person decides (ID_UPLOAD to-do)."""
        if self.dry_run:
            self._event(profile, broker.id, ID_REQUEST_REASON, todo=False)
            return st
        subject, letter = self._verification_reply(profile, broker)
        fields = {"Subject": subject, "Letter": letter}
        if broker.opt_out_email:
            fields = {"To": broker.opt_out_email, **fields}
        todo = Todo(
            profile_id=profile.id, broker_id=broker.id, kind=TodoKind.ID_UPLOAD,
            title=f"{broker.name} asked for a copy of {profile.label}'s ID",
            body=("The site wrote back asking for an ID document before it will remove the "
                  "listing. Free My ID never sends ID for you. Below is a ready answer that "
                  "says you will not send ID and gives only the details the site already "
                  "shows. Send it from your removal mailbox, or read their email and decide "
                  "yourself. When you have dealt with it, press \"I did it\"."),
            resume_token=f"{ID_REQUEST_REASON}:{broker.id}", copy_fields=fields)
        kept = hmod.persist_todo(self.store, todo)
        if kept.id == todo.id:          # a new to-do: keep the answer as proof
            ev = sbase.evidence(profile.id, broker.id, EvidenceKind.LETTER, "txt",
                                caption="answer to a request for ID (no ID sent)")
            self.store.save_evidence(ev, f"Subject: {subject}\n\n{letter}".encode())
        new = self._set(profile, st, S.NEEDS_HUMAN, ID_REQUEST_REASON, todo=True)
        return new.model_copy(update={"needs_human_reason": ID_REQUEST_REASON})

    def _id_hold(self, profile: Profile, target: Broker) -> bool:
        """An open ID-request to-do pauses every new letter/form to that site."""
        return any(t.kind == TodoKind.ID_UPLOAD and t.broker_id == target.id
                   and (t.resume_token or "").startswith(ID_REQUEST_REASON)
                   for t in self.store.list_todos(profile.id))

    async def _click(self, profile: Profile, broker: Broker, url: str) -> bool:
        from ..netpolicy import host_of
        from .mail import _host_in, confirmation_hosts
        hosts = confirmation_hosts(broker)
        if not url.lower().startswith("https://") or not _host_in(host_of(url), hosts):
            return False
        bm = await self.browser()
        if bm is None:
            return False
        bctx = await bm.new_context(broker.domains, extra=hosts)
        try:
            page = await bctx.new_page()
            await bm.goto(page, url)
            png = await page.screenshot(full_page=True)
            req = answered_request(self.store, profile.id, broker.id, self.now)
            ev = sbase.evidence(profile.id, broker.id, EvidenceKind.SCREENSHOT, "png",
                                request_id=req.id if req else None,
                                caption="confirmation link page")
            self.store.save_evidence(ev, png)
            return True
        except Exception as e:  # noqa: BLE001
            self._event(profile, broker.id, "confirmation_click_failed", error=type(e).__name__)
            hmod.persist_todo(self.store, Todo(
                profile_id=profile.id, broker_id=broker.id, kind=TodoKind.UNEXPECTED_PAGE,
                title=f"Confirm {profile.label}'s removal at {broker.name}",
                body="Open the link and finish the confirmation yourself.", links=[url]))
            return False
        finally:
            await bctx.close()

    # ------------------------------------------------------------------ replies (WO-622)
    def _reply_shas(self, profile: Profile, broker: Broker) -> dict[str, str]:
        """sha256 -> evidence id of every broker reply already in the proof vault."""
        return {e.sha256: e.id for e in self.store.list_evidence(profile.id, broker.id)
                if e.kind == EvidenceKind.EMAIL_RECEIVED}

    def _id_answered_at(self, profile: Profile, broker: Broker) -> datetime | None:
        """When the person last closed this site's ID-request to-do (None = never)."""
        tok = f"{ID_REQUEST_REASON}:{broker.id}"
        done = [t.done_at for t in self.store.list_todos(profile.id, open_only=False)
                if t.kind == TodoKind.ID_UPLOAD and t.resume_token == tok and t.done_at]
        return max((obmod.aware(t) for t in done), default=None)

    def _apply_replies(self, profile: Profile, broker: Broker, st: Any, scan: ReplyScan,
                       known: dict[str, str]) -> tuple[Any, str | None]:
        """EVIDENCE_ENGINE.md section 6. Every matched reply is classified each run (the
        effects are idempotent); events name only the code. Returns the new status and
        the ID step: "ask" (answer the ID request), "insisted" (EXCESS_VERIFICATION) or
        None. A denial is never silently ignored: it becomes a REQUEST_DENIED record."""
        import hashlib
        vault = self._reply_shas(profile, broker)
        agent = profile.consent.basis != ConsentBasis.SELF
        answered = self._id_answered_at(profile, broker)
        id_step: str | None = None
        floor = datetime.min.replace(tzinfo=UTC)
        for when, raw in sorted(scan.replies, key=lambda r: obmod.aware(r[0]) if r[0]
                                else floor):
            at = obmod.aware(when or self.now)
            sha = hashlib.sha256(raw).hexdigest()
            new = sha not in known
            code = classify_reply(raw)
            suppressed = reports_suppression(raw)
            if suppressed:
                # KY/MD (WO-625): suppression or opt-out satisfies deletion, so it is the
                # done path (re-scan verifies), never a denial
                code = "confirmed"
            if new:
                self._event(profile, broker.id, "reply_classified", code=code,
                            suppressed=suppressed)
            if code == "denied":
                self._reply_obstruction(profile, broker, st, "denied", at, vault.get(sha),
                                        agent=agent)
            elif code == "needs_id" or asks_for_id(raw):
                if answered is None:
                    id_step = id_step or "ask"
                elif at > answered and self._reply_obstruction(
                        profile, broker, st, "needs_id", at, vault.get(sha), agent=agent,
                        insisted=True):
                    id_step = "insisted"
            elif code == "needs_more_time":
                if not self._extension_claimed(profile, broker):
                    self._event(profile, broker.id, EXTENSION_EVENT)    # one, capped window
                elif new:
                    self._event(profile, broker.id, "extension_capped")
            elif code == "confirmed":
                if st.state in (S.SUBMITTED, S.AWAITING_VERIFICATION) and not self.dry_run:
                    st = self._set(profile, st, S.CONFIRMED, "reply_confirmed")
            elif new:
                # keep the timer; the monthly summary lists these
                self._event(profile, broker.id, "reply_unknown")
        if id_step is None and scan.id_requested and answered is None:
            id_step = "ask"
        return st, id_step

    def _reply_obstruction(self, profile: Profile, broker: Broker, st: Any, code: str,
                           at: datetime, evidence_id: str | None, *, agent: bool,
                           insisted: bool = False) -> bool:
        """Record a reply obstruction once per request. The saved email is the proof."""
        c = obmod.classify_obstruction("email", obmod.Observation(
            reply_code=code, as_agent=agent, insisted=insisted, observed_at=at))  # type: ignore
        if not c.is_obstruction or c.kind is None:
            return False
        req = answered_request(self.store, profile.id, broker.id, at)
        rid = req.id if req else None
        if obmod.find_record(self.store, profile.id, broker.id, "email", c.kind, rid):
            return True
        if self.dry_run:
            self._event(profile, broker.id, "obstruction_seen", kind=c.kind.value)
            return True
        return self._save_obstruction(profile, broker, st, "email", c.kind, at, req,
                                      [evidence_id] if evidence_id else [])

    def _save_obstruction(self, profile: Profile, broker: Broker, st: Any, surface: str,
                          kind: ObstructionKind, at: datetime, req: Request | None,
                          evidence_ids: list[str]) -> bool:
        end = self.legal_window_end(profile, broker, st, self._law(profile))
        try:
            rec = obmod.merge_sighting(
                None, profile_id=profile.id, broker_id=broker.id,
                surface=surface, kind=kind, at=at,  # type: ignore[arg-type]
                state=profile.state_of_residence, request_id=req.id if req else None,
                request_sent_at=req.sent_at if req else None,
                legal_due_on=end.date() if end else None,
                evidence_ids=[*obmod.request_evidence_ids(
                    self.store, profile.id, broker.id, req.id if req else None),
                    *evidence_ids],
                statute_ids=obmod.statute_ids_for(kind, profile.state_of_residence,
                                                  surface))
        except ValueError:
            # e.g. no USPS state on file: the obstruction is still logged, PII-free
            self._event(profile, broker.id, "obstruction_unrecorded", kind=kind.value)
            return False
        obmod.save_record(self.store, rec)
        return True

    def _verification_reply(self, profile: Profile, broker: Broker) -> tuple[str, str]:
        """needs_id answer: cites the verified law's verification limits, offers only the
        fields the listing already shows (rule 6), never an ID document."""
        from . import letters
        from .outbox import effective_law
        listings = [li for li in self.store.list_listings(profile.id, broker.id)
                    if li.gone_since is None and li.match_level == MatchLevel.CONFIRMED]
        law = effective_law(profile, self._law(profile), self.now.date())
        original = self._last_sent(profile, broker)
        v = letters.letter_vars(
            profile, broker, listings, law,
            original_request_date=(original.sent_at or original.created_at)
            if original else None, reference=original.reference if original else None,
            today=self.now.date())
        return letters.split_subject(letters.render("verification_reply", **v))

    # ------------------------------------------------------------------ obstructions (WO-622)
    def _deadline_check(self, profile: Profile, broker: Broker, st: Any) -> None:
        """DEADLINE_MISSED once the legal window (BL-IN-10, extension included) is over
        with no confirmation. The complaint still follows the existing ladder window."""
        if st.state not in (S.SUBMITTED, S.AWAITING_VERIFICATION):
            return
        end = self.legal_window_end(profile, broker, st, self._law(profile))
        if end is None:
            return
        c = obmod.classify_obstruction("email", obmod.Observation(
            legal_due_on=end.date(), observed_at=obmod.aware(self.now)))
        if c.kind != ObstructionKind.DEADLINE_MISSED:
            return
        sent = [r for r in self.store.list_requests(profile.id, broker.id,
                                                    status=RequestStatus.SENT)
                if r.sent_at is not None and not r.dry_run
                and r.kind in (RequestKind.OPT_OUT, RequestKind.RESUBMIT)]
        req = min(sent, key=lambda r: r.sent_at or _EPOCH, default=None)
        surface = _SURFACE_OF.get(req.method, "email") if req else "email"
        if obmod.find_record(self.store, profile.id, broker.id, surface, c.kind,
                             req.id if req else None):
            return
        if self.dry_run:
            self._event(profile, broker.id, "obstruction_seen", kind=c.kind.value)
            return
        self._save_obstruction(profile, broker, st, surface, c.kind,
                               obmod.aware(self.now), req, [])

    def _obstruction_complaint(self, profile: Profile, broker: Broker, st: Any) -> Any:
        """A confirmed request-surface obstruction makes the COMPLAINT rung due at once.
        Returns the new status, or None when there is nothing to do."""
        recs = [r for r in obmod.records(self.store, profile.id, broker.id)
                if r.confidence == "confirmed" and r.kind in COMPLAINT_NOW]
        if not recs:
            return None
        tok = f"complaint:{broker.id}"
        if any(t.resume_token == tok
               for t in self.store.list_todos(profile.id, open_only=False)):
            return None              # already handed to the person
        kinds = sorted({r.kind.value for r in recs})
        if self.dry_run:
            self._event(profile, broker.id, "escalation_due", rung=Escalation.COMPLAINT.value,
                        level=_COMPLAINT_LEVEL, why="obstruction", kinds=kinds)
            return st
        hmod.persist_todo(self.store, self._complaint_todo(profile, broker, self._law(profile),
                                                           blocked=True))
        self._event(profile, broker.id, "escalated", rung=Escalation.COMPLAINT.value,
                    level=_COMPLAINT_LEVEL, result="ok", why="obstruction", kinds=kinds,
                    records=len(recs))
        if st.state in _SUBMITTED_STATES:
            st = st.model_copy(update={"escalation_level": _COMPLAINT_LEVEL,
                                       "last_escalated_at": self.now})
        return st

    def _denial_skip(self, profile: Profile, broker: Broker, st: Any,
                     dec: EscalationDecision) -> EscalationDecision:
        """A denied request skips straight to the legal-demand rung (still subject to the
        BL-IN-10 legal window below)."""
        if st.state not in _SUBMITTED_STATES or st.escalation_level >= _LEGAL_DEMAND_LEVEL:
            return dec
        if dec.action in (Escalation.LEGAL_DEMAND, Escalation.COMPLAINT):
            return dec
        denied = [r for r in obmod.records(self.store, profile.id, broker.id)
                  if r.kind in DENIALS and r.confidence == "confirmed"]
        if not denied:
            return dec
        self._event(profile, broker.id, "escalation_skip", rung=Escalation.LEGAL_DEMAND.value,
                    why=denied[-1].kind.value, from_level=st.escalation_level)
        return EscalationDecision(Escalation.LEGAL_DEMAND, _LEGAL_DEMAND_LEVEL, self.now)

    # ------------------------------------------------------------------ escalation
    def _last_sent(self, profile: Profile, target: Broker) -> Request | None:
        sent = [r for r in self.store.list_requests(profile.id, target.id)
                if r.status == RequestStatus.SENT and
                r.kind in (RequestKind.OPT_OUT, RequestKind.RESUBMIT)]
        return sent[-1] if sent else None

    async def _escalate(self, profile: Profile, broker: Broker, target: Broker, st: Any,
                        tier: Tier, scanned: bool) -> Any:
        if target.id != broker.id:
            return st                 # the parent's own ladder covers this site
        self._deadline_check(profile, broker, st)
        blocked = self._obstruction_complaint(profile, broker, st)
        if blocked is not None:
            return blocked
        if not scanned and st.state == S.CONFIRMED:
            return st                 # blind + confirmed: no sign it is still listed
        dec = next_escalation(self._ladder_view(profile, broker, st), broker, self.now)
        dec = self._denial_skip(profile, broker, st, dec)
        if dec.action == Escalation.NONE:
            return st
        waiting = self._escalation_waiting(profile, broker)
        if waiting:
            # the previous rung has not actually gone out yet: never climb past it
            self._event(profile, broker.id, "escalation_waiting", rung=dec.action.value,
                        why=waiting)
            return st
        law = self._law(profile)
        window_end = self.legal_window_end(profile, broker, st, law)
        shorter, extra = self._overdue_parts(profile, broker, law)
        sent_at = self._first_sent_at(profile, broker, st)
        deadline = request_deadline(sent_at, self.now, shorter_deadline=shorter,
                                    extension_days=extra)
        due_on = deadline.due_on
        # A verified window longer than 45 days (Iowa is 90) still has to finish.
        # A stated shorter window is the 15-day clock, not that raw number.
        if (not shorter and window_end is not None and due_on is not None
                and window_end.date() > due_on):
            due_on = window_end.date()
        # Legal rungs never go out before the full verified statutory window, even when
        # the shorter 15-day clock already made the follow-up a law-citing one.
        legal_due = due_on
        if window_end is not None and (legal_due is None or window_end.date() > legal_due):
            legal_due = window_end.date()
        today = _calendar_date(self.now)
        early = window_end is not None and not (due_on is not None and today >= due_on)
        legal_early = window_end is not None and not (legal_due is not None
                                                      and today >= legal_due)
        if legal_early and legal_due is not None and \
                dec.action in (Escalation.LEGAL_DEMAND, Escalation.COMPLAINT):
            # BL-IN-10: no legal demand (or complaint hand-off) before the due day
            until = legal_due
            self._event(profile, broker.id, "escalation_waiting", rung=dec.action.value,
                        why="legal_window", until=until.isoformat())
            return st
        if early and dec.action == Escalation.FOLLOW_UP:
            law = None        # a polite reminder: no statute, no legal deadline
        if self.dry_run:
            self._event(profile, broker.id, "escalation_due", rung=dec.action.value,
                        level=dec.new_level, reminder=early)
            return st
        listings = [li for li in self.store.list_listings(profile.id, broker.id)
                    if li.gone_since is None and li.match_level == MatchLevel.CONFIRMED]
        original = self._last_sent(profile, broker)
        done = "ok"
        try:
            if dec.action == Escalation.RESUBMIT:
                out = await self._dispatch(profile, broker, tier, listings,
                                           kind=RequestKind.RESUBMIT, again=True)
                for t in out.todos:
                    hmod.persist_todo(self.store, t)
                if out.request is None and out.message.startswith(NOT_SENT):
                    # WO-348: the email submitter reports a failed send instead of raising
                    done = f"failed:{out.message[:40]}"
                elif out.request is not None and out.request.status == RequestStatus.SENT:
                    st = mark_submitted(st, self.now)
                    self.report.submitted += 1
                elif out.request is not None:
                    self.report.queued_emails += 1
            elif dec.action in (Escalation.FOLLOW_UP, Escalation.LEGAL_DEMAND):
                kind = (RequestKind.FOLLOW_UP if dec.action == Escalation.FOLLOW_UP
                        else RequestKind.LEGAL_DEMAND)
                done = self._letter(profile, broker, listings, law, kind, original)
            elif dec.action == Escalation.COMPLAINT:
                hmod.persist_todo(self.store, self._complaint_todo(profile, broker, law))
        except OutboxError as e:
            done = f"failed:{str(e)[:40]}"
        if done.startswith("failed:"):
            # retry this same rung one window from now; never skip to the next one
            self._event(profile, broker.id, "escalation_failed", rung=dec.action.value,
                        level=st.escalation_level, result=done)
            return st.model_copy(update={"last_escalated_at": self.now})
        self._event(profile, broker.id, "escalated", rung=dec.action.value,
                    level=dec.new_level, result=done, reminder=early)
        return st.model_copy(update={"escalation_level": dec.new_level,
                                     "last_escalated_at": self.now})

    def _extension_claimed(self, profile: Profile, broker: Broker) -> bool:
        return any(e.action == EXTENSION_EVENT
                   for e in self.store.events(profile.id, broker.id, limit=2000))

    def _first_sent_at(self, profile: Profile, broker: Broker, st: Any) -> datetime | None:
        """First real opt-out or resubmit, else the status clock. None if nothing was sent."""
        sent = [r.sent_at for r in self.store.list_requests(
                    profile.id, broker.id, status=RequestStatus.SENT)
                if r.sent_at is not None and not r.dry_run and
                r.kind in (RequestKind.OPT_OUT, RequestKind.RESUBMIT)]
        return min(sent, default=None) or st.last_submitted_at

    def _overdue_parts(self, profile: Profile, broker: Broker,
                       law: StateLaw | None) -> tuple[bool, int]:
        """(shorter deadline was stated, extension days the broker claimed)."""
        from .outbox import effective_law
        eff = effective_law(profile, law, self.now.date())
        stated = eff.response_days if eff and eff.response_days else None
        shorter = stated is not None and stated < LEGAL_WINDOW_DAYS
        extra = 0
        if self._extension_claimed(profile, broker):
            extra = (eff.extension_days if eff and eff.extension_days
                     else LEGAL_EXTENSION_DAYS)
        return shorter, extra

    def legal_window_end(self, profile: Profile, broker: Broker, st: Any,
                         law: StateLaw | None) -> datetime | None:
        """BL-IN-10: when the statutory response window for the FIRST request ends:
        45 days (or the verified `response_days`), plus the extension (verified
        `extension_days`, else 45) once the broker has said it is taking more time. Before
        this, a follow-up is a polite reminder and no legal demand goes out. None = nothing
        was ever sent."""
        first = self._first_sent_at(profile, broker, st)
        if first is None:
            return None
        from .outbox import effective_law
        eff = effective_law(profile, law, self.now.date())
        days = (eff.response_days if eff and eff.response_days else LEGAL_WINDOW_DAYS)
        if self._extension_claimed(profile, broker):
            days += (eff.extension_days if eff and eff.extension_days
                     else LEGAL_EXTENSION_DAYS)
        return first + timedelta(days=days)

    def _ladder_view(self, profile: Profile, broker: Broker, st: Any) -> Any:
        """Status as the ladder should see it: a letter approved (and sent) long after it
        was queued restarts the wait from its real send time, so the next rung never comes
        days after the previous one went out."""
        sent = [r.sent_at for r in self.store.list_requests(profile.id, broker.id,
                                                            status=RequestStatus.SENT)
                if r.sent_at is not None and not r.dry_run]
        latest = max(sent, default=None)
        if latest is None or (st.last_escalated_at and st.last_escalated_at >= latest):
            return st
        if st.last_submitted_at and st.last_submitted_at >= latest:
            return st
        return st.model_copy(update={"last_escalated_at": latest})

    def _escalation_waiting(self, profile: Profile, broker: Broker) -> str | None:
        if any(not r.dry_run for r in self.store.list_requests(
                profile.id, broker.id, status=RequestStatus.QUEUED_FOR_APPROVAL)):
            return "awaiting_approval"
        tok = assisted.manual_email_token(broker.id) + ":"
        if any((t.resume_token or "").startswith(tok) for t in self.store.list_todos(profile.id)):
            return "awaiting_manual_letter"
        return None

    def _letter(self, profile: Profile, broker: Broker, listings: list[Listing],
                law: StateLaw | None, kind: RequestKind, original: Request | None) -> str:
        if not tiers.has_email_route(broker):
            return "no_email_route"
        from .outbox import compose, queue_email, record_manual_letter
        if profile.mailbox is None:
            subject, body = compose(profile, broker, listings, law, kind, original=original)
            word = "follow-up" if kind == RequestKind.FOLLOW_UP else "formal demand"
            todo = assisted.manual_email_todo(
                profile, broker, subject, body,
                title=f"Send a {word} to {broker.name} for {profile.label}").model_copy(
                    update={"resume_token": assisted.manual_email_token(broker.id, kind.value)})
            hmod.persist_todo(self.store, record_manual_letter(
                self.store, todo, listings, kind=kind, original=original, now=self.now))
            self.report.drafted_letters += 1
            return "manual_todo"
        req = queue_email(self.store, profile, broker, listings, kind=kind, state_law=law,
                          dry_run=False, mailer=self.mailer_for(profile), original=original,
                          now=self.now)
        if req.status == RequestStatus.QUEUED_FOR_APPROVAL:
            self.report.queued_emails += 1
        return req.status.value

    def _complaint_todo(self, profile: Profile, broker: Broker, law: StateLaw | None, *,
                        blocked: bool = False) -> Todo:
        links = [str(u) for u in ([law.ag_complaint_url, *law.other_complaint_urls]
                                  if law else []) if u]
        if profile.state_of_residence == "CA" and CPPA_COMPLAINT_URL not in links:
            links.append(CPPA_COMPLAINT_URL)
        if not links:
            links = [AG_DIRECTORY_URL]
        if blocked:
            return Todo(
                profile_id=profile.id, broker_id=broker.id, kind=TodoKind.COMPLAINT,
                title=f"{broker.name} blocked {profile.label}'s request: file a complaint",
                body=("Something stopped a removal request (for example a check that "
                      "would not go away, a block page, or a demand for an account, a phone "
                      "call or an ID). Free My ID did not try to get around it. It saved "
                      "what was sent, what stopped it and when. You can report it to your "
                      "state's consumer protection office with the links below."),
                links=links, resume_token=f"complaint:{broker.id}")
        return Todo(profile_id=profile.id, broker_id=broker.id, kind=TodoKind.COMPLAINT,
                    title=f"{broker.name} ignored {profile.label}'s requests: file a complaint",
                    body=("Free My ID asked several times and the site did not act. You can report "
                          "it to your state's consumer protection office. The links below "
                          "open the complaint forms. Your sent letters are saved as proof."),
                    links=links, resume_token=f"complaint:{broker.id}")

    # ------------------------------------------------------------------ finish
    def _finish(self, profiles: list[Profile]) -> None:
        ids = {p.id for p in profiles}
        todos = [t for t in self.store.list_todos() if t.profile_id in ids]
        queued = [r for r in self.store.list_requests(status=RequestStatus.QUEUED_FOR_APPROVAL)
                  if r.profile_id in ids]
        self.report.open_todos = len(todos)
        no_mailbox = {p.id for p in profiles if p.mailbox is None}
        self.report.letters_need_mailbox = sum(
            1 for t in todos if t.kind == TodoKind.SEND_EMAIL_MANUALLY
            and t.profile_id in no_mailbox)
        n = len(todos) + len(queued)
        if n == 0:
            self._close_notices(discard=True)   # nothing open: a held count would be stale
            return
        # SEC-28: no URL (a bare dashboard URL has no session token and lands on 403);
        # the notifier's click handler opens the app itself.
        self._close_notices(end_notice(n, self.report.letters_need_mailbox))

    def _close_notices(self, summary: tuple[str, str] | None = None, *,
                       discard: bool = False) -> None:
        """End the run's notices. A throttled notifier (WO-333) gets one closing notice: the
        summary when given, else its own held count; a plain notifier just gets the summary.
        Never builds a notifier unless there is a summary to show. A toast never fails a run."""
        from ..notify import ThrottledNotifier
        try:
            nt = self._notifier() if summary is not None else self.notifier
            if isinstance(nt, ThrottledNotifier):
                if discard:
                    nt.discard()
                elif summary is not None:
                    nt.flush(*summary)
                else:
                    nt.flush()
            elif nt is not None and summary is not None:
                nt.notify(summary[0], summary[1], None)
        except Exception as e:  # noqa: BLE001
            log.info("notification failed: %s", type(e).__name__)


def end_notice(n: int, letters_need_mailbox: int = 0) -> tuple[str, str]:
    """The PII-free end-of-run notice (title, body) for `n` open items (WO-609). A few items
    keep the friendly line; many items name the one next step, never a time estimate."""
    if n <= SMALL_NOTICE_MAX:
        body = (f"{n} thing{'s' if n != 1 else ''} need{'s' if n == 1 else ''} you. "
                f"Open Free My ID to see {'it' if n == 1 else 'them'}.")
        return "Free My ID needs 5 minutes of your help", body
    if letters_need_mailbox > MAILBOX_HINT_MIN:
        body = ("Set up a removal mailbox so Free My ID can send these for you. "
                "Open Free My ID to start.")
        return "Free My ID: one step first", body
    return ("Free My ID has a list for you",
            "Open Free My ID and start with the first one. A few at a time is fine.")


def review_todo(store: Store, profile: Profile, broker: Broker, li: Listing, n: int) -> None:
    """The 'Is this you?' to-do for possible matches (deduplicated by handoff.persist_todo).
    Shared by the runner and the exposure scan."""
    what = {"phone_lookup": "phone number", "email_lookup": "email address"}
    kind = next((what[r] for r in li.match_reasons if r in what), None)
    if kind:    # BL-IN-08 reverse-lookup hit: always the person's call (rule 7)
        title = f"Is this {profile.label}'s {kind}? ({broker.name})"
        body = (f"{broker.name} has {n} page(s) for a {kind} {profile.label} asked to "
                f"remove. Open the link and tell us if it is about them.")
    else:
        title = f"Is this {profile.label}? ({broker.name})"
        body = (f"Free My ID found {n} listing(s) on {broker.name} that might be "
                f"{profile.label}. Open the link and tell us if it is them.")
    todo = Todo(profile_id=profile.id, broker_id=broker.id, kind=TodoKind.REVIEW_MATCH,
                title=title, body=body, links=[li.url], resume_token=f"review:{li.id}")
    hmod.persist_todo(store, todo)
