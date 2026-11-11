"""Tamper-evident evidence bundles (WO-623, docs/EVIDENCE_ENGINE.md sections 1 and 4).

A bundle is the proof annex for one `ObstructionRecord`: the lawful request, the broker's
replies, the block captures and the response timeline, in that order, each hashed and
linked in a hash chain.

What the chain proves: once a bundle is built, any later edit (even one byte in one file),
reordering, deletion or insertion of an entry, or edit of the manifest is detected by
`verify_bundle`, which re-derives every hash from the bundle files alone.

What it does NOT prove: *when* the bundle was made. The person's own computer built it, so
someone could have built a whole new, self-consistent bundle at any time. Only an outside
timestamp (RFC 3161 over `manifest_sha256`, owner decision E2) can prove the time; until
then `timestamp_token` stays None and `build_bundle` makes no network call. The emails in
the bundle keep their own server timestamps and DKIM signatures as independent proof.
The hashes are unkeyed on purpose (anyone can check them without a secret), which also
means whoever holds a bundle can rebuild a whole new self-consistent chain, for example
one with the last entries cut off. Only an outside copy of `manifest_sha256` (the RFC 3161
token, or the hash quoted in the complaint the person sends) pins the bundle down.

Hash rules (version 1), also spelled out for outside reviewers in HOW_TO_VERIFY.txt:
- canonical(x) = UTF-8 of json.dumps(x, sort_keys=True, separators=(",", ":"),
  ensure_ascii=False), datetimes as UTC "YYYY-MM-DDTHH:MM:SS.ffffffZ".
- entry.sha256 = sha256 of the decrypted evidence bytes (equals Evidence.sha256).
- GENESIS = sha256(b"freemyid-bundle-v1") as lowercase hex.
- link(i) = sha256(entry[i].prev_hash (ASCII hex) + canonical(entry[i] without prev_hash)).
- entry[0].prev_hash = GENESIS; entry[i].prev_hash = link(i-1); chain_head = link(n-1).
- manifest_sha256 = sha256(canonical(manifest without manifest_sha256 and timestamp_token)).
  The token is left out because it is a signature *over* manifest_sha256 and is added later.

`verify_bundle` uses only the standard library on the raw JSON: it needs no app key, no
store and no FREEMYID_HOME, and it still reports sensibly on a manifest that would no
longer pass the pydantic model (for example reordered entries).

Privacy: logs and Events from this module hold ids and counts only (shared rule 3). The
exported zip holds decrypted personal data, so it is written only from the person's own
"send complaint" action (see `export_zip`).
"""
from __future__ import annotations

import hashlib
import io
import json
import logging
import os
import re
import zipfile
from collections.abc import Callable, Iterable
from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from enum import Enum
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel

from . import __version__
from .models import (
    BUNDLE_GENESIS,
    Actor,
    BundleEntry,
    BundleManifest,
    Event,
    Evidence,
    EvidenceKind,
    ObstructionRecord,
    new_id,
    utcnow,
)

if TYPE_CHECKING:
    from .storage import Store

log = logging.getLogger(__name__)

BUNDLE_DOMAIN = b"freemyid-bundle-v1"
GENESIS = BUNDLE_GENESIS
assert hashlib.sha256(BUNDLE_DOMAIN).hexdigest() == GENESIS
MANIFEST_NAME = "manifest.json"
HOWTO_NAME = "HOW_TO_VERIFY.txt"
SUMS_NAME = "SHA256SUMS.txt"
EVIDENCE_DIR = "evidence"
#: Fields left out of the manifest hash: the hash itself, and the RFC 3161 token over it.
_UNHASHED_MANIFEST_FIELDS = ("manifest_sha256", "timestamp_token")

