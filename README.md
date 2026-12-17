# CV Generator

A Python tool that generates a clean, professional CV in PDF format from a JSON
file. It renders two layouts from the same content — a designed two-column CV
for humans and a single-column one that survives ATS parsing — in as many
languages as there are hand-written mirrors.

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
- **Content profiles**: `profiles/FE/content.json` builds a separate CV with its
  own mirrors, for tailoring per role.
- **Optional profile photo**, auto-detected in `assets/photos/`, cropped to a
  circle and shrunk automatically to fit whatever the sidebar text leaves free.
- **Clickable contacts**: emails, phone numbers and URLs stay plain text for
  parsers, with the link layered on as a PDF annotation for humans.
- **Obsidian + AI agent workflow**: an optional second brain as the source of
  truth, and a skill that turns a job ad into a tailored CV from it.
- Personal CV data stays out of git by default; `profiles.example/content.json`
  is the safe template.

## Prerequisites

- Python 3.10+
- pip

## Installation

### As a Claude Code plugin

The skills, agents and hooks ship as the `cvgenerate` plugin. Install it, then
open Claude Code in an empty folder that will hold your career:

```text
/plugin marketplace add SpatariuRares/CVgenerate-public
/plugin install cvgenerate@cvgenerate
/cvgenerate:initialize-generator
```

The plugin's code stays in Claude Code's plugin cache; everything personal
(`brain/`, `profiles/`, `output/`, `assets/photos/`, `config.local.toml`, `.venv`)
lands in the folder you run Claude in. While the plugin is enabled, `cvgen` is
on the Bash PATH: `cvgen build ACME` builds `profiles/ACME/` there, and
`cvgen check_numbers.py` runs a check against it. A plugin cannot ship
permission rules, so `.env` is denied through `.claude/settings.json` only in a
clone; `initialize-generator` writes the line to add in your folder's
`CLAUDE.md`.

### From a clone

```bash
git clone <repository_url>
cd CVgenerate
python3 -m venv .venv
source .venv/bin/activate        # .venv\Scripts\activate on Windows
pip install -r requirements.txt
```

Then load the repository as the plugin it is: `claude --plugin-dir .` for one
session, or `/plugin marketplace add ./` and `/plugin install cvgenerate@cvgenerate`
to keep it. The data root is the clone itself, so nothing else changes.

With Claude Code, `/cvgenerate:initialize-generator` does this section and the next two
for you: environment, vault, an interview that writes your career into it,
the base profile built from that vault, photo, a first build, and a check
that nothing personal is tracked by git. It only creates what is missing.

### Upgrading from 1.x

2.0.0 names everything in English:

- Skills, agents and scripts: `cv-da-annuncio` is `cv-from-ad`,
  `consegna` is `final-check`, `aggiorna-progetti.sh` is `sync-projects.sh`,
  and so on (`ls skills agents scripts`). Update scheduled jobs and prompts that
  call the old names.
- `find_job_ads.py` takes `--location`, `--remote`, `--boards`, `--days`,
  `--results` and `--descriptions`.
- `read-replies` and `interview-debrief` print `CONNECTOR UNAVAILABLE: <name>`.
- Vault frontmatter: `tipo` is `type`, `azienda` `company`, `ruolo` `role`,
  `data` `date`, `esito` `outcome`, `stato` `status`, `visibilita` `visibility`,
  `linguaggio` `language`, `livello` `level`, `sincronizzato` `synced`,
  `tag_cv` `cv_tag`, `dal`/`al` `from`/`to`; values such as `annuncio` are `ad`,
  and the outcomes are `to apply`, `sent`, `interview`, `offer`, `rejected`,
  `not applied`, `no reply` (`brain.example/` has every template). The checks
  still read `sincronizzato:` when `synced:` is missing; the skills write the
  new names.

## Content Setup

Copy the example file and replace the placeholder values with your CV data:

```bash
mkdir -p profiles && cp -r profiles.example profiles/base
```

