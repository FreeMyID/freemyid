"""WO-621 BlockDetector: one test per row of docs/EVIDENCE_ENGINE.md section 5, plus capture
privacy, confidence merging and a grep test that the detector never interacts with a page.
Synthetic fixtures only (tests/fixtures/obstruction/): fake broker, fake person."""
from __future__ import annotations

import io
import itertools
import json
import re
import tokenize
from datetime import UTC, date, datetime, timedelta
from pathlib import Path

import pytest

from freemyid.engine import mail
from freemyid.engine import obstruction as ob
from freemyid.engine.obstruction import Observation, Verdict, classify_obstruction
from freemyid.models import EvidenceKind, ObstructionKind

FIX = Path(__file__).parent / "fixtures" / "obstruction"
T0 = datetime(2026, 6, 1, 12, 0, tzinfo=UTC)
PID, BID = "0123456789abcdef0123456789abcdef", "fakefinder"
K = ObstructionKind


def page(name: str) -> str:
    return (FIX / name).read_text()


def reply_code(name: str) -> str:
    return mail.classify_reply((FIX / name).read_bytes())


def obs(**kw) -> Observation:
    kw.setdefault("observed_at", T0)
    return Observation(**kw)


# ------------------------------------------------------------------ rule 1: surface


@pytest.mark.parametrize("name", ["captcha_recaptcha.html", "cloudflare_block.html",
                                  "account_login.html"])
def test_search_surface_is_never_an_obstruction(name):
    c = classify_obstruction("search", obs(html=page(name), status=403, real_browser=True,
                                           after_grace=True))
    assert c.verdict == Verdict.SEARCH and c.kind is None


def test_search_surface_sighting_stores_nothing(store):
    s = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                           surface="search",
                           observation=obs(html=page("captcha_recaptcha.html"),
                                           after_grace=True, real_browser=True))
    assert s.record is None and not s.evidence
    assert not store.list_evidence(PID) and not ob.records(store, PID)


# ------------------------------------------------------------------ section 5 rows


def test_row_ack_is_not_an_obstruction():
    c = classify_obstruction("optout_form", obs(html=page("ack.html"), status=200,
                                                form_submitted=True, acknowledged=True))
    assert c.verdict == Verdict.OK and c.kind is None


def test_row_404_after_request_means_rescan():
    c = classify_obstruction("optout_form", obs(status=404, after_request=True))
    assert c.verdict == Verdict.RESCAN and c.kind is None


@pytest.mark.parametrize("o", [
    {"status": 503, "html": page("server_error.html")}, {"status": 500},
    {"error": "timeout"}, {"error": "connection_reset"}])
def test_row_5xx_timeout_reset_is_transient(o):
    c = classify_obstruction("deletion_form", obs(real_browser=True, **o))
    assert c.verdict == Verdict.TRANSIENT and c.kind is None


def test_row_unavailable_only_after_three_failures_over_seven_days():
    two = (T0 - timedelta(days=8), T0 - timedelta(days=4))
    c = classify_obstruction("optout_form", obs(status=502, prior_failures=two))
    assert c.verdict == Verdict.OBSTRUCTION and c.kind == K.UNAVAILABLE
    short = (T0 - timedelta(days=3), T0 - timedelta(days=1))          # 3 in 3 days
    assert classify_obstruction("optout_form", obs(status=502, prior_failures=short)
                                ).verdict == Verdict.TRANSIENT
    one = (T0 - timedelta(days=9),)                                   # only 2 failures
    assert classify_obstruction("optout_form", obs(status=502, prior_failures=one)
                                ).verdict == Verdict.TRANSIENT


@pytest.mark.parametrize("o,why", [
    ({"error": "dns"}, "dns"), ({"html": page("seized.html"), "status": 200}, "seized"),
    ({"html": page("parked.html"), "status": 200}, "parked")])
def test_row_dns_seized_parked_means_gone(o, why):
    c = classify_obstruction("optout_form", obs(real_browser=True, **o))
    assert c.verdict == Verdict.GONE and c.kind is None and c.reason == why


