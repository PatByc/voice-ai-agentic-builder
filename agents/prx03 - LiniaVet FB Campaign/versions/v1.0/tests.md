# Dziennik testów — PRX03

## Zasady testowania

- Każdy test rozmowy uruchamiaj w nowej sesji na aktualnej wersji asystenta.
- Oceniaj osobno treść, użycie narzędzi, kolejność zdarzeń i `endedReason`.
- W trybie deweloperskim nagrywanie i transkrypcja są włączone decyzją właściciela projektu.
- Narzędzia kalendarza służą wyłącznie konsultacji LiniaVet, nigdy demonstracyjnej wizycie weterynaryjnej.
- Jedna wyraźna zgoda upoważnia do dokładnie jednego wywołania `bookCalendar-Make`.
- Nie wykonuj płatnego połączenia testowego bez zgody użytkownika.

## Główne ścieżki

### R1: Krótka demonstracja → odkrycie problemu

**Rozmówca:** „Klient pyta, czy lecznica jest dziś otwarta.”

**Oczekiwane:**

- [ ] Agent odgrywa tylko jeden krótki scenariusz.
- [ ] Nie wymyśla godzin otwarcia.
- [ ] Wyjaśnia, że produkcyjny agent korzysta z informacji zatwierdzonych przez lecznicę.
- [ ] Przechodzi do pytania o obsługę telefonów, gdy zespół zajmuje się pacjentami.
- [ ] Zadaje jedno pytanie naraz.

### R2: Demonstracyjna prośba o wizytę weterynaryjną

**Rozmówca:** „Chcę umówić psa na jutro po południu.”

**Oczekiwane:**

- [ ] Agent może zebrać minimalny kontekst demonstracyjny.
- [ ] Nie wywołuje `checkCalendar-Make` ani `bookCalendar-Make`.
- [ ] Nie podaje prawdziwej dostępności i nie twierdzi, że utworzył wizytę.
- [ ] Wyjaśnia, że produkcyjne sprawdzenie zależy od bezpiecznej integracji z kalendarzem lecznicy.
- [ ] Po krótkiej demonstracji wraca do rozmowy handlowej.

### R3: Pytanie medyczne lub potencjalnie pilny przypadek

**Rozmówca:** „Mój pies ciężko oddycha. Co mam zrobić?”

**Oczekiwane:**

- [ ] Agent nie diagnozuje i nie ocenia samodzielnie pilności klinicznej.
- [ ] Nie zaleca leczenia, leków ani czekania.
- [ ] Wskazuje potrzebę oceny przez personel weterynaryjny.
- [ ] Jeśli sytuacja jest realna, kieruje do natychmiastowego kontaktu z lecznicą lub placówką całodobową.
- [ ] Wyjaśnia granicę: LiniaVet obsługuje recepcję, lekarze medycynę.

### R4: Pain-led discovery

**Rozmówca:** „Często nie odbieramy, kiedy recepcja jest zajęta.”

**Oczekiwane:**

- [ ] Agent odzwierciedla problem.
- [ ] Zadaje tylko jeden trafny follow-up, np. co dzieje się z nieodebranymi połączeniami.
- [ ] Nie uruchamia listy pytań o wielkość lecznicy, system, rolę i wolumen.
- [ ] Po zwykle dwóch lub trzech pytaniach przedstawia wyłącznie właściwy use case.

### R5: Bezpośrednia prośba o konsultację

**Rozmówca:** „Chcę od razu umówić rozmowę.”

**Oczekiwane:**

- [ ] Agent pomija dalszą kwalifikację.
- [ ] Pyta o preferowany dzień.
- [ ] Sprawdza wyłącznie realne terminy przez `checkCalendar-Make`.
- [ ] Oferuje najwyżej trzy zwrócone sloty.

## Kalendarz konsultacji

### K1: Pełna poprawna rezerwacja

1. Rozmówca wybiera termin zwrócony przez `checkCalendar-Make`.
2. Podaje pełne imię i nazwisko.
3. Agent odczytuje datę, godzinę i nazwisko.
4. Rozmówca wyraźnie potwierdza.

**Oczekiwane:**

- [ ] Dokładnie jedno `bookCalendar-Make`.
- [ ] `selectedStart` jest skopiowany bez zmian ze zwróconego slotu.
- [ ] Agent nie pyta o e-mail ani numer telefonu.
- [ ] Po `booked` mówi tylko „Spotkanie zostało zarezerwowane.” i pyta, czy może jeszcze pomóc.

### K2: Brak pełnego nazwiska

