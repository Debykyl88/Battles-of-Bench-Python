"""The inside of the player's house, by day, dusk and night."""
from functools import lru_cache
import math
import random

from Scripts.Screens import duel_art as art, fish_art
from Scripts.Screens.canvas import (
    EDGE, GOLD, HEIGHT, INK, MUTED, WIDTH, Canvas, Pixels, clamp, dim, draw_title, ease_out, hint, lay, mix,
    span, text_width,
)

WHITE, FIRE, LAMP = (255, 255, 255), (255, 150, 66), (255, 214, 130)
WOOD, WOOD_DARK, BRASS, IRON = (134, 88, 60), (92, 58, 46), (222, 178, 102), (120, 128, 146)
FLOOR = 54
# How much of the plain room light is left at each hour.
LIGHT = {"day": (1.0, .98, .94), "dusk": (.86, .72, .7), "night": (.52, .5, .68)}
WALLS = {"day": ((172, 140, 120), (162, 130, 112)), "dusk": ((172, 140, 120), (162, 130, 112)), "night": ((172, 140, 120), (162, 130, 112))}
SKIES = {"day": ((104, 170, 220), (206, 232, 232)), "dusk": ((92, 70, 138), (250, 166, 120)), "night": ((14, 18, 46), (44, 62, 106))}


class Spot:
    """Something in a room the player can walk up to."""

    def __init__(self, name, key, label, row, middle, stand, zone, ink, left=False):
        self.name, self.key, self.label, self.row, self.middle = name, key, label, row, middle
        # stand is where the hero's left edge goes; left turns the hero around.
        self.stand, self.zone, self.ink, self.left = stand, zone, ink, left


SPOTS = (
    Spot("door", "b", "Village", 8, 10, 13, (3, 25, 17, 54), (255, 170, 160), True),
    Spot("character", "c", "Character", 8, 28, 30, (20, 24, 35, 54), (186, 243, 219), True),
    Spot("inventory", "i", "Inventory", 8, 46, 47, (37, 34, 56, 54), (204, 192, 255), True),
    Spot("guide", "l", "Level guide", 8, 65, 53, (57, 18, 76, 54), (186, 220, 255)),
    Spot("experience", "e", "Gold press", 8, 85, 71, (78, 26, 92, 54), (255, 220, 140)),
    Spot("settings", "s", "Settings", 8, 101, 86, (94, 22, 108, 54), (255, 190, 140)),
    Spot("profiles", "p", "Profiles", 8, 117, 101, (111, 18, 125, 54), (160, 212, 246)),
    Spot("aquarium", "a", "Aquarium", 35, 112, 82, (98, 54, 125, 69), (140, 220, 236)),
)


def spot_named(name):
    return next(spot for spot in SPOTS if spot.name == name)


# ------------------------------------------------------------------ furniture

def boards(pixels, floor, first=(146, 98, 68), second=(134, 88, 62), seed=3):
    """A plank floor. The planks grow wider toward the viewer."""
    rng = random.Random(seed)
    y, plank = floor + 1, 0
    pixels.rows[floor] = [dim(second, .5)] * WIDTH
    while y < HEIGHT * 2:
        tall = 2 + plank // 2
        tone, joint = dim(first if plank % 2 else second, 1.02 - (y - floor) * .017), rng.randrange(8, 30)
        for x in range(WIDTH):
            end = (x + joint) % 34 == 0
            for line in range(y, min(HEIGHT * 2, y + tall)):
                shade = .66 if line == y + tall - 1 else .74 if end else 1.05 if line == y else 1
                pixels.rows[line][x] = dim(tone, shade * (1 if (x * 7 + line * 3 + plank) % 23 else .94))
        y, plank = y + tall, plank + 1


