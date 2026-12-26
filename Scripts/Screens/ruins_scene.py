"""The hall of the Elder Ruins: six doors, a shelf of relics, and somebody far too large for the room."""
from functools import lru_cache
import math
import random

from Scripts.Ruins import machines, visit as rules
from Scripts.Screens import cave_scene, duel_art as art
from Scripts.Screens.canvas import HEIGHT, WIDTH, Canvas, Pixels, clamp, dim, draw_title, lay, mix
from Scripts.Screens.home_scene import Spot
from Scripts.Screens.room_scene import label_col, walk_hero

WHITE, TALL, FEET = (255, 255, 255), HEIGHT * 2, 57
TONE, GREEN = (255, 214, 130), (140, 240, 178)
CLOSED = (140, 128, 108)
UPPER, LOWER = 9, 11
BACK = Spot("back", "b", "To the train", UPPER, 8, 10, (0, 24, 14, 63), (255, 170, 160), True)
ELDER = Spot("elder", "e", "The Elder", UPPER, 63, 40, (51, 14, 76, 63), GREEN)
SHELF = Spot("shelf", "r", "Relics", LOWER, 119, 101, (112, 24, 125, 63), (206, 190, 255))
DOOR_X = (21, 33, 45, 82, 94, 106)
DOORS = tuple(Spot(f"door{number}", str(number + 1), "", UPPER if number % 2 else LOWER, middle, middle - 6, (middle - 5, 28, middle + 5, 63), TONE) for number, middle in enumerate(DOOR_X))
SPOTS = (BACK, *DOORS[:3], ELDER, *DOORS[3:], SHELF)


@lru_cache(maxsize=2)
def hall(bare=False):
    """Old gold, tall pillars, and a garden that nobody planted. Without doors for a conversation."""
    pixels, rng = Pixels(WIDTH, TALL), random.Random(17)
    for y in range(TALL):
        for x in range(WIDTH):
            away = abs(x - 63) / 63
            tone = mix(mix((124, 98, 60), (60, 50, 42), clamp(away * .8 + y / 120)), (30, 32, 34), .25 + .35 * clamp((14 - y) / 14))
            pixels.rows[y][x] = tone if y < FEET else mix((146, 118, 76), (40, 34, 32), (y - FEET) / (TALL - FEET))
    for y in range(4, FEET, 8):
        for x in range(WIDTH):
            pixels.dot(x, y, (40, 34, 30), .25)
        for x in range(y % 16, WIDTH, 16):
            pixels.rect(x, y, 1, 8, (40, 34, 30), .25)
    # The roof is open in the middle, and so the light comes in.
    for y in range(FEET):
        half = 13 + y * .34
        pixels.rect(63 - half, y, half * 2, 1, (214, 255, 206), .13 + .05 * (1 - y / FEET))
    for x in (14, 51, 75, 112):
        for y in range(6, FEET):
            for dx in range(-2, 3):
                pixels.dot(x + dx, y, mix((190, 156, 100), (106, 84, 58), (dx + 2) / 4 + .1 * (y % 9 == 0)))
        pixels.rect(x - 4, 5, 9, 2, (206, 172, 112))
        pixels.rect(x - 3, FEET - 2, 7, 2, (206, 172, 112))
        for y in range(8, rng.randrange(22, 48)):
            pixels.dot(x + 2.4 * math.sin(y * .5), y, (82, 134, 76))
            if rng.random() < .35:
                pixels.rect(x + 2.4 * math.sin(y * .5) + rng.choice((-2, 1)), y, 2, 1, (116, 172, 98))
    pixels.rows[FEET] = [(206, 172, 112)] * WIDTH
    for _ in range(150):
        x, y = rng.randrange(WIDTH), rng.randrange(FEET + 1, TALL)
        pixels.dot(x, y, mix(pixels.rows[y][x], rng.choice(((214, 180, 118), (74, 104, 64))), rng.uniform(.1, .35)))
    for x in range(WIDTH):
        if rng.random() < .5:
            pixels.rect(x, FEET - rng.randrange(1, 4), 1, 3, rng.choice(((92, 146, 80), (70, 116, 68))))
    if not bare:
        for step in range(0, 14, 4):
            pixels.rect(step, FEET + 3, 3, 1, (116, 92, 72))
        pixels.rect(2, 32, 12, 7, (236, 226, 204))
        pixels.rect(3, 33, 10, 5, (120, 98, 52))
        pixels.rect(7, 39, 2, FEET - 39, (86, 66, 56))
        for y in (34, 43, 52):
            pixels.rect(113, y, 13, 2, (150, 108, 74))
            pixels.rect(113, y + 2, 13, 1, (82, 58, 46))
        for x in (113, 125):
            pixels.rect(x, 30, 1, FEET - 30, (112, 80, 56))
    return pixels


# The guardian as it sits in front of its door.
DOORSTOP = ("..sssss..", "..sSSSs..", "..seSes..", "..sSSSs..", "sssssssss", "sSSSSSSSs", "sSsgggsSs", "sSsSSSsSs", "s.sSSSs.s", "..sS.Ss..", "..sS.Ss..", ".ssS.Sss.")


