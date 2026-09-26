---
tipo: indice
tag: skill
---

# Skill index — and the alias table

The **ATS alias** column is the most important thing in this vault: it is the
reason a CV full of competence can still fail an automated filter.

## ⚠️ The alias rule

An ATS looks for **strings**, not concepts. `ES6+` does not contain the string
`JavaScript`: to a machine they are not the same thing. Every time you write an
acronym in the CV, ask which expanded form you are losing.

| Write this in the CV | Not just this | Why |
|---|---|---|
| `JavaScript (ES6+)` | `ES6+` | `javascript` is the most filtered keyword on frontend roles |
| `Kubernetes` | `K8s` | ads almost always spell it out |
| `API REST` / `REST APIs` | `REST` | ads look for the pair |
| `CI/CD` | `Jenkins` | the tool does not imply the practice |
| `Jest` | `Testing` | ATS look for the **tool**, not the practice |
| `WCAG AA` | `accessibility` | the level is what ads quote |
| `PostgreSQL` | `Postgres` | the ad's spelling wins |

This mistake is expensive and invisible: a frontend CV can go months **without
the word JavaScript in it** and nothing will tell you.

## Skills with a dedicated note

Use [[Skills/_Template skill]] for each one.

## Skills declared without a note

They have less direct evidence but still show up in CVs. List them here.

If one becomes central to an application, promote it to a note with its
evidence — or take it out of the CV. See golden rule 2 in [[Home]].

## Registry — skills without a note of their own

A group of keywords can share one table instead of getting a note each: nine
notes for a body of evidence that lives in three projects is bookkeeping, not
clarity. What matters is that **the evidence sits next to the name**, which is
what golden rule 2 actually asks for.

`scripts/check_evidence.py` reads this table: a skill string in a CV that is
neither a note, nor an alias, nor a row here makes the check fail.

| Write this in the CV | Evidence |
|---|---|
| `Example keyword` | [[Projects/...]] (the file or module that proves it) |

## Registry — declared without evidence

A pill may stay in a CV with nothing behind it, but only as an **explicit
choice**, written here with its date. This is not a loophole around golden rule 2:
it is the difference between "I decided this" and "I never noticed".

| Write this in the CV | Why it stays |
|---|---|
| `Example soft skill` | decided on YYYY-MM-DD: no achievement demonstrates it, and it is the first thing to cut when space runs out |

Never move a skill here to silence the check when the evidence column would be
empty *and* you have not decided anything: that is the case the check exists for.
