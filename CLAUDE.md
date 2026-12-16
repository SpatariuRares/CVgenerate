# CLAUDE.md

**`brain/` is the source of truth about this career. `profiles/*/content.json`,
`profiles/*/mirror_*.json` and `output/*.pdf` are generated from it - never edit
them as the place where a fact lives.**

This repository is the `cvgenerate` Claude Code plugin (`.claude-plugin/`):
`skills/`, `agents/` and `hooks/hooks.json` load from it, as `cvgenerate:<name>`,
with `claude --plugin-dir .` or from its marketplace. The career is read from the
data root (`src/config.py:data_root()`): `CVGENERATE_HOME`, set by `bin/cvgen` and
the hooks to the folder Claude runs in, else this folder.

If `brain/`, `profiles/base/` or `.venv/` does not exist yet, this is a fresh clone: run
the `initialize-generator` skill, which creates only what is missing, interviews for
the career into the vault, and ends with a build.
`brain/` is gitignored; it can also be a symlink to a folder of a larger
Obsidian vault, and the checks resolve links from that vault's root.

To produce or update a CV, use the `cv-da-annuncio` skill: it carries the
procedure, the two files that must always be written together, and
`cvgen build <TAG>` (`bin/cvgen` -> `scripts/build.sh`), the supported way to generate the PDFs: it exits 1 on a
drifted mirror, a missing photo (when required) or a clipped layout.

Twelve skills serve it and stand on their own. Only `consegna` writes a PDF, and
only by rebuilding one:

- `cerca-annunci` finds ads before there is one to paste: `scripts/cerca_annunci.py`
  searches LinkedIn and Indeed through JobSpy and marks what `brain/Ads/` already
  knows. It shortlists against `brain/Research.md`; the human picks, and nothing is
  written into `brain/` for an ad nobody chose.
- `indagine-azienda` checks the company behind an ad for body rental and
  employer reputation, right after the ad is pasted and before any analysis.
  Its criteria live in `brain/Research.md`; a 🔴 stops the application until the
  human decides.
- `consegna` is the gate before anything is attached to a form: it runs every
  mechanical check in one ordered pass, rebuilds the PDFs to prove the ones on
  disk are current, has the application reviewed, and returns a single verdict.
  It decides nothing - every fix it finds belongs to one of the others.
- `evidenze-da-repo` looks at the actual repositories before anything is called
  a gap - in parallel, one `esploratore-repo` agent per repo, when more than two
  are in play.
- `aggiorna-progetti` refreshes every `brain/Projects/` note against its
  repository and lists repositories that have no note.
- `nuovi-repo` finds the GitHub repos no `brain/Projects/` note points to, lets
  the human pick which deserve one, analyzes those in parallel and writes the
  notes - never their `## Formulations`. Existing notes stay `aggiorna-progetti`'s.
- `controlla-vault` checks the vault and the generated CVs against the golden
  rules in `brain/Home.md`.
- `lettera-motivazionale` writes the letter or the form answers into
  `output/<TAG>/`. No script checks the figures in that Markdown - the number
  checks read the JSON pairs only - so they are verified by hand.
- `compila-form` opens the application form in the human's Chrome (Claude in Chrome)
  and fills it from `brain/Personal details.md` and `output/<TAG>/`, after `consegna`.
  It asks for anything the vault does not hold, leaves consents and sensitive questions
  to the human, and never presses the final submit.
- `leggi-risposte` reads the companies' replies in Gmail (read-only) and proposes the new
  outcome of each `_Index.md` row; it writes the row, and puts an interview in Calendar as
  `Interview — <Company>`, only after a yes.
  **When the human says a step of a process happened** (a test done, a call held, a form
  sent), the vault is updated in that same session: the `_Index.md` outcome, the note's
  `esito:` and `**Outcome:**` line, and a row in its `## Interviews` table - then
  `debrief-colloquio` asks how it went.
- `debrief-colloquio` finds those events in Calendar and, once an interview is over, asks
  how it went and writes it into the ad's note (`## Interviews`), routing gaps and open
  questions to their homes in the vault.
- `stato-candidature` reconciles `brain/Ads/_Index.md` with what is on disk. It
  is deliberately not a CRM: an outcome is only ever the human's.

Two agents in `agents/`, both read-only:
`revisore-candidatura` reviews a finished application the way the person
receiving it will, before it is sent; `esploratore-repo` greps one repository for
a list of keywords and returns findings, never a verdict about a gap - that is
decided once, centrally, because an agent that saw one repo cannot tell
"absent" from "absent here".

`leggi-risposte`, `debrief-colloquio` and `cerca-annunci` take the argument `auto` for a
scheduled run (`claude -p "/cvgenerate:leggi-risposte auto"`): report only, nothing written into
`brain/`.

Two hooks in `hooks/hooks.json` run from `scripts/hooks/`: one runs the
number and shape checks the moment a content JSON or its mirror is edited, and
one runs the evidence check the moment a note in `brain/Skills/`,
`brain/Achievements/` or `brain/Projects/` is edited, and reminds golden rule 7
(sediment) on any vault note - scoping the verdict to that note, so one edit
never reports another note's problems. They report; they never decide, and they
fail open.

`.claude/settings.json` denies reading or writing `.env` through the file
tools, in this clone only: a plugin cannot ship permission rules. It does not cover `cat .env` through Bash.

Python code conventions are in `AGENTS.md`; the domain words (profile, mirror,
pair, layout, variant, fit) are defined in `CONTEXT.md`; decisions not to
re-litigate are in `docs/adr/`.
