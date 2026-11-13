"""models.Registry: id lookups at scale stay correct (roadmap 0.7). Fake brokers only."""
from __future__ import annotations

import time

import pytest
from pydantic import ValidationError

from freemyid.models import Registry
from tests.scale import registry_gen


def _reg(n: int) -> Registry:
    return registry_gen.registry(n).model_copy(deep=True)


def test_get_finds_every_broker_and_raises_keyerror():
    reg = _reg(300)
    for b in reg.brokers:
        assert reg.get(b.id) is b
    with pytest.raises(KeyError):
        reg.get("not_a_broker")


def test_get_is_fast_at_scale():
    reg = _reg(2000)
    ids = [b.id for b in reg.brokers]
    reg.get(ids[0])
    t = time.perf_counter()
    for i in ids:
        reg.get(i)
    # a dict lookup each: 2,000 linear scans took ~0.1 s; an index takes ~1 ms
    assert time.perf_counter() - t < 0.02


def test_get_follows_a_replaced_brokers_list():
    reg = _reg(20)
    first = reg.brokers[0]
    assert reg.get(first.id) is first
    keep = [b for b in reg.brokers if b.id != first.id and not b.covered_by
            and not b.feeds_from]
    reg.brokers = keep                                # validate_assignment re-checks ids
    with pytest.raises(KeyError):
        reg.get(first.id)
    assert reg.get(keep[0].id).id == keep[0].id
    copy = reg.model_copy(update={"brokers": [first]})
    assert copy.get(first.id) is first
    with pytest.raises(KeyError):
        copy.get(keep[0].id)


def test_get_follows_in_place_changes():
    reg = _reg(20)
    a, b = reg.brokers[0], reg.brokers[1]
    reg.get(a.id)
    reg.brokers[0], reg.brokers[1] = b, a             # same list, same length
    assert reg.get(a.id) is a and reg.get(b.id) is b
    other = _reg(25).brokers[22]
    reg.brokers.append(other)
    assert reg.get(other.id) is other
    reg.brokers.pop()
    with pytest.raises(KeyError):
        reg.get(other.id)


def test_lookup_cache_does_not_affect_equality_or_dumps():
    a, b = _reg(30), _reg(30)
    a.get(a.brokers[5].id)
    assert a == b
    assert a.model_dump() == b.model_dump()
    assert "_" not in "".join(k[0] for k in a.model_dump())


def test_duplicate_ids_reported_once_each():
    reg = _reg(10).model_dump()
    reg["brokers"] += [reg["brokers"][2], reg["brokers"][2], reg["brokers"][4]]
    with pytest.raises(ValidationError, match="duplicate broker ids") as e:
        Registry.model_validate(reg)
    ids = sorted({reg["brokers"][2]["id"], reg["brokers"][4]["id"]})
    assert str(ids) in str(e.value)


def test_unique_id_check_is_linear():
    data = _reg(2000).model_dump()
    t = time.perf_counter()
    Registry.model_validate(data)
    took = time.perf_counter() - t
    small = _reg(1000).model_dump()
    t = time.perf_counter()
    Registry.model_validate(small)
    assert took < 3 * (time.perf_counter() - t) + 0.05
