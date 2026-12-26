"""The hall of the Black Keep: cold stone, a long carpet and eight candles. And the vow board."""
from functools import lru_cache
import math
import random

from Scripts.keep import VOWS
from Scripts.Screens import cave_scene, duel_art as art
from Scripts.Screens.canvas import HEIGHT, INK, MUTED, WIDTH, Canvas, Pixels, clamp, dim, draw_title, hint, lay, mix
from Scripts.Screens.home_scene import Spot
from Scripts.Screens.room_scene import label_col, walk_hero

WHITE = (255, 255, 255)
TONE, FEET, FLOOR, LABELS = (190, 196, 250), 60, 52, 12
STONE, DEEP = (58, 62, 88), (26, 28, 46)
SPOTS = (Spot("back", "b", "To the train", LABELS, 9, 12, (1, 24, 17, 63), (255, 170, 160), True),
         Spot("book", "g", "Guest book", LABELS, 31, 18, (24, 24, 38, 63), (240, 222, 180)),
         Spot("letters", "l", "Letters", LABELS, 49, 35, (42, 24, 56, 63), (236, 210, 220)),
         Spot("board", "v", "Vow board", LABELS, 71, 57, (61, 20, 81, 63), (255, 220, 130)),
         Spot("knight", "k", "The knight", LABELS, 108, 86, (95, 20, 124, 63), TONE))


