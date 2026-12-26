"""The workshop behind the settings, with one machine for every category."""
from functools import lru_cache
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.canvas import HEIGHT, WIDTH, Canvas, Pixels, bake, clamp, dim, draw_title, mix

WHITE, BRASS, WOOD, STEEL = (255, 255, 255), (222, 178, 102), (134, 92, 68), (140, 150, 172)
# The part of the page that belongs to the settings, as rows and columns.
PAGE = (10, 30, 24, 124)


@lru_cache(maxsize=12)
def _walls(tint):
    base = mix((32, 32, 40), tint, .07)
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(4)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            if x < 20:
                tone = dim(mix(base, WOOD, .16), .78 if x % 7 == 6 else rng.uniform(.95, 1.02))
            else:
                # Plates of dark metal with a rivet in each corner.
                px, py = (x - 20) % 26, (y - 13) % 24
                tone = dim(base, .8 if px == 0 or py == 0 else 1.0)
            pixels.rows[y][x] = dim(tone, 1.08 - .3 * abs(y - 34) / 38)
    return pixels


@lru_cache(maxsize=96)
def _cog(size, teeth, turn, tint):
    """Pixels of a cog at one of a few turns."""
    angle, dots = turn * math.tau / teeth / 6, []
    reach = size + 3
    for y in range(-reach, reach + 1):
        for x in range(-reach, reach + 1):
            away = math.hypot(x, y)
            bump = math.cos((math.atan2(y, x) - angle) * teeth) > .1
            if away > size + (2.6 if bump else 0) or away < size * .3:
                continue
            rim = size * .55 < away < size * .7
            dots.append((x, y, dim(tint, .72 if rim else 1.1 - .25 * (x + y) / size / 2)))
    return tuple(dots)


def _turning(pixels, x, y, size, teeth, clock, tint, way=1, alpha=1.0):
    pixels.sprite(_cog(size, teeth, int(clock * way * 5) % 6, tint), x, y, alpha=alpha)


def _battle(pixels, x, y, clock, tint, alpha):
    beat = clock % 2.6
    part = math.sin(clamp(beat / .5) * math.pi) if beat < .5 else 0
    art.draw_weapon(pixels, x - 10 + part * 3, y + 9, 52 - part * 8, "sword", length=22, alpha=alpha)
    art.draw_weapon(pixels, x + 10 - part * 3, y + 9, 128 + part * 8, "sword", length=22, alpha=alpha)
    if .2 < beat < .8:
        for index in range(12):
            angle, reach = index * 2.4, (beat - .2) * 26
            pixels.dot(x + math.cos(angle) * reach, y - 4 + math.sin(angle) * reach * .7, (255, 222, 140), alpha * (1 - (beat - .2) / .6))


def _keys(pixels, x, y, clock, tint, alpha):
    pressed = int(clock * 2.2) * 7 % 26
    pixels.rect(x - 24, y - 8, 48, 18, dim(STEEL, .4), alpha)
    pixels.rect(x - 24, y + 10, 48, 1, dim(STEEL, .22), alpha)
    index = 0
    for row, count in enumerate((9, 9, 8)):
        for number in range(count):
            down = index == pressed
            pixels.rect(x - 22 + row + number * 5, y - 6 + row * 5 + down, 4, 3, mix(tint, WHITE, .3) if down else dim(STEEL, .8), alpha)
            pixels.rect(x - 22 + row + number * 5, y - 3 + row * 5, 4, 1 - down, dim(STEEL, .5), alpha)
            index += 1


def _easel(pixels, x, y, clock, tint, alpha, room=26):
    if room < 24:
        # A ribbon of color where the easel does not fit.
        for col in range(94):
            hue = (col / 94 + clock * .06) % 1
            tone = tuple(round(150 + 95 * math.cos(math.tau * (hue + shift))) for shift in (0, .33, .67))
            middle = y + math.sin(col * .11 + clock * 1.2) * (room / 2 - 3)
            for step in range(-1, 2):
                pixels.dot(x - 47 + col, middle + step, tone, alpha * (.9 if not step else .45) * min(1, col / 12, (93 - col) / 12))
        return
    pixels.line(x - 9, y + 12, x - 3, y - 12, WOOD, alpha)
    pixels.line(x + 9, y + 12, x + 3, y - 12, WOOD, alpha)
    pixels.rect(x - 16, y - 10, 32, 18, (232, 224, 206), alpha)
    for row in range(16):
        for col in range(30):
            sky = mix((74, 86, 168), (250, 170, 126), row / 11)
            if row > 10 + 2 * math.sin(col * .35 + 1):
                sky = (72, 116, 104)
            elif math.hypot(col - 15 - 9 * math.cos(clock * .25), row - 8 + 4 * math.sin(clock * .25)) < 3:
                sky = (255, 232, 160)
            pixels.dot(x - 15 + col, y - 9 + row, sky, alpha)
    pixels.rect(x - 17, y + 8, 34, 1, WOOD, alpha)


