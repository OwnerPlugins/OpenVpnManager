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

Toets 0: meet de ping en verbindt de snelste VPN, onder de favorieten als je er minstens twee hebt. BLAUW markeert een favoriet: die blijft bovenaan, met een ster.

Pauze: BLAUW op de verbonden VPN. Na de gekozen minuten komt hij vanzelf terug.

GEEL: ping van de servers. BLAUW: andere servers, sites, inloggegevens, gekozen VPN hernoemen en verwijderen, logboeken.

EXIT: sluit dit venster, de VPN blijft verbonden.

INFO: versie, updates en hoe je het project steunt.

Kleuren van het schild: groen verbonden, geel bezig met verbinden, rood fout, grijs uit.

## Bestanden importeren

Er wordt gezocht in /tmp, USB, harde schijf, /media/hdd/vpn en /etc/openvpn. BLAUW: een andere map kiezen.

Vanaf de telefoon of pc: de eerste regel van het tabblad Importeren. Scan met de telefoon de code op de tv, of typ het adres in de browser van de pc. Kies de bestanden, plak gebruikersnaam en wachtwoord en verstuur. De pagina werkt alleen in je thuisnetwerk en alleen zolang het venster op tv open is.

OK markeert een bestand, GEEL alle, GROEN importeert. Zonder markering importeert GROEN het gekozen bestand.

WireGuard heeft alleen het .conf-bestand nodig: geen gebruikersnaam of wachtwoord, de sleutel zit erin.

Certificaten en sleutels moeten in dezelfde map staan als het .ovpn-bestand, of in dezelfde zip.

Wil je ook de inloggegevens importeren, voeg dan een tekstbestand login.txt toe: gebruikersnaam op de eerste regel, wachtwoord op de tweede.

Alles wordt in de box gekopieerd en is alleen leesbaar voor het systeem: daarna kun je de USB-stick verwijderen en de originelen wissen.

Voor je veiligheid worden opdrachten uit de configuraties verwijderd: een bestand van internet kan geen programma's op de box starten.

## Andere servers

Een bestand van de aanbieder geldt voor één server. Voor andere: BLAUW op de VPN, dan Andere server kiezen.

Kies het land en daarna de server: de snelste staat bovenaan. Er komt een nieuwe VPN bij, met dezelfde inloggegevens of sleutel, en de oude blijft.

Het werkt met CyberGhost, Proton, NordVPN, Surfshark, Mullvad en IVPN. Download voor andere een ander bestand van de website en importeer het.

NordVPN: importeer het WireGuard-bestand van je account, of open de import vanaf telefoon of pc en plak een toegangstoken: de plugin voegt zelf de dichtstbijzijnde server toe.

Met een gratis Proton-account zie je alleen de gratis servers: de sleutel opent de andere niet.

De lijsten komen van het openbare project gluetun-servers op GitHub en worden eens per week bijgewerkt.

## Sites

Je kiest wat door een VPN gaat: alles, alleen bepaalde sites, of alles behalve bepaalde sites.

BLAUW op de VPN, dan Sites die deze VPN gebruiken. GROEN voegt de sites toe, OK op de eerste regel wijzigt de keuze.

Langere lijsten: schrijf ze in een tekstbestand, één site per regel, en kopieer het naar /tmp of USB. GEEL bewaart jouw lijst op dezelfde manier, om te delen.

Met alleen bepaalde sites houden de zenders en al het andere de volle snelheid van je lijn. Valt de VPN weg, dan stoppen die sites: ze gebruiken nooit de gewone lijn.

BLAUW controleert welke weg elke site neemt. Een streamingdienst gebruikt vaak meerdere sites: start een video niet, dan ontbreekt er een in de lijst.

Apps die de DNS van de ontvanger niet gebruiken, negeren de lijst.

## Sites vinden

Een video op internet gebruikt meerdere sites, en meestal ken je er maar een deel van. De plugin vindt ze voor je: 10 minuten lang noteert hij elke site die de ontvanger opvraagt.

1. Werkt de video alleen met de VPN, verbind die dan eerst, voor al het verkeer.

2. BLAUW op de VPN, Sites die deze VPN gebruiken, GROEN, Via een video vinden, Ja.

3. Sluit de plugin en start nu de video. Was hij al open, sluit en open hem opnieuw: de sites worden alleen aan het begin opgevraagd. Een halve minuut is genoeg.

4. Ga terug naar hetzelfde venster en druk op GROEN. De laatst opgevraagde sites staan bovenaan: OK vinkt de juiste aan, GROEN voegt ze toe.

Welke? De naam van de dienst en die met woorden als video, cdn, live of stream. Voorbeeld, een YouTube-video: youtube.com, googlevideo.com en ytimg.com.

Welke niet? Picons, EPG, weer, updates van de ontvanger: die zijn alleen in dezelfde minuten opgevraagd.

5. Verlaat het venster: de VPN verbindt opnieuw met de nieuwe lijst. Probeer de video. Start hij niet, dan ontbreekt een site: zoek opnieuw.

6. Als het werkt, bewaart GEEL de lijst in een tekstbestand: deel hem, dan hoeven anderen niet te zoeken.

Het werkt niet met satellietzenders en films op de schijf: die gebruiken geen internet.

## Zenders

Een internetzender kan zelf een VPN aanzetten: open de zender, dan BLAUW op de VPN, Zenders die deze VPN aanzetten, en GROEN.

Je kunt alleen die zender kiezen of alle zenders van dezelfde server. Verlaat je hem, dan gaat de VPN uit of komt de vorige terug.

Een heel boeket kan ook: later toegevoegde zenders tellen mee.

