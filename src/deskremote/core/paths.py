"""Speicherorte je Betriebssystem: Windows wie bisher unter %APPDATA%, der Mac unter ~/Library."""

from __future__ import annotations

import os
import sys
from pathlib import Path

APP = "DeskRemote"


def _is_mac(platform: str | None) -> bool:
    return (platform or sys.platform) == "darwin"


def _windows_base(var: str) -> Path:
    return Path(os.environ.get(var) or str(Path.home()))


def data_dir(platform: str | None = None) -> Path:
    """Einstellungen (config.json)."""
    if _is_mac(platform):
        return Path.home() / "Library" / "Application Support" / APP
    return _windows_base("APPDATA") / APP


def log_dir(platform: str | None = None) -> Path:
    """Protokoll (deskremote.log)."""
    if _is_mac(platform):
        return Path.home() / "Library" / "Logs" / APP
    return _windows_base("APPDATA") / APP


def cache_root(platform: str | None = None) -> Path:
    """Zwischenspeicher (Cover, Logos) – darf jederzeit gelöscht werden."""
    if _is_mac(platform):
        return Path.home() / "Library" / "Caches" / APP
    return _windows_base("LOCALAPPDATA") / APP
