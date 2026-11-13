"""qa-security review of the extension pairing branch (Marcus Webb, 2026-11-13).

Regression tests for the findings in docs/EXTENSION.md section 5 ("Reviewed"):
EXT-R1 fill plans rate limited, EXT-R3 launcher never written from a bad id, EXT-R4 bridge read
timeout, EXT-R5 non-ASCII secrets and codes refused cleanly, EXT-R6 inbox requests that arrive
during a run still run, EXT-R7 the content script's re-check helpers are the app's own.
"""
from __future__ import annotations

import http.client
import json
import socket
import time
from pathlib import Path

import pytest

from freemyid import extension_link as el
from freemyid.engine import filler

ROOT = Path(__file__).resolve().parents[1]
FF = "firefox:extension@freemyid.org"


def _pair(origin: str = FF) -> None:
    code = el.start_pairing(origin)
    assert el.confirm_pairing(code) == origin


@pytest.fixture
def bridge(store, fake_registry):
    from freemyid.storage import Store
    b = el.Bridge(Store, lambda: fake_registry, lambda: True).start()
    yield b
    b.stop()


def _post(b: el.Bridge, path: str, body: dict, **headers: str) -> tuple[int, dict]:
    conn = http.client.HTTPConnection("127.0.0.1", b.port, timeout=5)
    h = {"Host": f"127.0.0.1:{b.port}", "Content-Type": "application/json",
         "Authorization": f"Bearer {b.token}", **headers}
    conn.request("POST", path, body=json.dumps(body).encode(), headers=h)
    r = conn.getresponse()
    out = (r.status, json.loads(r.read()))
    conn.close()
    return out


# ------------------------------------------------------------------ binding and size (guards)

def test_bridge_listens_on_loopback_only(bridge) -> None:
    assert bridge.server is not None
    assert bridge.server.server_address[0] == "127.0.0.1"


def test_bridge_refuses_an_oversized_body_before_reading_it(bridge) -> None:
    _pair()
    conn = http.client.HTTPConnection("127.0.0.1", bridge.port, timeout=5)
    conn.putrequest("POST", "/v1/fill-plan", skip_host=True)
    for k, v in {"Host": f"127.0.0.1:{bridge.port}", "Content-Type": "application/json",
                 "Authorization": f"Bearer {bridge.token}",
                 "Content-Length": str(el.MAX_BRIDGE_BODY + 1)}.items():
        conn.putheader(k, v)
    conn.endheaders()
    r = conn.getresponse()
    assert r.status == 413
    conn.close()


# ------------------------------------------------------------- EXT-R1: fill plans rate limited

def test_fill_plans_are_rate_limited(bridge, monkeypatch) -> None:
    """A paired (or compromised) extension cannot walk every broker for the person's details."""
    _pair()
    body = {"origin": FF, "broker_id": "fakepeople", "controls": []}
    codes = [_post(bridge, "/v1/fill-plan", body)[1].get("error") for _ in range(40)]
    assert "busy" in codes
    assert codes.count("busy") >= 40 - el.FILL_LIMITS[0][1]


def test_rate_limit_window_moves_on(bridge, monkeypatch) -> None:
    _pair()
    clock = [1000.0]
    monkeypatch.setattr(el.time, "monotonic", lambda: clock[0])
    allowed = sum(bridge._fill_allowed() for _ in range(100))
    assert allowed == el.FILL_LIMITS[0][1]
    clock[0] += el.FILL_LIMITS[0][0] + 1
    assert bridge._fill_allowed()


# ------------------------------------------------- EXT-R3: launcher never written from a bad id

