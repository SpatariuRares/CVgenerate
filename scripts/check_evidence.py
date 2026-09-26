"""Check the vault against golden rules 2 and 3 in brain/Home.md.

Rule 2: every skill declared in a CV has an evidence. A note in `brain/Skills/`
that links no achievement and no project is a skill claimed on nothing, and a
skill string in a content JSON that the vault has never heard of is worse - it
is a claim with no note at all.

Rule 3: an inconsistency gets resolved, not chosen. A skill with no evidence is
therefore not automatically an error: if `brain/Domande aperte.md` links its
note, the hole is known and tracked, which is what rule 3 asks for. It is
reported and does not fail the run. `brain/Skills/Next.js.md` is that case.

What is checked:

  dead links        every [[wikilink]] in brain/ resolves to a note. Template
                    files and links containing "..." are examples, and skipped
  evidence          each Skills/ note links an Achievement/ or Progetti/ note,
                    or is tracked in Domande aperte.md
  registry          each skill string in assets/content*.json is a Skills/ note,
                    one of its aliases, or registered in Skills/_Index.md - the
                    alias table, the "Skill dichiarate senza nota" list, or a
                    "Registro" table. A Registro row carries the evidence next to
                    the name, which is what rule 2 is actually asking for
  freshness         Progetti/ notes whose `sincronizzato:` is older than 90 days,
                    which cv-da-annuncio says not to trust - resync them with
                    the evidenze-da-repo skill

    scripts/check_evidence.py [--stale-days N]

The registry fix belongs in the vault, not here: a skill the CV declares and the
vault ignores gets a note with its evidence, or a line in _Indice.md, or it
comes out of the CV. Choosing which is a decision, and decisions live in brain/.
"""

import json
import re
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL_SLOTS = ("skills_primary", "skills_secondary", "skills_tertiary", "soft_skills")

# The vault is `brain/`; a fresh clone only has the template next to it. Note and
# folder names exist in two dialects, so both are accepted and the repo keeps one
# script. Frontmatter keys (`tipo`, `alias`, `sincronizzato`) are the same in both.
VAULT_DIRS = ("brain", "brain.example")
INDEX_FILES = ("_Indice.md", "_Index.md")
OPEN_QUESTION_FILES = ("Domande aperte.md", "Open questions.md")
EVIDENCE_DIRS = ("Achievement", "Achievements", "Progetti", "Projects")
PROJECT_DIRS = ("Progetti", "Projects")
# Section headings, matched as substrings of a lowercased heading.
REGISTRY_HEADINGS = ("registro", "registry")
ALIAS_HEADINGS = ("regola alias", "alias rule")
WITHOUT_NOTE_HEADINGS = ("senza nota", "without a note")


def brain():
    for name in VAULT_DIRS:
        if (ROOT / name).is_dir():
            return ROOT / name
    return ROOT / VAULT_DIRS[0]


def pick(*names, parent=None):
    """First of these names that exists in the vault (or in `parent`)."""
    base = parent or brain()
    for name in names:
        if (base / name).exists():
            return base / name
    return base / names[0]


def heading_matches(heading, needles):
    return any(needle in heading for needle in needles)

WIKILINK = re.compile(r"\[\[([^\]\[|#]+)")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---", re.DOTALL)


def notes():
    return sorted(brain().rglob("*.md"))


def is_template(path):
    """`_Template project.md` is a form to copy, not a note: its links are
    examples (`[[Achievements/...]]`) and its frontmatter is deliberately empty.
    Checking it turns a fresh clone red for no reason."""
    return path.name.startswith("_Template") or path.name == "README.md"


def is_placeholder(target):
    """`[[Achievements/...]]` in an example row points nowhere on purpose."""
    return "..." in target


def frontmatter(path):
    match = FRONTMATTER.search(path.read_text(encoding="utf-8"))
    if not match:
        return {}
    fields = {}
    for line in match.group(1).splitlines():
        if ":" not in line or line.startswith((" ", "-")):
            continue
        key, _, value = line.partition(":")
        fields[key.strip()] = value.strip()
    return fields


def alias_list(value):
    return [part.strip() for part in value.strip("[]").split(",") if part.strip()]


def normalise(text):
    return re.sub(r"\s+", " ", text).strip().lower()


def resolve(target, by_path, by_name):
    target = target.strip().rstrip("/")
    return target in by_path or normalise(target) in by_name


def check_links(all_notes, problems):
    by_path = {str(p.relative_to(brain()).with_suffix("")) for p in all_notes}
    by_name = {normalise(p.stem) for p in all_notes}
    for path in all_notes:
        if is_template(path):
            continue
        for target in WIKILINK.findall(path.read_text(encoding="utf-8")):
            if is_placeholder(target):
                continue
            if not resolve(target, by_path, by_name):
                problems.append(("dead link", f"[[{target}]] in {path.relative_to(ROOT)}"))


def check_evidence(reports, problems):
    tracked = pick(*OPEN_QUESTION_FILES).read_text(encoding="utf-8")
    for path in sorted((brain() / "Skills").glob("*.md")):
        if path.name.startswith("_") or is_template(path):
            continue
        body = path.read_text(encoding="utf-8")
        links = WIKILINK.findall(body)
        prefixes = tuple(f"{name}/" for name in EVIDENCE_DIRS)
        if any(target.startswith(prefixes) for target in links):
            continue
        where = f"{brain().name}/Skills/{path.name}"
        if path.stem in tracked:
            reports.append(("no evidence, tracked", f"{where} -> Domande aperte.md"))
        else:
            problems.append(("no evidence", f"{where} links no achievement and no project"))


