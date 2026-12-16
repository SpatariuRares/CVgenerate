---
tipo: riferimento
tag: ricerca
---

# Research criteria

What you are looking for and what you discard. Written down so every ad is not
judged from scratch, and so "do we actually want this?" is asked **before** the
full analysis, not after it.

`cv-da-annuncio` reads it at step 1: an ad that hits a line of this note is
closed without writing the keyword table. The verdict is advice; dropping an
application is always your decision.

## The role

Which roles, which seniority labels matter (or do not), and why.

-

## Hard filters on the ad

| Filter | Discard when | Notes |
|---|---|---|
| Location / remote | | |
| Contract type | | |
| Salary | | |
| Internship / seniority | | |

## Company red flags

The filters above look at the **ad**. This section looks at the **company**.
Two signals: **body rental / a hidden end client**, and **reputation as an
employer**. The check is run by the `indagine-azienda` skill right after the ad
is pasted and before the keyword table; the result goes into the `## Company`
section of the ad's note.

### Body rental / hidden end client

| What you find | Verdict |
|---|---|
| Own product, direct hire | 🟢 |
| **Recruiting agency** hiding the client but having the client hire directly | 🟢, one question: who is the client |
| Consultancy working on projects, client not named, remote or at its own office | 🟡, with a question: who is the client, and what happens when the project ends |
| Consultancy with no product of its own that places you **at the client's site** without saying where, or talks of staff augmentation, *time & material*, day rates | 🔴 |

🟡 **is not a discard.** It tells you what to ask, not to stop.

### Reputation as an employer

| What you find | Verdict |
|---|---|
| Score ≥ 3.5 on at least ~20 reviews, no serious recurring theme | 🟢 |
| Score between 3.0 and 3.5, or a theme recurring across reviews: no growth, turnover, management | 🟡 |
| Score < 3.0 on at least ~20 reviews, or **late or unpaid salaries, unpaid overtime, disputes** in at least two recent independent reviews | 🔴 |
| The same ad reposted for more than ~2 months | 🟡: they cannot fill it, or fill it and lose the person again |
| Fewer than ~10 reviews, or the source is blocked | **not verified**, not 🟢. It becomes a question |

The overall verdict is the **worst verified signal**. An unverified signal does
not raise the verdict: it becomes a question for the first call.

These thresholds are a first cut. When a case shows one is wrong, fix it here,
not in the skill.
