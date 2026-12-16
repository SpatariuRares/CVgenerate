"""Check every figure in a CV against the vault's metrics table.

Golden rule 1 in `brain/Home.md` says a number that is not in the metrics table
(`Metriche.md` / `Metrics.md`) with its source does not go in the CV. Nothing has
ever enforced it: `check_shape.py` compares a content file against its mirror,
`build.sh` measures millimetres, and neither looks at what the bullets claim.

This reads the number column of that table, then every prose field of each
content JSON and of every mirror of it, in whatever languages exist, and reports:

  UNEXPLAINED the number is nowhere in the table. Either it gets a row with its
              source, or it comes out of the CV.
  OVERCLAIM   the CV claims more than the table grants - `over 4 portals` where
              the row says exactly 4. This is the error that does not survive an
              interview: a CV that says "10k+ active users" when the figure is
              installs is making a stronger claim than the truth.
  weaker      the table grants a `+` the CV does not use. Reported, not failed:
              understating is allowed, inventing is not.

A `+` written in words counts as a `+`: "oltre 40 API" and "passing 10,000
installs" satisfy a row that reads `40+` and `10.000+`.

Matching is by digits, not by meaning: a 6 anywhere in the table satisfies any
6 in the CV. This catches an invented figure and an inflated one - not a real
figure attached to the wrong fact. That judgement stays human.

    scripts/check_numbers.py                      # every profile
    scripts/check_numbers.py profiles/AI/content.json

What is deliberately not scanned: `contacts`, `name`, `photo`, the date fields,
the skill lists and `privacy_notice`. A phone number, `Java 17` and the article
number of a privacy law are not claims about a career. Years (1900-2100) and
versions glued to a capitalised word (`Java 8`, `Dynamics 365`) are skipped for
the same reason - inside prose, where the rest is checked.
"""

import re
import sys
from pathlib import Path

CODE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CODE))

from src.config import data_root  # noqa: E402

ROOT = data_root()

from src import mirror  # noqa: E402
from src.profile import Profile  # noqa: E402
from src.vault import Vault, table_rows  # noqa: E402


def metrics_file():
    return Vault.find(ROOT).metrics_file

NUMBER = re.compile(r"\d[\d.,]*\+?%?")
# "more than" in English and Italian: a '+' spelled out in words.
# Up to two words may sit between it and the figure ("superando le 10.000").
MORE_THAN = re.compile(
    r"\b(oltre|pi[uù] di|superand\w*|superat\w*|almeno|more than|passing|"
    r"surpassing|exceeding|upwards of)(?:\s+\w+){0,2}\s*$", re.IGNORECASE)
# `over` is the ambiguous one: "over 6 tools" means across, not more than. It
# is allowed to satisfy a '+' the table grants, but never to raise an overclaim.
MAYBE_MORE = re.compile(r"\bover(?:\s+\w+){0,2}\s*$", re.IGNORECASE)
THOUSANDS = re.compile(r"^(\d{1,3})(?:[.,](\d{3}))+$")


def digits_of(token):
    """`10.000+` -> (10000, '+'), `80%` -> (80, '%'), `2,5` -> (2.5, '')."""
    suffix = ""
    if token.endswith("%"):
        suffix, token = "%", token[:-1]
    if token.endswith("+"):
        suffix, token = "+", token[:-1]
    token = token.strip(".,")
    if not token:
        return None
    if THOUSANDS.match(token):
        return int(re.sub(r"[.,]", "", token)), suffix
    token = token.replace(",", ".")
    try:
        value = float(token)
    except ValueError:
        return None
    return (int(value) if value.is_integer() else value), suffix


def metric_claims(path):
    """{digits: {suffixes}} from the first column of the metrics table."""
    claims = {}
    for cells in table_rows(path.read_text(encoding="utf-8").splitlines()):
        cell = cells[0]
        if cell.strip().lower() == "numero":
            continue
        for token in NUMBER.findall(cell):
            parsed = digits_of(token)
            if parsed:
                claims.setdefault(parsed[0], set()).add(parsed[1])
    return claims


def claims_more(text, start):
    """(means '+', might mean '+') for the words before the figure."""
    before = text[:start]
    if MORE_THAN.search(before):
        return True, True
    return False, bool(MAYBE_MORE.search(before))


def is_version(text, start):
    """`Java 8`, `Dynamics 365`, `HTML5`, `ES6+` - a version, not a claim."""
    before = text[:start]
    if before and before[-1].isalpha():          # glued: HTML5, fpdf2
        return True
    word = re.search(r"([A-Za-z.+#]+)\s$", before)
    return bool(word) and word.group(1)[0].isupper()


