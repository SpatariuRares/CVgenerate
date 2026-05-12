# CV Generator

A Python tool that generates a clean, professional CV in PDF format from a JSON file. It supports multiple languages through `deep-translator` and can optionally refine translations with a local OpenAI-compatible/Ollama endpoint.

## Features

- Generate a PDF CV from structured JSON content.
- Keep personal CV data outside git by default.
- Use `assets/content_example.json` as a safe template.
- Generate translated CVs with reviewable translation JSON files.

## Prerequisites

- Python 3.8+
- pip

## Installation

```powershell
git clone <repository_url>
cd CVgenerate
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On Linux/macOS, activate the virtual environment with:

```bash
source .venv/bin/activate
```

## Content Setup

Copy the example file and replace the placeholder values with your CV data:

```powershell
Copy-Item assets\content_example.json assets\content.json
```

`assets/content.json` is ignored by git so personal data does not get committed. Keep `assets/content_example.json` generic and safe for the public repository.

## Usage

Generate an English CV:

```powershell
python generatecv.py --lang en
```

Generate an Italian CV:

```powershell
python generatecv.py --lang it
```

Generated PDFs are written to `output/` as `<NAME>_CV_<LANG>.pdf`.

When generating a non-English CV, the tool creates a translation file under `translations/` if one does not already exist. Review that file before final PDF generation.

## Project Structure

- `generatecv.py`: command-line entry point.
- `assets/content_example.json`: public JSON template.
- `src/models.py`: CV data structures.
- `src/loader.py`: JSON loading and model hydration.
- `src/renderer.py`: PDF rendering with `fpdf2`.
- `src/translation.py`: translation workflow.
- `src/llm.py`: optional LLM translation refinement.
- `src/config.py`: paths, layout, colors, and translation settings.

## Public Repository Checklist

Before publishing:

- Keep `assets/content.json`, `translations/`, `output/`, `.venv/`, and generated PDFs out of git.
- Do not commit API keys, private contact details, or real CV data unless you intentionally want it public.
- The project is released under the MIT License so other people can reuse and adapt it.

## Development

Run commands from the repository root so relative paths resolve correctly.

There is no automated test suite yet. For manual verification, generate a CV from the sample content:

```powershell
Copy-Item assets\content_example.json assets\content.json
python generatecv.py --lang en
```

Check that the PDF renders and that text is not clipped.
