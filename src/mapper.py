from dataclasses import replace
from typing import Dict, Any, List, Optional
from .models import CVData, JobExperience, Project

class CVDataMapper:
    def __init__(self, translation_service=None):
        self.ts = translation_service

    def to_json_dict(self, data: CVData) -> Dict[str, Any]:
        """
        Converts CVData to a dictionary suitable for translation JSON.
        Uses translation_service to get initial translations if provided.
        """
        # Helper for translation
        def _t(text):
            return self.ts.t(text) if self.ts else text

        return {
            "title": _t(data.title),
            "profile_summary": _t(data.profile_summary),
            "privacy_notice": _t(data.privacy_notice),
            "certifications": _t(data.certifications),
            "soft_skills": [_t(s) for s in data.soft_skills],
            "languages": [_t(s) for s in data.languages],

            # Contacts are copied verbatim: emails, phone numbers and URLs must
            # never be machine-translated. Only free-text lines (the city) are
            # meant to be edited by hand in the translation file.
            "contacts": list(data.contacts),
            
            "headers": {
                "header_contact": _t(data.header_contact),
                "header_primary": _t(data.header_primary),
                "header_secondary": _t(data.header_secondary),
                "header_tertiary": _t(data.header_tertiary),
                "header_soft": _t(data.header_soft),
                "header_lang": _t(data.header_lang),
                "header_edu": _t(data.header_edu),
                "header_profile": _t(data.header_profile),
                "header_work": _t(data.header_work),
                "header_certs": _t(data.header_certs),
                "header_projects": _t(data.header_projects)
            },
            
            "education": [
                {
                    "degree": _t(deg),
                    "school": school,
                    "date": _t(date)
                } for deg, school, date in data.education
            ],
            
            "work_experience": [
                {
                    "role": _t(job.role),
                    "company": job.company,
                    "date": _t(job.date),
                    "description": [_t(d) for d in job.description]
                } for job in data.work_experience
            ],
            
            "personal_projects": [
                {
                    "title": proj.title,
                    "description": [_t(d) for d in proj.description]
                } for proj in data.personal_projects
            ]
        }

    def from_json_dict(self, data: CVData, json_dict: Dict[str, Any]) -> CVData:
        """
        Applies values from json_dict to the provided CVData object.
        """
        t_data = json_dict
        
        # Education
        new_edu = []
        for item in t_data.get("education", []):
             new_edu.append((item.get("degree", ""), item.get("school", ""), item.get("date", "")))

        # Work Experience
        new_work = []
        for item in t_data.get("work_experience", []):
            new_work.append(JobExperience(
                role=item.get("role", ""),
                company=item.get("company", ""),
                date=item.get("date", ""),
                description=item.get("description", [])
            ))
            
        # Projects
        new_projects = []
        source_projects = data.personal_projects
        json_projects = t_data.get("personal_projects", [])
        
        for i, p_trans in enumerate(json_projects):
            if i < len(source_projects):
                orig = source_projects[i]
                new_projects.append(replace(orig, description=p_trans.get("description", [])))
            else:
                pass # Ignore extra projects

        # Headers
        headers = t_data.get("headers", {})

        return replace(
            data,
            title=t_data.get("title", data.title),
            profile_summary=t_data.get("profile_summary", data.profile_summary),
            privacy_notice=t_data.get("privacy_notice", data.privacy_notice),
            certifications=t_data.get("certifications", data.certifications),
            soft_skills=t_data.get("soft_skills", data.soft_skills),
            languages=t_data.get("languages", data.languages),
            contacts=t_data.get("contacts", data.contacts),
            education=new_edu,
            work_experience=new_work,
            personal_projects=new_projects,
            
            header_contact=headers.get("header_contact", data.header_contact),
            header_primary=headers.get("header_primary", data.header_primary),
            header_secondary=headers.get("header_secondary", data.header_secondary),
            header_tertiary=headers.get("header_tertiary", data.header_tertiary),
            header_soft=headers.get("header_soft", data.header_soft),
            header_lang=headers.get("header_lang", data.header_lang),
            header_edu=headers.get("header_edu", data.header_edu),
            header_profile=headers.get("header_profile", data.header_profile),
            header_work=headers.get("header_work", data.header_work),
            header_certs=headers.get("header_certs", data.header_certs),
            header_projects=headers.get("header_projects", data.header_projects)
        )
