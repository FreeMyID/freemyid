"""Synthetic console documents. Jane Q Testperson only. Personal details are bait."""

from __future__ import annotations

from freemyid.console.engine import Snapshot, snapshot_from_docs

STREET = "742 Evergreen Terrace"
PHONE = "217-555-0142"
EMAIL = "jane.testperson@example.com"
DOB = "1980-04-01"
RESIDENCE = "XQ-RESIDENCE-TOKEN"
LISTING = "https://listing.example/secret-listing"
CHECK_URL = "https://check.example/secret-check"
LETTER = "LETTER-BODY-SECRET"


def jane_docs(*, score: int | None = 42) -> dict:
    status = {
        "schema": "status/1",
        "profiles": [{
            "profile_id": "pid-jane",
            "label": "Jane Q Testperson",
            "open_todos": 1,
            "street": STREET,
            "brokers": [
                {"broker_id": "spokeo", "broker_name": "Spokeo", "state": "submitted",
                 "updated_at": "2026-11-30T12:00:00+00:00"},
                {"broker_id": "beenverified", "broker_name": "BeenVerified",
                 "state": "awaiting_verification", "last_scan_at": "2026-11-29T00:00:00+00:00"},
                {"broker_id": "peoplefinders", "broker_name": "PeopleFinders",
                 "state": "needs_human"},
                {"broker_id": "whitepages", "broker_name": "Whitepages", "state": "confirmed"},
                {"broker_id": "radaris", "broker_name": "Radaris", "state": "reappeared"},
                {"broker_id": "intelius", "broker_name": "Intelius", "state": "error"},
                {"broker_id": "mylife", "broker_name": "MyLife", "state": "removed"},
                {"broker_id": "fastpeoplesearch", "broker_name": "FastPeopleSearch",
                 "state": "not_found"},
                {"broker_id": "truepeoplesearch", "broker_name": "TruePeopleSearch",
                 "state": "found"},
                {"broker_id": "nuwber", "broker_name": "Nuwber", "state": "unknown"},
            ],
        }],
        "skipped": [{"profile_id": "other", "label": "Skipped", "reason": STREET}],
    }
    profiles = {
        "schema": "profiles/1",
        "profiles": [{
            "id": "pid-jane", "label": "Jane Q Testperson",
            "state_of_residence": RESIDENCE, "street": STREET, "phone": PHONE,
            "email": EMAIL, "birth_date": DOB, "consent_ok": True,
        }],
    }
    todos = {
        "schema": "todos/1",
        "todos": [{
            "id": "todo-1", "profile_id": "pid-jane", "label": "Jane Q Testperson",
            "broker_id": "peoplefinders", "kind": "form", "title": "Tick the box and press Submit",
            "body": PHONE, "request_id": None, "created_at": "2026-11-30T00:00:00+00:00",
        }],
        "skipped": [],
    }
    outbox = {
        "schema": "outbox/1",
        "requests": [{
            "id": "mail-1", "profile_id": "pid-jane", "broker_id": "spokeo",
            "kind": "opt_out", "method": "email", "status": "queued_for_approval",
            "attempt": 1, "created_at": "2026-11-30T00:00:00+00:00",
            "letter": LETTER, "to": EMAIL, "body": STREET,
        }],
    }
    exposure = None
    if score is not None:
        exposure = {
            "schema": "exposure/1", "offline": True, "headless": True, "exit_code": 0,
            "profiles": [{
                "profile_id": "pid-jane", "label": "Jane Q Testperson", "score": score,
                "headline": "Some listings are still up.",
                "drivers": [{"points": 12, "text": "Spokeo still shows a listing",
                             "broker_id": "spokeo"}],
                "entries": [{
                    "broker_id": "spokeo", "broker_name": "Spokeo", "status": "confirmed",
                    "check_url": CHECK_URL, "signals": [PHONE],
                    "listings": [{"url": LISTING, "signals": [EMAIL]}],
                }, {
                    "broker_id": "fastpeoplesearch", "broker_name": "FastPeopleSearch",
                    "status": "not_found", "check_url": CHECK_URL, "listings": [],
                }],
            }],
            "skipped": [],
        }
    return {
        "status": status, "profiles": profiles, "todos": todos, "outbox": outbox,
        "exposure": exposure,
        "schedule": {"schema": "schedule/1", "platform": "linux", "installed": True,
                     "detail": "systemd timer: active, enabled"},
        "secrets": {"schema": "secrets/1", "backend": "keyring", "configured": None,
                    "usable": True, "keychain_available": True},
        "doctor": {"schema": "doctor/1", "ok": True, "counts": {}, "checks": [
            {"id": "mailbox", "title": "Removal mailbox", "status": "ok",
             "detail": "1 configured (not contacted: --offline)"},
            {"id": "home", "title": "Data folder", "status": "ok",
             "detail": "/home/secret/freemyid"},
        ]},
        "registry": {"schema": "registry/1", "version": "sample-1", "source": "sample",
                     "warnings": [STREET], "brokers": [{
                         "id": "spokeo", "name": "Spokeo", "url": LISTING,
                         "category": "people_search", "method": "email",
                         "verification_status": "verified", "enabled": True,
                     }]},
        "registry_source": {"schema": "registry-source/1", "source": "sample",
                            "version": "sample-1", "brokers": 1, "warnings": [PHONE]},
        "checklists": [{
            "schema": "checklists/1", "version": "1", "profile_id": "pid-jane",
            "done": 0, "total": 1, "checklists": [{
                "id": "credit_freeze", "title": "Freeze your credit", "done": False,
                "url": LISTING,
            }],
        }],
        "search_engines": [{
            "schema": "search_engines/1", "profile_id": "pid-jane",
            "intro": "Free My ID does not search Google or Bing for you.",
            "pending": 1,
            "steps": [{
                "id": "google_results_about_you", "title": "Google results about you",
                "status": "not_started", "status_text": "Not done yet.", "url": LISTING,
            }],
        }],
    }


def jane_snapshot(*, practice: bool = True, score: int | None = 42) -> Snapshot:
    docs = jane_docs(score=score)
    return snapshot_from_docs(practice=practice, **docs)
