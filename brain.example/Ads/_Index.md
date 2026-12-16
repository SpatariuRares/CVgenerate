---
tipo: indice
tag: annuncio
---

# Application index

The gaps that surfaced from applications, verified against the repos, live in
[[Gaps]].

Every tailored application has its own tag, and therefore its own
`profiles/<TAG>/` folder (content file and mirrors) and its own PDFs in
`output/<TAG>/`. This table is the only thing keeping `profiles/` and `output/`
readable: **if it stops being updated, ten applications from now nobody will
know which PDF went to whom.**

The row is written by the `cv-da-annuncio` skill on delivery, and
`stato-candidature` reconciles it with what is on disk. The outcome you update
by telling it — nothing is chased here, this is not a CRM.

| Company | Role | Date | Starting profile | Tag | Outcome |
|---|---|---|---|---|---|
| [[Ads/...]] | | | [[Profiles/...]] | `TAG` | da candidare |

## Outcome legend

`da candidare` · `inviata` · `colloquio` · `offerta` · `rifiutata` · `non candidato` · `nessuna risposta`

`nessuna risposta` is a decision you make, not something silence proves. A note
whose row is closed (rejected, not applied, or sent over a month ago with no
answer) can move to `Ads/Archive/`; its row stays here, linking
`Ads/Archive/<company>` (as a wikilink with the bare name as its label).

## A note on tags

The tag is the name of the **folder**, not of the file:
`profiles/ACME/content.json` produces `output/ACME/Your_Name_CV_EN_ATS.pdf`, and
the untagged profile goes to `output/base/`. The file names inside every folder
are the same.

That keeps the tag away from the recruiter, and it moves the risk: every CV is
called the same, so sending the wrong one no longer shows in the name — only in
the content, which is too late. **Check which folder you attach from**, not what
the file is called.

One tag per company, not per profile.

## Known exceptions

Disagreements between this table and the disk that are correct, each with its
reason, so `stato-candidature` stops reporting them as news. For example: an
`output/` folder that holds texts but no PDFs, or an application sent under a
fixed profile's tag.

-
