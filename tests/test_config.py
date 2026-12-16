import pytest

from src.config import local_settings


def test_no_local_file_changes_nothing(tmp_path):
    assert local_settings(tmp_path / "config.local.toml") == {}


def test_local_file_overrides_the_public_defaults(tmp_path):
    f = tmp_path / "config.local.toml"
    f.write_text(
        'pdf_stem = "Ada_Lovelace_CV"\n'
        'default_langs = ["it", "en"]\n'
        "photo_required = true\n"
        'missing_content_hint = "Write it from the vault."\n'
        'missing_mirror_hint = "Write the {lang} mirror."\n',
        encoding="utf-8",
    )
    assert local_settings(f) == {
        "PDF_STEM": "Ada_Lovelace_CV",
        "DEFAULT_LANGS": ("it", "en"),
        "PHOTO_REQUIRED": True,
        "MISSING_CONTENT_HINT": "Write it from the vault.",
        "MISSING_MIRROR_HINT": "Write the {lang} mirror.",
    }


def test_a_partial_file_overrides_only_what_it_names(tmp_path):
    f = tmp_path / "config.local.toml"
    f.write_text("photo_required = true\n", encoding="utf-8")
    assert local_settings(f) == {"PHOTO_REQUIRED": True}


def test_an_unknown_key_stops_the_build(tmp_path):
    f = tmp_path / "config.local.toml"
    f.write_text('pdf_steam = "typo"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="pdf_steam"):
        local_settings(f)


def test_a_wrong_type_stops_the_build(tmp_path):
    f = tmp_path / "config.local.toml"
    f.write_text('photo_required = "yes"\n', encoding="utf-8")
    with pytest.raises(ValueError, match="photo_required"):
        local_settings(f)
