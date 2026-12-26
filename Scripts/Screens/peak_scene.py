"""Dragon Peak: the foot of the mountain, its ledges, and the nest at the top."""
from functools import lru_cache
import math
import random

from Scripts.Peak import climb as rules, dragon as beast
from Scripts.Screens import cave_scene, dragon_art, duel_art as art
from Scripts.Screens.canvas import HEIGHT, INK, WIDTH, Canvas, Pixels, clamp, dim, draw_title, ease_both, lay, mix, text_width
from Scripts.Screens.home_scene import Spot
from Scripts.Screens.room_scene import label_col, walk_hero
from Scripts.Screens.village_scene import _At

WHITE = (255, 255, 255)
TONE, FEET, TALL = (255, 158, 128), 57, HEIGHT * 2
ROCK, EMBER, SNOW = (76, 56, 72), (255, 128, 72), (226, 234, 250)
RED, GOOD, CALM = (255, 156, 150), (156, 236, 170), (150, 190, 246)
LABEL = 12

BACK = Spot("back", "b", "To the train", LABEL, 10, 12, (0, 26, 19, 63), (255, 170, 160), True)
SIGN = Spot("sign", "s", "Warning sign", LABEL, 35, 22, (26, 26, 45, 63), (255, 220, 140))
HOUSE = Spot("house", "h", "The neighbours", LABEL, 66, 47, (48, 22, 87, 63), (170, 224, 160))
PATH = Spot("climb", "c", "The path up", LABEL, 107, 92, (92, 18, 125, 63), TONE)
# How far to the right the dragon of the nest lies, compared to a fight.
NEST_X = 8
# Where the hero steps onto a ledge.
START = 4


def spots_at_foot(house):
    return (BACK, SIGN, HOUSE, PATH) if house else (BACK, SIGN, PATH)


# --------------------------------------------------------------- the ground

@lru_cache(maxsize=16)
def sky(ledge, bare=False):
    """The night behind a ledge. Every ledge is higher, colder, and closer to the fire at the top."""
    pixels, rng, part = Pixels(WIDTH, TALL), random.Random(40 + ledge), ledge / rules.NEST
    high, low = mix((30, 30, 62), (12, 14, 40), part), mix((150, 84, 96), (62, 60, 116), part)
    for y in range(TALL):
        pixels.rows[y] = [mix(high, low, round(clamp(y / 52) ** 1.3 * 18) / 18)] * WIDTH
    for _ in range(26 + ledge * 6):
        pixels.dot(rng.randrange(WIDTH), rng.randrange(36), WHITE, rng.uniform(.2, .85))
    pixels.disc(104 - ledge * 3, 9 + ledge, 4.5, (244, 240, 222))
    pixels.disc(106 - ledge * 3, 8 + ledge, 4, mix(high, low, .15))
    # The land below sinks with every ledge.
    for tone, base, swing, pace in ((mix((104, 70, 98), low, .35), 38, 5, .06), (mix((74, 54, 80), low, .2), 45, 4, .1)):
        for x in range(WIDTH):
            top = base + ledge * 1.9 + swing * math.sin(x * pace + base) + 1.6 * math.sin(x * .27 + base)
            for y in range(max(0, round(top)), TALL):
                pixels.rows[y][x] = mix(tone, SNOW, .4) if y < top + 1 and tone[0] > 80 else tone
    if 1 < ledge < rules.NEST:
        for _ in range(9):
            pixels.dot(rng.randrange(4, 60), rng.randrange(50, 58), (255, 214, 130), .8)
    return pixels


