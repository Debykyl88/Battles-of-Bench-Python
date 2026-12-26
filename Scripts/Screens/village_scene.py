"""Newfair, the village the player comes home to, by day, dusk and night."""
from functools import lru_cache
import math
import random

from Scripts.Screens.lookout_scene import draw_mark
from Scripts.Screens.canvas import (
    HEIGHT, INK, WIDTH, Canvas, Pixels, caption, clamp, ease_both, ease_in, ease_out, mix, span,
)

WHITE, FIRE, LAMP = (255, 255, 255), (255, 150, 66), (255, 214, 130)
HORIZON, WALL = 37, 55
SKIES = {
    "day": ((86, 152, 206), (206, 230, 224)),
    "dusk": ((66, 54, 116), (248, 158, 116)),
    "night": ((9, 13, 36), (38, 58, 100)),
}
# How the light of the hour colors everything that does not glow by itself.
LIGHT = {"day": (1, 1, 1), "dusk": (.98, .77, .8), "night": (.34, .42, .66)}
# key: (label row, label column, label, color, where the hero waits)
PLACES = {
    "2": (12, 18, "[2] → Blacksmith", (168, 211, 232), (34, 51)),
    "1": (9, 55, "[1] → Your House", (255, 218, 146), (62, 48)),
    "3": (11, 108, "[3] → Viewpoint", (214, 181, 236), (99, 51)),
    "n": (28, 30, "[N] → Notices", (244, 226, 180), (50, 62)),
    "f": (22, 113, "[F] → Pond", (150, 216, 236), (105, 52)),
    "b": (33, 58, "[B] → Battle", (255, 155, 153), (62, 63)),
}
ORDER = ("2", "n", "1", "3", "f")
# Since the end of the story. Nothing happens there, which is the point.
BENCH = (29, 59, "[S] → The Bench", (214, 176, 128), (52, 54))
SEAT = (52, 51)
START, LANE = (62, 55), 51


class _At:
    """Draws on pixels with everything moved by a fixed amount."""

    def __init__(self, pixels, dx, dy=0):
        self.pixels, self.dx, self.dy = pixels, dx, dy

    def dot(self, x, y, *rest):
        self.pixels.dot(x + self.dx, y + self.dy, *rest)

    def rect(self, x, y, *rest):
        self.pixels.rect(x + self.dx, y + self.dy, *rest)

    def line(self, x1, y1, x2, y2, *rest, **more):
        self.pixels.line(x1 + self.dx, y1 + self.dy, x2 + self.dx, y2 + self.dy, *rest, **more)


def places(bench=False):
    return {**PLACES, "s": BENCH} if bench else PLACES


def order(bench=False):
    return ("2", "n", "s", "1", "3", "f") if bench else ORDER


# ---------------------------------------------------------------- small hero

BODY = (".oooo..", "okkkko.", "okwkwo.", "okkkko.", ".oooo..", "coooo..", "cooooh.", "co.oo..", ".o..o..")
STEP = (".oooo..", "okkkko.", "okwkwo.", "okkkko.", ".oooo..", "coooo..", "coooh..", "c.oo...", "..oo...")


def small_hero(pixels, x, feet, stops, *, walking=False, left=False, clock=0.0, light=(1, 1, 1), sleep=False):
    """The player, small enough to live in a village. feet is the last row."""
    art = STEP if walking and int(clock * 7) % 2 else BODY
    blink = clock % 4.1 < .12 or sleep
    top = round(feet) - len(art) + 1
    for dy, line in enumerate(art):
        for dx, char in enumerate(line):
            if char == ".":
                continue
            color = {"k": (18, 20, 28), "w": (18, 20, 28) if blink else (246, 248, 255), "c": (178, 54, 66), "h": (244, 206, 176)}.get(char)
            color = color or mix(stops[0], stops[-1], dy / (len(art) - 1))
            if char != "w":
                color = tuple(round(value * amount) for value, amount in zip(color, light))
            pixels.dot(round(x) + (len(line) - 1 - dx if left else dx), top + dy, color)


# ------------------------------------------------------------------- village

