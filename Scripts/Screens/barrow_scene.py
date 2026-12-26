"""The barrow market: a long stone table in a tidy graveyard at dusk."""
from functools import lru_cache
import math
import random

from Scripts.Screens.armoury import draw_gear
from Scripts.Screens.canvas import (
    GOLD, HEIGHT, INK, MUTED, WIDTH, Canvas, Pixels, bake, clamp, dim, draw_title, ease_both, ease_out, flare, hint, lay, mix, span, text_width,
)
from Scripts.Screens.home_scene import flipped_hero
from Scripts.Screens.woods_scene import bubble

WHITE = (255, 255, 255)
TONE, FIELD, TABLE = (210, 166, 240), 36, 48
SHELF = 38  # where the middle of an item hangs above the table
SHOWN = (38, 54, 70, 86, 102)  # looking through your own things
OFFERS = (32, 57, 73, 89, 105)  # your item, three offers and the cloth
PAIR = (46, 94)
SWAP = 1.9  # seconds of a trade
CATEGORIES = (("Weapons", "Weapons"), ("Bodywear", "Armour"), ("Helmets", "Helmets"))
KEEPER = bake((
    "...kkkkkk...", "...kkkkkk...", "...kkkkkk...", "...kvvvvk...", ".kkkkkkkkkk.", "...ssssss...", "...sksskss..", "...ssssss...", "...swwwws...", "....ssss....",
    "..kkkwwkkk..", ".kkkkwwkkkk.", ".kkkkvvkkkk.", ".kk.kkkk.kk.", ".kk.kkkk.kk.", ".kk.kkkk.kk.", ".ss.kkkk.ss.", "....kkkk....", "....kkkk....",
    "....kk.kk...", "....kk.kk...", "...dkk.kkd..",
), (("k", (44, 40, 58)), ("v", (150, 104, 176)), ("s", (222, 206, 198)), ("w", (240, 238, 244)), ("d", (28, 26, 36))))
CLOTH = bake((
    "......cc......", ".....cCCc.....", "....cCCCCc....", "...cCCwCCCc...", "..cCCCCCCwCc..", "..cCwCCCCCCc..", ".cCCCCCwCCCCc.", ".cCCCCCCCCCCc.", ".cCwCCCCCwCCc.",
    "cCCCCCwCCCCCCc", "cCcCCCCCCcCCcc", "cc.ccCcc.cccc.",
), (("c", (104, 62, 128)), ("C", (142, 92, 170)), ("w", (236, 214, 250))))


def _stone(pixels, x, feet, wide, tall, tone):
    pixels.rect(x + 1, feet - tall, wide - 2, 1, mix(tone, WHITE, .2))
    pixels.rect(x, feet - tall + 1, wide, tall - 1, tone)
    pixels.rect(x + wide - 1, feet - tall + 1, 1, tall - 1, dim(tone, .75))
    for line in range(2):
        pixels.rect(x + 2, feet - tall + 3 + line * 2, wide - 4 - line, 1, dim(tone, .7))
    # Fresh flowers on every grave. This field is looked after.
    for dx, petal in ((0, (238, 150, 178)), (2, (250, 214, 120)), (wide - 2, (206, 170, 240))):
        pixels.dot(x + dx, feet - 1, petal)
        pixels.dot(x + dx, feet, (70, 104, 76))