def prose(data):
    """(field path, text) for every field that can carry a claim."""
    for key in mirror.CLAIM_SCALARS:
        if isinstance(data.get(key), str):
            yield key, data[key]
    for key, subkeys in mirror.CLAIM_OBJECTS.items():
        for index, item in enumerate(data.get(key) or []):
            if not isinstance(item, dict):
                continue
            for subkey in subkeys:
                value = item.get(subkey)
                if isinstance(value, str):
                    yield f"{key}[{index}].{subkey}", value
                elif isinstance(value, list):
                    for line_no, line in enumerate(value):
                        if isinstance(line, str):
                            yield f"{key}[{index}].{subkey}[{line_no}]", line


def snippet(text, start, end, width=46):
    left = max(0, start - width)
    right = min(len(text), end + width)
    return ("..." if left else "") + text[left:right].strip() + ("..." if right < len(text) else "")


def label_of(path):
    """Repo-relative when it is in the repo, plain path when it is not."""
    try:
        return path.relative_to(ROOT)
    except ValueError:
        return path


def audit(path, claims):
    table = metrics_file().name
    data = mirror.read(path)
    checked, problems = 0, []
    for field, text in prose(data):
        for match in NUMBER.finditer(text):
            parsed = digits_of(match.group())
            if not parsed:
                continue
            value, suffix = parsed
            if isinstance(value, int) and 1900 <= value <= 2100:
                continue
            if is_version(text, match.start()):
                continue
            checked += 1
            context = snippet(text, match.start(), match.end())
            if value not in claims:
                problems.append(("UNEXPLAINED", match.group(), field, context))
                continue
            granted = claims[value]
            wanted = "/".join(sorted(f"{value}{s}" for s in granted))
            if suffix == "%" and "%" not in granted:
                problems.append(("OVERCLAIM", f"{match.group()} ({table}: {wanted})",
                                 field, context))
                continue
            says_more, might_say_more = claims_more(text, match.start())
            claimed_plus = suffix == "+" or says_more
            if claimed_plus and "+" not in granted:
                problems.append(("OVERCLAIM", f"{match.group()} ({table}: {wanted})",
                                 field, context))
            elif granted == {"+"} and not (claimed_plus or might_say_more):
                problems.append(("weaker", f"{match.group()} ({table}: {wanted})",
                                 field, context))
    return checked, problems


def main(argv):
    metrics = metrics_file()
    if not metrics.exists():
        print(f"[NUMBERS] {label_of(metrics)} not found - nothing to check against. "
              "Copy brain.example/ to brain/ first.")
        return 2
    claims = metric_claims(metrics)
    if not claims:
        print(f"[NUMBERS] No figures in {metrics.name} yet - nothing to check "
              "against. That is the normal state of a fresh vault, not a failure.")
        return 0

    if argv:
        profiles = [(Path(a), Profile.from_content(a, ROOT)) for a in argv]
    else:
        profiles = [(p.content, p) for p in Profile.all(ROOT)]

    if not profiles:
        print("[NUMBERS] No content file yet - copy profiles.example/content.json to "
              "profiles/base/content.json and build from the vault.")
        return 0

    status, total = 0, 0
    for content, profile in profiles:
        for path in [content] + profile.mirrors():
            if not path.exists():
                print(f"[NUMBERS] {label_of(path)} does not exist - skipped.")
                continue
            checked, problems = audit(path, claims)
            total += checked
            label = label_of(path)
            hard = [p for p in problems if p[0] != "weaker"]
            if not problems:
                print(f"  · {label}: {checked} figures, all in {metrics.name}")
                continue
            status = status or bool(hard)
            mark = "✗" if hard else "·"
            print(f"  {mark} {label}: {checked} figures, "
                  f"{len(hard)} to resolve, {len(problems) - len(hard)} understated")
            for kind, token, field, context in problems:
                print(f"      {kind:<11} {token:<28} {field}")
                print(f"                  {context}")

    print()
    if status:
        print("[NUMBERS] A figure is either in the vault's metrics table with its source, or "
              "out of the CV. Fix the vault first, then the JSON pair - and remember "
              "the mirror, or the Italian PDF goes stale.")
    else:
        print(f"[NUMBERS] OK - {total} figures, every one traceable to {metrics.name}. "
              "Lines marked 'weaker' are understatements, which are allowed.")
    return status


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
