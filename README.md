<p align="center">
  <img src="assets/icon.svg" width="128" height="128" alt="Ikona Schowka">
</p>

<h1 align="center">Schowek</h1>

<p align="center">
  <b>Menedżer schowka z historią na macOS i Windows.</b><br>
  Pamięta ostatnie 100 skopiowanych rzeczy (tekst i obrazki), pozwala w nich szukać i wywołać się skrótem z dowolnego miejsca.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/schowek/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/schowek?label=wydanie&color=ff2a3d" alt="Najnowsze wydanie"></a>
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%2B%20Intel-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 i 11">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/SQLite-historia-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/internet-niepotrzebny-2ea043" alt="Działa offline">
  <a href="https://github.com/SmileyyPK/schowek/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/schowek/actions/workflows/tests.yml/badge.svg" alt="Testy"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/licencja-MIT-blue" alt="Licencja MIT"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · wszystkie moje aplikacje w jednym miejscu
</p>

---

## W skrócie

| macOS | Windows | Co się dzieje |
|:---:|:---:|---|
| **⌃⌘V** | **Ctrl+Alt+V** | Okno z historią schowka **pokazuje się i chowa** z dowolnego programu. |
| wpisz | wpisz | Lista **filtruje się w trakcie pisania**, bez względu na wielkość liter i polskie znaki. |
| **Enter** | **Enter** | Pierwszy wynik wraca do schowka, a okno się chowa. Od razu wklejasz. |

Najszybszy sposób: **skrót → kilka liter → Enter → wklej**. Schowek działa w tle, historia nie opuszcza
komputera, a hasła z menedżerów haseł nie są zapisywane.

## Spis treści

