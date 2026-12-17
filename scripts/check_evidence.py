"""Check the vault against golden rules 2, 3 and 7 in brain/Home.md.

Rule 2: every skill declared in a CV has an evidence. A note in `brain/Skills/`
that links no achievement and no project is a skill claimed on nothing, and a
skill string in a content JSON that the vault has never heard of is worse - it
is a claim with no note at all.

Rule 3: an inconsistency gets resolved, not chosen. A skill with no evidence is
therefore not automatically an error: if `brain/Domande aperte.md` links its
note, the hole is known and tracked, which is what rule 3 asks for. It is
reported and does not fail the run. `brain/Skills/Next.js.md` is that case.

What is checked:

  dead links        every [[wikilink]] in brain/ resolves to a note, in brain/ or
                    in the Obsidian vault that encloses it. Template files and
                    links containing "..." are examples, and skipped
  evidence          each Skills/ note links an Achievement/ or Progetti/ note,
                    or is tracked in Domande aperte.md
  registry          each skill string in profiles/*/content.json is a Skills/ note,
                    one of its aliases, or registered in Skills/_Index.md - the
                    alias table, the "Skill dichiarate senza nota" list, or a
                    "Registro" table. A Registro row carries the evidence next to
                    the name, which is what rule 2 is actually asking for
  sediment          golden rule 7: a note that links the same note twice, links
                    an ad from outside Annunci/ (where a row came from is text,
                    not a link), or keeps dated sections instead of its current
                    state. Ads may keep dated sections; Home and the indexes are
                    hubs and are skipped. Reported, never a failure: rewriting a
                    note is a decision, and the check-vault skill makes it
  freshness         Projects/ notes whose `synced:` is older than 90 days,
                    which cv-from-ad says not to trust - resync them with
                    the repo-evidence skill

    scripts/check_evidence.py [--stale-days N]

The registry fix belongs in the vault, not here: a skill the CV declares and the
vault ignores gets a note with its evidence, or a line in _Indice.md, or it
comes out of the CV. Choosing which is a decision, and decisions live in brain/.
"""

import re
import sys
from datetime import date
from pathlib import Path
from collections import Counter
from typing import List, NamedTuple, Optional, Tuple

CODE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CODE))

from src.config import data_root  # noqa: E402

ROOT = data_root()

from src import mirror  # noqa: E402
from src.profile import Profile  # noqa: E402
from src.vault import (DATED_HEADING, EVIDENCE_DIRS, Vault, is_placeholder,  # noqa: E402
                       is_template, normalise, sections, table_rows)

# Section headings of the skill index, matched as substrings of a lowercased heading.
REGISTRY_HEADINGS = ("registro", "registry")
ALIAS_HEADINGS = ("regola alias", "alias rule")
WITHOUT_NOTE_HEADINGS = ("senza nota", "without a note")


class Problem(NamedTuple):
    kind: str
    detail: str
    # The vault note this problem is about, when there is one: what a hook
    # scopes its verdict by. A skill unknown to the vault is about a CV, not a note.
    note: Optional[Path] = None


def heading_matches(heading, needles):
    return any(needle in heading for needle in needles)


def alias_list(value):
    return [part.strip() for part in value.strip("[]").split(",") if part.strip()]


def resolve(target, by_path, by_name):
    target = target.strip().rstrip("/")
    return target in by_path or normalise(target) in by_name


def check_links(vault, problems):
    all_notes = vault.notes()
    by_path = {str(p.relative_to(vault.path).with_suffix("")) for p in all_notes}
    by_name = {normalise(p.stem) for p in all_notes}
    for path in all_notes:
        if is_template(path):
            continue
        for target in vault.wikilinks(path):
            if is_placeholder(target):
                continue
            if not resolve(target, by_path, by_name) and not vault.resolves_outside(target):
                problems.append(Problem("dead link",
                                        f"[[{target}]] in {path.relative_to(vault.path.parent)}",
                                        path))


def check_evidence(vault, reports, problems):
    tracked = vault.text(vault.open_questions_file)
    prefixes = tuple(f"{name}/" for name in EVIDENCE_DIRS)
    for path in sorted(vault.skills_dir.glob("*.md")):
        if path.name.startswith("_") or is_template(path):
            continue
        if any(target.startswith(prefixes) for target in vault.wikilinks(path)):
            continue
        where = f"{vault.name}/Skills/{path.name}"
        if path.stem in tracked:
            reports.append(("no evidence, tracked", f"{where} -> Domande aperte.md"))
        else:
            problems.append(Problem("no evidence", f"{where} links no achievement and no project",
                                    path))


