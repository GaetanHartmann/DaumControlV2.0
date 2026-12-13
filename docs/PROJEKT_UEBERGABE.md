# Fitness-Cockpit – Projektgedächtnis und Übergabe

**Stand: 13.12.2026.** Diese Datei fasst die jüngsten Entscheidungen und den
Arbeitsstand für eine neue Sitzung oder einen anderen Rechner zusammen. Sie ist
ein Einstieg; bei Widersprüchen zählen der aktuelle Code, Git-Status und der
tatsächlich geprüfte Gerätezustand. Keine Kennwörter, privaten Schlüssel oder
Trainingsdatenbanken in Git ablegen.

## Projekt und Ziel

Ein bestehendes, lokal betriebenes Fitness-Cockpit verbindet ein Daum Premium
8i und einen optionalen BLE-Pulsgurt. Es soll auf dem Pi-Touchscreen sowie im
Browser auf PC, Tablet und Smartphone benutzbar bleiben. Trainingskatalog,
zuverlässiges Training mit manueller Wattsteuerung und Datenqualität haben
Vorrang; KI-Coach und reale virtuelle Strecken ergänzen die Anwendung.

Die ursprünglichen Anforderungen liegen beim Nutzer unter
`Fitness_Cockpit_Codex_Anforderungen.md` im Downloads-Ordner. Dieser persönliche
Pfad ist nicht Teil des Git-Repositories. Die vorhandene Architektur und
Dokumentation sind maßgeblich; keine zweite parallele Trainingsanwendung bauen.

## Bestehendes System

- Vue-/Vite-Frontend in `bike/frontend`, FastAPI-Backend in `bike/backend`,
  SQLite für Profile und abgeschlossene Fahrten. Das Backend besitzt als
  **einzelner Worker** Geräteverbindung und Trainingszustand; der Browser
  empfängt Livewerte über `/ws`.
- Aktuelle Installation: Raspberry Pi 3 B+, App `~/daum-studio`, Benutzer-Dienst
  `daum-studio.service`, im Heimnetz normalerweise `http://ghapi3.local:8000`.
  Ein Pi 5 mit 8 GB RAM ist **bestellt, aber noch nicht eingerichtet**. Bei der
  späteren Migration Datenbank konsistent sichern, Display, Netz und Dienste
  getrennt prüfen; vorhandenen Pi bis zur bestätigten Übernahme erhalten.
- Das Gerät ist für ein vertrauenswürdiges Heimnetz vorgesehen; die App hat keine
  Benutzeranmeldung. Die Datenbank und SSH-Zugangsdaten gehören nicht ins Repo.
- Der Nutzer bevorzugt nach erfolgreichen Prüfungen ein direktes Update des
  laufenden Pi. Zuvor Zustand prüfen: kein laufendes Training, keine freigegebene
  Zwift-Steuerung, kein ausstehendes Speichern; die vorhandenen Installer-Gates
  und das Sicherungs-/Rollbackverfahren verwenden. Kein reales Training oder
  Hardware-Wattbefehl als impliziten Test auslösen.

## Umgesetzter Stand

- Cockpit, Zeitachse, Trainingshistorie und Trainingskatalog mit echten
  Profilvorschauen. „Training auswählen“ im Cockpit führt in die Übersicht;
  „Training vorbereiten“ übernimmt ein Profil ohne Start. Freies Training ist
  weiterhin wählbar. Favoriten sind je Benutzer gespeichert und filterbar.
- Pause, Stopp, Sollwertslider, ±10 W und Rückkehr zum aktuellen Trainingsplan
  sind vorhanden. **Besondere bestehende Semantik:** Bei laufenden Watt-Stufen-
  plänen verschiebt der manuelle Eingriff aktuell das gesamte Profil um einen
  bleibenden Wattversatz; im freien bzw. Pulsmodus ist der manuelle Wert
  absolut. Das weicht von der im ursprünglichen Auftragsdokument beschriebenen
  absoluten Override-Semantik für alle Profile ab und darf nicht stillschweigend
  als identisch dargestellt werden.
- Pulsgurt-Status ist über Cockpit, Verbindungsseite und Vollbild vereinheitlicht.
  Ein Button sucht/verbindet auch während des Trainings; bei mehreren Sensoren
  ist eine Auswahl nötig. Suche blockiert Pause/Stopp nicht. Verbindung und
  frisches Pulssignal sind getrennt. Reale Abnahme mit angelegtem Gurt steht aus.
