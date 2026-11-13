"""The extension's real background script (extension/src/background/main.js) under Node with a
fake browser API (tests/extension_js/background_harness.mjs).

It checks the one place that decides which broker's details a fill may ask the app for: a page
may act only on its own broker, a popup only on the broker of the tab it names, and in both cases
the form that is scanned must still be on that broker's site (review EXT-R8, 2026-11-13).
Skipped when Node is not installed. No network, nothing written.
"""
from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="node is not installed")


@pytest.fixture(scope="module")
def results() -> dict:
    assert NODE is not None
    out = subprocess.run(
        [NODE, str(ROOT / "tests" / "extension_js" / "background_harness.mjs"),
         str(ROOT / "extension" / "src" / "background" / "main.js")],
        capture_output=True, text=True, timeout=60, check=True)
    return json.loads(out.stdout)


def test_a_fill_on_the_brokers_own_page_reaches_the_app(results) -> None:
    r = results["banner_same_broker"]
    assert r["reply"] == {"ok": True, "filled": 1, "skipped": 0}
    assert r["native"] == ["fill_plan"] and r["toTab"] == ["fmid.scan", "fmid.apply"]


def test_a_page_cannot_ask_for_another_brokers_details(results) -> None:
    r = results["banner_other_broker"]
    assert r["reply"]["ok"] is False and r["native"] == [] and r["toTab"] == []


@pytest.mark.parametrize("case", ["banner_tab_moved_on", "banner_scan_without_host",
                                  "popup_tab_moved_on"])
def test_a_scan_from_another_site_never_reaches_the_app(results, case: str) -> None:
    r = results[case]
    assert r["reply"] == {"ok": False, "error": "not_allowed"}
    assert r["native"] == [] and "fmid.apply" not in r["toTab"]


def test_a_frame_cannot_start_a_fill(results) -> None:
    r = results["banner_in_a_frame"]
    assert r["reply"]["ok"] is False and r["native"] == []


def test_the_popup_fills_only_a_listed_brokers_tab(results) -> None:
    assert results["popup_same_broker"]["native"] == ["fill_plan"]
    r = results["popup_not_a_broker"]
    assert r["reply"]["ok"] is False and r["native"] == [] and r["toTab"] == []


def test_a_page_cannot_pair_or_queue_another_broker(results) -> None:
    assert results["page_asks_pair_start"]["reply"] == {"ok": False, "error": "not_allowed"}
    assert results["page_asks_pair_start"]["native"] == []
    assert results["page_removal_other_broker"]["reply"]["ok"] is False
    assert results["page_removal_other_broker"]["native"] == []
