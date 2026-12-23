#!/usr/bin/env bash
# Every check that needs no model: run before a commit, by CI and by a release.
set -uo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
failed=0
run() { echo "== $1"; shift; "$@" || failed=1; }
run "bundled references" python3 scripts/sync_skills.py --check
run "rules" python3 scripts/lint_rules.py
run "tests" python3 -m unittest discover -s scripts -p 'test_*.py'
if command -v claude >/dev/null; then
  run "claude plugin" claude plugin validate .
else
  echo "== claude plugin: skipped, claude is not installed"
fi
exit $failed
