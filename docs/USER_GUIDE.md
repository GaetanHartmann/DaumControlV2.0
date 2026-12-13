# Bedienung

## Erste Fahrt

1. App im Browser öffnen und oben den Benutzer wählen oder unter „Profile“ anlegen.
2. Den Daum einschalten. Die App versucht im Hintergrund, die Verbindung herzustellen und nach einem Verbindungsverlust wieder aufzubauen.
3. Für einen Trainingsplan im Cockpit „Training auswählen“ wählen und in der Übersicht „Training vorbereiten“ drücken. Das öffnet den Plan im Cockpit, ohne ihn zu starten. „Freies Training“ ist weiterhin direkt im Cockpit auswählbar. Watttraining benötigt weder FTP noch Pulsgurt.
4. Watt-Intensität und gegebenenfalls Leistungsanpassung im Profil einstellen.
5. „Training starten“ anklicken. Die App prüft das gewählte Profil und die aktuellen Grenzen automatisch und startet bei gültigen Angaben direkt. Zusätzliche Prüf- oder Bestätigungsdialoge entfallen; ein Hindernis wird als Meldung angezeigt.

Ohne FTP verwenden relative Vorlagen die ausdrücklich gekennzeichnete Beispielbasis **150 W**. Das ist keine gemessene persönliche FTP. Eine hinterlegte lockere Ausgangsleistung wird bei Grundlagenplänen berücksichtigt. Eigene absolute Wattpläne lassen sich über „Wattwerte bearbeiten“ speichern.

Unter „Verbindungen“ kann „Start/Enter am Daum drücken“ eine sichtbare Meldung am Gerät bestätigen. Die App kann den Daum-Bildschirm nicht auslesen; die Taste ist zugleich die Starttaste. Deshalb nur drücken, wenn die gewünschte Meldung tatsächlich angezeigt wird. Eine Prüfung am echten Gerät steht noch aus.

In der Trainingsübersicht lassen sich einzelne Profile als Favoriten markieren und über „Nur Favoriten“ wiederfinden. Die Auswahl wird für den aktiven Benutzer gespeichert und bleibt nach dem Neuladen erhalten.

## Watt oder Puls

„Wattgeführt“ folgt den angezeigten Wattstufen. Während eines laufenden Stufenplans verschieben Schieberegler und ±10-W-Tasten die gesamte Wattkurve nach oben oder unten, ohne die Fahrt zurückzusetzen. Der Versatz bleibt beim Stufenwechsel erhalten. „Zurück zum Trainingsplan“ entfernt ihn und übernimmt den für die aktuelle Position gültigen Planwert. Geräte- und Nutzergrenzen begrenzen jede Stufe.

„Pulsgeführt“ benötigt persönliche HFmax, Pulsgrenze und ein frisches Signal vom verbundenen BLE-Pulssensor. Die Regelung reagiert auf den Puls und kann daher von der geplanten Wattkurve abweichen. „Ohne Pulsgurt starten · Watttraining“ wechselt bewusst in den Wattmodus. Fehlende FTP ist auch dabei kein Startblocker.

## Funktionales Training

Unter „Funktional“ einen Timer mit Aufwärmen und Cool-down in Minuten sowie Übungszeit und Pause in Sekunden einstellen. Dazu die Anzahl der Runden wählen. „Pause auch nach der letzten Übung“ legt fest, ob vor dem Cool-down noch eine Pause folgt. Die Voreinstellung mit 5 Minuten Aufwärmen, 10 Runden à 90 Sekunden Übung und 30 Sekunden Pause sowie 5 Minuten Cool-down ergibt 30 Minuten.

Mit „Übungen vorschlagen“ erscheint eine Liste, die sich zeilenweise bearbeiten lässt. Ohne diese Auswahl läuft der Timer ohne Übungsvorgaben. „Timer starten“, „Pausieren“, „Fortsetzen“ und „Zurücksetzen“ steuern den Ablauf. Die Anzeige nennt Abschnitt, Runde und Restzeit. „Signaltöne“ lässt sich ein- und ausschalten; mit „Ton testen“ kann die Audioausgabe vor dem Training geprüft werden. Der Regler „Signallautstärke“ verändert die Lautstärke der Timertöne auf diesem Browsergerät; die Gerätelautstärke wird separat eingestellt.