@pytest.mark.parametrize("name,frames,vendor", [
    ("captcha_recaptcha.html", ("https://www.google.com/recaptcha/api2/anchor?k=x",),
     "recaptcha-v2"),
    ("captcha_hcaptcha.html", (), "hcaptcha"),
    ("captcha_turnstile.html", (), "turnstile")])
def test_row_challenge_after_grace_is_captcha_on_request(name, frames, vendor):
    c = classify_obstruction("optout_form", obs(html=page(name), frame_urls=frames,
                                                after_grace=True, real_browser=True))
    assert c.kind == K.CAPTCHA_ON_REQUEST and c.vendor == vendor


def test_challenge_inside_the_grace_period_is_only_pending():
    c = classify_obstruction("optout_form", obs(html=page("captcha_hcaptcha.html")))
    assert c.verdict == Verdict.PENDING and c.kind is None


def test_row_403_block_page_in_the_real_browser_is_blocked_request():
    hdr = {"Server": "cloudflare", "CF-RAY": "8f00-IAD"}
    c = classify_obstruction("optout_form", obs(html=page("cloudflare_block.html"),
                                                status=403, headers=hdr, real_browser=True))
    assert c.kind == K.BLOCKED_REQUEST and c.vendor == "cloudflare-block"


def test_403_in_the_apps_own_client_is_not_an_obstruction():
    c = classify_obstruction("optout_form", obs(status=403, real_browser=False))
    assert c.verdict == Verdict.TRANSIENT and c.kind is None


def test_429_is_transient_until_it_repeats_a_day_later():
    first = classify_obstruction("optout_form", obs(status=429, real_browser=True))
    assert first.verdict == Verdict.TRANSIENT
    same_run = (T0 - timedelta(minutes=5),)          # our own retry: never an obstruction
    assert classify_obstruction("optout_form", obs(status=429, real_browser=True,
                                                   prior_rate_limits=same_run)
                                ).verdict == Verdict.TRANSIENT
    later = (T0 - timedelta(hours=25),)
    c = classify_obstruction("optout_form", obs(status=429, real_browser=True,
                                                prior_rate_limits=later))
    assert c.kind == K.BLOCKED_REQUEST


def test_row_account_required():
    c = classify_obstruction("optout_form", obs(html=page("account_login.html"), status=200))
    assert c.kind == K.ACCOUNT_REQUIRED


def test_row_phone_required_on_a_form():
    c = classify_obstruction("optout_form", obs(html=page("phone_required.html"), status=200))
    assert c.kind == K.PHONE_REQUIRED


def test_row_phone_required_in_a_reply():
    raw = (FIX / "reply_phone.eml").read_text()
    c = classify_obstruction("email", obs(reply_code=reply_code("reply_phone.eml"),
                                          html=raw))
    assert c.kind == K.PHONE_REQUIRED


def test_row_needs_id_is_excess_verification_only_when_the_broker_insists():
    code = reply_code("reply_needs_id.eml")
    assert code == "needs_id"
    first = classify_obstruction("email", obs(reply_code=code))
    assert first.verdict == Verdict.REPLY and first.kind is None
    again = classify_obstruction("email", obs(reply_code=reply_code(
        "reply_needs_id_again.eml"), insisted=True))
    assert again.kind == K.EXCESS_VERIFICATION


@pytest.mark.parametrize("agent,kind", [(False, K.REQUEST_DENIED), (True, K.AGENT_REFUSED)])
def test_row_denied_reply(agent, kind):
    code = reply_code("reply_denied.eml")
    assert code == "denied"
    assert classify_obstruction("email", obs(reply_code=code, as_agent=agent)).kind == kind


def test_row_deadline_missed():
    due = date(2026, 7, 16)
    late = datetime(2026, 7, 16, 9, tzinfo=UTC)
    assert classify_obstruction("email", obs(legal_due_on=due, observed_at=late)
                                ).kind == K.DEADLINE_MISSED
    early = late - timedelta(days=1)
    assert classify_obstruction("email", obs(legal_due_on=due, observed_at=early)
                                ).kind is None
    assert classify_obstruction("email", obs(legal_due_on=due, observed_at=late,
                                             confirmed=True)).kind is None