@lru_cache(maxsize=2)
def field(bare=False):
    """The graveyard with the table, or without it for a conversation."""
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(31)
    for y in range(HEIGHT * 2):
        if y < FIELD:
            tone = mix((44, 34, 78), (232, 142, 122), round(clamp(y / FIELD) * 14) / 14)
        else:
            tone = mix((72, 84, 84), (36, 44, 58), (y - FIELD) / (HEIGHT * 2 - FIELD))
        pixels.rows[y] = [tone] * WIDTH
    for _ in range(34):
        pixels.dot(rng.randrange(WIDTH), rng.randrange(16), WHITE, rng.uniform(.2, .7))
    pixels.disc(92, 25, 12, (255, 206, 160), .35, soft=True)
    pixels.disc(92, 25, 4, (255, 226, 188))
    for x in range(WIDTH):
        # The barrows: round, old and very quiet.
        far = 26 - 5 * math.exp(-((x - 30) / 14) ** 2) - 7 * math.exp(-((x - 74) / 18) ** 2) - 4 * math.exp(-((x - 116) / 12) ** 2)
        for y in range(round(far), FIELD):
            pixels.rows[y][x] = (84, 70, 100) if y > far + 1 else (128, 98, 122)
    pixels.rect(18, 27, 8, 9, (58, 46, 72))
    pixels.rect(20, 29, 4, 7, (255, 206, 130))
    for x in range(0, WIDTH, 4):
        pixels.rect(x, FIELD - 4, 1, 6, (48, 42, 62))
        pixels.dot(x, FIELD - 5, (82, 72, 98))
    pixels.rect(0, FIELD - 2, WIDTH, 1, (48, 42, 62))
    for x, feet, wide, tall in ((3, 43, 8, 8), (20, 41, 7, 7), (37, 43, 8, 9), (55, 41, 7, 7), (83, 42, 8, 8), (100, 41, 7, 7), (117, 43, 8, 9)):
        _stone(pixels, x, feet, wide, tall, (134, 128, 150))
    for _ in range(150):
        x, y = rng.randrange(WIDTH), rng.randrange(FIELD + 4, HEIGHT * 2)
        pixels.dot(x, y, mix(pixels.rows[y][x], (126, 150, 120), rng.uniform(.08, .3)))
    for y in range(60, 66):
        for x in range(WIDTH):
            if abs(y - 62.5 - math.sin(x * .09)) < 2.6:
                pixels.dot(x, y, (142, 124, 128), .32)
    if not bare:
        slab, edge = (164, 158, 178), (112, 106, 130)
        for x in (28, 66, 104):
            pixels.rect(x, TABLE + 3, 8, 8, edge)
            pixels.rect(x, TABLE + 3, 2, 8, dim(slab, .85))
        pixels.rect(22, TABLE, 96, 3, slab)
        pixels.rect(22, TABLE, 96, 1, mix(slab, WHITE, .35))
        pixels.rect(23, TABLE + 3, 94, 1, dim(edge, .7))
    return pixels


def dusk(pixels, clock):
    """Two lanterns, a little mist and some slow lights."""
    for index, x in enumerate((14, 122)):
        glow = .8 + .2 * math.sin(clock * 2.7 + index * 2)
        pixels.rect(x, 38, 1, 20, (52, 44, 62))
        pixels.disc(x, 36, 8, (255, 200, 120), .3 * glow, soft=True)
        pixels.rect(x - 1, 34, 3, 4, mix((255, 196, 110), WHITE, .3 * glow))
        pixels.rect(x - 1, 33, 3, 1, (52, 44, 62))
    for index in range(4):
        x = (index * 41 + clock * (1.5 + index * .3)) % (WIDTH + 40) - 20
        for line, reach in enumerate((9, 16, 12)):
            pixels.rect(x - reach + line * 3, 42 + index * 7 + line, reach * 2, 1, (200, 190, 224), .09)
    for index in range(7):
        life = (clock * .13 + index / 7) % 1
        pixels.dot(10 + index * 18 + math.sin(clock + index) * 3, 46 - life * 18, (222, 206, 255), math.sin(math.pi * life) * .7)


def keeper(pixels, x, feet, clock, bow=0.0):
    pixels.sprite(KEEPER, x, feet - 22 + round(2 * bow) + max(0, round(math.sin(clock * 1.7) * .55)))


def _gear(pixels, thing, x, clock, *, y=SHELF, alpha=1.0, chosen=False):
    if thing is None:
        return
    if chosen:
        pixels.disc(x, y, 10, thing.tint, .3 + .08 * math.sin(clock * 3), soft=True)
        y += math.sin(clock * 2.6) * .7
    if thing.covered:
        pixels.sprite(CLOTH, x - 7, TABLE - 12, alpha=alpha)
        return
    draw_gear(pixels, thing.item, thing.category, thing.tint, x, y, clock, alpha)


def _center(canvas, row, middle, parts):
    size = sum(text_width(part[0]) for part in parts)
    lay(canvas, row, max(2, min(WIDTH - size, round(middle - size / 2) + 1)), parts)


def tab_places():
    """(category, first column, label) of the three kinds of goods."""
    size = sum(len(label) for _, label in CATEGORIES) + 10
    col, placed = 64 - size // 2, []
    for name, label in CATEGORIES:
        placed.append((name, col, label))
        col += len(label) + 5
    return placed


