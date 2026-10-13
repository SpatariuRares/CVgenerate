"""The content JSON and its mirrors: what each field is, and how it reaches a PDF.

`assets/content_<TAG>.json` is the CV in English. `translations/translations_<TAG>_it.json`
is the mirror: not a string cache but a full copy of the CV in Italian, written
from the vault. The Italian PDF is the content file with the mirror applied on
top, and the way each field is applied is not uniform:

  replaced      the mirror's value wins; when the mirror has no such key, the
                English value stays (title, profile_summary, contacts, headers...)
  rebuilt       the list is rebuilt from the mirror alone. An entry the content
                file has and the mirror lacks does NOT fall back to English: it
                disappears from the Italian PDF (education, work_experience)
  by index      personal_projects: only `description` comes from the mirror,
                matched by position; a project missing there is dropped
  not mirrored  always from the content file. The same key in the mirror is
                never read - if it differs, the mirror is misleading whoever
                edits it (name, photo, the skill lists, a project's title,
                technologies and link)

Those rules are the tables below. Loading, applying and the shape check all read it,
so the rule is stated once.

Standard library only: the hooks import it.
"""

import json
from dataclasses import fields, replace
from pathlib import Path
from typing import Any, Callable, Dict, List

from .config import MISSING_CONTENT_HINT, MISSING_MIRROR_HINT
from .models import CVData, JobExperience, Project

REPLACED = "replaced"
REBUILT = "rebuilt"
BY_INDEX = "by index"
NOT_MIRRORED = "not mirrored"

# Top-level fields, in the order the shape check reports them.
SCALARS = {
    "title": REPLACED,
    "profile_summary": REPLACED,
    "privacy_notice": REPLACED,
    "certifications": REPLACED,
    "name": NOT_MIRRORED,
    "photo": NOT_MIRRORED,
}
STRING_LISTS = {
    "soft_skills": REPLACED,
    "languages": REPLACED,
    "contacts": REPLACED,
    "skills_primary": NOT_MIRRORED,
    "skills_secondary": NOT_MIRRORED,
    "skills_tertiary": NOT_MIRRORED,
}
# Lists of objects: how the list is applied, then each item's keys. An item key
# is a plain "value", a "list" whose length must match, or NOT_MIRRORED.
OBJECT_LISTS = {
    "education": (REBUILT, {"degree": "value", "school": "value", "date": "value"}),
    "work_experience": (REBUILT, {
        "role": "value", "company": "value", "date": "value", "description": "list",
    }),
    "personal_projects": (BY_INDEX, {
        "title": NOT_MIRRORED, "technologies": NOT_MIRRORED, "link": NOT_MIRRORED,
        "description": "list",
    }),
}

# The eleven section headings, each replaced on its own. Their English defaults
# live on `CVData`; the content file overrides only the ones it cares about.
HEADER_DEFAULTS = {f.name: f.default for f in fields(CVData) if f.name.startswith("header_")}

# Not about mirroring but about the same JSON, so stated next to it:
# fields carrying claims about a career (scripts/check_numbers.py)...
CLAIM_SCALARS = ("title", "profile_summary", "certifications")
CLAIM_OBJECTS = {
    "work_experience": ("role", "company", "description"),
    "personal_projects": ("title", "description"),
    "education": ("degree", "school"),
}
# ...and the skill lists every one of which needs an evidence (scripts/check_evidence.py).
SKILL_FIELDS = ("skills_primary", "skills_secondary", "skills_tertiary", "soft_skills")


def read(path) -> Dict[str, Any]:
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


# ----------------------------------------------------------------- loading

def _education(items) -> list:
    return [(item.get("degree", ""), item.get("school", ""), item.get("date", ""))
            for item in items]


def _jobs(items) -> List[JobExperience]:
    return [JobExperience(role=item.get("role", ""), company=item.get("company", ""),
                          date=item.get("date", ""), description=item.get("description", []))
            for item in items]


