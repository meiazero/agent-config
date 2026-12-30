#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

.githooks/pre-push  # lint and format
scripts/test-install.sh
scripts/check-readme .
if git rev-parse --quiet --verify origin/master > /dev/null; then
  scripts/check-msg --range origin/master..HEAD
fi
uv run --script scripts/check-docs.py
python3 -B skills/humanizer/scripts/validate-package.py

shopt -s nullglob
suites=(scripts/test_*.py skills/*/scripts/test_*.py)
((${#suites[@]})) || { echo "0 Python test files found" >&2; exit 1; }
for suite in "${suites[@]}"; do
  # A suite with inline dependency metadata needs uv to install them.
  if grep -q '^# /// script' "$suite"; then
    uv run --script "$suite"
  else
    python3 -B "$suite"
  fi
done

node --test \
  skills/security-audit/validate-findings.test.cjs \
  skills/security-audit/validate-coverage-ledger.test.cjs
