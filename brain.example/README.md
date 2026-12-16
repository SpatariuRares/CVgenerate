# The vault

This folder is a **template**. Copy it once and fill the copy with your own
career:

```bash
cp -r brain.example brain
```

`brain/` is gitignored — it holds your real career notes, and this repository is
a generator, not anyone's CV.

Open `brain/` as an Obsidian vault (or just edit the Markdown: nothing here
needs Obsidian, the `[[wikilinks]]` are only nicer to navigate in it).

Read `Home.md` first. The short version: **`brain/` is the source of truth, and
`profiles/*/content.json`, `profiles/*/mirror_*.json` and `output/*.pdf` are
generated from it.** A fact is written once, here, and never edited in the JSON.

The agent side of the workflow lives in the `cvgenerate` plugin's skills (start from
`cv-da-annuncio`): it knows the procedure and the repo mechanics, and reads the rules from these notes
rather than restating them.
