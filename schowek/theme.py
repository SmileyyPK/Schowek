"""Wygląd jak na stronie smileyy.: czarne tło, czerwony akcent, Space Grotesk + JetBrains Mono.

Tylko ciemny motyw. Ikony rysujemy w Pillow (liniowe, jak na stronie) z nadpróbkowaniem,
żeby były gładkie — emoji wyglądają inaczej na każdym systemie.
"""

from __future__ import annotations

import base64
import io
import tkinter
from pathlib import Path
from typing import Callable

import customtkinter as ctk
from PIL import Image, ImageChops, ImageDraw

from .tk_fonts import mono, sans

ASSETS = Path(__file__).resolve().parent / "assets"
APP_ICON = ASSETS / "icon.png"
APP_ICO = ASSETS / "icon.ico"  # pasek tytułu na Windowsie (zamiast niebieskiej ikony customtkinter)

# ---------- kolory (dokładnie te ze strony) ----------
BG = "#070708"        # tło okna
BG_2 = "#0c0c0e"      # stopka
PANEL = "#101012"     # lista, karty
PANEL_2 = "#151518"   # hover, pola wpisywania
LINE = "#1c1c1f"      # cienkie obramowania
LINE_2 = "#2e2e31"    # mocniejsze obramowania
TEXT = "#f5f5f6"
MUTED = "#a1a1aa"
DIM = "#63636c"
RED = "#ff2a3d"
RED_HOVER = "#ff4757"
RED_2 = "#d10022"
RED_SOFT = "#26090c"
RED_LINE = "#7a1520"
OK = "#22c55e"        # tylko kropka „działa”
ERROR_TEXT = "#fca5ad"
ON_RED = "#0a0a0a"    # tekst na czerwonym przycisku
ON_SELECTED = "#ffd0d4"  # biały 78% na zaznaczonym (czerwonym) wierszu
ICON_BG = "#1a1a1d"   # kwadrat pod ikoną w wierszu listy


class Picture(ctk.CTkImage):
    """CTkImage, który oddaje obraz do Tk jako PNG, a nie przez ImageTk z Pillow.

    W części kompilacji Pythona (np. python-build-standalone, z którego korzysta uv) Tk jest
    wbudowane tak, że ImageTk nie może się do niego podłączyć — zwykły CTkImage wywraca wtedy okno.
    Tk 8.6 sam czyta PNG (z przezroczystością), więc ta droga działa wszędzie.
    """

    def __init__(self, image: Image.Image, size: tuple[int, int]) -> None:
        super().__init__(light_image=image, size=size)
        self._picture = image.convert("RGBA")
        self._wanted = size
        self._photos: dict[tuple[int, int], tkinter.PhotoImage] = {}

    def create_scaled_photo_image(self, widget_scaling: float, appearance_mode: str) -> tkinter.PhotoImage:
        size = (max(1, round(self._wanted[0] * widget_scaling)), max(1, round(self._wanted[1] * widget_scaling)))
        if size not in self._photos:
            buffer = io.BytesIO()
            self._picture.resize(size, Image.LANCZOS).save(buffer, format="PNG")
            self._photos[size] = tkinter.PhotoImage(data=base64.b64encode(buffer.getvalue()).decode("ascii"))
        return self._photos[size]


def font(size: int, bold: bool = False) -> ctk.CTkFont:
    return ctk.CTkFont(family=sans(), size=size, weight="bold" if bold else "normal")


def mono_font(size: int, bold: bool = False) -> ctk.CTkFont:
    return ctk.CTkFont(family=mono(), size=size, weight="bold" if bold else "normal")


# ---------- ikony (siatka 24×24 jak w zestawie lucide, kreska 2) ----------

_SUPER = 8  # rysujemy 8× większe i zmniejszamy — gładkie krawędzie także na Windowsie


def _stroke(draw: ImageDraw.ImageDraw, points: list, color: str, width: float = 2) -> None:
    """Linia łamana z zaokrąglonymi końcami i łączeniami."""
    pts = [(x * _SUPER, y * _SUPER) for x, y in points]
    w = width * _SUPER
    draw.line(pts, fill=color, width=round(w), joint="curve")
    for x, y in pts:
        draw.ellipse((x - w / 2, y - w / 2, x + w / 2, y + w / 2), fill=color)


def _box(draw: ImageDraw.ImageDraw, x0, y0, x1, y1, r, color: str, width: float = 2, fill: bool = False) -> None:
    s = _SUPER
    if fill:
        draw.rounded_rectangle((x0 * s, y0 * s, x1 * s, y1 * s), r * s, fill=color)
    else:
        h = width / 2  # Pillow rysuje obrys do środka — poszerzamy, żeby kreska leżała na krawędzi
        draw.rounded_rectangle(((x0 - h) * s, (y0 - h) * s, (x1 + h) * s, (y1 + h) * s), (r + h) * s,
                               outline=color, width=round(width * s))


def _arc(draw: ImageDraw.ImageDraw, cx, cy, r, start, end, color: str, width: float = 2) -> None:
    s, R = _SUPER, r + width / 2
    draw.arc(((cx - R) * s, (cy - R) * s, (cx + R) * s, (cy + R) * s), start, end, fill=color, width=round(width * s))


def _search(d, c):
    _arc(d, 11, 11, 7, 0, 360, c)
    _stroke(d, [(16.2, 16.2), (21, 21)], c)


