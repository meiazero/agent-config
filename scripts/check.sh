#!/usr/bin/env bash
set -euo pipefail

ROOT=$(cd "$(dirname "$0")/.." && pwd)
cd "$ROOT"

scripts/test-install.sh
uv run --script scripts/check-docs.py
python3 -B skills/babysit-pr/scripts/test_pr_wait.py
python3 -B skills/commit/scripts/test_check_msg.py
python3 -B skills/file-pr/scripts/test_check_pr.py
python3 -B skills/humanizer/scripts/test_tells.py
python3 -B skills/humanizer/scripts/validate-package.py
uv run --script skills/orx-figures/scripts/test_figstyle.py
python3 -B skills/orx-figures/scripts/test_diagrams.py
python3 -B skills/scientific-writing/scripts/test_bib_lint.py
python3 -B skills/scientific-writing/scripts/test_verify_citations.py
node --test \
  skills/security-audit/validate-findings.test.cjs \
  skills/security-audit/validate-coverage-ledger.test.cjs
