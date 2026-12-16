---
name: lettera-motivazionale
description: Write the prose that goes with a CV - cover letter, "why us?" field, form answers - from the brain/ vault, in the CV's languages, into output/<TAG>/. Use when a form has a letter or a free-text field and when asked "scrivi la lettera", "lettera motivazionale", "lettera di presentazione", "perche questa azienda", "rispondi al form", "cover letter", "why us", "testo da incollare".
---

# The prose that goes with the CV

The CV is generated, checked and measured. The letter is not: it is prose
written once, pasted into a form, and read by a human before anything else. This
skill owns that artefact - and owns the fact that **no script covers it.**
`check_numbers.py` reads the content JSONs and their mirrors, not the Markdown
in `output/`. A figure in a letter is checked by hand or not at all.

Everything else holds unchanged: `brain/` is the source of truth, a fact is
written once there, and a number without a row in `brain/Metrics.md` does not
go in. The letter is a **selection and an ordering of facts the vault already
has**, in a voice. It is never where a new fact appears.

## First: decide whether to write one at all

| What the ad or form says | What to do |
|---|---|
| A field exists and is mandatory | write it, and treat it as the most-read thing you produce |
| A field exists and is "optional" | usually write it - optional is where the ad finds out whether you looked at the product |
| No field, no letter, upload only | **write nothing.** The PDF is the only thing that speaks |
| The ad says a repo is worth more than a letter | say so, and propose the repo instead |

Check whether the letter is **pasted or attached**. A form can look like it
wants a file when the field is a textarea. A pasted letter has no header, no
signature and no formatting - plain text that survives a textarea, which is why
the output file keeps it in a fenced block.

## What to read, in this order

| # | Read | For |
|---|---|---|
| 1 | `brain/Ads/<company>.md` - the **pasted text**, not the summary | the exact words to answer, and the fields the form has |
| 2 | the company's own product pages and repos | the half of the letter that proves you looked |
| 3 | `brain/Profiles/<name>.md` and the chosen `profiles/<TAG>/content.json` | what the CV already says, so the letter does not repeat it |
| 4 | the `Achievements/` and `Projects/` notes behind the chosen bullets, under `## Formulations` | the sentences, already written |
| 5 | `brain/Metrics.md` | every figure, with its row |
| 6 | `brain/Gaps.md`, `brain/Open questions.md` | what not to claim |

Reading the product and not only the job description is the move that makes a
letter work. Say in the first line what was read - docs, the actual repo, the
product itself. That sentence is the letter's entire claim to being real.

## Shape of the file

It goes in `output/<TAG>/`, next to the PDFs of the same candidacy - the folder
is the candidacy, and the letter is part of what was sent.

Name it after what the form calls the field (`Why_Acme.md` answers a field
called "Why Acme?"), otherwise `Cover_Letter.md`. Prefer the field's name, and
do not invent a new name each time.

````markdown
# <Company> — <what the field is called>

Which field this is, whether it is pasted or attached, and in which language
the form is. Then: what was read before writing (product pages, repo, docs).

## EN — to paste

```text
(plain text, no markdown, no header, no signature)
```

## <LANG> — if the field is in another language

```text
(the same letter written from the vault, not translated from the English)
```

## Notes

- the character count, and **which paragraph to cut** if the field is narrower
- any claim that is deliberately softer than the CV's, and why
- what would be worth doing before the interview
````

Write one version per language the CV is built in, and the note says which one
to send. The ad's note records the language of the form; if the form is in a
language the CV has no mirror for, say so rather than guessing.

**Write a non-English version from the vault, not by translating the
English.** Same rule as the CV's mirror (`${CLAUDE_PLUGIN_ROOT}/docs/adr/0001`), and for the same
reason: if the vault holds the formulation in that language, the stored text
*is* the letter's text.

## Procedure

1. **Confirm there is a field, and what it asks.** From the ad's note. If the
   note does not say, the note is incomplete - go back to the form.
2. **Read the product.** Pages, docs, public repos. If nothing of the sort
   exists, say so rather than writing a paragraph that pretends otherwise.
3. **Pick three or four facts, by what this ad asked for.** Each one traceable
   to a note. Do not re-list the CV: the letter earns its place by connecting a
   fact to *their* problem, which the CV cannot do.
4. **CHECKPOINT - present before writing prose:** the field and its limit, the
   facts chosen with the note each comes from, every figure as `number → row in
   Metrics.md`, the language to send, and the one claim the letter makes that
   the CV does not. Wait for the answer.
5. **Write every version** into `output/<TAG>/<field>.md`.
6. **If a humanizing skill such as `humanize-writing` is available, pass every
   version through it**, before the figures are checked and before anything is
   handed over. See below for why.
7. **Check the figures by hand.** No script reads this file. Grep each number
   against `brain/Metrics.md`, and check that installs, active users and
   downloads have not blurred into each other on the way into a sentence. Do
   this *after* the humanizing pass: rewriting a sentence is exactly how a
   figure drifts.
8. **Count the characters**, and write in the Notes which paragraph goes first
   if the field is narrower than the text.
9. **Close the loop.** If a formulation was invented here and is good, it rises
   to the achievement's note under `## Formulations` - the letter is an output
   too. Record in the ad's note that the text exists and where.
10. **Hand over:** the file, which language to send, the character count, and
    the claim most likely to be asked about at the interview.

## Why the humanizing pass matters here

This is the only artefact in the repo that a human reads before anything else,
and the only one written as prose rather than selected from the vault. That
makes it the one place where the tics of generated writing show: inflated
significance, a tricolon in every paragraph, "it's not just X, it's Y", hedging
where the vault is actually certain, em dashes and bold doing the work the
sentence should do.

They cost twice here. A recruiter who recognises the register discounts the
whole letter, including the parts that are true - and every tic spends
characters in a field that has a limit, so the paragraph that proves you read
the product is the one that gets cut.

Whether or not a humanizing skill is available, reread against the vault: the
stored formulations are how this person actually writes, and they are the
target, not a generic "natural" voice. Keep a figure and its row intact through
any rewrite - step 7 exists because that is what breaks.

## Failure modes to avoid

- A fact that exists only in the letter. It goes in the vault first, or it is
  not true enough to send.
- A figure never checked against `Metrics.md` because no script complained.
- Handing over a letter that never had the humanizing pass or the reread. No
  hook catches this one: `output/*.md` is read by no script in this repo.
- Translating a version from the English instead of writing it from the vault.
- Markdown, a header or a signature in a text that gets pasted into a textarea.
- Repeating the CV in prose. The reader has both; the letter is for what the CV
  cannot say.
- Writing a letter the ad did not ask for, or one the ad said it did not want.
- Claiming to have read the product without having read it. It is the one
  sentence in the letter that is trivially checkable at the interview.
- Writing into `brain/Ads/` what belongs in the letter, or into the letter
  what belongs in the vault.
