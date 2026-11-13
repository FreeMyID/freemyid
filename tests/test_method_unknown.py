"""Method.UNKNOWN: "listed; no removal route sourced yet" (roadmap 0.7, 800+ brokers).

Such a site is never actionable: no Automatic form, no email (sent, queued or drafted), no
letter. The person gets one calm "check this site by hand" card instead. Fake brokers on
*.example, fake people, nothing is sent (FakeMailer), no browser starts.
"""
from __future__ import annotations

import importlib.util
import sys
from datetime import date

import pytest
import yaml
from pydantic import ValidationError

from freemyid import config as cfgmod
from freemyid.engine import exposure, tiers
from freemyid.engine.mail import FakeMailer
from freemyid.engine.runner import Runner, run
from freemyid.models import (
    Broker,
    EmailMode,
    ListingState,
    MailboxConfig,
    Method,
    Registry,
    Tier,
    TodoKind,
)
from freemyid.submitters import assisted
from tests.conftest import ROOT, make_profile

UNKNOWN = {
    "id": "fakeunknown", "name": "Fake Unknown Route", "url": "https://fakeunknown.example/",
    "category": "data_broker", "domains": ["fakeunknown.example"], "method": "unknown",
}
# The same site with everything that would tempt the engine to act: a verified real form,
# an opt-out page and a privacy address. Method UNKNOWN still wins.
TEMPTING = {
    **UNKNOWN,
    "opt_out_url": "https://fakeunknown.example/optout",
    "opt_out_email": "privacy@fakeunknown.example",
    "verification_status": "verified",
    "source_urls": ["https://fakeunknown.example/privacy"], "last_verified": "2026-10-01",
    "form": [{"action": "goto", "url": "https://fakeunknown.example/optout"},
             {"action": "fill", "selector": "#email", "value": "{{ mailbox.address }}"},
             {"action": "submit", "selector": "button.submit"}],
}
EMAIL = {
    "id": "fakemail", "name": "Fake Mail Broker", "url": "https://fakemail.example/",
    "category": "data_broker", "domains": ["fakemail.example"], "method": "email",
    "opt_out_email": "privacy@fakemail.example",
}


def _mailbox() -> MailboxConfig:
    return MailboxConfig(address="removals@example.com", provider="gmail",
                         imap_host="imap.example.com", smtp_host="smtp.example.com",
                         username="removals@example.com")


def _registry(*brokers: dict) -> Registry:
    return Registry.model_validate({"version": "t", "updated": "2026-11-13",
                                    "brokers": list(brokers)})


# ------------------------------------------------------------------ model


def test_unknown_needs_no_route_fields():
    b = Broker.model_validate(UNKNOWN)
    assert b.method is Method.UNKNOWN and Method("unknown") is Method.UNKNOWN
    assert b.opt_out_url is None and b.opt_out_email is None


def test_unknown_is_not_an_alternative_route():
    with pytest.raises(ValidationError, match="unknown"):
        Broker.model_validate({**EMAIL, "alt_methods": ["unknown"]})
    with pytest.raises(ValidationError, match="unknown"):
        Broker.model_validate({**UNKNOWN, "alt_methods": ["email"],
                               "opt_out_email": "privacy@fakeunknown.example"})


def test_schema_lists_unknown():
    assert "unknown" in Registry.model_json_schema()["$defs"]["Method"]["enum"]


# ------------------------------------------------------------------ tiers


@pytest.mark.parametrize("data", [UNKNOWN, TEMPTING])
def test_unknown_is_never_automatic_or_email(data):
    b = Broker.model_validate(data)
    prof = make_profile(mailbox=_mailbox())
    cfg = cfgmod.load()
    assert not tiers.has_email_route(b)
    assert not tiers.automatic_eligible(b, prof, cfg)
    assert tiers.tier_for(b, prof, cfg) is Tier.ASSISTED
    assert tiers.tier_reason(b, prof, cfg) == "no_email_route"
    value_only = make_profile(mailbox=_mailbox(), removal_scope="email")
    assert tiers.tier_for(b, value_only, cfg) is Tier.ASSISTED


def test_covered_site_of_an_unknown_parent_is_not_actionable():
    reg = _registry(TEMPTING, {**EMAIL, "covered_by": "fakeunknown"})
    child = reg.get("fakemail")
    prof = make_profile(mailbox=_mailbox())
    assert tiers.tier_for(child, prof, registry=reg) is Tier.ASSISTED


# ------------------------------------------------------------------ the card


@pytest.mark.parametrize("data", [UNKNOWN, TEMPTING])
def test_unknown_gets_a_check_by_hand_card(data):
    b = Broker.model_validate(data)
    for prof in (make_profile(), make_profile(mailbox=_mailbox()),
                 make_profile(removal_scope="email")):
        t = assisted.todo_for(prof, b, [], None)
        assert t.kind is TodoKind.ASSISTED_OPT_OUT
        assert t.title.startswith("Check ") and "by hand" in t.title
        assert "does not know how" in t.body and "Never pay" in t.body
        assert t.links == [str(b.opt_out_url or b.url)]
        assert "Letter" not in (t.copy_fields or {})


