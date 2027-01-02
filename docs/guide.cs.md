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

Klávesa 0: změří ping a připojí nejrychlejší VPN, z oblíbených, pokud máš aspoň dvě. MODRÉ označí oblíbenou: zůstane nahoře v seznamu, s hvězdou.

Pauza: MODRÉ na připojené VPN. Po zvolených minutách se sama vrátí.

ŽLUTÉ: ping serverů. MODRÉ: další servery, weby, přihlášení, přejmenování a smazání označené VPN, protokoly.

EXIT: zavře toto okno, VPN zůstane připojená.

INFO: verze, aktualizace a jak podpořit projekt.

Barvy štítu: zelená připojeno, žlutá připojování, červená chyba, šedá vypnuto.

## Importování

Prohledává se /tmp, USB, pevný disk, /media/hdd/vpn a /etc/openvpn. MODRÉ: vybrat jinou složku.

Z telefonu nebo PC: první řádek karty Importovat. Naskenuj telefonem kód na TV, nebo napiš adresu do prohlížeče PC. Vyber soubory, vlož jméno a heslo a odešli. Stránka funguje jen v domácí síti a jen dokud je její okno otevřené na TV.

OK označí soubor, ŽLUTÉ všechny, ZELENÉ importuje. Není-li nic označeno, ZELENÉ importuje vybraný soubor.

WireGuard potřebuje jen svůj soubor .conf: žádné jméno ani heslo, klíč je uvnitř.

Certifikáty a klíče musí být ve stejné složce jako soubor .ovpn, nebo ve stejném zipu.

Chcete-li importovat i přihlášení, přidejte textový soubor login.txt: jméno na prvním řádku, heslo na druhém.

Vše se zkopíruje do přijímače a čte to jen systém: potom můžete vyjmout USB disk a smazat originály.

Pro vaši bezpečnost se příkazy uvnitř konfigurací odstraňují: soubor z internetu nemůže v přijímači spouštět programy.

## Další servery

Soubor poskytovatele platí pro jeden server. Pro další: MODRÉ na VPN, potom Zvolit jiný server.

Zvolte zemi a pak server: nejrychlejší je nahoře. Přidá se nová VPN se stejným přihlášením nebo klíčem a stará zůstane.

Funguje s CyberGhost, Proton, NordVPN, Surfshark, Mullvad a IVPN. U ostatních stáhněte z webu další soubor a importujte ho.

NordVPN: importujte soubor WireGuard ze svého účtu, nebo otevřete import z telefonu či PC a vložte přístupový token: plugin sám přidá nejbližší server.

S bezplatným účtem Proton se zobrazí jen bezplatné servery: jeho klíč ostatní neotevře.

Seznamy pocházejí z veřejného projektu gluetun-servers na GitHubu a obnovují se jednou týdně.

## Weby

Můžete zvolit, co půjde přes VPN: vše, jen některé weby, nebo vše kromě některých webů.

MODRÉ na VPN, potom Weby používající tuto VPN. ZELENÉ přidá weby, OK na prvním řádku změní volbu.

Delší seznamy: napište je do textového souboru, jeden web na řádek, a zkopírujte do /tmp nebo na USB. ŽLUTÉ uloží váš seznam stejně, ke sdílení.

Jen s některými weby si kanály a vše ostatní zachovají plnou rychlost linky. Když VPN vypadne, tyto weby se zastaví: nikdy nepoužijí běžnou linku.

MODRÉ zjistí, kudy jde každý web. Streamovací služba často používá více webů: když se video nespustí, některý v seznamu chybí.

Aplikace, které nepoužívají DNS přijímače, seznam ignorují.

## Najít weby

Video na internetu používá více webů a obvykle znáte jen část. Plugin je najde za vás: 10 minut zapisuje každý web, na který se přijímač ptá.

1. Pokud video funguje jen s VPN, nejdřív ji připojte, pro veškerý provoz.

2. MODRÉ na VPN, Weby používající tuto VPN, ZELENÉ, Najít podle videa, Ano.

3. Zavřete plugin a teď spusťte video. Pokud už bylo otevřené, zavřete ho a otevřete znovu: na weby se ptá jen na začátku. Stačí půl minuty.

4. Vraťte se do stejného okna a stiskněte ZELENÉ. Nahoře jsou poslední weby: OK označí správné, ZELENÉ je přidá.

Které? Název služby a ty se slovy jako video, cdn, live nebo stream. Příklad, video z YouTube: youtube.com, googlevideo.com a ytimg.com.

Které ne? Pikony, EPG, počasí, aktualizace přijímače: jen se objevily ve stejných minutách.

5. Opusťte okno: VPN se znovu připojí s novým seznamem. Zkuste video. Když se nespustí, některý web chybí: hledání zopakujte.

6. Když to funguje, ŽLUTÉ uloží seznam do textového souboru: sdílejte ho, ostatní pak nemusí hledat.

Nefunguje se satelitními kanály a filmy na disku: nepoužívají internet.

## Kanály

Internetový kanál může sám zapnout VPN: otevřete kanál, potom MODRÉ na VPN, Kanály, které zapnou tuto VPN a ZELENÉ.

Můžete zvolit jen tento kanál nebo všechny ze stejného serveru. Když ho opustíte, VPN se vypne nebo se vrátí ta předchozí.

Může to být i celý buket: platí i kanály přidané později.

Opak: MODRÉ, Kanály bez VPN. Když sleduješ některý z těchto kanálů, je VPN vypnutá pro celý přijímač, pak se vrátí.

