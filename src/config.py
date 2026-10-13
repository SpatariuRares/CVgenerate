from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Tuple
import os
import time

# Load .env before anything reads the environment, so a value set there behaves
# exactly like one exported in the shell. A real shell variable still wins:
# load_dotenv does not override what is already set.
try:
    from dotenv import load_dotenv
    load_dotenv(os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env'))
except ImportError:  # optional dependency; the defaults below still apply
    pass

@dataclass(frozen=True)
class ColorTheme:
    primary: Tuple[int, int, int] = (30, 41, 59)      # Slate 800/900
    secondary: Tuple[int, int, int] = (51, 65, 85)    # Slate 700
    accent: Tuple[int, int, int] = (45, 212, 191)     # Teal 400
    text_dark: Tuple[int, int, int] = (15, 23, 42)    # Slate 900
    text_light: Tuple[int, int, int] = (255, 255, 255) # White
    sidebar_bg: Tuple[int, int, int] = (245, 247, 250) # Light Gray
    pill_bg: Tuple[int, int, int] = (226, 232, 240)    # Slate 200
    pill_text: Tuple[int, int, int] = (51, 65, 85)     # Slate 700
    # Highlighted pills: the first skill group, the one owning the section title
    pill_accent_bg: Tuple[int, int, int] = (45, 212, 191)   # Teal 400
    pill_accent_text: Tuple[int, int, int] = (15, 23, 42)   # Slate 900
    line_gray: Tuple[int, int, int] = (203, 213, 225)  # Slate 300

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
    photo_top_gap: float = 2.0      # mm between header and photo
    photo_bottom_gap: float = 4.0   # mm between photo and first sidebar section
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

# Translation Settings
#
# The refinement step talks to any OpenAI-compatible endpoint. It defaults to
# OpenRouter; every value can be overridden from the environment, so switching
# to a local Ollama server needs no code change:
#
#   LLM_BASE_URL=http://localhost:11434/v1 LLM_MODEL=translategemma:latest
#
LLM_BASE_URL = os.getenv('LLM_BASE_URL', 'https://openrouter.ai/api/v1')
LLM_MODEL = os.getenv('LLM_MODEL', 'openai/gpt-6-luna-pro')

# The client refuses to start on an empty string - it raises "Missing
# credentials", and the refinement is then skipped without anyone noticing.
# A local server ignores the key, hence the placeholder as a last resort.
LLM_API_KEY = (os.getenv('OPENROUTER_API_KEY')
               or os.getenv('OPENAI_API_KEY')
               or 'ollama')

# True when a real key was supplied. A remote endpoint reached with the local
# placeholder returns 401, which the refiner swallows as a fallback - worth
# saying out loud instead.
LLM_KEY_IS_PLACEHOLDER = LLM_API_KEY == 'ollama'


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


PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
PHOTO_DIR = os.path.join(PROJECT_ROOT, 'assets', 'photos')
PHOTO_DEFAULT_NAME = 'photo'
PHOTO_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp')

# What differs between this repository and the private one it is published
# from. Everything else in src/ and scripts/ is kept identical in both, so a
# change ports by copying.
#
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
                        "cp assets/content_example.json assets/content.json")
MISSING_MIRROR_HINT = ("Draft it once with `python generatecv.py {tag} --translate {lang}`, "
                       "review it by hand, then build.")
