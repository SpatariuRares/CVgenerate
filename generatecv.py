import argparse
import os
import re
import sys

from src.loader import load_content_from_json
from src.renderer import ModernCV
from src.config import TRANSLATION_FILE_TEMPLATE, PDF_OUTPUT_DIR
from src.translation import generate_translation_json, apply_translation_json

CONTENT_FILE = os.path.join(os.path.dirname(__file__), 'assets', 'content.json')

def slugify_filename(value: str, fallback: str = "cv") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", value.strip()).strip("_")
    return cleaned or fallback

def generate_cv_pdf(lang='en'):
    try:
        content = load_content_from_json(CONTENT_FILE)
    except FileNotFoundError as exc:
        print(exc)
        print("Create it from the public template first:")
        print(r"  Copy-Item assets\content_example.json assets\content.json")
        sys.exit(1)

    # Prepare Data
    print(f"Preparing CV data for language: {lang}...")
    
    if lang == 'en':
        final_data = content
    else:
        # Check for matching translation file
        json_filename = TRANSLATION_FILE_TEMPLATE.format(lang=lang)
        
        if not os.path.exists(json_filename):
            print(f"No existing translation found for '{lang}'. Generating now...")
            create_file = generate_translation_json(content, lang)
            print(f"\n[IMPORTANT] Translations saved to: {create_file}")
            print(f"Please open this file, review the translations, and make any corrections.")
            input("Press ENTER when you are ready to generate the PDF...")
        else:
            print(f"Found existing translations found: {json_filename}")
            print("Using these translations. (Delete the file to regenerate fresh)")

        print("Applying translations...")
        final_data = apply_translation_json(content, json_filename)

    pdf = ModernCV()
    pdf.set_auto_page_break(auto=False)
    pdf.add_page()
    
    pdf.draw_background_layout()
    pdf.render_header(final_data)
    pdf.render_sidebar(final_data)
    pdf.render_main_column(final_data)
    
    os.makedirs(PDF_OUTPUT_DIR, exist_ok=True)
    output_filename = os.path.join(PDF_OUTPUT_DIR, f'{slugify_filename(final_data.name)}_CV_{lang.upper()}.pdf')
    pdf.output(output_filename)
    print(f"PDF Generated Successfully: {output_filename}")

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate CV PDF in specified language')
    parser.add_argument('--lang', type=str, default='en', help='Target language code (e.g., en, it, fr, de)')
    args = parser.parse_args()
    
    generate_cv_pdf(args.lang)
