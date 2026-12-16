---
name: nuovi-repo
description: "Trigger: nuovi repo, repo nuovi, analizza i miei nuovi repository, aggiungi repo al vault, new repos, add my repos to the vault. Find GitHub repos with no brain/Projects/ note, analyze them, write the notes."
license: Apache-2.0
metadata:
  version: "1.0"
---

## Activation Contract

Load when the human asks to find their new GitHub repositories and add them to
the vault, or when the `aggiorna-progetti` report lists `Repos without a note`
and the human wants notes for them. Refreshing notes that already exist is
`aggiorna-progetti`'s job, not this one.

`<github-user>` below is the account that owns the repos: `GITHUB_USER=` in the
prompt, or ask for it.

## Hard Rules

- Obey golden rules 1, 2, 5 and 7 in `brain/Home.md` and the section *Writing back into the vault* of `${CLAUDE_PLUGIN_ROOT}/skills/evidenze-da-repo/SKILL.md`.
- Write only in `brain/Projects/`, `brain/Metrics.md`, `brain/Open questions.md` and under `## Evidence` of existing `brain/Skills/` notes. Never touch `profiles/` or `output/`.
- Never write `## Formulations`: CV bullets are the human's call.
- Create a note only for a repo the human picked at the checkpoint.
- Per-repo agents return findings, never verdicts. Never read `.env` or other secrets.
- Every claim in a note has a `file:line` proof. Fork code by others is never claimed: write the boundary.
- Never commit or push.

## Decision Gates

| Repo is | Do |
|---|---|
| fork with no own commits, archived, or a course/tutorial copy | list it in the checkpoint as `skip`, do not analyze |
| fork with own commits | analyze; the note states the upstream boundary |
| one-commit spike or empty | list as `skip`, the human may override |
| subfolder of a repo that already has a note | propose `percorso:` on a new note, never merge into the old one |

## Execution Steps

1. **Known repos**: collect `repo:` (or legacy `link:`) from every `brain/Projects/*.md`.
2. **Inventory**: `gh repo list <github-user> --limit 200 --json name,visibility,primaryLanguage,pushedAt,createdAt,isFork,isArchived,description`. Candidates = repos no note points to, newest `pushedAt` first. If the human gave a date, keep only repos pushed after it.
3. **CHECKPOINT**: show a table (name, language, visibility, last push, description, proposal `analyze`/`skip` per the gates). Stop and wait for the human's pick.
4. **Fan out**: one `general-purpose` agent per picked repo (`esploratore-repo` only greps keywords), all in one message, with the brief in `assets/brief-agente.md`. Use `<WORKDIR>` = session scratchpad.
5. **Write**, centrally, one note per repo from `assets/nota-progetto.md`, `sincronizzato:` = today. Numbers go to `Metrics.md` first with source and date. A dependency with an import site whose `Skills/` note exists gets a wikilink under `## Evidence`; a skill with no note goes to the report, not a new note. Open questions go to `Open questions.md`.
6. **Check**: `cvgen check_evidence.py`; fix only what this run broke. Remove the clones from `<WORKDIR>`.

## Output Contract

Final message in the human's language, short:

- `Created`: note path and one line on what the project is;
- `Skipped`: repo and reason;
- `To decide`: skills without a note, Formulations worth writing, questions added to `Open questions`;
- `Errors`: failed clones with the error;
- reminder that the changes are in the vault's working tree, to review with `git diff`.

## References

- `assets/brief-agente.md`: the brief for each per-repo agent.
- `assets/nota-progetto.md`: the note template.
- `${CLAUDE_PLUGIN_ROOT}/skills/aggiorna-progetti/SKILL.md`: the sibling that refreshes existing notes.
