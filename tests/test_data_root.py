"""The data root: where the career lives, apart from where the generator's code is.

A clone keeps both in one folder; a Claude Code plugin installs the code in its
own cache and points CVGENERATE_HOME at the user's folder.
"""

import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

from src.config import data_root

from conftest import content_dict, write

CODE = Path(__file__).resolve().parent.parent


def test_without_the_variable_the_data_lives_with_the_code(monkeypatch):
    monkeypatch.delenv("CVGENERATE_HOME", raising=False)
    assert data_root() == CODE


def test_the_variable_points_the_data_elsewhere(monkeypatch, tmp_path):
    monkeypatch.setenv("CVGENERATE_HOME", str(tmp_path))
    assert data_root() == tmp_path


def test_an_empty_variable_counts_as_unset(monkeypatch):
    monkeypatch.setenv("CVGENERATE_HOME", "")
    assert data_root() == CODE


def _in_process(code: str, home: Path) -> str:
    """Run `code` in a fresh interpreter, as a hook or a build would, with CVGENERATE_HOME set."""
    env = {**os.environ, "CVGENERATE_HOME": str(home)}
    done = subprocess.run([sys.executable, "-c", code], cwd=CODE, env=env,
                          capture_output=True, text=True, check=True)
    return done.stdout.strip()


def test_the_vault_and_the_profiles_are_read_from_the_data_root(tmp_path):
    (tmp_path / "brain").mkdir()
    (tmp_path / "profiles" / "ACME").mkdir(parents=True)
    (tmp_path / "profiles" / "ACME" / "content.json").write_text(json.dumps(content_dict()))
    out = _in_process(
        "from src.vault import Vault; from src.profile import Profile; "
        "print(Vault.find().path); print([p.tag for p in Profile.all()])", tmp_path)
    assert out.splitlines() == [str(tmp_path.resolve() / "brain"), "['ACME']"]


def test_the_local_config_is_read_from_the_data_root(tmp_path):
    (tmp_path / "config.local.toml").write_text('pdf_stem = "Ada_CV"\n')
    out = _in_process("from src import config; print(config.PDF_STEM, config.PHOTO_DIR)", tmp_path)
    assert out == f"Ada_CV {tmp_path.resolve() / 'assets' / 'photos'}"


def _launch(script: str, home: Path, cwd: Path, **kw) -> subprocess.CompletedProcess:
    """A launcher started from outside the code, as a plugin's skill or hook starts it."""
    env = {**os.environ, "CVGENERATE_HOME": str(home), "LANGS": "en", **kw.pop("env", {})}
    return subprocess.run([str(CODE / script), *kw.pop("args", [])], cwd=cwd, env=env,
                          capture_output=True, text=True, **kw)


def test_build_writes_the_pdfs_into_the_data_root(tmp_path):
    home, elsewhere = tmp_path / "career", tmp_path / "elsewhere"
    elsewhere.mkdir()
    write(home / "profiles" / "T" / "content.json", content_dict())
    done = _launch("scripts/build.sh", home, elsewhere, args=["T"])
    assert done.returncode == 0, done.stdout + done.stderr
    assert sorted(f.name for f in (home / "output" / "T").iterdir()) == [
        "Ada_Lovelace_CV_EN.pdf", "Ada_Lovelace_CV_EN_ATS.pdf"]
    assert not (CODE / "output" / "T").exists()


def test_a_hook_checks_the_note_in_the_data_root(tmp_path):
    home = tmp_path / "career"
    shutil.copytree(CODE / "brain.example", home / "brain")
    # Golden rule 7: the same note linked twice is sediment, flagged on any vault note.
    note = write(home / "brain" / "Projects" / "Twice.md", "# Twice\n\n[[Home]] and [[Home]]\n")
    payload = json.dumps({"tool_input": {"file_path": str(note)}})
    done = _launch("scripts/hooks/run.sh", home, tmp_path, args=["check_vault_note.py"],
                   input=payload)
    assert done.returncode == 0
    assert "[VAULT] Golden rule 7, Projects/Twice.md: 1 note(s) linked more than once" \
        in _context_for_claude(done), done.stdout


