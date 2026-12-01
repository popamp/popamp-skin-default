"""The main window, the equalizer and the playlist, on the shared title bar and their shade bars.

Their bodies are the classic sheets' pictures where the classic layout has them, so a classic skin and this one
keep one look below the title. The bars are the shared ones: the title bar with each window's name, and a shade
bar per window with what the shaded window shows. Each window's buttons are on both of its bars, at the same
places; Shade turns into Unshade while the window is shaded.
"""
import art_controls as ctl
from art_main import MAIN_H, MONO_STEREO, MONO_STEREO_TOP, MONOSTER
import art_title as tb
from parts import CELL_H, TITLE_H, text_width
from windows import area, bar_button, frames, bar_view, element, shade_bar_pieces, shade_button, title_letters_of, toml

TRANSPORT = (
    ("previous", "back5s", "start-of-list"),
    ("play", "open-file", "open-url"),
    ("pause", None, None),
    ("stop", "stop-fadeout", "stop-after-current"),
    ("next", "fwd5s", "end-of-list"),
    ("open-file", "open-folder", "open-url"),
)
TRANSPORT_MENUS = ("previous", "play", "pause", "stop", "next", "eject")


def clicks(i):
    """What transport button `i` runs on a click, with Shift and with Ctrl."""
    plain, shift, ctrl = TRANSPORT[i]
    return {"click": plain} | ({"shift": shift, "ctrl": ctrl} if shift else {})


def pair(sheet, x, y, w, h, dy):
    """An area of a sheet, focused, and `dy` lower while the window is not."""
    return {"normal": area(sheet, x, y, w, h), "inactive": area(sheet, x, y + dy, w, h)}


def name_image(window, x, table):
    """The window's name on a shade bar, by focus."""
    w = text_width(tb.NAMES[window])
    name = lambda y: {"file": f"title/name-{window}.svg", "area": [0, y, w, TITLE_H]}
    return element("image", (x, 0, w, TITLE_H), table, normal=name(0), inactive=name(TITLE_H + 1))


def window_head(id, placement, empty_press, wheel):
    return ["", "[[window]]", f'id = "{id}"', f'placement = "{placement}"', f'empty_press = "{empty_press}"', *wheel]


# --- the main window -------------------------------------------------------------------------------------


def main_window():
    v = "normal"
    e = window_head("main", "free", "move-if-easy", ["wheel_volume = 8"])
    e += ["", "[window.normal]", f"size = [275, {MAIN_H}]", 'cursor = "normal"', *title_letters_of("main")]
    e += element("image", (0, TITLE_H, 275, MAIN_H - TITLE_H), v, normal=area("main", 0, TITLE_H, 275, MAIN_H - TITLE_H))
    e += element("drag", (0, 0, 275, TITLE_H), v, double="toggle-windowshade", cursor="titlebar")
    e += clutter_bar(v)
    e += status(v)
    e += element("clock", (36, 26, 63, 13), v, hide="stopped")
    e += element("button", (36, 26, 63, 13), v, press="toggle-time-mode", menu="time")
    e += element("marquee", (109, 24, 158, 12), v, area=[2, 3, 154, 6], double="file-info", cursor="songname",
                 tip="Song Title (right-click for options)", menu="song-title")  # fmt: skip
    e += element("text", (111, 43, 15, 6), v, text="kbps")
    e += element("text", (156, 43, 10, 6), v, text="khz")
    e += mono_stereo(v)
    e += element("vis", (24, 43, 76, 16), v)
    e += element("button", (24, 43, 76, 16), v, press="cycle-vis-mode", menu="vis")
    e += element("slider", (16, 76, ctl.POSITION_W, ctl.POSITION_H), v, value="position", track=ctl.position_track(),
                 thumb=ctl.position_thumb(), live=False, show="seekable", cursor="posbar", menu="seek")  # fmt: skip
    for value, x, more in (("volume", 107, {}), ("balance", 177, {"map": "from-middle", "detent": 16})):
        (w, h), track, thumb = ctl.slider(value)
        track |= {"map": more.pop("map")} if "map" in more else {}
        e += element("slider", (x, 57, w, h), v, value=value, track=track, thumb=thumb, **more, cursor="volbal")
    # the transport's bottoms on one row, Open a pixel up from it
    for i, (name, x) in enumerate((("previous", 16), ("play", 39), ("pause", 62), ("stop", 85), ("next", 108), ("eject", 136))):
        (w, h), looks = ctl.transport(name)
        e += element("button", (x, 110 - h - (i == 5), w, h), v, **looks, **clicks(i), menu=TRANSPORT_MENUS[i])
    x = 164  # Shuffle, and Repeat right after it, as in the bar
    for name, command in (("shuffle", "toggle-shuffle"), ("repeat", "toggle-repeat")):
        (w, h), looks = ctl.toggle(name)
        e += element("toggle", (x, 93, w, h), v, **looks, flag=name, click=command, menu=name)
        x += w
    for name, x, flag, command in (("eq", 219, "eq-window", "toggle-eq-window"), ("playlist", 242, "playlist-window", "toggle-playlist-window")):
        (w, h), looks = ctl.toggle(name)
        e += element("toggle", (x, 58, w, h), v, **looks, flag=flag, click=command)
    e += ["", "[window.shade]", "size = [275, 14]", 'cursor = "wsnormal"', 'shade_bar = "main"']
    e += main_buttons()
    return e


