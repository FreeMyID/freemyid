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
import stat
import zipfile
import zlib
from collections import Counter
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
    there, for the same person and broker, each once, and nothing else. Each file is
    decrypted and re-hashed; a hash that differs from `Evidence.sha256` fails the build
    loudly (BundleError), because the stored file no longer matches what was recorded when
    it was saved.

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
    manifest = BundleManifest(bundle_id=new_id(), obstruction_id=obstruction.id,
                              created_at=created, app_version=__version__, entries=entries,
                              chain_head=prev, manifest_sha256="0" * 64, timestamp_token=None)
    # hash the finished, validated model (not a draft dict), token cleared
    manifest.manifest_sha256 = _manifest_hash(to_jsonable(manifest))
    if timestamper is not None:
        manifest.timestamp_token = timestamper(manifest.manifest_sha256)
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

#: SEC-623-4 limits, checked before anything is read.
MAX_META_BYTES = 4 << 20          # manifest.json, SHA256SUMS.txt
MAX_MEMBERS = 10_000
MAX_TOTAL_BYTES = 2 << 30         # all members, uncompressed
#: Reserved for WO-624 (the readable complaint). Until complaint files are manifest
#: entries, any member under it is refused: an unhashed file must never pass as OK
#: (SEC-623-6).
COMPLAINT_DIR = "complaint"
#: Folder mode only: files desktop systems drop into folders. Warned about, never BROKEN.
_JUNK_NAMES = frozenset({".ds_store", "thumbs.db", "desktop.ini"})
_JUNK_DIRS = ("__MACOSX/",)
_MAC_HINT = " (this looks re-zipped on a Mac; check the original zip or the unpacked folder)"


def _is_junk_name(name: str) -> bool:
    """Desktop junk: .DS_Store, Thumbs.db, desktop.ini, AppleDouble '._name' (SEC-623-8)."""
    return name.casefold() in _JUNK_NAMES or name.startswith("._")
