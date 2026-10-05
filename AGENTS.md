# Repository Guidelines

## Project Structure & Module Organization

- `generatecv.py` is the command-line entry point; `scripts/build.sh` is the supported way to run it.
- `src/` contains application modules for models, loading, mapping, translation, LLM helpers, configuration, prompts, and PDF rendering. Two renderers live there: `renderer.py` (designed, two columns) and `renderer_ats.py` (single column, parser-friendly).
- `scripts/` holds the build wrapper and the four checks (`check_shape.py`, `check_keywords.py`, `check_numbers.py`, `check_evidence.py`).
- `assets/` holds the content JSON per profile, plus `content_example.json` and `photos/`.
- `translations/` and `output/` are generated working directories. `output/<TAG>/` holds the PDFs of one profile or application as `<Name>_CV_<LANG>[_ATS].pdf`; the untagged profile is `output/base/`.
- **Only `content_example.json` is tracked.** Real CV content, photos, translation mirrors, generated PDFs, `.venv/`, `__pycache__/`, `.env` and `.DS_Store` all stay out of git: this repository is the generator, not anyone's CV.

## Build, Test, and Development Commands

- `python3 -m venv .venv` creates a local virtual environment. Python 3.10+ is required: `datapizza-ai` does not install below it.
- `source .venv/bin/activate` activates it (macOS/Linux); `.venv\Scripts\activate` on Windows.
- `pip install -r requirements.txt` installs `fpdf2`, `Pillow`, `deep-translator`, `python-dotenv` and the Datapizza/OpenAI-like clients.
- `scripts/build.sh [TAG]` builds every variant for a profile and **exits non-zero if content was clipped**. Prefer it over calling `generatecv.py` directly, which reports a broken layout with a `print()` and exits 0. `LANGS="en it"` selects the languages.
- `python generatecv.py --lang en --content assets/content_FE.json` renders one variant.

Run commands from the repository root so relative paths to `assets/`, `translations/`, and `output/` resolve correctly.

## Coding Style & Naming Conventions

Use standard Python 3.10+ style with 4-space indentation. Keep modules focused: loading belongs in `loader.py`, transformations in `mapper.py`, rendering in `renderer.py` / `renderer_ats.py`, photo resolution in `photo.py`, and translation or LLM logic in `translation.py` and `llm.py`.

Use `snake_case` for functions, variables, and module-level constants. Use `PascalCase` for dataclasses and model types such as `CVData` and `JobExperience`. Prefer type hints for public functions and keep configuration values centralized in `src/config.py` — layout measurements in particular, so a spacing change is one edit and not a hunt through the renderer.

## Testing Guidelines

No automated test suite is present yet. When adding tests, place them under `tests/` and use `pytest` conventions: files named `test_*.py`, functions named `test_*`.

What exists instead are four checks. Two are run by `scripts/build.sh`:

- `check_shape.py` compares a content JSON against a translation mirror. The translated CV is rebuilt from the mirror by index, so an entry missing there is dropped from the PDF rather than falling back to English.
- the renderer's own `[WARNING]` lines, which `build.sh` turns into a non-zero exit. It also prints `[SPACE]` with the millimetres left in each column — worth reading before adding a bullet, not only after one overflows.

Two enforce the golden rules of the vault and are run by the `controlla-vault` skill, or by hand:

```bash
python scripts/check_numbers.py      # rule 1: every figure is in the metrics table
python scripts/check_evidence.py     # rule 2: every skill has an evidence
```

For a tailored CV there is a fifth, run by hand:

```bash
python scripts/check_keywords.py brain/Ads/<company>.md <TAG>
```

It extracts the text of the ATS PDFs and verifies that the keywords the ad's note claims are genuinely in the file a parser reads.

`check_numbers.py` fails on an invented figure and on an inflated one ("over 4" against a row that says exactly 4); an understatement is reported, not failed. `check_evidence.py` fails on a dead wikilink, on a `Skills/` note linking no achievement and no project, and on a skill string in a CV that no note, alias or registry row knows about. Both read `brain/` when it exists and `brain.example/` otherwise, and accept either the English or the Italian note names. Neither is fixed by editing the script: the fix is a decision, and decisions live in the vault.

PDFs are deterministic: the creation date follows the content file's modification time, so rebuilding unchanged content yields byte-identical output. Set `SOURCE_DATE_EPOCH` to override.

## Commit & Pull Request Guidelines

Write commits in the imperative mood with a short subject line, and keep unrelated changes in separate commits.

Pull requests should include a short summary, verification commands, and screenshots or the generated PDF when the change affects layout.

## Security & Configuration Tips

Do not commit personal CV data, photos, generated PDFs, translation caches, virtual environments, or API credentials. `.env` is gitignored; `.env.example` carries placeholder values only. API keys are read from the environment (`OPENROUTER_API_KEY`, `OPENAI_API_KEY`).

Note that the refinement step sends the full CV — name, contacts, employers — to whichever endpoint is configured. It defaults to OpenRouter; pointing `LLM_BASE_URL` at a local Ollama server keeps that data on the machine.

Use `assets/content_example.json` as the safe template for shared examples.
