#!/usr/bin/env bash
#
# Interpreter picker for the hooks registered in .claude/settings.json.
#
#   .claude/settings.json -> scripts/hooks/run.sh <hook>.py
#
# The hooks and the modules they import (src/profile.py, src/mirror.py,
# src/vault.py, the checks) use the standard library only; the venv still wins
# when it exists, so a hook runs on the same interpreter as a build. A hook must
# never be the reason a session stops working: anything unexpected here exits 0
# and lets the tool call through.
set -u

cd "$(dirname "$0")/../.." || exit 0

HOOK="scripts/hooks/${1:-}"
[ -f "$HOOK" ] || exit 0

# A clone keeps its venv in .venv; a plugin keeps it outside its own cache and
# names it in CVGENERATE_VENV. The data root comes from CVGENERATE_HOME (src/config.py).
VENV="${CVGENERATE_VENV:-.venv}"
PYTHON="python3"
[ -x "$VENV/bin/python" ] && PYTHON="$VENV/bin/python"
command -v "$PYTHON" >/dev/null 2>&1 || [ -x "$PYTHON" ] || exit 0

exec "$PYTHON" "$HOOK"
