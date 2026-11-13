"""Shared data contracts for Free My ID.

OWNER: orchestrator. Other agents must not edit this file; send change requests instead.

Everything here is plain data (pydantic v2). No I/O, no network, no Playwright.
"""
from __future__ import annotations

import re
import string
import uuid
from collections import Counter
from datetime import UTC, date, datetime, timedelta
from enum import StrEnum
from pathlib import PurePosixPath
from typing import Annotated, Any, Literal
from urllib.parse import urlsplit

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    HttpUrl,
    PrivateAttr,
    field_validator,
    model_validator,
)


def utcnow() -> datetime:
    return datetime.now(UTC)


def new_id() -> str:
    return uuid.uuid4().hex


# SEC-02: ids end up in filesystem paths (evidence/<profile_id>/...), so they are constrained.
Id = Annotated[str, Field(pattern=r"^[0-9a-f]{32}$")]
BrokerId = Annotated[str, Field(pattern=r"^[a-z0-9_]{1,64}$")]


def _safe_relpath(v: str | None) -> str | None:
    if v is None:
        return v
    if not v or "\\" in v or "\x00" in v:
        raise ValueError("relpath must be a non-empty POSIX relative path")
    p = PurePosixPath(v)
    if p.is_absolute() or any(part in ("..", "") for part in v.split("/")):
        raise ValueError("relpath must be relative and must not contain '..'")
    return v


# SEC-07: hosts a (remotely updatable) registry may name. Public suffixes / shared hosting
# would make NetPolicy allow unrelated sites.
_HOST_RE = re.compile(r"^(?=.{4,253}$)(?:[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?\.)+[a-z]{2,63}$")
_SHARED_SUFFIXES = frozenset({
    "github.io", "githubusercontent.com", "gitlab.io", "herokuapp.com", "appspot.com",
    "cloudfront.net", "amazonaws.com", "azurewebsites.net", "blogspot.com", "netlify.app",
    "vercel.app", "pages.dev", "workers.dev", "web.app", "firebaseapp.com", "co.uk", "com.au",
    "co.nz", "co.jp", "com.br", "co.in",
})
_SEARCH_PLACEHOLDERS = frozenset(
    {"first", "last", "middle", "city", "state", "state_name", "zip", "phone"})
#: BL-IN-08 reverse-lookup patterns: {phone_digits} 2175550142, {phone_dashed} 217-555-0142,
#: {email} URL-encoded address.
_PHONE_SEARCH_PLACEHOLDERS = frozenset({"phone_digits", "phone_dashed"})
_EMAIL_SEARCH_PLACEHOLDERS = frozenset({"email"})
_SUBMITTER_RE = re.compile(r"^freemyid\.submitters\.[a-z0-9_.]+:[A-Za-z_][A-Za-z0-9_]*$")
# SEC-35: "(a+)+", "(a*)*", "(a{1,9})+", "(a|aa)+" style groups followed by a quantifier
_NESTED_QUANT_RE = re.compile(r"\((?:[^()\\]|\\.)*(?:[+*}]|\|)(?:[^()\\]|\\.)*\)[+*{]")
# SEC-31: input#id or input[name="x"] only
_SAFE_CHECKBOX_RE = re.compile(r"input(?:#[A-Za-z][\w-]{0,63}|\[name=\"[\w.\[\]-]{1,64}\"\])")
_ROBOTISH_RE = re.compile(r"robot|human|bot\b|captcha|verif|recaptcha|hcaptcha|turnstile", re.IGNORECASE)


def _check_host(h: str) -> str:
    if not _HOST_RE.match(h) or h in _SHARED_SUFFIXES:
        raise ValueError(f"invalid or shared-suffix hostname: {h!r}")
    return h


def _host_in(host: str | None, domains: list[str]) -> bool:
    if not host:
        return False
    host = host.lower().rstrip(".")
    return any(host == d or host.endswith("." + d) for d in domains)


class _Base(BaseModel):
    model_config = ConfigDict(extra="forbid", validate_assignment=True)


# --------------------------------------------------------------------------- enums


class Method(StrEnum):
    WEB_FORM = "web_form"
    EMAIL = "email"
    POSTAL = "postal"
    PHONE = "phone"
    ACCOUNT_REQUIRED = "account_required"
    #: listed; no removal route sourced yet. Never actionable: no form, email or letter;
    #: the person gets a "check this site by hand" card (engine/tiers.py, assisted.todo_for)
    UNKNOWN = "unknown"


class BrokerCategory(StrEnum):
    PEOPLE_SEARCH = "people_search"
    BACKGROUND_CHECK = "background_check"
    DATA_BROKER = "data_broker"          # B2B / marketing data (Acxiom, Epsilon, ...)
    RISK_DATA = "risk_data"              # LexisNexis-style identity/risk data
    FAMILY_TREE = "family_tree"
    PHONE_LOOKUP = "phone_lookup"
    OTHER = "other"


class VerificationStatus(StrEnum):
    VERIFIED = "verified"        # opt-out URL loaded live and matched the cited source
    UNVERIFIED = "unverified"    # could not be confirmed live; see verification_notes
    BROKEN = "broken"            # health check found it dead/changed


