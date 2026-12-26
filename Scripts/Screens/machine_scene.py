"""The four old machines, drawn large: a beam and its mirrors, stone rings, scales, and a small sky."""
from functools import lru_cache
import math
import random

from Scripts.Ruins.machines import NOTCHES, STEPS
from Scripts.Screens import cave_scene
from Scripts.Screens.canvas import GOLD, HEIGHT, INK, WIDTH, Canvas, Pixels, clamp, dim, draw_title, ease_both, ease_out, hint, lay, mix

WHITE, TALL = (255, 255, 255), HEIGHT * 2
TONE, GREEN, STONE = (255, 214, 130), (140, 240, 178), (150, 130, 98)
MIDDLE, HEART = WIDTH // 2, 34  # the middle of every machine
FIELD = 8  # one field of the light, in pixels
RING_IN, RING_WIDE = 5, 4.2
RING_INKS = ((255, 206, 110), (150, 226, 190), (150, 196, 255), (246, 168, 190))
SKY_X, SKY_Y = 17, 13  # how far stars stand apart


# ------------------------------------------------------------------ the wall

@lru_cache(maxsize=1)
def wall():
    """Warm old stone, with roots that found their own way in."""
    pixels, rng = Pixels(WIDTH, TALL), random.Random(31)
    for y in range(TALL):
        for x in range(WIDTH):
            away = math.hypot((x - MIDDLE) / 1.4, y - HEART) / 56
            pixels.rows[y][x] = mix((104, 84, 58), (26, 24, 26), clamp(away) ** .8)
    for row, y in enumerate(range(0, TALL, 9)):
        for x in range(WIDTH):
            pixels.dot(x, y, (30, 26, 26), .35)
        for x in range(-6 + row % 2 * 9, WIDTH, 18):
            pixels.rect(x, y, 1, 9, (30, 26, 26), .35)
            if rng.random() < .3:
                pixels.rect(x + 1, y + 1, 17, 8, (150, 122, 78), .1)
    for start in (3, 9, 116, 122):
        x = start
        for y in range(rng.randrange(28, 50)):
            x += rng.choice((-1, 0, 0, 1)) * .6
            pixels.dot(x, y, (64, 104, 62))
            if rng.random() < .4:
                pixels.rect(x + rng.choice((-2, 1)), y, 2, 1, rng.choice(((92, 148, 84), (76, 126, 74))))
    return pixels


@lru_cache(maxsize=32)
def _lit_wall(finished, step):
    """The wall with its slow glow, which breathes in a few steps."""
    pixels = wall().copy()
    pixels.disc(MIDDLE, HEART, 46, GREEN if finished else TONE, step / 200, soft=True)
    return pixels


# ----------------------------------------------------------------- the parts

def _corner(machine):
    """The left upper corner of the field of light."""
    return MIDDLE - machine.wide * FIELD // 2, HEART - machine.high * FIELD // 2


def place(machine, index, state=None):
    """The middle of a part in pixels."""
    if machine.kind == "light":
        left, top = _corner(machine)
        x, y = machine.mirrors[index]
        return left + x * FIELD + FIELD // 2, top + y * FIELD + FIELD // 2
    if machine.kind == "rings":
        return MIDDLE, HEART - RING_IN - index * RING_WIDE - 2
    if machine.kind == "scales":
        return _weights(machine, state)[index][:2]
    x, y = machine.places[index]
    return MIDDLE + (x - 2) * SKY_X, HEART + (y - 1) * SKY_Y


def parts(machine):
    """How many parts can be chosen."""
    return len(machine.links) if machine.kind == "rings" else machine.size


def step(machine, chosen, way, state):
    """The next part in a direction: left, right, up or down."""
    count = parts(machine)
    if machine.kind == "rings":
        return max(0, min(count - 1, chosen + (1 if way == "up" else -1)))
    dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[way]
    x, y = place(machine, chosen, state)
    best, found = None, chosen
    for index in range(count):
        px, py = place(machine, index, state)
        ahead, aside = (px - x) * dx + (py - y) * dy, abs((px - x) * dy) + abs((py - y) * dx)
        if ahead > 1 and (best is None or ahead + aside * 2.2 < best):
            best, found = ahead + aside * 2.2, index
    return found