def cv_from_content(data: Dict[str, Any]) -> CVData:
    """The English CV, straight from a content file."""
    headers = data.get("headers", {})
    return CVData(
        name=data.get("name", ""),
        title=data.get("title", ""),
        contacts=data.get("contacts", []),
        skills_primary=data.get("skills_primary", []),
        skills_secondary=data.get("skills_secondary", []),
        skills_tertiary=data.get("skills_tertiary", []),
        soft_skills=data.get("soft_skills", []),
        languages=data.get("languages", []),
        education=_education(data.get("education", [])),
        profile_summary=data.get("profile_summary", ""),
        work_experience=_jobs(data.get("work_experience", [])),
        personal_projects=[
            Project(title=item.get("title", ""), technologies=item.get("technologies", []),
                    description=item.get("description", []), link=item.get("link", ""))
            for item in data.get("personal_projects", [])
        ],
        certifications=data.get("certifications", ""),
        privacy_notice=data.get("privacy_notice", ""),
        photo=data.get("photo", ""),
        **{key: headers.get(key, default) for key, default in HEADER_DEFAULTS.items()},
    )


def apply_mirror(cv: CVData, mirror: Dict[str, Any]) -> CVData:
    """`cv` with a mirror applied, field by field as the tables above say."""
    changes = {}
    for table in (SCALARS, STRING_LISTS):
        for key, how in table.items():
            if how == REPLACED:
                changes[key] = mirror.get(key, getattr(cv, key))

    changes["education"] = _education(mirror.get("education", []))
    changes["work_experience"] = _jobs(mirror.get("work_experience", []))
    changes["personal_projects"] = [
        replace(original, description=item.get("description", []))
        for original, item in zip(cv.personal_projects, mirror.get("personal_projects", []))
    ]

    headers = mirror.get("headers", {})
    for key in HEADER_DEFAULTS:
        changes[key] = headers.get(key, getattr(cv, key))
    return replace(cv, **changes)


def load(profile, lang: str) -> CVData:
    """The CV of `profile` in `lang`: the content file, plus its mirror unless English.

    A missing mirror is an error, never a reason to translate on the fly.
    """
    if not profile.content.exists():
        raise FileNotFoundError(f"{profile.content} does not exist. "
                                + MISSING_CONTENT_HINT.format(tag=profile.tag, lang=lang).replace("  ", " "))
    cv = cv_from_content(read(profile.content))
    if lang == "en":
        return cv
    mirror = profile.mirror(lang)
    if not mirror.exists():
        raise FileNotFoundError(f"{mirror} does not exist. "
                                + MISSING_MIRROR_HINT.format(tag=profile.tag, lang=lang).replace("  ", " "))
    return apply_mirror(cv, read(mirror))


def draft_mirror(cv: CVData, translate: Callable[[str], str] = lambda text: text) -> Dict[str, Any]:
    """A mirror of `cv` with every mirrored text passed through `translate`.

    The inverse of `apply_mirror`: applying a draft made with the identity gives
    `cv` back. Only mirrored fields are written, so a draft never carries a dead
    value. Names stay as written - contacts, employers, schools - since they are
    not text to translate.
    """
    t = translate
    return {
        "title": t(cv.title),
        "profile_summary": t(cv.profile_summary),
        "privacy_notice": t(cv.privacy_notice),
        "certifications": t(cv.certifications),
        "soft_skills": [t(s) for s in cv.soft_skills],
        "languages": [t(s) for s in cv.languages],
        "contacts": list(cv.contacts),
        "headers": {key: t(getattr(cv, key)) for key in HEADER_DEFAULTS},
        "education": [{"degree": t(degree), "school": school, "date": t(when)}
                      for degree, school, when in cv.education],
        "work_experience": [{"role": t(job.role), "company": job.company, "date": t(job.date),
                             "description": [t(d) for d in job.description]}
                            for job in cv.work_experience],
        "personal_projects": [{"description": [t(d) for d in project.description]}
                              for project in cv.personal_projects],
    }