- [Funkcje](#funkcje)
- [Pobierz](#-pobierz)
- [Pierwsze uruchomienie](#pierwsze-uruchomienie)
- [Skróty klawiszowe](#skróty-klawiszowe)
- [Prywatność i bezpieczeństwo](#prywatność-i-bezpieczeństwo)
- [Rozwiązywanie problemów](#rozwiązywanie-problemów)
- [Budowanie ze źródeł](#budowanie-ze-źródeł)
- [Jak to działa (architektura)](#jak-to-działa-architektura)
- [Wydawanie nowej wersji](#wydawanie-nowej-wersji)
- [Odinstalowanie](#odinstalowanie)
- [Licencja](#licencja)

## Funkcje

| | Funkcja | Opis |
|---|---|---|
| 👂 | **Nasłuch w tle** | Osobny wątek wyłapuje każde kopiowanie w dowolnej aplikacji. |
| ⌨️ | **Skrót globalny** | ⌃⌘V (macOS) i Ctrl+Alt+V (Windows) pokazują i chowają okno, bez proszenia o uprawnienia. |
| 🖼️ | **Tekst i obrazki** | Zrzuty ekranu, zdjęcia z przeglądarki, grafiki (PNG, TIFF, BMP) z miniaturkami. Tekst z Worda czy Excela zostaje tekstem. |
| 🕘 | **Historia 100 wpisów** | Najnowsze na górze. Duplikaty nie zaśmiecają listy, tylko wskakują na początek. |
| 🔍 | **Wyszukiwanie na żywo** | Filtruje w trakcie pisania, bez względu na wielkość liter, także `Ż` i `ż`. |
| 📌 | **Ulubione** | Przypięte wpisy są zawsze na górze, nie liczą się do limitu i przetrwają czyszczenie. |
| 🗂️ | **Filtry** | Wszystko · Tekst · Obrazki · Przypięte. |
| ⏸️ | **Wstrzymaj zapisywanie** | Przełącznik na czas, gdy kopiujesz coś, czego nie chcesz w historii. |
| 🚀 | **Start przy logowaniu** | Jeden przełącznik pod listą. Po zalogowaniu Schowek rusza w tle, bez otwierania okna. |
| 💾 | **Pamięć między uruchomieniami** | Historia w SQLite w `~/.schowek/`. |
| 🔔 | **Powiadomienie o aktualizacji** | Przy starcie i raz na dobę pyta GitHuba o nowe wydanie. Gdy jest, nad listą pojawia się pasek z przyciskiem **Pobierz**. Kliknij numer wersji w stopce, by sprawdzić od razu. |
| 🌑 | **Czarno-czerwony wygląd** | Jak na stronie [smileyypk.github.io](https://smileyypk.github.io). |

## 📥 Pobierz

Gotowe wersje, bez instalowania Pythona, są w [Releases](https://github.com/SmileyyPK/schowek/releases/latest)
i na stronie [smileyypk.github.io](https://smileyypk.github.io):

| System | Plik |
|---|---|
| macOS – Apple Silicon (M1 i nowsze) | [Schowek-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/schowek/releases/latest/download/Schowek-macOS-AppleSilicon.zip) |
| macOS – Intel | [Schowek-macOS-Intel.zip](https://github.com/SmileyyPK/schowek/releases/latest/download/Schowek-macOS-Intel.zip) |
| Windows 10 i 11 | [Schowek-Windows.exe](https://github.com/SmileyyPK/schowek/releases/latest/download/Schowek-Windows.exe) |

**macOS:** rozpakuj i przeciągnij `Schowek.app` do **Aplikacji**. **Windows:** uruchom `Schowek-Windows.exe`
(jeden plik, bez instalatora).

## Pierwsze uruchomienie

1. **Ostrzeżenie systemu.** Aplikacja nie jest podpisana płatnym certyfikatem, więc za pierwszym razem:
   na macOS **Ustawienia systemowe → Prywatność i ochrona → Otwórz mimo to**, na Windowsie
   **Więcej informacji → Uruchom mimo to**.
2. **Okno z historią** pojawi się od razu. Skopiuj cokolwiek, a wpis pojawi się na górze listy.
3. **Zamknięcie okna tylko je chowa.** Schowek dalej zapisuje historię w tle. Wywołasz go skrótem
   ⌃⌘V / Ctrl+Alt+V. Żeby go wyłączyć, kliknij **Zakończ** albo naciśnij ⌘Q / Ctrl+Q.
4. **Start razem z systemem.** Włącz przełącznik **Uruchamiaj przy logowaniu** pod listą. Po zalogowaniu
   Schowek zapisuje historię od pierwszej chwili, a okno czeka schowane pod skrótem.

> Schowek nie potrzebuje żadnych zgód: skrót działa na Macu bez uprawnień „Dostępność”.

## Skróty klawiszowe

| macOS | Windows | Akcja |
|---|---|---|
| `⌃⌘V` | `Ctrl+Alt+V` | pokaż / ukryj okno z dowolnego programu |
| klik | klik | skopiuj wpis z powrotem do schowka |
| `Enter` | `Enter` | skopiuj pierwszy wynik i schowaj okno |
| `⌘F` | `Ctrl+F` | przejdź do wyszukiwarki |
| `Esc` | `Esc` | wyczyść wyszukiwanie, a za drugim razem schowaj okno |
| `⌘Q` | `Ctrl+Q` | zakończ program |

## Prywatność i bezpieczeństwo

- 🌐 **Historia nie opuszcza komputera.** Jedyne połączenie to sprawdzenie aktualizacji: jedno zapytanie
  do `api.github.com` o najnowsze wydanie, bez żadnych Twoich danych. Bez internetu Schowek działa normalnie.
  Automatyczne sprawdzanie wyłączysz zmienną środowiskową `SMILEYY_NO_UPDATE_CHECK=1`.
- 🔐 **Hasła są pomijane.** Menedżery haseł oznaczają hasła specjalnym typem
  (macOS: `org.nspasteboard.ConcealedType`, [nspasteboard.org](http://nspasteboard.org); Windows:
  `ExcludeClipboardContentFromMonitorProcessing` albo `CanIncludeInClipboardHistory = 0`). Takich wpisów
  Schowek nie zapisuje.
- ⏸️ **Wstrzymaj zapisywanie** wyłącza zapisywanie, dopóki go nie włączysz z powrotem.
- 🧹 **Wyczyść** usuwa historię (przypięte wpisy zostają).
- 📂 **Dane** leżą w `~/.schowek/` (baza SQLite i obrazki PNG).

## Rozwiązywanie problemów

**Skrót nie działa**
- Inny program mógł zająć tę samą kombinację. Zamknij go i uruchom Schowek ponownie.
- Sprawdź, czy Schowek działa (okno mogło być schowane, a program zamknięty przyciskiem **Zakończ**).

**Obrazek zapisał się jako tekst (albo odwrotnie)**
- Word, Excel i Finder/Eksplorator dokładają do tekstu obrazek (podgląd, ikonę). Gdy obok zwykłego tekstu jest
  wersja sformatowana (RTF/HTML) albo plik, Schowek zapisuje tekst. Zrzut ekranu nie ma tekstu, więc zapisuje obrazek.

**macOS: „aplikacja jest uszkodzona” albo nie chce się otworzyć**
- Usuń atrybut kwarantanny: `xattr -dr com.apple.quarantine /Applications/Schowek.app`.

**Nie startuje po zalogowaniu**
- Przenieś aplikację tam, gdzie ma zostać (np. do **Aplikacji**), i uruchom ją raz ręcznie: Schowek sam
  poprawi zapisaną ścieżkę.
- macOS: w **Ustawieniach systemowych → Ogólne → Rzeczy otwierane podczas logowania** sprawdź, czy Schowek
  nie jest wyłączony w sekcji „Pozwól w tle”.
- Windows: przełącznik działa tylko w wersji `.exe`. Sprawdź też **Menedżer zadań → Aplikacje autostartu**.

## Budowanie ze źródeł

**macOS:** Python 3.10+ z Tk (`brew install python-tk@3.12`):

```bash
git clone https://github.com/SmileyyPK/schowek.git
cd schowek
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m schowek
```

**Windows:** Python 3.10+ z [python.org](https://www.python.org/downloads/) (Tk jest w zestawie):

```powershell
git clone https://github.com/SmileyyPK/schowek.git
cd schowek
py -3.12 -m venv .venv; .venv\Scripts\activate
pip install -r requirements.txt
python -m schowek
```

Bez okna konsoli: `pythonw -m schowek`. Wersja do pobrania: `pip install pyinstaller` i `python packaging/build.py`.

**Testy:**

```bash
python -m unittest -v
```

Testy sprawdzają odczyt i zapis tekstu i obrazków, nasłuch, skrót oraz historię (limit, duplikaty,
przypinanie, wyszukiwanie z polskimi znakami). Na macOS korzystają z prywatnej tablicy schowka
(`pasteboardWithUniqueName`), więc nie nadpisują tego, co masz skopiowane. Windows nie ma prywatnych schowków,
dlatego testy schowka Windows uruchamiają się tylko w GitHub Actions (lokalnie: `set SCHOWEK_REAL_CLIPBOARD=1`).

## Jak to działa (architektura)

```
schowek/
├── __main__.py       // start aplikacji
├── app.py            // okno (customtkinter)
├── clipboard/
│   ├── base.py       // Clip, wspólny interfejs, konwersja obrazków
│   ├── _macos.py     // NSPasteboard (pyobjc)
│   └── _windows.py   // WinAPI (pywin32)
├── hotkey/
│   ├── _macos.py     // Carbon RegisterEventHotKey (ctypes)
│   └── _windows.py   // RegisterHotKey + pętla komunikatów (ctypes)
├── watcher.py        // wątek nasłuchujący
├── updates.py        // sprawdzanie aktualizacji (GitHub Releases)
├── autostart.py      // start przy logowaniu: LaunchAgent (macOS), klucz Run (Windows)
└── history.py        // historia w SQLite: limit, przypinanie, wyszukiwanie
```

```
            co 0,5 s: czy changeCount się zmienił?
 ┌──────────────┐        ┌──────────────────┐   kolejka   ┌──────────────┐
 │ NSPasteboard │ ─────▶ │ wątek nasłuchujący│ ──────────▶ │    okno      │
 │  (schowek)   │ ◀───── │  ClipboardWatcher │             │ (customtk.)  │
 └──────────────┘  copy  └──────────────────┘             └──────┬───────┘
                                                                  │
                                                         ┌────────▼────────┐
                                                         │ SQLite + PNG-i  │
                                                         │   ~/.schowek/   │
                                                         └─────────────────┘
```

**Nasłuch.** Oba systemy mają licznik zmian schowka: `changeCount` na macOS i `GetClipboardSequenceNumber()`
na Windowsie. Wątek porównuje go co pół sekundy, co praktycznie nic nie kosztuje, a treść czyta tylko wtedy,
gdy licznik się zmieni.

**Skrót globalny.** Na macOS: Carbon `RegisterEventHotKey` przez `ctypes`. Rezerwuje jedną kombinację i nie
wymaga zgody na „Dostępność”, w przeciwieństwie do podsłuchiwania całej klawiatury. Na Windowsie: WinAPI
`RegisterHotKey` w osobnym wątku z pętlą komunikatów `GetMessage`.

**Wątki i tkinter.** Okna nie można zmieniać z innego wątku, dlatego nowe wpisy trafiają do `queue.Queue`,
którą okno opróżnia co 200 ms.

**Obrazki.** macOS daje PNG albo TIFF, Windows PNG albo `CF_DIB` (bitmapę bez nagłówka). Wszystko jest
zamieniane przez Pillow na PNG. Przy wklejaniu Schowek oddaje dwa formaty, żeby zadziałało także w starszych
aplikacjach. Duplikaty rozpoznaje po skrócie SHA-256.

**Aktualizacje.** `updates.py` w osobnym wątku pobiera `releases/latest` z API GitHuba, porównuje numer
wersji z tagiem, z którego zbudowano aplikację, i wybiera plik dla Twojego systemu. Wersje uruchamiane ze źródeł
nie sprawdzają aktualizacji same, tylko po kliknięciu numeru wersji.

**Start przy logowaniu.** Na macOS `autostart.py` zapisuje agenta `~/Library/LaunchAgents/pl.smileyy.schowek.plist`,
który otwiera aplikację z opcją `--hidden`. Na Windowsie wpisuje ścieżkę do `.exe` z tą samą opcją do klucza
`HKCU\Software\Microsoft\Windows\CurrentVersion\Run`. Żadne nie wymaga uprawnień administratora. Przy każdym starcie
Schowek sprawdza, czy zapisana ścieżka wciąż jest aktualna.

**Bez pętli.** Gdy kopiujesz wpis z historii, wątek nasłuchujący wie, że to on zmienił schowek, i nie zapisuje
tego jako nowej rzeczy.

## Wydawanie nowej wersji

Workflow [`release.yml`](.github/workflows/release.yml) buduje wersje na macOS (Apple Silicon i Intel)
i Windows, testuje spakowaną aplikację i publikuje pliki w Releases:

```bash
git tag v1.1.1
git push --tags
```

## Odinstalowanie

1. Wyłącz **Uruchamiaj przy logowaniu**, potem kliknij **Zakończ** (albo ⌘Q / Ctrl+Q).
2. Usuń `Schowek.app` z **Aplikacji** albo plik `Schowek-Windows.exe`.
3. Usuń historię: folder `~/.schowek` (na Windowsie `%USERPROFILE%\.schowek`).

## Licencja

[MIT](LICENSE): możesz używać, zmieniać i rozpowszechniać ten kod, jeśli zostawisz informację o autorze.

---

<p align="center">Zrobione przez <a href="https://smileyypk.github.io">Smileyy</a> · więcej aplikacji na <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>
