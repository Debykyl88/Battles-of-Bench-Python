"""Newfair station: the evening express rolls in, and the hero gets on."""
from functools import lru_cache
import math

from Scripts.Screens import duel_art as art
from Scripts.Screens.canvas import GOLD, HEIGHT, INK, WIDTH, Canvas, Pixels, clamp, dim, ease_both, ease_in, ease_out, mix, span

SECONDS = 7.4
# When the train stops, the doors move, the hero steps in, and everything leaves.
STOP, OPEN, WALK, INSIDE, CLOSE, LEAVE = 2.7, 2.95, 3.25, 3.75, 4.35, 4.9
RAIL, FEET = 53, 59
BRASS, RED = (222, 178, 102), (176, 62, 60)


# What each station looks like: top and bottom of the sky, two rows of hills, the ground, and a sun or a moon.
LOOKS = {
    "Newfair": ((92, 146, 200), (246, 212, 164), (132, 156, 166), (98, 140, 108), (104, 148, 78), (255, 240, 196)),
    "Evergreen City": ((74, 120, 182), (250, 206, 170), (120, 146, 170), (74, 124, 104), (92, 138, 84), (255, 238, 200)),
    "Goblin Woods": ((60, 104, 122), (190, 206, 140), (72, 118, 102), (52, 92, 70), (70, 108, 58), (244, 246, 190)),
    "Barrow Field": ((50, 46, 88), (184, 136, 166), (98, 86, 128), (72, 72, 102), (78, 90, 88), (238, 234, 246)),
    "Troll Caves": ((54, 76, 104), (170, 180, 176), (100, 110, 124), (76, 84, 96), (86, 92, 88), (240, 240, 226)),
    "Orc Steppe": ((172, 104, 88), (252, 204, 132), (188, 128, 94), (170, 122, 78), (182, 146, 82), (255, 236, 170)),
    "Black Keep": ((22, 22, 50), (92, 80, 128), (52, 50, 82), (40, 40, 66), (52, 56, 66), (226, 230, 250)),
    "Dragon Peak": ((40, 32, 66), (206, 110, 98), (96, 66, 88), (72, 50, 68), (92, 72, 82), (255, 196, 150)),
    "Elder Ruins": ((104, 148, 150), (250, 222, 152), (146, 162, 124), (112, 142, 88), (128, 146, 76), (255, 244, 190)),
}


def _village(pixels):
    for x, tall, roof in ((6, 8, (188, 86, 70)), (17, 10, (214, 136, 82)), (112, 9, (188, 86, 70)), (30, 7, (150, 104, 170))):
        pixels.rect(x, 48 - tall, 9, tall, (232, 208, 172))
        for step in range(5):
            pixels.rect(x - 1 + step, 47 - tall - step, 11 - step * 2, 1, roof)
        pixels.rect(x + 2, 50 - tall, 2, 2, (255, 224, 140))
        pixels.rect(x + 6, 44, 2, 4, (96, 66, 56))
    for x in (0, 40, 58, 70, 88, 104, 123):
        pixels.rect(x, 45, 1, 4, (96, 70, 54))
        pixels.disc(x, 42, 3.6, (74, 128, 74))
        pixels.disc(x - 1, 40, 1.8, (118, 168, 92))


def _city(pixels):
    for index, (x, wide, tall) in enumerate(((1, 9, 26), (11, 7, 17), (19, 11, 33), (31, 8, 21), (58, 9, 19), (68, 7, 29), (76, 12, 22), (104, 9, 31), (114, 11, 20))):
        tone = ((206, 200, 206), (178, 190, 204), (226, 206, 178))[index % 3]
        pixels.rect(x, 48 - tall, wide, tall, tone)
        pixels.rect(x + wide - 2, 48 - tall, 2, tall, dim(tone, .84))
        pixels.rect(x - 1, 47 - tall, wide + 2, 1, dim(tone, .7))
        for y in range(50 - tall, 45, 4):
            for column in range(x + 1, x + wide - 2, 3):
                pixels.rect(column, y, 1, 2, (255, 226, 140) if (column + y) % 5 else (98, 122, 156))
    pixels.rect(23, 9, 3, 6, (92, 150, 116))
    pixels.rect(24, 5, 1, 4, (232, 206, 130))
    for x in (43, 50, 92, 99):
        _pine(pixels, x, 48, 13, (52, 112, 84))