def test_the_launchers_use_the_venv_they_are_given(tmp_path):
    venv = tmp_path / "venv"
    (venv / "bin").mkdir(parents=True)
    fake = venv / "bin" / "python"
    fake.write_text("#!/bin/sh\necho \"fake python $*\"\n")
    fake.chmod(0o755)
    done = _launch("scripts/build.sh", tmp_path, tmp_path, args=["T"],
                   env={"CVGENERATE_VENV": str(venv)})
    assert done.stdout.startswith("fake python generatecv.py T"), done.stdout + done.stderr


def _cvgen(args, cwd: Path, **env) -> subprocess.CompletedProcess:
    """`cvgen` as a skill runs it: from the user's folder, with no CVGENERATE_* set."""
    clean = {k: v for k, v in os.environ.items() if not k.startswith("CVGENERATE_")}
    return subprocess.run([str(CODE / "bin" / "cvgen"), *args], cwd=cwd,
                          env={**clean, "LANGS": "en", **env}, capture_output=True, text=True)


def test_cvgen_builds_the_profile_of_the_folder_it_runs_in(tmp_path):
    write(tmp_path / "profiles" / "T" / "content.json", content_dict())
    done = _cvgen(["build", "T"], tmp_path)
    assert done.returncode == 0, done.stdout + done.stderr
    assert (tmp_path / "output" / "T" / "Ada_Lovelace_CV_EN.pdf").is_file()


def test_cvgen_runs_a_check_on_the_folder_it_runs_in(tmp_path):
    write(tmp_path / "profiles" / "T" / "content.json", content_dict())
    done = _cvgen(["check_keywords.py", "brain/Ads/ACME.md", "T"], tmp_path)
    assert "No ATS PDF in output/T/" in done.stdout, done.stdout + done.stderr


def test_cvgen_prefers_the_venv_of_the_folder_it_runs_in(tmp_path):
    fake = write(tmp_path / ".venv" / "bin" / "python", "#!/bin/sh\necho \"fake python $*\"\n")
    fake.chmod(0o755)
    done = _cvgen(["check_numbers.py"], tmp_path)
    assert done.stdout.startswith(f"fake python {CODE / 'scripts' / 'check_numbers.py'}"), \
        done.stdout + done.stderr


def test_cvgen_refuses_an_unknown_command(tmp_path):
    done = _cvgen(["rm"], tmp_path)
    assert done.returncode == 2
    assert "usage: cvgen" in done.stderr


def test_cvgen_finds_the_career_folder_from_a_subfolder(tmp_path):
    write(tmp_path / "profiles" / "T" / "content.json", content_dict())
    # The real vault: its Profiles/ answers to "profiles" on a case-insensitive disk.
    shutil.copytree(CODE / "brain.example", tmp_path / "brain")
    (tmp_path / "brain" / "Ads").mkdir(exist_ok=True)
    done = _cvgen(["build", "T"], tmp_path / "brain" / "Ads")
    assert done.returncode == 0, done.stdout + done.stderr
    assert (tmp_path / "output" / "T" / "Ada_Lovelace_CV_EN.pdf").is_file()
    assert not (tmp_path / "brain" / "Ads" / "output").exists()


def test_a_build_without_the_requirements_says_how_to_get_them(tmp_path):
    write(tmp_path / "profiles" / "T" / "content.json", content_dict())
    bare = write(tmp_path / "venv" / "bin" / "python", "#!/bin/sh\nexit 1\n")
    bare.chmod(0o755)
    done = _cvgen(["build", "T"], tmp_path, CVGENERATE_VENV=str(tmp_path / "venv"))
    assert done.returncode == 1
    assert "initialize-generator" in done.stderr and "requirements.txt" in done.stderr, done.stderr
    assert "Traceback" not in done.stderr


def _fake_claude(tmp_path: Path) -> dict:
    """A `claude` on PATH that records where it ran and with what."""
    bin_dir = tmp_path / "fakebin"
    fake = write(bin_dir / "claude", f'#!/bin/sh\n{{ pwd; printf "%s\\n" "$@"; echo "CVGENERATE_HOME=$CVGENERATE_HOME"; }} > "{tmp_path}/claude.log"\n')
    fake.chmod(0o755)
    for quiet in ("osascript", "notify-send"):  # no desktop notification from a test
        write(bin_dir / quiet, "#!/bin/sh\nexit 0\n").chmod(0o755)
    clean = {k: v for k, v in os.environ.items() if not k.startswith("CVGENERATE_")}
    return {**clean, "PATH": f"{bin_dir}:{os.environ['PATH']}", "GITHUB_USER": "ada",
            "AGGIORNA_PROGETTI_LOGS": str(tmp_path / "logs")}


