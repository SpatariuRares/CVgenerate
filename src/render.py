"""One call from a CV to a PDF, and whether the content fitted.

    pdf, fit = render(cv, ats=False, photo=path, source_file=profile.content)

The verdict is a value. `fit.warnings` non-empty means content was clipped, or
is about to be: the designed layout is one page with auto page breaks off, so
whatever runs past the bottom is dropped by the PDF without an error. `fit.notes`
is the room left in each column and whether the photo was shrunk - worth reading
before adding a line, not a failure. The ATS layout flows onto further pages by
design; `fit.pages` says how many.
"""

from dataclasses import dataclass
from typing import Optional, Tuple

from .models import CVData
from .renderer import ModernCV
from .renderer_ats import ATSCV


@dataclass(frozen=True)
class Fit:
    warnings: Tuple[str, ...]
    notes: Tuple[str, ...]
    pages: int

    @property
    def clipped(self) -> bool:
        return bool(self.warnings)


def render(cv: CVData, *, ats: bool = False, photo: Optional[str] = None,
           source_file: str = "") -> Tuple[bytes, Fit]:
    """The PDF bytes of `cv` in one of the two layouts, and how it fitted.

    `photo` is ignored by the ATS layout. `source_file` is the content file the
    CV came from: its modification time is the PDF's creation date, so the same
    content always renders to the same bytes.
    """
    pdf = ATSCV() if ats else ModernCV()
    pdf.set_document_metadata(cv, str(source_file))
    pdf.render(cv, None if ats else photo)
    fit = Fit(tuple(pdf.fit_warnings), tuple(pdf.fit_notes), pdf.pages_count)
    return bytes(pdf.output()), fit
