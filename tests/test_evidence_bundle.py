"""WO-623: tamper-evident evidence bundle (src/freemyid/evidence_bundle.py).

Golden tamper tests (edit, reorder, delete, insert, manifest edit), build/export/verify round
trip, verify in a subprocess with no FREEMYID_HOME, export scope, and no PII in logs/events.
Fake person only (Jane Q Testperson, Springfield IL).
"""
from __future__ import annotations

import hashlib
import json
import logging
import os
import stat
import subprocess
import sys
import zipfile
from datetime import UTC, datetime, timedelta, timezone
from pathlib import Path

import pytest

from freemyid import evidence_bundle as eb
from freemyid.models import (
    BundleManifest,
    Evidence,
    EvidenceKind,
    ObstructionKind,
    ObstructionRecord,
    ObstructionVendor,
    new_id,
)
from tests.conftest import make_profile

ROOT = Path(__file__).resolve().parents[1]
PII = ("Jane", "Testperson", "Springfield", "217-555", "jane.testperson@example.com",
       "Evergreen")
T0 = datetime(2026, 10, 1, 9, 30, 0, 123456, tzinfo=UTC)
HOWTO_V1_SHA256 = "80a47b1df457d1d28c51dcf2a6d5659fd1c613a1d24095f98754ea44e9854ea9"


def _save(store, pid, bid, kind, body, *, at, request_id=None, ext="txt"):
    eid = new_id()
    e = Evidence(id=eid, profile_id=pid, broker_id=bid, kind=kind, request_id=request_id,
                 relpath=f"{pid}/{bid}/{eid}.{ext}", sha256="0" * 64, created_at=at)
    return store.save_evidence(e, body)


@pytest.fixture
def case(store):
    """One obstruction with five evidence items (saved out of bundle order) plus decoys."""
    p = make_profile()
    store.save_profile(p)
    rid = new_id()
    bid = "spokeo"
    # saved in scrambled order: the bundle must sort request, replies, captures, timeline
    timeline = _save(store, p.id, bid, EvidenceKind.RESPONSE_TIMELINE,
                     b'{"events":["sent","blocked"]}', at=T0 + timedelta(days=50), ext="json")
    shot = _save(store, p.id, bid, EvidenceKind.SCREENSHOT, b"\x89PNG fake capture bytes",
                 at=T0 + timedelta(days=3), ext="png")
    reply = _save(store, p.id, bid, EvidenceKind.EMAIL_RECEIVED,
                  b"From: privacy@spokeo.example\r\n\r\nWe could not verify Jane Q Testperson.",
                  at=T0 + timedelta(days=2), ext="eml")
    sent = _save(store, p.id, bid, EvidenceKind.EMAIL_SENT,
                 b"To: privacy@spokeo.example\r\n\r\nDelete Jane Q Testperson, Springfield IL.",
                 at=T0, request_id=rid, ext="eml")
    block = _save(store, p.id, bid, EvidenceKind.BLOCK_CAPTURE,
                  b'{"vendor":"recaptcha-v2","http_status":200}', at=T0 + timedelta(days=1),
                  ext="json")
    ob = ObstructionRecord(profile_id=p.id, broker_id=bid, request_id=rid,
                           surface="optout_form", kind=ObstructionKind.CAPTCHA_ON_REQUEST,
                           vendor=ObstructionVendor.RECAPTCHA_V2, observed_at=[T0 + timedelta(days=1)],
                           state="IL",
                           evidence_ids=[sent.id, reply.id, block.id, shot.id, timeline.id])
    # decoys: same person, other broker; same broker, other request
    decoy_other_broker = _save(store, p.id, "whitepages", EvidenceKind.SCREENSHOT,
                               b"other broker", at=T0)
    decoy_other_request = _save(store, p.id, bid, EvidenceKind.EMAIL_SENT, b"older request",
                                at=T0 - timedelta(days=90), request_id=new_id())
    ev = [timeline, shot, reply, sent, block]
    return {"store": store, "profile": p, "ob": ob, "evidence": ev,
            "order": [sent, reply, block, shot, timeline],
            "decoys": [decoy_other_broker, decoy_other_request]}


@pytest.fixture
def built(case, tmp_path):
    m = eb.build_bundle(case["store"], case["ob"], case["evidence"])
    z = eb.export_zip(case["store"], m, tmp_path / "out" / "bundle.zip")
    d = tmp_path / "unzipped"
    with zipfile.ZipFile(z) as zf:
        zf.extractall(d)
    return {**case, "manifest": m, "zip": z, "dir": d}


