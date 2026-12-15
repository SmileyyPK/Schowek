<p align="center">
  <img src="assets/icon.svg" width="128" height="128" alt="Schowek icon">
</p>

<h1 align="center">Schowek</h1>

<p align="center">
  <b>A clipboard manager with history for macOS and Windows.</b><br>
  Remembers the last 100 things you copied (text and images), lets you search them and pops up with a shortcut from anywhere.
</p>

<p align="center">
  <a href="https://github.com/SmileyyPK/Schowek/releases/latest"><img src="https://img.shields.io/github/v/release/SmileyyPK/Schowek?label=release&color=ff2a3d" alt="Latest release"></a>
  <img src="https://img.shields.io/badge/macOS-Apple%20Silicon%20%2B%20Intel-111?logo=apple" alt="macOS">
  <img src="https://img.shields.io/badge/Windows-10%20%7C%2011-0078D6?logo=windows&logoColor=white" alt="Windows 10 and 11">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/SQLite-history-003B57?logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/language-English%20%7C%20Polski-ff2a3d" alt="English and Polish">
  <img src="https://img.shields.io/badge/internet-not%20needed-2ea043" alt="Works offline">
  <a href="https://github.com/SmileyyPK/Schowek/actions/workflows/tests.yml"><img src="https://github.com/SmileyyPK/Schowek/actions/workflows/tests.yml/badge.svg" alt="Tests"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-blue" alt="MIT license"></a>
</p>

<p align="center">
  <a href="https://smileyypk.github.io/"><b>smileyypk.github.io</b></a> · all my apps in one place
</p>

---

## At a glance

| macOS | Windows | What happens |
|:---:|:---:|---|
| **⌃⌘V** | **Ctrl+Alt+V** | The clipboard history window **shows and hides** from any app. |
| type | type | The list **filters as you type**, ignoring letter case (also for accented letters like `Ż`/`ż`). |
| **Enter** | **Enter** | The first result goes back to the clipboard and the window hides. Paste right away. |

The fastest way: **shortcut → a few letters → Enter → paste**. Schowek runs in the background, the history never
leaves your computer, and passwords from password managers are not saved.

## Contents