`profiles/` is ignored by git, so
personal data does not get committed. Keep the example generic.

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
scripts/build.sh                 # profiles/base/content.json, English, both layouts
scripts/build.sh FE              # profiles/FE/content.json
LANGS="en it" scripts/build.sh   # both languages
```

`scripts/build.sh` is a thin wrapper around `generatecv.py`, which takes the
same tag plus a few options:

```bash
python generatecv.py FE --lang en --ats         # one variant (--designed for the other)
python generatecv.py --content profiles/FE/content.json   # build from a file path
python generatecv.py --no-photo                 # designed layout without a photo
```

Every build checks each mirror against its content file first and exits 1 on a
missing or drifted mirror, or on a clipped layout.

Generated PDFs land in one folder per profile, `output/<PROFILE>/<NAME>_CV_<LANG>[_ATS].pdf`;
the untagged `profiles/base/` goes to `output/base/`. The folder says which
CV it is, so the profile tag never ends up in the file name a recruiter reads.

A language other than English is rendered from a **mirror**,
`profiles/<TAG>/mirror_<lang>.json`, written by hand from the vault (or from
your own head, if you have no vault). Then build it:

```bash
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

There is no machine translation: a missing mirror stops the build with an
error. `docs/adr/0001-mirrors-are-written-not-translated.md` says why.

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

The agent half is `skills/cv-from-ad/`, a skill of the `cvgenerate` plugin (or
any agent that reads `SKILL.md` files). Paste a job ad and it:

1. stores the ad verbatim in `brain/Ads/<company>.md`, checks it against your
   criteria in `brain/Research.md` and has the company checked for body rental
   and a bad reputation (`company-check`);
2. extracts the keyword table, running every acronym through the alias table in
   `Skills/_Index.md`;
3. checks each apparent gap **against your actual repositories** before
   believing it (`repo-evidence`);
4. stops at a checkpoint with the keywords, the chosen achievements and the
   source row for every number, before writing a line of JSON;
5. writes `profiles/<TAG>/content.json` and its mirrors together, builds the
   PDFs with `scripts/build.sh`, and cuts content if the layout overflows;
6. verifies the result with `scripts/check_keywords.py`, which extracts the text
   of the ATS PDFs and reports which claimed keywords a parser actually finds,
   and hands the finished application to `final-check`, the gate before anything
   is attached to a form.

Around it:

| Skill / agent | What it does |
|---|---|
| `initialize-generator` | first-run setup of a fresh clone, interview into the vault included |
| `find-job-ads` | searches LinkedIn and Indeed (JobSpy) and shortlists against `brain/Research.md` |
| `company-check` | checks the company behind an ad; criteria in `brain/Research.md` |
| `repo-evidence` | verifies a skill against the real repositories before it is called a gap |
| `sync-projects` | refreshes every `brain/Projects/` note against its repository |
| `check-vault` | audits the vault and the CVs against the golden rules |
| `cover-letter` | writes the cover letter or form answers into `output/<TAG>/` |
| `final-check` | one ordered pass of every check, a rebuild, a review, a single verdict |
| `fill-form` | fills an application form in Chrome, stops before the submit |
| `read-replies` | reads the companies' replies in Gmail and proposes each outcome |
| `interview-debrief` | asks how an interview or test went and writes it into the ad's note |
| `application-status` | reconciles `brain/Ads/_Index.md` with what is on disk |
| `application-reviewer` (agent) | reviews a finished application as the reader will |
| `repo-explorer` (agent) | greps one repository for keywords, returns findings only |

Some skills expect a GitHub user to look at: they say `<github-user>`, replace
it with yours.

The vault holds the **decisions**, the skill holds the **procedure**, and
neither restates the other — described in two places, they would drift apart.

None of this is required: `generatecv.py` works perfectly well on a
hand-written `profiles/base/content.json`.

### The checks

Every build already checks each mirror against its content file and the fit of
every layout. Two more checks read the vault and the generated CVs, and exist
because the vault's own rules were otherwise checked by eye:

```bash
python scripts/check_numbers.py      # every figure in a CV is in the metrics table
python scripts/check_evidence.py     # every declared skill has an evidence
```

`check_numbers.py` reports an invented figure and an inflated one - `over 4`
against a row that reads exactly `4` - while an understatement is allowed.
`check_evidence.py` reports dead wikilinks, skill notes that link no achievement
and no project, and skill strings in a CV that the vault has never heard of.
`check_evidence.py` also reports golden rule 7: a note that has turned into a
diary, or links the same note twice. Both work against `brain/` when you have
one and `brain.example/` otherwise.

### The hooks

`hooks/hooks.json` registers two Claude Code hooks from `scripts/hooks/`.
Editing a content file or a mirror runs the number and shape checks on that
pair; editing a note in `brain/Skills/`, `brain/Achievements/` or
`brain/Projects/` runs the evidence check, with the verdict scoped to that note,
and editing any vault note reminds golden rule 7 when it has grown a diary.
They report, never decide, and fail open. In a clone, `.claude/settings.json`
denies reading `.env` through the agent's file tools.

