---
name: cv-da-annuncio
description: Tailor the CV to a specific job ad using the brain/ vault as the source of truth, then generate the PDFs. Use when the user pastes a job ad or asks for a CV for a company or role - "fammi il CV per questo annuncio", "candidatura", "adatta il CV", "mi candido a", "job ad", "tailor my CV", "apply to this role" - and when updating an existing profile after a change to the vault.
---

# CV from a job ad

`brain/` is the source of truth about this person's career. `profiles/*/content.json`
and `profiles/*/mirror_*.json` are **output**. A fact is written once, in the vault.

This skill owns the *procedure* and the *repo mechanics*. It does not restate the
rules - those live in the vault and are read from there at the step that needs
them. If you discover a new constraint while working, write it in `brain/Home.md`,
not here.

If `brain/` does not exist yet, stop and say so: copy `${CLAUDE_PLUGIN_ROOT}/brain.example/` to
`brain/` and fill it in first. Without the vault there is no source of truth, and
authoring CV content straight into the JSON is exactly what this system exists to
prevent.

## Which note to read at which step

| Step | Read first |
|---|---|
| Judging a keyword, choosing how to spell it | `brain/Skills/_Index.md` (the alias table) |
| Any number that goes in the CV | `brain/Metrics.md` |
| Deciding something is missing | `brain/Gaps.md`, then the actual repos |
| What a profile is made of | `brain/Profiles/<name>.md` |
| A bullet's wording | the `Achievements/` or `Projects/` note - formulations are stored verbatim |
| Layout limits, golden rules | `brain/Home.md` |
| Ad structure | `brain/Ads/_Template ad.md` |

## Repo mechanics (the part the vault does not know)

- **Two files, always together.** `profiles/<TAG>/content.json` is English;
  `profiles/<TAG>/mirror_<lang>.json` is a **full mirror** in another language,
  not a string cache. When a profile has a mirror, write both in the same pass.
- **The mirror is authoritative for its language.** The translated PDF rebuilds
  `work_experience` and `education` from the mirror alone, and
  `personal_projects` by index (`${CLAUDE_PLUGIN_ROOT}/src/mirror.py` declares every field). An entry
  missing there does not fall back to English - it vanishes from that PDF.
- **Write the mirror from the vault, not through a translator.** If the vault is
  written in that language, the stored formulation *is* the text. There is no
  machine translation (`${CLAUDE_PLUGIN_ROOT}/docs/adr/0001-mirrors-are-written-not-translated.md`):
  a missing mirror for a requested language stops the build with an error.
- **Skill lists are never translated** (`skills_primary`, `skills_secondary`,
  `skills_tertiary`, `name`, project titles, links). They stay as written, and
  the PDF always takes them from the content file: a different value in the
  mirror is dead, and the shape check reports it.
- **The three skill slots are positional, not categories.** `skills_primary` is
  whatever the profile leads with - it owns the section title and gets the accent
  pills. Set the visible labels in `headers` (`header_primary`,
  `header_secondary`, `header_tertiary`).
- **The PDFs land in `output/<TAG>/`** as `<Name>_CV_<LANG>[_ATS].pdf`, two per
  language (designed and ATS), the stem taken from the CV's `name`; the untagged
  profile is `output/base/`. Anything else written for that candidacy - a cover
  letter, the text for a form - goes in the same folder. The tag is the folder,
  never the file name.
- **Build with `cvgen build <TAG>`**. It checks the content file against
  its mirrors, builds every variant, and exits 1 on a missing or drifted mirror
  or a clipped layout (the `[WARNING]` lines on stderr say which). English is
  built by default; `LANGS="en it"` adds a language whose mirror exists. The
  designed layout is built without a photo when `assets/photos/` has none.
- It also prints `[SPACE]` lines with the room left in each column. Read them
  before proposing to add anything: 2 mm left means no new bullet fits.
- **Verify the keyword table against the artifact**, not against the vault:
  `cvgen check_keywords.py brain/Ads/<company>.md <TAG>` extracts
  the text of the ATS PDFs and reports which claimed keywords are really there.
  A row describing a capability rather than a searchable string is marked
  `sì (concetto)` in the note's last column and is listed, not matched.
- One page is a hard limit for the designed layout (auto page break is off).
  The ATS variant running to two pages is correct.

## Procedure

1. **Get the full text of the ad.** If given a URL, try to read it. If what comes
   back is partial, behind a login, or visibly truncated, stop and ask for the
   text. Never work from a summary: the keyword table depends on exact strings.