@lru_cache(maxsize=2)
def hall(bare=False):
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(100)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            if y < FLOOR:
                course = y // 5
                joint = y % 5 == 4 or (x + course % 2 * 6) % 12 == 0
                tone = mix((34, 36, 58), STONE, clamp(y / FLOOR))
                pixels.rows[y][x] = dim(tone, .84) if joint else tone
            else:
                depth = (y - FLOOR) / (HEIGHT * 2 - FLOOR)
                tile = (x + y // 4 * 5) // 10 % 2
                pixels.rows[y][x] = mix(mix((70, 74, 104), DEEP, depth), WHITE, .03 * tile)
    # Tall windows. Nobody has cleaned them for a hundred years, but the moon tries.
    for x in (20, 60, 100):
        for y in range(8, 38):
            half = 5 if y > 13 else 5 * math.sqrt(max(0, 1 - ((13 - y) / 6) ** 2))
            pixels.rect(x - half, y, half * 2, 1, mix((92, 112, 176), (44, 54, 98), (y - 8) / 30))
        pixels.rect(x - .5, 8, 1, 30, DEEP)
        for y in (18, 28):
            pixels.rect(x - 5, y, 10, 1, DEEP)
        pixels.rect(x - 6, 38, 12, 1, mix(STONE, WHITE, .25))
        for y in range(39, HEIGHT * 2):
            pixels.rect(x - 6 + (y - 39) * .5, y, 12, 1, (150, 176, 240), .07)
    pixels.disc(100, 15, 3, (236, 240, 255))
    for x in (40, 84):
        pixels.rect(x - 3, 0, 6, FLOOR + 1, mix(STONE, WHITE, .07))
        pixels.rect(x - 3, 0, 1, FLOOR + 1, mix(STONE, WHITE, .2))
        pixels.rect(x + 2, 0, 1, FLOOR + 1, dim(STONE, .7))
        pixels.rect(x - 4, FLOOR - 1, 8, 3, mix(STONE, WHITE, .12))
    pixels.rect(0, FLOOR, WIDTH, 1, (104, 110, 146))
    # The carpet leads to the knight, worn thin in one straight line.
    pixels.rect(0, 58, WIDTH, 7, (96, 38, 62))
    pixels.rect(0, 58, WIDTH, 1, (176, 138, 84))
    pixels.rect(0, 64, WIDTH, 1, (140, 106, 70))
    pixels.rect(0, 61, WIDTH, 1, (118, 58, 78))
    if bare:
        return pixels
    # The door.
    for y in range(28, 60):
        half = 7 if y > 34 else 7 * math.sqrt(max(0, 1 - ((34 - y) / 7) ** 2))
        pixels.rect(9 - half, y, half * 2, 1, (92, 66, 58) if (y - 28) % 8 else (70, 50, 48))
    pixels.rect(13, 46, 1, 2, (214, 180, 110))
    # A lectern with the guest book.
    pixels.rect(30, 48, 3, 12, (94, 68, 60))
    pixels.rect(27, 58, 9, 2, (94, 68, 60))
    for step in range(4):
        pixels.rect(26 + step, 47 - step, 11 - step, 1, (120, 88, 72))
    pixels.rect(27, 43, 5, 3, (240, 232, 212))
    pixels.rect(32, 42, 5, 3, (250, 244, 226))
    # A table that has given up under a hundred years of letters.
    pixels.rect(42, 53, 15, 2, (108, 80, 68))
    for x in (43, 54):
        pixels.rect(x, 55, 2, 5, (86, 62, 56))
    for index in range(17):
        x, y = 43 + rng.randrange(10), 51 - index // 4 * 2
        pixels.rect(x, y, 5, 2, rng.choice(((236, 226, 204), (220, 206, 184), (244, 238, 224))))
        pixels.dot(x + 2, y, (190, 70, 74))
    # The vow board.
    pixels.rect(61, 40, 21, 18, (104, 76, 60))
    pixels.rect(62, 41, 19, 16, (52, 44, 56))
    pixels.rect(63, 58, 2, 3, (86, 62, 56))
    pixels.rect(78, 58, 2, 3, (86, 62, 56))
    # Three steps and the chair he never uses.
    for step in range(3):
        pixels.rect(94 + step * 2, 60 - step * 2, 32 - step * 2, 2, mix(STONE, WHITE, .1 + .07 * step))
    pixels.rect(117, 30, 7, 26, (70, 52, 84))
    pixels.rect(117, 30, 7, 1, (176, 138, 84))
    return pixels


def _candles(pixels, lit, sworn, clock):
    """One candle for every vow ever kept, along the wall. A sworn vow makes its candle nervous."""
    for index, key in enumerate(VOWS):
        x = 32 + index * 9
        pixels.rect(x - 1, 34, 3, 1, (176, 138, 84))
        pixels.rect(x, 30, 1, 4, (236, 228, 208))
        if key in lit or key in sworn:
            ink = (255, 206, 120) if key in lit else (160, 180, 255)
            flick = .8 + .2 * math.sin(clock * 6 + index * 1.7)
            pixels.disc(x, 28, 5, ink, .3 * flick, soft=True)
            pixels.dot(x, 29, WHITE)
            pixels.dot(x, 28, ink)
            if flick > .85:
                pixels.dot(x, 27, ink, .7)


def dust(pixels, clock):
    for index in range(9):
        life = (clock * .05 + index / 9) % 1
        pixels.dot(14 + index * 12 + math.sin(clock * .5 + index) * 4, 18 + life * 34, (210, 220, 255), .5 * math.sin(math.pi * life))


def knight(pixels, clock, bow=0.0):
    art.draw_portrait(pixels, "Dark Knight", 97, 57 + round(3 * bow), clock=clock * .8)


def hall_canvas(look, clock):
    pixels = hall().copy()
    _candles(pixels, look["lit"], look["sworn"], clock)
    for index, key in enumerate(VOWS):
        ink = VOW_INKS[key] if key in look["sworn"] else (112, 100, 112)
        pixels.rect(64 + index % 2 * 9, 43 + index // 2 * 3, 7, 1, ink)
    dust(pixels, clock)
    knight(pixels, clock, look.get("bow", 0))
    spot = look["spot"]
    pixels.disc(spot.middle, 47, 14, spot.ink, .14 + .04 * math.sin(clock * 3), soft=True)
    walk_hero(pixels, look, clock, FEET)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Black Keep", TONE, clock=clock, right=124)
    for spot in SPOTS:
        here = spot.name == look["chosen"]
        lay(canvas, spot.row, label_col(spot), [(f"[{spot.key.upper()}] ", mix(spot.ink, WHITE, .5 if here else 0), True), (spot.label, WHITE if here else spot.ink, here)])
    cave_scene.foot(canvas, look, TONE)
    return canvas


# ------------------------------------------------------------ the vow board

ROW, LEFT = 10, 17
QUIET, PAIN = (166, 206, 255), (255, 160, 150)
VOW_INKS = {key: QUIET if index < 4 else PAIN for index, key in enumerate(VOWS)}


def vow_place(index):
    """Column and row of a vow on the board. The painful ones are on the right."""
    return LEFT + index // 4 * 50, ROW + 3 + index % 4 * 3


def board_canvas(sworn, lit, chosen, clock, reward, keys):
    pixels = Pixels(WIDTH, HEIGHT * 2)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            grain = math.sin(x * .06 + math.sin(y * .7) * .8 + y // 14 * 1.7)
            pixels.rows[y][x] = mix((38, 36, 56), (52, 48, 72), round(clamp(.5 + .5 * grain) * 4) / 4)
        if y % 14 == 0:
            pixels.rows[y] = [(27, 26, 42)] * WIDTH
    names = list(VOWS)
    for index, key in enumerate(names):
        col, row = vow_place(index)
        x, y = col - 5, row * 2 - 2
        pixels.rect(x, y - 1, 1, 2, (236, 228, 208))
        pixels.rect(x - 1, y + 1, 3, 1, (176, 138, 84))
        if key in sworn:
            flick = .85 + .15 * math.sin(clock * 6 + index * 1.7)
            pixels.disc(x, y - 3, 6, VOW_INKS[key], .4 * flick, soft=True)
            pixels.dot(x, y - 2, WHITE)
            pixels.dot(x, y - 3, VOW_INKS[key])
            pixels.dot(x, y - 4, VOW_INKS[key], .6 * flick)
        if index == chosen:
            pixels.disc(col + 12, y, 17, VOW_INKS[key], .16, soft=True)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Vow board", (255, 220, 130), clock=clock, right=124)
    for col, words, pay, ink in ((LEFT, "Quiet vows", 25, QUIET), (LEFT + 50, "Painful vows", 35, PAIN)):
        lay(canvas, ROW, col - 1, [(words, ink, True), (f"  +{pay}% reward each", MUTED)])
    for index, key in enumerate(names):
        col, row = vow_place(index)
        here, on = index == chosen, key in sworn
        ink = VOW_INKS[key] if on else WHITE if here else (176, 176, 196)
        lay(canvas, row, col - 1, [("› " if here else "  ", WHITE, True), (VOWS[key].name, ink, here or on), ("  sworn" if on else "", VOW_INKS[key]), ("  ●" if key in lit else "", (255, 206, 120))])
    vow = VOWS[names[chosen]]
    cave_scene.center(canvas, 27, [(vow.text, INK, True)])
    cave_scene.center(canvas, 28, [("You kept this one before." if names[chosen] in lit else "Keep it once for a gem.", MUTED)])
    count = len(sworn)
    cave_scene.center(canvas, 31, [(f"{count} vow{'s' if count != 1 else ''} sworn" if count else "No vows sworn", INK, True), ("   ·   ", MUTED), (f"Reward ×{reward:.4g}", (255, 220, 130), True)])
    cave_scene.center(canvas, 32, [("Five or more vows earn a gem, three times a day.", MUTED)])
    hint(canvas, 36, 1, WIDTH, keys, ink=(255, 220, 130))
    return canvas


def vow_at(event):
    x, y = event.get("x", -1), event.get("y", -1) + 1
    for index in range(len(VOWS)):
        col, row = vow_place(index)
        if col - 8 <= x <= col + 38 and row - 1 <= y <= row + 1:
            return index
    return None
