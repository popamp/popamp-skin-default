"""The controls, each in a file of its own under controls/, which every window and view that shows it takes it from.

A control is drawn once, at the size it has in the bar view: the bar is 22 high, so a control there is an even
number of pixels high, and the main window and the equalizer lay theirs out to fit. In a file its states lie
side by side or one under the other, GAP apart, so none bleeds into the next at any scale.
"""
from art_eq import FRAME_H, FRAME_W, slider_frame
from art_main import sign
from parts import button, lettered_button, level_colour, press, thumb, well

GAP = 2
FRAMES = 28  # the frames of a slider's track, from its lowest to its highest
STATES = ((False, False), (False, True), (True, False), (True, True))  # a toggle's: off, off pressed, on, on pressed

# transport.svg: the buttons left to right, normal in the top row, pressed under it
TRANSPORT = (("previous", 23, 18), ("play", 23, 18), ("pause", 23, 18), ("stop", 23, 18), ("next", 22, 18), ("eject", 22, 16))
TRANSPORT_ROW = 18 + GAP

# toggles.svg: the toggles left to right, a row to each state: off, off pressed, on, on pressed
TOGGLES = (("shuffle", 47, 16, "SHUFFLE"), ("repeat", 28, 16, "REP"), ("eq", 23, 12, "EQ"), ("playlist", 23, 12, "PL"))
TOGGLE_ROW = 16 + GAP

# volume.svg and balance.svg: the track's frames one under the other, the thumb under them, normal and pressed
SLIDER_H, SLIDER_WELL = 14, 4
VOLUME_W, BALANCE_W = 68, 38
THUMB = (14, 12)
SLIDER_ROW = SLIDER_H + GAP
SLIDER_THUMB_Y = FRAMES * SLIDER_ROW

# position.svg: the main window's groove, the thumb under it, normal and pressed
POSITION_W, POSITION_H = 248, 10
POSITION_THUMB = (29, 10)

# eq-slider.svg: a band's frames, 14 to a row, the thumb under them; eq-buttons.svg: ON, AUTO and PRESETS
EQ_PER_ROW = 14
EQ_STEP = (FRAME_W + GAP, FRAME_H + GAP)
EQ_THUMB = (11, 11)
EQ_THUMB_Y = 2 * EQ_STEP[1]
EQ_BUTTONS = (("on", 26, "ON"), ("auto", 32, "AUTO"), ("presets", 44, "PRESETS"))  # the first two toggle, PRESETS only presses
EQ_BUTTON_H, EQ_BUTTON_ROW = 12, 12 + GAP


def across(items):
    """Where each of `items` (name, width, ...) starts, laid left to right GAP apart; and their whole width."""
    xs, x = {}, 0
    for name, w, *_ in items:
        xs[name] = x
        x += w + GAP
    return xs, x - GAP


TRANSPORT_X, TRANSPORT_W = across(TRANSPORT)
TOGGLES_X, TOGGLES_W = across(TOGGLES)
EQ_BUTTONS_X, EQ_BUTTONS_W = across(EQ_BUTTONS)


def pic(file, x, y, w, h):
    return {"file": f"controls/{file}.svg", "area": [x, y, w, h]}


# --- the pictures elements name ----------------------------------------------------------------------


def transport(name):
    """A transport button's size and its normal and pressed pictures."""
    w, h = next((w, h) for n, w, h in TRANSPORT if n == name)
    x = TRANSPORT_X[name]
    return (w, h), {"normal": pic("transport", x, 0, w, h), "pressed": pic("transport", x, TRANSPORT_ROW, w, h)}


def toggle(name):
    """A toggle's size and its pictures in its four states."""
    w, h = next((w, h) for n, w, h, _ in TOGGLES if n == name)
    x = TOGGLES_X[name]
    looks = ("normal", "pressed", "on", "on_pressed")
    return (w, h), {k: pic("toggles", x, TOGGLE_ROW * row, w, h) for row, k in enumerate(looks)}


