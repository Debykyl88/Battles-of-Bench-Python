"""The orc camp in the Steppe: one wide scene at dusk, and the cook's counter."""
from functools import lru_cache
import math
import random

from Scripts.Screens import cave_scene, duel_art as art
from Scripts.Screens.canvas import GOLD, HEIGHT, INK, WIDTH, Canvas, Pixels, clamp, dim, draw_title, ease_out, hint, lay, mix, text_width
from Scripts.Screens.home_scene import Spot
from Scripts.Screens.room_scene import label_col, walk_hero

WHITE = (255, 255, 255)
TONE, FEET, GROUND = (255, 190, 124), 60, 53
UPPER, LOWER = 10, 12  # neighbours write their names on different rows, so all of them fit
WOOD, DARK = (134, 92, 62), (66, 44, 42)
ROAD = Spot("back", "b", "The road home", UPPER, 8, 11, (0, 26, 15, 63), (255, 170, 160), True)
COOK = Spot("cook", "c", "The cook", LOWER, 24, 26, (16, 26, 31, 63), (170, 224, 130), True)
GATE = Spot("gate", "g", "Open the gate", UPPER, 115, 98, (107, 18, 125, 63), (255, 206, 110))
# Every job has its place in the camp, from the fire to the gate.
WORK = tuple(Spot(name, str(number), label, UPPER if number % 2 else LOWER, middle, stand, (left, 26, right, 63), ink) for number, (name, label, middle, stand, left, right, ink) in enumerate((
    ("stew", "Stew", 39, 27, 32, 46, (255, 170, 150)), ("stone", "Grindstone", 53, 41, 47, 59, (200, 210, 226)), ("drum", "Loosen the drum", 67, 53, 60, 75, (255, 190, 124)),
    ("bribe", "Bribe the guard", 81, 69, 76, 86, (255, 220, 130)), ("oil", "Oil", 91, 79, 87, 95, (255, 150, 90)), ("fence", "Spike fence", 101, 87, 96, 106, (206, 180, 150))), 1))
SPOTS = (ROAD, COOK, *WORK, GATE)


def _tent(pixels, x, feet, wide, tall, tone):
    for y in range(tall):
        half = wide / 2 * (y + 1) / tall
        pixels.rect(x - half, feet - tall + y, half * 2, 1, mix(tone, WHITE, .1) if y < 2 else tone)
        pixels.rect(x + half * .35, feet - tall + y, half * .65, 1, dim(tone, .78))
        if y > tall * .45:
            pixels.rect(x - half * .22, feet - tall + y, half * .44, 1, dim(tone, .36))
    pixels.line(x - 2, feet - tall - 3, x + 1, feet - tall + 1, DARK)
    pixels.line(x + 2, feet - tall - 3, x - 1, feet - tall + 1, DARK)


