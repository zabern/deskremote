"""Globale Tastenkürzel auf dem Mac über Carbon (RegisterEventHotKey).

Braucht keine Bedienungshilfen-Freigabe und beobachtet keine anderen Tastendrücke:
macOS meldet nur genau die registrierten Kombinationen.

Qt schreibt Kürzel auf dem Mac anders als die Tastatur beschriftet ist: „Ctrl“ ist ⌘,
„Meta“ ist ⌃. Die Einstellungen speichern Qts Schreibweise, deshalb gilt dieselbe
Zuordnung hier – sonst löste ein im Dialog aufgenommenes ⌃⌥P etwas anderes aus.
"""

from __future__ import annotations

import ctypes
import sys
from ctypes import POINTER, Structure, byref, c_int32, c_size_t, c_uint32, c_void_p
from typing import Callable

from PySide6.QtCore import QTimer

from ..core.config import Config

CMD_KEY, SHIFT_KEY, OPTION_KEY, CONTROL_KEY = 0x0100, 0x0200, 0x0800, 0x1000

_MODS = {"ctrl": CMD_KEY, "shift": SHIFT_KEY, "alt": OPTION_KEY, "meta": CONTROL_KEY, "win": CONTROL_KEY}

# virtuelle Tastencodes (kVK_*) der ANSI-Tastatur; Carbon meint die Taste, nicht das Zeichen
_KEYS = {
    "a": 0x00, "s": 0x01, "d": 0x02, "f": 0x03, "h": 0x04, "g": 0x05, "z": 0x06, "x": 0x07,
    "c": 0x08, "v": 0x09, "b": 0x0B, "q": 0x0C, "w": 0x0D, "e": 0x0E, "r": 0x0F, "y": 0x10,
    "t": 0x11, "1": 0x12, "2": 0x13, "3": 0x14, "4": 0x15, "6": 0x16, "5": 0x17, "9": 0x19,
    "7": 0x1A, "8": 0x1C, "0": 0x1D, "o": 0x1F, "u": 0x20, "i": 0x22, "p": 0x23, "l": 0x25,
    "j": 0x26, "k": 0x28, "n": 0x2D, "m": 0x2E,
    "space": 0x31, "left": 0x7B, "right": 0x7C, "down": 0x7D, "up": 0x7E,
    "f1": 0x7A, "f2": 0x78, "f3": 0x63, "f4": 0x76, "f5": 0x60, "f6": 0x61,
    "f7": 0x62, "f8": 0x64, "f9": 0x65, "f10": 0x6D, "f11": 0x67, "f12": 0x6F,
}


def parse_hotkey_mac(s: str, layout: dict[str, int] | None = None) -> tuple[int, int]:
    """„Meta+Alt+P“ → (Carbon-Modifier, kVK-Code). Gleiche Fehlerfälle wie parse_hotkey.

    ``layout`` ordnet Buchstaben und Ziffern der aktuellen Tastaturbelegung zu (layout_keys);
    sonst gilt die Position auf der US-Tastatur – auf QWERTZ wären Y und Z vertauscht.
    """
    parts = [p.strip().lower() for p in s.split("+")]
    if not s.strip() or any(not p for p in parts):
        raise ValueError(f"Ungültiges Tastenkürzel: {s!r}")
    mods, keys = 0, []
    for p in parts:
        if p in _MODS:
            mods |= _MODS[p]
        elif len(p) == 1 and layout and p in layout:
            keys.append(layout[p])
        elif p in _KEYS:
            keys.append(_KEYS[p])
        else:
            raise ValueError(f"Unbekannte Taste: {p!r}")
    if len(keys) != 1:
        raise ValueError(f"Genau eine Taste nötig: {s!r}")
    return mods, keys[0]


def layout_keys() -> dict[str, int]:
    """Buchstaben und Ziffern → Tastencode in der gerade eingestellten Tastaturbelegung.

    Fragt macOS (UCKeyTranslate), welches Zeichen jede Taste ohne Umschalttaste liefert.
    Bei Fehlern leer – dann gilt die US-Position.
    """
    if sys.platform != "darwin":
        return {}
    try:
        carbon = ctypes.cdll.LoadLibrary("/System/Library/Frameworks/Carbon.framework/Carbon")
        cf = ctypes.cdll.LoadLibrary("/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation")
        carbon.TISCopyCurrentKeyboardLayoutInputSource.restype = c_void_p
        carbon.TISGetInputSourceProperty.restype = c_void_p
        carbon.TISGetInputSourceProperty.argtypes = [c_void_p, c_void_p]
        carbon.LMGetKbdType.restype = ctypes.c_uint8
        carbon.UCKeyTranslate.restype = c_int32
        carbon.UCKeyTranslate.argtypes = [c_void_p, ctypes.c_uint16, ctypes.c_uint16, c_uint32, c_uint32, c_uint32,
                                          POINTER(c_uint32), ctypes.c_ulong, POINTER(ctypes.c_ulong),
                                          POINTER(ctypes.c_uint16)]
        cf.CFDataGetBytePtr.restype = c_void_p
        cf.CFDataGetBytePtr.argtypes = [c_void_p]
        cf.CFRelease.argtypes = [c_void_p]
        prop = c_void_p.in_dll(carbon, "kTISPropertyUnicodeKeyLayoutData")
        source = carbon.TISCopyCurrentKeyboardLayoutInputSource()
        if not source:
            return {}
        try:
            data = carbon.TISGetInputSourceProperty(source, prop)
            if not data:
                return {}
            uc_layout = cf.CFDataGetBytePtr(data)
            kbd_type = carbon.LMGetKbdType()
            result: dict[str, int] = {}
            for code in range(128):
                dead = c_uint32(0)
                length = ctypes.c_ulong(0)
                buf = (ctypes.c_uint16 * 4)()
                # 3 = kUCKeyActionDisplay, Option 1 = kUCKeyTranslateNoDeadKeysMask
                if carbon.UCKeyTranslate(uc_layout, code, 3, 0, kbd_type, 1, byref(dead), 4, byref(length),
                                         buf) != 0 or length.value != 1:
                    continue
                char = chr(buf[0]).lower()
                if (char.isascii() and char.isalnum()) and char not in result:
                    result[char] = code
            return result
        finally:
            cf.CFRelease(source)
    except (OSError, AttributeError, ValueError):
        return {}