def _ground(pixels, rng, snow, top=FEET):
    for y in range(top, TALL):
        for x in range(WIDTH):
            pixels.rows[y][x] = mix(mix(ROCK, (112, 82, 92), .4), (30, 24, 36), (y - top) / (TALL - top) * 1.1)
    pixels.rows[top] = [mix((164, 126, 128), SNOW, snow)] * WIDTH
    for _ in range(150):
        x, y = rng.randrange(WIDTH), rng.randrange(top + 1, TALL)
        pixels.dot(x, y, mix(pixels.rows[y][x], rng.choice((SNOW, (32, 26, 38))), rng.uniform(.08, .24)))
    if snow:
        for x in range(WIDTH):
            for y in range(round(snow * (1.6 + math.sin(x * .33) + math.sin(x * .13)))):
                pixels.dot(x, top + y, SNOW, .85)


@lru_cache(maxsize=2)
def foot(house):
    """The bottom of the mountain, with everything that never moves."""
    pixels, rng = sky(0).copy(), random.Random(9)
    pixels.rows = [row[:] for row in pixels.rows]
    for x in range(WIDTH):
        top = 5 + 50 * (abs(x - 100) / 78) ** 1.15 + 2.4 * math.sin(x * .45) + 1.4 * math.sin(x * 1.2)
        for y in range(max(0, round(top)), FEET):
            lit = .5 + .5 * math.sin(x * .3 + y * .22)
            tone = mix(mix(ROCK, (112, 74, 82), .35 * lit), (42, 32, 46), clamp((y - 20) / 60))
            pixels.rows[y][x] = mix(SNOW, tone, .25 * lit) if y < 14 + 3 * math.sin(x * .6) else mix(tone, WHITE, .16) if y < top + 1 else tone
    # The path winds up in steps.
    x, y, side = 107.0, 59.0, -1
    while y > 14:
        width = 1.5 + (y - 14) / 9
        pixels.rect(x - width / 2, y, width, 1, mix((206, 160, 134), (124, 92, 98), 1 - (y - 14) / 46))
        x += side * (.9 + (y - 14) / 40)
        y -= .55
        if abs(x - 104) > 3 + (y - 10) / 6:
            side = -1 if x > 104 else 1
    _ground(pixels, rng, 0)
    pen = _At(pixels, 0, FEET - 60)
    for step in range(0, 22, 5):
        pen.rect(step, 62, 4, 1, (116, 92, 72))
    pen.rect(0, 60, 21, 2, (168, 142, 116))
    pen.rect(9, 37, 2, 23, (86, 66, 56))
    pen.rect(3, 33, 16, 7, (236, 226, 204))
    pen.rect(4, 34, 14, 5, (150, 62, 58))
    for post in (28, 42):
        pen.rect(post, 38, 2, 22, (112, 80, 56))
    pen.rect(26, 34, 19, 15, (158, 114, 78))
    pen.rect(27, 35, 17, 13, (240, 214, 120))
    # A small dragon, crossed out, by somebody who cannot draw.
    for px, py in ((31, 44), (32, 43), (33, 43), (34, 43), (35, 42), (36, 41), (37, 41), (38, 41), (33, 44), (35, 44), (33, 41), (34, 40), (30, 45)):
        pen.dot(px, py, (76, 44, 40))
    for step in range(9):
        pen.dot(31 + step, 37 + step, (208, 62, 52))
    if house:
        _house(pen)
    return pixels


def _house(pixels):
    """Bjorn built it himself. The walls agree with each other in most places."""
    left, top = 52, 41
    for y in range(top, 60):
        pixels.rect(left, y, 22, 1, (150, 106, 72) if y % 3 else (112, 78, 56))
    for step in range(9):
        pixels.rect(left - 3 + step * 1.5, top - 1 - step, 28 - step * 3, 1, (178, 86, 70) if step % 2 else (152, 70, 62))
    pixels.rect(left + 17, top - 13, 4, 9, (128, 120, 126))
    pixels.rect(left + 4, 49, 6, 11, (92, 60, 46))
    pixels.dot(left + 8, 55, (240, 206, 120))
    pixels.rect(left + 13, 47, 7, 6, (255, 214, 130))
    pixels.rect(left + 16, 47, 1, 6, (112, 78, 56))
    # The sign beside the door says: no bears.
    pixels.rect(left - 5, 50, 5, 5, (240, 230, 206))
    pixels.rect(left - 4, 51, 3, 3, (126, 82, 50))
    pixels.line(left - 5, 54, left - 1, 50, (208, 62, 52))