def _pine(pixels, x, feet, tall, tone):
    pixels.rect(x, feet - 2, 1, 2, (84, 62, 52))
    for step in range(tall - 1):
        reach = (step % 4 + 1) * (.6 + step / tall)
        for dx in range(round(-reach), round(reach) + 1):
            pixels.dot(x + dx, feet - tall + step, tone if dx <= 0 else dim(tone, .84))


def _woods(pixels):
    for index in range(26):
        _pine(pixels, index * 5 + index * 7 % 4 - 1, 48, 13 + index * 11 % 14, mix((38, 84, 58), (74, 124, 70), index * 5 % 7 / 7))
    for x in (34, 70, 98):
        # Huts that lean, and lanterns that were certainly bought.
        pixels.rect(x, 40, 9, 8, (134, 98, 68))
        for step in range(5):
            pixels.rect(x - 2 + step, 39 - step, 13 - step * 2, 1, (120, 156, 74))
        pixels.rect(x + 3, 43, 3, 5, (62, 46, 42))
        pixels.rect(x + 7, 42, 1, 2, (255, 226, 130))
        pixels.disc(x + 7.5, 43, 3, (255, 214, 110), .3, soft=True)


def _barrow(pixels):
    for x, size in ((14, 13), (52, 9), (90, 15)):
        for step in range(size // 2 + 2):
            reach = size * math.sin(math.pi / 2 * (step + 1) / (size // 2 + 2))
            pixels.rect(x - reach, 48 - size // 2 - 2 + step, reach * 2, 1, (88, 98, 96) if step else (118, 128, 118))
    for index in range(17):
        x, tall = index * 8 + index * 5 % 3, 4 + index * 3 % 4
        pixels.rect(x, 48 - tall, 4, tall, (150, 148, 166))
        pixels.rect(x + 1, 47 - tall, 2, 1, (176, 174, 188))
        if index % 4 == 1:
            pixels.rect(x + 1, 43 - tall, 1, 5, (176, 174, 188))
            pixels.rect(x, 44 - tall, 3, 1, (176, 174, 188))
    for x, turn in ((38, 1), (108, -1)):
        pixels.rect(x, 26, 2, 22, (54, 46, 62))
        for step in range(9):
            pixels.rect(x + turn * step, 30 - step * .8, 2, 1, (54, 46, 62))
            pixels.rect(x - turn * step * .8, 35 - step * .7, 2, 1, (54, 46, 62))
    for y in (44, 46):
        pixels.rect(0, y, WIDTH, 1, (206, 196, 220), .22)


def _caves(pixels):
    for x in range(WIDTH):
        top = 10 + 34 * (abs(x - 62) / 66) ** 1.3 + 1.6 * math.sin(x * .7) + 1.2 * math.sin(x * 1.7)
        for y in range(max(0, round(top)), 48):
            pixels.rows[y][x] = mix((126, 128, 136), (62, 64, 78), clamp((y - top) / 34 + .12 * math.sin(x * .5 + y * .4)))
        pixels.rect(x, top, 1, 1, (152, 172, 130))
    for x, wide, tall in ((63, 13, 19), (24, 6, 9), (101, 7, 10)):
        for step in range(tall):
            half = wide * math.sin(math.acos(1 - (step + 1) / tall)) if step < tall * .6 else wide * .92
            pixels.rect(x - half, 48 - tall + step, half * 2, 1, (24, 24, 34))
    for x, y in ((58, 38), (60, 38), (67, 41), (69, 41), (25, 43), (27, 43)):
        pixels.dot(x, y, (170, 250, 190))


def _steppe(pixels):
    for x, size, tone in ((10, 9, (196, 92, 62)), (34, 7, (150, 108, 72)), (66, 11, (196, 92, 62)), (92, 7, (214, 150, 82)), (114, 9, (150, 108, 72))):
        for step in range(size + 3):
            reach = size * (step + 1) / (size + 3)
            pixels.rect(x - reach, 45 - size + step, reach * 2 + 1, 1, tone if step % 4 else dim(tone, .8))
        pixels.rect(x - 1, 44, 3, 4, (62, 40, 40))
        pixels.rect(x - 1, 42 - size, 1, 3, (96, 66, 52))
        pixels.rect(x + 1, 42 - size, 1, 3, (96, 66, 52))
    for x in (22, 50, 80, 104):
        pixels.rect(x, 26, 1, 22, (96, 66, 52))
        pixels.rect(x + 1, 27, 6, 5, (180, 54, 52))
        pixels.rect(x + 3, 28, 2, 2, (246, 220, 180))
    for x in range(0, WIDTH, 3):
        pixels.rect(x, 46 + x % 2, 1, 2, (222, 184, 100))


def _keep(pixels):
    dark, edge = (44, 42, 64), (74, 70, 102)
    for index in range(40):
        pixels.dot(index * 47 % WIDTH, index * index * 7 % 24, (220, 224, 250), .3 + index % 4 * .15)
    for x, wide, tall in ((36, 54, 20), (30, 11, 32), (84, 11, 32), (54, 18, 40)):
        pixels.rect(x, 48 - tall, wide, tall, dark)
        pixels.rect(x, 48 - tall, 1, tall, edge)
        for column in range(x, x + wide, 4):
            pixels.rect(column, 46 - tall, 2, 2, dark)
            pixels.dot(column, 46 - tall, edge)
    for x, y in ((34, 24), (88, 24), (59, 17), (66, 17), (62, 26), (44, 36), (76, 36)):
        pixels.rect(x, y, 2, 4, (255, 206, 120))
        pixels.disc(x + 1, y + 2, 4, (255, 190, 110), .22, soft=True)
    for step in range(12):
        half = 5 if step > 3 else 2 + step
        pixels.rect(63 - half, 36 + step, half * 2, 1, (22, 20, 34))
    for x in (46, 79):
        pixels.rect(x, 30, 3, 9, (128, 86, 170))
    for x in (8, 18, 106, 118):
        _pine(pixels, x, 48, 15 + x % 5, (34, 38, 56))


def _peak(pixels):
    for x in range(WIDTH):
        top = 3 + 44 * (abs(x - 76) / 74) ** .95 + 2 * math.sin(x * .5) + 1.3 * math.sin(x * 1.3)
        for y in range(max(0, round(top)), 48):
            pixels.rows[y][x] = (232, 234, 246) if y < 13 + 3 * math.sin(x * .7) else mix((116, 78, 90), (54, 40, 56), clamp((y - top) / 40 + .1 * math.sin(x * .4 + y * .3)))
    # A light at the top. It goes on and off, very slowly, as if breathing.
    pixels.disc(76, 6, 8, (255, 140, 76), .5, soft=True)
    x, side = 78.0, 1
    for y in range(47, 12, -1):
        x += side * (.6 + y / 24)
        side = (-1 if x > 77 else 1) if abs(x - 77) > 1 + y / 5 else side
        pixels.rect(x, y, 2, 1, (196, 146, 130), .7)
    for x in (8, 20, 118):
        pixels.rect(x, 42, 1, 6, (76, 50, 52))
        pixels.rect(x - 2, 40, 5, 3, (240, 206, 110))


def _ruins(pixels):
    stone, light = (196, 172, 120), (232, 210, 154)
    for x, tall in ((6, 22), (18, 13), (30, 25), (46, 25), (80, 27), (96, 27), (110, 16), (120, 21)):
        pixels.rect(x, 48 - tall, 5, tall, stone)
        pixels.rect(x, 48 - tall, 1, tall, light)
        pixels.rect(x - 1, 47 - tall, 7, 2, light)
        for y in range(50 - tall, 47, 5):
            pixels.rect(x + 1, y, 4, 1, dim(stone, .84))
            pixels.rect(x + (y + x) % 4, y + 1, 2, 2, (98, 146, 78))
    pixels.rect(28, 20, 25, 3, stone)
    pixels.rect(28, 20, 25, 1, light)
    pixels.rect(78, 18, 25, 3, stone)
    pixels.rect(78, 18, 25, 1, light)
    for x, y, size in ((14, 43, 4), (62, 39, 7), (70, 43, 5), (106, 43, 4)):
        pixels.rect(x, y, 2, 48 - y, (110, 84, 60))
        pixels.disc(x, y - 1, size, (92, 140, 74))
        pixels.disc(x - 1, y - 3, size * .55, (140, 182, 96))


PLACES = {"Newfair": _village, "Evergreen City": _city, "Goblin Woods": _woods, "Barrow Field": _barrow, "Troll Caves": _caves, "Orc Steppe": _steppe, "Black Keep": _keep, "Dragon Peak": _peak, "Elder Ruins": _ruins}


@lru_cache(maxsize=2)
def _place(origin="Newfair"):
    """The land behind the station, the track and an empty platform."""
    origin = origin if origin in LOOKS else "Newfair"
    top, low, far, near, grass, light = LOOKS[origin]
    pixels = Pixels(WIDTH, HEIGHT * 2)
    for y in range(HEIGHT * 2):
        band = round(clamp(y / 44) * 12) / 12
        pixels.rows[y] = [mix(top, low, band ** 1.3)] * WIDTH
    for size, alpha in ((9, .16), (7, .28), (4.5, 1)):
        pixels.disc(96, 25 if origin != "Black Keep" else 12, size, light, alpha)
    for tone, base, swing, pace, phase in ((far, 32, 7, .045, .4), (near, 39, 4, .08, 2.4)):
        for x in range(WIDTH):
            crest = round(base - swing * (math.sin(x * pace + phase) + .5 * math.sin(x * pace * 2.3)) * .6)
            pixels.rect(x, crest, 1, RAIL - crest, tone)
    PLACES[origin](pixels)
    pixels.rect(0, 48, WIDTH, 6, grass)
    pixels.rect(0, RAIL, WIDTH, 1, (170, 164, 168))
    for x in range(0, WIDTH, 5):
        pixels.rect(x, RAIL + 1, 3, 1, (92, 66, 54))
    pixels.rect(0, RAIL + 2, WIDTH, 1, (74, 62, 62))
    for x in range(WIDTH):
        for y in range(56, 65):
            slab = (x + (y - 56) // 3 * 7) % 16 == 0 or (y - 56) % 3 == 2
            pixels.rows[y][x] = (228, 196, 110) if y == 56 else dim((150, 134, 138), .84 if slab else 1 - (y - 57) * .03)
    return pixels


@lru_cache(maxsize=1)
def _furniture():
    """What stands on the platform, in front of the train."""
    pixels = Pixels(WIDTH, HEIGHT * 2)
    for x in (12, 112):
        pixels.rect(x, 26, 1, 33, (58, 56, 72))
        pixels.rect(x - 2, 24, 5, 2, (58, 56, 72))
        pixels.rect(x - 1, 26, 3, 3, (255, 232, 160))
        pixels.rect(x - 1, 58, 3, 1, (58, 56, 72))
    pixels.rect(86, 53, 18, 1, (164, 112, 70))
    pixels.rect(86, 49, 18, 2, (150, 100, 64))
    for x in (87, 102):
        pixels.rect(x, 49, 1, 10, (70, 58, 62))
    pixels.rect(72, 54, 8, 5, (150, 92, 62))
    pixels.rect(72, 54, 8, 1, (186, 122, 82))
    pixels.rect(75, 52, 2, 2, (110, 70, 52))
    return pixels


def _wheel(pixels, x, y, size, turn, tone=(70, 66, 80)):
    pixels.disc(x, y, size, tone)
    pixels.disc(x, y, size - 1.2, dim(tone, .6))
    for spoke in range(3):
        angle = turn + spoke * math.pi / 3
        for reach in range(-int(size - 1), int(size)):
            pixels.dot(x + math.cos(angle) * reach, y + math.sin(angle) * reach, (170, 164, 176), .8)
    pixels.dot(x, y, BRASS)


def _carriage(pixels, left, rider=None):
    """One carriage from its left end. Returns the columns of its doorway."""
    left = round(left)
    if left > WIDTH + 4 or left < -70:
        return
    pixels.rect(left + 1, 24, 62, 2, (108, 66, 58))
    pixels.rect(left, 26, 64, 2, (150, 100, 76))
    pixels.rect(left + 1, 28, 62, 21, RED)
    pixels.rect(left + 1, 38, 62, 1, BRASS)
    pixels.rect(left + 1, 45, 62, 4, dim(RED, .7))
    for x in (left + 1, left + 62):
        pixels.rect(x, 28, 1, 21, dim(RED, .6))
    for x, wide in ((4, 8), (15, 8), (25, 6), (50, 9)):
        pixels.rect(left + x - 1, 29, wide + 2, 9, BRASS)
        pixels.rect(left + x, 30, wide, 7, (255, 228, 158))
        pixels.rect(left + x, 30, wide, 1, (255, 246, 208))
    if rider is not None:
        rider(pixels, left)
    start, end = left + 34, left + 45
    pixels.rect(start - 1, 27, end - start + 3, 23, BRASS)
    pixels.rect(start, 28, end - start + 1, 21, (110, 72, 56))
    pixels.rect(start, 28, end - start + 1, 3, (255, 224, 150))
    for y in range(31, 49):
        pixels.rect(start, y, end - start + 1, 1, mix((236, 186, 118), (128, 82, 60), (y - 31) / 18))
    return start, end


def _doors(pixels, start, end, open_):
    half = (end - start + 1) / 2
    shut = round(half * (1 - open_))
    for step in range(shut):
        for x in (start + step, end - step):
            pixels.rect(x, 28, 1, 21, (196, 82, 72) if step else (214, 104, 86))
            if 1 < step < 5:
                pixels.rect(x, 31, 1, 6, (255, 232, 168))


def _engine(pixels, left, turn):
    left = round(left)
    if left > WIDTH + 4:
        return
    dark, mid = (52, 56, 74), (78, 86, 110)
    pixels.rect(left, 24, 15, 25, mid)
    pixels.rect(left - 1, 22, 17, 2, (150, 66, 60))
    pixels.rect(left + 3, 28, 8, 8, (255, 214, 130))
    for y in range(31, 47):
        shade = 1.25 - abs(y - 35) * .07
        pixels.rect(left + 15, y, 27, 1, dim(mid, shade))
    for x in (left + 20, left + 29, left + 38):
        pixels.rect(x, 31, 1, 16, BRASS)
    pixels.rect(left + 42, 32, 2, 14, dark)
    pixels.rect(left + 33, 21, 5, 10, dark)
    pixels.rect(left + 32, 20, 7, 2, (150, 66, 60))
    pixels.rect(left + 23, 27, 5, 4, BRASS)
    pixels.rect(left + 42, 28, 4, 4, BRASS)
    pixels.disc(left + 45, 30, 7, (255, 236, 170), .5, soft=True)
    pixels.rect(left, 47, 44, 2, (150, 66, 60))
    for step in range(5):
        pixels.rect(left + 43, 48 + step, 1 + step, 1, (150, 66, 60))
    for x, size in ((left + 7, 4), (left + 20, 5), (left + 32, 5)):
        _wheel(pixels, x, RAIL - size + 1, size, turn)
    swing = math.sin(turn) * 2
    pixels.rect(left + 18, RAIL - 5 + swing, 17, 1, (206, 206, 216))


def train_place(t):
    """Pixels the train is away from its stop, and how fast it goes from 0 to 1."""
    if t < STOP:
        part = t / STOP
        return -190 * (1 - part) ** 2, 1 - part
    if t < LEAVE:
        return 0.0, 0.0
    since = t - LEAVE
    return 34 * since * since, min(1, since / 2)


def _steam(pixels, x, y, clock, power, *, count=7, wind=0.0):
    for index in range(count):
        life = (clock * .8 + index / count) % 1
        size = 1.5 + life * 5
        pixels.disc(x - wind * life * 22 + math.sin(index * 2.1 + life * 3) * 2, y - life * 15, size, (246, 240, 236), (1 - life) * .5 * power)


def station_canvas(t, clock, stops, goal="Evergreen City", origin="Newfair"):
    """One moment on the platform. t runs from 0 to SECONDS."""
    pixels = _place(origin).copy()
    for index in range(3):
        # Birds cross the evening sky.
        x, y = (clock * 7 + index * 9) % 170 - 20, 12 + index * 3 + math.sin(clock * 2 + index) * 1.5
        flap = int(clock * 5 + index) % 2
        for dx in (-2, -1, 1, 2):
            pixels.dot(x + dx, y - (abs(dx) == 2) * (1 if flap else -1), (70, 70, 96))
    away, pace = train_place(t)
    turn = away / 4.5
    open_ = ease_both(span(t, OPEN, OPEN + .3)) * (1 - ease_both(span(t, CLOSE, CLOSE + .3)))
    shake = math.sin(clock * 21) * .4 * pace
    walked = ease_both(span(t, WALK, INSIDE))
    step_up = span(t, INSIDE, INSIDE + .35)
    layer = Pixels(WIDTH, HEIGHT * 2)
    base = away + shake

    def rider(target, left):
        """Seated by the window once the doors have closed."""
        if t < CLOSE + .25:
            return
        ghost = Pixels(WIDTH, HEIGHT * 2)
        art.draw_hero(ghost, left + 14, 50, stops, "stand", clock=clock, hand=(10, 13))
        for y in range(30, 37):
            for x in range(left + 15, left + 23):
                if 0 <= x < WIDTH and ghost.rows[y][x] is not None:
                    target.rows[y][x] = ghost.rows[y][x]

    behind = _carriage(pixels, base - 58)
    if behind:
        _doors(pixels, *behind, 0)
    for left in (base - 58, base + 9):
        for x in (8, 17, 47, 56):
            _wheel(pixels, left + x, RAIL - 2, 3, turn)
        pixels.rect(left + 62, 46, 6, 2, (60, 56, 68))
    doors = _carriage(pixels, base + 9, rider)
    if doors:
        if WALK < t < CLOSE + .3 and walked >= 1:
            # Inside the frame the hero is only seen through the open door.
            art.draw_hero(layer, 42 + step_up, FEET - 6 - 4 * step_up, stops, clock=clock, hand=(12, 13))
            for y in range(28, 49):
                for x in range(max(0, doors[0]), min(WIDTH, doors[1] + 1)):
                    if layer.rows[y][x] is not None:
                        pixels.rows[y][x] = layer.rows[y][x]
        _doors(pixels, *doors, open_)
    _engine(pixels, base + 77, turn)
    chimney = base + 77 + 35
    if chimney < WIDTH + 30:
        _steam(pixels, chimney, 19, clock, .5 + .5 * pace, wind=pace if t < STOP else pace * .8)
    burst = math.sin(math.pi * span(t, STOP - .45, STOP + 1.1)) + .8 * math.sin(math.pi * span(t, LEAVE - .35, LEAVE + .9))
    if burst > .02:
        # Brakes let go of a cloud that rolls over the platform.
        for index in range(13):
            life = (clock * .7 + index * .37) % 1
            x = 20 + index * 8 + away * (t > STOP)
            pixels.disc(x + math.sin(index * 1.7) * 5, 55 - life * 7, 3 + life * 5, (244, 240, 240), burst * (1 - life) * .5)
    front = _furniture()
    for y, row in enumerate(front.rows):
        for x, color in enumerate(row):
            if color is not None:
                pixels.rows[y][x] = color
    for x in (12, 112):
        pixels.disc(x, 27, 8, (255, 224, 150), .3, soft=True)
    if walked < 1:
        x, stride = 24 + 18 * walked, 0 < walked < 1
        feet = FEET - round(4 * span(walked, .7, 1))
        pixels.rect(x, FEET, 12, 1, (20, 18, 26), .35)
        look = t > .8 and t < 1.3
        art.draw_hero(pixels, x, feet - (1 if look else 0), stops, "stride" if stride and int(clock * 8) % 2 else "stand", clock=clock,
                      hand=(12, 9 if look else 13))
    for y in range(65, HEIGHT * 2):
        pixels.rows[y] = [(34, 22, 26)] * WIDTH
    pixels.rows[65] = [(150, 108, 62)] * WIDTH
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    canvas.center(34, 1, WIDTH, f"{origin} station", mix(INK, GOLD, .3), True)
    words = "The evening express rolls in" if t < STOP else f"All aboard for {goal}" if t < CLOSE else "Doors closing" if t < LEAVE else f"Next stop, {goal}"
    canvas.center(35, 1, WIDTH, words, (255, 214, 146), True)
    canvas.center(36, 1, WIDTH, "› press any key to skip ahead ‹", (150, 120, 108))
    if t < .35 or t > SECONDS - .5:
        canvas.fade(ease_out(span(t, 0, .35)) if t < 1 else 1 - ease_in(span(t, SECONDS - .5, SECONDS)), (12, 12, 17))
    return canvas


def cues():
    """(second, sound, pitch) for the platform."""
    return [(0, "scene_platform", 1), (OPEN, "scene_slide", 1), (CLOSE, "scene_slide", .92), (LEAVE - .45, "scene_depart", 1)]
