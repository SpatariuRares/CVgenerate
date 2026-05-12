from fpdf import FPDF
from .config import THEME, LAYOUT
from .models import CVData, JobExperience, Project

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

    def draw_pill(self, x, y, text):
        self.set_font('Arial', '', 8)
        text = self.sanitize_text(text.strip())
        w = self.get_string_width(text) + 4
        h = 5
        
        # Pill Background
        self.set_fill_color(*THEME.pill_bg)
        self.set_draw_color(*THEME.pill_bg)
        self.rounded_rect(x, y, w, h, 1.5, 'F')
        
        # Pill Text
        self.set_text_color(*THEME.pill_text)
        self.set_xy(x, y + 1)
        self.cell(w, h - 1, text, 0, 0, 'C')
        return w

    def render_skill_pills(self, x_start, y_start, width, skills_list):
        current_x = x_start
        current_y = y_start
        line_height = 7
        
        for skill in skills_list:
            if not skill: continue
            text = self.sanitize_text(skill.strip())
            p_w = self.get_string_width(text) + 4
            
            if current_x + p_w > x_start + width:
                current_x = x_start
                current_y += line_height
            
            self.draw_pill(current_x, current_y, text) # draw_pill sanitizes again but cheap
            current_x += p_w + 2
            
        return current_y + line_height + 2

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

    def render_sidebar(self, data: CVData):
        self.set_y(36)
        x = LAYOUT.sidebar_padding
        w = LAYOUT.sidebar_width

        # Contact
        self.section_title(data.header_contact, x, True)
        self.set_font('Arial', '', 9.5)
        self.set_text_color(*THEME.secondary)
        for contact in data.contacts:
            self.set_x(x)
            self.cell(w, 5, self.sanitize_text(contact), 0, 1)
        self.ln(3)

        # Skills (Pills)
        self.section_title(data.header_tech, x, True)
        new_y = self.render_skill_pills(x, self.get_y(), w, data.frontend_skills)
        self.set_y(new_y)

        self.set_x(x)
        self.set_font('Arial', 'B', 9)
        self.cell(w, 5, self.sanitize_text(data.header_mobile), 0, 1)
        new_y = self.render_skill_pills(x, self.get_y(), w, data.mobile_skills)
        self.set_y(new_y)
        
        self.set_x(x)
        self.set_font('Arial', 'B', 9)
        self.cell(w, 5, self.sanitize_text(data.header_backend), 0, 1)
        new_y = self.render_skill_pills(x, self.get_y(), w, data.backend_skills)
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

        # Privacy Notice (bottom of sidebar)
        self.set_y(-20)
        self.set_x(x)
        self.set_font('Arial', 'I', 5.5)
        self.set_text_color(148, 163, 184)
        self.multi_cell(w, 3, self.sanitize_text(data.privacy_notice))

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
            tech_text += f" - {proj.link}"
            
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
