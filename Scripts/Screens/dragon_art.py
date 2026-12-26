"""The dragon of the Peak, drawn as one large animal whose parts can be hit one by one.

Every part is painted once per pose and then kept, so a frame only has to lay
sprites on the scene. Coordinates are those of the arena, with the ground at FEET.
"""
from functools import lru_cache
import math

from Scripts.Screens.canvas import Pixels, clamp, dim, ease_both, ease_out, mix, span

FEET, WHITE_LIGHT = 29, (255, 255, 255)
HEAD, WINGS, TAIL = "Dragon Head", "Dragon Wings", "Dragon Tail"
# Where every part is for aiming: left edge, width, height above the ground, and its middle above the ground.
SPOTS = {HEAD: (44, 20, 25, 18), WINGS: (70, 34, 28, 20), TAIL: (100, 18, 17, 8)}
MOUTH = (46, 12)
RED, DEEP, BELLY, SKIN, BONE = (222, 98, 68), (134, 48, 46), (250, 196, 128), (150, 52, 58), (232, 128, 92)
OUTLINE, HORN, EYE = (58, 22, 32), (240, 228, 200), (255, 236, 130)
# The sheet a part is painted on begins this far left of and above the arena.
LEFT, TOP = 20, 26

HEAD_ART = (
    "............y...y.....",
    "...........yy..yy.....",
    "..........yy..yy......",
    "......OOOOOOOyyoo.....",
    "....OOOOOOOOOOOooo....",
    "..OOOOOOYYOOOOOOooo...",
    ".OOkOOOOYkOOOOOOoooo..",
    "OOOOOOOOOOOOOOOOoooo..",
    "OOOOOOOOOOOOOOOooooo..",
    ".ttOtOtOtOOOOOooooo...",
    "..dddddddddOOOooo.....",
    "...LtLtLLLLOOoo.......",
    "....LLLLLLOoo.........",
)
ASLEEP_ART = tuple(line.replace("YY", "OO").replace("Yk", "dd") if index in (5, 6) else line for index, line in enumerate(HEAD_ART))
HEAD_ART_OPEN = HEAD_ART[:9] + (
    ".t.t.t.t.OOOOOooooo...",
    "..ddddddddrOOOoooo....",
    ".dddddddddrrOOooo.....",
    "..tdtdtddrrOOooo......",
    "..LLLLLLLLLOOoo.......",
    "....LLLLLLOoo.........",
)
INKS = {"O": RED, "o": (170, 66, 54), "y": HORN, "Y": EYE, "k": (24, 16, 22), "t": (250, 246, 232), "d": (84, 26, 34), "r": (232, 110, 104), "L": BELLY}


def _sheet():
    return Pixels(154, 62)


def _baked(sheet, outline=OUTLINE):
    """Every painted pixel with a dark rim around the whole shape."""
    nothing, found = [None] * sheet.width, []
    rows = [nothing, *sheet.rows, nothing]
    # Most of the sheet is empty, so only painted places look around.
    painted = {(x, y) for y, row in enumerate(rows) if row != nothing for x, color in enumerate(row) if color is not None}
    rim = {(x + dx, y + dy) for x, y in painted for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - painted
    for x, y in sorted(painted | rim, key=lambda place: (place[1], place[0])):
        if 0 <= x < sheet.width and 0 < y <= sheet.height:
            found.append((x - LEFT, y - 1 - TOP, rows[y][x] or outline))
    return tuple(found)


def _along(points, t):
    """A place on the curve that any number of points bend."""
    while len(points) > 1:
        points = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(points, points[1:])]
    return points[0]


def _tube(sheet, points, widths, light=RED, dark=DEEP, belly=None):
    """A round, tapering limb through some points, lit from above."""
    steps = 46
    for step in range(steps + 1):
        t = step / steps
        x, y = _along(points, t)
        size = widths[0] + (widths[1] - widths[0]) * t
        for dy in range(-math.ceil(size), math.ceil(size) + 1):
            half = math.sqrt(max(0, size * size - dy * dy))
            tone = mix(light, dark, clamp((dy / size + .55) / 1.4)) if size else light
            if belly and dy > size * .25:
                tone = mix(belly, dark, clamp(dy / size - .35))
            sheet.rect(x - half + LEFT, y + dy + TOP, max(1, half * 2), 1, tone)


def _fill(sheet, corners, near, far):
    """A flat shape between corners, from near at its top to far at its bottom."""
    top, bottom = min(y for _, y in corners), max(y for _, y in corners)
    for y in range(round(top), round(bottom) + 1):
        cuts = []
        for (x1, y1), (x2, y2) in zip(corners, corners[1:] + corners[:1]):
            if (y1 <= y) != (y2 <= y):
                cuts.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        cuts.sort()
        for start, end in zip(cuts[::2], cuts[1::2]):
            sheet.rect(start + LEFT, y + TOP, end - start + 1, 1, mix(near, far, clamp((y - top) / max(1, bottom - top))))


