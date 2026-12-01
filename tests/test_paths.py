import sys
from pathlib import Path

from deskremote.core import paths
from deskremote.core.config import default_config, load_config, save_config


def test_windows_paths(monkeypatch, tmp_path):
    monkeypatch.setenv("APPDATA", str(tmp_path / "roam"))
    monkeypatch.setenv("LOCALAPPDATA", str(tmp_path / "loc"))
    assert paths.data_dir("win32") == tmp_path / "roam" / "DeskRemote"
    assert paths.log_dir("win32") == tmp_path / "roam" / "DeskRemote"
    assert paths.cache_root("win32") == tmp_path / "loc" / "DeskRemote"


def test_windows_paths_fall_back_to_home(monkeypatch, tmp_path):
    monkeypatch.delenv("APPDATA", raising=False)
    monkeypatch.delenv("LOCALAPPDATA", raising=False)
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    assert paths.data_dir("win32") == tmp_path / "DeskRemote"
    assert paths.cache_root("win32") == tmp_path / "DeskRemote"


def test_mac_paths(monkeypatch, tmp_path):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setenv("APPDATA", "/falsch")  # darf auf dem Mac nicht zählen
    monkeypatch.setenv("LOCALAPPDATA", "/falsch")
    assert paths.data_dir("darwin") == tmp_path / "Library" / "Application Support" / "DeskRemote"
    assert paths.log_dir("darwin") == tmp_path / "Library" / "Logs" / "DeskRemote"
    assert paths.cache_root("darwin") == tmp_path / "Library" / "Caches" / "DeskRemote"


def test_default_platform_is_sys_platform(monkeypatch, tmp_path):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(sys, "platform", "darwin")
    assert paths.data_dir() == tmp_path / "Library" / "Application Support" / "DeskRemote"


def test_old_raumfelddesk_takeover_only_on_windows(monkeypatch, tmp_path):
    monkeypatch.setattr(Path, "home", lambda: tmp_path)
    monkeypatch.setattr(sys, "platform", "darwin")
    old = tmp_path / "Library" / "Application Support" / "RaumfeldDesk" / "config.json"
    old.parent.mkdir(parents=True)
    cfg = default_config()
    cfg.title = "Alt"
    save_config(cfg, old)
    assert load_config().title != "Alt"
    assert not (tmp_path / "Library" / "Application Support" / "DeskRemote" / "config.json").exists()