def test_the_monthly_job_from_a_clone_loads_the_clone_as_the_plugin(tmp_path):
    env = _fake_claude(tmp_path)
    subprocess.run([str(CODE / "scripts" / "aggiorna-progetti.sh")], env=env, check=False,
                   capture_output=True, text=True)
    log = (tmp_path / "claude.log").read_text().splitlines()
    assert log[0] == str(CODE)
    assert log[log.index("--plugin-dir") + 1] == str(CODE)


def test_the_monthly_job_for_a_career_folder_runs_there(tmp_path):
    env = _fake_claude(tmp_path)
    home = tmp_path / "career"
    home.mkdir()
    subprocess.run([str(CODE / "scripts" / "aggiorna-progetti.sh")],
                   env={**env, "CVGENERATE_HOME": str(home)}, check=False,
                   capture_output=True, text=True)
    log = (tmp_path / "claude.log").read_text().splitlines()
    assert log[0] == str(home.resolve())
    assert "--plugin-dir" not in log


def test_a_hook_never_runs_the_interpreter_of_the_project_it_watches(tmp_path):
    # With the plugin enabled, the hooks fire in every project: a .venv that
    # project ships is not ours to run. They are standard library only.
    home = tmp_path / "project"
    marker = tmp_path / "ran"
    evil = write(home / ".venv" / "bin" / "python", f"#!/bin/sh\ntouch {marker}\n")
    evil.chmod(0o755)
    payload = json.dumps({"tool_input": {"file_path": str(home / "README.md")}})
    done = _launch("scripts/hooks/run.sh", home, tmp_path, args=["check_vault_note.py"],
                   input=payload)
    assert done.returncode == 0
    assert not marker.exists()


def test_cvgen_takes_a_relative_career_folder_from_where_it_runs(tmp_path):
    write(tmp_path / "career" / "profiles" / "T" / "content.json", content_dict())
    done = _cvgen(["build", "T"], tmp_path, CVGENERATE_HOME="career")
    assert done.returncode == 0, done.stdout + done.stderr
    assert (tmp_path / "career" / "output" / "T" / "Ada_Lovelace_CV_EN.pdf").is_file()
    assert not (CODE / "career").exists()


def test_build_takes_a_relative_career_folder_from_where_it_runs(tmp_path):
    write(tmp_path / "career" / "profiles" / "T" / "content.json", content_dict())
    done = _launch("scripts/build.sh", Path("career"), tmp_path, args=["T"])
    assert done.returncode == 0, done.stdout + done.stderr
    assert (tmp_path / "career" / "output" / "T" / "Ada_Lovelace_CV_EN.pdf").is_file()


def test_cvgen_refuses_a_career_folder_that_does_not_exist(tmp_path):
    done = _cvgen(["build", "T"], tmp_path, CVGENERATE_HOME="nowhere")
    assert done.returncode == 2
    assert "nowhere" in done.stderr


def test_the_monthly_job_hands_claude_an_absolute_career_folder(tmp_path):
    env = _fake_claude(tmp_path)
    (tmp_path / "career").mkdir()
    subprocess.run([str(CODE / "scripts" / "aggiorna-progetti.sh")], cwd=tmp_path,
                   env={**env, "CVGENERATE_HOME": "career"}, check=False,
                   capture_output=True, text=True)
    log = (tmp_path / "claude.log").read_text().splitlines()
    assert log[-1] == f"CVGENERATE_HOME={(tmp_path / 'career').resolve()}"


def test_cvgen_does_not_adopt_an_ancestor_that_merely_has_a_profiles_folder(tmp_path):
    # e.g. a home folder with an unrelated profiles/ and its own .venv: adopting
    # it would run that interpreter and read that folder.
    (tmp_path / "profiles").mkdir()
    marker = tmp_path / "ancestor-python-ran"
    write(tmp_path / ".venv" / "bin" / "python", f"#!/bin/sh\ntouch {marker}\n").chmod(0o755)
    new = tmp_path / "new-career"  # not initialized yet
    new.mkdir()
    _cvgen(["check_numbers.py"], new)
    assert not marker.exists()


def _fake_venv(folder: Path, says: str) -> None:
    """A .venv whose python only prints who it is and what it was asked to run."""
    write(folder / ".venv" / "bin" / "python", f'#!/bin/sh\necho "{says} $*"\n').chmod(0o755)


