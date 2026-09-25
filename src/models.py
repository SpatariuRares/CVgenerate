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
    frontend_skills: List[str]
    mobile_skills: List[str]
    backend_skills: List[str]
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
    header_tech: str = "CORE TECH"
    header_mobile: str = "Mobile"
    header_backend: str = "Backend & Tools"
    header_soft: str = "SOFT SKILLS"
    header_lang: str = "LANGUAGES"
    header_edu: str = "EDUCATION"
    header_profile: str = "PROFILE"
    header_work: str = "WORK EXPERIENCE"
    header_certs: str = "CERTIFICATIONS"
    header_projects: str = "PERSONAL PROJECTS"
