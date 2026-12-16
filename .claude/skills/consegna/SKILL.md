---
name: consegna
description: The gate between a built candidacy and a sent one. Runs every mechanical check in one pass, verifies the artefacts in output/<TAG>/ are the ones the content files would produce now, has the candidacy reviewed, and returns a single verdict. Use before attaching anything to a form - "si manda?", "pronto per l'invio?", "consegna", "ready to send".
disable-model-invocation: true
---

# Before it is sent

Everything needed to decide whether a candidacy can go out already exists in
this repo. What does not exist on its own is **one pass that runs all of it**,
in an order where a failure stops the next step rather than being noted and
forgotten.

The checks are spread over `build.sh`, two hooks, three scripts, two skills and
an agent. In practice the ones that run are the ones a hook fires;
`check_keywords.py` in particular is the only check that reads the artefact a
parser actually reads, and nothing runs it for you.

**This skill decides nothing and writes nothing into `brain/` or
`profiles/`.** It rebuilds the PDFs - that is why it is user-invoked only -
and it reports. Every fix it finds belongs somewhere else: `cv-da-annuncio` for
the CV, `evidenze-da-repo` for the repos, `controlla-vault` for triaging a vault
failure, `lettera-motivazionale` for the prose, the human for what is true.

## What it needs

A `<TAG>`, and the ad's note. If only a company name is given, find the tag:
`output/<TAG>/` and `profiles/<TAG>/content.json` carry it, and
`brain/Ads/_Index.md` maps company to tag. If there is no
`brain/Ads/<company>.md`, stop: a candidacy with no ad note has no keyword
table, and three of the steps below have nothing to check against.

## The order, and why it is this order

Each step is cheap compared with the one after it, and each one invalidates the
rest when it fails. Stop at the first failure, report it, and do not run on -
a review of a CV whose figures are invented is wasted work, and so is a letter
check on a CV that will be rebuilt.

### 1. The vault, before the artefacts

```bash
.venv/bin/python scripts/check_numbers.py profiles/<TAG>/content.json
.venv/bin/python scripts/check_evidence.py
```

Golden rules 1 and 2: every figure traceable to `brain/Metrics.md`, every
skill backed by an evidence and every wikilink alive. Both are also wired to
hooks, so a clean run here is the expected case - what it catches is a vault
edited outside a session, or a finding somewhere the hooks never fired.

On a failure: hand it to `controlla-vault`, which owns the triage. Not fixable
by editing a script - the fix is a decision and decisions live in `brain/`.

### 2. The pair has not drifted, and the PDFs are current

```bash
scripts/build.sh <TAG>          # LANGS="en it" if the profile has a mirror
```

Rebuild rather than trust what is in `output/<TAG>/`. The PDFs are
deterministic - creation date follows the content file's mtime - so, if you
keep `output/` under version control, **rebuilding an unchanged candidacy
leaves `git status` clean.** That makes the rebuild a check in itself:

| What `git status` shows after the build | What it means |
|---|---|
| nothing | the PDFs on disk are the ones these content files produce. Proceed |
| the PDFs modified | the files in `output/<TAG>/` were **stale** - something was edited after the last build. They are now current, but anything already sent was a different document. Say so explicitly |

Without version control on `output/`, compare modification times against the
content file and its mirrors instead, and say that the check was weaker.

Exit 1 with `[WARNING]` lines means content was clipped and the PDF on disk is
missing a line. That is a hard stop - apply the cutting rule in
`cv-da-annuncio` and come back. Read the `[SPACE]` lines either way.

### 3. The artefacts are the expected ones

```bash
ls -l output/<TAG>/
```

Two PDFs per language built - `<Name>_CV_<LANG>.pdf` and
`<Name>_CV_<LANG>_ATS.pdf` - with the tag in the folder and never in the file
name. An extra PDF, or a name carrying a company, is a leftover and must not be
the one attached.

### 4. The keywords are in the file a parser reads

```bash
.venv/bin/python scripts/check_keywords.py brain/Ads/<company>.md <TAG>
```

The one check that reads the artefact instead of the source, and the one most
often skipped. A keyword the note claims and the ATS text does not contain is an
inconsistency, and golden rule 3 says an inconsistency gets resolved, not
chosen: either the exact string goes into the CV, or the claim comes out of the
note. Rows marked `sì (concetto)` describe a capability rather than a searchable
string and are listed, not matched.

### 5. The prose, which no script reads

Only if `output/<TAG>/` holds a letter or a form answer. `check_numbers.py`
reads the content JSONs and their mirrors - never the Markdown next to them.

- Every figure in the Markdown grepped against `brain/Metrics.md` by hand, and
  installs / active users / downloads not blurred into one another.
- If a humanizing skill such as `humanize-writing` is available, it went
  through it. If there is no record of that in the file's `## Notes`, assume it
  did not and send it through now.
- The character count is in the file, with the paragraph to cut first.
- The language matches what the ad's note says the form is in.

### 6. The review

Dispatch the **`revisore-candidatura`** agent. It owns the part no script
reaches: whether the first fifteen seconds answer the ad, which bullet will not
survive a question, whether the designed PDF and the ATS one leave different
impressions. Steps 1-5 are its floor - tell it they are green, and it will not
re-run them.

### 7. The record

`brain/Ads/_Index.md` has a row for this candidacy, with its tag and outcome.
If the row is missing, the candidacy is invisible to `stato-candidature` and to
the next session - that skill owns the reconciliation and the row is the only
thing keeping the history real. **An outcome is only ever the human's**: never
write one, and never upgrade `da candidare` to anything because the files look
ready.

## How to report

One verdict, then only what is actionable:

```
CONSEGNA <TAG>   send | send after these cuts | not yet
```

| | |
|---|---|
| **Blocked by** | the first step that failed, its output, and which skill owns the fix |
| **The PDFs were stale** | if step 2 rebuilt them - with what changed, because it means a different document than the one on disk a minute ago |
| **Keywords claimed and absent** | from step 4, each with the decision it forces |
| **From the review** | the blocking findings only; the rest stays in the agent's report |
| **To attach** | the exact paths, which PDF goes to a human and which to a parser, and which letter in which language |
| **To say out loud** | the honest gap, from the ad's note and `brain/Gaps.md` |

Short. This is read immediately before pasting something into a form, which is
the worst possible moment for a long report.

## Failure modes to avoid

- Running the steps out of order, or continuing past a failure. A green review
  on top of a red `check_numbers.py` is a false clearance.
- Trusting the PDFs in `output/<TAG>/` instead of rebuilding. Determinism is
  what makes the rebuild free; skipping it is what ships a stale CV.
- Building one variant and calling it done. The gate needs every variant, which
  is what `scripts/build.sh <TAG>` builds.
- Reading a dirty `git status` as a problem with the build rather than as the
  finding it is.
- Fixing anything here. This skill reports; the owners are named per step.
- Writing an outcome into `brain/Ads/_Index.md`. Not yours, not ever.
- Declaring the letter fine because no script complained about it. No script
  reads it at all.
- Treating a `sì (concetto)` row from `check_keywords.py` as a miss.
