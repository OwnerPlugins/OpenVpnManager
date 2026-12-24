# OpenVpnManager

## Erste Schritte

Ein VPN leitet den Internetverkehr dieser Box durch einen verschlüsselten Tunnel zu dem Server, den du auswählst. OpenVpnManager arbeitet mit OpenVPN-Konfigurationen, also den .ovpn- oder .conf-Dateien deines VPN-Anbieters oder Routers.

1. Kopiere deine Dateien nach /tmp oder auf einen USB-Stick: die .ovpn-Datei mit ihren Zertifikaten oder die ZIP-Datei des Anbieters.

2. Drücke GELB (Importieren): Die Dateien werden automatisch gefunden. Markiere die gewünschten und drücke GRÜN.

3. Gib bei Nachfrage Benutzername und Passwort ein. Bei vielen Anbietern sind es NICHT die der Webseite: Suche in deinem Konto nach "OpenVPN" oder "manuelle Einrichtung".

4. Wähle das VPN und drücke OK. Wenn der Schild grün ist, bist du verbunden.

## Hauptbildschirm

Links: deine VPNs. Rechts: die Verbindung mit der Adresse, die das Internet sieht, und ihrem Land.

OK / GRÜN: markiertes VPN verbinden oder trennen. Ist ein anderes aktiv, wird es zuerst beendet.

GELB: neue Konfigurationen importieren.

BLAU: Einstellungen.

MENU: Zugangsdaten, Umbenennen, Löschen, Verbindungsprotokoll, Anleitung, Informationen.

EXIT: schließt dieses Fenster, das VPN bleibt verbunden.

INFO: Version, Updates und wie du das Projekt unterstützt.

Farben des Schilds: grün verbunden, gelb wird verbunden, rot Fehler, grau aus.

## Importieren

Durchsucht werden /tmp, USB, Festplatte, /media/hdd/vpn und /etc/openvpn. BLAU: anderen Ordner wählen.

OK markiert eine Datei, GELB alle, GRÜN importiert. Ohne Markierung importiert GRÜN die ausgewählte Datei.

Zertifikate und Schlüssel müssen im selben Ordner wie die .ovpn-Datei oder in derselben ZIP-Datei liegen.

Um auch die Zugangsdaten zu importieren, lege eine Textdatei namens pass.file dazu: Benutzername in der ersten Zeile, Passwort in der zweiten.

Alles wird in die Box kopiert und ist nur für das System lesbar: Danach kannst du den USB-Stick entfernen und die Originale löschen.

Zu deiner Sicherheit werden Befehle in den Konfigurationen entfernt: Eine Datei aus dem Internet kann keine Programme auf der Box starten.

## Einstellungen

Beim Start verbinden: Wenn die Box startet, verbindet sich das zuletzt benutzte VPN von selbst.

DNS-Server: "Vom VPN" ist die sicherste Wahl. "Eigene" nutzt die zwei eingegebenen Adressen. "Nicht ändern" behält die deines Netzwerks, und dein Internetanbieter kann sehen, welche Seiten du öffnest.

Öffentliche Adresse anzeigen: fragt ipinfo.io (oder ip-api.com), welche Adresse das Internet sieht. Schalte es aus, wenn du diese Abfrage nicht möchtest.

DNS-Änderungen gelten ab der nächsten Verbindung.

Streaming neu starten: Wenn sich das VPN verbindet oder trennt, startet ein laufender Internetsender von selbst mit der neuen Adresse neu.

Hinweise auf dem Bildschirm: meldet beim Fernsehen, wenn das VPN ausfällt und wenn es wieder da ist.

Debug-Protokoll: schreibt alles, was Plugin und OpenVPN tun. Nur zur Fehlersuche einschalten. Benutzernamen und Passwörter werden nie geschrieben.

Protokollordner: hier werden Protokolle und Berichte gespeichert. Fehlt das Laufwerk, wird /tmp benutzt.

## Tests und Details

Im Hauptbildschirm: 1 Geschwindigkeitstest, 2 Verbindungsdetails, 3 Datenschutztest, 4 Ping der Server.

Geschwindigkeitstest: GRÜN misst Download, Upload und Ping. BLAU vergleicht die Leitung ohne und mit VPN und stellt danach alles wieder her.

Verbindungsdetails: öffentliche und lokale Adresse, Tunnel, Verschlüsselung, Zertifikate, DNS und Datenverkehr, alle 2 Sekunden aktualisiert.

Datenschutztest: prüft die für Webseiten sichtbare Adresse, den Weg des Datenverkehrs, die DNS-Server und IPv6. Führe ihn einmal ohne VPN aus: So lernt das Plugin deinen Anbieter kennen.

Ping: wird nach Möglichkeit mit einem echten OpenVPN-Paket gemessen. Fehlt die Zahl, antwortet der Server nicht auf Tests, kann aber trotzdem funktionieren.

## Probleme

Anmeldung abgelehnt: Prüfe Benutzername und Passwort (MENU), auch Großbuchstaben, und ob dein Abo aktiv ist.

Server nicht erreichbar: Versuche einen anderen Server oder eine TCP- statt einer UDP-Konfiguration.

Servername nicht gefunden: Die Box hat kein Internet oder ihr DNS antwortet nicht. Trenne das VPN und prüfe das Netzwerk.

Zertifikat ungültig: Prüfe Datum und Uhrzeit der Box und lade die Dateien dann erneut beim Anbieter herunter.

Verbunden, aber langsam: Wähle einen näheren Server. Verschlüsselung ist für ältere Boxen aufwendig.

Sender oder Karten funktionieren mit VPN nicht: Der Dienstanbieter sperrt möglicherweise VPN-Adressen. Trenne das VPN und versuche es erneut.

MENU > Protokolle und Bericht: BLAU erstellt eine Datei ohne Adressen und Namen, um im Forum um Hilfe zu bitten.