# ------------------------------------------------------------------ capture


def _blocked(at=T0, **kw):
    return obs(html=page("cloudflare_block.html"), status=403, real_browser=True,
               screenshot=b"\x89PNG fake", observed_at=at,
               headers={"Server": "cloudflare", "CF-RAY": "8f00", "Set-Cookie": "sid=SECRET",
                        "Authorization": "Bearer SECRET", "Cookie": "a=SECRET",
                        "WWW-Authenticate": "Basic SECRET", "X-Datadome-Cid": "SECRET"},
               final_url="https://user:pw@fakefinder.example/optout/done?token=SECRET#f",
               redirect_chain=("https://fakefinder.example/optout?name=Jane+Testperson",),
               request_fields={"full_name": "Jane Q Testperson", "zip": "62704"}, **kw)


def test_capture_saves_html_screenshot_and_block_capture(store):
    s = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="il",
                           surface="optout_form", observation=_blocked())
    kinds = sorted(e.kind for e in s.evidence)
    assert kinds == sorted([EvidenceKind.HTML, EvidenceKind.SCREENSHOT,
                            EvidenceKind.BLOCK_CAPTURE])
    for e in s.evidence:
        assert e.relpath.startswith(f"{PID}/{BID}/")
    assert s.record is not None and s.record.state == "IL"
    assert set(s.record.evidence_ids) == {e.id for e in s.evidence}


def test_block_capture_holds_no_cookies_auth_tokens_queries_or_values(store):
    s = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                           surface="optout_form", observation=_blocked())
    cap = next(e for e in s.evidence if e.kind == EvidenceKind.BLOCK_CAPTURE)
    raw = store.read_evidence(cap).decode()
    assert "SECRET" not in raw and "Testperson" not in raw and "62704" not in raw
    assert "pw@" not in raw and "#f" not in raw and "?" not in raw
    data = json.loads(raw)
    assert set(data["headers"]) == {"server", "cf-ray"}
    assert data["final_url"] == "https://fakefinder.example/optout/done"
    assert data["redirect_chain"] == ["https://fakefinder.example/optout"]
    assert data["request"]["fields"] == [{"name": "full_name", "length": 17},
                                         {"name": "zip", "length": 5}]
    assert data["status"] == 403 and data["kind"] == "blocked_request"
    assert data["observed_at"] == T0.isoformat()


def test_record_events_hold_no_capture_details(store):
    ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                       surface="optout_form", observation=_blocked())
    for e in store.events(PID, BID):
        text = json.dumps(e.detail)
        for bad in ("http:", "https", "fakefinder.example", "cf-ray", "8f00", "SECRET", "Testperson",
                    "full_name", "62704"):
            assert bad not in text, (e.action, bad)


# ------------------------------------------------------------------ merge / confidence


def test_technical_kind_is_confirmed_by_a_sighting_24h_later(store):
    s1 = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                            surface="optout_form", observation=_blocked())
    assert s1.record.confidence == "observed"
    s2 = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                            surface="optout_form",
                            observation=_blocked(at=T0 + timedelta(hours=12)))
    assert s2.record.id == s1.record.id and s2.record.confidence == "observed"
    s3 = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                            surface="optout_form",
                            observation=_blocked(at=T0 + timedelta(hours=30)))
    assert s3.record.id == s1.record.id and s3.record.confidence == "confirmed"
    assert len(s3.record.observed_at) == 3 and len(s3.record.evidence_ids) == 9
    assert [r.id for r in ob.records(store, PID, BID)] == [s1.record.id]


def test_reply_kinds_are_confirmed_at_once(store):
    s = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL", surface="email",
                           observation=obs(reply_code="denied"), request_id="1" * 32)
    assert s.record.kind == K.REQUEST_DENIED and s.record.confidence == "confirmed"