- Die zusätzliche Vorlage **„Berg & Tal 45 · Gipfel und Abfahrt“** hat
  Anstieg, Kuppe, 25-W-Abfahrtsabschnitte, Ebene und Hügel. Wattwerte sind
  Beispielwerte und über eine Kopie anpassbar. Die Steigungen sind virtuell.
  Die Radansicht animiert das Treten anhand frischer Kadenz und Räder/Straße
  anhand verfügbarer Geschwindigkeit; Demo und ungeprüfte Geschwindigkeit werden
  gekennzeichnet. Die Körperhaltung wird nicht gemessen.
- KI-Coach und lokaler Fallback sind vorhanden; keine automatische Übertragung
  an externe KI-Dienste und keine direkten Gerätebefehle durch KI. Zwei reale,
  offline nutzbare OSM-Rundstrecken mit Höhenprofil sind vorbereitet. Eine
  interaktive 3D-Fahrt ist noch **nicht** implementiert.
- Die App versucht den Daum im Hintergrund automatisch zu verbinden und nach
  einem Verbindungsverlust wieder zu erreichen. Ein Training wird dadurch nicht
  automatisch gestartet oder fortgesetzt. Die reguläre Oberfläche bietet keinen
  Demo-Modus mehr. Die Wattanzeige am Zeitmarker zeigt unverifizierte Daum-Werte
  als Gerätemeldung und auch in der kompakten Zeitachse.
- „Funktional“ bietet einen browserlokalen Intervall-Timer mit einstellbaren
  Aufwärm-, Übungs-, Pausen- und Cool-down-Zeiten, Runden, Signaltönen und
  optionalen bearbeitbaren Übungsvorschlägen. Voreinstellung: fünf Minuten
  Aufwärmen, zehnmal 90 Sekunden Übung und 30 Sekunden Pause und fünf Minuten
  Cool-down. Einstellungen bleiben im jeweiligen Browser erhalten; der laufende
  Timer wird beim Neuladen nicht fortgesetzt. Ob Ton und Wachhalten des Displays
  am Pi zuverlässig funktionieren, ist noch am Gerät zu prüfen.
- Der KI-Coach kann eine ausgewählte abgeschlossene reale Radeinheit nach
  ausdrücklicher Einwilligung extern auswerten. Der externe API-Zugang ist auf
  dem Pi aktuell nicht konfiguriert; der lokale Vorschlagsdienst benötigt keinen
  Schlüssel. Unverifizierte Wattwerte werden nicht als Messleistung übertragen.

## Hardwaregrenzen und Sicherheit

- Die App verwendet derzeit konservative Sollwertgrenzen von 25–400 W; zusätzlich
  gelten Benutzergrenzen. Die Daum-Sollwertsteuerung und Protokollantworten
  wurden mit Mock und einem begrenzten echten 25/35/25-W-Echo-Test überprüft.
  Dies ist kein Nachweis einer unabhängig gemessenen Tretleistung.
- Der Daum-X70-Wattwert folgte auch bei Stillstand dem Sollwert. Er wird daher
  nicht als verifizierte Istleistung ausgegeben oder für Arbeit/physikalische
  Simulation verwendet. Die gemeldete Geschwindigkeitseinheit ist am fahrenden
  Gerät noch nicht abgeglichen. Quelle, Verfügbarkeit und Frische erhalten;
  niemals Soll- und Istwerte gleichsetzen oder fehlende Werte erfinden.
- 25 W in einer Abfahrt sind eine geringe Last, kein nachgewiesener Freilauf
  und keine Schwerkraftsimulation. Nicht behaupten, dass das Daum-Gerät eine
  echte Abfahrt oder einen motorisierten Auslauf unterstützt.
- Keine automatische Wiederaufnahme eines Trainings nach Reload, Reconnect oder
  Gerätefehler. Bei einem Verbindungsverlust kann die App die Ausführung eines
  Gerätebefehls nicht garantieren; das physische Cockpit bleibt maßgeblich.
- Unter „Verbindungen“ kann man bei gestoppter Fahrt die Daum-Taste Start/Enter
  ausdrücklich fernbedienen. Die App erkennt den Bildschirminhalt nicht; ob sich
  die Gesundheitsmeldung damit schließen lässt und vorher eine Verbindung möglich
  ist, muss am Gerät geprüft werden. Keine automatische Bestätigung auslösen.
- Die Daum-Abschaltautomatik wurde auf Wunsch für die dauerhafte Verbindungssuche
  deaktiviert. Wenn sie später aktiviert wird, kann sie den Pi nach fünf Minuten
  ohne Daum-LAN auch während eines browserlokalen Funktionaltimers abschalten.

## Idee für die nächste 3D-Phase

