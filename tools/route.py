#!/usr/bin/env python3
"""Pick the model, reasoning effort, skills and read-first files for a work order.

Config: tools/agent_routing.yaml. Guide: docs/AGENT_ROUTING.md.

    tools/route.py WO-225                      # human summary for every vendor
    tools/route.py WO-225 --vendor codex --format args    # -> -m gpt-6.1-sol -c model_reasoning_effort=low
    tools/route.py WO-225 --vendor grok --format args     # -> -m grok-4.7-build-fast --effort low
    tools/route.py WO-225 --vendor claude --format json   # -> Agent tool model/effort/skills/agent
    tools/route.py WO-225 --vendor claude --format prompt # -> block to paste at the top of an agent prompt
    tools/route.py --kind security --vendor claude        # no work order: route a kind of work directly
    tools/route.py --paths src/freemyid/crypto.py --kind engine
    tools/route.py check                       # every docs/vendor/WO-*.md resolves and stays in its lane (CI-safe)
    tools/route.py lane-check --lane codex < paths    # paths outside the codex lane or in-house only -> exit 1
    tools/route.py lanes --deny                # the in-house-only prefixes, one per line (tools/copilot.sh)
    tools/route.py table                       # the kind x vendor matrix

Vendor lanes (CODEX-149 #4): `lanes:` in tools/agent_routing.yaml is the one list of what each vendor may be given.
A work order with a non-in-house Vendor: line is refused ("in-house only") before any model is chosen when one of
its allowed paths is in-house only (deny wins) or outside that vendor's lane.

A work order can override the defaults with header lines (before the first "## " heading):
    Kind: tests          Tier: deep          Model: opus          Effort: high          Skills: code-review, dataviz
"""
from __future__ import annotations

import argparse
import json
import posixpath
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "tools" / "agent_routing.yaml"
VENDORS = ("claude", "codex", "grok")
TIER_ORDER = ("light", "standard", "deep", "max")
IN_HOUSE = ("", "claude", "in-house", "inhouse")   # Vendor: values that are not an outside lane
SAFE_PATH = re.compile(r"[A-Za-z0-9._/-]+")
HEADER = re.compile(r"^(Kind|Tier|Model|Effort|Skills|Vendor):\s*(.+?)\s*$", re.IGNORECASE)


class InHouseOnlyError(ValueError):
    """A vendor work order lists a path that is in-house only or outside that vendor's lane."""


@dataclass
class Route:
    vendor: str
    kind: str
    tier: str
    model: str
    effort: str
    skills: list[str] = field(default_factory=list)
    agent: str = ""
    read_first: list[str] = field(default_factory=list)
    reasons: list[str] = field(default_factory=list)


def load_config(path: Path = CONFIG) -> dict[str, Any]:
    cfg = yaml.safe_load(path.read_text(encoding="utf-8"))
    validate(cfg)
    return cfg


def validate(cfg: dict[str, Any]) -> None:
    tiers, kinds = cfg.get("tiers", {}), cfg.get("kinds", {})
    for t in TIER_ORDER:
        if t not in tiers:
            raise ValueError(f"tier {t!r} missing")
        for v in VENDORS:
            spec = tiers[t].get(v) or {}
            if not spec.get("model") or not spec.get("effort"):
                raise ValueError(f"tier {t!r} has no model/effort for {v}")
    for k, spec in kinds.items():
        if spec.get("tier") not in TIER_ORDER:
            raise ValueError(f"kind {k!r} has unknown tier {spec.get('tier')!r}")
    for rule in cfg.get("infer_kind", []):
        if rule["kind"] not in kinds:
            raise ValueError(f"infer_kind points at unknown kind {rule['kind']!r}")
    for rule in cfg.get("escalate", []):
        if rule.get("tier", "light") not in TIER_ORDER:
            raise ValueError(f"escalate rule {rule['prefix']!r} has unknown tier")
    validate_lanes(cfg)


