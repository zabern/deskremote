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
# hdiutil hängt auf GitHub-Rechnern gelegentlich („Resource busy“) – dann kurz warten, neu versuchen
for attempt in 1 2 3; do
  rm -f "$OUT"
  if hdiutil create -volname DeskRemote -srcfolder "$STAGE" -format UDZO "$OUT"; then
    echo "$OUT"
    exit 0
  fi
  echo "hdiutil fehlgeschlagen (Versuch $attempt von 3)" >&2
  sleep $((attempt * 10))
done
exit 1
