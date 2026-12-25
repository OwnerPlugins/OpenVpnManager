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

ŻÓŁTY: ping serwerów. NIEBIESKI: inne serwery, strony, logowanie, zmiana nazwy i usuwanie zaznaczonej VPN, dzienniki.

EXIT: zamyka to okno, VPN pozostaje połączony.

INFO: wersja, aktualizacje i jak wesprzeć projekt.

Kolory tarczy: zielony połączony, żółty łączenie, czerwony błąd, szary wyłączony.

## Importowanie

Przeszukiwane są /tmp, USB, dysk twardy, /media/hdd/vpn i /etc/openvpn. NIEBIESKI: wybór innego folderu.

OK zaznacza plik, ŻÓŁTY wszystkie, ZIELONY importuje. Gdy nic nie zaznaczono, ZIELONY importuje podświetlony plik.

WireGuard potrzebuje tylko pliku .conf: bez nazwy użytkownika i hasła, klucz jest w środku.

Certyfikaty i klucze muszą być w tym samym folderze co plik .ovpn albo w tym samym archiwum zip.

Aby zaimportować także dane logowania, dodaj plik tekstowy pass.file: nazwa użytkownika w pierwszym wierszu, hasło w drugim.

Wszystko jest kopiowane do dekodera i dostępne tylko dla systemu: potem możesz wyjąć pamięć USB i usunąć oryginały.

Dla bezpieczeństwa polecenia zawarte w konfiguracjach są usuwane: plik z internetu nie może uruchamiać programów na dekoderze.

## Inne serwery

Plik od dostawcy działa z jednym serwerem. Aby mieć inne: NIEBIESKI na VPN, potem Wybierz inny serwer.

Wybierz kraj, potem serwer: najszybszy jest na górze. Zostanie dodana nowa VPN z tym samym logowaniem lub kluczem, a stara pozostanie.

Działa z CyberGhost, Proton, NordVPN, Surfshark, Mullvad i IVPN. Dla innych pobierz kolejny plik ze strony i zaimportuj go.

Przy darmowym koncie Proton widać tylko darmowe serwery: jego klucz nie otwiera pozostałych.

Listy pochodzą z publicznego projektu gluetun-servers na GitHubie i są odświeżane raz w tygodniu.

## Strony

Możesz wybrać, co idzie przez VPN: wszystko, tylko niektóre strony albo wszystko oprócz niektórych stron.

NIEBIESKI na VPN, potem Strony używające tej VPN. ZIELONY dodaje stronę, OK w pierwszym wierszu zmienia wybór.

Dłuższe listy: zapisz je w pliku tekstowym, jedna strona w wierszu, skopiuj do /tmp lub na USB i naciśnij ŻÓŁTY.

Przy wybranych stronach kanały i cała reszta zachowują pełną prędkość łącza. Gdy VPN padnie, te strony się zatrzymają: nigdy nie użyją zwykłego łącza.

NIEBIESKI sprawdza, którędy idzie każda strona. Serwis streamingowy często używa kilku stron: jeśli film nie startuje, którejś brakuje na liście.

Aplikacje, które nie używają DNS dekodera, pomijają listę.

## Ustawienia

Łącz przy starcie: po uruchomieniu dekodera ostatnio używany VPN połączy się sam.

Serwery DNS: "Z VPN" to najbezpieczniejszy wybór. "Własne" używa dwóch wpisanych adresów. "Nie zmieniaj" zostawia serwery twojej sieci, a dostawca internetu widzi, jakie strony otwierasz.

Pokaż adres publiczny: pyta ipinfo.io (lub ip-api.com), jaki adres widzi internet. Wyłącz, jeśli nie chcesz tego zapytania.

Zmiany DNS działają od następnego połączenia.

Uruchom streaming ponownie: gdy VPN łączy się lub rozłącza, oglądany kanał internetowy sam startuje od nowa z nowym adresem.

Powiadomienia na ekranie: podczas oglądania TV informuje, gdy VPN się zerwie i gdy wróci.

Dziennik debugowania: zapisuje wszystko, co robią wtyczka i OpenVPN. Włączaj tylko do szukania problemu. Nazwy użytkowników i hasła nigdy nie są zapisywane.

Folder dzienników: miejsce zapisu dzienników i raportów. Gdy brakuje dysku, używany jest /tmp.

## Testy i szczegóły

Test prędkości: ZIELONY mierzy pobieranie, wysyłanie i ping. NIEBIESKI porównuje łącze bez VPN i z VPN, a potem przywraca poprzedni stan.

Szczegóły połączenia: adres publiczny i lokalny, tunel, szyfrowanie, certyfikaty, DNS i ruch, odświeżane co 2 sekundy.

Test prywatności: sprawdza adres widoczny dla stron, drogę ruchu, serwery DNS i IPv6. Za pierwszym razem zrób go bez VPN: wtyczka nauczy się rozpoznawać twojego dostawcę.

Ping: w miarę możliwości mierzony prawdziwym pakietem OpenVPN. Brak liczby oznacza, że serwer nie odpowiada na testy, ale może działać.

## Problemy

Logowanie odrzucone: sprawdź nazwę użytkownika i hasło (NIEBIESKI), także wielkie litery, oraz czy abonament jest aktywny.

Serwer nieosiągalny: spróbuj innego serwera albo konfiguracji TCP zamiast UDP.

WireGuard nie odpowiada: klucz mógł wygasnąć albo serwer się zmienił. Pobierz nowy plik od dostawcy. Niektóre sieci go blokują: spróbuj OpenVPN z TCP.

Nie znaleziono nazwy serwera: dekoder nie ma internetu lub jego DNS nie odpowiada. Rozłącz i sprawdź sieć.

Nieprawidłowy certyfikat: sprawdź datę i godzinę dekodera, a potem pobierz pliki od dostawcy ponownie.

Połączono, ale wolno: wybierz bliższy serwer. Szyfrowanie mocno obciąża starsze dekodery.

Kanały lub karty nie działają z VPN: dostawca usługi może blokować adresy VPN. Rozłącz i spróbuj ponownie.

Testy > Dzienniki i raport: NIEBIESKI przygotuje plik bez adresów i nazw, aby poprosić o pomoc na forum.
