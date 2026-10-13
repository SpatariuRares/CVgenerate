"""Build the PDFs of one profile, and fail loudly if any of them is broken.

    build(Profile("ACME"))                       # the four PDFs
    build(Profile("AI"), langs=("en",))            # only the English pair
    build(Profile("FE"), langs=("it",), ats=(True,))  # one variant

In order: the content file and every mirror needed exist, each mirror has the
shape of its content file, a photo exists if the designed layout is built, then
each PDF is rendered and written. Returns the exit code: 1 when a precondition
fails or any render clipped its content, 0 otherwise. The room left in each
column is printed either way, because knowing there are 2 mm left is what tells
you a bullet cannot be added, before you add it.
"""

import sys
from typing import Iterable, Optional

from . import mirror
from .config import (DEFAULT_LANGS, MISSING_CONTENT_HINT, MISSING_MIRROR_HINT,
                     PHOTO_REQUIRED)
from .photo import missing_photo_message, resolve_photo_path
from .profile import Profile
from .render import render

LANGS = DEFAULT_LANGS
VARIANTS = (False, True)   # designed, then ATS


def _rel(profile: Profile, path) -> str:
    try:
        return str(path.relative_to(profile.root))
    except ValueError:
        return str(path)


def check_mirrors(profile: Profile, langs: Iterable[str]) -> int:
    """The shape check for every mirror `langs` needs. Prints its verdict."""
    content = mirror.read(profile.content)
    for lang in langs:
        if lang == "en":
            continue
        path = profile.mirror(lang)
        if not path.exists():
            print(f"[BUILD] {_rel(profile, path)} does not exist. "
                  + MISSING_MIRROR_HINT.format(tag=profile.tag, lang=lang).replace("  ", " "), file=sys.stderr)
            return 1
        code, report = mirror.shape_report(content, mirror.read(path),
                                           _rel(profile, profile.content), _rel(profile, path))
        print(report)
        if code:
            return code
    return 0


def build(profile: Profile, langs: Iterable[str] = LANGS, ats: Iterable[bool] = VARIANTS,
          photo: Optional[str] = None, no_photo: bool = False) -> int:
    langs, ats = tuple(langs), tuple(ats)

    if not profile.content.exists():
        print(f"[BUILD] {_rel(profile, profile.content)} does not exist. "
              + MISSING_CONTENT_HINT.format(tag=profile.tag, lang="").replace("  ", " "), file=sys.stderr)
        return 1
    if check_mirrors(profile, langs):
        return 1

    photo_path = None
    if False in ats and not no_photo:
        configured = photo or mirror.read(profile.content).get("photo", "")
        photo_path = resolve_photo_path(configured)
        if not photo_path and PHOTO_REQUIRED:
            print(missing_photo_message(configured), file=sys.stderr)
            return 1
        if not photo_path:
            print("[BUILD] No photo in assets/photos/ - building without one.")

    warnings, notes = [], []
    for lang in langs:
        cv = mirror.load(profile, lang)
        for variant in ats:
            print(f"[BUILD] {lang}{' ATS' if variant else ''}")
            pdf, fit = render(cv, ats=variant, photo=photo_path, source_file=profile.content)
            target = profile.pdf(lang, variant, cv.name)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(pdf)
            warnings += fit.warnings
            notes += fit.notes

    status = 0
    if warnings:
        print("[BUILD] The layout overflowed - content was clipped without an error:", file=sys.stderr)
        for line in sorted(set(warnings)):
            print(line, file=sys.stderr)
        print("[BUILD] Cut before regenerating. Sidebar pills first, then the bullet covering "
              "the fewest keywords.", file=sys.stderr)
        status = 1

    # Informational: shrinking the photo is an accepted trade-off, not a failure.
    for prefix in ("[PHOTO]", "[SPACE]"):
        for line in sorted({n for n in notes if n.startswith(prefix)}):
            print(line)

    if not status:
        print(f"[BUILD] OK - [{' '.join(langs)}] built in {_rel(profile, profile.output_dir)}/, "
              "no warnings.")
    return status
