"""What both layouts share: a PDF that carries a CV.

Text made safe for the core fonts, contacts made clickable, the metadata some
ATS read before parsing, and somewhere to record whether the content fitted.
Each layout (`renderer.ModernCV`, `renderer_ats.ATSCV`) adds only its own
drawing; `render.render` is the one call that drives either.
"""

from fpdf import FPDF

from .config import pdf_creation_date
from .models import CVData


class CVDocument(FPDF):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Filled while drawing, read by `render.render`. A layout appends here
        # instead of printing, so the verdict is a value and not a log line.
        self.fit_warnings = []   # content clipped, or about to be
        self.fit_notes = []      # room left, photo shrunk: worth reading, not failing

    def sanitize_text(self, text: str) -> str:
        if not text:
            return ""

        # Replace common unicode chars incompatible with Latin-1
        replacements = {
            '‑': '-',  # non-breaking hyphen
            '–': '-',  # en dash
            '—': '-',  # em dash
            '‘': "'",  # left single quote
            '’': "'",  # right single quote
            '“': '"',  # left double quote
            '”': '"',  # right double quote
            '•': '*',  # bullet
            '…': '...', # ellipsis
        }
        for char, repl in replacements.items():
            text = text.replace(char, repl)

        # Attempt to encode to latin-1, replacing unknown chars with ?
        try:
            return text.encode('latin-1', errors='replace').decode('latin-1')
        except Exception:
            return text

    @staticmethod
    def contact_link(contact: str) -> str:
        """Clickable target for a contact line, or "" when there is nothing to open.

        Contacts are plain text so they stay readable to ATS parsers; the link
        is layered on top as a PDF annotation for the humans who click.
        """
        value = contact.strip()
        if '@' in value and ' ' not in value:
            return f"mailto:{value}"
        if value.lower().startswith(('http://', 'https://')):
            return value
        if any(value.lower().startswith(d) for d in ('www.', 'linkedin.com', 'github.com')):
            return f"https://{value}"
        digits = value.replace(' ', '')
        if digits.startswith('+') and digits[1:].isdigit():
            return f"tel:{digits}"
        return ""

    @staticmethod
    def project_link(link: str) -> str:
        """Project links are written without a scheme in the content file."""
        return f"https://{link}"

    def set_document_metadata(self, data: CVData, source_file: str = "") -> None:
        """Fill the PDF metadata fields some ATS read before parsing the text.

        `source_file` is the content JSON this CV was built from; its
        modification time becomes the PDF creation date, so an unchanged CV
        rebuilds to an identical file. See `config.pdf_creation_date`.
        """
        self.set_title(f"{data.name} - {data.title}")
        self.set_author(data.name)
        self.set_subject(data.title)
        self.set_keywords(", ".join(
            data.skills_primary + data.skills_secondary
            + data.skills_tertiary + data.soft_skills))
        self.set_creator("CVgenerate")
        self.set_creation_date(pdf_creation_date(source_file))
