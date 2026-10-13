"""Single-column renderer for applicant tracking systems.

`ModernCV` is the CV people read: two columns, a photo, coloured skill pills.
Many ATS parsers, however, scan a page row by row across its full width, and a
two-column layout hands them interleaved text - a sidebar skill landing in the
middle of a bullet. This renderer trades every visual flourish for a linear
top-to-bottom flow that survives that kind of parsing:

  * one column, so reading order is unambiguous;
  * no photo, no pills, no background fills - plain text on white;
  * standard section headings, skills as comma-separated lists;
  * auto page breaks, so long content flows onto a second page instead of
    being silently cut at the bottom of the first.

Contact details stay plain text with the URL layered on as an annotation, so
parsers read the string and humans can still click it.
"""

from typing import Optional

from .config import ATS_LAYOUT
from .document import CVDocument
from .models import CVData, JobExperience, Project

SIDE_MARGIN = ATS_LAYOUT.side_margin
BOTTOM_MARGIN = ATS_LAYOUT.bottom_margin
CONTENT_WIDTH = ATS_LAYOUT.page_width - 2 * SIDE_MARGIN

BODY_SIZE = ATS_LAYOUT.body_size
LINE_HEIGHT = ATS_LAYOUT.line_height
BULLET = "- "           # a plain hyphen survives every parser