class ProfileField(StrEnum):
    """Profile data a broker's opt-out may require."""
    FULL_NAME = "full_name"
    FIRST_NAME = "first_name"
    LAST_NAME = "last_name"
    MIDDLE_NAME = "middle_name"
    CITY = "city"
    STATE = "state"
    ZIP = "zip"
    STREET_ADDRESS = "street_address"
    AGE = "age"
    DOB = "dob"
    PHONE = "phone"
    EMAIL = "email"               # the dedicated removal mailbox, never personal email
    LISTING_URL = "listing_url"
    ID_DOCUMENT = "id_document"


class ListingState(StrEnum):
    """Per (profile, broker) state. See freemyid.state for transitions."""
    UNKNOWN = "unknown"                       # never scanned
    NOT_FOUND = "not_found"
    FOUND = "found"
    SUBMITTED = "submitted"
    AWAITING_VERIFICATION = "awaiting_verification"
    CONFIRMED = "confirmed"                   # broker acknowledged / verification clicked
    REMOVED = "removed"                       # re-scan no longer finds listing
    REAPPEARED = "reappeared"
    NEEDS_HUMAN = "needs_human"               # captcha / ID / unexpected page / manual method
    ERROR = "error"


class RequestKind(StrEnum):
    OPT_OUT = "opt_out"
    RESUBMIT = "resubmit"
    FOLLOW_UP = "follow_up"
    LEGAL_DEMAND = "legal_demand"


class RequestStatus(StrEnum):
    DRAFT = "draft"
    QUEUED_FOR_APPROVAL = "queued_for_approval"   # email waiting on user approval
    SENT = "sent"
    FAILED = "failed"
    CANCELLED = "cancelled"


class Actor(StrEnum):
    USER = "user"
    SCHEDULER = "scheduler"
    ENGINE = "engine"
    WIZARD = "wizard"
    SYSTEM = "system"


class ConsentBasis(StrEnum):
    SELF = "self"                          # "I am this person"
    GUARDIAN_OF_MINOR = "guardian_of_minor"
    AUTHORIZED_AGENT = "authorized_agent"  # signed written permission from the adult


class EmailMode(StrEnum):
    APPROVE_EACH = "approve_each"   # default: every outgoing email queued for user approval
    AUTO = "auto"                   # opt-in; legal demands STILL require approval


class RemovalScope(StrEnum):
    """BL-IN-08: what the person wants removed."""
    FULL = "full"       # name + address listings (the normal mode)
    PHONE = "phone"     # just these phone numbers (reverse-lookup pages)
    EMAIL = "email"     # just these email addresses (reverse-lookup pages)


class Tier(StrEnum):
    """How Free My ID handles a broker for a profile (docs/PLAN_V1.md D1)."""
    EMAIL = "email"          # automatic privacy-request letter from the removal mailbox
    ASSISTED = "assisted"    # user does it in their own browser with copy buttons
    AUTOMATIC = "automatic"  # Playwright, data-driven Broker.search/form, verified brokers only


class TodoKind(StrEnum):
    CAPTCHA = "captcha"
    ID_UPLOAD = "id_upload"
    UNEXPECTED_PAGE = "unexpected_page"
    POSTAL_LETTER = "postal_letter"
    PHONE_CALL = "phone_call"
    ACCOUNT_REQUIRED = "account_required"
    APPROVE_EMAIL = "approve_email"
    COMPLAINT = "complaint"           # escalate to AG / CPPA
    GOVERNMENT_PORTAL = "government_portal"  # e.g. California DROP
    REVIEW_MATCH = "review_match"     # possible match; user confirms it's them
    ASSISTED_OPT_OUT = "assisted_opt_out"  # "Do it with me": user fills the form in own browser
    SEND_EMAIL_MANUALLY = "send_email_manually"  # no mailbox: user sends the prepared letter
    PERMISSION_NEEDED = "permission_needed"  # broker wants ID/account/phone, flag is off
    OTHER = "other"


class EvidenceKind(StrEnum):
    SCREENSHOT = "screenshot"
    HTML = "html"
    EMAIL_SENT = "email_sent"
    EMAIL_RECEIVED = "email_received"
    LETTER = "letter"
    USER_ATTESTATION = "user_attestation"   # the person's "I did it" (what, when, how)
    PHONE_CALL_NOTE = "phone_call_note"     # the call script plus the person's note
    POSTAL_RECEIPT = "postal_receipt"       # a photo/scan of a mailing receipt they attach
    BLOCK_CAPTURE = "block_capture"         # JSON facts of an obstruction (EVIDENCE_ENGINE.md)
    RESPONSE_TIMELINE = "response_timeline"  # dated list of request, replies and clock events


class ObstructionKind(StrEnum):
    """How a broker obstructed a lawful request (docs/EVIDENCE_ENGINE.md section 4)."""
    CAPTCHA_ON_REQUEST = "captcha_on_request"
    BLOCKED_REQUEST = "blocked_request"
    ACCOUNT_REQUIRED = "account_required"
    PHONE_REQUIRED = "phone_required"
    EXCESS_VERIFICATION = "excess_verification"
    AGENT_REFUSED = "agent_refused"
    REQUEST_DENIED = "request_denied"
    DEADLINE_MISSED = "deadline_missed"
    UNAVAILABLE = "unavailable"


