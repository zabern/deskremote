# DeskRemote für macOS – Design

Stand: 2026-12-01 · Basis: v2.5.0 · Ziel-Version: v2.6.0

## Absicht

DeskRemote läuft bisher nur unter Windows (Tray-App). Entwickelt wird jetzt auf einem Mac,
und die App soll auch für andere Mac-Nutzer als Download im GitHub-Release erscheinen –
mit denselben Funktionen und derselben Gestaltung wie unter Windows, nur als Menüleisten-App.

## Ziele

- DeskRemote läuft unter macOS als Menüleisten-App: Symbol oben rechts, Linksklick öffnet das
  Ausklappfenster (unterhalb der Menüleiste), Rechtsklick/⌃-Klick öffnet das Menü. Kein Dock-Symbol.
- Funktionsgleich mit 2.5.0: Räume, Lautstärke, Teufel-Favoriten, Sendersuche, Musik, Koppeln,
  Einstellungen, Sprache DE/EN, globale Tastenkürzel.
- Globale Tastenkürzel ohne Bedienungshilfen-Freigabe. Standard auf dem Mac: **⌃⌥** statt Strg+Alt
  (⌃⌥↑/↓, **⌃⌥P** für Play/Pause, ⌃⌥1–3, ⌃⌥0). ⌃⌥Leertaste ist auf dem Mac mit „Nächste
  Eingabequelle“ belegt – daher P (Nutzerentscheidung).
- Eine Codebasis, ein Repo. Windows-Verhalten bleibt unverändert.
- GitHub Actions baut bei jedem Versions-Tag `DeskRemote.exe` (Windows) und `DeskRemote.dmg`
  (macOS), lässt vorher die Tests auf beiden Systemen laufen und hängt beides ans Release.
- README erklärt Download, ersten Start (Gatekeeper) und Kürzel für beide Systeme.

## Nicht-Ziele

- Keine Signatur/Notarisierung (kein Apple-Entwicklerkonto). Später nachrüstbar ohne Code-Änderung.
- Kein Mac-App-Store, keine Sandbox.
- Kein Autostart-Schalter (gibt es unter Windows auch nicht; macOS: Anmeldeobjekte von Hand).
- Keine neuen Funktionen außerhalb der Mac-Portierung.

## Anti-Ziele (wäre ein Fehlschlag, auch wenn es „läuft“)

- Windows-Version verhält sich anders als 2.5.0 oder ihre Config wird verändert.
- Mac-Version sendet der Anlage Befehle in anderer Reihenfolge/Taktung als Windows
  (Grundsatz: „Das Handy muss immer gewinnen“; nie Befehle auf unbestätigten Zustand).
- macOS-Systembenachrichtigungen (Gestaltungswunsch: Meldungen nur im Ausklappfenster).
- SVG-Unterstützung schleicht sich über den Mac-Build wieder ein (Sicherheits-Audit run-2, F1).
- Persönliche Daten (Raumnamen, IPs, Bibliothek) landen im öffentlichen Repo.

## Rahmenbedingungen

- PySide6 ≥ 6.7, Python ≥ 3.13, PyInstaller. Neue Abhängigkeiten nur, wenn unvermeidbar.
- Unsignierte App: Nutzer bestätigen beim ersten Öffnen unter *Systemeinstellungen → Datenschutz &
  Sicherheit → „Trotzdem öffnen“*. PyInstaller signiert ad hoc (nötig auf Apple Silicon).
- macOS fragt beim ersten Start nach Zugriff aufs lokale Netzwerk (SSDP-Suche der Anlage).
  Info.plist braucht dafür `NSLocalNetworkUsageDescription`.
- Unterstützt: Apple Silicon und Intel; macOS-Mindestversion = was PySide6 6.7+ verlangt.
- GitHub Actions ist für öffentliche Repos kostenlos.

## Ansätze

**Code – gewählt: gemeinsame Codebasis mit Plattform-Bausteinen.** Die wenigen Windows-Stellen
bekommen eine Mac-Variante, alles andere bleibt. Verworfen: eigene Swift-App (doppelte Pflege,
doppelte Fehler), Fork (Fixes laufen auseinander).

