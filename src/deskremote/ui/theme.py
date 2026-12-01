"""Gestaltung: Schwarz als Grundton, Weiß für Schrift, Rot als Akzent."""

from __future__ import annotations

import base64
import math
import sys

from PySide6.QtCore import QBuffer, QByteArray, QIODevice, QPointF, QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtWidgets import QLabel, QPushButton

BLACK = "#000000"
CARD = "#111111"
WHITE = "#FFFFFF"
MUTED = "rgba(255,255,255,0.6)"
RED = "#E2001A"

# Symbole aus den Windows-Symbolschriften (Segoe Fluent Icons / MDL2 Assets)
ICON_PLAY = "\uE768"
ICON_PAUSE = "\uE769"
ICON_POWER = "\uE7E8"
ICON_SEARCH = "\uE721"
ICON_PREV = "\uE892"
ICON_NEXT = "\uE893"
ICON_SHUFFLE = "\uE8B1"
ICON_REPEAT_ALL = "\uE8EE"
ICON_REPEAT_ONE = "\uE8ED"
OFFLINE_GREY = "#7A7A7A"
SEPARATOR = "#8C8C8C"  # kleiner Mittelpunkt zwischen Räumen und Sender  # einziges Grau: Tray-Symbol, wenn die Anlage weg ist

DIM = "#59FFFFFF"  # Weiß mit 35 % Deckkraft (Standby/aus), wie rgba(255,255,255,0.35) im Stylesheet

_MAC = sys.platform == "darwin"
# Windows: Segoe; der Mac hat Segoe nicht – Systemschrift, Größen ×4/3 (Mac rechnet 72 statt 96 dpi)
_FONT = '".AppleSystemUIFont"' if _MAC else '"Segoe UI"'
_PT, _HEAD_PT = ("13pt", "15pt") if _MAC else ("10pt", "11pt")
_ICON_FONT = "" if _MAC else (
    'QPushButton[icon_btn="true"] { font-family: "Segoe Fluent Icons", "Segoe MDL2 Assets"; font-size: 10pt; }\n')
# Mac: Auswahlliste als normale Liste unter dem Feld (sonst legt macOS sie mit Häkchen-Spalte
# über das Feld und schneidet Texte ab) und eigener Platz für den Pfeil
_MAC_COMBO = ("QComboBox { combobox-popup: 0; padding-right: 26px; }\n"
              f"QComboBox QAbstractItemView {{ background: {CARD}; color: {WHITE}; border: 1px solid #2A2A2A;"
              f" selection-background-color: {RED}; outline: none; }}\n") if _MAC else ""

STYLESHEET = f"""
QWidget {{ background: {BLACK}; color: {WHITE}; font-family: {_FONT}; font-size: {_PT}; }}
QFrame#card {{ background: {CARD}; border-radius: 10px; }}
QFrame#card QLabel, QFrame#card QPushButton[room="true"] {{ background: transparent; }}
{_ICON_FONT}QPushButton[standby="true"] {{ color: rgba(255,255,255,0.35); border-color: transparent; }}
QPushButton[on="true"] {{ color: {WHITE}; border: 1px solid {WHITE}; }}
QLabel#muted, QLabel[muted="true"] {{ color: {MUTED}; }}
QLabel#offline {{ color: {RED}; font-weight: 600; }}
QLabel#message {{ color: {RED}; }}
QLabel#heading {{ font-size: {_HEAD_PT}; font-weight: 600; }}
QPushButton {{ background: transparent; color: {WHITE}; border: 1px solid #2A2A2A; border-radius: 14px;
               padding: 4px 12px; }}
QPushButton:hover {{ border-color: {RED}; }}
QPushButton:focus {{ border-color: {RED}; outline: none; }}
QPushButton:disabled {{ color: rgba(255,255,255,0.3); border-color: #1A1A1A; }}
QPushButton[flat_link="true"] {{ border: none; padding: 2px 4px; color: {MUTED}; }}
QPushButton[flat_link="true"]:hover {{ color: {WHITE}; }}
QPushButton[room="true"] {{ border: none; padding: 2px 0; text-align: left; font-weight: 600; }}
QPushButton[room="true"][target="true"] {{ color: {RED}; }}
QPushButton[round="true"] {{ min-width: 28px; max-width: 28px; min-height: 28px; max-height: 28px;
                             padding: 0; border-radius: 14px; }}
QPushButton[playing="true"] {{ background: {RED}; border-color: {RED}; }}
QPushButton[fav="true"] {{ border-color: #333333; text-align: left; padding-left: 10px; }}
QLabel[group="true"] {{ font-weight: 600; }}
QLabel[group="true"][target="true"] {{ color: {RED}; }}
QLabel[member="true"] {{ color: {WHITE}; }}
QPushButton[fav="true"]:hover {{ background: {RED}; border-color: {RED}; }}
QSlider::groove:horizontal {{ height: 4px; background: #333333; border-radius: 2px; }}
QSlider::sub-page:horizontal {{ background: {RED}; border-radius: 2px; }}
QSlider::handle:horizontal {{ background: {WHITE}; width: 14px; height: 14px; margin: -5px 0; border-radius: 7px; }}
QSlider::handle:horizontal:disabled {{ background: #444444; }}
QSlider::sub-page:horizontal:disabled {{ background: #444444; }}
QLineEdit, QComboBox, QListWidget, QKeySequenceEdit {{ background: {CARD}; border: 1px solid #2A2A2A;
               border-radius: 6px; padding: 4px 6px; selection-background-color: {RED}; }}
QLineEdit:focus, QComboBox:focus {{ border-color: {RED}; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid #555555; border-radius: 3px; }}
QCheckBox::indicator:checked {{ background: {RED}; border-color: {RED}; }}
{_MAC_COMBO}QMenu {{ background: {CARD}; border: 1px solid #2A2A2A; }}
QMenu::item:selected {{ background: {RED}; }}
"""