@lru_cache(maxsize=16)
def shelf(ledge):
    """One ledge: open sky to the left, the mountain to the right."""
    pixels, rng, snow = sky(ledge).copy(), random.Random(ledge * 7), clamp((ledge - 4) / 5)
    pixels.rows = [row[:] for row in pixels.rows]
    for x in range(WIDTH):
        top = 55 - 58 * clamp((x - 18) / 62) ** .8 + 2.2 * math.sin(x * .5 + ledge) + 1.4 * math.sin(x * 1.27)
        for y in range(max(0, round(top)), FEET):
            crag = .5 + .5 * math.sin(x * .24 + ledge * 2 + math.sin(y * .19) * 2.2)
            tone = mix(mix(ROCK, (120, 76, 82), .32 * crag), (38, 30, 46), clamp((56 - y) / 70 + .1))
            pixels.rows[y][x] = mix(tone, SNOW, .25 + .5 * snow) if y < top + 1.5 else tone
    for _ in range(16):
        # Old cracks glow a little more on every ledge.
        x, y = rng.randrange(44, WIDTH - 2), rng.randrange(24, 54)
        for step in range(rng.randrange(3, 7)):
            pixels.dot(x + step * rng.choice((-1, 0, 1)), y + step, EMBER, .1 + .4 * ledge / rules.NEST)
    _ground(pixels, rng, snow)
    return pixels


@lru_cache(maxsize=1)
def nest():
    """The top. Straw, treasure, and one very small window."""
    pixels, rng = sky(rules.NEST).copy(), random.Random(3)
    pixels.rows = [row[:] for row in pixels.rows]
    for x in range(WIDTH):
        top = 44 + 7 * math.cos((x - 20) / 128 * math.tau) + 1.8 * math.sin(x * .6)
        for y in range(round(top), FEET):
            pixels.rows[y][x] = mix((92, 62, 74), SNOW, .7) if y < top + 1.5 else mix((78, 54, 68), (44, 32, 46), (y - top) / 18)
    _ground(pixels, rng, .5)
    for _ in range(420):
        # Gold and straw below the dragon.
        x = 84 + NEST_X + rng.gauss(0, 20)
        y = FEET + 2 - abs(rng.gauss(0, 2.4)) * max(.1, 1 - abs(x - 92) / 46)
        pixels.rect(x, y, rng.choice((1, 1, 2)), 1, rng.choice(((255, 214, 110), (214, 160, 76), (190, 150, 90), (255, 238, 170))))
    # The window that somebody should close.
    pixels.rect(22, 24, 14, 17, (120, 84, 62))
    pixels.rect(24, 26, 10, 13, (70, 84, 150))
    pixels.rect(28, 26, 1, 13, (120, 84, 62))
    pixels.rect(24, 32, 10, 1, (120, 84, 62))
    pixels.rect(28, 41, 2, FEET - 41, (96, 68, 54))
    return pixels


# ------------------------------------------------------------ what stands there

def weather(pixels, ledge, clock):
    """Embers rise from the top, and snow falls from the fifth ledge on."""
    for index in range(10):
        life = (clock * (.1 + index % 3 * .03) + index * .37) % 1
        x = (index * 41 + 9 * math.sin(clock * .5 + index)) % WIDTH
        pixels.dot(x, FEET - 2 - life * 56, EMBER, math.sin(math.pi * life) * (.25 + .5 * ledge / rules.NEST))
    for index in range(max(0, ledge - 3) * 7):
        fall = (clock * (5 + index % 4) + index * 23) % (FEET + 4)
        pixels.dot((index * 31 + fall * .35 + 3 * math.sin(clock + index)) % WIDTH, fall, SNOW, .75)


