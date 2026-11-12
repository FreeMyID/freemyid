"""WO-622: broker replies and obstruction records in the escalation ladder, one test per row of
docs/EVIDENCE_ENGINE.md section 6. Events stay PII-free. Fake people and brokers only."""
from __future__ import annotations

import asyncio
import json
from datetime import UTC, datetime, timedelta
from email.utils import format_datetime

from freemyid import config as cfgmod
from freemyid.consent import CURRENT_TEXT_VERSION
from freemyid.engine import obstruction as ob
from freemyid.engine.mail import FakeMailer
from freemyid.engine.runner import EXTENSION_EVENT, ID_REQUEST_REASON, Runner
from freemyid.models import (
    BrokerStatus,
    Consent,
    ConsentBasis,
    EmailMode,
    EvidenceKind,
    ListingState,
    MailboxConfig,
    Method,
    ObstructionKind,
    Registry,
    Request,
    RequestKind,
    RequestStatus,
    Tier,
    TodoKind,
)
from freemyid.state import after_scan, transition
from tests.conftest import make_profile
from tests.test_bl_in_10_legal_window import B

MB = MailboxConfig(address="removals@example.org", imap_host="imap.example.org",
                   smtp_host="smtp.example.org", username="removals@example.org")
T0 = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
K = ObstructionKind
S = ListingState


def _person(store, basis=ConsentBasis.SELF):
    c = Consent(basis=basis, attested_by="Jane Q Testperson",
                text_version=CURRENT_TEXT_VERSION)
    p = make_profile(consent=c, mailbox=MB, email_mode=EmailMode.AUTO)
    store.save_profile(p)
    return p


def _mail(body: str, at: datetime, n: int = 1) -> bytes:
    return (f"From: privacy@fakeb.example\r\nTo: removals@example.org\r\n"
            f"Subject: Re: request\r\nDate: {format_datetime(at)}\r\n"
            f"Message-ID: <m{n}-{at.timestamp():.0f}@fakeb.example>\r\n\r\n{body}\r\n").encode()


def _runner(store, now, inbox=None, dry_run=False):
    reg = Registry(version="t", updated=T0.date(), brokers=[B])
    cfg = cfgmod.Config(real_submissions_enabled=True, min_delay_s=0, max_delay_s=0)
    return Runner(store, reg, scan_only=False, dry_run=dry_run, interactive=False,
                  broker_ids=None, only_due=False, mailer=FakeMailer(inbox={B.id: inbox or []}),
                  cfg=cfg, state_laws={}, now=now)


def _sent(store, p, at=T0, method=Method.EMAIL):
    r = Request(profile_id=p.id, broker_id=B.id, kind=RequestKind.OPT_OUT, method=method,
                status=RequestStatus.SENT, created_at=at, sent_at=at)
    store.save_request(r)
    return r


def _status(p, state=S.SUBMITTED, level=0, escalated=None):
    return BrokerStatus(profile_id=p.id, broker_id=B.id, state=state, last_submitted_at=T0,
                        escalation_level=level, last_escalated_at=escalated)


def _verify(r, p, st):
    return asyncio.run(r._verify(p, B, B, st, Tier.EMAIL))


def _escalate(r, p, st, scanned=True):
    return asyncio.run(r._escalate(p, B, B, st, Tier.EMAIL, scanned=scanned))


def _events(store, p, action):
    return [e for e in store.events(p.id, B.id) if e.action == action]


def _todos(store, p, kind):
    return [t for t in store.list_todos(p.id, open_only=False) if t.kind == kind]


def _assert_events_pii_free(store, p):
    for e in store.events(p.id, B.id, limit=2000):
        text = json.dumps(e.detail, default=str)
        for bad in ("Jane", "Testperson", "Springfield", "62704", "removals@", "217-555",
                    "privacy@", "http:", "https"):
            assert bad not in text, (e.action, bad)


# ------------------------------------------------------------------ confirmed


def test_confirmed_reply_marks_confirmed_then_a_rescan_removes_and_resets(store):
    p = _person(store)
    _sent(store, p)
    r = _runner(store, T0 + timedelta(days=3),
                [_mail("We have removed your listing.", T0 + timedelta(days=2))])
    st = _verify(r, p, _status(p, level=2, escalated=T0))
    assert st.state == S.CONFIRMED
    assert _events(store, p, "reply_confirmed")
    gone = transition(st, after_scan(st, found=False, now=r.now), r.now)
    assert gone.state == S.REMOVED and gone.escalation_level == 0
    _assert_events_pii_free(store, p)