_SAFE_NAME_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]{0,99}$")
_ID32 = re.compile(r"^[0-9a-f]{32}$")
_KIND_RE = re.compile(r"^[a-z_]{1,40}$")
_TS_RE = re.compile(r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{6}Z$")
_DRIVE_RE = re.compile(r"^[A-Za-z]:")
_S_IFMT, _S_IFLNK = 0o170000, 0o120000
_ENTRY_FIELDS = frozenset({"seq", "evidence_id", "kind", "created_at", "sha256", "prev_hash"})
_MANIFEST_FIELDS = frozenset({"version", "bundle_id", "obstruction_id", "created_at",
                              "app_version", "entries", "chain_head", "manifest_sha256",
                              "timestamp_token"})
#: Everything a hostile file can make the standard library raise while we read or hash it.
_READ_ERRORS = (OSError, EOFError, zipfile.BadZipFile, zlib.error, RuntimeError,
                NotImplementedError, UnicodeError, ValueError, TypeError, RecursionError,
                OverflowError, KeyError)


def _show(name: str) -> str:
    """A member name safe to print: repr() when it has control/odd characters."""
    shown = name if name.isprintable() else repr(name)
    return shown if len(shown) <= 200 else shown[:197] + "..."


def _printable(text: str) -> str:
    return "".join(ch if ch.isprintable() else "?" for ch in text)


@dataclass(frozen=True)
class Problem:
    code: str
    # manifest_unreadable, manifest_hash, manifest_not_canonical, chain, chain_head, order,
    # malformed, file_missing, file_hash, file_duplicate, file_unlisted, bad_member,
    # too_large, sums_mismatch, howto_mismatch, encrypted, internal
    message: str
    position: int | None = None   # index in manifest "entries"; None = the manifest/bundle
    file: str | None = None       # already passed through _show()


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
    warnings: list[str] = field(default_factory=list)   # never make a bundle BROKEN

    def summary(self) -> str:
        if self.ok:
            lines = [(f"OK: {self.entries_checked} entries, every file and link matches "
                      "the manifest.")]
        else:
            lines = [f"BROKEN: first problem at {self.first_broken}."]
            lines += [f"- {p.message}" for p in self.problems]
        lines += [f"(note) {w}" for w in self.warnings]
        return "\n".join(_printable(line) for line in lines)


class _TooLarge(Exception):
    pass


class _Source:
    """Read-only, size-capped view of a bundle folder or zip by bundle-relative POSIX name.

    `names` holds only safe, allowlisted names (SEC-623-2); everything else becomes a
    Problem in `problems` (or a warning, for desktop junk in folder mode).
    """

    def __init__(self, path: Path, data: bytes | None = None) -> None:
        self.path = path
        self.zip: zipfile.ZipFile | None = None
        self.prefix = ""
        self.names: set[str] = set()
        self.sizes: dict[str, int] = {}
        self.problems: list[Problem] = []
        self.warnings: list[str] = []
        if data is not None or path.is_file():
            self.zip = zipfile.ZipFile(io.BytesIO(data) if data is not None else path)
            self._scan_zip(self.zip)
        else:
            self._scan_dir(path)

    # ---- structure checks
    def _bad(self, code: str, raw: str, why: str) -> None:
        self.problems.append(Problem(code, f"member {_show(raw)}: {why}", file=_show(raw)))

    def _admit(self, raw: str, rel: str, size: int, seen: dict[str, str]) -> None:
        """Name checks shared by zip and folder mode; `rel` is relative to the bundle."""
        if "\\" in raw:
            return self._bad("bad_member", raw, "backslash in the name")
        if raw.startswith("/") or _DRIVE_RE.match(raw):
            return self._bad("bad_member", raw, "absolute path")
        parts = rel.split("/")
        if any(p in ("", ".", "..") for p in parts) or not raw.isprintable():
            return self._bad("bad_member", raw, "unsafe path")
        folded = rel.replace("\\", "/").casefold()
        if folded in seen:
            return self._bad("file_duplicate", raw, "the same name appears twice (also "
                             "counting capital letters), so extractors may show a different "
                             "copy than the one checked")
        seen[folded] = rel
        top_ok = rel in (MANIFEST_NAME, SUMS_NAME, HOWTO_NAME)
        ev_ok = (len(parts) == 2 and parts[0] == EVIDENCE_DIR and bool(_FILE_RE.match(parts[1])))
        if parts[0] == COMPLAINT_DIR:
            return self._bad("file_unlisted", raw, "complaint files are not covered by the "
                             "manifest yet, so they cannot be checked")
        if not (top_ok or ev_ok):
            hint = _MAC_HINT if (self.zip is not None and (
                _is_junk_name(parts[-1]) or (rel + "/").startswith(_JUNK_DIRS))) else ""
            return self._bad("file_unlisted", raw, "not a file a bundle may contain" + hint)
        self.names.add(rel)
        self.sizes[rel] = size
        return None

    def _scan_zip(self, z: zipfile.ZipFile) -> None:
        infos = z.infolist()
        if len(infos) > MAX_MEMBERS:
            raise _TooLarge(f"the zip has {len(infos)} members (limit {MAX_MEMBERS})")
        if sum(i.file_size for i in infos) > MAX_TOTAL_BYTES:
            raise _TooLarge("the zip unpacks to more than 2 GB")
        raw_names = [i.filename for i in infos]
        counts = Counter(raw_names)
        for n in sorted(k for k, c in counts.items() if c > 1):
            self._bad("file_duplicate", n, "the zip holds two members with this name")
        # tolerate one wrapping folder (Windows "Send to compressed folder" on the folder)
        tops = {n.split("/", 1)[0] for n in raw_names}
        if MANIFEST_NAME not in raw_names and len(tops) == 1:
            top = next(iter(tops))
            if f"{top}/{MANIFEST_NAME}" in raw_names and _SAFE_NAME_RE.match(top):
                self.prefix = top + "/"
        seen: dict[str, str] = {}
        for i in infos:
            n = i.filename
            if (i.external_attr >> 16) & _S_IFMT == _S_IFLNK:
                self._bad("bad_member", n, "symbolic link")
                continue
            rel = n.removeprefix(self.prefix)
            if n.endswith("/"):
                if rel in ("", EVIDENCE_DIR + "/"):
                    continue
                hint = _MAC_HINT if rel.startswith(_JUNK_DIRS) else ""
                self._bad("file_unlisted", n, "not a folder a bundle may contain" + hint)
                continue
            if counts[n] > 1:
                continue   # already reported; never pick one copy to check
            self._admit(n, rel, i.file_size, seen)

    def _scan_dir(self, root: Path) -> None:
        seen: dict[str, str] = {}
        count = total = 0
        for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
            base = Path(dirpath)
            for d in list(dirnames):
                rel = (base / d).relative_to(root).as_posix()
                is_junction = getattr(base / d, "is_junction", lambda: False)
                if (base / d).is_symlink() or is_junction():
                    self._bad("bad_member", rel, "symbolic link or junction")
                    dirnames.remove(d)
                elif rel + "/" in _JUNK_DIRS:
                    self.warnings.append(f"ignored system folder {_show(rel)}/")
                    dirnames.remove(d)
            for f in filenames:
                full = base / f
                rel = full.relative_to(root).as_posix()
                if _is_junk_name(f):
                    self.warnings.append(f"ignored system file {_show(rel)}")
                    continue
                st = full.lstat()          # stat only: never opens a FIFO or device
                if stat.S_ISLNK(st.st_mode):
                    self._bad("bad_member", rel, "symbolic link")
                    continue
                if not stat.S_ISREG(st.st_mode):
                    self._bad("bad_member", rel, "not a regular file")
                    continue
                count += 1
                size = st.st_size
                total += size
                if count > MAX_MEMBERS:
                    raise _TooLarge(f"the folder has more than {MAX_MEMBERS} files")
                if total > MAX_TOTAL_BYTES:
                    raise _TooLarge("the folder holds more than 2 GB")
                self._admit(rel, rel, size, seen)

    # ---- reads (callers catch _READ_ERRORS and _TooLarge)
    def read_meta(self, name: str) -> bytes:
        """Small text members only (manifest, sums), capped before reading."""
        if name not in self.names:
            raise KeyError(name)
        if self.sizes[name] > MAX_META_BYTES:
            raise _TooLarge(f"{name} is larger than {MAX_META_BYTES >> 20} MB")
        if self.zip is not None:
            with self.zip.open(self.prefix + name) as f:
                data = f.read(MAX_META_BYTES + 1)
        else:
            with open(self.path / name, "rb") as f:
                data = f.read(MAX_META_BYTES + 1)
        if len(data) > MAX_META_BYTES:
            raise _TooLarge(f"{name} is larger than {MAX_META_BYTES >> 20} MB")
        return data

    def sha(self, name: str) -> str:
        h = hashlib.sha256()
        seen = 0
        if self.zip is not None:
            ctx = self.zip.open(self.prefix + name)
        else:
            ctx = open(self.path / name, "rb")  # noqa: SIM115
        with ctx as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                seen += len(chunk)
                if seen > MAX_TOTAL_BYTES:
                    raise _TooLarge(f"{name} unpacks to more than 2 GB")
                h.update(chunk)
        return h.hexdigest()

    def close(self) -> None:
        if self.zip is not None:
            self.zip.close()


def _entry_label(pos: int, e: Any, fname: str | None) -> str:
    seq = e.get("seq") if isinstance(e, dict) else None
    shown = seq if isinstance(seq, int) and not isinstance(seq, bool) else None
    s = f"entry {pos}" + (f" (seq {shown})" if shown is not None and shown != pos else "")
    return s + (f", file {_show(fname)}" if fname else "")


def _is_int(v: Any) -> bool:
    return isinstance(v, int) and not isinstance(v, bool)


def _hex64(v: Any) -> bool:
    return isinstance(v, str) and bool(_HEX64.match(v))


def _entry_ok(e: Any) -> bool:
    """Field types checked BEFORE anything is hashed (SEC-623-1)."""
    return (isinstance(e, dict) and set(e) == _ENTRY_FIELDS and _is_int(e["seq"])
            and 0 <= e["seq"] < 10**6
            and isinstance(e["evidence_id"], str) and bool(_ID32.match(e["evidence_id"]))
            and isinstance(e["kind"], str) and bool(_KIND_RE.match(e["kind"]))
            and isinstance(e["created_at"], str) and bool(_TS_RE.match(e["created_at"]))
            and _hex64(e["sha256"]) and _hex64(e["prev_hash"]))


def _manifest_shape_problems(m: dict[str, Any]) -> list[Problem]:
    out: list[Problem] = []
    if set(m) != _MANIFEST_FIELDS:
        out.append(Problem("malformed", "manifest.json has missing or unexpected fields"))
    if m.get("version") != 1 or not _is_int(m.get("version")):
        out.append(Problem("malformed", "unknown bundle version"))
    for k in ("bundle_id", "obstruction_id"):
        if not (isinstance(m.get(k), str) and _ID32.match(m[k])):
            out.append(Problem("malformed", f"manifest field {k} is not a valid id"))
    for k in ("chain_head", "manifest_sha256"):
        if not _hex64(m.get(k)):
            out.append(Problem("malformed", f"manifest field {k} is not a sha256"))
    if not (isinstance(m.get("created_at"), str) and _TS_RE.match(m["created_at"])):
        out.append(Problem("malformed", "manifest field created_at is not a UTC time"))
    av = m.get("app_version")
    if not (isinstance(av, str) and av.isprintable() and 0 < len(av) <= 64):
        out.append(Problem("malformed", "manifest field app_version is not a version"))
    tok = m.get("timestamp_token")
    if tok is not None and not (isinstance(tok, str) and len(tok) <= 65536):
        out.append(Problem("malformed", "manifest field timestamp_token is not text"))
    return out


Sha = Callable[[str], str]


def _check_manifest(m: dict[str, Any], files: dict[int, list[str]] | None,
                    sha: Sha | None) -> tuple[list[Problem], dict[int, str], int]:
    """Shape, chain, order and (when `sha` is given) file checks on a raw manifest dict.
    Never raises on hostile values: every hash input is type-checked first."""
    problems = _manifest_shape_problems(m)
    labels: dict[int, str] = {}
    try:
        good_hash = (_hex64(m.get("manifest_sha256"))
                     and m["manifest_sha256"] == _manifest_hash(m))
    except _READ_ERRORS:
        good_hash = False
    if not good_hash:
        problems.append(Problem("manifest_hash", "manifest.json was changed after the bundle "
                                "was built (manifest_sha256 does not match)."))
    entries = m.get("entries")
    if not isinstance(entries, list) or not entries:
        problems.append(Problem("malformed", "manifest has no entries list"))
        return problems, labels, 0
    if len(entries) > 4096:
        problems.append(Problem("too_large", f"manifest lists {len(entries)} entries "
                                "(limit 4096)"))
        return problems, labels, 0
    n = len(entries)
    links: list[str | None] = []       # link(i), None when entry i is malformed
    seqs: list[Any] = []
    for pos, e in enumerate(entries):
        ok = _entry_ok(e)
        seq = e["seq"] if ok else None
        seqs.append(seq)
        cands = files.get(seq, []) if (files is not None and seq is not None) else []
        fname = cands[0] if len(cands) == 1 else None
        labels[pos] = _entry_label(pos, e, fname)
        if not ok:
            problems.append(Problem("malformed", f"{labels[pos]}: entry fields are wrong",
                                    pos, _show(fname) if fname else None))
            links.append(None)
            continue
        links.append(_link(e["prev_hash"], {k: v for k, v in e.items() if k != "prev_hash"}))
        if seq != pos:
            problems.append(Problem("order", f"{labels[pos]}: expected seq {pos}, found "
                                    f"{seq} (an entry was moved, removed or added)",
                                    pos, _show(fname) if fname else None))
        if sha is None:
            continue
        if not cands:
            problems.append(Problem("file_missing", f"{labels[pos]}: its evidence file is "
                                    "missing", pos))
        elif len(cands) > 1:
            problems.append(Problem("file_duplicate", f"{labels[pos]}: more than one file "
                                    f"has seq {seq}: {', '.join(map(_show, cands))}", pos))
        else:
            in_name = _FILE_RE.match(cands[0].rsplit("/", 1)[-1])
            if in_name and in_name.group(2) != e["kind"]:
                problems.append(Problem("file_hash", f"{labels[pos]}: file kind does not "
                                        "match the manifest", pos, _show(cands[0])))
                continue
            try:
                digest: str | None = sha(cands[0])
                why = "the file's sha256 does not match the manifest (the file was changed)"
            except _TooLarge as exc:
                digest, why = None, f"too large to check ({exc})"
            except _READ_ERRORS as exc:
                digest, why = None, f"the file cannot be read ({type(exc).__name__})"
            if digest != e["sha256"]:
                problems.append(Problem("file_hash", f"{labels[pos]}: {why}", pos,
                                        _show(cands[0])))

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


def _files_by_seq(names: Iterable[str]) -> dict[int, list[str]]:
    by_seq: dict[int, list[str]] = {}
    for n in sorted(names):
        if not n.startswith(EVIDENCE_DIR + "/"):
            continue
        mt = _FILE_RE.match(n[len(EVIDENCE_DIR) + 1:])
        if mt:
            by_seq.setdefault(int(mt.group(1)), []).append(n)
    return by_seq


def _no_dup_keys(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    out: dict[str, Any] = {}
    for k, v in pairs:
        if k in out:
            raise ValueError("duplicate key in manifest.json")
        out[k] = v
    return out


def _reject_constant(name: str) -> Any:
    raise ValueError(f"{name} is not allowed in manifest.json")


def _broken(problem: Problem, where: str) -> VerifyReport:
    return VerifyReport(ok=False, problems=[problem], first_broken=where)


def verify_bundle(dir_or_zip: str | os.PathLike[str], *,
                  passphrase: str | None = None) -> VerifyReport:
    """Re-derive every hash of an exported bundle from its files alone.

    Needs no app key, store or FREEMYID_HOME (standard library only). Checks the member
    names (allowlist, no duplicates or shadows, no links, SEC-623-2), sizes before reading
    (SEC-623-4), that manifest.json is exactly canonical JSON (SEC-623-3), manifest_sha256,
    each entry's position, the prev_hash chain and chain_head, each evidence file's sha256,
    files the manifest does not list, and SHA256SUMS.txt. `first_broken` names the first
    broken entry (or file, or the manifest). A present timestamp_token is reported but not
    checked (owner decision E2). An encrypted bundle (export_zip with a passphrase) is
    decrypted in memory first; it needs `passphrase`.

    Fail-closed: this never raises on untrusted input (SEC-623-1). Anything unexpected is
    a BROKEN report.
    """
    try:
        return _verify_path(Path(dir_or_zip), passphrase)
    except Exception as exc:  # noqa: BLE001 - untrusted input must never raise
        return _broken(Problem("internal", "the bundle could not be checked "
                               f"({type(exc).__name__}); treat it as BROKEN"),
                       "the bundle itself")


def _verify_path(path: Path, passphrase: str | None) -> VerifyReport:
    try:
        data = None
        if is_encrypted_bundle(path):
            if passphrase is None:
                return _broken(Problem("encrypted", "this bundle is encrypted; a passphrase "
                                       "is needed"), "the bundle itself")
            size = path.stat().st_size
            if size > MAX_TOTAL_BYTES:
                return _broken(Problem("too_large", "the encrypted bundle is larger than "
                                       "2 GB"), "the bundle itself")
            data = decrypt_bundle_bytes(path.read_bytes(), passphrase)
        src = _Source(path, data)
    except BundleError as exc:   # fixed, PII-free messages, e.g. a wrong passphrase
        return _broken(Problem("manifest_unreadable", f"cannot open the bundle: {exc}"),
                       "the bundle itself")
    except _TooLarge as exc:
        return _broken(Problem("too_large", f"too large to check: {exc}"), "the bundle itself")
    except _READ_ERRORS as exc:
        return _broken(Problem("manifest_unreadable", "cannot open the bundle "
                               f"({type(exc).__name__})"), "the bundle itself")
    try:
        return _verify(src)
    finally:
        src.close()


def _verify(src: _Source) -> VerifyReport:
    problems: list[Problem] = list(src.problems)
    try:
        raw = src.read_meta(MANIFEST_NAME)
        m = json.loads(raw.decode("utf-8"), object_pairs_hook=_no_dup_keys,
                       parse_constant=_reject_constant)
        if not isinstance(m, dict):
            raise TypeError("not an object")
    except _TooLarge as exc:
        problems.insert(0, Problem("too_large", f"too large to check: {exc}",
                                   file=MANIFEST_NAME))
        return VerifyReport(ok=False, problems=problems, first_broken=MANIFEST_NAME,
                            warnings=src.warnings)
    except _READ_ERRORS as exc:
        problems.insert(0, Problem("manifest_unreadable", "manifest.json is missing or "
                                   f"unreadable ({type(exc).__name__})", file=MANIFEST_NAME))
        return VerifyReport(ok=False, problems=problems, first_broken=MANIFEST_NAME,
                            warnings=src.warnings)
    try:
        canonical_ok = raw == canonical(m) + b"\n"
    except _READ_ERRORS:
        canonical_ok = False
    if not canonical_ok:
        problems.append(Problem("manifest_not_canonical", "manifest.json is not in the exact "
                                "form the app writes (it was edited or rewritten)",
                                file=MANIFEST_NAME))
    files = _files_by_seq(src.names)
    entry_problems, labels, n = _check_manifest(m, files, src.sha)
    problems += entry_problems
    entries = m.get("entries") if isinstance(m.get("entries"), list) else []
    listed = {e["seq"] for e in entries if _entry_ok(e)}
    for seq in sorted(set(files) - listed):
        for f in files[seq]:
            problems.append(Problem("file_unlisted", f"file {_show(f)} is not in the manifest "
                                    "(an entry was removed, or a file was added)",
                                    file=_show(f)))
    problems += _check_howto(src, m, files)
    problems += _check_sums(src)

    report = VerifyReport(ok=not problems, problems=problems, entries_checked=n,
                          bundle_id=m["bundle_id"] if isinstance(m.get("bundle_id"), str)
                          and _ID32.match(m["bundle_id"]) else None,
                          obstruction_id=m["obstruction_id"]
                          if isinstance(m.get("obstruction_id"), str)
                          and _ID32.match(m["obstruction_id"]) else None,
                          timestamp_token_present=bool(m.get("timestamp_token")),
                          warnings=src.warnings)
    if problems:
        at_entry = [p for p in problems if p.position is not None]
        if at_entry:
            first = min(at_entry, key=lambda p: p.position or 0)
            pos = first.position or 0
            report.first_broken_position = pos
            report.first_broken = labels.get(pos, f"entry {pos}")
        else:
            report.first_broken = problems[0].file or MANIFEST_NAME
    return report


def _check_howto(src: _Source, m: dict[str, Any],
                 files: dict[int, list[str]]) -> list[Problem]:
    """HOW_TO_VERIFY.txt must be byte-for-byte what this manifest produces (SEC-623-6), so
    nobody can swap in instructions of their own."""
    if HOWTO_NAME not in src.names:
        return [Problem("howto_mismatch", f"{HOWTO_NAME} is missing", file=HOWTO_NAME)]
    if _manifest_shape_problems(m):
        return []      # already BROKEN; the text cannot be rebuilt from bad fields
    first = files.get(0, [])
    try:
        want = _howto_bytes(m["bundle_id"], m["created_at"], m["app_version"],
                            bool(m["timestamp_token"]), first[0] if len(first) == 1 else None)
        same = src.read_meta(HOWTO_NAME) == want
    except (_TooLarge, *_READ_ERRORS):
        same = False
    if same:
        return []
    return [Problem("howto_mismatch", f"{HOWTO_NAME} is not the text this bundle was made "
                    "with (it was edited or replaced); do not follow its instructions",
                    file=HOWTO_NAME)]


def _check_sums(src: _Source) -> list[Problem]:
    if SUMS_NAME not in src.names:
        return []
    try:
        sums = _parse_sums(src.read_meta(SUMS_NAME).decode("utf-8"))
    except _TooLarge as exc:
        return [Problem("too_large", f"too large to check: {exc}", file=SUMS_NAME)]
    except _READ_ERRORS:
        return [Problem("sums_mismatch", f"{SUMS_NAME} is unreadable", file=SUMS_NAME)]
    out: list[Problem] = []
    for name, digest in sorted(sums.items()):
        if name not in src.names:
            out.append(Problem("sums_mismatch", f"{SUMS_NAME} names a file that is not in "
                               f"the bundle: {_show(name)}", file=SUMS_NAME))
            continue
        try:
            same = src.sha(name) == digest
        except (_TooLarge, *_READ_ERRORS):
            same = False
        if not same:
            out.append(Problem("sums_mismatch", f"{SUMS_NAME}: the line for {_show(name)} "
                               "does not match the file (one of the two was changed)",
                               file=_show(name)))
    return out


def _parse_sums(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in text.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        digest, _, name = line.partition("  ")
        if not _HEX64.match(digest) or not name or name.strip() in out:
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


def _howto_bytes(bundle_id: str, made: str, app_version: str, has_token: bool,
                 first_file: str | None) -> bytes:
    """HOW_TO_VERIFY.txt exactly as written (CRLF). verify_bundle regenerates it from the
    manifest and requires a byte-exact match (SEC-623-6), so this text is FROZEN for bundle
    version 1: changing a single character needs a new bundle version."""
    return _howto(bundle_id, made, app_version, has_token,
                  first_file).replace("\n", "\r\n").encode("utf-8")


def _howto(bundle_id: str, made: str, app_version: str, has_token: bool,
           first_file: str | None) -> str:
    example = first_file or f"{EVIDENCE_DIR}/0000_email_sent.eml"
    win_example = example.replace("/", "\\")
    return f"""HOW TO CHECK THIS EVIDENCE BUNDLE
=================================

This folder is the evidence for one complaint, made by the Free My ID app on the
person's own computer. Bundle id: {bundle_id}
Made (UTC): {made}  App version: {app_version}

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
  Timestamp token: {"present (not checked by these steps)" if has_token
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
               passphrase: str | None = None,
               obstruction: ObstructionRecord | None = None) -> Path:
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

    Pass `obstruction` (the send screen always should) to refuse a manifest whose
    obstruction id or evidence ids differ from that record.
    """
    dest = Path(dest)
    raw = to_jsonable(manifest)
    problems, _, _ = _check_manifest(raw, None, None)
    if problems:
        raise BundleError(f"bundle {manifest.bundle_id}: manifest does not verify "
                          f"({', '.join(sorted({p.code for p in problems}))})")
    want = {en.evidence_id for en in manifest.entries}
    if obstruction is not None and (manifest.obstruction_id != obstruction.id
                                    or want != set(obstruction.evidence_ids)):
        raise BundleError(f"bundle {manifest.bundle_id}: does not match obstruction "
                          f"{obstruction.id} (its id or evidence_ids differ)")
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
    howto = _howto_bytes(manifest.bundle_id, canonical(manifest.created_at).decode()
                         .strip('"'), manifest.app_version, bool(manifest.timestamp_token),
                         names[0] if names else None)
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
    passphrase of an encrypted bundle), or `... decrypt <bundle.enc> <out.zip>`.
    Exits non-zero with a one-line message, never a traceback (SEC-623-1)."""
    import sys
    try:
        return _cli(sys.argv[1:] if argv is None else argv)
    except KeyboardInterrupt:
        print("stopped", file=sys.stderr)
        return 130
    except Exception as exc:  # noqa: BLE001 - a person runs this; no tracebacks
        msg = str(exc) if isinstance(exc, BundleError) else type(exc).__name__
        print(f"cannot check the bundle: {_printable(msg)}", file=sys.stderr)
        return 1


def _cli(args: list[str]) -> int:
    import getpass
    import sys
    if len(args) == 3 and args[0] == "decrypt":
        try:
            decrypt_bundle(args[1], getpass.getpass("Bundle passphrase: "), args[2])
        except (BundleError, OSError) as exc:
            msg = str(exc) if isinstance(exc, BundleError) else type(exc).__name__
            print(f"cannot decrypt: {_printable(msg)}", file=sys.stderr)
            return 1
        print(f"wrote {_show(args[2])}")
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