def _boulders(pixels, x, clock, busy=0.0):
    for index, (dx, up, size) in enumerate(((-9, 2, 4), (-1, 3, 5), (8, 2, 4), (-4, 9, 4), (5, 10, 4), (1, 16, 3), (9, 17, 3), (4, 23, 2.5))):
        shake = math.sin(clock * 21 + index) * busy * 1.4 + (index == 7) * .7 * math.sin(clock * 5)
        tone = mix((128, 104, 112), (92, 72, 84), index % 3 / 2)
        pixels.disc(x + dx + shake, FEET - up - 1 + busy * index, size, dim(tone, .7))
        pixels.disc(x + dx + shake - .6, FEET - up - 1.8 + busy * index, size - 1, tone)
    for index in range(3):
        life = (clock * .4 + index / 3) % 1
        pixels.dot(x + 6 + index * 3 + life * 5, FEET - 24 + life * 22, (190, 170, 170), 1 - life)


def _crack(pixels, x, clock, worth):
    for step in range(26):
        wide = 1 + 5 * math.sin(math.pi * step / 26)
        px = x + 2 * math.sin(step * .6)
        pixels.rect(px - wide - 1, FEET - 4 - step, wide * 2 + 2, 1, (120, 88, 96))
        pixels.rect(px - wide, FEET - 4 - step, wide * 2, 1, (18, 12, 22))
    glow = .3 + .5 * worth
    pixels.disc(x, FEET - 14, 7 + 6 * worth, (255, 214, 110), glow * (.6 + .15 * math.sin(clock * 3)), soft=True)
    for index in range(4 + round(worth * 9)):
        twinkle = max(0, math.sin(clock * 2.2 + index * 1.9))
        pixels.dot(x - 3 + index * 5 % 7, FEET - 6 - index * 7 % 15, mix((255, 206, 90), WHITE, twinkle), .7 + .3 * twinkle)


def _tiptoe(pixels, x, clock):
    """A narrow way along the wall, with the footprints of somebody careful."""
    for step in range(20):
        pixels.rect(x - 12 + step * 1.3, FEET - 2 - step * .9, 4, 2, (148, 120, 124))
        pixels.rect(x - 12 + step * 1.3, FEET - step * .9, 4, 2, (66, 50, 64))
    for index in range(5):
        lit = max(0, math.sin(clock * 2 - index * .9))
        pixels.rect(x - 9 + index * 5, FEET - 4 - index * 3.4, 2, 1, mix((170, 186, 226), WHITE, lit), .4 + .6 * lit)
    pixels.disc(x + 6, FEET - 29, 4, (196, 206, 246))
    pixels.disc(x + 8, FEET - 30, 3.4, (62, 48, 66))


def _bell(pixels, x, clock):
    pixels.rect(x - 1, FEET - 24, 3, 24, (112, 80, 56))
    pixels.rect(x - 1, FEET - 25, 13, 2, (142, 102, 70))
    swing = math.sin(clock * 1.6) * .8
    for row, wide in enumerate((2, 4, 5, 6, 6, 8)):
        pixels.rect(x + 9 - wide / 2 + swing * row / 5, FEET - 22 + row, wide, 1, (250, 212, 110) if row < 4 else (206, 158, 72))
    pixels.rect(x + 8 + swing * 1.4, FEET - 16, 2, 2, (120, 84, 50))
    pixels.rect(x - 8, FEET - 17, 9, 7, (244, 238, 220))
    for row in range(3):
        pixels.rect(x - 7, FEET - 16 + row * 2, 7 - row * 2, 1, (120, 110, 120))


