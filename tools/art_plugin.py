"""The frame of plug-in windows: a title bar with the window's name and Close, a thin panel round the
plug-in's well, and the resize grip in the bottom right corner.

The bar is the player's seven pieces: a corner at each end, the title in the middle between its two edges,
and a fill repeated between them. The player writes the plug-in's name on the title's back, as wide as the
name is; the edges keep the bar's rules off it. The letters are text.svg's, once in a focused title's ink and
once in an unfocused one's. Under the bar a strip of the panel holds the well's upper rim. The well itself is
the plug-in's: the frame draws only its rims. windows.py lays the frame out.
"""
from parts import CELL_H, CELL_W, ROWS, TITLE_H, letters, strip_ground, title_button, title_rules

TOP_H = 18  # the bar and the panel under it, the well's upper rim on its last row
SIDE = 5  # the panel left and right of the well, the well's rim on its inner column
BOTTOM = 10  # the panel under the well, its lower rim on the first row
CORNER_W, END_W, TILE = 9, 25, 8  # the bar's left corner, its right one with Close, and the tiles
EDGE_W = 3  # the title's edges: the gap between the rules and the name
BACK_W = 9  # the title's back
FOCUS = ((0, True), (TITLE_H + 1, False))  # a bar piece's row, focused and not
FOCUS_H = 2 * TITLE_H + 1
PRESSED_ROW = FOCUS_H + 1  # Close, pressed, in the right corner
CLOSE_X = END_W - 11
GRIP = 3  # rows of the grip's dots


def bar_left(p):
    for y, focused in FOCUS:
        strip_ground(p, 0, y, CORNER_W, focused, left=True)
        title_rules(p, 6, CORNER_W, y, focused)


def bar_fill(p):
    for y, focused in FOCUS:
        strip_ground(p, 0, y, TILE, focused)
        title_rules(p, 0, TILE, y, focused)


def bar_right(p):
    for y, focused in FOCUS:
        strip_ground(p, 0, y, END_W, focused, right=True)
        title_rules(p, 0, CLOSE_X - 4, y, focused)
        title_button(p, CLOSE_X, y + 3, "close")
    title_button(p, 0, PRESSED_ROW, "close", True)


def plain(w):
    """The bar's metal without its rules: the title's edges and its back."""

    def draw(p):
        for y, focused in FOCUS:
            strip_ground(p, 0, y, w, focused)

    return draw


UNDER_H = TOP_H - TITLE_H


def under(w, left_end=False, right_end=False):
    """The panel under the bar, the well's upper rim along its last row."""

    def draw(p):
        p.rect(0, 0, w, UNDER_H, "body")
        p.rect(0, UNDER_H - 1, w, 1, "shadow")
        if left_end:
            p.rect(0, 0, 1, UNDER_H, "edge")
            p.rect(1, UNDER_H - 1, SIDE - 2, 1, "body")
        if right_end:
            p.rect(1, UNDER_H - 1, SIDE - 1, 1, "body")
            p.rect(w - 1, 0, 1, UNDER_H, "shadow")

    return draw


def left(p):
    p.rect(0, 0, SIDE, TILE, "body")
    p.rect(0, 0, 1, TILE, "edge")
    p.rect(SIDE - 1, 0, 1, TILE, "shadow")


def right(p):
    p.rect(0, 0, SIDE, TILE, "body")
    p.rect(0, 0, 1, TILE, "rim")
    p.rect(SIDE - 1, 0, 1, TILE, "shadow")


def bottom_ground(p, w, left_end=False, right_end=False):
    """The panel under the well: the well's lower rim along its top, the window's edge along its bottom."""
    p.rect(0, 0, w, BOTTOM, "body")
    p.rect(0, 0, w, 1, "rim")
    p.rect(0, BOTTOM - 1, w, 1, "shadow")
    if left_end:
        p.rect(0, 0, SIDE, 1, "body")
        p.rect(SIDE - 1, 0, 1, 1, "shadow")
        p.rect(0, 0, 1, BOTTOM - 1, "edge")
    if right_end:
        p.rect(w - SIDE + 1, 0, SIDE - 1, 1, "body")
        p.rect(w - 1, 0, 1, BOTTOM, "shadow")


def bottom_left(p):
    bottom_ground(p, SIDE, left_end=True)


def bottom_tile(p):
    bottom_ground(p, TILE)


def bottom_right(p):
    bottom_ground(p, END_W, right_end=True)
    x, y = END_W - 3, BOTTOM - 3
    d = "".join(f"M{x - 2 * a} {y - 2 * b}h1v1h-1z" for a in range(GRIP) for b in range(GRIP - a))
    p.path(d, "edge")


def lettering(paint):
    """text.svg's letters in `paint` on nothing, in text.svg's cells, for the player to write names with."""

    def draw(p):
        for row, chars in enumerate(ROWS):
            for col, ch in enumerate(chars):
                letters(p, ch, col * CELL_W, row * CELL_H, paint)

    return draw


LETTERS_W, LETTERS_H = 31 * CELL_W, len(ROWS) * CELL_H

PICTURES = {
    "bar-left": (CORNER_W, FOCUS_H, bar_left),
    "bar-fill": (TILE, FOCUS_H, bar_fill),
    "bar-right": (END_W, PRESSED_ROW + 9, bar_right),
    "title-edge": (EDGE_W, FOCUS_H, plain(EDGE_W)),
    "title-back": (BACK_W, FOCUS_H, plain(BACK_W)),
    "under-left": (SIDE, UNDER_H, under(SIDE, left_end=True)),
    "under-mid": (TILE, UNDER_H, under(TILE)),
    "under-right": (SIDE, UNDER_H, under(SIDE, right_end=True)),
    "left": (SIDE, TILE, left),
    "right": (SIDE, TILE, right),
    "bottom-left": (SIDE, BOTTOM, bottom_left),
    "bottom-mid": (TILE, BOTTOM, bottom_tile),
    "bottom-right": (END_W, BOTTOM, bottom_right),
    "letters": (LETTERS_W, LETTERS_H, lettering("ink")),
    "letters-dull": (LETTERS_W, LETTERS_H, lettering("dull-ink")),
}
