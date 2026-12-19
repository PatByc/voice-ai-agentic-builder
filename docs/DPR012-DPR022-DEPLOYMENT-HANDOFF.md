# DPR012–DPR022 — handoff wdrożeniowy agentów demo

## Cel

Seria `DPR012–DPR022` ma dostarczyć jedenaście niezależnych, polskojęzycznych demonstracji głosowej recepcji weterynaryjnej. Każde demo odpowiada na pytania organizacyjne wyłącznie z zatwierdzonych danych konkretnej placówki i zapisuje prośbę o oddzwonienie w transkrypcji rozmowy. Dema nie korzystają z prawdziwego kalendarza, dokumentacji pacjenta ani systemu kliniki.

Docelowo każdy link lub numer demonstracyjny ma zawsze uruchamiać właściwą klinikę. Rozmowa nie może trafić do workera innego demo.

## Repozytorium i zakres

Kod znajduje się w monorepo:

```text
https://github.com/PatByc/voice-ai-agentic-builder
```

Branch:

```text
main
```

Rejestr projektów:

```text
agents/registry.json
```

Foldery:

```text
agents/dpr012 - Klinika Wąsiatycz/
agents/dpr013 - Kociak/
agents/dpr014 - VetCare/
agents/dpr015 - Na Polance/
agents/dpr016 - Na Naramowicach/
agents/dpr017 - Na Wildzie/
agents/dpr018 - UCMW/
agents/dpr019 - Lecznica Sołtysia/
agents/dpr020 - Przychodnia Wojciech Marek/
agents/dpr021 - Centrum Garfild/
agents/dpr022 - Przychodnia Dojazd/
```

`DPR012` jest pierwszym demo serii. `DPR013–DPR022` to dziesięć kolejnych demo. Nie mylić `DPR012` z produktem `PR012` dla Gabinetu pod Jabłonią.

## Co zostało zrobione

Każdy folder demo zawiera samodzielny szkielet workera:

```text
agent.py             runtime LiveKit Agents
prompt.md            prompt rozmowy i pierwsza wiadomość
knowledge.md         zatwierdzone fakty placówki
settings.json        identyfikacja i konfiguracja modelu
SOURCE.md            pochodzenie danych
railway.json         komenda budowania i uruchomienia
requirements.txt     zależności Python
.env.example         wymagane zmienne środowiskowe
temporal_context.py  kontekst daty i czasu Europe/Warsaw
test_agent_runtime.py
test_temporal_context.py
```

Wspólne założenia implementacji:

- LiveKit Agents `1.8.12`;
- bezpośredni model duplex `openai/gpt-live-1` przez LiveKit Inference;
- głos `cedar`;
- wiedza wstrzykiwana do prompta z lokalnego `knowledge.md`;
- bez Upstash, RAG, backendowego LLM i narzędzi;
- numer dzwoniącego pobierany z metadanych SIP, jeśli jest dostępny;
- callback istnieje tylko w transkrypcji; nic nie jest wysyłane do kliniki;
- zamknięcie sesji po wypowiedzeniu końcowego „Do widzenia”;
- lokalne raporty sesji trafiają do ignorowanego `.tmp/livekit-session-reports/`;
- status wszystkich projektów pozostaje `draft`.

## Jak działa pojedynczy worker

1. Railway uruchamia `python agent.py start --drain-timeout 600`.
2. Worker rejestruje się w istniejącym projekcie LiveKit wskazanym przez `LIVEKIT_URL`.
3. LiveKit dispatchuje pokój do `agent_name` z `settings.json`.
4. `agent.py` ładuje `prompt.md`, zastępuje `{{APPROVED_WEBSITE_FACTS}}` zawartością `knowledge.md` i dodaje bieżący czas oraz numer SIP.
5. Sesja uruchamia `openai/gpt-live-1`; model sam obsługuje mowę i zmianę tur.
6. Agent odpowiada wyłącznie na podstawie zatwierdzonych faktów. Brak danych uruchamia komunikat o braku potwierdzonej informacji.
7. Sprawa wymagająca personelu przechodzi przez zgodę i zebranie minimalnych danych callbacku.
8. Po końcowym pożegnaniu runtime opróżnia audio i zamyka pokój.

## Blokada przed wdrożeniem

Obecnie wszystkie `settings.json` używają:

```json
"agent_name": "shared-demo-agent"
```

Nie wolno wdrażać kilku obecnych workerów równocześnie pod tą nazwą. LiveKit potraktuje je jako pulę jednego agenta i może skierować rozmowę do dowolnej kliniki.

Przed wdrożeniem nadaj każdemu demo unikalny techniczny dispatch name, na przykład:

```text
dpr012-klinika-wasiatycz
dpr013-kociak
dpr014-vetcare
dpr015-na-polance
dpr016-na-naramowicach
dpr017-na-wildzie
dpr018-ucmw
dpr019-lecznica-soltysia
dpr020-wojciech-marek
dpr021-garfild
dpr022-przychodnia-dojazd
```

Pole `demo_id` już zawiera unikalny identyfikator i może być źródłem `livekit.agent_name`.

`railway.json` ma także odziedziczone:

```json
"watchPatterns": ["/livekit-agent/**"]
```