class PlainLabel(QLabel):
    """QLabel, das Text immer als reinen Text zeigt.

    Qt wertet Text sonst automatisch als HTML aus (Qt.AutoText). Ein Sendername wie
    "<img src='file://server/x.png'>" würde dann eine Netzwerkverbindung auslösen.
    """

    def __init__(self, text: str = "", parent=None):
        super().__init__(parent)
        self.setTextFormat(Qt.PlainText)
        self.setText(text)


def glyph_icon(glyph: str, color: str = WHITE, size: int = 32) -> QIcon:
    """Symbol als Icon (einfarbig, passend zum Look): Windows aus der Symbolschrift, der Mac gezeichnet."""
    if sys.platform == "darwin":
        return QIcon(_drawn_glyph(glyph, QColor(color), size))
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    font = QFont()
    font.setFamilies(["Segoe Fluent Icons", "Segoe MDL2 Assets"])
    font.setPixelSize(int(size * 0.75))
    p.setFont(font)
    p.setPen(QColor(color))
    p.drawText(QRectF(0, 0, size, size), Qt.AlignCenter, glyph)
    p.end()
    return QIcon(pix)


def set_glyph(button: QPushButton, glyph: str, color: str | None = None) -> None:
    """Symbol auf einen Knopf setzen: Windows als Schriftzeichen, der Mac als gezeichnetes Icon.

    Ohne Farbangabe: gedämpft, wenn der Knopf als „standby“ markiert ist, sonst weiß.
    """
    button.setProperty("glyph", glyph)
    if sys.platform != "darwin":
        button.setText(glyph)
        return
    if color is None:
        color = DIM if button.property("standby") else WHITE
    button.setText("")
    button.setIcon(glyph_icon(glyph, color))
    button.setIconSize(QSize(16, 16))


def glyph_of(button: QPushButton) -> str:
    """Welches Symbol der Knopf gerade zeigt (unabhängig davon, wie es dargestellt wird)."""
    return button.property("glyph") or ""


