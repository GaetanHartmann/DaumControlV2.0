# Bergfahrt und mögliche Streckensimulation

## Einordnung des Trainings

Das neue 45-Minuten-Profil ist ein eigenes Trainingsszenario mit Einrollen,
Anstiegen, leichten Abfahrtsabschnitten, flachen Abschnitten, Hügeln und
Ausrollen. Es ist kein Import einer real vermessenen Strecke und keine Aussage
über individuelle Trainingswirkung. [Zwifts Endurance Ascent](https://www.zwift.com/eu-it/events/view/4333791)
zeigt ein Beispiel für ein 45-minütiges Bergtraining; dessen intensivere
Sweet-Spot-Einheit wurde nicht kopiert. Ein Trainingsziel in Watt ist nicht
gleich einer physikalischen Abfahrt: [Zwift beschreibt den ERG-Modus](https://support.zwift.com/en_us/erg-mode-in-workouts-SkQJC8OEH)
als Regelung auf ein vorgegebenes Leistungsziel.

Das Daum-Cockpit begrenzt die Sollleistung derzeit auf mindestens 25 W. Leichte
Abschnitte sind daher Erholungsphasen und keine nachgewiesene Nullwatt-,
Gefälle- oder Freilaufsimulation. Ob eine sichere Widerstandsfreigabe bei
laufender Einheit einen geeigneten Freilauf bietet, ist noch nicht praktisch
nachgewiesen. Aus Kadenz lässt sich Treten oder dessen Ausbleiben erkennen,
nicht aber, ob jemand sitzt oder steht.

## Perspektive einer realen 3D-Strecke

[ORQWA](https://github.com/ORQWA/ORQWA) ist ein mögliches Referenzprojekt:
Es beschreibt GPX-Strecken, OpenStreetMap-/Geländedaten, 3D-Darstellung und
Bluetooth-Sensoren. [GPX Rider](https://github.com/gpx-rider/gpx-rider.github.io)
beschreibt einen browserbasierten Ansatz mit GPX und 3D-Terrain. Sie dienen als
Ideen und Referenzen; weder Daten noch Code wurden übernommen. ORQWA steht
unter GPL-3.0; Lizenz, Kartenanbieter und Nutzungsrechte sind vor einer
Integration zu prüfen.

Die bestehende Anwendung hat bereits zwei offline nutzbare OSM-Rundstrecken mit
Höhenprofil. Ein möglicher Ausbau:

1. Pi bleibt alleiniger Besitzer der Geräteverbindung und Trainingszustände.
   Ein Renderer liest vorhandene `/ws`-Livewerte einschließlich Quelle und
   Frische und die gewählte Route; er schickt keine direkten Gerätebefehle.
2. Zuerst eine kleine Szene mit Route, Kamera, Positionsanzeige, Höhenprofil
   und Tret-/Rollzustand auf PC oder Tablet. Bewegung nur aus einer geeigneten,
   validierten Quelle ableiten. Die Daum-Geschwindigkeitseinheit ist noch nicht
   abgeglichen; X70-Watt gelten nicht als unabhängig gemessene Leistung.
   Ohne brauchbare Daten bleibt die Position stehen bzw. wird als unbekannt
   gekennzeichnet. Ein physikalisches Modell benötigt verlässliche Eingaben;
   eine Schätzung muss als solche kenntlich sein.
3. Optional PC mit [Cesium for Unreal](https://cesium.com/learn/unreal/unreal-faq/)
   und Höhen-/3D-Daten; später [Pixel Streaming](https://dev.epicgames.com/documentation/en-us/unreal-engine/unreal-engine-pixel-streaming-reference)
   für Browser. Das Rendering und Video-Encoding laufen auf geeigneter
   PC-Grafikhardware, der Pi bleibt Connector. Latenz, Netzlast und Hardware
   müssen praktisch gemessen werden.
4. Gefälleabhängige Widerstandsvorschläge sind ein separater späterer Schritt:
   zuerst Gerätefähigkeit und Fahrmodell prüfen und testen, dann nur nach
   bewusster Freigabe über die bestehende Steuerung. Sicherheitsgrenzen und
   manuelle Eingaben haben Vorrang. Ein Renderer-Ausfall darf weder ein
   Training starten noch selbstständig Wattwerte senden.

[OpenStreetMap](https://www.openstreetmap.org/copyright) verlangt die
angegebene Namensnennung; Rechte, Kosten und Offline-Nutzung anderer Gelände-,
Bild- und 3D-Datenanbieter müssen getrennt geprüft werden. Dies ist ein
Entwurf und noch keine implementierte oder hardwaregeprüfte 3D-Fahrt.