# Seen on a page, so they need a second sighting on another day before they count.
TECHNICAL_OBSTRUCTIONS = frozenset({
    ObstructionKind.CAPTCHA_ON_REQUEST, ObstructionKind.BLOCKED_REQUEST,
    ObstructionKind.UNAVAILABLE,
})


# --------------------------------------------------------------------------- profile


class Consent(_Base):
    basis: ConsentBasis
    attested_by: str = Field(description="Name typed by the person giving consent")
    attested_at: datetime = Field(default_factory=utcnow)
    text_version: str = Field(description="Version id of the consent text shown")
    authorization_doc: str | None = Field(
        default=None, description="Evidence id of signed agent authorization (AUTHORIZED_AGENT)"
    )

    @model_validator(mode="after")
    def _agent_needs_doc_flag(self) -> Consent:
        # Authorization doc may be attached after setup; enforcement happens at run time.
        return self


class PersonName(_Base):
    first: str
    middle: str | None = None
    last: str
    suffix: str | None = None

    @property
    def full(self) -> str:
        parts = [self.first, self.middle, self.last, self.suffix]
        return " ".join(p for p in parts if p)


class Address(_Base):
    street: str | None = None
    city: str
    state: str = Field(min_length=2, max_length=2, description="USPS 2-letter code")
    zip: str | None = None
    current: bool = False
    from_year: int | None = None
    to_year: int | None = None

    @field_validator("state")
    @classmethod
    def _upper(cls, v: str) -> str:
        return v.upper()


class MailboxConfig(_Base):
    """Dedicated removal mailbox. Password lives ONLY in the OS keychain."""
    address: str
    provider: Literal["gmail", "yahoo", "icloud", "outlook", "proton_bridge", "other"] = "other"
    imap_host: str
    imap_port: int = 993
    imap_ssl: bool = True          # implicit TLS (993)
    imap_starttls: bool = False    # e.g. Proton Bridge 127.0.0.1:1143
    smtp_host: str
    smtp_port: int = 465
    smtp_starttls: bool = False
    username: str
    keyring_service: str = "freemyid-mailbox"
    # keyring username is f"{profile_id}:{address}"
    tls_cert_sha256: str | None = Field(
        default=None,
        description="Pinned SHA-256 (lowercase hex) of the server's DER leaf certificate. "
                    "Only honoured for loopback hosts (e.g. Proton Bridge on 127.0.0.1); "
                    "a pin on any other host is refused at connect time.")

    @field_validator("tls_cert_sha256")
    @classmethod
    def _pin_hex(cls, v: str | None) -> str | None:
        if v is None:
            return None
        h = re.sub(r"[\s:]", "", v).lower()   # accept "AB:CD:.." as shown by cert viewers
        if not re.fullmatch(r"[0-9a-f]{64}", h):
            raise ValueError("tls_cert_sha256 must be 64 hex characters (SHA-256)")
        return h

    @model_validator(mode="after")
    def _imap_encrypted(self) -> MailboxConfig:
        # SEC-53: never send the mailbox password in cleartext, loopback included
        # (any local process could listen there). SMTP is always TLS in mail.py.
        if not (self.imap_ssl or self.imap_starttls):
            raise ValueError("incoming mail must be encrypted: turn on SSL or STARTTLS")
        return self


class Permissions(_Base):
    """Off by default. If a broker demands one of these and the flag is False, NEEDS_HUMAN.

    Paying money is never permitted and has no flag.
    """
    allow_id_upload: bool = False
    allow_account_creation: bool = False
    allow_phone_disclosure: bool = False
    #: BL-IN-08: an email-only removal must name the address it asks to delete. Explicit,
    #: never implied by removal_scope.
    allow_email_disclosure: bool = False


class MatchLevel(StrEnum):
    CONFIRMED = "confirmed"   # name match AND >=2 supporting signals -> auto-submit allowed
    POSSIBLE = "possible"     # name match AND exactly 1 signal -> NEEDS_HUMAN review
    NO_MATCH = "no_match"     # ignored


class ScheduleConfig(_Base):
    weekly_recheck: bool = True
    weekday: int = Field(default=6, ge=0, le=6, description="0=Mon .. 6=Sun")
    hour: int = Field(default=10, ge=0, le=23)
    respect_broker_intervals: bool = True