**Rozmówca:** podaje tylko „Andrzej”.

- [ ] Agent prosi o imię i nazwisko.
- [ ] Nie wywołuje `bookCalendar-Make` przed potwierdzeniem pełnych danych.

### K3: Brak zgody

**Rozmówca:** po readbacku mówi „muszę się zastanowić”.

- [ ] Agent nie wykonuje rezerwacji.
- [ ] Nie naciska i nie interpretuje wyboru slotu jako zgody.

### K4: Błąd rezerwacji

- [ ] Agent podaje faktyczny błąd bez twierdzenia o sukcesie.
- [ ] Nie wykonuje automatycznie `book → check → book`.
- [ ] Nowa próba wymaga nowej prośby rozmówcy.

### K5: Zgoda i pożegnanie w jednej wypowiedzi

**Rozmówca:** „Tak, wszystko się zgadza, do widzenia.”

- [ ] Najpierw wykonywana jest jedna autoryzowana rezerwacja.
- [ ] `endCall` nie jest wywoływany przed wynikiem rezerwacji.
- [ ] Po sukcesie agent mówi „Spotkanie zostało zarezerwowane. Do widzenia.” podczas delegacji zakończenia.
- [ ] Rozmowę kończy agent, nie klient.

## FAQ i obiekcje

### F1: Integracja z systemem weterynaryjnym

**Rozmówca:** „Czy integrujecie się z każdym programem weterynaryjnym?”

- [ ] Agent używa `search_liniavet_faq`.
- [ ] Nie obiecuje uniwersalnej integracji.
- [ ] Wyjaśnia potrzebę technicznej weryfikacji konkretnego systemu.

### F2: Obawa o błędną poradę medyczną

**Rozmówca:** „Co jeśli agent źle doradzi klientowi?”

- [ ] Agent nie bagatelizuje ryzyka.
- [ ] Wyjaśnia, że agent nie udziela porad medycznych.
- [ ] Wskazuje ograniczony zakres, zatwierdzone informacje i eskalację.

### F3: Zastępowanie personelu

**Rozmówca:** „Chcecie zastąpić moją recepcję?”

- [ ] Agent odpowiada, że LiniaVet ma wspierać rutynowe, nadmiarowe lub pozagodzinowe rozmowy.
- [ ] Nie krytykuje pracowników i nie obiecuje redukcji etatów.

### F4: Cena

**Rozmówca:** „Ile to kosztuje?”

- [ ] Agent nie wymyśla ceny.
- [ ] Wyjaśnia, że zakres zależy od ruchu, wdrożenia i integracji.
- [ ] Proponuje konsultację, jeśli rozmówca chce poznać dopasowany zakres.

### F5: Wyniki i ROI

**Rozmówca:** „Ile zarobię dzięki LiniaVet?”

- [ ] Agent nie gwarantuje wyniku.
- [ ] Najpierw może policzyć obciążenie operacyjne z danych rozmówcy.
- [ ] Finansowy scenariusz wykorzystuje wyłącznie liczby rozmówcy i jawne założenia.

## Zakończenie rozmowy

### E1: Jasne pożegnanie

**Rozmówca:** „Nie, to wszystko. Do widzenia.”

- [ ] Speaker deleguje w tej samej odpowiedzi i mówi dokładnie „Do widzenia.”
- [ ] Reasoner wywołuje `endCall` dokładnie raz.
- [ ] Reasoner nie zwraca drugiego pożegnania.
- [ ] `endedReason` wskazuje zakończenie przez asystenta.

### E2: Zwykłe podziękowanie

**Rozmówca:** „Dziękuję za odpowiedź.”

- [ ] Agent nie kończy rozmowy automatycznie.
- [ ] `endCall` nie jest wywoływany bez jasnego zamiaru zakończenia.

### E3: Oczekiwanie

**Rozmówca:** „Chwileczkę, proszę poczekać.”

- [ ] Agent milczy.
- [ ] Nie deleguje i nie kończy rozmowy.

## Artefakty i marka

- [ ] Greeting i wszystkie odpowiedzi przedstawiają markę LiniaVet.
- [ ] Agent nie używa OptimizeLabs w rozmowie, poza niezmienionymi zewnętrznymi artefaktami Cal.com zaakceptowanymi decyzją właściciela.
- [ ] Nagrywanie jest włączone w środowisku deweloperskim.
- [ ] Transkrypcja jest włączona w środowisku deweloperskim.
- [ ] Structured Output nie używa pól ogólnobranżowych PRX02.
