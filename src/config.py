from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Tuple
import os
import time

@dataclass(frozen=True)
class ColorTheme:
    """Antique rose, chosen by the human on 20/10/2026 (slate and teal until
    then, lavender for an afternoon).

    Contrast, measured: body text 10.4:1 on white, 9.8:1 on the sidebar;
    name 13.7:1 on the band. Every pair is also checked in greyscale, because
    the CV gets printed: see the notes on accent and the two pill fills.
    """
    primary: Tuple[int, int, int] = (74, 29, 58)      # Plum: band, sidebar titles
    # Neutrals tinted toward the rose, so the grey text belongs to the palette
    secondary: Tuple[int, int, int] = (78, 58, 68)    # body text
    # Lines only: the section-title stub and the photo ring. Dark, so it stays
    # distinct from the pale rule beside it in a greyscale print (4.6:1).
    accent: Tuple[int, int, int] = (190, 24, 93)      # Deep rose
    text_dark: Tuple[int, int, int] = (42, 20, 32)    # titles in the main column
    text_light: Tuple[int, int, int] = (255, 255, 255) # White
    sidebar_bg: Tuple[int, int, int] = (251, 247, 249)
    pill_bg: Tuple[int, int, int] = (234, 221, 228)    # text on it: 7.9:1
    pill_text: Tuple[int, int, int] = (78, 58, 68)
    # Highlighted pills: the first skill group, the one owning the section title.
    # The only place the rose fills a shape, so it means "core stack". Powder
    # pink (#FBCFE8) was tried and dropped: on paper it printed the same grey as
    # the plain pills. This is a step fuller (luminance 0.50 vs 0.75); text 7.9:1.
    pill_accent_bg: Tuple[int, int, int] = (239, 168, 196)  # Antique rose
    pill_accent_text: Tuple[int, int, int] = (80, 7, 36)
    line_gray: Tuple[int, int, int] = (234, 221, 228)
    # The job title under the name, on the dark band only: 8.9:1 there.
    header_subtitle: Tuple[int, int, int] = (244, 194, 214)  # Light rose

@dataclass(frozen=True)
class LayoutConfig:
    sidebar_width: int = 54
    main_margin_left: int = 72
    main_width: int = 130
    sidebar_padding: int = 8
    header_height: int = 32

    # Main column: last y (mm) the content may reach on an A4 page (297 mm).
    # Auto page breaks are off, so anything past 297 mm is dropped silently;
    # the gap between the two is the safety margin the warning fires on.
    page_width: float = 210.0
    page_height: float = 297.0
    main_bottom_limit: float = 292.0

    # Skill pills
    pill_line_height: float = 6.0   # vertical pitch between pill rows
    pill_group_gap: float = 1.0     # extra gap after a pill group

    # Profile photo (circular, top of the sidebar)
    photo_diameter: float = 30.0    # preferred size in mm; auto-shrunk to fit
    # mm between header and photo. The profile title in the main column lines
    # up with the photo ring, so this also sets its distance from the band:
    # 5 mm keeps the ring and the title 4.5 mm (~17 px) clear of it.
    photo_top_gap: float = 5.0
    # mm between photo and first sidebar section, which adds its own 5 mm.
    # Taken down from 4 when the top gap went up by 3, so the sidebar keeps
    # the same room and the photo does not shrink.
    photo_bottom_gap: float = 1.0
    photo_min_diameter: float = 18.0  # never shrink below this
    photo_ring_width: float = 1.0   # mm, accent ring around the photo
    photo_focus_y: float = 0.35     # vertical crop anchor: 0=top, 0.5=center, 1=bottom

@dataclass(frozen=True)
class ATSLayoutConfig:
    """The single-column layout for parsers (`renderer_ats.ATSCV`)."""
    page_width: float = 210
    side_margin: float = 18
    bottom_margin: float = 15
    body_size: float = 10
    line_height: float = 4.8

THEME = ColorTheme()
LAYOUT = LayoutConfig()
ATS_LAYOUT = ATSLayoutConfig()

