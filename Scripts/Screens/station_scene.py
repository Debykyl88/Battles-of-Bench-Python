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


@lru_cache(maxsize=1)
def _place():
    """Hills, the village, the track and an empty platform."""
    pixels = Pixels(WIDTH, HEIGHT * 2)
    for y in range(HEIGHT * 2):
        band = round(clamp(y / 44) * 12) / 12
        pixels.rows[y] = [mix((92, 146, 200), (246, 212, 164), band ** 1.3)] * WIDTH
    for size, alpha in ((9, .16), (7, .28), (4.5, 1)):
        pixels.disc(96, 25, size, (255, 240, 196), alpha)
    for tone, base, swing, pace, phase in (((132, 156, 166), 32, 7, .045, .4), ((98, 140, 108), 39, 4, .08, 2.4)):
        for x in range(WIDTH):
            crest = round(base - swing * (math.sin(x * pace + phase) + .5 * math.sin(x * pace * 2.3)) * .6)
            pixels.rect(x, crest, 1, RAIL - crest, tone)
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
    pixels.rect(0, 48, WIDTH, 6, (104, 148, 78))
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
    pixels = _place().copy()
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
