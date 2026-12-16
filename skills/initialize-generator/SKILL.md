---
name: initialize-generator
description: First-run setup of a career folder (the folder Claude runs in, or a fresh clone) - Python environment, the vault in brain/ from brain.example/, an interview that writes the career into it (experience, achievements, metrics, projects, skills, education), the base profile built from that vault, photo, GitHub access - then a build that proves it works. Idempotent - it checks each piece and only creates what is missing, never overwrites, and an interrupted interview resumes from the notes already written. Use on the first session in a new folder or clone and when asked "initialize", "set up the generator", "first run", "getting started", "inizializza", "primo avvio", "configura il generatore", "non funziona niente appena clonato", and whenever another skill stops because `brain/` or `profiles/base/` does not exist.
---

# Initialize the generator

The generator's code and its two templates, `brain.example/` and
`profiles.example/`, live in `${CLAUDE_PLUGIN_ROOT}` (in a clone, that is the
repository itself). The career lives in the folder Claude runs in: `brain/`,
`profiles/`, `output/`, `assets/photos/`, `config.local.toml` and `.venv`. This
skill turns that folder into a working setup: a vault to write the career in, a
base profile that builds, and the tools the other skills expect. `cvgen`, on
the Bash PATH while the plugin is enabled, runs every script against it.

Two rules hold throughout:

- **Never overwrite.** Every step checks first and only creates what is
  missing. Something that exists but looks wrong is reported, not replaced -
  it may be the human's work.
- **Every fact comes from the human.** The interview asks and writes down; it
  never fills a gap with something plausible. A number with no source stays out
  (golden rule 1 in `brain/Home.md`), and an old CV is a list of questions to
  ask, not a source.
- **Personal data never reaches git.** When the folder is a git repository,
  `brain/`, `profiles/`, `assets/photos/` and `output/` are gitignored; step 8
  proves it before the skill reports done. The templates stay generic: nothing
  is ever written into `${CLAUDE_PLUGIN_ROOT}`.

Run every command from the career folder.

## 1. Take stock

```bash
python3 --version
test -x .venv/bin/python && echo venv || echo no-venv
test -e brain && ls -ld brain || echo no-brain
test -d profiles/base && echo base || echo no-base
test -f CLAUDE.md && echo claude-md || echo no-claude-md
ls assets/photos 2>/dev/null
command -v gh >/dev/null && gh auth status 2>&1 | head -3 || echo no-gh
command -v claude >/dev/null || echo no-claude-cli
ls brain/Experience brain/Achievements brain/Projects brain/Skills brain/Profiles 2>/dev/null
```

A folder holding only its `_Template` note is still empty. Show the human a
checklist of what is there and what is missing, then do only the missing
steps. Everything present and the build in step 7 passes: say the generator is
already initialized and stop.

## 2. Python environment

Needs Python 3.10 or newer; an older `python3` stops here with that message.

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r "${CLAUDE_PLUGIN_ROOT}/requirements.txt"
.venv/bin/python -c "import fpdf, PIL, pypdf"
```

On Windows the interpreter is `.venv\Scripts\python`. `cvgen` and the
plugin's hooks pick this folder's `.venv/bin/python` on their own. After a
plugin update that changes `requirements.txt`, run the `pip install` line
again.

If `CLAUDE.md` is missing, copy
`${CLAUDE_PLUGIN_ROOT}/skills/initialize-generator/assets/CLAUDE.md` here: a
plugin's own `CLAUDE.md` is never loaded, and this one tells every later
session that `brain/` is the source of truth. An existing one is left alone.

## 3. The vault

Ask the human which of the two they want:

- **A vault in this folder** (default): `cp -r "${CLAUDE_PLUGIN_ROOT}/brain.example" brain`.
- **A folder inside an Obsidian vault they already keep**: copy the template
  there and link it, so the notes live with the rest of their vault:
  `cp -r "${CLAUDE_PLUGIN_ROOT}/brain.example" "<vault>/<folder>" && ln -s "<vault>/<folder>" brain`.
  The checks resolve wikilinks from that vault's root.

If `brain/` exists, leave it alone. Then fill **`brain/Personal details.md`**
by asking for its rows: name, location, phone, email, LinkedIn URL, GitHub
URL, languages with their level. A field the human does not want on a CV is
left empty, not invented. Check that the LinkedIn and GitHub URLs resolve, the
way the note's own `## Notes` section warns.