def _pin(d, c, filled=False):
    body = [(9, 6), (15, 6), (15, 10.8), (18.6, 13.6), (19, 17), (5, 17), (5.4, 13.6), (9, 10.8)]
    if filled:
        d.polygon([(x * _SUPER, y * _SUPER) for x, y in body], fill=c)
        _box(d, 7, 2, 17, 6.5, 2, c, fill=True)
    else:
        _box(d, 7, 2, 17, 6, 2, c)
        _stroke(d, body[2:] + [body[0], body[1], body[2]], c)
        _stroke(d, [(9, 6), (9, 10.8)], c)
    _stroke(d, [(12, 17), (12, 22)], c)


def _trash(d, c):
    _stroke(d, [(3, 6), (21, 6)], c)
    _stroke(d, [(19, 6), (19, 20), (17, 22), (7, 22), (5, 20), (5, 6)], c)
    _stroke(d, [(8, 6), (8, 4), (10, 2), (14, 2), (16, 4), (16, 6)], c)
    _stroke(d, [(10, 11), (10, 17)], c)
    _stroke(d, [(14, 11), (14, 17)], c)


def _text(d, c):
    _stroke(d, [(4, 6), (20, 6)], c)
    _stroke(d, [(4, 12), (20, 12)], c)
    _stroke(d, [(4, 18), (14, 18)], c)


def _link(d, c):
    _arc(d, 7, 12, 5, 90, 270, c)
    _stroke(d, [(7, 7), (9, 7)], c)
    _stroke(d, [(7, 17), (9, 17)], c)
    _arc(d, 17, 12, 5, 270, 450, c)
    _stroke(d, [(15, 7), (17, 7)], c)
    _stroke(d, [(15, 17), (17, 17)], c)
    _stroke(d, [(8, 12), (16, 12)], c)


def _code(d, c):
    _stroke(d, [(16, 18), (22, 12), (16, 6)], c)
    _stroke(d, [(8, 6), (2, 12), (8, 18)], c)


def _image(d, c):
    _box(d, 3, 3, 21, 21, 3, c)
    _arc(d, 9, 9, 2, 0, 360, c)
    _stroke(d, [(21, 15), (16, 10), (5, 21)], c)


def _clipboard(d, c):
    _box(d, 8, 2, 16, 6, 1.5, c)
    _stroke(d, [(16, 4), (18, 4)], c)
    _arc(d, 18, 6, 2, 270, 360, c)
    _stroke(d, [(20, 6), (20, 20)], c)
    _arc(d, 18, 20, 2, 0, 90, c)
    _stroke(d, [(18, 22), (6, 22)], c)
    _arc(d, 6, 20, 2, 90, 180, c)
    _stroke(d, [(4, 20), (4, 6)], c)
    _arc(d, 6, 6, 2, 180, 270, c)
    _stroke(d, [(6, 4), (8, 4)], c)
    _stroke(d, [(8, 12), (16, 12)], c)
    _stroke(d, [(8, 16), (13, 16)], c)


_ICONS: dict[str, Callable] = {
    "search": _search,
    "pin": _pin,
    "pin-filled": lambda d, c: _pin(d, c, filled=True),
    "trash": _trash,
    "text": _text,
    "link": _link,
    "code": _code,
    "image": _image,
    "clipboard": _clipboard,
}

_cache: dict[tuple, Picture] = {}


def icon(name: str, color: str, size: int = 16) -> Picture:
    """Ikona w danym kolorze (z pamięci podręcznej — wiersze listy tworzymy często)."""
    key = (name, color, size)
    if key not in _cache:
        big = Image.new("RGBA", (24 * _SUPER, 24 * _SUPER), (0, 0, 0, 0))
        _ICONS[name](ImageDraw.Draw(big), color)
        # 4× rozdzielczości docelowej: ostre także przy skalowaniu 150–200% na Windowsie
        image = big.resize((size * 4, size * 4), Image.LANCZOS)
        _cache[key] = Picture(image, (size, size))
    return _cache[key]


def rounded(image: Image.Image, radius: int) -> Image.Image:
    """Zaokrągla rogi obrazka (miniatury w liście)."""
    image = image.convert("RGBA")
    w, h = image.size
    mask = Image.new("L", (w * 4, h * 4), 0)
    ImageDraw.Draw(mask).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), radius * 4, fill=255)
    mask = mask.resize((w, h), Image.LANCZOS)
    image.putalpha(ImageChops.multiply(image.getchannel("A"), mask))
    return image


def app_icon(size: int) -> Picture | None:
    if not APP_ICON.exists():
        return None
    with Image.open(APP_ICON) as image:
        return Picture(image.convert("RGBA"), (size, size))


# ---------- gotowe elementy ----------


def ghost_button(master, text: str, command, danger: bool = False, **kwargs) -> ctk.CTkButton:
    """Przycisk „ghost” ze strony: przezroczysty, cienki obrys; po najechaniu obrys się rozjaśnia."""
    idle, hot = (LINE_2, RED_LINE) if danger else (LINE_2, TEXT)
    button = ctk.CTkButton(
        master, text=text, command=command, height=34, corner_radius=17, border_width=1,
        fg_color="transparent", border_color=idle, text_color=ERROR_TEXT if danger else TEXT,
        hover_color=RED_SOFT if danger else PANEL_2, font=font(13, bold=True), **kwargs,
    )
    button.bind("<Enter>", lambda _: button.configure(border_color=hot))
    button.bind("<Leave>", lambda _: button.configure(border_color=idle))
    return button


def kbd(master, text: str, bg: str = BG_2) -> ctk.CTkFrame:
    """Klawisz: mono na tle panel-2 z obrysem line-2."""
    box = ctk.CTkFrame(master, fg_color=PANEL_2, border_width=1, border_color=LINE_2, corner_radius=6,
                       bg_color=bg)
    ctk.CTkLabel(box, text=text, font=mono_font(11), text_color=MUTED, height=16).pack(padx=6, pady=2)
    return box