def _socks(pixels, x, clock):
    for side in (-17, 16):
        pixels.rect(x + side, FEET - 30, 2, 30, (112, 80, 56))
    for step in range(33):
        pixels.dot(x - 15 + step, FEET - 28 + 3 * math.sin(math.pi * step / 32), (220, 214, 206))
    for index, tint in enumerate(((226, 96, 92), (240, 190, 90), (110, 170, 220), (140, 206, 130))):
        left, sway = x - 14 + index * 8, math.sin(clock * 1.5 + index) * .8
        for row in range(14):
            tone = mix(tint, WHITE, .5) if row in (0, 1, 5, 6) else tint
            pixels.rect(left + sway * row / 9, FEET - 26 + row, 4 if row < 10 else 7, 1, tone)
        rise = (clock * .5 + index / 4) % 1
        pixels.dot(left + 2 + math.sin(rise * 9), FEET - 28 - rise * 8, WHITE, .5 * (1 - rise))


def _echo(pixels, x, clock):
    pixels.disc(x, FEET - 13, 12, (120, 88, 96))
    pixels.disc(x + 1, FEET - 12, 11, (16, 12, 22))
    pixels.rect(x - 11, FEET - 4, 23, 4, (16, 12, 22))
    for index in range(3):
        life = (clock * .35 + index / 3) % 1
        for step in range(-8, 9):
            angle = math.pi + step * .09
            pixels.dot(x - 4 + math.cos(angle) * (4 + 18 * life), FEET - 13 + math.sin(angle) * (4 + 18 * life), (196, 214, 250), (1 - life) * .8)


def _dream(pixels, x, clock):
    """The mountain has an eyelid here, and it is closed."""
    breath = math.sin(clock * 1.2) * .7
    for row in range(-9, 10):
        half = 15 * math.sqrt(max(0, 1 - (row / 10) ** 2))
        pixels.rect(x - half, FEET - 18 + row + breath, half * 2, 1, mix((206, 96, 74), (128, 56, 58), (row + 9) / 18))
    for step in range(-13, 14):
        low = FEET - 14 + 4 * math.cos(step / 13 * 1.5) + breath
        pixels.rect(x + step, low, 1, 2, (70, 26, 34))
        if step % 4 == 0:
            pixels.rect(x + step, low + 2, 1, 2, (70, 26, 34))
    dragon_art.snore(pixels, x + 8, FEET - 26, clock)


def _snow(pixels, x, clock):
    for step in range(34):
        high = 2 + step * .75
        pixels.rect(x - 15 + step, FEET - high, 1, high, mix(SNOW, (150, 168, 214), .15 + .3 * (step % 5 == 0)))
    fx, fy, turn = x + 11, FEET - 31 + math.sin(clock * 2) * .7, clock * .6
    for arm in range(6):
        angle = turn + arm * math.tau / 6
        for reach in range(5):
            pixels.dot(fx + math.cos(angle) * reach, fy + math.sin(angle) * reach, WHITE)
    pixels.rect(x - 14, FEET - 13, 2, 13, (112, 80, 56))
    pixels.rect(x - 19, FEET - 19, 12, 7, (240, 214, 120))


SCENERY = {"bell": _bell, "socks": _socks, "echo": _echo, "dream": _dream, "snow": _snow}


def _campfire(pixels, x, clock):
    pixels.disc(x, FEET - 6, 16, (255, 160, 80), .3 + .05 * math.sin(clock * 9), soft=True)
    pixels.rect(x - 6, FEET - 2, 13, 2, (92, 62, 48))
    for index in range(20):
        life = (clock * (1 + index % 3 * .2) + index / 20) % 1
        pixels.disc(x + (index % 5 - 2) * (1 - life) * 1.7, FEET - 3 - life * 11, 1.7 * (1 - life), mix((255, 236, 140), (236, 84, 40), life))
    pixels.rect(x - 20, FEET - 6, 9, 6, (116, 90, 98))
    pixels.rect(x - 20, FEET - 6, 9, 1, (160, 130, 134))


