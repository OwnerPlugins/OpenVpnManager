# OpenVpnManager

## Pierwsze kroki

VPN przesyła ruch internetowy tego dekodera szyfrowanym tunelem do wybranego serwera. OpenVpnManager obsługuje konfiguracje OpenVPN (.ovpn lub .conf) i WireGuard (.conf), czyli pliki od dostawcy VPN lub z routera.

1. Skopiuj pliki do /tmp lub na pamięć USB: .ovpn z certyfikatami, .conf WireGuard albo zip od dostawcy.

2. Otwórz kartę Importuj (klawisz 2 lub CH+): pliki znajdą się same. Zaznacz wybrane i naciśnij ZIELONY.

3. Na żądanie wpisz nazwę użytkownika i hasło. U wielu dostawców NIE są to dane ze strony: poszukaj na swoim koncie "OpenVPN" lub "konfiguracja ręczna".

4. Wybierz VPN i naciśnij OK. Gdy tarcza jest zielona, połączenie działa.

## Ekran główny

Po lewej: twoje VPN. Po prawej: połączenie, adres widoczny w internecie i jego kraj.

OK / ZIELONY: łączy lub rozłącza zaznaczony VPN. Jeśli inny jest aktywny, najpierw zostanie zamknięty.

Karty u góry: CH+ / CH- lub klawisze 1 - 4. Moje VPN, Importuj, Testy, Ustawienia.

Klawisz 0: mierzy ping i łączy najszybszy VPN, spośród ulubionych, jeśli masz co najmniej dwa. NIEBIESKI oznacza ulubiony: zostaje na górze listy, z gwiazdką.

Pauza: NIEBIESKI na połączonym VPN. Po wybranych minutach wraca sam.

ŻÓŁTY: ping serwerów. NIEBIESKI: inne serwery, strony, logowanie, zmiana nazwy i usuwanie zaznaczonej VPN, dzienniki.

EXIT: zamyka to okno, VPN pozostaje połączony.

INFO: wersja, aktualizacje i jak wesprzeć projekt.

Kolory tarczy: zielony połączony, żółty łączenie, czerwony błąd, szary wyłączony.

## Importowanie

Przeszukiwane są /tmp, USB, dysk twardy, /media/hdd/vpn i /etc/openvpn. NIEBIESKI: wybór innego folderu.

Z telefonu lub PC: pierwszy wiersz karty Importuj. Zeskanuj telefonem kod z TV albo wpisz adres w przeglądarce PC. Wybierz pliki, wklej nazwę użytkownika i hasło i wyślij. Strona działa tylko w sieci domowej i tylko gdy jej okno jest otwarte na TV.

OK zaznacza plik, ŻÓŁTY wszystkie, ZIELONY importuje. Gdy nic nie zaznaczono, ZIELONY importuje podświetlony plik.

WireGuard potrzebuje tylko pliku .conf: bez nazwy użytkownika i hasła, klucz jest w środku.

Certyfikaty i klucze muszą być w tym samym folderze co plik .ovpn albo w tym samym archiwum zip.

Aby zaimportować także dane logowania, dodaj plik tekstowy login.txt: nazwa użytkownika w pierwszym wierszu, hasło w drugim.

Wszystko jest kopiowane do dekodera i dostępne tylko dla systemu: potem możesz wyjąć pamięć USB i usunąć oryginały.

Dla bezpieczeństwa polecenia zawarte w konfiguracjach są usuwane: plik z internetu nie może uruchamiać programów na dekoderze.

## Inne serwery

Plik od dostawcy działa z jednym serwerem. Aby mieć inne: NIEBIESKI na VPN, potem Wybierz inny serwer.

Wybierz kraj, potem serwer: najszybszy jest na górze. Zostanie dodana nowa VPN z tym samym logowaniem lub kluczem, a stara pozostanie.

Działa z CyberGhost, Proton, NordVPN, Surfshark, Mullvad i IVPN. Dla innych pobierz kolejny plik ze strony i zaimportuj go.

NordVPN: zaimportuj plik WireGuard ze swojego konta albo otwórz import z telefonu lub komputera i wklej token dostępu: wtyczka sama doda najbliższy serwer.

Przy darmowym koncie Proton widać tylko darmowe serwery: jego klucz nie otwiera pozostałych.

Listy pochodzą z publicznego projektu gluetun-servers na GitHubie i są odświeżane raz w tygodniu.

## Strony

