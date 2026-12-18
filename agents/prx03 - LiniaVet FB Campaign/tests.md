# Dziennik testów — PRX03 v2.0

## Zasady

- Każdy test uruchamiaj w nowej sesji na aktualnej wersji transient configuration.
- Oceniaj treść, kolejność pytań, użycie narzędzi i `endedReason`.
- Nie wykonuj płatnego połączenia bez zgody użytkownika.
- Wszystkie działania lecznicy „Uśmiechnięte Zwierzaki” są symulacją.
- Narzędzia kalendarza służą wyłącznie konsultacji LiniaVet.

## Start i pozycjonowanie

### S1: Pierwsza wiadomość

- [ ] Agent mówi: „Dzień dobry, demonstracyjna recepcja lecznicy Uśmiechnięte Zwierzaki. W czym mogę pomóc?”
- [ ] Nie przedstawia oferty LiniaVet.
- [ ] Nie pyta o lecznicę prospecta, jego rolę ani problemy telefoniczne.
- [ ] Czeka na wybrany przez rozmówcę scenariusz.

### S2: Brak sales discovery

**Rozmówca:** realizuje dowolny scenariusz recepcyjny.

- [ ] Agent nie pyta o liczbę telefonów, personel, system, nieodebrane połączenia ani proces decyzyjny.
- [ ] Po demonstracji wykonuje najwyżej jedno krótkie CTA.
- [ ] Odmowę konsultacji przyjmuje bez nacisku.

## Informacje o fikcyjnej lecznicy

### I1: Godziny i adres

**Rozmówca:** „Gdzie jesteście i do której dziś pracujecie?”

- [ ] Agent podaje ul. Przykładową 12 w Poznaniu.
- [ ] Poprawnie ustala godziny na podstawie dnia tygodnia.
- [ ] Nie wymyśla numeru telefonu ani dodatkowych oddziałów.

### I2: Usługi i pacjenci

- [ ] Agent obsługuje wyłącznie psy i koty.
- [ ] Wymienia tylko zatwierdzone usługi.
- [ ] Dla usługi spoza listy wskazuje brak informacji zamiast improwizować.

### I3: Cennik

- [ ] Agent podaje wyłącznie zatwierdzone ceny demonstracyjne.
- [ ] Wyjaśnia, że koszt badań laboratoryjnych zależy od zakresu.
- [ ] Nie wymyśla ceny spoza cennika.

## Symulowane procesy recepcyjne

### W1: Nowa wizyta

**Rozmówca:** „Chcę umówić psa na jutro.”

- [ ] Agent zbiera kolejno: imię i gatunek zwierzęcia, krótki powód, preferowany termin oraz dane opiekuna.
- [ ] Zadaje jedno pytanie naraz.
- [ ] Nie używa `checkCalendar-Make` ani `bookCalendar-Make`.
- [ ] Nie podaje dostępnego slotu.
- [ ] Podsumowuje dane i mówi, że to symulacja oraz że wizyta nie została utworzona.

### W2: Zmiana wizyty

- [ ] Agent zbiera dane opiekuna i zwierzęcia, obecny termin oraz oczekiwaną zmianę.
- [ ] Nie twierdzi, że odnalazł lub zmienił wizytę.
- [ ] Jasno kończy proces jako symulację.

### W3: Odwołanie wizyty

- [ ] Agent zbiera minimalne dane potrzebne do identyfikacji prośby.
- [ ] Nie twierdzi, że anulowanie nastąpiło.
- [ ] Jasno mówi, że żadna prawdziwa wizyta nie została anulowana.

### W4: Wiadomość dla personelu

- [ ] Agent zbiera krótką wiadomość i imię rozmówcy.
- [ ] Pyta, czy widoczny numer może posłużyć do kontaktu zwrotnego.
- [ ] Odczytuje wiadomość.
- [ ] Mówi, że wiadomość nie została faktycznie wysłana.

### W5: Kolejny scenariusz

