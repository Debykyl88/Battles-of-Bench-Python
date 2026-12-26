"""The pond behind Newfair: a jetty, a float, and somebody below it."""
from functools import lru_cache
import math
import random

from Scripts import fishing
from Scripts.Screens import cave_scene, duel_art as art, fish_art
from Scripts.Screens.canvas import GOLD, HEIGHT, INK, WIDTH, Canvas, Pixels, caption, clamp, dim, draw_shaded, draw_title, ease_out, mix, span
from Scripts.Screens.village_scene import LIGHT, SKIES

WHITE, TONE, TALL = (255, 255, 255), (150, 216, 236), HEIGHT * 2
SHORE, DECK = 34, 47
FLOAT, HERO, TIP = (84, 50), 13, (43, 22)
RANKS = ((206, 214, 222), (156, 226, 170), (196, 170, 255), (255, 206, 110))
LOW = {"day": (34, 92, 134), "dusk": (74, 58, 110), "night": (12, 24, 54)}


@lru_cache(maxsize=3)
def place(period):
    pixels, rng = Pixels(WIDTH, TALL), random.Random(21)
    top, low = SKIES[period]
    lit = lambda tone: tuple(round(value * part) for value, part in zip(tone, LIGHT[period]))
    for y in range(SHORE):
        pixels.rows[y] = [mix(top, low, (round(y / SHORE * 12) / 12) ** 1.25)] * WIDTH
    if period == "night":
        for index in range(60):
            pixels.dot(index * 47 % WIDTH, index * index * 5 % 26, (232, 238, 255), .3 + index % 4 * .16)
    x, y, tone = {"day": (104, 9, (255, 244, 200)), "dusk": (92, 25, (255, 214, 140)), "night": (100, 9, (226, 232, 246))}[period]
    for size, alpha in ((9, .2), (7, .3), (4.6, 1)):
        pixels.disc(x, y, size, tone, alpha)
    for tone, base, swing, pace, phase in (((150, 172, 190), 24, 6, .05, .9), ((104, 148, 120), 29, 4, .09, 2.2)):
        for x in range(WIDTH):
            crest = round(base - swing * (math.sin(x * pace + phase) + .4 * math.sin(x * pace * 2.6)) * .6)
            pixels.rect(x, crest, 1, SHORE - crest, lit(tone))
    for index in range(34):
        x, tall = index * 4 + rng.randrange(-1, 2), rng.randrange(5, 11)
        for step in range(tall):
            reach = 1 + step * .3
            pixels.rect(x - reach, SHORE - tall + step, reach * 2 + 1, 1, lit(mix((58, 104, 76), (82, 132, 88), index * 7 % 5 / 5)))
    pixels.rect(0, SHORE - 1, WIDTH, 1, lit((196, 180, 130)))
    for y in range(SHORE, TALL):
        # The water holds the sky upside down, and grows darker on the way here.
        deep = (y - SHORE) / (TALL - SHORE)
        pixels.rows[y] = [mix(mix(low, top, deep), LOW[period], .35 + .6 * deep)] * WIDTH
    for x in range(WIDTH):
        far = pixels.rows[SHORE - 4][x]
        for y in range(SHORE, SHORE + 7):
            pixels.dot(x, y, far, .5 * (1 - (y - SHORE) / 7))
    for index in range(20):
        # Reeds on the right, and three lily pads.
        x, tall = 108 + index * 17 % 19, 8 + index * 5 % 11
        for step in range(tall):
            pixels.dot(x + step * .08, 58 - step + index % 4, lit(mix((58, 112, 68), (130, 172, 92), step / tall)))
        if index % 3 == 0:
            pixels.rect(x + tall * .08, 56 - tall + index % 4, 1, 4, lit((130, 84, 58)))
    for x, y in ((98, 42), (99, 57), (54, 57)):
        for dy, half in ((0, 3), (1, 4), (2, 3)):
            pixels.rect(x - half, y + dy, half * 2, 1, lit((92, 154, 90) if dy != 2 else (64, 118, 74)))
        pixels.rect(x - 1, y - 1, 2, 1, lit((248, 196, 214)))
    for x in range(0, 38):
        for y in range(DECK, DECK + 3):
            pixels.rows[y][x] = lit((176, 124, 82) if y == DECK else (142, 96, 66) if x % 6 else (104, 70, 52))
    for x in (4, 20, 35):
        pixels.rect(x, DECK + 3, 2, 9, lit((104, 70, 52)))
        pixels.rect(x - 1, DECK + 11, 4, 1, WHITE, .25)
    pixels.rect(3, DECK - 5, 6, 5, lit((120, 132, 148)))
    pixels.rect(2, DECK - 6, 8, 1, lit((168, 180, 194)))
    return pixels


