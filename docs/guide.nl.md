# OpenVpnManager

## Aan de slag

Een VPN stuurt het internetverkeer van deze box door een versleutelde tunnel naar de server die je kiest. OpenVpnManager werkt met OpenVPN-configuraties: de .ovpn- of .conf-bestanden van je VPN-aanbieder of router.

1. Kopieer je bestanden naar /tmp of een USB-stick: het .ovpn-bestand met de certificaten, of de zip van de aanbieder.

2. Druk op GEEL (Importeren): de bestanden worden vanzelf gevonden. Markeer wat je wilt en druk op GROEN.

3. Typ indien gevraagd de gebruikersnaam en het wachtwoord. Bij veel aanbieders zijn dat NIET die van de website: zoek in je account naar "OpenVPN" of "handmatige configuratie".

4. Kies de VPN en druk op OK. Als het schild groen is, ben je verbonden.

## Hoofdscherm

Links: je VPN's. Rechts: de verbinding, met het adres dat internet ziet en het land.

OK / GROEN: de gekozen VPN verbinden of verbreken. Is er een andere actief, dan wordt die eerst gesloten.

GEEL: nieuwe configuraties importeren.

BLAUW: instellingen.

MENU: inloggegevens, hernoemen, verwijderen, verbindingslog, handleiding, informatie.

EXIT: sluit dit venster, de VPN blijft verbonden.

INFO: versie, updates en hoe je het project steunt.

Kleuren van het schild: groen verbonden, geel bezig met verbinden, rood fout, grijs uit.

## Bestanden importeren

Er wordt gezocht in /tmp, USB, harde schijf, /media/hdd/vpn en /etc/openvpn. BLAUW: een andere map kiezen.

OK markeert een bestand, GEEL alle, GROEN importeert. Zonder markering importeert GROEN het gekozen bestand.

Certificaten en sleutels moeten in dezelfde map staan als het .ovpn-bestand, of in dezelfde zip.

Wil je ook de inloggegevens importeren, voeg dan een tekstbestand pass.file toe: gebruikersnaam op de eerste regel, wachtwoord op de tweede.

Alles wordt in de box gekopieerd en is alleen leesbaar voor het systeem: daarna kun je de USB-stick verwijderen en de originelen wissen.

Voor je veiligheid worden opdrachten uit de configuraties verwijderd: een bestand van internet kan geen programma's op de box starten.

## Instellingen

Verbinden bij opstarten: als de box start, verbindt de laatst gebruikte VPN vanzelf.

DNS-servers: "Van de VPN" is de veiligste keuze. "Eigen" gebruikt de twee adressen die je typt. "Niet wijzigen" houdt die van je netwerk, en je internetprovider kan zien welke sites je opent.

Openbaar adres tonen: vraagt ipinfo.io (of ip-api.com) welk adres internet ziet. Zet dit uit als je die aanvraag niet wilt.

DNS-wijzigingen gelden vanaf de volgende verbinding.

Streaming herstarten: als de VPN verbindt of verbreekt, start de internetzender die je bekijkt vanzelf opnieuw met het nieuwe adres.

Meldingen op het scherm: meldt tijdens het tv-kijken of de VPN wegvalt en wanneer die terug is.

Debuglog: schrijft alles wat de plugin en OpenVPN doen. Zet dit alleen aan om een probleem te zoeken. Gebruikersnamen en wachtwoorden worden nooit geschreven.

Logmap: hier worden logs en rapporten opgeslagen. Ontbreekt de schijf, dan wordt /tmp gebruikt.

## Tests en details

Op het hoofdscherm: 1 snelheidstest, 2 verbindingsdetails, 3 privacytest, 4 ping van de servers.

Snelheidstest: GROEN meet download, upload en ping. BLAUW vergelijkt de lijn zonder en met VPN en zet daarna alles terug.

Verbindingsdetails: openbaar en lokaal adres, tunnel, versleuteling, certificaten, DNS en verkeer, elke 2 seconden bijgewerkt.

Privacytest: controleert het adres dat sites zien, de weg van het verkeer, de DNS-servers en IPv6. Doe hem de eerste keer zonder VPN: zo leert de plugin je provider herkennen.

Ping: wordt zo mogelijk gemeten met een echt OpenVPN-pakket. Geen getal betekent dat de server niet op tests antwoordt, maar hij kan wel werken.

## Problemen

Inloggen geweigerd: controleer gebruikersnaam en wachtwoord (MENU), ook hoofdletters, en of je abonnement actief is.

Server onbereikbaar: probeer een andere server, of een TCP-configuratie in plaats van UDP.

Servernaam niet gevonden: de box heeft geen internet of de DNS antwoordt niet. Verbreek de VPN en controleer het netwerk.

Certificaat ongeldig: controleer datum en tijd van de box en download de bestanden opnieuw bij de aanbieder.

Verbonden maar traag: kies een server dichterbij. Versleuteling is zwaar voor oudere boxen.

Zenders of kaarten werken niet met de VPN: de dienst blokkeert mogelijk VPN-adressen. Verbreek de VPN en probeer opnieuw.

MENU > Logs en rapport: BLAUW maakt een bestand zonder adressen en namen, om hulp te vragen op het forum.