def _hum(pixels, x, clock):
    pixels.rect(x - 9, FEET - 5, 18, 5, (116, 90, 98))
    pixels.rect(x - 9, FEET - 5, 18, 1, (170, 140, 146))
    for index in range(4):
        life = (clock * .28 + index / 4) % 1
        px, py, fade = x - 5 + index * 3 + 3 * math.sin(life * 8), FEET - 9 - life * 24, math.sin(math.pi * life)
        pixels.rect(px, py, 2, 2, (190, 206, 255), fade)
        pixels.rect(px + 1, py - 4, 1, 4, (190, 206, 255), fade)
        pixels.rect(px + 2, py - 4, 1, 1, (190, 206, 255), fade)


def _way_down(pixels, x, clock):
    for side in (-6, 5):
        pixels.rect(x + side, FEET - 9, 2, 13, (142, 102, 70))
    for row in range(4):
        pixels.rect(x - 6, FEET - 7 + row * 3, 13, 1, (184, 140, 98))


def draw_path(pixels, path, crew, x, clock, busy=0.0):
    """Whatever a way on looks like. The foes of a ledge wait right on it."""
    if path.kind == "fight":
        names, left = [name for name, _ in crew], x
        wide = sum(art.foe(name)[1] for name in names) + 2 * (len(names) - 1)
        left = x - wide / 2
        for index, name in enumerate(names):
            pixels.rect(left + 3, FEET, art.foe(name)[1] - 6, 1, (10, 8, 14), .4)
            art.draw_portrait(pixels, name, round(left), FEET, clock=clock + index)
            left += art.foe(name)[1] + 2
    elif path.kind == "stones":
        _boulders(pixels, x, clock, busy)
    elif path.kind == "crack":
        _crack(pixels, x, clock, path.worth)
    elif path.kind == "tiptoe":
        _tiptoe(pixels, x, clock)
    elif path.kind.startswith("scene:"):
        draw_scene(pixels, path.kind[6:], x, clock)


def draw_scene(pixels, name, x, clock):
    if name == "goat":
        art.draw_portrait(pixels, "Mountain Goat", round(x - 11), FEET, clock=clock)
        # It chews.
        pixels.rect(x - 11, FEET - 9 + int(clock * 2.5) % 2, 3, 1, (150, 190, 110))
    else:
        SCENERY[name](pixels, x, clock)


# --------------------------------------------------------------- the pictures

INKS = {"fight": (255, 166, 150), "stones": (214, 190, 200), "crack": (255, 216, 120), "tiptoe": (176, 196, 246), "scene": (190, 232, 170)}


def _wide(path, crew):
    return sum(art.foe(name)[1] + 2 for name, _ in crew) - 2 if path.kind == "fight" else 26


def path_spots(paths, crew=()):
    """Places on a ledge for two or three ways on. Everything gets as much room as it needs."""
    wides = [_wide(path, crew) for path in paths]
    room = WIDTH - START - 13 - sum(wides)
    gap, left, spots = room / (len(paths) + 1), START + 13, []
    for number, (path, wide) in enumerate(zip(paths, wides), 1):
        left += gap
        middle = round(left + wide / 2)
        spots.append(Spot(str(number), str(number), path.name, LABEL if len(paths) < 3 or number != 2 else LABEL - 2, middle, max(START, round(left) - 14),
                          (round(left) - 2, 24, round(left) + wide + 2, 63), INKS[path.kind.split(":")[0]]))
        left += wide
    return tuple(spots)


REST = (Spot("heal", "1", "Rest by the fire", LABEL, 46, 20, (30, 26, 58, 63), (255, 176, 130)), Spot("hum", "2", "Hum a lullaby", LABEL - 2, 76, 54, (64, 26, 88, 63), (190, 206, 255)),
        Spot("home", "3", "Go home", LABEL, 107, 86, (95, 26, 119, 63), (255, 214, 130)))
WAKE = (Spot("wake", "1", "Wake it up", LABEL, 76, 24, (44, 22, 125, 63), (255, 170, 140)),)