def _load(d: Path) -> dict:
    return json.loads((d / "manifest.json").read_text("utf-8"))


def _write(d: Path, m: dict, *, rehash: bool) -> None:
    """Rewrite manifest.json; `rehash` = a tamperer who also recomputes manifest_sha256."""
    if rehash:
        m["manifest_sha256"] = eb._manifest_hash(m)
    (d / "manifest.json").write_bytes(eb.canonical(m) + b"\n")


def _evfile(d: Path, seq: int) -> Path:
    (f,) = (d / "evidence").glob(f"{seq:04d}_*")
    return f


# --------------------------------------------------------------------------- build


def test_order_is_request_replies_captures_timeline(built):
    kinds = [e.kind for e in built["manifest"].entries]
    assert kinds == [EvidenceKind.EMAIL_SENT, EvidenceKind.EMAIL_RECEIVED,
                     EvidenceKind.BLOCK_CAPTURE, EvidenceKind.SCREENSHOT,
                     EvidenceKind.RESPONSE_TIMELINE]
    assert [e.evidence_id for e in built["manifest"].entries] == [e.id for e in built["order"]]


def test_chain_genesis_links_head_and_manifest_hash(built):
    m = built["manifest"]
    assert eb.GENESIS == hashlib.sha256(b"freemyid-bundle-v1").hexdigest()
    prev = eb.GENESIS
    for en in m.entries:
        assert en.prev_hash == prev
        body = eb.canonical(en.model_dump(exclude={"prev_hash"}))
        prev = hashlib.sha256(prev.encode() + body).hexdigest()
    assert m.chain_head == prev
    raw = eb.to_jsonable(m)
    del raw["manifest_sha256"], raw["timestamp_token"]
    assert m.manifest_sha256 == hashlib.sha256(eb.canonical(raw)).hexdigest()
    for en, e in zip(m.entries, built["order"], strict=True):
        assert en.sha256 == e.sha256 == hashlib.sha256(
            built["store"].read_evidence(e)).hexdigest()


def test_canonical_form():
    plus2 = timezone(timedelta(hours=2))
    out = eb.canonical({"b": 1, "a": datetime(2026, 1, 1, 12, 0, tzinfo=plus2), "c": "é"})
    assert out == '{"a":"2026-01-01T10:00:00.000000Z","b":1,"c":"é"}'.encode()
    assert eb.canonical(EvidenceKind.HTML) == b'"html"'


def test_build_fails_loudly_on_sha_mismatch(case):
    ev = list(case["evidence"])
    ev[0] = ev[0].model_copy(update={"sha256": "f" * 64})
    with pytest.raises(eb.BundleError, match="do not match the recorded sha256"):
        eb.build_bundle(case["store"], case["ob"], ev)


def test_build_rejects_foreign_and_missing_evidence(case):
    with pytest.raises(eb.BundleError, match="do not belong"):
        eb.build_bundle(case["store"], case["ob"], case["evidence"] + case["decoys"][:1])
    with pytest.raises(eb.BundleError, match="do not belong"):
        eb.build_bundle(case["store"], case["ob"], case["evidence"] + case["decoys"][1:])
    with pytest.raises(eb.BundleError, match="not supplied"):
        eb.build_bundle(case["store"], case["ob"], case["evidence"][1:])
    with pytest.raises(eb.BundleError, match="no evidence"):
        eb.build_bundle(case["store"], case["ob"], [])


def test_timestamp_hook_default_none_and_token_outside_hash(case):
    m = eb.build_bundle(case["store"], case["ob"], case["evidence"])
    assert m.timestamp_token is None
    seen = []

    def fake_tsa(digest):
        seen.append(digest)
        return "dG9rZW4="
    m2 = eb.build_bundle(case["store"], case["ob"], case["evidence"], timestamper=fake_tsa)
    assert seen == [m2.manifest_sha256] and m2.timestamp_token == "dG9rZW4="
    assert eb._check_manifest(eb.to_jsonable(m2), None, None)[0] == []


# --------------------------------------------------------------------------- round trip


def test_round_trip_zip_and_folder(built):
    for target in (built["zip"], built["dir"]):
        r = eb.verify_bundle(target)
        assert r.ok, r.summary()
        assert r.entries_checked == 5 and r.first_broken is None
        assert r.bundle_id == built["manifest"].bundle_id
        assert r.obstruction_id == built["ob"].id
    again = BundleManifest.model_validate_json((built["dir"] / "manifest.json").read_bytes())
    assert again == built["manifest"]
    assert (built["dir"] / "manifest.json").read_bytes() == eb.manifest_bytes(again)


