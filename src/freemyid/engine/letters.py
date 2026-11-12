"""Letter / email / call-script rendering from jinja2 templates in freemyid/templates/.

`render(template, **vars) -> str` is the CLI-facing entry point (interfaces.py).
`letter_vars(...)` builds the variable set with DATA MINIMIZATION: only fields the broker's
listings already show (Listing.shown_fields) plus the removal mailbox are included.

Every email template starts with a `Subject: ...` line; `split_subject` separates it.
"""
from __future__ import annotations

from datetime import date, datetime, timedelta
from pathlib import Path
from typing import Any
from unicodedata import category

from jinja2 import FileSystemLoader, StrictUndefined
from jinja2.sandbox import SandboxedEnvironment

from ..models import Broker, Listing, Profile, ProfileField, StateLaw
from .matcher import STATE_NAMES

TEMPLATES_DIR = Path(__file__).resolve().parent.parent / "templates"
TEMPLATES = ("generic_removal", "ccpa", "state_privacy", "follow_up", "legal_demand",
             "postal_letter", "phone_script", "value_removal", "verification_reply")
_ALIASES = {"generic": "generic_removal", "cpra": "ccpa", "california": "ccpa",
            "state": "state_privacy"}

_env = SandboxedEnvironment(loader=FileSystemLoader(str(TEMPLATES_DIR)),
                            undefined=StrictUndefined, autoescape=False,
                            trim_blocks=True, lstrip_blocks=True, keep_trailing_newline=True)


def _safe_text(value: str, *, keep_newlines: bool = False) -> str:
    """Replace control and Unicode line-separator characters before template output."""
    if keep_newlines:
        value = value.replace("\r\n", "\n")
    safe: list[str] = []
    for char in value:
        if category(char) in {"Cc", "Cf", "Zl", "Zp"}:
            safe.append("\n" if keep_newlines and char == "\n" else " ")
        else:
            safe.append(char)
    return "".join(safe)


def _safe_value(value: Any, *, keep_newlines: bool = False) -> Any:
    if isinstance(value, str):
        return _safe_text(value, keep_newlines=keep_newlines)
    if isinstance(value, list):
        return [_safe_value(item) for item in value]
    if isinstance(value, tuple):
        return tuple(_safe_value(item) for item in value)
    if isinstance(value, dict):
        return {key: _safe_value(item) for key, item in value.items()}
    return value


def _resolve(template: str) -> str:
    name = template.removesuffix(".j2").removesuffix(".txt")
    name = _ALIASES.get(name, name)
    if name not in TEMPLATES:
        raise ValueError(f"unknown template {template!r}")
    return f"{name}.txt.j2"


def render(template: str, **vars: Any) -> str:
    """Render a named template. Missing variables raise (StrictUndefined)."""
    defaults: dict[str, Any] = {
        "listing_urls": [], "city": None, "state": None, "age": None, "phone": None,
        "broker_phone": None,
        "statute_name": None, "citation": None, "response_days": None,
        "original_request_date": None, "response_deadline": None, "reference": None,
        "reply_requested_days": None, "reply_requested_by": None,
        "broker_postal": None, "complaint_urls": [], "today": date.today().isoformat(),
        "is_agent": False, "is_follow_up": False, "agent_name": None,
        "street_address": None, "zip": None,
        "extension_days": None, "verification_rules": [], "state_name": None,
    }
    defaults.update(vars)
    safe_defaults = {
        key: _safe_value(value, keep_newlines=key == "broker_postal")
        for key, value in defaults.items()
    }
    return _env.get_template(_resolve(template)).render(**safe_defaults)


# Plain-words verification rules, per state, quoted in a letter ONLY when that state's law
# is cited (the letter_vars state_law is already engine.outbox.effective_law's result).
# Source: brokers/state_law_deletion_matrix.yaml common_rules.verification and
# .data_obtained_from_third_parties, both `evidence: statute_text` (2026-11-07):
# Va. Code 59.1-577; Minn. Stat. 325M.14 subd. 4(h), 4(k); KRS 367.3615(3)(d), (3)(e)
# (matrix 2026.11.07.2); oag.ca.gov/privacy/ccpa.
# Keep this in step with the matrix; never add a state whose text was not checked.
_VERIFY_LIMIT = ("If you cannot confirm who I am with reasonable effort, the law does not "
                 "require you to act until you can. If you need more to confirm it, please "
                 "ask me only for the information you reasonably need.")
_SUPPRESS_OK = ("If you got my data from someone else, you may keep a minimal record "
                "only so that it stays deleted.")
_MN_OPT_OUT = ("My request to stop selling my data and using it for targeted advertising "
               "generally does not need to be verified. You may refuse it only if you have "
               "a documented, good-faith belief that it is fraudulent.")
VERIFICATION_RULES: dict[str, list[str]] = {
    "VA": [_VERIFY_LIMIT, _SUPPRESS_OK],
    "MN": [_VERIFY_LIMIT, _MN_OPT_OUT, _SUPPRESS_OK],
    "KY": [_VERIFY_LIMIT, _SUPPRESS_OK],
}
AGENT_RULES: dict[str, str] = {
    "CA": "California lets an authorized agent make this request for me. The agent can "
          "be a person or a business registered with the California Secretary of State.",
}