Offer, without insisting, to fill **`brain/Research.md`** now (roles wanted,
hard filters, red flags): `cv-da-annuncio` reads it at its first step, and it
can wait until the first ad.

## 4. The career, by interview

The rest of the vault is the career itself. Read `brain/Home.md` first: the
golden rules decide what may be written. Then ask whether the human has an
old CV or a LinkedIn export; if so, read it
(`.venv/bin/python -c "import pypdf,sys; print('\n'.join(p.extract_text() for p in pypdf.PdfReader(sys.argv[1]).pages))" <file>`)
and use it to ask sharper questions: every line of it is confirmed or
corrected before it reaches a note, and its figures are claims to source, not
sources.

Go in this order, one note at a time, each written from its `_Template` note
right after the human confirms its content. The human can stop after any
note; the next run picks up from what step 1 found.

1. **Education and certifications** - rows of `brain/Certifications.md`. A
   course in progress is written as in progress.
2. **Experience** - one `brain/Experience/<Company>.md` per employer, most
   recent first: dates, role, context, stack. Ask what the company does and
   how big the team was; that is what makes the achievements legible.
3. **Achievements** - for each experience, ask what they would point to if
   asked "what did you actually do there?". One note per result: *The fact* in
   plain words, then one formulation under `### Profile: base`, a CV bullet
   that states the fact and nothing more. Link it from the experience note.
4. **Metrics** - every number the human gives goes into `brain/Metrics.md` with
   its source and status before it appears in a formulation. Ask "where does
   this figure come from?" each time; a figure they cannot place goes under
   `## ❌ Numbers you do not have` and the bullet stays without it.
5. **Projects** - personal and open-source work, one note each, with its repo.
   If `gh` is logged in, read the repo to fill *Stack* and set `sincronizzato:`
   to today; otherwise leave the date empty, so `aggiorna-progetti` syncs it later.
6. **Skills** - only now, because a skill needs evidence and the evidence is
   the notes above. For each skill the human names, find the achievement or
   project that proves it: a central one gets a note in `brain/Skills/`, the
   rest a row of the registry in `brain/Skills/_Index.md`. A skill with no
   proof is not written in either; say so, and let the human decide whether it
   goes under *declared without evidence* with today's date.
7. **The base profile recipe** - `brain/Profiles/base.md` with `tag_cv: base`:
   who it is for, headline and summary, the three skill slots, the
   achievements in order of relevance, what is left out. Propose it from the
   notes, and write it once the human agrees.

Every formulation and the summary go through `humanize-writing`, if
available, before they are written (golden rule 6). The hook on
`brain/Skills/`, `brain/Achievements/` and `brain/Projects/` reports problems
as each note is saved: fix what it says before the next note.

## 5. The base profile

If `profiles/base/` is missing: `mkdir -p profiles && cp -r "${CLAUDE_PLUGIN_ROOT}/profiles.example" profiles/base`.

Copy into `profiles/base/content.json`, from `brain/Personal details.md`:
`name`, `contacts` (location, phone, email, LinkedIn, GitHub, in that order,
dropping a line the human left empty) and `languages`. The PDF file names are
taken from `name` (`<Name>_CV_EN.pdf`), so it must be the one the human wants a
recruiter to read.

If `brain/Profiles/base.md` exists, fill every other field from it the way
`cv-da-annuncio` writes a pair - read its *Repo mechanics* section: title and
summary from the recipe, bullets copied verbatim from the formulations it
names, education from `brain/Certifications.md`, skills as the slots list
them. Nothing is authored in the JSON; a field the vault does not cover is
removed from the example, not invented. Then run `controlla-vault` before the
build.