@lru_cache(maxsize=3)
def _ground(period):
    """Everything that never moves."""
    pixels = Pixels(WIDTH, HEIGHT * 2)
    rng = random.Random(12)
    light = LIGHT[period]
    # Mountains and wooded hills behind the village.
    for color, base, swing, pace, phase in (((150, 172, 190), 27, 9, .045, .6), ((122, 158, 150), 32, 6, .07, 2.6), ((96, 142, 100), 37, 4, .1, 1.1)):
        for x in range(WIDTH):
            crest = round(base - swing * (math.sin(x * pace + phase) + .4 * math.sin(x * pace * 2.7 + phase)) * .6)
            pixels.rect(x, crest, 1, HEIGHT * 2 - crest, color)
    for x in range(-2, WIDTH, 4):
        tall = rng.randrange(5, 10)
        for step in range(tall):
            reach = 1 + step * .32
            for dx in range(round(-reach), round(reach) + 1):
                pixels.dot(x + dx, HORIZON + 1 - tall + step, (70, 118, 84) if dx <= 0 else (60, 104, 78))
    grass = (120, 168, 88)
    for y in range(HORIZON + 1, HEIGHT * 2):
        for x in range(WIDTH):
            pixels.rows[y][x] = grass if (y - HORIZON) % 7 or (x + y * 3) % 11 > 6 else (110, 158, 82)
    for _ in range(90):
        pixels.dot(rng.randrange(WIDTH), rng.randrange(HORIZON + 3, WALL), rng.choice(((142, 186, 100), (100, 146, 78), (134, 178, 96))))
    _path(pixels, rng)
    _smith(pixels)
    _house(pixels)
    _tower(pixels)
    for x, y, size in ((-1, 47, 5), (112, 45, 4), (123, 48, 5)):
        pixels.rect(x, y - 2, 2, 5, (112, 80, 58))
        pixels.disc(x + .5, y - 5, size, (74, 130, 72))
        pixels.disc(x - .5, y - 6.5, size * .62, (104, 160, 86))
    # A pond and some flower beds on the green.
    _pond(pixels)
    for x, y, color in ((52, 49, (238, 150, 178)), (54, 50, (250, 214, 120)), (74, 49, (206, 170, 240)), (76, 50, (238, 150, 178)), (72, 51, (250, 240, 226)),
                        (28, 52, (250, 214, 120)), (31, 53, (238, 150, 178)), (95, 53, (206, 170, 240)), (12, 53, (250, 240, 226))):
        pixels.dot(x, y, color)
        pixels.dot(x, y + 1, (84, 138, 70))
    _town_wall(pixels, rng)
    _board(pixels)
    if light != (1, 1, 1):
        for row in pixels.rows:
            for x, color in enumerate(row):
                if color is not None:
                    row[x] = tuple(round(value * amount) for value, amount in zip(color, light))
    sky = [mix(*SKIES[period], (round(clamp(y / HORIZON) * 12) / 12) ** 1.25) for y in range(HORIZON + 2)]
    for y, color in enumerate(sky):
        row = pixels.rows[y]
        for x in range(WIDTH):
            if row[x] is None:
                row[x] = color
    return pixels


def _path(pixels, rng):
    for y in range(46, HEIGHT * 2):
        depth = (y - 46) / (HEIGHT * 2 - 46)
        half = 3.5 + 17 * depth ** 1.25
        middle = 65 + 1.6 * math.sin(y * .22) * (1 - depth)
        for x in range(round(middle - half), round(middle + half) + 1):
            edge = abs(x - middle) > half - 1.2
            pixels.dot(x, y, (182, 152, 108) if edge else (214, 186, 138) if (x * 7 + y * 13) % 17 else (194, 166, 120))
    for x in range(24, 106):
        for y in range(48, 51):
            if pixels.rows[y][x][0] < 170:
                pixels.dot(x, y, (204, 176, 130) if y < 50 else (182, 152, 108))