- [Features](#-features)
- [Download](#-download)
- [First launch](#first-launch)
- [How to use](#how-to-use)
- [Settings](#settings)
- [Privacy](#privacy)
- [Troubleshooting](#troubleshooting)
- [Build from source](#build-from-source)
- [Architecture](#architecture)
- [Releasing a new version](#releasing-a-new-version)
- [Uninstall](#uninstall)
- [License](#license)

## ✨ Features

| | Feature | Description |
|---|---|---|
| 👂 | **Listens in the background** | A separate thread catches every copy in any app. |
| ⌨️ | **Global shortcut** | ⌃⌘V (macOS) and Ctrl+Alt+V (Windows) show and hide the window, no permissions needed. |
| 🖼️ | **Text and images** | Screenshots, pictures from the browser, graphics (PNG, TIFF, BMP) with thumbnails. Text from Word or Excel stays text. |
| 🕘 | **100-item history** | Newest on top. Duplicates don't clutter the list, they just jump to the top. |
| 🔍 | **Live search** | Filters as you type, ignoring letter case, including `Ż` and `ż`. |
| 📌 | **Pinned items** | Pinned items always stay on top, don't count towards the limit and survive clearing. |
| 🗂️ | **Filters** | All · Text · Images · Pinned. |
| ⏸️ | **Pause saving** | A switch for when you copy something you don't want in the history. |
| 🚀 | **Open at login** | One switch below the list. After login Schowek starts in the background without opening the window. |
| 💾 | **Remembers between runs** | History in SQLite in `~/.schowek/`. |
| 🌍 | **English or Polish** | English by default. Switch to Polski under the list; the window changes language instantly and remembers the choice. |
| 🔔 | **Update notice** | Asks GitHub for a new release at startup and once a day. If there is one, a bar with an **Update now** button appears above the list: the app downloads it, checks it, replaces itself and opens again. Click the version number in the footer to check right away. |
| 🌑 | **Black-and-red look** | Same as the [smileyypk.github.io](https://smileyypk.github.io) website. |

## 📥 Download

Ready-made builds, no Python needed, are in [Releases](https://github.com/SmileyyPK/Schowek/releases/latest)
and on [smileyypk.github.io](https://smileyypk.github.io):

| System | File |
|---|---|
| macOS – Apple Silicon (M1 and newer) | [Schowek-macOS-AppleSilicon.zip](https://github.com/SmileyyPK/Schowek/releases/latest/download/Schowek-macOS-AppleSilicon.zip) |
| macOS – Intel | [Schowek-macOS-Intel.zip](https://github.com/SmileyyPK/Schowek/releases/latest/download/Schowek-macOS-Intel.zip) |
| Windows 10 and 11 | [Schowek-Windows.exe](https://github.com/SmileyyPK/Schowek/releases/latest/download/Schowek-Windows.exe) |

**macOS:** unzip and drag `Schowek.app` to **Applications**. **Windows:** run `Schowek-Windows.exe`
(a single file, no installer).

## First launch

1. **System warning.** The app is not signed with a paid certificate, so the first time:
   on macOS go to **System Settings → Privacy & Security → Open Anyway**, on Windows click
   **More info → Run anyway**.
2. **The history window** shows up right away. Copy anything and it appears at the top of the list.
3. **Closing the window only hides it.** Schowek keeps saving history in the background. Bring it back with
   ⌃⌘V / Ctrl+Alt+V. To quit, click **Quit** or press ⌘Q / Ctrl+Q.
4. **Start with the system.** Turn on **Open at login** below the list. After login Schowek saves history
   from the first moment, and the window waits hidden behind the shortcut.

> Schowek needs no permissions: on the Mac the shortcut works without “Accessibility” access.

## How to use

Press the shortcut, type a few letters and press **Enter**: the first result is copied and the window hides,
so you can paste straight away. Click any entry to copy it, the pin to keep it on top, the bin to delete it.
The pills above the list switch between **All**, **Text**, **Images** and **Pinned**.

| macOS | Windows | Action |
|---|---|---|
| `⌃⌘V` | `Ctrl+Alt+V` | show / hide the window from any app |
| click | click | copy the entry back to the clipboard |
| `Enter` | `Enter` | copy the first result and hide the window |
| `⌘F` | `Ctrl+F` | jump to the search box |
| `Esc` | `Esc` | clear the search, press again to hide the window |
| `⌘Q` | `Ctrl+Q` | quit |

## Settings

Everything is below the list, no separate settings window:

| Setting | What it does |
|---|---|
| **Pause saving** | Stops saving new copies until you turn it off. The header shows **PAUSED**. |
| **Open at login** | Starts Schowek hidden in the background after login (on Windows only in the `.exe` build). |
| **Language: English / Polski** | Interface language. English by default; the window rebuilds in the new language right away. Saved in `~/.schowek/settings.json`. |
| **Clear** | Deletes the history (pinned items stay). |

**Started from [SmileyyHub](https://github.com/SmileyyPK/SmileyyHub).** The hub passes `--language en|pl`
(saved like the switch) and, for **Open full settings**, `--settings`: the window opens and **Open at login**
and **Language** flash red.

## Privacy

- 🌐 **The history never leaves your computer.** The only connection is the update check: one request
  to `api.github.com` for the latest release, with none of your data. Without internet Schowek works normally.
  Turn off automatic checks with the environment variable `SMILEYY_NO_UPDATE_CHECK=1`.
- 🔐 **Passwords are skipped.** Password managers mark passwords with a special type
  (macOS: `org.nspasteboard.ConcealedType`, [nspasteboard.org](http://nspasteboard.org); Windows:
  `ExcludeClipboardContentFromMonitorProcessing` or `CanIncludeInClipboardHistory = 0`). Schowek does not
  save such entries.
- ⏸️ **Pause saving** stops saving until you turn it back on.
- 🧹 **Clear** deletes the history (pinned items stay).
- 📂 **Data** lives in `~/.schowek/` (SQLite database, PNG images and `settings.json`).

## Troubleshooting

**The shortcut doesn't work**
- Another program may have taken the same key combination. Close it and start Schowek again.
- Check that Schowek is running (the window may be hidden, or the app was closed with **Quit**).

**An image was saved as text (or the other way round)**
- Word, Excel and Finder/Explorer add an image (preview, icon) to the text. When there is a formatted version
  (RTF/HTML) or a file next to the plain text, Schowek saves the text. A screenshot has no text, so it saves the image.

**macOS: “the app is damaged” or it won't open**
- Remove the quarantine attribute: `xattr -dr com.apple.quarantine /Applications/Schowek.app`.

**It doesn't start after login**
- Move the app to where it will stay (e.g. **Applications**) and run it once by hand: Schowek fixes the saved
  path itself.
- macOS: in **System Settings → General → Login Items** check that Schowek isn't turned off under
  “Allow in the Background”.
- Windows: the switch only works in the `.exe` build. Also check **Task Manager → Startup apps**.

## Build from source

**macOS:** Python 3.10+ with Tk (`brew install python-tk@3.12`):

```bash
git clone https://github.com/SmileyyPK/Schowek.git
cd Schowek
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python -m schowek
```

**Windows:** Python 3.10+ from [python.org](https://www.python.org/downloads/) (Tk is included):

```powershell
git clone https://github.com/SmileyyPK/Schowek.git
cd Schowek
py -3.12 -m venv .venv; .venv\Scripts\activate
pip install -r requirements.txt
python -m schowek
```

Without a console window: `pythonw -m schowek`. Downloadable build: `pip install pyinstaller` and `python packaging/build.py`.

**Tests:**

```bash
python -m unittest -v
```

The tests cover reading and writing text and images, the listener, the shortcut, the history (limit, duplicates,
pinning, search with Polish letters), the update check, start at login, and the language (English default,
switching to Polish, saved setting, no missing translations). On macOS they use a private pasteboard
(`pasteboardWithUniqueName`), so they don't overwrite what you have copied. Windows has no private clipboards,
so the Windows clipboard tests only run in GitHub Actions (locally: `set SCHOWEK_REAL_CLIPBOARD=1`).

## Architecture

```
schowek/
├── __main__.py       // app entry point
├── app.py            // window (customtkinter)
├── i18n.py           // all UI texts in English and Polish, t("key")
├── settings.py       // ~/.schowek/settings.json (interface language)
├── clipboard/
│   ├── base.py       // Clip, shared interface, image conversion
│   ├── _macos.py     // NSPasteboard (pyobjc)
│   └── _windows.py   // WinAPI (pywin32)
├── hotkey/
│   ├── _macos.py     // Carbon RegisterEventHotKey (ctypes)
│   └── _windows.py   // RegisterHotKey + message loop (ctypes)
├── watcher.py        // listener thread
├── updates.py        // update check (GitHub Releases)
├── selfupdate.py     // one-click update: verified download, swap after quitting, restart
├── autostart.py      // open at login: LaunchAgent (macOS), Run key (Windows)
└── history.py        // history in SQLite: limit, pinning, search
```

```
          every 0.5 s: did changeCount change?
 ┌──────────────┐        ┌──────────────────┐    queue    ┌──────────────┐
 │ NSPasteboard │ ─────▶ │ listener thread  │ ──────────▶ │    window    │
 │ (clipboard)  │ ◀───── │ ClipboardWatcher │             │ (customtk.)  │
 └──────────────┘  copy  └──────────────────┘             └──────┬───────┘
                                                                  │
                                                         ┌────────▼────────┐
                                                         │  SQLite + PNGs  │
                                                         │   ~/.schowek/   │
                                                         └─────────────────┘
```

**Listening.** Both systems have a clipboard change counter: `changeCount` on macOS and `GetClipboardSequenceNumber()`
on Windows. The thread compares it every half second, which costs practically nothing, and reads the content only
when the counter changes.

**Global shortcut.** On macOS: Carbon `RegisterEventHotKey` via `ctypes`. It reserves one key combination and
doesn't need “Accessibility” access, unlike listening to the whole keyboard. On Windows: WinAPI
`RegisterHotKey` in a separate thread with a `GetMessage` message loop.

**Threads and tkinter.** The window can't be changed from another thread, so new entries go into a `queue.Queue`
that the window drains every 100 ms.

**Images.** macOS gives PNG or TIFF, Windows PNG or `CF_DIB` (a bitmap without a header). Pillow converts
everything to PNG. When pasting, Schowek offers two formats so it also works in older apps. Duplicates are
recognised by their SHA-256 hash.

**Language.** Every visible text lives in `i18n.py` as an `en` and a `pl` dictionary. Without a saved setting
the app is in English (it doesn't follow the system language). Switching the language saves it to
`~/.schowek/settings.json` and rebuilds the window, keeping the search and the selected filter.

**Updates.** `updates.py` fetches `releases/latest` from the GitHub API in a separate thread, compares the version
with the tag the app was built from, and picks the file for your system. Builds run from source don't check
on their own, only when you click the version number.

**Open at login.** On macOS `autostart.py` writes the agent `~/Library/LaunchAgents/pl.smileyy.schowek.plist`,
which opens the app with the `--hidden` option. On Windows it writes the path to the `.exe` with the same option
to the `HKCU\Software\Microsoft\Windows\CurrentVersion\Run` key. Neither needs admin rights. On every start
Schowek checks that the saved path is still current.

**No loops.** When you copy an entry from the history, the listener thread knows it changed the clipboard itself
and doesn't save it as a new item.

## Releasing a new version

The [`release.yml`](.github/workflows/release.yml) workflow builds the macOS (Apple Silicon and Intel)
and Windows versions, tests the packaged app and publishes the files in Releases:

```bash
git tag v1.4.0
git push --tags
```

## Uninstall

1. Turn off **Open at login**, then click **Quit** (or ⌘Q / Ctrl+Q).
2. Delete `Schowek.app` from **Applications** or the `Schowek-Windows.exe` file.
3. Delete the history and settings: the `~/.schowek` folder (on Windows `%USERPROFILE%\.schowek`).

## License

[MIT](LICENSE): you can use, change and share this code as long as you keep the author notice.

---

<p align="center">Made by <a href="https://smileyypk.github.io">Smileyy</a> · more apps at <a href="https://smileyypk.github.io">smileyypk.github.io</a></p>