def test_sha256sums_matches_files_and_howto_has_three_platforms(built):
    d = built["dir"]
    lines = (d / "SHA256SUMS.txt").read_text().splitlines()
    assert len(lines) == 7    # manifest, howto, 5 evidence files
    for line in lines:
        digest, name = line.split("  ", 1)
        assert hashlib.sha256((d / name).read_bytes()).hexdigest() == digest
    howto = (d / "HOW_TO_VERIFY.txt").read_text()
    for needle in ("certutil -hashfile", "shasum -a 256 -c SHA256SUMS.txt",
                   "sha256sum -c SHA256SUMS.txt", "does NOT", "freemyid-bundle-v1"):
        assert needle in howto


def test_sha256sum_cli_accepts_the_bundle(built):
    tool = "sha256sum" if sys.platform.startswith("linux") else None
    if tool is None:
        pytest.skip("GNU sha256sum check runs on Linux only")
    out = subprocess.run([tool, "-c", "SHA256SUMS.txt"], cwd=built["dir"],
                         capture_output=True, text=True, check=False)
    assert out.returncode == 0, out.stdout + out.stderr


# --------------------------------------------------------------------------- golden tamper


@pytest.mark.parametrize("seq", range(5))
def test_single_byte_edit_in_any_evidence_file(built, seq):
    f = _evfile(built["dir"], seq)
    data = bytearray(f.read_bytes())
    data[len(data) // 2] ^= 0x01
    f.write_bytes(bytes(data))
    r = eb.verify_bundle(built["dir"])
    assert not r.ok
    assert r.first_broken_position == seq
    assert f.name in r.first_broken
    assert {p.code for p in r.problems} >= {"file_hash"}


@pytest.mark.parametrize("name", ["manifest.json", "HOW_TO_VERIFY.txt", "SHA256SUMS.txt"])
def test_single_byte_edit_in_bundle_files(built, name):
    f = built["dir"] / name
    data = bytearray(f.read_bytes())
    i = data.index(b"0") if name == "manifest.json" else len(data) // 2
    data[i] ^= 0x01
    f.write_bytes(bytes(data))
    r = eb.verify_bundle(built["dir"])
    assert not r.ok
    if name == "SHA256SUMS.txt":
        assert {p.code for p in r.problems} == {"sums_mismatch"}
    else:
        assert r.first_broken == name


def test_single_byte_edit_inside_the_zip(built, tmp_path):
    bad = tmp_path / "bad.zip"
    with zipfile.ZipFile(built["zip"]) as src, zipfile.ZipFile(bad, "w") as dst:
        for info in src.infolist():
            data = src.read(info)
            if info.filename.startswith("evidence/0002_"):
                data = data[:-1] + bytes([data[-1] ^ 0x20])
            dst.writestr(info, data)
    r = eb.verify_bundle(bad)
    assert not r.ok and r.first_broken_position == 2


@pytest.mark.parametrize("rehash", [False, True])
def test_reorder_entries(built, rehash):
    m = _load(built["dir"])
    m["entries"][1], m["entries"][2] = m["entries"][2], m["entries"][1]
    _write(built["dir"], m, rehash=rehash)
    r = eb.verify_bundle(built["dir"])
    assert not r.ok and r.first_broken_position == 1
    assert "order" in {p.code for p in r.problems}


def test_reorder_with_renumbered_seqs_is_caught_by_the_chain(built):
    d = built["dir"]
    m = _load(d)
    e1, e2 = m["entries"][1], m["entries"][2]
    e1["seq"], e2["seq"] = 2, 1
    m["entries"][1], m["entries"][2] = e2, e1
    f1, f2 = _evfile(d, 1), _evfile(d, 2)
    f1.rename(d / "evidence" / ("0002" + f1.name[4:]))
    f2.rename(d / "evidence" / ("0001" + f2.name[4:]))
    _write(d, m, rehash=True)
    r = eb.verify_bundle(d)
    assert not r.ok and r.first_broken_position == 1
    assert "chain" in {p.code for p in r.problems}


def test_reorder_files_only(built):
    d = built["dir"]
    f1, f2 = _evfile(d, 1), _evfile(d, 2)
    tmp = d / "evidence" / "swap"
    f1.rename(tmp)
    f2.rename(d / "evidence" / ("0001" + f2.name[4:]))
    tmp.rename(d / "evidence" / ("0002" + f1.name[4:]))
    r = eb.verify_bundle(d)
    assert not r.ok and r.first_broken_position == 1


@pytest.mark.parametrize("rehash", [False, True])
def test_delete_middle_entry_and_file(built, rehash):
    d = built["dir"]
    m = _load(d)
    del m["entries"][2]
    _evfile(d, 2).unlink()
    _write(d, m, rehash=rehash)
    r = eb.verify_bundle(d)
    assert not r.ok and r.first_broken_position == 2
    assert {"order", "chain"} <= {p.code for p in r.problems}


def test_delete_file_only(built):
    _evfile(built["dir"], 3).unlink()
    r = eb.verify_bundle(built["dir"])
    assert not r.ok and r.first_broken_position == 3
    assert "file_missing" in {p.code for p in r.problems}


def test_delete_last_entry_keeps_its_file_flagged(built):
    d = built["dir"]
    m = _load(d)
    del m["entries"][-1]
    _write(d, m, rehash=True)
    r = eb.verify_bundle(d)
    assert not r.ok and r.first_broken_position == 3
    assert {"chain_head", "file_unlisted"} <= {p.code for p in r.problems}


@pytest.mark.parametrize("rehash", [False, True])
def test_insert_entry(built, rehash):
    d = built["dir"]
    m = _load(d)
    forged_bytes = b"a reply that never came"
    forged = dict(m["entries"][1], evidence_id=new_id(), seq=2,
                  sha256=hashlib.sha256(forged_bytes).hexdigest())
    # renumber the later entries and their files, as a careful tamperer would
    for e in reversed(m["entries"][2:]):
        f = _evfile(d, e["seq"])
        e["seq"] += 1
        f.rename(d / "evidence" / (f"{e['seq']:04d}" + f.name[4:]))
    m["entries"].insert(2, forged)
    (d / "evidence" / "0002_email_received.eml").write_bytes(forged_bytes)
    _write(d, m, rehash=rehash)
    r = eb.verify_bundle(d)
    assert not r.ok and r.first_broken_position == 2
    assert "chain" in {p.code for p in r.problems}


def test_insert_extra_file(built):
    (built["dir"] / "evidence" / "0005_screenshot.png").write_bytes(b"planted")
    r = eb.verify_bundle(built["dir"])
    assert not r.ok and r.first_broken == "evidence/0005_screenshot.png"
    assert [p.code for p in r.problems] == ["file_unlisted"]


def test_manifest_top_level_edit(built):
    m = _load(built["dir"])
    m["app_version"] = "9.9.9"
    _write(built["dir"], m, rehash=False)
    r = eb.verify_bundle(built["dir"])
    assert not r.ok and r.first_broken == "manifest.json"
    assert "manifest_hash" in {p.code for p in r.problems}


@pytest.mark.parametrize("rehash", [False, True])
@pytest.mark.parametrize("pos", [0, 2, 4])
def test_manifest_entry_edit_names_that_entry(built, pos, rehash):
    m = _load(built["dir"])
    m["entries"][pos]["created_at"] = "2020-01-01T00:00:00.000000Z"
    _write(built["dir"], m, rehash=rehash)
    r = eb.verify_bundle(built["dir"])
    assert not r.ok and r.first_broken_position == pos


def test_prev_hash_edit_names_that_entry(built):
    m = _load(built["dir"])
    m["entries"][3]["prev_hash"] = "a" * 64
    _write(built["dir"], m, rehash=True)
    r = eb.verify_bundle(built["dir"])
    assert not r.ok and r.first_broken_position == 3


def test_unreadable_inputs(tmp_path):
    (tmp_path / "empty").mkdir()
    r = eb.verify_bundle(tmp_path / "empty")
    assert not r.ok and r.first_broken == "manifest.json"
    (tmp_path / "junk.zip").write_bytes(b"not a zip")
    assert not eb.verify_bundle(tmp_path / "junk.zip").ok
    (tmp_path / "list").mkdir()
    (tmp_path / "list" / "manifest.json").write_text("[1,2]")
    assert eb.verify_bundle(tmp_path / "list").first_broken == "manifest.json"
    (tmp_path / "bad").mkdir()
    (tmp_path / "bad" / "manifest.json").write_text('{"version":1,"entries":[{"seq":0}]}')
    r = eb.verify_bundle(tmp_path / "bad")
    assert not r.ok and r.first_broken_position == 0


# --------------------------------------------------------------------------- independence


def _clean_env(tmp_path: Path) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items()
           if not k.startswith("FREEMYID_") and k not in ("APPDATA",)}
    fake_home = tmp_path / "nohome"
    fake_home.mkdir()
    env.update(HOME=str(fake_home), USERPROFILE=str(fake_home), APPDATA=str(fake_home),
               PYTHONPATH=str(ROOT / "src"))
    return env


