"""Evergreen City at night: towers, a skytrain, rooftop gardens and their reflection."""
from functools import lru_cache
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.canvas import (
    EDGE, GREEN, HEIGHT, INK, MINT, ROSE, WIDTH, Canvas, Pixels, caption, clamp, dim, draw_title, ease_both, lay, mix, text_width,
)

WHITE, SOFT = (255, 255, 255), (186, 200, 210)
STREET, WATER, RAIL = 55, 59, 36
TITLE = (150, 244, 170)
# (sign row, first column, last column, name, color, what the doors say)
BUILDINGS = (
    (19, 9, 27, "Fragment™ Corp.", (208, 255, 188), "Random fragments, fresh out of the machine."),
    (15, 38, 54, "Skillie HQ", (255, 224, 130), "Train your class and climb its skill tree."),
    (18, 96, 115, "BigHardⓇ Tech", (160, 255, 250), "Potions for your next battle, bottled by robots."),
)


@lru_cache(maxsize=1)
def _skyline():
    """The still parts: sky, hills of towers, and the three landmarks."""
    pixels = Pixels(WIDTH, HEIGHT * 2)
    rng = random.Random(21)
    for y in range(HEIGHT * 2):
        band = round(clamp(y / STREET) * 13) / 13
        pixels.rows[y] = [mix((10, 14, 36), (36, 88, 104), band ** 1.7)] * WIDTH
    for _ in range(46):
        pixels.dot(rng.randrange(WIDTH), rng.randrange(26), (220, 230, 255), rng.uniform(.2, .6))
    for layer, (tone, low, high, step) in enumerate((((24, 54, 76), 24, 36, 7), ((18, 42, 62), 14, 26, 9))):
        x = -3
        while x < WIDTH:
            wide, tall = rng.randrange(step - 2, step + 3), rng.randrange(low - 6, high - 4)
            pixels.rect(x, STREET - tall, wide, tall, tone)
            pixels.rect(x, STREET - tall, wide, 1, mix(tone, (120, 220, 190), .35))
            if rng.random() < .35:
                pixels.disc(x + wide / 2, STREET - tall - 1, 2, (38, 92, 70))
            for wy in range(STREET - tall + 2, STREET - 2, 3):
                for wx in range(x + 1, x + wide - 1, 2):
                    if rng.random() < .32:
                        pixels.dot(wx, wy, rng.choice(((250, 226, 150), (140, 226, 204))), .4 + .25 * layer)
            x += wide + rng.randrange(0, 3)

    # Fragment Corp.: a tower that holds a giant crystal.
    pixels.rect(9, 40, 19, 15, (40, 76, 74))
    pixels.rect(9, 40, 19, 1, (150, 236, 170))
    for wy in range(42, 53, 3):
        for wx in range(11, 27, 3):
            pixels.rect(wx, wy, 2, 1, (196, 250, 190))
    for step in range(10):
        reach = (1, 2, 3, 4, 5, 5, 4, 3, 2, 1)[step]
        for dx in range(-reach, reach + 1):
            pixels.dot(18 + dx, 28 + step + 1, mix((220, 255, 210), (92, 190, 130), (dx + reach) / (2 * reach + 1)))
    # Skillie HQ: a stepped tower with an open book on the roof.
    for left, top, wide in ((38, 40, 17), (40, 32, 13)):
        pixels.rect(left, top, wide, STREET - top, (84, 68, 48))
        pixels.rect(left, top, wide, 1, (255, 220, 120))
        for wy in range(top + 2, STREET - 3, 3):
            for wx in range(left + 2, left + wide - 1, 3):
                pixels.rect(wx, wy, 1, 2, (255, 228, 150))
    for dx in range(7):
        rise = 1 if dx in (0, 6) else 0
        pixels.rect(43 + dx, 28 + rise, 1, 3, (250, 244, 226) if dx != 3 else (190, 140, 80))
    # BigHard Tech: a wide glass block under a dish and an antenna.
    pixels.rect(96, 38, 20, 17, (30, 72, 92))
    pixels.rect(96, 38, 20, 1, (150, 250, 244))
    for wy in range(40, 54, 2):
        pixels.rect(98, wy, 16, 1, (58, 142, 160) if wy % 4 else (110, 220, 224))
    pixels.rect(106, 29, 1, 9, (150, 170, 190))
    pixels.line(99, 33, 103, 37, (190, 204, 220), thick=2)
    pixels.rect(101, 36, 2, 2, (120, 134, 152))
    # Every city needs a tree. This one is the reason for the name.
    pixels.rect(73, 48, 4, 8, (92, 66, 52))
    for step in range(27):
        reach = (step % 7) * .9 + step * .28 + .5
        for dx in range(round(-reach), round(reach) + 1):
            pixels.dot(75 + dx, 22 + step, (52, 128, 84) if dx < 0 else (36, 98, 70))
        if step % 7 == 6:
            for dx in range(round(-reach), round(reach) + 1, 3):
                pixels.dot(75 + dx, 22 + step, (92, 172, 104))
    # The skytrain's track runs in front of the towers and behind the tree.
    for x in range(WIDTH):
        if not 64 < x < 86 or pixels.rows[RAIL][x] not in ((52, 128, 84), (36, 98, 70), (92, 172, 104)):
            pixels.rect(x, RAIL, 1, 1, (118, 138, 156))
            if x % 21 == 5:
                pixels.rect(x, RAIL + 1, 2, STREET - RAIL - 1, (74, 90, 108))
    pixels.rect(0, STREET, WIDTH, 2, (70, 92, 96))
    pixels.rect(0, STREET, WIDTH, 1, (120, 150, 144))
    pixels.rect(0, STREET + 2, WIDTH, 2, (40, 56, 66))
    return pixels


