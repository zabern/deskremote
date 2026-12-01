#!/bin/bash
# Baut dist/DeskRemote.app und dist/DeskRemote-mac-<arch>.dmg (macOS)
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-.venv-mac/bin/python}"
"$PY" scripts/make_icon.py
# schlank: was nicht gebraucht wird, filtert DeskRemote.spec aus (Kommentar dort)
"$PY" -m PyInstaller --noconfirm --clean --log-level WARN DeskRemote.spec
ARCH="$(uname -m)"
scripts/make_dmg.sh "$ARCH"
du -sh dist/DeskRemote.app "dist/DeskRemote-mac-$ARCH.dmg"
