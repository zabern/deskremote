#!/bin/bash
# Packt dist/DeskRemote.app in dist/DeskRemote-mac-<arch>.dmg (mit Verknüpfung zu „Programme“)
set -euo pipefail
cd "$(dirname "$0")/.."
ARCH="${1:?Architektur angeben, z. B. arm64 oder x86_64}"
STAGE="$(mktemp -d)"
trap 'rm -rf "$STAGE"' EXIT
cp -R dist/DeskRemote.app "$STAGE/"
ln -s /Applications "$STAGE/Applications"
OUT="dist/DeskRemote-mac-$ARCH.dmg"
rm -f "$OUT"
hdiutil create -quiet -volname DeskRemote -srcfolder "$STAGE" -format UDZO "$OUT"
echo "$OUT"
