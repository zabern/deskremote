#!/bin/bash
# Packt dist/DeskRemote.app in dist/DeskRemote-mac-<Bezeichnung>.dmg (mit Verknüpfung zu „Programme“)
set -euo pipefail
cd "$(dirname "$0")/.."
LABEL="${1:?Bezeichnung angeben, z. B. AppleSilicon oder Intel}"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
cp -R dist/DeskRemote.app "$STAGE/"
ln -s /Applications "$STAGE/Applications"
OUT="dist/DeskRemote-mac-$LABEL.dmg"
rm -f "$OUT"
hdiutil create -quiet -volname DeskRemote -srcfolder "$STAGE" -format UDZO "$OUT"
echo "$OUT"