def _wing(sheet, shoulder, wrist, tips, tone, bone):
    """Skin between long fingers, with scalloped edges."""
    edge = []
    for first, second in zip(tips, tips[1:]):
        middle = ((first[0] + second[0]) / 2, (first[1] + second[1]) / 2)
        # Pulled toward the wrist, so the skin hangs between the fingers.
        edge += [first, (middle[0] + (wrist[0] - middle[0]) * .22, middle[1] + (wrist[1] - middle[1]) * .22)]
    _fill(sheet, [shoulder, wrist, *edge, tips[-1]], mix(tone, bone, .3), dim(tone, .72))
    for tip in tips:
        sheet.line(wrist[0] + LEFT, wrist[1] + TOP, tip[0] + LEFT, tip[1] + TOP, bone)
    sheet.line(shoulder[0] + LEFT, shoulder[1] + TOP, wrist[0] + LEFT, wrist[1] + TOP, bone, thick=2)
    sheet.rect(wrist[0] - 1 + LEFT, wrist[1] - 1 + TOP, 2, 2, HORN)


def _between(first, second, part):
    return [(a[0] + (b[0] - a[0]) * part, a[1] + (b[1] - a[1]) * part) for a, b in zip(first, second)]


# Shoulder, wrist, then the fingertips: spread at the top and the bottom of a beat, and folded.
NEAR_UP = [(84, 15), (89, 0), (101, -9), (112, -3), (114, 6), (108, 14), (97, 18)]
NEAR_DOWN = [(84, 15), (91, 5), (106, 0), (115, 8), (114, 16), (106, 20), (96, 19)]
NEAR_FOLDED = [(82, 16), (94, 9), (106, 14), (107, 17), (105, 20), (100, 21), (93, 20)]
FAR_UP = [(80, 14), (77, 0), (66, -9), (75, -10), (84, -8), (88, 0), (88, 10)]
FAR_DOWN = [(80, 14), (78, 4), (66, -2), (75, -5), (85, -3), (90, 4), (89, 11)]
FAR_FOLDED = [(80, 16), (90, 8), (99, 10), (102, 13), (101, 16), (97, 18), (90, 18)]


@lru_cache(maxsize=64)
def _wings(beat, folded, near):
    """One wing. beat and folded run from 0 to 8."""
    up, down, rest = (NEAR_UP, NEAR_DOWN, NEAR_FOLDED) if near else (FAR_UP, FAR_DOWN, FAR_FOLDED)
    points = _between(_between(up, down, beat / 8), rest, folded / 8)
    sheet = _sheet()
    _wing(sheet, points[0], points[1], points[2:], SKIN if near else dim(SKIN, .66), BONE if near else dim(BONE, .66))
    return _baked(sheet)


@lru_cache(maxsize=16)
def _trunk(breath, sleepy):
    """The body and its legs. It is part of nobody, so it stays when a part is beaten."""
    sheet, drop = _sheet(), round(sleepy / 8 * 2.5)
    for x, dark in ((94, .62), (78, .62)):
        _leg(sheet, x, dark, drop)
    for dy in range(-9, 10):
        size = 9 + breath * .5
        half = 17 * math.sqrt(max(0, 1 - (dy / size) ** 2))
        tone = mix(mix(RED, (255, 160, 110), .25), DEEP, clamp((dy / 9 + .6) / 1.5))
        if dy > 2:
            tone = mix(tone, BELLY, .65)
        sheet.rect(84 - half + LEFT, 18 + drop + dy + TOP, half * 2 + 1, 1, tone)
    for x in range(72, 99, 5):
        rise = 9 * math.sqrt(max(0, 1 - ((x - 84) / 17) ** 2))
        sheet.rect(x + LEFT, 17 + drop - rise - breath * .5 + TOP, 2, 2, HORN if x % 2 else dim(HORN, .82))
    # Scales catch the light in rows.
    for row in range(3):
        for x in range(73 + row * 2, 96, 4):
            sheet.dot(x + LEFT, 13 + row * 2 + drop + TOP, mix(RED, (255, 190, 130), .5))
    for x, dark in ((97, 1), (75, 1)):
        _leg(sheet, x, dark, drop)
    return _baked(sheet)