def main_buttons():
    e = element("button", (6, 3, tb.BOX, tb.BOX), "window.bar_button", corner="left", gap=[0, tb.MENU_GAP],
                normal=_title("menu"), pressed=_title("menu", True), menu_press="main", cursor="mainmenu", tip="Main Menu")  # fmt: skip
    e += bar_button("min", 22, gap=[tb.GAP, 0], click="minimize", cursor="min", tip="Minimize")
    e += shade_button(12, "toggle-windowshade", cursor="winbut", tip="Toggle Windowshade Mode")
    e += bar_button("close", 2, click="exit", cursor="close", tip="Close")
    return e


def _title(glyph, pressed=False):
    return {"file": f"title/{glyph}.svg", "area": [tb.BOX if pressed else 0, 0, tb.BOX, tb.BOX]}


def mono_stereo(v, gap=4):
    """MONO and STEREO, `gap` apart in the middle of their well, each lit while the track is."""
    words = [(word, text_width(word)) for word in ("MONO", "STEREO")]
    wx, wy, ww, wh = MONOSTER
    x, y, h = wx + 1 + (ww - 2 - sum(w for _, w in words) - gap) // 2, wy + 1, wh - 2  # inside the well's rim
    sy = MONO_STEREO_TOP - (h - CELL_H) // 2  # the sheet's row at the well's inner top, the words in its middle
    e = []
    for word, w in words:
        sx = MONO_STEREO[word]
        e += element("image", (x, y, w, h), v, normal=area("monoster", sx, 12 + sy, w, h), on=area("monoster", sx, sy, w, h), lit=word.lower())
        x += w + gap
    return e


def clutter_bar(v):
    """The O A I D V buttons; A and D light up while their option is on."""
    e = element("image", (10, 21, 8, 41), v, normal=area("titlebar", 304, 0, 8, 41))  # inside the display's well, 21 to 61
    lit = lambda x, y, w, h: {k: area("titlebar", x, y, w, h) for k in ("pressed", "on", "on_pressed")}
    lit_button = lambda x, y, w, h: {"pressed": area("titlebar", x, y, w, h)}
    e += element("button", (10, 21, 8, 11), v, menu_press="options", tip="Options Menu")
    e += element("toggle", (10, 32, 8, 7), v, **lit(312, 55, 8, 7), flag="always-on-top", click="toggle-always-on-top",
                 tip="Toggle Always-On-Top")  # fmt: skip
    e += element("button", (10, 39, 8, 7), v, **lit_button(320, 62, 8, 7), click="file-info", tip="File Info Box")
    e += element("toggle", (10, 46, 8, 8), v, **lit(328, 69, 8, 8), flag="double-size", click="toggle-double-size",
                 tip="Toggle Doublesize Mode")  # fmt: skip
    e += element("button", (10, 54, 8, 8), v, **lit_button(336, 77, 8, 7), menu_release="vis", tip="Visualization Menu", menu="vis")
    return e


