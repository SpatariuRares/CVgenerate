---
name: debrief-colloquio
description: Find the steps of a hiring process in Google Calendar (events titled "Interview — <Company>" or "Test — <Company>"), and for each interview or technical test that has happened and has no debrief yet, ask the human how it went - questions asked, where it got hard, next steps - and write it into the ad's note, with gaps and open questions routed to their homes in the vault. With the argument `auto` it only lists the pending debriefs, for a scheduled run. Use when asked "debrief", "com'è andato il colloquio", "ho fatto il colloquio", "ho fatto il test", "segniamo il colloquio", "interview debrief", "I had the interview", whenever the human says a step of a process is done, and when a report lists a pending debrief.
---

# After the interview

What is asked at an interview is the most accurate signal this search gets
about what the CV promises and what the person can defend. Unwritten, it is
gone in a week. This skill finds the interviews, asks while they are fresh,
and puts each answer where the vault keeps that kind of fact.

## Every step, not only interviews

A technical test, a take-home, an assessment is a step of the process like an
interview, and it is debriefed the same way: it is a round in the same table.
**Whenever the human says a step is done** ("I did the test", "we had the
call"), in any session and under any skill, the vault is updated in that same
session: the `_Index.md` outcome, the note's `esito:` and `**Outcome:**` line,
and a row in `## Interviews`. What is certain (the date, the format) is written
at once; how it went is asked, and written once answered.

## Finding the interviews

Google Calendar, primary calendar, `list_events` over the last 14 days and the
next 2. A step is an event whose title starts with **`Interview`** or
**`Test`** (`leggi-risposte` creates them as `Interview — <Company>` at the
interview's time, and `Test — <Company>` on a test's deadline). A test is
pending debrief once the human says it is done, or once its deadline has
passed: then the report asks whether it was done. An event named otherwise
that clearly is one ("Call with ACME", "Colloquio ...") counts too, and the
report suggests renaming it. Personal events are not read beyond the title.

Match each to its row in `brain/Ads/_Index.md` and its note, by company.
No row (applied outside the vault): debrief it anyway, and ask whether a note
should exist.

**Already debriefed** = the note's `## Interviews` table has a row with that
date. Pending = the event has ended and there is no row.

## Two modes

| Mode | Does |
|---|---|
| `auto` (scheduled run) | lists the pending debriefs, and the interviews today and tomorrow. Writes nothing, asks nothing |
| interactive | asks, then writes |

In `auto`, if the Calendar tools are not available, the output is the single
line `CONNETTORE NON DISPONIBILE: Calendar` and nothing else, so the scheduled
caller can look for that exact line and retry the run.

## Asking

One interview at a time, in plain conversation, not a form: the answers are
prose. In this order, and stop asking when the human is done:

1. How did it go, in one sentence? Who was there (HR, technical, manager), and in what format?
2. What did they ask? The technical questions word for word, if you remember them
3. Where did you struggle, or answer in a way you did not like?
4. Was there something on the CV they pressed on, or did not touch at all?
5. What did you learn: next steps and timing, salary or range, team, ways of working?
6. An answer that worked well and you would reuse?

For a test, ask instead: what the exercises were (problem, language, time
limit), how many were finished, which one went badly and why, and whether the
company was told it is done, when their email asks for it.

Use AskUserQuestion only for the closed ones (format, how it went:
well / so-so / badly). Never fill an answer in.

## Where each answer goes

Golden rule 7 of `brain/Home.md`: a fact has one home, and a note describes
today.

| Answer | Home |
|---|---|
| The round: date, format, who, how it went, next step | the ad's note, section `## Interviews`, one table row per round (create the section after `## Gaps that surfaced` if missing) |
| Questions asked | the same section, under the table, grouped by round: they are what the next round and the next similar application prepare from |
| Salary, range, contract, team, ways of working learned | the ad's note, rewriting the line that says it if one exists |
| Something they asked that the CV cannot answer | **not straight into `Gaps.md`**: golden rule 4 says the code is checked first. List it for `evidenze-da-repo`, or in `Open questions.md` if only the human can answer it |
| A CV claim that did not survive the question | `Open questions.md`, naming the claim and the profile it is in: whether to change it is the human's call, made through `cv-da-annuncio` |
| A formulation that worked | proposed for the `## Formulations` of its Achievements or Projects note; written only with a yes |
| The outcome | the `_Index.md` row's outcome cell: `📞 **colloquio** DD/MM — <next step>`, with a yes |

Figures heard at an interview (team size, users, salary) are the company's,
not this person's: they stay in the ad's note and never reach `Metrics.md`.

The `## Interviews` section:

```markdown
## Interviews

| Date | Format | With | How it went | Next step |
|---|---|---|---|---|
| DD/MM/YYYY | video, 45 min | HR + tech lead | well, pressed on RAG | technical round by DD/MM |

**DD/MM/YYYY** — questions
- ...
```

## Procedure

1. Read `_Index.md`, then Calendar as above.
2. `auto`: write the list and stop.
3. Interactive: show the pending ones, oldest first. For each: ask, write,
   show the diff of what was written, next.
4. An interview coming up in the next two days: point to the note's
   preparation section and its `## Company` questions.

## Failure modes to avoid

- Writing a debrief from the calendar alone, before the human has answered.
- Putting an interview's gap into `Gaps.md` unverified.
- Copying a company's figure into `Metrics.md`.
- A dated diary paragraph in the note instead of a table row and a list.
- Reading or reporting the content of personal calendar events.