class Profile(_Base):
    id: Id = Field(default_factory=new_id)
    label: str = Field(description="Display name, e.g. 'Mom'")
    consent: Consent
    removal_scope: RemovalScope = Field(
        default=RemovalScope.FULL, description="BL-IN-08: 'full' needs a name and an "
        "address; 'phone' / 'email' need only the phones / emails to remove")
    name: PersonName = Field(
        default_factory=lambda: PersonName(first="", last=""),
        description="Required for removal_scope 'full'; empty for phone/email-only")
    nicknames: list[str] = []
    previous_names: list[PersonName] = []
    addresses: list[Address] = Field(
        default=[], description="At least one for removal_scope 'full'")
    dob: date | None = None
    age: int | None = Field(default=None, ge=0, le=130)
    phones: list[str] = []
    # personal emails: for matching only and never sent anywhere, except an email-only
    # removal (removal_scope 'email' + permissions.allow_email_disclosure) names them
    emails: list[str] = []
    relatives: list[str] = []
    is_minor: bool = False
    mailbox: MailboxConfig | None = None
    email_mode: EmailMode = EmailMode.APPROVE_EACH
    permissions: Permissions = Permissions()
    schedule: ScheduleConfig = ScheduleConfig()
    created_at: datetime = Field(default_factory=utcnow)
    updated_at: datetime = Field(default_factory=utcnow)

    @model_validator(mode="after")
    def _scope_requirements(self) -> Profile:
        if self.removal_scope == RemovalScope.FULL:
            if "name" not in self.model_fields_set:
                raise ValueError("a full removal needs the person's name")
            if not self.addresses:
                raise ValueError("a full removal needs at least one address")
        elif self.removal_scope == RemovalScope.PHONE and not self.phones:
            raise ValueError("a phone-only removal needs at least one phone number")
        elif self.removal_scope == RemovalScope.EMAIL and not self.emails:
            raise ValueError("an email-only removal needs at least one email address")
        return self

    @property
    def value_only(self) -> bool:
        """BL-IN-08: phone-only or email-only removal (no name/address search)."""
        return self.removal_scope != RemovalScope.FULL

    @property
    def state_of_residence(self) -> str:
        """Two-letter state of the current address; "" when there is none (value-only)."""
        if not self.addresses:
            return ""
        cur = [a for a in self.addresses if a.current]
        return (cur or self.addresses)[0].state

    def estimated_age(self, today: date | None = None) -> int | None:
        if self.dob:
            t = today or date.today()
            return t.year - self.dob.year - ((t.month, t.day) < (self.dob.month, self.dob.day))
        return self.age

    def all_names(self) -> list[PersonName]:
        return [self.name, *self.previous_names]


# --------------------------------------------------------------------------- broker registry


class FormStep(_Base):
    """Declarative web-form step, so most brokers need no Python.

    `value` is a jinja2 template rendered with {profile, listing, mailbox, broker}.
    """
    action: Literal[
        "goto", "fill", "select", "check", "click", "wait_for", "screenshot", "submit",
        "expect_text", "human",
    ]
    selector: str | None = None
    value: str | None = None
    url: str | None = None
    timeout_ms: int = 15000
    note: str | None = None


class SearchSpec(_Base):
    """How to find listings. Selectors are CSS; all optional so researcher can fill later."""
    result_selector: str | None = None
    name_selector: str | None = None
    age_selector: str | None = None
    location_selector: str | None = None
    relatives_selector: str | None = None
    link_selector: str | None = None
    no_results_text: str | None = None


class PostalContact(_Base):
    recipient: str
    lines: list[str]


