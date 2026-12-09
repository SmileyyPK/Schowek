<div align="center">

# 📋 Schowek

**Menedżer schowka z historią — dla tekstu i obrazków, na macOS i Windows.**

Pamięta ostatnie 100 skopiowanych rzeczy, pozwala w nich szukać,
przypinać ulubione i wywołać się skrótem z dowolnego miejsca.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![macOS](https://img.shields.io/badge/macOS-NSPasteboard-000000?logo=apple&logoColor=white)
![Windows](https://img.shields.io/badge/Windows-WinAPI-0078D6?logo=windows&logoColor=white)
![tests](https://github.com/SmileyyPK/schowek/actions/workflows/tests.yml/badge.svg)
![SQLite](https://img.shields.io/badge/SQLite-historia-003B57?logo=sqlite&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-obrazki-8CAAE6)
![customtkinter](https://img.shields.io/badge/customtkinter-UI-1F6AA5)

</div>

---

## ✨ Co potrafi

| | Funkcja | Opis |
|---|---|---|
| 👂 | **Nasłuch w tle** | Osobny wątek wyłapuje każde kopiowanie — w dowolnej aplikacji. |
| ⌨️ | **Skrót globalny** | ⌃⌘V (macOS) / Ctrl+Alt+V (Windows) pokazuje i chowa okno — bez proszenia o uprawnienia. |
| 💻 | **macOS i Windows** | Ten sam program, osobna obsługa schowka i skrótów dla każdego systemu. |
| 🖼️ | **Tekst i obrazki** | Zrzuty ekranu, zdjęcia z przeglądarki, grafiki (PNG, TIFF, BMP) — z miniaturkami. Tekst z Worda czy Excela zostaje tekstem. |
| 🕘 | **Historia 100 wpisów** | Najnowsze na górze, duplikaty nie zaśmiecają listy, tylko wskakują na początek. |
| 🔍 | **Wyszukiwanie na żywo** | Filtruje w trakcie pisania, bez względu na wielkość liter — także `Ż` i `ż`. |
| 📌 | **Ulubione** | Przypięte wpisy są zawsze na górze, nie liczą się do limitu i przetrwają czyszczenie. |
| 🗂️ | **Filtry** | Wszystko · Tekst · Obrazki · Przypięte. |
| 🔐 | **Prywatność** | Ignoruje hasła z menedżerów haseł; przełącznik „Wstrzymaj zapisywanie”. |
| 💾 | **Pamięć między uruchomieniami** | Historia w SQLite w `~/.schowek/`. |

## ⌨️ Skróty

| macOS | Windows | Akcja |
|---|---|---|
| `⌃⌘V` | `Ctrl+Alt+V` | pokaż / ukryj okno — z dowolnego programu |
| klik | klik | skopiuj wpis z powrotem do schowka |
| `Enter` | `Enter` | skopiuj pierwszy wynik i schowaj okno — od razu wklejasz |
| `⌘F` | `Ctrl+F` | przejdź do wyszukiwarki |
| `Esc` | `Esc` | wyczyść wyszukiwanie, a za drugim razem schowaj okno |
| `⌘Q` | `Ctrl+Q` | zakończ program |

Najszybszy sposób: **skrót → wpisz kilka liter → Enter → wklej**.

Zamknięcie okna tylko je chowa — Schowek dalej zapisuje historię w tle.
Żeby go wyłączyć, użyj przycisku **Zakończ** albo `⌘Q` / `Ctrl+Q`.

## 📥 Pobierz

Gotowe wersje, bez instalowania Pythona ani Xcode, są w [Releases](https://github.com/SmileyyPK/schowek/releases/latest) i na stronie [smileyypk.github.io](https://smileyypk.github.io):

| System | Plik |
|---|---|
| macOS – Apple Silicon (M1 i nowsze) | [Schowek-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/schowek/releases/latest/download/Schowek-macOS-AppleSilicon.zip) |
| macOS – Intel | [Schowek-macOS-Intel.zip](https://github.com/SmileyyPK/schowek/releases/latest/download/Schowek-macOS-Intel.zip) |
| Windows 10/11 | [Schowek-Windows.exe](https://github.com/SmileyyPK/schowek/releases/latest/download/Schowek-Windows.exe) |

Aplikacje nie są podpisane płatnym certyfikatem Apple ani Microsoft, więc przy pierwszym uruchomieniu system zapyta o zgodę: na macOS **Ustawienia systemowe → Prywatność i ochrona → Otwórz mimo to**, na Windows **Więcej informacji → Uruchom mimo to**.

## 🚀 Instalacja

**macOS** — Python 3.10+ z Tk (`brew install python-tk@3.12`):

```bash
git clone https://github.com/SmileyyPK/schowek.git
cd schowek
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m schowek
```

**Windows** — Python 3.10+ z [python.org](https://www.python.org/downloads/) (Tk jest w zestawie):

```powershell
git clone https://github.com/SmileyyPK/schowek.git
cd schowek
py -3.12 -m venv .venv; .venv\Scripts\activate
pip install -r requirements.txt
python -m schowek
```

Bez okna konsoli: `pythonw -m schowek`.

## ⚙️ Jak to działa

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

- **Nasłuch.** Oba systemy mają licznik zmian schowka: `changeCount` na macOS
  i `GetClipboardSequenceNumber()` na Windowsie. Wątek porównuje go co pół sekundy — to
  praktycznie nic nie kosztuje, a treść czytamy tylko wtedy, gdy licznik się zmieni.
- **Skrót globalny.** Na macOS: Carbon `RegisterEventHotKey` wywołany przez `ctypes` —
  rezerwuje jedną kombinację i nie wymaga zgody na „Dostępność”, w przeciwieństwie do
  podsłuchiwania całej klawiatury. Na Windowsie: WinAPI `RegisterHotKey` w osobnym wątku
  z pętlą komunikatów `GetMessage`.
- **Tekst czy obrazek?** Word, Excel i Finder/Eksplorator dokładają do tekstu obrazek
  (podgląd, ikonę). Jeśli obok zwykłego tekstu jest wersja sformatowana (RTF/HTML) albo plik,
  zapisujemy tekst. Zrzut ekranu nie ma tekstu — zapisujemy obrazek.
- **Wątki i tkinter.** Okno nie może być ruszane z innego wątku, dlatego nowe wpisy trafiają
  do `queue.Queue`, którą okno opróżnia co 200 ms.
- **Obrazki.** macOS daje PNG albo TIFF, Windows — PNG albo `CF_DIB` (bitmapę bez nagłówka).
  Wszystko zamieniamy przez Pillow na PNG. Przy wklejaniu oddajemy dwa formaty, żeby zadziałało
  też w starszych aplikacjach.
- **Bez pętli.** Gdy kopiujesz wpis z historii, watcher wie, że to on zmienił schowek, i nie
  zapisuje tego jako nowej rzeczy.
- **Hasła.** Menedżery haseł oznaczają hasła specjalnym typem — na macOS
  `org.nspasteboard.ConcealedType` ([nspasteboard.org](http://nspasteboard.org)), na Windowsie
  `ExcludeClipboardContentFromMonitorProcessing` albo `CanIncludeInClipboardHistory = 0`.
  Takie wpisy są pomijane.

## 🧠 Czego się tu nauczysz

- **`threading` + `queue`** — praca w tle i bezpieczna komunikacja z interfejsem.
- **`pyobjc`, `pywin32`, `ctypes`** — wywoływanie natywnego API macOS i Windows z Pythona.
- **Kod wieloplatformowy** — wspólny interfejs (`Protocol`) i osobne implementacje dla systemów.
- **`sqlite3`** — tabela, indeks unikalny, `LIKE` z escapowaniem i własna funkcja SQL.
- **`Pillow`** — konwersja formatów i miniatury.
- **`hashlib`** — rozpoznawanie duplikatów po skrócie SHA-256.

## 📁 Struktura projektu

```
schowek/
├── __main__.py       # start aplikacji
├── app.py            # okno (customtkinter)
├── clipboard/
│   ├── base.py       # Clip, wspólny interfejs, konwersja obrazków
│   ├── _macos.py     # NSPasteboard (pyobjc)
│   └── _windows.py   # WinAPI (pywin32)
├── hotkey/
│   ├── _macos.py     # Carbon RegisterEventHotKey (ctypes)
│   └── _windows.py   # RegisterHotKey + pętla komunikatów (ctypes)
├── watcher.py        # wątek nasłuchujący
└── history.py        # historia w SQLite, limit, przypinanie, wyszukiwanie
tests/
└── test_*.py
.github/workflows/
└── tests.yml         # testy na macOS i Windowsie przy każdym pushu
```

## 🧪 Testy

```bash
python -m unittest -v
```

Na macOS testy korzystają z prywatnej tablicy schowka (`pasteboardWithUniqueName`),
więc nie nadpisują tego, co masz skopiowane. Windows nie ma prywatnych schowków, dlatego
testy schowka Windows uruchamiają się tylko w GitHub Actions
(lokalnie: `set SCHOWEK_REAL_CLIPBOARD=1`).

## 📄 Licencja

MIT – możesz używać, zmieniać i rozpowszechniać ten kod, jeśli zostawisz informację o autorze. Pełna treść jest w pliku [LICENSE](LICENSE).