Die Einstellungen bleiben im jeweiligen Browser gespeichert. Der Ton wird auf dem Gerät ausgegeben, auf dem der Timer gestartet wurde – etwa auf dem Handy, wenn die Seite dort geöffnet ist. Bei Bedarf Gerätelautstärke und Lautlos-Modus prüfen. Beim Wechsel zu einer anderen App-Ansicht läuft der Timer weiter, nach einem Neuladen der Seite oder auf einem anderen Gerät wird eine laufende Einheit nicht fortgesetzt. Den Browser während des Trainings geöffnet lassen: Bei gesperrtem Bildschirm oder im Hintergrund können Töne eingeschränkt oder verspätet sein. Die App versucht, den Bildschirm während des Timers wachzuhalten; ob dies am konkreten Display gelingt, hängt vom Browser und den Geräteeinstellungen ab. Eine eingeschaltete Daum-Abschaltautomatik kann den Pi bei fehlender Daum-Verbindung nach fünf Minuten herunterfahren; für ein längeres Training ohne Daum in den Einstellungen ausschalten.

## Zeitachse

„⛶ Zeitachse“ öffnet das Diagramm als eigene Vollbildansicht. „⛶ Kennzahlen“ öffnet eine separate Übersicht mit allen 17 Live- und Statusfeldern. Oben zwischen den Ansichten wechseln; „Schließen“ oder Escape führt zurück. Pause/Fortsetzen und Stopp bleiben während einer Fahrt oben erreichbar. „Wattsteuerung“ klappt die vorhandenen Leistungsregler auf. Das Öffnen oder Wechseln der Ansicht verändert keine Trainingswerte und sendet keinen Gerätebefehl. Fehlende oder nicht nachgewiesene Messwerte bleiben als `—` gekennzeichnet.

Unter „Zeitraster“ Automatisch, 30 Sekunden oder 1/2/5/10 Minuten wählen. Das Wattraster bietet Automatisch und 25/50/100 W. Die Auswahl bleibt pro Browser erhalten. Die Zeitachse zeigt geplante Wattwerte, angelegtes Ziel, Ist-Leistung und die aktuelle Zeitposition.

Am Zeitmarker können Watt und Puls eingeblendet werden. Als „Gerät“ gekennzeichnete Daum-Wattwerte sind Gerätemeldungen und keine unabhängig bestätigte Istleistung.

Die Zeitachse passt ihre Zeichnung und Beschriftungsdichte an die tatsächliche Displaygröße an, auch im Hoch- und Querformat. Die ganze Kurve bleibt auf dem Bildschirm. Größere Blöcke tragen Watt- und Dauerangaben; kurze Stufen lassen sich antippen und über Vor/Zurück durchgehen. Die darunterliegende Stufenliste lässt sich weiterhin horizontal verschieben.

Direkt an der Zeitachse stehen −10 W und +10 W; im Vollbild sind sie ohne Aufklappen erreichbar. „Plan +10 W“ zeigt beispielsweise den Versatz. Die verschobene Kurve wird gefüllt dargestellt, das Original bleibt als dezente Referenz sichtbar. Die Tasten für einen ausgewählten Stufenplan werden mit laufendem Training aktiv. Vorher lassen sich Intensität und Profilwerte einstellen. „Wattsteuerung“ öffnet zusätzlich Schieberegler und Planrückkehr.

## Berg & Tal

| Dauer | Szenarien |
| --- | --- |
| 35 Minuten | Hügelrunde · drei Wellen; Bergfahrt · zum Aussichtspunkt |
| 45 Minuten | Passstraße · lange Auffahrt; Doppelpass · zwei Anstiege |
| 60 Minuten | Alpenrunde · drei Anstiege; Gipfeltour · der lange Pass |

Im Planfilter „Berg & Tal“ wählen. Die Wattkurven bauen Last allmählich auf und senken sie auf Abfahrten. Rampen bestehen aus 30-Sekunden-Stufen; gleichbleibende Abschnitte können zusammengefasst sein. In der Bergansicht erscheinen Streckenprofil, Position und virtuelle Steigung. Die lokalen Programme berechnen keine realen Strecken-Höhenmeter und kein physikalisches Fahrmodell.

„Berg & Tal 45 · Gipfel und Abfahrt“ ergänzt ein 45-minütiges Szenario mit
Anstieg, Kuppe, Abfahrt, Ebene und Hügel. Die Wattwerte sind bearbeitbare
Beispiele; die Abfahrtsabschnitte fordern mindestens 25 W und stellen keinen
nachgewiesenen Freilauf oder eine physikalische Gefällesimulation dar. Eigene
Wattgrenzen und Intensität können die tatsächlich angeforderten Werte ändern.
Der [Konzept- und Rechercheüberblick](research/bergfahrt-und-streckensimulation.md)
beschreibt die Grenzen und eine mögliche spätere 3D-Umsetzung.

## Profile und Aktivitäten

