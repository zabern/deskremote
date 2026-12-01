import importlib

import pytest
from PySide6.QtWidgets import QPushButton

from deskremote.ui import theme
from deskremote.ui.theme import (
    ICON_NEXT, ICON_PAUSE, ICON_PLAY, ICON_POWER, ICON_PREV, ICON_REPEAT_ALL, ICON_REPEAT_ONE, ICON_SEARCH,
    ICON_SHUFFLE, glyph_icon, glyph_of, set_glyph,
)

ALL = (ICON_PLAY, ICON_PAUSE, ICON_POWER, ICON_SEARCH, ICON_PREV, ICON_NEXT, ICON_SHUFFLE, ICON_REPEAT_ALL,
       ICON_REPEAT_ONE)


def test_set_glyph_windows_sets_text(monkeypatch, qtbot):
    monkeypatch.setattr("sys.platform", "win32")
    b = QPushButton()
    qtbot.addWidget(b)
    set_glyph(b, ICON_PLAY)
    assert b.text() == ICON_PLAY and glyph_of(b) == ICON_PLAY and b.icon().isNull()


def test_set_glyph_mac_sets_icon(monkeypatch, qtbot):
    monkeypatch.setattr("sys.platform", "darwin")
    b = QPushButton()
    qtbot.addWidget(b)
    set_glyph(b, ICON_PLAY)
    assert b.text() == "" and not b.icon().isNull() and glyph_of(b) == ICON_PLAY
    set_glyph(b, ICON_PAUSE)
    assert glyph_of(b) == ICON_PAUSE


def _opaque_pixels(icon) -> int:
    img = icon.pixmap(32, 32).toImage()
    return sum(img.pixelColor(x, y).alpha() > 128 for x in range(32) for y in range(32))


@pytest.mark.parametrize("glyph", ALL)
def test_mac_glyph_icons_not_empty(monkeypatch, qtbot, glyph):
    monkeypatch.setattr("sys.platform", "darwin")
    assert _opaque_pixels(glyph_icon(glyph)) >= 12


def test_mac_glyph_icons_differ(monkeypatch, qtbot):
    monkeypatch.setattr("sys.platform", "darwin")
    images = {g: glyph_icon(g).pixmap(32, 32).toImage() for g in ALL}
    for a in ALL:
        for b in ALL:
            if a < b:
                assert images[a] != images[b], (hex(ord(a)), hex(ord(b)))


def test_mac_dimmed_glyph_for_standby(monkeypatch, qtbot):
    monkeypatch.setattr("sys.platform", "darwin")
    b = QPushButton()
    qtbot.addWidget(b)
    b.setProperty("standby", True)
    set_glyph(b, ICON_POWER)
    img = b.icon().pixmap(32, 32).toImage()
    assert max(img.pixelColor(x, y).alpha() for x in range(32) for y in range(32)) < 160


def test_stylesheet_windows_unchanged(monkeypatch):
    monkeypatch.setattr("sys.platform", "win32")
    css = importlib.reload(theme).STYLESHEET
    assert 'font-family: "Segoe UI"; font-size: 10pt;' in css
    assert "QLabel#heading {{ font-size: 11pt;".replace("{{", "{") in css


def test_stylesheet_mac_system_font(monkeypatch):
    monkeypatch.setattr("sys.platform", "darwin")
    css = importlib.reload(theme).STYLESHEET
    assert "Segoe" not in css
    assert "font-size: 13pt" in css and "QLabel#heading { font-size: 15pt;" in css


@pytest.fixture(autouse=True)
def _reload_theme_back():
    yield
    importlib.reload(theme)


def test_mac_combobox_popup_not_clipped(monkeypatch):
    """macOS legt die Liste sonst mit Häkchen-Spalte über das Feld und schneidet „Deutsch“ ab."""
    monkeypatch.setattr("sys.platform", "darwin")
    css = importlib.reload(theme).STYLESHEET
    assert "combobox-popup: 0" in css and "padding-right: 26px" in css
    assert "QComboBox QAbstractItemView" in css and "selection-background-color: #E2001A" in css


def test_windows_combobox_unchanged(monkeypatch):
    monkeypatch.setattr("sys.platform", "win32")
    assert "combobox-popup" not in importlib.reload(theme).STYLESHEET
