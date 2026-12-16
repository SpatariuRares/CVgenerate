# Clearing sediment

Golden rule 7 of `brain/Home.md`: a note shows its current state, a fact has one
home, a link is the note's parent or a proof, once per note. `check_evidence.py`
reports the three ways a note drifts from it as `sediment`. This file is how to
clear them without losing a fact. If the vault is under git (its own repo, or a
folder of a larger one), commit there, one commit per kind of change.

## Dated sections - rewrite the note as it stands

A heading like `### Added on 03/10/2026, from ...` is a diary entry. Fold what
it still says into the note's current sections, then delete it.

- **Keep** every fact that is still true, every verified absence with its date
  (in `Gaps.md` a date lives in a table column, not a heading), every rule
  still in force, and every promotion not yet applied to a JSON - check the
  profile's `profiles/*/content.json` before calling one applied.
- **Drop** how a verdict was reached, corrections of earlier text, lessons, and
  superseded priorities: git keeps them.
- A note above ~15 KB is worth a full rewrite rather than section-by-section
  folding. For several large notes, one subagent per note, in parallel.

## Repeated links and links to ads - make them text

Mechanical: keep the first link to each proof note, turn the rest into the
note's name as plain text; a link to an ad from outside `Ads/` becomes the
ad's name. A `Related:` line keeps only the links that survive, and goes when
none does - it may span several lines.

## Proving nothing was lost

Before committing, compare the words of each changed note against `HEAD` with
links flattened to their names. The only words allowed to disappear are note
names from dropped `Related:` lines. Anything else is text the rewrite lost.

`brain/Skills/_Index.md` is also a registry: `check_evidence.py` reads the first
column of its alias and "Registry" tables and the list under "Skills declared
without a note". Save `index_spellings(vault)` before editing and diff it after.
Only prose fragments the parser misread may vanish; a real skill spelling may
not, and the first column of those tables stays verbatim.

## Archiving closed ads

An ad note moves to `brain/Ads/Archive/` when its row in `Ads/_Index.md` says
rejected, not applied (the human's choice), or sent more than a month ago with
no answer. A `da candidare` row stays: whether it is still alive is the human's
call. Move with `git mv`, then rewrite `[[Ads/X]]` to `[[Ads/Archive/X|X]]`
across the whole Obsidian vault, not only `brain/`.

## Traps already met

- When `brain/` is one folder of a larger Obsidian vault, a link like
  `[[10_Projects/Something/plan]]` points into the enclosing vault. It resolves;
  keep it.
- In zsh, `$b[` in a shell loop is an array subscript: write `${b}`.
- A regex that eats the whitespace before `→ [[...]]` joins two lines. Read the
  diff for lines that start with `.` or `,`.
