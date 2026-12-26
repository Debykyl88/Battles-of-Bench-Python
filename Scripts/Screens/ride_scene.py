"""The train ride: a moving landscape seen from a lamplit carriage."""
from functools import lru_cache
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.canvas import (
    GOLD, HEIGHT, INK, WIDTH, Canvas, Pixels, bake, clamp, dim, ease_both, mix, span,
)

SECONDS, LENGTH = 12.0, 640
# Window opening in pixels, and the height where the ground begins.
LEFT, TOP, RIGHT, BOTTOM, GROUND = 8, 5, 118, 47, 38
# Share of the track where each stretch begins.
MEADOW, FOREST, LAKE, TUNNEL, HILLS, CITY = 0, .17, .36, .53, .63, .8
STRETCHES = ((MEADOW, "Newfair meadows"), (FOREST, "Goblin Woods"), (LAKE, "Mirror Lake"), (TUNNEL, "Troll Tunnel"), (HILLS, "Black Keep hills"), (CITY, "Evergreen City"))
# (moment, sky top, sky bottom, far ridge, near ridge, ground)
DAY = (
    (0, (92, 156, 206), (220, 220, 196), (128, 158, 160), (98, 142, 104), (104, 148, 78)),
    (.3, (96, 128, 186), (246, 196, 132), (128, 116, 142), (74, 112, 88), (78, 116, 66)),
    (.5, (84, 76, 142), (250, 148, 104), (110, 82, 122), (70, 70, 98), (62, 82, 70)),
    (.68, (40, 42, 92), (172, 92, 124), (66, 58, 100), (46, 48, 78), (46, 62, 62)),
    (.85, (14, 20, 48), (46, 62, 104), (30, 42, 72), (24, 40, 58), (28, 50, 50)),
    (1, (12, 16, 40), (34, 56, 94), (26, 38, 66), (22, 38, 54), (28, 50, 50)),
)
HOUSE = bake(("...rr...", "..rrrr..", ".rrrrrr.", "rrrrrrrr", ".wwwwww.", ".wywwkw.", ".wwwwkw."),
             (("r", (188, 86, 70)), ("w", (232, 208, 172)), ("y", (255, 222, 130)), ("k", (92, 64, 54))))
COW = bake((".....kk.", "wwkwwwkk", "wwwwkw..", "w.w..w.."), (("w", (238, 234, 226)), ("k", (52, 46, 48))))


def seconds(end=1.0, begin=0.0):
    """A nearer station takes less time, but there is always something to see."""
    return SECONDS * (.4 + .6 * abs(end - begin))


def distance(part, end=1.0, begin=0.0):
    """Where on the whole track the train is: pull away at begin, cruise, then brake into the station at end."""
    return begin + (end - begin) * _progress(part)


def _progress(part):
    start, brake = .16, .82
    pace = 1 / (start / 2 + (brake - start) + (1 - brake) * .42)
    if part < start:
        return pace * part * part / start / 2
    if part < brake:
        return pace * (start / 2 + part - start)
    u = (part - brake) / (1 - brake)
    return min(1.0, pace * (start / 2 + brake - start + (1 - brake) * (u - .58 * u * u)))


def speed(part):
    return clamp((_progress(min(1, part + .004)) - _progress(part)) / .004 / 1.2)


def stretch(where):
    return next(name for begin, name in reversed(STRETCHES) if where >= begin)


@lru_cache(maxsize=64)
def _colors(step):
    """The hour outside. Few steps keep the whole sky from changing every frame."""
    moment = step / 48
    for before, after in zip(DAY, DAY[1:]):
        if moment <= after[0]:
            u = (moment - before[0]) / (after[0] - before[0])
            return tuple(mix(a, b, u) for a, b in zip(before[1:], after[1:]))
    return DAY[-1][1:]