def status(v):
    """Play, pause or stop, and the lamp beside it."""
    e = element("image", (26, 28, 9, 9), v, normal=area("playpaus", 0, 0, 9, 9), show="playing")
    e += element("image", (24, 28, 3, 9), v, normal=area("playpaus", 39, 0, 3, 9), show="playing")
    e += element("image", (26, 28, 9, 9), v, normal=area("playpaus", 9, 0, 9, 9), show="paused")
    e += element("image", (26, 28, 9, 9), v, normal=area("playpaus", 18, 0, 9, 9), show="stopped")
    return e


def main_shade_bar():
    """The shaded main window: its name, the clock, the small transport and the position."""
    t = "shade_bars.main.element"
    strip = lambda x, w, h, y=2: area("titlebar", 27 + x, 29 + y, w, h)  # the classic sheet's shaded strip
    e = ["", "[shade_bars.main]", *shade_bar_pieces()]
    e += element("drag", (0, 0, "end", TITLE_H), t, double="toggle-windowshade")
    e += name_image("main", 20, t)
    e += element("image", (127, 2, 31, 10), t, normal=strip(127, 31, 10))
    e += element("image", (167, 2, 59, 10), t, normal=strip(167, 59, 10))
    e += element("image", (226, 4, 17, 7), t, normal=strip(226, 17, 7, 4))
    e += element("text", (130, 4, 25, 6), t, text="short-time", hide="stopped")
    e += element("slider", (226, 4, 17, 7), t, value="position", track=frames("titlebar", (0, 36, 17, 7)),
                 thumb={"normal": area("titlebar", 20, 36, 3, 7)}, live=False, show="seekable", cursor="wsposbar")  # fmt: skip
    spots = ((169, 8), (177, 10), (187, 10), (197, 9), (206, 8), (216, 9))
    for i, (x, w) in enumerate(spots):
        e += element("button", (x, 2, w, 10), t, **clicks(i))
    return e


# --- the equalizer -----------------------------------------------------------------------------------------


def eq_window():
    v = "normal"
    e = window_head("equalizer", "docked", "move", ["wheel_volume = 8"])
    e += ["", "[window.normal]", "size = [275, 116]", 'cursor = "eqnormal"', *title_letters_of("eq")]
    e += element("image", (0, TITLE_H, 275, 116 - TITLE_H), v, normal=area("eqmain", 0, TITLE_H, 275, 116 - TITLE_H))
    e += element("drag", (0, 0, 275, TITLE_H), v, double="toggle-eq-shade", cursor="eqtitle")
    for name, x, flag, command in (("on", 14, "eq-on", "toggle-eq"), ("auto", 40, "eq-autoload", "toggle-eq-autoload")):
        (w, h), looks = ctl.eq_button(name)
        e += element("toggle", (x, 18, w, h), v, **looks, flag=flag, click=command)
    (w, h), looks = ctl.eq_button("presets")
    e += element("button", (217, 18, w, h), v, **looks, menu_press="eq-presets", menu="eq-presets")
    track, thumb = ctl.eq_slider()
    thumb = {k: t | {"offset": [1, 0]} for k, t in thumb.items()}
    for value, x in [("preamp", 21)] + [(f"eq-band-{i + 1}", 78 + 18 * i) for i in range(10)]:
        e += element("slider", (x, 38, 14, 63), v, value=value, vertical=True, track=track | {"map": "falling"},
                     thumb=thumb, reset=31, wheel_step=-2, cursor="eqslid", menu="eq-presets")  # fmt: skip
    e += element("eq-graph", (86, 17, 113, 19), v, ground=area("eqmain", 0, 294, 113, 19), line=area("eqmain", 115, 294, 1, 19),
                 preamp=area("eqmain", 0, 314, 113, 1))
    e += ["", "[window.shade]", "size = [275, 14]", 'cursor = "eqnormal"', 'shade_bar = "eq"']
    e += shade_button(12, "toggle-eq-shade")
    e += bar_button("close", 2, click="toggle-eq-window", cursor="eqclose")
    return e