Możesz wybrać, co idzie przez VPN: wszystko, tylko niektóre strony albo wszystko oprócz niektórych stron.

NIEBIESKI na VPN, potem Strony używające tej VPN. ZIELONY dodaje strony, OK w pierwszym wierszu zmienia wybór.

Dłuższe listy: zapisz je w pliku tekstowym, jedna strona w wierszu, i skopiuj do /tmp lub na USB. ŻÓŁTY zapisuje twoją listę tak samo, aby ją udostępnić.

Przy wybranych stronach kanały i cała reszta zachowują pełną prędkość łącza. Gdy VPN padnie, te strony się zatrzymają: nigdy nie użyją zwykłego łącza.

NIEBIESKI sprawdza, którędy idzie każda strona. Serwis streamingowy często używa kilku stron: jeśli film nie startuje, którejś brakuje na liście.

Aplikacje, które nie używają DNS dekodera, pomijają listę.

## Znajdź strony

Film w internecie używa kilku stron, a zwykle zna się tylko część. Wtyczka znajdzie je za ciebie: przez 10 min zapisuje każdą stronę, o którą pyta dekoder.

1. Jeśli film działa tylko z VPN, najpierw ją połącz, dla całego ruchu.

2. NIEBIESKI na VPN, Strony używające tej VPN, ZIELONY, Znajdź je przez film, Tak.

3. Zamknij wtyczkę i uruchom teraz film. Jeśli był już otwarty, zamknij go i otwórz ponownie: strony są pytane tylko na początku. Wystarczy pół minuty.

4. Wróć do tego samego okna i naciśnij ZIELONY. Na górze są ostatnio pytane strony: OK zaznacza właściwe, ZIELONY je dodaje.

Które? Nazwę serwisu i te ze słowami jak video, cdn, live lub stream. Przykład, film z YouTube: youtube.com, googlevideo.com i ytimg.com.

Których nie? Pikony, EPG, pogoda, aktualizacje dekodera: tylko były pytane w tych samych minutach.

5. Wyjdź z okna: VPN połączy się ponownie z nową listą. Sprawdź film. Jeśli nie startuje, brakuje strony: powtórz szukanie.

6. Gdy działa, ŻÓŁTY zapisuje listę w pliku tekstowym: udostępnij ją, aby inni nie musieli szukać.

Nie działa z kanałami satelitarnymi i filmami na dysku: nie używają internetu.

## Kanały

Kanał internetowy może sam włączyć VPN: otwórz kanał, potem NIEBIESKI na VPN, Kanały włączające tę VPN i ZIELONY.

Możesz wybrać tylko ten kanał albo wszystkie z tego samego serwera. Gdy go opuścisz, VPN się wyłączy albo wróci poprzednia.

Może to być też cały bukiet: liczą się także kanały dodane później.

Odwrotnie: NIEBIESKI, Kanały bez VPN. Gdy oglądasz jeden z tych kanałów, VPN jest wyłączony dla całego dekodera, potem wraca.

## Ustawienia

Łącz przy starcie: po uruchomieniu dekodera ostatnio używany VPN połączy się sam.

Serwery DNS: "Z VPN" to najbezpieczniejszy wybór. "Własne" używa dwóch wpisanych adresów. "Nie zmieniaj" zostawia serwery twojej sieci, a dostawca internetu widzi, jakie strony otwierasz.

Pokaż adres publiczny: pyta ipinfo.io (lub ip-api.com), jaki adres widzi internet. Wyłącz, jeśli nie chcesz tego zapytania.

Zmiany DNS działają od następnego połączenia.

Uruchom streaming ponownie: gdy VPN łączy się lub rozłącza, oglądany kanał internetowy sam startuje od nowa z nowym adresem.

Zatrzymaj internet, gdy VPN padnie: nic nie wychodzi zwykłym łączem, dopóki VPN nie wróci. Sieć domowa działa dalej. Aby otworzyć internet: NIEBIESKI, pierwszy wiersz, albo rozłącz VPN.

VPN o stałych porach: VPN sam włącza się i wyłącza o tych porach. LEWO / PRAWO: 15 minut, OK: lista godzin. Wyłączony ręcznie zostaje wyłączony do następnego razu; jeśli był już włączony, na końcu zostaje włączony.

Wyłącz VPN w czuwaniu: wyłącza się, gdy dekoder przechodzi w czuwanie, i wraca po włączeniu. Podczas nagrań zostaje włączony, a minutę przed timerem jest gotowy. W czuwaniu dekoder używa zwykłego łącza.