def test_register_host_refuses_a_bad_id_before_writing_the_launcher(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(el, "_platform", lambda: "linux")
    monkeypatch.setenv("HOME", str(tmp_path))
    with pytest.raises(ValueError):
        el.register_host(("abc'; touch pwned; echo '",))
    assert not (el._dir() / "native-host.sh").exists()
    assert not (el._dir() / "native-host.cmd").exists()


def test_launcher_quotes_the_interpreter_path(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(el, "_platform", lambda: "linux")
    monkeypatch.setattr(el.sys, "executable", "/opt/it's here/python3")
    p = el.host_program(())
    text = p.read_text(encoding="utf-8")
    assert "exec '/opt/it'\"'\"'s here/python3' -m freemyid.native_host" in text


# ---------------------------------------------------------------- EXT-R4: bridge read timeout

def test_a_silent_connection_is_dropped(store, fake_registry, monkeypatch) -> None:
    """An unauthenticated local process cannot hold the bridge's threads open forever."""
    from freemyid.storage import Store
    monkeypatch.setattr(el, "BRIDGE_READ_TIMEOUT_S", 0.3)
    b = el.Bridge(Store, lambda: fake_registry, lambda: True).start()
    try:
        s = socket.create_connection(("127.0.0.1", b.port), timeout=5)
        s.sendall(b"POST /v1/fill-plan HTTP/1.1\r\n")    # ... and then nothing
        t0 = time.monotonic()
        assert s.recv(1024) == b""                         # the server closed it
        assert time.monotonic() - t0 < 4
        s.close()
    finally:
        b.stop()


# ------------------------------------------------- EXT-R5: non-ASCII secrets and codes refused

def test_bridge_refuses_a_non_ascii_secret_with_a_403(bridge) -> None:
    _pair()
    conn = http.client.HTTPConnection("127.0.0.1", bridge.port, timeout=5)
    conn.putrequest("POST", "/v1/fill-plan", skip_host=True)
    body = b'{"origin":"firefox:extension@freemyid.org","broker_id":"x","controls":[]}'
    for k, v in {"Host": f"127.0.0.1:{bridge.port}", "Content-Type": "application/json",
                 "Content-Length": str(len(body))}.items():
        conn.putheader(k, v)
    conn.putheader("Authorization", "Bearer \xe9t\xe9".encode("latin-1"))
    conn.endheaders(body)
    assert conn.getresponse().status == 403
    conn.close()


@pytest.mark.parametrize("typed", ["１２３４５６",   # full-width digits
                                   "١٢٣٤٥٦",   # Arabic-Indic
                                   "12345\xe9"])
def test_a_non_ascii_code_is_a_wrong_code(typed: str) -> None:
    el.start_pairing(FF)
    assert el.confirm_pairing(typed) is None
    assert el.pending_pairing() is not None            # one wrong try, not a crash
    assert not el.is_paired(FF)


# --------------------------------------- EXT-R6: requests that arrive during a run still run

def test_inbox_requests_arriving_during_a_run_are_run_too(bridge, monkeypatch) -> None:
    runs: list[list[str]] = []

    def fake_process(store, registry, *, dry_run, run=None):
        ids = el.take_inbox()
        if ids:
            runs.append(ids)
        if len(runs) == 1 and ids:
            el.queue_removal("fakeppl2", FF)               # the person clicked again meanwhile
        return ids

    monkeypatch.setattr(el, "process_inbox", fake_process)
    el.queue_removal("fakepeople", FF)
    assert bridge.inbox() == {"ok": True}
    for _ in range(100):
        if bridge._inbox_lock.acquire(blocking=False):
            bridge._inbox_lock.release()
            break
        time.sleep(0.02)
    assert runs == [["fakepeople"], ["fakeppl2"]]
    assert el.take_inbox() == []


# --------------------------------- EXT-R7: re-check helpers in the extension are the app's own

def test_the_extension_rechecks_boxes_with_the_apps_own_helpers() -> None:
    js = (ROOT / "extension" / "src" / "content" / "assisted-fill.js").read_text(encoding="utf-8")
    block = js.split("const HELPERS = (() => {")[1].split("return { captchaOrHidden, trulyVisible };")[0]
    assert block.strip() == filler._JS_HELPERS.strip()


# ------------------------------------- the host checks the form layout before relaying it

@pytest.mark.parametrize("controls", [[{"key": "f0", "value": "typed text"}],
                                      [{"key": "f0", "label": "x" * 201}],
                                      [{"key": "f0", "visible": "yes"}]])
def test_host_refuses_a_bad_layout_without_asking_the_app(controls, monkeypatch) -> None:
    from freemyid import native_host
    _pair()
    asked: list[str] = []
    monkeypatch.setattr(el, "bridge_call", lambda path, payload, **kw: asked.append(path))
    reply = native_host.handle_message(
        {"v": 1, "type": "fill_plan", "id": "3f2c9d1e-0000-4000-8000-000000000009",
         "broker_id": "fakepeople", "controls": controls}, origin=FF)
    assert reply["ok"] is False and reply["error"] == "bad_request"
    assert asked == []