def _drawn_glyph(glyph: str, color: QColor, size: int) -> QPixmap:
    """Die Symbole der Windows-Schrift als einfache Formen nachgezeichnet (auf dem Mac fehlt die Schrift)."""
    s = size * 2  # doppelt zeichnen: scharf auf Retina
    pix = QPixmap(s, s)
    pix.fill(Qt.transparent)
    pix.setDevicePixelRatio(2)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size, size)  # ab hier Einheitsquadrat 0..1
    stroke = QPen(color, 0.09, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin)

    def tri(*pts):
        path = QPainterPath(QPointF(*pts[0]))
        for pt in pts[1:]:
            path.lineTo(QPointF(*pt))
        path.closeSubpath()
        p.setPen(Qt.NoPen)
        p.setBrush(color)
        p.drawPath(path)

    def arrow_head(tip: QPointF, angle_deg: float) -> None:
        a = math.radians(angle_deg)
        back = 0.17
        left = QPointF(tip.x() - back * math.cos(a - 0.5), tip.y() - back * math.sin(a - 0.5))
        right = QPointF(tip.x() - back * math.cos(a + 0.5), tip.y() - back * math.sin(a + 0.5))
        tri((tip.x(), tip.y()), (left.x(), left.y()), (right.x(), right.y()))

    if glyph == ICON_PLAY:
        tri((0.3, 0.2), (0.3, 0.8), (0.8, 0.5))
    elif glyph == ICON_PAUSE:
        p.setPen(Qt.NoPen)
        p.setBrush(color)
        p.drawRect(QRectF(0.27, 0.2, 0.16, 0.6))
        p.drawRect(QRectF(0.57, 0.2, 0.16, 0.6))
    elif glyph == ICON_POWER:
        p.setPen(stroke)
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(0.2, 0.25, 0.6, 0.6), 120 * 16, 300 * 16)  # Lücke oben
        p.drawLine(QPointF(0.5, 0.15), QPointF(0.5, 0.5))
    elif glyph == ICON_SEARCH:
        p.setPen(stroke)
        p.setBrush(Qt.NoBrush)
        p.drawEllipse(QPointF(0.42, 0.42), 0.22, 0.22)
        p.drawLine(QPointF(0.59, 0.59), QPointF(0.82, 0.82))
    elif glyph in (ICON_PREV, ICON_NEXT):
        if glyph == ICON_NEXT:
            p.translate(1, 0)
            p.scale(-1, 1)
        p.setPen(Qt.NoPen)
        p.setBrush(color)
        p.drawRect(QRectF(0.2, 0.22, 0.09, 0.56))
        tri((0.78, 0.22), (0.78, 0.78), (0.32, 0.5))
    elif glyph == ICON_SHUFFLE:
        p.setPen(stroke)
        p.drawLine(QPointF(0.15, 0.3), QPointF(0.75, 0.7))
        p.drawLine(QPointF(0.15, 0.7), QPointF(0.75, 0.3))
        arrow_head(QPointF(0.88, 0.78), 33.7)
        arrow_head(QPointF(0.88, 0.22), -33.7)
    elif glyph in (ICON_REPEAT_ALL, ICON_REPEAT_ONE):
        p.setPen(stroke)
        p.setBrush(Qt.NoBrush)
        p.drawArc(QRectF(0.18, 0.18, 0.64, 0.64), 70 * 16, 290 * 16)
        arrow_head(QPointF(0.5, 0.18), 0)
        if glyph == ICON_REPEAT_ONE:
            font = QFont()
            font.setPixelSize(size)  # im Einheitsquadrat skaliert unten
            font.setBold(True)
            p.save()
            p.scale(1 / size, 1 / size)
            font.setPixelSize(int(size * 0.34))
            p.setFont(font)
            p.setPen(color)
            p.drawText(QRectF(0, 0, size, size), Qt.AlignCenter, "1")
            p.restore()
    p.end()
    return pix


_CHECK_PATH: str | None = None


