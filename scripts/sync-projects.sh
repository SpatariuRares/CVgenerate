#!/usr/bin/env bash
# Unattended run of the sync-projects skill. Meant to be launched once a
# month by a scheduler you set up yourself, for example a crontab line:
#
#   0 9 1 * *  GITHUB_USER=<github-user> /path/to/CVgenerate/scripts/sync-projects.sh
#
# or a launchd agent on macOS running the same command. With the plugin, the
# career folder is named and the script is the plugin's copy:
#
#   0 9 1 * *  GITHUB_USER=<github-user> CVGENERATE_HOME=/path/to/career \
#              /path/to/plugin/scripts/sync-projects.sh
#
# GITHUB_USER is the account whose repositories back the Projects/ notes.
# Edits land uncommitted in brain/; the report goes to a log file (and to a
# desktop notification when osascript or notify-send is available).
set -u
# A CDPATH would let `cd` resolve a relative folder somewhere else - and echo it.
unset CDPATH

if [ -z "${GITHUB_USER:-}" ]; then
  echo "sync-projects: set GITHUB_USER to the GitHub account that owns the repos" >&2
  exit 2
fi

# The career folder: CVGENERATE_HOME (set by `cvgen`), else the clone itself.
# A clone is also the plugin, loaded in place: an installed plugin is not.
CODE="$(cd "$(dirname "$0")/.." && pwd)"
PLUGIN=()
if [ -n "${CVGENERATE_HOME:-}" ]; then
  cd "$CVGENERATE_HOME" || exit 1
  export CVGENERATE_HOME="$PWD"  # absolute: the session's cvgen runs from here
else
  cd "$CODE" || exit 1
  PLUGIN=(--plugin-dir "$CODE")
fi
LOG_DIR="${SYNC_PROJECTS_LOGS:-$HOME/.local/state/sync-projects}"
mkdir -p "$LOG_DIR"
WORKDIR=$(mktemp -d "${TMPDIR:-/tmp}/sync-projects.XXXXXX")
LOG="$LOG_DIR/$(date +%Y-%m-%d).md"

claude -p "/cvgenerate:sync-projects WORKDIR=$WORKDIR GITHUB_USER=$GITHUB_USER" \
  ${PLUGIN[@]+"${PLUGIN[@]}"} \
  --permission-mode acceptEdits \
  --allowedTools "Read" "Grep" "Glob" "Edit" "Write" "Agent" \
    "Bash(gh:*)" "Bash(git:*)" "Bash(cvgen:*)" "Bash(python3:*)" "Bash(ls:*)" "Bash(find:*)" \
    "Bash(grep:*)" "Bash(cat:*)" "Bash(head:*)" "Bash(wc:*)" "Bash(date:*)" \
  > "$LOG" 2>&1
STATUS=$?

rm -rf "$WORKDIR"
if [ $STATUS -eq 0 ]; then MSG="Done: report in $LOG, review the edits with git diff"
else MSG="Error ($STATUS): see $LOG"; fi
if command -v osascript >/dev/null 2>&1; then
  osascript -e "display notification \"$MSG\" with title \"sync-projects\""
elif command -v notify-send >/dev/null 2>&1; then
  notify-send "sync-projects" "$MSG"
else
  echo "$MSG"
fi
exit $STATUS
