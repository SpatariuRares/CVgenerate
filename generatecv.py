import argparse
import os
import re
import sys

from src.loader import load_content_from_json
from src.renderer import ModernCV
from src.renderer_ats import ATSCV
from src.config import (DEFAULT_CONTENT_FILE, PDF_OUTPUT_DIR,
                        content_profile, translation_path)
from src.translation import generate_translation_json, apply_translation_json
from src.photo import resolve_photo_path


def slugify_filename(value: str, fallback: str = "cv") -> str:
    cleaned = re.sub(r"[^A-Za-z0-9]+", "_", value.strip()).strip("_")
    return cleaned or fallback


def generate_cv_pdf(lang='en', photo=None, no_photo=False, interactive=True,
                    content_file=DEFAULT_CONTENT_FILE, ats=False):
    # Prepare Data
    profile = content_profile(content_file)
    try:
        content = load_content_from_json(content_file)
    except FileNotFoundError as exc:
        print(exc)
        print("Create it from the public template first:")
        print("  cp assets/content_example.json assets/content.json")
        print(r"  Copy-Item assets\content_example.json assets\content.json  (Windows)")
        sys.exit(1)

    print(f"Preparing CV data for language: {lang}"
          f"{f' (profile: {profile})' if profile else ''}...")

    if lang == 'en':
        final_data = content
    else:
        # Check for matching translation file
        json_filename = translation_path(lang, profile)

        if not os.path.exists(json_filename):
            print(f"No existing translation found for '{lang}'. Generating now...")
            create_file = generate_translation_json(content, lang, profile)
            print(f"\n[IMPORTANT] Translations saved to: {create_file}")
            print(f"Please open this file, review the translations, and make any corrections.")
            input("Press ENTER when you are ready to generate the PDF...")
        else:
            print(f"Found existing translation file: {json_filename}")

        print("Applying translations...")
        final_data = apply_translation_json(content, json_filename)

    # Resolve the profile photo. If nothing is found the user is told which
    # folder to drop the file into, and can opt out.
    # The ATS layout never carries a photo, so nothing is resolved for it.
    if no_photo or ats:
        photo_path = None
    else:
        photo_path = resolve_photo_path(photo or content.photo, interactive=interactive)
    if photo_path:
        print(f"Using photo: {photo_path}")

    if ats:
        pdf = ATSCV()
        pdf.set_document_metadata(final_data, content_file)
        pdf.render(final_data)
    else:
        pdf = ModernCV()
        pdf.set_auto_page_break(auto=False)
        pdf.set_document_metadata(final_data, content_file)
        pdf.add_page()

        pdf.draw_background_layout()
        pdf.render_header(final_data)
        pdf.render_sidebar(final_data, photo_path)
        pdf.render_main_column(final_data)

    os.makedirs(PDF_OUTPUT_DIR, exist_ok=True)
    suffix = f'_{profile}' if profile else ''
    variant = '_ATS' if ats else ''
    output_filename = os.path.join(
        PDF_OUTPUT_DIR,
        f'{slugify_filename(final_data.name)}_CV{suffix}_{lang.upper()}{variant}.pdf')
    pdf.output(output_filename)
    print(f"PDF Generated Successfully: {output_filename}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Generate CV PDF in specified language')
    parser.add_argument('--lang', type=str, default='en', help='Target language code (e.g., en, it, fr, de)')
    parser.add_argument('--photo', type=str, default=None,
                        help='Path to the profile photo (overrides the "photo" field in content.json)')
    parser.add_argument('--no-photo', action='store_true',
                        help='Generate the CV without a profile photo, without asking')
    parser.add_argument('--ats', action='store_true',
                        help='Render the single-column, parser-friendly layout '
                             '(no photo, no columns) for job portals')
    parser.add_argument('--content', type=str, default=DEFAULT_CONTENT_FILE,
                        help='Content JSON to build the CV from '
                             '(e.g. assets/content_FE.json for a Frontend profile)')
    args = parser.parse_args()

    generate_cv_pdf(args.lang, photo=args.photo, no_photo=args.no_photo,
                    content_file=args.content, ats=args.ats)
