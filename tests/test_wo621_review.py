"""qa-security review of WO-621/622 (integrate/wo621 at 543dc34). Each test pins one finding
as a strict xfail; the fix flips it to a pass. Fake people and brokers only."""
from __future__ import annotations

import inspect
import time
from datetime import UTC, datetime, timedelta

import pytest

from freemyid.engine import obstruction as ob
from freemyid.models import Actor, Event, ObstructionKind
from freemyid.state import Escalation, EscalationDecision
from tests.test_bl_in_10_legal_window import B
from tests.test_wo622_reply_ladder import (
    T0,
    TodoKind,
    _escalate,
    _person,
    _runner,
    _sent,
    _status,
    _todos,
    _verify,
)

K = ObstructionKind
PID, BID = "0123456789abcdef0123456789abcdef", "fakefinder"


def _undated(body: str, n: int = 1) -> bytes:
    return (f"From: privacy@fakeb.example\r\nTo: removals@example.org\r\n"
            f"Subject: Re: request\r\nMessage-ID: <u{n}@fakeb.example>\r\n\r\n"
            f"{body}\r\n").encode()


@pytest.mark.xfail(strict=True, reason="SEC-621-1: an undated ID request is dated 'now' each "
                   "run, so after the person answers it becomes a false EXCESS_VERIFICATION")
def test_undated_original_id_request_is_not_a_broker_insisting(store):
    p = _person(store)
    _sent(store, p)
    first = _undated("Please verify your identity.")
    _verify(_runner(store, T0 + timedelta(days=4), [first]), p, _status(p))
    [todo] = _todos(store, p, TodoKind.ID_UPLOAD)
    store.save_todo(todo.model_copy(update={"done_at": T0 + timedelta(days=5)}))
    # the same, single message is still in the mailbox on the next run
    r = _runner(store, T0 + timedelta(days=10), [first])
    st = _verify(r, p, _status(p))
    assert not [x for x in ob.records(store, p.id, B.id)
                if x.kind == K.EXCESS_VERIFICATION]
    _escalate(r, p, st)
    assert not _todos(store, p, TodoKind.COMPLAINT)


def _sight(store, at, **kw):
    return ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                              surface="optout_form",
                              observation=ob.Observation(observed_at=at, **kw))


@pytest.mark.xfail(strict=True, reason="SEC-621-2: a 429 to the app's own client counts as the "
                   "first sighting of a real-browser BLOCKED_REQUEST")
def test_app_client_429_is_not_evidence_for_a_real_browser_block(store):
    _sight(store, T0, status=429, real_browser=False)
    s = _sight(store, T0 + timedelta(days=2), status=429, real_browser=True)
    assert s.record is None or s.record.confidence == "observed"


@pytest.mark.xfail(strict=True, reason="SEC-621-2: app-client 403s (not_real_browser) count "
                   "toward UNAVAILABLE")
def test_app_client_403s_do_not_count_toward_unavailable(store):
    _sight(store, T0, status=403, real_browser=False)
    _sight(store, T0 + timedelta(days=4), status=403, real_browser=False)
    s = _sight(store, T0 + timedelta(days=8), status=503, real_browser=True)
    assert s.result.verdict == ob.Verdict.TRANSIENT


def _timed(html: str) -> float:
    t = time.perf_counter()
    ob.classify_obstruction("optout_form", ob.Observation(html=html, status=200))
    return time.perf_counter() - t


@pytest.mark.xfail(strict=True, reason="SEC-621-3: _text (and browser.detect_challenge) strip "
                   "tags with a lazy <script.*?</script> regex: quadratic on unclosed tags")
def test_unclosed_script_tags_classify_in_linear_time():
    assert _timed("<script" * 10_000) < 0.5        # 70 KB; a real page cap is 5 MB


@pytest.mark.xfail(strict=True, reason="SEC-621-3: _ACCOUNT_MARKUP <input[^>]+type is "
                   "quadratic on unclosed <input tags")
def test_unclosed_input_tags_classify_in_linear_time():
    t = time.perf_counter()
    ob._ACCOUNT_MARKUP.search("<input " * 20_000)
    assert time.perf_counter() - t < 0.5


@pytest.mark.xfail(strict=True, reason="SEC-621-4: safe_url raises on an out-of-range port "
                   "from a broker redirect, aborting the capture half-way")
def test_safe_url_never_raises_on_a_bad_port():
    assert ob.safe_url("https://fakefinder.example:99999/optout?n=Jane") in (
        "", "https://fakefinder.example/optout")


@pytest.mark.xfail(strict=True, reason="SEC-621-5: a confirmed reply with a boilerplate "
                   "'call us at' line is classified PHONE_REQUIRED")
def test_confirmed_reply_with_a_contact_line_is_not_phone_required():
    c = ob.classify_obstruction("email", ob.Observation(
        reply_code="confirmed",
        html="We have removed your listing. Questions? Call us at our privacy line."))
    assert not c.is_obstruction


@pytest.mark.xfail(strict=True, reason="SEC-621-6: observe_page defaults after_grace=True, so "
                   "a caller that never waited gets CAPTCHA_ON_REQUEST, not PENDING")
def test_observe_page_does_not_assume_the_grace_period_passed():
    assert inspect.signature(ob.observe_page).parameters["after_grace"].default is False


@pytest.mark.xfail(strict=True, reason="SEC-621-7: a denial tied to an earlier request (an "
                   "older removal cycle) still skips a new request to the legal demand")
def test_old_denial_does_not_skip_a_new_requests_ladder(store):
    p = _person(store)
    old = _sent(store, p)
    rec = ob.merge_sighting(None, profile_id=p.id, broker_id=B.id, surface="email",
                            kind=K.REQUEST_DENIED, at=T0 + timedelta(days=5), state="IL",
                            request_id=old.id)
    ob.save_record(store, rec)
    _sent(store, p, at=T0 + timedelta(days=200))          # relisted, a fresh opt-out
    now = T0 + timedelta(days=230)
    r = _runner(store, now)
    st = _status(p).model_copy(update={"last_submitted_at": T0 + timedelta(days=200)})
    dec = EscalationDecision(Escalation.FOLLOW_UP, 1, now)
    assert r._denial_skip(p, B, st, dec).action == Escalation.FOLLOW_UP


@pytest.mark.xfail(strict=True, reason="CR-EE-A (SEC-621-8): records() reads only the newest "
                   "_EVENT_LIMIT events, so an older record vanishes and is re-created")
def test_records_survive_more_events_than_the_scan_limit(store, monkeypatch):
    monkeypatch.setattr(ob, "_EVENT_LIMIT", 10)
    rec = ob.merge_sighting(None, profile_id=PID, broker_id=BID, surface="email",
                            kind=K.REQUEST_DENIED, at=datetime(2026, 6, 1, tzinfo=UTC),
                            state="IL")
    ob.save_record(store, rec)
    for _ in range(10):
        store.log(Event(profile_id=PID, broker_id=BID, actor=Actor.ENGINE, action="noise"))
    assert [x.id for x in ob.records(store, PID, BID)] == [rec.id]
