<!-- source: privacy.md sha256:82b0a0546f789d9f5774c02d16fa6ede820332e5cb626ddbf3b859e1e2835d67 -->

# Polityka prywatności { #privacy-policy }

Ten dokument wyjaśnia, jakie dane osobowe przetwarza strona dokumentacji tgforge (tgforge.riadov.app), w jakim celu,
jak długo i jakie masz prawa, zgodnie z art. 13 ogólnego rozporządzenia o ochronie danych (RODO).

## Administrator { #controller }

Riadov Systems Vladyslav Riadov<br>
ul. Jana Ostroroga 1a/28<br>
64-100 Leszno<br>
Polska

NIP: 6972395549<br>
REGON: 526790012<br>
E-mail: [support@riadov.systems](mailto:support@riadov.systems)

## Co jest przetwarzane { #what-is-processed }

Gdy Twoja przeglądarka pobiera stronę lub plik tej witryny, serwer WWW (nginx) zapisuje jeden wiersz w logu dostępu:

- adres IP Twojego urządzenia, tak jak przekazuje go Cloudflare, oraz adresy z nagłówka żądania `X-Forwarded-For`;
- czas żądania;
- wiersz żądania: metodę, żądany adres i protokół;
- kod i rozmiar odpowiedzi;
- stronę odsyłającą, jeśli przeglądarka ją wysyła;
- user agent Twojej przeglądarki.

Nic więcej nie jest zbierane. Strona nie ma kont, formularzy, komentarzy ani reklam. Nie ustawia plików cookie i nie
używa analityki ani śledzenia. Czcionki, skrypty, style i obrazy pochodzą wyłącznie z tej strony, więc Twoja
przeglądarka nie wysyła żądań do stron trzecich. Link do GitHuba w stopce i linki na tej stronie to zwykłe linki,
przeglądarka otwiera je dopiero po kliknięciu.

Przeglądarka może otrzymać strony tylko wtedy, gdy wyśle żądanie ze swoim adresem IP; poza tym nie podajesz żadnych
danych.

## Co jest przechowywane w przeglądarce { #stored-in-your-browser }

`localStorage` Twojej przeglądarki przechowuje dwa ustawienia, tylko na Twoim urządzeniu i nigdzie niewysyłane:
schemat kolorów, który motyw zapisuje przy każdej wizycie (jasny lub ciemny, zgodnie z ustawieniem systemu, dopóki go
nie przełączysz), oraz język wybrany w przełączniku języków (klucz `tgforge.language`), zapisywany tylko wtedy, gdy go
wybierzesz, aby następnym razem strona otworzyła się w tym języku. Wybranie English go usuwa. Wyczyszczenie danych tej
strony w przeglądarce usuwa oba.

## Cel i podstawa prawna { #purpose-and-legal-basis }

Logi dostępu są prowadzone, aby strona działała i była bezpieczna: aby znajdować i naprawiać błędy oraz wykrywać i
zatrzymywać nadużycia, takie jak ataki i automatyczne skanowanie. Podstawą prawną jest art. 6 ust. 1 lit. f RODO,
prawnie uzasadniony interes administratora w tym, by strona działała i była bezpieczna. Logi nie są używane do
marketingu ani profilowania, a żadne decyzje wobec Ciebie nie są podejmowane w sposób zautomatyzowany w rozumieniu
art. 22 RODO.

## Okres przechowywania { #retention }

Logi dostępu są rotowane codziennie i usuwane najpóźniej po 30 dniach.

## Odbiorcy i podmioty przetwarzające { #recipients-and-processors }

- Cloudflare, Inc. (USA): każde żądanie dociera do serwera przez sieć Cloudflare (Cloudflare Tunnel), więc Cloudflare
  przetwarza żądanie wraz z Twoim adresem IP, aby je dostarczyć, jako podmiot przetwarzający na podstawie swojego
  [Data Processing Addendum](https://www.cloudflare.com/cloudflare-customer-dpa/).
- Contabo GmbH (Niemcy): zapewnia serwer (VPS), na którym przechowywane są strona i jej logi dostępu, jako podmiot
  przetwarzający.

Dane nie są sprzedawane ani przekazywane nikomu innemu, chyba że wymaga tego prawo.

## Przekazywanie poza EOG { #transfers-outside-the-eea }

Sieć Cloudflare działa na całym świecie, a Cloudflare, Inc. ma siedzibę w USA, więc dane żądania mogą być
przetwarzane poza Europejskim Obszarem Gospodarczym. Data Processing Addendum Cloudflare obejmuje takie przekazywanie
certyfikacją Cloudflare w ramach EU–U.S. Data Privacy Framework (decyzja Komisji Europejskiej stwierdzająca odpowiedni
stopień ochrony), a tam, gdzie ona nie ma zastosowania, standardowymi klauzulami umownymi UE.

## Twoje prawa { #your-rights }

Masz prawo dostępu do swoich danych (art. 15 RODO), do ich sprostowania (art. 16) lub usunięcia (art. 17), do
ograniczenia przetwarzania (art. 18) oraz do wniesienia sprzeciwu wobec przetwarzania z przyczyn związanych z Twoją
szczególną sytuacją (art. 21). Prawo do przenoszenia danych (art. 20) dotyczy danych przetwarzanych na podstawie zgody
lub umowy, więc nie tych logów. Aby znaleźć Twoje wiersze w logach, administrator potrzebuje adresu IP, z którego
korzystałeś, i przybliżonego czasu wizyty.

Masz też prawo wnieść skargę do organu nadzorczego, w Polsce do Prezesa Urzędu Ochrony Danych Osobowych,
ul. Stawki 2, 00-193 Warszawa, [uodo.gov.pl](https://uodo.gov.pl/), lub do organu kraju UE, w którym mieszkasz lub
pracujesz.

## Kontakt { #contact }

W każdej sprawie dotyczącej Twoich danych lub tej polityki napisz na
[support@riadov.systems](mailto:support@riadov.systems).

## Wersja { #version }

Ta wersja: 12 grudnia 2026 r.