def _fourcc(code: bytes) -> int:
    return int.from_bytes(code, "big")


class _HotKeyID(Structure):
    _fields_ = [("signature", c_uint32), ("id", c_uint32)]


class _EventTypeSpec(Structure):
    _fields_ = [("eventClass", c_uint32), ("eventKind", c_uint32)]


_HANDLER = ctypes.CFUNCTYPE(c_int32, c_void_p, c_void_p, c_void_p)
_SIGNATURE = _fourcc(b"DRmt")
_K_EVENT_CLASS_KEYBOARD = _fourcc(b"keyb")
_K_EVENT_HOTKEY_PRESSED = 5
_K_PARAM_DIRECT_OBJECT = _fourcc(b"----")
_TYPE_HOTKEY_ID = _fourcc(b"hkid")


def _carbon():
    lib = ctypes.cdll.LoadLibrary("/System/Library/Frameworks/Carbon.framework/Carbon")
    lib.GetApplicationEventTarget.restype = c_void_p
    lib.GetApplicationEventTarget.argtypes = []
    lib.InstallEventHandler.restype = c_int32
    lib.InstallEventHandler.argtypes = [c_void_p, _HANDLER, c_size_t, POINTER(_EventTypeSpec), c_void_p,
                                        POINTER(c_void_p)]
    lib.RemoveEventHandler.restype = c_int32
    lib.RemoveEventHandler.argtypes = [c_void_p]
    lib.RegisterEventHotKey.restype = c_int32
    lib.RegisterEventHotKey.argtypes = [c_uint32, c_uint32, _HotKeyID, c_void_p, c_uint32, POINTER(c_void_p)]
    lib.UnregisterEventHotKey.restype = c_int32
    lib.UnregisterEventHotKey.argtypes = [c_void_p]
    lib.GetEventParameter.restype = c_int32
    lib.GetEventParameter.argtypes = [c_void_p, c_uint32, c_uint32, c_void_p, c_size_t, c_void_p, c_void_p]
    return lib


class MacHotkeys:
    def __init__(self, on_hotkey: Callable[[str], None]):
        self.on_hotkey = on_hotkey
        self._names: dict[int, str] = {}
        self._refs: list[c_void_p] = []
        self._lib = _carbon() if sys.platform == "darwin" else None
        self._callback = _HANDLER(self._on_event)  # Verweis halten: sonst räumt Python ihn weg → Absturz
        self._handler = c_void_p()
        if self._lib is not None:
            spec = _EventTypeSpec(_K_EVENT_CLASS_KEYBOARD, _K_EVENT_HOTKEY_PRESSED)
            self._lib.InstallEventHandler(self._lib.GetApplicationEventTarget(), self._callback, 1,
                                          byref(spec), None, byref(self._handler))

    def register(self, cfg: Config) -> list[str]:
        """Registriert alle Kürzel; liefert die Namen, die nicht registriert werden konnten."""
        self.unregister_all()
        if self._lib is None:
            return list(cfg.hotkeys)
        failed: list[str] = []
        target = self._lib.GetApplicationEventTarget()
        layout = layout_keys()  # Buchstaben nach Beschriftung, nicht nach US-Position
        for i, (name, seq) in enumerate(sorted(cfg.hotkeys.items()), start=1):
            if not seq:
                continue
            try:
                mods, key = parse_hotkey_mac(seq, layout)
            except ValueError:
                failed.append(name)
                continue
            ref = c_void_p()
            if self._lib.RegisterEventHotKey(key, mods, _HotKeyID(_SIGNATURE, i), target, 0, byref(ref)) == 0:
                self._names[i] = name
                self._refs.append(ref)
            else:  # z. B. schon von macOS oder einem anderen Programm belegt
                failed.append(name)
        return failed

    def unregister_all(self) -> None:
        if self._lib is not None:
            for ref in self._refs:
                self._lib.UnregisterEventHotKey(ref)
        self._refs.clear()
        self._names.clear()

    def _on_event(self, _call_ref, event, _user_data) -> int:
        hk = _HotKeyID()
        if self._lib.GetEventParameter(event, _K_PARAM_DIRECT_OBJECT, _TYPE_HOTKEY_ID, None,
                                       ctypes.sizeof(hk), None, byref(hk)) != 0:
            return -9874  # eventNotHandledErr
        name = self._names.get(hk.id) if hk.signature == _SIGNATURE else None
        if name is None:
            return -9874
        QTimer.singleShot(0, lambda: self.on_hotkey(name))  # Carbon-Rückruf schnell verlassen
        return 0