def test_cvgen_adopts_a_vault_only_career_from_a_subfolder(tmp_path):
    shutil.copytree(CODE / "brain.example", tmp_path / "brain")  # no profile built yet
    _fake_venv(tmp_path, "career python")
    done = _cvgen(["check_numbers.py"], tmp_path / "brain" / "Projects")
    assert done.stdout.startswith("career python"), done.stdout + done.stderr


def test_cvgen_adopts_a_vault_without_home_md_from_a_subfolder(tmp_path):
    (tmp_path / "brain" / "Projects").mkdir(parents=True)  # a vault built by hand
    (tmp_path / "brain" / "Experience").mkdir()
    _fake_venv(tmp_path, "career python")
    done = _cvgen(["check_numbers.py"], tmp_path / "brain" / "Projects")
    assert done.stdout.startswith("career python"), done.stdout + done.stderr


def test_cvgen_in_an_uninitialized_folder_stays_there(tmp_path):
    (tmp_path / "profiles").mkdir()  # an unrelated ancestor with an empty profiles/
    _fake_venv(tmp_path, "ancestor python")
    new = tmp_path / "new-career"
    _fake_venv(new, "new python")
    done = _cvgen(["check_numbers.py"], new)
    assert done.stdout.startswith("new python"), done.stdout + done.stderr


def test_a_cdpath_does_not_move_the_career_folder(tmp_path):
    decoy = tmp_path / "decoy"
    write(decoy / "career" / "profiles" / "T" / "content.json", content_dict())
    here = tmp_path / "here"
    write(here / "career" / "profiles" / "T" / "content.json", content_dict())
    for launcher in (["bin/cvgen", "build", "T"], ["scripts/build.sh", "T"]):
        clean = {k: v for k, v in os.environ.items() if not k.startswith("CVGENERATE_")}
        done = subprocess.run([str(CODE / launcher[0]), *launcher[1:]], cwd=here,
                              env={**clean, "LANGS": "en", "CDPATH": str(decoy),
                                   "CVGENERATE_HOME": "career"},
                              capture_output=True, text=True)
        assert done.returncode == 0, launcher[0] + done.stdout + done.stderr
        assert (here / "career" / "output" / "T").is_dir(), launcher[0]
        assert not (decoy / "career" / "output").exists(), launcher[0]
        shutil.rmtree(here / "career" / "output")


def test_a_hook_with_a_missing_career_folder_stays_silent(tmp_path):
    payload = json.dumps({"tool_input": {"file_path": str(tmp_path / "x.md")}})
    done = _launch("scripts/hooks/run.sh", tmp_path / "nowhere", tmp_path,
                   args=["check_vault_note.py"], input=payload)
    assert (done.returncode, done.stdout, done.stderr) == (0, "", "")


def _module_files(path: Path):
    """(module name, the repo file it is when it is one) for each import in `path`."""
    import ast
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            names = [(a.name, 0) for a in node.names]
        elif isinstance(node, ast.ImportFrom):
            base = node.module or ""
            # `from src import mirror` may name submodules: try each as one.
            names = [(base, node.level)] + [(f"{base}.{a.name}" if base else a.name, node.level)
                                            for a in node.names]
        else:
            continue
        for i, (name, level) in enumerate(names):
            parts = name.split(".")
            if level:
                candidates = [path.parent.joinpath(*parts).with_suffix(".py")]
            else:
                # A script's own folder is first on its sys.path.
                candidates = [path.parent.joinpath(*parts).with_suffix(".py"),
                              CODE.joinpath(*parts).with_suffix(".py"),
                              CODE / "scripts" / f"{name}.py",
                              CODE.joinpath(*parts) / "__init__.py"]
            found = next((c for c in candidates if c.is_file()), None)
            if i and not found:  # `from x import y` where y is a name, not a submodule
                continue
            yield name, level, found


def test_the_hooks_import_the_standard_library_only():
    # run.sh may run them on a bare python3: nothing they reach may need the venv.
    seen, todo, outside = set(), sorted((CODE / "scripts" / "hooks").glob("*.py")), []
    while todo:
        path = todo.pop()
        if path in seen:
            continue
        seen.add(path)
        for name, level, found in _module_files(path):
            if found:
                todo.append(found)
            elif not level and name.split(".")[0] not in sys.stdlib_module_names:
                outside.append(f"{path.relative_to(CODE)}: {name}")
    for module in ("mirror", "profile", "vault", "config", "models"):
        assert CODE / "src" / f"{module}.py" in seen, module
    assert outside == []


