"""netpolicy at registry scale (roadmap 0.7): host checks walk the host's labels against a
set instead of scanning the whole allowlist. Same answers as the scan, at 2,000 domains.
Synthetic *.example.test brokers only; no network."""
from __future__ import annotations

import random
import time

from freemyid import netpolicy
from freemyid.netpolicy import NetPolicy
from tests.scale import registry_gen


def _scan(host: str, allowed: set[str]) -> bool:
    """The original rule, kept here as the reference."""
    host = netpolicy._norm(host)
    return bool(host) and any(host == a or host.endswith("." + a) for a in allowed)


def test_two_thousand_domains_same_answers_and_fast():
    reg = registry_gen.registry(2000)
    pol = NetPolicy(reg)
    doms = [d for b in reg.brokers for d in b.domains]
    assert len(doms) >= 2000
    rng = random.Random(7)
    hosts = []
    for d in rng.sample(doms, 60):
        hosts += [d, f"www.{d}", f"a.b.{d}", f"{d}.evil.example", f"x{d}", d[1:],
                  f"{d}.", f"WWW.{d.upper()}", f"..{d}", f"[{d}]", d.split(".", 1)[1]]
    hosts += ["example.test", "test", "", ".", "evil.example", "localhost", "127.0.0.1"]
    for h in hosts:
        assert pol.is_allowed(h) == _scan(h, pol.allowed), h
        assert pol.is_allowed(f"https://{h}/path") == \
            (bool(netpolicy.host_of(f"https://{h}/path"))
             and _scan(netpolicy.host_of(f"https://{h}/path") or "", pol.allowed)), h

    t = time.perf_counter()
    for _ in range(50):
        for h in hosts:
            pol.is_allowed(h)
    took = time.perf_counter() - t
    # ~34,000 checks: a scan of 2,000 entries each took ~8 s; a label walk takes ms
    assert took < 0.5, f"{len(hosts) * 50} checks took {took:.2f}s"


def test_label_walk_matches_the_scan_on_odd_entries():
    """Entries the registry would never hold still get the scan's exact answer."""
    allowed = {"example.com", "Upper.Example", "", ".lead.example", "a..b.example", "x"}
    for h in ["example.com", "a.example.com", "upper.example", "Upper.Example", "q.x",
              "x", "foo.", "foo.]", "w..lead.example", ".lead.example", "c.a..b.example",
              "a..b.example", "b.example", "ample.com", "[::1]", "[example.com]"]:
        assert netpolicy._host_ok(h, allowed) == _scan(h, allowed), h
