---
tipo: indice
---

# Second brain — CV

This vault is the **source of truth** about your career. `assets/content*.json`
is not where the CV "lives" any more: it is an **output** generated from here.

The rule everything else rests on: **a fact is written once, here.** If a number
shows up in two CVs with two different values, it gets fixed in this vault, not
in the JSON.

## How it is organised

| Folder | What it holds | Tag |
|---|---|---|
| `Experience/` | One file per employer: dates, role, context | `#esperienza` |
| `Achievements/` | One file per single result, reusable across CVs | `#achievement` |
| `Projects/` | Personal and open-source projects | `#progetto` |
| `Skills/` | One note per skill: level, ATS aliases, evidence | `#skill` |
| `Profiles/` | The CV recipes (which achievements go in, and how) | `#profilo` |
| `Ads/` | One file per tailored application | `#annuncio` |

Cross-cutting notes: [[Personal details]], [[Metrics]], [[Certifications]],
[[Gaps]], [[Open questions]], [[Skills/_Index]], [[Ads/_Index]].

## The part that makes this vault worth keeping

An achievement **is not a sentence**: it is a fact, plus its *formulations*. The
same piece of work has a frontend version and a backend version, both true, both
already written.

When a new CV is needed nothing gets rewritten: you pick which formulation to use.

## Who decides what

This vault holds the **decisions**: which fact is true, which formulation to use,
what goes into a CV and in what order. The **execution** — writing the JSON,
building the PDFs, checking that nothing was clipped — belongs to the
`cv-da-annuncio` skill in `.claude/skills/`. Those steps are deliberately not
described here: described in two places, they would drift apart, and this is the
file you open first.

## Workflow A — updating a fixed profile

1. Update the achievement's note (the fact, not the JSON)
2. Open the `Profiles/` note to see which achievements go in and which
   formulation they use
3. Decide what changes and what stays

Then the execution: the skill carries the formulation into the files and rebuilds.

## Workflow B — a tailored application

1. Create `Ads/<company>.md` from [[Ads/_Template ad]]
2. Paste the ad **in full** — the exact keywords matter more than the meaning
3. Compare them against [[Skills/_Index]]: what you really have, what is an
   alias, what is missing
4. Before declaring a gap, **look at the repos** (golden rule 4)
5. Pick the achievements covering the most keywords and order them by coverage
6. What is genuinely missing goes to [[Gaps]], the application to [[Ads/_Index]]

Then the execution: the skill writes `content_<TAG>.json` and its translation
mirror, builds the PDFs and stops if anything overflows.

## Technical limits to respect (learned the hard way)

These are not aesthetic preferences: they are the points past which the PDF
breaks silently.

- Sidebar pills: **max ~38 mm** (Arial 8pt) or they overflow the column
- Sidebar section titles: **max ~46 mm**
- Main column: **max 292 mm**; past 297 the text is cut with no error
- Every wrapped bullet line costs **~4.5 mm**
- Photo: always recompress — a 1.9 MB PNG inflates the PDF to 2.5 MB
- A two-column layout is an ATS risk: for job portals use `--ats`

These no longer need checking by eye: `scripts/build.sh <TAG>` exits non-zero if
the content overflows or if the translation mirror does not match.

Golden rules 1 and 2 are not checked by eye either:
`scripts/check_numbers.py` refuses a figure that is not in [[Metrics]], and
`scripts/check_evidence.py` a skill with no evidence or a dead wikilink.

## Golden rules

1. **Never invent a metric.** If a number is not in [[Metrics]] with its source,
   it does not go in the CV. A bullet with no number beats an invented one.
2. **Every declared skill has evidence.** If a note in `Skills/` links no
   achievement and no project, that skill does not go in the CV.
3. **Inconsistencies get resolved, not chosen.** If two CVs say different things
   about the same fact, it goes to [[Open questions]] until you know which is true.
4. **Before declaring a gap, look at the code.** The CV is not the measure of
   what you can do — the repos are. Three automated CV reviews in a row can flag
   "testing is missing" when the testing was there all along.
5. **Professional and personal do not blur.** A language you use as a hobby is
   written as such. An ambiguity on the CV surfaces at the first interview.
