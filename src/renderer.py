from typing import Optional

from PIL import Image

from .config import THEME, LAYOUT
from .document import CVDocument
from .models import CVData, JobExperience, Project
from .photo import cover_fit_box

PRIVACY_NOTICE_TOP = LAYOUT.page_height - 20
# Distance from the top of a section title's 6 mm cell to the top of its 10 pt
# capitals, measured on the rendered PDF (20/10/2026).
SECTION_TITLE_CAP_OFFSET = 1.6


class ModernCV(CVDocument):
    """The CV people read: two columns, a photo, coloured skill pills, one page.

    Auto page breaks are off - the layout is one page by design - so content
    past the bottom is dropped by the PDF without an error. Every overflow is
    therefore measured here and recorded in `fit_warnings`.
    """

    def render(self, data: CVData, photo_path: Optional[str] = None) -> None:
        self.set_auto_page_break(auto=False)
        self.add_page()
        self.draw_background_layout()
        self.render_header(data)
        self.render_sidebar(data, photo_path)
        self.render_main_column(data)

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

    def section_title(self, title, x_pos, is_sidebar=False, top_margin=None):
        title = self.sanitize_text(title)
        current_y = self.get_y()
        if top_margin is None:
            top_margin = 5 if is_sidebar else 4
        self.set_xy(x_pos, current_y + top_margin)
        
        # A label, not a title: one step below the 11 pt bold of a job or a
        # project, and told apart by caps and tracking rather than size alone.
        # 10 pt with 0.3 tracking is never wider than the old 11 pt untracked,
        # so no sidebar title grows past the column.
        self.set_font('Arial', 'B', 10)
        self.set_char_spacing(0.3)
        if is_sidebar:
            self.set_text_color(*THEME.primary)
        else:
            self.set_text_color(*THEME.text_dark)

        self.cell(0, 6, title.upper(), 0, 1, 'L')
        self.set_char_spacing(0)
        
        # Accent Line
        self.set_draw_color(*THEME.accent)
        self.set_line_width(0.8)
        self.line(x_pos, self.get_y(), x_pos + 12, self.get_y())
        
        # Gray Line
        line_len = LAYOUT.sidebar_width if is_sidebar else LAYOUT.main_width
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
            self.fit_notes.append(f"[PHOTO] Could not read '{photo_path}': {e}. Skipping the photo.")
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
        self.rect(0, 0, LAYOUT.sidebar_width + 12, LAYOUT.page_height, 'F') # Slightly wider to cover visual seam

        # Header Bg
        self.set_fill_color(*THEME.primary)
        self.rect(0, 0, LAYOUT.page_width, LAYOUT.header_height, 'F')

    def render_header(self, translate_data: CVData):
        # Name
        self.set_text_color(*THEME.text_light)
        self.set_font('Arial', 'B', 22)
        self.set_xy(8, 8)
        self.cell(0, 10, self.sanitize_text(translate_data.name), 0, 1, 'L')
        
        # Title: the role is the recruiter's first filter, so it is upright
        # and a size up from the old 11 pt italic. Light text on the dark band
        # gets a little tracking to stay open.
        self.set_font('Arial', '', 12)
        self.set_char_spacing(0.6)
        self.set_text_color(*THEME.header_subtitle)
        self.set_xy(8, 18)
        self.cell(0, 8, self.sanitize_text(translate_data.title), 0, 1, 'L')
        self.set_char_spacing(0)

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
            self.fit_notes.append(f"[PHOTO] Shrunk to {diameter:.0f} mm (from "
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
        # 6 pt upright in the body colour: the old 5.5 pt italic slate-400 was
        # 2.4:1 on the sidebar, unreadable on paper.
        self.set_font('Arial', '', 6)
        self.set_text_color(*THEME.secondary)
        self.multi_cell(w, 3, self.sanitize_text(data.privacy_notice), align='L')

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
        self.set_text_color(*THEME.primary)
        self.cell(w, 5, self.sanitize_text(data.header_secondary), 0, 1)
        new_y = self.render_skill_pills(x, self.get_y(), w, data.skills_secondary)
        self.set_y(new_y)

        self.set_x(x)
        self.set_font('Arial', 'B', 9)
        self.set_text_color(*THEME.primary)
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
        self.set_font('Arial', '', 9.5)
        self.set_text_color(*THEME.secondary)
        for lang in data.languages:
            self.set_x(x)
            self.cell(w, 5, self.sanitize_text(lang), 0, 1) 
        self.ln(3)

        # Education
        self.section_title(data.header_edu, x, True)
        for edu_title, edu_school, edu_details in data.education:
            self.set_x(x)
            self.set_font('Arial', 'B', 9.5)
            self.set_text_color(*THEME.primary)
            self.cell(w, 5, self.sanitize_text(edu_title), 0, 1)
            self.set_font('Arial', '', 9.5)
            self.set_text_color(*THEME.secondary)
            self.set_x(x)
            self.multi_cell(w, 4.5, self.sanitize_text(f"{edu_school} ({edu_details})"),
                            align='L')
            self.ln(2)

        return self.get_y()

    def report_sidebar_space(self, content_bottom: float, diameter: float) -> None:
        """Record how much the sidebar can still take before it overflows.

        The gap above the privacy notice is a misleading figure on its own: the
        photo is shrunk to fill whatever the text leaves free, so it reads 0 mm
        on a page that still has room. The real budget is that gap plus the
        shrink the photo has not spent yet.
        """
        gap = PRIVACY_NOTICE_TOP - content_bottom
        from_photo = max(0.0, diameter - LAYOUT.photo_min_diameter) if diameter else 0.0
        detail = (f" ({gap:.1f} mm free + {from_photo:.1f} mm the photo can still give back)"
                  if from_photo else "")
        self.fit_notes.append(f"[SPACE] Sidebar has {gap + from_photo:.1f} mm left{detail} "
              f"- a contact or language line costs ~5 mm.")

    def handle_sidebar_overflow(self, overflow_mm: float) -> None:
        """Called when the sidebar content runs past the privacy notice.

        The photo is auto-shrunk by `fit_photo_diameter` before rendering, so
        this only fires when even `photo_min_diameter` does not fit - i.e. the
        text alone is too long. Record it and render anyway, so the overlap is
        visible in the PDF and the author decides what to cut.
        """
        self.fit_warnings.append(f"[WARNING] Sidebar content overflows by {overflow_mm:.1f} mm and will "
              f"overlap the privacy notice.\n"
              f"          The photo is already at its minimum size "
              f"({LAYOUT.photo_min_diameter:.0f} mm): trim a sidebar entry "
              f"(each contact/language line costs ~5 mm).")

    def render_main_column(self, data: CVData):
        x = LAYOUT.main_margin_left
        w = LAYOUT.main_width

        # Profile: its cap height lines up with the top of the photo ring, so
        # the two columns start on one line instead of 8 mm apart.
        ring_top = (LAYOUT.header_height + LAYOUT.photo_top_gap
                    - LAYOUT.photo_ring_width / 2)
        self.set_y(ring_top - SECTION_TITLE_CAP_OFFSET)
        self.section_title(data.header_profile, x, top_margin=0)
        # Left-aligned everywhere in the main column: justified text with no
        # hyphenation opens wide gaps between Italian words.
        self.set_font('Arial', '', 10)
        self.set_text_color(*THEME.secondary)
        self.set_x(x)
        self.multi_cell(w, 5, self.sanitize_text(data.profile_summary), align='L')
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
        self.set_text_color(*THEME.secondary)
        self.multi_cell(w, 5, self.sanitize_text(data.certifications), align='L')

        overflow = self.get_y() - LAYOUT.main_bottom_limit
        if overflow > 0:
            self.handle_main_overflow(overflow)
        else:
            # Recorded on every run, not only on failure: knowing there are 2 mm
            # left is what tells you a bullet cannot be added, before you add it.
            self.fit_notes.append(f"[SPACE] Main column ends at {self.get_y():.1f} mm, "
                  f"{-overflow:.1f} mm left of {LAYOUT.main_bottom_limit:.0f} mm "
                  f"(a wrapped line costs ~4.5 mm).")


    def handle_main_overflow(self, overflow_mm: float) -> None:
        """Called when the main column runs past its safe bottom limit.

        Auto page breaks are disabled, so whatever ends up below the page
        height is dropped from the PDF without any error. Record it while the
        content is still on the page, so the author can trim it on purpose.
        """
        end_y = LAYOUT.main_bottom_limit + overflow_mm
        cut = end_y > LAYOUT.page_height
        self.fit_warnings.append(f"[WARNING] Main column ends at {end_y:.1f} mm, "
              f"{overflow_mm:.1f} mm past the safe limit "
              f"({LAYOUT.main_bottom_limit:.0f} mm of {LAYOUT.page_height:.0f} mm).\n"
              f"          {'Content below the page height is ALREADY CUT from the PDF. ' if cut else 'Nothing is cut yet, but there is no bottom margin left. '}"
              f"Trim a bullet (each wrapped line costs ~4.5 mm).")

    def render_job_entry(self, job: JobExperience, x_pos, width):
        # The employer leads: two jobs with the same role title read as two
        # jobs only if the company comes first. The dates sit on the same line,
        # right-aligned, so they form one column down the page.
        company = self.sanitize_text(job.company)
        date = self.sanitize_text(job.date)
        y = self.get_y()

        self.set_font('Arial', '', 10)
        date_w = self.get_string_width(date) + 2 * self.c_margin
        self.set_font('Arial', 'B', 11)
        company_w = self.get_string_width(company) + 2 * self.c_margin
        shares_line = company_w + date_w + 4 <= width

        self.set_xy(x_pos, y)
        self.set_text_color(*THEME.text_dark)
        self.cell(width - date_w if shares_line else width, 5, company, 0, 1)

        # Role under the company; the date moves down with it when the
        # company name is too long to share a line.
        self.set_x(x_pos)
        self.set_font('Arial', '', 10)
        self.set_text_color(*THEME.secondary)
        self.cell(width if shares_line else width - date_w, 5,
                  self.sanitize_text(job.role), 0, 0 if not shares_line else 1)
        self.set_text_color(*THEME.secondary)
        if shares_line:
            self.set_xy(x_pos + width - date_w, y)
            self.cell(date_w, 5, date, 0, 0, 'R')
            self.set_xy(x_pos, y + 10)
        else:
            self.cell(date_w, 5, date, 0, 1, 'R')

        self.render_bullets(job.description, x_pos, width)

    def render_project_entry(self, proj: Project, x_pos, width):
        # Title & Link
        self.set_x(x_pos)
        self.set_font('Arial', 'B', 11) 
        self.set_text_color(*THEME.text_dark)
        self.cell(width, 5, self.sanitize_text(proj.title), 0, 1)
        
        # Tech Stack and Link: regular weight, a supporting line under the title
        self.set_x(x_pos)
        self.set_font('Arial', '', 9)
        self.set_text_color(*THEME.secondary)

        tech_text = " | ".join(proj.technologies)
        if proj.link:
            # Only the URL carries the annotation, so the tech list stays plain.
            prefix = self.sanitize_text(f"{tech_text} - ")
            link = self.sanitize_text(proj.link)
            # The text starts one cell margin in, so that is all it may add.
            if self.get_string_width(prefix + link) + self.c_margin > width:
                # Too long for one line: the link gets its own, inside the column.
                self.cell(width, 5, self.sanitize_text(tech_text), 0, 1)
                self.set_x(x_pos)
            else:
                self.cell(self.get_string_width(prefix), 5, prefix, 0, 0)
            self.cell(self.get_string_width(link), 5, link, 0, 1,
                      link=self.project_link(proj.link))
        else:
            self.cell(width, 5, self.sanitize_text(tech_text), 0, 1)
        
        self.render_bullets(proj.description, x_pos, width)

    def render_bullets(self, items, x_pos, width):
        self.set_font('Arial', '', 10)
        self.set_text_color(*THEME.secondary)

        bullet_indent = 4
        text_indent = 6

        for item in items:
            self.set_x(x_pos + 1)
            self.cell(bullet_indent, 4.5, chr(149), 0, 0, 'R')
            current_y = self.get_y()
            self.set_xy(x_pos + text_indent, current_y)
            self.multi_cell(width - text_indent, 4.5, self.sanitize_text(item), align='L')

        self.ln(3)