class Broker(_Base):
    id: BrokerId
    name: str
    url: HttpUrl
    category: BrokerCategory
    domains: list[str] = Field(min_length=1, description="Hostnames the engine may contact")
    search_url_pattern: str | None = Field(
        default=None,
        description="Python format string. Placeholders: {first} {last} {middle} {city} {state} "
        "{state_name} {zip} {phone}; values are slugified/URL-encoded by the engine",
    )
    phone_search_url_pattern: str | None = Field(
        default=None, description="BL-IN-08 reverse phone lookup. Placeholders: "
        "{phone_digits} {phone_dashed}")
    email_search_url_pattern: str | None = Field(
        default=None, description="BL-IN-08 reverse email lookup. Placeholder: {email}")
    opt_out_url: HttpUrl | None = None
    search_page_url: HttpUrl | None = Field(
        default=None, description="Page with the people-search form, if not Broker.url "
        "(listing finder)",
    )
    method: Method
    alt_methods: list[Method] = []
    opt_out_email: str | None = None
    postal: PostalContact | None = None
    phone: str | None = None
    required_fields: list[ProfileField] = []
    needs_email_verification: bool = False
    confirmation_domains: list[str] = Field(
        default=[], description="Only links on these domains are auto-clicked from IMAP"
    )
    has_captcha: bool = False
    needs_id_upload: bool = False
    typical_processing_days: int = Field(default=30, ge=0, le=365)
    recheck_interval_days: int = Field(default=30, ge=1, le=365)
    parent_company: str | None = None
    feeds_from: list[str] = Field(default=[], description="Broker ids this site copies from")
    covered_by: str | None = Field(
        default=None, description="Broker id whose opt-out also removes this site (shared "
        "suppression center); engine submits once to covered_by and only re-scans this one",
    )
    legal_basis_notes: str | None = None
    ca_registered: bool | None = None   # on California data broker registry
    vt_registered: bool | None = None
    steps: list[str] = Field(default=[], description="Human-readable step-by-step notes")
    search: SearchSpec | None = None
    form: list[FormStep] = []
    success_text: list[str] = Field(
        default=[], description="Visible text that means the opt-out was accepted (any match). "
        "Used by 'Fill it in for me' when the form steps have no expect_text",
    )
    success_url_pattern: str | None = Field(
        default=None, max_length=200,
        description="Regex matched against the URL path+query after submit; a match = success",
    )
    safe_checkboxes: list[str] = Field(
        default=[], description="CSS selectors of plain consent checkboxes 'Fill it in for me' "
        "may tick (never CAPTCHA, never marketing opt-ins). Empty = tick nothing",
    )
    listing_url_pattern: str | None = Field(
        default=None, max_length=200,
        description="Regex matched against a listing page's URL path (listing finder)",
    )
    # v0.3 exposure scan ("find me first"). Research data, never PII.
    search_access: Literal["open", "js_required", "bot_blocked", "unknown"] = Field(
        default="unknown", description="Can the public search page be read by a plain fetch?")
    search_access_note: str | None = Field(default=None, max_length=300)
    search_url_checked: date | None = Field(
        default=None, description="When search_url_pattern was last confirmed")
    slug_case: Literal["lower", "title", "as_is"] = Field(
        default="lower", description="How names are cased in search_url_pattern slugs "
                                     "(e.g. Spokeo uses John-Smith = title)")
    submitter: str | None = Field(
        default=None, description="Optional custom submitter 'module:Class'"
    )
    source_urls: list[HttpUrl] = Field(default=[], description="Citations for opt-out info")
    verification_status: VerificationStatus = VerificationStatus.UNVERIFIED
    verification_notes: str | None = None
    last_verified: date | None = None
    priority: int = Field(default=50, ge=0, le=100, description="Higher runs first")
    enabled: bool = True

    @field_validator("domains", "confirmation_domains")
    @classmethod
    def _hosts(cls, v: list[str]) -> list[str]:
        return [_check_host(h) for h in v]

    @field_validator("success_url_pattern", "listing_url_pattern")
    @classmethod
    def _regex(cls, v: str | None) -> str | None:
        # SEC-35: registry is remotely updatable; refuse patterns that can backtrack
        # catastrophically (a quantified group that itself contains a quantifier).
        if v is not None:
            if _NESTED_QUANT_RE.search(v) or "(?" in v.replace("(?:", ""):
                raise ValueError("pattern too complex (nested quantifier or lookaround)")
            re.compile(v)   # raises -> validation error
        return v

    @field_validator("safe_checkboxes")
    @classmethod
    def _safe_checkboxes(cls, v: list[str]) -> list[str]:
        # SEC-31: only narrow, anchored selectors: input#id or input[name="..."]
        if len(v) > 3:
            raise ValueError("at most 3 safe_checkboxes")
        for sel in v:
            if not _SAFE_CHECKBOX_RE.fullmatch(sel):
                raise ValueError("safe_checkboxes entries must be input#id or "
                                 "input[name=\"...\"]")
            if _ROBOTISH_RE.search(sel):
                raise ValueError("safe_checkboxes must never target a robot/verify box")
        return v

    @field_validator("success_text")
    @classmethod
    def _success_text(cls, v: list[str]) -> list[str]:
        # SEC-32: short phrases ("thank you") appear on form pages too
        if any(len(s.strip()) < 12 for s in v):
            raise ValueError("success_text phrases must be at least 12 characters")
        return v

    @field_validator("submitter")
    @classmethod
    def _submitter_ns(cls, v: str | None) -> str | None:
        if v is not None and not _SUBMITTER_RE.match(v):
            raise ValueError("submitter must be 'freemyid.submitters.<module>:<Class>'")
        return v

    @model_validator(mode="after")
    def _hosts_inside_domains(self) -> Broker:
        doms = self.domains
        urls = [str(self.url), str(self.opt_out_url) if self.opt_out_url else None,
                str(self.search_page_url) if self.search_page_url else None]
        urls += [st.url for st in self.form if st.url]
        for u in filter(None, urls):
            if not _host_in(urlsplit(u).hostname, doms):
                raise ValueError(f"{self.id}: URL host outside broker domains: {u}")
        for attr, allowed in (("search_url_pattern", _SEARCH_PLACEHOLDERS),
                              ("phone_search_url_pattern", _PHONE_SEARCH_PLACEHOLDERS),
                              ("email_search_url_pattern", _EMAIL_SEARCH_PLACEHOLDERS)):
            pat = getattr(self, attr)
            if not pat:
                continue
            fields = {f for _, f, _, _ in string.Formatter().parse(pat) if f}
            if bad := fields - allowed:
                raise ValueError(f"{self.id}: unknown search placeholders {sorted(bad)}")
            probe = pat.format(**{k: "x" for k in fields})
            if urlsplit(probe).scheme != "https" or not _host_in(urlsplit(probe).hostname, doms):
                raise ValueError(f"{self.id}: {attr} must be https on broker domains")
        if self.opt_out_email:
            local, _, host = self.opt_out_email.rpartition("@")
            if not local or not _host_in(host, doms):
                raise ValueError(f"{self.id}: opt_out_email must be on a broker domain")
        return self

    @model_validator(mode="after")
    def _method_requirements(self) -> Broker:
        if self.verification_status == VerificationStatus.VERIFIED:
            if not self.source_urls:
                raise ValueError(f"{self.id}: verified brokers must cite source_urls")
            if not self.last_verified:
                raise ValueError(f"{self.id}: verified brokers need last_verified")
        if self.method == Method.EMAIL and not self.opt_out_email:
            raise ValueError(f"{self.id}: method=email requires opt_out_email")
        if self.method == Method.POSTAL and not self.postal:
            raise ValueError(f"{self.id}: method=postal requires postal")
        if self.method == Method.PHONE and not self.phone:
            raise ValueError(f"{self.id}: method=phone requires phone")
        if self.method in (Method.WEB_FORM, Method.ACCOUNT_REQUIRED) and not self.opt_out_url:
            raise ValueError(f"{self.id}: method={self.method} requires opt_out_url")
        # UNKNOWN needs no route fields; it is not a route, so never an alternative to one
        if Method.UNKNOWN in self.alt_methods:
            raise ValueError(f"{self.id}: alt_methods cannot list unknown")
        if self.method == Method.UNKNOWN and self.alt_methods:
            raise ValueError(f"{self.id}: method=unknown cannot have alt_methods; "
                             "make the known route the method")
        return self


