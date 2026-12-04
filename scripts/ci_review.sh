#!/usr/bin/env bash
# Read-only Codex review of a diff (Lab 6, Track C).
# Usage: bash scripts/ci_review.sh [base-ref]
set -euo pipefail
cd "$(dirname "$0")/.."

BASE="${1:-HEAD~1}"
PROMPT="Review the changes between ${BASE} and HEAD in this repository. Follow AGENTS.md.
Report only concrete problems: bugs, SQL built from strings, missing tests, layering violations.
For each, give file, line and a suggested fix. If there are none, say so. Do not modify any files."

codex exec --sandbox read-only "$PROMPT"