def test_verify_in_subprocess_without_home_or_key(built, tmp_path):
    env = _clean_env(tmp_path)
    code = ("import sys; from freemyid.evidence_bundle import verify_bundle; "
            "r = verify_bundle(sys.argv[1]); print(r.ok, r.entries_checked)")
    for target in (built["zip"], built["dir"]):
        out = subprocess.run([sys.executable, "-c", code, str(target)], env=env,
                             capture_output=True, text=True, timeout=60, check=False)
        assert out.returncode == 0, out.stderr
        assert out.stdout.strip() == "True 5"
    cli = subprocess.run([sys.executable, "-m", "freemyid.evidence_bundle", "verify",
                          str(built["zip"])], env=env, capture_output=True, text=True,
                         timeout=60, check=False)
    assert cli.returncode == 0 and cli.stdout.startswith("OK")
    _evfile(built["dir"], 1).write_bytes(b"changed")
    bad = subprocess.run([sys.executable, "-m", "freemyid.evidence_bundle", "verify",
                          str(built["dir"])], env=env, capture_output=True, text=True,
                         timeout=60, check=False)
    assert bad.returncode == 1 and "entry 1" in bad.stdout
    assert list((tmp_path / "nohome").iterdir()) == []   # no app folder was created


# --------------------------------------------------------------------------- export