Unter „Strecken“ stehen Grafrath–Ampermoos (7,4 km) und eine Ammerseerunde (46,0 km) mit OSM-Koordinaten und amtlichen Bayerischen Geländehöhen offline zur Auswahl. Anklicken zeigt die 2D-Geometrie und das Höhenprofil; „Als eigene Strecke übernehmen“ speichert eine persönliche Kopie. Die Vorschau verändert keine Wattvorgabe. Quellen und Lizenzen werden angezeigt. Eine 3D-Fahrt ist noch offen. Details: [Streckendaten](research/route-data-2026-11-09.md).

Profile speichern Namen, optionale FTP und Pulswerte sowie Leistungsanpassung von −100 bis +100 W. Die aktiven Werte gelten gemeinsam auf allen Bediengeräten am Bike. Während einer Fahrt ist der Benutzerwechsel gesperrt.

Im KI-Coach unter „Abgeschlossene Fahrt mit KI auswerten“ eine reale Fahrt auswählen, die angezeigte Datenübertragung bestätigen und die Auswertung anfordern. Dafür muss der OpenAI-API-Zugang auf dem Pi eingerichtet sein; die [Einrichtung](TRAINING_CATALOG_AND_COACH.md) beschreibt die serverseitige Konfiguration. Der lokale Trainingsvorschlag funktioniert weiterhin ohne API-Zugang.

Unter „Aktivitäten“ stehen beendete Fahrten des aktiven Benutzers. TCX, CSV und JSON enthalten die vorhandenen Messwerte. Mit „Löschen“ und anschließender Bestätigung wird eine Fahrt samt Messspur dauerhaft entfernt; Abbrechen lässt sie bestehen. Demo-Fahrten und -Exporte sind gekennzeichnet.

## Abschalten

App → Einstellungen → „Automatisch abschalten“ zeigt den Status. Ein Klick auf den Ein/Aus-Button speichert die Einstellung für den Pi, auch über Neustarts hinweg. Die Desktop-Verknüpfung „Daum Autoabschalten EIN-AUS“ schaltet dieselbe Einstellung um und zeigt das Ergebnis an.

Bei eingeschalteter Automatik folgen nach fünf Minuten ohne direkten Daum-LAN-Link: laufende Fahrt beenden und speichern, danach Pi herunterfahren. Wiederverbindung vor Ablauf setzt die Wartezeit zurück. Nach dem Herunterfahren startet der Pi durch erneutes Anschließen des Netzteils; Daum-Einschalten allein reicht ohne Zusatzhardware nicht.

Soll die App auch bei länger ausgeschaltetem Daum dauerhaft nach dem Gerät suchen, muss diese Abschaltautomatik ausgeschaltet sein. Solange der Pi heruntergefahren ist, kann er keine Verbindung versuchen.

Der schwarze Bildschirmschoner ist unabhängig davon. Touch oder Tastatur holt das Bild zurück; eine laufende Fahrt bleibt aktiv.


Der Button „Pulsgurt verbinden“ ist auch während einer Fahrt verfügbar. Er startet die Suche auf dem Raspberry Pi und verbindet einen einzelnen gefundenen BLE-Gurt automatisch. Werden mehrere Gurte gefunden, den gewünschten im Dialog auswählen. Bei einer laufenden Suche kann der Dialog geschlossen werden; Pause und Stopp bleiben bedienbar. Cockpit, Verbindungsseite und Vollbild unterscheiden verbundenen Gurt, fehlendes frisches Signal, Wiederverbindung und fehlende Serververbindung. Nach einem Verbindungsabbruch versucht die App den zuletzt verbundenen Gurt alle fünf Sekunden erneut zu verbinden; bewusstes Trennen beendet diese Versuche. Ein pausiertes pulsgesteuertes Training wird dadurch nicht automatisch fortgesetzt.

Bei wattgeführten Stufenplänen verschieben Slider und ±10 W die gesamte Kurve um die Differenz zur aktuellen Planstufe. Jede Stufe wird auf die eingestellten Geräte- und Nutzergrenzen begrenzt. Der Originalplan bleibt erhalten; „Zurück zum Trainingsplan“ entfernt die Verschiebung. Im freien Training und bei Pulssteuerung bleibt die manuelle Vorgabe ein absoluter Wattwert.

Der zuletzt ausgewählte Benutzer bleibt auf dem gemeinsamen Cockpit gespeichert und wird auch nach einem Neustart wieder geladen. Der aktive Benutzer ist oben im Cockpit sichtbar; ein Training startet erst nach deinem Start-Klick. „Training vorbereiten“ übernimmt das bereits geladene Profil sofort ins Cockpit und startet keine Einheit.
