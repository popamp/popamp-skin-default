"""The title bar every window shares, in the player's nine pieces, its title buttons and the letters the
player writes window names with.

The corners hold no buttons: the buttons are the windows', each drawn by itself on the plain button field the
player lays under them, as far from the corner as they and their gap reach. The left corner starts the two
rules, the fill carries them on up to the title's edges, and the title's back, its edges and the button field
are the bar's metal without them. Each piece is drawn focused on row 0 and not on row TITLE_H + 1.
"""
from parts import BOX, CELL_H, CELL_W, ROWS, TITLE_H, letters, strip_ground, text_width, title_button, title_rules

CORNER_W, RIGHT_W, TILE = 9, 2, 8  # the left corner, the right one (the end's dark line and a margin), the tiles
RULES_FROM = 6  # the rules from the bar's left end
GAP = 4  # the metal left of a window's right buttons, before the rules
MENU_GAP = 3  # the metal right of Main Menu, before the rules
FOCUS = ((0, True), (TITLE_H + 1, False))
FOCUS_H = 2 * TITLE_H + 1


def left(p):
    for y, focused in FOCUS:
        strip_ground(p, 0, y, CORNER_W, focused, left=True)
        title_rules(p, RULES_FROM, CORNER_W, y, focused)


def fill(p):
    for y, focused in FOCUS:
        strip_ground(p, 0, y, TILE, focused)
        title_rules(p, 0, TILE, y, focused)


def right(p):
    for y, focused in FOCUS:
        strip_ground(p, 0, y, RIGHT_W, focused, right=True)


def plain_left(p):
    """A shade bar's left end: the metal and the window's lit edge."""
    for y, focused in FOCUS:
        strip_ground(p, 0, y, RIGHT_W, focused, left=True)


def plain(p):
    """The metal without rules: the title's back and edges and the button field."""
    for y, focused in FOCUS:
        strip_ground(p, 0, y, TILE, focused)


def button(glyph):
    """A title button, up at x 0 and pressed at x BOX."""

    def draw(p):
        title_button(p, 0, 0, glyph)
        title_button(p, BOX, 0, glyph, True)

    return draw


def name(text):
    """A window's name in the letters on nothing, by focus, where the bar's title has it."""

    def draw(p):
        for y, focused in FOCUS:
            letters(p, text, 0, y + 4, "ink" if focused else "dull-ink")

    return draw


def name_picture(text):
    return (text_width(text), FOCUS_H, name(text))


def lettering(paint):
    """text.svg's letters in `paint` on nothing, in text.svg's cells, for the player to write names with."""

    def draw(p):
        for row, chars in enumerate(ROWS):
            for col, ch in enumerate(chars):
                letters(p, ch, col * CELL_W, row * CELL_H, paint)

    return draw


# The windows' names, title/name-<window>.svg
NAMES = {"main": "POPAMP", "eq": "EQUALIZER", "playlist": "PLAYLIST", "library": "MEDIA LIBRARY"}

LETTERS_W, LETTERS_H = 31 * CELL_W, len(ROWS) * CELL_H

PICTURES = {
    "left": (CORNER_W, FOCUS_H, left),
    "fill": (TILE, FOCUS_H, fill),
    "right": (RIGHT_W, FOCUS_H, right),
    "plain": (TILE, FOCUS_H, plain),
    "plain-left": (RIGHT_W, FOCUS_H, plain_left),
    "close": (2 * BOX, BOX, button("close")),
    "max": (2 * BOX, BOX, button("max")),
    "min": (2 * BOX, BOX, button("min")),
    "shade": (2 * BOX, BOX, button("shade")),
    "unshade": (2 * BOX, BOX, button("unshade")),
    "menu": (2 * BOX, BOX, button("menu")),
    "letters": (LETTERS_W, LETTERS_H, lettering("ink")),
    "letters-dull": (LETTERS_W, LETTERS_H, lettering("dull-ink")),
}
PICTURES |= {f"name-{window}": name_picture(text) for window, text in NAMES.items()}
