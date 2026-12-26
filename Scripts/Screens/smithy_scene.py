"""The blacksmith's workshop in Newfair."""
from functools import lru_cache
import math

from Scripts.Screens import duel_art as art
from Scripts.Screens import store_scene as store
from Scripts.Screens.canvas import WIDTH, Canvas, Pixels, bake, dim, mix
from Scripts.Screens.forge_scene import EMBER, HOT, draw_forge
from Scripts.Screens.home_scene import BRASS, IRON, WOOD, WOOD_DARK, Spot
from Scripts.Screens.room_scene import outline, room_words, shine, spot_target, walk_hero

TITLE = (255, 176, 104)
FLOOR, FORGE = 54, 72
SPOTS = (
    Spot("back", "b", "Village", 8, 8, 12, (1, 18, 14, 54), (255, 170, 160), True),
    Spot("Weapons", "1", "Weapons", 8, 27, 22, (16, 20, 38, 54), (255, 214, 150)),
    Spot("Bodywear", "2", "Armour", 8, 47, 38, (40, 24, 55, 54), (186, 243, 219)),
    Spot("Helmets", "3", "Helmets", 8, 98, 86, (90, 20, 107, 54), (255, 186, 146)),
    Spot("Fragments", "4", "Fragments", 8, 116, 98, (109, 22, 125, 54), (217, 190, 255)),
)
SMITH = bake((
    "....hhhhhh....", "...hhhhhhhh...", "...sskssksh...", "...ssssssss...", "...BBsssBBB...", "...BBBBBBBB...", "....BBBBBB....",
    "..rrrBBBBrrr..", ".rrraaaaaarrr.", ".ssraaaaaarss.", ".ss.aaaaaa.ss.", ".ss.aaaaaa.ss.", "....aaaaaa....", "....aaaaaa....",
    "....dd..dd....", "....dd..dd....", "...kkk..kkk...",
), (("h", (92, 62, 52)), ("s", (222, 170, 134)), ("k", (40, 32, 38)), ("B", (150, 78, 48)), ("r", (128, 60, 60)), ("a", (112, 82, 66)), ("d", (66, 62, 82))))


def _shifted(part, dx):
    """A piece of storeroom furniture, moved sideways."""
    def draw(pixels):
        plain = Pixels(WIDTH, 72)
        part(plain)
        for y, row in enumerate(plain.rows):
            for x, color in enumerate(row):
                if color is not None and 0 <= x + dx < WIDTH:
                    pixels.rows[y][x + dx] = color
    return draw


def _door(pixels):
    pixels.rect(2, 22, 13, 32, dim(WOOD_DARK, .8))
    pixels.rect(3, 23, 11, 31, WOOD)
    for x in (6, 10):
        pixels.rect(x, 23, 1, 31, dim(WOOD, .75))
    for y in (28, 47):
        pixels.rect(3, y, 11, 2, IRON)
    pixels.rect(12, 38, 1, 3, BRASS)


SHIFTS = {"Weapons": -4, "Bodywear": -6, "Helmets": 26, "Fragments": 25}
PARTS = {"back": _door, **{name: _shifted(store.PARTS[name], dx) for name, dx in SHIFTS.items()}}


@lru_cache(maxsize=1)
def _room():
    pixels = store._walls().copy()
    for y in range(18, FLOOR):
        for x in range(WIDTH):
            # Soot and firelight warm the cellar stones.
            pixels.rows[y][x] = mix(dim(pixels.rows[y][x], .8), (120, 62, 44), .3 * max(0, 1 - abs(x - FORGE) / 60))
    for part in PARTS.values():
        part(pixels)
    # Coal waits beside the hearth.
    for index in range(16):
        x = 85 - index % 6
        pixels.dot(x, 53 - index // 6, (34, 30, 38) if index % 3 else (62, 56, 66))
    pixels.disc(FORGE, 40, 34, (255, 140, 70), .16, soft=True)
    return pixels


@lru_cache(maxsize=8)
def _outline(name):
    return outline(PARTS[name])


def _hearth(pixels, clock, heat):
    view = Pixels(37, 38)
    draw_forge(view, 18, 34, clock, heat)
    for y, row in enumerate(view.rows):
        for x, color in enumerate(row):
            rise = max(0, min(1, (22 - y) / 11))
            # Only the arch and what burns inside it belong to this wall.
            if color is None or y > 33 or y < 11 or abs(x - 18) > 17 * (1 - rise * rise) ** .5:
                continue
            pixels.dot(FORGE - 18 + x, FLOOR - 34 + y, color)


def smithy_canvas(look, clock):
    """look is the storeroom's look, plus heat from 0 to 1."""
    pixels = _room().copy()
    _hearth(pixels, clock, .55 + .3 * look.get("heat", 0))
    if look["chosen"]:
        shine(pixels, _outline(look["chosen"]), clock)
    counts, tints = look["counts"], look["tints"]
    bob = lambda name, phase=0: math.sin(clock * 2.4 + phase) * (1.1 if name == look["chosen"] else 0)
    if counts.get("Weapons"):
        for index, (kind, x, angle) in enumerate((("bow", 21, 68), ("sword", 27, 90), ("staff", 34, 98))):
            art.draw_weapon(pixels, x, 41 + bob("Weapons", index), angle, kind, length=15)
    for name, x, y in (("Bodywear", 47, 35), ("Helmets", 99, 28), ("Fragments", 117.5, 34)):
        if counts.get(name):
            sprite, width, height = art.emblem(name, tints[name])
            pixels.sprite(sprite, x - width / 2, y - height / 2 + bob(name))
    # The smith works between the anvil and the coal. Every blow throws sparks.
    beat = clock * .8 % 1
    lifted = beat < .62
    pixels.sprite(SMITH, 78, FLOOR - 15 - (beat > .62 and beat < .7))
    hand = (81, FLOOR - 6)
    tip = (78, FLOOR - 16) if lifted else (75, FLOOR - 9)
    pixels.line(*hand, *tip, WOOD, thick=1)
    pixels.rect(tip[0] - 2, tip[1] - 1, 4, 3, (150, 160, 180))
    if .62 < beat < .95:
        since = (beat - .62) / .33
        pixels.disc(FORGE, FLOOR - 9, 7, HOT, .5 * (1 - since), soft=True)
        for index in range(12):
            angle = math.pi * (index + .5) / 12
            pixels.dot(FORGE + math.cos(angle) * 15 * since, FLOOR - 9 - math.sin(angle) * 12 * since + 12 * since * since, mix(HOT, EMBER, since), 1 - since)
    walk_hero(pixels, look, clock)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    room_words(canvas, look, SPOTS, "Blacksmith", TITLE, clock, (("← →", "walk"), ("Enter", "upgrade all"), ("I", "your items"), (look["back"], "back outside")))
    return canvas


def smithy_target(event):
    return spot_target(event, SPOTS)


