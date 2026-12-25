# OpenVpnManager

## Začínáme

VPN posílá internetový provoz tohoto přijímače šifrovaným tunelem na zvolený server. OpenVpnManager pracuje s konfiguracemi OpenVPN (.ovpn nebo .conf) a WireGuard (.conf), tedy se soubory od poskytovatele VPN nebo z routeru.

1. Zkopírujte soubory do /tmp nebo na USB: .ovpn s certifikáty, .conf pro WireGuard nebo zip poskytovatele.

2. Otevřete kartu Importovat (tlačítko 2 nebo CH+): soubory se najdou samy. Označte požadované a stiskněte ZELENÉ.

3. Pokud je to potřeba, zadejte jméno a heslo. U mnoha poskytovatelů to NEJSOU údaje z webu: hledejte ve svém účtu "OpenVPN" nebo "ruční nastavení".

4. Vyberte VPN a stiskněte OK. Když je štít zelený, jste připojeni.

## Hlavní obrazovka

Vlevo: vaše VPN. Vpravo: připojení, adresa viditelná z internetu a její země.

OK / ZELENÉ: připojí nebo odpojí vybranou VPN. Je-li aktivní jiná, nejprve se ukončí.

Karty nahoře: CH+ / CH- nebo tlačítka 1 - 4. Moje VPN, Importovat, Testy, Nastavení.

ŽLUTÉ: ping serverů. MODRÉ: další servery, weby, přihlášení, přejmenování a smazání označené VPN, protokoly.

EXIT: zavře toto okno, VPN zůstane připojená.

INFO: verze, aktualizace a jak podpořit projekt.

Barvy štítu: zelená připojeno, žlutá připojování, červená chyba, šedá vypnuto.

## Importování

Prohledává se /tmp, USB, pevný disk, /media/hdd/vpn a /etc/openvpn. MODRÉ: vybrat jinou složku.

OK označí soubor, ŽLUTÉ všechny, ZELENÉ importuje. Není-li nic označeno, ZELENÉ importuje vybraný soubor.

WireGuard potřebuje jen svůj soubor .conf: žádné jméno ani heslo, klíč je uvnitř.

Certifikáty a klíče musí být ve stejné složce jako soubor .ovpn, nebo ve stejném zipu.

Chcete-li importovat i přihlášení, přidejte textový soubor pass.file: jméno na prvním řádku, heslo na druhém.

Vše se zkopíruje do přijímače a čte to jen systém: potom můžete vyjmout USB disk a smazat originály.

Pro vaši bezpečnost se příkazy uvnitř konfigurací odstraňují: soubor z internetu nemůže v přijímači spouštět programy.

## Další servery

Soubor poskytovatele platí pro jeden server. Pro další: MODRÉ na VPN, potom Zvolit jiný server.

Zvolte zemi a pak server: nejrychlejší je nahoře. Přidá se nová VPN se stejným přihlášením nebo klíčem a stará zůstane.

Funguje s CyberGhost, Proton, NordVPN, Surfshark, Mullvad a IVPN. U ostatních stáhněte z webu další soubor a importujte ho.

S bezplatným účtem Proton se zobrazí jen bezplatné servery: jeho klíč ostatní neotevře.

Seznamy pocházejí z veřejného projektu gluetun-servers na GitHubu a obnovují se jednou týdně.

## Weby

Můžete zvolit, co půjde přes VPN: vše, jen některé weby, nebo vše kromě některých webů.

MODRÉ na VPN, potom Weby používající tuto VPN. ZELENÉ přidá web, OK na prvním řádku změní volbu.

Delší seznamy: napište je do textového souboru, jeden web na řádek, zkopírujte do /tmp nebo na USB a stiskněte ŽLUTÉ.

Jen s některými weby si kanály a vše ostatní zachovají plnou rychlost linky. Když VPN vypadne, tyto weby se zastaví: nikdy nepoužijí běžnou linku.

MODRÉ zjistí, kudy jde každý web. Streamovací služba často používá více webů: když se video nespustí, některý v seznamu chybí.

Aplikace, které nepoužívají DNS přijímače, seznam ignorují.

## Nastavení

Připojit při startu: po zapnutí přijímače se naposledy použitá VPN připojí sama.

Servery DNS: "Z VPN" je nejbezpečnější volba. "Vlastní" použije dvě zadané adresy. "Neměnit" ponechá servery vaší sítě a poskytovatel internetu uvidí, které stránky otevíráte.

Zobrazit veřejnou adresu: zeptá se ipinfo.io (nebo ip-api.com), jakou adresu vidí internet. Vypněte, pokud tento dotaz nechcete.

Změny DNS platí od příštího připojení.

Restartovat streaming: když se VPN připojí nebo odpojí, sledovaný internetový kanál se sám spustí znovu s novou adresou.

Upozornění na obrazovce: při sledování TV oznámí, když VPN vypadne a když se vrátí.

Ladicí protokol: zapisuje vše, co plugin a OpenVPN dělají. Zapněte jen při hledání potíží. Jména a hesla se nikdy nezapisují.

Složka protokolů: kam se ukládají protokoly a zprávy. Chybí-li disk, použije se /tmp.

## Testy a podrobnosti

Test rychlosti: ZELENÉ měří stahování, odesílání a ping. MODRÉ porovná linku bez VPN a s VPN a pak vše vrátí zpět.

Podrobnosti připojení: veřejná a místní adresa, tunel, šifrování, certifikáty, DNS a provoz, obnovované každé 2 sekundy.

Test soukromí: ověří adresu viditelnou pro weby, cestu provozu, servery DNS a IPv6. Poprvé jej udělejte bez VPN: plugin se tak naučí poznat vašeho poskytovatele.

Ping: pokud to jde, měří se skutečným paketem OpenVPN. Chybí-li číslo, server na testy neodpovídá, ale může fungovat.

## Potíže

Přihlášení odmítnuto: zkontrolujte jméno a heslo (MODRÉ), i velká písmena, a zda je předplatné aktivní.

Server není dostupný: zkuste jiný server nebo konfiguraci TCP místo UDP.

WireGuard neodpovídá: klíč mohl vypršet nebo se změnil server. Stáhněte nový soubor od poskytovatele. Některé sítě ho blokují: zkuste OpenVPN s TCP.

Název serveru nenalezen: přijímač nemá internet nebo jeho DNS neodpovídá. Odpojte VPN a zkontrolujte síť.

Neplatný certifikát: zkontrolujte datum a čas přijímače a stáhněte soubory od poskytovatele znovu.

Připojeno, ale pomalé: vyberte bližší server. Šifrování je pro starší přijímače náročné.

Kanály nebo karty s VPN nefungují: poskytovatel služby může adresy VPN blokovat. Odpojte VPN a zkuste to znovu.

Testy > Protokoly a zpráva: MODRÉ připraví soubor bez adres a jmen pro dotaz na fóru.
