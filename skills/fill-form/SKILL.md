---
name: fill-form
description: Open an application form in the human's Chrome (Claude in Chrome MCP) and fill it from the vault and the application's files - contacts, links, CV upload, letter and free-text answers - then stop before the final submit so the human checks and sends. Use when a form link is given for an application and when asked "compila il form", "compila la candidatura", "riempi il modulo", "inserisci i dati nel form", "fill the application", "fill in the form", after final-check has returned its verdict.
---

# Filling the application form

Every fact a form asks for is already somewhere: contacts in
`brain/Personal details.md`, figures in `brain/Metrics.md`, the CV in
`output/<TAG>/`, the prose in `output/<TAG>/*.md`. This skill moves them into
the page and nothing else. **It types what is written down; it never writes
what is not.**

**It never presses the final submit.** "Submit", "Apply", "Send application",
"Invia", "Candidati" are the human's: a sent application cannot be taken back,
and the moment it is sent is the moment the `_Index.md` row changes. "Next",
"Continue", "Avanti" between steps of the same form are fine.

## What it needs

- **The form's URL.**
- **The `<TAG>`.** If only a company is given, `brain/Ads/_Index.md` maps it.
  No tag, no application: stop and point to `cv-from-ad`.
- **The `final-check` verdict** for that tag, from this session or stated by the
  human. `final-check` is user-invoked only, so if it has not run, ask the human
  to run `/final-check <TAG>` or to say to go ahead without it. Its verdict also
  says **which PDF** goes where and which letter in which language: follow it.
  Without it the rule is: an upload field on a portal is read by a parser, so
  the `_ATS` PDF in the form's language; a file a person opens gets the
  designed one.

## Where each value comes from

| Field | Source |
|---|---|
| Name, email, phone, city, LinkedIn, GitHub, driving licence, languages (and the CEFR level a form asks for) | `brain/Personal details.md` |
| Years of experience, current role, figures | `brain/Metrics.md`, and the `profiles/<TAG>/content.json` the CV was built from, so form and CV agree |
| CV upload | `output/<TAG>/<Name>_CV_<LANG>[_ATS].pdf`, absolute path, via `file_upload` |
| Cover letter, "why us?", any free-text answer | `output/<TAG>/<field>.md`, the section in the form's language. If the file is missing, `cover-letter` writes it first; this skill does not compose prose |
| Expected salary, notice period, availability date, date of birth, current salary, "how did you hear about us" | **ask**, unless the vault already holds the answer |

Split names follow Personal details as written. Phone with the prefix the
field expects. A dropdown picks the closest option to the vault value, and the
report says it was approximated.

## Never filled by this skill

- **Consents**: privacy, data processing, marketing, "I confirm the
  information is true". They are legal acts: the human ticks them.
- **Sensitive questions**: health, disability or protected categories,
  ethnicity, gender, religion, criminal record. Left empty and listed; the
  human answers.
- **Login, account creation, passwords, CAPTCHA, email codes.** If the form is
  behind a login, the human signs in in that tab and says when.

## Procedure

1. **Gather before opening.** Read Personal details, the tag's files and the
   final-check verdict. List the PDFs and `.md` files in `output/<TAG>/`.
2. **Open the page.** Load the Chrome tools in one ToolSearch call:
   `tabs_context_mcp`, `tabs_create_mcp`, `navigate`, `read_page`, `find`,
   `form_input`, `computer`, `file_upload`, `get_page_text`. Check the tabs,
   open a **new** tab, navigate to the URL. If the extension does not answer,
   say so and stop.
3. **Map the whole form before typing anything.** `read_page` the fields of
   every visible step: label, type, required, options. Match each to a row of
   the table above. If the page is a job ad with an "Apply" button and not the
   form yet, clicking through to the form is allowed; the first page that
   says "submit" is not.
4. **Ask once.** Every field with no source in the vault goes into **one**
   AskUserQuestion (at most four questions per call; batch the rest in a
   second). Never guess an answer to fill a required field.
5. **Fill**, with `form_input` for inputs, selects and textareas and
   `file_upload` for the CV. Fall back to `computer` clicks only for custom
   widgets that `form_input` cannot set. Then move to the next step with its
   "Next" button and repeat from 3.
6. **Read back.** After each step, `read_page` the filled values: a field
   that rejected the input, a truncated textarea (character limits are common
   and cut letters silently), an upload that did not take.
7. **Stop in front of the submit button** and report:
   - a table, field → value typed → source (`Personal details`,
     `output/<TAG>/Why_X.md`, `human's answer`), with approximations marked
   - what was left to the human: consents, sensitive questions, CAPTCHA
   - anything that did not fit: a letter cut by a limit, a field the vault
     could not answer

   Leave the tab open. The human reviews and sends.
8. **Close the loop.**
   - A durable fact the human gave (notice period, CEFR level, availability)
     goes into `brain/Personal details.md`, rewriting the line that holds it.
     A salary expectation goes into the ad's note, not Personal details: it is
     per application.
   - A free-text answer written on the spot because the form asked something
     no file covered goes into `output/<TAG>/form_answer.md`, so what was
     sent is on disk.
   - The `_Index.md` row becomes `✅ **inviata** DD/MM` **only when the
     human says it was sent.**

## Failure modes to avoid

- Clicking submit, or a button that might submit on a one-page form.
- Inventing an answer to a required field to get past validation.
- Typing a figure that is not in Metrics, or a different one from the CV
  attached in the same form.
- Attaching a PDF from another tag's folder, or one that final-check did not
  verify as current.
- Ticking consent boxes.
- Retrying a field that rejects input more than twice: report it and move on.
- Clicking things that open a confirm dialog: it freezes the extension. If one
  appears, tell the human to dismiss it in Chrome.
