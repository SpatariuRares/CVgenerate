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

from .config import data_root

ROOT = data_root()

VAULT_DIRS = ("brain", "brain.example")
METRICS_FILES = ("Metriche.md", "Metrics.md")
INDEX_FILES = ("_Indice.md", "_Index.md")
OPEN_QUESTION_FILES = ("Domande aperte.md", "Open questions.md")
SKILLS_DIR = "Skills"
EVIDENCE_DIRS = ("Achievement", "Achievements", "Progetti", "Projects")
PROJECT_DIRS = ("Progetti", "Projects")
# Where a note can carry or break an evidence: the claim, and what satisfies it.
EVIDENCE_GRAPH_DIRS = (SKILLS_DIR,) + EVIDENCE_DIRS
AD_DIRS = ("Annunci", "Ads")
# Navigation notes: they link everything below them by design.
HUB_FILES = INDEX_FILES + ("Home.md",)
# The folder that marks the root of the Obsidian vault `brain/` may live inside.
OBSIDIAN_MARKER = ".obsidian"

WIKILINK = re.compile(r"\[\[([^\]\[|#]+)")
DATED_HEADING = re.compile(r"(?m)^#{2,3} .*\b\d{1,2}/\d{1,2}/\d{4}\b")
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

    def relative(self, path: Path) -> Optional[Path]:
        """The path inside the vault, or None when it lies outside."""
        try:
            return Path(path).resolve().relative_to(self.path.resolve())
        except ValueError:
            return None

    def is_ad(self, path: Path) -> bool:
        rel = self.relative(path)
        return rel is not None and len(rel.parts) >= 2 and rel.parts[0] in AD_DIRS

    def is_hub(self, path: Path) -> bool:
        return Path(path).name in HUB_FILES

    def is_ad_link(self, target: str) -> bool:
        """A link to one ad. The ad index is a hub, not an ad."""
        parts = target.strip().split("/")
        return len(parts) >= 2 and parts[0] in AD_DIRS and parts[-1] + ".md" not in INDEX_FILES

    def resolves_outside(self, target: str) -> bool:
        """Does `target` name a note elsewhere in the Obsidian vault that encloses
        this one? `brain/` can be one folder of a larger vault, and Obsidian
        resolves `[[10_Projects/Auxio/piano]]` from that vault's root."""
        if "/" not in target:
            return False
        for parent in self.path.resolve().parents:
            if (parent / OBSIDIAN_MARKER).is_dir():
                return (parent / f"{target.strip()}.md").is_file()
        return False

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