def _swap(pixels, look, clock, t):
    """Both things cross the table. The cloth comes off first."""
    given, taken = look["things"]
    part, up = ease_both(span(t, .45, 1.25)), ease_out(span(t, 0, .45))
    lift = 9 * math.sin(math.pi * part)
    first, second = PAIR
    glow = flare(.7, .3) * span(t, 1.15, 1.3) * (1 - span(t, 1.3, SWAP))
    pixels.disc(first, SHELF, 8 + 10 * span(t, 1.15, SWAP), taken.tint, glow, soft=True)
    _gear(pixels, given, first + (second - first) * part, clock, y=SHELF + lift * .3)
    draw_gear(pixels, taken.item, taken.category, taken.tint, second + (first - second) * part, SHELF - lift, clock, 1)
    if look["cloth"] and up < 1:
        pixels.sprite(CLOTH, second - 7 + 10 * up, TABLE - 12 - 22 * up, alpha=1 - up ** 2)


def barrow_canvas(mode, look, clock, t=0.0):
    """mode is "pick", "offers", "ask" or "done"; look["things"] is what lies on the table."""
    pixels = field().copy()
    dusk(pixels, clock)
    keeper(pixels, 110, TABLE + 1, clock, bow=math.sin(math.pi * span(t, 1.2, SWAP)) if mode == "done" else 0)
    # He stands behind the table, so its edge is drawn over his coat.
    pixels.rows[TABLE] = field().rows[TABLE][:]
    if mode == "done":
        _swap(pixels, look, clock, t)
    else:
        places = {"pick": SHOWN, "offers": OFFERS, "ask": PAIR}[mode]
        for index, (thing, x) in enumerate(zip(look["things"], places)):
            chosen = index == look["focus"]
            _gear(pixels, thing, x, clock, chosen=chosen, alpha=1 if mode != "pick" or chosen else .5 if abs(index - 2) == 1 else .25)
        if mode == "ask":
            sway = round(math.sin(clock * 2.6))
            for y, way in ((SHELF - 4, 1), (SHELF + 4, -1)):
                # Two arrows: one thing goes over, the other comes back.
                x = 70 + sway * way
                pixels.rect(x - 6, y, 12, 1, GOLD)
                for step in (1, 2):
                    for dy in (-step, step):
                        pixels.dot(x + way * (5 - step) + (way < 0), y + dy, GOLD)
                        pixels.dot(x + way * (6 - step) + (way < 0), y + dy, GOLD)
    pixels.rect(5, 59, 12, 1, (10, 8, 14), .4)
    flipped_hero(pixels, 4, 59, look["stops"], False, clock=clock, hand=(11, 14))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Barrow Field", TONE, clock=clock, right=124)
    if look["says"]:
        bubble(canvas, 109, 7, look["says"])
    if mode == "pick":
        for name, col, label in tab_places():
            here = name == look["category"]
            lay(canvas, 14, col, [(f"‹ {label} ›" if here else f"  {label}  ", WHITE if here else (206, 190, 220), here)])
    if mode == "offers":
        _center(canvas, 13, OFFERS[0], [("yours", (214, 206, 224))])
    if mode == "ask":
        for x, title, lines in zip(PAIR, ("You give", "You get"), look["sides"]):
            _center(canvas, 29, x - 6 if x < 64 else x + 6, [(title, TONE, True)])
            for row, parts in enumerate(lines, 30):
                _center(canvas, row, x - 6 if x < 64 else x + 6, parts)
    else:
        for row, parts in zip((30, 31, 32, 33), look["lines"]):
            if parts:
                _center(canvas, row, 63, parts)
    keys, back = look["keys"], look["back"]
    hint(canvas, 36, 1, WIDTH, {
        "pick": (("↑ ↓", "kind"), ("← →", "look through"), (keys, "put on the table"), (back, "back to the train")),
        "offers": (("← →", "look"), (keys, "choose"), (back, "take it back")),
        "ask": ((keys, "trade"), (back, "keep yours")),
        "done": (("← →", "look through"), (back, "back to the train")),
    }[mode], ink=TONE)
    return canvas


def barrow_target(event, mode):
    """What lies below a zero-based mouse position: a place on the table, a category or None."""
    x, y = event.get("x", -1), event.get("y", -1)
    if mode == "pick" and y == 13:
        for name, col, label in tab_places():
            if col - 1 <= x < col + len(label) + 3:
                return name
    if 14 <= y <= 27 and mode in ("pick", "offers", "ask"):
        places = {"pick": SHOWN, "offers": OFFERS, "ask": PAIR}[mode]
        index = min(range(len(places)), key=lambda index: abs(places[index] - x))
        if abs(places[index] - x) <= 8:
            return index
    return None
