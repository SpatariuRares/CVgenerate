from typing import Optional

from fpdf import FPDF
from PIL import Image

from .config import THEME, LAYOUT, pdf_creation_date
from .models import CVData, JobExperience, Project
from .photo import cover_fit_box

PAGE_HEIGHT = 297  # A4, mm
PRIVACY_NOTICE_TOP = PAGE_HEIGHT - 20

class ModernCV(FPDF):
    def rounded_rect(self, x, y, w, h, r, style='D'):
        k = self.k
        hp = self.h
        if style == 'F': op = 'f'
        elif style == 'FD' or style == 'DF': op = 'B'
        else: op = 'S'
            
        myArc = 4/3 * (2**0.5 - 1) * r
        
        def cx(val): return val * k
        def cy(val): return (hp - val) * k

        self._out(f'{cx(x+r):.2f} {cy(y):.2f} m')
        self._out(f'{cx(x+w-r):.2f} {cy(y):.2f} l')
        self._out(f'{cx(x+w-r+myArc):.2f} {cy(y):.2f} {cx(x+w):.2f} {cy(y+r-myArc):.2f} {cx(x+w):.2f} {cy(y+r):.2f} c')
        self._out(f'{cx(x+w):.2f} {cy(y+h-r):.2f} l')
        self._out(f'{cx(x+w):.2f} {cy(y+h-r+myArc):.2f} {cx(x+w-r+myArc):.2f} {cy(y+h):.2f} {cx(x+w-r):.2f} {cy(y+h):.2f} c')
        self._out(f'{cx(x+r):.2f} {cy(y+h):.2f} l')
        self._out(f'{cx(x+r-myArc):.2f} {cy(y+h):.2f} {cx(x):.2f} {cy(y+h-r+myArc):.2f} {cx(x):.2f} {cy(y+h-r):.2f} c')
        self._out(f'{cx(x):.2f} {cy(y+r):.2f} l')
        self._out(f'{cx(x):.2f} {cy(y+r-myArc):.2f} {cx(x+r-myArc):.2f} {cy(y):.2f} {cx(x+r):.2f} {cy(y):.2f} c')
        self._out(op)

    def sanitize_text(self, text: str) -> str:
        if not text:
            return ""
        
        # Replace common unicode chars incompatible with Latin-1
        replacements = {
            '\u2011': '-',  # non-breaking hyphen
            '\u2013': '-',  # en dash
            '\u2014': '-',  # em dash
            '\u2018': "'",  # left single quote
            '\u2019': "'",  # right single quote
            '\u201c': '"',  # left double quote
            '\u201d': '"',  # right double quote
            '\u2022': '*',  # bullet
            '\u2026': '...', # ellipsis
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

    def draw_pill(self, x, y, text, highlight=False):
        self.set_font('Arial', 'B' if highlight else '', 8)
        text = self.sanitize_text(text.strip())
        w = self.get_string_width(text) + 4
        h = 5
        
        # Pill Background
        bg = THEME.pill_accent_bg if highlight else THEME.pill_bg
        self.set_fill_color(*bg)
        self.set_draw_color(*bg)
        self.rounded_rect(x, y, w, h, 1.5, 'F')
        
        # Pill Text
        self.set_text_color(*(THEME.pill_accent_text if highlight else THEME.pill_text))
        self.set_xy(x, y + 1)
        self.cell(w, h - 1, text, 0, 0, 'C')
        return w

    def render_skill_pills(self, x_start, y_start, width, skills_list, highlight=False):
        current_x = x_start
        current_y = y_start
        line_height = LAYOUT.pill_line_height

        # Width must be measured with the same font weight draw_pill will use,
        # otherwise bold highlighted pills overflow the sidebar.
        self.set_font('Arial', 'B' if highlight else '', 8)

        for skill in skills_list:
            if not skill: continue
            text = self.sanitize_text(skill.strip())
            p_w = self.get_string_width(text) + 4
            
            if current_x + p_w > x_start + width:
                current_x = x_start
                current_y += line_height
            
            self.draw_pill(current_x, current_y, text, highlight) # draw_pill sanitizes again but cheap
            self.set_font('Arial', 'B' if highlight else '', 8)
            current_x += p_w + 2
            
        return current_y + line_height + LAYOUT.pill_group_gap

    def section_title(self, title, x_pos, is_sidebar=False):
        title = self.sanitize_text(title)
        current_y = self.get_y()
        top_margin = 5 if is_sidebar else 4
        self.set_xy(x_pos, current_y + top_margin)
        
        self.set_font('Arial', 'B', 11)
        if is_sidebar:
            self.set_text_color(*THEME.primary)
        else:
            self.set_text_color(*THEME.text_dark)
            
        self.cell(0, 6, title.upper(), 0, 1, 'L')
        
        # Accent Line
        self.set_draw_color(*THEME.accent)
        self.set_line_width(0.8)
        self.line(x_pos, self.get_y(), x_pos + 12, self.get_y())
        
        # Gray Line
        line_len = 50 if is_sidebar else 130
        self.set_draw_color(*THEME.line_gray)
        self.set_line_width(0.3)
        self.line(x_pos + 12, self.get_y(), x_pos + line_len, self.get_y())
        self.ln(2)

    def render_photo(self, photo_path: str, y_top: float,
                     diameter: Optional[float] = None) -> float:
        """Draw the circular profile photo centred in the sidebar.

        The picture is scaled to *cover* the circle and then clipped, so any
        aspect ratio works without distortion. Returns the y coordinate of the
        bottom of the photo.
        """
        d = LAYOUT.photo_diameter if diameter is None else diameter
        x = LAYOUT.sidebar_padding + (LAYOUT.sidebar_width - d) / 2
        y = y_top

        try:
            with Image.open(photo_path) as im:
                img_w, img_h = im.size
        except Exception as e:
            print(f"[PHOTO] Could not read '{photo_path}': {e}. Skipping the photo.")
            return y_top

        draw_x, draw_y, draw_w, draw_h = cover_fit_box(
            img_w, img_h, x, y, d, LAYOUT.photo_focus_y
        )

        with self.elliptic_clip(x, y, d, d):
            self.image(photo_path, x=draw_x, y=draw_y, w=draw_w, h=draw_h)

        # Accent ring on top, straddling the clip edge so it hides any seam
        self.set_draw_color(*THEME.accent)
        self.set_line_width(LAYOUT.photo_ring_width)
        self.ellipse(x, y, d, d, style='D')
        self.set_line_width(0.3)

        return y + d

    def draw_background_layout(self):
        # Sidebar Bg
        self.set_fill_color(*THEME.sidebar_bg)
        self.rect(0, 0, LAYOUT.sidebar_width + 12, 297, 'F') # Slightly wider to cover visual seam

        # Header Bg
        self.set_fill_color(*THEME.primary)
        self.rect(0, 0, 210, LAYOUT.header_height, 'F')

    def render_header(self, translate_data: CVData):
        # Name
        self.set_text_color(*THEME.text_light)
        self.set_font('Arial', 'B', 22)
        self.set_xy(8, 8)
        self.cell(0, 10, self.sanitize_text(translate_data.name), 0, 1, 'L')
        
        # Title
        self.set_font('Arial', 'I', 11)
        self.set_text_color(148, 163, 184) # Custom Slate 400 for header
        self.set_xy(8, 18)
        self.cell(0, 8, self.sanitize_text(translate_data.title), 0, 1, 'L')

    def measure_sidebar_height(self, data: CVData) -> float:
        """Height of the sidebar sections, in mm, independent of where they start.

        The sidebar is a pure top-down flow with auto page breaks disabled, so
        its height does not depend on the starting y. Rendering it into a
        throwaway document from y=0 therefore measures it exactly.
        """
        probe = ModernCV()
        probe.set_auto_page_break(auto=False)
        probe.add_page()
        probe.set_y(0)
        return probe.render_sidebar_sections(
            data, LAYOUT.sidebar_padding, LAYOUT.sidebar_width
        )

    def fit_photo_diameter(self, data: CVData) -> float:
        """Largest photo that keeps the sidebar clear of the privacy notice.

        Never grows past the configured `photo_diameter`, and never shrinks
        below `photo_min_diameter` - past that point the picture stops being
        recognisable, so it is better to overflow visibly and let the author
        cut a sidebar entry.
        """
        available = (PRIVACY_NOTICE_TOP
                     - LAYOUT.header_height
                     - LAYOUT.photo_top_gap
                     - LAYOUT.photo_bottom_gap
                     - self.measure_sidebar_height(data))

        diameter = min(LAYOUT.photo_diameter, available)
        if diameter < LAYOUT.photo_min_diameter:
            return LAYOUT.photo_min_diameter
        if diameter < LAYOUT.photo_diameter:
            print(f"[PHOTO] Shrunk to {diameter:.0f} mm (from "
                  f"{LAYOUT.photo_diameter:.0f} mm) to fit the sidebar content.")
        return diameter

    def render_sidebar(self, data: CVData, photo_path: Optional[str] = None):
        x = LAYOUT.sidebar_padding
        w = LAYOUT.sidebar_width

        y_start = LAYOUT.header_height + 4
        diameter = 0.0
        if photo_path:
            diameter = self.fit_photo_diameter(data)
            photo_bottom = self.render_photo(
                photo_path,
                LAYOUT.header_height + LAYOUT.photo_top_gap,
                diameter,
            )
            y_start = photo_bottom + LAYOUT.photo_bottom_gap
        self.set_y(y_start)

        content_bottom = self.render_sidebar_sections(data, x, w)
        if content_bottom > PRIVACY_NOTICE_TOP:
            self.handle_sidebar_overflow(content_bottom - PRIVACY_NOTICE_TOP)
        else:
            self.report_sidebar_space(content_bottom, diameter)

        # Privacy Notice (bottom of sidebar)
        self.set_y(-20)
        self.set_x(x)
        self.set_font('Arial', 'I', 5.5)
        self.set_text_color(148, 163, 184)
        self.multi_cell(w, 3, self.sanitize_text(data.privacy_notice))

    def render_sidebar_sections(self, data: CVData, x: float, w: float) -> float:
        """Render every sidebar section from the current y. Returns the bottom y."""
        # Contact
        self.section_title(data.header_contact, x, True)
        self.set_font('Arial', '', 9.5)
        self.set_text_color(*THEME.secondary)
        for contact in data.contacts:
            self.set_x(x)
            self.cell(w, 5, self.sanitize_text(contact), 0, 1,
                      link=self.contact_link(contact))
        self.ln(3)

        # Skills (Pills)
        self.section_title(data.header_primary, x, True)
        new_y = self.render_skill_pills(x, self.get_y(), w, data.skills_primary,
                                        highlight=True)
        self.set_y(new_y)

        self.set_x(x)
        self.set_font('Arial', 'B', 9)
        self.cell(w, 5, self.sanitize_text(data.header_secondary), 0, 1)
        new_y = self.render_skill_pills(x, self.get_y(), w, data.skills_secondary)
        self.set_y(new_y)
        
        self.set_x(x)
        self.set_font('Arial', 'B', 9)
        self.cell(w, 5, self.sanitize_text(data.header_tertiary), 0, 1)
        new_y = self.render_skill_pills(x, self.get_y(), w, data.skills_tertiary)
        self.set_y(new_y)
        self.ln(2)

        # Soft Skills
        self.section_title(data.header_soft, x, True)
        new_y = self.render_skill_pills(x, self.get_y(), w, data.soft_skills)
        self.set_y(new_y)
        self.ln(2)

        # Languages
        self.section_title(data.header_lang, x, True)
        self.set_font('Arial', '', 9)
        for lang in data.languages:
            self.set_x(x)
            self.cell(w, 5, self.sanitize_text(lang), 0, 1) 
        self.ln(3)

        # Education
        self.section_title(data.header_edu, x, True)
        for edu_title, edu_school, edu_details in data.education:
            self.set_x(x)
            self.set_font('Arial', 'B', 9.5)
            self.cell(w, 5, self.sanitize_text(edu_title), 0, 1)
            self.set_font('Arial', '', 9.5)
            self.set_x(x)
            self.multi_cell(w, 4.5, self.sanitize_text(f"{edu_school} ({edu_details})"))
            self.ln(2)

        return self.get_y()

    def report_sidebar_space(self, content_bottom: float, diameter: float) -> None:
        """Print how much the sidebar can still take before it overflows.

        The gap above the privacy notice is a misleading figure on its own: the
        photo is shrunk to fill whatever the text leaves free, so it reads 0 mm
        on a page that still has room. The real budget is that gap plus the
        shrink the photo has not spent yet.
        """
        gap = PRIVACY_NOTICE_TOP - content_bottom
        from_photo = max(0.0, diameter - LAYOUT.photo_min_diameter) if diameter else 0.0
        detail = (f" ({gap:.1f} mm free + {from_photo:.1f} mm the photo can still give back)"
                  if from_photo else "")
        print(f"[SPACE] Sidebar has {gap + from_photo:.1f} mm left{detail} "
              f"- a contact or language line costs ~5 mm.")

    def handle_sidebar_overflow(self, overflow_mm: float) -> None:
        """Called when the sidebar content runs past the privacy notice.

        The photo is auto-shrunk by `fit_photo_diameter` before rendering, so
        this only fires when even `photo_min_diameter` does not fit - i.e. the
        text alone is too long. Warn and render anyway, so the overlap is
        visible in the PDF and the author decides what to cut.
        """
        print(f"[WARNING] Sidebar content overflows by {overflow_mm:.1f} mm and will "
              f"overlap the privacy notice.\n"
              f"          The photo is already at its minimum size "
              f"({LAYOUT.photo_min_diameter:.0f} mm): trim a sidebar entry "
              f"(each contact/language line costs ~5 mm).")

    def render_main_column(self, data: CVData):
        self.set_y(36)
        x = LAYOUT.main_margin_left
        w = LAYOUT.main_width

        # Profile
        self.section_title(data.header_profile, x)
        self.set_font('Arial', '', 10)
        self.set_x(x)
        self.multi_cell(w, 5, self.sanitize_text(data.profile_summary))
        self.ln(2)

        # Work Experience
        self.section_title(data.header_work, x)
        for job in data.work_experience:
            self.render_job_entry(job, x, w)

        # Projects
        if data.personal_projects:
            self.section_title(data.header_projects, x)
            for proj in data.personal_projects:
                self.render_project_entry(proj, x, w)

        # Certifications
        self.section_title(data.header_certs, x)
        self.set_x(x)
        self.set_font('Arial', '', 10)
        self.multi_cell(w, 5, self.sanitize_text(data.certifications))

        overflow = self.get_y() - LAYOUT.main_bottom_limit
        if overflow > 0:
            self.handle_main_overflow(overflow)
        else:
            # Printed on every run, not only on failure: knowing there are 2 mm
            # left is what tells you a bullet cannot be added, before you add it.
            print(f"[SPACE] Main column ends at {self.get_y():.1f} mm, "
                  f"{-overflow:.1f} mm left of {LAYOUT.main_bottom_limit:.0f} mm "
                  f"(a wrapped line costs ~4.5 mm).")


    def handle_main_overflow(self, overflow_mm: float) -> None:
        """Called when the main column runs past its safe bottom limit.

        Auto page breaks are disabled, so whatever ends up below the page
        height is dropped from the PDF without any error. Warn while the
        content is still on the page, so the author can trim it on purpose.
        """
        end_y = LAYOUT.main_bottom_limit + overflow_mm
        cut = end_y > LAYOUT.page_height
        print(f"[WARNING] Main column ends at {end_y:.1f} mm, "
              f"{overflow_mm:.1f} mm past the safe limit "
              f"({LAYOUT.main_bottom_limit:.0f} mm of {LAYOUT.page_height:.0f} mm).\n"
              f"          {'Content below the page height is ALREADY CUT from the PDF. ' if cut else 'Nothing is cut yet, but there is no bottom margin left. '}"
              f"Trim a bullet (each wrapped line costs ~4.5 mm).")

    def render_job_entry(self, job: JobExperience, x_pos, width):
        # Role & Company
        self.set_x(x_pos)
        self.set_font('Arial', 'B', 11) 
        self.set_text_color(*THEME.text_dark)
        self.cell(width, 5, self.sanitize_text(job.role), 0, 1)
        
        self.set_x(x_pos)
        self.set_font('Arial', 'B', 10)
        self.set_text_color(*THEME.secondary)
        self.cell(width, 5, self.sanitize_text(f"{job.company}  |  {job.date}"), 0, 1)
        
        # Description bullets
        self.set_font('Arial', '', 10)
        self.set_text_color(*THEME.secondary)
        
        bullet_indent = 4
        text_indent = 6
        
        for item in job.description:
            self.set_x(x_pos + 1)
            self.cell(bullet_indent, 4.5, chr(149), 0, 0, 'R')
            current_y = self.get_y()
            self.set_xy(x_pos + text_indent, current_y)
            self.multi_cell(width - text_indent, 4.5, self.sanitize_text(item))
        
        self.ln(3)

    def render_project_entry(self, proj: Project, x_pos, width):
        # Title & Link
        self.set_x(x_pos)
        self.set_font('Arial', 'B', 11) 
        self.set_text_color(*THEME.text_dark)
        self.cell(width, 5, self.sanitize_text(proj.title), 0, 1)
        
        # Tech Stack and Link
        self.set_x(x_pos)
        self.set_font('Arial', 'B', 9)
        self.set_text_color(*THEME.secondary)
        
        tech_text = " | ".join(proj.technologies)
        if proj.link:
            # Only the URL carries the annotation, so the tech list stays plain.
            prefix = self.sanitize_text(f"{tech_text} - ")
            self.cell(self.get_string_width(prefix), 5, prefix, 0, 0)
            link = self.sanitize_text(proj.link)
            self.cell(self.get_string_width(link), 5, link, 0, 1,
                      link=f"https://{proj.link}")
        else:
            self.cell(width, 5, self.sanitize_text(tech_text), 0, 1)
        
        # Description bullets
        self.set_font('Arial', '', 10)
        self.set_text_color(*THEME.secondary)
        
        bullet_indent = 4
        text_indent = 6
        
        for item in proj.description:
            self.set_x(x_pos + 1)
            self.cell(bullet_indent, 4.5, chr(149), 0, 0, 'R')
            current_y = self.get_y()
            self.set_xy(x_pos + text_indent, current_y)
            self.multi_cell(width - text_indent, 4.5, self.sanitize_text(item))
        
        self.ln(3)