def registry(all_notes):
    """Every spelling of a skill the vault knows about."""
    known = set()
    for path in (brain() / "Skills").glob("*.md"):
        if path.name.startswith("_"):
            continue
        known.add(normalise(path.stem))
        fields = frontmatter(path)
        known.update(normalise(a) for a in alias_list(fields.get("alias", "")))

    known.update(index_spellings())
    return {k for k in known if k}


def index_spellings():
    """What brain/Skills/_Indice.md registers, and only what it registers.

    Three places, all explicit: the first column of the alias table (the
    spelling the vault prescribes for the CV), the prose list of skills declared
    without a note, and the first column of any "Registro" table. The second
    column of the alias table is deliberately ignored - it lists the spellings
    that are *not* enough on their own.
    """
    spellings = set()
    index = pick(*INDEX_FILES, parent=brain() / "Skills")
    if not index.exists():
        return set()
    text = index.read_text(encoding="utf-8")
    sections = re.split(r"\n## ", text)
    for section in sections:
        heading = normalise(section.splitlines()[0] if section else "")
        rows = [line for line in section.splitlines() if line.strip().startswith("|")]
        if heading_matches(heading, ALIAS_HEADINGS + REGISTRY_HEADINGS):
            for line in rows:
                cell = line.strip().strip("|").split("|")[0]
                if set(cell) <= set("-: "):
                    continue
                cell = normalise(cell.replace("`", "").replace("*", ""))
                if cell and cell not in ("nel cv va scritto", "write this in the cv",
                                         "skill", "competenza"):
                    spellings.add(cell)
        if heading_matches(heading, WITHOUT_NOTE_HEADINGS):
            prose = re.sub(r"\[\[[^\]]*\]\]", " ", section)
            for tail in ("Se una di queste", "If one becomes"):
                prose = prose.split(tail)[0]
            prose = prose[prose.find("\n"):]
            for item in re.split(r"[,.\n]", prose):
                item = normalise(item.replace("`", ""))
                if (item and len(item) > 1
                        and not item.startswith(("hanno meno", "they have less"))):
                    spellings.add(item)
    return spellings


def check_registry(known, reports, problems):
    """One line per unknown skill, not per occurrence: the same pill missing from
    the vault in three profiles is one thing to decide, not three."""
    unknown = {}
    for content in sorted((ROOT / "assets").glob("content*.json")):
        if content.name == "content_example.json":
            continue
        data = json.loads(content.read_text(encoding="utf-8"))
        for slot in SKILL_SLOTS:
            for skill in data.get(slot) or []:
                target = normalise(skill)
                bare = normalise(re.sub(r"\(.*?\)", "", skill))
                if any(entry in (target, bare) or entry in target or target in entry
                       for entry in known):
                    continue
                unknown.setdefault(skill, set()).add(content.stem.replace("content", "") or "base")
    for skill, where in sorted(unknown.items()):
        problems.append(("unknown skill",
                         f"{skill!r} - declared in {', '.join(sorted(where)).replace('_', '')}, "
                         "no note, no alias, not in the skill index"))
    reports.append(("registry", f"{len(known)} spellings known to the vault"))


def check_freshness(stale_days, reports):
    today = date.today()
    for path in sorted(pick(*PROJECT_DIRS).glob("*.md")):
        if is_template(path):
            continue
        fields = frontmatter(path)
        where = f"{brain().name}/{path.parent.name}/{path.name}"
        raw = fields.get("sincronizzato", "")
        try:
            age = (today - date.fromisoformat(raw)).days
        except ValueError:
            reports.append(("no sync date", f"{where} has sincronizzato: {raw or '(missing)'}"))
            continue
        if age > stale_days:
            reports.append(("stale", f"{where} last synced {age} days ago"))
        if not fields.get("repo") and not fields.get("link"):
            reports.append(("no repo", f"{where} names no repository"))


def main(argv):
    stale_days = 90
    if len(argv) == 2 and argv[0] == "--stale-days":
        stale_days = int(argv[1])
    elif argv:
        print("usage: check_evidence.py [--stale-days N]", file=sys.stderr)
        return 2

    all_notes = notes()
    problems, reports = [], []
    check_links(all_notes, problems)
    check_evidence(reports, problems)
    check_registry(registry(all_notes), reports, problems)
    check_freshness(stale_days, reports)

    print(f"[EVIDENCE] {len(all_notes)} notes in {brain().name}/\n")
    for kind, detail in reports:
        print(f"  · {kind:<22} {detail}")
    if reports and problems:
        print()
    for kind, detail in problems:
        print(f"  ✗ {kind:<22} {detail}")

    print()
    if problems:
        print("[EVIDENCE] Golden rule 2: a skill with no evidence either gets one, gets "
              "a line in the vault saying it is missing (then it is tracked, not an "
              "error), or comes out of the CV. Fix brain/, not this script.")
        return 1
    print("[EVIDENCE] OK - every link resolves, every skill note has an evidence or is "
          "tracked, every skill in a CV is known to the vault.")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
