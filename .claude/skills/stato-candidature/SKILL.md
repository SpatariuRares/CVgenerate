---
name: stato-candidature
description: Reconcile brain/Ads/_Index.md against what is actually on disk and in git - a row per candidacy, a tag per folder, the expected PDFs per tag, no orphans - and report where they disagree. Use when asked "stato delle candidature", "cos'e' rimasto in sospeso", "quale PDF e' andato a chi", "riconcilia l'indice", "che candidature ho aperte", "what did I send where", and after a run of candidacies.
---

# State of the candidacies

`brain/Ads/_Index.md` says it plainly: it is the only thing keeping
`profiles/` and `output/` readable - if it stops being updated, ten candidacies
from now nobody will know which PDF went to whom. Nothing else checks that table
against the files it describes.

This skill does that one thing. `controlla-vault` names it as the hole it does
not cover - whether `brain/Ads/_Index.md` has a row per candidacy with an
outcome - and leaves it to the eye.

**It is not a CRM, and the index says so: the outcome is updated by telling it,
nothing is chased.** An outcome is the human's to set, always. This skill never
invents one, never nudges, never asks whether it is time to follow up on
something. It reports where the record and the reality disagree, which is a
different job and the only one worth automating.

## What is supposed to be true

| Invariant | Why it matters |
|---|---|
| Every ad note is linked from one row, or more | two rows for one note is fine - one company, two roles |
| Every row has an outcome from the legend | a row without one is a candidacy whose state is lost |
| Every candidacy tag has `profiles/<TAG>/content.json`, a mirror per extra language it was built in, and `output/<TAG>/` with two PDFs per language | the folder is what gets attached, and an incomplete folder is an accident waiting to be sent |
| Every folder in `output/` is a candidacy tag or a fixed profile | `base` and any other profile you keep are not candidacies |
| A row with outcome `non candidato` has no tag and no PDFs | it is the one outcome that exists without an artefact |
| The PDFs match their JSON pair | PDFs are deterministic: same content, byte-identical output. A rebuild that dirties `git status` means the committed PDF is not what the JSON says |

## Inventory

Run from the repo root. Set `PROFILES` to the fixed profiles you keep (the ones
that are not candidacies); a tag can be in both lists if candidacies were sent
under a profile's own tag.

```bash
PROFILES="base"

tags_index()    { grep -o '`[A-Z0-9_]\+`' brain/Ads/_Index.md | tr -d '`' | grep -vx TAG | sort -u; }
tags_profiles() { ls profiles/*/content.json | sed 's|profiles/||; s|/content\.json||' \
                  | grep -v example | sort -u; }
tags_output()   { ls -d output/*/ 2>/dev/null | sed 's|output/||; s|/||' | sort -u; }
known()         { tags_index | cat - <(tr ' ' '\n' <<<"$PROFILES") | sort -u; }

echo "— in output/, in no row and not a profile:";      comm -23 <(tags_output) <(known)
echo "— in a row, with no content JSON:";               comm -23 <(tags_index) <(tags_profiles)
echo "— a content JSON in no row and not a profile:";   comm -23 <(tags_profiles) <(known)

echo "— PDFs per tagged folder (two per language expected):"
for t in $(tags_output); do
  echo "  output/$t/: $(ls output/$t/*.pdf 2>/dev/null | wc -l | tr -d ' ')"
done

echo "— an ad note no row links:"
for f in brain/Ads/*.md brain/Ads/Archive/*.md; do [ -f "$f" ] || continue
  b=$(basename "$f" .md); case "$b" in _*) continue;; esac
  grep -q "\[\[Ads/\(Archive/\)\?${b}[]|]" brain/Ads/_Index.md || echo "  $b"; done
```

Then read the outcome column by eye against the legend. If `output/` is under
version control, `git log --oneline -- output/<TAG>/` gives the date a
candidacy's PDFs were really committed - the only hard evidence of what was sent
and when. The `data:` in a note is when the ad was read.

To check a tag's PDFs still match its JSON, rebuild it and look at git:

```bash
scripts/build.sh <TAG> && git status --porcelain output/<TAG>/
```

Silence means the committed PDFs are exactly what the JSON pair renders. Output
means they drifted - the JSON was edited and never rebuilt, and the folder
contains a CV that says something the vault no longer says.

## Triage

| Finding | Resolution |
|---|---|
| A folder in `output/` nothing links | it is either a candidacy that never got a row - add the row with its real outcome - or an abandoned one. Say which, and let the human decide before deleting anything in `output/`: those files are the record of what was sent |
| A row with no content JSON | the row is ahead of the work, or the tag is misspelled. A misspelling is the likelier one and the cheaper to fix |
| A folder short of PDFs | rebuild with `scripts/build.sh <TAG>`. If it will not build, that is a `cv-da-annuncio` problem, not a bookkeeping one |
| An ad note no row links | add the row. If the note was meant to be deleted, delete the note *and* the row - a dead wikilink fails `check_evidence.py` |
| A row whose outcome is not in the legend | ask. An outcome is never inferred, not from a date and not from silence |
| PDFs that drifted from the JSON | rebuild, and re-run `check_keywords.py` for a tailored CV. Never hand-patch a PDF |

## Procedure

1. **Run the inventory.** Collect everything before resolving anything: one
   misspelled tag usually shows up as three findings.
2. **Read the index's outcome column** against its legend, and note which rows
   are still `da candidare` - as a fact about the record, not as a prompt to do
   something about it.
3. **CHECKPOINT - present the reconciliation**: what the index says, what the
   disk says, and the one-line resolution for each disagreement. Mark explicitly
   the ones that are **the human's to answer** - every outcome, and anything
   that would mean deleting from `output/`.
4. **Apply only the bookkeeping**: rows added, tags corrected, folders rebuilt.
   An outcome is written only when the human has said it.
5. **Re-run the inventory** and report what is left.
6. **Hand over:** the state of the record, what disagreed and was fixed, what is
   waiting on an answer. If a pair turned out to be out of shape or a figure
   untraceable, that is `controlla-vault`; if a project note is stale, that is
   `evidenze-da-repo`.

## Known exceptions

Some disagreements are correct and should not be reported as news every time -
a folder in `output/` that holds texts but no PDFs (a LinkedIn profile draft,
say), a candidacy sent under a fixed profile's tag before it had its own, one
note with two rows. Record each one under a `## Known exceptions` heading in
`brain/Ads/_Index.md`, with the reason, and read that section before reporting.

## Failure modes to avoid

- Inventing an outcome. `nessuna risposta` is a decision, and silence is not
  evidence of it.
- Turning this into a follow-up list. The index refuses to be a CRM, and that
  is a choice, not an omission.
- Deleting anything under `output/` to make the inventory tidy. Those PDFs are
  the history of what was sent where.
- Reading a note's `data:` as the date a candidacy was sent. It is the date the
  ad was read; git knows the other one.
- Rebuilding a tag to fix a drift and not re-running `check_keywords.py` on a
  tailored CV.
- Fixing a misspelled tag in the index only, leaving `profiles/` and `output/`
  disagreeing with it.