2. **Create `brain/Ads/<company>.md`** from the template and paste the raw
   text first, before any analysis, so the analysis stays checkable against it.
   Then, still before the keyword table, run **`indagine-azienda`**: it checks
   the company for body rental and employer reputation and writes the company
   section of the note. On a 🔴 it stops for the human's answer; on 🟢 or 🟡
   continue here.
3. **Extract the keyword table.** Every acronym goes through the alias table.
4. **Verify every ❌ and 🟡 against the real code** - this is the
   `evidenze-da-repo` skill, which owns the procedure: alias table first, then
   the repos (private included), then the vault gets the verdict. Do not write
   into `Gaps.md` from here. If a `Projects/` note's `sincronizzato:` date is
   older than ~3 months, that skill resyncs it.
   The CV is not the measure of what this person can do - the repos are.
5. **Pick the starting profile** and select achievements by keyword coverage, not
   chronology. Order them the same way.
6. **CHECKPOINT 1 - stop and present**, before writing a single line of JSON:
   the keyword table, the chosen achievements and their order, what is cut to
   make room, the honest gap to declare, and a list of `number → row in
   Metrics.md` for every figure that will appear. A number without its row does
   not go in. Wait for the answer.
7. **New wording goes in the vault first.** If no stored formulation fits, add it
   to the achievement's note under "Formulations", labelled with the profile it
   serves, then use it. Never author a bullet straight into the JSON.
8. **Write the pair.** Copy the profile's folder to `profiles/<COMPANY>/`, apply
   the deltas to `content.json`, and write every `mirror_<lang>.json` to match.
9. **Audit, then build.** `controlla-vault` first - it checks every figure
   against `brain/Metrics.md` and every skill against its evidence, which is
   cheaper before the PDFs exist than after. Then
   **`cvgen build <COMPANY>`**; on exit 1, cut and rerun - see below.
   Then run `check_keywords.py` against the ad's note: a keyword the note claims
   but the PDF does not contain is an inconsistency, and inconsistencies get
   resolved, not chosen - either the exact string goes in the CV, or the claim
   comes out of the note.
10. **Close the loop:** promote to the profile (below), record real gaps as
    rows of `brain/Gaps.md`, add the row to `brain/Ads/_Index.md` with
    `esito: da candidare`, and note interview prep in the ad's note. Every
    write follows golden rule 7 of `brain/Home.md`: rewrite the current state
    in the fact's one home, link only parent and proof.
    When `brain/Open questions.md` holds more than five open questions,
    propose a `grilling` session (if available) to close them.
11. **CHECKPOINT 2 - deliver:** the PDFs, the honest gap to say out loud at
    the interview, the gaps that emerged. This is a handover, not an approval.
12. **Always end with `consegna`.** Every generated CV goes through the gate.
    `consegna` is user-invoked only (`disable-model-invocation`), so the Skill
    tool refuses it and its steps must not be replayed by hand. Close the
    handover with the exact command, `/consegna <TAG>`, as the last line - not
    as an option.

## Cutting rule

One page is fixed, and a wrapped line costs ~4.5 mm. When `build.sh` reports an
overflow: drop the lowest-coverage sidebar pill first - a pill is not a fact -
and only then the bullet covering the fewest of this ad's keywords, oldest first
on a tie. Rewriting shorter is allowed, but a reworded bullet goes through the
vault like any other (step 7).

## Promotion rule

The profile always reflects the state of the art, so after every candidacy:

- **Form rises to the profile**: a better formulation, a newly found achievement,
  a skill promoted with its evidence, a sharper title. True regardless of who
  reads the CV.
- **Order stays in the instance**: which achievements are in, which are out, in
  what sequence, which keywords are chased. Driven by this ad only.

Worked example: for an ad that asked for ERP integrations, re-enabling the ERP
achievement is *order* - the next ad will not ask for it. Putting a newly
finished AI degree first is *form* - it holds for any AI role.

Rewrite `brain/Profiles/<name>.md` so it shows the profile as it now stands -
slots, order, formulations - with what rose folded in. The ad's note keeps the
rest; the profile carries no section per candidacy.

## Failure modes to avoid

- Editing a JSON without its mirror. The translated PDF goes stale, or loses an entry.
- Trusting `brain/Gaps.md` over the repos.
- Writing a number not in `brain/Metrics.md`. Precision counts too: installs,
  active users and downloads are three different claims.
- Claiming a skill whose `Skills/` note links no evidence.
- Blurring hobby and profession. A language used for fun is written as such.
- Copying a vault rule into this file instead of reading it from the vault.
