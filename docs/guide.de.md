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

Taste 0: misst den Ping und verbindet das schnellste VPN, unter den Favoriten, wenn es mindestens zwei gibt. BLAU markiert einen Favoriten: Er bleibt oben in der Liste, mit einem Stern.

Pause: BLAU auf dem verbundenen VPN. Nach den gewählten Minuten kommt es von selbst zurück.

GELB: Ping der Server. BLAU: andere Server, Webseiten, Zugangsdaten, markiertes VPN umbenennen oder löschen, Protokolle.

EXIT: schließt dieses Fenster, das VPN bleibt verbunden.

INFO: Version, Updates und wie du das Projekt unterstützt.

Farben des Schilds: grün verbunden, gelb wird verbunden, rot Fehler, grau aus.

## Importieren

Durchsucht werden /tmp, USB, Festplatte, /media/hdd/vpn und /etc/openvpn. BLAU: anderen Ordner wählen.

Vom Handy oder PC: die erste Zeile der Karte Importieren. Scanne den Code auf dem TV mit dem Handy oder gib die Adresse im Browser des PCs ein. Dateien wählen, Benutzername und Passwort einfügen, senden. Die Seite funktioniert nur im Heimnetz und nur, solange ihr Fenster auf dem TV offen ist.

OK markiert eine Datei, GELB alle, GRÜN importiert. Ohne Markierung importiert GRÜN die ausgewählte Datei.

WireGuard braucht nur seine .conf-Datei: kein Benutzername, kein Passwort, der Schlüssel steckt darin.

Zertifikate und Schlüssel müssen im selben Ordner wie die .ovpn-Datei oder in derselben ZIP-Datei liegen.

Um auch die Zugangsdaten zu importieren, lege eine Textdatei namens login.txt dazu: Benutzername in der ersten Zeile, Passwort in der zweiten.

Alles wird in die Box kopiert und ist nur für das System lesbar: Danach kannst du den USB-Stick entfernen und die Originale löschen.

Zu deiner Sicherheit werden Befehle in den Konfigurationen entfernt: Eine Datei aus dem Internet kann keine Programme auf der Box starten.

## Andere Server

Eine Datei des Anbieters gilt für einen Server. Für weitere: BLAU auf dem VPN, dann Anderen Server wählen.

Wähle das Land, dann den Server: Der schnellste steht oben. Ein neues VPN kommt hinzu, mit denselben Zugangsdaten oder demselben Schlüssel, und das alte bleibt.

Es funktioniert mit CyberGhost, Proton, NordVPN, Surfshark, Mullvad und IVPN. Bei anderen lade eine weitere Datei von der Webseite und importiere sie.

NordVPN: Importiere die WireGuard-Datei deines Kontos, oder öffne Importieren, Vom Handy oder PC, und füge ein Zugriffstoken ein: Das Plugin fügt den nächsten Server selbst hinzu.

Mit einem kostenlosen Proton-Konto werden nur die kostenlosen Server gezeigt: Der Schlüssel öffnet die anderen nicht.

Die Listen stammen vom öffentlichen Projekt gluetun-servers auf GitHub und werden einmal pro Woche aktualisiert.

## Webseiten

Du bestimmst, was durch ein VPN läuft: alles, nur einige Webseiten oder alles außer einigen Webseiten.

BLAU auf dem VPN, dann Webseiten für dieses VPN. GRÜN fügt die Webseiten hinzu, OK auf der ersten Zeile ändert die Auswahl.

Längere Listen: Schreibe sie in eine Textdatei, eine Webseite pro Zeile, und kopiere sie nach /tmp oder USB. GELB speichert deine Liste genauso, zum Weitergeben.

Bei nur einigen Webseiten behalten Sender und alles andere das volle Tempo deiner Leitung. Fällt das VPN aus, halten diese Webseiten an: Sie nutzen nie die normale Leitung.

BLAU prüft, welchen Weg jede Webseite nimmt. Streamingdienste nutzen oft mehrere Webseiten: Startet ein Video nicht, fehlt eine in der Liste.

Apps, die nicht das DNS der Box nutzen, beachten die Liste nicht.

## Webseiten finden

