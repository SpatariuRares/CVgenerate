# Mirrors are written from the vault, never machine-translated

The pipeline used to draft a missing Mirror through machine translation plus an LLM refinement pass (`generatecv.py --translate`), to be reviewed by hand. We removed that path entirely: a missing Mirror is now an error, and the Mirror is written from the vault, like the content file, through the cv-da-annuncio skill.

The vault holds the stored formulations, so a translation of the English content file is a worse source than the vault itself; when the vault is written in another language, its text already is the Mirror. The path also sent the full CV, contacts included, to a remote endpoint, and it kept two dependencies, an `.env`, and import-time side effects alive for nothing.

## Considered options

- **Keep it behind a flag** for languages the vault does not cover. Rejected: the code would rot unused, and the git history keeps it recoverable.
