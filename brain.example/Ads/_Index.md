---
tipo: indice
tag: annuncio
---

# Application index

Every tailored application has its own tag, and therefore its own
`content_<TAG>.json`, its own translation mirror and its own PDFs. This table is
the only thing keeping `assets/` and `output/` readable: **if it stops being
updated, ten applications from now nobody will know which PDF went to whom.**

The row is written by the `cv-da-annuncio` skill on delivery. The outcome you
update by telling it — nothing is chased here, this is not a CRM.

| Company | Role | Date | Starting profile | Tag | Outcome |
|---|---|---|---|---|---|
| [[Ads/...]] | | | [[Profiles/...]] | `TAG` | da candidare |

## Outcome legend

`da candidare` · `inviata` · `colloquio` · `offerta` · `rifiutata` · `nessuna risposta`

## A note on tags

The tag is the name of the **folder**, not of the file: `content_ACME.json`
produces `output/ACME/Your_Name_CV_IT_ATS.pdf`, and the untagged profile goes to
`output/base/`. The file names inside every folder are the same.

That keeps the tag away from the recruiter, and it moves the risk: every CV is
called the same, so sending the wrong one no longer shows in the name — only in
the content, which is too late. **Check which folder you attach from**, not what
the file is called.

One tag per company, not per profile.
