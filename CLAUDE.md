# CLAUDE.md

**`brain/` is the source of truth about this career. `assets/content*.json`,
`translations/*.json` and `output/*.pdf` are generated from it — never edit them
as the place where a fact lives.**

If `brain/` does not exist yet, copy it from the template: `cp -r brain.example brain`.

To produce or update a CV, use the `cv-da-annuncio` skill: it carries the
procedure, the two files that must always be written together, and
`scripts/build.sh`, which is the only supported way to generate the PDFs
(`generatecv.py` reports a clipped CV with a `print()` and exits 0).

Two skills serve it and stand on their own: `evidenze-da-repo` looks at the
actual repositories before anything is called a gap, and `controlla-vault`
checks the vault and the generated CVs against the golden rules in
`brain/Home.md`. Neither writes a PDF.

Python code conventions are in `AGENTS.md`.