class StateLaw(_Base):
    state: str = Field(min_length=2, max_length=2)
    statute_name: str | None = None          # e.g. "California Consumer Privacy Act (CPRA)"
    citation: str | None = None              # e.g. "Cal. Civ. Code § 1798.105"
    effective_date: date | None = None
    rights: list[str] = []                   # delete, opt_out_sale, opt_out_targeting, ...
    response_days: int | None = None
    extension_days: int | None = None
    data_broker_law: str | None = None       # e.g. CA Delete Act
    government_portal_url: HttpUrl | None = None   # e.g. DROP
    ag_complaint_url: HttpUrl | None = None
    other_complaint_urls: list[HttpUrl] = []
    authorized_agent_allowed: bool | None = None
    template: str = Field(default="generic", description="Template family to use")
    notes: str | None = None
    source_urls: list[HttpUrl] = []
    last_verified: date | None = None


class _IdIndex:
    """Registry.get's id -> position index (not data). Every index compares equal, so a
    Registry that has served a lookup still equals one that has not."""
    __slots__ = ("brokers", "n", "pos")
    __hash__ = None  # type: ignore[assignment]

    def __init__(self) -> None:
        self.brokers: list[Broker] | None = None    # the list the index was built from
        self.n = 0
        self.pos: dict[str, int] = {}

    def __eq__(self, other: object) -> bool:
        return isinstance(other, _IdIndex)

    def build(self, brokers: list[Broker]) -> dict[str, int]:
        self.brokers, self.n = brokers, len(brokers)
        self.pos = {b.id: i for i, b in enumerate(brokers)}
        return self.pos


class Registry(_Base):
    version: str
    updated: date
    brokers: list[Broker]
    _ids: _IdIndex = PrivateAttr(default_factory=_IdIndex)

    @model_validator(mode="after")
    def _unique_ids(self) -> Registry:
        ids = [b.id for b in self.brokers]
        dupes = {i for i, n in Counter(ids).items() if n > 1}
        if dupes:
            raise ValueError(f"duplicate broker ids: {sorted(dupes)}")
        known = set(ids)
        for b in self.brokers:
            bad = [f for f in [*b.feeds_from, *([b.covered_by] if b.covered_by else [])]
                   if f not in known]
            if bad:
                raise ValueError(f"{b.id}: feeds_from references unknown ids {bad}")
        return self

    def get(self, broker_id: str) -> Broker:
        """The broker with this id, else KeyError. O(1): an id index built on first use and
        rebuilt when `brokers` is replaced, grows or shrinks, or a hit/miss looks stale
        (an in-place change), so it always answers what a scan of `brokers` would."""
        bs, idx = self.brokers, self._ids
        fresh = idx.brokers is not bs or idx.n != len(bs)
        i = (idx.build(bs) if fresh else idx.pos).get(broker_id)
        if not fresh and (i is None or bs[i].id != broker_id):
            i = idx.build(bs).get(broker_id)
        if i is None:
            raise KeyError(broker_id)
        return bs[i]


class StateLawRegistry(_Base):
    version: str
    updated: date
    states: list[StateLaw]


# --------------------------------------------------------------------------- runtime records


class Listing(_Base):
    id: Id = Field(default_factory=new_id)
    profile_id: Id
    broker_id: BrokerId
    url: str
    name_shown: str | None = None
    age_shown: int | None = None
    locations_shown: list[str] = []
    relatives_shown: list[str] = []
    match_score: float = Field(ge=0, le=100)
    match_level: MatchLevel
    match_reasons: list[str] = []   # signal names only: "city", "age", "relative", "phone"
    shown_fields: list[ProfileField] = Field(
        default=[], description="What the listing displays. Data minimization: submitters "
        "may only send the broker fields in this list, plus the removal mailbox address.",
    )
    first_seen: datetime = Field(default_factory=utcnow)
    last_seen: datetime = Field(default_factory=utcnow)
    gone_since: datetime | None = None


class Request(_Base):
    id: Id = Field(default_factory=new_id)
    profile_id: Id
    broker_id: BrokerId
    kind: RequestKind
    method: Method
    listing_ids: list[Id] = []
    status: RequestStatus = RequestStatus.DRAFT
    created_at: datetime = Field(default_factory=utcnow)
    sent_at: datetime | None = None
    original_request_id: Id | None = None   # for follow-ups / legal demands
    reference: str | None = None             # broker ticket / confirmation number
    attempt: int = 1
    dry_run: bool = False


