<!-- source: privacy.md sha256:b9325ff62ad5ef8a939b04fe0a9e38c45817b6f5d48f779de42726da0165b880 -->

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

Poza tymi wierszami logu i zapisami bezpieczeństwa tworzonymi na ich podstawie (patrz niżej) nic nie jest zbierane.
Strona nie ma kont, formularzy, komentarzy ani reklam. Plików cookie nie ustawia ani strona, ani Cloudflare, a strona
nie używa analityki ani śledzenia. Czcionki, skrypty, style i obrazy pochodzą wyłącznie z tej strony, więc nowoczesna
przeglądarka nie wysyła żądań do stron trzecich. W przeglądarce bez `ResizeObserver` (wydanej mniej więcej przed 2020
r.) skrypt motywu dodałby do strony skrypt polyfill z unpkg.com, ale polityka bezpieczeństwa treści (Content Security
Policy) strony zezwala tylko na skrypty z tej strony, więc przeglądarka go blokuje i nie wysyła żadnego żądania do
unpkg.com. Link do GitHuba w stopce i linki na tej stronie to zwykłe linki, przeglądarka otwiera je dopiero po
kliknięciu.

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
zatrzymywać nadużycia, takie jak ataki i automatyczne skanowanie. W tym celu fail2ban na serwerze czyta ten sam log
dostępu i na 7 dni blokuje na portach WWW serwera adres IP, z którego przychodzą żądania skanujące, zapisując adres
w swoim logu i w swojej bazie blokad. Podstawą prawną obu jest art. 6 ust. 1 lit. f RODO, prawnie uzasadniony interes
administratora w tym, by strona działała i była bezpieczna. Logi nie są używane do marketingu ani profilowania, a
żadne decyzje wywołujące wobec Ciebie skutki prawne lub w podobny sposób istotnie na Ciebie wpływające nie są
podejmowane w sposób zautomatyzowany (art. 22 RODO).

## Okres przechowywania { #retention }

Logi dostępu są rotowane codziennie i usuwane po około 30 dniach (w ciągu 31 dni). Log fail2ban jest rotowany i
usuwany tak samo; wpis w jego bazie blokad jest usuwany automatycznie, w ciągu 30 dni od blokady.

## Odbiorcy i podmioty przetwarzające { #recipients-and-processors }

- Cloudflare, Inc. (USA): każde żądanie dociera do serwera przez sieć Cloudflare (Cloudflare Tunnel), więc Cloudflare
  przetwarza żądanie wraz z Twoim adresem IP, aby je dostarczyć, jako podmiot przetwarzający na podstawie swojego
  [Data Processing Addendum](https://www.cloudflare.com/cloudflare-customer-dpa/).
- Contabo GmbH (Niemcy): zapewnia serwer (VPS) w centrum danych w Niemczech, na którym przechowywane są strona i jej
  logi dostępu, jako podmiot przetwarzający na podstawie umowy powierzenia przetwarzania danych (art. 28 RODO).

Dane nie są sprzedawane ani przekazywane nikomu innemu, chyba że wymaga tego prawo.

## Przekazywanie poza EOG { #transfers-outside-the-eea }

Serwer i jego logi znajdują się w Niemczech. Sieć Cloudflare działa na całym świecie, a Cloudflare, Inc. ma siedzibę w
USA, więc dane żądania mogą być przetwarzane poza Europejskim Obszarem Gospodarczym. Data Processing Addendum Cloudflare
obejmuje takie przekazywanie certyfikacją Cloudflare w ramach EU–U.S. Data Privacy Framework (decyzja Komisji
Europejskiej stwierdzająca odpowiedni stopień ochrony), a tam, gdzie ona nie ma zastosowania, standardowymi klauzulami
umownymi UE.

## Twoje prawa { #your-rights }

Masz prawo dostępu do swoich danych (art. 15 RODO), do ich sprostowania (art. 16) lub usunięcia (art. 17) oraz do
ograniczenia przetwarzania (art. 18). Prawo do przenoszenia danych (art. 20) dotyczy danych przetwarzanych na
podstawie zgody lub umowy, więc nie tych logów. Aby znaleźć Twoje wiersze w logach, administrator potrzebuje adresu
IP, z którego korzystałeś, i przybliżonego czasu wizyty.

**Prawo sprzeciwu.** Możesz w każdej chwili, z przyczyn związanych z Twoją szczególną sytuacją, wnieść sprzeciw wobec
przetwarzania logów na podstawie art. 6 ust. 1 lit. f RODO; administrator przestaje je wtedy przetwarzać, chyba że
wykaże ważne prawnie uzasadnione podstawy, nadrzędne wobec Twoich interesów, praw i wolności, lub podstawy do
ustalenia, dochodzenia lub obrony roszczeń (art. 21 ust. 1).

Masz też prawo wnieść skargę do organu nadzorczego, w Polsce do Prezesa Urzędu Ochrony Danych Osobowych,
ul. Stawki 2, 00-193 Warszawa, [uodo.gov.pl](https://uodo.gov.pl/), lub do organu nadzorczego państwa członkowskiego
UE lub EOG, w którym mieszkasz, pracujesz lub w którym doszło do domniemanego naruszenia (art. 77).

## Kontakt { #contact }

W każdej sprawie dotyczącej Twoich danych lub tej polityki napisz na
[support@riadov.systems](mailto:support@riadov.systems).

## Wersja { #version }

Ta wersja: 17 grudnia 2026 r.
