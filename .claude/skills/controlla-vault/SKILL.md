---
name: controlla-vault
description: Audit the vault and the generated CVs against the golden rules in brain/Home.md - every figure traceable to Metrics, every skill backed by an evidence, no dead links, no drift between a content JSON and its mirrors - then triage what comes out. Use before sending a candidacy, after a session of vault edits, after evidenze-da-repo, and when asked to "controlla il vault", "audit", "è tutto coerente?", "check the CVs", "verifica le regole d'oro", "verify the golden rules".
---

# Audit of the vault

`brain/Home.md` states seven golden rules. Four of them can be checked by a
machine, and this skill owns running them and - the part a script cannot do -
deciding what each finding means.

It does **not** generate PDFs. If the audit ends in an edit to a JSON pair, the
rebuild goes through `scripts/build.sh <TAG>` (see `cv-da-annuncio`), because a
JSON edited without a rebuild is a CV that says one thing and ships another.

## The three checks

```bash
python scripts/check_numbers.py     # golden rule 1: every figure in Metrics.md
python scripts/check_evidence.py    # golden rules 2 and 7: evidence, sediment
python scripts/check_shape.py profiles/<TAG>/content.json \
                              profiles/<TAG>/mirror_<lang>.json
```

`check_shape.py` is per pair and `build.sh` only runs it for the profile it is
building, so **the audit is the only place every pair gets compared.** Run it for
each `profiles/*/content.json` and each of its mirrors, `profiles/example/`
excluded.

| Check | Catches | Does not catch |
|---|---|---|
| `check_numbers` | an invented figure, an inflated one (`over 4` where the table says exactly 4) | a real figure attached to the wrong fact - matching is by digits, not by meaning |
| `check_evidence` | a dead wikilink, a `Skills/` note linking no achievement or project, a skill string no note and no index line knows about, a stale `sincronizzato:`; and, reported only, **sediment** (rule 7): a note linking the same note twice, linking an ad from outside `Ads/`, or keeping dated sections | whether the evidence is any good |
| `check_shape` | an entry added, removed or split on one side only; a value the mirror carries for a field no PDF reads from it (reported, not failed) | a reworded bullet - shape, not wording |

What no script covers, and the audit still has to look at by eye: whether a
formulation still matches the achievement note it came from, and whether
`brain/Ads/_Index.md` has a row per candidacy with an outcome.

## Triage - the part that is not mechanical

Every finding resolves in exactly one way, and the choice is the work:

| Finding | Resolution |
|---|---|
| A figure not in `Metrics.md` | add the row **with its source**, or take the figure out of the CV. Never add the row by reading the number off the CV: that is inventing a source |
| A skill with no evidence | link the evidence, or record in `brain/Open questions.md` that it is missing (then it is tracked, not an error), or drop it from the CV |
| A skill string the vault ignores | give it a note with its evidence, or add it to the list under "Skills declared without a note" in `brain/Skills/_Index.md`. The registry is the vault's, so the fix is in the vault |
| Sediment in a note | rewrite it to its current state, by [`SEDIMENT.md`](SEDIMENT.md). It never blocks a candidacy: batch it, and propose it at the checkpoint like any other edit |
| A pair out of shape | fix the JSON **and its mirror in the same pass**, then rebuild. The mirror is authoritative for its language: an entry missing there vanishes from that PDF |

Golden rule 3: **an inconsistency gets resolved, not chosen.** Two CVs saying
different things about the same fact is not a style difference - it goes in
`brain/Open questions.md` until the truth is known.

A stale `sincronizzato:` or a suspected gap is not this skill's to answer: hand
it to `evidenze-da-repo`, which looks at the code.

## Procedure

1. **Run the three checks**, `check_shape.py` once per pair. Collect, do not fix
   yet: a finding in one file is often the same decision as a finding in three.
2. **Classify** each one into the table above. Say which rule it violates.
3. **CHECKPOINT - present before editing**: the findings, the proposed
   resolution for each, and explicitly the ones that are **decisions for the
   human** (is this figure true? is this skill really claimable?). A number
   without a source and a skill without an evidence are not for an agent to
   settle. Wait for the answer.
4. **Apply**, vault first. A fact changes in `brain/`, and only then in the JSON
   pair that renders it.
5. **If a JSON pair changed**, rebuild with `scripts/build.sh <TAG>` and, for a
   tailored CV, re-run `python scripts/check_keywords.py brain/Ads/<company>.md <TAG>`
   - the PDFs in `output/` must match the JSONs.
6. **Re-run the three checks** and report the before/after count.
7. **Hand over:** what was fixed, what is now tracked in `Open questions.md`,
   what is waiting on `evidenze-da-repo`, and whether every check is green.

## A red check is not always a bug

Two states are legitimate and must not be "fixed" to get green:

- **A tracked exception.** A skill with no evidence that says so in its note and
  has a row in `Open questions.md` is reported, not failed. That is golden rule 3
  working: the hole is known.
- **A decision recorded as such.** A pill kept in the CV on purpose, with no
  achievement behind it, belongs in a registry section of `Skills/_Index.md` with
  its date and reason. What must never happen is registering a skill *as
  evidenced* when the evidence column would be empty.

The rows of `Gaps.md` are verified absences, each with its date: they are the
backlog, not audit findings. A metric the vault has closed as unavailable is an
answer, not an open question. Anything else that is red is either a vault edit
or a CV edit, never a script edit.

## Failure modes to avoid

- Making a check green by editing the script, the allowlist or the note's claim
  instead of the CV. The checks exist to be uncomfortable.
- Editing a content JSON without its mirror, or either without rebuilding.
- Inventing a source for a figure to satisfy `check_numbers.py`.
- Deciding, rather than resolving, an inconsistency between two CVs.
- Treating a `weaker` line from `check_numbers.py` as a bug: understating a
  figure is allowed, and often the right call.
- Reopening questions the vault has already closed as unavailable.
