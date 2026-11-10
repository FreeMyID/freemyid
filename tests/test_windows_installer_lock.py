"""CODEX-149 #3: the Windows installer job installs a hash-locked, VM-tested dependency set, never a fresh resolve."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

import yaml
from packaging.requirements import Requirement
from packaging.utils import canonicalize_name

ROOT = Path(__file__).resolve().parents[1]
CI = ROOT / "tools" / "ci"
LOCK = "tools/ci/windows-build-requirements.txt"
SDIST_LOCK = "tools/ci/windows-build-sdist-requirements.txt"
PIN = re.compile(r"^([A-Za-z0-9_.\-]+)==(\S+) --hash=sha256:[0-9a-f]{64}$")


def _pins(rel: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for line in (ROOT / rel).read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        m = PIN.match(line)
        assert m, f"{rel}: not an exact pin with one sha256 hash: {line!r}"
        name = canonicalize_name(m.group(1))
        assert name not in out, f"{rel}: {name} pinned twice"
        out[name] = m.group(2)
    return out


def _installer_script() -> str:
    wf = yaml.safe_load((ROOT / ".github" / "workflows" / "build.yml").read_text(encoding="utf-8"))
    steps = wf["jobs"]["windows-installer"]["steps"]
    return "\n".join(str(s.get("run", "")) for s in steps)


def test_installer_job_installs_only_the_hash_locked_set() -> None:
    run = _installer_script()
    assert f"--require-hashes --no-deps --only-binary :all: -r {LOCK}" in run
    assert f"--require-hashes --no-deps --no-build-isolation -r {SDIST_LOCK}" in run
    assert "pip install --disable-pip-version-check --no-deps --no-build-isolation ." in run
    assert "pip check" in run
    # no unlocked resolve of the project or its extras anywhere in the job
    assert not re.search(r"pip install[^\n]*\"?\.\[", run), "unlocked pip install .[extras] in windows-installer"
    for line in run.splitlines():
        if "pip install" in line and "-r " not in line:
            assert "--no-deps" in line, f"pip install that can resolve new versions: {line.strip()}"


def test_lock_files_are_disjoint_and_exact() -> None:
    main, sdist = _pins(LOCK), _pins(SDIST_LOCK)
    assert set(sdist) == {"proxy-tools"}
    assert not set(main) & set(sdist)


def test_lock_satisfies_pyproject_for_the_installer_extras() -> None:
    """Every direct dependency of freemyid[package,dev] (and the build backend) is locked, within its range."""
    pins = _pins(LOCK) | _pins(SDIST_LOCK)
    py = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    extras = py["project"]["optional-dependencies"]
    reqs = py["project"]["dependencies"] + extras["package"] + extras["dev"] + py["build-system"]["requires"]
    env = {"sys_platform": "win32", "platform_system": "Windows", "os_name": "nt", "python_version": "3.12"}
    for raw in reqs:
        req = Requirement(raw)
        if req.marker and not req.marker.evaluate(env):
            continue
        name = canonicalize_name(req.name)
        assert name in pins, f"{req.name} is not in the Windows lock"
        assert req.specifier.contains(pins[name], prereleases=True), f"{name}=={pins[name]} violates {raw!r}"


def test_lock_holds_the_vm_tested_versions() -> None:
    # The v0.3.1 tag build (run 42724858636) that the Windows VM check passed. Changing these needs a new VM check.
    pins = _pins(LOCK)
    assert pins["playwright"] == "1.64.1"
    assert pins["pywebview"] == "6.2.1"
    assert pins["pyinstaller"] == "6.22.3"
    assert pins["cryptography"] == "50.0.2"
