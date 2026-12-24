# OpenVpnManager

## Pierwsze kroki

VPN kieruje ruch internetowy tego dekodera przez szyfrowany tunel do wybranego serwera. OpenVpnManager korzysta z konfiguracji OpenVPN, czyli plików .ovpn lub .conf od dostawcy VPN albo z routera.

1. Skopiuj pliki do /tmp lub na pamięć USB: plik .ovpn z certyfikatami albo archiwum zip od dostawcy.

2. Naciśnij ŻÓŁTY (Importuj): pliki zostaną znalezione automatycznie. Zaznacz wybrane i naciśnij ZIELONY.

3. Na żądanie wpisz nazwę użytkownika i hasło. U wielu dostawców NIE są to dane ze strony: poszukaj na swoim koncie "OpenVPN" lub "konfiguracja ręczna".

4. Wybierz VPN i naciśnij OK. Gdy tarcza jest zielona, połączenie działa.

## Ekran główny

Po lewej: twoje VPN. Po prawej: połączenie, adres widoczny w internecie i jego kraj.

OK / ZIELONY: łączy lub rozłącza zaznaczony VPN. Jeśli inny jest aktywny, najpierw zostanie zamknięty.

ŻÓŁTY: import nowych konfiguracji.

NIEBIESKI: ustawienia.

MENU: dane logowania, zmiana nazwy, usuwanie, dziennik połączenia, przewodnik, informacje.

EXIT: zamyka to okno, VPN pozostaje połączony.

INFO: wersja, aktualizacje i jak wesprzeć projekt.

Kolory tarczy: zielony połączony, żółty łączenie, czerwony błąd, szary wyłączony.

## Importowanie

Przeszukiwane są /tmp, USB, dysk twardy, /media/hdd/vpn i /etc/openvpn. NIEBIESKI: wybór innego folderu.

OK zaznacza plik, ŻÓŁTY wszystkie, ZIELONY importuje. Gdy nic nie zaznaczono, ZIELONY importuje podświetlony plik.

Certyfikaty i klucze muszą być w tym samym folderze co plik .ovpn albo w tym samym archiwum zip.

Aby zaimportować także dane logowania, dodaj plik tekstowy pass.file: nazwa użytkownika w pierwszym wierszu, hasło w drugim.

Wszystko jest kopiowane do dekodera i dostępne tylko dla systemu: potem możesz wyjąć pamięć USB i usunąć oryginały.

Dla bezpieczeństwa polecenia zawarte w konfiguracjach są usuwane: plik z internetu nie może uruchamiać programów na dekoderze.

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

Na ekranie głównym: 1 test prędkości, 2 szczegóły połączenia, 3 test prywatności, 4 ping serwerów.

Test prędkości: ZIELONY mierzy pobieranie, wysyłanie i ping. NIEBIESKI porównuje łącze bez VPN i z VPN, a potem przywraca poprzedni stan.

Szczegóły połączenia: adres publiczny i lokalny, tunel, szyfrowanie, certyfikaty, DNS i ruch, odświeżane co 2 sekundy.

Test prywatności: sprawdza adres widoczny dla stron, drogę ruchu, serwery DNS i IPv6. Za pierwszym razem zrób go bez VPN: wtyczka nauczy się rozpoznawać twojego dostawcę.

Ping: w miarę możliwości mierzony prawdziwym pakietem OpenVPN. Brak liczby oznacza, że serwer nie odpowiada na testy, ale może działać.

## Problemy

Logowanie odrzucone: sprawdź nazwę użytkownika i hasło (MENU), także wielkie litery, oraz czy abonament jest aktywny.

Serwer nieosiągalny: spróbuj innego serwera albo konfiguracji TCP zamiast UDP.

Nie znaleziono nazwy serwera: dekoder nie ma internetu lub jego DNS nie odpowiada. Rozłącz i sprawdź sieć.

Nieprawidłowy certyfikat: sprawdź datę i godzinę dekodera, a potem pobierz pliki od dostawcy ponownie.

Połączono, ale wolno: wybierz bliższy serwer. Szyfrowanie mocno obciąża starsze dekodery.

Kanały lub karty nie działają z VPN: dostawca usługi może blokować adresy VPN. Rozłącz i spróbuj ponownie.

MENU > Dzienniki i raport: NIEBIESKI tworzy plik bez adresów i nazw, aby poprosić o pomoc na forum.
