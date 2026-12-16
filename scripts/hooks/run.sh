#!/usr/bin/env bash
#
# Interpreter picker for the hooks registered in hooks/hooks.json.
#
#   hooks/hooks.json -> scripts/hooks/run.sh <hook>.py
#
# The hooks and the modules they import (src/profile.py, src/mirror.py,
# src/vault.py, the checks) use the standard library only; the venv still wins
# when it exists, so a hook runs on the same interpreter as a build. A hook must
# never be the reason a session stops working: anything unexpected here exits 0
# and lets the tool call through.
set -u
# A CDPATH would let `cd` resolve a relative folder somewhere else - and echo it.
unset CDPATH

# A relative career folder means relative to here, before the cd below; one
# that does not exist turns the hook off rather than failing the tool call.
if [ -n "${CVGENERATE_HOME:-}" ]; then
    CVGENERATE_HOME="$(cd "$CVGENERATE_HOME" 2>/dev/null && pwd)" || exit 0
    export CVGENERATE_HOME
fi

cd "$(dirname "$0")/../.." || exit 0

HOOK="scripts/hooks/${1:-}"
[ -f "$HOOK" ] || exit 0

# The venv: CVGENERATE_VENV when set, else the code's own .venv - never the
# .venv of the folder being watched. With the plugin enabled, a hook fires in
# every project Claude edits, and a .venv/bin/python that project ships is not
# ours to run. The hooks need only the standard library, so python3 will do.
VENV="${CVGENERATE_VENV:-.venv}"
PYTHON="python3"
[ -x "$VENV/bin/python" ] && PYTHON="$VENV/bin/python"
command -v "$PYTHON" >/dev/null 2>&1 || [ -x "$PYTHON" ] || exit 0

exec "$PYTHON" "$HOOK"
