"""Erzeugt assets/icon.ico (Windows) bzw. assets/icon.icns (macOS) aus dem gezeichneten Symbol."""

import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtGui import QGuiApplication

from deskremote.ui.theme import tray_icon

app = QGuiApplication(sys.argv)
assets = Path(__file__).resolve().parent.parent / "assets"
icon = tray_icon(True)

if sys.platform == "darwin":
    out = assets / "icon.icns"
    with tempfile.TemporaryDirectory() as tmp:
        iconset = Path(tmp) / "icon.iconset"
        iconset.mkdir()
        for px in (16, 32, 128, 256, 512):
            tray_icon(True, px).pixmap(px, px).save(str(iconset / f"icon_{px}x{px}.png"), "PNG")
            tray_icon(True, px * 2).pixmap(px * 2, px * 2).save(str(iconset / f"icon_{px}x{px}@2x.png"), "PNG")
        subprocess.run(["iconutil", "-c", "icns", str(iconset), "-o", str(out)], check=True)
else:
    out = assets / "icon.ico"
    icon.pixmap(256, 256).save(str(out), "ICO")
print(out)