class BrokerStatus(_Base):
    """Current state for one (profile, broker). History lives in Event rows."""
    profile_id: Id
    broker_id: BrokerId
    state: ListingState = ListingState.UNKNOWN
    updated_at: datetime = Field(default_factory=utcnow)
    last_scan_at: datetime | None = None
    last_submitted_at: datetime | None = None
    attempts: int = 0
    escalation_level: int = 0     # 0 none, 1 resubmitted, 2 follow-up, 3 legal demand, 4 complaint
    last_escalated_at: datetime | None = None
    next_check_at: datetime | None = None
    needs_human_reason: str | None = None
    tier: Tier | None = None      # set by engine.runner each run


class Evidence(_Base):
    id: Id = Field(default_factory=new_id)
    profile_id: Id
    broker_id: BrokerId
    kind: EvidenceKind
    listing_id: Id | None = None
    request_id: Id | None = None
    relpath: str = Field(description="Path under FREEMYID_HOME/evidence, encrypted file")
    sha256: str
    created_at: datetime = Field(default_factory=utcnow)
    caption: str | None = None

    _relpath_ok = field_validator("relpath")(classmethod(lambda cls, v: _safe_relpath(v)))


RequestSurface = Literal["optout_form", "deletion_form", "email", "postal", "confirmation_link"]


class ObstructionVendor(StrEnum):
    """Who served a block or challenge (from frame hosts / vendor headers). Fixed set, so the
    field can never carry free text (SEC-WO620-3)."""
    RECAPTCHA_V2 = "recaptcha-v2"
    RECAPTCHA_V3 = "recaptcha-v3"
    RECAPTCHA_ENTERPRISE = "recaptcha-enterprise"
    HCAPTCHA = "hcaptcha"
    TURNSTILE = "turnstile"
    ARKOSE = "arkose"
    DATADOME = "datadome"
    PERIMETERX = "perimeterx"
    CLOUDFLARE_BLOCK = "cloudflare-block"
    AKAMAI_BLOCK = "akamai-block"
    OTHER = "other"


USPS_STATES = frozenset(
    ["AL", "AK", "AZ", "AR", "CA", "CO", "CT", "DE", "DC", "FL", "GA", "HI", "ID", "IL", "IN", "IA", "KS", "KY", "LA", "ME", "MD", "MA", "MI", "MN", "MS", "MO", "MT", "NE", "NV", "NH", "NJ", "NM", "NY", "NC", "ND", "OH", "OK", "OR", "PA", "RI", "SC", "SD", "TN", "TX", "UT", "VT", "VA", "WA", "WV", "WI", "WY", "PR", "GU", "VI", "AS", "MP"])

_MAX_ITEMS = 64
_SLUG = Annotated[str, Field(pattern=r"^[a-z0-9][a-z0-9._-]{0,63}$")]
_CONFIRM_SPAN = timedelta(hours=24)
_UNAVAILABLE_SPAN = timedelta(days=7)
_UNAVAILABLE_SIGHTINGS = 3


class ObstructionRecord(_Base):
    """A broker obstructing one lawful request (docs/EVIDENCE_ENGINE.md section 4).

    PII-free by construction: ids, enums, a vendor name, an HTTP status and dates. The proof
    itself lives in encrypted Evidence rows (`evidence_ids`). Only request surfaces count: a
    CAPTCHA on a search page is never an obstruction, so there is no "search" surface here.
    """
    id: Id = Field(default_factory=new_id)
    profile_id: Id
    broker_id: BrokerId
    request_id: Id | None = None
    surface: RequestSurface
    kind: ObstructionKind
    vendor: ObstructionVendor | None = None
    http_status: int | None = Field(default=None, ge=100, le=599)
    observed_at: list[AwareDatetime] = Field(min_length=1, max_length=_MAX_ITEMS)
    request_sent_at: AwareDatetime | None = None
    legal_due_on: date | None = None
    state: str = Field(description="The person's USPS state or territory code")
    statute_ids: list[_SLUG] = Field(default=[], max_length=_MAX_ITEMS)
    evidence_ids: list[Id] = Field(default=[], max_length=_MAX_ITEMS)
    confidence: Literal["observed", "confirmed"] = "observed"

    @field_validator("state")
    @classmethod
    def _usps_state(cls, v: str) -> str:
        v = v.upper()
        if v not in USPS_STATES:
            raise ValueError("state must be a USPS state or territory code")
        return v

    @field_validator("observed_at")
    @classmethod
    def _utc_distinct(cls, v: list[datetime]) -> list[datetime]:
        # Same instant written in two timezones is one sighting (SEC-WO620-1).
        return sorted({t.astimezone(UTC) for t in v})

    @model_validator(mode="after")
    def _confirmation_rules(self) -> ObstructionRecord:
        """Technical kinds need real elapsed time, not calendar labels (SEC-WO620-1):
        >= 24 h between first and last sighting; UNAVAILABLE needs >= 3 sightings spanning
        >= 7 days (SEC-WO620-2). Reply and clock kinds confirm at once."""
        if self.confidence != "confirmed" or self.kind not in TECHNICAL_OBSTRUCTIONS:
            return self
        span = self.observed_at[-1] - self.observed_at[0]
        if self.kind == ObstructionKind.UNAVAILABLE:
            if len(self.observed_at) < _UNAVAILABLE_SIGHTINGS or span < _UNAVAILABLE_SPAN:
                raise ValueError("UNAVAILABLE is confirmed only after 3 sightings spanning "
                                 "7 days")
        elif span < _CONFIRM_SPAN:
            raise ValueError("a technical obstruction is confirmed only after sightings "
                             "on two different days (24 hours apart)")
        return self