def split_subject(text: str) -> tuple[str, str]:
    first, _, rest = text.partition("\n")
    if first.lower().startswith("subject:"):
        subject = _safe_text(first.split(":", 1)[1]).strip()
        # Python's email headers decode RFC 2047 encoded words on assignment, so a value
        # like "=?utf-8?q?=0D=0ABcc:...?=" would turn into a different Subject than the
        # one the person approved. Break the "=?" opener so the subject stays literal.
        subject = subject.replace("=?", "= ?")
        return subject, rest.lstrip("\n")
    return "Personal data deletion request", text


def choose_template(state_law: StateLaw | None) -> str:
    """Initial-request template family for a law that is ALREADY known to apply and be in
    effect (see engine.outbox.effective_law): ccpa for CA, state_privacy for another state
    with a statute, generic_removal otherwise."""
    if state_law is None:
        return "generic_removal"
    if state_law.state.upper() == "CA":
        return "ccpa"
    return "state_privacy" if state_law.statute_name else "generic_removal"


def value_letter_vars(profile: Profile, broker: Broker, listings: list[Listing], *,
                      follow_up: bool = False,
                      original_request_date: datetime | None = None,
                      reference: str | None = None) -> dict[str, Any]:
    """BL-IN-08 phone-only / email-only letter: the values to delete (only with the
    matching explicit permission), the listing URLs and the removal mailbox. Never the
    person's name, address or the other kind of value."""
    from ..models import RemovalScope
    if profile.removal_scope == RemovalScope.PHONE:
        allowed = profile.permissions.allow_phone_disclosure
        values, label, noun = profile.phones, "a phone number", "phone number(s)"
    elif profile.removal_scope == RemovalScope.EMAIL:
        allowed = profile.permissions.allow_email_disclosure
        values, label, noun = profile.emails, "an email address", "email address(es)"
    else:
        raise ValueError("value_letter_vars is only for phone/email-only removals")
    if not allowed:
        raise ValueError("this removal needs permission to share the value")
    return {
        "values": list(values), "value_label": label, "value_noun": noun,
        "broker_name": broker.name, "listing_urls": [li.url for li in listings],
        "mailbox": profile.mailbox.address if profile.mailbox else None,
        "is_follow_up": follow_up, "reference": reference,
        "original_request_date": original_request_date.date().isoformat()
        if original_request_date else None,
    }


def letter_vars(profile: Profile, broker: Broker, listings: list[Listing],
                state_law: StateLaw | None = None, *,
                original_request_date: datetime | None = None,
                reference: str | None = None, today: date | None = None) -> dict[str, Any]:
    """Variables for templates, limited to what the listings already show.

    If there are no listings (blind request to a non-searchable broker) only the name and
    the removal mailbox are included.
    """
    today = today or date.today()
    shown: set[ProfileField] = {f for li in listings for f in li.shown_fields}
    cur = next((a for a in profile.addresses if a.current), profile.addresses[0])
    v: dict[str, Any] = {
        # SEC-29: middle name / suffix only if the listing itself shows the middle name
        "name": profile.name.full if ProfileField.MIDDLE_NAME in shown
        else f"{profile.name.first} {profile.name.last}",
        "broker_name": broker.name,
        "broker_phone": broker.phone,
        "listing_urls": [li.url for li in listings],
        "mailbox": profile.mailbox.address if profile.mailbox else None,
        "today": today.isoformat(),
        "is_agent": profile.consent.basis.value != "self",
        "agent_name": profile.consent.attested_by
        if profile.consent.basis.value != "self" else None,
    }
    if ProfileField.CITY in shown:
        v["city"] = cur.city
    if ProfileField.STATE in shown:
        v["state"] = cur.state
    if ProfileField.AGE in shown:
        # SEC-115: the age the listing shows, never the person's real (computed) age
        from ..submitters.base import shown_age
        v["age"] = shown_age(listings)
    if ProfileField.STREET_ADDRESS in shown and cur.street:
        v["street_address"] = cur.street
    if ProfileField.ZIP in shown and cur.zip:
        v["zip"] = cur.zip
    if ProfileField.PHONE in shown and profile.permissions.allow_phone_disclosure and \
            profile.phones:
        v["phone"] = profile.phones[0]
    if state_law:
        v["statute_name"] = state_law.statute_name
        v["citation"] = state_law.citation
        v["response_days"] = state_law.response_days
        v["extension_days"] = state_law.extension_days
        st = state_law.state.upper()
        rules = list(VERIFICATION_RULES.get(st, []))
        if profile.consent.basis.value == "authorized_agent" and st in AGENT_RULES:
            rules.append(AGENT_RULES[st])
        v["verification_rules"] = rules
        v["state_name"] = STATE_NAMES.get(state_law.state, state_law.state)
        v["complaint_urls"] = [str(u) for u in [state_law.ag_complaint_url,
                                                *state_law.other_complaint_urls] if u]
    if original_request_date:
        v["original_request_date"] = original_request_date.date().isoformat()
        start = original_request_date.date()
        # SEC-90: a legal due date only from a VERIFIED window (effective_law has already
        # dropped response_days unless the matrix evidence is statute_text). Otherwise the
        # letter only says when we hoped for a reply, never that one was owed.
        if state_law and state_law.response_days:
            v["response_deadline"] = (start + timedelta(days=state_law.response_days)
                                      ).isoformat()
        elif broker.typical_processing_days:
            v["reply_requested_days"] = broker.typical_processing_days
            v["reply_requested_by"] = (start + timedelta(
                days=broker.typical_processing_days)).isoformat()
    if reference:
        v["reference"] = reference
    if broker.postal:
        v["broker_postal"] = "\n".join([broker.postal.recipient, *broker.postal.lines])
    return v