def test_transient_failures_build_up_to_unavailable(store):
    for d in (0, 4):
        s = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                               surface="optout_form",
                               observation=obs(status=503, observed_at=T0 + timedelta(days=d)))
        assert s.result.verdict == Verdict.TRANSIENT and s.record is None
    s = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                           surface="optout_form",
                           observation=obs(status=503, observed_at=T0 + timedelta(days=8)))
    assert s.record.kind == K.UNAVAILABLE and s.record.confidence == "confirmed"
    assert len(s.record.observed_at) == 3


def test_a_success_resets_the_failure_history(store):
    for d in (0, 4):
        ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                           surface="optout_form",
                           observation=obs(status=503, observed_at=T0 + timedelta(days=d)))
    ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL", surface="optout_form",
                       observation=obs(status=200, form_submitted=True, acknowledged=True,
                                       observed_at=T0 + timedelta(days=5)))
    s = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                           surface="optout_form",
                           observation=obs(status=503, observed_at=T0 + timedelta(days=8)))
    assert s.record is None


def test_repeated_429_on_later_days_becomes_a_confirmed_block(store):
    for h in (0, 1):                                   # same-day retries: transient
        s = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                               surface="optout_form",
                               observation=obs(status=429, real_browser=True,
                                               observed_at=T0 + timedelta(hours=h)))
        assert s.record is None
    s = ob.record_sighting(store, profile_id=PID, broker_id=BID, state="IL",
                           surface="optout_form",
                           observation=obs(status=429, real_browser=True,
                                           observed_at=T0 + timedelta(hours=26)))
    assert s.record.kind == K.BLOCKED_REQUEST and s.record.confidence == "confirmed"


def test_record_lists_are_capped():
    rec = None
    for i in range(80):
        rec = ob.merge_sighting(rec, profile_id=PID, broker_id=BID, surface="optout_form",
                                kind=K.BLOCKED_REQUEST, at=T0 + timedelta(days=i), state="IL",
                                evidence_ids=[f"{i:032x}"])
    assert len(rec.observed_at) == ob.MAX_LIST and len(rec.evidence_ids) == ob.MAX_LIST
    assert rec.observed_at[0] == T0 and rec.evidence_ids[0] == "0" * 32
    assert rec.observed_at[-1] == T0 + timedelta(days=79)


def test_naive_times_become_utc():
    rec = ob.merge_sighting(None, profile_id=PID, broker_id=BID, surface="email",
                            kind=K.REQUEST_DENIED, at=datetime(2026, 6, 1, 12), state="IL")
    assert rec.observed_at[0].tzinfo is not None


# ------------------------------------------------------------------ never interacts

_BANNED_CALLS = {
    "click", "dblclick", "fill", "press", "tap", "hover", "focus", "check", "uncheck",
    "select_option", "set_input_files", "dispatch_event", "evaluate", "goto", "reload",
    "go_back", "mouse", "keyboard", "wait_for_selector", "wait_for_function",
    "wait_for_timeout", "wait_for_load_state", "wait_for_event", "wait_for_url",
    "route", "set_extra_http_headers", "add_init_script", "solve", "retry", "sleep",
    "type", "scroll_into_view_if_needed", "mouse_wheel",
}


def _code_tokens(path: Path) -> list[tokenize.TokenInfo]:
    src = path.read_text()
    return [t for t in tokenize.generate_tokens(io.StringIO(src).readline)
            if t.type not in (tokenize.COMMENT, tokenize.STRING)]


def test_obstruction_never_clicks_types_fills_waits_or_retries():
    path = Path(ob.__file__)
    toks = _code_tokens(path)
    bad = []
    for prev, tok in itertools.pairwise(toks):
        if tok.type == tokenize.NAME and prev.string == "." and tok.string in _BANNED_CALLS:
            bad.append(f"{tok.start[0]}:{tok.string}")
        if tok.type == tokenize.NAME and re.fullmatch(r"(retry|retries|solve\w*|captcha_solver"
                                                      r"|stealth\w*|user_agent|proxy\w*)",
                                                      tok.string):
            bad.append(f"{tok.start[0]}:{tok.string}")
    assert not bad, bad
    assert "asyncio" not in path.read_text()        # no sleeps, no waiting for a solve