def _music(pixels, x, y, clock, tint, alpha, room=24):
    low, high = y + min(10, room // 2 - 2), min(17, room - 5)
    for index in range(23):
        wave = abs(math.sin(clock * 2.1 + index * .7) * math.sin(clock * 1.3 + index * 1.9))
        tall = 2 + round(high * wave)
        for step in range(tall):
            pixels.rect(x - 46 + index * 4, low - step, 3, 1, mix(dim(tint, .55), mix(tint, WHITE, .5), step / (high + 2)), alpha)
    pixels.rect(x - 47, low + 1, 93, 1, STEEL, alpha * .7)


def _eye(pixels, x, y, clock, tint, alpha, room=24):
    size = min(1, (room - 2) / 20)
    blink = clock % 4.6
    wide = .08 if 4.35 < blink < 4.5 else 1
    look = 4 * math.sin(clock * .6) * abs(math.sin(clock * .23))
    reach = round(4 + 16 * size)
    for dx in range(-reach, reach + 1):
        half = 9.5 * size * (1 - (dx / (reach + .5)) ** 2) * wide
        for dy in range(-round(half), round(half) + 1):
            edge = abs(dy) >= half - 1.2
            tone = mix(tint, WHITE, .3) if edge else (232, 236, 244)
            away = math.hypot(dx - look, dy)
            if not edge and away < 6.4 * size:
                tone = (18, 20, 30) if away < 2.9 * size else mix(tint, (20, 40, 70), .25 + away / 16)
                if math.hypot(dx - look + 2, dy + 2) < 1.5:
                    tone = WHITE
            pixels.dot(x + dx, y + dy, tone, alpha)


def _chest(pixels, x, y, clock, tint, alpha):
    pixels.disc(x, y + 1, 13, tint, .3 * alpha, soft=True)
    for index, (name, tone) in enumerate((("Weapons", (240, 232, 158)), ("Helmets", (122, 195, 230)), ("Bodywear", (214, 138, 230)))):
        sprite, width, height = art.emblem(name, tone, small=True)
        pixels.sprite(sprite, x - 14 + index * 11, y - 9 + math.sin(clock * 1.7 + index * 1.6) * 2, alpha=alpha)
    pixels.rect(x - 14, y + 3, 28, 10, (140, 88, 56), alpha)
    pixels.rect(x - 14, y + 1, 28, 2, (176, 114, 68), alpha)
    pixels.rect(x - 13, y + 3, 26, 1, (52, 32, 30), alpha)
    for dx in (-12, 11):
        pixels.rect(x + dx, y + 1, 1, 12, BRASS, alpha)
    pixels.rect(x - 2, y + 3, 4, 4, BRASS, alpha)


def _terminal(pixels, x, y, clock, tint, alpha):
    pixels.rect(x - 20, y - 11, 40, 21, dim(STEEL, .7), alpha)
    pixels.rect(x - 18, y - 9, 36, 16, (14, 22, 24), alpha)
    pixels.rect(x - 6, y + 10, 12, 2, dim(STEEL, .5), alpha)
    typed = int(clock * 14) % 150
    for row, size in enumerate((22, 12, 28, 18, 9)):
        shown = min(size, typed - sum((22, 12, 28, 18, 9)[:row]))
        for col in range(max(0, shown)):
            if (col * 7 + row * 5) % 6:
                pixels.dot(x - 16 + col, y - 7 + row * 3, mix(tint, WHITE, .2), alpha)
        if 0 <= shown < size and clock % .6 < .4:
            pixels.rect(x - 16 + max(0, shown), y - 8 + row * 3, 2, 2, WHITE, alpha)


def _flask(pixels, x, y, clock, tint, alpha):
    for dy in range(-12, 12):
        half = 2 if dy < -4 else min(12, 2 + (dy + 4))
        for dx in range(-half, half + 1):
            full = dy > 1 + math.sin(clock * 2 + dx * .5) * .8
            tone = mix(tint, WHITE, .4) if abs(dx) == half or dy == 11 else mix(tint, (90, 60, 160), .3) if full else None
            if tone:
                pixels.dot(x + dx, y + dy, tone, alpha)
    for index in range(7):
        rise = (clock * .5 + index * .37) % 1
        pixels.dot(x + math.sin(index * 2.3 + clock) * (6 - 4 * rise), y + 9 - rise * 24, mix(tint, WHITE, .6), alpha * (1 - rise * .7))


# Machines that also fit a low space.
FLEXIBLE = (_easel, _music, _eye)
MACHINES = (_battle, _keys, _easel, _music, _eye, _chest, None, _terminal, _flask)


def free_rows(layer, page):
    """The empty rows below everything a screen wrote on its page: (first, count)."""
    top, bottom, left, right = page
    last = top - 1
    for row in range(top, bottom + 1):
        if any(cell is not None for cell in layer.rows[row - 1][left - 1:right]):
            last = row
    return last + 1, bottom - last


def workshop(clock, told):
    from Scripts.functions import d
    from Scripts.Settings.tabs import settings_category_accent

    category = max(1, min(len(MACHINES), getattr(d, "settings_category", 1)))
    tint = settings_category_accent(category)
    pixels = _walls(tint).copy()
    cog = mix((52, 54, 66), tint, .16)
    # Quiet cogs turn in the corners, meshed with each other.
    for x, y, size, teeth, way in ((114, 5, 8, 9, 1), (100, 1, 5, 6, -1.5), (10, 4, 7, 8, 1), (22, 0, 4, 5, -1.6)):
        _turning(pixels, x, y, size, teeth, clock, cog, way)
    first, count = free_rows(told["layer"], PAGE) if "layer" in told else (0, 0)
    machine = MACHINES[category - 1]
    if told.get("machine") != category:
        told["machine"], told["came"] = category, clock if "machine" in told else clock - 9
    if machine and count >= (5 if machine in FLEXIBLE else 9 if machine is _keys else 12):
        shown = clamp((clock - told["came"]) / .45) if clock else 1
        y = 2 * first + count - 2 + (1 - shown) * 3
        if count > 11:
            pixels.disc(74, y, 24, tint, .13 * shown, soft=True)
        machine(pixels, 74, round(y), clock, tint, shown, *((count * 2,) if machine in FLEXIBLE else ()))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 1, "Settings", tint, clock=clock, right=WIDTH)
    return canvas


