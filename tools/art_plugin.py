"""The frame of plug-in windows below the shared title bar (art_title.py): a thin panel round the plug-in's
well and the resize grip in the bottom right corner. Under the bar a strip of the panel holds the well's upper
rim. The well itself is the plug-in's: the frame draws only its rims. windows.py lays the frame out.
"""
from parts import TITLE_H

TOP_H = 18  # the bar and the panel under it, the well's upper rim on its last row
SIDE = 5  # the panel left and right of the well, the well's rim on its inner column
BOTTOM = 10  # the panel under the well, its lower rim on the first row
END_W, TILE = 25, 8  # the bottom's right end with the grip, and the tiles
GRIP = 3  # rows of the grip's dots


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


def side(first):
    """A tile of the panel beside the well, its first column in role `first`."""

    def draw(p):
        p.rect(0, 0, SIDE, TILE, "body")
        p.rect(0, 0, 1, TILE, first)
        p.rect(SIDE - 1, 0, 1, TILE, "shadow")

    return draw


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


PICTURES = {
    "under-left": (SIDE, UNDER_H, under(SIDE, left_end=True)),
    "under-mid": (TILE, UNDER_H, under(TILE)),
    "under-right": (SIDE, UNDER_H, under(SIDE, right_end=True)),
    "left": (SIDE, TILE, side("edge")),
    "right": (SIDE, TILE, side("rim")),
    "bottom-left": (SIDE, BOTTOM, bottom_left),
    "bottom-mid": (TILE, BOTTOM, bottom_tile),
    "bottom-right": (END_W, BOTTOM, bottom_right),
}