# ----------------------------------------------------------------- checking

def shape_problems(content: Dict[str, Any], mirror: Dict[str, Any]) -> List[str]:
    """Where the two files disagree in a way that changes the Italian PDF.

    Shape, not wording: a bullet added, removed or split on one side, not one
    reworded.
    """
    problems = []
    for key, how in SCALARS.items():
        if how == REPLACED and (key in content) != (key in mirror):
            problems.append(f"{key}: present on one side only")

    for key, how in STRING_LISTS.items():
        if how != REPLACED:
            continue
        here, there = content.get(key, []), mirror.get(key, [])
        if len(here) != len(there):
            problems.append(f"{key}: {len(here)} entries in English, {len(there)} in Italian")

    # The content file only overrides the headers it cares about; the mirror
    # always carries all eleven. Extra keys in the mirror are normal.
    for key in content.get("headers", {}):
        if key not in mirror.get("headers", {}):
            problems.append(f"headers/{key}: overridden in English, missing from the Italian mirror")

    for key, (_, item_fields) in OBJECT_LISTS.items():
        here, there = content.get(key, []), mirror.get(key, [])
        if len(here) != len(there):
            problems.append(
                f"{key}: {len(here)} entries in English, {len(there)} in Italian - "
                f"the Italian PDF renders {len(there)}, the rest is dropped"
            )
        for index, (a, b) in enumerate(zip(here, there)):
            for field, kind in item_fields.items():
                if kind == NOT_MIRRORED:
                    continue
                if field not in a or field not in b:
                    problems.append(f"{key}[{index}]/{field}: present on one side only")
                elif kind == "list" and len(a[field]) != len(b[field]):
                    problems.append(
                        f"{key}[{index}]/{field}: {len(a[field])} bullets in English, "
                        f"{len(b[field])} in Italian"
                    )
    return problems


def dead_fields(content: Dict[str, Any], mirror: Dict[str, Any]) -> List[str]:
    """Values in the mirror that no PDF will ever show, because they differ from
    the content file on a key that is not mirrored.

    Harmless to the PDF, misleading to whoever edits the mirror: fixing a project
    title there changes nothing. Reported, not failed.
    """
    dead = []
    for table in (SCALARS, STRING_LISTS):
        for key, how in table.items():
            if how == NOT_MIRRORED and key in mirror and mirror[key] != content.get(key):
                dead.append(f"{key}: differs from the content file, which is the one rendered")
    for key, (_, item_fields) in OBJECT_LISTS.items():
        for index, (a, b) in enumerate(zip(content.get(key, []), mirror.get(key, []))):
            for field, kind in item_fields.items():
                if kind == NOT_MIRRORED and field in b and b[field] != a.get(field):
                    dead.append(f"{key}[{index}]/{field}: differs from the content file, "
                                "which is the one rendered")
    return dead


def shape_report(content: Dict[str, Any], mirror: Dict[str, Any],
                 content_label: str, mirror_label: str):
    """(exit code, text) for one pair: what `check_shape.py` and the build print."""
    problems = shape_problems(content, mirror)
    if problems:
        lines = [f"[SHAPE] {content_label} and {mirror_label} have drifted apart:"]
        lines += [f"  {problem}" for problem in problems]
        lines.append("[SHAPE] Fix both files before generating: the Italian PDF is built "
                     "from the mirror, not from the content file.")
        return 1, "\n".join(lines)

    lines = [f"[SHAPE] OK - {content_label} and {mirror_label} match."]
    dead = dead_fields(content, mirror)
    if dead:
        lines.append(f"[SHAPE] {mirror_label} carries values no PDF shows - the content "
                     "file is rendered for these, so fix them there (or drop them here):")
        lines += [f"  {line}" for line in dead]
    return 0, "\n".join(lines)