**Tastenkürzel – gewählt: Carbon `RegisterEventHotKey` über ctypes.** Braucht keine
Bedienungshilfen-Freigabe und keine neue Abhängigkeit; funktioniert in Qts Cocoa-Ereignisschleife.
Verworfen: `NSEvent`-Global-Monitor/pynput (verlangen Bedienungshilfen-Freigabe, beobachten alle
Tastendrücke – schlecht für Vertrauen und Sicherheit), PyObjC als Abhängigkeit (unnötig groß).

**Releases – gewählt (Nutzerentscheidung): GitHub Actions baut beides.** Verworfen: lokal auf
zwei Rechnern bauen (zwei Arbeitsgänge, Windows-Brüche bleiben beim Mac-Entwickeln unbemerkt).

**Verteilung – gewählt (Nutzerentscheidung): unsigniert mit Anleitung.** Verworfen vorerst:
Signatur + Notarisierung (99 $/Jahr, Klarname als Entwickler).

## Was sich ändert (Festlegungen)

1. **Speicherorte** (neues kleines Modul für Plattformpfade, genutzt von `config.py`, `log.py`,
   `app.cache_dir`):
   - Windows unverändert: `%APPDATA%\DeskRemote\…`, `%LOCALAPPDATA%\DeskRemote\covers`.
   - macOS: `~/Library/Application Support/DeskRemote/config.json`,
     `~/Library/Logs/DeskRemote/deskremote.log`, `~/Library/Caches/DeskRemote/covers`.
   - Übernahme alter „RaumfeldDesk“-Config nur unter Windows (auf dem Mac gab es nie eine).
2. **Tastenkürzel** (`ui/hotkeys.py` → gemeinsame Logik + Windows- und Mac-Backend):
   - `parse_hotkey`/`dispatch` bleiben gemeinsam; Backend je Plattform.
   - **Achtung Qt-Eigenheit:** Auf macOS steht in `QKeySequence` „Ctrl“ für ⌘ und „Meta“ für ⌃.
     Die Einstellungen speichern per `QKeySequence.PortableText`. Das Mac-Backend muss dieselbe
     Zuordnung verwenden (`ctrl`→⌘, `meta`→⌃, `alt`→⌥, `shift`→⇧), damit Aufnahme im Dialog
     und Registrierung übereinstimmen. Mac-Standard daher `Meta+Alt+…` (= ⌃⌥), Play/Pause `Meta+Alt+P`.
   - Mac-Tastencodes (kVK_*) statt Windows-VKs; `NOREPEAT`-Verhalten nachbilden (Taste gehalten
     → nicht dauerfeuern), sofern Windows das auch nicht tut.
   - Nicht registrierbare Kürzel melden wie bisher.
3. **Menüleiste** (`ui/tray.py`): Auf macOS kein `setContextMenu` (sonst öffnet jeder Klick das
   Menü). Stattdessen: `Trigger` → Ausklappfenster, `Context` → Menü manuell an Mauspos.
   Ausklappfenster unter dem Symbol, oben ausgerichtet (Logik `at_bottom` existiert schon).
   Automatisches Schließen bei Fokusverlust muss auf dem Mac funktionieren (Tool-Fenster einer
   Menüleisten-App bekommen ggf. erst nach expliziter App-Aktivierung den Fokus).
4. **Kein Dock-Symbol:** `LSUIElement = true` in der Info.plist des Bundles.
5. **Sprache beim ersten Start** (`i18n.system_language`): auf macOS die bevorzugte Systemsprache
   (`QLocale.system()` bzw. `uiLanguages()`), nicht `locale.getlocale()` (liefert in .app oft leer).
6. **Neustart** (`App.restart`): im Bundle `sys.executable` aus `Contents/MacOS` mit `--restart`
   starten; prüfen, dass kein zweites Menüleisten-Symbol entsteht.
