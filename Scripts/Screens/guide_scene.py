"""The level guide: a stairway of a hundred steps, one for every level."""
from functools import lru_cache
import math
import random

from Scripts.player_colors import PALETTE
from Scripts.Screens import duel_art as art
from Scripts.Screens.canvas import (
    EDGE, GOLD, GREEN, HEIGHT, INK, MINT, MUTED, WIDTH, Canvas, Pixels, caption, dim, draw_title, hint, lay, mix, text_width,
)

WHITE, TITLE, TOP_LEVEL = (255, 255, 255), (255, 216, 140), 100
LEFT, STEP = 9, 1.09
PANEL_TOP = 29


def step_spot(level):
    """The pixel where a level's step lies."""
    return LEFT + (level - 1) * STEP, 53 - (level - 1) * .17


@lru_cache(maxsize=1)
def _mountain():
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(9)
    for y in range(HEIGHT * 2):
        band = round(min(1, y / 50) * 14) / 14
        pixels.rows[y] = [mix((18, 20, 48), (92, 70, 112), band ** 1.5)] * WIDTH
    for _ in range(60):
        pixels.dot(rng.randrange(WIDTH), rng.randrange(13, 34), (226, 230, 255), rng.uniform(.15, .5))
    for tone, base, swing, pace, phase in (((66, 56, 100), 42, 6, .05, 1), ((50, 44, 84), 48, 5, .09, 3)):
        for x in range(WIDTH):
            crest = round(base - swing * (math.sin(x * pace + phase) + .5 * math.sin(x * pace * 2.7)) * .6)
            pixels.rect(x, crest, 1, HEIGHT * 2 - crest, tone)
    for x in range(WIDTH):
        level = max(1, min(TOP_LEVEL, 1 + (x - LEFT) / STEP))
        top = round(step_spot(level)[1])
        for y in range(top, HEIGHT * 2):
            depth = y - top
            joint = depth % 4 == 3 or (x + depth // 4 * 5) % 11 == 0
            tone = (168, 152, 164) if depth == 0 else dim((92, 80, 104), .8 if joint else 1)
            # The rock turns into quiet dark ground where the words are.
            pixels.rows[y][x] = mix(tone, (24, 21, 36), min(1, max(0, y - 54) / 4)) if y > 54 else tone
    return pixels


def guide_canvas(chosen, level, clock, stops, *, new, totals, story, back="B"):
    """new holds (icon, text) unlocks of the chosen level, totals holds (icon, label, value, before)."""
    pixels = _mountain().copy()
    for index in range(18):
        x, y = index * 53 % WIDTH, 13 + index * 7 % 18
        pixels.dot(x, y, WHITE, .3 + .5 * abs(math.sin(clock * .8 + index * 1.7)))
    here = round(step_spot(level)[0])
    for x in range(LEFT, here + 1):
        # Climbed steps keep a warm light that runs up the stairs.
        run = max(0, 1 - abs(x - (clock * 34 % 170)) / 7)
        y = round(step_spot(1 + (x - LEFT) / STEP)[1])
        pixels.dot(x, y, mix((214, 160, 92), WHITE, .7 * run))
    for step, _, color in PALETTE:
        # A pennant in the color each fifth level brings.
        x, y = step_spot(step)
        reached = step <= level
        tone = color if reached else dim(color, .5)
        pixels.rect(x, y - 7, 1, 7, (196, 184, 190) if reached else (112, 102, 120))
        for row, wide in enumerate((3, 4, 3)):
            pixels.rect(x + 1, y - 7 + row, wide - (int(clock * 3 + step) % 2 and row == 1), 1, tone if row != 1 else mix(tone, WHITE, .2))
    x, y = step_spot(chosen)
    beat = .5 + .5 * math.sin(clock * 3.4)
    for rise in range(26):
        for dx in (-1, 0, 1):
            pixels.dot(x + dx, y - rise, (255, 226, 150), (.5 if dx == 0 else .2) * (1 - rise / 26) * (.7 + .3 * beat))
    pixels.disc(x, y, 4, (255, 226, 150), .5, soft=True)
    feet = round(step_spot(level)[1])
    # The hero stands on the step they have reached.
    art.draw_hero(pixels, max(0, min(WIDTH - 16, here - 6)), feet, stops, clock=clock, hand=(12, 13))
    for dy, reach in enumerate((2, 1, 0)):
        for dx in range(-reach, reach + 1):
            pixels.dot(x + dx, y + 2 + (2 - dy) + beat, (255, 236, 176))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Level guide", TITLE, clock=clock, right=124)
    state = ("✓ Reached", GREEN) if chosen < level else ("You are here", MINT) if chosen == level else (f"{chosen - level} level{'' if chosen - level == 1 else 's'} to go", GOLD)
    caption(canvas, PANEL_TOP, [(f"Level {chosen}", WHITE, True), ("  ·  ", EDGE), (state[0], state[1], True)])
    size = sum(text_width(icon) + text_width(text) + 1 for icon, text in new) + 5 * max(0, len(new) - 1)
    lines = [new] if size <= 118 else [new[:len(new) // 2 + len(new) % 2], new[len(new) // 2 + len(new) % 2:]]
    for row, entries in enumerate(lines, start=PANEL_TOP + 1):
        parts = []
        for icon, text in entries:
            parts += ([("     ", EDGE)] if parts else []) + [(icon + " ", GOLD, True), (text, INK)]
        caption(canvas, row, parts or [(story, MUTED)])
    parts = []
    for icon, label, value, before in totals:
        parts += ([("    ", EDGE)] if parts else []) + [(f"{icon} {label} ", MUTED), (value, MINT if value != before else INK, True)]
    lay(canvas, PANEL_TOP + 4, 64 - sum(text_width(part[0]) for part in parts) // 2, parts)
    hint(canvas, 36, 1, WIDTH, (("← →", "one level"), ("↑ ↓", "next milestone"), ("Enter", "your level"), (back, "back home")), ink=TITLE)
    return canvas


def guide_target(event):
    """The level whose step is under a zero-based mouse position, or "back"."""
    x, y = event.get("x", -1), event.get("y", -1)
    if y == 35:
        return "back" if x > 80 else None
    if 6 <= y < PANEL_TOP - 1 and 0 <= x < WIDTH:
        return max(1, min(TOP_LEVEL, round(1 + (x - LEFT) / STEP)))
    return None
