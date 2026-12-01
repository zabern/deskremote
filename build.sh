#!/bin/bash
# Baut dist/DeskRemote.app und dist/DeskRemote-mac-AppleSilicon.dmg bzw. -Intel.dmg (macOS)
set -euo pipefail
cd "$(dirname "$0")"
PY="${PYTHON:-.venv-mac/bin/python}"
"$PY" scripts/make_icon.py
# schlank: was nicht gebraucht wird, filtert DeskRemote.spec aus (Kommentar dort)
"$PY" -m PyInstaller --noconfirm --clean --log-level WARN DeskRemote.spec
# Dateiname für Menschen: Apple Silicon oder Intel (statt arm64/x86_64)
if [ -z "${DMG_LABEL:-}" ]; then
  if [ "$(uname -m)" = "arm64" ]; then DMG_LABEL=AppleSilicon; else DMG_LABEL=Intel; fi
fi
bash scripts/make_dmg.sh "$DMG_LABEL"
du -sh dist/DeskRemote.app "dist/DeskRemote-mac-$DMG_LABEL.dmg"
