#!/usr/bin/env bash
# Releases a version: checks, sets it in the manifests, commits, tags and, with --push, pushes.
# Usage: release.sh <x.y.z> [--push]
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
die() { echo "release: $1" >&2; exit 1; }

version="${1:-}"
push="${2:-}"
[[ "$version" =~ ^[0-9]+\.[0-9]+\.[0-9]+$ ]] || die "give a version, e.g. 0.1.0"
[[ -z "$push" || "$push" == --push ]] || die "unknown option $push"
[ "$(git branch --show-current)" = main ] || die "not on main"
[ -z "$(git status --porcelain)" ] || die "there are uncommitted changes"
git rev-parse -q --verify "refs/tags/v$version" >/dev/null && die "v$version is already tagged"

scripts/check.sh || die "a check failed"

python3 - "$version" <<'PY'
import json, pathlib, sys
for name in ('plugin.json', '.claude-plugin/plugin.json', '.antigravity-plugin/plugin.json'):
    path = pathlib.Path(name)
    data = json.loads(path.read_text())
    if data['version'] != sys.argv[1]:
        data['version'] = sys.argv[1]
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + '\n')
PY
if [ -n "$(git status --porcelain)" ]; then
  git commit -qam "chore: release v$version"
fi
git tag -a "v$version" -m "v$version"

if [ "$push" = --push ]; then
  git push --atomic origin main "v$version"
else
  echo "Tagged v$version. To publish: git push --atomic origin main v$version"
fi