def target(machine, event, state):
    """The part below the mouse, or None."""
    x, y = event.get("x", -99) + .5, event.get("y", -99) * 2 + 1
    if machine.kind == "rings":
        ring = int((math.hypot(x - MIDDLE, y - HEART) - RING_IN) // RING_WIDE)
        return ring if 0 <= ring < len(machine.links) else None
    reach = {"light": 5, "scales": 5, "stars": 8}[machine.kind]
    near = min(range(machine.size), key=lambda index: math.dist((x, y), place(machine, index, state)))
    return near if math.dist((x, y), place(machine, near, state)) <= reach else None


# ----------------------------------------------------------------- the light

def _light(pixels, machine, state, before, t, chosen, clock, won):
    left, top = _corner(machine)
    wide, high = machine.wide * FIELD, machine.high * FIELD
    pixels.rect(left - 3, top - 3, wide + 6, high + 6, (156, 126, 78))
    pixels.rect(left - 2, top - 2, wide + 4, high + 4, (86, 68, 50))
    pixels.rect(left - 1, top - 1, wide + 2, high + 2, (30, 28, 36))
    for y in range(machine.high):
        for x in range(machine.wide):
            pixels.rect(left + x * FIELD, top + y * FIELD, FIELD, FIELD, (44, 42, 52) if (x + y) % 2 else (38, 36, 46))
    beam = machine.beam(state) if t > .5 or before == state else machine.beam(before)
    touched = {(x, y) for x, y, _ in beam}
    # The light travels from the middle of one field to the middle of the next.
    sx, sy, _ = machine.source
    line = [(left - 5, top + sy * FIELD + 4)] + [(left + x * FIELD + 4, top + y * FIELD + 4) for x, y, _ in beam]
    x, y, way = beam[-1]
    if (x, y) in machine._place:
        from Scripts.Ruins.machines import BOUNCE
        way = BOUNCE[(state if t > .5 else before)[machine._place[x, y]]][way]
    if not (0 <= x + STEPS[way][0] < machine.wide and 0 <= y + STEPS[way][1] < machine.high):
        line.append((left + x * FIELD + 4 + STEPS[way][0] * 5, top + y * FIELD + 4 + STEPS[way][1] * 5))
    glow, length = (255, 240, 170) if not won else (190, 255, 206), 0
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        pixels.rect(min(ax, bx) - 1, min(ay, by) - 1, abs(bx - ax) + 3, abs(by - ay) + 3, glow, .16)
        pixels.rect(min(ax, bx), min(ay, by), abs(bx - ax) + 1, abs(by - ay) + 1, glow, .85)
        size = max(abs(bx - ax), abs(by - ay))
        for spot in range(size):
            if (length + spot - clock * 26) % 13 < 1.5:
                pixels.dot(ax + (bx - ax) * spot / size, ay + (by - ay) * spot / size, WHITE)
        length += size
    for x, y in machine.crystals:
        cx, cy, lit = left + x * FIELD + 4, top + y * FIELD + 4, (x, y) in touched
        ink = mix(GREEN, WHITE, .3 + .2 * math.sin(clock * 5)) if lit else (92, 104, 122)
        if lit:
            pixels.disc(cx, cy, 8, GREEN, .35, soft=True)
        for row, half in zip(range(-3, 4), (0, 1, 2, 3, 2, 1, 0)):
            pixels.rect(cx - half, cy + row, half * 2 + 1, 1, mix(ink, dim(ink, .55), clamp((row + 3) / 7)))
        pixels.dot(cx - 1, cy - 1, WHITE, .9 if lit else .4)
    for index, (x, y) in enumerate(machine.mirrors):
        cx, cy, here = left + x * FIELD + 4, top + y * FIELD + 4, index == chosen
        if here:
            pixels.rect(cx - 4, cy - 4, 8, 8, TONE, .22 + .08 * math.sin(clock * 4))
        turn = state[index] if before[index] == state[index] else before[index] + (state[index] - before[index]) * ease_both(t)
        angle = -math.pi / 4 + turn * math.pi / 2
        for spot in range(-7, 8):
            px, py = cx + math.cos(angle) * spot * .5, cy + math.sin(angle) * spot * .5
            pixels.dot(px, py, WHITE if (x, y) in touched and abs(spot) < 3 else mix((186, 214, 232), WHITE, .5 if here else 0))
            pixels.dot(px, py + 1, (92, 106, 128), .8)
    pixels.disc(left - 7, top + sy * FIELD + 4, 3.4, (156, 116, 62))
    pixels.disc(left - 6, top + sy * FIELD + 4, 2, (255, 244, 190))


# ----------------------------------------------------------------- the rings

@lru_cache(maxsize=4)
def _disc(count):
    """(x, y, ring, direction, edge) of every pixel of the stone, ring -1 being the heart."""
    outer, found = round(RING_IN + count * RING_WIDE), []
    for y in range(HEART - outer - 1, HEART + outer + 2):
        for x in range(MIDDLE - outer - 1, MIDDLE + outer + 2):
            away = math.hypot(x - MIDDLE, y - HEART)
            ring, inside = int((away - RING_IN) // RING_WIDE), (away - RING_IN) % RING_WIDE
            if away < RING_IN or ring < count:
                found.append((x, y, -1 if away < RING_IN else ring, math.atan2(x - MIDDLE, HEART - y), 1 if inside < .8 else 2 if inside > RING_WIDE - 1 else 0))
    return tuple(found)


def _rings(pixels, machine, state, before, t, chosen, clock, won):
    count, part = len(machine.links), ease_out(t)
    outer = round(RING_IN + count * RING_WIDE)
    angles = []
    for old, new in zip(before, state):
        way = (new - old + NOTCHES // 2) % NOTCHES - NOTCHES // 2
        angles.append((old + way * part) * math.tau / NOTCHES)
    pixels.disc(MIDDLE, HEART + 1, outer + 3, (54, 44, 36))
    pixels.disc(MIDDLE, HEART, outer + 2, (156, 126, 78))
    dragged = [bool(step) for step in machine.links[chosen]] if chosen is not None else []
    heart = mix((40, 36, 40), GREEN, .75 if won else .16 + .08 * math.sin(clock * 2))
    tones = []
    for ring in range(count):
        # Every ring has two kinds of stone, each with a plain, a dark and a light edge.
        glow = .34 + .06 * math.sin(clock * 4) if ring == chosen else .16 if dragged and dragged[ring] else 0
        kinds = []
        for tone in (mix((130, 114, 92), (102, 88, 76), 0), mix((130, 114, 92), (102, 88, 76), 1)):
            edges = tone, mix(tone, (42, 36, 36), .7), mix(tone, WHITE, .1)
            kinds.append([mix(edge, RING_INKS[ring], glow) if glow else edge for edge in edges])
        tones.append(kinds)
    rows = pixels.rows
    for x, y, ring, turn, edge in _disc(count):
        rows[y][x] = heart if ring < 0 else tones[ring][int((turn - angles[ring]) % math.tau / math.tau * NOTCHES * 2 + .5) % 2][edge]
    for ring, angle in enumerate(angles):
        away = RING_IN + (ring + .5) * RING_WIDE + .2
        x, y, ink = MIDDLE + math.sin(angle) * away, HEART - math.cos(angle) * away, RING_INKS[ring]
        right = state[ring] == 0
        pixels.disc(x, y, 4, ink, .5 if right else .22, soft=True)
        pixels.rect(round(x) - 1, round(y) - 1, 3, 3, mix(ink, WHITE, .3 if right else 0))
        pixels.dot(round(x), round(y), WHITE)
    # The mark that every gem has to reach.
    for row in range(4):
        pixels.rect(MIDDLE - 3 + row, HEART - outer - 7 + row, 7 - row * 2, 1, mix(GREEN, WHITE, .3 + .3 * math.sin(clock * 3)))


# ---------------------------------------------------------------- the scales

BLOCK, BEAM = 9, 38  # how wide a weight is, and how far from the middle the pans hang


def _tilt(machine, state):
    left, right = machine.sides(state)
    return 5 * math.tanh((right - left) / max(6, sum(machine.weights) / 3))


def _weights(machine, state, tilt=None):
    """(x, y, side) of the middle of every weight. Up to four stand beside each other."""
    tilt, spots, rows = _tilt(machine, state) if tilt is None else tilt, [None] * machine.size, {}
    for side in (0, 1):
        crew = [index for index, value in enumerate(state) if value == side]
        base = HEART + 13 + round((tilt if side else -tilt) / 2) * 2
        for number, index in enumerate(crew):
            row, col = divmod(number, 4)
            wide = min(4, len(crew) - row * 4)
            spots[index] = MIDDLE + (BEAM if side else -BEAM) + (col - (wide - 1) / 2) * BLOCK, base - row * 8, side
    return spots


def _scales(pixels, machine, state, before, t, chosen, clock, won):
    part = ease_both(t)
    tilt = _tilt(machine, before) * (1 - part) + _tilt(machine, state) * part
    if won:
        pixels.disc(MIDDLE, HEART - 12, 18, GREEN, .3, soft=True)
    pixels.rect(MIDDLE - 2, HEART - 14, 5, 31, (156, 122, 72))
    pixels.rect(MIDDLE - 2, HEART - 14, 1, 31, (206, 168, 104))
    for row, half in enumerate((6, 9, 12)):
        pixels.rect(MIDDLE - half, HEART + 16 + row, half * 2 + 1, 1, (176, 140, 84))
    for spot in range(-BEAM, BEAM + 1):
        y = HEART - 15 + tilt * spot / BEAM
        pixels.rect(MIDDLE + spot, y, 1, 3, (214, 176, 108))
        pixels.dot(MIDDLE + spot, y + 2, (140, 106, 64))
    pixels.disc(MIDDLE, HEART - 14, 3.5, mix((240, 206, 130), GREEN, .8 if won else 0))
    for side, sign in ((0, -1), (1, 1)):
        x, y = MIDDLE + sign * BEAM, HEART - 13 + tilt * sign
        pan = HEART + 17 + round(tilt * sign / 2) * 2
        for spread in (-17, 17):
            pixels.line(x, y, x + spread, pan, (150, 126, 96))
        pixels.rect(x - 19, pan, 39, 1, (240, 206, 130))
        pixels.rect(x - 17, pan + 1, 35, 1, (176, 136, 80))
        pixels.rect(x - 12, pan + 2, 25, 1, (124, 92, 60))
    old, new = _weights(machine, before, tilt), _weights(machine, state, tilt)
    for index, ((ax, ay, _), (bx, by, _)) in enumerate(zip(old, new)):
        x, y = ax + (bx - ax) * part, ay + (by - ay) * part
        if before[index] != state[index]:
            y -= 18 * math.sin(math.pi * part)
        ink = mix(STONE, WHITE, .45) if index == chosen else mix(STONE, WHITE, .14 + index % 3 * .05)
        if index == chosen:
            pixels.disc(x, y, 8, TONE, .3 + .08 * math.sin(clock * 4), soft=True)
        left, top = round(x - 4), round(y) - 3
        pixels.rect(left, top, 8, 7, dim(ink, .62))
        pixels.rect(left, top, 8, 6, ink)
        pixels.rect(left, top, 8, 1, mix(ink, WHITE, .35))


# ----------------------------------------------------------------- the stars

def _stars(pixels, machine, state, before, t, chosen, clock, won):
    left, top, wide, high = MIDDLE - 46, HEART - 21, 92, 42
    pixels.rect(left - 3, top - 3, wide + 6, high + 6, (156, 126, 78))
    pixels.rect(left - 2, top - 2, wide + 4, high + 4, (76, 60, 48))
    for y in range(high):
        pixels.rect(left, top + y, wide, 1, mix((14, 18, 46), (44, 40, 86), y / high))
    for index in range(46):
        shine = .25 + .25 * math.sin(clock * 1.6 + index * 2.1)
        pixels.dot(left + index * 53 % wide, top + index * 31 % high, WHITE, shine)
    ties = machine.ties[chosen] if chosen is not None else ()
    for a, b in machine.lines:
        (ax, ay), (bx, by) = place(machine, a), place(machine, b)
        lit = state[a] and state[b]
        pixels.line(ax, ay, bx, by, mix((86, 92, 142), (216, 226, 255), .8 if lit else .35 if chosen in (a, b) else 0))
    for index in range(machine.size):
        x, y = place(machine, index)
        shine = state[index] if before[index] == state[index] else before[index] + (state[index] - before[index]) * t
        if index == chosen:
            for angle in range(28):
                pixels.dot(x + math.cos(angle * math.tau / 28) * 7, y + math.sin(angle * math.tau / 28) * 7, TONE, .8)
        elif index in ties:
            for angle in range(0, 20, 2):
                pixels.dot(x + math.cos(angle * math.tau / 20 + clock) * 6, y + math.sin(angle * math.tau / 20 + clock) * 6, TONE, .5)
        pixels.disc(x, y, 7, (255, 236, 160), .5 * shine, soft=True)
        ink = mix((92, 98, 134), GREEN if won else (255, 240, 176), shine)
        for row, half in zip(range(-4, 5), (0, 0, 1, 4, 2, 2, 1, 0, 0)):
            pixels.rect(x - half, y + row, half * 2 + 1, 1, ink)
        pixels.dot(x, y, WHITE, shine)


PAINTERS = {"light": _light, "rings": _rings, "scales": _scales, "stars": _stars}


# --------------------------------------------------------------- the picture

def machine_canvas(machine, state, chosen, clock, *, title, stars, count, words, detail, facts, keys, before=None, t=1.0, hinted=None, won=None):
    """A machine with everything that is known about it. won runs from 0 to 1 once it is solved.

    hinted is a move that glows because the Elder whispered it.
    """
    finished = won is not None
    pixels = _lit_wall(finished, round(28 + 6 * math.sin(clock * 1.4))).copy()
    PAINTERS[machine.kind](pixels, machine, state, before or state, t, None if finished else chosen, clock, finished)
    if hinted is not None and not finished:
        part = hinted // 2 if machine.kind == "rings" else hinted
        x, y = place(machine, part, state)
        pixels.disc(x, y, 9, GREEN, .45 + .25 * math.sin(clock * 6), soft=True)
        if machine.kind == "rings":
            sign = -1 if hinted % 2 else 1
            for row in range(-3, 4):
                pixels.rect(x + sign * (6 + 3 - abs(row)) - (sign < 0), y + row, 2, 1, mix(GREEN, WHITE, .4))
    if finished:
        cave_scene.splash(pixels, MIDDLE, HEART, GREEN, won / .6)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, title, TONE, clock=clock, right=58)
    three, two = machine.limits()
    ink = GREEN if finished else TONE
    cave_scene.center(canvas, 3, [("★ " * stars, ink, True), ("☆ " * (3 - stars), (130, 118, 98)), (f"  {count} move{'' if count == 1 else 's'}", WHITE, True)], 94)
    cave_scene.center(canvas, 5, [(f"★★★ up to {three}    ★★ up to {two}    ★ always", (206, 192, 160))], 94)
    if machine.kind == "scales":
        # The numbers belong to the weights, so they are written where those ended up.
        if t >= 1:
            for index, (x, y, _) in enumerate(_weights(machine, state)):
                text = str(machine.weights[index])
                lay(canvas, round(y) // 2 + 1, round(x) + 1 - len(text) // 2, [(text, (36, 28, 28), True)])
        for side, weight in enumerate(machine.sides(state)):
            cave_scene.center(canvas, 30, [(str(weight), GREEN if finished else WHITE, True)], MIDDLE + (BEAM if side else -BEAM) + 1)
    cave_scene.center(canvas, 31, [(words, INK, True)])
    if detail:
        cave_scene.center(canvas, 32, [(detail, GREEN if finished or hinted is not None else (196, 186, 164))])
    cave_scene.facts(canvas, 34, facts)
    hint(canvas, 36, 1, WIDTH, keys, ink=TONE)
    return canvas
