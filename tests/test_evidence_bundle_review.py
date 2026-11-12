"""qa-security review of WO-623 (evidence_bundle.py), SEC-623-1..6.

Each strict xfail demonstrates a finding against efa424b and flips to XPASS (and fails the
suite) once the fix lands, so the fixer must remove the marker. Fake person only.
"""
from __future__ import annotations

import json
import warnings
import zipfile
from pathlib import Path

import pytest

from freemyid import evidence_bundle as eb
from tests import test_evidence_bundle as _tb

# reuse the WO-623 fixtures (built bundle of a fake person)
case = _tb.case
built = _tb.built


def _rezip(src: Path, dst: Path, extra: list[tuple[str, bytes]] | None = None,
           first: list[tuple[str, bytes]] | None = None) -> Path:
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for name, data in first or []:
            zout.writestr(name, data)
        for info in zin.infolist():
            zout.writestr(info, zin.read(info))
        for name, data in extra or []:
            zout.writestr(name, data)
    return dst


def _no_raise(path, **kw) -> eb.VerifyReport:
    """verify_bundle must always return a report for untrusted input, never raise."""
    try:
        return eb.verify_bundle(path, **kw)
    except Exception as exc:  # noqa: BLE001
        pytest.fail(f"verify_bundle raised {type(exc).__name__} on untrusted input")


# --------------------------------------------------------------------------- SEC-623-1


@pytest.mark.xfail(strict=True, reason="SEC-623-1: a raw byte flip in the zip raises "
                   "BadZipFile/zlib.error out of verify_bundle instead of a BROKEN report")
def test_raw_byte_flip_in_zip_is_reported_not_raised(built, tmp_path):
    raw = bytearray(built["zip"].read_bytes())
    with zipfile.ZipFile(built["zip"]) as z:
        info = z.getinfo(next(n for n in z.namelist() if n.startswith("evidence/0001_")))
    # local header is 30 bytes + name + extra; flip one byte in the compressed data
    off = info.header_offset + 30 + len(info.filename.encode()) + len(info.extra) + 2
    raw[off] ^= 0x01
    bad = tmp_path / "flipped.zip"
    bad.write_bytes(bytes(raw))
    r = _no_raise(bad)
    assert not r.ok


@pytest.mark.xfail(strict=True, reason="SEC-623-1: hostile manifest values (float, non-ASCII "
                   "prev_hash, lone surrogate, deep nesting) raise out of verify_bundle")
@pytest.mark.parametrize("mutate", ["float", "nonascii_prev", "surrogate", "deep"])
def test_hostile_manifest_values_are_reported_not_raised(built, mutate):
    d = built["dir"]
    text = (d / "manifest.json").read_text("utf-8")
    m = json.loads(text)
    if mutate == "float":
        m["entries"][0]["seq"] = 0.5
        out = json.dumps(m)
    elif mutate == "nonascii_prev":
        m["entries"][1]["prev_hash"] = "é" * 64
        out = json.dumps(m)
    elif mutate == "surrogate":
        out = json.dumps(m)[:-1] + ',"x":"\\ud800"}'
    else:
        out = json.dumps(m)[:-1] + ',"x":' + "[" * 100000 + "]" * 100000 + "}"
    (d / "manifest.json").write_text(out, "utf-8")
    r = _no_raise(d)
    assert not r.ok


# --------------------------------------------------------------------------- SEC-623-2


@pytest.mark.xfail(strict=True, reason="SEC-623-2: duplicate member names: verify hashes the "
                   "last copy, extractors may show the first; must be BROKEN")
def test_duplicate_member_names_are_rejected(built, tmp_path):
    with zipfile.ZipFile(built["zip"]) as z:
        name = next(n for n in z.namelist() if n.startswith("evidence/0000_"))
    with warnings.catch_warnings():  # zipfile warns on the duplicate while writing
        warnings.simplefilter("ignore")
        bad = _rezip(built["zip"], tmp_path / "dup.zip",
                     first=[(name, b"To: privacy@broker.example\r\n\r\nA DIFFERENT LETTER")])
    r = _no_raise(bad)
    assert not r.ok


