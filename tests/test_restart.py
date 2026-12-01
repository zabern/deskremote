import sys

from deskremote.app import RESTART_FLAG, restart_process


def test_restart_of_frozen_exe_is_independent(monkeypatch):
    """Einzeldatei-exe: ohne Reset hält sich die neue Instanz für ein Kind der alten und läuft aus
    deren Temp-Ordner, den die alte beim Beenden löscht → „Failed to remove temporary directory“,
    keine Verbindung zur Anlage."""
    monkeypatch.setattr(sys, "frozen", True, raising=False)
    monkeypatch.setattr(sys, "executable", "C:/Programme/DeskRemote.exe")
    p = restart_process()
    assert p.program() == "C:/Programme/DeskRemote.exe"
    assert p.arguments() == [RESTART_FLAG]
    assert p.processEnvironment().value("PYINSTALLER_RESET_ENVIRONMENT") == "1"


def test_restart_from_source(monkeypatch):
    monkeypatch.delattr(sys, "frozen", raising=False)
    p = restart_process()
    assert p.program() == sys.executable
    assert p.arguments() == ["-m", "deskremote", RESTART_FLAG]