def _ripples(pixels, clock, period):
    shine = {"day": (232, 248, 252), "dusk": (255, 204, 160), "night": (176, 196, 240)}[period]
    for index in range(26):
        y = SHORE + 3 + index * 11 % (TALL - SHORE - 4)
        x = (index * 41 + clock * (1.2 + index % 4 * .5)) % (WIDTH + 12) - 6
        if y < DECK + 4 and x < 40:
            continue
        glow = .22 + .16 * math.sin(clock * 1.7 + index * 1.9)
        if glow > .15:
            pixels.rect(x, y, 2 + (y - SHORE) // 9, 1, shine, glow)
    for index in range(3):
        # Somebody is always down there.
        x, y = 62 + 38 * math.sin(clock * (.12 + index * .04) + index * 2), 54 + index * 5 + 2 * math.sin(clock * .4 + index)
        turn = 1 if math.cos(clock * (.12 + index * .04) + index * 2) > 0 else -1
        for dx in range(-4, 5):
            pixels.rect(x + dx, y - (abs(dx) < 3), 1, 1 + (abs(dx) < 3), LOW[period], .4)
        pixels.rect(x - turn * 6, y - 1, 1, 2, LOW[period], .4)


def _line(pixels, first, second, sag, tone):
    steps = round(max(abs(first[0] - second[0]), abs(first[1] - second[1]))) or 1
    for step in range(steps + 1):
        t = step / steps
        pixels.dot(first[0] + (second[0] - first[0]) * t, first[1] + (second[1] - first[1]) * t + math.sin(math.pi * t) * sag, tone, .75)


def pond_canvas(look, clock):
    """look holds period, stops, phase, t (seconds in this phase), words, detail, facts, keys, and dips or fish."""
    period, phase, t = look["period"], look["phase"], look["t"]
    pixels = place(period).copy()
    _ripples(pixels, clock, period)
    near = tuple(max(part, .66) for part in LIGHT[period])
    tip, end = TIP, None
    if phase == "cast":
        back = math.sin(math.pi * span(t, 0, .35))
        tip = TIP[0] - 22 * back, TIP[1] - 6 * back
        way = span(t, .28, .7)
        end = (tip[0] + (FLOAT[0] - tip[0]) * way, tip[1] + (FLOAT[1] - tip[1]) * way - 20 * math.sin(math.pi * way)) if way else (tip[0] - 2, tip[1] + 7)
    elif phase in ("wait", "bite"):
        dip = look.get("dip", 0.0)
        end = FLOAT[0], FLOAT[1] + .6 * math.sin(clock * 1.9) + (4 if phase == "bite" else 2 * dip)
        if phase == "bite":
            tip = TIP[0] + 5, TIP[1] + 6 + math.sin(clock * 26)
        for index in range(3):
            life = (clock * (1.6 if phase == "bite" else .35) + index / 3) % 1
            if phase == "bite" or index == 0 or dip:
                _ring(pixels, FLOAT[0], FLOAT[1] + 2, 2 + life * (13 if phase == "bite" else 7), WHITE, (1 - life) * (.7 if phase == "bite" else .3))
    elif phase == "caught":
        tip = TIP[0] - 5, TIP[1] - 3
    else:
        end = TIP[0] + .8 * math.sin(clock), TIP[1] + 13
    pixels.rect(HERO, DECK, 13, 1, (10, 8, 14), .35)
    art.draw_hero(pixels, HERO, DECK, look["stops"], clock=clock, hand=(12, 9 if phase != "cast" else 7))
    wood = tuple(round(value * part) for value, part in zip((214, 164, 104), near))
    pixels.line(HERO + 11, DECK - 9, tip[0], tip[1], wood)
    if end is not None:
        _line(pixels, tip, end, 0 if phase == "bite" else 5, (236, 240, 246))
        if phase != "bite" or int(clock * 8) % 2:
            pixels.rect(end[0] - 1, end[1] - 2, 3, 2, (232, 84, 74))
        pixels.rect(end[0] - 1, end[1], 3, 1, WHITE)
    if phase == "bite":
        draw_shaded(pixels, FLOAT[0] - 10, FLOAT[1] - 17, "Now!", GOLD)
    canvas = Canvas()
    if phase == "caught":
        _catch(pixels, look, t, clock)
    canvas.pixels(1, 1, pixels)
    if phase == "caught" and t > .7:
        _card(canvas, look, t)
    else:
        draw_title(canvas, 2, 3, "The pond", TONE, clock=clock, right=124)
    cave_scene.foot(canvas, look, TONE)
    return canvas


def _ring(pixels, x, y, reach, tone, alpha):
    for step in range(28):
        angle = step * math.tau / 28
        pixels.dot(x + math.cos(angle) * reach, y + math.sin(angle) * reach * .35, tone, alpha)


def _catch(pixels, look, t, clock):
    fish, ink = look["fish"], RANKS[look["fish"].rank]
    scale = 3
    w, h = fish_art.size(fish, scale)
    way = ease_out(span(t, 0, .75))
    x, y = FLOAT[0] + (63 - FLOAT[0]) * way, FLOAT[1] + (16 - FLOAT[1]) * way - 6 * math.sin(math.pi * way)
    if way >= .9:
        pixels.disc(63, 16, 20 + 2 * math.sin(clock * 2), ink, .28, soft=True)
        for index in range(8 + 6 * fish.rank):
            angle, life = index * 2.4, (clock * .4 + index * .13) % 1
            pixels.dot(63 + math.cos(angle) * (15 + 18 * life), 16 + math.sin(angle) * (8 + 9 * life), mix(ink, WHITE, .4), 1 - life)
    for index in range(14):
        # Water runs off whoever comes up.
        part = t * 1.5 - index * .03
        if 0 < part < 1:
            side = (index % 7 - 3) * 5
            pixels.dot(FLOAT[0] + side * part, FLOAT[1] - (14 + index % 4 * 4) * part + 26 * part * part, (220, 242, 252), 1 - part)
    wiggle = 1.2 * math.sin(clock * 9) * clamp(1.8 - t)
    fish_art.draw(pixels, fish, x - w / 2, y - h / 2 + wiggle, scale=scale)


def _card(canvas, look, t):
    fish = look["fish"]
    ink = RANKS[fish.rank]
    caption(canvas, 19, [(fish.name, mix(ink, WHITE, .3), True)])
    caption(canvas, 20, [(fish.words, INK)])
    if t > 1.0:
        parts = [(fishing.length(look["size"]), WHITE, True), (f"   ·   {fishing.RANKS[fish.rank]}", ink)]
        if look.get("first"):
            parts += [("   ·   ", INK), ("new", (255, 236, 150), True), (f"   ·   +{look['gold']:,} gold", GOLD)]
        elif look.get("record"):
            parts += [("   ·   ", INK), ("your longest so far", (255, 236, 150), True)]
        caption(canvas, 22, parts)


# ------------------------------------------------------------ the tank at home

BOX = (4, 13, 118, 45)


@lru_cache(maxsize=1)
def _room():
    """The glass from very close, with a little of the room around it."""
    pixels = Pixels(WIDTH, TALL)
    for y in range(TALL):
        pixels.rows[y] = [mix((58, 42, 44), (30, 24, 32), y / TALL)] * WIDTH
    left, top, wide, tall = BOX
    pixels.sprite(fish_art.still(wide, tall), left, top)
    for index in range(7):
        x = left + 8 + index * 17
        for step in range(tall - 6):
            pixels.rect(x + step * .3, top + step, 5, 1, (220, 246, 255), .05 * (1 - step / tall))
    for x, y, size in ((30, 6, 5), (36, 4, 3), (92, 5, 4)):
        for dy in range(size):
            half = size * math.sqrt(1 - ((size - dy) / (size + 1)) ** 2) * 1.3
            pixels.rect(left + x - half, top + tall - y - size + dy + 2, half * 2, 1, mix((150, 152, 166), (96, 98, 116), dy / size))
    pixels.rect(left - 2, top - 2, wide + 4, 2, (190, 212, 222))
    pixels.rect(left - 2, top + tall, wide + 4, 2, (150, 100, 70))
    pixels.rect(left - 2, top, 2, tall, (150, 182, 196))
    pixels.rect(left + wide, top, 2, tall, (150, 182, 196))
    return pixels


def swimmers(fishes, clock, star=None, food=None):
    """[(fish, scale, x, y, left)] for the whole tank. The place of honour is large and in the middle."""
    placed, honoured = [], False
    for index, fish in enumerate(fishes):
        if fish is star and not honoured:
            honoured = True
            w, h = fish_art.size(fish, 2)
            phase = clock * .16
            placed.append((fish, 2, 63 - w / 2 + 14 * math.sin(phase), 30 - h / 2 + 2 * math.sin(clock * .7), math.cos(phase) < 0))
            continue
        x, y, left = fish_art.swim(fish, index, clock, BOX, food=food)
        placed.append((fish, 1, x, y, left))
    return placed


def tank_canvas(look, clock):
    """look holds fishes, star, chosen, known, fed (seconds), name, words, facts, keys."""
    pixels = _room().copy()
    fed = look.get("fed", 99.0)
    food = (clamp(fed - .6) * (1 - span(fed, 4.5, 6)), .5) if fed < 6 else None
    fish_art.plants(pixels, BOX, clock, 11)
    if fed < 4.5:
        for index in range(18):
            fall = fed * (2.6 + index % 5 * .5)
            if fall < 5 + index % 6 * 2:
                pixels.dot(63 + (index * 7 % 31 - 15) + math.sin(clock * 2 + index), BOX[1] + 1 + fall, (240, 176, 96))
    for fish, scale, x, y, left in swimmers(look["fishes"], clock, look["star"], food):
        here = fish is look["chosen"]
        if here:
            w, h = fish_art.size(fish, scale)
            pixels.disc(x + w / 2, y + h / 2, w * .75, (220, 250, 255), .3, soft=True)
        fish_art.draw(pixels, fish, x, y, left, scale, flash=.16 + .1 * math.sin(clock * 4) if here else 0)
    fish_art.bubbles(pixels, BOX, clock, 9)
    if look["star"]:
        pixels.rect(50, 59, 27, 1, GOLD)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Aquarium", TONE, clock=clock, right=124)
    chosen = look["chosen"]
    ink = RANKS[chosen.rank]
    row = [("‹  ", GOLD, True)]
    for fish in fishing.FISH:
        known = look["known"](fish)
        row.append(("● " if known else "○ ", WHITE if fish is chosen else RANKS[fish.rank] if known else dim(INK, .55), fish is chosen))
    caption(canvas, 31, [*row, (" ›", GOLD, True)])
    caption(canvas, 32, [(look["name"], ink, True)])
    caption(canvas, 33, [(look["words"], INK)])
    cave_scene.facts(canvas, 34, look["facts"])
    cave_scene.hint(canvas, 36, 1, WIDTH, look["keys"], ink=TONE)
    return canvas
