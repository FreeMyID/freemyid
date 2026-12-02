"""Words on screen. No Textual."""

from __future__ import annotations

from freemyid.console import engine, render
from tests.console.sample import (
    CHECK_URL,
    DOB,
    EMAIL,
    LETTER,
    LISTING,
    PHONE,
    RESIDENCE,
    STREET,
    jane_snapshot,
)

BANNED = (
    "guarantee", "erase", "100%", "nothing is sent", "will not contact any site",
    "site 14 of", "daily at 09:00",
)


def _blob(snap=None) -> str:
    return render.all_text(snap or jane_snapshot())


def test_summary_practice_line_and_counts() -> None:
    text = _blob()
    assert "Free My ID 0.3.1 · 1 person · practice mode · 18:35:44" in text
    assert render.PRACTICE in text
    assert "Jane Q Testperson · 2 requested · 1 confirmed · 1 needs you" in text
    assert "● requested · Spokeo · checked 2026-11-30" in text
    assert "✓ confirmed · Whitepages" in text
    assert "▲ needs you · PeopleFinders" in text
    assert "↺ listed again · Radaris" in text
    assert "✗ can't reach · Intelius" in text
    assert "· not listed now · MyLife" in text
    assert "● found · TruePeopleSearch" in text
    assert "systemd timer: active, enabled" in text
    assert "kept in the system keychain" in text
    assert render.NO_MONITOR in text
    assert "score 42" in text
    assert "not contacted: --offline" in text
    assert "Sample list" in text
    assert "verified" in text


def test_personal_details_and_banned_claims_stay_off_the_default_screens() -> None:
    text = _blob()
    for secret in (STREET, PHONE, EMAIL, DOB, RESIDENCE, LISTING, CHECK_URL, LETTER):
        assert secret not in text
    lowered = text.lower()
    for phrase in BANNED:
        assert phrase not in lowered
    assert "/home/secret" not in text


def test_missing_score_is_not_zero() -> None:
    text = render.all_text(jane_snapshot(score=None))
    assert render.NO_SCORE in text
    assert "score 0" not in text


def test_zero_score_is_shown() -> None:
    text = render.all_text(jane_snapshot(score=0))
    assert "score 0" in text
    assert render.NO_SCORE not in text


def test_real_requests_and_exit_states() -> None:
    text = render.all_text(jane_snapshot(practice=False))
    assert "real requests on" in text
    assert render.outcome(3) == "Needs you. A person has a step to do."
    assert render.outcome(4) == "Not configured yet."
    assert render.outcome(3) in text
    assert render.outcome(4) in text


def test_unknown_backend_is_not_echoed() -> None:
    assert render.secrets_line("") == "Key status not read"
    assert render.secrets_line("/tmp/anywhere") == "Key status not read"
    assert set(render._SECRET_WORDS) == engine.SECRET_BACKENDS


def test_empty_views_explain_themselves() -> None:
    snap = engine.Snapshot.empty()
    title, rows = render.rows_for("todo", snap, render.DARK_PALETTE)
    assert "What needs you" in title
    assert rows[0].text.plain == "Nothing needs you."
    assert rows[0].kind == "back"
    _, mail = render.rows_for("outbox", snap, render.DARK_PALETTE)
    assert mail[0].text.plain == "No emails are waiting."
