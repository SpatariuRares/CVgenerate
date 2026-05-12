import json
import os
from deep_translator import GoogleTranslator
from .models import CVData
from .config import TRANSLATION_FILE_TEMPLATE
from .mapper import CVDataMapper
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

def generate_translation_json(data: CVData, lang: str) -> str:
    """
    Generates a JSON file with translations for the given language.
    Returns the filename of the generated JSON.
    """
    ts = TranslationService(lang)
    mapper = CVDataMapper(ts)
    filename = TRANSLATION_FILE_TEMPLATE.format(lang=lang)
    
    # 1. Structure the data to be translated (with initial Google translations)
    translation_dict = mapper.to_json_dict(data)

    # 2. Refine with LLM
    refiner = LLMRefiner()
    
    # Get original data for context (pass None to mapper to get untranslated data)
    mapper_orig = CVDataMapper() 
    original_dict = mapper_orig.to_json_dict(data)

    translation_dict = refiner.refine_json_translation(translation_dict, original_dict, lang)

    # 3. Save
    os.makedirs(os.path.dirname(filename), exist_ok=True)
    with open(filename, 'w', encoding='utf-8') as f:
        json.dump(translation_dict, f, indent=4, ensure_ascii=False)
        
    return filename

def apply_translation_json(data: CVData, json_file: str) -> CVData:
    """
    Loads translations from JSON and applies them to the CVData object.
    """
    if not os.path.exists(json_file):
        raise FileNotFoundError(f"Translation file {json_file} not found.")
        
    with open(json_file, 'r', encoding='utf-8') as f:
        t_data = json.load(f)

    mapper = CVDataMapper()
    return mapper.from_json_dict(data, t_data)
