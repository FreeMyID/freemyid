"""Offline relist evidence tests; helper snapshots are not monitor/1 output."""
from __future__ import annotations

from copy import deepcopy
from typing import Any

import pytest

from freemyid.monitor import relisted_listings


def row(state: str, *, listing_id: str | None = "fake-listing", broker: str = "fake-broker",
        url: str = "https://broker.example.test/listing/fake") -> dict[str, Any]:
    result: dict[str, Any] = {"broker_id": broker, "url": url, "state": state}
    if listing_id is not None:
        result["id"] = listing_id
    return result


def snapshot(*records: dict[str, Any]) -> dict[str, Any]:
    return {"listings": list(records)}


@pytest.mark.parametrize(("before", "after", "expected"), [
    ("removed", "found", True), ("not_found", "found", True),
    ("removed", "reappeared", True), ("found", "found", False),
    ("found", "not_found", False), ("removed", "removed", False),
    ("unknown", "found", False), ("error", "found", False),
    ("needs_human", "found", False), ("confirmed", "found", False),
    ("removed", "confirmed", False), ("removed", "submitted", False),
])
def test_only_explicit_absence_then_observed_presence(before: str, after: str,
                                                     expected: bool) -> None:
    current = row(after)
    assert relisted_listings(snapshot(row(before)), snapshot(current)) == (
        [current] if expected else []
    )


def test_never_seen_listing_is_not_a_relist() -> None:
    assert relisted_listings(snapshot(row("removed", listing_id="other")),
                             snapshot(row("found", url="https://other.example.test/fake"))) == []
    assert relisted_listings(snapshot(), snapshot(row("found"))) == []


def test_id_has_priority_over_url_and_is_broker_scoped() -> None:
    current = row("found", url="https://broker.example.test/new-fake")
    assert relisted_listings(snapshot(row("removed")), snapshot(current)) == [current]
    # The matching id says present even though a different id at the URL says absent.
    previous = snapshot(row("found", url="https://broker.example.test/old-fake"),
                        row("removed", listing_id="other"))
    assert relisted_listings(previous, snapshot(row("found"))) == []
    assert relisted_listings(snapshot(row("removed", broker="other")),
                             snapshot(row("found"))) == []


@pytest.mark.parametrize("url", [
    "HTTPS://BROKER.EXAMPLE.TEST/LISTING/FAKE/",
    "https://broker.example.test/listing/fake?utm_source=fake&fbclid=fake#greeting",
    "https://broker.example.test:443/listing/fake/?gclid=fake&msclkid=fake",
])
def test_url_fallback_normalizes_case_slash_tracking(url: str) -> None:
    current = row("found", listing_id="new-id", url=url)
    assert relisted_listings(snapshot(row("found", listing_id=None)), snapshot(current)) == []
    assert relisted_listings(snapshot(row("removed", listing_id=None)),
                             snapshot(current)) == [current]


def test_meaningful_query_values_and_ports_distinguish_listings() -> None:
    previous = snapshot(row("removed", listing_id=None,
                            url="https://broker.example.test/fake?id=one"))
    for url in ("https://broker.example.test/fake?id=two",
                "https://broker.example.test:8443/fake?id=one"):
        assert relisted_listings(previous, snapshot(row("found", listing_id=None,
                                                        url=url))) == []
    current = row("found", listing_id=None,
                  url="https://broker.example.test/fake?utm_source=x&id=one")
    assert relisted_listings(previous, snapshot(current)) == [current]


@pytest.mark.parametrize("bad", [None, False, 12, [], "bad", {}, {"listings": None},
    {"listings": "bad"}, {"listings": [None]}, {"listings": [{}]},
    {"schema": "monitor/1", "brokers": []},
    snapshot(row("bogus")), snapshot(row("removed", url="not a URL")),
    snapshot(row("removed", url="https://broker.example.test:bad/fake")),
    snapshot(row("removed", url="https://fake:fake@broker.example.test/fake")),
])
def test_malformed_or_health_only_snapshots_never_raise(bad: Any) -> None:
    assert relisted_listings(bad, snapshot(row("found"))) == []
    assert relisted_listings(snapshot(row("removed")), bad) == []


@pytest.mark.parametrize(("key", "value"), [("id", []), ("id", ""), ("url", {}),
    ("broker_id", []), ("state", []), ("broker_id", " ")])
def test_invalid_record_fields_are_not_evidence(key: str, value: Any) -> None:
    invalid = row("removed")
    invalid[key] = value
    assert relisted_listings(snapshot(invalid), snapshot(row("found"))) == []


def test_conflicting_previous_observations_suppress_relist() -> None:
    assert relisted_listings(snapshot(row("removed"), row("found")),
                             snapshot(row("found"))) == []


def test_deterministic_order_duplicates_and_no_mutation() -> None:
    previous = snapshot(row("removed", listing_id="z"), row("removed", listing_id="a"),
                        row("removed", broker="aaa"))
    current = snapshot(row("found", listing_id="z"), row("found", listing_id="a"),
                       row("found", broker="aaa"), row("found", listing_id="a"))
    saved = deepcopy((previous, current))
    result = relisted_listings(previous, current)
    assert [(r["broker_id"], r["id"]) for r in result] == [
        ("aaa", "fake-listing"), ("fake-broker", "a"), ("fake-broker", "z")]
    assert relisted_listings(snapshot(*reversed(previous["listings"])),
                             snapshot(*reversed(current["listings"]))) == result
    assert (previous, current) == saved
    result[0]["state"] = "changed-output"
    assert (previous, current) == saved


@pytest.mark.parametrize("other_state", ["removed", "not_found", "error", "unknown"])
def test_conflicting_current_observations_suppress_relist(other_state: str) -> None:
    assert relisted_listings(snapshot(row("removed")),
                             snapshot(row("found"), row(other_state))) == []


def test_control_characters_are_not_normalized_into_valid_urls() -> None:
    invalid = row("removed", url="https://broker.example.test/\nfake")
    assert relisted_listings(snapshot(invalid), snapshot(row("found"))) == []


def test_ambiguous_current_duplicates_are_order_independent() -> None:
    first, second = row("found"), row("found", url="https://broker.example.test/other-fake")
    previous = snapshot(row("removed"))
    assert relisted_listings(previous, snapshot(first, second)) == []
    assert relisted_listings(previous, snapshot(second, first)) == []
