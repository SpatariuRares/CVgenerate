from conftest import content_dict, mirror_dict
from src import mirror
from src.profile import Profile


def test_replaced_fields_come_from_the_mirror_and_fall_back_when_absent():
    content = content_dict()
    m = mirror_dict(content)
    del m["certifications"]
    cv = mirror.apply_mirror(mirror.cv_from_content(content), m)
    assert cv.title == "Ingegnere"
    assert cv.certifications == "None yet."            # absent from the mirror
    assert cv.header_work == "ESPERIENZA"
    assert cv.header_edu == "FORMAZIONE"
    assert cv.header_lang == "LANGUAGES"                # default, overridden nowhere


def test_not_mirrored_fields_always_come_from_the_content_file():
    content = content_dict()
    m = {**mirror_dict(content), "name": "Someone Else", "skills_primary": ["Cobol"]}
    m["personal_projects"][0]["title"] = "Progetto"
    cv = mirror.apply_mirror(mirror.cv_from_content(content), m)
    assert cv.name == "Ada Lovelace"
    assert cv.skills_primary == ["Python", "SQL"]
    assert cv.personal_projects[0].title == "Proj 0"
    assert cv.personal_projects[0].description == ["Uno strumento."]


def test_an_entry_missing_from_the_mirror_vanishes_instead_of_falling_back():
    content = content_dict(projects=2)
    m = mirror_dict(content)
    m["personal_projects"].pop()
    m["work_experience"] = []
    cv = mirror.apply_mirror(mirror.cv_from_content(content), m)
    assert len(cv.personal_projects) == 1
    assert cv.work_experience == []


def test_shape_problems_name_what_drifted():
    content = content_dict(bullets=3, projects=2)
    m = mirror_dict(content)
    m["work_experience"][0]["description"].pop()
    m["personal_projects"].pop()
    del m["title"]
    problems = mirror.shape_problems(content, m)
    assert "title: present on one side only" in problems
    assert "work_experience[0]/description: 3 bullets in English, 2 in Italian" in problems
    assert any(p.startswith("personal_projects: 2 entries in English, 1 in Italian") for p in problems)


def test_a_matching_pair_has_no_problems_and_no_dead_fields():
    content = content_dict()
    assert mirror.shape_problems(content, mirror_dict(content)) == []
    assert mirror.dead_fields(content, mirror_dict(content)) == []


def test_dead_fields_are_values_no_pdf_shows():
    content = content_dict()
    m = mirror_dict(content)
    m["skills_secondary"] = ["Kubernetes"]
    m["personal_projects"][0]["title"] = "Progetto"
    dead = mirror.dead_fields(content, m)
    assert [d.split(":")[0] for d in dead] == ["skills_secondary", "personal_projects[0]/title"]
    code, report = mirror.shape_report(content, m, "c.json", "m.json")
    assert code == 0 and "carries values no PDF shows" in report


def test_load_english_skips_the_mirror_and_italian_requires_it(repo):
    p = Profile("T", repo)
    assert mirror.load(p, "en").title == "Engineer"
    assert mirror.load(p, "it").title == "Ingegnere"
    p.mirror("it").unlink()
    try:
        mirror.load(p, "it")
    except FileNotFoundError as exc:
        assert "profiles/T/mirror_it.json does not exist" in str(exc)
    else:
        raise AssertionError("a missing mirror must be an error, not a translation")


def test_a_draft_applied_back_gives_the_same_cv_and_matches_the_shape():
    content = content_dict(bullets=3, projects=2)
    cv = mirror.cv_from_content(content)
    draft = mirror.draft_mirror(cv)
    assert mirror.apply_mirror(cv, draft) == cv
    assert mirror.shape_problems(content, draft) == []
    assert mirror.dead_fields(content, draft) == []


def test_a_draft_translates_text_but_not_names():
    cv = mirror.cv_from_content(content_dict())
    draft = mirror.draft_mirror(cv, str.upper)
    assert draft["title"] == "ENGINEER"
    assert draft["work_experience"][0]["company"] == "Acme"
    assert draft["education"][0]["school"] == "Uni"
    assert draft["contacts"] == cv.contacts
    assert "title" not in draft["personal_projects"][0]