def test_export_holds_only_this_obstructions_evidence(built):
    with zipfile.ZipFile(built["zip"]) as z:
        names = sorted(z.namelist())
        ev_names = [n for n in names if n.startswith("evidence/")]
        assert names == sorted(["manifest.json", "SHA256SUMS.txt", "HOW_TO_VERIFY.txt",
                                *ev_names])
        assert ev_names == ["evidence/0000_email_sent.eml",
                            "evidence/0001_email_received.eml",
                            "evidence/0002_block_capture.json",
                            "evidence/0003_screenshot.png",
                            "evidence/0004_response_timeline.json"]
        blobs = {z.read(n) for n in ev_names}
    store = built["store"]
    assert blobs == {store.read_evidence(e) for e in built["evidence"]}
    for decoy in built["decoys"]:
        assert store.read_evidence(decoy) not in blobs


def test_export_with_evidence_rows_and_store_lookup_agree(built, tmp_path):
    z2 = eb.export_zip(built["store"], built["manifest"], tmp_path / "b2.zip",
                       evidence=built["evidence"] + built["decoys"])
    with zipfile.ZipFile(built["zip"]) as a, zipfile.ZipFile(z2) as b:
        assert {n: a.read(n) for n in a.namelist()} == {n: b.read(n) for n in b.namelist()}


@pytest.mark.skipif(os.name != "posix", reason="POSIX permission bits")
def test_export_is_owner_only_and_never_overwrites(built):
    assert stat.S_IMODE(built["zip"].stat().st_mode) == 0o600
    with zipfile.ZipFile(built["zip"]) as z:
        assert all((i.external_attr >> 16) & 0o777 == 0o600 for i in z.infolist())
    with pytest.raises(FileExistsError):
        eb.export_zip(built["store"], built["manifest"], built["zip"])


def test_export_refuses_a_tampered_manifest_or_changed_file(built, tmp_path):
    store, m = built["store"], built["manifest"]
    bad = m.model_copy(update={"app_version": "0.0.0"})
    with pytest.raises(eb.BundleError, match="manifest does not verify"):
        eb.export_zip(store, bad, tmp_path / "x.zip")
    # the stored file changes after the bundle was built
    e = built["order"][1]
    store.save_evidence(e, b"rewritten later")
    with pytest.raises(eb.BundleError, match="do not match bundle entry 1"):
        eb.export_zip(store, m, tmp_path / "y.zip")
    assert not (tmp_path / "x.zip").exists() and not (tmp_path / "y.zip").exists()


