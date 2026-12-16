import cerca_annunci as ca
from conftest import write
from src.vault import Vault


def known(tmp_path):
    vault = tmp_path / "brain"
    write(vault / "Annunci" / "Globex - Industrial AI Engineer.md",
          "Link: https://www.linkedin.com/jobs/view/4484214146/\n")
    write(vault / "Annunci" / "Archivio" / "Initech.md", "stage\n")
    write(vault / "Annunci" / "_Indice.md", "| [[Annunci/Umbrella]] |\n")
    write(vault / "Annunci" / "_Template annuncio.md", "Acme\n")
    return ca.KnownAds(Vault(vault))


def test_a_job_already_in_a_note_is_found_by_its_id(tmp_path):
    ads = known(tmp_path)
    row = {"title": "Industrial AI Engineer", "company": "Globex",
           "job_url": "https://www.linkedin.com/jobs/view/4484214146?trk=x"}
    assert ca.signals(row, ads) == "📁 già nel vault"


def test_a_known_company_under_another_name_points_to_its_note(tmp_path):
    ads = known(tmp_path)
    row = {"title": "Robotics Engineer", "company": "The Globex Group S.p.A.",
           "job_url": "https://it.indeed.com/viewjob?jk=af829aa4d31ad224"}
    assert ca.signals(row, ads) == "🔁 [[Annunci/Globex - Industrial AI Engineer]]"
    assert ca.signals({"company": "Initech Advisory", "title": "Dev"}, ads) == "🔁 [[Annunci/Initech]]"


def test_hub_and_template_are_not_companies(tmp_path):
    ads = known(tmp_path)
    assert ads.note_for_company("Umbrella") is None
    assert ads.note_for_company("Acme") is None


def test_internship_is_flagged_from_title_or_text_and_not_from_substrings(tmp_path):
    ads = known(tmp_path)
    assert ca.signals({"title": "Strategic Planning Internship", "company": "X"}, ads) == "⛔ stage?"
    assert ca.signals({"title": "Dev", "company": "X",
                       "description": "Offriamo un tirocinio di 6 mesi"}, ads) == "⛔ stage?"
    assert ca.signals({"title": "Backstage Engineer", "company": "X",
                       "description": float("nan")}, ads) == ""


def test_dedupe_drops_reposts_across_boards():
    rows = [
        {"title": "AI Engineer", "company": "Umbrella S.p.A.", "job_url": "https://www.linkedin.com/jobs/view/1"},
        {"title": "AI Engineer", "company": "Umbrella", "job_url": "https://it.indeed.com/viewjob?jk=abc"},
        {"title": "AI Engineer", "company": "Other", "job_url": "https://www.linkedin.com/jobs/view/1/"},
        {"title": "AI Engineer", "company": "Other", "job_url": "https://www.linkedin.com/jobs/view/2"},
    ]
    assert [r["job_url"][-1] for r in ca.dedupe(rows)] == ["1", "2"]


def test_render_escapes_pipes_and_shows_salary():
    rows = [{"date_posted": "2026-11-10", "site": "indeed", "title": "Dev | AI",
             "company": "X", "location": "Milano", "min_amount": 35000.0,
             "max_amount": 45000.0, "currency": "EUR", "interval": "yearly",
             "segnali": "", "job_url": "u"}]
    line = ca.render(rows).splitlines()[2]
    assert "Dev / AI" in line and "35.000-45.000 EUR/yearly" in line
