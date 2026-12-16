#!/usr/bin/env bash
#
# Build every PDF for one CV profile and fail loudly if any of them is broken.
#
#   scripts/build.sh          -> profiles/base/content.json     -> output/base/
#   scripts/build.sh FE       -> profiles/FE/content.json  -> output/FE/
#   scripts/build.sh ACME   -> profiles/ACME/content.json -> output/ACME/
#   LANGS=en scripts/build.sh AI  -> only the English pair
#
# The folder carries which profile it is; the file names inside it follow
# pdf_stem in config.local.toml (PDF_STEM in src/config.py when it is absent).
#
# Everything happens in src/build.py - the mirror shape check, the photo, the
# four renders, and the verdict as an exit code. This only picks the
# interpreter and passes the tag along.
set -uo pipefail
# A CDPATH would let `cd` resolve a relative folder somewhere else - and echo it.
unset CDPATH

# A relative career folder means relative to here, before any cd below.
if [ -n "${CVGENERATE_HOME:-}" ]; then
    ABSOLUTE="$(cd "$CVGENERATE_HOME" 2>/dev/null && pwd)" || {
        echo "CVGENERATE_HOME is not a folder: $CVGENERATE_HOME" >&2; exit 2; }
    CVGENERATE_HOME="$ABSOLUTE"
    export CVGENERATE_HOME
fi

cd "$(dirname "$0")/.."

# The venv: CVGENERATE_VENV when set, else the data root's .venv (a plugin's
# user folder, CVGENERATE_HOME in src/config.py), else the code's own .venv.
VENV="${CVGENERATE_VENV:-}"
[ -z "$VENV" ] && [ -n "${CVGENERATE_HOME:-}" ] && [ -x "$CVGENERATE_HOME/.venv/bin/python" ] && VENV="$CVGENERATE_HOME/.venv"
VENV="${VENV:-.venv}"
PYTHON="python3"
[ -x "$VENV/bin/python" ] && PYTHON="$VENV/bin/python"

if ! "$PYTHON" -c "import fpdf, PIL" >/dev/null 2>&1; then
    echo "[BUILD] $PYTHON cannot import the generator's requirements. Run the" \
         "cvgenerate:initialize-generator skill, or in ${CVGENERATE_HOME:-$PWD}:" \
         "python3 -m venv .venv && .venv/bin/python -m pip install -r $PWD/requirements.txt" >&2
    exit 1
fi

# shellcheck disable=SC2086  # LANGS is a space-separated list on purpose
# Without LANGS, generatecv.py builds default_langs from config.local.toml
# (src/config.py:DEFAULT_LANGS when it is absent).
exec "$PYTHON" generatecv.py ${1:+"$1"} ${LANGS:+--lang $LANGS}