@lru_cache(maxsize=2)
def steppe(bare=False):
    """Dry hills under a wide evening sky. Without the camp for a conversation."""
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(77)
    for y in range(HEIGHT * 2):
        if y < GROUND:
            tone = mix((54, 34, 66), (236, 146, 92), round(clamp(y / 44) ** 1.2 * 16) / 16)
        else:
            tone = mix((138, 96, 66), (52, 38, 42), (y - GROUND) / (HEIGHT * 2 - GROUND))
        pixels.rows[y] = [tone] * WIDTH
    for _ in range(30):
        pixels.dot(rng.randrange(WIDTH), rng.randrange(15), WHITE, rng.uniform(.2, .6))
    pixels.disc(88, 40, 19, (255, 214, 140), .4, soft=True)
    pixels.disc(88, 40, 7, (255, 228, 170))
    for tone, base, swing, pace in (((150, 88, 82), 41, 4, .045), ((112, 68, 66), 46, 3, .08)):
        for x in range(WIDTH):
            top = base + swing * math.sin(x * pace + base) + 1.2 * math.sin(x * .21 + base)
            for y in range(round(top), GROUND):
                pixels.rows[y][x] = mix(tone, (255, 190, 130), .18) if y < top + 1 else tone
    for index, (x, wide, tall, tone) in enumerate(((20, 22, 15, (150, 96, 72)), (47, 18, 13, (132, 82, 70)), (73, 24, 16, (158, 104, 74)), (98, 18, 12, (128, 80, 68)))):
        _tent(pixels, x, GROUND + 1, wide, tall, tone if not bare else mix(tone, (112, 68, 66), .35))
    for _ in range(170):
        x, y = rng.randrange(WIDTH), rng.randrange(GROUND + 1, HEIGHT * 2)
        pixels.dot(x, y, mix(pixels.rows[y][x], rng.choice(((214, 164, 106), (60, 42, 42))), rng.uniform(.12, .34)))
    for _ in range(46):
        x, y = rng.randrange(WIDTH), rng.randrange(GROUND + 1, 60)
        pixels.rect(x, y - 2, 1, 2, (176, 134, 78), .7)
    if bare:
        return pixels
    # The road home, with a sign.
    pixels.rect(6, 38, 2, 21, DARK)
    pixels.rect(1, 36, 13, 6, WOOD)
    pixels.rect(1, 36, 13, 1, mix(WOOD, WHITE, .25))
    for index in range(3):
        pixels.dot(3 + index, 39 - index, INK)
        pixels.dot(3 + index, 39 + index, INK)
    pixels.rect(3, 39, 8, 1, INK)
    # The counter of the cook.
    pixels.rect(17, 50, 15, 10, WOOD)
    pixels.rect(16, 49, 17, 2, mix(WOOD, WHITE, .24))
    for x in (17, 31):
        pixels.rect(x, 32, 1, 18, DARK)
    for x in range(15, 34):
        pixels.rect(x, 30, 1, 4 + x // 3 % 2, (206, 88, 70) if x // 3 % 2 else (240, 222, 190))
    # The gate with its two towers.
    for x in (107, 121):
        pixels.rect(x, 24, 4, 36, dim(WOOD, .8))
        pixels.rect(x, 24, 1, 36, mix(WOOD, WHITE, .12))
        for step in range(3):
            pixels.rect(x + step * .5, 23 - step, 4 - step, 1, dim(WOOD, .8))
    pixels.rect(107, 28, 18, 3, WOOD)
    pixels.rect(107, 28, 18, 1, mix(WOOD, WHITE, .25))
    return pixels


def _fire(pixels, x, feet, clock, size=1.0):
    pixels.disc(x, feet - 3, 15, (255, 150, 70), .26 + .05 * math.sin(clock * 7), soft=True)
    art.draw_fire(pixels, x, feet, clock, size)


def _pot(pixels, clock, done, upgraded):
    for x in (32, 45):
        pixels.line(x, 60, 39, 41, DARK)
    _fire(pixels, 39, 60, clock, .8)
    wide = 7 if upgraded else 6
    for y in range(6):
        pixels.rect(39 - wide + y // 3, 48 + y, wide * 2 - y // 3 * 2, 1, mix((92, 96, 112), (48, 50, 62), y / 6))
    pixels.rect(38 - wide, 47, wide * 2 + 2, 1, (150, 156, 172))
    pixels.rect(40 - wide, 47, wide * 2 - 2, 1, (206, 126, 70) if not done else (98, 72, 60))
    if not done:
        for index in range(4):
            life = (clock * .4 + index / 4) % 1
            pixels.disc(36 + index * 2 + math.sin(clock + index * 2), 45 - life * 11, 1.5 + life * 1.5, (255, 232, 206), .28 * math.sin(math.pi * life), soft=True)


def _grindstone(pixels, clock, done, busy=0.0):
    pixels.line(49, 60, 53, 51, DARK, thick=2)
    pixels.line(57, 60, 53, 51, DARK, thick=2)
    pixels.disc(53, 51, 5, (158, 156, 164))
    pixels.disc(53, 51, 4, (186, 184, 190))
    turn = clock * (9 if busy else .5)
    for index in range(4):
        pixels.dot(53 + 3 * math.cos(turn + index * math.pi / 2), 51 + 3 * math.sin(turn + index * math.pi / 2), (128, 126, 138))
    pixels.rect(53, 51, 1, 1, DARK)
    if done:
        pixels.line(58, 59, 60, 48, (214, 224, 236))
        pixels.dot(60, 47, WHITE)
    if busy:
        for index in range(9):
            life = (clock * 2.3 + index / 9) % 1
            pixels.dot(56 + life * 9, 47 - 6 * life + 12 * life * life + index % 3, (255, 214, 130), 1 - life)


def _drum(pixels, clock, loose, thump=0.0):
    """The big one. It moves a little with the beat, and hangs when it was loosened."""
    beat = max(thump, max(0, 1 - clock * 1.1 % 1 * 5) * .5 if clock and not loose else 0)
    pixels.rect(62, 57, 12, 3, dim(WOOD, .7))
    for y in range(44, 58):
        reach = 7 if 46 <= y <= 55 else 6
        pixels.rect(67 - reach, y, reach * 2 + 1, 1, mix((186, 72, 58), (112, 38, 44), (y - 44) / 14))
    for index in range(4):
        pixels.line(61 + index * 4, 46, 63 + index * 4, 56, GOLD)
    skin = (244, 226, 190)
    pixels.rect(60, 43, 15, 1, (120, 80, 56))
    pixels.rect(61, 42, 13, 1, skin)
    if loose:
        pixels.rect(63, 43, 9, 1, dim(skin, .8))
        pixels.rect(65, 44, 5, 1, dim(skin, .7))
    elif beat > .05:
        pixels.disc(67, 42, 9 + 8 * (1 - beat), (255, 220, 160), .3 * beat, soft=True)


def _guard(pixels, clock, gone):
    """Leaning on a spear beside the gate, unless somebody paid."""
    if gone:
        pixels.disc(81, 58, 3, GOLD, .5, soft=True)
        for x, y in ((79, 59), (81, 59), (83, 59), (80, 58), (82, 58)):
            pixels.dot(x, y, GOLD)
        return
    nod = max(0, round(math.sin(clock * 1.3)))
    pixels.line(77, 36, 77, 59, DARK)
    pixels.rect(76, 33, 3, 3, (176, 186, 204))
    green, light = (106, 122, 64), (148, 166, 84)
    pixels.rect(80, 43 + nod, 6, 5, light)
    pixels.rect(80, 47 + nod, 6, 1, green)
    pixels.rect(79, 41 + nod, 8, 2, (112, 104, 116))
    pixels.dot(81, 45 + nod, (30, 24, 28))
    pixels.rect(80, 48, 6, 7, (118, 76, 62))
    pixels.rect(78, 49, 2, 4, light)
    pixels.rect(86, 49, 1, 5, green)
    pixels.rect(80, 55, 2, 5, (72, 64, 72))
    pixels.rect(84, 55, 2, 5, (72, 64, 72))


def _oil(pixels, clock, done):
    for x, feet in ((88, 60), (92, 60)):
        pixels.rect(x, feet - 7, 4, 7, (88, 72, 76))
        pixels.rect(x, feet - 7, 4, 1, (132, 112, 112))
        pixels.rect(x, feet - 4, 4, 1, (150, 128, 90))
    pixels.rect(89, 48, 4, 5, (104, 84, 84))
    pixels.rect(89, 48, 4, 1, (150, 128, 120))
    if done:
        for x in range(98, 122):
            pixels.rect(x, 62, 1, 2, (26, 22, 34), .75)
            if math.sin(x * .9 + clock * 1.4) > .7:
                pixels.dot(x, 62, (190, 150, 220))


def _fence(pixels, done, upgraded):
    tall = 16 if upgraded else 13
    for index in range(4 if done else 2):
        x = 97 + index * 3 if done else 98 + index * 5
        top = 60 - (tall if done else 5)
        pixels.line(x, 60, x + (2 if done else 4), top, mix(WOOD, WHITE, .1 * (index % 2)), thick=2)
        if done:
            pixels.dot(x + 2, top - 1, (232, 214, 184))
    if done:
        pixels.rect(96, 54, 12, 1, dim(WOOD, .6))


def _pile(pixels, gold, finds, sticks, flag, clock):
    """Everything carried, in front of the tents. Behind a flag it is safe."""
    size = 0 if gold + finds + sticks <= 0 else min(6, 2 + finds + (sticks > 3) + (sticks > 8) + (gold > 0))
    if flag:
        wave = [round(math.sin(clock * 3 + index * .9)) for index in range(7)]
        pixels.rect(75, 27, 1, 33, DARK)
        for index, lift in enumerate(wave):
            pixels.rect(76 + index, 27 + (lift if index > 1 else 0), 1, 5, (222, 74, 66) if index % 3 else (244, 112, 92))
    for index in range(size):
        x, y = 4 + index % 3 * 6 + index // 3 * 3, 67 - index // 3 * 4
        pixels.disc(x + 2, y, 3, (168, 128, 84))
        pixels.rect(x + 1, y - 4, 3, 2, (120, 88, 60))
        pixels.dot(x + 1, y - 1, (212, 172, 118))
    for index in range(min(8, sticks)):
        x = 2 + index * 3
        pixels.line(x, 71, x + 2, 68, (226, 168, 104))
        pixels.dot(x + 2, 68, (246, 236, 214))


def _gate(pixels, clock, opening, next_name):
    lift = 26 * ease_out(opening)
    pixels.rect(111, 31, 10, 29, (30, 20, 30))
    pixels.disc(116, 48, 8, (255, 150, 90), .16 + .05 * math.sin(clock * 2), soft=True)
    if next_name:
        # Two eyes behind the bars.
        blink = clock % 4.3 > .16
        for x in (114, 117):
            pixels.dot(x, 44, (255, 206, 96) if blink else (60, 40, 40))
    for index in range(4):
        for y in range(31, 60):
            if y + lift < 60:
                pixels.dot(111 + index * 3, y, mix(WOOD, WHITE, .1))
    for y in (37, 46, 55):
        if y - lift > 30:
            pixels.rect(111, y - lift, 10, 1, dim(WOOD, .6))


def camp_pixels(look, clock):
    pixels, jobs, owned = steppe().copy(), look["jobs"], look["owned"]
    for index in range(3):
        # Dust that is always on its way somewhere.
        x = (clock * (6 + index * 3) + index * 53) % (WIDTH + 50) - 25
        pixels.disc(x, 58 + index * 5, 9 + index * 2, (236, 190, 140), .09, soft=True)
    _gate(pixels, clock, look.get("opening", 0), look["coming"])
    art.draw_portrait(pixels, "Brewer", 19, 50, clock=clock * .7)
    pixels.rect(16, 49, 17, 2, mix(WOOD, WHITE, .24))
    pixels.rect(17, 51, 15, 9, WOOD)
    if look["camp"]:
        _pot(pixels, clock, "stew" in jobs, "pot" in owned)
        _grindstone(pixels, clock, "stone" in jobs, look.get("busy") == "stone")
        _drum(pixels, clock, "drum" in jobs, look.get("thump", 0))
        _guard(pixels, clock, "bribe" in jobs)
        _oil(pixels, clock, "oil" in jobs)
        _fence(pixels, "fence" in jobs, "spikes" in owned)
        _pile(pixels, *look["pile"], clock)
    else:
        _fire(pixels, 46, 60, clock, 1.1)
        _drum(pixels, clock, False)
    spot = look["spot"]
    pixels.disc(spot.middle, 48, 13, spot.ink, .16 + .04 * math.sin(clock * 3), soft=True)
    walk_hero(pixels, look, clock, FEET)
    return pixels


def _marks(canvas, wave, clock):
    """Ten marks for ten waves. The flag stands after the fifth."""
    parts = []
    for number in range(1, 11):
        done, now = number < wave, number == wave
        ink = (150, 236, 170) if done else mix(TONE, WHITE, .5 + .5 * math.sin(clock * 4)) if now else (196, 150, 140)
        icon = "♛" if number == 10 else "⚑" if number == 5 else "●" if done or now else "○"
        parts.append((icon + ("  " if number < 10 else ""), ink, now))
    cave_scene.center(canvas, 7, parts)


def camp_canvas(look, clock):
    canvas = Canvas()
    canvas.pixels(1, 1, camp_pixels(look, clock))
    draw_title(canvas, 2, 3, "Orc Steppe", TONE, clock=clock, right=124)
    if look["camp"]:
        _marks(canvas, look["wave"], clock)
    for spot in look["spots"]:
        here, done = spot.name == look["chosen"], spot.name in look["jobs"]
        label = look["labels"].get(spot.name, spot.label)
        key_ink = (150, 236, 170) if done else mix(spot.ink, WHITE, .5 if here else 0)
        mark = "✓" if done else spot.key.upper()
        lay(canvas, spot.row, label_col(spot, label), [(f"[{mark}] ", key_ink, True), (label, WHITE if here else key_ink, here)])
    cave_scene.foot(canvas, look, TONE)
    return canvas


def spot_at(event, spots, labels={}):
    x, y = event.get("x", -1), event.get("y", -1)
    for spot in spots:
        # A name may reach over the place next to it, so names come first.
        label = labels.get(spot.name, spot.label)
        if y + 1 == spot.row and 0 <= x + 1 - label_col(spot, label) < text_width(label) + 4:
            return spot.name
    for spot in spots:
        left, top, right, bottom = spot.zone
        if left <= x <= right and min(top, 18) <= y * 2 + 1 <= bottom:
            return spot.name
    return None


def ground(clock=0.0):
    """The camp as it stands behind cards and words."""
    return camp_pixels(dict(jobs=(), owned=(), coming="", camp=False, spot=ROAD, hero=-40, left=False, walking=False, stops=((255, 255, 255),)), clock)


# ------------------------------------------------------------------ the cook

ROWS, COL = 9, 14


@lru_cache(maxsize=4)
def _cloth(cloth):
    """The curtain and the table, which never move."""
    pixels = Pixels(WIDTH, HEIGHT * 2)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            fold = .5 + .5 * math.sin(x * .16 + math.sin(y * .05) * 1.4)
            pixels.rows[y][x] = mix(*cloth, round(fold * 5) / 5)
        if y >= 50:
            pixels.rows[y] = [mix((126, 86, 58), (62, 42, 38), (y - 50) / 24)] * WIDTH
    pixels.rect(0, 50, WIDTH, 1, (176, 126, 84))
    return pixels


def cook_canvas(entries, chosen, clock, note, facts, keys, bought=9.0, *, title="The cook", tone=(170, 224, 130), unit="drumsticks", split=6, second="His own things", cloth=((74, 40, 40), (112, 62, 52))):
    """What drumsticks, or stars, buy: a long table, and the chosen thing on it. After split entries comes a second heading."""
    from Scripts.Screens.armoury import draw_gear
    from Scripts.Screens.cave_cards import draw_icon

    pixels = _cloth(cloth).copy()
    entry = entries[chosen]
    pixels.disc(94, 33, 23, entry.tint, .28 + .04 * math.sin(clock * 2.4), soft=True)
    lift = math.sin(clock * 2.2) * 1.2
    if entry.thing is not None:
        layer = Pixels(40, 40)
        draw_gear(layer, entry.thing.item, entry.thing.category, entry.thing.tint, 20, 20, clock, 1)
        for y in range(8, 32):
            for x in range(6, 34):
                if layer.rows[y][x]:
                    pixels.rect(94 + (x - 20) * 2, 33 + (y - 20) * 2 + lift, 2, 2, layer.rows[y][x])
    else:
        draw_icon(pixels, entry.icon, 94, round(33 + lift), entry.tint, big=True)
    cave_scene.splash(pixels, 94, 33, entry.tint, bought / .8)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, title, tone, clock=clock, right=124)
    for index, item in enumerate(entries):
        here = index == chosen
        ink = (150, 236, 170) if item.owned else item.tint
        row = ROWS + index + (index >= split) * 2
        lay(canvas, row, COL, [("› " if here else "  ", WHITE, True), (f"{item.icon} {item.name}", WHITE if here else ink, here),
                               ("  yours" if item.owned else f"  {item.price} {unit}", ink if item.owned else (240, 206, 150), here)])
    lay(canvas, ROWS + split + 1, COL, [(second, (206, 176, 166), True)])
    lines = [*entry.lines, *([[(note, (255, 170, 160), True)]] if note else [])]
    for row, parts in enumerate(lines, 27):
        if parts:
            cave_scene.center(canvas, row, parts)
    cave_scene.facts(canvas, 33, facts)
    hint(canvas, 36, 1, WIDTH, keys, ink=tone)
    return canvas


def cook_row(y, split=6, more=3):
    """Which entry stands in a one-based row, or None."""
    index = y - ROWS
    return index if 0 <= index < split else index - 2 if split + 2 <= index < split + 2 + more else None
