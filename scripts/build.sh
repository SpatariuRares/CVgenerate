#!/usr/bin/env bash
#
# Build every PDF for one CV profile and fail loudly if any of them is broken.
#
#   scripts/build.sh              -> assets/content.json     (no tag)
#   scripts/build.sh FE           -> assets/content_FE.json
#   LANGS="en it de" scripts/build.sh
#
# Why this exists rather than N calls to generatecv.py: the renderer reports a
# clipped CV with a print() and exits 0. "PDF Generated Successfully" is
# printed even when a bullet fell off the bottom of the page. Here a warning is
# an exit code.
set -uo pipefail

cd "$(dirname "$0")/.."

TAG="${1:-}"
SUFFIX="${TAG:+_$TAG}"
CONTENT="assets/content${SUFFIX}.json"
LANGS="${LANGS:-en}"
PYTHON="python3"
[ -x ".venv/bin/python" ] && PYTHON=".venv/bin/python"

fail() { echo "[BUILD] $1" >&2; exit 1; }

# --- preconditions -----------------------------------------------------------

[ -f "$CONTENT" ] || fail "$CONTENT does not exist. Copy assets/content_example.json to start."

# A language other than English is rendered from translations/, not translated
# on the fly: generatecv.py regenerates a missing mirror through Google
# Translate and then blocks on input() waiting for a human, which would hang
# this script. Check for the mirror up front instead.
for lang in $LANGS; do
  [ "$lang" = "en" ] && continue
  MIRROR="translations/translations${SUFFIX}_${lang}.json"
  [ -f "$MIRROR" ] || fail "$MIRROR does not exist. Generate and review it once with:
        $PYTHON generatecv.py --lang $lang --content $CONTENT"
  "$PYTHON" scripts/check_shape.py "$CONTENT" "$MIRROR" || exit 1
done

# A missing photo triggers an interactive prompt in the designed layout, which
# would hang here too. Without one, build the layout without a photo.
PHOTO_FLAG=""
if [ -z "$(find assets/photos -maxdepth 1 -type f \( -iname '*.jpg' -o -iname '*.jpeg' -o -iname '*.png' -o -iname '*.webp' \) 2>/dev/null)" ]; then
  echo "[BUILD] No photo in assets/photos/ - building without one."
  PHOTO_FLAG="--no-photo"
fi

# --- the PDFs ----------------------------------------------------------------

LOG="$(mktemp)"
trap 'rm -f "$LOG"' EXIT
STATUS=0

for lang in $LANGS; do
  for variant in "" "--ats"; do
    label="$lang${variant:+ ATS}"
    echo "[BUILD] $label"
    if ! "$PYTHON" generatecv.py --lang "$lang" --content "$CONTENT" $PHOTO_FLAG $variant >>"$LOG" 2>&1; then
      echo "[BUILD] generatecv.py failed for $label:" >&2
      tail -n 20 "$LOG" >&2
      exit 1
    fi
  done
done

# --- verdict -----------------------------------------------------------------

if grep -q "\[WARNING\]" "$LOG"; then
  echo "[BUILD] The layout overflowed - content was clipped without an error:" >&2
  grep "\[WARNING\]" "$LOG" | sort -u >&2
  echo "[BUILD] Cut before regenerating. Sidebar pills first, then the longest bullet." >&2
  STATUS=1
fi

# Informational: shrinking the photo is an accepted trade-off, not a failure.
grep -h "\[PHOTO\] Shrunk" "$LOG" | sort -u

# How much room is left before the next bullet breaks the page. Worth reading
# before adding anything, not only after something overflows.
grep -h "\[SPACE\]" "$LOG" | sort -u

if [ "$STATUS" -eq 0 ]; then
  echo "[BUILD] OK - profile '${TAG:-base}' built for [$LANGS] in output/${TAG:-base}/, no warnings."
fi
exit "$STATUS"
