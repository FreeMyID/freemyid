#!/usr/bin/env bash
# Owner runs this once: installs the Free My ID git hooks into the shared hooks dir,
# which covers the main checkout and every worktree.
set -euo pipefail
cd "$(dirname "$0")/../.."
d="$(git rev-parse --git-common-dir)/hooks"
mkdir -p "$d"
command cp -f tools/git-hooks/pre-push "$d/pre-push"
chmod 0755 "$d/pre-push"
echo "installed $d/pre-push"
