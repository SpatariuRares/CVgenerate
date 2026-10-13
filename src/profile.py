"""A profile: one tag, and every file that belongs to it.

    tag ""        -> assets/content.json        translations/translations_it.json        output/base/
    tag "ACME"  -> assets/content_ACME.json translations/translations_ACME_it.json output/ACME/

This is the only place that spells the convention out. `scripts/build.sh`, the
checks and the hooks all ask a `Profile` for a path instead of building one, so
a rename touches this file and nothing else.

Standard library only: the hooks import it.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from .config import PDF_STEM

ROOT = Path(__file__).resolve().parent.parent

# The untagged profile has no tag to name its output folder after.
BASE_NAME = "base"
# A template to copy, not a candidacy: never built, never checked.
EXAMPLE_TAG = "example"
_CONTENT = re.compile(r"^content(?:_(?P<tag>[^.]+))?\.json$")
_PDF = re.compile(r"_CV_(?P<lang>[A-Z]{2})(?P<ats>_ATS)?\.pdf$")


def pdf_stem(name: str = "") -> str:
    """`config.PDF_STEM`, or `<Name>_CV` from the CV's own name when it is None."""
    if PDF_STEM:
        return PDF_STEM
    return f"{re.sub(r'[^A-Za-z0-9]+', '_', name.strip()).strip('_') or 'cv'}_CV"


@dataclass(frozen=True)
class Profile:
    tag: str = ""
    root: Path = ROOT

    # ------------------------------------------------------------ lookup

    @classmethod
    def from_content(cls, path, root: Path = ROOT) -> "Profile":
        """The profile a content file belongs to, wherever the file is."""
        match = _CONTENT.match(Path(path).name)
        if not match:
            raise ValueError(f"{path} is not a content file (assets/content[_TAG].json)")
        return cls(match.group("tag") or "", root)

    @classmethod
    def of_file(cls, path, root: Path = ROOT) -> Optional["Profile"]:
        """The profile whose content file or mirror this is, or None.

        The example template is not a profile; neither is anything outside
        `assets/` and `translations/`.
        """
        try:
            rel = Path(path).resolve().relative_to(root.resolve())
        except ValueError:
            return None
        if len(rel.parts) != 2:
            return None
        folder, name = rel.parts
        tag = None
        if folder == "assets":
            match = _CONTENT.match(name)
            tag = (match.group("tag") or "") if match else None
        elif folder == "translations":
            tag = cls._mirror_tag(name)
        if tag is None or tag == EXAMPLE_TAG:
            return None
        return cls(tag, root)

    @staticmethod
    def _mirror_tag(name: str) -> Optional[str]:
        """`translations_FE_it.json` -> "FE", `translations_it.json` -> ""."""
        match = re.match(r"^translations(?:_(?P<tag>.+))?_(?P<lang>[A-Za-z-]+)\.json$", name)
        if not match:
            return None
        return match.group("tag") or ""

    @classmethod
    def all(cls, root: Path = ROOT) -> List["Profile"]:
        """Every profile with a content file, the example excluded, sorted by file."""
        folder = root / "assets"
        if not folder.is_dir():
            return []
        found = []
        for path in sorted(folder.glob("content*.json")):
            match = _CONTENT.match(path.name)
            if match and match.group("tag") != EXAMPLE_TAG:
                found.append(cls(match.group("tag") or "", root))
        return found

    # ------------------------------------------------------------- names

    @property
    def name(self) -> str:
        """`ACME`, or `base` for the untagged profile."""
        return self.tag or BASE_NAME

    @property
    def _suffix(self) -> str:
        return f"_{self.tag}" if self.tag else ""

    # ------------------------------------------------------------- files

    @property
    def content(self) -> Path:
        return self.root / "assets" / f"content{self._suffix}.json"

    def mirror(self, lang: str) -> Path:
        """The full copy of the CV in `lang`. English has none: it is the content file."""
        return self.root / "translations" / f"translations{self._suffix}_{lang}.json"

    def mirrors(self) -> List[Path]:
        """Every mirror that exists, in whatever languages.

        Matched by name, not by glob: for the untagged profile the language code
        is the only thing after the underscore, and a glob would pick up every
        tagged profile as well.
        """
        folder = self.root / "translations"
        if not folder.is_dir():
            return []
        return sorted(p for p in folder.iterdir()
                      if p.name == self.mirror(p.stem.rsplit("_", 1)[-1]).name)

    @property
    def output_dir(self) -> Path:
        """One folder per candidacy, fixed file names inside it."""
        return self.root / "output" / self.name

    def pdf(self, lang: str, ats: bool = False, name: str = "") -> Path:
        """`name` is the CV's `name` field, used only when `config.PDF_STEM` is None."""
        return self.output_dir / f"{pdf_stem(name)}_{lang.upper()}{'_ATS' if ats else ''}.pdf"

    def ats_pdfs(self) -> Dict[str, Path]:
        """{LANG: path} for every ATS PDF already built for this profile."""
        found = {}
        if self.output_dir.is_dir():
            for path in sorted(self.output_dir.iterdir()):
                match = _PDF.search(path.name)
                if match and match.group("ats"):
                    found[match.group("lang")] = path
        return found
