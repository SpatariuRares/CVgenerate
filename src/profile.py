"""A profile: one tag, and every file that belongs to it.

    tag ""      -> profiles/base/content.json   profiles/base/mirror_it.json   output/base/
    tag "ACME"  -> profiles/ACME/content.json   profiles/ACME/mirror_it.json   output/ACME/

One folder per profile holds its pair: the content file (English) and one mirror
per other language. This is the only place that spells the convention out.
`scripts/build.sh`, the checks and the hooks all ask a `Profile` for a path
instead of building one, so a rename touches this file and nothing else.

Standard library only: the hooks import it.
"""

import re
from dataclasses import dataclass
from pathlib import Path
from typing import Dict, List, Optional

from .config import PDF_STEM

ROOT = Path(__file__).resolve().parent.parent

PROFILES_DIR = "profiles"
CONTENT_NAME = "content.json"
# The untagged profile has no tag to name its folders after.
BASE_NAME = "base"
# A template to copy, not a candidacy: never built, never checked.
EXAMPLE_TAG = "example"
_MIRROR = re.compile(r"^mirror_(?P<lang>[A-Za-z-]+)\.json$")
_PDF = re.compile(r"_CV_(?P<lang>[A-Z]{2})(?P<ats>_ATS)?\.pdf$")


def pdf_stem(name: str = "") -> str:
    """`config.PDF_STEM`, or `<Name>_CV` from the CV's own name when it is None."""
    if PDF_STEM:
        return PDF_STEM
    return f"{re.sub(r'[^A-Za-z0-9]+', '_', name.strip()).strip('_') or 'cv'}_CV"


def _tag_of_folder(name: str) -> str:
    return "" if name == BASE_NAME else name


@dataclass(frozen=True)
class Profile:
    tag: str = ""
    root: Path = ROOT

    # ------------------------------------------------------------ lookup

    @classmethod
    def from_content(cls, path, root: Path = ROOT) -> "Profile":
        """The profile a content file belongs to: the folder it sits in names it."""
        path = Path(path)
        if path.name != CONTENT_NAME:
            raise ValueError(f"{path} is not a content file ({PROFILES_DIR}/<TAG>/{CONTENT_NAME})")
        return cls(_tag_of_folder(path.resolve().parent.name), root)

    @classmethod
    def of_file(cls, path, root: Path = ROOT) -> Optional["Profile"]:
        """The profile whose content file or mirror this is, or None.

        The example template is not a profile; neither is anything outside
        `profiles/<TAG>/`.
        """
        # Measured from the resolved `profiles/`, which may be a link to a
        # folder elsewhere (a private checkout): resolving only the edited
        # path would leave it outside the root.
        try:
            rel = Path(path).resolve().relative_to((root / PROFILES_DIR).resolve())
        except ValueError:
            return None
        if len(rel.parts) != 2:
            return None
        folder, name = rel.parts
        if folder == EXAMPLE_TAG or not (name == CONTENT_NAME or _MIRROR.match(name)):
            return None
        return cls(_tag_of_folder(folder), root)

    @classmethod
    def all(cls, root: Path = ROOT) -> List["Profile"]:
        """Every profile with a content file, the example excluded: base first, then by tag."""
        folder = root / PROFILES_DIR
        if not folder.is_dir():
            return []
        found = [cls(_tag_of_folder(path.parent.name), root)
                 for path in folder.glob(f"*/{CONTENT_NAME}")
                 if path.parent.name != EXAMPLE_TAG]
        return sorted(found, key=lambda p: (p.tag != "", p.tag))

    # ------------------------------------------------------------- names

    @property
    def name(self) -> str:
        """`ACME`, or `base` for the untagged profile."""
        return self.tag or BASE_NAME

    # ------------------------------------------------------------- files

    @property
    def folder(self) -> Path:
        """Where the pair lives: the content file and its mirrors."""
        return self.root / PROFILES_DIR / self.name

    @property
    def content(self) -> Path:
        return self.folder / CONTENT_NAME

    def mirror(self, lang: str) -> Path:
        """The full copy of the CV in `lang`. English has none: it is the content file."""
        return self.folder / f"mirror_{lang}.json"

    def mirrors(self) -> List[Path]:
        """Every mirror that exists, in whatever languages."""
        if not self.folder.is_dir():
            return []
        return sorted(p for p in self.folder.iterdir() if _MIRROR.match(p.name))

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
