# OpenVpnManager

## Aan de slag

Een VPN stuurt het internetverkeer van deze ontvanger door een versleutelde tunnel naar de gekozen server. OpenVpnManager werkt met configuraties van OpenVPN (.ovpn of .conf) en WireGuard (.conf), de bestanden van je VPN-aanbieder of je router.

1. Kopieer je bestanden naar /tmp of een USB-stick: .ovpn met de certificaten, WireGuard .conf of de zip van de aanbieder.

2. Open de kaart Importeren (toets 2 of CH+): de bestanden worden vanzelf gevonden. Vink de gewenste aan en druk op GROEN.

3. Typ indien gevraagd de gebruikersnaam en het wachtwoord. Bij veel aanbieders zijn dat NIET die van de website: zoek in je account naar "OpenVPN" of "handmatige configuratie".

4. Kies de VPN en druk op OK. Als het schild groen is, ben je verbonden.

## Hoofdscherm

Links: je VPN's. Rechts: de verbinding, met het adres dat internet ziet en het land.

OK / GROEN: de gekozen VPN verbinden of verbreken. Is er een andere actief, dan wordt die eerst gesloten.

De kaarten bovenaan: CH+ / CH- of de toetsen 1 - 4. Mijn VPN's, Importeren, Tests, Instellingen.

GEEL: ping van de servers. BLAUW: andere servers, sites, inloggegevens, gekozen VPN hernoemen en verwijderen, logboeken.

EXIT: sluit dit venster, de VPN blijft verbonden.

INFO: versie, updates en hoe je het project steunt.

Kleuren van het schild: groen verbonden, geel bezig met verbinden, rood fout, grijs uit.

## Bestanden importeren

Er wordt gezocht in /tmp, USB, harde schijf, /media/hdd/vpn en /etc/openvpn. BLAUW: een andere map kiezen.

OK markeert een bestand, GEEL alle, GROEN importeert. Zonder markering importeert GROEN het gekozen bestand.

WireGuard heeft alleen het .conf-bestand nodig: geen gebruikersnaam of wachtwoord, de sleutel zit erin.

Certificaten en sleutels moeten in dezelfde map staan als het .ovpn-bestand, of in dezelfde zip.

Wil je ook de inloggegevens importeren, voeg dan een tekstbestand pass.file toe: gebruikersnaam op de eerste regel, wachtwoord op de tweede.

Alles wordt in de box gekopieerd en is alleen leesbaar voor het systeem: daarna kun je de USB-stick verwijderen en de originelen wissen.

Voor je veiligheid worden opdrachten uit de configuraties verwijderd: een bestand van internet kan geen programma's op de box starten.

## Andere servers

Een bestand van de aanbieder geldt voor één server. Voor andere: BLAUW op de VPN, dan Andere server kiezen.

Kies het land en daarna de server: de snelste staat bovenaan. Er komt een nieuwe VPN bij, met dezelfde inloggegevens of sleutel, en de oude blijft.

Het werkt met CyberGhost, Proton, NordVPN, Surfshark, Mullvad en IVPN. Download voor andere een ander bestand van de website en importeer het.

Met een gratis Proton-account zie je alleen de gratis servers: de sleutel opent de andere niet.

De lijsten komen van het openbare project gluetun-servers op GitHub en worden eens per week bijgewerkt.

## Sites

Je kiest wat door een VPN gaat: alles, alleen bepaalde sites, of alles behalve bepaalde sites.

BLAUW op de VPN, dan Sites die deze VPN gebruiken. GROEN voegt een site toe, OK op de eerste regel wijzigt de keuze.

Langere lijsten: schrijf ze in een tekstbestand, één site per regel, kopieer het naar /tmp of USB en druk op GEEL.

Met alleen bepaalde sites houden de zenders en al het andere de volle snelheid van je lijn. Valt de VPN weg, dan stoppen die sites: ze gebruiken nooit de gewone lijn.

BLAUW controleert welke weg elke site neemt. Een streamingdienst gebruikt vaak meerdere sites: start een video niet, dan ontbreekt er een in de lijst.

Apps die de DNS van de ontvanger niet gebruiken, negeren de lijst.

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

Snelheidstest: GROEN meet download, upload en ping. BLAUW vergelijkt de lijn zonder en met VPN en zet daarna alles terug.

Verbindingsdetails: openbaar en lokaal adres, tunnel, versleuteling, certificaten, DNS en verkeer, elke 2 seconden bijgewerkt.

Privacytest: controleert het adres dat sites zien, de weg van het verkeer, de DNS-servers en IPv6. Doe hem de eerste keer zonder VPN: zo leert de plugin je provider herkennen.

Ping: wordt zo mogelijk gemeten met een echt OpenVPN-pakket. Geen getal betekent dat de server niet op tests antwoordt, maar hij kan wel werken.

## Problemen

Inloggen geweigerd: controleer gebruikersnaam en wachtwoord (BLAUW), ook de hoofdletters, en of het abonnement actief is.

Server onbereikbaar: probeer een andere server, of een TCP-configuratie in plaats van UDP.

WireGuard antwoordt niet: de sleutel kan verlopen zijn of de server kan veranderd zijn. Download een nieuw bestand van je aanbieder. Sommige netwerken blokkeren het: probeer OpenVPN met TCP.

Servernaam niet gevonden: de box heeft geen internet of de DNS antwoordt niet. Verbreek de VPN en controleer het netwerk.

Certificaat ongeldig: controleer datum en tijd van de box en download de bestanden opnieuw bij de aanbieder.

Verbonden maar traag: kies een server dichterbij. Versleuteling is zwaar voor oudere boxen.

Zenders of kaarten werken niet met de VPN: de dienst blokkeert mogelijk VPN-adressen. Verbreek de VPN en probeer opnieuw.

Tests > Logs en rapport: BLAUW maakt een bestand zonder adressen en namen, om hulp te vragen op het forum.