# ------------------------------------------------------------------ AUTO mode end to end


def test_auto_mode_never_submits_or_emails_an_unknown_site(store, monkeypatch):
    cfg = cfgmod.load().model_copy(update={"real_submissions_enabled": True})
    reg = _registry(TEMPTING, EMAIL)
    prof = make_profile(mailbox=_mailbox(), email_mode=EmailMode.AUTO)
    store.save_profile(prof)

    async def no_browser(self):           # the Automatic tier must never be reached
        raise AssertionError("browser started for an unknown-route site")
    monkeypatch.setattr(Runner, "browser", no_browser)
    mailer = FakeMailer()
    for _ in range(3):                    # first run, re-run, re-run (escalation timers)
        run(store, reg, [prof], scan_only=False, dry_run=False, interactive=False,
            notifier=None, state_laws={}, cfg=cfg, mailer=mailer)

    assert store.list_requests(prof.id, "fakeunknown") == []          # nothing sent/queued
    assert all("fakeunknown" not in str(m) for m in mailer.sent)
    assert store.list_requests(prof.id, "fakemail")                    # AUTO mode was live
    st = store.get_status(prof.id, "fakeunknown")
    assert st.tier is Tier.ASSISTED and st.state is ListingState.NEEDS_HUMAN
    cards = store.list_todos(prof.id, broker_ids=["fakeunknown"])
    assert len(cards) == 1 and "by hand" in cards[0].title


def test_outbox_refuses_to_queue_mail_to_an_unknown_site(store):
    from freemyid.engine import outbox
    prof = make_profile(mailbox=_mailbox(), email_mode=EmailMode.AUTO)
    store.save_profile(prof)
    with pytest.raises(outbox.OutboxError, match="no known removal route"):
        outbox.queue_email(store, prof, Broker.model_validate(TEMPTING), [], dry_run=False,
                           mailer=FakeMailer())
    assert store.list_requests(prof.id) == []


def test_no_mailbox_run_drafts_no_letter_for_an_unknown_site(store):
    reg = _registry(TEMPTING)
    prof = make_profile()
    store.save_profile(prof)
    run(store, reg, [prof], scan_only=False, dry_run=True, interactive=False,
        notifier=None, state_laws={})
    assert store.list_requests(prof.id, "fakeunknown") == []
    kinds = {t.kind for t in store.list_todos(prof.id, broker_ids=["fakeunknown"])}
    assert kinds == {TodoKind.ASSISTED_OPT_OUT}


# ------------------------------------------------------------------ exposure


def test_exposure_counts_an_unknown_site_by_its_search_not_its_route(store):
    """Whether a site lists you does not depend on how it takes removals: an UNKNOWN site
    with a search page is listed for checking (by hand, with no parser), one without is not
    claimed as checked."""
    searchable = {**UNKNOWN, "search_url_pattern":
                  "https://fakeunknown.example/name/{first}-{last}"}
    reg = _registry(searchable, {**UNKNOWN, "id": "fakeunknown2",
                                 "url": "https://fakeunknown2.example/",
                                 "domains": ["fakeunknown2.example"]})
    prof = make_profile()
    store.save_profile(prof)
    assert [b.id for b in exposure.scan_brokers(reg, prof)] == ["fakeunknown"]
    res = exposure.scan_exposure(store, prof.id, registry=reg, offline=True)
    assert [(e.broker_id, e.status) for e in res.entries] == [("fakeunknown", "check_by_hand")]
    assert res.coverage.check_by_hand == 1 and res.coverage.sites_total == 1


# ------------------------------------------------------------------ tools/registry_health.py


def _registry_health():
    spec = importlib.util.spec_from_file_location("registry_health",
                                                  ROOT / "tools" / "registry_health.py")
    assert spec and spec.loader
    rh = importlib.util.module_from_spec(spec)
    sys.modules["registry_health"] = rh       # dataclasses look the module up
    spec.loader.exec_module(rh)
    return rh


def test_registry_health_warns_not_errors_on_unknown(tmp_path):
    rh = _registry_health()
    def cited(b: dict) -> dict:
        return {**b, "source_urls": [f"https://{b['domains'][0]}/privacy"],
                "last_verified": date(2026, 10, 1)}
    p = tmp_path / "reg.yaml"
    p.write_text(yaml.safe_dump({"version": "t", "updated": date(2026, 11, 13),
                                 "brokers": [cited(UNKNOWN), cited(EMAIL)]}),
                 encoding="utf-8")
    out = rh.check_offline(p, today=date(2026, 11, 13))
    assert [f for f in out if f.level == rh.ERROR] == []
    assert [(f.broker, f.check) for f in out if f.level == rh.WARN] == \
        [("fakeunknown", "no_route")]
