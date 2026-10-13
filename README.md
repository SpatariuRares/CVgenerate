# CV Generator

A Python tool that generates a clean, professional CV in PDF format from a JSON
file. It renders two layouts from the same content — a designed two-column CV
for humans and a single-column one that survives ATS parsing — supports
multiple languages through `deep-translator`, and can optionally refine
translations with any OpenAI-compatible endpoint.

## Features

- **Two layouts from one source**: the designed CV (two columns, circular photo,
  skill pills) and `--ats` (single column, plain text, page breaks) for job
  portals that scan a page row by row.
- **Overflow warnings**: auto page breaks are off in the designed layout, so
  content past the page bottom is dropped silently. Every build reports how many
  millimetres are left (`[SPACE]`) and warns before anything is cut
  (`[WARNING]`), and the build exits 1 on it.
- **Reproducible PDFs**: the creation date follows the content file's
  modification time, not the clock, so rebuilding unchanged content produces a
  byte-identical file. `SOURCE_DATE_EPOCH` overrides it.
- **Content profiles**: `assets/content_FE.json` builds a separate CV with its
  own translation mirrors, for tailoring per role.
- **Optional profile photo**, auto-detected in `assets/photos/`, cropped to a
  circle and shrunk automatically to fit whatever the sidebar text leaves free.
- **Clickable contacts**: emails, phone numbers and URLs stay plain text for
  parsers, with the link layered on as a PDF annotation for humans.
- **Obsidian + AI agent workflow**: an optional second brain as the source of
  truth, and a skill that turns a job ad into a tailored CV from it.
- Personal CV data stays out of git by default; `assets/content_example.json` is
  the safe template.

## Prerequisites

- Python 3.10+ (`datapizza-ai` does not install below it)
- pip

## Installation