class ATSCV(CVDocument):
    """Linear, parser-friendly rendering of the same `CVData`.

    Flowing onto a second page is by design, not an overflow: nothing is ever
    cut, so nothing is recorded in `fit_warnings`. `render.Fit.pages` says how
    long it came out.
    """

    def render(self, data: CVData, photo_path: Optional[str] = None) -> None:
        """`photo_path` is accepted for symmetry with `ModernCV` and ignored:
        this layout never carries a photo."""
        self.set_auto_page_break(auto=True, margin=BOTTOM_MARGIN)
        self.set_margins(SIDE_MARGIN, SIDE_MARGIN, SIDE_MARGIN)
        self.add_page()
        self.set_text_color(0, 0, 0)

        self.render_heading(data)
        self.render_profile(data)
        self.render_experience(data)
        self.render_education(data)
        self.render_skills(data)
        self.render_languages(data)
        self.render_certifications(data)
        self.render_projects(data)
        self.render_privacy(data)

    # ------------------------------------------------------------------ bits

    def section_heading(self, title: str, keep_lines: int = 2) -> None:
        """Start a section, breaking the page first if the heading would be orphaned.

        `keep_lines` is how many body lines must fit under the heading for it
        to stay on this page; otherwise the whole section starts on the next.
        """
        needed = 3 + 6 + 1.5 + keep_lines * LINE_HEIGHT
        if self.get_y() + needed > self.h - BOTTOM_MARGIN:
            self.add_page()

        self.ln(3)
        self.set_font('Arial', 'B', 11.5)
        self.set_x(SIDE_MARGIN)
        self.cell(CONTENT_WIDTH, 6, self.sanitize_text(title.upper()), 0, 1)
        y = self.get_y()
        self.set_draw_color(0, 0, 0)
        self.set_line_width(0.3)
        self.line(SIDE_MARGIN, y, SIDE_MARGIN + CONTENT_WIDTH, y)
        self.ln(1.5)

    def body_line(self, text: str, style: str = '', size: float = BODY_SIZE) -> None:
        self.set_font('Arial', style, size)
        self.set_x(SIDE_MARGIN)
        self.multi_cell(CONTENT_WIDTH, LINE_HEIGHT, self.sanitize_text(text))

    def bullet_list(self, items) -> None:
        self.set_font('Arial', '', BODY_SIZE)
        for item in items:
            self.set_x(SIDE_MARGIN)
            self.multi_cell(CONTENT_WIDTH, LINE_HEIGHT,
                            self.sanitize_text(BULLET + item))

    def labelled_list(self, label: str, values) -> None:
        """A `Label: a, b, c` line - the shape ATS keyword extractors expect."""
        values = [v for v in values if v]
        if not values:
            return
        text = ", ".join(values)
        self.body_line(f"{label}: {text}" if label else text)

    # -------------------------------------------------------------- sections

    def render_heading(self, data: CVData) -> None:
        self.set_font('Arial', 'B', 18)
        self.set_x(SIDE_MARGIN)
        self.cell(CONTENT_WIDTH, 9, self.sanitize_text(data.name), 0, 1)

        self.set_font('Arial', '', 12)
        self.set_x(SIDE_MARGIN)
        self.cell(CONTENT_WIDTH, 6, self.sanitize_text(data.title), 0, 1)
        self.ln(1)

        self.render_contacts(data)

    def render_contacts(self, data: CVData) -> None:
        """Contacts on one flowing line, each item individually clickable."""
        self.set_font('Arial', '', BODY_SIZE)
        separator = "  |  "
        sep_w = self.get_string_width(separator)
        x = SIDE_MARGIN
        y = self.get_y()

        for index, contact in enumerate(data.contacts):
            text = self.sanitize_text(contact)
            width = self.get_string_width(text)
            if index and x + sep_w + width > SIDE_MARGIN + CONTENT_WIDTH:
                x = SIDE_MARGIN
                y += LINE_HEIGHT
            elif index:
                self.set_xy(x, y)
                self.cell(sep_w, LINE_HEIGHT, separator, 0, 0)
                x += sep_w
            self.set_xy(x, y)
            self.cell(width, LINE_HEIGHT, text, 0, 0,
                      link=self.contact_link(contact))
            x += width

        self.set_xy(SIDE_MARGIN, y + LINE_HEIGHT + 1)

    def render_profile(self, data: CVData) -> None:
        if not data.profile_summary:
            return
        self.section_heading(data.header_profile)
        self.body_line(data.profile_summary)

    def render_experience(self, data: CVData) -> None:
        if not data.work_experience:
            return
        self.section_heading(data.header_work)
        for index, job in enumerate(data.work_experience):
            if index:
                self.ln(2)
            self.render_job(job)

    def render_job(self, job: JobExperience) -> None:
        self.body_line(job.role, style='B', size=BODY_SIZE + 0.5)
        self.body_line(f"{job.company}  |  {job.date}", style='I')
        self.bullet_list(job.description)

    def render_education(self, data: CVData) -> None:
        if not data.education:
            return
        self.section_heading(data.header_edu)
        for degree, school, date in data.education:
            self.body_line(degree, style='B')
            self.body_line(f"{school}  |  {date}")

    def render_skills(self, data: CVData) -> None:
        groups = [
            ("", data.skills_primary),
            (data.header_secondary, data.skills_secondary),
            (data.header_tertiary, data.skills_tertiary),
        ]
        if not any(values for _, values in groups):
            return
        self.section_heading(data.header_primary)
        for label, values in groups:
            self.labelled_list(label, values)

        if data.soft_skills:
            self.section_heading(data.header_soft)
            self.labelled_list("", data.soft_skills)

    def render_languages(self, data: CVData) -> None:
        if not data.languages:
            return
        self.section_heading(data.header_lang)
        self.labelled_list("", data.languages)

    def render_certifications(self, data: CVData) -> None:
        if not data.certifications:
            return
        self.section_heading(data.header_certs)
        self.body_line(data.certifications)

    def render_projects(self, data: CVData) -> None:
        if not data.personal_projects:
            return
        self.section_heading(data.header_projects)
        for index, project in enumerate(data.personal_projects):
            if index:
                self.ln(2)
            self.render_project(project)

    def render_project(self, project: Project) -> None:
        self.body_line(project.title, style='B')
        if project.technologies:
            self.body_line(", ".join(project.technologies), style='I')
        if project.link:
            self.set_font('Arial', '', BODY_SIZE)
            self.set_x(SIDE_MARGIN)
            link = self.sanitize_text(project.link)
            self.cell(self.get_string_width(link), LINE_HEIGHT, link, 0, 1,
                      link=self.project_link(project.link))
        self.bullet_list(project.description)

    def render_privacy(self, data: CVData) -> None:
        if not data.privacy_notice:
            return
        self.ln(4)
        self.set_text_color(90, 90, 90)
        self.body_line(data.privacy_notice, style='I', size=7.5)
        self.set_text_color(0, 0, 0)