# ------------------------------------------------------------------ console

@lru_cache(maxsize=1)
def _den():
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(12)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            tone = mix((14, 18, 30), (24, 30, 44), y / 72)
            pixels.rows[y][x] = dim(tone, .84 if x % 14 == 0 or y % 14 == 0 else rng.uniform(.97, 1.03))
    return pixels


def den(clock, told):
    """A dark room where the hero sits before a glowing machine."""
    from Scripts.functions import player
    from Scripts.player_colors import color_stops
    from Scripts.Screens.home_scene import flipped_hero

    pixels = _den().copy()
    layer = told.get("layer")
    first, count = free_rows(layer, (1, 31, 1, WIDTH)) if layer else (1, 31)
    busy = any(cell is not None for cells in layer.rows[8:31] for cell in cells) if layer else False
    goal = .16 if busy else 1
    told["bright"] = bright = told.get("bright", goal) + (goal - told.get("bright", goal)) * (.2 if clock else 1)
    for index in range(12):
        # Loose signals rise through the dark.
        rise = (clock * (.05 + index % 4 * .02) + index * .173) % 1
        pixels.dot((index * 29 + 7) % WIDTH, 62 - rise * 60, mix((92, 214, 190), (120, 160, 255), index % 5 / 4), .4 * math.sin(rise * math.pi) * (.4 + .6 * bright))
    # The light stays steady, because typing must never wait for scenery.
    pixels.disc(66, 40, 30, (92, 214, 190), .27 * bright, soft=True)
    pixels.rect(28, 58, 70, 2, dim(WOOD, .8), bright)
    pixels.rect(28, 60, 70, 3, dim(WOOD, .45), bright)
    _terminal(pixels, 72, 46, clock, (92, 224, 190), bright)
    if bright > .5:
        flipped_hero(pixels, 36, 58, color_stops(player), False, clock=clock, hand=(12, 12 + int(clock * 7) % 2))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    if first <= 1 or not busy and count > 24:
        draw_title(canvas, 4, 1, "Console", (92, 224, 190), right=WIDTH, alpha=1 if bright > .9 else bright)
    return canvas