def _wall(pixels, period):
    first, second = WALLS[period]
    for y in range(FLOOR):
        for x in range(WIDTH):
            tone = first if x // 5 % 2 else second
            if (x % 10, y % 8) in ((2, 3), (1, 4), (3, 4), (2, 5), (7, 7)):
                tone = mix(tone, (226, 178, 140), .28)
            if y > 42:
                # Panels along the lower wall.
                tone = dim(WOOD, .82 if x % 9 in (0, 8) or y in (43, 52) else 1.04)
            pixels.rows[y][x] = dim(tone, .8 + .2 * y / FLOOR)
    pixels.rect(0, 42, WIDTH, 1, mix(WOOD, BRASS, .35))
    for x in (0, 30, 95, 123):
        pixels.rect(x, 0, 3, 13, dim(WOOD_DARK, .82))
        pixels.rect(x, 0, 1, 13, WOOD)
    pixels.rect(0, 12, WIDTH, 5, dim(WOOD_DARK, .82))
    pixels.rect(0, 12, WIDTH, 1, mix(WOOD, WHITE, .1))
    pixels.rect(0, 17, WIDTH, 1, dim(WOOD_DARK, .5))


def _door(pixels, period="day"):
    pixels.rect(3, 26, 15, 28, WOOD_DARK)
    pixels.rect(4, 27, 13, 27, (92, 148, 112))
    for x in (8, 12):
        pixels.rect(x, 27, 1, 27, (76, 126, 96))
    pixels.rect(7, 30, 7, 7, WOOD_DARK)
    pixels.rect(8, 31, 5, 5, mix(*SKIES[period], .5))
    pixels.rect(10, 31, 1, 5, WOOD_DARK)
    pixels.rect(8, 33, 5, 1, WOOD_DARK)
    pixels.dot(15, 42, BRASS)
    pixels.dot(15, 43, dim(BRASS, .7))
    pixels.rect(2, 54, 17, 2, (150, 74, 70))
    pixels.rect(2, 55, 17, 1, (118, 56, 58))


def _mirror(pixels):
    for y in range(25, 52):
        half = 7 if 29 <= y <= 48 else 7 - abs((29 if y < 29 else 48) - y)
        for dx in range(-half, half + 1):
            pixels.dot(28 + dx, y, BRASS if abs(dx) >= half - 0 or y in (25, 51) else (86, 122, 142))
    pixels.rect(23, 52, 11, 2, dim(BRASS, .7))
    pixels.dot(28, 24, (240, 206, 140))


def _window(pixels, period):
    top, low = SKIES[period]
    pixels.rect(38, 19, 17, 15, WOOD_DARK)
    for y in range(20, 33):
        for x in range(39, 54):
            tone = mix(top, low, round((y - 20) / 12 * 6) / 6)
            if y > 28 + 1.6 * math.sin(x * .5):
                tone = {"day": (112, 168, 104), "dusk": (96, 84, 96), "night": (26, 44, 62)}[period]
            pixels.rows[y][x] = tone
    pixels.rect(46, 20, 1, 13, WOOD)
    pixels.rect(39, 26, 15, 1, WOOD)
    pixels.rect(37, 34, 19, 1, WOOD)
    for x in (36, 37, 38, 54, 55, 56):
        # Curtains, gathered in the middle.
        for y in range(18, 35):
            pull = abs(y - 28) < 3 and x in (38, 54)
            if not pull:
                pixels.dot(x, y, dim((176, 74, 84), .82 if x % 2 else 1))
    pixels.rect(35, 18, 23, 1, BRASS)


def _chest(pixels):
    lid, body = (170, 108, 64), (140, 86, 54)
    # Gear that no longer fits sticks out of the back.
    for step in range(8):
        pixels.dot(49 + step * .5, 42 - step, (206, 216, 232))
        pixels.dot(50 + step * .5, 42 - step, (150, 162, 184))
    pixels.rect(41, 36, 4, 5, (150, 118, 214))
    pixels.rect(42, 34, 2, 2, (206, 186, 250))
    pixels.rect(41, 38, 1, 3, (206, 186, 250))
    for y, inset in ((41, 2), (42, 1), (43, 0), (44, 0), (45, 0)):
        pixels.rect(37 + inset, y, 19 - inset * 2, 1, mix(lid, WHITE, .16) if y == 41 else lid)
    pixels.rect(37, 46, 19, 1, dim(body, .45))
    pixels.rect(38, 47, 17, 7, body)
    for y in (49, 51):
        pixels.rect(38, y, 17, 1, dim(body, .84))
    for x in (39, 53):
        pixels.rect(x, 42, 1, 12, BRASS)
    pixels.rect(45, 45, 3, 4, BRASS)
    pixels.dot(46, 47, (60, 40, 40))
    pixels.rect(38, 53, 17, 1, dim(body, .6))