def checkbox_style() -> str:
    """Weißer Haken im roten Kästchen (Qt-Stylesheets brauchen dafür eine Bilddatei).

    Die Datei liegt in einem eigenen, pro Programmstart frisch angelegten Verzeichnis –
    eine vorhandene Datei mit festem Namen wird nie wiederverwendet.
    """
    global _CHECK_PATH
    if _CHECK_PATH is None:
        import tempfile
        from pathlib import Path

        folder = Path(tempfile.mkdtemp(prefix="deskremote-"))
        path = folder / "check.png"
        pix = QPixmap(32, 32)
        pix.fill(Qt.transparent)
        p = QPainter(pix)
        p.setRenderHint(QPainter.Antialiasing)
        p.setPen(QPen(QColor(WHITE), 4.5, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
        p.drawPolyline([QPointF(7, 17), QPointF(13, 23), QPointF(25, 9)])
        p.end()
        pix.save(str(path), "PNG")
        _CHECK_PATH = path.as_posix()
    return f"QCheckBox::indicator:checked {{ background: {RED}; border-color: {RED}; image: url({_CHECK_PATH}); }}"


def app_icon() -> QIcon:
    """Fenster- und Taskleistensymbol."""
    return tray_icon(True)


SPOTIFY_ICON_PX = 13  # passt zur 10-pt-Schrift
_spotify_uris: dict[int, str] = {}


def spotify_icon_pixmap(px: int) -> QPixmap:
    """Spotify-Zeichen einfarbig weiß: Kreis mit drei ausgesparten Bögen (4-fach gezeichnet, scharf auf HiDPI)."""
    s = px * 4
    pix = QPixmap(s, s)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(WHITE))
    p.drawEllipse(QRectF(0, 0, s, s))
    p.setCompositionMode(QPainter.CompositionMode_Clear)  # Bögen durchsichtig, egal welcher Hintergrund
    p.setBrush(Qt.NoBrush)
    for y, half, sag, width in ((0.34, 0.29, 0.07, 0.095), (0.52, 0.245, 0.055, 0.075), (0.68, 0.20, 0.045, 0.06)):
        p.setPen(QPen(QColor(BLACK), width * s, Qt.SolidLine, Qt.RoundCap))
        path = QPainterPath(QPointF((0.5 - half) * s, (y + sag) * s))
        path.quadTo(QPointF(0.5 * s, (y - sag) * s), QPointF((0.5 + half) * s, (y + sag) * s))
        p.drawPath(path)
    p.end()
    return pix


def spotify_icon_uri(px: int = SPOTIFY_ICON_PX) -> str:
    """Icon als data-URI für Rich Text – eigenes Bild, nie eine Adresse von außen."""
    if px not in _spotify_uris:
        data = QByteArray()
        buf = QBuffer(data)
        buf.open(QIODevice.WriteOnly)
        spotify_icon_pixmap(px).save(buf, "PNG")
        _spotify_uris[px] = "data:image/png;base64," + base64.b64encode(bytes(data)).decode("ascii")
    return _spotify_uris[px]


def _draw_speaker(p: QPainter, fg: QColor) -> None:
    """Lautsprecher mit zwei Schallwellen auf 64×64."""
    body = QPainterPath()
    body.moveTo(12, 26)
    body.lineTo(22, 26)
    body.lineTo(34, 15)
    body.lineTo(34, 49)
    body.lineTo(22, 38)
    body.lineTo(12, 38)
    body.closeSubpath()
    p.setPen(Qt.NoPen)
    p.setBrush(fg)
    p.drawPath(body)
    pen = QPen(fg, 4, Qt.SolidLine, Qt.RoundCap)
    p.setPen(pen)
    p.setBrush(Qt.NoBrush)
    p.drawArc(QRectF(30, 22, 14, 20), -50 * 16, 100 * 16)
    p.drawArc(QRectF(30, 14, 24, 36), -50 * 16, 100 * 16)


def tray_icon(online: bool, px: int = 64) -> QIcon:
    """Schlichtes Lautsprecher-Symbol mit Schallwellen; online mit rotem Punkt, offline grau.

    Gezeichnet wird auf 64×64; ``px`` skaliert das (z. B. 1024 für das Mac-App-Symbol).
    """
    size = 64
    pix = QPixmap(px, px)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(px / size, px / size)
    p.setBrush(QColor(BLACK))
    p.setPen(Qt.NoPen)
    p.drawRoundedRect(QRectF(0, 0, size, size), 14, 14)
    _draw_speaker(p, QColor(WHITE if online else OFFLINE_GREY))
    if online:
        p.setPen(Qt.NoPen)
        p.setBrush(QColor(RED))
        p.drawEllipse(QPointF(51, 51), 8, 8)
    p.end()
    return QIcon(pix)


def menubar_icon(online: bool) -> QIcon:
    """Symbol im Infobereich: Windows die Kachel, der Mac ein einfarbiges Vorlagenbild.

    Auf dem Mac: dieselbe Kachel wie unter Windows, gefüllt, der Lautsprecher ausgespart.
    Das System färbt das Bild passend zur hellen oder dunklen Menüleiste ein;
    „Anlage nicht erreichbar“ zeigt dasselbe Symbol halb durchsichtig.
    """
    if sys.platform != "darwin":
        return tray_icon(online)
    size = 64
    pix = QPixmap(size, size)
    pix.fill(Qt.transparent)
    p = QPainter(pix)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(0, 0, 0, 255 if online else 110))
    p.drawRoundedRect(QRectF(0, 0, size, size), 14, 14)
    p.setCompositionMode(QPainter.CompositionMode_Clear)  # Lautsprecher aus der Kachel stanzen
    _draw_speaker(p, QColor(0, 0, 0))
    p.end()
    icon = QIcon(pix)
    icon.setIsMask(True)
    return icon
