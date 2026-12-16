---
name: leggi-risposte
description: Read the companies' replies in Gmail (rejections, interview invitations, tests, requests for information), match each to its row in brain/Ads/_Index.md and propose the new outcome; with the human's yes, update the row and put an interview invitation in Google Calendar. With the argument `auto` it only reports, for a scheduled run. Use by hand when asked "leggi le risposte", "mi hanno risposto?", "controlla la mail", "ci sono risposte dalle aziende?", "check replies", "any news from companies?".
---

# Reading the replies

`_Index.md` says the outcome is one "you update by telling it": nobody chases
anything, it is not a CRM. In practice the replies sit in Gmail and the
column goes stale. This skill reads them and **proposes**; the outcome is
still only ever the human's.

## Two modes

| Mode | When | Writes |
|---|---|---|
| `auto` | a scheduled run, nobody watching | **nothing**: the report is its whole output |
| interactive | the human asked | `_Index.md` and Calendar, **after a yes for each change** |

In `auto`, if the Gmail tools are not available, the output is the single line
`CONNETTORE NON DISPONIBILE: Gmail` and nothing else, so the scheduled caller
can look for that exact line and retry the run.

## Gmail

The connected account is the inbox the CVs give, so the replies are there.
**Read-only**: `search_threads` and `get_thread` only. Never reply, draft,
label, archive, mark read, forward or delete. Unread status is the human's
signal of what they have not seen yet: reading through the API does not change
it, and nothing else should.

Search, `-in:sent`, from the last run (`auto`: `newer_than:2d`; interactive: since
the date the human gives, default `newer_than:7d`):

- the companies of the rows whose outcome is `inviata` or `colloquio`, by
  name, in one OR query (split it if it grows past ~20 names)
- the ATS senders, whatever the company: `teamtailor`, `workable`,
  `greenhouse`, `lever`, `smartrecruiters`, `myworkday`, `inrecruiting`,
  `recruitee`, `personio`, `join.com`, `factorial`, `altamira`

Open with `get_thread` only what the snippet does not settle.

## Classify each message

| Kind | Signs | Proposed outcome |
|---|---|---|
| **Rejection** | "other candidates", "not moving forward", "non è stata selezionata", "posizioni aperte" | `❌ **rifiutata** DD/MM — <the reason in their words, a few words>` |
| **Interview** | an invitation, a booking link, a time proposed | `📞 **colloquio** <date if fixed> — <who, format>` |
| **Test / assignment** | a coding test, a take-home, an assessment link and its deadline | `📞 **colloquio** — test by DD/MM` |
| **Request** | asks for something: availability, salary, documents, a form | unchanged; the request goes in the report |
| **Receipt** | automatic "we received your application" | unchanged, mentioned in one line |
| **Noise** | job alerts, newsletters, marketing from a company | ignored, not in the report |

**Match to the row** by company name, sender domain, role in the subject.
Same company, two roles: the role decides; when it cannot, say so and ask. A
reply from a company with **no row** (applied outside the vault) is reported
as `not in index`; a row is written only if the human asks.

A row whose outcome is already further (a rejection after `colloquio`, an
offer) is still proposed: the latest message wins, the human confirms.

## The report

One table, newest first: company → row, date, kind, a short quote (one line,
their words), proposed outcome, Gmail link (`viewUrl`). Below it:

- requests waiting for an answer, with the deadline if there is one
- interview invitations with a date, and which of them are not yet in Calendar
- the number of automatic receipts, in one line

No message bodies are copied anywhere beyond the one-line quote.

## Interactive: applying

1. Show the report.
2. Ask which proposals to apply (AskUserQuestion, multiSelect, up to four per
   question). Nothing is applied without a yes.
3. **`_Index.md`**: rewrite only the outcome cell of that row, in the legend's
   words and the shape the existing rows use. The rest of the row is the
   application's record and stays as it is.
4. **Calendar**, for an interview with a fixed date and time: create the event
   in the primary calendar, with the human's yes:
   - title `Interview — <Company>` (the exact prefix `debrief-colloquio`
     looks for), the start and end from the email (default 45 minutes)
   - description: the role, who leads it, the video link, the Gmail link, and
     `[[Ads/<note>]]`
   - check first with `search_events` that it is not already there
   A booking link with no time yet is reported; the event is created once the
   human has booked.
   For a **test with a deadline**, the same, as an all-day event on the
   deadline titled `Test — <Company>`, with the test link and the
   instructions (time limit, rules, who to tell when done) in the
   description. That event is what lets `debrief-colloquio` ask, after the
   deadline, whether it was done.
5. A request for information is not answered here: say who owns it
   (`compila-form`, `lettera-motivazionale`, or the human).

## Failure modes to avoid

- Writing an outcome in `auto` mode, or without a yes.
- Attributing a reply to the wrong application because two rows share a company.
- Reading a newsletter or a job alert from a company as a reply.
- Changing anything in Gmail.
- Copying an email's body into the vault.
