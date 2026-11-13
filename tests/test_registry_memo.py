"""registry.load_registry: memoised per file version, fast YAML, alias limits (roadmap 0.7).

Fake brokers only (tests/fixtures/registry_min.yaml and tests/scale/registry_gen.py).
"""
from __future__ import annotations

import os
import shutil
from pathlib import Path

import pytest
import yaml

from freemyid import paths, registry
from tests.scale import registry_gen

MIN = Path(__file__).parent / "fixtures" / "registry_min.yaml"


def _copy(tmp_path: Path, name: str = "reg.yaml") -> Path:
    p = tmp_path / name
    shutil.copyfile(MIN, p)
    return p


def _bump(p: Path, text: str) -> None:
    """Rewrite `p` and move its mtime on, so the change is seen even on coarse clocks."""
    st = p.stat()
    p.write_text(text, encoding="utf-8")
    os.utime(p, ns=(st.st_atime_ns, st.st_mtime_ns + 2_000_000_000))


# ------------------------------------------------------------------ memo


def test_explicit_path_is_loaded_once_per_file_version(tmp_path, monkeypatch):
    p = _copy(tmp_path)
    calls = []
    real = registry.validate_text
    monkeypatch.setattr(registry, "validate_text", lambda t: calls.append(1) or real(t))
    a = registry.load_registry(p)
    b = registry.load_registry(p)
    assert a is b and len(calls) == 1
    _bump(p, p.read_text(encoding="utf-8").replace("Fake People", "Fake People 2"))
    c = registry.load_registry(p)
    assert c is not a and len(calls) == 2
    assert c.get("fakepeople").name == "Fake People 2 Search"
    assert registry.load_registry(p) is c


def test_default_load_is_memoised_and_still_reports_its_source(tmp_path):
    dest = paths.registry_cache_path()
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(MIN, dest)
    a = registry.load_registry()
    assert registry.load_registry() is a
    assert registry.registry_source() == "update"
    assert registry.load_warnings == []


def test_failures_are_not_memoised(tmp_path):
    p = tmp_path / "bad.yaml"
    p.write_text("brokers: [", encoding="utf-8")
    for _ in range(2):
        with pytest.raises(registry.RegistryError):
            registry.load_registry(p)
    _bump(p, MIN.read_text(encoding="utf-8"))
    assert registry.load_registry(p).get("fakepeople")


def test_size_cap_still_applies_after_a_memo_hit(tmp_path, monkeypatch):
    p = _copy(tmp_path)
    registry.load_registry(p)
    monkeypatch.setattr(registry, "MAX_REGISTRY_BYTES", 10)
    with pytest.raises(registry.RegistryError, match="larger"):
        registry.load_registry(p)


def test_a_replaced_file_is_reloaded(tmp_path):
    """An update swaps the file in with os.replace: new inode, maybe the same size."""
    p = _copy(tmp_path)
    a = registry.load_registry(p)
    new = tmp_path / "new.yaml"
    new.write_text(MIN.read_text(encoding="utf-8").replace("Fake People", "Fake Peoplf"),
                   encoding="utf-8")
    st = p.stat()
    os.utime(new, ns=(st.st_atime_ns, st.st_mtime_ns))     # same mtime and size on purpose
    new.replace(p)
    assert registry.load_registry(p) is not a
    assert registry.load_registry(p).get("fakepeople").name == "Fake Peoplf Search"


# ------------------------------------------------------------------ fast YAML + alias limits


def test_uses_the_c_loader_when_available():
    if getattr(yaml, "__with_libyaml__", False):
        assert registry._FAST_LOADER is yaml.CSafeLoader
    else:
        assert registry._FAST_LOADER is None


@pytest.fixture(params=["fast", "pure"])
def loader(request, monkeypatch):
    if request.param == "pure":
        monkeypatch.setattr(registry, "_FAST_LOADER", None)
    elif registry._FAST_LOADER is None:
        pytest.skip("PyYAML built without libyaml")
    return request.param


def test_both_loaders_give_the_same_registry(loader):
    text = registry_gen.registry_yaml(50)
    assert registry.validate_text(text) == registry_gen.registry(50)


def test_collection_aliases_refused_by_both_loaders(loader):
    with pytest.raises(registry.RegistryError, match="aliases"):
        registry.validate_text("a: &a [1,2]\nb: [*a,*a]\n")
    with pytest.raises(registry.RegistryError, match="aliases"):
        registry.validate_text("a: &a {k: v}\nb: *a\n")
    with pytest.raises(registry.RegistryError):
        registry.validate_text("a: &a [*a]\n")          # self-reference


def test_scalar_alias_count_is_capped(loader, monkeypatch):
    monkeypatch.setattr(registry, "MAX_YAML_ALIASES", 5)
    ok = "a: &s x\nb: [" + ", ".join(["*s"] * 5) + "]\n"
    with pytest.raises(registry.RegistryError, match="failed validation"):
        registry.validate_text(ok)                       # parses; just not a registry
    with pytest.raises(registry.RegistryError, match="aliases"):
        registry.validate_text(ok.replace("]", ", *s]"))


def test_scalar_alias_expansion_is_capped(loader, monkeypatch):
    """A big scalar aliased many times would expand far past the file size."""
    monkeypatch.setattr(registry, "MAX_REGISTRY_BYTES", 10_000)
    big = "y" * 4_000
    with pytest.raises(registry.RegistryError, match="aliases"):
        registry.validate_text(f"a: &s {big}\nb: [*s, *s, *s]\n")
