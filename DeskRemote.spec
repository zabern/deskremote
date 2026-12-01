# -*- mode: python ; coding: utf-8 -*-
# Build-Datei für dist\DeskRemote.exe (Windows, build.ps1) und dist/DeskRemote.app (macOS, build.sh).
#
# Schlank: DeskRemote nutzt nur QtCore, QtGui, QtWidgets.
# Bewusst OHNE SVG: SVG-Bilder können fremde Dateien nachladen, auch \\host\… per SMB → NTLM-Leak
# (Sicherheits-Audit run-2, F1). Der Code lehnt SVG ab (covers.decode_image); hier zusätzlich das Plugin.
# PyInstaller packt sonst große Teile von Qt mit ein (Software-OpenGL, QML/Quick, PDF,
# Übersetzungen, Qt-Netzwerk samt eigener OpenSSL) – die werden hier ausgefiltert.
# Fehlt nach einer PySide6-Aktualisierung etwas, merkt man es beim Start bzw. an fehlenden Bildern.
import sys

sys.path.insert(0, "src")
from deskremote import __version__  # noqa: E402

MAC = sys.platform == "darwin"

QT_MODULES_UNUSED = [
    "PySide6.QtNetwork", "PySide6.QtQml", "PySide6.QtQuick", "PySide6.QtOpenGL", "PySide6.QtPdf",
    "PySide6.QtVirtualKeyboard", "PySide6.QtSvg",
]

# Ziel-Dateinamen (klein geschrieben, Teilstring), die nicht in die exe sollen
DROP = [
    "opengl32sw.dll",
    "qt6opengl.dll", "qt6network.dll", "qt6pdf.dll", "qt6virtualkeyboard.dll",
    "qt6qml", "qt6quick", "qt6svg.dll",
    "pyside6\\plugins\\imageformats\\qsvg.dll", "pyside6\\plugins\\iconengines\\qsvgicon.dll",
    "pyside6\\translations\\",
    "pyside6\\plugins\\tls\\", "pyside6\\plugins\\networkinformation\\",
    "pyside6\\plugins\\platforminputcontexts\\", "pyside6\\plugins\\generic\\",
    "pyside6\\plugins\\platforms\\qdirect2d.dll", "pyside6\\plugins\\platforms\\qminimal.dll",
    "pyside6\\plugins\\platforms\\qoffscreen.dll",
    "pyside6\\plugins\\imageformats\\qpdf.dll", "pyside6\\plugins\\imageformats\\qtiff.dll",
    "pyside6\\plugins\\imageformats\\qicns.dll", "pyside6\\plugins\\imageformats\\qtga.dll",
    "pyside6\\plugins\\imageformats\\qwbmp.dll",
    "pyside6\\libcrypto-3.dll", "pyside6\\libssl-3.dll",  # Qts OpenSSL; Python bringt eigene (-x64) mit
    "pyside6\\qtnetwork.pyd",
]

# dasselbe für den Mac: Qt liegt dort als Frameworks und lib*.dylib-Plugins
DROP_MAC = [
    "qtsvg", "libqsvg", "libqsvgicon", "qtqml", "qtquick", "qtpdf", "qtnetwork", "qtopengl",
    "qtvirtualkeyboard",  # QtDBus nicht: QtGui hängt auf dem Mac davon ab
    "/translations/", "/plugins/tls/", "/plugins/networkinformation/", "/plugins/platforminputcontexts/",
    "/plugins/generic/",
    "libqpdf", "libqtiff", "libqtga", "libqwbmp", "libqicns", "libqmacheif", "libqmacjp2",
    "platforms/libqminimal", "platforms/libqoffscreen",
]


def keep(entry):
    name = entry[0].replace("/", "\\").lower()
    return not any(d in name for d in DROP)


def keep_mac(entry):
    name = entry[0].replace("\\", "/").lower()
    return not any(d in name for d in DROP_MAC)


a = Analysis(
    ['src/deskremote/__main__.py'],
    pathex=['src'],
    binaries=[],
    datas=[],
    hiddenimports=[],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=QT_MODULES_UNUSED,
    noarchive=False,
    optimize=0,
)
a.binaries = [b for b in a.binaries if (keep_mac(b) if MAC else keep(b))]
a.datas = [d for d in a.datas if (keep_mac(d) if MAC else keep(d))]
pyz = PYZ(a.pure)

if not MAC:
    exe = EXE(
        pyz,
        a.scripts,
        a.binaries,
        a.datas,
        [],
        name='DeskRemote',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        upx_exclude=[],
        runtime_tmpdir=None,
        console=False,
        disable_windowed_traceback=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,
        entitlements_file=None,
        icon=['assets/icon.ico'],
    )
else:
    exe = EXE(
        pyz,
        a.scripts,
        [],
        exclude_binaries=True,
        name='DeskRemote',
        debug=False,
        bootloader_ignore_signals=False,
        strip=False,
        upx=False,
        console=False,
        argv_emulation=False,
        target_arch=None,
        codesign_identity=None,  # unsigniert; PyInstaller signiert ad hoc (Apple Silicon braucht das)
        entitlements_file=None,
    )
    coll = COLLECT(exe, a.binaries, a.datas, strip=False, upx=False, name='DeskRemote')
    app = BUNDLE(
        coll,
        name='DeskRemote.app',
        icon='assets/icon.icns',
        bundle_identifier='io.github.zabern.deskremote',
        version=__version__,
        info_plist={
            'CFBundleName': 'DeskRemote',
            'CFBundleDisplayName': 'DeskRemote',
            'CFBundleShortVersionString': __version__,
            'CFBundleVersion': __version__,
            'LSUIElement': True,  # nur Menüleiste, kein Dock-Symbol
            'NSHighResolutionCapable': True,
            'NSAppSleepDisabled': True,  # App Nap bremst sonst Kürzel und Abfragen im Hintergrund
            'NSLocalNetworkUsageDescription': 'DeskRemote sucht die Teufel-Anlage im Heimnetz.',
            'LSMinimumSystemVersion': '13.0',
        },
    )
