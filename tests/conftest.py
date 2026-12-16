import json
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(ROOT), str(ROOT / "scripts")]


def content_dict(bullets=2, projects=1):
    return {
        "name": "Ada Lovelace",
        "title": "Engineer",
        "contacts": ["ada@example.com", "+39 333 1234567", "Milano"],
        "skills_primary": ["Python", "SQL"],
        "skills_secondary": ["Docker"],
        "skills_tertiary": ["Git"],
        "soft_skills": ["Teamwork"],
        "languages": ["English (C1)"],
        "education": [{"degree": "BSc", "school": "Uni", "date": "2020"}],
        "profile_summary": "Builds things.",
        "work_experience": [{"role": "Dev", "company": "Acme", "date": "2021 - now",
                             "description": [f"Did thing {i}." for i in range(bullets)]}],
        "personal_projects": [{"title": f"Proj {i}", "technologies": ["Go"],
                               "description": ["A tool."], "link": "github.com/ada/p"}
                              for i in range(projects)],
        "certifications": "None yet.",
        "privacy_notice": "Privacy.",
        "headers": {"header_work": "EXPERIENCE"},
    }


def mirror_dict(content):
    return {
        "title": "Ingegnere",
        "profile_summary": "Costruisce cose.",
        "privacy_notice": "Privacy IT.",
        "certifications": "Nessuna.",
        "contacts": content["contacts"],
        "soft_skills": ["Lavoro di squadra"],
        "languages": ["Inglese (C1)"],
        "headers": {"header_work": "ESPERIENZA", "header_edu": "FORMAZIONE"},
        "education": [{"degree": "Laurea", "school": "Uni", "date": "2020"}],
        "work_experience": [{**job, "description": [f"IT {d}" for d in job["description"]]}
                            for job in content["work_experience"]],
        "personal_projects": [{"title": p["title"], "description": ["Uno strumento."]}
                              for p in content["personal_projects"]],
    }


def write(path: Path, data) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data) if not isinstance(data, str) else data, encoding="utf-8")
    return path


@pytest.fixture
def repo(tmp_path):
    """A repo root with one profile `T`: content file and Italian mirror."""
    content = content_dict()
    write(tmp_path / "profiles" / "T" / "content.json", content)
    write(tmp_path / "profiles" / "T" / "mirror_it.json", mirror_dict(content))
    return tmp_path
