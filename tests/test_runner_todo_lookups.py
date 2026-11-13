"""The run loop reads only the to-dos of the site it is working on (roadmap 0.7).

Every "does this site already have an open to-do?" check asks the store for that site's
to-dos (`Store.list_todos(broker_ids=...)`, an index), so the to-dos read per run grow with
the number of sites, not with its square. Synthetic registry, fake people, dry runs only.
"""
from __future__ import annotations

import asyncio
from typing import Any

from freemyid.engine.runner import Runner
from freemyid.storage import Store
from tests.conftest import make_profile
from tests.scale import registry_gen

N = 200


class _Notes:
    def notify(self, title: str, body: str, url: str | None = None) -> None:
        pass


def _runner(store: Store, reg: Any) -> Runner:
    return Runner(store, reg, scan_only=False, dry_run=True, interactive=False,
                  broker_ids=None, only_due=False, notifier=_Notes(), state_laws={})


def test_runner_uses_one_policy(store, fake_registry):
    r = _runner(store, fake_registry)
    assert r.netpolicy() is r.netpolicy()
    p = make_profile()
    b = fake_registry.brokers[0]
    assert r._ctx(p, b).netpolicy is r._ctx(p, b).netpolicy


def test_rerun_reads_each_sites_todos_not_every_todo(store):
    reg = registry_gen.registry(N)
    prof = make_profile()
    store.save_profile(prof)
    asyncio.run(_runner(store, reg).run([prof]))
    n_todos = len(store.list_todos(prof.id))
    assert n_todos > N // 2                       # most sites left a to-do

    r = _runner(store, reg)
    seen = {"calls": 0, "rows": 0, "unfiltered": 0}
    real = r.store.list_todos

    def counting(*a: Any, **kw: Any) -> Any:
        out = real(*a, **kw)
        seen["calls"] += 1
        seen["rows"] += len(out)
        seen["unfiltered"] += kw.get("broker_ids") is None
        return out
    r.store.list_todos = counting                 # type: ignore[method-assign]
    asyncio.run(r.run([prof]))
    assert seen["calls"] >= N                     # the checks still happen per site...
    assert seen["rows"] <= 10 * N, seen           # ...but each reads that site's to-dos only
    assert seen["unfiltered"] <= 5, seen          # whole-person reads: once per run, not per site
