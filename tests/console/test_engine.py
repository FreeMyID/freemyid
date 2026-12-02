"""Console snapshots. No Textual."""

from __future__ import annotations

import ast
from pathlib import Path

import pytest

from freemyid.console import engine
from tests.console.sample import (
    CHECK_URL,
    DOB,
    EMAIL,
    LETTER,
    LISTING,
    PHONE,
    RESIDENCE,
    STREET,
    jane_docs,
    jane_snapshot,
)

ROOT = Path(__file__).resolve().parents[2]
CLEAN = ("__init__.py", "engine.py", "render.py", "control.py")


def test_layers_do_not_import_textual() -> None:
    for name in CLEAN:
        tree = ast.parse((ROOT / "src" / "freemyid" / "console" / name).read_text())
        for node in ast.walk(tree):
            if isinstance(node, ast.Import):
                modules = [alias.name for alias in node.names]
            elif isinstance(node, ast.ImportFrom):
                modules = [node.module or ""]
            else:
                continue
            assert all("textual" not in module for module in modules), name


def test_package_import_does_not_load_textual() -> None:
    import subprocess
    import sys
    code = "import freemyid.console, sys; raise SystemExit('textual' in sys.modules)"
    proc = subprocess.run(
        [sys.executable, "-c", code], cwd=ROOT, env={**dict(**__import__("os").environ),
                                                     "PYTHONPATH": str(ROOT / "src")},
        capture_output=True, text=True, check=False,
    )
    assert proc.returncode == 0, proc.stderr


def test_state_words_merge_requested_and_keep_confirmed() -> None:
    snap = jane_snapshot()
    jane = snap.people[0]
    assert jane.requested == 2
    assert jane.confirmed == 1
    assert jane.needs_you == 1
    assert jane.listed_again == 1
    assert jane.cant_reach == 1
    assert jane.open_todos == 1
    states = {site.broker_id: site.state for site in jane.sites}
    assert states["mylife"] == "removed"
    assert states["truepeoplesearch"] == "found"


def test_personal_fields_are_dropped() -> None:
    snap = jane_snapshot()
    blob = repr(snap)
    for secret in (STREET, PHONE, EMAIL, DOB, RESIDENCE, LISTING, CHECK_URL, LETTER):
        assert secret not in blob
    assert snap.registry_source == "sample"
    assert snap.secrets_backend == "keyring"
    assert snap.schedule_installed is True
    assert snap.schedule_detail == "systemd timer: active, enabled"
    assert "09:00" not in snap.schedule_detail
    card = snap.exposure[0]
    assert card.score == 42
    assert card.sites == ("Spokeo",)
    assert snap.doctor[1].detail.startswith("/home/")  # kept on the row; render hides it


def test_score_zero_is_a_score_and_a_missing_scan_is_not() -> None:
    assert jane_snapshot(score=0).exposure[0].score == 0
    assert jane_snapshot(score=None).exposure[0].score is None


def test_unknown_secret_backend_and_path_detail_are_dropped() -> None:
    docs = jane_docs()
    docs["secrets"] = {"schema": "secrets/1", "backend": "/tmp/key-file", "usable": True,
                       "configured": None, "keychain_available": False}
    docs["schedule"] = {"schema": "schedule/1", "platform": "linux", "installed": True,
                        "detail": "/home/someone/.config/systemd/user/freemyid.timer"}
    snap = engine.snapshot_from_docs(**docs)
    assert snap.secrets_backend == ""
    assert snap.schedule_detail == "Installed."
    assert "/home/" not in snap.schedule_detail


def test_wrong_schema_raises_and_missing_docs_are_empty() -> None:
    with pytest.raises(engine.SchemaError):
        engine.snapshot_from_docs(status={"schema": "status/2"})
    empty = engine.snapshot_from_docs()
    assert empty.people == ()
    assert empty.practice is True


def test_load_snapshot_on_an_empty_home_is_practice_mode() -> None:
    engine.clear_caches()
    snap = engine.load_snapshot()
    assert snap.loading is False
    assert snap.not_configured is None
    assert snap.people == ()
    assert snap.practice is True
    assert snap.secrets_backend in {"", *engine.SECRET_BACKENDS}
    assert "09:00" not in snap.schedule_detail
    assert "/" not in snap.schedule_detail
    assert "\\" not in snap.schedule_detail


def test_load_snapshot_hides_the_exception_message(monkeypatch) -> None:
    def boom() -> None:
        raise RuntimeError("secret path /home/hidden/freemyid.db")

    monkeypatch.setattr(engine, "_load_snapshot", boom)
    snap = engine.load_snapshot()
    assert snap.not_configured == "Not configured yet (RuntimeError)."
    assert "/home/hidden" not in (snap.not_configured or "")