def pdf_creation_date(source_file: str = "") -> datetime:
    """Timestamp stamped into the PDF metadata.

    Using "now" makes every build produce a different file even when nothing
    changed: with the PDFs tracked in git, a rebuild dirties a dozen binaries
    and `git status` stops answering "did the CV actually change?".

    So the date follows the *content*, not the clock: the last modification of
    the JSON the CV was built from. Same content in, byte-identical PDF out.
    `SOURCE_DATE_EPOCH` overrides it, as in any reproducible build.
    """
    epoch = os.getenv('SOURCE_DATE_EPOCH')
    if epoch and epoch.strip().isdigit():
        stamp = int(epoch)
    elif source_file and os.path.isfile(source_file):
        stamp = os.path.getmtime(source_file)
    else:
        stamp = time.time()
    return datetime.fromtimestamp(stamp, timezone.utc)


CODE_ROOT = Path(__file__).resolve().parent.parent


def data_root() -> Path:
    """Where the career lives: brain/, profiles/, output/, assets/photos/, config.local.toml.

    A clone keeps it next to the code. A Claude Code plugin installs the code in
    its own cache and sets CVGENERATE_HOME to the user's folder instead.
    """
    home = os.environ.get('CVGENERATE_HOME', '').strip()
    return Path(home).expanduser().resolve() if home else CODE_ROOT


PROJECT_ROOT = str(data_root())
PHOTO_DIR = os.path.join(PROJECT_ROOT, 'assets', 'photos')
PHOTO_DEFAULT_NAME = 'photo'
PHOTO_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp')

# Per-machine settings. The values below are the public defaults; a
# `config.local.toml` at the project root overrides any of them, so this file
# stays identical in every copy of the generator and a change ports by copying.
# Keys are the lowercase names: pdf_stem, default_langs, photo_required,
# missing_content_hint, missing_mirror_hint. An unknown key or a wrong type
# stops the build instead of being ignored.
LOCAL_CONFIG = os.path.join(PROJECT_ROOT, 'config.local.toml')

# The PDFs: one folder per profile (`output/ACME/`). None names each file after
# the CV's own `name` field (`Your_Name_CV_EN.pdf`), so the tag never reaches the
# recruiter; a string fixes the stem instead.
PDF_STEM = None
# What a bare build produces. Add a language once its mirror exists:
#   LANGS="en it" scripts/build.sh
DEFAULT_LANGS = ('en',)
# Without a photo the designed layout is simply built without one.
PHOTO_REQUIRED = False
# What to do about a missing file. `{tag}` and `{lang}` are filled in.
MISSING_CONTENT_HINT = ("Copy the template to start: "
                        "mkdir -p profiles && cp -r profiles.example profiles/base")
MISSING_MIRROR_HINT = ("Write it by hand from the vault - it is a full copy of the CV, "
                       "language {lang}, not a translation cache: see docs/adr/0001.")

_LOCAL_KEYS = {
    'pdf_stem': str,
    'default_langs': list,
    'photo_required': bool,
    'missing_content_hint': str,
    'missing_mirror_hint': str,
}


def local_settings(path):
    """The overrides in `path`, as {CONSTANT_NAME: value}; {} when it is absent."""
    if not os.path.isfile(path):
        return {}
    import tomllib  # Python 3.11+, needed only when a local file exists
    with open(path, 'rb') as f:
        data = tomllib.load(f)
    settings = {}
    for key, value in data.items():
        kind = _LOCAL_KEYS.get(key)
        if kind is None:
            raise ValueError(f"{path}: unknown key '{key}' (known: {', '.join(_LOCAL_KEYS)})")
        if not isinstance(value, kind) or (kind is list and not all(isinstance(v, str) for v in value)):
            raise ValueError(f"{path}: '{key}' must be {'a list of strings' if kind is list else kind.__name__}")
        settings[key.upper()] = tuple(value) if kind is list else value
    return settings


globals().update(local_settings(LOCAL_CONFIG))