def eq_shade_bar():
    """The shaded equalizer: its name, the volume and balance, the rules up to the buttons."""
    t = "shade_bars.eq.element"
    e = ["", "[shade_bars.eq]", *shade_bar_pieces()]
    e += element("drag", (0, 0, "end", TITLE_H), t, double="toggle-eq-shade", cursor="eqtitle")
    e += name_image("eq", 8, t)
    e += element("image", (60, 3, 99, 9), t, normal=area("eq_ex", 60, 3, 99, 9))
    e += element("image", (163, 3, 44, 9), t, normal=area("eq_ex", 163, 3, 44, 9))
    rules = lambda y: {"file": "title/fill.svg", "area": [0, y, tb.TILE, TITLE_H]}
    e += element("image", (211, 0, f"end-{tb.GAP + 21}", TITLE_H), t, normal=rules(0), inactive=rules(TITLE_H + 1), fill="tile")
    for value, (x, y, w, h), xs, detent in (("volume", (61, 4, 97, 7), (1, 4, 7), 0), ("balance", (164, 4, 42, 7), (11, 14, 17), 4)):
        thirds = [area("eq_ex", tx, 30, 3, 7) for tx in xs]
        e += element("slider", (x, y, w, h), t, value=value, thumb_thirds=thirds, detent=detent, cursor="volbal")
    return e


# --- the playlist -------------------------------------------------------------------------------------------


def playlist_window():
    v = "normal"
    pl = lambda x, y, w, h: area("pledit", x, y, w, h)
    under = lambda x: pair("pledit", x, TITLE_H, 25, 20 - TITLE_H, 21)  # the panel under the bar, above the list
    e = window_head("playlist", "docked", "nothing", ["wheel_scrolls_list = true"])
    e += ["", "[window.normal]", "size = [275, 116]", "resize_step = [25, 29]", 'cursor = "pnormal"', *title_letters_of("playlist")]
    e += element("image", (0, TITLE_H, 25, 20), v, **under(0))
    e += element("image", (25, TITLE_H, "end-25", 20), v, **under(127), fill="tile")
    e += element("image", ("end-25", TITLE_H, "end", 20), v, **under(153))
    e += element("image", (0, 20, 12, "end-38"), v, normal=pl(0, 42, 12, 29), fill="tile")
    e += element("image", ("end-20", 20, "end", "end-38"), v, normal=pl(31, 42, 20, 29), fill="tile")
    e += element("image", (125, "end-38", "end-150", "end"), v, normal=pl(179, 0, 25, 38), fill="tile")
    e += element("image", (0, "end-38", 125, "end"), v, normal=pl(0, 72, 125, 38))
    e += element("image", ("end-225", "end-38", "end-150", "end"), v, normal=pl(205, 0, 75, 38), min_width=350)
    e += element("image", ("end-150", "end-38", "end", "end"), v, normal=pl(126, 72, 150, 38))
    e += element("drag", (0, 0, "end", 20), v, double="toggle-pl-shade", cursor="ptbar")
    e += element("list", (12, 20, "end-20", "end-38"), v, menu="playlist-row")
    e += element("list-scroll", ("end-15", 20, "end-7", "end-38"), v, thumb={"normal": pl(52, 53, 8, 18), "pressed": pl(61, 53, 8, 18)},
                 cursor="pvscroll")  # fmt: skip
    e += element("text", ("end-143", "end-28", "end-58", "end-22"), v, text="playlist-time")
    e += element("text", ("end-82", "end-14", "end-52", "end-8"), v, text="playlist-clock", hide="stopped")
    e += element("vis", ("end-222", "end-28", "end-150", "end-10"), v, min_width=350)
    e += element("resize", ("end-20", "end-20", "end", "end"), v, cursor="psize")
    e += mini_transport(v)
    e += playlist_menus(v)
    e += ["", "[window.shade]", "size = [275, 14]", "resize_step = [25, 0]", 'cursor = "pwsnorm"', 'shade_bar = "playlist"']
    e += shade_button(11, "toggle-pl-shade", cursor="pwinbut")
    e += bar_button("close", 2, click="toggle-playlist-window", cursor="pclose")
    return e