@lru_cache(maxsize=1)
def _roadside():
    """Everything beside the track as (kind, position, size), in travel order."""
    rng = random.Random(5)
    things = []
    x = 8
    while x < LENGTH + WIDTH + 60:
        at = (x - 64) / LENGTH
        if at < FOREST - .03:
            kind = rng.choice(("house", "house", "tree", "cow", "fence", "tree"))
            things.append((kind, x, rng.uniform(.8, 1.2)))
            x += rng.randrange(9, 17)
        elif at < LAKE - .02:
            things.append(("pine", x, rng.uniform(.75, 1.5)))
            x += rng.randrange(3, 7)
        elif at < TUNNEL - .02:
            things.append(("boat" if rng.random() < .3 else "reed", x, rng.uniform(.8, 1.2)))
            x += rng.randrange(14, 26)
        elif at < CITY - .02:
            things.append((rng.choice(("pine", "rock", "pine", "lamp")), x, rng.uniform(.6, 1.1)))
            x += rng.randrange(8, 16)
        else:
            things.append(("block", x, rng.uniform(.55, 1.35)))
            x += rng.randrange(7, 12)
    return tuple(things)


def _view(part, clock, end=1.0, begin=0.0):
    """The world outside the glass."""
    where = distance(part, end, begin)
    # The city is part of the skyline long before the train reaches it.
    top, low, far, near, ground = _colors(round(where * 48))
    pixels = Pixels(WIDTH, BOTTOM + 1)
    dark = span(where, .6, .85)
    for y in range(TOP, GROUND):
        # Broad bands of color, like a painted sky.
        pixels.rows[y] = [mix(top, low, (round(clamp((y - TOP) / (GROUND - TOP)) * 11) / 11) ** 1.3)] * WIDTH
    if dark > 0:
        for index in range(40):
            twinkle = .5 + .5 * math.sin(clock * 1.7 + index * 2.1)
            pixels.dot(9 + index * 47 % 109, 6 + index * 13 % 20, (232, 236, 255), dark * (.35 + .5 * twinkle))
    sun_y = 13 + 34 * where
    if sun_y < GROUND + 5:
        for size, alpha in ((8, .16), (6, .26), (4, 1)):
            pixels.disc(84, sun_y, size, mix((255, 246, 206), (255, 150, 96), where * 1.7), alpha)
    if dark > 0:
        moon = 34 - 16 * dark
        pixels.disc(30, moon, 6, (180, 196, 236), .16 * dark)
        pixels.disc(30, moon, 3.4, (232, 236, 246), dark)
        pixels.disc(29, moon + 1, 1, (200, 206, 224), dark)
    travelled = where * LENGTH
    for index in range(5):
        x = (index * 41 + 20 - travelled * .07 - clock * .8) % 170 - 24
        tone = mix(low, (255, 255, 255), .3)
        for dx, size in ((0, 2), (4, 3), (9, 2.4), (13, 1.5)):
            pixels.disc(x + dx, 10 + index * 7 % 13 - (size > 2), size, tone, .55)
    for shift, color, base, swing, pace, phase in ((.16, far, 25, 8, .045, .4), (.42, near, 32, 5, .075, 2.2)):
        for x in range(LEFT, RIGHT + 1):
            world = x + travelled * shift
            wave = math.sin(world * pace + phase) + .5 * math.sin(world * pace * 2.3 + 1) + .25 * abs(math.sin(world * pace * 5.1))
            crest = round(base - swing * wave * .6)
            for y in range(max(TOP, crest), GROUND):
                pixels.rows[y][x] = color
    if where > .58:
        # Towers rise over the last ridge.
        for index in range(26):
            x = 150 + index * 7 - (where - .58) * 430
            if not LEFT - 8 < x < RIGHT + 2:
                continue
            tall = 9 + index * 37 % 17
            pixels.rect(x, GROUND - tall, 6, tall, mix(far, (30, 66, 72), .6))
            for wy in range(GROUND - tall + 2, GROUND - 2, 3):
                if (index * 7 + wy) % 5 < 3:
                    pixels.dot(x + 1 + (index + wy) % 4, wy, (250, 232, 160), .8)

    lake = LAKE - .03, TUNNEL - .02
    offset = travelled + 0
    for x in range(LEFT, RIGHT + 1):
        at = (x + offset - 64) / LENGTH
        water = lake[0] < at < lake[1]
        for y in range(GROUND, BOTTOM + 1):
            if water:
                mirror = pixels.rows[max(TOP, 2 * GROUND - y - 1 - (y - GROUND))][x]
                ripple = math.sin((x + offset) * .5 + y * 2.1 + clock * 2) > .55
                pixels.rows[y][x] = mix(mix(mirror, (40, 70, 110), .4), (255, 230, 200), .14 if ripple else 0)
            else:
                pixels.rows[y][x] = ground if y > GROUND else mix(ground, (255, 255, 230), .16)
    for kind, world, size in _roadside():
        x = world - offset
        if not LEFT - 14 < x < RIGHT + 14:
            continue
        shade = mix((255, 255, 255), (70, 80, 130), clamp(where * 1.15) * .8)
        tint = lambda color: (color[0] * shade[0] // 255, color[1] * shade[1] // 255, color[2] * shade[2] // 255)
        if kind == "house":
            pixels.sprite(HOUSE, x - 4, GROUND - 6)
        elif kind == "cow":
            pixels.sprite(COW, x, GROUND - 1)
        elif kind == "fence":
            for post in range(4):
                pixels.rect(x + post * 4, GROUND - 2, 1, 4, tint((206, 180, 138)))
            pixels.rect(x, GROUND - 1, 13, 1, tint((206, 180, 138)))
        elif kind == "tree":
            pixels.rect(x, GROUND - 5, 2, 6, tint((110, 78, 56)))
            pixels.disc(x + .5, GROUND - 9, 4.4 * size, tint((86, 144, 72)))
            pixels.disc(x - 1, GROUND - 11, 2, tint((132, 182, 96)))
        elif kind == "pine":
            tall = round(15 * size)
            tone = tint((40, 92, 64)) if world % 2 else tint((54, 112, 72))
            pixels.rect(x, GROUND, 1, 2, tint((92, 66, 50)))
            for step in range(tall):
                reach = (step % 5 + 1 + step // 3) * .55
                for dx in range(round(-reach), round(reach) + 1):
                    pixels.dot(x + dx, GROUND - tall + step, tone if dx <= 0 else dim(tone, .82))
        elif kind == "reed":
            for dx in range(3):
                pixels.line(x + dx * 2, GROUND + 3, x + dx * 2 + 1, GROUND - 2 - dx % 2 * 2, tint((108, 122, 72)))
        elif kind == "boat":
            pixels.rect(x, GROUND + 3, 9, 1, tint((150, 92, 62)))
            pixels.rect(x + 1, GROUND + 4, 7, 1, tint((112, 68, 50)))
            for step in range(8):
                pixels.rect(x + 4, GROUND - 5 + step, max(1, step // 2 + 1), 1, tint((246, 236, 216)))
        elif kind == "rock":
            for step in range(4):
                pixels.rect(x - step, GROUND - 3 + step, 3 + step * 2, 1, tint((132, 132, 142)))
        elif kind == "lamp":
            pixels.rect(x, GROUND - 7, 1, 8, (52, 54, 70))
            pixels.disc(x, GROUND - 8, 4, (255, 214, 130), .3, soft=True)
            pixels.dot(x, GROUND - 8, (255, 232, 170))
        elif kind == "block":
            tall, wide = round(24 * size), 6 + world % 3
            tone = (36, 66, 80) if world % 2 else (28, 56, 74)
            pixels.rect(x, GROUND - tall, wide, tall + 2, tone)
            pixels.rect(x, GROUND - tall, wide, 1, (104, 214, 176))
            for wy in range(GROUND - tall + 2, GROUND, 2):
                for wx in range(1, wide - 1, 2):
                    if (world + wy * 3 + wx * 5) % 7 < 4:
                        pixels.dot(x + wx, wy, (255, 236, 164) if (world + wy) % 3 else (150, 244, 214))
            if world % 4 == 0:
                # Every other roof in Evergreen grows a tree.
                pixels.disc(x + wide / 2, GROUND - tall - 2, 2.4, (72, 150, 92))
    fast = speed(part)
    if fast > .3:
        for index in range(14):
            # Trackside gravel blurs past at the bottom of the glass.
            x = (index * 29 - travelled * 2.6) % 124
            pixels.rect(x, BOTTOM - index % 3, 3 + round(5 * fast), 1, mix(ground, (20, 22, 30), .45), .8 * fast)
    if lake[0] - .04 < where < lake[1]:
        # Bridge girders flash between the train and the water.
        for index in range(12):
            x = index * 46 - (travelled * 1.9) % 46
            at = (x + offset - 64) / LENGTH
            if lake[0] < at < lake[1] and x < RIGHT:
                pixels.rect(x, TOP, 2, BOTTOM - TOP + 1, (58, 46, 58))
                for step in range(0, 44, 1):
                    pixels.dot(x + step, BOTTOM - 1 - abs(22 - step) * .5, (58, 46, 58))
    inside = _tunnel(where)
    if inside > 0:
        for y in range(TOP, BOTTOM + 1):
            row = pixels.rows[y]
            for x in range(LEFT, RIGHT + 1):
                row[x] = mix(row[x], (17, 16, 23) if (y // 6 + (x + round(travelled * 2)) // 11) % 2 else (21, 20, 28), inside)
        for index in range(3):
            x = index * 62 - (travelled * 2.4) % 62
            for step in range(9):
                pixels.disc(x + step, 14, 2.4 - step * .2, (255, 206, 122), inside * (.85 - step * .08))
    return pixels


def _tunnel(where):
    return ease_both(span(where, TUNNEL, TUNNEL + .012)) * (1 - ease_both(span(where, HILLS - .012, HILLS)))


@lru_cache(maxsize=1)
def _carriage():
    """The carriage wall with an empty window. Transparent where the glass is."""
    pixels = Pixels(WIDTH, HEIGHT * 2)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            if LEFT <= x <= RIGHT and TOP <= y <= BOTTOM:
                corner_x, corner_y = min(x - LEFT, RIGHT - x), min(y - TOP, BOTTOM - y)
                if corner_x + corner_y >= 4:
                    continue
            if y < 52:
                tone = (92, 52, 46) if x % 12 else (74, 40, 38)
            elif y == 52 or y == 53:
                tone = (196, 148, 82) if y == 52 else (138, 98, 58)
            else:
                tone = (62, 36, 38) if (x + 4) % 14 else (50, 28, 32)
            pixels.rows[y][x] = tone
    brass, shade = (222, 178, 102), (150, 108, 62)
    for y in range(TOP - 2, BOTTOM + 3):
        for x in range(LEFT - 2, RIGHT + 3):
            if pixels.rows[y][x] is not None:
                corner_x = min(x - LEFT, RIGHT - x) + 2
                corner_y = min(y - TOP, BOTTOM - y) + 2
                edge = corner_x < 2 or corner_y < 2 or corner_x + corner_y < 8
                if edge and corner_x + corner_y >= 2:
                    pixels.rows[y][x] = brass if corner_x < 1 or corner_y < 1 else shade
    # Curtains gathered at both sides, below a valance.
    for side in (0, 1):
        for y in range(TOP, BOTTOM + 1):
            reach = 11 - round(5 * math.sin(clamp((y - TOP) / 30) * math.pi / 2)) if y < TOP + 30 else 6 + (y - TOP - 30) // 5
            for step in range(reach):
                x = LEFT + step if side == 0 else RIGHT - step
                fold = (178, 60, 66) if step % 3 == 0 else (150, 46, 56) if step % 3 == 1 else (120, 36, 48)
                pixels.rows[y][x] = (226, 182, 106) if y == TOP + 30 else fold
    for x in range(LEFT, RIGHT + 1):
        for y in range(TOP, TOP + 2 + (x // 4 % 2)):
            pixels.rows[y][x] = (168, 54, 62) if x % 4 else (124, 38, 50)
    # A small table with a lamp, and the bench below the window.
    pixels.rect(4, 57, 36, 8, (112, 42, 52))
    pixels.rect(4, 57, 36, 1, (160, 66, 72))
    pixels.rect(4, 44, 5, 21, (132, 50, 58))
    pixels.rect(4, 44, 5, 1, (178, 78, 80))
    pixels.rect(86, 54, 30, 2, (164, 112, 70))
    pixels.rect(86, 56, 30, 1, (110, 72, 50))
    pixels.rect(99, 57, 3, 8, (110, 72, 50))
    pixels.rect(105, 49, 3, 5, brass)
    pixels.rect(103, 53, 7, 1, shade)
    for step in range(5):
        pixels.rect(104 - step // 2, 44 + step, 5 + step // 2 * 2, 1, (250, 226, 168) if step else (232, 190, 116))
    # A teacup for the journey.
    pixels.rect(91, 51, 5, 3, (236, 238, 242))
    pixels.dot(96, 52, (200, 204, 212))
    pixels.rect(92, 51, 3, 1, (150, 92, 58))
    return pixels


def ride_canvas(part, clock, stops, *, still=False, end=1.0, goal="Evergreen City", tone=(150, 244, 170), begin=0.0, origin="Newfair"):
    """One moment of the journey. part runs from 0 to 1; begin and end are where on the track the stations lie."""
    where, covered = distance(part, end, begin), _progress(part)
    pixels = Pixels(WIDTH, HEIGHT * 2)
    view = _view(part, clock, end, begin)
    pixels.rows[:BOTTOM + 1] = view.rows
    wall = _carriage()
    outside = 1 - .55 * max(span(where, .45, .8), _tunnel(where))
    lamp = 1 - outside
    for target, source in zip(pixels.rows, wall.rows):
        for x, color in enumerate(source):
            if color is not None:
                target[x] = dim(color, .62 + .38 * outside)
    # As the evening comes, the lamp takes over from the window.
    glow = .25 + lamp * .9
    pixels.disc(106, 47, 24, (255, 190, 100), .34 * glow, soft=True)
    pixels.disc(106, 47, 9, (255, 224, 160), .42 * glow, soft=True)
    sway = round(math.sin(clock * 5.2) * .5 * speed(part)) if not still else 0
    for step in range(3):
        # Steam curls from the cup.
        life = (clock * .5 + step / 3) % 1
        pixels.dot(93 + math.sin(life * 6 + step) * 1.4, 50 - life * 6, (240, 240, 244), (1 - life) * .5)
    x, y = art.draw_hero(pixels, 17, 61 + sway, stops, "crouch", clock=clock, hand=(10, 13))
    if _tunnel(where) > .5:
        ghost = Pixels(WIDTH, HEIGHT * 2)
        art.draw_hero(ghost, 26, 46 + sway, stops, "crouch", clock=clock, hand=(10, 13))
        for row in range(TOP + 2, BOTTOM):
            for col in range(LEFT + 12, RIGHT - 12):
                if ghost.rows[row][col]:
                    pixels.dot(col, row, ghost.rows[row][col], .22)
    # The route rests on a calm strip of wood along the bottom.
    for row in range(65, HEIGHT * 2):
        pixels.rows[row] = [(34, 22, 26)] * WIDTH
    pixels.rows[65] = [(150, 108, 62)] * WIDTH
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    first, last = 22, 105
    canvas.right(35, first - 3, origin, (255, 214, 146), True)
    canvas.put(35, last + 3, goal, tone, True)
    reached = first + covered * (last - first)
    for col in range(first, last + 1):
        canvas.put(35, col, "━", mix((206, 130, 80), GOLD, (col - first) / (last - first)) if col <= reached else (84, 66, 62))
    for place, _ in STRETCHES[1:-1]:
        share = (place - begin) / (end - begin) if end != begin else 0
        # Stretches right next to a station would hide it.
        if share <= 0 or min(abs(place - end), abs(place - begin) if begin else 1) < .06 or share >= 1:
            continue
        col = first + round(share * (last - first))
        canvas.put(35, col, "●", GOLD if col <= reached else (112, 88, 80))
    canvas.put(35, first, "●", GOLD, True)
    canvas.put(35, last, "●", GOLD if covered >= .995 else (112, 88, 80), True)
    canvas.put(35, round(reached), "▣", (255, 120, 100), True)
    canvas.center(34, 1, WIDTH, stretch(where) if covered < .985 else "Now arriving", mix(INK, GOLD, .3), True)
    canvas.center(36, 1, WIDTH, "› press any key to nap until we arrive ‹", (150, 120, 108))
    if part < .04 or part > .965:
        canvas.fade(ease_both(span(part, 0, .04)) if part < .5 else 1 - ease_both(span(part, .965, 1)), (12, 12, 17))
    return canvas


def cues(end=1.0, begin=0.0):
    """(moment, sound, pitch) for the whole journey, with moments from 0 to 1."""
    mouth = TUNNEL if end > begin else HILLS
    crossing = lambda place: next(step / 400 for step in range(401) if (distance(step / 400, end, begin) - place) * (end - begin) >= 0)
    marks = [(0, "scene_depart", 1), (.8, "scene_arrive", 1)]
    if min(begin, end) < TUNNEL and max(begin, end) > HILLS:
        marks.append((max(0, crossing(mouth) - .01), "scene_tunnel", 1))
    # The rail sound is as long as a fifth of the full journey, so a short one needs fewer.
    gap = .16 * SECONDS / seconds(end, begin)
    marks += [(.03 + index * gap, "scene_rails", pitch) for index, pitch in enumerate((.94, .97, 1, 1.02, .99)) if .03 + index * gap < .7]
    return sorted(marks)
