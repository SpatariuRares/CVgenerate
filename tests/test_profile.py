from src.profile import Profile


def test_paths_of_a_tagged_profile(tmp_path):
    p = Profile("ACME", tmp_path)
    assert p.content == tmp_path / "profiles/ACME/content.json"
    assert p.mirror("it") == tmp_path / "profiles/ACME/mirror_it.json"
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
    assert p.content == tmp_path / "profiles/base/content.json"
    assert p.mirror("it") == tmp_path / "profiles/base/mirror_it.json"
    assert p.output_dir.name == "base"


def test_of_file_maps_content_and_mirror_to_the_same_profile(repo):
    assert Profile.of_file(repo / "profiles/T/content.json", repo) == Profile("T", repo)
    assert Profile.of_file(repo / "profiles/T/mirror_it.json", repo) == Profile("T", repo)
    assert Profile.of_file(repo / "profiles/base/mirror_it.json", repo) == Profile("", repo)


def test_from_content_reads_the_tag_from_the_folder(repo):
    assert Profile.from_content(repo / "profiles/T/content.json", repo) == Profile("T", repo)
    assert Profile.from_content(repo / "profiles/base/content.json", repo) == Profile("", repo)


def test_of_file_ignores_the_example_and_everything_else(repo):
    assert Profile.of_file(repo / "profiles/example/content.json", repo) is None
    assert Profile.of_file(repo / "profiles/T/notes.md", repo) is None
    assert Profile.of_file(repo / "assets/photos/photo.jpg", repo) is None
    assert Profile.of_file(repo / "README.md", repo) is None
    assert Profile.of_file(repo / "brain/Skills/Python.md", repo) is None


def test_all_excludes_the_example(repo):
    for name in ("example", "base"):
        (repo / "profiles" / name).mkdir()
        (repo / "profiles" / name / "content.json").write_text("{}")
    assert [p.name for p in Profile.all(repo)] == ["base", "T"]


def test_mirrors_are_every_language_in_the_profile_folder(repo):
    (repo / "profiles/base").mkdir()
    (repo / "profiles/base/mirror_it.json").write_text("{}")
    (repo / "profiles/base/mirror_fr.json").write_text("{}")
    assert [m.name for m in Profile("", repo).mirrors()] == ["mirror_fr.json", "mirror_it.json"]
    assert [m.name for m in Profile("T", repo).mirrors()] == ["mirror_it.json"]


def test_ats_pdfs_by_language(repo):
    p = Profile("T", repo)
    for lang, ats in (("it", True), ("en", True), ("it", False)):
        p.pdf(lang, ats).parent.mkdir(parents=True, exist_ok=True)
        p.pdf(lang, ats).write_bytes(b"%PDF")
    assert sorted(p.ats_pdfs()) == ["EN", "IT"]


def test_profiles_may_be_a_link_to_a_folder_elsewhere(tmp_path):
    """`profiles/` can be a symlink into a private checkout: an edit reached
    through either path still names its profile, and the list still sees it."""
    root, data = tmp_path / "root", tmp_path / "private"
    (data / "profiles" / "T").mkdir(parents=True)
    (data / "profiles" / "T" / "content.json").write_text("{}")
    (data / "profiles" / "T" / "mirror_it.json").write_text("{}")
    root.mkdir()
    (root / "profiles").symlink_to(data / "profiles")
    assert Profile.of_file(root / "profiles/T/content.json", root) == Profile("T", root)
    assert Profile.of_file(data / "profiles/T/mirror_it.json", root) == Profile("T", root)
    assert [p.name for p in Profile.all(root)] == ["T"]
