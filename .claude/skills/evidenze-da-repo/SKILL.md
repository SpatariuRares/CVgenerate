---
name: evidenze-da-repo
description: Verify against the actual repositories what this person can do, before declaring a gap or trusting a stale project note - then write the finding into brain/. Use when a keyword looks missing ("non ce l'ho", "è una lacuna?", "verifica sui repo", "cosa so fare davvero", "check the repos", "is this really a gap"), when a Projects/ note's sincronizzato: date is old, when step 4 of cv-da-annuncio needs a verdict, and when looking for evidence of a skill the CV declares without proof.
---

# Evidence from the repositories

Golden rule 4 in `brain/Home.md`: **before declaring a gap, look at the code.**
This skill owns the procedure that rule implies.

It exists because the CV is not the measure of what someone can do - the repos
are. A "gap" written from memory is, more often than not, work that was done and
never written down, and an automated CV review will report it as missing every
single time until the vault says otherwise.

**This skill only feeds the vault.** It never touches `profiles/` or `output/` -
writing the CV is `cv-da-annuncio`'s job.

## What to read before starting

| Question | Read |
|---|---|
| Does the keyword already exist under another name? | `brain/Skills/_Index.md`, the alias table |
| What is already claimed as a gap? | `brain/Gaps.md` |
| What does the vault know about this project? | `brain/Projects/<name>.md` |
| What is unanswered and only the human can answer? | `brain/Open questions.md` |
| What counts as evidence at all | golden rules 2 and 5 in `brain/Home.md` |

The alias table comes first: half the "missing" keywords are present under
another spelling, and that is a vault problem, not a code problem.

## Inventory

`<github-user>` below is the GitHub account whose repositories are the evidence;
ask for it once if it is not written in the vault.

```bash
gh repo list <github-user> --limit 200 \
  --json name,visibility,primaryLanguage,pushedAt,description,isFork
```

Private repos count as evidence - they just cannot be linked, and the note says
so with `visibilita: privato`. Forks and tutorial follow-alongs do not count.

For anything deeper than the description, get the code. Shallow-clone into a
scratch directory, never into this repo:

```bash
gh repo clone <github-user>/<repo> "$SCRATCH/<repo>" -- --depth 1
```

## Grep the dependency, not the word

A README mentioning a library is not evidence of using it. What proves use is the
dependency and the import:

| Looking for | Where it is actually visible |
|---|---|
| A JS/TS library | `package.json` dependencies, then the import sites |
| A Python library | `requirements.txt` / `pyproject.toml`, then the imports |
| A practice (CI/CD, testing) | `.github/workflows/`, test files and their count |
| An LLM/agent capability | the prompt files, the client setup, the tool definitions |
| A metric (downloads, stars) | the platform, and it only counts with a date |

One import line in one commit is not a skill. What makes it one: it is used, it
works, and it can be talked about for five minutes at an interview.

## Fan out, one agent per repo

With dozens of repositories, the slow part of this skill is reading several of
them. The grep is per repo and the repos do not depend on each other, so **clone
and grep them in parallel**: one read-only subagent per repo, dispatched in a
single message, each returning the same small table. The pass then costs the
slowest repo instead of their sum.

Dispatch the **`esploratore-repo`** agent, which carries the contract: the
shallow clone into the scratchpad, the dependency-not-the-word rule, the
`declared, not used` / `used once` / `fork` distinctions, and the one table
every agent returns. It is read-only by definition. Give it only this, so its
answer stays checkable:

```
Repo:        <github-user>/<name>
Looking for: <keyword>, <keyword>, <keyword>
```

Hold the verdict centrally. An agent that saw one repository cannot tell
"absent" from "absent here": only the whole inventory can, and that distinction
is the entire point of golden rule 4. The agent is told not to conclude; it is
on the caller not to ask it to. The vault is written once, at step 6, from the
collected table.

Worth doing serially instead: a single keyword against a single known repo, or
anything where what to grep for depends on what the last repo turned out to
contain.

## Three verdicts, and only three

| Verdict | What it means | Where it gets written |
|---|---|---|
| **Present and documented** | the vault already links the evidence | nothing to do, say so |
| **Present, unwritten** | the code is there, the vault does not know | the `Skills/` note (evidence + link) |
| **Absent** | grepped the repos, including private, not there | a row of the real-gaps table in `Gaps.md`, with the date and what would close it; if the row exists, update its verdict and date in place |

An absence found by looking is a result: write it down with its date, so the next
candidacy does not re-verify it from scratch. Never delete a negative finding -
that is how the same question gets asked three times.

## Writing back into the vault

Golden rule 7 of `brain/Home.md` governs every write: current state, one home
per fact, links only to parent and proof.

- **`Skills/<name>.md`**: add the evidence under `## Evidence` as a wikilink to
  the achievement or project, never as prose alone. Golden rule 2 is checked
  mechanically by `scripts/check_evidence.py`: a note linking no `Achievements/`
  and no `Projects/` note still fails.
- **New evidence with no note**: if a repo turns out to be an evidence the vault
  does not have, create `brain/Projects/<name>.md` from
  `Projects/_Template project.md` (frontmatter `repo:`, `visibilita:`,
  `linguaggio:`, `stato:`, `sincronizzato:`), and add a `## Formulations`
  section only if a bullet is wanted - labelled with the profile it serves.
- **`sincronizzato:`** is today's date, and it is a claim: set it only for what
  was really re-read.
- **A number found in a repo** (downloads, stars, installs) goes in
  `brain/Metrics.md` with its source and date first. Golden rule 1, and
  `scripts/check_numbers.py` enforces it against the CV afterwards.
- **A question the code cannot answer** goes in `brain/Open questions.md`, not
  into a guess.

## Procedure

1. **Take the list to verify.** From an ad's ❌/🟡 rows, from `Gaps.md`, or from
   `Projects/` notes older than ~90 days
   (`python scripts/check_evidence.py` lists them).
2. **Alias pass.** Each item through `Skills/_Index.md` first.
3. **Inventory the repos**, private included.
4. **Grep for the dependency**, shallow-cloning what needs reading - in
   parallel, one agent per repo, when more than two repos are in play (above).
5. **CHECKPOINT - present the table** before writing anything: item, verdict,
   the file and line that proves it, and what that implies for the vault. A
   verdict without a path to the proof is not a verdict.
6. **Write back** as above. One edit per fact, and the fact goes where it lives.
7. **Hand over:** what turned out to be present and unwritten, what is a real
   gap, what questions were raised, and whether `Gaps.md` shrank. If this ran
   inside a candidacy, return to `cv-da-annuncio` at step 5.

## Failure modes to avoid

- Concluding an absence from public repos only. Private ones hold evidence too.
- Letting a per-repo agent return a verdict. It returns findings; "absent" is a
  statement about every repo and is decided once, centrally.
- Trusting a repo name, a README or a note over the code.
- Counting a fork, a tutorial or a one-commit spike as evidence.
- Writing a metric found in a repo straight into a CV, skipping `Metrics.md`.
- Blurring hobby and profession (golden rule 5). Finding a repo in a language
  does not make that language professional experience.
- Deleting a gap from `Gaps.md` because it is embarrassing rather than because it
  was verified closed.
- Editing `profiles/` from here. The vault first; the CV pass is
  `cv-da-annuncio`'s, and the two files always move together.
