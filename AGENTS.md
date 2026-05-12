# Repository Guidelines

## Project Structure & Module Organization

- `generatecv.py` is the command-line entry point.
- `src/` contains application modules for models, loading, mapping, translation, LLM helpers, configuration, prompts, and PDF rendering.
- `assets/` stores JSON CV content examples and inputs, such as `content_example.json`.
- `translations/` and `output/` are generated or local working directories and are ignored by git.
- `.venv/`, `__pycache__/`, and generated `*.pdf` files should remain untracked.

## Build, Test, and Development Commands

- `python -m venv .venv` creates a local virtual environment.
- `.venv\Scripts\activate` activates the environment on Windows PowerShell.
- `pip install -r requirements.txt` installs runtime dependencies including `fpdf2`, `deep-translator`, and Datapizza/OpenAI-like clients.
- `python generatecv.py --lang en` generates an English CV PDF.
- `python generatecv.py --lang it` generates an Italian CV PDF or translation output.

Run commands from the repository root so relative paths to `assets/`, `translations/`, and `output/` resolve correctly.

## Coding Style & Naming Conventions

Use standard Python 3.8+ style with 4-space indentation. Keep modules focused: loading belongs in `loader.py`, transformations in `mapper.py`, rendering in `renderer.py`, and translation or LLM logic in `translation.py` and `llm.py`.

Use `snake_case` for functions, variables, and module-level constants. Use `PascalCase` for dataclasses and model types such as `CVData` and `JobExperience`. Prefer type hints for public functions and keep configuration values centralized in `src/config.py`.

## Testing Guidelines

No automated test suite is currently present. When adding tests, place them under `tests/` and use `pytest` conventions: files named `test_*.py` and functions named `test_*`.

For manual verification, generate at least one CV from sample content:

```powershell
python generatecv.py --lang en
```

Check that the PDF renders, text is not clipped, and generated files stay out of git.

## Commit & Pull Request Guidelines

Recent commits use Conventional Commit-style prefixes, especially `feat:`. Continue using concise messages such as `feat: add JSON content loader` or `fix: handle missing translation cache`.

Pull requests should include a short summary, verification commands, and screenshots or generated PDF notes for layout changes. Link related issues when available and call out changes involving personal data, API keys, translation behavior, or generated artifacts.

## Security & Configuration Tips

Do not commit personal CV data, generated PDFs, translation caches, virtual environments, or API credentials. Keep sensitive local configuration in ignored files or environment variables. Use `assets/content_example.json` as the safe template for shared examples.
