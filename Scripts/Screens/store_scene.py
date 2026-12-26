"""The storeroom below the house, where everything the player owns is kept."""
from functools import lru_cache
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.canvas import EDGE, HEIGHT, INK, MUTED, WIDTH, Canvas, Pixels, bake, dim, draw_title, hint, lay, mix, text_width
from Scripts.Screens.home_scene import BRASS, IRON, LAMP, WHITE, WOOD, WOOD_DARK, Spot, flipped_hero

FLOOR = 54
CUP = ("#######", "#lLLLD#", "#lLLLD#", ".lLLLD.", "..lLD..", "...L...", "..lLD..", ".bbbbb.")
TITLE = (214, 138, 230)
SPOTS = (
    Spot("back", "b", "House", 8, 9, 14, (2, 18, 16, 54), (255, 170, 160), True),
    Spot("Weapons", "1", "Weapons", 8, 28, 22, (20, 20, 42, 54), (255, 214, 150)),
    Spot("Bodywear", "2", "Armour", 8, 45, 42, (45, 24, 61, 54), (186, 243, 219)),
    Spot("Helmets", "3", "Helmets", 8, 61, 60, (64, 20, 81, 54), (255, 186, 146)),
    Spot("Fragments", "4", "Fragments", 8, 79, 78, (84, 22, 100, 54), (217, 190, 255)),
    Spot("Consumables", "5", "Potions", 8, 96, 98, (103, 32, 124, 54), (178, 220, 250)),
    Spot("Achievements", "6", "Achievements", 8, 115, 98, (103, 18, 124, 31), (255, 220, 140)),
)