@pytest.mark.xfail(strict=True, reason="SEC-623-2: names verify ignores (other case, "
                   "backslash, unknown top-level) collide with real files on Windows/macOS "
                   "extraction; must be BROKEN")
@pytest.mark.parametrize("shadow", ["Evidence/{f}", "evidence\\{f}", "EVIDENCE_NOTE.eml"])
def test_shadow_names_outside_the_checked_set_are_rejected(built, tmp_path, shadow):
    with zipfile.ZipFile(built["zip"]) as z:
        f = next(n for n in z.namelist() if n.startswith("evidence/0000_")).split("/", 1)[1]
    bad = _rezip(built["zip"], tmp_path / "shadow.zip",
                 extra=[(shadow.format(f=f), b"To: x@broker.example\r\n\r\nFORGED")])
    r = _no_raise(bad)
    assert not r.ok


# --------------------------------------------------------------------------- SEC-623-3


@pytest.mark.xfail(strict=True, reason="SEC-623-3: manifest.json bytes are not required to be "
                   "canonical(manifest)+newline, so a duplicate-key shadow passes")
def test_manifest_must_be_canonical_bytes(built):
    d = built["dir"]
    real = (d / "manifest.json").read_bytes()
    # a reader that keeps the FIRST duplicate key (or a human in a text editor) sees
    # app_version "9.9.9"; json.loads keeps the last, real one, so every hash still matches
    forged = b'{"app_version":"9.9.9",' + real[1:]
    (d / "manifest.json").write_bytes(forged)
    sums = (d / "SHA256SUMS.txt").read_text("utf-8").replace(
        eb._sha(real), eb._sha(forged))
    (d / "SHA256SUMS.txt").write_text(sums, "utf-8")
    r = _no_raise(d)
    assert not r.ok


# --------------------------------------------------------------------------- SEC-623-4


@pytest.mark.xfail(strict=True, reason="SEC-623-4: no size cap before reading manifest.json/"
                   "SHA256SUMS.txt from a zip (zip bomb = whole member in memory)")
def test_oversized_manifest_member_is_refused_before_reading(built, tmp_path, monkeypatch):
    with zipfile.ZipFile(built["zip"]) as z:
        names = z.namelist()
        members = {n: z.read(n) for n in names}
    padded = members["manifest.json"][:-1] + b" " * (20 << 20) + b"\n"
    bomb = tmp_path / "bomb.zip"
    with zipfile.ZipFile(bomb, "w", compression=zipfile.ZIP_DEFLATED) as z:
        for n in names:
            z.writestr(n, padded if n == "manifest.json" else members[n])
    real_read = zipfile.ZipFile.read

    def guarded(self, name, pwd=None):
        info = name if isinstance(name, zipfile.ZipInfo) else self.getinfo(name)
        if info.file_size > (8 << 20):
            raise MemoryError("simulated: member inflated without a size check")
        return real_read(self, name, pwd)

    monkeypatch.setattr(zipfile.ZipFile, "read", guarded)
    r = _no_raise(bomb)
    assert not r.ok


# --------------------------------------------------------------------------- SEC-623-5


@pytest.mark.xfail(strict=True, reason="SEC-623-5: a wrong passphrase reports only 'cannot "
                   "open the bundle (BundleError)', not that the passphrase is wrong")
def test_wrong_passphrase_is_named(built, tmp_path):
    enc = eb.export_zip(built["store"], built["manifest"], tmp_path / "b.fmb",
                        evidence=built["evidence"], passphrase="correct horse")
    r = eb.verify_bundle(enc, passphrase="wrong horse")
    assert not r.ok and "passphrase" in r.summary().lower()