def test_export_refuses_missing_evidence(built, tmp_path):
    with pytest.raises(eb.BundleError, match="not found"):
        eb.export_zip(built["store"], built["manifest"], tmp_path / "z.zip",
                      evidence=built["evidence"][1:])


# --------------------------------------------------------------------------- privacy


def test_no_pii_in_logs_events_manifest_or_errors(case, tmp_path, caplog):
    store = case["store"]
    with caplog.at_level(logging.DEBUG):
        m = eb.build_bundle(store, case["ob"], case["evidence"])
        eb.export_zip(store, m, tmp_path / "p.zip")
        with pytest.raises(eb.BundleError) as exc:
            eb.build_bundle(store, case["ob"], case["evidence"] + case["decoys"])
    text = "\n".join(r.getMessage() for r in caplog.records) + str(exc.value)
    text += eb.canonical(m).decode()
    for needle in PII:
        assert needle not in text
    evs = [e for e in store.events(pid=case["profile"].id)
           if e.action.startswith("evidence_bundle_")]
    assert sorted(e.action for e in evs) == ["evidence_bundle_built",
                                             "evidence_bundle_exported"]
    for e in evs:
        assert set(e.detail) <= {"bundle_id", "obstruction_id", "entries", "encrypted"}
        assert all(isinstance(v, (str, int, bool)) for v in e.detail.values())
        assert e.detail["entries"] == 5
        assert str(tmp_path) not in json.dumps(e.detail)


# --------------------------------------------------------------------------- SEC-WO620-5, SEC-EE-4


def test_manifest_hash_excludes_hash_and_token(built):
    m = built["manifest"]
    raw = eb.to_jsonable(m)
    with_token = dict(raw, timestamp_token="dG9rZW4=")
    assert eb._manifest_hash(with_token) == m.manifest_sha256
    assert eb._manifest_hash(dict(raw, manifest_sha256="0" * 64)) == m.manifest_sha256
    # every other field is covered
    for key in ("version", "bundle_id", "obstruction_id", "created_at", "app_version",
                "entries", "chain_head"):
        assert eb._manifest_hash(dict(raw, **{key: "x"})) != m.manifest_sha256


def test_genesis_is_first_prev_hash_and_version_is_the_app(built):
    from freemyid import __version__
    m = built["manifest"]
    from freemyid.models import BUNDLE_GENESIS
    assert m.entries[0].prev_hash == hashlib.sha256(b"freemyid-bundle-v1").hexdigest()
    assert eb.GENESIS == BUNDLE_GENESIS
    assert m.app_version == __version__


def test_request_evidence_not_listed_is_rejected(case):
    """SEC-EE-4: tied to the same request is not enough; it must be in evidence_ids."""
    ob = case["ob"].model_copy(update={"evidence_ids": [e.id for e in case["evidence"]
                                                        if e.kind != EvidenceKind.EMAIL_SENT]})
    with pytest.raises(eb.BundleError, match="do not belong"):
        eb.build_bundle(case["store"], ob, case["evidence"])
    sent_less = [e for e in case["evidence"] if e.kind != EvidenceKind.EMAIL_SENT]
    m = eb.build_bundle(case["store"], ob, sent_less)
    assert m.entries[0].kind == EvidenceKind.EMAIL_RECEIVED


def test_duplicate_evidence_ids_rejected(case):
    ev = case["evidence"]
    with pytest.raises(eb.BundleError, match="duplicate"):
        eb.build_bundle(case["store"], case["ob"], ev + ev[:1])


def test_howto_mentions_third_party_data(built):
    howto = (built["dir"] / "HOW_TO_VERIFY.txt").read_text()
    assert "relatives" in howto and "accepted on purpose" in howto


def test_export_has_no_default_destination():
    import inspect
    sig = inspect.signature(eb.export_zip)
    assert sig.parameters["dest"].default is inspect.Parameter.empty


def test_export_failure_leaves_no_partial_file(built, tmp_path, monkeypatch):
    def boom(data, passphrase):
        raise RuntimeError("disk full")
    monkeypatch.setattr(eb, "encrypt_bundle_bytes", boom)
    with pytest.raises(RuntimeError):
        eb.export_zip(built["store"], built["manifest"], tmp_path / "e.enc", passphrase="pw")
    assert list(tmp_path.glob("e.enc*")) == []


