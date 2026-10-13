"""The Obsidian vault in `brain/`, read the way the checks need it.

Notes, their frontmatter and wikilinks, markdown table rows, and the handful of
files whose names exist in two dialects (`Metriche.md` / `Metrics.md`,
`Progetti/` / `Projects/`...). A fresh clone only has `brain.example/`, which is
the same shape in English; `Vault.find` picks whichever exists, and a test can
point a `Vault` at any folder.

Reads are cached per instance: a check that walks every note twice reads each
file once.

Standard library only: the hooks import it.
"""

import re
from functools import lru_cache
from pathlib import Path
from typing import Dict, Iterable, List, Optional, Tuple

ROOT = Path(__file__).resolve().parent.parent

VAULT_DIRS = ("brain", "brain.example")
METRICS_FILES = ("Metriche.md", "Metrics.md")
INDEX_FILES = ("_Indice.md", "_Index.md")
OPEN_QUESTION_FILES = ("Domande aperte.md", "Open questions.md")
SKILLS_DIR = "Skills"
EVIDENCE_DIRS = ("Achievement", "Achievements", "Progetti", "Projects")
PROJECT_DIRS = ("Progetti", "Projects")
# Where a note can carry or break an evidence: the claim, and what satisfies it.
EVIDENCE_GRAPH_DIRS = (SKILLS_DIR,) + EVIDENCE_DIRS

WIKILINK = re.compile(r"\[\[([^\]\[|#]+)")
FRONTMATTER = re.compile(r"\A---\n(.*?)\n---", re.DOTALL)


def normalise(text: str) -> str:
    """Lowercase, every run of whitespace collapsed to one space, ends trimmed."""
    return re.sub(r"\s+", " ", text).strip().lower()


def table_rows(lines: Iterable[str]) -> List[List[str]]:
    """The cells of every markdown table row, separator rows skipped.

    Cells are returned as written, untrimmed: a caller that cares about
    surrounding spaces still sees them.
    """
    rows = []
    for line in lines:
        if not line.strip().startswith("|"):
            continue
        cells = line.strip().strip("|").split("|")
        if set(cells[0]) <= set("-: "):
            continue
        rows.append(cells)
    return rows


def sections(text: str) -> List[Tuple[str, str]]:
    """(normalised first line, whole section) for every `## ` section.

    The first one is whatever precedes the first `## ` heading. The section text
    keeps its heading line, so a caller slicing prose out of it decides itself
    whether to drop it.
    """
    return [(normalise(section.splitlines()[0] if section else ""), section)
            for section in re.split(r"\n## ", text)]


def is_template(path: Path) -> bool:
    """`_Template project.md` is a form to copy, not a note: its links are
    examples (`[[Achievements/...]]`) and its frontmatter is deliberately empty.
    Checking it turns a fresh clone red for no reason."""
    return path.name.startswith("_Template") or path.name == "README.md"


def is_placeholder(target: str) -> bool:
    """`[[Achievements/...]]` in an example row points nowhere on purpose."""
    return "..." in target


class Vault:
    def __init__(self, path: Path):
        self.path = Path(path)

    @classmethod
    def find(cls, root: Path = ROOT) -> "Vault":
        for name in VAULT_DIRS:
            if (root / name).is_dir():
                return cls(root / name)
        return cls(root / VAULT_DIRS[0])

    @property
    def name(self) -> str:
        return self.path.name

    def pick(self, *names: str, parent: Optional[Path] = None) -> Path:
        """First of these names that exists in the vault (or in `parent`)."""
        base = parent or self.path
        for name in names:
            if (base / name).exists():
                return base / name
        return base / names[0]

    # ------------------------------------------------------------ files

    @property
    def metrics_file(self) -> Path:
        return self.pick(*METRICS_FILES)

    @property
    def open_questions_file(self) -> Path:
        return self.pick(*OPEN_QUESTION_FILES)

    @property
    def skills_dir(self) -> Path:
        return self.path / SKILLS_DIR

    @property
    def skills_index(self) -> Path:
        return self.pick(*INDEX_FILES, parent=self.skills_dir)

    @property
    def projects_dir(self) -> Path:
        return self.pick(*PROJECT_DIRS)

    def in_evidence_graph(self, path: Path) -> bool:
        """Is this a note that can carry or break an evidence?"""
        try:
            rel = Path(path).resolve().relative_to(self.path.resolve())
        except ValueError:
            return False
        return len(rel.parts) >= 2 and rel.parts[0] in EVIDENCE_GRAPH_DIRS and rel.suffix == ".md"

    # ------------------------------------------------------------ notes

    def notes(self) -> List[Path]:
        return self._notes()

    @lru_cache(maxsize=None)
    def _notes(self) -> List[Path]:
        return sorted(self.path.rglob("*.md"))

    @lru_cache(maxsize=None)
    def text(self, path: Path) -> str:
        return Path(path).read_text(encoding="utf-8")

    def frontmatter(self, path: Path) -> Dict[str, str]:
        match = FRONTMATTER.search(self.text(path))
        if not match:
            return {}
        fields = {}
        for line in match.group(1).splitlines():
            if ":" not in line or line.startswith((" ", "-")):
                continue
            key, _, value = line.partition(":")
            fields[key.strip()] = value.strip()
        return fields

    def wikilinks(self, path: Path) -> List[str]:
        return WIKILINK.findall(self.text(path))