#: Bundle order (EVIDENCE_ENGINE.md section 4): request sent, broker replies, block
#: captures, then the clock. Within a group: created_at, then evidence id.
_GROUP: dict[EvidenceKind, int] = {
    EvidenceKind.EMAIL_SENT: 0,
    EvidenceKind.LETTER: 0,
    EvidenceKind.POSTAL_RECEIPT: 0,
    EvidenceKind.PHONE_CALL_NOTE: 0,
    EvidenceKind.USER_ATTESTATION: 0,
    EvidenceKind.EMAIL_RECEIVED: 1,
    EvidenceKind.BLOCK_CAPTURE: 2,
    EvidenceKind.SCREENSHOT: 2,
    EvidenceKind.HTML: 2,
    EvidenceKind.RESPONSE_TIMELINE: 3,
}
_DEFAULT_EXT: dict[EvidenceKind, str] = {
    EvidenceKind.SCREENSHOT: ".png",
    EvidenceKind.HTML: ".html",
    EvidenceKind.EMAIL_SENT: ".eml",
    EvidenceKind.EMAIL_RECEIVED: ".eml",
    EvidenceKind.LETTER: ".txt",
    EvidenceKind.USER_ATTESTATION: ".txt",
    EvidenceKind.PHONE_CALL_NOTE: ".txt",
    EvidenceKind.POSTAL_RECEIPT: ".jpg",
    EvidenceKind.BLOCK_CAPTURE: ".json",
    EvidenceKind.RESPONSE_TIMELINE: ".json",
}
_EXT_RE = re.compile(r"^\.[a-z0-9]{1,8}$")
_FILE_RE = re.compile(r"^(\d{4,})_([a-z_]{1,40})\.([a-z0-9]{1,8})$")
_HEX64 = re.compile(r"^[0-9a-f]{64}$")

#: Hook for owner decision E2: given manifest_sha256, return an RFC 3161 token (base64) or
#: None. Nothing in the app supplies one yet, so no network call is ever made here.
Timestamper = Callable[[str], "str | None"]


class BundleError(ValueError):
    """A bundle cannot be built or exported. Messages hold ids and counts only."""


# --------------------------------------------------------------------------- hashing


