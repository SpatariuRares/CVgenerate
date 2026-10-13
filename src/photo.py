"""Profile photo resolution.

The photo is optional only on purpose (`--no-photo`). When the designed layout
wants one and none is found, the build stops and says which folder to drop the
file into. It never waits on input(): a build is run by scripts and agents as
often as by hand.
"""

import os
from typing import Optional, Tuple

from .config import PHOTO_DIR, PHOTO_DEFAULT_NAME, PHOTO_EXTENSIONS, PROJECT_ROOT


def _autodetect() -> Optional[str]:
    # 1. Conventional name: assets/photos/photo.<ext>
    for ext in PHOTO_EXTENSIONS:
        candidate = os.path.join(PHOTO_DIR, PHOTO_DEFAULT_NAME + ext)
        if os.path.isfile(candidate):
            return candidate

    # 2. Any other supported image dropped in the folder
    if os.path.isdir(PHOTO_DIR):
        for entry in sorted(os.listdir(PHOTO_DIR)):
            if entry.lower().endswith(PHOTO_EXTENSIONS):
                return os.path.join(PHOTO_DIR, entry)
    return None


def resolve_photo_path(configured: str = "") -> Optional[str]:
    """A usable photo path, or None when there is none.

    `configured` is the optional `photo` value from the content file; empty
    means "auto-detect in assets/photos/".
    """
    if configured:
        path = configured if os.path.isabs(configured) else os.path.join(PROJECT_ROOT, configured)
        return path if os.path.isfile(path) else None
    return _autodetect()


def missing_photo_message(configured: str = "") -> str:
    rel_dir = os.path.relpath(PHOTO_DIR, PROJECT_ROOT)
    lines = ["[PHOTO] No profile photo found."]
    if configured:
        lines += ["        The 'photo' field in the content file points to a missing file:",
                  f"          {configured}"]
    lines += [
        "        Drop your picture into this folder:",
        f"          {rel_dir}{os.sep}   ({PHOTO_DIR})",
        f"        Expected file name: {PHOTO_DEFAULT_NAME}.jpg",
        f"        Accepted extensions: {', '.join(PHOTO_EXTENSIONS)}",
        "        Any other name works too - it is picked up automatically.",
        "        Or build without one: --no-photo.",
        "        Tip: a square image with the face in the upper third crops best.",
    ]
    return "\n".join(lines)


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