def validate_lanes(cfg: dict[str, Any]) -> None:
    """Fail closed: the lanes must exist, be plain paths, and no lane may reach into the in-house-only list."""
    lanes = cfg.get("lanes") or {}
    deny = (lanes.get("in_house_only") or {}).get("prefixes") or []
    vendors = lanes.get("vendors") or {}
    if not deny or not vendors:
        raise ValueError("lanes: missing or empty in_house_only.prefixes / vendors (the vendor guard needs both)")
    entries = list(deny) + list(lanes["in_house_only"].get("except") or [])
    entries.append(lanes.get("exact_test_files_under") or "")
    for v, lane in vendors.items():
        if v in IN_HOUSE or not re.fullmatch(r"[a-z]+", v) or not lane:
            raise ValueError(f"lanes: bad vendor entry {v!r}")
        entries += lane
        bad = lane_problems(cfg, v, lane)
        if bad:
            raise ValueError(f"lanes: {v} lane overlaps the in-house-only list: {bad}")
    for e in entries:
        if not isinstance(e, str) or not SAFE_PATH.fullmatch(e) or ".." in e or e.startswith("/"):
            raise ValueError(f"lanes: unsafe path entry {e!r}")


def _under(path: str, prefix: str) -> bool:
    return path.startswith(prefix) or (prefix.endswith("/") and path == prefix[:-1])


def lane_problems(cfg: dict[str, Any], vendor: str, paths: list[str]) -> list[str]:
    """Problems with giving `vendor` these work-order paths; [] for in-house work or when all are in its lane."""
    vendor = vendor.strip().lower()
    if vendor in IN_HOUSE:
        return []
    lanes = cfg["lanes"]
    deny = lanes["in_house_only"]["prefixes"]
    keep = lanes["in_house_only"].get("except") or []
    lane = lanes["vendors"].get(vendor)   # None: no lane of its own, so only the in-house-only list applies
    tests_root = lanes.get("exact_test_files_under") or ""
    out: list[str] = []
    for raw in paths:
        raw = raw.strip()
        if not raw or raw == "VENDOR_STATUS.md":
            continue
        is_dir = raw.endswith(("/", "/."))
        p = posixpath.normpath(raw.replace("\\", "/")).lstrip("/")
        p = "" if p == "." else p
        if not p or p == ".." or p.startswith("../"):
            out.append(f"IN-HOUSE ONLY: {raw} (not a path inside the repository)")
            continue
        kept = any(_under(p, k) for k in keep)
        # a folder entry that contains an in-house-only path counts as that path (e.g. "src/" holds crypto.py)
        if not kept and (any(_under(p, d) for d in deny) or (is_dir and any(d.startswith(p + "/") for d in deny))):
            out.append(f"IN-HOUSE ONLY: {raw}")
            continue
        if lane is None:
            continue
        ok = any((p.startswith(e) or p + "/" == e) if e.endswith("/") else (p == e and not is_dir) for e in lane)
        if not ok and tests_root and p.startswith(tests_root) and not is_dir and not re.search(r"[*?\[]", p):
            ok = True   # a test file named exactly in the work order
        if not ok:
            out.append(f"OUTSIDE {vendor.upper()} LANE: {raw}")
    return out


def deny_prefixes(cfg: dict[str, Any]) -> list[str]:
    return list(cfg["lanes"]["in_house_only"]["prefixes"])


def parse_work_order(text: str) -> tuple[dict[str, str], list[str]]:
    """Header overrides (lines before the first '## ') and the '## Allowed paths' list."""
    head: dict[str, str] = {}
    for line in text.splitlines():
        if line.startswith("## "):
            break
        m = HEADER.match(line.strip())
        if m:
            head[m.group(1).lower()] = m.group(2)
    paths: list[str] = []
    in_allowed = False
    for line in text.splitlines():
        if line.startswith("## "):
            in_allowed = line.strip().lower().startswith("## allowed paths")
            continue
        if in_allowed:
            m = re.match(r"^[-*]\s*`?([^`\s]+)`?", line.strip())
            if m:
                paths.append(m.group(1))
    return head, paths