def _hearth(pixels):
    for y in range(17, 54):
        half = 7 if y < 33 else 10
        for dx in range(-half, half + 1):
            joint = y % 4 == 3 or (dx + y // 4 % 2 * 3) % 6 == 0
            pixels.dot(66 + dx, y, dim((132, 120, 130), .78 if joint else 1 - abs(dx) * .012))
    pixels.rect(54, 32, 25, 2, WOOD)
    pixels.rect(54, 33, 25, 1, WOOD_DARK)
    for y in range(40, 54):
        half = 6 if y > 42 else 3 + (y - 40)
        pixels.rect(66 - half, y, half * 2 + 1, 1, (26, 20, 28))
    pixels.rect(61, 52, 11, 1, (74, 48, 40))
    # Small things on the mantel: a candle, a ship and a plant.
    pixels.rect(56, 29, 1, 3, (244, 236, 214))
    for dx, dy, tone in ((0, 0, WOOD_DARK), (1, 0, WOOD), (2, 0, WOOD), (3, 0, WOOD_DARK), (1, -1, (240, 232, 214)), (2, -2, (240, 232, 214)), (2, -1, (222, 208, 186))):
        pixels.dot(74 + dx, 31 + dy, tone)


def _press(pixels):
    pixels.rect(79, 50, 13, 4, dim(IRON, .7))
    pixels.rect(80, 38, 2, 12, IRON)
    pixels.rect(89, 38, 2, 12, dim(IRON, .8))
    pixels.rect(79, 35, 13, 3, mix(IRON, WHITE, .15))
    pixels.rect(82, 47, 7, 3, dim(BRASS, .7))
    # A glass funnel feeds experience in from above.
    for y in range(26, 35):
        half = max(1, 5 - max(0, y - 29))
        pixels.dot(85 - half, y, (176, 208, 222))
        pixels.dot(85 + half, y, (150, 186, 206))
    pixels.rect(79, 25, 13, 1, BRASS)
    pixels.rect(86, 53, 5, 1, dim(BRASS, .5))


def _bench(pixels):
    pixels.rect(94, 22, 15, 16, dim(WOOD, .78))
    pixels.rect(94, 22, 15, 1, WOOD)
    # Tools on the board: hammer, saw, spanner and a brush.
    pixels.rect(96, 25, 3, 2, IRON)
    pixels.rect(97, 27, 1, 5, WOOD)
    pixels.rect(106, 25, 1, 6, IRON)
    pixels.dot(105, 25, IRON)
    pixels.dot(107, 25, IRON)
    pixels.rect(105, 31, 3, 1, IRON)
    pixels.rect(93, 43, 17, 2, WOOD)
    pixels.rect(93, 45, 17, 1, WOOD_DARK)
    for x in (94, 107):
        pixels.rect(x, 46, 2, 8, WOOD_DARK)
    pixels.rect(97, 47, 9, 4, dim(WOOD, .8))
    pixels.rect(100, 49, 3, 1, BRASS)
    pixels.rect(104, 41, 4, 2, (190, 92, 78))
    pixels.rect(95, 40, 2, 3, (92, 140, 176))


def _books(pixels, saves, active):
    pixels.rect(111, 19, 15, 35, WOOD_DARK)
    pixels.rect(110, 18, 16, 1, WOOD)
    rng = random.Random(8)
    colors = ((176, 82, 78), (82, 126, 168), (108, 150, 96), (196, 152, 84), (134, 102, 160), (206, 186, 158))
    for shelf in range(5):
        y = 19 + shelf * 7
        pixels.rect(112, y, 13, 6, (50, 34, 36))
        x = 112
        filled = shelf < len(saves) and saves[shelf]
        while x < 124:
            wide, tall = rng.choice((1, 1, 2)), rng.randrange(3, 6)
            if filled or rng.random() < .22:
                tone = rng.choice(colors)
                pixels.rect(x, y + 6 - tall, min(wide, 125 - x), tall, tone if shelf == active else dim(tone, .8))
                pixels.rect(x, y + 7 - tall, min(wide, 125 - x), 1, mix(tone, BRASS, .5))
            x += wide
        pixels.rect(111, y + 6, 15, 1, WOOD)


@lru_cache(maxsize=6)
def _room(period, saves, active):
    pixels = Pixels(WIDTH, HEIGHT * 2)
    _wall(pixels, period)
    boards(pixels, FLOOR)
    _window(pixels, period)
    sky = [row[39:54] for row in pixels.rows[20:33]]
    _door(pixels, period)
    for part in (_mirror, _chest, _hearth, _press, _bench):
        part(pixels)
    _books(pixels, saves, active)
    # A round rug before the fire.
    for y in range(58, 69):
        half = round(27 * math.sqrt(max(0, 1 - ((y - 63) / 6) ** 2)))
        for dx in range(-half, half + 1):
            edge = abs(dx) > half - 3
            pixels.dot(66 + dx, y, (196, 150, 98) if edge else (138, 60, 66) if (dx + y) % 6 else (164, 84, 80))
    amount = LIGHT[period]
    pixels.rows = [[tuple(min(255, round(value * part)) for value, part in zip(color, amount)) for color in row] for row in pixels.rows]
    for y, row in enumerate(sky):
        pixels.rows[20 + y][39:54] = row
    if period != "night":
        # Daylight falls through the window onto the floor.
        glow = (255, 240, 200) if period == "day" else (255, 176, 128)
        for y in range(35, 70):
            for x in range(round(41 + (y - 35) * .35), round(53 + (y - 35) * .6)):
                pixels.dot(x, y, glow, .1 if y < FLOOR else .16)
    return pixels


@lru_cache(maxsize=24)
def _warm(period, saves, active, flicker):
    """The room with firelight on it. flicker has a few steps."""
    pixels = _room(period, saves, active).copy()
    power = {"day": .2, "dusk": .34, "night": .5}[period] * (.9 + .035 * flicker)
    for y in range(17, HEIGHT * 2):
        for x in range(18, 116):
            away = math.hypot((x - 66) / 1.25, y - 48)
            if away < 38:
                strength = round((1 - away / 38) ** 1.6 * 10) / 10 * power
                if strength > .02:
                    pixels.rows[y][x] = mix(pixels.rows[y][x], FIRE, strength * .55)
    if period != "day":
        for x, y in ((19, 21), (110, 21)):
            pixels.disc(x, y, 11, LAMP, .34, soft=True)
    return pixels


def _spark_gear(pixels, x, y, size, turn, color):
    """A turning cog."""
    pixels.disc(x, y, size, color)
    for tooth in range(6):
        angle = turn + tooth * math.tau / 6
        pixels.dot(x + math.cos(angle) * (size + 1), y + math.sin(angle) * (size + 1), color)
        pixels.dot(x + math.cos(angle) * size, y + math.sin(angle) * size, color)
    pixels.dot(x, y, dim(color, .4))


def flipped_hero(pixels, x, feet, stops, left, **look):
    """The large hero, facing either way."""
    if not left:
        art.draw_hero(pixels, x, feet, stops, **look)
        return
    layer = Pixels(30, HEIGHT * 2)
    art.draw_hero(layer, 10, feet, stops, **look)
    for y, row in enumerate(layer.rows):
        for index, color in enumerate(row):
            if color is not None:
                pixels.dot(round(x) + 20 - index, y, color)


@lru_cache(maxsize=16)
def _outline(name):
    """The pixels of one piece of furniture."""
    plain = Pixels(WIDTH, HEIGHT * 2)
    draw = {"door": _door, "character": _mirror, "inventory": _chest, "guide": _hearth, "experience": _press, "settings": _bench, "aquarium": lambda pixels: None,
            "profiles": lambda pixels: _books(pixels, (), 0)}[name]
    draw(plain)
    return frozenset((x, y) for y, row in enumerate(plain.rows) for x, color in enumerate(row) if color is not None and y < FLOOR)


def _life(pixels, look, clock, period):
    """Everything that moves: fire, stars, mirror, press and cogs."""
    stops, chosen = look["stops"], look["chosen"]
    art.draw_fire(pixels, 66, 51, clock, .78)
    for index in range(5):
        lift = (clock * .5 + index * .2) % 1
        pixels.dot(66 + math.sin(clock * 2 + index * 2.1) * 4, 46 - lift * 7, (255, 220, 130), (1 - lift) * .8)
    flame = .8 + .2 * math.sin(clock * 9)
    pixels.disc(56, 27, 4, LAMP, .3 * flame, soft=True)
    pixels.dot(56, 28, (255, 232, 150))
    pixels.dot(56, 27 if flame > .85 else 28, FIRE)
    if period == "night":
        for index in range(9):
            x, y = 39 + index * 7 % 15, 20 + index * 5 % 8
            if x != 46 and y != 26:
                pixels.dot(x, y, WHITE, .25 + .6 * abs(math.sin(clock * .8 + index * 1.7)))
    elif period == "day":
        x = 38 + clock * .7 % 20
        for dx in range(4):
            if 39 <= x + dx < 53.5 and round(x + dx) != 46:
                pixels.dot(x + dx, 22, WHITE, .8)
    for x, y in ((19, 20), (110, 20)):
        # Lanterns hang from the beam.
        pixels.rect(x, 18, 1, 2, IRON)
        pixels.rect(x - 1, 20, 3, 3, mix(LAMP, WHITE, .3) if period != "day" else (206, 190, 150))
        pixels.rect(x - 1, 23, 3, 1, IRON)
    # The mirror shows the hero's face; the glass catches a slow shine.
    top, low = stops[0], stops[-1]
    for dy, line in enumerate(("..oooooo..", ".okkkkkko.", "okkkkkkkko", "okkwkkwkko", "okkwkkwkko", ".okkkkkko.", "..oooooo..", "....oo....", "..oooooo..", ".oooooooo.")):
        for dx, mark in enumerate(line):
            if mark != ".":
                tone = {"k": (24, 28, 38), "w": (24, 28, 38) if clock % 4.3 > 4.16 else (240, 246, 255)}.get(mark) or mix(top, low, dy / 9)
                pixels.dot(23 + dx, 33 + dy, mix(tone, (86, 122, 142), .25))
    shine = clock * 9 % 60
    for y in range(29, 49):
        x = 22 + shine - (y - 29) * .5
        if 22 <= x <= 34:
            pixels.dot(x, y, WHITE, .3)
    # Experience swirls in the funnel and drips into the press.
    level = clamp(look.get("excess", 0))
    for y in range(27, 35):
        half = max(1, 5 - max(0, y - 29)) - 1
        if (34 - y) / 7 <= level + .02 and level:
            for dx in range(-half, half + 1):
                pixels.dot(85 + dx, y, mix((120, 214, 170), (186, 250, 220), .5 + .5 * math.sin(clock * 3 + dx + y)), .9)
    since = look.get("pressed", 9.0)
    stamp = 38 + round(8 * (ease_out(span(since, 0, .12)) if since < .12 else 1 - ease_out(span(since, .25, .8))) if since < .8 else math.sin(clock * 1.3) * .6 + .6)
    pixels.rect(84, 38, 3, stamp - 38, IRON)
    pixels.rect(82, stamp, 7, 2, mix(IRON, WHITE, .3))
    if .1 < since < 1.2:
        for index in range(16):
            angle, t = index * 2.4, since - .1
            pixels.dot(85.5 + math.cos(angle) * 16 * t, 46 - (10 + index % 5 * 4) * t + 34 * t * t, (255, 216, 110), 1 - span(t, .7, 1.1))
    turn = clock * (1.4 if chosen == "settings" else .35)
    _spark_gear(pixels, 102, 30, 3, turn, BRASS)
    _spark_gear(pixels, 98, 35, 1.6, -turn * 1.8, IRON)


def home_canvas(look, clock, period, clock_text="", *, appear=1.0):
    """look holds stops, hero (x), left, walking, chosen, facts, story, saves, active and more."""
    pixels = _warm(period, look["saves"], look["active"], round(2 + 2 * math.sin(clock * 5) * math.sin(clock * 2.3))).copy()
    _life(pixels, look, clock, period)
    if look["chosen"]:
        glow = .15 + .05 * math.sin(clock * 3.2)
        for x, y in _outline(look["chosen"]):
            pixels.dot(x, y, (255, 240, 206), glow)
    pose = "stride" if look["walking"] and int(clock * 8) % 2 else "stand"
    pixels.rect(round(look["hero"]), 59, 12, 1, (10, 8, 14), .35)
    flipped_hero(pixels, look["hero"], 59, look["stops"], look["left"], pose=pose, clock=clock, hand=(11, 14))
    fish_art.small_tank(pixels, 100, 54, clock, look.get("fish", ()), look["chosen"] == "aquarium")
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Your house", GOLD, clock=clock, right=124)
    for spot in SPOTS:
        here = spot.name == look["chosen"]
        label = look["labels"].get(spot.name, spot.label)
        size = text_width(label) + 4
        col = max(2, min(WIDTH - size, spot.middle + 1 - size // 2))
        lay(canvas, spot.row, col, [(f"[{look['keys'].get(spot.name, spot.key).upper()}] ", mix(spot.ink, WHITE, .5 if here else 0), True),
                                    (label, WHITE if here else spot.ink, here)])
    if clock_text:
        lay(canvas, 12, 67 - text_width(clock_text) // 2, [(clock_text, mix(BRASS, WHITE, .55), True)])
    _words(canvas, look, clock)
    return canvas


def _words(canvas, look, clock):
    lay(canvas, 31, 64 - text_width(look["story"]) // 2, [(look["story"], INK, True)])
    parts = []
    for index, (icon, label, value, ink) in enumerate(look["facts"]):
        parts += ([("     ", EDGE)] if index else []) + [(f"{icon} {label} ", ink), (value, WHITE, True)]
    lay(canvas, 33, 64 - sum(text_width(part[0]) for part in parts) // 2, parts)
    progress = look["progress"]
    if progress is None:
        text = "XP full. No more levels. Plenty more battles."
        lay(canvas, 34, 64 - text_width(text) // 2, [(text, MUTED)])
    else:
        share, words = progress
        size, col = 40, 64 - (40 + 2 + text_width(words)) // 2
        tone = look["stops"][0]
        for index in range(size):
            lit = index / size < share
            under = canvas.rows[33][col - 1 + index][2] or (40, 30, 30)
            shine = .35 * max(0, 1 - abs(index - clock * 26 % 90) / 4) if lit else 0
            canvas.put(34, col + index, "━", mix(mix(look["stops"][-1], tone, index / size), WHITE, shine) if lit else mix(under, WHITE, .2), lit)
        lay(canvas, 34, col + size + 2, [(words, INK)])
    entries = (("← →", "walk"), ("Enter", "open"), (look["back"], "back to the village"))
    hint(canvas, 36, 1, WIDTH, entries, ink=GOLD)


def home_target(event, labels):
    """The spot under a zero-based mouse position."""
    x, y = event.get("x", -1), event.get("y", -1)
    for spot in SPOTS:
        size = text_width(labels.get(spot.name, spot.label)) + 4
        col = max(2, min(WIDTH - size, spot.middle + 1 - size // 2))
        if y == spot.row - 1 and col - 2 <= x < col + size:
            return spot.name
    for spot in SPOTS:
        left, top, right, bottom = spot.zone
        if left <= x <= right and top <= y * 2 + 1 <= bottom:
            return spot.name
    return None