def sediment(vault, path) -> List[str]:
    """What golden rule 7 finds in one note, one phrase per kind; empty when clean."""
    if is_template(path) or vault.is_hub(path):
        return []
    targets = [target.strip() for target in vault.wikilinks(path)]
    counts = Counter(targets)
    found = []
    repeated = sorted(t for t, n in counts.items() if n > 1)
    if repeated:
        found.append(f"{len(repeated)} note(s) linked more than once ({', '.join(repeated[:3])})")
    ad_links = [t for t in counts if vault.is_ad_link(t)]
    if ad_links:
        where = "another ad" if vault.is_ad(path) else "an ad"
        found.append(f"{len(ad_links)} link(s) to {where}")
    if not vault.is_ad(path):
        dated = len(DATED_HEADING.findall(vault.text(path)))
        if dated:
            found.append(f"{dated} dated section(s)")
    return found


def check_sediment(vault, reports):
    for path in vault.notes():
        found = sediment(vault, path)
        if found:
            reports.append(("sediment", f"{vault.relative(path)}: {'; '.join(found)}"))


def registry(vault):
    """Every spelling of a skill the vault knows about."""
    known = set()
    for path in vault.skills_dir.glob("*.md"):
        if path.name.startswith("_"):
            continue
        known.add(normalise(path.stem))
        known.update(normalise(a) for a in alias_list(vault.frontmatter(path).get("alias", "")))

    known.update(index_spellings(vault))
    return {k for k in known if k}


def index_spellings(vault):
    """What brain/Skills/_Indice.md registers, and only what it registers.

    Three places, all explicit: the first column of the alias table (the
    spelling the vault prescribes for the CV), the prose list of skills declared
    without a note, and the first column of any "Registro" table. The second
    column of the alias table is deliberately ignored - it lists the spellings
    that are *not* enough on their own.
    """
    spellings = set()
    index = vault.skills_index
    if not index.exists():
        return set()
    for heading, section in sections(vault.text(index)):
        if heading_matches(heading, ALIAS_HEADINGS + REGISTRY_HEADINGS):
            for cells in table_rows(section.splitlines()):
                cell = normalise(cells[0].replace("`", "").replace("*", ""))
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


def check_registry(known, profiles, reports, problems):
    """One line per unknown skill, not per occurrence: the same pill missing from
    the vault in three profiles is one thing to decide, not three."""
    unknown = {}
    for profile in profiles:
        data = mirror.read(profile.content)
        for slot in mirror.SKILL_FIELDS:
            for skill in data.get(slot) or []:
                target = normalise(skill)
                bare = normalise(re.sub(r"\(.*?\)", "", skill))
                if any(entry in (target, bare) or entry in target or target in entry
                       for entry in known):
                    continue
                unknown.setdefault(skill, set()).add(profile.name)
    for skill, where in sorted(unknown.items()):
        problems.append(Problem("unknown skill",
                                f"{skill!r} - declared in {', '.join(sorted(where))}, "
                                "no note, no alias, not in the skill index"))
    reports.append(("registry", f"{len(known)} spellings known to the vault"))


def check_freshness(vault, stale_days, reports, today=None):
    today = today or date.today()
    for path in sorted(vault.projects_dir.glob("*.md")):
        if is_template(path):
            continue
        fields = vault.frontmatter(path)
        where = f"{vault.name}/{path.parent.name}/{path.name}"
        # `sincronizzato:` is the key of a vault written before 2.0.0.
        raw = fields.get("synced") or fields.get("sincronizzato", "")
        try:
            age = (today - date.fromisoformat(raw)).days
        except ValueError:
            reports.append(("no sync date", f"{where} has synced: {raw or '(missing)'}"))
            continue
        if age > stale_days:
            reports.append(("stale", f"{where} last synced {age} days ago"))
        if not fields.get("repo") and not fields.get("link"):
            reports.append(("no repo", f"{where} names no repository"))


def audit(vault, profiles, stale_days=90) -> Tuple[list, list]:
    """(reports, problems) for the whole vault. A problem fails the run; a report does not."""
    problems, reports = [], []
    check_links(vault, problems)
    check_evidence(vault, reports, problems)
    check_registry(registry(vault), profiles, reports, problems)
    check_freshness(vault, stale_days, reports)
    check_sediment(vault, reports)
    return reports, problems


def main(argv):
    stale_days = 90
    if len(argv) == 2 and argv[0] == "--stale-days":
        stale_days = int(argv[1])
    elif argv:
        print("usage: check_evidence.py [--stale-days N]", file=sys.stderr)
        return 2

    vault = Vault.find(ROOT)
    reports, problems = audit(vault, Profile.all(ROOT), stale_days)

    print(f"[EVIDENCE] {len(vault.notes())} notes in {vault.name}/\n")
    for kind, detail in reports:
        print(f"  · {kind:<22} {detail}")
    if reports and problems:
        print()
    for problem in problems:
        print(f"  ✗ {problem.kind:<22} {problem.detail}")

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