def test_encrypted_export_round_trip(built, tmp_path):
    enc = eb.export_zip(built["store"], built["manifest"], tmp_path / "b.enc",
                        passphrase="correct horse battery")
    blob = enc.read_bytes()
    assert blob[:4] == eb.ENC_MAGIC and not zipfile.is_zipfile(enc)
    for needle in PII:
        assert needle.encode() not in blob
    r = eb.verify_bundle(enc)
    assert not r.ok and [p.code for p in r.problems] == ["encrypted"]
    assert not eb.verify_bundle(enc, passphrase="wrong").ok
    assert eb.verify_bundle(enc, passphrase="correct horse battery").ok
    out = eb.decrypt_bundle(enc, "correct horse battery", tmp_path / "plain.zip")
    assert eb.verify_bundle(out).ok
    with zipfile.ZipFile(out) as a, zipfile.ZipFile(built["zip"]) as b:
        assert {n: a.read(n) for n in a.namelist()} == {n: b.read(n) for n in b.namelist()}
    if os.name == "posix":
        assert stat.S_IMODE(enc.stat().st_mode) == 0o600
    with pytest.raises(eb.BundleError):
        eb.encrypt_bundle_bytes(b"x", "")
    from freemyid import crypto
    with pytest.raises(ValueError):       # never mistaken for a profile file
        crypto.import_with_passphrase(blob, "correct horse battery")


# --------------------------------------------------------------------------- WO-623 review fixes


def _rebuild(src: Path, dst: Path, add: list[tuple[zipfile.ZipInfo | str, bytes]]) -> Path:
    with zipfile.ZipFile(src) as zin, zipfile.ZipFile(dst, "w") as zout:
        for info in zin.infolist():
            zout.writestr(info, zin.read(info))
        for name, data in add:
            zout.writestr(name, data)
    return dst


@pytest.mark.parametrize("name", ["/abs.txt", "evidence/../x.txt", "C:/x.txt",
                                  "evidence/0000_note\x07.eml", "notes.txt",
                                  "evidence/extra/0009_html.html"])
def test_unsafe_or_unknown_member_names_are_broken(built, tmp_path, name):
    bad = _rebuild(built["zip"], tmp_path / "n.zip", [(name, b"x")])
    r = eb.verify_bundle(bad)
    assert not r.ok
    assert {p.code for p in r.problems} & {"bad_member", "file_unlisted"}
    assert "\x07" not in r.summary()


def test_symlink_member_is_broken(built, tmp_path):
    zi = zipfile.ZipInfo("complaint/link.txt")
    zi.create_system = 3
    zi.external_attr = (0o120777 & 0xFFFF) << 16
    bad = _rebuild(built["zip"], tmp_path / "l.zip", [(zi, b"/etc/passwd")])
    r = eb.verify_bundle(bad)
    assert not r.ok and "bad_member" in {p.code for p in r.problems}


def test_complaint_folder_is_refused_until_it_is_hashed(built, tmp_path):
    """SEC-623-6: complaint/ stays reserved for WO-624; until its files are manifest
    entries, an unhashed complaint file never passes as OK."""
    bad = _rebuild(built["zip"], tmp_path / "c.zip",
                   [("complaint/", b""), ("complaint/complaint.txt", b"Dear regulator")])
    r = eb.verify_bundle(bad)
    assert not r.ok
    assert {p.code for p in r.problems} == {"file_unlisted"}


def test_how_to_verify_must_match_the_manifest(built):
    d = built["dir"]
    howto = (d / eb.HOWTO_NAME).read_bytes()
    assert eb.verify_bundle(d).ok
    (d / eb.HOWTO_NAME).write_bytes(howto.replace(b"\r\n", b"\n"))   # line endings only
    r = eb.verify_bundle(d)
    assert not r.ok and "howto_mismatch" in {p.code for p in r.problems}
    (d / eb.HOWTO_NAME).unlink()
    r = eb.verify_bundle(d)
    assert not r.ok and r.first_broken == eb.HOWTO_NAME


def test_howto_text_is_frozen_for_version_1(built):
    """verify rebuilds HOW_TO_VERIFY.txt from the manifest: the template is part of the
    format, so this pins its hash for a fixed input. Changing the text needs a new bundle
    version (and this golden value)."""
    b = eb._howto_bytes("0" * 32, "2026-01-01T00:00:00.000000Z", "0.0.0", False, None)
    assert b.count(b"\r\n") > 50 and b"\n" not in b.replace(b"\r\n", b"")
    assert hashlib.sha256(b).hexdigest() == HOWTO_V1_SHA256