7. **Icon:** `scripts/make_icon.py` erzeugt zusätzlich `assets/icon.icns` (App-Symbol im Finder,
   farbig wie unter Windows). **Menüleisten-Symbol auf dem Mac (Nutzerentscheidung): einfarbiges
   Template-Bild** (`QIcon.setIsMask(True)`), passt sich heller/dunkler Menüleiste an. Kein roter
   Punkt; „Anlage nicht erreichbar“ = dasselbe Symbol halb durchsichtig. Windows-Kachel unverändert.
8. **Build:** `DeskRemote.spec` wird plattformabhängig: Windows wie bisher (onefile-exe, DROP-Liste);
   macOS `BUNDLE` (onedir → `DeskRemote.app`) mit eigener DROP-Liste (u. a. `libqsvg.dylib`,
   `QtSvg`, QML/Quick/PDF/Network/Translations), Info.plist (`LSUIElement`,
   `NSLocalNetworkUsageDescription`, `CFBundleShortVersionString` aus `__version__`), Icon `.icns`.
   Lokales Skript `build.sh` als Gegenstück zu `build.ps1`. Ergebnis als `DeskRemote.dmg`
   (`hdiutil`, mit Verknüpfung zu „Programme“).
9. **CI** (`.github/workflows/`): bei Push/PR Tests auf `windows-latest` und `macos-latest`
   (Qt offscreen). Bei Tag `v*`: Builds auf Windows und macOS, SHA-256 berechnen, Release als
   Entwurf anlegen mit beiden Dateien; Veröffentlichen erst nach Probestart von Hand.
10. **Schrift und Symbole (Entscheidung Umsetzer):** `theme.py` nutzt „Segoe UI“ und Symbole aus
    „Segoe Fluent Icons“/„MDL2 Assets“ (Private-Use-Zeichen) – auf dem Mac nicht vorhanden.
    Auf dem Mac: Systemschrift in optisch gleicher Größe; Symbole (Play, Pause, Power, Suche,
    Vor/Zurück, Shuffle, Repeat) mit QPainter selbst gezeichnet, weiß/rot wie bisher. Windows
    behält Segoe unverändert. Gemeint ist „gleicher Look“, nicht pixelgleich.
11. **Geräte-Suche** (`raumfeld/discovery._local_ipv4`): `getaddrinfo(gethostname())` liefert auf
    macOS oft nur 127.0.0.1 oder hängt an mDNS. Mac-Zweig, der die eigene LAN-Adresse zuverlässig
    ermittelt (z. B. Schnittstellen auflisten oder UDP-connect-Trick); Windows unverändert.
12. **README/Doku:** beide Systeme; Mac-Abschnitt mit Gatekeeper-Schritt, Netzwerk-Freigabe,
    ⌃⌥-Kürzeln, Speicherorten; `pyproject.toml`-Beschreibung ohne „Windows“.
13. **Tests:** bestehende Tests laufen auf beiden Systemen grün (Windows-spezifische nur unter
    Windows, per `skipif`). Neue Tests: Mac-Tastenzuordnung (inkl. Ctrl/Meta-Tausch), Pfade je
    Plattform, Tray-Klickverhalten je Plattform.

## Prüfung

- Am Mac im Heimnetz: Anlage wird gefunden, alle Funktionen aus der 2.5-Abnahme einmal durch
  (Raum an/aus, Lautstärke, Favorit spielen/anlegen/entfernen/sortieren, Sender suchen, Album
  spielen, Koppeln, Spotify-Anzeige, Kürzel, Sprache, Neustart, Beenden ohne Restprozess).
- Mit dem fertigen `.dmg` aus CI: Gatekeeper-Ablauf wie in der README beschrieben, Netzwerk-Abfrage.
- Windows-`.exe` aus CI: Probestart am Windows-PC, Kürzel und Config unverändert.

## Dem Umsetzer überlassen

- Genaue Modulaufteilung der Plattform-Bausteine, Namen.
- Universal2-Build vs. zwei getrennte Mac-Builds (arm64/x86_64) – je nachdem, was in CI zuverlässig
  geht; Hauptsache, beide Mac-Typen sind abgedeckt und die README sagt, welche Datei.
- Feinheiten der DMG-Gestaltung.
