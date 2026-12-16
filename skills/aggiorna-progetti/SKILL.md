---
name: aggiorna-progetti
description: Monthly refresh of every brain/Projects/ note against its GitHub repo - clone, read what changed since `sincronizzato:`, rewrite the facts that moved (stato, stack, dimensions), and list repos that have no note. Runs unattended once a month via scripts/aggiorna-progetti.sh; use it by hand when asked "aggiorna i progetti", "sync progetti", "cosa è cambiato nei repo", "refresh the project notes".
---

# Monthly refresh of the project notes

The `Projects/` notes go stale because nobody re-reads the repos between
candidacies. This skill re-reads them once a month, unattended, and writes back
only facts. It is `evidenze-da-repo` without a keyword list: the question is
not "is X there" but "what changed since the note was written".

**Nobody is watching the run.** There is no checkpoint to stop at, so every
edit must be one the human would accept without being asked. When in doubt,
do not edit: put it in the report.

`<github-user>` below is the account that owns the repos: `GITHUB_USER=` in the
prompt that launched the run, or ask for it when run by hand.

## Rules that govern every write

Read before starting, and obey: golden rules 1, 5 and 7 in `brain/Home.md`, and
the section *Writing back into the vault* of
`${CLAUDE_PLUGIN_ROOT}/skills/evidenze-da-repo/SKILL.md`. In short:

- a note describes today: rewrite the line that changed, never add a dated
  section or an "update of ..." paragraph;
- a number (modules, tests, downloads, stars) goes to `brain/Metrics.md` with
  its source and date first; a count already in `Metrics.md` is realigned there;
- `sincronizzato:` becomes today only on notes whose repo was really read.

**Never edit** `## Formulations`, decisions written by the human (lines such as
"⛔ NOT an evidence", "declared by the human"), `profiles/`, `output/`, or
anything outside `brain/Projects/`, `brain/Metrics.md` and
`brain/Open questions.md`. If a change makes a formulation false (a dependency
it names is gone, a number it cites moved), write it in `Open questions.md` and
in the report: the CV is the human's call.

Never commit or push. The run leaves its edits in the working tree of the
vault, where the human reviews them with `git diff`.

## Procedure

1. **List the notes.** Every `brain/Projects/*.md` with `repo:` in the
   frontmatter. Note the repo, `percorso:` if any, and `sincronizzato:`.
2. **Inventory GitHub:**
   `gh repo list <github-user> --limit 200 --json name,visibility,primaryLanguage,pushedAt,isFork,isArchived,description`.
   A note whose repo has `pushedAt` older than its `sincronizzato:` has nothing
   new: skip the clone, only bump `sincronizzato:`. An archived repo is a fact
   worth writing (see step 4).
3. **Fan out, one agent per repo that moved**, all in a single message, using
   the `general-purpose` agent with this brief, filled in:

   ```
   Read-only. Write nothing outside <WORKDIR>.
   Repo: <github-user>/<name>   Path inside repo: <percorso or "/">
   Since: <sincronizzato>
   Vault note (read it, do not edit it): brain/Projects/<note>.md

   git clone --filter=blob:none https://github.com/<github-user>/<name> <WORKDIR>/<name>
   (gh repo clone works the same for private repos). Then report:
   1. Activity: commits since <Since> (git log --since --oneline | wc -l),
      last commit date, tags/releases since <Since>.
   2. Stack: the dependency manifests (package.json, pyproject.toml,
      requirements*.txt, pubspec.yaml, docker-compose*, go.mod...) diffed
      against the first commit after <Since>: dependencies added and removed.
      A dependency counts only with an import site; say "declared, not used"
      otherwise.
   3. Important changes: new top-level modules or features, CI added or removed,
      README sections added, anything that makes a sentence of the note false.
      Quote the sentence and give file:line for the proof.
   4. Every number the note states (modules, lines, test files, downloads),
      recounted the same way the note says it was counted.
   Return a table per section, nothing else. No verdicts, no rewriting.
   ```

   Pass `<WORKDIR>` from the prompt that launched the run, or the session
   scratchpad when run by hand. Leave `.env` and secrets of the cloned repos
   unread.
4. **Write back, centrally**, from the collected tables, one edit per fact,
   following the rules above:
   - the frontmatter: `linguaggio:` if the main language changed,
     `sincronizzato:` to today;
   - a sentence the repo has made false gets rewritten to what is true now;
   - a new dependency with an import site gets a row in the note's evidence
     table; the matching `Skills/` note is not touched, it goes in the report;
   - an archived repo, or one with no commits for over six months, gets one
     line under the title saying so, replacing any older line of the same kind.
5. **Repos without a note**: non-fork, non-archived repos pushed since the
   previous run that no note points to. Do not create notes (course repos and
   experiments are most of them): list them in the report.
6. **Check**: `cvgen check_evidence.py` and fix only what this run
   broke.

## Report

The last message is the report, short, in the vault's language, because it is
all the human reads:

- **Updated**: note, and in one line per note what changed;
- **Unchanged**: notes whose repo had no commits;
- **To decide**: formulations made false, Skills that gained evidence, numbers
  moved in `Metrics.md`, anything left in `Open questions.md`;
- **Repos without a note**: name, language, last push, description;
- **Errors**: clones that failed, with the error.