def _symbol(pixels, kind, x, y, ink):
    """What a door says about the machine behind it."""
    if kind == "light":
        for dx, dy in ((0, 0), (0, -3), (0, 3), (-3, 0), (3, 0), (-2, -2), (2, 2), (2, -2), (-2, 2)):
            pixels.dot(x + dx, y + dy, ink)
        pixels.rect(x - 1, y - 1, 3, 3, ink)
    elif kind == "rings":
        for reach in (3, 1):
            for angle in range(16):
                pixels.dot(x + math.cos(angle * math.tau / 16) * reach, y + math.sin(angle * math.tau / 16) * reach, ink)
    elif kind == "scales":
        pixels.rect(x, y - 3, 1, 7, ink)
        pixels.rect(x - 3, y - 2, 7, 1, ink)
        for dx in (-3, 3):
            pixels.rect(x + dx - 1, y + 1, 3, 1, ink)
            pixels.dot(x + dx, y - 1, ink)
    else:
        for dx, dy in ((-2, -2), (2, -1), (-1, 2), (3, 3)):
            pixels.rect(x + dx, y + dy - 1, 1, 3, ink)
            pixels.rect(x + dx - 1, y + dy, 3, 1, ink)


def _door(pixels, x, kind, open_, stars, chosen, clock):
    ink = GREEN if stars else TONE if open_ else (96, 88, 78)
    if chosen:
        pixels.disc(x, FEET - 12, 14, ink, .22 + .05 * math.sin(clock * 3), soft=True)
    for row in range(24):
        half = 5 if row > 4 else (2, 3, 4, 4, 5)[row]
        pixels.rect(x - half - 1, FEET - 24 + row, half * 2 + 3, 1, (176, 144, 92))
        pixels.rect(x - half, FEET - 24 + row, half * 2 + 1, 1, mix((78, 66, 54), (54, 46, 42), row / 24) if not stars else mix((30, 62, 50), (18, 34, 34), row / 24))
    if stars:
        pixels.disc(x, FEET - 11, 7, GREEN, .2, soft=True)
    _symbol(pixels, kind, x, FEET - 14, mix(ink, WHITE, .2 + (.2 * math.sin(clock * 3) if chosen else 0)))
    if not open_:
        pixels.rect(x - 5, FEET - 8, 11, 2, (150, 116, 74))
        pixels.rect(x - 1, FEET - 9, 3, 4, (206, 170, 96))
    for index in range(3):
        # Stars shine above the door that gave them.
        won = index < stars
        px, py = x - 4 + index * 4, FEET - 27 - (index == 1)
        pixels.rect(px - 1, py, 3, 1, (255, 224, 120) if won else (92, 80, 62))
        pixels.rect(px, py - 1, 1, 3, (255, 244, 180) if won else (92, 80, 62))


def elder(pixels, x, feet, clock, awake=1.0):
    """Moss, stone, and patience. The head nearly touches the roof even when sitting."""
    breath = math.sin(clock * .8) * .6
    stone, light, dark = (126, 132, 112), (170, 176, 144), (72, 80, 74)
    for dy in range(22):
        half = 13 - 3.5 * (1 - dy / 22) ** 2
        pixels.rect(x - half, feet - 22 + dy, half * 2 + 1, 1, mix(light, dark, clamp(dy / 22 + .1)))
        pixels.rect(x - half, feet - 22 + dy, 3, 1, mix(light, WHITE, .1))
    # Two knees, and hands folded over them.
    for side in (-1, 1):
        pixels.disc(x + side * 8, feet - 4, 4.4, dim(stone, .82))
        pixels.disc(x + side * 8, feet - 5, 3.6, stone)
        pixels.rect(x + side * 8 - 4, feet - 2, 9, 2, dark)
        pixels.disc(x + side * 4, feet - 8, 2.6, light)
    top = feet - 38 + breath
    for dy in range(18):
        half = (6, 7, 8, 8, 9, 9, 9, 9, 9, 9, 9, 9, 9, 8, 8, 7, 6, 5)[dy]
        pixels.rect(x - half, top + dy, half * 2 + 1, 1, mix(light, stone, dy / 17))
        pixels.rect(x + half - 2, top + dy, 3, 1, dim(stone, .8))
    # Eyebrows like hedges, and below them two kind lights.
    blink = clock % 5.3 < .16
    for side in (-1, 1):
        pixels.rect(x + side * 5 - 2, top + 5, 5, 2, (92, 132, 78))
        if not blink:
            pixels.rect(x + side * 5 - 1, top + 8, 3, 2, mix((60, 70, 60), (196, 255, 190), awake))
            pixels.dot(x + side * 5, top + 8, WHITE, awake)
        else:
            pixels.rect(x + side * 5 - 1, top + 9, 3, 1, dark)
    pixels.rect(x - 1, top + 8, 3, 5, mix(light, WHITE, .12))
    for dy in range(24):
        # The beard has been growing for a while. Something lives in it.
        half = 8 * math.sin(math.pi * clamp(.3 + dy / 34)) * (1 - dy / 40)
        for dx in range(round(-half), round(half) + 1):
            wave = math.sin(dx * 1.3 + dy * .34 + clock * .6)
            pixels.dot(x + dx, top + 14 + dy, mix((196, 208, 180), (120, 152, 104), .5 + .5 * wave))
    pixels.rect(x + 1, top + 26, 4, 2, (120, 88, 58))
    if clock % 6 > 3.4:
        pixels.rect(x + 2, top + 24, 2, 2, (238, 190, 90))
        pixels.dot(x + 1, top + 24, (240, 130, 60))
    for side in (-1, 1):
        for step in range(8):
            pixels.rect(x + side * (7 + step * .8), top + 2 - step * .5, 2, 1, (110, 84, 60))
        for dx, dy in ((9, 0), (12, -2), (14, 0), (11, -3), (8, -2)):
            pixels.rect(x + side * dx - 1, top + dy, 3, 2, mix((96, 148, 82), (150, 200, 110), .5 + .5 * math.sin(clock + dx * side)))