### Skill slots

`skills_primary`, `skills_secondary` and `skills_tertiary` are **positions, not
categories**: the first group owns the section title and gets the accent pills,
so put in it whatever that CV should lead with. The visible labels come from
`headers` (`header_primary`, `header_secondary`, `header_tertiary`), which is why
the same slot can be a backend stack on one CV and an AI stack on another.

## Project Structure

The words used here (profile, mirror, layout, variant, fit) are defined in
`CONTEXT.md`.

- `generatecv.py`: command-line entry point; `scripts/build.sh` wraps it.
- `scripts/build.sh`: builds every variant and fails on a clipped layout.
- `scripts/check_shape.py`: compares a content file with a mirror.
- `scripts/check_keywords.py`: checks an ad's claimed keywords against the ATS PDFs.
- `scripts/check_numbers.py`: every figure in a CV is in the vault's metrics table.
- `scripts/check_evidence.py`: every declared skill has an evidence in the vault.
- `brain.example/`: template vault (copy to `brain/`, which is gitignored).
- `scripts/sync-projects.sh`: unattended monthly run of `sync-projects`
  (`GITHUB_USER` required; you schedule it with cron or launchd).
- `scripts/hooks/`: the two Claude Code hooks, and `run.sh`, which picks the interpreter.
- `.claude-plugin/`: the plugin manifest and the one-plugin marketplace.
- `bin/cvgen`: the skills' entry point; on the Bash PATH while the plugin is enabled.
- `skills/`: the agent skills; `cv-from-ad` drives the whole workflow.
- `agents/`: the two read-only agents.
- `hooks/hooks.json`: the hooks, run against the folder Claude is in.
- `.claude/settings.json`: the `.env` deny rules, for a clone.
- `src/config.py`: `data_root()` - the career folder, `CVGENERATE_HOME` or the code's own.
- `profiles.example/content.json`: public JSON template.
- `docs/adr/`: decisions not to re-litigate.
- `src/build.py`: the pipeline - mirror checks, photo, renders, verdict as an exit code.
- `src/profile.py`: a profile's tag and every path that follows from it.
- `src/mirror.py`: what each field of the content file is, and how a mirror is applied.
- `src/render.py`: one call from a CV to PDF bytes plus its `Fit`.
- `src/renderer.py`, `src/renderer_ats.py`: the two layouts, on `src/document.py`.
- `src/vault.py`: the Obsidian vault as the checks read it.
- `src/models.py`: CV data structures.
- `src/photo.py`: photo resolution and circular cover-fit cropping.
- `src/config.py`: layout, colors, and output naming.
- `tests/`: `python -m pytest`.

## Public Repository Checklist

Before publishing:

- Keep `profiles/`, `brain/`, `assets/photos/`,
  `output/`, `.venv/` and generated PDFs out of git.
- Never commit `.env`.
- The project is released under the MIT License so other people can reuse and
  adapt it.

## Development

Run commands from the repository root so relative paths resolve correctly.

```bash
python -m pytest            # tests/, through the module interfaces
mkdir -p profiles && cp -r profiles.example profiles/base
scripts/build.sh            # exit 0, no [WARNING]
```

What differs per machine (output naming, default languages, whether the photo
is required, the hints for a missing file) goes in an optional, gitignored
`config.local.toml` at the project root; `src/config.py` holds the defaults and
lists its keys.

## Keeping your data in a private repository

Everything personal lives in paths this repository ignores: `brain`,
`profiles`, `output`, `assets/photos`, `config.local.toml` and `private`. To
version them, keep them in a private repository cloned into `private/`, with the
same paths inside it, and link each one from the root:

```bash
git clone <your-private-repo> private
mkdir -p private/profiles private/output private/assets/photos  # git keeps no empty folder
ln -s private/profiles profiles
ln -s private/output output
mkdir -p assets && ln -s ../private/assets/photos assets/photos
ln -s private/config.local.toml config.local.toml
ln -s /path/to/your/vault brain
```

A real `profiles/` or `output/` already in the root is moved into `private/`
first: `ln -s` onto an existing folder puts the link inside it.

The skills and scripts keep using `profiles/<TAG>/` and `output/<TAG>/`, so a
new profile lands in the private repository by itself: commit it there.