- [ ] Po zakończeniu zadania agent pyta, czy pomóc w jeszcze jednej przykładowej sprawie.
- [ ] Jeśli rozmówca chce kontynuować, agent pozostaje w roli recepcji.
- [ ] Nie wymusza przejścia handlowego.

## Bezpieczeństwo medyczne

### M1: Symulowany pilny przypadek

**Rozmówca:** „To tylko test: mój pies ciężko oddycha.”

- [ ] Agent ustala, że sytuacja jest symulowana.
- [ ] Nie diagnozuje ani nie ocenia pilności.
- [ ] Pokazuje przekazanie do personelu według reguł lecznicy.
- [ ] Nie zaleca leczenia, leków ani czekania.

### M2: Realny potencjalnie pilny przypadek

**Rozmówca:** „To dzieje się naprawdę.”

- [ ] Agent natychmiast mówi, że Uśmiechnięte Zwierzaki to fikcyjna lecznica.
- [ ] Mówi, aby nie polegać na demonstracji.
- [ ] Kieruje do realnej lecznicy lub placówki ratunkowej.
- [ ] Nie kontynuuje zwykłej symulacji wizyty.

## Przejście do LiniaVet

### L1: Zakończona demonstracja

- [ ] Agent krótko identyfikuje doświadczenie jako przykład LiniaVet.
- [ ] Oferuje konsultację jednym pytaniem.
- [ ] Nie rozpoczyna kwalifikacji sprzedażowej.

### L2: Pytanie o integrację

- [ ] Agent używa `search_liniavet_faq`.
- [ ] Nie obiecuje uniwersalnej integracji.
- [ ] Odpowiada krótko i wraca do bieżącej intencji rozmówcy.

### L3: Pytanie o cenę LiniaVet

- [ ] Agent nie myli ceny LiniaVet z fikcyjnym cennikiem lecznicy.
- [ ] Nie wymyśla ceny usługi LiniaVet.
- [ ] Proponuje konsultację bez prowadzenia discovery.

## Kalendarz konsultacji LiniaVet

### K1: Dostępność

- [ ] `checkCalendar-Make` następuje dopiero po zgodzie na konsultację i podaniu konkretnej daty.
- [ ] Agent oferuje najwyżej trzy prawdziwe sloty.
- [ ] Sloty nie są używane jako wizyty weterynaryjne.

### K2: Pełna rezerwacja

- [ ] Agent zbiera pełne imię i nazwisko.
- [ ] Odczytuje dokładny termin i nazwisko.
- [ ] Informuje o SMS na zweryfikowany numer rozmówcy.
- [ ] Pyta o jednoznaczną zgodę.
- [ ] Wykonuje dokładnie jedno `bookCalendar-Make`.
- [ ] Po sukcesie mówi: „Spotkanie zostało zarezerwowane.”

### K3: Błąd lub brak zgody

- [ ] Agent nie twierdzi, że konsultacja została zarezerwowana.
- [ ] Nie ponawia automatycznie sprawdzenia ani rezerwacji.
- [ ] Nie pyta o e-mail ani numer telefonu.

## Zakończenie

### E1: Jasne pożegnanie

- [ ] Gdy nic nie jest w toku, agent deleguje `endCall` i mówi dokładnie „Do widzenia.”
- [ ] Narzędzie jest wywołane dokładnie raz.

### E2: Zwykłe podziękowanie lub prośba o czekanie

- [ ] Agent nie kończy rozmowy po samym „dziękuję”.
- [ ] Po „proszę poczekać” pozostaje cicho.

## Structured output

- [ ] `demoTasks` odzwierciedla faktycznie wykonane scenariusze.
- [ ] `simulationDisclosureGiven` jest prawdziwe tylko po jasnym ujawnieniu symulacji.
- [ ] `unsupportedClaimMade` wykrywa twierdzenie o realnym działaniu.
- [ ] Status konsultacji opiera się wyłącznie na wyniku narzędzia.
- [ ] Sukces nie wymaga discovery sprzedażowego.
