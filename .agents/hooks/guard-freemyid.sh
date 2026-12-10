#!/usr/bin/env python3
"""Antigravity PreToolUse safety hook for Free My ID (mirrors .claude/settings.json deny rules)."""
import json
import os
import re
import sys

SECRET_PATH_RE = re.compile(
    r"(^|/)(?:\.env(?:\.(?!example$|sample$|template$)[^/]+)?$|.*\.pem$|.*\.key$|\.config/freemyid/|\.ssh/)",
    re.IGNORECASE,
)

DENY_CMD_PATTERNS = [
    (re.compile(r"(?:^|[;&|]\s*)(?:sudo|su)\b"), "privilege escalation (sudo/su)"),
    (re.compile(r"\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+(?:/|~|\$HOME|\.\.|\.(?:\s|$)|\.git)"), "destructive rm -rf"),
    (re.compile(r"\bgit\s+push\b[^\n]*(?:--force|-f|--force-with-lease|--delete|--mirror)"), "destructive git push"),
    (re.compile(r"\bgit\s+(?:filter-repo|filter-branch|reset\s+--hard\s+origin|clean\s+-fdx)\b"), "destructive git history/working-tree rewrite"),
    (re.compile(r"\bgh\s+(?:repo\s+(?:delete|archive)|release\s+delete|secret\b|api\s+(?:-X|--method)\s+DELETE)"), "destructive GitHub CLI operation"),
    (re.compile(r"\b(?:curl|wget)\b[^\n]*\|\s*(?:ba)?sh\b"), "pipe-to-shell execution"),
    (re.compile(r"\b(?:dd\s+if=|mkfs|chmod\s+-R\s+777|chown\s+-R|secret-tool\s+clear|crontab\s+-r)\b"), "dangerous system command"),
    (re.compile(r"\.config/freemyid|\.ssh/"), "access to protected local user secrets"),
]


def emit(decision: str, reason: str | None = None) -> None:
    out: dict[str, str] = {"decision": decision}
    if reason:
        out["reason"] = reason
    sys.stdout.write(json.dumps(out) + "\n")


def main() -> int:
    try:
        data = json.load(sys.stdin)
    except (ValueError, OSError):
        emit("allow")
        return 0

    tc = data.get("toolCall") or {}
    name = str(tc.get("name") or "")
    args = tc.get("args") or {}

    if name in ("write_file", "edit_file", "read_file"):
        path = str(args.get("Path") or args.get("path") or "")
        if path and SECRET_PATH_RE.search(path):
            emit("deny", f"Blocked access to protected path: {os.path.basename(path)}")
            return 0

    if name == "run_command":
        cmd = str(args.get("CommandLine") or args.get("command") or "")
        for rx, label in DENY_CMD_PATTERNS:
            if rx.search(cmd):
                emit("deny", f"Blocked {label} (Free My ID safety policy).")
                return 0

    emit("allow")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
