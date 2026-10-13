"""Structural check between a content JSON and its Italian mirror.

`translations/translations_<TAG>_it.json` is not a string cache: it is a full
copy of the CV in Italian. Nothing in the pipeline notices when the two drift
apart, so editing the content file alone produces a stale Italian PDF with no
error.

Worse than stale: `work_experience` and `education` are rebuilt *entirely from
the mirror*, and `personal_projects` matched by index. An entry present in the
content file but absent from the mirror does not fall back to English - it
disappears from the Italian PDF. Which field is applied how is declared once,
in `src/mirror.py`; this is the command-line face of `mirror.shape_report`.

Wording is not compared, only shape - this catches a bullet added, removed or
split, not one reworded. Values the mirror carries for a field that is never
mirrored (a project title, a skill list) are reported, not failed: no PDF shows
them, so editing them there changes nothing.
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src import mirror  # noqa: E402


def main(content_file, mirror_file):
    code, report = mirror.shape_report(mirror.read(content_file), mirror.read(mirror_file),
                                       content_file, mirror_file)
    print(report)
    return code


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("usage: check_shape.py <content.json> <translation_it.json>", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2]))
