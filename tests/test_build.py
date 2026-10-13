import json

from src.build import build
from src.profile import Profile


def test_build_writes_the_four_pdfs(repo, capsys):
    p = Profile("T", repo)
    assert build(p, langs=("it", "en"), no_photo=True) == 0
    assert sorted(f.name for f in p.output_dir.iterdir()) == sorted(
        p.pdf(lang, ats, "Ada Lovelace").name for lang in ("it", "en") for ats in (False, True))
    assert len(set(p.output_dir.iterdir())) == 4
    assert "[BUILD] OK" in capsys.readouterr().out


def test_build_fails_on_a_clipped_layout(repo, capsys):
    p = Profile("T", repo)
    data = json.loads(p.content.read_text())
    data["work_experience"][0]["description"] = ["A bullet long enough to wrap."] * 80
    p.content.write_text(json.dumps(data))
    assert build(p, langs=("en",), no_photo=True) == 1
    assert "Main column ends at" in capsys.readouterr().err


def test_build_fails_on_a_drifted_mirror_before_rendering(repo, capsys):
    p = Profile("T", repo)
    m = json.loads(p.mirror("it").read_text())
    m["work_experience"] = []
    p.mirror("it").write_text(json.dumps(m))
    assert build(p, langs=("it", "en"), no_photo=True) == 1
    assert "have drifted apart" in capsys.readouterr().out
    assert not p.output_dir.exists()


def test_build_fails_on_a_missing_mirror(repo, capsys):
    p = Profile("T", repo)
    p.mirror("it").unlink()
    assert build(p, langs=("it", "en"), no_photo=True) == 1
    assert "does not exist" in capsys.readouterr().err


def test_english_only_needs_no_mirror(repo):
    p = Profile("T", repo)
    p.mirror("it").unlink()
    assert build(p, langs=("en",), ats=(True,)) == 0
    assert [f.name for f in p.output_dir.iterdir()] == [p.pdf("en", True, "Ada Lovelace").name]
