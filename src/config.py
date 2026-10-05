from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Tuple
import os
import re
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

THEME = ColorTheme()
LAYOUT = LayoutConfig()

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


# Paths
TRANSLATIONS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'translations')
TRANSLATION_FILE_TEMPLATE = os.path.join(TRANSLATIONS_DIR, 'translations_{lang}.json')
CONTENT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'assets')
DEFAULT_CONTENT_FILE = os.path.join(CONTENT_DIR, 'content.json')


def translation_path(lang: str, profile: str = "") -> str:
    """Translation cache for a language, per content profile.

    `assets/content.json`    -> profile ""   -> translations/translations_it.json
    `assets/content_FE.json` -> profile "FE" -> translations/translations_FE_it.json
    """
    suffix = f"_{profile}" if profile else ""
    return os.path.join(TRANSLATIONS_DIR, f"translations{suffix}_{lang}.json")


def content_profile(content_file: str) -> str:
    """Profile tag encoded in a content file name ('' for plain content.json)."""
    stem = os.path.splitext(os.path.basename(content_file))[0]
    return stem[len('content_'):] if stem.startswith('content_') else ""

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


PDF_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output')

# One folder per profile or application, the person's name in the file. The
# folder carries which CV it is ('output/ACME/'), the file name does not - so
# `output/` stays readable as the list of who got what, and the tag never
# reaches the recruiter.
PDF_BASE_PROFILE_DIR = 'base'


def slugify_filename(value: str, fallback: str = "cv") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", value.strip()).strip("_")
    return cleaned or fallback


def pdf_output_path(profile: str, name: str, lang: str, ats: bool = False) -> str:
    """Where a rendered CV goes: output/<profile>/<Name>_CV_<LANG>[_ATS].pdf

    `assets/content.json`      -> profile ""     -> output/base/...
    `assets/content_ACME.json` -> profile "ACME" -> output/ACME/...
    """
    variant = '_ATS' if ats else ''
    return os.path.join(PDF_OUTPUT_DIR, profile or PDF_BASE_PROFILE_DIR,
                        f'{slugify_filename(name)}_CV_{lang.upper()}{variant}.pdf')

PROJECT_ROOT = os.path.dirname(os.path.dirname(__file__))
PHOTO_DIR = os.path.join(PROJECT_ROOT, 'assets', 'photos')
PHOTO_DEFAULT_NAME = 'photo'
PHOTO_EXTENSIONS = ('.jpg', '.jpeg', '.png', '.webp')