LAMPS = tuple((52 + (index * 13) % 27, index) for index in range(16))


def city_canvas(clock, *, chosen=None, appear=1.0, stops=((226, 230, 238),), back="B"):
    pixels = Pixels(WIDTH, HEIGHT * 2, source=_skyline())
    # Two searchlights sweep behind everything that glows.
    for base, phase in ((32, 0), (92, 2.4)):
        angle = math.pi / 2 + math.sin(clock * .35 + phase) * .6
        for step in range(0, 46):
            x, y = base + math.cos(angle) * step, 30 - math.sin(angle) * step * .9
            for dx in range(-(step // 9), step // 9 + 1):
                if y > 0 and _open_sky(x + dx, y):
                    pixels.dot(x + dx, y, (200, 240, 230), .13 * (1 - step / 48))
    for index in range(30):
        x, y = index * 43 % WIDTH, index * 7 % 24
        if _open_sky(x, y) and math.sin(clock * 1.4 + index * 2.3) > .5:
            pixels.dot(x, y, WHITE, .7)
    rng = random.Random(int(clock * 1.2))
    for _ in range(9):
        # A few windows switch on and off.
        x, y = rng.randrange(WIDTH), rng.randrange(36, STREET - 2)
        if max(pixels.rows[y][x]) < 100:
            pixels.dot(x, y, (255, 232, 160), .7)
    hum = .5 + .5 * math.sin(clock * 1.9)
    pixels.disc(18, 33, 10, (170, 255, 180), .2 + .18 * hum, soft=True)
    pixels.disc(46, 29, 7, (255, 226, 140), .2 + .12 * hum, soft=True)
    if clock % 1.6 < .8:
        pixels.disc(106, 28, 3, (255, 90, 90), .6, soft=True)
        pixels.dot(106, 28, (255, 130, 120))
    for step in range(27):
        # Lights wind around the great tree.
        reach = step * .5 + (step % 7) * .5
        x = 75 + math.sin(step * .9 + 1) * reach
        lit = .5 + .5 * math.sin(clock * 2.6 + step * 1.3)
        pixels.dot(x, 23 + step, ((255, 214, 110), (255, 140, 130), (150, 230, 255), (220, 170, 250))[step % 4], .35 + .65 * lit)
    pixels.disc(75, 20, 5 + hum, (255, 240, 170), .5, soft=True)
    for dx, dy in ((0, -1), (0, 0), (0, 1), (-1, 0), (1, 0)):
        pixels.dot(75 + dx, 20 + dy, (255, 244, 190))
    # The skytrain glides through every few seconds.
    place = (clock * 26) % 330 - 60
    for car in range(3):
        for dx in range(13):
            x = round(place + car * 14 + dx)
            if 0 <= x < WIDTH and pixels.rows[RAIL][x] in ((118, 138, 156),):
                pixels.rect(x, RAIL - 4, 1, 3, (226, 236, 240) if dx % 4 else (96, 214, 180))
                if dx % 4:
                    pixels.dot(x, RAIL - 3, (255, 236, 160))
                pixels.rect(x, RAIL - 1, 1, 1, (70, 150, 134))
    for index, (sign, left, right, _, ink, _) in enumerate(BUILDINGS):
        if index == chosen:
            for x in range(left, right + 1):
                for y in range(sign * 2 + 2, STREET):
                    if pixels.rows[y][x] and max(pixels.rows[y][x]) > 60:
                        pixels.dot(x, y, WHITE, .12 + .1 * hum)
    # Lamps and townsfolk line the far promenade.
    for x in (4, 33, 60, 90, 121):
        pixels.rect(x, STREET - 6, 1, 6, (60, 74, 84))
        pixels.disc(x, STREET - 7, 4, (255, 226, 150), .4, soft=True)
        pixels.dot(x, STREET - 7, (255, 240, 190))
    for x, speed_, tone in ((20, 3.1, (206, 120, 130)), (70, -2.4, (120, 170, 220)), (104, 2.2, (224, 196, 120))):
        at = (x + clock * speed_) % (WIDTH + 12) - 6
        pixels.rect(at, STREET - 4 - (int(clock * 5 + x) % 2 == 0), 2, 2, (244, 208, 178))
        pixels.rect(at, STREET - 2, 2, 2, tone)
    for y in range(WATER, HEIGHT * 2):
        # The river mirrors the city, broken by slow ripples.
        depth = y - WATER
        source = pixels.rows[max(0, WATER - 2 - depth * 3)]
        shift = round(math.sin(depth * 1.5 + clock * 1.7) * (.6 + depth * .13))
        pixels.rows[y] = [mix(dim(source[max(0, min(WIDTH - 1, x + shift))], .5), (14, 34, 52), .35 + depth * .025) for x in range(WIDTH)]
    # The hero watches from a terrace on the near bank.
    for x in range(34):
        pixels.rect(x, 69, 1, 3, (52, 60, 70) if x % 9 else (40, 46, 56))
        pixels.dot(x, 69, (118, 132, 138))
        if x > 17:
            pixels.dot(x, 61, (112, 134, 142))
            if x % 4 == 1:
                pixels.rect(x, 62, 1, 7, (74, 92, 102))
    pixels.disc(33, 58, 4, (255, 226, 150), .45, soft=True)
    pixels.rect(32, 59, 2, 10, (74, 92, 102))
    pixels.rect(32, 57, 2, 2, (255, 240, 190))
    art.draw_hero(pixels, 5, 69, stops, clock=clock, hand=(12, 12))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Evergreen City", TITLE, clock=clock, right=124)
    caption(canvas, 8, [("The absolute center of technological advancements welcomes you. Take a look around!", INK)])
    for index, (row, left, right, name, ink, _) in enumerate(BUILDINGS):
        lit = index == chosen
        text = f" [{index + 1}] {name} "
        start = max(2, (left + right) // 2 + 1 - text_width(text) // 2)
        lay(canvas, row - 5, start, [(text, mix(ink, WHITE, .5 if lit else 0), True)])
    caption(canvas, 32, [("Population 6,500", GREEN, True) if chosen is None else (BUILDINGS[chosen][5], mix(BUILDINGS[chosen][4], WHITE, .3), True)])
    caption(canvas, 34, [("[1]–[3] ", MINT, True), ("visit", SOFT), ("  ·  ", EDGE), (f"[{back}] ", ROSE, True), ("← Ride home", ROSE, True)])
    return canvas if appear >= 1 else canvas.fade(ease_both(appear), (12, 12, 17))


@lru_cache(maxsize=1)
def _sky_mask():
    still = _skyline()
    return tuple(tuple(color == mix((10, 14, 36), (36, 88, 104), (round(clamp(y / STREET) * 13) / 13) ** 1.7) for color in row)
                 for y, row in enumerate(still.rows))


def _open_sky(x, y):
    x, y = round(x), round(y)
    return 0 <= x < WIDTH and 0 <= y < HEIGHT * 2 and _sky_mask()[y][x]


def city_target(event):
    """The building number, "back", or None under a zero-based mouse position."""
    x, y = event.get("x", -1) + 1, event.get("y", -1) + 1
    if y == 34:
        return "back"
    for index, (row, left, right, *_) in enumerate(BUILDINGS):
        if left - 1 <= x <= right + 1 and row - 6 <= y <= 28:
            return index
    return None