If the interview stopped before the recipe, every other field stays a
placeholder and is said to be one.

No mirror is created. English is built by default; a second language is a
`profiles/base/mirror_<lang>.json` written from the vault, then
`LANGS="en <lang>" cvgen build` (`${CLAUDE_PLUGIN_ROOT}/docs/adr/0001`).

## 6. Photo (optional)

Ask whether the designed layout should carry one. If yes, take the path the
human gives and copy it to `assets/photos/photo.<ext>` (`.jpg`, `.jpeg`,
`.png`, `.webp`; any aspect ratio, it is cropped to the circle), and point
`"photo"` in `profiles/base/content.json` at it. If no, set `"photo": ""`: the
designed layout is built without one, and the ATS layout never has one.

## 7. Prove it builds

```bash
PY="$PWD/.venv/bin/python"; (cd "${CLAUDE_PLUGIN_ROOT}" && "$PY" -m pytest -q -p no:cacheprovider)
cvgen build
ls output/base/
```

The tests pass and `output/base/` holds `<Name>_CV_EN.pdf` and
`<Name>_CV_EN_ATS.pdf`. A `[WARNING]` line on stderr or exit 1 is read and
fixed, not reported as done: with placeholders, a clipped layout means a
contact or language line too long for the sidebar; with a filled profile, cut
by the *Cutting rule* of `cv-da-annuncio` and record the cut in
`brain/Profiles/base.md` under *Deliberately left out*. Open the designed PDF for the human
(`open` on macOS, `xdg-open` on Linux) so they see their name on it.

## 8. Prove nothing personal is tracked

Only when the folder is a git repository (`git rev-parse --is-inside-work-tree`);
otherwise there is nothing to track and this step is skipped. A repository with
no `.gitignore` gets one listing `brain`, `profiles`, `output`,
`assets/photos`, `.venv` and `config.local.toml`, without a trailing slash.

```bash
git status --porcelain
for p in brain profiles output assets/photos .venv; do
  git check-ignore -q "$p" || echo "NOT IGNORED: $p"
done
```

`git status` must list nothing under `brain`, `profiles/base/`, `output/` or
`assets/photos/`, and the loop must print nothing - one path per call, because
`check-ignore -q` with several paths succeeds when any one of them is ignored.
Each path is checked as written, symlink or folder: the rules have no trailing
slash, because `brain/` would not match a symlink, and a path inside a symlink
(`profiles/base` when `profiles` links into `private/`) cannot be checked at all. If anything
prints, stop and say so: the `.gitignore` was changed, and fixing it comes
before anything else.

## 9. The optional tools

Only report these; installing them is the human's call.

| Tool | Needed by | Check |
|---|---|---|
| `gh`, logged in | `evidenze-da-repo`, `aggiorna-progetti`, the `esploratore-repo` agent: they read the GitHub repos as evidence | `gh auth status` |
| `claude` CLI | `aggiorna-progetti.sh`, the monthly unattended run: a cron or launchd line `GITHUB_USER=<github-user> CVGENERATE_HOME="<this folder>" "${CLAUDE_PLUGIN_ROOT}/scripts/aggiorna-progetti.sh"` (`cvgen` is on the PATH only inside Claude Code, never in a scheduler; the plugin path changes with each plugin update, so the line is re-pointed after one) | `command -v claude` |
| Web search in the session | `indagine-azienda` | - |

The GitHub user the skills ask for is the one in the GitHub row of
`brain/Personal details.md`; once written there, they stop asking.

## 10. Report

One short list: what was created, what was already there, which vault notes
the interview wrote and where it stopped, what is still a placeholder, the
numbers left without a source, what is optional and missing. End with the next
step: if the interview stopped early, run this skill again to resume it;
otherwise paste a job ad and let `cv-da-annuncio` take it from there.