Der Nutzer bestätigte als Vorbild das Video
[„I Built My Own Zwift — For Free“](https://www.youtube.com/watch?v=oFMZylwasD0)
von Bluefever Software: Python/FastAPI, Godot, Blender-GIS und reale GPS-Routen.
Unreal wurde wegen seines großen Ressourcenbedarfs hinterfragt. Der Nutzer
möchte wissen, was **direkt auf dem bestellten Pi 5** möglich ist; einen PC oder
ein Tablet als Renderer zusätzlich offenhalten.

Vorschlag für später: kleine, optisch nachvollziehbare Szene aus der vorhandenen
Grafrath-/Ampermoos-Runde erstellen; zuerst Pi-5-Grafikbeschleunigung, Framerate,
Speicher und Reaktionsfähigkeit während sicherer Demo prüfen. Godot als
Referenzansatz und eine leichte Three.js-Browseransicht vergleichen, ohne
Unreal oder eine externe Grafikengine vorauszusetzen. Der Pi bleibt Besitzer
des Geräts. Darstellung erhält Telemetrie lesend; 3D darf keine selbstständigen
Wattbefehle senden oder manuelle Eingaben übersteuern. Echte Position und
Geschwindigkeit erst aus geeigneten, geprüften Quellen ableiten; ein expliziter
Demomodus darf simulieren und muss dies sichtbar sagen. Datenrechte und
OpenStreetMap-Namensnennung beachten.

## Letzte Prüfungen und Deployment

Am 13.12.2026 wurde das Paket mit automatischer Daum-Verbindung, Zeitmarker-
Wattanzeige, manueller Start/Enter-Fernbedienung, KI-Fahrtauswertung und
Funktionaltimer auf dem Pi installiert. Das Rücknahmeverzeichnis ist
`/home/gha/daum-studio/backups/before-cockpit-20261213-094837-215210`.
Die Pi-Stage-Prüfung bestand mit 239 Tests und einem übersprungenen Test. Die
zuvor vorhandenen 2 Benutzer, 23 Pläne und 9 Fahrten blieben erhalten. Der Daum
war nach dem Update verbunden; ein Training lief nicht. Die Abschaltautomatik
wurde für die gewünschte dauerhafte Verbindungssuche deaktiviert. Die externe
KI-API war nicht konfiguriert. Eine praktische Abnahme der Tonausgabe, des
Bildschirm-Wachhaltens und der Start/Enter-Taste am Daum steht noch aus.

Anschließend wurde nur das Frontend um eine browserlokale Lautstärkeregelung
für Timersignale ergänzt; der Daum blieb verbunden und das Backend lief weiter.
Der Ton kommt vom Gerät, auf dem der Timer gestartet wurde. Die vorherige
Startseite liegt unter `~/daum-studio/backups/before-frontend-20261213-095612-872460`.
Offene Browser-Tabs müssen zum Laden des neuen Frontends aktualisiert werden;
dabei wird ein dort laufender Funktionaltimer zurückgesetzt.

Am 03.12.2026 wurde zuvor das Bergfahrt-/Animationspaket mit SHA-256
`6a72f0458b6f53974d64494980a9a9ef94fe968f49fecc8ff1aabe555ea7fb6d`
auf dem Pi installiert. Das vorhandene Rücknahmeverzeichnis ist
`~/daum-studio/backups/before-cockpit-20261203-144520-459312`. Dabei wurden
vorhandene Daten erhalten und die neue Vorlage additiv angelegt. Lokale Tests:
218 bestanden; Pi-Stage: 215 bestanden und ein optionaler Test übersprungen.
Animation mit synthetischen Telemetriedaten und installierter Katalog wurden
im Browser geprüft. Kein realer Abfahrts-/Freilauftest.

Für spätere Änderungen die Tests entsprechend dem tatsächlichen Diff erneut
ausführen; historische Testergebnisse belegen keinen neuen Stand. Der konkrete
Deploymentablauf und frühere Installationen stehen in
[cockpit-deployment.md](change-requests/cockpit-deployment.md).

## Weiterführende Dateien

- [Bedienung](USER_GUIDE.md), [Installation](INSTALLATION.md),
  [Architektur](ARCHITECTURE.md) und [Testanleitung](TESTING.md).
- [Bergfahrt und 3D-Konzept](research/bergfahrt-und-streckensimulation.md),
  [OSM-Strecken und Datenrechte](research/route-data-2026-11-09.md).
- [P0/P1-Umsetzung und Grenzen](change-requests/p0-p1-implementation-2026-11-09.md).
- Arbeitsbranch zuletzt `feat/fitness-cockpit`; vor jeder Änderung
  `git status` und den Remote-Stand prüfen. Historische Screenshots, Datenbanken,
  `frontend/dist` und virtuelle Umgebungen sind nicht in Git enthalten.