Ein Video im Internet nutzt mehrere Webseiten, und meist kennt man nur einen Teil davon. Das Plugin findet sie für dich: 10 Minuten lang notiert es jede Webseite, die die Box anfragt.

1. Läuft das Video nur mit VPN, verbinde es zuerst, für den ganzen Verkehr.

2. BLAU auf dem VPN, Webseiten für dieses VPN, GRÜN, Über ein Video finden, Ja.

3. Schließe das Plugin und starte jetzt das Video. War es schon offen, schließe und öffne es neu: Die Webseiten werden nur am Anfang angefragt. Eine halbe Minute genügt.

4. Geh zurück in dasselbe Fenster und drücke GRÜN. Oben stehen die zuletzt angefragten: OK markiert die richtigen, GRÜN fügt sie hinzu.

Welche? Den Namen des Dienstes und die mit Wörtern wie video, cdn, live oder stream. Beispiel YouTube-Video: youtube.com, googlevideo.com und ytimg.com.

Welche nicht? Picons, EPG, Wetter, Updates der Box: Sie wurden nur in denselben Minuten angefragt.

5. Verlasse das Fenster: Das VPN verbindet sich mit der neuen Liste. Probiere das Video. Startet es nicht, fehlt eine Webseite: Suche noch einmal.

6. Wenn es geht, speichert GELB die Liste in einer Textdatei: Gib sie weiter, dann müssen die anderen nicht suchen.

Es geht nicht mit Satellitensendern und Filmen auf der Festplatte: Sie nutzen das Internet nicht.

## Sender

Ein Internetsender kann ein VPN von selbst einschalten: Öffne den Sender, dann BLAU auf dem VPN, Sender, die dieses VPN einschalten, und GRÜN.

Du kannst nur diesen Sender wählen oder alle desselben Servers. Verlässt du ihn, geht das VPN aus oder das vorherige kommt zurück.

Auch ein ganzes Bouquet geht: Später hinzugefügte Kanäle gelten ebenfalls.

Das Gegenteil: BLAU, Kanäle ohne VPN. Während du einen dieser Kanäle siehst, ist das VPN für die ganze Box aus, danach kommt es zurück.

## Einstellungen

Beim Start verbinden: Wenn die Box startet, verbindet sich das zuletzt benutzte VPN von selbst.

DNS-Server: "Vom VPN" ist die sicherste Wahl. "Eigene" nutzt die zwei eingegebenen Adressen. "Nicht ändern" behält die deines Netzwerks, und dein Internetanbieter kann sehen, welche Seiten du öffnest.

Öffentliche Adresse anzeigen: fragt ipinfo.io (oder ip-api.com), welche Adresse das Internet sieht. Schalte es aus, wenn du diese Abfrage nicht möchtest.

DNS-Änderungen gelten ab der nächsten Verbindung.

Streaming neu starten: Wenn sich das VPN verbindet oder trennt, startet ein laufender Internetsender von selbst mit der neuen Adresse neu.

Internet stoppen, wenn das VPN ausfällt: Nichts geht über die normale Leitung, bis das VPN zurück ist. Das Heimnetz läuft weiter. Internet wieder öffnen: BLAU, erste Zeile, oder das VPN trennen.

VPN nach Uhrzeit: Das VPN schaltet sich zu diesen Zeiten selbst ein und aus. LINKS / RECHTS: 15 Minuten, OK: Liste der Uhrzeiten. Schaltest du es von Hand aus, bleibt es bis zum nächsten Mal aus; war es schon an, bleibt es am Ende an.

VPN im Standby ausschalten: Es geht aus, wenn die Box in Standby geht, und kommt beim Einschalten zurück. Bei Aufnahmen bleibt es an und ist eine Minute vor einem Timer bereit. Im Standby nutzt die Box die normale Leitung.

Hinweise auf dem Bildschirm: meldet beim Fernsehen, wenn das VPN ausfällt und wenn es wieder da ist.

Debug-Protokoll: schreibt alles, was Plugin und OpenVPN tun. Nur zur Fehlersuche einschalten. Benutzernamen und Passwörter werden nie geschrieben.

Protokollordner: hier werden Protokolle und Berichte gespeichert. Fehlt das Laufwerk, wird /tmp benutzt.

