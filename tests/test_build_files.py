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