Powiadomienia na ekranie: podczas oglądania TV informuje, gdy VPN się zerwie i gdy wróci.

Dziennik debugowania: zapisuje wszystko, co robią wtyczka i OpenVPN. Włączaj tylko do szukania problemu. Nazwy użytkowników i hasła nigdy nie są zapisywane.

Folder dzienników: miejsce zapisu dzienników i raportów. Gdy brakuje dysku, używany jest /tmp.

## Kopia zapasowa

Ustawienia, Zapisz wszystko na USB: VPN, logowania, strony, kanały i ustawienia trafiają do jednego pliku. Po nowym obrazie zainstaluj wtyczkę i wybierz Przywróć kopię.

Plik zawiera twoje hasła i klucze: zachowaj go dla siebie i nigdy nie publikuj.

## Testy i szczegóły

Test prędkości: ZIELONY mierzy pobieranie, wysyłanie i ping. NIEBIESKI porównuje łącze bez VPN i z VPN, a potem przywraca poprzedni stan.

Szczegóły połączenia: adres publiczny i lokalny, tunel, szyfrowanie, certyfikaty, DNS i ruch, odświeżane co 2 sekundy.

Test prywatności: sprawdza adres widoczny dla stron, drogę ruchu, serwery DNS i IPv6. Za pierwszym razem zrób go bez VPN: wtyczka nauczy się rozpoznawać twojego dostawcę.

Ping: w miarę możliwości mierzony prawdziwym pakietem OpenVPN. Brak liczby oznacza, że serwer nie odpowiada na testy, ale może działać.

## Dostęp z zewnątrz

Inny VPN, używany tylko do wejścia do tego dekodera z zewnątrz, zostaje włączony razem z VPN wtyczki. Jeśli przejmuje cały ruch, oba nie mogą działać razem. Pierwszą próbę zrób w domu.

Działa z OpenVPN i WireGuard, w każdym trybie stron. Serwer drugiego VPN jest zawsze osiągany zwykłym łączem: może wystartować później, uruchomić się ponownie lub zostać włączony, gdy VPN wtyczki padł, a internet jest zatrzymany.

Jeśli drugi VPN przejmuje cały ruch, wtyczka pyta, co zrobić. Pierwszy wybór jest dla wchodzących z zewnątrz: oba zostają włączone, drugi obsługuje tylko własną sieć, a internet idzie przez VPN wtyczki.

Jeśli ten dekoder sam jest serwerem VPN, odpowiedzi na zewnątrz mogą zginąć w VPN wtyczki: pyta o potwierdzenie, tylko raz. Przy "Tylko te strony" nie ma problemu.

Do próby użyj telefonu na danych komórkowych, nie w domowym Wi-Fi.

## Problemy

Logowanie odrzucone: sprawdź nazwę użytkownika i hasło (NIEBIESKI), także wielkie litery, oraz czy abonament jest aktywny.

Serwer nieosiągalny: spróbuj innego serwera albo konfiguracji TCP zamiast UDP.

WireGuard nie odpowiada: klucz mógł wygasnąć albo serwer się zmienił. Pobierz nowy plik od dostawcy. Niektóre sieci go blokują: spróbuj OpenVPN z TCP.

Nie znaleziono nazwy serwera: dekoder nie ma internetu lub jego DNS nie odpowiada. Rozłącz i sprawdź sieć.

Nieprawidłowy certyfikat: sprawdź datę i godzinę dekodera, a potem pobierz pliki od dostawcy ponownie.

IPv6: z WireGuard idzie przez VPN, gdy konfiguracja ma adres IPv6 i cały ruch używa VPN. Serwer tylko z adresem IPv6 wymaga IPv6 także na Twoim łączu.

IPv6 w VPN: tylko dla WireGuard. Przy "Nie" VPN używa IPv6 tylko wtedy, gdy ma go twoje łącze, więc nic nie wychodzi bez ochrony. Wybierz "Tak", aby mieć go także wtedy, gdy łącze go nie ma. Działa od następnego połączenia.

Połączono, ale wolno: wybierz bliższy serwer. Szyfrowanie mocno obciąża starsze dekodery.

Kanały lub karty nie działają z VPN: dostawca usługi może blokować adresy VPN. Rozłącz i spróbuj ponownie.

Testy > Dzienniki i raport: NIEBIESKI przygotuje plik bez adresów i nazw, aby poprosić o pomoc na forum.
