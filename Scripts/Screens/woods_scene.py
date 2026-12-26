"""The goblin market: three stalls between the pines."""
from functools import lru_cache
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.armoury import draw_gear
from Scripts.Screens.canvas import (
    GOLD, HEIGHT, INK, MUTED, WIDTH, Canvas, Pixels, bake, clamp, dim, draw_title, ease_in, ease_out, flare, hint, lay, mix, span, text_width,
)
from Scripts.Screens.home_scene import Spot
from Scripts.Screens.room_scene import label_col, outline, shine, spot_target, walk_hero

WHITE, FLOOR, COUNTER = (255, 255, 255), 54, 42
TONE, PAPER, WORDS = (178, 226, 128), (246, 240, 226), (52, 44, 54)
MIDDLES = (35, 49, 66, 80, 97, 111)
SHELF = 33  # where the middle of an item hangs above the counter
STALLS = ((27, (196, 92, 74)), (58, (92, 142, 178)), (89, (206, 158, 76)))
SPOTS = (Spot("back", "b", "To the train", 9, 11, 13, (1, 24, 22, 56), (255, 170, 160), True),) + tuple(
    Spot(str(index + 1), str(index + 1), "", 9, middle, middle - 6, (middle - 7, 20, middle + 6, 54), TONE) for index, middle in enumerate(MIDDLES))
RECEIPT = 1.5  # seconds of a purchase


def _sign(pixels):
    """The way back to the platform."""
    pixels.rect(10, 30, 2, 25, (112, 78, 56))
    pixels.rect(3, 31, 17, 7, (150, 106, 72))
    pixels.rect(3, 31, 17, 1, (186, 138, 94))
    for step in range(3):
        pixels.rect(2 - step, 32 + step, 1, 5 - step * 2, (150, 106, 72))
    pixels.rect(7, 33, 8, 3, (92, 172, 148))
    for x in (8, 11, 13):
        pixels.dot(x, 36, (52, 42, 40))
    pixels.rect(1, 55, 20, 1, (120, 116, 120))