def _house(pixels):
    wall, beam = (240, 222, 188), (132, 92, 68)
    pixels.rect(50, 33, 30, 13, wall)
    for x in (50, 58, 71, 79):
        pixels.rect(x, 33, 1, 13, beam)
    pixels.rect(50, 39, 30, 1, beam)
    pixels.rect(49, 46, 32, 1, (150, 144, 150))
    for step in range(12):
        # Warm shingles, laid in rows.
        reach = 11 + step * .62 * 1.0
        tone = (214, 112, 76) if step % 3 else (188, 92, 66)
        for x in range(round(64.5 - reach), round(64.5 + reach) + 1):
            pixels.dot(x, 21 + step, tone if (x + step // 3 * 2) % 5 else (198, 100, 70))
    pixels.rect(46, 33, 38, 1, (150, 72, 56))
    pixels.rect(72, 16, 5, 8, (168, 130, 118))
    pixels.rect(71, 15, 7, 1, (196, 158, 144))
    # A round window under the gable, two below and a green door.
    for x in (52, 73):
        pixels.rect(x, 34, 5, 5, beam)
        pixels.rect(x + 1, 35, 3, 3, (156, 206, 226))
        pixels.rect(x, 40, 5, 1, (170, 112, 76))
        for dx in range(5):
            pixels.dot(x + dx, 39, ((238, 120, 130), (120, 176, 92), (250, 214, 120), (120, 176, 92), (238, 150, 178))[dx])
    pixels.rect(62, 35, 6, 11, beam)
    pixels.rect(63, 36, 4, 10, (92, 148, 112))
    pixels.rect(64, 37, 2, 2, (190, 226, 210))
    pixels.dot(66, 41, (250, 214, 120))
    pixels.rect(61, 46, 8, 1, (190, 184, 188))


def _smith(pixels):
    pixels = _At(pixels, -7)
    stone, dark = (178, 172, 170), (146, 140, 142)
    pixels.rect(18, 36, 28, 13, stone)
    for y in range(36, 49):
        for x in range(18, 46):
            if (x + y // 3 * 4) % 8 == 0 or y % 3 == 0:
                pixels.dot(x, y, dark, .55)
    for step in range(9):
        left = 20 - step * .55
        for x in range(round(left), round(43 + step * .55) + 1):
            pixels.dot(x, 27 + step, (104, 138, 158) if (x + step // 2 * 3) % 6 else (86, 118, 140))
    pixels.rect(15, 36, 33, 1, (70, 96, 116))
    pixels.rect(39, 20, 5, 10, (150, 140, 142))
    pixels.rect(38, 19, 7, 1, (182, 172, 172))
    # The open forge.
    pixels.rect(22, 39, 11, 10, (52, 40, 44))
    for x, y in ((22, 39), (32, 39)):
        pixels.dot(x, y, stone)
    pixels.rect(36, 40, 6, 9, (118, 82, 60))
    pixels.rect(37, 41, 4, 8, (142, 100, 72))
    pixels.dot(40, 45, (250, 214, 120))
    # An anvil on its stump, and a shield for a sign.
    pixels.rect(10, 45, 7, 2, (108, 116, 132))
    pixels.rect(12, 47, 3, 1, (84, 92, 108))
    pixels.rect(11, 48, 5, 3, (128, 90, 62))
    pixels.rect(46, 38, 5, 1, (100, 76, 60))
    pixels.rect(48, 40, 4, 3, (206, 214, 226))
    pixels.rect(49, 43, 2, 1, (206, 214, 226))
    pixels.rect(49, 40, 1, 3, (208, 92, 86))


def _tower(pixels):
    pixels = _At(pixels, 14)
    stone, dark = (216, 206, 204), (182, 170, 176)
    pixels.rect(82, 30, 11, 19, stone)
    for y in range(30, 49):
        for x in range(82, 93):
            if y % 4 == 0 or (x + y // 4 * 3) % 6 == 0:
                pixels.dot(x, y, dark, .5)
    pixels.rect(91, 30, 2, 19, dark, .5)
    # The lookout platform under a lavender roof.
    pixels.rect(80, 28, 15, 3, (150, 112, 92))
    pixels.rect(80, 28, 15, 1, (184, 142, 112))
    for x in (81, 87, 93):
        pixels.rect(x, 23, 1, 5, (132, 96, 78))
    for step in range(6):
        reach = 1 + step * 1.35
        for x in range(round(87 - reach), round(87 + reach) + 1):
            pixels.dot(x, 17 + step, (176, 140, 206) if (x + step) % 4 else (156, 120, 188))
    pixels.rect(87, 13, 1, 4, (150, 144, 160))
    # A brass spyglass points out over the hills.
    pixels.line(89, 27, 95, 24, (230, 184, 100), thick=2)
    pixels.rect(86, 34, 3, 4, (92, 82, 104))
    pixels.rect(85, 42, 5, 7, (120, 84, 64))
    pixels.rect(86, 43, 3, 6, (146, 104, 78))
    pixels.dot(88, 46, (250, 214, 120))


def _pond(pixels):
    for y in range(47, 54):
        half = 9 * math.sqrt(max(0, 1 - ((y - 50) / 3.6) ** 2))
        for x in range(round(117 - half), round(117 + half) + 1):
            pixels.dot(x, y, (200, 178, 130) if abs(x - 117) > half - 1 else mix((132, 200, 220), (70, 142, 186), (y - 47) / 6))
    pixels.rect(110, 49, 7, 1, (176, 124, 80))
    pixels.rect(110, 50, 7, 1, (120, 82, 58))
    pixels.rect(115, 51, 1, 2, (96, 66, 50))
    for x, tall in ((123, 6), (125, 5)):
        pixels.rect(x, 52 - tall, 1, tall, (74, 124, 74))
        pixels.rect(x, 51 - tall, 1, 2, (134, 88, 60))


def _board(pixels):
    """Three notices on the left gate pillar."""
    pixels.rect(38, 57, 13, 10, (112, 76, 54))
    pixels.rect(39, 58, 11, 8, (168, 122, 80))
    for x, y, tone in ((40, 59, (250, 242, 222)), (44, 60, (236, 226, 196)), (47, 59, (250, 236, 206))):
        pixels.rect(x, y, 3 if x < 47 else 2, 5, tone)
        pixels.dot(x + 1, y, (208, 82, 72))
        pixels.rect(x, y + 2, 2, 1, (150, 132, 120))


def _bench(pixels, light=(1, 1, 1)):
    tone = lambda color: tuple(round(value * amount) for value, amount in zip(color, light))
    wood, bright, dark = tone((168, 116, 72)), tone((206, 154, 100)), tone((108, 72, 50))
    for x in (50, 60):
        pixels.rect(x, 45, 1, 9, dark)
    pixels.rect(49, 45, 13, 1, bright)
    pixels.rect(49, 47, 13, 1, wood)
    pixels.rect(49, 50, 13, 1, bright)
    pixels.rect(49, 51, 13, 1, wood)


def _town_wall(pixels, rng):
    stone, mortar, cap = (150, 148, 160), (114, 112, 126), (182, 180, 190)
    for first, last in ((0, 41), (89, WIDTH - 1)):
        for y in range(WALL + 2, HEIGHT * 2):
            course = (y - WALL - 2) // 4
            for x in range(first, last + 1):
                seam = (y - WALL - 2) % 4 == 3 or (x + course % 2 * 5) % 10 == 0
                pixels.dot(x, y, mortar if seam else mix(stone, (132, 132, 148), ((x + course * 5) // 10 * 7 + course * 3) % 5 / 5))
        for x in range(first, last + 1):
            if x // 4 % 2 == 0:
                pixels.rect(x, WALL - 1, 1, 3, stone)
                pixels.dot(x, WALL - 1, cap)
            pixels.dot(x, WALL + 2, cap)
        for _ in range(16):
            x, y = rng.randrange(first, last), rng.randrange(WALL + 5, HEIGHT * 2)
            pixels.rect(x, y, rng.randrange(1, 4), 1, (104, 142, 88), .7)
    for left in (40, 82):
        # Gate pillars.
        pixels.rect(left, WALL - 6, 9, HEIGHT * 2 - WALL + 6, (166, 162, 174))
        pixels.rect(left + 7, WALL - 6, 2, HEIGHT * 2 - WALL + 6, (138, 134, 148))
        for y in range(WALL - 3, HEIGHT * 2, 5):
            pixels.rect(left, y, 9, 1, (130, 126, 140))
        pixels.rect(left - 1, WALL - 8, 11, 2, cap)
        pixels.rect(left + 3, WALL - 10, 3, 2, (150, 146, 158))


LAMPS = ((54, 36), (75, 36), (65, 38), (101, 36))


def village_canvas(clock, period, *, chosen=None, hero=START, walking=False, left=False, stops=((226, 230, 238),), title=None, tip="", notice="", lively=True, light=1.0, mark=False, jobs=False, bench=False, sitting=False, labels=True):
    pixels = Pixels(WIDTH, HEIGHT * 2, source=_ground(period))
    ground = _ground(period).rows
    amount = LIGHT[period]
    lit = lambda color: tuple(round(value * part) for value, part in zip(color, amount))
    dark = {"day": 0, "dusk": .55, "night": 1}[period]
    if lively:
        _sky_life(pixels, ground, clock, period)
    # The flag on the tower and the smoke from both chimneys.
    for step in range(9):
        wave = math.sin(clock * 5 - step * .8) * min(1, step / 3)
        for dy in range(3 - step // 4):
            pixels.dot(102 + step, 13 + dy + wave * .6, lit((230, 104, 112) if dy < 2 else (200, 78, 92)))
    for index in range(6):
        for x, y, tone, phase in ((74, 14, (236, 232, 236), 0), (34, 18, (190, 184, 194), .4)):
            life = (clock * .16 + index / 6 + phase) % 1
            pixels.disc(x + life * 7 + math.sin(life * 7 + index) * 1.2, y - life * 13, 1 + life * 2, mix(lit(tone), SKIES[period][0], life * .5), (1 - life) * .55)
    # The smith is always at work.
    beat = clock % 1.5
    glow = .75 + .15 * math.sin(clock * 7) + (.25 if beat < .15 else 0)
    pixels.disc(20.5, 46, 8, FIRE, .36 * glow + .14 * dark, soft=True)
    for index in range(7):
        lift = (clock * 2.1 + index * .37) % 1
        pixels.rect(17 + index, 48 - round(3.5 * (1 - abs(index - 3) / 5) * (1 - lift * .5)), 1, 4 - round(lift * 2), mix((255, 232, 140), FIRE, lift))
    if beat < .5 and lively:
        for index in range(6):
            t = beat * 2
            pixels.dot(6 + math.cos(index * 1.9) * 7 * t, 44 - abs(math.sin(index * 1.9)) * 6 * t + 7 * t * t, (255, 226, 140), 1 - t)
    if dark:
        for index, (x, y) in enumerate(LAMPS):
            pixels.disc(x, y, 6, LAMP, (.32 + .03 * math.sin(clock * 3 + index)) * dark, soft=True)
        for x, y, wide, tall in ((53, 35, 3, 3), (74, 35, 3, 3), (64, 37, 2, 2), (100, 34, 3, 4)):
            pixels.rect(x, y, wide, tall, mix(LAMP, WHITE, .2), .5 + .5 * dark)
        pixels.disc(100, 26, 6, LAMP, .4 * dark, soft=True)
        pixels.rect(99, 25, 1, 2, WHITE)
    for index, x in enumerate((44, 86)):
        # Torches burn on the gate day and night.
        sway = math.sin(clock * 8 + index * 2)
        pixels.disc(x, WALL - 12, 5 + 4 * dark, FIRE, .3 + .16 * dark + .04 * sway, soft=True)
        for step in range(4):
            pixels.dot(x + sway * step * .22, WALL - 11 - step, mix((255, 240, 170), FIRE, step / 3))
        pixels.dot(x - 1, WALL - 11, FIRE)
        pixels.dot(x + 1, WALL - 11, FIRE)
    if lively and period == "night":
        for index in range(12):
            x = 8 + index * 31 % 112 + math.sin(clock * .7 + index * 2) * 4
            y = 45 + index * 5 % 11 + math.sin(clock * .9 + index) * 2
            pulse = clamp(math.sin(clock * 1.6 + index * 1.7))
            pixels.dot(x, y, (214, 255, 150), pulse)
    if bench:
        _bench(pixels, tuple(max(part, .5) for part in amount))
    if chosen in places(bench):
        _spotlight(pixels, chosen, clock)
    if mark:
        # The smith has something to say.
        draw_mark(pixels, 13, 20, clock)
    if jobs:
        draw_mark(pixels, 34, 57, clock)
    near = tuple(max(part, .62) for part in amount)
    if not sitting:
        pixels.rect(round(hero[0]) + 1, round(hero[1]) + 1, 5, 1, (30, 40, 40), .3)
    # On the lane the hero walks behind the gate pillars.
    hidden = [(x, y, pixels.rows[y][x]) for left_side in (39, 81) for x in range(left_side, left_side + 11) for y in range(WALL - 8, WALL)] if hero[1] < 53 else ()
    small_hero(pixels, *hero, stops, walking=walking, left=left, clock=clock, light=near)
    for x, y, color in hidden:
        pixels.rows[y][x] = color
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    if title is not None:
        lay_title(canvas, title, pixels)
    if tip:
        caption(canvas, 7, [(tip, INK)])
    for name, (row, col, label, ink, _) in (places(bench) if labels else {}).items():
        bright = name == chosen
        pulse = .5 + .5 * math.sin(clock * 3) if name == "b" else 0
        caption(canvas, row, [(label, WHITE if bright else mix(ink, WHITE, .35 * pulse), True)], col, col + len(label) - 1)
    if notice:
        caption(canvas, 35, [(notice, INK)])
    return canvas if light >= 1 else canvas.fade(ease_both(clamp(light)), (12, 12, 17))


def _sky_life(pixels, ground, clock, period):
    """Clouds, birds, sun and stars, all kept behind the hills."""
    sky = _sky(period)
    top, low = SKIES[period]
    layer = Pixels(WIDTH, HORIZON + 2)
    if period == "day":
        for size, alpha in ((7, .25), (5, .5), (3.6, 1)):
            layer.disc(112, 9, size, mix(top, (255, 244, 200), alpha))
    elif period == "dusk":
        for size, alpha in ((9, .25), (7, .5), (5, 1)):
            layer.disc(110, 24, size, mix(low, (255, 214, 140), alpha))
    else:
        for index in range(64):
            x, y = index * 47 % WIDTH, index * index * 5 % 34
            layer.dot(x, y, mix(top, (232, 238, 255), .35 + .5 * abs(math.sin(clock * .9 + index * 1.9))))
        layer.disc(112, 10, 4.6, (226, 232, 246))
        layer.disc(114, 8.8, 4, mix(top, low, .1))
    cloud = {"day": (246, 250, 252), "dusk": (238, 168, 156), "night": (44, 56, 92)}[period]
    for index in range(4):
        x = (index * 43 + clock * (.8 + index * .25)) % 165 - 20
        y = (19, 14, 23, 17)[index]
        for dx, size in ((0, 1.6), (3, 2.4), (8, 2), (12, 1.3)):
            layer.disc(x + dx, y - (size > 2), size, cloud)
    if period != "night":
        for index in range(3):
            x = (clock * 6 + index * 5 + index % 2) % 230 - 40
            y = 25 + index % 2 * 2 + math.sin(clock + index)
            flap = int(clock * 5 + index) % 2
            for dx, dy in ((-2, -flap), (-1, 0), (0, 1 - flap), (1, 0), (2, -flap)):
                layer.dot(x + dx, y + dy, (62, 70, 92))
    for y, row in enumerate(layer.rows):
        for x, color in enumerate(row):
            if color is not None and sky[y][x]:
                pixels.rows[y][x] = color


@lru_cache(maxsize=3)
def _sky(period):
    """Which upper pixels are open sky."""
    return [[color == mix(*SKIES[period], (round(clamp(y / HORIZON) * 12) / 12) ** 1.25) for color in row]
            for y, row in enumerate(_ground(period).rows[:HORIZON + 2])]


def _spotlight(pixels, name, clock):
    """The chosen building catches a little more light."""
    zones = {"1": (46, 15, 84, 46), "2": (3, 19, 44, 51), "3": (93, 13, 110, 48), "b": (49, 60, 81, 71), "s": (48, 44, 62, 54), "n": (38, 57, 51, 67), "f": (107, 44, 126, 54)}
    left, top, right, bottom = zones[name]
    sky = _sky_any(pixels, name)
    strength = .13 + .05 * math.sin(clock * 3)
    for y in range(top, bottom + 1):
        for x in range(left, right + 1):
            if not sky(x, y):
                pixels.dot(x, y, (255, 244, 214), strength)


def _sky_any(pixels, name):
    if name == "b":
        return lambda x, y: False
    return lambda x, y: (x, y) not in _outline(name)


@lru_cache(maxsize=7)
def _outline(name):
    """The pixels that belong to one building."""
    plain = Pixels(WIDTH, HEIGHT * 2)
    {"1": _house, "2": _smith, "3": _tower, "s": _bench, "n": _board, "f": _pond}[name](plain)
    return frozenset((x, y) for y, row in enumerate(plain.rows) for x, color in enumerate(row) if color is not None)


def lay_title(canvas, title, pixels):
    """Put the title art over a scene, with the scene showing through its gaps."""
    for row, cells in enumerate(title.rows[:8]):
        for index, (glyph, ink, back, bold) in enumerate(cells):
            if back is None and glyph.strip():
                back = pixels.rows[row * 2 + (glyph == "▀")][index]
            if back is not None:
                canvas.rows[row][index] = glyph, ink, back, bold


def walk(hero, goal, reach):
    """Move the hero along the village lane. Returns the new place."""
    (x, y), (goal_x, goal_y) = hero, goal
    aim_x, aim_y = goal_x, goal_y
    if abs(x - goal_x) > .5:
        # Buildings are reached over the lane in front of them.
        aim_x, aim_y = (x, LANE) if abs(y - LANE) > .5 and abs(x - goal_x) > 3 else (goal_x, y)
    far = math.hypot(aim_x - x, aim_y - y)
    if far <= reach:
        return aim_x, aim_y
    return x + (aim_x - x) * reach / far, y + (aim_y - y) * reach / far


def village_target(event, bench=False):
    """The place under a zero-based mouse position."""
    x, y = event.get("x", -1), event.get("y", -1)
    for name, (row, col, label, *_) in places(bench).items():
        if y == row - 1 and col - 2 <= x <= col + len(label):
            return name
    for name in (*(("s",) if bench else ()), *ORDER):
        if (x, y * 2) in _outline(name) or (x, y * 2 + 1) in _outline(name):
            return name
    return "b" if 49 <= x <= 81 and y >= 30 else None


def iris(before, after, part, focus=(WIDTH / 2, HEIGHT)):
    """Reveal after through a growing circle. focus is in pixels."""
    if part <= 0:
        return before
    if part >= 1:
        return after
    reach = max(math.hypot(x - focus[0], y - focus[1]) for x in (0, WIDTH) for y in (0, HEIGHT * 2)) + 4
    radius = reach * (ease_in(part) * .5 + ease_out(part) * .5)
    canvas = Canvas(before)
    for row in range(HEIGHT):
        rise = abs(row * 2 + 1 - focus[1])
        if rise >= radius:
            continue
        half = math.sqrt(radius * radius - rise * rise)
        first, last = max(0, math.ceil(focus[0] - half)), min(WIDTH, math.floor(focus[0] + half) + 1)
        if last <= first:
            continue
        cells = canvas.rows[row]
        # Never leave half of a wide glyph at the seam.
        if first and cells[first][0] == "":
            cells[first - 1] = (" ", None, cells[first - 1][2], False)
        if last < WIDTH and cells[last][0] == "":
            cells[last] = (" ", None, cells[last][2], False)
        cells[first:last] = after.rows[row][first:last]
        for index in (first, last - 1):
            if cells[index][0] == "" or index + 1 < WIDTH and index == last - 1 and after.rows[row][index + 1][0] == "":
                cells[index] = (" ", None, cells[index][2], False)
        for index in range(first, last):
            away = radius - math.hypot(index - focus[0], row * 2 + 1 - focus[1])
            if 0 <= away < 5:
                glyph, ink, back, bold = cells[index]
                glow = .75 * (1 - away / 5) * (1 - span(part, .8, 1))
                cells[index] = glyph, ink and mix(ink, (255, 240, 200), glow), mix(back or (12, 12, 17), (255, 240, 200), glow), bold
    return canvas
