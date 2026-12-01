import shutil
import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
SCRIPTS = ("build.sh", "scripts/make_dmg.sh")


@pytest.mark.skipif(shutil.which("git") is None or not (ROOT / ".git").exists(), reason="kein Git-Checkout")
def test_build_scripts_are_executable_in_git():
    """Lokal ausführbar heißt nicht in Git ausführbar (core.filemode=false) – die CI checkt aus Git aus."""
    out = subprocess.run(["git", "ls-files", "-s", *SCRIPTS], cwd=ROOT, capture_output=True, text=True,
                         check=True).stdout.splitlines()
    assert len(out) == len(SCRIPTS)
    assert all(line.startswith("100755") for line in out), out


def test_scripts_are_called_through_bash():
    """Unabhängig vom Ausführrecht: Workflow und build.sh rufen die Skripte über bash auf."""
    workflow = (ROOT / ".github/workflows/release.yml").read_text(encoding="utf-8")
    assert "run: bash build.sh" in workflow and "./build.sh" not in workflow
    assert 'bash scripts/make_dmg.sh "$DMG_LABEL"' in (ROOT / "build.sh").read_text(encoding="utf-8")


def _yaml(path):
    yaml = pytest.importorskip("yaml")
    return yaml.safe_load((ROOT / path).read_text(encoding="utf-8"))


def test_exe_build_waits_only_for_windows_tests():
    """Mac-Rechner sind bei GitHub oft knapp – die exe soll nicht auf die Mac-Tests warten."""
    jobs = _yaml(".github/workflows/release.yml")["jobs"]
    assert jobs["windows"]["needs"] == "tests-windows"
    assert jobs["mac"]["needs"] == "tests-mac"
    assert jobs["tests-windows"]["with"]["os"] == '["windows-latest"]'
    assert jobs["tests-mac"]["with"]["os"] == '["macos-15-intel"]'  # arm64-Rechner oft knapp


def test_tests_workflow_defaults_to_both_systems():
    wf = _yaml(".github/workflows/tests.yml")
    call = wf[True]["workflow_call"] if True in wf else wf["on"]["workflow_call"]  # YAML liest „on“ als True
    assert call["inputs"]["os"]["default"] == '["windows-latest", "macos-latest"]'
    assert "inputs.os" in str(wf["jobs"]["tests"]["strategy"]["matrix"]["os"])


def test_dmg_creation_is_retried():
    """hdiutil hängt auf GitHub-Rechnern gelegentlich („Resource busy“) – mehrere Versuche."""
    script = (ROOT / "scripts/make_dmg.sh").read_text(encoding="utf-8")
    assert "for attempt in 1 2 3" in script and "hdiutil create" in script
