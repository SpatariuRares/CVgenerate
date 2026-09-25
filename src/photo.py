"""Profile photo resolution.

The photo is optional: if none is found the user is asked whether to continue
without it, and is told exactly which folder to drop the file into.
"""

import os
import sys
from typing import Optional, Tuple

from .config import PHOTO_DIR, PHOTO_DEFAULT_NAME, PHOTO_EXTENSIONS, PROJECT_ROOT


def _expected_paths() -> list:
    """Candidate paths scanned when no explicit photo is configured."""
    return [
        os.path.join(PHOTO_DIR, PHOTO_DEFAULT_NAME + ext)
        for ext in PHOTO_EXTENSIONS
    ]


def _autodetect() -> Optional[str]:
    # 1. Conventional name: assets/photos/photo.<ext>
    for candidate in _expected_paths():
        if os.path.isfile(candidate):
            return candidate

    # 2. Any other supported image dropped in the folder
    if os.path.isdir(PHOTO_DIR):
        for entry in sorted(os.listdir(PHOTO_DIR)):
            if entry.lower().endswith(PHOTO_EXTENSIONS):
                return os.path.join(PHOTO_DIR, entry)
    return None


def _print_instructions(configured: str = "") -> None:
    rel_dir = os.path.relpath(PHOTO_DIR, PROJECT_ROOT)
    print("\n[PHOTO] No profile photo found.")
    if configured:
        print(f"        The 'photo' field in content.json points to a missing file:")
        print(f"          {configured}")
    print(f"        Drop your picture into this folder:")
    print(f"          {rel_dir}{os.sep}   ({PHOTO_DIR})")
    print(f"        Expected file name: {PHOTO_DEFAULT_NAME}.jpg")
    print(f"        Accepted extensions: {', '.join(PHOTO_EXTENSIONS)}")
    print(f"        Any other name works too - it is picked up automatically.")
    print(f"        To use a custom path, set \"photo\": \"assets/photos/my.png\" in assets/content.json.")
    print(f"        Tip: a square image with the face in the upper third crops best.")


def resolve_photo_path(configured: str = "", interactive: bool = True) -> Optional[str]:
    """Return a usable photo path, or None to render the CV without a photo.

    `configured` is the optional `photo` value from content.json. When nothing
    is found, the user is told where to place the file and asked whether to
    continue without it.
    """
    if configured:
        path = configured if os.path.isabs(configured) else os.path.join(PROJECT_ROOT, configured)
        if os.path.isfile(path):
            return path
    else:
        path = ""
        found = _autodetect()
        if found:
            return found

    # Never block on input() when there is no terminal attached (CI, pipes).
    interactive = interactive and sys.stdin is not None and sys.stdin.isatty()

    while True:
        _print_instructions(configured)
        if not interactive:
            print("        Continuing without a photo.\n")
            return None

        answer = input("Add the file now and press ENTER to retry, or type 'n' to "
                       "generate the CV without a photo: ").strip().lower()
        if answer in ('n', 'no'):
            print("        Generating without a photo.\n")
            return None

        if configured and os.path.isfile(path):
            return path
        found = _autodetect()
        if found:
            print(f"        Using: {found}\n")
            return found


def cover_fit_box(img_width: int, img_height: int,
                  x: float, y: float, size: float,
                  focus_y: float = 0.35) -> Tuple[float, float, float, float]:
    """Scale an image so it fully covers a `size` x `size` square at (x, y).

    Returns (draw_x, draw_y, draw_w, draw_h). The overflow is centred
    horizontally; vertically it is anchored on `focus_y` (0 = keep the top of
    the image, 0.5 = centre, 1 = keep the bottom). The default of 0.35 keeps
    faces in frame on portrait-oriented pictures.
    """
    if img_width <= 0 or img_height <= 0:
        return x, y, size, size

    aspect = img_width / img_height
    if aspect >= 1:                       # wider than tall -> crop the sides
        draw_h = size
        draw_w = size * aspect
        draw_x = x - (draw_w - size) / 2
        draw_y = y
    else:                                 # taller than wide -> crop top/bottom
        draw_w = size
        draw_h = size / aspect
        draw_x = x
        draw_y = y - (draw_h - size) * focus_y
    return draw_x, draw_y, draw_w, draw_h
