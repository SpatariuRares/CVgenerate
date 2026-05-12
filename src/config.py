from dataclasses import dataclass
from typing import Tuple
import os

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
    line_gray: Tuple[int, int, int] = (203, 213, 225)  # Slate 300

@dataclass(frozen=True)
class LayoutConfig:
    sidebar_width: int = 54
    main_margin_left: int = 72
    main_width: int = 130
    sidebar_padding: int = 8
    header_height: int = 32

THEME = ColorTheme()
LAYOUT = LayoutConfig()

# Translation Settings
OLLAMA_BASE_URL = 'http://localhost:11434/v1'
LLM_MODEL = 'translategemma:latest'


# Paths
TRANSLATIONS_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'translations')
TRANSLATION_FILE_TEMPLATE = os.path.join(TRANSLATIONS_DIR, 'translations_{lang}.json')
PDF_OUTPUT_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'output')
