from dataclasses import dataclass
from typing import List, Tuple

@dataclass(frozen=True)
class JobExperience:
    role: str
    company: str
    date: str
    description: List[str]

@dataclass(frozen=True)
class Project:
    title: str
    technologies: List[str]
    description: List[str]
    link: str = ""

@dataclass(frozen=True)
class CVData:
    name: str
    title: str
    contacts: List[str]
    skills_primary: List[str]
    skills_secondary: List[str]
    skills_tertiary: List[str]
    soft_skills: List[str]
    languages: List[str]
    education: List[Tuple[str, str, str]]
    profile_summary: str
    work_experience: List[JobExperience]
    personal_projects: List[Project]
    certifications: str
    privacy_notice: str

    # Profile photo: path relative to the project root (or absolute).
    # Empty means "auto-detect in assets/photos/".
    photo: str = ""
    
    # Section Headers (Translatable)
    header_contact: str = "CONTACT"
    header_primary: str = "TECHNICAL SKILLS"
    header_secondary: str = "SECONDARY SKILLS"
    header_tertiary: str = "TOOLS"
    header_soft: str = "SOFT SKILLS"
    header_lang: str = "LANGUAGES"
    header_edu: str = "EDUCATION"
    header_profile: str = "PROFILE"
    header_work: str = "WORK EXPERIENCE"
    header_certs: str = "CERTIFICATIONS"
    header_projects: str = "PERSONAL PROJECTS"
