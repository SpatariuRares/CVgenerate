# Repository Guidelines

## Project Structure & Module Organization

- `generatecv.py` is the command-line entry point; `scripts/build.sh` is the supported way to run it.
- `src/` is the package everything imports: `build.py` (the pipeline), `profile.py`
  (tag -> paths), `mirror.py` (the content/mirror field rules), `render.py` (CV ->
  PDF bytes + `Fit`), the two layouts `renderer.py` and `renderer_ats.py` on
  `document.py`, `vault.py` (the vault as the checks read it), plus `models.py`,
  `photo.py`, `config.py`. `profile.py`, `mirror.py` and `vault.py` are standard
  library only, because the hooks import them.
- `CONTEXT.md` is the glossary (profile, mirror, pair, layout, variant, fit...);
  `docs/adr/` records decisions not to re-litigate.
- `scripts/` holds the build wrapper, the four checks (`check_shape.py`,
  `check_keywords.py`, `check_numbers.py`, `check_evidence.py`) and
  `cerca_annunci.py`, the job-board search behind the `cerca-annunci` skill.
- `scripts/hooks/` holds the two Claude Code hooks registered in
  `hooks/hooks.json`, plus `run.sh`, which picks the interpreter. They use
  the standard library only and are designed to fail open: anything unexpected
  exits 0 rather than blocking a session. A note for Claude goes through
  `scripts/hooks/context.py:tell_claude()`: the plain stdout of a PostToolUse hook
  that exits 0 never reaches the model. A failure exits 2 with the text on stderr.
- `skills/`, `agents/` and `hooks/` hold the agent half of the workflow, shipped
  as the `cvgenerate` Claude Code plugin (`.claude-plugin/`; see `CLAUDE.md`).
  `bin/cvgen` is the skills' entry point to `scripts/`.
- Code and data are two roots. `src/config.py:data_root()` is where `brain/`,
  `profiles/`, `output/`, `assets/photos/` and `config.local.toml` live:
  `CVGENERATE_HOME` when set (the plugin sets it to the folder Claude runs in),
  else the code's own folder. Anything that reads the career asks it; code that
  imports from the repo uses the file's own location.
- `brain.example/` is the template Obsidian vault; copied to `brain/`, it is the
  **source of truth** for CV content. Everything below is generated from it.
- `profiles/<TAG>/` holds one profile's pair: `content.json` (English) and one
  `mirror_<lang>.json` per other language. The untagged profile is
  `profiles/base/`; `profiles.example/` is the template and is never built.
- `assets/photos/` holds the profile photo, if any.
- `output/<TAG>/` holds the PDFs of one profile or application as
  `<Name>_CV_<LANG>[_ATS].pdf`; the untagged profile is `output/base/`.
- **Only `profiles.example/` is tracked.** Real CV content, the vault, photos,
  generated PDFs, `.venv/`, `__pycache__/`, `.env` and `.DS_Store` all stay out
  of git: this repository is the generator, not anyone's CV.

## Build, Test, and Development Commands

- `python3 -m venv .venv` creates a local virtual environment. Python 3.10+ is required.
- `source .venv/bin/activate` activates it (macOS/Linux); `.venv\Scripts\activate` on Windows.
- `pip install -r requirements.txt` installs `fpdf2`, `Pillow`, `pypdf`, `pytest` and
  `python-jobspy` (job-board search for `scripts/cerca_annunci.py`; it pulls in pandas,
  and nothing on the build path imports it).
- `scripts/build.sh [TAG]` builds every variant for a profile and **exits
  non-zero if a mirror is missing or drifted, or content was clipped**.
  `LANGS="en it"` selects the languages. It wraps `generatecv.py`, which runs
  the same pipeline: `python generatecv.py FE --lang en --ats` builds one
  variant with the same checks.
- `python -m pytest` runs the tests.

Run commands from the repository root so relative paths to `profiles/`, `assets/`, and `output/` resolve correctly.

## Coding Style & Naming Conventions

Use standard Python 3.10+ style with 4-space indentation. A convention lives in
one module: a path in `profile.py`, a field rule in `mirror.py`, a vault dialect
in `vault.py`. A script or hook asks that module instead of rebuilding the
convention, and imports the repo by putting the root on `sys.path`. What
differs per machine lives in the gitignored `config.local.toml`, whose keys and
defaults are listed in `src/config.py`.

