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

cd "$(dirname "$0")/.."

# A clone keeps its venv in .venv; a plugin keeps it outside its own cache and
# names it in CVGENERATE_VENV. The data root comes from CVGENERATE_HOME (src/config.py).
VENV="${CVGENERATE_VENV:-.venv}"
PYTHON="python3"
[ -x "$VENV/bin/python" ] && PYTHON="$VENV/bin/python"

# shellcheck disable=SC2086  # LANGS is a space-separated list on purpose
# Without LANGS, generatecv.py builds default_langs from config.local.toml
# (src/config.py:DEFAULT_LANGS when it is absent).
exec "$PYTHON" generatecv.py ${1:+"$1"} ${LANGS:+--lang $LANGS}
