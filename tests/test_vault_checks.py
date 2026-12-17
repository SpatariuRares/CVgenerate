from datetime import date

import check_evidence
import check_numbers
from conftest import write
from src.profile import Profile
from src.vault import Vault, normalise, sections, table_rows


def test_table_rows_skip_separators_and_keep_cells_as_written():
    rows = table_rows(["| a | b |", "|---|:-:|", "text", "  | c |d|"])
    assert rows == [[" a ", " b "], [" c ", "d"]]


def test_sections_split_on_level_two_headings():
    found = sections("# Title\nintro\n## Registro\n| x |\n## Senza nota\nA, B")
    assert [h for h, _ in found] == ["# title", "registro", "senza nota"]


def test_normalise():
    assert normalise("  Spring\n  Boot ") == "spring boot"


def vault_with(tmp_path, skill_body):
    brain = tmp_path / "brain"
    write(brain / "Skills" / "Go.md", skill_body)
    write(brain / "Skills" / "Python.md", "---\nalias: [py]\n---\n[[Achievement/Thing]]")
    write(brain / "Achievement" / "Thing.md", "Shipped [[Python]].")
    write(brain / "Domande aperte.md", "Nothing open.")
    write(brain / "Progetti" / "Tool.md",
          f"---\nsincronizzato: {date.today().isoformat()}\nrepo: x\n---\n")
    return Vault.find(tmp_path)


def test_vault_finds_the_dialect_files(tmp_path):
    vault = vault_with(tmp_path, "[[Achievement/Thing]]")
    assert vault.name == "brain"
    assert vault.projects_dir.name == "Progetti"
    assert vault.frontmatter(vault.path / "Skills/Python.md") == {"alias": "[py]"}
    assert vault.in_evidence_graph(vault.path / "Skills/Go.md")
    assert not vault.in_evidence_graph(vault.path / "Domande aperte.md")


def test_a_clean_vault_has_no_problems(tmp_path):
    vault = vault_with(tmp_path, "[[Achievement/Thing]]")
    assert check_evidence.audit(vault, [])[1] == []


def test_problems_point_at_the_note_they_are_about(tmp_path):
    vault = vault_with(tmp_path, "Mentions [[Gone]] and nothing else.")
    _, problems = check_evidence.audit(vault, [])
    kinds = {p.kind: p.note.name for p in problems}
    assert kinds == {"dead link": "Go.md", "no evidence": "Go.md"}


def test_a_skill_the_vault_never_heard_of_is_about_a_cv_not_a_note(tmp_path):
    vault = vault_with(tmp_path, "[[Achievement/Thing]]")
    write(tmp_path / "profiles/T/content.json", {"skills_primary": ["Python", "Cobol"]})
    _, problems = check_evidence.audit(vault, Profile.all(tmp_path))
    assert [(p.kind, p.note) for p in problems] == [("unknown skill", None)]
    assert "'Cobol' - declared in T" in problems[0].detail


def test_metric_claims_read_the_first_column(tmp_path):
    table = write(tmp_path / "Metriche.md",
                  "| Numero | Fonte |\n|---|---|\n| 40+ | api |\n| 10.000+ | installs |\n| 6 | devs |")
    assert check_numbers.metric_claims(table) == {40: {"+"}, 10000: {"+"}, 6: {""}}


def test_digits_of():
    assert check_numbers.digits_of("10.000+") == (10000, "+")
    assert check_numbers.digits_of("80%") == (80, "%")
    assert check_numbers.digits_of("2,5") == (2.5, "")


def test_sediment_names_repeats_ad_links_and_dated_sections(tmp_path):
    vault = vault_with(tmp_path, "[[Achievement/Thing]]")
    note = vault.path / "Profili" / "Frontend.md"
    write(note, "[[Achievement/Thing]] and [[Achievement/Thing]], from "
                "[[Annunci/Acme]].\n## Added on 03/10/2026\ntext")
    found = check_evidence.sediment(vault, note)
    assert found == ["1 note(s) linked more than once (Achievement/Thing)",
                     "1 link(s) to an ad", "1 dated section(s)"]


def test_ads_keep_dated_sections_and_hubs_link_freely(tmp_path):
    vault = vault_with(tmp_path, "[[Achievement/Thing]]")
    ad = vault.path / "Annunci" / "Acme.md"
    write(ad, "[[Annunci/_Indice]] [[Achievement/Thing]]\n## Esito 12/10/2026\nno")
    hub = vault.path / "Home.md"
    write(hub, "[[Annunci/Acme]] [[Annunci/Acme]] [[Lacune]]")
    assert check_evidence.sediment(vault, ad) == []
    assert check_evidence.sediment(vault, hub) == []


def test_sediment_is_reported_never_a_problem(tmp_path):
    vault = vault_with(tmp_path, "[[Achievement/Thing]] [[Achievement/Thing]]")
    reports, problems = check_evidence.audit(vault, [])
    assert problems == []
    assert ("sediment", "Skills/Go.md: 1 note(s) linked more than once "
                        "(Achievement/Thing)") in reports


def test_links_into_the_enclosing_obsidian_vault_resolve(tmp_path):
    (tmp_path / ".obsidian").mkdir()
    write(tmp_path / "10_Projects" / "Plan.md", "plan")
    vault = vault_with(tmp_path, "[[Achievement/Thing]] [[10_Projects/Plan]]")
    assert vault.resolves_outside("10_Projects/Plan")
    assert not vault.resolves_outside("10_Projects/Missing")
    assert check_evidence.audit(vault, [])[1] == []


def english_projects(tmp_path, front):
    brain = tmp_path / "brain"
    write(brain / "Home.md", "")
    write(brain / "Projects" / "Tool.md", f"---\n{front}repo: x\n---\n")
    return Vault.find(tmp_path)


def test_freshness_reads_synced(tmp_path):
    from check_evidence import check_freshness
    reports = []
    check_freshness(english_projects(tmp_path, f"synced: {date.today().isoformat()}\n"),
                    90, reports)
    assert reports == []


def test_freshness_names_synced_when_the_date_is_missing(tmp_path):
    from check_evidence import check_freshness
    reports = []
    check_freshness(english_projects(tmp_path, ""), 90, reports)
    assert reports == [("no sync date", "brain/Projects/Tool.md has synced: (missing)")]