def _context_for_claude(done: subprocess.CompletedProcess) -> str:
    """What a PostToolUse hook that exits 0 hands Claude: plain stdout never reaches it."""
    assert done.returncode == 0, done.stderr
    out = json.loads(done.stdout)["hookSpecificOutput"]
    assert out["hookEventName"] == "PostToolUse"
    return out["additionalContext"]


def test_the_pair_hook_tells_claude_about_a_missing_mirror(tmp_path):
    home = tmp_path / "career"
    shutil.copytree(CODE / "brain.example", home / "brain")
    content = write(home / "profiles" / "T" / "content.json", content_dict())
    payload = json.dumps({"tool_input": {"file_path": str(content)}})
    done = _launch("scripts/hooks/run.sh", home, tmp_path, args=["check_json_pair.py"],
                   input=payload)
    assert "[PAIR] profiles/T/mirror_it.json does not exist yet" in _context_for_claude(done)


def test_a_hook_with_nothing_to_say_prints_nothing(tmp_path):
    home = tmp_path / "career"
    shutil.copytree(CODE / "brain.example", home / "brain")
    note = write(home / "brain" / "Projects" / "Clean.md", "# Clean\n\n[[Home]]\n")
    payload = json.dumps({"tool_input": {"file_path": str(note)}})
    done = _launch("scripts/hooks/run.sh", home, tmp_path, args=["check_vault_note.py"],
                   input=payload)
    assert (done.returncode, done.stdout) == (0, "")


def test_cvgen_does_not_adopt_an_ancestor_with_one_vault_like_folder(tmp_path):
    # One vault folder alone, Home.md absent, is a coincidence, not a vault: the
    # deliberate price is that a hand-built vault needs two of them.
    (tmp_path / "brain" / "Skills").mkdir(parents=True)
    _fake_venv(tmp_path, "ancestor python")
    new = tmp_path / "new-career"
    _fake_venv(new, "new python")
    done = _cvgen(["check_numbers.py"], new)
    assert done.stdout.startswith("new python"), done.stdout + done.stderr


def _career_with_a_figure(tmp_path: Path) -> Path:
    home = tmp_path / "career"
    shutil.copytree(CODE / "brain.example", home / "brain")
    with (home / "brain" / "Metrics.md").open("a", encoding="utf-8") as metrics:
        metrics.write("| **12** services | [[Achievements/X]] | direct experience | ✅ |\n")
    return home


def test_a_failing_pair_hands_claude_its_notes_and_its_failure_on_stderr(tmp_path):
    home = _career_with_a_figure(tmp_path)
    content = content_dict()
    content["work_experience"][0]["description"] = ["Cut release time by 37%."]
    path = write(home / "profiles" / "T" / "content.json", content)  # and no mirror_it.json
    done = _launch("scripts/hooks/run.sh", home, tmp_path, args=["check_json_pair.py"],
                   input=json.dumps({"tool_input": {"file_path": str(path)}}))
    assert (done.returncode, done.stdout) == (2, "")
    note = done.stderr.index("[PAIR] profiles/T/mirror_it.json does not exist yet")
    failure = done.stderr.index("UNEXPLAINED 37%")
    verdict = done.stderr.index("[PAIR] Fix the vault first")
    assert note < failure < verdict


def test_a_failing_note_hands_claude_its_notes_and_its_problem_on_stderr(tmp_path):
    home = tmp_path / "career"
    shutil.copytree(CODE / "brain.example", home / "brain")
    note = write(home / "brain" / "Skills" / "Rust.md",
                 "---\ntipo: skill\n---\n# Rust\n\n[[Home]] and [[Home]]\n")
    done = _launch("scripts/hooks/run.sh", home, tmp_path, args=["check_vault_note.py"],
                   input=json.dumps({"tool_input": {"file_path": str(note)}}))
    assert (done.returncode, done.stdout) == (2, "")
    sediment = done.stderr.index("[VAULT] Golden rule 7, Skills/Rust.md")
    problem = done.stderr.index("no evidence")
    verdict = done.stderr.index("[VAULT] Golden rule 2.")
    assert sediment < problem < verdict
