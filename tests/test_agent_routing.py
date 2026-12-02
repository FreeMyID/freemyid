"""tools/route.py + tools/agent_routing.yaml: per-work-order model, effort and skills selection."""
from __future__ import annotations

import importlib.util
import re
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("route", ROOT / "tools" / "route.py")
assert _spec and _spec.loader
route = importlib.util.module_from_spec(_spec)
sys.modules["route"] = route
_spec.loader.exec_module(route)


# Work orders written before the lanes (CODEX-149 #4, owner lane change 2026-11-09) that the guard now refuses.
# Not edited here (in-house re-scopes or closes them). New entries must never be added: a new vendor work order
# that leaves its lane fails test_cli_check_only_flags_known_pre_lane_work_orders.
PRE_LANE_WOS = frozenset(f"WO-{n:03d}.md" for n in (
    2, 3, 4, 5, 6, 7, 101, 102, 103, 104, 106, 107, 108, 111, 113, 114, 116, 117, 118, 125, 126, 137, 138, 149,
    194, 195, 196, 197, 198, 199, 200, 201, 202, 203, 204, 205, 206, 207, 209, 210))


@pytest.fixture(scope="module")
def cfg():
    return route.load_config()


def _wo(vendor: str, *paths: str) -> tuple[dict[str, str], list[str]]:
    body = "\n".join(f"- `{p}`" for p in paths)
    return route.parse_work_order(f"# WO-997: t\nVendor: {vendor}\n\n## Allowed paths\n{body}\n")


def test_config_is_valid_and_complete(cfg):
    assert set(route.TIER_ORDER) <= set(cfg["tiers"])
    assert {"docs", "tests", "security", "engine", "architecture"} <= set(cfg["kinds"])


def test_every_work_order_resolves_for_every_vendor(cfg):
    for p in sorted((ROOT / "docs" / "vendor").glob("WO-*.md")):
        head, paths = route.parse_work_order(p.read_text(encoding="utf-8"))
        for v in route.VENDORS:
            try:
                r = route.resolve(cfg, v, head=head, paths=paths)
            except route.InHouseOnlyError:
                assert p.name in PRE_LANE_WOS, p.name
                continue
            assert r.model and r.effort, p.name


def test_kind_inferred_from_allowed_paths(cfg):
    text = "# WO-999: x\nVendor: codex\n\n## Allowed paths\n- `docs/i18n/STRINGS.md`\n- `VENDOR_STATUS.md`\n"
    head, paths = route.parse_work_order(text)
    r = route.resolve(cfg, "codex", head=head, paths=paths)
    assert (r.kind, r.tier) == ("i18n", "light")


def test_sensitive_paths_escalate_and_add_security_review(cfg):
    r = route.resolve(cfg, "claude", kind="docs", paths=["src/freemyid/crypto.py"])
    assert r.tier == "deep" and "security-review" in r.skills
    assert any("crypto" in why for why in r.reasons)


def test_header_overrides_win(cfg):
    text = ("# WO-998: y\nKind: tests\nTier: max\nEffort: low\nSkills: dataviz, code-review\n\n"
            "## Allowed paths\n- `tests/codex/test_x.py`\n")
    head, paths = route.parse_work_order(text)
    r = route.resolve(cfg, "claude", head=head, paths=paths)
    assert r.tier == "max" and r.effort == "low"
    assert r.model == cfg["tiers"]["max"]["claude"]["model"]
    assert {"dataviz", "code-review"} <= set(r.skills)


def test_unknown_kind_or_tier_is_refused(cfg):
    with pytest.raises(ValueError):
        route.resolve(cfg, "codex", kind="nonsense")
    with pytest.raises(ValueError):
        route.resolve(cfg, "codex", head={"tier": "ultra"})


def test_args_output_is_plain_words_for_shell_splitting(cfg):
    for v in ("codex", "grok"):
        out = route.render(route.resolve(cfg, v, kind="security"), "args")
        assert re.fullmatch(r"[A-Za-z0-9._:= -]+", out), out
    assert route.render(route.resolve(cfg, "codex", kind="docs"), "args").startswith("-m ")


def test_unsafe_override_values_rejected(cfg):
    with pytest.raises(ValueError):
        route.resolve(cfg, "codex", head={"model": "gpt; rm -rf ~"})