# ------------------------------------------------------------------ denied


def test_denied_reply_records_request_denied_and_skips_to_the_legal_demand(store):
    p = _person(store)
    req = _sent(store, p)
    deny = [_mail("Your request has been denied.", T0 + timedelta(days=5))]
    st = _verify(_runner(store, T0 + timedelta(days=6), deny), p, _status(p))
    recs = ob.records(store, p.id, B.id)
    assert [(x.kind, x.confidence, x.request_id) for x in recs] == \
        [(K.REQUEST_DENIED, "confirmed", req.id)]
    ev = next(e for e in store.list_evidence(p.id, B.id)
              if e.kind == EvidenceKind.EMAIL_RECEIVED)
    assert recs[0].evidence_ids == [ev.id]
    # inside the BL-IN-10 window: the legal demand waits, nothing else goes out
    st = _escalate(_runner(store, T0 + timedelta(days=6), deny), p, st)
    assert st.escalation_level == 0
    assert _events(store, p, "escalation_waiting")[0].detail["why"] == "legal_window"
    # after the window: straight to the legal demand, skipping resubmit and follow-up
    st = _escalate(_runner(store, T0 + timedelta(days=46), deny), p, st)
    assert st.escalation_level == 3
    kinds = [q.kind for q in store.list_requests(p.id, B.id)]
    assert RequestKind.LEGAL_DEMAND in kinds and RequestKind.FOLLOW_UP not in kinds
    assert _events(store, p, "escalation_skip")
    _assert_events_pii_free(store, p)


def test_denied_reply_to_an_agent_is_agent_refused(store):
    p = _person(store, ConsentBasis.AUTHORIZED_AGENT)
    _sent(store, p)
    _verify(_runner(store, T0 + timedelta(days=6),
                    [_mail("Your request has been denied.", T0 + timedelta(days=5))]),
            p, _status(p))
    assert [x.kind for x in ob.records(store, p.id, B.id)] == [K.AGENT_REFUSED]


def test_a_denial_is_recorded_once_across_runs(store):
    p = _person(store)
    _sent(store, p)
    deny = [_mail("Your request has been denied.", T0 + timedelta(days=5))]
    for d in (6, 7):
        _verify(_runner(store, T0 + timedelta(days=d), deny), p, _status(p))
    assert len(_events(store, p, ob.OBSTRUCTION_EVENT)) == 1
    assert len(_events(store, p, "reply_classified")) == 1


# ------------------------------------------------------------------ needs_id


def test_needs_id_reply_gets_a_template_answer_without_an_id_document(store):
    p = _person(store)
    _sent(store, p)
    st = _verify(_runner(store, T0 + timedelta(days=4),
                         [_mail("Please verify your identity.", T0 + timedelta(days=3))]),
                 p, _status(p))
    assert st.state == S.NEEDS_HUMAN and st.needs_human_reason == ID_REQUEST_REASON
    [todo] = _todos(store, p, TodoKind.ID_UPLOAD)
    letter = todo.copy_fields["Letter"]
    assert "will not send a copy of an identity document" in letter
    assert "Jane Testperson" in letter
    for never in ("1980", "217-555", "742 Evergreen", "62704", "jane.testperson@"):
        assert never not in letter        # only fields the listing shows (none here)
    assert todo.copy_fields["To"] == B.opt_out_email
    assert not ob.records(store, p.id, B.id)
    assert [e for e in store.list_evidence(p.id, B.id) if e.kind == EvidenceKind.LETTER]


def test_broker_insisting_on_id_after_the_answer_is_excess_verification(store):
    p = _person(store)
    _sent(store, p)
    first = _mail("Please verify your identity.", T0 + timedelta(days=3), 1)
    _verify(_runner(store, T0 + timedelta(days=4), [first]), p, _status(p))
    [todo] = _todos(store, p, TodoKind.ID_UPLOAD)
    store.save_todo(todo.model_copy(update={"done_at": T0 + timedelta(days=5)}))
    again = _mail("We still need you to verify your identity.", T0 + timedelta(days=9), 2)
    r = _runner(store, T0 + timedelta(days=10), [first, again])
    st = _verify(r, p, _status(p))
    recs = ob.records(store, p.id, B.id)
    assert [(x.kind, x.confidence) for x in recs] == [(K.EXCESS_VERIFICATION, "confirmed")]
    assert len(_todos(store, p, TodoKind.ID_UPLOAD)) == 1      # no new ID to-do
    # a confirmed request-surface obstruction: the complaint is due at once
    st = _escalate(r, p, st)
    [c] = _todos(store, p, TodoKind.COMPLAINT)
    assert "blocked" in c.title
    _assert_events_pii_free(store, p)