def _norm(v: Any) -> Any:
    if isinstance(v, datetime):
        if v.tzinfo is None:
            v = v.replace(tzinfo=UTC)
        return v.astimezone(UTC).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
    if isinstance(v, date):
        return v.isoformat()
    if isinstance(v, Enum):
        return v.value
    if isinstance(v, BaseModel):
        return _norm(v.model_dump(mode="python"))
    if isinstance(v, dict):
        return {str(k): _norm(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_norm(x) for x in v]
    if isinstance(v, float):
        raise TypeError("floats are not allowed in canonical bundle JSON")
    return v


def to_jsonable(obj: Any) -> Any:
    """The model's JSON form with datetimes as fixed-width ISO UTC ("...ffffffZ")."""
    return _norm(obj)


def canonical(obj: Any) -> bytes:
    """Canonical bytes: sorted keys, no spaces, UTF-8, datetimes as ISO UTC."""
    return json.dumps(_norm(obj), sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False).encode("utf-8")


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _link(prev_hash: str, entry_without_prev: dict[str, Any]) -> str:
    return _sha(prev_hash.encode("ascii") + canonical(entry_without_prev))


def _manifest_hash(manifest: dict[str, Any]) -> str:
    return _sha(canonical({k: v for k, v in manifest.items()
                           if k not in _UNHASHED_MANIFEST_FIELDS}))


# --------------------------------------------------------------------------- build


def _belongs(e: Evidence, ob: ObstructionRecord) -> bool:
    """SEC-EE-4: only the obstruction's own `evidence_ids`, for the same person and broker.
    The request evidence (the email or letter sent) must be listed there too."""
    return (e.id in ob.evidence_ids and e.profile_id == ob.profile_id
            and e.broker_id == ob.broker_id)


def _order_key(e: Evidence) -> tuple[int, str, str]:
    return (_GROUP.get(e.kind, 2), canonical(e.created_at).decode(), e.id)


def build_bundle(store: Store, obstruction: ObstructionRecord, evidence: list[Evidence], *,
                 timestamper: Timestamper | None = None,
                 now: datetime | None = None) -> BundleManifest:
    """Build the hash-chained manifest for one obstruction's evidence.

    `evidence` must be exactly `obstruction.evidence_ids` (SEC-EE-4): every item listed
    there, for the same person and broker, each once, and nothing else. Each file is decrypted and re-hashed; a hash that differs from
    `Evidence.sha256` fails the build loudly (BundleError), because the stored file no
    longer matches what was recorded when it was saved.

    `timestamper` is the E2 hook (RFC 3161 over manifest_sha256). Leave it None: no
    network call is made by this module.
    """
    if not evidence:
        raise BundleError(f"obstruction {obstruction.id}: no evidence to bundle")
    ids = [e.id for e in evidence]
    if len(set(ids)) != len(ids):
        raise BundleError(f"obstruction {obstruction.id}: duplicate evidence ids")
    foreign = [e.id for e in evidence if not _belongs(e, obstruction)]
    if foreign:
        raise BundleError(f"obstruction {obstruction.id}: {len(foreign)} evidence item(s) "
                          f"do not belong to it: {', '.join(sorted(foreign))}")
    missing = sorted(set(obstruction.evidence_ids) - set(ids))
    if missing:
        raise BundleError(f"obstruction {obstruction.id}: {len(missing)} listed evidence "
                          f"item(s) not supplied: {', '.join(missing)}")

    entries: list[BundleEntry] = []
    prev = GENESIS
    for seq, e in enumerate(sorted(evidence, key=_order_key)):
        digest = _sha(store.read_evidence(e))
        if digest != e.sha256:
            raise BundleError(f"evidence {e.id}: decrypted bytes do not match the recorded "
                              "sha256; the stored file has changed since it was saved")
        body = {"seq": seq, "evidence_id": e.id, "kind": e.kind, "created_at": e.created_at,
                "sha256": digest}
        entries.append(BundleEntry(prev_hash=prev, **body))
        prev = _link(prev, body)

    created = now or utcnow()
    draft = {"version": 1, "bundle_id": new_id(), "obstruction_id": obstruction.id,
             "created_at": created, "app_version": __version__, "entries": entries,
             "chain_head": prev, "timestamp_token": None}
    m_hash = _manifest_hash(to_jsonable(draft))
    token = timestamper(m_hash) if timestamper is not None else None
    manifest = BundleManifest(**{**draft, "manifest_sha256": m_hash, "timestamp_token": token})
    store.log(Event(profile_id=obstruction.profile_id, broker_id=obstruction.broker_id,
                    actor=Actor.ENGINE, action="evidence_bundle_built",
                    detail={"bundle_id": manifest.bundle_id, "obstruction_id": obstruction.id,
                            "entries": len(entries)}))
    log.info("evidence bundle %s built for obstruction %s: %d entries",
             manifest.bundle_id, obstruction.id, len(entries))
    return manifest


def manifest_bytes(manifest: BundleManifest) -> bytes:
    """manifest.json as written into a bundle: canonical JSON plus a final newline."""
    return canonical(manifest) + b"\n"


def evidence_filename(seq: int, kind: EvidenceKind | str, relpath: str | None = None) -> str:
    """`evidence/<seq:04d>_<kind><ext>`; the extension comes from the stored file name when
    it is a plain short suffix, else from the kind."""
    k = EvidenceKind(kind)
    ext = Path(relpath).suffix.lower() if relpath else ""
    if not _EXT_RE.match(ext):
        ext = _DEFAULT_EXT.get(k, ".bin")
    return f"{EVIDENCE_DIR}/{seq:04d}_{k.value}{ext}"


# --------------------------------------------------------------------------- verify


@dataclass(frozen=True)
class Problem:
    code: str          # manifest_unreadable, manifest_hash, chain, chain_head, order, malformed,
    #                    file_missing, file_hash, file_duplicate, file_unlisted, sums_mismatch
    message: str
    position: int | None = None   # index in manifest "entries"; None = the manifest/bundle
    file: str | None = None


@dataclass
class VerifyReport:
    ok: bool
    problems: list[Problem] = field(default_factory=list)
    entries_checked: int = 0
    bundle_id: str | None = None
    obstruction_id: str | None = None
    timestamp_token_present: bool = False   # present tokens are NOT checked yet (E2)
    first_broken: str | None = None         # plain words: which entry/file broke first
    first_broken_position: int | None = None

    def summary(self) -> str:
        if self.ok:
            return (f"OK: {self.entries_checked} entries, every file and link matches "
                    "the manifest.")
        lines = [f"BROKEN: first problem at {self.first_broken}."]
        lines += [f"- {p.message}" for p in self.problems]
        return "\n".join(lines)


class _Source:
    """Read-only view of a bundle folder or zip, by bundle-relative POSIX name."""

    def __init__(self, path: Path, data: bytes | None = None) -> None:
        self.path = path
        self.zip: zipfile.ZipFile | None = None
        if data is not None or path.is_file():
            self.zip = zipfile.ZipFile(io.BytesIO(data) if data is not None else path)
            names = [n for n in self.zip.namelist() if not n.endswith("/")]
            # tolerate one wrapping folder (some tools re-zip a folder)
            tops = {n.split("/", 1)[0] for n in names}
            self.prefix = ""
            if MANIFEST_NAME not in names and len(tops) == 1:
                top = next(iter(tops))
                if f"{top}/{MANIFEST_NAME}" in names:
                    self.prefix = top + "/"
            self.names = {n[len(self.prefix):] for n in names if n.startswith(self.prefix)}
        else:
            self.prefix = ""
            self.names = {p.relative_to(path).as_posix() for p in path.rglob("*")
                          if p.is_file()}

    def read(self, name: str) -> bytes:
        if self.zip is not None:
            return self.zip.read(self.prefix + name)
        return (self.path / name).read_bytes()

    def sha(self, name: str) -> str:
        h = hashlib.sha256()
        if self.zip is not None:
            with self.zip.open(self.prefix + name) as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
        else:
            with open(self.path / name, "rb") as f:
                for chunk in iter(lambda: f.read(1 << 20), b""):
                    h.update(chunk)
        return h.hexdigest()

    def close(self) -> None:
        if self.zip is not None:
            self.zip.close()


def _entry_label(pos: int, e: Any, fname: str | None) -> str:
    seq = e.get("seq") if isinstance(e, dict) else None
    s = f"entry {pos}" + (f" (seq {seq})" if seq is not None and seq != pos else "")
    return s + (f", file {fname}" if fname else "")


def _check_manifest(m: dict[str, Any], files: dict[int, list[str]] | None,
                    src: _Source | None) -> tuple[list[Problem], dict[int, str], int]:
    """Chain, order and (when `src` is given) file checks on a raw manifest dict."""
    problems: list[Problem] = []
    labels: dict[int, str] = {}
    if m.get("version") != 1:
        problems.append(Problem("malformed", f"unknown bundle version {m.get('version')!r}"))
    if not (isinstance(m.get("manifest_sha256"), str)
            and m["manifest_sha256"] == _manifest_hash(m)):
        problems.append(Problem("manifest_hash", "manifest.json was changed after the bundle "
                                "was built (manifest_sha256 does not match)."))
    entries = m.get("entries")
    if not isinstance(entries, list) or not entries:
        problems.append(Problem("malformed", "manifest has no entries list"))
        return problems, labels, 0
    n = len(entries)
    need = {"seq", "evidence_id", "kind", "created_at", "sha256", "prev_hash"}
    links: list[str | None] = []       # link(i), None when entry i is malformed
    seqs: list[Any] = []
    for pos, e in enumerate(entries):
        ok = isinstance(e, dict) and set(e) == need and isinstance(e.get("prev_hash"), str)
        seq = e.get("seq") if isinstance(e, dict) else None
        seqs.append(seq)
        cands = files.get(seq, []) if (files is not None and isinstance(seq, int)) else []
        fname = cands[0] if len(cands) == 1 else None
        labels[pos] = _entry_label(pos, e, fname)
        if not ok:
            problems.append(Problem("malformed", f"{labels[pos]}: entry fields are wrong",
                                    pos, fname))
            links.append(None)
            continue
        links.append(_link(e["prev_hash"], {k: v for k, v in e.items() if k != "prev_hash"}))
        if seq != pos:
            problems.append(Problem("order", f"{labels[pos]}: expected seq {pos}, found "
                                    f"{seq!r} (an entry was moved, removed or added)",
                                    pos, fname))
        if src is None:
            continue
        if not cands:
            problems.append(Problem("file_missing", f"{labels[pos]}: its evidence file is "
                                    "missing", pos))
        elif len(cands) > 1:
            problems.append(Problem("file_duplicate", f"{labels[pos]}: more than one file "
                                    f"has seq {seq}: {', '.join(cands)}", pos))
        else:
            in_name = _FILE_RE.match(cands[0].rsplit("/", 1)[-1])
            if in_name and in_name.group(2) != e.get("kind"):
                problems.append(Problem("file_hash", f"{labels[pos]}: file kind does not "
                                        "match the manifest", pos, cands[0]))
            elif src.sha(cands[0]) != e.get("sha256"):
                problems.append(Problem("file_hash", f"{labels[pos]}: the file's sha256 does "
                                        "not match the manifest (the file was changed)",
                                        pos, cands[0]))

    # Chain links. Slot i < n checks entries[i].prev_hash; slot n checks chain_head.
    def recorded(i: int) -> Any:
        if i == n:
            return m.get("chain_head")
        e = entries[i]
        return e.get("prev_hash") if isinstance(e, dict) else None

    def expected(i: int) -> str | None:
        return GENESIS if i == 0 else links[i - 1]

    broken = {i for i in range(n + 1) if expected(i) is not None and recorded(i) != expected(i)}
    for i in sorted(broken):
        # Which entry to name: a content edit to entry i-1 breaks only slot i; an edit to
        # entry i's prev_hash (or a replaced entry) breaks slots i and i+1.
        if i == 0:
            blame = 0
        elif i == n:
            blame = n - 1
        elif seqs[i] != i or (i + 1) in broken:
            blame = i
        else:
            blame = i - 1
        where = "chain_head" if i == n else f"entry {i}'s prev_hash"
        prev = "the genesis hash" if i == 0 else f"entry {i - 1}"
        problems.append(Problem("chain_head" if i == n else "chain",
                                f"{labels[blame]}: the hash chain breaks here ({where} does "
                                f"not match {prev}; an entry was changed, removed or added)",
                                blame))
    return problems, labels, n


def _files_by_seq(names: Iterable[str]) -> tuple[dict[int, list[str]], list[str]]:
    by_seq: dict[int, list[str]] = {}
    odd: list[str] = []
    for n in sorted(names):
        if not n.startswith(EVIDENCE_DIR + "/"):
            continue
        mt = _FILE_RE.match(n[len(EVIDENCE_DIR) + 1:])
        if not mt:
            odd.append(n)
            continue
        by_seq.setdefault(int(mt.group(1)), []).append(n)
    return by_seq, odd


def verify_bundle(dir_or_zip: str | os.PathLike[str], *,
                  passphrase: str | None = None) -> VerifyReport:
    """Re-derive every hash of an exported bundle from its files alone.

    Needs no app key, store or FREEMYID_HOME (standard library only). Checks
    manifest_sha256, each entry's position, the prev_hash chain and chain_head, each
    evidence file's sha256, files the manifest does not list, and SHA256SUMS.txt.
    `first_broken` names the first broken entry (or file, or the manifest). A present
    timestamp_token is reported but not checked (owner decision E2). An encrypted bundle
    (export_zip with a passphrase) is decrypted in memory first; it needs `passphrase`.
    """
    path = Path(dir_or_zip)
    try:
        data = None
        if is_encrypted_bundle(path):
            if passphrase is None:
                p = Problem("encrypted", "this bundle is encrypted; a passphrase is needed")
                return VerifyReport(ok=False, problems=[p], first_broken="the bundle itself")
            data = decrypt_bundle_bytes(path.read_bytes(), passphrase)
        src = _Source(path, data)
    except (OSError, zipfile.BadZipFile, BundleError) as exc:
        p = Problem("manifest_unreadable", f"cannot open the bundle ({type(exc).__name__})")
        return VerifyReport(ok=False, problems=[p], first_broken="the bundle itself")
    try:
        return _verify(src)
    finally:
        src.close()


def _verify(src: _Source) -> VerifyReport:
    try:
        m = json.loads(src.read(MANIFEST_NAME).decode("utf-8"))
        if not isinstance(m, dict):
            raise TypeError("not an object")
    except (KeyError, OSError, TypeError, ValueError) as exc:
        p = Problem("manifest_unreadable", f"manifest.json is missing or unreadable "
                    f"({type(exc).__name__})", file=MANIFEST_NAME)
        return VerifyReport(ok=False, problems=[p], first_broken=MANIFEST_NAME)
    files, odd = _files_by_seq(src.names)
    problems, labels, n = _check_manifest(m, files, src)
    listed = {e["seq"] for e in m.get("entries") or [] if isinstance(e, dict)
              and isinstance(e.get("seq"), int)}
    for seq in sorted(set(files) - listed):
        for f in files[seq]:
            problems.append(Problem("file_unlisted", f"file {f} is not in the manifest "
                                    "(an entry was removed, or a file was added)", file=f))
    for f in odd:
        problems.append(Problem("file_unlisted", f"file {f} is not in the manifest", file=f))
    if SUMS_NAME in src.names:
        try:
            sums = _parse_sums(src.read(SUMS_NAME).decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            sums = None
        if sums is None:
            problems.append(Problem("sums_mismatch", f"{SUMS_NAME} is unreadable",
                                    file=SUMS_NAME))
        else:
            for name, digest in sorted(sums.items()):
                if name not in src.names:
                    problems.append(Problem("sums_mismatch", f"{SUMS_NAME} names a file that "
                                            f"is not in the bundle: {name}", file=SUMS_NAME))
                elif src.sha(name) != digest:
                    problems.append(Problem("sums_mismatch", f"{SUMS_NAME}: the line for "
                                            f"{name} does not match the file (one of the two "
                                            "was changed)", file=name))

    report = VerifyReport(ok=not problems, problems=problems, entries_checked=n,
                          bundle_id=m.get("bundle_id") if isinstance(m.get("bundle_id"), str)
                          else None,
                          obstruction_id=m.get("obstruction_id")
                          if isinstance(m.get("obstruction_id"), str) else None,
                          timestamp_token_present=bool(m.get("timestamp_token")))
    if problems:
        at_entry = [p for p in problems if p.position is not None]
        if at_entry:
            first = min(at_entry, key=lambda p: p.position)  # type: ignore[arg-type,return-value]
            report.first_broken_position = first.position
            report.first_broken = labels.get(first.position, f"entry {first.position}")  # type: ignore[arg-type]
        else:
            first = problems[0]
            report.first_broken = first.file or MANIFEST_NAME
    return report


def _parse_sums(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, _, name = line.partition("  ")
        if not _HEX64.match(digest) or not name:
            raise ValueError("bad line")
        out[name.strip()] = digest
    return out


# --------------------------------------------------------------------------- export


def _find_evidence(store: Store, ids: set[str]) -> dict[str, Evidence]:
    found: dict[str, Evidence] = {}
    for p in store.list_profiles():
        for e in store.list_evidence(p.id):
            if e.id in ids:
                found[e.id] = e
    return found


def _howto(manifest: BundleManifest, names: list[str]) -> str:
    example = names[0] if names else f"{EVIDENCE_DIR}/0000_email_sent.eml"
    win_example = example.replace("/", "\\")
    made = canonical(manifest.created_at).decode().strip('"')
    return f"""HOW TO CHECK THIS EVIDENCE BUNDLE
=================================

This folder is the evidence for one complaint, made by the Free My ID app on the
person's own computer. Bundle id: {manifest.bundle_id}
Made (UTC): {made}  App version: {manifest.app_version}

Each file in the "evidence" folder has a fingerprint (a SHA-256 hash). If even one
letter of a file is changed, its fingerprint changes completely. The list of correct
fingerprints is in SHA256SUMS.txt (and in manifest.json, under "sha256").

You check a file by computing its fingerprint yourself and comparing it with the list.

WINDOWS (10 or 11)
  1. Right-click the zip file and choose "Extract All...", then open the new folder.
  2. Click the address bar of that folder, type  cmd  and press Enter.
  3. Type this line and press Enter (use the file name you want to check):
       certutil -hashfile {win_example} SHA256
  4. Compare the long code it prints with the line for that file in SHA256SUMS.txt.
     They must be exactly the same (capital or small letters do not matter).

MACOS
  1. Double-click the zip file to unpack it.
  2. Open Terminal, type  cd  and a space, drag the unpacked folder into the window,
     and press Enter.
  3. Type this line and press Enter. It checks every file at once:
       shasum -a 256 -c SHA256SUMS.txt
  4. Every line must end in "OK".

LINUX
  1. Unpack the zip:  unzip <bundle>.zip -d bundle && cd bundle
  2. Check every file at once:
       sha256sum -c SHA256SUMS.txt
  3. Every line must end in "OK".

WHAT THIS PROVES, AND WHAT IT DOES NOT
  The files are linked in a hash chain, so any later change, removal, addition or
  reordering of a file or of manifest.json can be detected. The chain does NOT by
  itself prove WHEN the bundle was made, because it was made on the person's own
  computer. The emails inside keep their mail servers' own dates and signatures
  (DKIM), which are independent proof of when they were sent and received.
  Timestamp token: {"present (not checked by these steps)" if manifest.timestamp_token
                    else "none"}.

ABOUT OTHER PEOPLE IN THESE FILES
  The captured pages and emails are kept exactly as the broker showed or sent them, so
  they may also show other people's details, such as relatives the broker lists next to
  the person. That is accepted on purpose: the pages are evidence and must stay
  unchanged. Please use them only for this complaint.

FOR TECHNICAL REVIEWERS: CHECKING THE CHAIN (format version 1)
  canonical(x) = UTF-8 bytes of JSON with keys sorted, no spaces (separators "," and
  ":"), non-ASCII kept as UTF-8; times are UTC "YYYY-MM-DDTHH:MM:SS.ffffffZ".
  manifest.json is canonical(manifest) plus one newline.
  GENESIS = lowercase hex SHA-256 of the ASCII bytes "freemyid-bundle-v1".
  For entries[i] (i = 0, 1, ...): entries[i].seq must equal i, and
    entries[0].prev_hash = GENESIS
    link(i) = hex SHA-256( ASCII(entries[i].prev_hash) + canonical(entries[i] without
              "prev_hash") )
    entries[i+1].prev_hash = link(i), and chain_head = link(last).
  manifest_sha256 = hex SHA-256( canonical(manifest without "manifest_sha256" and
                    without "timestamp_token") ).
  The file for entries[i] is evidence/<seq as 4 digits>_<kind>.<ext>, and its SHA-256
  must equal entries[i].sha256. The Free My ID source code (evidence_bundle.py,
  verify_bundle) does all of these checks.
"""


def export_zip(store: Store, manifest: BundleManifest, dest: str | os.PathLike[str], *,
               evidence: list[Evidence] | None = None,
               passphrase: str | None = None) -> Path:
    """Write the bundle zip: manifest.json, SHA256SUMS.txt, HOW_TO_VERIFY.txt and the
    decrypted evidence files named `evidence/<seq>_<kind><ext>`.

    RULE: call this ONLY from the person's own "send complaint" action (EVIDENCE_ENGINE.md
    section 1.5). The zip holds DECRYPTED personal data and is the one way evidence leaves
    the encrypted store. Never call it from a scheduled run, the runner, a report, a log
    export or a diagnostics bundle.

    The zip holds exactly the manifest's entries and nothing else. Before writing, the
    manifest's own chain is re-checked and every decrypted file must hash to its entry, or
    BundleError is raised and nothing is written. `dest` must not exist yet; the file is
    created with owner-only permissions (0600) where the OS supports them. `evidence` may
    pass the Evidence rows directly; otherwise they are looked up in the store by id.
    There is no default destination: the caller passes the place the person chose, and
    the caller's screen tells the person plainly that the file holds their personal data.

    Plaintext or encrypted (SEC-EE-4):
    - `passphrase=None` (plaintext zip) is the form a regulator portal or attorney can open
      and check with certutil/shasum/sha256sum. Use it for the copy that is actually sent.
    - `passphrase="..."` writes the same zip encrypted (scrypt + AES-256-GCM, the
      crypto.export_with_passphrase pattern, own magic and AAD) for a copy the person keeps
      or carries. Nobody can open or check it without the passphrase; `decrypt_bundle` or
      `verify_bundle(path, passphrase=...)` turns it back into the plaintext zip. It is
      still decrypted personal data once opened, so it is not a substitute for care.
    The zip is built in memory; no staging copy touches the disk, and a failed write
    removes the partial file.
    """
    dest = Path(dest)
    raw = to_jsonable(manifest)
    problems, _, _ = _check_manifest(raw, None, None)
    if problems:
        raise BundleError(f"bundle {manifest.bundle_id}: manifest does not verify "
                          f"({', '.join(sorted({p.code for p in problems}))})")
    want = {en.evidence_id for en in manifest.entries}
    if evidence is not None:
        rows = {e.id: e for e in evidence if e.id in want}
    else:
        rows = _find_evidence(store, want)
    missing = sorted(want - set(rows))
    if missing:
        raise BundleError(f"bundle {manifest.bundle_id}: {len(missing)} evidence item(s) "
                          f"not found: {', '.join(missing)}")
    owners = {(rows[i].profile_id, rows[i].broker_id) for i in want}
    if len(owners) != 1:
        raise BundleError(f"bundle {manifest.bundle_id}: evidence spans more than one "
                          "person or broker")

    files: list[tuple[str, bytes]] = []
    for en in manifest.entries:
        e = rows[en.evidence_id]
        if e.kind != en.kind:
            raise BundleError(f"evidence {e.id}: kind differs from bundle entry {en.seq}")
        data = store.read_evidence(e)
        if _sha(data) != en.sha256:
            raise BundleError(f"evidence {e.id}: decrypted bytes do not match bundle entry "
                              f"{en.seq}")
        files.append((evidence_filename(en.seq, en.kind, e.relpath), data))

    names = [n for n, _ in files]
    m_bytes = manifest_bytes(manifest)
    howto = _howto(manifest, names).replace("\n", "\r\n").encode("utf-8")
    # A convenience list for sha256sum/shasum/certutil. manifest.json and HOW_TO_VERIFY.txt
    # are listed too, so a hand check also catches an edit to them.
    sums = "".join(f"{_sha(d)}  {n}\n"
                   for n, d in [(MANIFEST_NAME, m_bytes), (HOWTO_NAME, howto), *files])
    stamp = manifest.created_at.astimezone(UTC).timetuple()[:6]
    if stamp[0] < 1980:
        stamp = (1980, 1, 1, 0, 0, 0)
    members = [(MANIFEST_NAME, m_bytes), (SUMS_NAME, sums.encode("utf-8")),
               (HOWTO_NAME, howto), *files]
    buf = io.BytesIO()
    try:
        with zipfile.ZipFile(buf, "w", compression=zipfile.ZIP_DEFLATED) as z:
            for name, data in members:
                zi = zipfile.ZipInfo(name, date_time=stamp)  # type: ignore[arg-type]
                zi.compress_type = zipfile.ZIP_DEFLATED
                zi.external_attr = (0o100600 & 0xFFFF) << 16
                z.writestr(zi, data)
        payload = buf.getvalue()
        if passphrase is not None:
            payload = encrypt_bundle_bytes(payload, passphrase)
        _write_owner_only(dest, payload)
    finally:
        buf.close()
        del files, members
    pid, bid = next(iter(owners))
    store.log(Event(profile_id=pid, broker_id=bid, actor=Actor.USER,
                    action="evidence_bundle_exported",
                    detail={"bundle_id": manifest.bundle_id,
                            "obstruction_id": manifest.obstruction_id,
                            "entries": len(manifest.entries),
                            "encrypted": passphrase is not None}))
    log.info("evidence bundle %s exported: %d entries", manifest.bundle_id,
             len(manifest.entries))
    return dest


def _write_owner_only(dest: Path, payload: bytes) -> None:
    """Create `dest` (never overwrite) with 0600 where the OS supports it; on any failure
    remove the partial file."""
    dest.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL | getattr(os, "O_BINARY", 0),
                 0o600)
    done = False
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(payload)
        done = True
    finally:
        if not done:
            dest.unlink(missing_ok=True)
    try:
        dest.chmod(0o600)
    except OSError:
        pass


# --------------------------------------------------------------------------- encrypted copy

ENC_MAGIC = b"FMB1"
_ENC_AAD = b"freemyid-evidence-bundle-v1"


def encrypt_bundle_bytes(zip_bytes: bytes, passphrase: str) -> bytes:
    """scrypt(n=2**15, r=8, p=1) + AES-256-GCM, as crypto.export_with_passphrase, but with a
    bundle magic and AAD so a bundle can never be mistaken for a profile file."""
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
    if not passphrase:
        raise BundleError("an empty passphrase cannot protect a bundle")
    salt, nonce = os.urandom(16), os.urandom(12)
    key = Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(passphrase.encode())
    return ENC_MAGIC + salt + nonce + AESGCM(key).encrypt(nonce, zip_bytes, _ENC_AAD)


def decrypt_bundle_bytes(blob: bytes, passphrase: str) -> bytes:
    from cryptography.exceptions import InvalidTag
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    from cryptography.hazmat.primitives.kdf.scrypt import Scrypt
    if blob[:4] != ENC_MAGIC:
        raise BundleError("not an encrypted Free My ID evidence bundle")
    salt, nonce, ct = blob[4:20], blob[20:32], blob[32:]
    if len(ct) < 16:
        raise BundleError("wrong passphrase, or the file is damaged")
    key = Scrypt(salt=salt, length=32, n=2**15, r=8, p=1).derive(passphrase.encode())
    try:
        return AESGCM(key).decrypt(nonce, ct, _ENC_AAD)
    except InvalidTag:
        raise BundleError("wrong passphrase, or the file is damaged") from None


def is_encrypted_bundle(path: str | os.PathLike[str]) -> bool:
    p = Path(path)
    if not p.is_file():
        return False
    with open(p, "rb") as f:
        return f.read(4) == ENC_MAGIC


def decrypt_bundle(src: str | os.PathLike[str], passphrase: str,
                   dest: str | os.PathLike[str]) -> Path:
    """Write the plaintext zip of an encrypted bundle to `dest` (never overwrites, 0600)."""
    out = Path(dest)
    _write_owner_only(out, decrypt_bundle_bytes(Path(src).read_bytes(), passphrase))
    return out


def _main(argv: list[str] | None = None) -> int:
    """`python -m freemyid.evidence_bundle verify <bundle.zip|folder>` (asks for the
    passphrase of an encrypted bundle), or `... decrypt <bundle.enc> <out.zip>`."""
    import getpass
    import sys
    args = sys.argv[1:] if argv is None else argv
    if len(args) == 3 and args[0] == "decrypt":
        try:
            decrypt_bundle(args[1], getpass.getpass("Bundle passphrase: "), args[2])
        except (BundleError, OSError) as exc:
            print(f"cannot decrypt: {exc}", file=sys.stderr)
            return 1
        print(f"wrote {args[2]}")
        return 0
    if len(args) != 2 or args[0] != "verify":
        print("usage: python -m freemyid.evidence_bundle verify <bundle.zip|folder>\n"
              "       python -m freemyid.evidence_bundle decrypt <bundle.enc> <out.zip>",
              file=sys.stderr)
        return 2
    pw = getpass.getpass("Bundle passphrase: ") if is_encrypted_bundle(args[1]) else None
    report = verify_bundle(args[1], passphrase=pw)
    print(report.summary())
    return 0 if report.ok else 1


if __name__ == "__main__":
    raise SystemExit(_main())
