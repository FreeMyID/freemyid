"""Every custom pytest marker the suite uses is registered once, in pyproject.toml."""
from __future__ import annotations

import re
import tomllib

from tests.conftest import ROOT

BUILTIN = {"parametrize", "xfail", "skip", "skipif", "filterwarnings", "usefixtures"}


def _registered() -> dict[str, str]:
    cfg = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    lines = cfg["tool"]["pytest"]["ini_options"]["markers"]
    return {ln.split(":", 1)[0].strip(): ln for ln in lines}


def test_used_markers_are_registered_in_pyproject():
    used = set()
    for f in (ROOT / "tests").rglob("*.py"):
        used |= set(re.findall(r"pytest\.mark\.([a-z_]+)", f.read_text(encoding="utf-8")))
    assert used - BUILTIN - set(_registered()) == set()
    assert "scale" in _registered()


def test_no_conftest_registers_markers_again():
    for f in (ROOT / "tests").rglob("conftest.py"):
        assert '"markers"' not in f.read_text(encoding="utf-8"), f