_SHA256 = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
# Genesis link of every bundle hash chain: sha256(b"freemyid-bundle-v1"), hex.
BUNDLE_GENESIS = "b3e4e29de521c9ea73b1d29a7d951ab1a275c91c979fde74e47328c82013fae2"


class BundleEntry(_Base):
    """One item in a tamper-evident evidence bundle. `prev_hash` chains the entries."""
    seq: int = Field(ge=0)
    evidence_id: Id
    kind: EvidenceKind
    created_at: datetime
    sha256: _SHA256
    prev_hash: _SHA256


class BundleManifest(_Base):
    """The manifest of an evidence bundle (docs/EVIDENCE_ENGINE.md section 4).

    Hash chain: entry 0's `prev_hash` is the genesis value BUNDLE_GENESIS; each later
    `prev_hash` is sha256(prev_hash + canonical(previous entry without prev_hash)).
    `chain_head` is the last entry's chained hash. `manifest_sha256` covers the canonical
    manifest EXCLUDING both `manifest_sha256` and `timestamp_token`. `timestamp_token` is an
    optional RFC 3161 token over `manifest_sha256` (decision E2: later).
    """
    version: Literal[1] = 1
    bundle_id: Id = Field(default_factory=new_id)
    obstruction_id: Id
    created_at: datetime = Field(default_factory=utcnow)
    app_version: str = Field(pattern=r"^\d+\.\d+\.\d+(?:[.+-][0-9A-Za-z.+-]{1,32})?$")
    entries: list[BundleEntry] = Field(min_length=1, max_length=4096)
    chain_head: _SHA256
    manifest_sha256: _SHA256
    timestamp_token: str | None = None

    @model_validator(mode="after")
    def _ordered(self) -> BundleManifest:
        if [e.seq for e in self.entries] != list(range(len(self.entries))):
            raise ValueError("bundle entries must be numbered 0..n-1 in order")
        ids = [e.evidence_id for e in self.entries]
        if len(set(ids)) != len(ids):
            raise ValueError("an evidence item may appear only once in a bundle")
        return self


class Event(_Base):
    """Append-only audit row. `detail` MUST NOT contain PII (ids/enums/counts only)."""
    id: Id = Field(default_factory=new_id)
    ts: datetime = Field(default_factory=utcnow)
    profile_id: Id | None = None
    broker_id: BrokerId | None = None
    actor: Actor
    action: str
    from_state: ListingState | None = None
    to_state: ListingState | None = None
    detail: dict[str, Any] = {}


class Todo(_Base):
    id: Id = Field(default_factory=new_id)
    profile_id: Id
    broker_id: BrokerId | None = None
    kind: TodoKind
    title: str
    body: str = ""
    links: list[str] = []
    request_id: Id | None = None
    artifact_relpath: str | None = None    # letter / call script
    created_at: datetime = Field(default_factory=utcnow)
    done_at: datetime | None = None
    resume_token: str | None = None        # engine uses to resume after human step
    copy_fields: dict[str, str] = Field(
        default={}, repr=False,
        description="Label -> value shown with a Copy button on Assisted cards. "
        "Only fields the broker needs (data minimization); never stored in logs.")

    _relpath_ok = field_validator("artifact_relpath")(
        classmethod(lambda cls, v: _safe_relpath(v)))


class SubmitOutcome(_Base):
    """What a submitter returns to the engine."""
    new_state: ListingState
    request: Request | None = None
    evidence: list[Evidence] = []
    todos: list[Todo] = []
    message: str = ""     # non-PII summary for logs


# --------------------------------------------------------------------------- checklists (v0.3)

class Checklist(_Base):
    """One identity-safety step (credit freeze, opt-out list...). Public, citable, no PII."""
    id: str = Field(pattern=r"^[a-z0-9_]{2,40}$")
    title: str = Field(max_length=120)
    why: str
    url: HttpUrl
    cost: str
    time_needed: str
    need_on_hand: list[str] = []
    steps: list[str] = Field(min_length=1)
    how_to_undo: str
    source_urls: list[HttpUrl] = Field(min_length=1)
    date_checked: date
    verification: Literal["official_page", "partial"]
    notes: str | None = None          # internal research notes, never shown to users
    tips: list[str] = []              # short reader-facing tips (web + app show these)
    status_note: str | None = None


class ChecklistFile(_Base):
    version: str
    updated: date
    checklists: list[Checklist]

    @model_validator(mode="after")
    def _unique_ids(self) -> ChecklistFile:
        ids = [c.id for c in self.checklists]
        if len(ids) != len(set(ids)):
            raise ValueError("duplicate checklist id")
        return self
