# OpenVpnManager

## Začínáme

VPN posílá internetový provoz tohoto přijímače šifrovaným tunelem na server, který si zvolíte. OpenVpnManager pracuje s konfiguracemi OpenVPN, tedy se soubory .ovpn nebo .conf od poskytovatele VPN nebo z vašeho routeru.

1. Zkopírujte soubory do /tmp nebo na USB disk: soubor .ovpn s certifikáty, nebo zip od poskytovatele.

2. Stiskněte ŽLUTÉ (Importovat): soubory se najdou samy. Označte ty, které chcete, a stiskněte ZELENÉ.

3. Pokud je to potřeba, zadejte jméno a heslo. U mnoha poskytovatelů to NEJSOU údaje z webu: hledejte ve svém účtu "OpenVPN" nebo "ruční nastavení".

4. Vyberte VPN a stiskněte OK. Když je štít zelený, jste připojeni.

## Hlavní obrazovka

Vlevo: vaše VPN. Vpravo: připojení, adresa viditelná z internetu a její země.

OK / ZELENÉ: připojí nebo odpojí vybranou VPN. Je-li aktivní jiná, nejprve se ukončí.

ŽLUTÉ: import nových konfigurací.

MODRÉ: nastavení.

MENU: přihlášení, přejmenování, smazání, protokol připojení, průvodce, informace.

EXIT: zavře toto okno, VPN zůstane připojená.

INFO: verze, aktualizace a jak podpořit projekt.

Barvy štítu: zelená připojeno, žlutá připojování, červená chyba, šedá vypnuto.

## Importování

Prohledává se /tmp, USB, pevný disk, /media/hdd/vpn a /etc/openvpn. MODRÉ: vybrat jinou složku.

OK označí soubor, ŽLUTÉ všechny, ZELENÉ importuje. Není-li nic označeno, ZELENÉ importuje vybraný soubor.

Certifikáty a klíče musí být ve stejné složce jako soubor .ovpn, nebo ve stejném zipu.

Chcete-li importovat i přihlášení, přidejte textový soubor pass.file: jméno na prvním řádku, heslo na druhém.

Vše se zkopíruje do přijímače a čte to jen systém: potom můžete vyjmout USB disk a smazat originály.

Pro vaši bezpečnost se příkazy uvnitř konfigurací odstraňují: soubor z internetu nemůže v přijímači spouštět programy.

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

Na hlavní obrazovce: 1 test rychlosti, 2 podrobnosti připojení, 3 test soukromí, 4 ping serverů.

Test rychlosti: ZELENÉ měří stahování, odesílání a ping. MODRÉ porovná linku bez VPN a s VPN a pak vše vrátí zpět.

Podrobnosti připojení: veřejná a místní adresa, tunel, šifrování, certifikáty, DNS a provoz, obnovované každé 2 sekundy.

Test soukromí: ověří adresu viditelnou pro weby, cestu provozu, servery DNS a IPv6. Poprvé jej udělejte bez VPN: plugin se tak naučí poznat vašeho poskytovatele.

Ping: pokud to jde, měří se skutečným paketem OpenVPN. Chybí-li číslo, server na testy neodpovídá, ale může fungovat.

## Potíže

Přihlášení odmítnuto: zkontrolujte jméno a heslo (MENU) včetně velkých písmen a zda je předplatné aktivní.

Server není dostupný: zkuste jiný server nebo konfiguraci TCP místo UDP.

Název serveru nenalezen: přijímač nemá internet nebo jeho DNS neodpovídá. Odpojte VPN a zkontrolujte síť.

Neplatný certifikát: zkontrolujte datum a čas přijímače a stáhněte soubory od poskytovatele znovu.

Připojeno, ale pomalé: vyberte bližší server. Šifrování je pro starší přijímače náročné.

Kanály nebo karty s VPN nefungují: poskytovatel služby může adresy VPN blokovat. Odpojte VPN a zkuste to znovu.

MENU > Protokoly a zpráva: MODRÉ připraví soubor bez adres a jmen pro žádost o pomoc na fóru.