def ledge_pixels(look, clock):
    climb = look["climb"]
    if climb.ledge >= rules.NEST:
        pixels = nest().copy()
        weather(pixels, climb.ledge, clock)
        asleep = beast.naps(climb.heard) > 0
        dragon_art.draw(pixels, clock, sleep=1.0 if asleep else 0.0, x=NEST_X, y=FEET - dragon_art.FEET)
    else:
        pixels = shelf(climb.ledge).copy()
        weather(pixels, climb.ledge, clock)
        for spot in look["spots"]:
            if spot.name == look["chosen"]:
                pixels.disc(spot.middle, FEET - 12, 17, spot.ink, .2 + .04 * math.sin(clock * 3), soft=True)
        if climb.resting:
            _campfire(pixels, 46, clock)
            _hum(pixels, 76, clock)
            _way_down(pixels, 107, clock)
        else:
            for spot, path in zip(look["spots"], look["paths"]):
                draw_path(pixels, path, look["crew"], spot.middle, clock, look.get("busy", 0) if spot.name == look["chosen"] else 0)
    walk_hero(pixels, look, clock, FEET)
    return pixels


def climbing(before, after, t):
    """The old ledge sinks away while the next one comes down from above."""
    t = ease_both(t)
    down = round(TALL * t)
    result = Pixels(WIDTH, TALL)
    result.rows = [row[:] for row in after.rows[TALL - down:]] + [row[:] for row in before.rows[:TALL - down]]
    # Rock and sky run into each other around the edge between them.
    for y in range(max(0, down - 7), min(TALL, down + 7)):
        if 0 < down < TALL:
            weight = 1 - abs(y - down) / 7
            other = after.rows[-1] if y >= down else before.rows[0]
            result.rows[y] = [mix(color, old, weight * .5) for color, old in zip(result.rows[y], other)]
    return result


METER_LEFT, METER_WIDE = 66, 56


def draw_meter(pixels, noise, after, clock):
    """How loud it is, and what the chosen step would make of it. One pixel is a little less than two points."""
    y = 9
    pixels.rect(METER_LEFT - 1, y - 1, METER_WIDE + 2, 4, (16, 14, 24), .75)
    step = METER_WIDE / rules.LOUDEST
    low, high = min(noise, after), max(noise, after)
    glow = .55 + .3 * math.sin(clock * 5)
    for x in range(METER_WIDE):
        value = (x + .5) / step
        tone = _loud(value)
        if value < low:
            pixels.rect(METER_LEFT + x, y, 1, 2, tone)
        elif value < high:
            pixels.rect(METER_LEFT + x, y, 1, 2, mix(tone, WHITE, .3) if after > noise else CALM, glow)
        else:
            pixels.rect(METER_LEFT + x, y, 1, 2, (58, 52, 70))
    for limit, _, _ in beast.SLEEP[:-1]:
        pixels.rect(METER_LEFT + limit * step, y - 1, 1, 4, (214, 210, 226))


def _loud(noise):
    return mix(CALM, (255, 210, 120), clamp(noise / 45)) if noise < 45 else mix((255, 210, 120), (255, 96, 80), clamp((noise - 45) / 45))


def sleepy(noise):
    """What the dragon does after this much noise."""
    if noise >= rules.LOUDEST:
        return "It is coming to you"
    naps = beast.naps(noise)
    return "It is wide awake" if not naps else "It sleeps deeply" if naps > 1 else "It turns over in its sleep"


