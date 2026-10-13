from conftest import content_dict
from src import mirror
from src.render import render


def cv(**kwargs):
    return mirror.cv_from_content(content_dict(**kwargs))


def test_a_short_cv_fits_and_reports_the_room_left():
    pdf, fit = render(cv())
    assert pdf.startswith(b"%PDF")
    assert not fit.clipped
    assert fit.pages == 1
    assert any(n.startswith("[SPACE] Main column") for n in fit.notes)
    assert any(n.startswith("[SPACE] Sidebar") for n in fit.notes)


def test_a_long_main_column_is_clipped_not_silently_cut():
    _, fit = render(cv(bullets=80))
    assert fit.clipped
    assert any("Main column ends at" in w for w in fit.warnings)
    assert fit.pages == 1     # the designed layout never breaks the page


def test_a_long_sidebar_is_clipped():
    data = content_dict()
    data["contacts"] = [f"line {i}" for i in range(60)]
    _, fit = render(mirror.cv_from_content(data))
    assert any("Sidebar content overflows" in w for w in fit.warnings)


def test_ats_flows_onto_more_pages_without_a_warning():
    _, fit = render(cv(bullets=80), ats=True)
    assert not fit.clipped
    assert fit.pages >= 2


def test_same_content_renders_to_the_same_bytes(monkeypatch):
    monkeypatch.setenv("SOURCE_DATE_EPOCH", "1700000000")
    assert render(cv())[0] == render(cv())[0]
    assert render(cv(), ats=True)[0] == render(cv(), ats=True)[0]