## Sicherung

Einstellungen, Alles auf USB sichern: VPNs, Zugangsdaten, Webseiten, Sender und Einstellungen kommen in eine Datei. Nach einem neuen Image installiere das Plugin und wähle Sicherung zurückspielen.

Die Datei enthält deine Passwörter und Schlüssel: Behalte sie für dich und veröffentliche sie nie.

## Tests und Details

Geschwindigkeitstest: GRÜN misst Download, Upload und Ping. BLAU vergleicht die Leitung ohne und mit VPN und stellt danach alles wieder her.

Verbindungsdetails: öffentliche und lokale Adresse, Tunnel, Verschlüsselung, Zertifikate, DNS und Datenverkehr, alle 2 Sekunden aktualisiert.

Datenschutztest: prüft die für Webseiten sichtbare Adresse, den Weg des Datenverkehrs, die DNS-Server und IPv6. Führe ihn einmal ohne VPN aus: So lernt das Plugin deinen Anbieter kennen.

Ping: wird nach Möglichkeit mit einem echten OpenVPN-Paket gemessen. Fehlt die Zahl, antwortet der Server nicht auf Tests, kann aber trotzdem funktionieren.

## Zugriff von außen

Ein anderes VPN, nur für den Zugriff auf diese Box von außen, bleibt zusammen mit dem des Plugins an. Nimmt es den ganzen Verkehr, geht beides zusammen nicht. Mach den ersten Test von zu Hause.

Es funktioniert mit OpenVPN und WireGuard, in jedem Modus der Seiten. Der Server des anderen VPN wird immer über die normale Leitung erreicht: Es kann später starten, neu starten oder an bleiben, wenn das VPN des Plugins ausgefallen und das Internet gestoppt ist.

Nimmt das andere VPN den ganzen Verkehr, fragt das Plugin, was zu tun ist. Die erste Wahl ist für den Zugriff von außen: Beide bleiben an, das andere trägt nur sein eigenes Netz und das Internet geht in das VPN des Plugins.

Ist diese Box selbst ein VPN-Server, können die Antworten nach außen im VPN des Plugins verloren gehen: Es fragt einmal nach. Mit "Nur diese Webseiten" gibt es kein Problem.

Teste es mit dem Handy über mobile Daten, nicht im WLAN zu Hause.

## Probleme

Anmeldung abgelehnt: Prüfe Benutzername und Passwort (BLAU), auch Groß- und Kleinschreibung, und ob das Abo aktiv ist.

Server nicht erreichbar: Versuche einen anderen Server oder eine TCP- statt einer UDP-Konfiguration.

WireGuard antwortet nicht: Der Schlüssel ist vielleicht abgelaufen oder der Server hat sich geändert. Lade eine neue Datei vom Anbieter. Manche Netze sperren es: Versuche OpenVPN mit TCP.

Servername nicht gefunden: Die Box hat kein Internet oder ihr DNS antwortet nicht. Trenne das VPN und prüfe das Netzwerk.

Zertifikat ungültig: Prüfe Datum und Uhrzeit der Box und lade die Dateien dann erneut beim Anbieter herunter.

IPv6: Mit WireGuard geht es ins VPN, wenn deine Konfiguration eine IPv6-Adresse hat und der ganze Verkehr das VPN nutzt. Ein Server nur mit IPv6-Adresse braucht IPv6 auch auf deiner Leitung.

IPv6 im VPN: nur für WireGuard. Mit "Nein" nutzt das VPN IPv6 nur, wenn deine Leitung es hat, so geht nichts ungeschützt hinaus. Wähle "Ja", um es auch ohne IPv6 auf deiner Leitung zu haben. Gilt ab der nächsten Verbindung.

Verbunden, aber langsam: Wähle einen näheren Server. Verschlüsselung ist für ältere Boxen aufwendig.

Sender oder Karten funktionieren mit VPN nicht: Der Dienstanbieter sperrt möglicherweise VPN-Adressen. Trenne das VPN und versuche es erneut.

Tests > Protokolle und Bericht: BLAU erstellt eine Datei ohne Adressen und Namen, um im Forum Hilfe zu bekommen.