# ------------------------------------------------------------------ needs_more_time


def test_needs_more_time_gives_one_capped_extension(store):
    p = _person(store)
    _sent(store, p)
    msgs = [_mail("We need 45 more days to complete this.", T0 + timedelta(days=10), 1),
            _mail("We need 90 more days to complete this.", T0 + timedelta(days=40), 2)]
    r = _runner(store, T0 + timedelta(days=41), msgs)
    _verify(r, p, _status(p))
    assert len(_events(store, p, EXTENSION_EVENT)) == 1
    assert _events(store, p, "extension_capped")
    assert r.legal_window_end(p, B, _status(p), None) == T0 + timedelta(days=90)


# ------------------------------------------------------------------ unknown


def test_unknown_reply_keeps_the_timer(store):
    p = _person(store)
    _sent(store, p)
    st0 = _status(p, level=1, escalated=T0 + timedelta(days=1))
    st = _verify(_runner(store, T0 + timedelta(days=3),
                         [_mail("Thanks for writing to us.", T0 + timedelta(days=2))]),
                 p, st0)
    assert st == st0
    assert _events(store, p, "reply_unknown") and not ob.records(store, p.id, B.id)
    assert not _events(store, p, EXTENSION_EVENT)


# ------------------------------------------------------------------ obstructions


def _captcha(store, p, at):
    return ob.record_sighting(
        store, profile_id=p.id, broker_id=B.id, state=p.state_of_residence,
        surface="optout_form",
        observation=ob.Observation(html='<div class="g-recaptcha"></div>', after_grace=True,
                                   real_browser=True, observed_at=at))


def test_confirmed_request_surface_obstruction_makes_the_complaint_due_at_once(store):
    p = _person(store)
    _sent(store, p)
    _captcha(store, p, T0 + timedelta(days=1))
    st = _status(p, level=0)
    r = _runner(store, T0 + timedelta(days=3))
    assert _escalate(r, p, st) == st                     # observed only: nothing yet
    assert not _todos(store, p, TodoKind.COMPLAINT)
    _captcha(store, p, T0 + timedelta(days=2, hours=1))   # >= 24h later: confirmed
    st = _escalate(r, p, st)                              # still inside the legal window
    [c] = _todos(store, p, TodoKind.COMPLAINT)
    assert c.resume_token == f"complaint:{B.id}" and st.escalation_level == 4
    ev = _events(store, p, "escalated")[0]
    assert ev.detail["why"] == "obstruction" and ev.detail["kinds"] == ["captcha_on_request"]
    _escalate(r, p, st)                                    # once only
    assert len(_todos(store, p, TodoKind.COMPLAINT)) == 1
    _assert_events_pii_free(store, p)


def test_dry_run_obstruction_complaint_is_only_logged(store):
    p = _person(store)
    _captcha(store, p, T0)
    _captcha(store, p, T0 + timedelta(days=2))
    _escalate(_runner(store, T0 + timedelta(days=3), dry_run=True), p, _status(p))
    assert not _todos(store, p, TodoKind.COMPLAINT)
    assert _events(store, p, "escalation_due")[0].detail["why"] == "obstruction"


def test_deadline_missed_is_recorded_but_the_complaint_follows_the_window(store):
    p = _person(store)
    req = _sent(store, p)
    window = timedelta(days=3 + 15)
    r = _runner(store, T0 + timedelta(days=44))
    _escalate(r, p, _status(p, level=1, escalated=T0 + timedelta(days=30)))
    assert not ob.records(store, p.id, B.id)               # still inside the 45 days
    r = _runner(store, T0 + timedelta(days=46))
    st = _escalate(r, p, _status(p, level=1, escalated=T0 + timedelta(days=46) - window))
    [rec] = ob.records(store, p.id, B.id)
    assert (rec.kind, rec.confidence, rec.request_id, rec.surface) == \
        (K.DEADLINE_MISSED, "confirmed", req.id, "email")
    assert rec.legal_due_on == (T0 + timedelta(days=45)).date()
    assert st.escalation_level == 2                         # the next rung, not a complaint
    assert not _todos(store, p, TodoKind.COMPLAINT)
    _escalate(r, p, st)
    assert len(ob.records(store, p.id, B.id)) == 1


