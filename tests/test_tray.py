from PySide6.QtGui import QColor
from PySide6.QtWidgets import QSystemTrayIcon

from deskremote.core.config import default_config
from deskremote.ui.popup import Popup
from deskremote.ui.theme import RED, menubar_icon, tray_icon
from deskremote.ui.tray import Tray


def _image(icon):
    return icon.pixmap(64, 64).toImage()


def test_menubar_icon_mac_is_mask(monkeypatch, qtbot):
    """Variante B: gefüllte Kachel wie unter Windows, Lautsprecher ausgespart, einfarbig."""
    monkeypatch.setattr("sys.platform", "darwin")
    on, off = menubar_icon(True), menubar_icon(False)
    assert on.isMask() and off.isMask()
    img = _image(on)
    assert img.pixelColor(0, 0).alpha() == 0  # abgerundete Ecke
    assert img.pixelColor(58, 8).alpha() == 255  # Kachel
    assert img.pixelColor(28, 32).alpha() == 0  # Lautsprecher ausgespart
    assert img.pixelColor(51, 51) != QColor(RED)  # kein roter Punkt
    assert _image(off).pixelColor(58, 8).alpha() < 255  # offline halb durchsichtig


def test_menubar_icon_windows_is_tray_icon(monkeypatch, qtbot):
    monkeypatch.setattr("sys.platform", "win32")
    assert _image(menubar_icon(True)) == _image(tray_icon(True))
    assert not menubar_icon(True).isMask()


def _tray(qtbot):
    cfg = default_config()
    popup = Popup(cfg)
    qtbot.addWidget(popup)
    return Tray(popup, cfg), popup


def test_mac_no_context_menu_set(monkeypatch, qtbot):
    monkeypatch.setattr("sys.platform", "darwin")
    tray, _ = _tray(qtbot)
    assert tray.contextMenu() is None


def test_windows_context_menu_set(monkeypatch, qtbot):
    monkeypatch.setattr("sys.platform", "win32")
    tray, _ = _tray(qtbot)
    assert tray.contextMenu() is not None


def test_mac_trigger_toggles_popup(monkeypatch, qtbot):
    monkeypatch.setattr("sys.platform", "darwin")
    tray, popup = _tray(qtbot)
    tray._on_activated(QSystemTrayIcon.Trigger)
    assert popup.isVisible()
    tray._on_activated(QSystemTrayIcon.Trigger)
    assert not popup.isVisible()
    popup.mark_auto_hidden()  # der Klick, der das Fenster gerade geschlossen hat
    tray._on_activated(QSystemTrayIcon.Trigger)
    assert not popup.isVisible()


def test_mac_context_click_opens_menu(monkeypatch, qtbot):
    monkeypatch.setattr("sys.platform", "darwin")
    tray, _ = _tray(qtbot)
    shown = []
    monkeypatch.setattr(tray._menu, "popup", lambda pos: shown.append(pos))
    tray._on_activated(QSystemTrayIcon.Context)
    assert len(shown) == 1 and tray._menu.actions()  # Menü frisch gebaut