def _max_tier(a: str, b: str) -> str:
    return a if TIER_ORDER.index(a) >= TIER_ORDER.index(b) else b


def resolve(cfg: dict[str, Any], vendor: str, *, kind: str | None = None, paths: list[str] | None = None,
            head: dict[str, str] | None = None, assignee: str | None = None) -> Route:
    """Route the work. `assignee` (default: the work order's Vendor: line) is who will do it: an outside vendor
    is refused with InHouseOnlyError before any model is chosen when the paths leave its lane."""
    if vendor not in VENDORS:
        raise ValueError(f"unknown vendor {vendor!r} (use {', '.join(VENDORS)})")
    head, paths = head or {}, [p for p in (paths or []) if p != "VENDOR_STATUS.md"]
    who = (assignee or head.get("vendor") or "").strip().lower()
    problems = lane_problems(cfg, who, paths)
    if problems:
        raise InHouseOnlyError(f"in-house only: refused for Vendor: {who}: " + "; ".join(problems))
    reasons: list[str] = []
    kind = (head.get("kind") or kind or "").strip().lower() or None
    if kind:
        reasons.append(f"kind {kind} (stated)")
    else:
        for rule in cfg.get("infer_kind", []):
            if any(p.startswith(rule["prefix"]) for p in paths):
                kind = rule["kind"]
                reasons.append(f"kind {kind} (inferred from {rule['prefix']})")
                break
    if not kind:
        kind = "docs"
        reasons.append("kind docs (default: nothing stated or inferable)")
    if kind not in cfg["kinds"]:
        raise ValueError(f"unknown kind {kind!r} (known: {', '.join(sorted(cfg['kinds']))})")
    kspec = cfg["kinds"][kind]
    tier = kspec["tier"]
    skills = list(kspec.get("skills", []))
    for rule in cfg.get("escalate", []):
        if any(p.startswith(rule["prefix"]) for p in paths):
            new = _max_tier(tier, rule.get("tier", tier))
            if new != tier:
                reasons.append(f"tier {tier} -> {new} (touches {rule['prefix']})")
            tier = new
            skills += [s for s in rule.get("skills", []) if s not in skills]
    if head.get("tier"):
        t = head["tier"].strip().lower()
        if t not in TIER_ORDER:
            raise ValueError(f"unknown tier {t!r}")
        reasons.append(f"tier {t} (work order override)")
        tier = t
    spec = cfg["tiers"][tier][vendor]
    model, effort = spec["model"], spec["effort"]
    if head.get("model"):
        model = head["model"].strip()
        reasons.append("model (work order override)")
    if head.get("effort"):
        effort = head["effort"].strip().lower()
        reasons.append("effort (work order override)")
    if head.get("skills"):
        skills += [s.strip() for s in head["skills"].split(",") if s.strip() and s.strip() not in skills]
    for word in (model, effort):
        if not re.fullmatch(r"[A-Za-z0-9._:-]+", word):
            raise ValueError(f"unsafe model/effort value {word!r}")
    return Route(vendor=vendor, kind=kind, tier=tier, model=model, effort=effort,
                 skills=skills if vendor == "claude" else [], agent=kspec.get("agent", ""),
                 read_first=list(kspec.get("read_first", [])), reasons=reasons)


def check_work_orders(cfg: dict[str, Any], directory: Path) -> list[str]:
    """One line per work order that does not resolve or leaves its vendor's lane; [] when all are fine."""
    bad: list[str] = []
    for p in sorted(directory.glob("WO-*.md")):
        try:
            head, paths = parse_work_order(p.read_text(encoding="utf-8"))
            for v in VENDORS:
                resolve(cfg, v, head=head, paths=paths)
        except (ValueError, KeyError) as exc:
            bad.append(f"{p.name}: {exc}")
    return bad


def work_order_path(wo: str) -> Path:
    name = wo if wo.endswith(".md") else f"{wo.upper()}.md"
    p = Path(name) if "/" in name else ROOT / "docs" / "vendor" / name
    if not p.is_file():
        raise FileNotFoundError(f"no work order file {p}")
    return p


