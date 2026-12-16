---
name: indagine-azienda
description: Check the company behind a job ad for two red flags - body rental / a hidden end client, and a bad reputation among employees - and write the finding into the ad's note. Use at step 2 of cv-da-annuncio, right after the ad text is pasted and before the keyword table, and on its own when asked "indaga l'azienda", "che azienda è?", "ci sono red flag?", "è un body rental?", "com'è lavorarci?", "recensioni", "glassdoor", "check the company", or before an interview with a company already in brain/Ads/_Index.md.
---

# Investigating the company

The filters for a job search usually look at the **ad** only: seniority,
salary, location. Nothing looks at the **company**. This skill fills that gap,
and it is deliberately narrow: two signals.

**The criteria and thresholds live in `brain/Research.md`, section
"Company red flags".** Read them from there; never restate them here. If a case
shows a threshold is wrong, fix it in the vault. If `brain/Research.md` has no
such section, stop and ask the human to write it: what counts as a 🔴 for body
rental and for reputation is their decision, not this skill's.

**This skill advises, it never decides.** A 🔴 stops the candidacy until the
human answers. It does not close it.

## Scope

In: body rental / hidden end client, and reputation as an employer.

Out, because something else owns it: salary, location, contract type and
seniority checks (`brain/Research.md`, read at step 1 of `cv-da-annuncio`),
finances, and scam detection. A finding outside scope that is striking - a
layoff in the news, a lawsuit - gets one line under the questions. It does not
change the verdict.

## Budget

About five minutes and **at most eight** searches or page fetches, a blocked
fetch included. The candidacy is the main job; this is the gate in front of it.
When the budget is spent, what has not been found is `not verified`.

Glassdoor gets **one** fetch. It answers 403 to plain fetches almost every
time; a second try is a fetch taken from a row that could still be filled. If a
Glassdoor MCP server is configured, one call to it replaces that fetch.

## Where to look, in this order

| Signal | Source | Note |
|---|---|---|
| Model, end client, where the work is done | **the ad text itself** | free, and where the body rental words appear: "at the client's site", "for important clients", "time & material", "resources" allocated or sold by the day. A headcount of "2,000 resources" is not that |
| Model | the company's site: services vs product pages | consultancy, outsourcing and staff augmentation say so on the services page |
| Reputation score | WebSearch `"<company>" reviews glassdoor`, then `indeed` | Glassdoor usually returns 403 to WebFetch; Indeed sometimes opens |
| Recurring themes | the reviews that can actually be opened | two independent recent reviews make a theme; one is an anecdote |
| Reposting | the note's `**Posted:**` line first (the header's `data:` is the day the ad was pasted, not posted). Then one WebSearch for the same title | aggregators rarely show dates. If none is found, the row is `not verified` and the question asks the human for the date the job board shows them |

Go down the list **until the row is filled**. A source whose row is already
filled is skipped, and the fetch goes to a row still empty.

**When sources disagree** (headcount, countries, number of partners), the order
is: a page actually read, then the ad text, then the company site, then a
snippet. Write the one used and move on. Arbitrating between press figures is
not this skill's job.

**Homonyms.** Before a score or a review is attributed, match it to the right
company by city, site, VAT number or a named person (CEO, founder). A score
belonging to a different company with the same name is worse than no score:
drop it, and say it was dropped. A snippet showing none of those details belongs
to a homonym until proven otherwise.

A browser extension acting with the human's own login can open Glassdoor and
LinkedIn. Use it only if the human asks: it acts in their real browser.

## How sure each row is

Every row in the table carries one of three labels, and nothing else:

- `read`: the page was opened and the figure is on it
- `preview`: the figure comes from search results only, snippet or summary.
  WebSearch often returns a written summary rather than a quote, and summaries
  mix homonyms: treat one as weaker than a snippet
- `not verified`: blocked, not found, or out of budget

A `preview` figure can support a 🟢 or 🟡. It cannot alone support a 🔴:
open the page, or ask the human to.

- The absence of the body rental words in an ad text read in full is `read`.
  The text is the source, and it was read.
- A recurring theme needs two reviews actually opened. Themes seen only in
  snippets are written in the row, labelled `not verified`, weighted `—`.
- A theme outside the vault's list is written and weighted `—`.
  `Research.md` decides what weighs, and the list there is closed.

## The output: one section in the ad's note

Write it into `brain/Ads/<company>.md`, between `## The ad` and
`## Extracted keywords`, using the shape in `brain/Ads/_Template ad.md`.
It has exactly these parts, in this order:

1. `## Company — checked on DD/MM/YYYY`
2. **Verdict:** one emoji and one sentence. The verdict is the worst verified
   signal, as the vault says
3. **Who they are:** one line. Product / consultancy / recruiting agency, where
   it is, how big, with the source
4. The table, one row per signal, five rows: model, end client and where the
   work is done, review score, recurring themes, reposting. Every row has a
   link or `—`, a verification label, and a weight (🟢 🟡 🔴, or `—` when it
   does not weigh; a `not verified` row always weighs `—`). Model and end
   client are judged together, as `Research.md` does, so the two rows carry the
   same weight
5. **Questions for the first call:** one per **signal** that is 🟡 or
   `not verified`, at most four. There are three signals: body rental (model
   and client rows), reputation (score and themes rows), reposting. The
   questions are about those signals only, never about salary, contract or
   location. Each one is something someone could actually ask a recruiter on
   the phone. If the note already holds the same question elsewhere (interview
   prep), leave both: the other section is the human's

The whole section fits in about twenty lines. If the note already has a
`## Company` section from an earlier run, replace it and keep the old date in
one line at the bottom: a company that changes is itself a finding.

If the candidacy is already `inviata` or further, the section serves the
interview: write it the same way, change nothing in `_Index.md`, and a 🔴 is
reported, not a stop.

## Procedure

1. **The ad text must already be in the note.** If it is not, step 1 of
   `cv-da-annuncio` comes first: the body rental signals are in that text.
2. **Read the criteria** in `brain/Research.md`.
3. **Look**, in the order above, within the budget.
4. **Write the section** into the ad's note.
5. **Report the verdict in chat** in two lines, with the questions.
   - 🟢 or 🟡: return to `cv-da-annuncio` at step 3. The questions stay in the
     note for the interview prep.
   - 🔴: **stop and ask.** If the human drops it, the `_Index.md` row gets
     `non candidato` and the reason. If the human goes ahead, the row says
     *"applied against the advice"*, and the candidacy continues.

## Failure modes to avoid

- Commenting on salary, the contract or the location, in the table or in the
  questions. `Research.md` owns those, and repeating them buries the verdict.
- Writing a score without its verification label, or "about 4.2" from a snippet
  as if it had been read.
- Attributing a homonym's reviews.
- Calling a consultancy 🔴 for being a consultancy. 🔴 is for staff
  augmentation and an unstated client site, as `Research.md` defines them.
- Turning `not verified` into 🟢. Absence of evidence is a question, not a
  pass.
- Closing a candidacy. The human decides.
