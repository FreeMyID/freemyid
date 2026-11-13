"""storage/db.py: indexed filters for the registry at scale (roadmap 0.7).

`events(action=...)` and `list_todos(broker_ids=...)` read through indexes on clear-text
id/enum columns, so a lookup no longer decrypts every row of the person. Fake people only.
"""
from __future__ import annotations

from freemyid.models import Actor, Event, Todo, TodoKind
from freemyid.storage import Store
from tests.conftest import make_profile


def _plan(store: Store, sql: str, args: tuple) -> str:
    rows = store._conn.execute("EXPLAIN QUERY PLAN " + sql, args).fetchall()
    return " ".join(str(r[-1]) for r in rows)


def _indexes(store: Store) -> set[str]:
    return {r[0] for r in store._conn.execute(
        "SELECT name FROM sqlite_master WHERE type='index'")}


# ------------------------------------------------------------------ events(action=...)


def test_events_action_filter(store):
    a, b = make_profile(), make_profile(label="Other")
    for p in (a, b):
        store.save_profile(p)
    store.log(Event(profile_id=a.id, actor=Actor.ENGINE, action="exposure_scan"))
    for i in range(30):
        store.log(Event(profile_id=a.id, broker_id=f"fake{i:03d}", actor=Actor.ENGINE,
                        action="presumed_listed"))
    store.log(Event(profile_id=b.id, actor=Actor.ENGINE, action="exposure_scan"))
    store.log(Event(profile_id=a.id, broker_id="fake001", actor=Actor.ENGINE,
                    action="exposure_scan"))

    got = store.events(a.id, action="exposure_scan")
    assert [e.broker_id for e in got] == ["fake001", None]          # newest first
    assert all(e.profile_id == a.id for e in got)
    assert [e.broker_id for e in store.events(a.id, "fake001", action="exposure_scan")] \
        == ["fake001"]
    assert len(store.events(a.id, action="exposure_scan", limit=1)) == 1
    assert len(store.events(action="exposure_scan")) == 3
    assert store.events(a.id, action="nothing_like_this") == []
    # no action: unchanged behaviour (positional pid/bid/limit still work)
    assert len(store.events(a.id, None, 5)) == 5
    assert len(store.events(a.id)) == 32


def test_events_action_lookup_uses_an_index(store):
    assert "ix_events_pas" in _indexes(store)
    plan = _plan(store, "SELECT id, data FROM events WHERE profile_id=? AND action=? "
                        "ORDER BY seq DESC LIMIT ?", ("p", "exposure_scan", 5))
    assert "ix_events_pas" in plan and "TEMP B-TREE" not in plan


# ------------------------------------------------------------------ list_todos(broker_ids=...)


def _todo(pid: str, bid: str | None, kind: TodoKind = TodoKind.ASSISTED_OPT_OUT) -> Todo:
    return Todo(profile_id=pid, broker_id=bid, kind=kind, title="Remove Tester from a site")


def test_list_todos_broker_filter(store):
    p, q = make_profile(), make_profile(label="Other")
    for x in (p, q):
        store.save_profile(x)
    mine = [_todo(p.id, f"fake{i:03d}") for i in range(20)]
    for t in mine:
        store.save_todo(t)
    store.save_todo(_todo(p.id, None, TodoKind.GOVERNMENT_PORTAL))
    store.save_todo(_todo(q.id, "fake001"))
    store.complete_todo(mine[2].id)

    got = store.list_todos(p.id, broker_ids=["fake001", "fake002", "fake404"])
    assert [t.id for t in got] == [mine[1].id]                      # fake002 is done
    got = store.list_todos(p.id, open_only=False, broker_ids={"fake001", "fake002"})
    assert [t.id for t in got] == [mine[1].id, mine[2].id]           # created_at order
    assert store.list_todos(p.id, broker_ids=[]) == []
    assert len(store.list_todos(broker_ids=["fake001"])) == 2       # both people
    assert len(store.list_todos(p.id, broker_ids=iter(["fake003"]))) == 1   # any iterable
    # no filter: unchanged (includes the broker-less to-do; positional open_only works)
    assert len(store.list_todos(p.id)) == 20
    assert len(store.list_todos(p.id, False)) == 21


def test_list_todos_broker_filter_many_ids(store):
    """More ids than SQLite's bound-parameter limit in one call still works."""
    p = make_profile()
    store.save_profile(p)
    store.save_todo(_todo(p.id, "fake40000"))
    ids = [f"fake{i:05d}" for i in range(40_001)]
    assert len(store.list_todos(p.id, broker_ids=ids)) == 1


def test_list_todos_broker_lookup_uses_an_index(store):
    assert "ix_todos_pb" in _indexes(store)
    plan = _plan(store, "SELECT id, data FROM todos WHERE profile_id=? AND broker_id IN (?) "
                        "AND done_at IS NULL", ("p", "b"))
    assert "ix_todos_pb" in plan


def test_new_indexes_are_added_to_an_existing_database(freemyid_env):
    """Migration: a database made before these indexes gets them on the next open."""
    s = Store()
    s._conn.execute("DROP INDEX ix_events_pas")
    s._conn.execute("DROP INDEX ix_todos_pb")
    s.close()
    s = Store()
    try:
        assert {"ix_events_pas", "ix_todos_pb"} <= _indexes(s)
        v = s._conn.execute("SELECT v FROM meta WHERE k='schema_version'").fetchone()[0]
        assert v == "1"            # additive index only: no schema version bump
    finally:
        s.close()