def test_skills_only_for_claude(cfg):
    assert route.resolve(cfg, "codex", kind="security").skills == []
    assert route.resolve(cfg, "claude", kind="security").skills


def test_read_first_files_exist(cfg):
    missing = [f for k in cfg["kinds"].values() for f in k.get("read_first", []) if not (ROOT / f).exists()]
    assert not missing, missing


def test_cli_check_only_flags_known_pre_lane_work_orders(cfg):
    bad = route.check_work_orders(cfg, ROOT / "docs" / "vendor")
    names = {line.split(":", 1)[0] for line in bad}
    assert names <= PRE_LANE_WOS, sorted(names - PRE_LANE_WOS)
    assert all(": in-house only: refused for Vendor: " in line for line in bad), bad


# --- vendor lanes (CODEX-149 #4) ---

def test_check_fails_on_a_vendor_work_order_with_an_in_house_path(cfg, tmp_path):
    (tmp_path / "WO-990.md").write_text("# WO-990: ok\nVendor: codex\n\n## Allowed paths\n- `tests/codex/test_a.py`\n")
    assert route.check_work_orders(cfg, tmp_path) == []
    (tmp_path / "WO-991.md").write_text("# WO-991: bad\nVendor: codex\n\n## Allowed paths\n- `packaging/windows/x.iss`\n")
    bad = route.check_work_orders(cfg, tmp_path)
    assert len(bad) == 1 and bad[0].startswith("WO-991.md: in-house only") and "packaging/windows/x.iss" in bad[0]


@pytest.mark.parametrize("vendor,path", [
    ("codex", "tests/codex/test_matcher_more.py"), ("codex", "docs/i18n/GLOSSARY_ES.md"),
    ("codex", "brand/codex/chart.svg"), ("codex", "src/freemyid/engine/matcher.py"), ("codex", "src/freemyid/doctor.py"),
    ("grok", "src/freemyid/engine/mail.py"), ("grok", "src/freemyid/submitters/"),
    ("grok", "src/freemyid/scheduler/windows.py"), ("grok", "docs/user/index.md"), ("grok", "distro/"),
    ("codex", "tests/test_exact_file_only.py"), ("grok", "tests/test_mail_extra.py"),
])
def test_lane_paths_are_allowed(cfg, vendor, path):
    head, paths = _wo(vendor, path)
    assert route.resolve(cfg, vendor, head=head, paths=paths).model


@pytest.mark.parametrize("vendor,path,why", [
    ("codex", "src/freemyid/engine/mail.py", "OUTSIDE CODEX LANE"),        # a Grok-lane file
    ("codex", "src/freemyid/submitters/", "OUTSIDE CODEX LANE"),
    ("grok", "src/freemyid/engine/matcher.py", "OUTSIDE GROK LANE"),       # a Codex-lane file
    ("grok", "docs/i18n/STRINGS.md", "OUTSIDE GROK LANE"),
    ("codex", "src/freemyid/engine/", "IN-HOUSE ONLY"),                    # wider folder, holds engine/browser.py
    ("codex", "tests/codex/../test_x/", "OUTSIDE CODEX LANE"),
    ("codex", "tests/", "IN-HOUSE ONLY"),                                  # folder holding tests/conftest.py
    ("codex", "tests/*.py", "OUTSIDE CODEX LANE"),                         # tests only as exact files
    ("codex", "tests/conftest.py", "IN-HOUSE ONLY"),
    ("codex", "src/freemyid/crypto.py", "IN-HOUSE ONLY"),
    ("grok", "src/freemyid/engine/browser.py", "IN-HOUSE ONLY"),
    ("grok", "src/freemyid/wizard/views.py", "IN-HOUSE ONLY"),
    ("codex", "web/src/pages/index.astro", "IN-HOUSE ONLY"),
    ("codex", "brand/v3/logo.svg", "IN-HOUSE ONLY"),
    ("grok", ".github/workflows/build.yml", "IN-HOUSE ONLY"),
    ("grok", "tools/route.py", "IN-HOUSE ONLY"),
    ("grok", "pyproject.toml", "IN-HOUSE ONLY"),
    ("grok", ".grok/rules/vendor.md", "IN-HOUSE ONLY"),
    ("codex", "./src/freemyid/engine/../crypto.py", "IN-HOUSE ONLY"),      # normalised before matching
    ("codex", "src/", "IN-HOUSE ONLY"),                                    # folder holding in-house files
    ("codex", "../outside.txt", "IN-HOUSE ONLY"),
    ("copilot", "web/src/components/x.astro", "IN-HOUSE ONLY"),            # no lane: deny list still applies
    ("copilot", "src/freemyid/", "IN-HOUSE ONLY"),
])
def test_out_of_lane_or_in_house_paths_are_refused(cfg, vendor, path, why):
    head, paths = _wo(vendor, "VENDOR_STATUS.md", path)
    for v in route.VENDORS:   # refused before any model is chosen, whoever would run it
        with pytest.raises(route.InHouseOnlyError, match=why):
            route.resolve(cfg, v, head=head, paths=paths)