Het omgekeerde: BLAUW, Zenders zonder VPN. Terwijl je een van deze zenders kijkt is de VPN uit, voor de hele box, daarna komt hij terug.

## Instellingen

Verbinden bij opstarten: als de box start, verbindt de laatst gebruikte VPN vanzelf.

DNS-servers: "Van de VPN" is de veiligste keuze. "Eigen" gebruikt de twee adressen die je typt. "Niet wijzigen" houdt die van je netwerk, en je internetprovider kan zien welke sites je opent.

Openbaar adres tonen: vraagt ipinfo.io (of ip-api.com) welk adres internet ziet. Zet dit uit als je die aanvraag niet wilt.

DNS-wijzigingen gelden vanaf de volgende verbinding.

Streaming herstarten: als de VPN verbindt of verbreekt, start de internetzender die je bekijkt vanzelf opnieuw met het nieuwe adres.

Internet stoppen als de VPN wegvalt: niets gaat via je normale lijn tot de VPN terug is. Het thuisnetwerk blijft werken. Internet weer openen: BLAUW, eerste regel, of verbreek de VPN.

VPN op vaste tijden: De VPN gaat op deze tijden vanzelf aan en uit. LINKS / RECHTS: 15 minuten, OK: lijst van tijden. Zet je hem zelf uit, dan blijft hij uit tot de volgende keer; was hij al aan, dan blijft hij aan het eind aan.

VPN uitzetten in stand-by: hij gaat uit als de box in stand-by gaat en komt terug als je de box aanzet. Tijdens opnames blijft hij aan, en hij is een minuut voor een timer klaar. In stand-by gebruikt de box je normale lijn.

Meldingen op het scherm: meldt tijdens het tv-kijken of de VPN wegvalt en wanneer die terug is.

Debuglog: schrijft alles wat de plugin en OpenVPN doen. Zet dit alleen aan om een probleem te zoeken. Gebruikersnamen en wachtwoorden worden nooit geschreven.

Logmap: hier worden logs en rapporten opgeslagen. Ontbreekt de schijf, dan wordt /tmp gebruikt.

## Back-up

Instellingen, Alles op USB bewaren: VPN's, inloggegevens, sites, zenders en instellingen komen in één bestand. Installeer na een nieuwe image de plugin en kies Back-up terugzetten.

Het bestand bevat je wachtwoorden en sleutels: houd het voor jezelf en publiceer het nooit.

## Tests en details

Snelheidstest: GROEN meet download, upload en ping. BLAUW vergelijkt de lijn zonder en met VPN en zet daarna alles terug.

Verbindingsdetails: openbaar en lokaal adres, tunnel, versleuteling, certificaten, DNS en verkeer, elke 2 seconden bijgewerkt.

Privacytest: controleert het adres dat sites zien, de weg van het verkeer, de DNS-servers en IPv6. Doe hem de eerste keer zonder VPN: zo leert de plugin je provider herkennen.

Ping: wordt zo mogelijk gemeten met een echt OpenVPN-pakket. Geen getal betekent dat de server niet op tests antwoordt, maar hij kan wel werken.

## Toegang van buiten

Een andere VPN, alleen om van buiten in deze box te komen, blijft samen met die van de plugin aan. Neemt hij al het verkeer, dan kunnen ze niet samen aan. Doe de eerste test thuis.

Het werkt met OpenVPN en WireGuard, in elke stand van de sites. De server van de andere VPN wordt altijd via de normale lijn bereikt: hij kan later starten, herstarten of aan blijven als de VPN van de plugin is weggevallen en internet is gestopt.

Neemt de andere VPN al het verkeer, dan vraagt de plugin wat te doen. De eerste keuze is voor wie van buiten binnenkomt: beide blijven aan, de andere draagt alleen zijn eigen netwerk en internet gaat via de VPN van de plugin.

Is deze box zelf een VPN-server, dan kunnen antwoorden naar buiten in de VPN van de plugin verdwijnen: hij vraagt een keer om bevestiging. Met "Alleen deze sites" is er geen probleem.

Test het met de telefoon op mobiele data, niet op de wifi thuis.

## Problemen

Inloggen geweigerd: controleer gebruikersnaam en wachtwoord (BLAUW), ook de hoofdletters, en of het abonnement actief is.

Server onbereikbaar: probeer een andere server, of een TCP-configuratie in plaats van UDP.

WireGuard antwoordt niet: de sleutel kan verlopen zijn of de server kan veranderd zijn. Download een nieuw bestand van je aanbieder. Sommige netwerken blokkeren het: probeer OpenVPN met TCP.

Servernaam niet gevonden: de box heeft geen internet of de DNS antwoordt niet. Verbreek de VPN en controleer het netwerk.

Certificaat ongeldig: controleer datum en tijd van de box en download de bestanden opnieuw bij de aanbieder.

IPv6: met WireGuard gaat het door de VPN als je configuratie een IPv6-adres heeft en al het verkeer de VPN gebruikt. Een server met alleen een IPv6-adres heeft ook IPv6 op je lijn nodig.

IPv6 in de VPN: alleen voor WireGuard. Met "Nee" gebruikt de VPN IPv6 alleen als je lijn het heeft, zo gaat er niets onbeschermd naar buiten. Kies "Ja" om het ook te hebben als je lijn het niet heeft. Geldt vanaf de volgende verbinding.

Verbonden maar traag: kies een server dichterbij. Versleuteling is zwaar voor oudere boxen.

Zenders of kaarten werken niet met de VPN: de dienst blokkeert mogelijk VPN-adressen. Verbreek de VPN en probeer opnieuw.

Tests > Logs en rapport: BLAUW maakt een bestand zonder adressen en namen, om hulp te vragen op het forum.