def motes(pixels, clock):
    for index in range(16):
        life = (clock * .07 + index * .061) % 1
        x = 63 + (index * 37 % 60 - 30) * (.4 + .6 * life) + 3 * math.sin(clock * .7 + index)
        pixels.dot(x, 4 + life * 52, mix(TONE, GREEN, index % 3 / 2), math.sin(math.pi * life) * .75)


def _relics(pixels, owned, clock):
    """Every relic has its place on the shelf, empty until it is taken."""
    for index, (key, ink) in enumerate((("whisper", GREEN), ("hinge", (214, 176, 108)), ("chisel", (196, 206, 220)), ("lantern", (255, 224, 120)), ("robe", (190, 150, 230)), ("pointer", (240, 170, 130)))):
        x, y = 116 + index % 2 * 6, 30 + index // 2 * 9
        if key in owned:
            pixels.disc(x, y, 4, ink, .3 + .08 * math.sin(clock * 2 + index), soft=True)
            pixels.rect(x - 1, y - 1, 3, 5, ink)
            pixels.rect(x - 1, y - 1, 3, 1, mix(ink, WHITE, .5))
        else:
            pixels.rect(x - 1, y + 3, 3, 1, (96, 72, 56))


def door_label(trip, door):
    return machines.NAMES[trip.kind(door)]


def labels(trip):
    return {f"door{door}": door_label(trip, door) for door in range(rules.DOORS)}


def hall_pixels(look, clock):
    pixels, trip = hall().copy(), look["trip"]
    motes(pixels, clock)
    if look["chosen"] == "elder":
        pixels.disc(63, 34, 24, GREEN, .16 + .04 * math.sin(clock * 3), soft=True)
    elder(pixels, 63, FEET, clock)
    for door, x in enumerate(DOOR_X):
        _door(pixels, x, trip.kind(door), trip.open_to(door), trip.done[door], look["chosen"] == f"door{door}", clock)
    if trip.guard not in ("won", "passed") and not trip.done[trip.guarded]:
        # It takes its work seriously. It also takes the whole door.
        x = DOOR_X[trip.guarded]
        nod = max(0, round(math.sin(clock * 1.2) * .6))
        for dy, line in enumerate(DOORSTOP):
            for dx, mark in enumerate(line):
                if mark != ".":
                    pixels.dot(x - 4 + dx, FEET - 12 + dy + (nod if dy < 5 else 0), {"s": (112, 108, 100), "S": (170, 164, 148), "e": (150, 246, 180), "g": (212, 176, 96)}[mark])
    if look["chosen"] == "shelf":
        pixels.disc(119, 42, 14, SHELF.ink, .2 + .04 * math.sin(clock * 3), soft=True)
    _relics(pixels, look["owned"], clock)
    walk_hero(pixels, look, clock, FEET)
    return pixels


def hall_canvas(look, clock):
    canvas = Canvas()
    canvas.pixels(1, 1, hall_pixels(look, clock))
    draw_title(canvas, 2, 3, "Elder Ruins", TONE, clock=clock, right=124)
    trip, names = look["trip"], look["labels"]
    for spot in SPOTS:
        here, label, ink = spot.name == look["chosen"], names.get(spot.name, spot.label), spot.ink
        if spot in DOORS:
            door = DOORS.index(spot)
            ink = GREEN if trip.done[door] else TONE if trip.open_to(door) else CLOSED
        lay(canvas, spot.row, label_col(spot, label), [(f"[{spot.key.upper()}] ", mix(ink, WHITE, .5 if here else 0), True), (label, WHITE if here else ink, here)])
    cave_scene.foot(canvas, look, TONE)
    return canvas


def guard_pixels(stops, clock):
    """The hero in front of the guardian, for its question."""
    pixels = hall(True).copy()
    motes(pixels, clock)
    art.draw_portrait(pixels, "Stone Guardian", 72, FEET, clock=clock)
    art.draw_hero(pixels, 34, FEET, stops, clock=clock, hand=(12, 13))
    return cave_scene.lifted(pixels, 18, (24, 22, 22))
