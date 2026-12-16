"""Search job boards with JobSpy and mark what the vault already knows.

The candidacy pipeline starts from an ad the human pastes. This finds ads to
paste: it asks LinkedIn and Indeed (through `python-jobspy`) for each search
term, drops the duplicates the boards repost under each other, and prints one
markdown table. It decides nothing - choosing an ad is the human's - but it
marks three things a reader would otherwise check by hand:

- the ad is already in the vault's ad folder (its job id appears in a note)
- the company already has a note there, under any role
- the title or text says stage / internship / tirocinio, a hard reject in
  `brain/Ricerca.md` that must still be confirmed by reading the ad

    scripts/cerca_annunci.py "AI Engineer" "Frontend Developer" --luogo Milano
    scripts/cerca_annunci.py "AI Engineer" --remoto --giorni 3 --csv /tmp/ads.csv

`--csv` keeps every column JobSpy returns, the full description included, so
the text of a chosen ad can be read without opening the board.
"""

import argparse
import re
import sys
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

CODE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CODE))

from src.config import data_root  # noqa: E402

ROOT = data_root()

from src.vault import Vault, is_template, normalise  # noqa: E402

SITES = ("linkedin", "indeed")
COUNTRY = "italy"

INTERNSHIP = re.compile(
    r"\b(stage|stagista|internship|intern|tirocini[oi]|apprendistato|apprendista)\b", re.I)
JOB_ID = re.compile(r"(?:/jobs/view/|[?&]jk=)(\w+)")
# Legal forms and filler that differ between a board's company name and a note's.
COMPANY_FILLER = {"the", "spa", "srl", "srls", "sb", "ltd", "inc", "group", "gruppo",
                  "italia", "italy"}


def blank(value) -> bool:
    """None, an empty string, or the NaN pandas puts in an empty cell."""
    return value is None or value != value or str(value).strip() == ""


def company_key(name) -> str:
    if blank(name):
        return ""
    words = re.findall(r"[a-z0-9&]+", normalise(str(name)).replace(".", ""))
    return " ".join(w for w in words if w not in COMPANY_FILLER)


def job_key(url) -> str:
    """The board's id for the ad, which survives tracking parameters and slashes."""
    if blank(url):
        return ""
    found = JOB_ID.search(str(url))
    return found.group(1) if found else str(url).rstrip("/")


# ------------------------------------------------------------ the vault side

class KnownAds:
    """The ad notes as this search reads them: who, and which job ids."""

    def __init__(self, vault: Vault):
        notes = [p for p in vault.notes()
                 if vault.is_ad(p) and not vault.is_hub(p) and not is_template(p)]
        # The link names the vault's own ad folder, in whichever dialect it is.
        self.companies: List[Tuple[str, str]] = [
            (company_key(p.stem.split(" - ")[0]), f"{vault.relative(p).parts[0]}/{p.stem}")
            for p in notes]
        self.text = "\n".join(vault.text(p) for p in notes)

    def note_with_job(self, url) -> bool:
        key = job_key(url)
        return bool(key) and key in self.text

    def note_for_company(self, company) -> Optional[str]:
        key = company_key(company)
        if not key:
            return None
        for known, link in self.companies:
            if known and (re.search(rf"\b{re.escape(known)}\b", key)
                          or re.search(rf"\b{re.escape(key)}\b", known)):
                return link
        return None


# ------------------------------------------------------------ pure part

def dedupe(rows: Iterable[Dict]) -> List[Dict]:
    """One row per ad: the same url, or the same title at the same company."""
    seen, kept = set(), []
    for row in rows:
        keys = {("url", job_key(row.get("job_url"))),
                ("ad", normalise(str(row.get("title") or "")), company_key(row.get("company")))}
        if keys & seen:
            continue
        seen |= keys
        kept.append(row)
    return kept


def signals(row: Dict, known: KnownAds) -> str:
    marks = []
    text = f"{row.get('title') or ''} {'' if blank(row.get('description')) else row['description']}"
    if INTERNSHIP.search(text):
        marks.append("⛔ stage?")
    if known.note_with_job(row.get("job_url")):
        marks.append("📁 già nel vault")
    else:
        note = known.note_for_company(row.get("company"))
        if note:
            marks.append(f"🔁 [[{note}]]")
    return " ".join(marks)


def salary(row: Dict) -> str:
    low, high = row.get("min_amount"), row.get("max_amount")
    if blank(low) and blank(high):
        return ""
    span = "-".join(f"{int(v):,}".replace(",", ".") for v in (low, high) if not blank(v))
    unit = "" if blank(row.get("interval")) else f"/{row['interval']}"
    return f"{span} {'' if blank(row.get('currency')) else row['currency']}{unit}".strip()


def cell(value) -> str:
    return "" if blank(value) else str(value).replace("|", "/").replace("\n", " ").strip()


def render(rows: List[Dict]) -> str:
    header = ["Data", "Sito", "Titolo", "Azienda", "Luogo", "RAL", "Segnali", "Link"]
    lines = ["| " + " | ".join(header) + " |", "|" + "---|" * len(header)]
    for row in sorted(rows, key=lambda r: cell(r.get("date_posted")), reverse=True):
        lines.append("| " + " | ".join(cell(v) for v in (
            row.get("date_posted"), row.get("site"), row.get("title"), row.get("company"),
            row.get("location"), salary(row), row.get("segnali"), row.get("job_url"))) + " |")
    return "\n".join(lines)


# ------------------------------------------------------------ the boards

def search(terms: List[str], args) -> Tuple[List[Dict], List[str]]:
    from jobspy import scrape_jobs  # heavy (pandas); only the search needs it

    rows, failed = [], []
    for term in terms:
        try:
            frame = scrape_jobs(
                site_name=args.siti, search_term=term,
                location=args.luogo,
                is_remote=args.remoto, country_indeed=COUNTRY,
                results_wanted=args.risultati, hours_old=args.giorni * 24,
                linkedin_fetch_description=args.descrizioni, verbose=0)
        except Exception as error:  # one board failing must not lose the others
            failed.append(f"{term}: {error}")
            continue
        for row in frame.to_dict("records"):
            row["cercato"] = term
            rows.append(row)
    return rows, failed


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("termini", nargs="+", help='uno o più termini, es. "AI Engineer"')
    parser.add_argument("--luogo", default="Italia", help="città o regione (default tutta Italia)")
    parser.add_argument("--remoto", action="store_true", help="solo annunci da remoto")
    parser.add_argument("--siti", nargs="+", default=list(SITES),
                        help=f"bacheche JobSpy (default {' '.join(SITES)})")
    parser.add_argument("--giorni", type=int, default=7, help="pubblicati negli ultimi N giorni")
    parser.add_argument("--risultati", type=int, default=20, help="per termine e per sito")
    parser.add_argument("--descrizioni", action="store_true",
                        help="scarica anche il testo degli annunci LinkedIn (più lento)")
    parser.add_argument("--csv", type=Path, help="salva qui tutte le colonne, testo compreso")
    args = parser.parse_args(argv)

    rows, failed = search(args.termini, args)
    for line in failed:
        print(f"[ERRORE] {line}", file=sys.stderr)
    if failed and len(failed) == len(args.termini):
        return 1

    rows = dedupe(rows)
    known = KnownAds(Vault.find(ROOT))
    for row in rows:
        row["segnali"] = signals(row, known)

    print(render(rows))
    print(f"\n{len(rows)} annunci unici.", file=sys.stderr)
    if args.csv:
        import pandas as pd
        pd.DataFrame(rows).to_csv(args.csv, index=False)
        print(f"CSV: {args.csv}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