def meter_words(canvas, noise, after):
    parts = [("Noise ", (196, 192, 208)), (str(noise), _loud(noise), True)]
    if after != noise:
        parts += [("  →  ", (196, 192, 208)), (str(after), _loud(after) if after > noise else CALM, True)]
    parts.append((f"   {sleepy(after)}", (216, 212, 226)))
    cave_scene.center(canvas, 4, parts, METER_LEFT + METER_WIDE // 2 + 1)
    step = METER_WIDE / rules.LOUDEST
    for limit, _, _ in beast.SLEEP[:-1]:
        lay(canvas, 7, round(METER_LEFT + limit * step), [(str(limit), (176, 172, 190))])
    lay(canvas, 7, METER_LEFT + METER_WIDE - 1, [(str(rules.LOUDEST), (176, 172, 190))])


def ledge_canvas(look, clock, pixels=None):
    """A ledge with its ways on. pixels replaces the picture while the hero climbs, without any labels."""
    climb, moving = look["climb"], pixels is not None
    pixels = pixels or ledge_pixels(look, clock)
    noise = climb.heard
    after = noise if moving else look["after"]
    draw_meter(pixels, noise, after, clock)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "The nest" if climb.ledge >= rules.NEST else f"Ledge {climb.ledge} of {rules.LEDGES}", TONE, clock=clock, right=60)
    meter_words(canvas, noise, after)
    if moving:
        return canvas
    for spot in look["spots"]:
        here = spot.name == look["chosen"]
        lay(canvas, spot.row, label_col(spot), [(f"[{spot.key}] ", mix(spot.ink, WHITE, .5 if here else 0), True), (spot.label, WHITE if here else spot.ink, here)])
    cave_scene.foot(canvas, look, TONE)
    return canvas


# ------------------------------------------------------------------- the foot

def foot_pixels(look, clock):
    pixels = foot(look["house"]).copy()
    weather(pixels, 0, clock)
    pixels.disc(100, 3, 12, EMBER, .22 + .08 * math.sin(clock * 1.2), soft=True)
    for index in range(5):
        life = (clock * .13 + index / 5) % 1
        pixels.disc(100 + life * 16, 4 - life * 7, 2 + life * 4, (120, 104, 122), .3 * (1 - life), soft=True)
    chosen = next((spot for spot in look["spots"] if spot.name == look["chosen"]), None)
    if chosen is not None:
        pixels.disc(chosen.middle, 46, 15, chosen.ink, .15 + .04 * math.sin(clock * 3), soft=True)
    if look["house"]:
        for index in range(4):
            life = (clock * .25 + index / 4) % 1
            pixels.disc(71 + life * 5, 27 - life * 14, 1 + life * 2.4, (214, 208, 216), .45 * (1 - life), soft=True)
        neighbours(pixels, clock)
    walk_hero(pixels, look, clock, FEET)
    return pixels


def neighbours(pixels, clock):
    """Bjorn in front of his door. The other one lives on the roof of the world, but looks in for tea."""
    from Scripts.Screens.talk_scene import BJORN

    pixels.sprite(BJORN, 76, FEET - 21 + max(0, round(math.sin(clock * 1.9) * .55)))


def foot_canvas(look, clock):
    canvas = Canvas()
    canvas.pixels(1, 1, foot_pixels(look, clock))
    draw_title(canvas, 2, 3, "Dragon Peak", TONE, clock=clock, right=124)
    for spot in look["spots"]:
        here, label = spot.name == look["chosen"], look["labels"].get(spot.name, spot.label)
        lay(canvas, spot.row, label_col(spot, label), [(f"[{spot.key.upper()}] ", mix(spot.ink, WHITE, .5 if here else 0), True), (label, WHITE if here else spot.ink, here)])
    cave_scene.foot(canvas, look, TONE)
    return canvas


def told_pixels(name, stops, clock, ledge):
    """The picture behind a small scene: hero to the left, whatever is in the way in the middle."""
    pixels = shelf(ledge).copy()
    weather(pixels, ledge, clock)
    draw_scene(pixels, name, 68, clock)
    pixels.rect(33, FEET, 12, 1, (10, 8, 14), .4)
    art.draw_hero(pixels, 32, FEET, stops, clock=clock, hand=(12, 13))
    return cave_scene.lifted(pixels)