def slider(name):
    """The volume's or the balance's track and thumb, the thumb in the middle of the track's height."""
    w = VOLUME_W if name == "volume" else BALANCE_W
    track = {"file": f"controls/{name}.svg", "first": [0, 0, w, SLIDER_H], "step": [0, SLIDER_ROW], "count": FRAMES}
    tw, th = THUMB
    offset = {"offset": [0, (SLIDER_H - th) // 2]}
    thumb = {"normal": pic(name, 0, SLIDER_THUMB_Y, tw, th) | offset, "pressed": pic(name, tw + GAP, SLIDER_THUMB_Y, tw, th) | offset}
    return (w, SLIDER_H), track, thumb


def position_thumb():
    tw, th = POSITION_THUMB
    y = POSITION_H + GAP
    return {"normal": pic("position", 0, y, tw, th), "pressed": pic("position", tw + GAP, y, tw, th)}


def position_track():
    return {"file": "controls/position.svg", "first": [0, 0, POSITION_W, POSITION_H]}


def eq_slider():
    """A band's track and thumb."""
    track = {"file": "controls/eq-slider.svg", "first": [0, 0, FRAME_W, FRAME_H], "step": list(EQ_STEP), "count": FRAMES,
             "per_row": EQ_PER_ROW}  # fmt: skip
    tw, th = EQ_THUMB
    thumb = {"normal": pic("eq-slider", 0, EQ_THUMB_Y, tw, th), "pressed": pic("eq-slider", tw + GAP, EQ_THUMB_Y, tw, th)}
    return track, thumb


def eq_button(name):
    """ON's and AUTO's four states, or PRESETS' normal and pressed."""
    w = next(w for n, w, _ in EQ_BUTTONS if n == name)
    x = EQ_BUTTONS_X[name]
    looks = ("normal", "pressed") if name == "presets" else ("normal", "pressed", "on", "on_pressed")
    return (w, EQ_BUTTON_H), {k: pic("eq-buttons", x, EQ_BUTTON_ROW * row, w, EQ_BUTTON_H) for row, k in enumerate(looks)}


# --- drawing them ----------------------------------------------------------------------------------------


def track(p, x, y, w, k, centre=False, h=SLIDER_H, well_h=SLIDER_WELL):
    """One frame of the volume or balance track: a well across its middle with the level in it, from the left or from the middle."""
    p.rect(x, y, w, h, "body")
    top = y + (h - well_h) // 2
    well(p, x, top, w, well_h)
    inside = w - 2
    n = round(inside * k / (FRAMES - 1))
    if centre:
        n = round(inside * k / (FRAMES - 1) / 2) * 2
        p.rect(x + 1 + (inside - n) // 2, top + 1, n, well_h - 2, level_colour(k))
    else:
        p.rect(x + 1, top + 1, n, well_h - 2, level_colour(k))


def draw_transport(p):
    for name, w, h in TRANSPORT:
        x = TRANSPORT_X[name]
        for y, pressed in ((0, False), (TRANSPORT_ROW, True)):
            button(p, x, y, w, h, pressed)
            d = press(pressed)
            sign(p, name, x + d, y + d, w, h, 8)


def draw_toggles(p):
    for name, w, h, word in TOGGLES:
        for row, (on, pressed) in enumerate(STATES):
            lettered_button(p, TOGGLES_X[name], TOGGLE_ROW * row, w, h, word, pressed, on)


def slider_drawing(w, centre):
    def draw(p):
        for k in range(FRAMES):
            track(p, 0, SLIDER_ROW * k, w, k, centre)
        tw, th = THUMB
        thumb(p, 0, SLIDER_THUMB_Y, tw, th)
        thumb(p, tw + GAP, SLIDER_THUMB_Y, tw, th, True)

    return draw


def draw_position(p):
    p.rect(0, 0, POSITION_W, POSITION_H, "body")
    well(p, 0, 3, POSITION_W, 4)
    p.rect(1, 4, POSITION_W - 2, 2, "green-dim")
    tw, th = POSITION_THUMB
    thumb(p, 0, POSITION_H + GAP, tw, th)
    thumb(p, tw + GAP, POSITION_H + GAP, tw, th, True)


def draw_eq_slider(p):
    for k in range(FRAMES):
        slider_frame(p, (k % EQ_PER_ROW) * EQ_STEP[0], (k // EQ_PER_ROW) * EQ_STEP[1], k)
    tw, th = EQ_THUMB
    thumb(p, 0, EQ_THUMB_Y, tw, th, grip="h")
    thumb(p, tw + GAP, EQ_THUMB_Y, tw, th, True, grip="h")


def draw_eq_buttons(p):
    for name, w, word in EQ_BUTTONS:
        states = ((False, False), (False, True)) if name == "presets" else STATES
        for row, (on, pressed) in enumerate(states):
            lettered_button(p, EQ_BUTTONS_X[name], EQ_BUTTON_ROW * row, w, EQ_BUTTON_H, word, pressed, None if name == "presets" else on)


def tall(rows, row, h):
    """The height of `rows` rows `row` apart, the last `h` high."""
    return (rows - 1) * row + h


PICTURES = {
    "transport": (TRANSPORT_W, TRANSPORT_ROW + 18, draw_transport),
    "toggles": (TOGGLES_W, tall(len(STATES), TOGGLE_ROW, 16), draw_toggles),
    "volume": (VOLUME_W, SLIDER_THUMB_Y + THUMB[1], slider_drawing(VOLUME_W, False)),
    "balance": (BALANCE_W, SLIDER_THUMB_Y + THUMB[1], slider_drawing(BALANCE_W, True)),
    "position": (POSITION_W, POSITION_H + GAP + POSITION_THUMB[1], draw_position),
    "eq-slider": (EQ_PER_ROW * EQ_STEP[0] - GAP, EQ_THUMB_Y + EQ_THUMB[1], draw_eq_slider),
    "eq-buttons": (EQ_BUTTONS_W, tall(len(STATES), EQ_BUTTON_ROW, EQ_BUTTON_H), draw_eq_buttons),
}
