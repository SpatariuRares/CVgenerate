"""PostToolUse check: the golden rules, the moment a CV pair is edited.

`check_numbers.py` (golden rule 1 - every figure is in `brain/Metriche.md`) and
`check_shape.py` (the content JSON and its Italian mirror have not drifted) only
ran from `scripts/build.sh` or by hand through the `controlla-vault` skill. Both
are cheap - the whole repo audits in ~40 ms - and both catch mistakes that are
far more expensive once a PDF has been attached to an application:

  · an invented figure, or one inflated past what the vault's row grants
  · an entry present in the content file and absent from the mirror, which does
    not fall back to English: the Italian PDF rebuilds experiences and education
    from the mirror alone (see `src/mirror.py`), so that entry simply vanishes

Scoped to the pair that was just touched, so editing one candidacy never
reports another one's findings. Exits 2 with the output on stderr when a check
fails - the agent reads that and fixes it before building.

A missing mirror is not treated as a failure: writing the content file first and
the mirror second is the normal order of step 8 of `cv-da-annuncio`. It is
printed as a reminder instead, because forgetting the second half is the single
most common way this repo ships a stale Italian CV.
"""

import contextlib
import io
import json
import sys
from pathlib import Path

from context import tell_claude

CODE = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(CODE), str(CODE / "scripts")]


def numbers(content: Path) -> tuple[int, str]:
    import check_numbers
    out = io.StringIO()
    with contextlib.redirect_stdout(out):
        code = check_numbers.main([str(content)])
    return code, out.getvalue().strip()


def main() -> int:
    try:
        payload = json.load(sys.stdin)
        from src import mirror
        from src.profile import Profile
        from src.config import data_root
        root = data_root()
    except Exception:
        return 0

    raw = payload.get("tool_input", {}).get("file_path")
    if not raw:
        return 0

    profile = Profile.of_file(Path(raw), root)
    if profile is None or not profile.content.exists():
        return 0

    failures, notes = [], []

    code, out = numbers(profile.content)
    if code:
        failures.append(out)

    italian = profile.mirror("it")
    content = mirror.read(profile.content)
    for path in profile.mirrors():
        code, out = mirror.shape_report(content, mirror.read(path),
                                        str(profile.content.relative_to(root)),
                                        str(path.relative_to(root)))
        if code:
            failures.append(out)
        elif "\n" in out:   # values the mirror carries that no PDF shows
            notes.append(out)
    if not italian.exists():
        notes.append(
            f"[PAIR] {italian.relative_to(root)} does not exist yet. The two files move "
            "together: the mirror is a full copy of the CV in Italian, written from the "
            "vault, and the Italian PDF is built from it by index - an entry missing "
            "there vanishes rather than falling back to English.",
        )

    if failures:
        print("\n\n".join(notes + failures), file=sys.stderr)
        print(
            "\n[PAIR] Fix the vault first, then the JSON pair - and rebuild with "
            "`cvgen build`, because a JSON edited without a rebuild is a CV that "
            "says one thing and ships another.",
            file=sys.stderr,
        )
        return 2

    return tell_claude(notes)


if __name__ == "__main__":
    sys.exit(main())