Ścieżka nie odpowiada układowi monorepo. Dla każdej usługi ustaw właściwy Root Directory w Railway; wtedy usuń `watchPatterns` albo ustaw wzorzec zgodny z wybranym folderem. Nie kopiuj jednej wspólnej ścieżki bez sprawdzenia zachowania Railway dla katalogu root.

## Docelowa topologia

Najprostszy bezpieczny wariant:

```text
1 projekt LiveKit: liniavet
11 unikalnych agent_name
11 usług Railway
1 folder demo jako Root Directory każdej usługi
1 zestaw poświadczeń LiveKit współdzielony przez usługi
```

Każda usługa Railway buduje tylko swój folder. Osobne usługi izolują prompt, wiedzę, logi, restart i wdrożenie. Wspólny projekt LiveKit ogranicza liczbę zasobów, a unikalne nazwy dispatch zapewniają poprawny routing.

Nie buduj teraz jednego wieloklinikowego workera. Wymagałby jawnego wyboru demo z metadanych pokoju oraz dodatkowych testów izolacji wiedzy. Obecny kod jest przygotowany jako jeden folder = jeden worker.

## Zmienne środowiskowe

Dodaj do każdej usługi Railway jako Variables, nie jako śledzony plik `.env`:

```text
LIVEKIT_URL
LIVEKIT_API_KEY
LIVEKIT_API_SECRET
PYTHONUNBUFFERED=1
```

Można użyć tych samych poświadczeń istniejącego projektu LiveKit dla wszystkich demo. Preferowane są dedykowane poświadczenia service account dla grupy demo. Nigdy nie commituj wartości sekretów.

Lokalnie wartości trafiają do `.env` wewnątrz folderu konkretnego demo. `.env.example` pozostaje bez sekretów.

## Plan wdrożenia

1. Zmień `livekit.agent_name` w każdym `settings.json` na unikalną nazwę. Kryterium: wszystkie jedenaście wartości jest różnych.
2. Popraw lub usuń błędne `watchPatterns` w `railway.json`. Kryterium: zmiana pliku danego demo uruchamia deploy tylko jego usługi.
3. Uruchom testy każdego folderu. Kryterium: wszystkie `test_*.py` przechodzą bez sekretów produkcyjnych.
4. Utwórz jedenaście usług Railway połączonych z tym repo i branchem `main`.
5. Ustaw Root Directory każdej usługi na odpowiadający folder pod `agents/`.
6. Dodaj cztery wymagane Variables do każdej usługi.
7. Wdróż po jednej usłudze. Kryterium: log pokazuje rejestrację oczekiwanego unikalnego `agent_name`, bez brakujących zmiennych i restart loop.
8. Skonfiguruj dispatch lub punkt wejścia demonstracji tak, aby wskazywał właściwy `agent_name`.
9. Wykonaj rozmowę testową dla każdego demo. Kryterium: agent podaje właściwą nazwę, korzysta wyłącznie z właściwego `knowledge.md`, odmawia wymyślania brakujących danych i poprawnie kończy sesję.
10. Dopiero po testach zmień status odpowiedniego wpisu z `draft` na stan używany operacyjnie.

## Test akceptacyjny każdego demo

Sprawdź co najmniej:

- powitanie zawiera właściwą placówkę i informację demonstracyjną;
- pytanie o adres lub godziny zwraca dane z właściwego `knowledge.md`;
- pytanie bez potwierdzonej odpowiedzi nie powoduje halucynacji;
- agent nie oferuje terminów i nie twierdzi, że zapisał prawdziwą wizytę;
- callback wymaga zgody i zbiera jedno pole na turę;
- agent nie zbiera PESEL, adresu domowego, płatności ani szczegółowej historii medycznej;
- pilny przypadek używa reguły bezpieczeństwa właściwej dla potwierdzonych danych placówki;
- agent innego demo nigdy nie odbiera pokoju;
- „Do widzenia” kończy sesję po odtworzeniu audio.

## Granice obecnej wersji

Obecna wersja jest demonstracją, nie integracją produkcyjną. Nie zapewnia:

- trwałego zapisu leadów;
- powiadomień dla recepcji;
- prawdziwego kalendarza;
- transferu połączeń;
- CRM ani dokumentacji pacjenta;
- osobnego magazynu raportów poza lokalnym systemem plików kontenera;
- automatycznego provisioningu Railway i dispatchy.

Dodaj integracje dopiero po ustaleniu systemu docelowego, podstawy prawnej przetwarzania danych i oczekiwanego SLA. Do samego demo wystarcza obecny bezstanowy worker.

## Źródła prawdy

- lista projektów i folderów: `agents/registry.json`;
- zachowanie rozmowy: `prompt.md` konkretnego demo;
- zatwierdzone fakty: `knowledge.md` konkretnego demo;
- pochodzenie faktów: `SOURCE.md` konkretnego demo;
- runtime i routing: `agent.py` oraz `settings.json` konkretnego demo;
- build i start: `railway.json` oraz `requirements.txt` konkretnego demo.

Przy rozbieżności popraw źródło prawdy zamiast kopiować tę samą informację do kolejnego dokumentu.