def mini_transport(v):
    """The small transport signs in the bottom right, as spots that click."""
    spots = ((6, 8, "previous"), (14, 8, "play"), (22, 9, "pause"), (31, 8, "stop"), (39, 8, "next"), (48, 9, "open-file"))
    return [line for x, w, command in spots for line in element("button", (f"end-{150 - x}", "end-16", f"end-{150 - x - w}", "end-7"), v,
                                                                 click=command)]  # fmt: skip


# The pictures of the ADD, REM, SEL, MISC and LIST menus' items, bottom up (x, y of the item; pressed 23 to its right),
# what each runs, and the decorative bar left of each menu
MENUS = (
    (14, 0, ((149, {"click": "pl-add-files"}), (130, {"click": "pl-add-folder"}), (111, {"click": "pl-add-url"})), (48, 111, 54)),
    (43, 54, ((168, {"menu_release": "playlist-remove-misc"}), (149, {"click": "pl-remove-selected"}),
              (130, {"click": "pl-crop-selected"}), (111, {"click": "clear-playlist"})), (100, 111, 72)),
    (72, 104, ((149, {"click": "select-all"}), (130, {"click": "select-none"}), (111, {"click": "invert-selection"})), (150, 111, 54)),
    (101, 154, ((149, {"menu_release": "playlist-misc"}), (130, {"click": "file-info"}), (111, {"menu_release": "playlist-sort"})),
     (200, 111, 54)),
    ("end-44", 204, ((149, {"click": "playlist-open"}), (130, {"click": "playlist-save"}), (111, {"click": "clear-playlist"})),
     (250, 111, 54)),
)  # fmt: skip


def playlist_menus(v):
    e = []
    for left, sx, items, (bx, by, bh) in MENUS:
        entries = [{"normal": area("pledit", sx, y, 22, 18), "pressed": area("pledit", sx + 23, y, 22, 18)} | act for y, act in items]
        w = 22 if isinstance(left, str) else 25
        right = f"end-{44 - w}" if isinstance(left, str) else left + w
        bar = area("pledit", bx, by, 3, bh) | {"offset": [-3, -(len(items) - 1) * 18]}
        e += element("popup", (left, "end-30", right, "end-12"), v, item=entries, bar=bar)
    return e


def playlist_shade_bar():
    """The shaded playlist: the song's title along it."""
    t = "shade_bars.playlist.element"
    e = ["", "[shade_bars.playlist]", *shade_bar_pieces()]
    e += element("drag", (0, 0, "end", TITLE_H), t, double="toggle-pl-shade")
    e += element("text", (5, 4, "end-55", 10), t, text="title")
    return e


def shade_bars():
    return [*main_shade_bar(), *eq_shade_bar(), *playlist_shade_bar()]


def windows():
    return [*main_window(), *bar_view(), *eq_window(), *playlist_window()]


__all__ = ["shade_bars", "windows", "toml"]
