"""Rate limits stop repeat exposure requests politely and predictably."""
from __future__ import annotations

from collections.abc import Callable

import httpx
import pytest

from freemyid.config import Config
from freemyid.engine import exposure as ex
from freemyid.engine._dev import fixture_registry
from freemyid.exposure_models import HAND_REASONS, coverage_of
from freemyid.models import PersonName
from freemyid.netpolicy import NetPolicy
from tests.conftest import make_profile


def _registry(hosts: list[str]):
    base = fixture_registry()
    template = base.get("devauto")
    brokers = [
        template.model_copy(update={
            "id": f"ratelimit{index:02d}",
            "name": f"Rate Limit Test {index}",
            "url": f"https://{host}/",
            "domains": [host],
            "search_url_pattern": f"https://{host}/search/{{first}}-{{last}}",
            "priority": 100 - index,
        })
        for index, host in enumerate(hosts)
    ]
    return base.model_copy(update={"brokers": brokers})


class FakeFetcher:
    def __init__(self, outcomes: list[tuple[int, str] | Exception]) -> None:
        self.outcomes = list(outcomes)
        self.urls: list[str] = []

    def __call__(self, _broker, url: str) -> ex.Fetched:
        self.urls.append(url)
        outcome = self.outcomes.pop(0)
        if isinstance(outcome, Exception):
            raise outcome
        status, body = outcome
        return ex.Fetched(url, status, body)


def _profile(store, **updates):
    profile = make_profile(**updates)
    store.save_profile(profile)
    return profile


def _scan(store, registry, fetch: Callable, *, cfg: Config | None = None,
          profile_updates: dict | None = None, previous_names: bool = False,
          sleep: Callable[[float], None] = lambda _seconds: None):
    profile = _profile(store, **(profile_updates or {}))
    result = ex.scan_exposure(
        store,
        profile.id,
        registry=registry,
        fetch=fetch,
        use_browser=False,
        refresh=True,
        previous_names=previous_names,
        cfg=cfg or Config(min_delay_s=0, max_delay_s=0),
        sleep=sleep,
    )
    return profile, result


@pytest.mark.parametrize("status", [429, 503])
def test_rate_limited_status_becomes_check_by_hand(store, status: int) -> None:
    registry = _registry(["limited.example"])
    fetch = FakeFetcher([(status, "")])

    _profile, result = _scan(store, registry, fetch)

    entry = result.entries[0]
    assert (entry.status, entry.reason) == ("check_by_hand", "rate_limited")
    assert HAND_REASONS["rate_limited"] == (
        "The site asked us to slow down. Try again tomorrow."
    )
    coverage = coverage_of(result.entries)
    assert coverage.sites_total == coverage.check_by_hand == 1
    assert fetch.urls == ["https://limited.example/search/jane-testperson"]


def test_rate_limited_host_is_not_requested_again_in_same_scan(store) -> None:
    registry = _registry(["shared.example", "shared.example", "other.example"])
    fetch = FakeFetcher([
        (429, ""),
        (200, "<p>No records found</p>"),
    ])

    _profile, result = _scan(store, registry, fetch)

    entries = {entry.broker_id: entry for entry in result.entries}
    assert entries["ratelimit00"].reason == "rate_limited"
    assert entries["ratelimit01"].status == "check_by_hand"
    assert entries["ratelimit01"].reason == "rate_limited"
    assert entries["ratelimit02"].status == "not_found"
    assert fetch.urls == [
        "https://shared.example/search/jane-testperson",
        "https://other.example/search/jane-testperson",
    ]
    coverage = coverage_of(result.entries)
    assert coverage.sites_total == 3
    assert coverage.check_by_hand == 2
    assert coverage.sites_checked == 1


def test_three_slow_or_rate_limited_answers_stop_later_fetches(store) -> None:
    registry = _registry([
        "one.example", "two.example", "three.example", "four.example", "five.example",
    ])
    fetch = FakeFetcher([
        ex.FetchFailed("too_slow"),
        (503, ""),
        ex.FetchFailed("too_slow"),
    ])

    _profile, result = _scan(store, registry, fetch)

    assert len(fetch.urls) == 3
    assert [entry.reason for entry in result.entries] == [
        "too_slow", "rate_limited", "too_slow", "too_slow", "too_slow",
    ]
    assert all(entry.status == "check_by_hand" for entry in result.entries)
    coverage = coverage_of(result.entries)
    assert coverage.sites_total == coverage.check_by_hand == 5
    assert coverage.sites_checked == 0


def test_rate_limited_optional_search_keeps_successful_main_listing(store) -> None:
    registry = _registry(["extras.example"])
    main_page = (
        '<div class="result"><a class="view" href="/p/current">View</a>'
        '<span class="name">Jane Q Testperson</span><span class="age">Age 46</span>'
        '<span class="loc">Springfield, IL</span></div>'
    )
    fetch = FakeFetcher([
        (200, main_page),
        (429, "slow down"),
    ])
    profile, result = _scan(
        store,
        registry,
        fetch,
        profile_updates={"previous_names": [PersonName(first="Jane", last="Oldname")]},
        previous_names=True,
    )

    entry = result.entries[0]
    assert (entry.status, entry.reason) == ("check_by_hand", "rate_limited")
    assert [listing.url for listing in entry.listings] == [
        "https://extras.example/p/current",
    ]
    assert [listing.url for listing in store.list_listings(profile.id, "ratelimit00")] == [
        "https://extras.example/p/current",
    ]
    assert fetch.urls == [
        "https://extras.example/search/jane-testperson",
        "https://extras.example/search/jane-oldname",
    ]


def test_retry_after_header_does_not_extend_the_polite_gap(store, monkeypatch) -> None:
    from freemyid.engine import outbox

    monkeypatch.setattr(outbox, "dev_fixture_base", lambda: None)
    registry = _registry(["retry.example", "next.example"])
    requests: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        requests.append(str(request.url))
        if request.url.host == "retry.example":
            return httpx.Response(429, headers={"Retry-After": "7200"}, text="slow down")
        return httpx.Response(200, text="No records found")

    sleeps: list[float] = []
    cfg = Config(min_delay_s=4, max_delay_s=4)
    with httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=False) as client:
        fetch = ex.http_fetcher(NetPolicy(registry), client=client)
        _profile, result = _scan(store, registry, fetch, cfg=cfg, sleep=sleeps.append)

    assert [entry.reason for entry in result.entries] == ["rate_limited", None]
    assert len(requests) == 2
    assert sleeps == [4]
