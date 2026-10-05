"""Check the keyword table of a job ad against the PDF a parser actually reads.

`brain/Ads/<company>.md` claims which of the ad's keywords made it into the CV.
That claim is about the vault; nothing else ever checks it against the generated
file. An ATS matches **strings**, not concepts - `ES6+` does not contain
`JavaScript` - and a frontend CV can ship with no occurrence of the word
"JavaScript" in it without anything complaining.

This reads the claims from the note, extracts the text of the ATS PDFs (the
single-column ones, which are what a portal parses) and reports which claimed
keywords are genuinely present.

    scripts/check_keywords.py brain/Ads/acme.md ACME

A keyword cell may offer alternatives separated by "/" - any one of them counts.
Keywords phrased as a capability rather than a string ("integrations between
systems") will not be found, and that is not a bug in the CV: the note should
not claim them as keywords in the first place. Mark those rows `sì (concetto)`.
"""

import re
import sys
from pathlib import Path

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parent.parent
CLAIMED = ("sì", "si'", "si ", "yes")

# A row whose verdict says "concetto" describes a capability the bullets show,
# not a string a parser looks for ("translating business needs into software").
# Counting it as a keyword makes the coverage number flattering and the check
# permanently red. Marked rows are listed but not string-matched.
CONCEPT = "concetto"


def normalise(text):
    """Lowercase, and collapse every run of whitespace so that a phrase broken
    across two lines by the PDF still matches."""
    return re.sub(r"\s+", " ", text).lower()


def pdf_text(path):
    return normalise("\n".join(page.extract_text() or "" for page in PdfReader(path).pages))


def parse_claims(note_path):
    """Rows of the 'Keyword estratte' table, as (keyword, claimed_in_cv)."""
    rows = []
    in_table = False
    for line in note_path.read_text(encoding="utf-8").splitlines():
        if line.startswith("## "):
            in_table = "keyword" in line.lower()
            continue
        if not in_table or not line.strip().startswith("|"):
            continue
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 4 or set(cells[0]) <= set("-: "):
            continue
        keyword = cells[0].replace("*", "").replace("`", "").strip()
        if not keyword or keyword.lower() == "keyword":
            continue
        verdict = cells[-1].lower()
        if CONCEPT in verdict:
            rows.append((keyword, "concept"))
        elif any(token in verdict for token in CLAIMED):
            rows.append((keyword, "claimed"))
        else:
            rows.append((keyword, "absent"))
    return rows


def variants(keyword):
    """A cell like 'Embedding / vector DB' is satisfied by either side."""
    return [part.strip().lower() for part in keyword.split("/") if part.strip()]


def main(note, tag):
    note_path = Path(note)
    # One folder per tag, the CV's own `name` in the file: see
    # pdf_output_path() in src/config.py. The PDFs are found by shape rather
    # than spelled out: every language built for this tag counts, since which
    # one a portal reads is not up to us.
    folder = ROOT / "output" / (tag or "base")
    pattern = re.compile(r"_CV_([A-Z]{2})_ATS\.pdf$")
    pdfs = {}
    for path in sorted(folder.glob("*_CV_*_ATS.pdf")):
        found = pattern.search(path.name)
        if found:
            pdfs[found.group(1)] = path
    if not pdfs:
        print(f"[KEYWORDS] No ATS PDF in {folder.relative_to(ROOT)}/ - "
              f"run scripts/build.sh {tag} first.")
        return 2
    texts = {lang: pdf_text(path) for lang, path in pdfs.items()}

    claims = parse_claims(note_path)
    if not claims:
        print(f"[KEYWORDS] No keyword table found in {note} "
              f"(expected a '## Keyword estratte' or '## Extracted keywords' section).")
        return 2

    missing, partial = [], []
    concepts = [k for k, status in claims if status == "concept"]
    print(f"[KEYWORDS] {note_path.name}: {len(claims)} rows, "
          f"{sum(1 for _, s in claims if s == 'claimed')} checkable as strings, "
          f"{len(concepts)} marked as concepts.\n")
    for keyword, status in claims:
        if status != "claimed":
            continue
        found = [lang for lang, text in texts.items()
                 if any(v in text for v in variants(keyword))]
        if not found:
            missing.append(keyword)
            mark = "MISSING"
        elif len(found) < len(texts):
            # Only worth flagging when there is another language it could have
            # been in. With a single PDF built, "only EN" means nothing.
            partial.append((keyword, found[0]))
            mark = f"only {found[0]}"
        else:
            mark = " + ".join(found)
        print(f"  {'✗' if not found else '·'} {keyword:<34} {mark}")

    print()
    if concepts:
        print("[KEYWORDS] Shown by the bullets, not matched as strings: "
              + ", ".join(concepts) + "\n")
    if partial:
        print("[KEYWORDS] Present in one language only - fine for a wording "
              "difference, a real gap if the portal reads the other one:")
        for keyword, lang in partial:
            print(f"  {keyword} -> {lang} only")
    if missing:
        print("[KEYWORDS] Claimed in the note but absent from every ATS PDF:")
        for keyword in missing:
            print(f"  {keyword}")
        print("[KEYWORDS] Either put the exact string in the CV, or correct the "
              "claim in the note. An inconsistency gets resolved, not chosen.")
        return 1

    print("[KEYWORDS] OK - every claimed keyword is in the text a parser reads.")
    return 0


if __name__ == "__main__":
    if len(sys.argv) not in (2, 3):
        print("usage: check_keywords.py <brain/Ads/<company>.md> [TAG]", file=sys.stderr)
        sys.exit(2)
    sys.exit(main(sys.argv[1], sys.argv[2] if len(sys.argv) == 3 else ""))
