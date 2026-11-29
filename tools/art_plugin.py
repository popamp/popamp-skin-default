"""The frame of plug-in windows: a title strip with the window's name and Close, a thin panel round the
plug-in's well, and the resize grip in the bottom right corner.

The player writes the plug-in's name in the strip, so the strip is a left end, a tiled middle and a right end
with its rules, and the name's plate is a tile without them, laid under the name as wide as the name is. The
letters are text.svg's, once in a focused title's ink and once in an unfocused one's. The well itself is the
plug-in's: the frame draws only its rims. windows.py lays the frame out.
"""
from parts import CELL_H, CELL_W, ROWS, TITLE_H, letters, strip_ground, title_button, title_rules

TOP_H = 18  # the strip and the panel above the well; the well's upper rim on its last row
SIDE = 5  # the panel left and right of the well, the well's rim on its inner column
BOTTOM = 10  # the panel under the well, its lower rim on the first row
END_W, TILE = 25, 8
TITLE_W = 9  # the plate's tile
FOCUS = ((0, True), (TOP_H + 1, False))  # a top piece's row, focused and not
PRESSED_ROW = 2 * (TOP_H + 1)  # Close, pressed, in the right end
GRIP = 3  # rows of the grip's dots


def panel(p, x, y, w):
    """The panel under the strip, with the well's upper rim along its last row."""
    p.rect(x, y + TITLE_H, w, TOP_H - TITLE_H, "body")
    p.rect(x, y + TOP_H - 1, w, 1, "shadow")


def top_left(p):
    for y, focused in FOCUS:
        strip_ground(p, 0, y, END_W, focused, left=True)
        title_rules(p, 6, END_W, y, focused)
        panel(p, 0, y, END_W)
        p.rect(0, y + TITLE_H, 1, TOP_H - TITLE_H, "edge")
        p.rect(1, y + TOP_H - 1, SIDE - 2, 1, "body")


def top_tile(p):
    for y, focused in FOCUS:
        strip_ground(p, 0, y, TILE, focused)
        title_rules(p, 0, TILE, y, focused)
        panel(p, 0, y, TILE)


def top_right(p):
    close = END_W - 11
    for y, focused in FOCUS:
        strip_ground(p, 0, y, END_W, focused, right=True)
        title_rules(p, 0, close - 4, y, focused)
        title_button(p, close, y + 3, "close")
        panel(p, 0, y, END_W)
        p.rect(END_W - SIDE + 1, y + TOP_H - 1, SIDE - 1, 1, "body")
        p.rect(END_W - 1, y + TITLE_H, 1, TOP_H - TITLE_H, "shadow")
    title_button(p, 0, PRESSED_ROW, "close", True)


def plate(p):
    """The strip without its rules, under the name."""
    for y, focused in ((0, True), (TITLE_H + 1, False)):
        strip_ground(p, 0, y, TITLE_W, focused)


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
    "top-left": (END_W, PRESSED_ROW, top_left),
    "top-mid": (TILE, PRESSED_ROW, top_tile),
    "top-right": (END_W, PRESSED_ROW + 9, top_right),
    "plate": (TITLE_W, 2 * TITLE_H + 1, plate),
    "left": (SIDE, TILE, left),
    "right": (SIDE, TILE, right),
    "bottom-left": (SIDE, BOTTOM, bottom_left),
    "bottom-mid": (TILE, BOTTOM, bottom_tile),
    "bottom-right": (END_W, BOTTOM, bottom_right),
    "letters": (LETTERS_W, LETTERS_H, lettering("ink")),
    "letters-dull": (LETTERS_W, LETTERS_H, lettering("dull-ink")),
}