def test_zip_junk_gets_a_mac_hint(built, tmp_path):
    bad = _rebuild(built["zip"], tmp_path / "m.zip",
                   [("__MACOSX/", b""), ("__MACOSX/._manifest.json", b"\x00"),
                    (".DS_Store", b"\x00")])
    r = eb.verify_bundle(bad)
    assert not r.ok and "re-zipped on a Mac" in r.summary()


def test_too_many_members_refused_before_reading(built, tmp_path, monkeypatch):
    monkeypatch.setattr(eb, "MAX_MEMBERS", 5)
    r = eb.verify_bundle(built["zip"])
    assert not r.ok and [p.code for p in r.problems] == ["too_large"]
    monkeypatch.setattr(eb, "MAX_MEMBERS", 10_000)
    monkeypatch.setattr(eb, "MAX_TOTAL_BYTES", 10)
    r = eb.verify_bundle(built["dir"])
    assert not r.ok and [p.code for p in r.problems] == ["too_large"]


def test_folder_desktop_junk_is_a_warning_not_broken(built):
    d = built["dir"]
    (d / ".DS_Store").write_bytes(b"\x00\x01")
    (d / "evidence" / "Thumbs.db").write_bytes(b"\x00")
    (d / "desktop.ini").write_text("[x]")
    (d / "__MACOSX").mkdir()
    (d / "__MACOSX" / "._manifest.json").write_bytes(b"\x00")
    r = eb.verify_bundle(d)
    assert r.ok, r.summary()
    assert len(r.warnings) == 4 and "(note)" in r.summary()


@pytest.mark.skipif(os.name != "posix", reason="symlinks")
def test_folder_symlink_is_broken(built):
    (built["dir"] / "evidence" / "0009_html.html").symlink_to("/etc/hostname")
    r = eb.verify_bundle(built["dir"])
    assert not r.ok and "bad_member" in {p.code for p in r.problems}


def test_case_folded_duplicate_in_folder(built):
    d = built["dir"]
    f = _evfile(d, 0)
    (d / "evidence" / f.name.upper()).write_bytes(b"shadow")
    r = eb.verify_bundle(d)
    assert not r.ok


def test_manifest_duplicate_key_and_nan_rejected(built):
    d = built["dir"]
    real = (d / "manifest.json").read_bytes()
    (d / "manifest.json").write_bytes(real[:-2] + b',"version":1}\n')
    assert not eb.verify_bundle(d).ok
    (d / "manifest.json").write_bytes(real[:-2] + b',"x":NaN}\n')
    r = eb.verify_bundle(d)
    assert not r.ok and r.first_broken == "manifest.json"


def test_verify_never_raises_even_on_internal_error(built, monkeypatch):
    def boom(*a, **k):
        raise AssertionError("unexpected")
    monkeypatch.setattr(eb, "_verify", boom)
    r = eb.verify_bundle(built["zip"])
    assert not r.ok and r.problems[0].code == "internal"


def test_cli_exits_non_zero_without_traceback(built, tmp_path):
    env = _clean_env(tmp_path)
    junk = tmp_path / "junk.zip"
    junk.write_bytes(b"PK\x03\x04garbage")
    for args in (["verify", str(junk)], ["verify", str(tmp_path / "missing")],
                 ["nonsense"]):
        out = subprocess.run([sys.executable, "-m", "freemyid.evidence_bundle", *args],
                             env=env, capture_output=True, text=True, timeout=60,
                             check=False, stdin=subprocess.DEVNULL)
        assert out.returncode != 0
        assert "Traceback" not in out.stderr + out.stdout


def test_export_checks_the_obstruction(built, tmp_path):
    store, m, ob = built["store"], built["manifest"], built["ob"]
    eb.export_zip(store, m, tmp_path / "ok.zip", obstruction=ob)
    other = ob.model_copy(update={"id": new_id()})
    with pytest.raises(eb.BundleError, match="does not match obstruction"):
        eb.export_zip(store, m, tmp_path / "a.zip", obstruction=other)
    fewer = ob.model_copy(update={"evidence_ids": ob.evidence_ids[1:]})
    with pytest.raises(eb.BundleError, match="does not match obstruction"):
        eb.export_zip(store, m, tmp_path / "b.zip", obstruction=fewer)


def test_build_hashes_the_finished_model(built):
    m = built["manifest"]
    raw = eb.to_jsonable(m.model_copy(update={"timestamp_token": None}))
    assert eb._manifest_hash(raw) == m.manifest_sha256