def test_a_confirmed_site_never_misses_its_deadline(store):
    p = _person(store)
    _sent(store, p)
    _escalate(_runner(store, T0 + timedelta(days=60)), p, _status(p, state=S.CONFIRMED))
    assert not ob.records(store, p.id, B.id)


# ------------------------------------------------------------------ WO-625 legal findings


def test_suppression_reply_is_the_done_path_never_a_denial(store):
    p = _person(store)
    _sent(store, p)
    msg = _mail("We were unable to locate your record for deletion. Your information has "
                "been suppressed from our search results.", T0 + timedelta(days=2))
    st = _verify(_runner(store, T0 + timedelta(days=3), [msg]), p, _status(p))
    assert st.state == S.CONFIRMED
    assert not ob.records(store, p.id, B.id)
    ev = _events(store, p, "reply_classified")[0]
    assert ev.detail == {"code": "confirmed", "suppressed": True}


def test_reports_suppression_ignores_negated_and_hedged_wording():
    from freemyid.engine.mail import reports_suppression
    assert reports_suppression("We have opted out your profile.")
    assert reports_suppression("Your record is now suppressed.")
    assert not reports_suppression("Your record has not been suppressed yet.")
    assert not reports_suppression("If you confirm, your data will be suppressed.")
    assert not reports_suppression("Your record has been suppressed?")
    assert not reports_suppression("")


def test_records_carry_no_statute_ids_until_the_law_data_maps_them(store):
    p = _person(store, ConsentBasis.AUTHORIZED_AGENT)
    _sent(store, p)
    _verify(_runner(store, T0 + timedelta(days=6),
                    [_mail("Your request has been denied.", T0 + timedelta(days=5))]),
            p, _status(p))
    [rec] = ob.records(store, p.id, B.id)
    assert rec.kind == K.AGENT_REFUSED and rec.statute_ids == []
    assert ob.statute_ids_for(K.CAPTCHA_ON_REQUEST, "CA", "optout_form") == []


def _request_letter(store, p, req):
    from freemyid.submitters import base as sbase
    ev = sbase.evidence(p.id, B.id, EvidenceKind.LETTER, "txt", request_id=req.id,
                        caption="opt_out letter")
    return store.save_evidence(ev, b"Subject: fake letter\n\nbody")


def test_new_records_list_the_requests_own_evidence_first(store):
    p = _person(store)
    req = _sent(store, p)
    letter = _request_letter(store, p, req)
    _verify(_runner(store, T0 + timedelta(days=6),
                    [_mail("Your request has been denied.", T0 + timedelta(days=5))]),
            p, _status(p))
    [rec] = ob.records(store, p.id, B.id)
    reply = next(e for e in store.list_evidence(p.id, B.id)
                 if e.kind == EvidenceKind.EMAIL_RECEIVED)
    assert rec.evidence_ids == [letter.id, reply.id]


def test_deadline_missed_record_lists_the_request_evidence(store):
    p = _person(store)
    req = _sent(store, p)
    letter = _request_letter(store, p, req)
    _escalate(_runner(store, T0 + timedelta(days=46)), p,
              _status(p, level=1, escalated=T0 + timedelta(days=28)))
    [rec] = ob.records(store, p.id, B.id)
    assert rec.kind == K.DEADLINE_MISSED and rec.evidence_ids == [letter.id]


def test_page_sighting_record_lists_the_request_evidence(store):
    p = _person(store)
    req = _sent(store, p, method=Method.WEB_FORM)
    letter = _request_letter(store, p, req)
    s = ob.record_sighting(
        store, profile_id=p.id, broker_id=B.id, state="IL", surface="optout_form",
        request_id=req.id,
        observation=ob.Observation(status=403, real_browser=True, observed_at=T0,
                                   html="<h1>Access denied</h1>", screenshot=b"png"))
    assert s.record.evidence_ids == [letter.id, *(e.id for e in s.evidence)]
