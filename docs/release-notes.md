Inoffizielle Fernbedienung für Teufel Raumfeld – jetzt für Windows **und macOS**, fertig zum Herunterladen.

## Neu in 2.6.1

- **Pause auch beim Künstler und Album:** Läuft im Ziel-Raum Musik, die über ▶ beim Künstler oder Album gestartet wurde, zeigt der Knopf Pause. Ein Klick pausiert bzw. spielt weiter, statt neu (beim Künstler: zufällig) zu starten.
- **★ entfernt wieder:** In der Musik-Ansicht entfernt ein Klick auf ★ den Teufel-Favoriten nach einer Rückfrage – auch in der Teufel-App.

## Neu in 2.6.0

- **DeskRemote für den Mac:** dieselben Funktionen wie unter Windows, als Menüleisten-App (Symbol oben rechts, kein Dock-Symbol). Für Macs mit Apple-Chip und mit Intel-Prozessor.
- **Mac-Tastenkürzel:** ⌃⌥↑/↓ Lautstärke, ⌃⌥P Play/Pause, ⌃⌥1–3 Favoriten, ⌃⌥0 Standby – ohne Bedienungshilfen-Freigabe, in den Einstellungen änderbar.
- Unter Windows ändert sich nichts.

## Installieren – Windows

1. **`DeskRemote.exe`** unten bei „Assets“ herunterladen und an einen festen Ort legen (z. B. `Dokumente\DeskRemote`). Beim Update die alte exe ersetzen (vorher DeskRemote über Rechtsklick → Beenden schließen).
2. Doppelklicken. Das Symbol erscheint unten rechts im Infobereich der Taskleiste (ggf. unter „ausgeblendete Symbole“).
3. **Windows-Warnung beim ersten Start:** Die exe ist nicht digital signiert, daher zeigt SmartScreen „Der Computer wurde durch Windows geschützt“. Über **„Weitere Informationen“ → „Trotzdem ausführen“** startet das Programm; danach kommt die Warnung nicht mehr.

## Installieren – macOS

1. Passende Datei unten bei „Assets“ herunterladen: **`DeskRemote-mac-AppleSilicon.dmg`** für Macs mit M-Chip, **`DeskRemote-mac-Intel.dmg`** für Macs mit Intel-Prozessor (Apple-Menü → „Über diesen Mac“ → „Chip“ bzw. „Prozessor“).
2. Die `.dmg` öffnen und **DeskRemote** auf „Programme“ ziehen.
3. **Mac-Warnung beim ersten Start:** DeskRemote ist nicht von Apple beglaubigt, daher meldet macOS, die App könne nicht überprüft werden. **„Fertig“** klicken, dann **Systemeinstellungen → Datenschutz & Sicherheit** → ganz unten bei DeskRemote **„Trotzdem öffnen“**. Nur einmal nötig.
4. Die Frage nach dem **lokalen Netzwerk erlauben** – sonst findet DeskRemote die Anlage nicht.
5. Autostart (optional): Systemeinstellungen → Allgemein → Anmeldeobjekte → „+“ → DeskRemote.

Voraussetzung: Windows 10/11 oder macOS 13 (Ventura) und neuer, dazu eine Teufel-Raumfeld-Anlage im selben Heimnetz. Keine Installation von Python nötig. Wer lieber selbst baut: Anleitung in der README.

## Was drin ist

- Räume und Gruppen: Lautstärke, Play/Pause, Standby, Koppeln
- Favoriten: dieselbe Liste wie in der Teufel-App – Sender, Alben, Titel und Künstler; sortieren, löschen, per Tastenkürzel
- Sendersuche über TuneIn (über die Raumfeld-Anlage)
- Musik vom NAS: Künstler, Alben, Ordner, Suche, Cover, Zufall/Wiederholen
- Spotify-Anzeige (Icon, im Mehrraum-Modus mit Titel und Interpret)
- Oberfläche auf Deutsch oder Englisch

Einstellungen liegen unter Windows in `%APPDATA%\DeskRemote`, auf dem Mac in `~/Library/Application Support/DeskRemote`.

## Prüfsummen

Die SHA-256-Prüfsummen aller Dateien stehen in `SHA256SUMS.txt` bei den Assets.