@lru_cache(maxsize=1)
def _walls():
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(21)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            if y < FLOOR:
                row = y // 5
                joint = y % 5 == 4 or (x + row % 2 * 6 + row * 3) % 13 == 0
                tone = mix((52, 50, 74), (74, 66, 86), y / FLOOR)
                pixels.rows[y][x] = dim(tone, .72 if joint else rng.uniform(.95, 1.05))
            else:
                depth = y - FLOOR
                line = depth in (0, 3, 7, 12, 18)
                lane = (x + (0, 5, 11, 3, 8)[sum(depth > edge for edge in (3, 7, 12))]) % (12 + depth // 3) == 0
                pixels.rows[y][x] = dim(mix((92, 80, 92), (44, 38, 52), depth / 18), .7 if line or lane else rng.uniform(.96, 1.04))
    for x in (0, 43, 62, 82, 101, 123):
        pixels.rect(x, 0, 3, 13, dim(WOOD_DARK, .7))
    pixels.rect(0, 12, WIDTH, 5, dim(WOOD_DARK, .72))
    pixels.rect(0, 12, WIDTH, 1, dim(WOOD, .9))
    pixels.rect(0, 17, WIDTH, 1, (22, 18, 28))
    return pixels


def _stairs(pixels):
    for step in range(7):
        pixels.rect(2, 53 - step * 5, 15 - step * 2, 5 if step else 1, dim(WOOD, .9 - step * .05))
        pixels.rect(2, 53 - step * 5 - 4, 15 - step * 2, 1, mix(WOOD, WHITE, .14))
        pixels.rect(2, 53 - step * 5 - 3, 15 - step * 2, 3, dim(WOOD, .72 - step * .04))
    pixels.line(17, 36, 6, 19, dim(BRASS, .8))
    pixels.rect(17, 36, 1, 18, dim(BRASS, .7))


def _rack(pixels):
    pixels.rect(20, 21, 23, 27, dim(WOOD, .62))
    for x in range(20, 43):
        pixels.rect(x, 21, 1, 27, dim(WOOD, .58 if x % 6 == 0 else .7))
    pixels.rect(19, 20, 25, 1, WOOD)
    pixels.rect(19, 48, 25, 2, WOOD)
    pixels.rect(20, 50, 2, 4, WOOD_DARK)
    pixels.rect(41, 50, 2, 4, WOOD_DARK)


def _stand(pixels):
    pixels.rect(52, 42, 2, 9, WOOD)
    pixels.rect(48, 51, 10, 3, WOOD_DARK)
    pixels.rect(48, 51, 10, 1, WOOD)
    pixels.rect(46, 28, 14, 1, WOOD)


def _shelf(pixels):
    for y in (34, 50):
        pixels.rect(64, y, 18, 1, WOOD)
        pixels.rect(64, y + 1, 18, 1, WOOD_DARK)
    for x in (64, 81):
        pixels.rect(x, 20, 1, 34, WOOD_DARK)


def _cabinet(pixels):
    pixels.rect(84, 48, 17, 6, dim(WOOD, .8))
    pixels.rect(84, 48, 17, 1, BRASS)
    pixels.rect(86, 51, 13, 1, dim(BRASS, .6))
    for y in range(23, 48):
        for x in range(85, 100):
            pixels.dot(x, y, (112, 96, 160), .24)
    for x in (84, 100):
        pixels.rect(x, 23, 1, 25, dim(BRASS, .8))
    pixels.rect(84, 22, 17, 1, BRASS)


def _shelves(pixels):
    for x in (103, 124):
        pixels.rect(x, 19, 1, 35, WOOD_DARK)
    for y in (29, 40, 52):
        pixels.rect(103, y, 22, 1, WOOD)
        pixels.rect(103, y + 1, 22, 1, WOOD_DARK)


def _trophies(pixels):
    """The top shelf holds the cups instead of flasks."""
    pixels.rect(103, 19, 1, 11, WOOD_DARK)
    pixels.rect(124, 19, 1, 11, WOOD_DARK)
    pixels.rect(103, 29, 22, 1, WOOD)


PARTS = {"back": _stairs, "Weapons": _rack, "Bodywear": _stand, "Helmets": _shelf, "Fragments": _cabinet, "Consumables": _shelves, "Achievements": _trophies}


@lru_cache(maxsize=1)
def _room():
    pixels = _walls().copy()
    for part in PARTS.values():
        part(pixels)
    for x in (18, 62, 102):
        pixels.disc(x, 22, 17, LAMP, .3, soft=True)
        pixels.disc(x, 58, 13, LAMP, .16, soft=True)
    return pixels


@lru_cache(maxsize=8)
def _outline(name):
    plain = Pixels(WIDTH, HEIGHT * 2)
    PARTS[name](plain)
    return tuple((x, y) for y, row in enumerate(plain.rows) for x, color in enumerate(row) if color is not None)


def _gear(pixels, category, tint, x, y, **look):
    sprite, width, height = art.emblem(category, tint)
    pixels.sprite(sprite, x - width / 2, y - height / 2, **look)


def _goods(pixels, look, clock):
    tints, chosen = look["tints"], look["chosen"]
    bob = lambda name, phase=0: math.sin(clock * 2.4 + phase) * (1.1 if name == chosen else 0)
    if look["counts"].get("Weapons"):
        for index, (kind, x, angle) in enumerate((("bow", 25, 68), ("sword", 31, 90), ("staff", 38, 98))):
            art.draw_weapon(pixels, x, 41 + bob("Weapons", index), angle, kind, length=15)
    if look["counts"].get("Bodywear"):
        _gear(pixels, "Bodywear", tints["Bodywear"], 53, 35 + bob("Bodywear"))
    if look["counts"].get("Helmets"):
        _gear(pixels, "Helmets", tints["Helmets"], 73, 28 + bob("Helmets"))
        for index, x in enumerate((68, 77)):
            sprite, _, _ = art.emblem("Helmets", ((168, 176, 196), (206, 150, 92))[index], small=True)
            pixels.sprite(sprite, x - 3, 43)
    if look["counts"].get("Fragments"):
        glow = .5 + .5 * math.sin(clock * 1.7)
        pixels.disc(92, 35, 11, tints["Fragments"], .28 + .14 * glow, soft=True)
        _gear(pixels, "Fragments", tints["Fragments"], 92.5, 34 + math.sin(clock * 1.6) * 1.4)
        for index in range(5):
            angle = clock * .7 + index * math.tau / 5
            pixels.dot(92 + math.cos(angle) * 6.5, 35 + math.sin(angle) * 9, mix(tints["Fragments"], WHITE, .5), .5 + .5 * math.sin(clock * 3 + index))
    shown = min(9, look["counts"].get("Consumables", 0))
    for index in range(shown):
        x, y = 105 + index % 5 * 4, 34 if index < 5 else 46
        pixels.sprite(art.FLASK, x, y + (bob("Consumables", index) if chosen == "Consumables" else 0))
    for index, x in enumerate((107, 113.5, 120)):
        # A bronze, a golden and a silver cup shine as more is earned.
        lit = look["counts"].get("Achievements", 0) > (0, 9, 19)[(1, 0, 2)[index]]
        tone = ((206, 138, 92), (250, 206, 104), (204, 212, 228))[index] if lit else (74, 66, 84)
        lift = bob("Achievements", index) if lit else 0
        pixels.sprite(bake(CUP, (("#", dim(tone, .75)), ("L", tone), ("l", mix(tone, WHITE, .5)), ("D", dim(tone, .7)), ("b", (112, 78, 62)))), x - 3, 20 + lift)
        if lit and (clock * .6 + index * .3) % 1 < .2:
            pixels.dot(x - 1, 21 + lift, WHITE)


def store_canvas(look, clock):
    """look holds stops, hero, left, walking, chosen, counts, tints, facts, story and back."""
    pixels = _room().copy()
    for index, x in enumerate((18, 62, 102)):
        sway = .5 + .5 * math.sin(clock * 6 + index * 2)
        pixels.rect(x, 18, 1, 2, IRON)
        pixels.rect(x - 1, 20, 3, 3, mix(LAMP, WHITE, .2 + .2 * sway))
        pixels.rect(x - 1, 23, 3, 1, IRON)
    if look["chosen"]:
        glow = .12 + .05 * math.sin(clock * 3.2)
        for x, y in _outline(look["chosen"]):
            pixels.dot(x, y, (255, 240, 206), glow)
    _goods(pixels, look, clock)
    for index in range(10):
        # Dust drifts through the lamplight.
        x = (index * 37 + clock * (1.1 + index % 3 * .4)) % WIDTH
        pixels.dot(x, 22 + index * 13 % 30 + math.sin(clock * .5 + index) * 2, (255, 236, 196), .16 + .1 * math.sin(clock + index))
    pose = "stride" if look["walking"] and int(clock * 8) % 2 else "stand"
    pixels.rect(round(look["hero"]), 59, 12, 1, (10, 8, 14), .4)
    flipped_hero(pixels, look["hero"], 59, look["stops"], look["left"], pose=pose, clock=clock, hand=(11, 14))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Items", TITLE, clock=clock, right=124)
    for spot in SPOTS:
        here = spot.name == look["chosen"]
        key = look["back"].split("/")[0] if spot.name == "back" else spot.key
        lay(canvas, spot.row, _label_col(spot), [(f"[{key.upper()}] ", mix(spot.ink, WHITE, .5 if here else 0), True), (look.get("home", spot.label) if spot.name == "back" else spot.label, WHITE if here else spot.ink, here)])
    lay(canvas, 31, 64 - text_width(look["story"]) // 2, [(look["story"], INK, True)])
    if look.get("detail"):
        lay(canvas, 32, 64 - text_width(look["detail"]) // 2, [(look["detail"], MUTED)])
    parts = []
    for index, (icon, label, value, ink) in enumerate(look["facts"]):
        parts += ([("     ", EDGE)] if index else []) + [(f"{icon} {label} ", ink), (value, WHITE, True)]
    lay(canvas, 34, 64 - sum(text_width(part[0]) for part in parts) // 2, parts)
    hint(canvas, 36, 1, WIDTH, (("← →", "walk"), ("Enter", "open"), (look["back"], "back to the forge" if look.get("home") == "Smithy" else "back upstairs")), ink=TITLE)
    return canvas


def _label_col(spot):
    size = text_width(spot.label) + 4
    return max(2, min(WIDTH - size, spot.middle + 1 - size // 2))


def store_target(event):
    x, y = event.get("x", -1), event.get("y", -1)
    for spot in SPOTS:
        col = _label_col(spot)
        if y == spot.row - 1 and col - 2 <= x < col + text_width(spot.label) + 4:
            return spot.name
    for spot in SPOTS:
        left, top, right, bottom = spot.zone
        if left <= x <= right and top <= y * 2 + 1 <= bottom:
            return spot.name
    return None