```bash
git clone <repository_url>
cd CVgenerate
python3 -m venv .venv
source .venv/bin/activate        # .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

## Content Setup

Copy the example file and replace the placeholder values with your CV data:

```bash
cp assets/content_example.json assets/content.json
```

`assets/content.json` is ignored by git so personal data does not get
committed. Keep `assets/content_example.json` generic.

For a photo, drop a `.jpg`, `.jpeg`, `.png` or `.webp` into `assets/photos/`
(any aspect ratio: it is cropped to cover the circle). Point the `photo` field
at a specific file to override the auto-detection, or leave it empty.

The photo shares the sidebar's vertical budget with the text, so its size is
computed per run rather than fixed:

- `photo_diameter` (default 30 mm) is the *preferred* size, never exceeded.
- Before drawing, the sidebar sections are measured and the circle is shrunk to
  whatever still clears the privacy notice at the bottom of the page. You get a
  `[PHOTO] Shrunk to N mm` line when that happens.
- It never shrinks below `photo_min_diameter` (18 mm). If the text alone does not
  fit even then, the CV is rendered anyway with a
  `[WARNING] Sidebar content overflows` message - trim a sidebar entry (a contact
  or language line costs ~5 mm).

Longer translations therefore shrink the photo instead of pushing text off the
page. To change that trade-off, edit `fit_photo_diameter()` and
`handle_sidebar_overflow()` in `src/renderer.py`. Neither prints: they record
into the `Fit` that `src/render.py` returns, and the build prints it.

## Usage

```bash
scripts/build.sh                 # assets/content.json, English, both layouts
scripts/build.sh FE              # assets/content_FE.json
LANGS="en it" scripts/build.sh   # both languages
```

`scripts/build.sh` is a thin wrapper around `generatecv.py`, which takes the
same tag plus a few options:

```bash
python generatecv.py FE --lang en --ats         # one variant
python generatecv.py --no-photo                 # designed layout without a photo
python generatecv.py --translate it             # draft the Italian mirror (see below)
```

Every build checks each mirror against its content file first and exits 1 on a
missing or drifted mirror, or on a clipped layout.

Generated PDFs land in one folder per profile, `output/<PROFILE>/<NAME>_CV_<LANG>[_ATS].pdf`;
the untagged `assets/content.json` goes to `output/base/`. The folder says which
CV it is, so the profile tag never ends up in the file name a recruiter reads.

A language other than English is rendered from a **mirror**,
`translations/translations[_TAG]_<lang>.json`. Draft it once, review it, then
build:

```bash
python generatecv.py --translate it     # writes translations/translations_it.json
# ...read it and fix it by hand...
LANGS="en it" scripts/build.sh
```

The mirror is not a string cache: it is a full copy of the CV, and the
translated PDF is rendered **from it** as written - experiences and education
entirely, projects matched by index, so an entry missing there is dropped rather
than falling back to English. `src/mirror.py` declares, field by field, what
comes from the mirror and what always comes from the content file (names, skill
lists, project titles and links). The build compares the two before rendering
(`scripts/check_shape.py` does the same by hand), and also reports values the
mirror carries for fields that are never mirrored - no PDF shows them, so
editing them there changes nothing.

The build never translates on its own, and `--translate` never overwrites a
mirror that exists: delete it to draft it again.

## Translation Refinement (optional)

The refinement step talks to any OpenAI-compatible endpoint and runs only as
part of `--translate`. Copy `.env.example` to
`.env` and fill in a key:

```bash
OPENROUTER_API_KEY=sk-or-v1-...
```

It defaults to OpenRouter. Note that the prompt carries the full CV — name,
contacts, employers. To keep that on your machine, point it at a local Ollama
server instead:

```bash
LLM_BASE_URL=http://localhost:11434/v1
LLM_MODEL=translategemma:latest
```

Without a key the step is skipped and the machine translation is used as-is.

## The Obsidian + AI agent workflow

This repository is not only a renderer: it is the execution half of a system
whose other half is a **second brain**. The idea is that a fact about your
career is written **once**, in an Obsidian vault, and every CV is generated from
it — so two CVs can never disagree about the same job.

```bash
cp -r brain.example brain
```

`brain/` is gitignored and holds your real notes; `brain.example/` is the
tracked template. Open `brain/Home.md` first — it explains the structure and the
rules the whole thing rests on (never invent a metric; every declared skill has
evidence; before declaring a gap, look at the code).

The agent half is `.claude/skills/cv-da-annuncio/`, a skill for Claude Code (or
any agent that reads `SKILL.md` files). Paste a job ad and it:

1. stores the ad verbatim in `brain/Ads/<company>.md` and extracts the keyword
   table, running every acronym through the alias table in `Skills/_Index.md`;
2. checks each apparent gap **against your actual repositories** before
   believing it;
3. stops at a checkpoint with the keywords, the chosen achievements and the
   source row for every number, before writing a line of JSON;
4. writes `assets/content_<TAG>.json` and its translation mirror together,
   builds the PDFs with `scripts/build.sh`, and cuts content if the layout
   overflows;
5. verifies the result with `scripts/check_keywords.py`, which extracts the text
   of the ATS PDFs and reports which claimed keywords a parser actually finds.

The vault holds the **decisions**, the skill holds the **procedure**, and
neither restates the other — described in two places, they would drift apart.

None of this is required: `generatecv.py` works perfectly well on a
hand-written `assets/content.json`.

### The checks

`scripts/build.sh` runs two of them for you. Two more read the vault and the
generated CVs, and exist because the vault's own rules were otherwise checked by
eye:

```bash
python scripts/check_numbers.py      # every figure in a CV is in the metrics table
python scripts/check_evidence.py     # every declared skill has an evidence
```

`check_numbers.py` reports an invented figure and an inflated one - `over 4`
against a row that reads exactly `4` - while an understatement is allowed.
`check_evidence.py` reports dead wikilinks, skill notes that link no achievement
and no project, and skill strings in a CV that the vault has never heard of.
Both work against `brain/` when you have one and `brain.example/` otherwise.

### Skill slots

`skills_primary`, `skills_secondary` and `skills_tertiary` are **positions, not
categories**: the first group owns the section title and gets the accent pills,
so put in it whatever that CV should lead with. The visible labels come from
`headers` (`header_primary`, `header_secondary`, `header_tertiary`), which is why
the same slot can be a backend stack on one CV and an AI stack on another. They
were named `frontend_skills` / `mobile_skills` / `backend_skills` until the
names started describing the wrong thing.

## Project Structure

The words used here (profile, mirror, layout, variant, fit) are defined in
`CONTEXT.md`.

- `generatecv.py`: command-line entry point; `scripts/build.sh` wraps it.
- `scripts/build.sh`: builds every variant and fails on a clipped layout.
- `scripts/check_shape.py`: compares a content file with its translation mirror.
- `scripts/check_keywords.py`: checks an ad's claimed keywords against the ATS PDFs.
- `scripts/check_numbers.py`: every figure in a CV is in the vault's metrics table.
- `scripts/check_evidence.py`: every declared skill has an evidence in the vault.
- `brain.example/`: template vault (copy to `brain/`, which is gitignored).
- `.claude/skills/cv-da-annuncio/`: the agent skill driving the whole workflow.
- `.claude/skills/evidenze-da-repo/`: checks the repositories before a gap is declared.
- `.claude/skills/controlla-vault/`: audits the vault against its own golden rules.
- `assets/content_example.json`: public JSON template.
- `src/build.py`: the pipeline - mirror checks, photo, renders, verdict as an exit code.
- `src/profile.py`: a profile's tag and every path that follows from it.
- `src/mirror.py`: what each field of the content file is, and how a mirror is applied.
- `src/render.py`: one call from a CV to PDF bytes plus its `Fit`.
- `src/renderer.py`, `src/renderer_ats.py`: the two layouts, on `src/document.py`.
- `src/vault.py`: the Obsidian vault as the checks read it.
- `src/models.py`: CV data structures.
- `src/photo.py`: photo resolution and circular cover-fit cropping.
- `src/translation.py`, `src/llm.py`: `--translate`, drafting a mirror.
- `src/config.py`: layout, colors, endpoint settings, and output naming.
- `tests/`: `python -m pytest`.

## Public Repository Checklist

Before publishing:

- Keep `assets/content*.json` (except the example), `assets/photos/`,
  `translations/`, `output/`, `.venv/` and generated PDFs out of git.
- Never commit `.env`. `.env.example` carries placeholder values only.
- The project is released under the MIT License so other people can reuse and
  adapt it.

## Development

Run commands from the repository root so relative paths resolve correctly.

```bash
python -m pytest            # tests/, through the module interfaces
cp assets/content_example.json assets/content.json
scripts/build.sh            # exit 0, no [WARNING]
```

`src/build.py`, `profile.py`, `mirror.py`, `render.py`, `vault.py` and the
checks are kept identical to the private repository this one is published
from; what differs lives in `src/config.py` (output naming, default languages,
whether the photo is required) and in `--translate`.
