# OpenVpnManager

## Erste Schritte

Ein VPN schickt den Internetverkehr dieser Box durch einen verschlüsselten Tunnel zum gewählten Server. OpenVpnManager arbeitet mit Konfigurationen von OpenVPN (.ovpn oder .conf) und WireGuard (.conf), also den Dateien deines VPN-Anbieters oder deines Routers.

1. Kopiere deine Dateien nach /tmp oder auf einen USB-Stick: .ovpn mit den Zertifikaten, WireGuard .conf oder das Zip des Anbieters.

2. Öffne die Karte Importieren (Taste 2 oder CH+): Die Dateien werden von selbst gefunden. Markiere die gewünschten und drücke GRÜN.

3. Gib bei Nachfrage Benutzername und Passwort ein. Bei vielen Anbietern sind es NICHT die der Webseite: Suche in deinem Konto nach "OpenVPN" oder "manuelle Einrichtung".

4. Wähle das VPN und drücke OK. Wenn der Schild grün ist, bist du verbunden.

## Hauptbildschirm

Links: deine VPNs. Rechts: die Verbindung mit der Adresse, die das Internet sieht, und ihrem Land.

OK / GRÜN: markiertes VPN verbinden oder trennen. Ist ein anderes aktiv, wird es zuerst beendet.

Die Karten oben: CH+ / CH- oder die Tasten 1 - 4. Meine VPNs, Importieren, Tests, Einstellungen.

GELB: Ping der Server. BLAU: andere Server, Webseiten, Zugangsdaten, markiertes VPN umbenennen oder löschen, Protokolle.

EXIT: schließt dieses Fenster, das VPN bleibt verbunden.

INFO: Version, Updates und wie du das Projekt unterstützt.

Farben des Schilds: grün verbunden, gelb wird verbunden, rot Fehler, grau aus.

## Importieren

Durchsucht werden /tmp, USB, Festplatte, /media/hdd/vpn und /etc/openvpn. BLAU: anderen Ordner wählen.

OK markiert eine Datei, GELB alle, GRÜN importiert. Ohne Markierung importiert GRÜN die ausgewählte Datei.

WireGuard braucht nur seine .conf-Datei: kein Benutzername, kein Passwort, der Schlüssel steckt darin.

Zertifikate und Schlüssel müssen im selben Ordner wie die .ovpn-Datei oder in derselben ZIP-Datei liegen.

Um auch die Zugangsdaten zu importieren, lege eine Textdatei namens pass.file dazu: Benutzername in der ersten Zeile, Passwort in der zweiten.

Alles wird in die Box kopiert und ist nur für das System lesbar: Danach kannst du den USB-Stick entfernen und die Originale löschen.

Zu deiner Sicherheit werden Befehle in den Konfigurationen entfernt: Eine Datei aus dem Internet kann keine Programme auf der Box starten.

## Andere Server

Eine Datei des Anbieters gilt für einen Server. Für weitere: BLAU auf dem VPN, dann Anderen Server wählen.

Wähle das Land, dann den Server: Der schnellste steht oben. Ein neues VPN kommt hinzu, mit denselben Zugangsdaten oder demselben Schlüssel, und das alte bleibt.

Es funktioniert mit CyberGhost, Proton, NordVPN, Surfshark, Mullvad und IVPN. Bei anderen lade eine weitere Datei von der Webseite und importiere sie.

Mit einem kostenlosen Proton-Konto werden nur die kostenlosen Server gezeigt: Der Schlüssel öffnet die anderen nicht.

Die Listen stammen vom öffentlichen Projekt gluetun-servers auf GitHub und werden einmal pro Woche aktualisiert.

## Webseiten

Du bestimmst, was durch ein VPN läuft: alles, nur einige Webseiten oder alles außer einigen Webseiten.

BLAU auf dem VPN, dann Webseiten für dieses VPN. GRÜN fügt eine Webseite hinzu, OK auf der ersten Zeile ändert die Auswahl.

Längere Listen: Schreibe sie in eine Textdatei, eine Webseite pro Zeile, kopiere sie nach /tmp oder USB und drücke GELB.

Bei nur einigen Webseiten behalten Sender und alles andere das volle Tempo deiner Leitung. Fällt das VPN aus, halten diese Webseiten an: Sie nutzen nie die normale Leitung.

BLAU prüft, welchen Weg jede Webseite nimmt. Streamingdienste nutzen oft mehrere Webseiten: Startet ein Video nicht, fehlt eine in der Liste.

Apps, die nicht das DNS der Box nutzen, beachten die Liste nicht.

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

Geschwindigkeitstest: GRÜN misst Download, Upload und Ping. BLAU vergleicht die Leitung ohne und mit VPN und stellt danach alles wieder her.

Verbindungsdetails: öffentliche und lokale Adresse, Tunnel, Verschlüsselung, Zertifikate, DNS und Datenverkehr, alle 2 Sekunden aktualisiert.

Datenschutztest: prüft die für Webseiten sichtbare Adresse, den Weg des Datenverkehrs, die DNS-Server und IPv6. Führe ihn einmal ohne VPN aus: So lernt das Plugin deinen Anbieter kennen.

Ping: wird nach Möglichkeit mit einem echten OpenVPN-Paket gemessen. Fehlt die Zahl, antwortet der Server nicht auf Tests, kann aber trotzdem funktionieren.

## Probleme

Anmeldung abgelehnt: Prüfe Benutzername und Passwort (BLAU), auch Groß- und Kleinschreibung, und ob das Abo aktiv ist.

Server nicht erreichbar: Versuche einen anderen Server oder eine TCP- statt einer UDP-Konfiguration.

WireGuard antwortet nicht: Der Schlüssel ist vielleicht abgelaufen oder der Server hat sich geändert. Lade eine neue Datei vom Anbieter. Manche Netze sperren es: Versuche OpenVPN mit TCP.

Servername nicht gefunden: Die Box hat kein Internet oder ihr DNS antwortet nicht. Trenne das VPN und prüfe das Netzwerk.

Zertifikat ungültig: Prüfe Datum und Uhrzeit der Box und lade die Dateien dann erneut beim Anbieter herunter.

Verbunden, aber langsam: Wähle einen näheren Server. Verschlüsselung ist für ältere Boxen aufwendig.

Sender oder Karten funktionieren mit VPN nicht: Der Dienstanbieter sperrt möglicherweise VPN-Adressen. Trenne das VPN und versuche es erneut.

Tests > Protokolle und Bericht: BLAU erstellt eine Datei ohne Adressen und Namen, um im Forum Hilfe zu bekommen.