## Nastavení

Připojit při startu: po zapnutí přijímače se naposledy použitá VPN připojí sama.

Servery DNS: "Z VPN" je nejbezpečnější volba. "Vlastní" použije dvě zadané adresy. "Neměnit" ponechá servery vaší sítě a poskytovatel internetu uvidí, které stránky otevíráte.

Zobrazit veřejnou adresu: zeptá se ipinfo.io (nebo ip-api.com), jakou adresu vidí internet. Vypněte, pokud tento dotaz nechcete.

Změny DNS platí od příštího připojení.

Restartovat streaming: když se VPN připojí nebo odpojí, sledovaný internetový kanál se sám spustí znovu s novou adresou.

Zastavit internet, když VPN spadne: nic nejde ven běžnou linkou, dokud se VPN nevrátí. Domácí síť funguje dál. Internet znovu otevřeš: MODRÉ, první řádek, nebo odpoj VPN.

VPN podle hodin: VPN se v tyto hodiny sama zapne a vypne. VLEVO / VPRAVO: 15 minut, OK: seznam hodin. Když ji vypneš ručně, zůstane vypnutá do příště; pokud už byla zapnutá, na konci zůstane zapnutá.

Vypnout VPN v pohotovosti: vypne se, když přijímač přejde do pohotovosti, a vrátí se po zapnutí. Během nahrávání zůstává zapnutá a minutu před časovačem je připravená. V pohotovosti přijímač používá běžnou linku.

Upozornění na obrazovce: při sledování TV oznámí, když VPN vypadne a když se vrátí.

Ladicí protokol: zapisuje vše, co plugin a OpenVPN dělají. Zapněte jen při hledání potíží. Jména a hesla se nikdy nezapisují.

Složka protokolů: kam se ukládají protokoly a zprávy. Chybí-li disk, použije se /tmp.

## Záloha

Nastavení, Uložit vše na USB: VPN, přihlášení, weby, kanály a nastavení jdou do jednoho souboru. Po nové image nainstalujte plugin a zvolte Obnovit zálohu.

Soubor obsahuje vaše hesla a klíče: nechte si ho pro sebe a nikdy ho nezveřejňujte.

## Testy a podrobnosti

Test rychlosti: ZELENÉ měří stahování, odesílání a ping. MODRÉ porovná linku bez VPN a s VPN a pak vše vrátí zpět.

Podrobnosti připojení: veřejná a místní adresa, tunel, šifrování, certifikáty, DNS a provoz, obnovované každé 2 sekundy.

Test soukromí: ověří adresu viditelnou pro weby, cestu provozu, servery DNS a IPv6. Poprvé jej udělejte bez VPN: plugin se tak naučí poznat vašeho poskytovatele.

Ping: pokud to jde, měří se skutečným paketem OpenVPN. Chybí-li číslo, server na testy neodpovídá, ale může fungovat.

## Přístup zvenku

Jiná VPN, používaná jen pro vstup do tohoto přijímače zvenku, zůstane zapnutá spolu s VPN pluginu. Pokud bere veškerý provoz, obě spolu běžet nemohou. První zkoušku udělej z domova.

Funguje s OpenVPN i WireGuard, v každém režimu webů. Server druhé VPN je vždy dosažen běžnou linkou: může se spustit později, restartovat nebo zůstat zapnutá, když VPN pluginu spadla a internet stojí.

Pokud druhá VPN bere veškerý provoz, plugin se zeptá, co dělat. První volba je pro vstup zvenku: obě zůstanou zapnuté, druhá nese jen svou vlastní síť a internet jde přes VPN pluginu.

Je-li tento přijímač sám VPN server, odpovědi ven se mohou ztratit ve VPN pluginu: jednou se zeptá na potvrzení. S "Jen tyto weby" problém není.

Zkoušej to telefonem přes mobilní data, ne přes domácí Wi-Fi.

## Potíže

Přihlášení odmítnuto: zkontrolujte jméno a heslo (MODRÉ), i velká písmena, a zda je předplatné aktivní.

Server není dostupný: zkuste jiný server nebo konfiguraci TCP místo UDP.

WireGuard neodpovídá: klíč mohl vypršet nebo se změnil server. Stáhněte nový soubor od poskytovatele. Některé sítě ho blokují: zkuste OpenVPN s TCP.

Název serveru nenalezen: přijímač nemá internet nebo jeho DNS neodpovídá. Odpojte VPN a zkontrolujte síť.

Neplatný certifikát: zkontrolujte datum a čas přijímače a stáhněte soubory od poskytovatele znovu.

IPv6: s WireGuard jde do VPN, když má konfigurace adresu IPv6 a veškerý provoz používá VPN. Server jen s adresou IPv6 potřebuje IPv6 i na tvé lince.

IPv6 ve VPN: jen pro WireGuard. Při "Ne" VPN používá IPv6 jen tehdy, když ho má vaše linka, takže nic neodchází bez ochrany. Zvolte "Ano", chcete-li ho mít i tehdy, když ho linka nemá. Platí od příštího připojení.

Připojeno, ale pomalé: vyberte bližší server. Šifrování je pro starší přijímače náročné.

Kanály nebo karty s VPN nefungují: poskytovatel služby může adresy VPN blokovat. Odpojte VPN a zkuste to znovu.

Testy > Protokoly a zpráva: MODRÉ připraví soubor bez adres a jmen pro dotaz na fóru.
