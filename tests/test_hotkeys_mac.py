import sys

import pytest

from deskremote.core.config import default_config
from deskremote.ui.hotkeys_mac import parse_hotkey_mac

CMD, SHIFT, OPTION, CONTROL = 0x0100, 0x0200, 0x0800, 0x1000
mac_only = pytest.mark.skipif(sys.platform != "darwin", reason="nur macOS")


def test_mac_parse_defaults():
    assert parse_hotkey_mac("Meta+Alt+P") == (CONTROL | OPTION, 0x23)
    assert parse_hotkey_mac("Meta+Alt+Up") == (CONTROL | OPTION, 0x7E)
    assert parse_hotkey_mac("Meta+Alt+Down") == (CONTROL | OPTION, 0x7D)
    assert parse_hotkey_mac("Meta+Alt+1")[1] == 0x12
    assert parse_hotkey_mac("Meta+Alt+2")[1] == 0x13
    assert parse_hotkey_mac("Meta+Alt+3")[1] == 0x14
    assert parse_hotkey_mac("Meta+Alt+0")[1] == 0x1D


def test_mac_parse_accepts_windows_defaults():
    assert parse_hotkey_mac("Ctrl+Alt+Space") == (CMD | OPTION, 0x31)  # = ⌘⌥Leertaste


def test_mac_parse_shift_f_keys_letters():
    assert parse_hotkey_mac("Meta+Shift+F12") == (CONTROL | SHIFT, 0x6F)
    assert parse_hotkey_mac("meta+alt+a") == (CONTROL | OPTION, 0x00)
    assert parse_hotkey_mac("Win+Left") == (CONTROL, 0x7B)


def test_mac_parse_invalid_raises():
    for bad in ("Ctrl+Alt+Banane", "", "Ctrl+Alt+", "Ctrl+Alt+Up+Down"):
        with pytest.raises(ValueError):
            parse_hotkey_mac(bad)


@mac_only
def test_mac_keysequence_roundtrip():
    from PySide6.QtCore import Qt
    from PySide6.QtGui import QKeySequence
    seq = QKeySequence(Qt.MetaModifier | Qt.AltModifier | Qt.Key_P)  # ⌃⌥P, wie QKeySequenceEdit es aufnimmt
    assert seq.toString(QKeySequence.PortableText) == "Meta+Alt+P"


@mac_only
def test_mac_register_and_unregister(qtbot):
    from deskremote.ui.hotkeys_mac import MacHotkeys
    mgr = MacHotkeys(lambda name: None)
    cfg = default_config()
    cfg.hotkeys = {"favorite_1": "Meta+Alt+Shift+F12", "favorite_2": "Meta+Alt+Banane", "standby": ""}
    assert mgr.register(cfg) == ["favorite_2"]
    mgr.unregister_all()
    assert mgr.register(cfg) == ["favorite_2"]  # nach Freigabe erneut registrierbar
    mgr.unregister_all()


@mac_only
def test_mac_manager_facade(qtbot):
    from deskremote.ui.hotkeys import HotkeyManager
    mgr = HotkeyManager(lambda name: None)
    cfg = default_config()
    cfg.hotkeys = {"favorite_1": "Meta+Alt+Shift+F11"}
    assert mgr.register(cfg) == []
    assert mgr.nativeEventFilter(b"mac_generic_NSEvent", 0) == (False, 0)
    mgr.unregister_all()


QWERTZ = {"z": 0x10, "y": 0x06, "p": 0x23}


def test_mac_parse_uses_keyboard_layout():
    """Deutsche/österreichische Tastatur: beschriftetes Z liegt dort, wo US das Y hat."""
    assert parse_hotkey_mac("Meta+Alt+Z", QWERTZ) == (CONTROL | OPTION, 0x10)
    assert parse_hotkey_mac("Meta+Alt+Y", QWERTZ) == (CONTROL | OPTION, 0x06)


def test_mac_parse_layout_fallback_and_named_keys():
    assert parse_hotkey_mac("Meta+Alt+A", QWERTZ)[1] == 0x00  # nicht in der Tabelle → US-Position
    assert parse_hotkey_mac("Meta+Alt+Up", {"up": 0x01})[1] == 0x7E  # benannte Tasten nie umgedeutet
    assert parse_hotkey_mac("Meta+Alt+1", {})[1] == 0x12


@mac_only
def test_layout_keys_covers_letters_and_digits():
    from deskremote.ui.hotkeys_mac import layout_keys
    keys = layout_keys()
    assert set("abcdefghijklmnopqrstuvwxyz") <= set(keys)
    assert keys["p"] == 0x23  # P liegt auf US, QWERTZ und AZERTY an derselben Stelle


@mac_only
def test_register_uses_current_layout(qtbot, monkeypatch):
    from deskremote.ui import hotkeys_mac
    seen = []
    real = hotkeys_mac.parse_hotkey_mac
    monkeypatch.setattr(hotkeys_mac, "layout_keys", lambda: QWERTZ)
    monkeypatch.setattr(hotkeys_mac, "parse_hotkey_mac", lambda s, layout=None: seen.append(layout) or real(s, layout))
    mgr = hotkeys_mac.MacHotkeys(lambda name: None)
    cfg = default_config()
    cfg.hotkeys = {"favorite_1": "Meta+Alt+Shift+F10"}
    mgr.register(cfg)
    mgr.unregister_all()
    assert seen == [QWERTZ]
