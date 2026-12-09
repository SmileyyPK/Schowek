<div align="center">

# 📋 Schowek

**Menedżer schowka z historią — dla tekstu i obrazków.**

Pamięta ostatnie 100 skopiowanych rzeczy, pozwala w nich szukać,
przypinać ulubione i jednym kliknięciem wkleić coś sprzed godziny.

![Python](https://img.shields.io/badge/Python-3.10+-3776AB?logo=python&logoColor=white)
![macOS](https://img.shields.io/badge/macOS-NSPasteboard-000000?logo=apple&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-historia-003B57?logo=sqlite&logoColor=white)
![Pillow](https://img.shields.io/badge/Pillow-obrazki-8CAAE6)
![customtkinter](https://img.shields.io/badge/customtkinter-UI-1F6AA5)

</div>

---

## ✨ Co potrafi

| | Funkcja | Opis |
|---|---|---|
| 👂 | **Nasłuch w tle** | Osobny wątek wyłapuje każde ⌘C — w dowolnej aplikacji. |
| 🖼️ | **Tekst i obrazki** | Zrzuty ekranu, zdjęcia z przeglądarki, grafiki (PNG i TIFF) — z miniaturkami. |
| 🕘 | **Historia 100 wpisów** | Najnowsze na górze, duplikaty nie zaśmiecają listy, tylko wskakują na początek. |
| 🔍 | **Wyszukiwanie na żywo** | Filtruje w trakcie pisania, bez względu na wielkość liter — także `Ż` i `ż`. |
| 📌 | **Ulubione** | Przypięte wpisy są zawsze na górze, nie liczą się do limitu i przetrwają czyszczenie. |
| 🗂️ | **Filtry** | Wszystko · Tekst · Obrazki · Przypięte. |
| 🔐 | **Prywatność** | Ignoruje hasła z menedżerów haseł; przełącznik „Wstrzymaj zapisywanie”. |
| 💾 | **Pamięć między uruchomieniami** | Historia w SQLite w `~/.schowek/`. |

## ⌨️ Skróty

| Skrót | Akcja |
|---|---|
| klik na wpis | skopiuj go z powrotem do schowka |
| `⌘F` | przejdź do wyszukiwarki |
| `Enter` w wyszukiwarce | skopiuj pierwszy wynik |
| `Esc` | wyczyść wyszukiwanie |

## 🚀 Instalacja

Potrzebny jest macOS i Python 3.10+ z Tk (`brew install python-tk@3.12`).

```bash
git clone https://github.com/SmileyyPK/schowek.git
cd schowek
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m schowek
```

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

- **Nasłuch.** macOS nie wysyła zdarzenia „skopiowano”, ale schowek ma licznik `changeCount`,
  który rośnie przy każdej zmianie. Wątek porównuje go co pół sekundy — to praktycznie nic
  nie kosztuje, a treść czytamy tylko wtedy, gdy licznik się zmieni.
- **Wątki i tkinter.** Okno nie może być ruszane z innego wątku, dlatego nowe wpisy trafiają
  do `queue.Queue`, którą okno opróżnia co 200 ms.
- **Obrazki.** Schowek podaje PNG albo TIFF; TIFF zamieniamy na PNG przez Pillow. Przy wklejaniu
  oddajemy oba formaty, żeby zadziałało też w starszych aplikacjach.
- **Bez pętli.** Gdy kopiujesz wpis z historii, watcher wie, że to on zmienił schowek, i nie
  zapisuje tego jako nowej rzeczy.
- **Hasła.** Menedżery haseł oznaczają hasła typem `org.nspasteboard.ConcealedType`
  ([nspasteboard.org](http://nspasteboard.org)) — takie wpisy są pomijane.

## 🧠 Czego się tu nauczysz

- **`threading` + `queue`** — praca w tle i bezpieczna komunikacja z interfejsem.
- **`pyobjc`** — wywoływanie natywnego API macOS (AppKit) z Pythona.
- **`sqlite3`** — tabela, indeks unikalny, `LIKE` z escapowaniem i własna funkcja SQL.
- **`Pillow`** — konwersja formatów i miniatury.
- **`hashlib`** — rozpoznawanie duplikatów po skrócie SHA-256.

## 📁 Struktura projektu

```
schowek/
├── __main__.py    # start aplikacji
├── app.py         # okno (customtkinter)
├── clipboard.py   # odczyt i zapis schowka macOS — tekst i obrazki
├── watcher.py     # wątek nasłuchujący
└── history.py     # historia w SQLite, limit, przypinanie, wyszukiwanie
tests/
└── test_*.py      # testy na prywatnej tablicy — nie ruszają Twojego schowka
```

## 🧪 Testy

```bash
python -m unittest -v
```

Testy korzystają z osobnej, prywatnej tablicy schowka (`pasteboardWithUniqueName`),
więc nie nadpisują tego, co masz skopiowane.