def test_deny_wins_over_a_lane(cfg):
    import copy
    bad = copy.deepcopy(cfg)
    bad["lanes"]["vendors"]["grok"].append("src/freemyid/crypto.py")
    with pytest.raises(ValueError, match="overlaps the in-house-only list"):
        route.validate_lanes(bad)
    assert route.lane_problems(bad, "grok", ["src/freemyid/crypto.py"]) == ["IN-HOUSE ONLY: src/freemyid/crypto.py"]


def test_lanes_config_fails_closed(cfg):
    import copy
    for mutate in (lambda c: c.pop("lanes"), lambda c: c["lanes"]["in_house_only"].update(prefixes=[]),
                   lambda c: c["lanes"]["vendors"]["codex"].append("docs/$(id)/")):
        bad = copy.deepcopy(cfg)
        mutate(bad)
        with pytest.raises(ValueError):
            route.validate_lanes(bad)


def test_in_house_work_orders_are_not_lane_checked(cfg):
    for vendor in ("claude", "in-house"):
        head, paths = _wo(vendor, "src/freemyid/crypto.py")
        assert route.resolve(cfg, "claude", head=head, paths=paths).tier == "deep"
    assert route.resolve(cfg, "claude", paths=["packaging/windows/freemyid.iss"]).kind == "wizard"


def test_cli_refuses_a_vendor_assignment(capsys):
    assert route.main(["--paths", "packaging/windows/x.iss", "--vendor", "codex"]) == 3
    assert "in-house only" in capsys.readouterr().err
    assert route.main(["--paths", "tests/codex/test_a.py", "--vendor", "codex", "--format", "args"]) == 0


def test_cli_lane_check_and_deny_list(capsys):
    assert route.main(["lane-check", "--lane", "codex", "--paths", "tests/codex/x.py", "brand/codex/a.svg"]) == 0
    assert route.main(["lane-check", "--lane", "codex", "--paths", "src/freemyid/engine/runner.py"]) == 1
    assert "OUTSIDE CODEX LANE: src/freemyid/engine/runner.py" in capsys.readouterr().out
    assert route.main(["lanes", "--deny"]) == 0
    deny = capsys.readouterr().out.split()
    assert {"web/", "packaging/", ".github/", "tools/", "pyproject.toml", "src/freemyid/crypto.py"} <= set(deny)


def test_shell_tooling_reads_the_one_lane_list():
    vendor_sh = (ROOT / "tools" / "vendor.sh").read_text(encoding="utf-8")
    copilot_sh = (ROOT / "tools" / "copilot.sh").read_text(encoding="utf-8")
    assert "DENY_PREFIXES=(" not in vendor_sh, "vendor.sh must not keep its own in-house-only list"
    assert vendor_sh.count("lane_check ") >= 2 and "route.py\" lane-check" in vendor_sh
    assert "route.py\" lanes --deny" in copilot_sh and "vendor.sh" not in copilot_sh.split("lanes --deny")[0][-300:]
    # start and checkin refuse an out-of-lane work order before the vendor runs; grok_wake refuses on exit 3
    assert vendor_sh.count('allowed_paths "$file" | lane_check "$VENDOR"') == 2
    grok_sh = (ROOT / "tools" / "grok_wake.sh").read_text(encoding="utf-8")
    assert '[ "$rc" = 3 ] && {' in grok_sh and "exit 5" in grok_sh
