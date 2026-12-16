---
name: cerca-annunci
description: Search LinkedIn and Indeed for job ads with JobSpy (scripts/cerca_annunci.py), mark the ones the vault already knows and the internships, and shortlist the rest against brain/Research.md so the human can pick which to turn into an application. Use when asked "cerca annunci", "trovami offerte", "ci sono annunci nuovi?", "cosa c'è in giro", "job search", "find me jobs", "new AI roles in my city", and before cv-da-annuncio when no ad has been pasted yet.
---

# Searching for ads

Every other skill starts from an ad the human pasted. This one finds ads to
paste. It ends where `cv-da-annuncio` begins: **it shortlists, the human
picks.** Nothing found here is written into `brain/` until the human chooses
it; an ad not chosen leaves no trace in the vault.

**The criteria live in `brain/Research.md`**: the tracks, the hard rejects,
the location preferences, salary. Read them before shortlisting; never restate
them here.

## The script

```bash
.venv/bin/python scripts/cerca_annunci.py "AI Engineer" "Frontend Developer" \
  --luogo Milano --giorni 7 --csv <scratchpad>/ads.csv
```

- one or more search terms; `--luogo` (default `Italia`, all of it),
  `--remoto`, `--giorni` (default 7), `--risultati` per term and board (20),
  `--siti` (default `linkedin indeed`), `--descrizioni` to fetch LinkedIn ad
  text too (slower, more likely to be rate-limited)
- the search targets the Italian boards (`COUNTRY` in the script); the flags
  and the table headers are in Italian
- prints a markdown table, newest first, after dropping reposts across boards
- `--csv` keeps every column, the full description included. Write it to the
  scratchpad, never into the repo or `brain/`

The `Segnali` column is mechanical, and each mark is a lead, not a verdict:

| Mark | Means | What to do |
|---|---|---|
| `📁 già nel vault` | the ad's job id is in a note in `brain/Ads/` | drop it from the shortlist; mention it only if it is a repost of one already sent |
| `🔁 [[Ads/...]]` | the company has a note, for any role | read that note's verdict and outcome (a `## Company` section, a rejection) before proposing it |
| `⛔ stage?` | stage / internship / tirocinio in the title or text | a hard reject in Research.md *if* it is the contract. The word can sit elsewhere ("no stage"): read the text before dropping a promising one |

Terms: start from the tracks in Research.md and the roles of the profiles in
`brain/Profiles/`. Indeed matches loosely (a search for "AI Engineer" returns
warehouse jobs): relevance is judged here, from the title and the text, not
trusted from the board.

## Procedure

1. **Read `brain/Research.md`.**
2. **Run the script** with the terms the human gave, or the ones the tracks
   suggest, and `--csv` to the scratchpad.
3. **Shortlist** at most ten ads: off-target titles, hard rejects and ads
   already in the vault out. For each one kept, one line on why it fits and
   one on what is unknown (salary not stated is the usual one). Read the
   description from the CSV for the ones that look close.
4. **Hand over** the table of the shortlist with links, and stop. The human
   picks.
5. **For a chosen ad**, `cv-da-annuncio` takes over from step 1 with the full
   text. The CSV description can be that text when it is complete; when it is
   truncated, ask for the ad to be pasted.

## Unattended (`auto`)

Called with the argument `auto`, for a scheduled run nobody is watching:

- `--giorni 1`: only what was posted since the previous run
- the terms come from the tracks in Research.md and the roles in
  `brain/Profiles/`, at most four, so the boards are not hammered
- no `--csv`, no `--descrizioni`: the shortlist is judged from titles,
  companies and places, and says so
- the output is the shortlist (step 3) and the count of what was dropped and
  why. Steps 4 and 5 wait for the human, who reads the report

## Failure modes to avoid

- Writing notes or `_Index.md` rows for ads nobody chose.
- Dropping an ad on `⛔ stage?` without reading why it was marked.
- Rejecting on salary when the ad does not state it: unknown is a question,
  not a reject.
- Hammering the boards. LinkedIn rate-limits after a few hundred results; a
  search that comes back empty or with `[ERRORE]` is reported, not retried in
  a loop.
- Starting the application before the human chose.