def _stall(left, color):
    def draw(pixels):
        wood, dark = (134, 92, 64), (98, 66, 48)
        for x in (left + 1, left + 27):
            pixels.rect(x, 23, 2, 32, dark)
        for step in range(5):
            for x in range(left - step // 2, left + 30 + step // 2):
                stripe = (x - left + 60) // 5 % 2
                pixels.dot(x, 18 + step, dim(color if stripe else (240, 228, 204), 1 - step * .05))
        for x in range(left - 2, left + 32):
            if (x - left + 60) % 5 not in (0, 4):
                pixels.dot(x, 23, dim(color if (x - left + 60) // 5 % 2 else (240, 228, 204), .8))
        pixels.rect(left, COUNTER, 30, 13, wood)
        pixels.rect(left - 1, COUNTER - 1, 32, 2, (178, 130, 90))
        for x in range(left + 5, left + 30, 6):
            pixels.rect(x, COUNTER + 1, 1, 12, dark)
    return draw


PARTS = {"back": _sign}


@lru_cache(maxsize=2)
def clearing(bare=False):
    """The woods with the stalls, or without them for a conversation."""
    pixels, rng = art.backdrop("Goblin", WIDTH, HEIGHT * 2, FLOOR).copy(), random.Random(12)
    for x, wide in ((22, 5), (60, 4), (88, 5), (121, 6)):
        # Old trunks stand close behind the stalls and leave the picture at the top.
        for y in range(FLOOR + 1):
            root = max(0, y - FLOOR + 4)
            for dx in range(-root, wide + root):
                pixels.dot(x + dx, y, (54, 44, 44) if (dx + y // 5) % 3 else (66, 54, 50))
    for _ in range(130):
        x, y = rng.randrange(WIDTH), rng.randrange(FLOOR + 1, HEIGHT * 2)
        pixels.dot(x, y, mix(pixels.rows[y][x], (120, 156, 84), rng.uniform(.1, .4)))
    for y in range(FLOOR + 1, 64):
        for x in range(WIDTH):
            if abs(y - 59 - math.sin(x * .11)) < 3.4:
                pixels.dot(x, y, (126, 104, 74), .45)
    if not bare:
        _sign(pixels)
        for left, color in STALLS:
            _stall(left, color)(pixels)
    return pixels


@lru_cache(maxsize=1)
def _sign_outline():
    return outline(_sign)


def lanterns(pixels, clock):
    """Stolen lamps on a string, and fireflies between the trees."""
    for index in range(9):
        x, y = 8 + index * 14, 12 + abs((index * 14 + 8) % 31 - 15) * -.12 + math.sin(clock * 1.2 + index) * .5
        tone = ((255, 206, 120), (170, 232, 150), (255, 160, 130))[index % 3]
        glow = .8 + .2 * math.sin(clock * 2.3 + index * 1.7)
        pixels.disc(x, y + 1, 5, tone, .22 * glow, soft=True)
        pixels.rect(x, y, 2, 2, mix(tone, WHITE, .3 * glow))
    for index in range(12):
        x = (index * 31 + math.sin(clock * .5 + index) * 7) % WIDTH
        y = 24 + (index * 17) % 40 + math.cos(clock * .7 + index * 2) * 3
        pixels.dot(x, y, (214, 250, 140), max(0, math.sin(clock * 1.4 + index * 2.1)) * .8)


HAT = bake(("..kkkk..", "..kkkk..", "..krrk..", "kkkkkkkk"), (("k", (52, 44, 66)), ("r", (206, 92, 84))))


def goblin(pixels, x, feet, clock, hat=True, hop=0.0):
    _, width, height, *_ = art.foe("Goblin")
    art.draw_portrait(pixels, "Goblin", x, feet - hop, clock=clock)
    if hat:
        pixels.sprite(HAT, x + width // 2 - 4, feet - hop - height - 1 + max(0, round(math.sin(clock * 2.1) * .55)))


def bubble(canvas, right, row, lines, ink=WORDS):
    """The shopkeeper's words on paper, with the tail toward the right."""
    width = max(map(text_width, lines)) + 4
    for index in range(len(lines) + 2):
        canvas.put(row + index, right - width, " " * width, back=PAPER)
    canvas.put(row + 1, right, "▶", PAPER)
    for index, line in enumerate(lines):
        canvas.put(row + 1 + index, right - width + 2, line, ink, True, back=PAPER)


def woods_canvas(look, clock, bought=None, t=0.0):
    """look is a room look with wares. bought is the ware being handed over."""
    pixels = clearing().copy()
    lanterns(pixels, clock)
    if look["chosen"] == "back":
        shine(pixels, _sign_outline(), clock, (220, 255, 200))
    for ware, middle in zip(look["wares"], MIDDLES):
        here = look["chosen"] == str(ware.slot + 1)
        if ware.sold and ware is not bought:
            pixels.rect(middle - 5, COUNTER - 6, 10, 5, (240, 228, 204))
            pixels.rect(middle - 3, COUNTER - 4, 6, 1, (206, 92, 84))
            continue
        x, y, alpha = middle, SHELF + (math.sin(clock * 2.6) * .8 if here else 0), 1.0
        if ware is bought:
            # It hops off the counter into the hero's arms.
            part = ease_in(span(t, .25, .95))
            x, y = middle + (look["hero"] + 6 - middle) * part, SHELF - 10 * math.sin(math.pi * part) + 18 * part
            alpha = 1 - span(t, .92, 1.05)
        if here or ware is bought:
            pixels.disc(x, y, 9, ware.tint, .3 + .1 * math.sin(clock * 3), soft=True)
        draw_gear(pixels, ware.item, ware.category, ware.tint, x, y, clock, alpha)
        if ware.odd:
            twinkle = max(0, math.sin(clock * 2.4))
            for dx, dy in ((0, -1), (-1, 0), (0, 0), (1, 0), (0, 1)):
                pixels.dot(middle + 6 + dx, SHELF - 7 + dy, (255, 240, 170), twinkle)
    # The branch the shopkeeper watches from.
    pixels.rect(96, 17, 30, 2, (66, 54, 50))
    goblin(pixels, 104, 17, clock, hop=abs(math.sin(clock * 9)) * (bought is not None))
    walk_hero(pixels, look, clock, feet=62)
    if bought is not None:
        for index in range(12):
            part = span(t, .05 + index * .05, .6 + index * .05)
            if 0 < part < 1:
                x0, y0 = look["hero"] + 6, 51
                x, y = x0 + (112 - x0) * part, y0 + (7 - y0) * part - 14 * math.sin(math.pi * part)
                pixels.rect(x, y, 2, 2, GOLD if index % 2 else (255, 236, 170))
        pixels.disc(look["hero"] + 6, 51, 6 + 9 * ease_out(span(t, .95, 1.3)), bought.tint, flare(.4, .2) * (1 - span(t, 1.0, 1.5)) * (t > .95), soft=True)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Goblin Woods", TONE, clock=clock, right=66)
    for spot, ware in zip(SPOTS, (None, *look["wares"])):
        here = spot.name == look["chosen"]
        label = spot.label if ware is None else "sold" if ware.sold else look["number"](ware.price)
        key = look["back"].split("/")[0] if ware is None else spot.key
        ink = WHITE if here else MUTED if ware and ware.sold else spot.ink
        lay(canvas, spot.row, label_col(spot, label), [(f"[{key.upper()}] ", mix(spot.ink, WHITE, .5 if here else 0), True), (label, ink, here)])
    if look["says"]:
        bubble(canvas, 103, 2, look["says"])
    for row, parts in zip((32, 33, 34), (look["title"], look["detail"], look["money"])):
        if parts:
            lay(canvas, row, 64 - sum(text_width(part[0]) for part in parts) // 2, parts)
    entries = (("← →", "walk"), *((("Enter", look["verb"]),) if bought is None else ()), *((("R", f"new goods ({look['fresh']} left)"),) if look.get("fresh") and bought is None else ()), (look["back"], "back to the train"))
    hint(canvas, 36, 1, WIDTH, entries, ink=TONE)
    return canvas


def woods_target(event, wares, number):
    labels = {str(ware.slot + 1): "sold" if ware.sold else number(ware.price) for ware in wares}
    return spot_target(event, SPOTS, labels)