def _leg(sheet, x, dark, drop):
    tone = dim(RED, dark * .92)
    for step in range(9):
        wide = 7 - step * .35
        y = 20 + step + drop
        if y < FEET:
            sheet.rect(x - wide / 2 + LEFT, y + TOP, wide, 1, mix(tone, dim(DEEP, dark), step / 9))
    sheet.rect(x - 6 + LEFT, FEET - 2 + TOP, 9, 2, dim(DEEP, dark * 1.1))
    for claw in range(3):
        sheet.dot(x - 6 + claw * 3 + LEFT, FEET - 1 + TOP, dim(HORN, dark))


PATCHES = ((92, 124, 178), (222, 196, 140), (122, 160, 120), (196, 110, 120))


@lru_cache(maxsize=4)
def _blanket(breath):
    """A patchwork blanket, far too small. Only one foot stays warm."""
    sheet = _sheet()
    for x in range(72, 102):
        rise = 10 * math.sqrt(max(0, 1 - ((x - 86) / 19) ** 2))
        top, hem = round(20 - rise - breath * .5), 25 + (x // 3) % 2
        for y in range(top, hem):
            tone = PATCHES[((x - 72) // 6 + (y - 6) // 5 * 3) % 4]
            stitch = (x - 72) % 6 == 0 or (y - 6) % 5 == 0
            sheet.dot(x + LEFT, y + TOP, dim(tone, .78) if stitch else mix(tone, (255, 255, 255), .14 if y == top else 0))
    return _baked(sheet, (48, 40, 58))


@lru_cache(maxsize=48)
def _neck(sleepy, sway, mouth):
    """Neck and head. sleepy lowers them to the ground, sway moves them a little."""
    part = sleepy / 8
    sheet, lift = _sheet(), sway - 2
    x, y = round(45 + 4 * part), round(4 + lift * .6 + 13 * part)
    curve = [(76, 17 + 3 * part), (74 - 3 * part, 9 + 12 * part), (74 - 7 * part, -3 + 24 * part), (x + 16, y + 7)]
    _tube(sheet, curve, (5.6, 3.6))
    for t in (.12, .36, .58, .78):
        px, py = _along(curve, t)
        ahead = _along(curve, t + .05)
        long = math.hypot(ahead[0] - px, ahead[1] - py) or 1
        # The spikes stand on the outer side of the bend.
        size = 5.6 - 2 * t + 1
        sheet.rect(px - (ahead[1] - py) / long * size - .5 + LEFT, py + (ahead[0] - px) / long * size - .5 + TOP, 2, 2, HORN)
    art = HEAD_ART_OPEN if mouth else ASLEEP_ART if sleepy > 5 else HEAD_ART
    for dy, line in enumerate(art):
        for dx, mark in enumerate(line):
            if mark != ".":
                sheet.dot(x + dx + LEFT, y + dy + TOP, INKS[mark])
    return _baked(sheet)


@lru_cache(maxsize=32)
def _tails(sway, sleepy, limp):
    """The tail with a tuft of spikes, curling up at its end. limp lets it lie on the ground."""
    sheet, down = _sheet(), max(sleepy / 8, limp / 8)
    bend = (sway - 2) * 1.1 * (1 - down)
    _tube(sheet, [(96, 21), (107, 27), (118 + bend * .4, 28), (118 + bend, 20 + 6 * down), (112 + bend, 13 + 13 * down)], (5.4, 1.1))
    x, y = 112 + bend, 13 + 13 * down
    for dx, dy in ((0, 0), (-1, -1), (1, -1), (-2, -2), (0, -2), (2, -2), (0, -3), (-3, 0), (-1, 1), (0, -4)):
        sheet.rect(x + dx + LEFT, min(FEET - 2, y + dy) + TOP, 2, 1, (255, 170, 90) if dy > -3 else HORN)
    return _baked(sheet)


@lru_cache(maxsize=64)
def _faint(sprite):
    """A beaten part keeps its shape but loses its fire."""
    return tuple((x, y, mix(dim(color, .72), (96, 84, 100), .45)) for x, y, color in sprite)


def _level(value):
    return max(0, min(8, round(value * 8)))


def draw(pixels, clock, looks=None, *, sleep=0.0, flight=0.0, x=0.0, y=0.0, alpha=1.0, light=1.0, blanket=True):
    """Paint the dragon. looks maps a part to its Actor and whether it is beaten; sleep and flight run from 0 to 1."""
    looks = looks or {}

    class Plain:
        x = y = flash = guard = 0
        flash_color, dissolve = WHITE_LIGHT, 0
    actor = {name: looks.get(name, (None, 0))[0] or Plain for name in SPOTS}
    beaten = {name: looks.get(name, (None, 0))[1] for name in SPOTS}
    sleepy, limp = _level(sleep), _level(beaten[TAIL])
    slow = math.sin(clock * (1.1 if sleep > .5 else 2.1))
    folded = max(sleep, beaten[WINGS])
    beat = _level(.5 + .5 * math.sin(clock * (7 if flight else 1.6))) if folded < 1 else 0
    top = y - flight * (6 + 1.6 * math.sin(clock * 3.4 + 1))

    def lay(sprite, name=None):
        who = actor[name] if name else Plain
        dx, dy = (who.x, who.y) if name else (0, 0)
        if name and beaten[name]:
            sprite = _faint(sprite)
        flash = who.flash if name else max(actor[HEAD].flash, 0) * .5
        pixels.sprite(sprite, x + dx, top + dy, flash=flash, flash_color=who.flash_color if name else actor[HEAD].flash_color, alpha=alpha, light=light)

    if flight:
        for index in range(12):
            life = (clock * 1.3 + index / 12) % 1
            pixels.dot(x + 84 + (index % 2 * 2 - 1) * (8 + 34 * life), FEET - 1 - life * 3, (220, 170, 140), (1 - life) * .6 * flight)
    lay(_wings(beat, _level(folded), False), WINGS)
    lay(_tails(2 + round(2 * math.sin(clock * 1.3)), sleepy, limp), TAIL)
    lay(_trunk(slow > .4, sleepy))
    lay(_wings(beat, _level(folded), True), WINGS)
    if sleep > .6 and blanket:
        lay(_blanket(slow > .4))
    lay(_neck(sleepy, 2 + (round(1.4 * math.sin(clock * 1.7)) if sleep < .5 else 0), actor[HEAD].__dict__.get("mouth", False)), HEAD)
    if sleep > .6 and blanket:
        snore(pixels, x + 50, top + 13, clock)


def charge(shot, name, t, left):
    """The wings lift, or the tail swings back, before they strike."""
    held = ease_out(span(t, 0, .6))
    if name == WINGS:
        shot.foe.y = -3 * held
        shot.over.append(lambda pixels: [pixels.rect(left - 6 + (index * 17 + t * 60) % 44, 4 + index * 3, 5, 1, (226, 232, 246), .5 * held) for index in range(8)])
    else:
        shot.foe.x, shot.foe.y = 4 * held, -4 * held


def land(shot, name, t, chest):
    """A gust that carries leaves and gravel, or a tail along the ground."""
    x, y = chest
    if name == WINGS:
        shot.foe.y = 3 * math.sin(math.pi * span(t, 0, .3))

        def wind(pixels):
            for index in range(34):
                life = span(t, index * .009, .34 + index * .009)
                if 0 < life < 1:
                    px, py = 92 - 104 * life, 3 + index * 37 % 25 + math.sin(life * 9 + index) * 1.5
                    pixels.rect(px, py, 9 - index % 4 * 2, 1, (232, 238, 250) if index % 5 else (196, 160, 110), .75 * math.sin(math.pi * life))
        shot.over.append(wind)
        return
    out = ease_out(span(t, 0, .13)) * (1 - ease_both(span(t, .3, .62)))
    shot.foe.y = 2 * out

    def sweep(pixels):
        if out <= .02:
            return
        tip = 104 - (104 - x + 3) * out
        for step in range(60):
            part = step / 59
            px, py = 104 + (tip - 104) * part, FEET - 4 - 5 * math.sin(math.pi * part)
            pixels.disc(px, py, 4 - 2.8 * part, mix(RED, DEEP, .15 + .5 * part))
            if step % 9 == 0:
                pixels.rect(px, py - 5 + 3 * part, 2, 2, HORN)
        for dx, dy in ((0, 0), (-1, -1), (1, -1), (-2, 0), (0, -2), (-1, 1)):
            pixels.rect(tip + dx, FEET - 4 + dy, 2, 1, (255, 170, 90))
        for index in range(14):
            pixels.dot(tip + index * 5, FEET - 1 - abs(math.sin(t * 30 + index)) * 3, (206, 170, 140), .7 * out)
    shot.over.append(sweep)


def snore(pixels, x, y, clock):
    """Three letters Z float away, and a little smoke."""
    for index in range(3):
        life = (clock * .32 + index / 3) % 1
        size, px, py = 3 + round(life * 2), x - 2 + life * 20 + math.sin(life * 7), y - 3 - life * 15
        fade = math.sin(math.pi * life)
        for step in range(size + 1):
            for dot in ((px + step, py), (px + size - step, py + step), (px + step, py + size)):
                pixels.dot(*dot, (226, 234, 255), fade)
    for index in range(4):
        life = (clock * .5 + index / 4) % 1
        pixels.disc(x - 6 - life * 7, y + 6 - life * 6, 1 + life * 2, (180, 172, 182), .4 * (1 - life), soft=True)
