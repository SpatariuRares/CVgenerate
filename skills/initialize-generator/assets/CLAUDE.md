# CLAUDE.md

This folder holds one career, worked on with the `cvgenerate` Claude Code plugin.

**`brain/` is the source of truth about this career. `profiles/*/content.json`,
`profiles/*/mirror_*.json` and `output/*.pdf` are generated from it - never edit
them as the place where a fact lives.** The golden rules are in `brain/Home.md`.

If `brain/`, `profiles/base/` or `.venv/` does not exist yet, run the
`cvgenerate:initialize-generator` skill: it creates only what is missing.

To produce or update a CV, use the `cvgenerate:cv-from-ad` skill. PDFs are
built only with `cvgen build <TAG>` (`cvgen` is on the Bash PATH while the plugin
is enabled): it exits 1 on a drifted mirror, a missing photo (when required) or a
clipped layout. `cvgenerate:final-check` is the gate before anything is sent.

The plugin's hooks check a JSON pair the moment it is edited, and a vault note in
`brain/Skills/`, `brain/Achievements/` or `brain/Projects/` the moment it is
saved. They report; they never decide.

For a scheduled run, `read-replies`, `interview-debrief` and `find-job-ads`
take the argument `auto`, e.g. `claude -p "/cvgenerate:read-replies auto"`:
report only, nothing written into `brain/`.

Keep `.env` out of this folder's tools: the plugin cannot ship permission rules,
so add `"permissions": {"deny": ["Read(./.env)", "Edit(./.env)", "Write(./.env)"]}`
to `.claude/settings.json` here if the folder holds one.