Use `snake_case` for functions, variables, and module-level constants. Use
`PascalCase` for dataclasses and model types such as `CVData` and
`JobExperience`. Prefer type hints for public functions and keep configuration
values centralized in `src/config.py` - layout measurements in particular, so a
spacing change is one edit and not a hunt through the renderer.

## Testing Guidelines

`python -m pytest` runs `tests/`, through the module interfaces: `Profile`,
`mirror`, `render` and its `Fit`, `build`, `Vault` and the checks' `audit`.
They build tiny profiles and vaults under a temp dir, never the real ones.
Files are named `test_*.py`, functions `test_*`.

Beyond the tests, four checks guard the content. Two are run by every build
(`src/build.py`):

- the mirror shape check (`check_shape.py` on the command line) compares a
  content JSON against a mirror. Experiences and education are rebuilt from the
  mirror alone and projects by index, so an entry missing there is dropped from
  the PDF rather than falling back to English. It also reports, without
  failing, values the mirror carries for fields that are never mirrored.
- the render `Fit`: a clipped designed layout makes the build exit 1. The build
  also prints `[SPACE]` with the millimetres left in each column - worth reading
  before adding a bullet, not only after one overflows.

Two enforce the golden rules of `brain/Home.md` and are run by the
`controlla-vault` skill, or by hand:

```bash
python scripts/check_numbers.py      # rule 1: every figure is in brain/Metrics.md
python scripts/check_evidence.py     # rule 2: every skill has an evidence; rule 7: sediment
```

Both are also wired to `PostToolUse` hooks. Writing `profiles/<TAG>/content.json`
or one of its mirrors runs `check_numbers.py` and `check_shape.py` on that pair
immediately instead of at build time. Editing a note in `brain/Skills/`,
`brain/Achievements/` or `brain/Projects/` runs `check_evidence.py`: a note
cannot be checked alone - rule 2 is a property of the whole graph, since the
evidence lives in a different note from the skill claiming it - so the whole
vault is checked and the *verdict* is scoped: a problem about the edited note
exits 2, a pre-existing problem elsewhere is printed and lets the call through.
Both hooks call the checks in-process. Test one by piping it a payload:

```bash
echo '{"tool_input":{"file_path":"profiles/FE/content.json"}}' \
  | scripts/hooks/run.sh check_json_pair.py; echo "exit=$?"

echo '{"tool_input":{"file_path":"brain/Skills/Python.md"}}' \
  | scripts/hooks/run.sh check_vault_note.py; echo "exit=$?"
```

`check_numbers.py` fails on an invented figure and on an inflated one ("over 4"
against a row that says exactly 4); an understatement is reported, not failed.
`check_evidence.py` fails on a dead wikilink, on a `Skills/` note linking no
achievement and no project, and on a skill string in a CV that no note, alias or
line of `Skills/_Index.md` knows about. Both read `brain/` when it exists and
`brain.example/` otherwise, and accept either the English or the Italian note
names. Neither is fixed by editing the script: the fix is a decision, and
decisions live in the vault.

For a tailored CV there is a fifth, run by hand:

```bash
python scripts/check_keywords.py brain/Ads/<company>.md <TAG>
```

It extracts the text of the ATS PDFs and verifies that the keywords the ad's
note claims are genuinely in the file a parser reads.

PDFs are deterministic: the creation date follows the content file's
modification time, so rebuilding unchanged content yields byte-identical
output. Set `SOURCE_DATE_EPOCH` to override.

## Commit & Pull Request Guidelines

Write commits in the imperative mood with a short subject line, and keep unrelated changes in separate commits.

Pull requests should include a short summary, verification commands, and screenshots or the generated PDF when the change affects layout.

## Security & Configuration Tips

Do not commit personal CV data, the vault, photos, generated PDFs, virtual
environments, or credentials. Nothing in the pipeline reads `.env` any more -
the machine-translation path that needed API keys is gone
(`docs/adr/0001-mirrors-are-written-not-translated.md`) - but it stays
gitignored, and in a clone `.claude/settings.json` denies reading or writing `.env` and
`.env.local` through the file tools, so an agent session cannot spill their
values into a transcript. The rules are scoped to the tools, not to the shell:
`cat .env` through Bash is still possible.

Use `profiles.example/content.json` as the safe template for shared examples.
