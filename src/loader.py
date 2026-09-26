import json
from pathlib import Path
from typing import Dict, Any
from .models import CVData, JobExperience, Project

def load_content_from_json(path: str) -> CVData:
    """
    Loads CV content from a JSON file and returns a CVData object.
    """
    file_path = Path(path)
    if not file_path.exists():
        raise FileNotFoundError(f"Content file not found at: {path}")

    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)

    # Hydrate Education (List of Dict -> List of Tuple)
    education = []
    for item in data.get("education", []):
        education.append((
            item.get("degree", ""),
            item.get("school", ""),
            item.get("date", "")
        ))

    # Hydrate Work Experience
    work_experience = []
    for item in data.get("work_experience", []):
        work_experience.append(JobExperience(
            role=item.get("role", ""),
            company=item.get("company", ""),
            date=item.get("date", ""),
            description=item.get("description", [])
        ))

    # Hydrate Projects
    personal_projects = []
    for item in data.get("personal_projects", []):
        personal_projects.append(Project(
            title=item.get("title", ""),
            technologies=item.get("technologies", []),
            description=item.get("description", []),
            link=item.get("link", "")
        ))

    # Extract headers if present, otherwise use defaults from class definition
    headers = data.get("headers", {})
    
    # Construct CVData
    # Note: We use .get() for optional fields or fields with defaults in the dataclass 
    # but the dataclass fields without defaults must be provided.
    
    cv_data = CVData(
        name=data.get("name", ""),
        title=data.get("title", ""),
        contacts=data.get("contacts", []),
        skills_primary=data.get("skills_primary", []),
        skills_secondary=data.get("skills_secondary", []),
        skills_tertiary=data.get("skills_tertiary", []),
        soft_skills=data.get("soft_skills", []),
        languages=data.get("languages", []),
        education=education,
        profile_summary=data.get("profile_summary", ""),
        work_experience=work_experience,
        personal_projects=personal_projects,
        certifications=data.get("certifications", ""),
        privacy_notice=data.get("privacy_notice", ""),
        photo=data.get("photo", ""),
        
        # Optional Headers override
        header_contact=headers.get("header_contact", "CONTACT"),
        header_primary=headers.get("header_primary", "TECHNICAL SKILLS"),
        header_secondary=headers.get("header_secondary", "SECONDARY SKILLS"),
        header_tertiary=headers.get("header_tertiary", "TOOLS"),
        header_soft=headers.get("header_soft", "SOFT SKILLS"),
        header_lang=headers.get("header_lang", "LANGUAGES"),
        header_edu=headers.get("header_edu", "EDUCATION"),
        header_profile=headers.get("header_profile", "PROFILE"),
        header_work=headers.get("header_work", "WORK EXPERIENCE"),
        header_certs=headers.get("header_certs", "CERTIFICATIONS"),
        header_projects=headers.get("header_projects", "PERSONAL PROJECTS")
    )
    
    return cv_data
