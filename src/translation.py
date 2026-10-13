"""Draft a mirror by machine translation, for a human to review before building.

    python generatecv.py ACME --translate it   -> translations/translations_ACME_it.json

A mirror is a full copy of the CV in another language, and the build renders it
as written, so the draft is a starting point, not an output: Google Translate
first, then an LLM pass that fixes phrasing against the English original (see
`src/llm.py`; it needs an API key, and without one the machine draft is kept).
The build never translates on the fly - a missing mirror stops it - and this
never overwrites a mirror that exists: delete it to draft again.

**This sends CV content to third parties**: the text to Google, and the full CV,
contacts included, to the LLM endpoint. Point `LLM_BASE_URL` at a local Ollama
server to keep the second on the machine.
"""

import json
from pathlib import Path

from deep_translator import GoogleTranslator

from . import mirror
from .llm import LLMRefiner


class TranslationService:
    def __init__(self, target_lang='en'):
        self.target_lang = target_lang
        self.translator = GoogleTranslator(source='auto', target=target_lang)
        self.cache = {}

    def t(self, text: str) -> str:
        if self.target_lang == 'en': return text
        if not text: return text
        if text in self.cache: return self.cache[text]

        try:
            print(f"Translating to {self.target_lang}: {text[:30]}...")
            translated = self.translator.translate(text)
            self.cache[text] = translated
            return translated
        except Exception as e:
            print(f"Translation error: {e}")
            return text


def draft_translated_mirror(profile, lang: str) -> Path:
    """Write the machine-translated mirror of `profile` in `lang`, and return its path."""
    target = profile.mirror(lang)
    if target.exists():
        raise FileExistsError(f"{target} already exists - review and edit it by hand, or "
                              "delete it to draft it again.")
    cv = mirror.load(profile, "en")
    draft = mirror.draft_mirror(cv, TranslationService(lang).t)
    draft = LLMRefiner().refine_json_translation(draft, mirror.draft_mirror(cv), lang)

    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(draft, indent=4, ensure_ascii=False), encoding="utf-8")
    return target