def render(r: Route, fmt: str) -> str:
    if fmt == "json":
        return json.dumps(asdict(r), indent=2)
    if fmt == "args":
        if r.vendor == "codex":
            return f"-m {r.model} -c model_reasoning_effort={r.effort}"   # plain words: safe to word-split
        if r.vendor == "grok":
            return f"-m {r.model} --effort {r.effort}"
        return f"model={r.model} effort={r.effort}"   # Claude: Agent tool parameters
    if fmt == "prompt":
        lines = [f"Routing ({r.kind}, tier {r.tier}): you run on {r.model} at {r.effort} effort."]
        if r.read_first:
            lines.append("Read these first and only open other files when you need them: "
                         + ", ".join(r.read_first) + ".")
        if r.skills:
            lines.append("Load these skills before starting: " + ", ".join(r.skills) + ".")
        lines.append("Keep reports short: results, file:line, exact test counts. No restating the task.")
        return "\n".join(lines)
    extra = f" skills={','.join(r.skills)}" if r.skills else ""
    return (f"{r.vendor:7} {r.model} / {r.effort}  (kind {r.kind}, tier {r.tier}, agent {r.agent or '-'}){extra}\n"
            f"        why: {'; '.join(r.reasons)}")


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", nargs="?", help="WO-NNN, a work-order path, 'check', 'table', 'lanes' or 'lane-check'")
    ap.add_argument("--vendor", choices=VENDORS)
    ap.add_argument("--kind")
    ap.add_argument("--paths", nargs="*", default=[])
    ap.add_argument("--format", choices=("text", "json", "args", "prompt"), default="text")
    ap.add_argument("--config", type=Path, default=CONFIG)
    ap.add_argument("--lane", help="lane-check: the vendor whose lane applies (codex, grok, copilot, agy, ...)")
    ap.add_argument("--deny", action="store_true", help="lanes: print the in-house-only prefixes")
    a = ap.parse_args(argv)
    cfg = load_config(a.config)

    if a.target == "table":
        print(f"{'kind':13} {'tier':9} " + "  ".join(f"{v:28}" for v in VENDORS))
        for k in sorted(cfg["kinds"]):
            row = [resolve(cfg, v, kind=k) for v in VENDORS]
            print(f"{k:13} {row[0].tier:9} " + "  ".join(f"{r.model + ' / ' + r.effort:28}" for r in row))
        return 0
    if a.target == "check":
        bad = check_work_orders(cfg, ROOT / "docs" / "vendor")
        for line in bad:
            print(line)
        print("route check: OK" if not bad else f"route check: {len(bad)} work order(s) fail")
        return 1 if bad else 0
    if a.target == "lanes":
        if not a.deny:
            ap.error("lanes needs --deny")
        print("\n".join(deny_prefixes(cfg)))
        return 0
    if a.target == "lane-check":
        if not a.lane or not re.fullmatch(r"[a-z-]+", a.lane):
            ap.error("lane-check needs --lane <vendor>")
        problems = lane_problems(cfg, a.lane, list(a.paths) or sys.stdin.read().splitlines())
        for line in problems:
            print(line)
        return 1 if problems else 0

    head: dict[str, str] = {}
    paths = list(a.paths)
    if a.target:
        head, wo_paths = parse_work_order(work_order_path(a.target).read_text(encoding="utf-8"))
        paths += wo_paths
    elif not a.kind and not paths:
        ap.error("give a work order, --kind or --paths")
    vendors = [a.vendor] if a.vendor else ([head["vendor"].strip().lower()] if head.get("vendor", "").strip().lower()
                                          in VENDORS else list(VENDORS))
    assignee = head.get("vendor", "").strip().lower() or (a.vendor or "")
    try:
        for v in vendors:
            print(render(resolve(cfg, v, kind=a.kind, paths=paths, head=head, assignee=assignee), a.format))
    except InHouseOnlyError as exc:
        print(f"route: {exc}", file=sys.stderr)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
