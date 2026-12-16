"""How a PostToolUse hook speaks to Claude.

Claude Code never shows the model the plain stdout of a PostToolUse hook that
exits 0: a note meant for Claude goes out as `additionalContext`, next to the
tool result. A hook that exits 2 writes to stderr instead, which Claude reads.
Standard library only, like the hooks.
"""

import json
from typing import List


def tell_claude(notes: List[str]) -> int:
    """Print `notes` as PostToolUse context, nothing when there are none; exit 0."""
    if notes:
        print(json.dumps({"hookSpecificOutput": {
            "hookEventName": "PostToolUse",
            "additionalContext": "\n\n".join(notes),
        }}))
    return 0
