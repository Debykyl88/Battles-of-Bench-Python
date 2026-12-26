"""High contrast for every screen that is shown as a canvas.

Text keeps its color where it can. What lies behind each line of text becomes
darker (or lighter, for dark ink on paper) until the words stand out clearly.
"""
from functools import lru_cache

from Scripts.Screens.canvas import WIDTH, Canvas, mix

# Contrast ratios as defined by WCAG: 7 is its strictest level for text.
TEXT, LINE = 7.0, 4.5
TERMINAL, NIGHT, DAY = (18, 19, 24), (6, 7, 12), (255, 255, 255)
# A line of words may contain this many empty cells in a row.
GAP = 2
# Two pixels of the picture in one cell. Between two words they belong to the gap.
HALVES = "▀▄"


@lru_cache(maxsize=16384)
def light(color):
    """Relative luminance from 0 to 1."""
    parts = [value / 255 for value in color]
    red, green, blue = (value / 12.92 if value <= .04045 else ((value + .055) / 1.055) ** 2.4 for value in parts)
    return .2126 * red + .7152 * green + .0722 * blue


def contrast(first, second):
    a, b = light(first), light(second)
    return (max(a, b) + .05) / (min(a, b) + .05)


@lru_cache(maxsize=16384)
def _toward(color, goal, against, ratio):
    """Move color toward goal until it reaches the ratio against another color."""
    for step in range(11):
        shown = mix(color, goal, step / 10)
        if contrast(shown, against) >= ratio:
            break
    return shown


def _kind(glyph):
    """Whether a glyph is a letter, a frame line or part of a picture."""
    if glyph in ("", " "):
        return None
    code = ord(glyph[0])
    return "picture" if 0x2580 <= code <= 0x259F else "line" if 0x2500 <= code <= 0x257F else "text"


def _runs(cells):
    """(first, last) cells of each stretch of words."""
    first = last = None
    for index, (glyph, *_) in enumerate(cells):
        kind = _kind(glyph)
        if kind == "text":
            if first is None:
                first = index
            last = index
        elif first is not None and (kind == "line" or kind and glyph not in HALVES or index - last > GAP) and glyph != "":
            yield first, last
            first = None
    if first is not None:
        yield first, last


def _middle(values):
    values = sorted(values)
    return values[len(values) // 2]


@lru_cache(maxsize=4096)
def _legible_row(cells):
    row = list(cells)
    for index, (glyph, ink, back, bold) in enumerate(row):
        if _kind(glyph) == "line" and ink:
            row[index] = glyph, _toward(ink, DAY, back or TERMINAL, LINE), back, bold
    for first, last in _runs(cells):
        letters = [cell for cell in cells[first:last + 1] if _kind(cell[0]) == "text"]
        behind = _middle(light(cell[2] or TERMINAL) for cell in letters)
        dark_ink = _middle(light(cell[1] or DAY) for cell in letters) < behind
        goal, ink_goal = (DAY, NIGHT) if dark_ink else (NIGHT, DAY)
        # One empty cell on either side belongs to the words, so letters never touch the picture.
        start = first - (first > 0 and cells[first - 1][0] == " ")
        end = last + (last + 1 < WIDTH and cells[last + 1][0] == " ")
        backs = [cell[2] for cell in cells[start:end + 1] if cell[2] is not None]
        # White on night reaches 20, so 13 leaves room for colored words.
        busy = any(contrast(back, ink_goal) < 13 for back in backs)
        ground = sorted(backs, key=light)[len(backs) // 2] if busy else None
        for index in range(start, end + 1):
            glyph, ink, back, bold = cells[index]
            if glyph and glyph in HALVES:
                glyph, back = " ", back or ink
            if back is not None and busy:
                # One even tone keeps the words together on a restless picture.
                back = _toward(mix(back, ground, .85), goal, ink_goal, 13.0)
            if _kind(glyph) == "text":
                ink = _toward(ink or DAY, ink_goal, back or TERMINAL, TEXT)
            row[index] = glyph, ink, back, bold
    return row


def legible(canvas):
    """Return a copy in which every word and frame is easy to read."""
    result = Canvas.__new__(Canvas)
    result.rows = [list(_legible_row(tuple(cells))) for cells in canvas.rows]
    return result
