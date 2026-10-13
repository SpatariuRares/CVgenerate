from src.profile import Profile


def test_paths_of_a_tagged_profile(tmp_path):
    p = Profile("ACME", tmp_path)
    assert p.content == tmp_path / "assets/content_ACME.json"
    assert p.mirror("it") == tmp_path / "translations/translations_ACME_it.json"
    assert p.output_dir == tmp_path / "output/ACME"
    assert p.pdf("it", ats=True).name.endswith("_CV_IT_ATS.pdf")
    assert p.pdf("en").name.endswith("_CV_EN.pdf")


def test_pdf_stem_is_fixed_or_follows_the_name(monkeypatch):
    import src.profile as profile
    monkeypatch.setattr(profile, "PDF_STEM", "Fixed_CV")
    assert profile.pdf_stem("Ada Lovelace") == "Fixed_CV"
    monkeypatch.setattr(profile, "PDF_STEM", None)
    assert profile.pdf_stem("Ada K. Lovelace") == "Ada_K_Lovelace_CV"
    assert profile.pdf_stem("") == "cv_CV"


def test_the_untagged_profile_is_called_base(tmp_path):
    p = Profile("", tmp_path)
    assert p.name == "base"
    assert p.content.name == "content.json"
    assert p.mirror("it").name == "translations_it.json"
    assert p.output_dir.name == "base"


def test_of_file_maps_content_and_mirror_to_the_same_profile(repo):
    assert Profile.of_file(repo / "assets/content_T.json", repo) == Profile("T", repo)
    assert Profile.of_file(repo / "translations/translations_T_it.json", repo) == Profile("T", repo)
    assert Profile.of_file(repo / "translations/translations_it.json", repo) == Profile("", repo)


def test_of_file_ignores_the_example_and_everything_else(repo):
    assert Profile.of_file(repo / "assets/content_example.json", repo) is None
    assert Profile.of_file(repo / "README.md", repo) is None
    assert Profile.of_file(repo / "brain/Skills/Python.md", repo) is None


def test_all_excludes_the_example(repo):
    (repo / "assets/content_example.json").write_text("{}")
    (repo / "assets/content.json").write_text("{}")
    assert [p.name for p in Profile.all(repo)] == ["base", "T"]


def test_mirrors_of_the_base_profile_do_not_include_tagged_ones(repo):
    (repo / "translations/translations_it.json").write_text("{}")
    (repo / "translations/translations_fr.json").write_text("{}")
    assert [m.name for m in Profile("", repo).mirrors()] == ["translations_fr.json",
                                                             "translations_it.json"]
    assert [m.name for m in Profile("T", repo).mirrors()] == ["translations_T_it.json"]


def test_ats_pdfs_by_language(repo):
    p = Profile("T", repo)
    for lang, ats in (("it", True), ("en", True), ("it", False)):
        p.pdf(lang, ats).parent.mkdir(parents=True, exist_ok=True)
        p.pdf(lang, ats).write_bytes(b"%PDF")
    assert sorted(p.ats_pdfs()) == ["EN", "IT"]
