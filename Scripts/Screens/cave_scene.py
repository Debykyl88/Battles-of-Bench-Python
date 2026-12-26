"""The rooms of the Troll Caves: rock, doors, furniture, creatures and the little map."""
from functools import lru_cache
import math
import random

from Scripts.Caves.layout import KINDS
from Scripts.Classes.fight import fight_of
from Scripts.Screens import duel_art as art
from Scripts.Screens.canvas import EDGE, GOLD, HEIGHT, INK, MUTED, WIDTH, Canvas, Pixels, bake, clamp, dim, draw_title, ease_out, flare, hint, lay, mix, text_width
from Scripts.Screens.home_scene import Spot, flipped_hero
from Scripts.Screens.room_scene import label_col, walk_hero

WHITE, STONE, TALL = (255, 255, 255), (150, 150, 160), HEIGHT * 2
WALL, FEET = 54, 59  # where the wall meets the ground, and where everybody stands
# Dark rock, light rock, ground and glow. Every floor has its own; after five they repeat.
TONES = (
    ((14, 22, 30), (44, 66, 72), (60, 74, 74), (112, 226, 206)),
    ((18, 18, 38), (56, 54, 98), (66, 66, 94), (150, 176, 255)),
    ((32, 20, 20), (92, 62, 48), (94, 72, 58), (255, 190, 104)),
    ((28, 16, 32), (84, 48, 82), (88, 62, 84), (250, 150, 206)),
    ((14, 26, 20), (46, 78, 54), (64, 84, 60), (190, 240, 120)),
)
INKS = {"start": (206, 214, 224), "combat": (255, 158, 132), "elite": (255, 120, 120), "boss": (255, 206, 104), "event": (190, 176, 255), "reward": (255, 226, 130),
        "corrupted": (222, 132, 255), "respite": (160, 236, 170), "store": (244, 196, 120), "crystals": (136, 224, 255), "forge": (255, 176, 104), "well": (140, 200, 240)}
NAMES = {
    "start": ("The way in",), "combat": ("Mushroom hall", "Narrow bridge", "Flooded tunnel"), "elite": ("Bone gate", "Rubble throne"), "boss": ("The deep hall",),
    "event": ("Occurrence",), "reward": ("Crystal nook", "Troll pantry", "Old mine cart"), "corrupted": ("Purple altar", "Cracked mirrors"),
    "respite": ("Under the roots", "Warm spring"), "store": ("The mole's cart", "The mole's carpet"), "crystals": ("Crystal ring",), "forge": ("Troll forge",), "well": ("Wishing well",),
}
# Where each door is: its middle, and where the hero stops in front of it.
DOORS = {"west": (6, 14), "north": (33, 43), "south": (93, 69), "east": (119, 98)}
CRYSTALS = ((104, 232, 214), (250, 206, 110), (244, 134, 172), (156, 164, 255), (150, 232, 130))
SYMBOLS = "●▲◆★✚"
MIDDLE = 63

MOLE = bake((
    "....kkkkkk....", "...kbbbbbbk...", "..kbbbbbbbbk..", "..bggbbbbggb..", "..bgwgbbgwgb..", "..bggbppbggb..", "..bbbpnnpbbb..", "...bbbppbbb...", "...vvvvvvvv...",
    "..bvvvyvvvvb..", ".bbvvvvvvvvbb.", ".ppvvvyvvvvpp.", "...vvvvvvvv...", "...bbbbbbbb...", "...bbb..bbb...", "...ppp..ppp...",
), (("k", (214, 170, 84)), ("b", (92, 78, 88)), ("g", (52, 46, 58)), ("w", (240, 246, 255)), ("p", (242, 166, 170)), ("n", (214, 110, 124)), ("v", (74, 116, 104)), ("y", (246, 208, 120))))
CHEST = bake((
    "..bbbbbbbbbbbb..", ".bBBBBBBBBBBBBb.", ".bBBBBByyBBBBBb.", "bbbbbbbyybbbbbbb", "yyyyyyyyyyyyyyyy", "bBBBBBykkyBBBBBb", "bBBBBBykkyBBBBBb", "bBBBBBByyBBBBBBb", "bBBBBBBBBBBBBBBb", "bbbbbbbbbbbbbbbb",
), (("b", (92, 60, 44)), ("B", (150, 102, 66)), ("y", (236, 190, 98)), ("k", (52, 38, 34))))
OPEN = bake((
    ".bbbbbbbbbbbbbb.", "bkkkkkkkkkkkkkkb", "bkkkkkkkkkkkkkkb", "yyyyyyyyyyyyyyyy", "bwwYYwYYYwYYwYwb", "yyyyyyyyyyyyyyyy", "bBBBBBykkyBBBBBb", "bBBBBBByyBBBBBBb", "bBBBBBBBBBBBBBBb", "bbbbbbbbbbbbbbbb",
), (("b", (92, 60, 44)), ("B", (150, 102, 66)), ("y", (236, 190, 98)), ("k", (52, 38, 34)), ("w", (255, 250, 214)), ("Y", (255, 214, 110))))
WHELP = bake((
    "..........ww....", ".y.y.....wWw....", ".yOOO...wWWw....", "OOkOOo..WWw.....", "OOOOOOooOOO.....", ".ttOOOOOOOOo..o.", "...LLOOOOOOOooO.", "...LLLOOOOOOOo..", "....OO..OOo.....", "....yy..yy......",
), (("O", (232, 116, 84)), ("o", (176, 76, 62)), ("L", (250, 202, 140)), ("W", (160, 62, 66)), ("w", (210, 104, 88)), ("y", (255, 236, 150)), ("k", (40, 24, 30)), ("t", (250, 244, 226))))
TROLLET = bake((
    "....MMMMM...", "..gGMMMMMM..", ".GGGGGGGGGg.", ".GkGGkGGGGg.", "nGGGGGGGGGgg", "nGGddddGGGg.", "..gGGGGGGg..", "..GGLLLLGG..", ".GG.LLLLG.G.", ".GG.pppp.GG.", "....GG.GG...", "...GGG.GGG..",
), (("G", (122, 160, 148)), ("g", (82, 114, 110)), ("M", (110, 160, 84)), ("n", (102, 134, 128)), ("L", (164, 194, 172)), ("k", (30, 34, 40)), ("d", (60, 46, 52)), ("p", (168, 92, 76))))
ARM = bake((
    "......hhhhh.......", "....hhHHHHHhhh....", "...hHHHHHHHHHHhh..", "..hHHhHHHHhHHHHHh.", ".ss.hHHhHHHHhHHHHh", "sssshHHHHHHHHHHHHh", "ssss.hHHhHHHhHHHHh", "ss.ss.hhHHHHHHHHh.", ".s.ss...hhhhhhhh..", "...s..............",
), (("h", (104, 74, 54)), ("H", (142, 104, 74)), ("s", (226, 178, 146))))
BASKET = bake((
    "....bbbbbb....", "...b......b...", "..b...rr...b..", ".bwwwwrrwwwwb.", ".bBbBbBbBbBbb.", ".bbBbBbBbBbBb.", ".bBbBbBbBbBbb.", "..bbbbbbbbbb..",
), (("b", (128, 88, 54)), ("B", (182, 134, 84)), ("w", (246, 242, 234)), ("r", (232, 96, 96))))


# The regions below have their own colours, whatever the depth.
LANDS = {
    "mushrooms": ((20, 16, 38), (76, 60, 108), (66, 74, 90), (255, 150, 206)),
    "halls": ((8, 20, 34), (42, 92, 114), (50, 96, 112), (130, 224, 240)),
    "vaults": ((24, 18, 46), (98, 86, 150), (86, 78, 122), (206, 176, 255)),
}


def setting(trip):
    """What the pictures of a floor depend on: its region, or its depth in the Old Tunnels."""
    return trip.region.key if trip.region.key in LANDS else trip.depth


def tone(depth):
    return LANDS[depth] if depth in LANDS else TONES[(depth - 1) % len(TONES)]


# --------------------------------------------------------------------- rock

def _mushroom(pixels, x, feet, tall, glow, big=1):
    pixels.disc(x, feet - tall, 5 + 3 * big, glow, .24, soft=True)
    pixels.rect(x - (big > 1), feet - tall, 1 + (big > 1) * 2, tall, mix(glow, (232, 228, 214), .7))
    for line in range(1 + big):
        wide = (1 + line) * (1 + big)
        pixels.rect(x - wide, feet - tall - 1 - big + line, wide * 2 + 1, 1, mix(glow, WHITE, .3 - .15 * line))
    if big > 1:
        for dx in (-3, 1, 4):
            pixels.dot(x + dx, feet - tall - 1, WHITE, .8)


def _crystal(pixels, x, feet, tall, color, lit=.0):
    pixels.disc(x, feet - tall / 2, tall * .9, color, .16 + .4 * lit, soft=True)
    for y in range(tall):
        wide = 2 if 2 < y < tall - 1 else 1 if y else 0
        shade = mix(color, WHITE, .35 + .5 * lit) if y < tall * .4 else color
        pixels.rect(x - wide, feet - tall + y, wide * 2 + 1, 1, dim(shade, .72 + .28 * lit))
        pixels.dot(x - wide, feet - tall + y, mix(color, WHITE, .5 + .4 * lit))


def _arch(pixels, x, way, colors):
    """A door in the rock. North leads up some steps, south leads down."""
    dark, light, ground, glow = colors
    if way in ("west", "east"):
        side = 0 if way == "west" else WIDTH - 13
        for y in range(27, 66):
            bend = max(0, 5 - (y - 27)) ** 1.4 / 2
            for dx in range(13):
                inner = dx if way == "west" else 12 - dx
                if inner < 11 - bend:
                    shade = mix(glow, (8, 9, 14), clamp(.72 + inner * .03))
                    pixels.dot(side + dx, y, shade if y < 62 else mix(shade, ground, .5))
                elif inner < 13 - bend:
                    pixels.dot(side + dx, y, mix(light, WHITE, .12))
        return
    for y in range(29, WALL + 5):
        half = min(8, 3 + (y - 29) * 1.1)
        for dx in range(-round(half) - 1, round(half) + 2):
            if abs(dx) > half:
                pixels.dot(x + dx, y, mix(light, WHITE, .16))
            else:
                pixels.dot(x + dx, y, mix(glow, (8, 9, 14), .78))
    for step in range(5):
        y = WALL + 3 - step * 3 if way == "north" else WALL - 7 + step * 3
        wide = 7 - step if way == "north" else 3 + step
        pixels.rect(x - wide, y, wide * 2 + 1, 2, mix(ground, WHITE if way == "north" else (8, 8, 12), .08 * step if way == "north" else .5 - .1 * step))
        pixels.rect(x - wide, y, wide * 2 + 1, 1, mix(ground, WHITE, .25 if way == "north" else .1))


def _sign(pixels, x, ink):
    """A little board above a door."""
    pixels.rect(x - 5, 25, 11, 3, (104, 74, 52))
    pixels.rect(x - 5, 25, 11, 1, (146, 106, 72))
    pixels.rect(x - 2, 26, 5, 1, ink)


@lru_cache(maxsize=24)
def cavern(depth, seed, kind, look, doors):
    """The resting picture of a room: rock, doors and whatever never moves."""
    colors = dark, light, ground, glow = tone(depth)
    rng, pixels = random.Random(f"{seed}|{kind}"), Pixels(WIDTH, TALL)
    waves = [(rng.uniform(.03, .2), rng.uniform(0, math.tau), rng.uniform(.4, 1)) for _ in range(6)]
    for y in range(TALL):
        for x in range(WIDTH):
            if y < WALL:
                rock = sum(size * math.sin(x * speed + y * speed * 1.7 * (-1) ** index + turn) for index, (speed, turn, size) in enumerate(waves)) / 4
                shade = clamp(.30 + .34 * y / WALL + .3 * rock - .22 * (abs(x - MIDDLE) / MIDDLE) ** 2)
                pixels.rows[y][x] = mix(dark, light, round(shade * 9) / 9)
            else:
                pixels.rows[y][x] = mix(ground, dark, clamp((y - WALL) / (TALL - WALL)) ** .8 * .85)
    for x in range(WIDTH):
        pixels.rows[WALL][x] = mix(ground, WHITE, .14)
    if depth in LANDS:
        {"mushrooms": _forest, "halls": _halls, "vaults": _vaults}[depth](pixels, colors, rng)
    x = 0
    while x < WIDTH:
        wide, drop = rng.randrange(3, 8), rng.randrange(3, 15)
        for y in range(drop):
            left = wide * (1 - y / drop) / 2
            pixels.rect(x + wide / 2 - left, y, max(1, round(left * 2)), 1, dim(dark, .7))
        x += wide + rng.randrange(0, 3)
    for _ in range(46):
        x, y = rng.randrange(WIDTH), rng.randrange(WALL + 2, TALL)
        pixels.rect(x, y, rng.randrange(1, 4), 1, mix(pixels.rows[y][x], light if rng.random() < .5 else dark, .4))
    for name in doors:
        _arch(pixels, DOORS[name][0], name, colors)
    for x in (18, 107) if kind in ("event", "crystals", "counter") else (18, 47, 78, 107):
        x += rng.randrange(-2, 3)
        if rng.random() < .75:
            _mushroom(pixels, x, WALL + 1, rng.randrange(2, 5), glow)
    painter = FURNITURE.get((kind, look)) or FURNITURE.get(kind)
    if painter:
        painter(pixels, colors, rng)
    if depth == "halls" and (kind, look) not in (("combat", 1), ("combat", 2)):
        _reflect(pixels, colors)
    return pixels


# ------------------------------------------------------------------ regions

def _forest(pixels, colors, rng):
    """Mushrooms as tall as trees, behind everything else."""
    for index in range(11):
        x, tall, cap = round((index + rng.uniform(.1, .9)) * WIDTH / 11), rng.randrange(12, 34), rng.randrange(4, 9)
        glow, near = rng.choice(((255, 140, 196), (140, 236, 200), (190, 156, 255))), rng.uniform(.3, .62)
        pixels.disc(x, WALL - tall, cap * 2.2, glow, .16, soft=True)
        for y in range(tall):
            pixels.rect(x - 1 + math.sin(y * .15 + index) * .9, WALL - y, 3 if cap > 6 else 2, 1, mix((206, 192, 206), colors[0], near))
        for row in range(cap):
            half = cap * math.sqrt(1 - ((cap - row) / (cap + .5)) ** 2) + 1
            pixels.rect(x - half, WALL - tall - cap + row, half * 2 + 1, 1, mix(mix(glow, WHITE, .3 * (1 - row / cap)), colors[0], near * .8))
        for spot in range(3):
            pixels.dot(x - cap / 2 + spot * cap / 2, WALL - tall - 1 - spot % 2 * 2, (255, 244, 232), .7)


def _halls(pixels, colors, rng):
    """Old masonry, and light that falls through holes in the ceiling."""
    for y in range(18, WALL, 7):
        pixels.rect(0, y, WIDTH, 1, colors[0], .28)
        for x in range(y // 7 % 2 * 7, WIDTH, 14):
            pixels.rect(x, y, 1, 7, colors[0], .22)
    for x in (24, 63, 103):
        x += rng.randrange(-5, 6)
        for y in range(WALL):
            pixels.rect(x + y * .22, y, 8, 1, (190, 240, 250), .15 * (1 - y / WALL) + .05)


def _reflect(pixels, colors):
    """The floor is under water: it shows the room upside down."""
    for y in range(60, TALL):
        for x in range(WIDTH):
            above = pixels.rows[max(0, 2 * 59 - y - 2)][min(WIDTH - 1, max(0, x + round(math.sin(y * 1.7) * 1.4)))]
            pixels.rows[y][x] = mix(mix(above, colors[3], .24), colors[0], .62 + .3 * clamp((y - 60) / (TALL - 60)))


def _vaults(pixels, colors, rng):
    """Walls that are cut like a jewel, with colours breaking on them."""
    slopes = [(rng.uniform(-.8, .8), rng.randrange(16, 30), rng.randrange(40)) for _ in range(3)]
    for y in range(WALL):
        for x in range(WIDTH):
            facet = sum(int((x + y * slope + shift) // size) for slope, size, shift in slopes)
            pixels.rows[y][x] = mix(pixels.rows[y][x], colors[1] if facet % 3 else mix(colors[1], WHITE, .28), (.5, .18, .34)[facet % 3])
    for index, ink in enumerate(((255, 140, 170), (255, 220, 140), (150, 240, 180), (140, 200, 255))):
        for y in range(6, WALL - 4):
            pixels.rect(84 - y * .55 + index * 2, y, 2, 1, ink, .2)
    for x, tall in ((9, 12), (28, 8), (90, 9), (117, 14)):
        _crystal(pixels, x, WALL + 1, tall, rng.choice(CRYSTALS))


# ---------------------------------------------------------------- furniture

def _hall(pixels, colors, rng):
    for x, tall in ((20, 15), (46, 22), (52, 11), (76, 13), (81, 24), (106, 17)):
        _mushroom(pixels, x, WALL + 2, tall, colors[3], 2)


def _bridge(pixels, colors, rng):
    for y in range(WALL + 1, TALL):
        pixels.rows[y] = [mix(colors[0], (4, 5, 9), clamp((y - WALL) / 12))] * WIDTH
    for x in range(0, WIDTH):
        sag = round(2 * math.sin(math.pi * x / WIDTH))
        pixels.rect(x, 58, 1, 2, (128, 92, 62) if x % 5 else (84, 58, 42))
        pixels.dot(x, 58, (166, 122, 82) if x % 5 else (96, 68, 48))
        if x % 13 == 6:
            pixels.rect(x, 50 + sag, 1, 8 - sag, (112, 80, 56))
        pixels.dot(x, 50 + round(2.4 * abs(math.sin((x - 6) * math.pi / 13))) + sag, (190, 160, 116))


def _flood(pixels, colors, rng):
    for y in range(0, WALL):
        pixels.rect(60 + round(math.sin(y * .5)), y, 9, 1, mix(colors[3], colors[1], .55), .5)
        pixels.rect(62, y, 2, 1, mix(colors[3], WHITE, .4), .5)
    for y in range(61, TALL):
        for x in range(WIDTH):
            calm = clamp((y - 60) / 6)
            pixels.dot(x, y, mix(mix(colors[3], colors[0], .62 + .24 * calm), WHITE, .22 * (1 - calm) * (math.sin(x * .35 + y * 1.9) > .82)))


def _bones(pixels, colors, rng):
    bone, shade = (226, 220, 200), (166, 158, 146)
    for side in (-1, 1):
        for index in range(4):
            root = MIDDLE + side * (12 + index * 8)
            for step in range(26 - index * 3):
                bend = math.sin(step / (26 - index * 3) * 1.8) * 7
                pixels.rect(root + side * bend - 1, WALL - step, 2, 1, bone if side < 0 else shade)
    pixels.disc(MIDDLE, 33, 7, bone)
    pixels.rect(MIDDLE - 5, 38, 11, 4, shade)
    for x in (MIDDLE - 4, MIDDLE + 2):
        pixels.rect(x, 32, 3, 4, (30, 26, 34))
    for x in range(MIDDLE - 4, MIDDLE + 5, 2):
        pixels.rect(x, 40, 1, 3, bone)


def _throne(pixels, colors, rng):
    for _ in range(70):
        x = rng.gauss(MIDDLE + 8, 13)
        size = rng.randrange(2, 6)
        y = WALL + 2 - max(0, 16 - abs(x - MIDDLE - 8) * .8) * rng.random()
        pixels.rect(x, y - size, size + 1, size, mix(colors[1], WHITE, rng.uniform(0, .2)))
        pixels.rect(x, y - 1, size + 1, 1, colors[0])
    pixels.rect(MIDDLE + 1, 29, 18, 26, mix(colors[1], WHITE, .24))
    pixels.rect(MIDDLE + 4, 32, 12, 18, dim(colors[1], .72))
    for x in (MIDDLE, MIDDLE + 17):
        pixels.rect(x, 26, 3, 5, GOLD)


def _pillars(pixels, colors, rng):
    for x in (20, 46, 76, 102):
        pixels.rect(x, 0, 6, WALL + 1, mix(colors[1], WHITE, .1))
        pixels.rect(x + 4, 0, 2, WALL + 1, dim(colors[1], .7))
        pixels.rect(x - 2, WALL - 2, 10, 4, mix(colors[1], WHITE, .18))
        pixels.rect(x + 1, 24, 3, 3, GOLD)
        pixels.disc(x + 2, 24, 9, (255, 176, 90), .22, soft=True)


def _nook(pixels, colors, rng):
    for x, tall in ((17, 9), (22, 14), (45, 12), (50, 20), (78, 23), (84, 15), (105, 11), (109, 17)):
        _crystal(pixels, x, WALL + 1, tall, mix(colors[3], rng.choice(CRYSTALS), .4))


def _pantry(pixels, colors, rng):
    for y in (33, 41, 49):
        pixels.rect(46, y, 36, 2, (112, 80, 56))
        pixels.rect(46, y, 36, 1, (150, 110, 76))
        x = 48
        while x < 78:
            jar = rng.choice(((198, 90, 84), (214, 176, 90), (124, 172, 104), (150, 120, 180), (226, 214, 190)))
            tall, wide = rng.randrange(3, 6), rng.randrange(3, 5)
            pixels.rect(x, y - tall, wide, tall, jar)
            pixels.rect(x, y - tall, wide, 1, (226, 220, 208))
            x += wide + rng.randrange(1, 3)
    for x, ink in ((86, (214, 168, 140)), (90, (190, 84, 78)), (44, (206, 176, 110))):
        pixels.line(x, 0, x, 26, (120, 96, 72))
        pixels.rect(x - 1, 26, 3, 8, ink)


def _rails(pixels, colors, rng):
    for x in range(0, WIDTH, 6):
        pixels.rect(x, WALL + 1, 3, 4, (92, 66, 48))
    for y in (WALL + 1, WALL + 4):
        pixels.rect(0, y, WIDTH, 1, (168, 172, 186))
    for x in (44, 84):
        pixels.rect(x, 26, 4, WALL - 25, (116, 82, 56))
        pixels.rect(x, 26, 1, WALL - 25, (156, 114, 78))
    pixels.rect(41, 25, 50, 4, (128, 92, 62))
    pixels.rect(41, 25, 50, 1, (166, 122, 82))
    pixels.rect(64, 29, 1, 4, (90, 80, 70))
    pixels.disc(64, 35, 10, (255, 206, 120), .4, soft=True)
    pixels.rect(63, 33, 3, 4, (255, 226, 150))


def _altar(pixels, colors, rng):
    violet = (188, 92, 240)
    pixels.disc(MIDDLE, 34, 26, violet, .22, soft=True)
    for x, tall in ((44, 13), (50, 21), (77, 19), (83, 12)):
        _crystal(pixels, x, WALL + 1, tall, violet)
    pixels.rect(MIDDLE - 10, 49, 21, 9, (62, 48, 76))
    pixels.rect(MIDDLE - 12, 47, 25, 3, (96, 74, 116))
    pixels.rect(MIDDLE - 12, 47, 25, 1, (140, 110, 166))
    for x in (MIDDLE - 5, MIDDLE, MIDDLE + 5):
        pixels.rect(x, 52, 1, 3, violet)


def _mirrors(pixels, colors, rng):
    for x, top in ((47, 30), (63, 26), (79, 30)):
        pixels.rect(x - 6, top, 13, WALL - top + 1, (120, 84, 150))
        for y in range(top + 1, WALL):
            for dx in range(-5, 6):
                pixels.dot(x + dx, y, mix((196, 170, 236), (72, 48, 104), clamp((y - top) / 30 + dx * .02)))
        turn = x
        for y in range(top + 1, WALL, 1):
            turn += rng.choice((-1, 0, 1))
            pixels.dot(max(x - 5, min(x + 5, turn)), y, (28, 18, 40))


def _roots(pixels, colors, rng):
    for index in range(9):
        x, thick = 38 + index * 6.5, 3
        for y in range(0, rng.randrange(16, 38)):
            x += math.sin(y * .23 + index * 1.7) * .55
            pixels.rect(x, y, max(1, round(thick - y / 14)), 1, (118, 86, 60) if index % 2 else (94, 68, 50))
    pixels.rect(75, 52, 16, 6, (150, 96, 84))
    pixels.rect(75, 52, 16, 2, (206, 150, 126))
    pixels.rect(75, 50, 5, 3, (232, 224, 208))


def _spring(pixels, colors, rng):
    for y in range(WALL + 1, 60):
        half = 19 * math.sqrt(max(0, 1 - ((y - 56) / 3.8) ** 2))
        pixels.rect(MIDDLE + 6 - half - 2, y, half * 2 + 4, 1, mix(colors[1], WHITE, .24))
        pixels.rect(MIDDLE + 6 - half, y, half * 2, 1, mix((104, 206, 214), (40, 98, 120), (y - WALL) / 9))
    for x, size in ((50, 3), (81, 3)):
        pixels.disc(x, WALL + 2, size, mix(colors[1], WHITE, .2))


def _cart(pixels, colors, rng):
    for index in range(9):
        pixels.rect(46 + index * 4, 28, 4, 5, (214, 92, 84) if index % 2 else (240, 232, 216))
        pixels.rect(47 + index * 4, 33, 2, 1, (214, 92, 84) if index % 2 else (240, 232, 216))
    for x in (47, 80):
        pixels.rect(x, 33, 2, 18, (112, 80, 56))
    pixels.rect(44, 50, 40, 6, (130, 92, 62))
    pixels.rect(44, 50, 40, 1, (176, 130, 88))
    for x in (50, 78):
        pixels.disc(x, 58, 4, (92, 66, 48))
        pixels.disc(x, 58, 1.5, (176, 130, 88))


def _carpet(pixels, colors, rng):
    for y in range(54, 60):
        lean = (y - 54) * 1.2
        pixels.rect(42 - lean, y, 44 + lean * 2, 1, (156, 58, 72) if y not in (55, 58) else (240, 196, 110))
        for x in range(round(46 - lean), round(84 + lean), 8):
            pixels.dot(x, y, (250, 220, 150), .7 if y % 3 == 0 else 0)
    pixels.line(MIDDLE + 1, 0, MIDDLE + 1, 26, (90, 74, 62))
    pixels.disc(MIDDLE + 1, 31, 20, (255, 190, 110), .32, soft=True)
    for y in range(26, 35):
        half = 3 + (y - 26) * .8 if y < 31 else 7 - (y - 31)
        pixels.rect(MIDDLE + 1 - half, y, half * 2 + 1, 1, mix((255, 214, 130), (214, 104, 84), (y - 26) / 9))


def _anvil(pixels, colors, rng):
    pixels.disc(MIDDLE + 12, 40, 21, (255, 120, 56), .34, soft=True)
    pixels.rect(MIDDLE + 4, 26, 18, WALL - 24, (74, 62, 66))
    pixels.rect(MIDDLE + 4, 26, 18, 2, (118, 100, 100))
    pixels.rect(MIDDLE + 7, 38, 12, 14, (34, 22, 26))
    for x in range(MIDDLE + 6, MIDDLE + 20, 6):
        pixels.rect(x, 30, 4, 1, (54, 46, 52))
    for row, (left, wide) in enumerate(((-9, 19), (-7, 17), (-5, 12), (-3, 7), (-3, 7), (-5, 11), (-6, 13))):
        pixels.rect(MIDDLE - 8 + left, 51 + row, wide, 1, mix((96, 104, 124), WHITE, .3 if row == 0 else 0))


def _well(pixels, colors, rng):
    for x in (MIDDLE - 12, MIDDLE + 11):
        pixels.rect(x, 38, 2, 16, (112, 80, 56))
    for row in range(6):
        pixels.rect(MIDDLE - 6 - row * 2, 33 + row, 14 + row * 4, 1, mix((150, 74, 62), (92, 48, 48), row / 6))
    pixels.rect(MIDDLE - 10, 40, 21, 1, (150, 110, 76))
    for row in range(3):
        for index in range(7):
            pixels.rect(MIDDLE - 15 + index * 4 + row % 2 * 2, 50 + row * 3, 4, 3, mix(STONE, colors[0], .15 + .12 * ((index + row) % 3)))
            pixels.rect(MIDDLE - 15 + index * 4 + row % 2 * 2, 50 + row * 3, 4, 1, mix(STONE, WHITE, .1))
    pixels.rect(MIDDLE - 12, 48, 25, 3, (18, 26, 40))


def _shaft(pixels, colors, rng):
    for y in range(0, FEET):
        half = 7 + y * .2
        pixels.rect(MIDDLE - half, y, half * 2, 1, (255, 246, 214), .13)
    # The ladder comes out of the light below the title.
    for y in range(12, WALL + 2):
        for x in (MIDDLE - 5, MIDDLE + 5):
            pixels.dot(x, y, (128, 92, 62), clamp((y - 11) / 6))
        if y % 5 == 0:
            pixels.rect(MIDDLE - 4, y, 9, 1, (166, 122, 82), clamp((y - 11) / 6))


FURNITURE = {
    "start": _shaft, ("combat", 0): _hall, ("combat", 1): _bridge, ("combat", 2): _flood, ("elite", 0): _bones, ("elite", 1): _throne, "boss": _pillars,
    ("reward", 0): _nook, ("reward", 1): _pantry, ("reward", 2): _rails, ("corrupted", 0): _altar, ("corrupted", 1): _mirrors,
    ("respite", 0): _roots, ("respite", 1): _spring, ("store", 0): _cart, ("store", 1): _carpet, "forge": _anvil, "well": _well,
}


def hole(pixels, clock, colors):
    """The way down: a hole with a ladder and a draft."""
    for y in range(55, 62):
        half = 11 * math.sqrt(max(0, 1 - ((y - 58) / 3.8) ** 2))
        pixels.rect(52 - half - 1, y, half * 2 + 2, 1, mix(colors[2], WHITE, .3))
        pixels.rect(52 - half, y, half * 2, 1, (6, 7, 12))
    for x in (48, 55):
        pixels.rect(x, 46, 1, 12, (166, 122, 82))
    for y in (48, 52, 56):
        pixels.rect(48, y, 8, 1, (190, 146, 100))
    for index in range(4):
        life = (clock * .4 + index / 4) % 1
        pixels.dot(46 + index * 4 + math.sin(clock + index) * 2, 56 - life * 16, colors[3], .5 * math.sin(math.pi * life))


def rope(pixels, clock):
    """A rope that leads home."""
    sway = math.sin(clock * 1.3) * 1.4
    for y in range(24, 52):
        pixels.dot(74 + sway * y / 52, y, (214, 184, 130) if y % 4 else (150, 120, 80), clamp((y - 23) / 5))
    pixels.rect(72 + sway, 52, 5, 2, (176, 140, 92))
    pixels.disc(74, 30, 11, (255, 246, 214), .25, soft=True)


# ---------------------------------------------------------------- creatures

def figure(pixels, key, clock, stops=(), feet=FEET, late=()):
    """Whoever or whatever an Occurrence is about, around the middle of the room."""
    x, bob = MIDDLE, max(0, round(math.sin(clock * 2) * .55))
    if key == "potions":
        pixels.rect(x + 4, feet - 9, 22, 2, (176, 130, 88))
        for leg in (x + 5, x + 24):
            pixels.rect(leg, feet - 7, 1, 7, (112, 80, 56))
        for index, ink in enumerate(((232, 84, 104), (126, 224, 140), (150, 170, 255), (250, 206, 110))):
            top = feet - 14 + (round(math.sin(clock * 3 + index)) if index == int(clock) % 4 else 0)
            pixels.rect(x + 7 + index * 5, top, 1, 2, (222, 232, 240))
            pixels.rect(x + 6 + index * 5, top + 2, 3, 3, ink)
        from Scripts.Screens.woods_scene import goblin
        goblin(pixels, x - 13, feet, clock)
    elif key == "lost":
        pixels.rect(x - 15, feet - 25, 31, 18, (120, 86, 60))
        pixels.rect(x - 13, feet - 23, 27, 14, (34, 28, 36))
        pixels.disc(x, feet - 18, 12, (255, 206, 130), .3, soft=True)
        art.draw_portrait(pixels, "Goblin", x - 8, feet - 9 + 5, clock=clock)
        pixels.rect(x - 17, feet - 9, 35, 3, (166, 122, 82))
        pixels.rect(x - 14, feet - 6, 29, 6, (104, 74, 52))
        pixels.rect(x + 6, feet - 12, 5, 3, (232, 196, 104))
    elif key == "bridge":
        for y in range(feet + 1, feet + 5):
            pixels.rect(x - 21 + (y - feet) // 2, y, 11 - (y - feet), 1, (10, 10, 16))
        for dx in range(-23, -8):
            pixels.rect(x + dx, feet - round(2.5 * math.sin((dx + 23) / 14 * math.pi)), 1, 2, (176, 130, 88) if dx % 3 else (120, 86, 60))
        pixels.sprite(TROLLET, x - 4, feet - 12 + bob)
        pixels.rect(x + 9, feet - 14, 1, 14, (150, 110, 76))
        pixels.rect(x + 8, feet - 15, 3, 2, STONE)
    elif key == "mirror":
        pixels.rect(x - 11, feet - 25, 23, 25, (206, 166, 96))
        for y in range(feet - 23, feet - 1):
            pixels.rect(x - 9, y, 19, 1, mix((178, 206, 224), (66, 86, 112), (y - feet + 23) / 23))
        layer = Pixels(WIDTH, TALL)
        flipped_hero(layer, x - 8, feet - 2, stops, True, clock=max(0, clock - 2), hand=(11, 14))
        for y in range(feet - 23, feet - 1):
            for dx in range(-9, 10):
                if layer.rows[y][x + dx]:
                    pixels.dot(x + dx, y, layer.rows[y][x + dx], .72)
        for step in range(5):
            pixels.dot(x + 4 + step, feet - 21 + step, WHITE, .5)
    elif key.startswith("terms"):
        sway = math.sin(clock * .9) * .8
        for line in (-7, 6):
            pixels.rect(x + line, 0, 1, feet - 25, (150, 124, 90))
        pixels.rect(x - 11, feet - 26, 23, 2, (176, 130, 88))
        for y in range(feet - 24, feet - 6):
            wide = 9
            pixels.rect(x - wide + sway * y / 50, y, wide * 2, 1, (240, 230, 206))
            if y % 3 == 1:
                pixels.rect(x - wide + 2 + sway * y / 50, y, 8 + (y * 7) % 6, 1, (170, 156, 138))
        pixels.rect(x - 11 + sway, feet - 7, 23, 3, (176, 130, 88))
        pixels.rect(x - 7 + sway, feet - 11, 11, 1, (120, 60, 60))
        pixels.line(x + 14, feet - 24, x + 14 + sway * 2, feet - 12, (214, 184, 130))
        pixels.rect(x + 13 + sway * 2, feet - 12, 3, 5, (92, 110, 190))
    elif key == "dragon":
        pixels.rect(x - 14, feet - 2, 5, 2, (246, 206, 104))
        pixels.rect(x - 14, feet - 2, 4, 1, (255, 240, 170))
        pixels.sprite(WHELP, x - 5, feet - 10 + bob)
        puff = clock % 3.2
        if puff < .8:
            for index in range(4):
                pixels.dot(x - 7 - index * 2 - puff * 3, feet - 6 + math.sin(index + clock * 9), (255, 190 - index * 26, 90), 1 - puff)
    elif key == "queue":
        for index in range(7):
            art.draw_portrait(pixels, "Skeleton", x - 20 + index * 9, feet, clock=clock * .7 + index * 1.3)
        pixels.rect(x - 34, feet - 24, 12, 24, (92, 66, 48))
        pixels.rect(x - 33, feet - 23, 10, 23, (134, 96, 66))
        pixels.rect(x - 25, feet - 11, 1, 2, GOLD)
    elif key == "hugs":
        pixels.disc(x + 18, feet - 12, 9, (10, 10, 16))
        pixels.sprite(ARM, x - 2 + round(math.sin(clock * 1.6) * 1.4), feet - 17)
        pixels.rect(x - 17, feet - 16, 1, 16, (150, 110, 76))
        pixels.rect(x - 24, feet - 24, 15, 9, (240, 230, 206))
        for dx, dy in ((0, 0), (2, 0), (-1, 1), (0, 1), (1, 1), (2, 1), (3, 1), (0, 2), (1, 2), (2, 2), (1, 3)):
            pixels.dot(x - 18 + dx, feet - 22 + dy, (232, 84, 104))
    elif key == "employee":
        pixels.rect(x - 11, feet - 26, 23, 21, GOLD)
        pixels.rect(x - 9, feet - 24, 19, 17, (62, 74, 96))
        layer = Pixels(WIDTH, TALL)
        art.draw_hero(layer, x - 6, feet, stops, clock=0, hand=(12, 13))
        for y in range(feet - 24, feet - 7):
            for dx in range(-9, 10):
                if layer.rows[y][x + dx]:
                    pixels.dot(x + dx, y, layer.rows[y][x + dx])
        pixels.rect(x - 7, feet - 3, 15, 3, (176, 136, 72))
        glint = clock % 4
        if glint < .5:
            pixels.disc(x + 9, feet - 24, 3 * math.sin(glint * 2 * math.pi), WHITE, .8, soft=True)
    elif key == "box":
        jump = -1 if clock % 5 > 4.6 and int(clock * 18) % 2 else 0
        pixels.rect(x - 9, feet - 25 + jump, 19, 15, (150, 106, 72))
        pixels.rect(x - 9, feet - 25 + jump, 19, 2, (190, 142, 98))
        pixels.rect(x - 5, feet - 20 + jump, 11, 2, (28, 22, 26))
        pixels.rect(x - 4, feet - 15 + jump, 9, 2, (240, 230, 206))
        pixels.line(x + 12, feet - 24, x + 13, feet - 14, (214, 184, 130))
        pixels.rect(x + 12, feet - 14, 2, 5, (250, 206, 110))
    elif key == "picnic":
        for y in range(feet - 5, feet + 1):
            for dx in range(-24 - (y - feet), 25 + (y - feet)):
                pixels.dot(x + dx, y, (232, 96, 96) if (dx // 4 + y // 2) % 2 else (246, 242, 234))
        pixels.sprite(BASKET, x - 14, feet - 10)
        for dx in (4, 9):
            for step in range(4):
                pixels.rect(x + dx, feet - 3 - step, 4 - step, 1, (244, 220, 170))
        pixels.rect(x + 15, feet - 5, 4, 3, (250, 250, 255))
        for index in range(2):
            life = (clock * .5 + index * .5) % 1
            pixels.dot(x + 16 + math.sin(clock * 2 + index), feet - 6 - life * 7, WHITE, .5 * (1 - life))
    elif key == "choir":
        inks = ((226, 98, 92), (244, 190, 104), (150, 170, 255), (206, 130, 226))
        for index in range(12):
            row, place = index // 6, index % 6
            top = feet - 8 - (1 - row) * 7 + round(math.sin(clock * 3.4 + index * .5) * 1.2)
            left = x - 27 + place * 10 + row * 3
            ink = inks[(index * 5) % 4]
            pixels.rect(left + 1, top + 3, 4, 6, (240, 230, 212))
            pixels.rect(left - 1, top + 1, 8, 2, ink)
            pixels.rect(left + 1, top, 4, 1, mix(ink, WHITE, .3))
            pixels.dot(left + 1, top + 4, (40, 32, 40))
            pixels.dot(left + 4, top + 4, (40, 32, 40))
            pixels.rect(left + 2, top + 6, 2, 2 if math.sin(clock * 3.4 + index * .5) > 0 else 1, (120, 50, 60))
        for index in range(3):
            life = (clock * .35 + index / 3) % 1
            pixels.dot(x - 20 + index * 18 + math.sin(clock * 2 + index) * 2, feet - 20 - life * 14, mix(GOLD, WHITE, .4), math.sin(math.pi * life))
    elif key:
        # A finished room has nobody left in it.
        STRANGE[key](pixels, x, feet, clock, bob)


def _vending(pixels, x, feet, clock, bob):
    pixels.disc(x, feet - 12, 18, (120, 214, 255), .16 + .03 * math.sin(clock * 11), soft=True)
    pixels.rect(x - 10, feet - 23, 21, 23, (86, 60, 96))
    pixels.rect(x - 10, feet - 23, 21, 2, (134, 96, 146))
    pixels.rect(x - 8, feet - 20, 12, 12, (30, 40, 58))
    for index in range(9):
        ink = ((232, 84, 104), (126, 224, 140), (150, 170, 255), (250, 206, 110))[index * 7 % 4]
        lit = 1 if (clock * 1.5 + index * .37) % 3 > .4 else .5
        pixels.rect(x - 7 + index % 3 * 4, feet - 19 + index // 3 * 4, 2, 2, dim(ink, lit))
        pixels.rect(x - 8, feet - 17 + index // 3 * 4, 12, 1, (96, 112, 140))
    pixels.rect(x + 6, feet - 19, 3, 2, (150, 240, 170) if int(clock * 1.3) % 2 else (60, 110, 80))
    pixels.rect(x + 7, feet - 15, 1, 4, (20, 16, 24))
    pixels.rect(x - 7, feet - 5, 11, 3, (20, 16, 24))
    for dx, dy in ((7, -7), (8, -5), (6, -4)):
        pixels.dot(x + dx, feet + dy, (52, 36, 60))


def _snails(pixels, x, feet, clock, bob):
    pixels.rect(x - 24, feet + 1, 44, 1, (230, 226, 214), .5)
    for index, ink in enumerate(((232, 96, 96), (126, 200, 236), (244, 190, 104))):
        # The second one sleeps. The others do their best.
        left = x - 24 + index * 13 + (0 if index == 1 else round(math.sin(clock * .5 + index) * 1.5))
        pixels.rect(left, feet - 2, 9, 2, (214, 200, 160))
        pixels.disc(left + 3, feet - 4, 3, ink)
        pixels.disc(left + 3, feet - 4, 1.2, mix(ink, (40, 24, 40), .5))
        if index != 1:
            for eye in (7, 9):
                pixels.rect(left + eye, feet - 6, 1, 4, (214, 200, 160))
                pixels.dot(left + eye, feet - 6, (30, 26, 34))
        else:
            life = clock * .4 % 1
            pixels.rect(left + 9 + life * 3, feet - 7 - life * 8, 2, 1, WHITE, 1 - life)
    from Scripts.Screens.woods_scene import goblin
    goblin(pixels, x + 17, feet, clock)
    wave = round(math.sin(clock * 4))
    pixels.rect(x + 16, feet - 17, 1, 8, (176, 130, 88))
    for y in range(4):
        for dx in range(5):
            pixels.dot(x + 11 + dx, feet - 17 + y + (wave if dx < 2 else 0), WHITE if (dx + y) % 2 else (30, 30, 38))


def _dentist(pixels, x, feet, clock, bob):
    pixels.disc(x - 12, feet - 15, 13, (255, 244, 200), .3, soft=True)
    pixels.rect(x - 20, feet - 24, 1, 24, (120, 126, 140))
    pixels.rect(x - 20, feet - 24, 7, 1, (150, 156, 170))
    pixels.rect(x - 14, feet - 24, 7, 2, (214, 220, 232))
    pixels.rect(x - 13, feet - 22, 5, 1, (255, 250, 214))
    pixels.rect(x - 16, feet - 8, 13, 3, (96, 176, 168))
    pixels.line(x - 17, feet - 16, x - 15, feet - 8, (96, 176, 168), thick=2)
    pixels.rect(x - 11, feet - 5, 3, 5, (120, 126, 140))
    pixels.rect(x - 14, feet - 1, 9, 1, (120, 126, 140))
    pixels.sprite(TROLLET, x + 4, feet - 12 + bob)
    pixels.rect(x + 6, feet - 5 + bob, 7, 4, (240, 244, 248))
    pixels.rect(x + 6, feet - 12 + bob, 7, 1, (240, 244, 248))
    pixels.rect(x + 1, feet - 7 + bob, 3, 1, (214, 220, 232))
    pixels.rect(x + 18, feet - 9, 8, 9, (150, 106, 72))
    for index in range(3):
        pixels.rect(x + 19 + index * 2, feet - 11 - index % 2, 1, 3, (214, 220, 232))


def _bell(pixels, x, feet, clock, bob):
    pixels.rect(x - 11, feet - 25, 23, 25, (74, 66, 80))
    pixels.rect(x - 9, feet - 23, 19, 23, (150, 84, 72))
    for dx in (-3, 3):
        pixels.rect(x + dx, feet - 22, 1, 22, (112, 60, 54))
    pixels.rect(x + 6, feet - 12, 2, 2, GOLD)
    pixels.rect(x - 2, feet - 18, 5, 3, (255, 214, 140) if clock % 6 < 5.6 else (40, 30, 34))
    ringing = clock % 4 < .7
    pixels.rect(x + 15 + (round(math.sin(clock * 40)) if ringing else 0), feet - 17, 4, 3, GOLD)
    pixels.rect(x + 16, feet - 19, 2, 2, (180, 136, 72))
    if ringing:
        for dx in (-3, 7):
            pixels.dot(x + 15 + dx, feet - 16, WHITE, .7)
    pixels.rect(x - 13, feet, 27, 2, (176, 140, 92))
    for dx in range(-10, 11, 3):
        pixels.dot(x + dx, feet + 1, (92, 64, 44))


def _ghost(pixels, x, feet, clock, bob):
    pixels.disc(x + 1, feet - 17, 18, (170, 220, 255), .2, soft=True)
    layer = Pixels(WIDTH, TALL)
    lift = 6 + round(math.sin(clock * 1.5) * 1.6)
    flipped_hero(layer, x - 4, feet - lift, ((210, 236, 255), (150, 196, 236)), True, clock=clock, hand=(11, 14))
    for y in range(max(0, feet - 34), feet):
        fade = clamp((feet - lift + 2 - y) / 12) * .5 + .16
        for left in range(x - 14, x + 20):
            color = layer.rows[y][left]
            if color:
                pixels.dot(left, y, mix(color, (190, 226, 255), .55), fade)
    for dx, dy, wide, ink in ((12, 2, 11, (120, 126, 140)), (14, 4, 7, (150, 156, 170)), (15, 6, 4, (96, 102, 118))):
        pixels.rect(x + dx, feet - dy, wide, 2, ink)
    pixels.line(x + 26, feet - 1, x + 20, feet - 11, (190, 198, 212))
    pixels.rect(x + 20, feet - 4, 4, 1, GOLD)


def _cat(pixels, x, feet, clock, bob):
    for y in range(4):
        pixels.rect(x - 17 + y, feet - 1 + y, 33, 1, (234, 214, 170))
    for index in range(7):
        pixels.rect(x - 13 + index * 4, feet + (index * 5) % 3, 2, 1, (176, 128, 96))
    pixels.dot(x + 12, feet + 1, (232, 84, 84))
    fur, dark = (244, 164, 92), (204, 118, 64)
    pixels.disc(x + 1, feet - 5, 6, fur)
    pixels.rect(x - 5, feet - 3, 13, 3, fur)
    for dx in (-1, 2, 5):
        pixels.rect(x + dx, feet - 10, 1, 4, dark)
    pixels.disc(x - 7, feet - 9 + bob, 4, fur)
    for ear in (-11, -5):
        pixels.rect(x + ear, feet - 15 + bob, 2, 3, fur)
        pixels.dot(x + ear, feet - 14 + bob, (250, 190, 180))
    blink = clock % 4.3 < .25
    for eye in (-9, -6):
        pixels.rect(x + eye, feet - 10 + bob, 1, 1 if blink else 2, dark if blink else (60, 90, 60))
    pixels.dot(x - 8, feet - 7 + bob, (250, 150, 150))
    for step in range(9):
        pixels.rect(x + 7 + step, feet - 2 - round(step * .5 + math.sin(clock * 1.8 + step * .4) * step * .3), 1, 2, fur if step % 4 else dark)


def _audit(pixels, x, feet, clock, bob):
    art.draw_portrait(pixels, "Skeleton", x - 5, feet - 2, clock=clock)
    pixels.rect(x + 1, feet - 13, 2, 7, (214, 74, 84))
    pixels.rect(x - 17, feet - 9, 35, 3, (166, 122, 82))
    pixels.rect(x - 17, feet - 9, 35, 1, (206, 160, 112))
    pixels.rect(x - 15, feet - 6, 31, 6, (112, 78, 56))
    for index in range(5):
        pixels.rect(x + 7 + index % 2, feet - 10 - index, 8, 1, (244, 238, 222) if index % 2 else (222, 212, 190))
    stamp = round(3 * abs(math.sin(clock * 1.7)))
    pixels.rect(x - 12, feet - 13 - stamp, 3, 3, (150, 96, 60))
    pixels.rect(x - 13, feet - 10 - stamp, 5, 1, (214, 74, 84))
    pixels.rect(x - 15, feet - 10, 8, 1, (244, 238, 222))


def _lift(pixels, x, feet, clock, bob):
    pixels.rect(x - 14, feet - 24, 29, 24, (96, 92, 106))
    pixels.rect(x - 14, feet - 24, 29, 1, (150, 146, 160))
    gap = 1 + round(1 + math.sin(clock * .7))
    pixels.rect(x - 11, feet - 19, 23, 19, (16, 14, 22))
    for left in (x - 11, x + 1 + gap):
        pixels.rect(left, feet - 19, 11 - gap, 19, (140, 130, 128))
        for y in range(3, 19, 5):
            pixels.rect(left, feet - y, 11 - gap, 1, (112, 102, 104))
    for index in range(4):
        pixels.rect(x - 6 + index * 4, feet - 22, 2, 1, GOLD if int(clock * 1.2) % 4 == index else (62, 56, 66))
    pixels.rect(x + 18, feet - 13, 4, 6, (120, 116, 130))
    pixels.rect(x + 19, feet - 11, 2, 2, (255, 120, 110) if clock % 2 < 1 else (150, 60, 62))
    for index in range(3):
        life = (clock * .3 + index / 3) % 1
        px, py, ink = x + 26 + index * 5 + math.sin(clock * 2 + index) * 2, feet - 6 - life * 13, (206, 190, 255)
        pixels.rect(px, py, 2, 1, ink, math.sin(math.pi * life))
        pixels.rect(px + 2, py - 3, 1, 4, ink, math.sin(math.pi * life))


def _cap(pixels, x, feet, high, wide, ink, face=0):
    """A mushroom, with eyes that look to one side when face is given."""
    pixels.rect(x - 1, feet - high, 3, high, (236, 226, 208))
    pixels.rect(x + 1, feet - high, 1, high, (200, 186, 178))
    for row in range(max(2, wide // 2)):
        half = round(wide * math.sqrt((row + 1) / max(2, wide // 2)))
        pixels.rect(x - half, feet - high - max(2, wide // 2) + row, half * 2 + 1, 1, mix(mix(ink, WHITE, .25), ink, row / max(1, wide // 2)))
    pixels.dot(x - wide // 2, feet - high - 1, (255, 240, 230))
    pixels.dot(x + wide // 3, feet - high - 1 - (wide > 3), (255, 240, 230))
    if face:
        pixels.dot(x + (face < 0) * -1, feet - high + 2, (40, 30, 44))
        pixels.dot(x + (face < 0) * -1 + 1 + (face > 0), feet - high + 2, (40, 30, 44))


def _ring_of_caps(pixels, x, feet, clock, bob):
    pixels.disc(x, feet - 3, 22, (255, 130, 200), .16 + .04 * math.sin(clock * 1.4), soft=True)
    inks = ((232, 96, 120), (190, 130, 236), (244, 170, 110))
    places = [(math.cos(index * math.tau / 12 + .26) * 21, math.sin(index * math.tau / 12 + .26) * 5, index) for index in range(12) if index != 5]
    for dx, dy, index in sorted(places, key=lambda place: place[1]):
        nod = 1 if int(clock * 1.1) % 11 == index else 0
        _cap(pixels, round(x + dx), round(feet - 2 + dy * .8), 4 + nod, 3, inks[index % 3], face=-1)
    for index in range(4):
        life = (clock * .3 + index / 4) % 1
        pixels.dot(x - 12 + index * 8 + math.sin(clock + index) * 2, feet - 6 - life * 16, (255, 180, 226), math.sin(math.pi * life))


def _fungus(pixels, x, feet, clock, bob):
    laugh = round(math.sin(clock * 9)) if clock % 5 > 4 else 0
    pixels.disc(x, feet - 20, 18, (190, 130, 236), .2, soft=True)
    pixels.rect(x - 4, feet - 17, 9, 17, (236, 226, 208))
    pixels.rect(x + 3, feet - 17, 2, 17, (204, 190, 182))
    for row in range(8):
        half = round(15 * math.sqrt((row + 1) / 8))
        pixels.rect(x - half, feet - 25 + row + laugh, half * 2 + 1, 1, mix((206, 156, 246), (134, 84, 190), row / 8))
    for dx, dy in ((-8, -21), (-2, -24), (5, -22), (11, -19)):
        pixels.rect(x + dx, feet + dy + laugh, 2, 1, (250, 236, 255))
    for dx in (-2, 2):
        pixels.rect(x + dx, feet - 14, 1, 1 if clock % 3.4 < .15 else 2, (44, 32, 50))
    pixels.rect(x - 1, feet - 10, 3, 1, (150, 74, 84))
    # The name tag.
    pixels.rect(x - 3, feet - 7, 7, 3, (250, 250, 255))
    pixels.rect(x - 3, feet - 7, 7, 1, (232, 84, 104))
    pixels.rect(x - 2, feet - 5, 5, 1, (90, 90, 110))


def _pearl(pixels, x, feet, clock, bob):
    gape = 9 + round(math.sin(clock * 1.2))
    pixels.disc(x, feet - 8, 17, (206, 236, 255), .3 + .05 * math.sin(clock * 2), soft=True)
    for row in range(8):
        half = round(17 * math.sqrt((row + 1) / 8))
        for dx in range(-half, half + 1):
            pixels.dot(x + dx, feet - gape - 8 + row, (176, 120, 168) if (dx * 8 // (half + 1)) % 2 else (214, 158, 196))
    pixels.rect(x - 14, feet - gape, 29, gape - 5, (72, 40, 74))
    pixels.rect(x - 11, feet - 7, 23, 2, (236, 150, 168))
    for row in range(6):
        half = round(17 * math.sqrt(1 - (row / 6.5) ** 2))
        for dx in range(-half, half + 1):
            pixels.dot(x + dx, feet - 5 + row, (150, 98, 148) if (dx * 8 // (half + 1)) % 2 else (190, 134, 178))
    pixels.disc(x, feet - 9, 3.2, (240, 244, 255))
    pixels.rect(x - 1, feet - 11, 2, 1, WHITE)
    for index in range(3):
        life = (clock * .45 + index / 3) % 1
        pixels.dot(x - 10 + index * 10 + math.sin(clock * 2 + index), feet - 14 - life * 14, (200, 240, 255), .8 * (1 - life))


def _ferry(pixels, x, feet, clock, bob):
    float_, lamp = round(math.sin(clock * 1.1) * .8), (255, 214, 130)
    y = feet + float_
    pixels.disc(x - 13, y - 17, 11, lamp, .34, soft=True)
    # The figure, and the pole it leans on.
    for row in range(18):
        half = 2 + row // 5 + (row in (3, 4, 5))
        pixels.rect(x + 1 - half, y - 21 + row, half * 2 + 1, 1, mix((92, 84, 120), (48, 44, 70), row / 18))
    pixels.rect(x - 1, y - 18, 3, 3, (12, 10, 18))
    for dx in (-1, 1):
        pixels.dot(x + dx, y - 17, (170, 240, 255))
    pixels.line(x + 8, y - 28, x + 5, y + 2, (166, 122, 82))
    pixels.rect(x - 14, y - 21, 1, 17, (120, 86, 60))
    pixels.rect(x - 15, y - 18, 3, 3, lamp)
    for row in range(5):
        pixels.rect(x - 19 + row, y - 5 + row, 39 - row * 2, 1, mix((166, 116, 78), (92, 62, 48), row / 5))
    pixels.rect(x - 20, y - 6, 3, 2, (190, 142, 98))
    pixels.rect(x + 18, y - 6, 3, 2, (190, 142, 98))
    for index in range(5):
        pixels.rect(x - 22 + index * 10 + math.sin(clock + index) * 2, feet + 1, 5, 1, (180, 232, 246), .55)


def _double(pixels, x, feet, clock, bob):
    for row in range(29):
        half = 13 - abs(row - 18) * .3 if row > 6 else 3 + row * 1.2
        pixels.rect(x - half, feet - 28 + row, half * 2, 1, mix((190, 170, 250), (96, 84, 160), row / 29))
        pixels.dot(x - half, feet - 28 + row, (236, 226, 255))
        pixels.rect(x - half + 3, feet - 28 + row, max(0, half * 2 - 6), 1, (58, 52, 104), .8)
    gold = ((255, 240, 190), (255, 206, 110), (214, 146, 70))
    layer = Pixels(WIDTH, TALL)
    tap = 1 if clock % 2.4 < .2 else 0
    flipped_hero(layer, x - 7 - tap, feet - 2, gold, True, clock=clock, hand=(11, 14))
    for y in range(feet - 25, feet - 1):
        for dx in range(-9, 10):
            if layer.rows[y][x + dx]:
                pixels.dot(x + dx, y, mix(layer.rows[y][x + dx], (226, 214, 255), .15))
    for index in range(3):
        shine = max(0, math.sin(clock * 1.7 + index * 2.1))
        px, py = x - 9 + index * 8, feet - 20 + index * 5
        for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
            pixels.dot(px + dx, py + dy, WHITE, shine * (1 if dx == dy == 0 else .5))


def _collector(pixels, x, feet, clock, bob):
    inks = ((255, 140, 170), (150, 220, 255), (170, 240, 170), (250, 206, 120))
    for shelf in range(2):
        top = feet - 9 - shelf * 10
        pixels.rect(x - 22, top, 29, 1, (190, 142, 98))
        pixels.rect(x - 22, top + 1, 29, 1, (112, 80, 56))
        for index in range(4):
            left, ink = x - 20 + index * 7, inks[(index + shelf * 2) % 4]
            pixels.rect(left - 1, top - 1, 5, 1, (150, 50, 74))
            pixels.rect(left, top - 4, 3, 3, ink)
            pixels.dot(left + 1, top - 5, mix(ink, WHITE, .5))
            hum = max(0, math.sin(clock * 2 + index * 1.7 + shelf))
            pixels.disc(left + 1, top - 3, 3, ink, .3 * hum, soft=True)
    for left in (x - 22, x + 6):
        pixels.rect(left, feet - 20, 1, 20, (112, 80, 56))
    # The guard is very small. The hat helps.
    g = x + 14
    pixels.rect(g - 2, feet - 8 + bob, 6, 6, (58, 74, 140))
    pixels.rect(g - 2, feet - 12 + bob, 6, 4, (236, 196, 160))
    pixels.rect(g - 3, feet - 14 + bob, 8, 2, (40, 50, 100))
    pixels.dot(g, feet - 14 + bob, GOLD)
    for dx in (-1, 1):
        pixels.dot(g + dx, feet - 11 + bob, (30, 26, 40))
    pixels.rect(g - 1, feet - 9 + bob, 3, 1, (120, 80, 60))
    for dx in (-1, 2):
        pixels.rect(g + dx, feet - 2, 1, 2, (30, 34, 60))


STRANGE = {"vending": _vending, "snails": _snails, "dentist": _dentist, "bell": _bell, "ghost": _ghost, "cat": _cat, "audit": _audit, "lift": _lift,
           "ring": _ring_of_caps, "fungus": _fungus, "pearl": _pearl, "ferry": _ferry, "double": _double, "collector": _collector}


def hoard(pixels, x, clock, left=1.0):
    """A hill of gold. left says how much of it is still there."""
    tall, wide = round(6 + 13 * left), round(13 + 8 * left)
    pixels.disc(x, FEET - 6, 26, (255, 206, 100), .2, soft=True)
    for y in range(tall):
        reach = round(wide * (1 - (y / tall) ** 1.5) ** .8)
        for dx in range(-reach, reach + 1):
            grain = (dx * 7 + y * 13 + dx * y) % 11
            pixels.dot(x + dx, FEET - y, (255, 236, 150) if grain == 0 else (206, 150, 62) if grain in (3, 7) or dx == reach else (240, 192, 88))
    for dx, dy, ink in ((-9, 3, (232, 84, 104)), (6, 7, (126, 206, 250)), (12, 2, (150, 232, 130))):
        if dy < tall - 2:
            pixels.rect(x + dx, FEET - dy - 1, 2, 2, ink)
            pixels.dot(x + dx, FEET - dy - 1, WHITE, .7)
    for index in range(5):
        glint = (clock * .7 + index * .37) % 2.2
        if glint < .3:
            pixels.disc(x - 14 + index * 7, FEET - 2 - (index * 5) % max(3, tall - 3), 1.8 * math.sin(glint / .3 * math.pi), WHITE, .9, soft=True)


def armoury(pixels, x, clock, bare=False):
    """Three hooks on a board."""
    pixels.rect(x - 20, 27, 41, 20, (92, 64, 48))
    pixels.rect(x - 20, 27, 41, 2, (140, 98, 68))
    pixels.rect(x - 20, 46, 41, 1, (60, 42, 36))
    for dx in (-20, 20):
        pixels.rect(x + dx, 47, 1, FEET - 47, (92, 64, 48))
    for dx in range(-16, 20, 8):
        pixels.rect(x + dx, 30, 1, 15, (78, 54, 42))
    for index, dx in enumerate((-13, 0, 13)):
        pixels.rect(x + dx - 1, 30, 3, 1, (206, 210, 222))
        if bare:
            continue
        pixels.disc(x + dx, 36, 8, (255, 226, 160), .22 + .05 * math.sin(clock * 2 + index), soft=True)
        if index == 0:
            art.draw_weapon(pixels, x + dx, 43, 90, length=10)
        elif index == 1:
            pixels.rect(x - 5, 31, 11, 4, (130, 150, 178))
            pixels.rect(x - 3, 35, 7, 7, (106, 126, 156))
            pixels.rect(x, 32, 1, 9, (190, 206, 226))
        else:
            pixels.rect(x + dx - 4, 32, 9, 4, (190, 156, 92))
            pixels.rect(x + dx - 5, 36, 11, 2, (226, 192, 118))
            pixels.rect(x + dx - 4, 38, 2, 3, (190, 156, 92))
            pixels.rect(x + dx + 3, 38, 2, 3, (190, 156, 92))


def statues(pixels, x, clock, asleep=False):
    """Three small stone trolls, each with something in its hands."""
    for index, dx in enumerate((-15, 0, 15)):
        feet, stone, dark = FEET - (2 if dx == 0 else 0), (140, 144, 158), (96, 100, 116)
        pixels.rect(x + dx - 6, feet - 2, 13, 3, dark)
        pixels.rect(x + dx - 4, feet - 9, 9, 7, stone)
        pixels.disc(x + dx, feet - 13, 4, stone)
        pixels.rect(x + dx - 3, feet - 17, 7, 2, dark)
        for eye in (-2, 2):
            pixels.dot(x + dx + eye, feet - 13, dark if asleep else (255, 226, 140))
        pixels.rect(x + dx - 1, feet - 11, 3, 1, dark)
        ink = ((255, 150, 130), (150, 232, 170), (156, 190, 255))[index]
        if not asleep:
            top = feet - 7 + round(math.sin(clock * 1.8 + index) * .6)
            pixels.disc(x + dx, top, 6, ink, .4, soft=True)
            pixels.disc(x + dx, top, 1.6, mix(ink, WHITE, .4))


def in_front(leader, x=MIDDLE + 6):
    """Where the hero stops before the foes."""
    widths = [art.foe(foe.name)[1] for foe in fight_of(leader).foes]
    return max(18, round(x - sum(widths) / 2 + len(widths) - 1) - 15)


def line_up(pixels, leader, clock, x=MIDDLE + 6, alpha=1.0):
    """The foes of a room, standing between the hero and the doors."""
    foes = fight_of(leader).foes
    widths = [art.foe(foe.name)[1] for foe in foes]
    left = x - sum(widths) / 2 + (len(foes) - 1)
    for index, (foe, wide) in enumerate(zip(foes, widths)):
        feet = FEET + (index % 2) * 2
        pixels.rect(left + 2, feet, wide - 5, 1, (10, 8, 14), .4)
        art.draw_portrait(pixels, foe.name, round(left), feet, clock=clock + index, alpha=alpha)
        left += wide - 2


def mole(pixels, x, feet, clock, hop=0.0):
    pixels.sprite(MOLE, x, feet - 16 + max(0, round(math.sin(clock * 1.8) * .55)) - round(hop))


def chest(pixels, x, clock, opened, faded=False, chosen=False):
    if chosen and not opened:
        pixels.disc(x, FEET - 5, 14, GOLD, .22 + .06 * math.sin(clock * 3), soft=True)
    pixels.sprite(OPEN if opened else CHEST, x - 8, FEET - 10, light=.6 if faded else 1.0)
    if opened:
        for index in range(5):
            life = (clock * .5 + index / 5) % 1
            pixels.dot(x - 6 + index * 3, FEET - 10 - life * 13, (255, 236, 160), math.sin(math.pi * life))


def ring(pixels, clock, lit=None, asleep=False):
    """Five singing crystals around the vault."""
    for index, color in enumerate(CRYSTALS):
        x, tall = MIDDLE - 32 + index * 16, (14, 18, 21, 18, 14)[index]
        glow = 1.0 if lit == index else .1 + .06 * math.sin(clock * 1.7 + index)
        _crystal(pixels, x, WALL + 3 + (index % 2) * 2, tall, dim(color, .45) if asleep else color, 0 if asleep else glow)


def living(pixels, room, clock, stops):
    """Whatever moves in a room. room is a dictionary made by the screen."""
    kind, colors, done = room["kind"], tone(room["depth"]), room["done"]
    if room.get("foes") is not None and not done:
        line_up(pixels, room["foes"], clock)
    if kind == "respite" and room["look"] == 0:
        pixels.line(MIDDLE - 7, FEET, MIDDLE + 5, FEET, art.WOOD)
        art.draw_fire(pixels, MIDDLE, FEET - 1, clock, 1.1)
    elif kind == "respite":
        for index in range(9):
            life = (clock * .22 + index / 9) % 1
            pixels.disc(48 + index * 5 + math.sin(clock + index) * 3, 57 - life * 26, 2 + 3 * life, (226, 240, 244), .16 * math.sin(math.pi * life), soft=True)
    elif kind == "store":
        if room["look"] == 0:
            mole(pixels, MIDDLE - 6, 50, clock)
            pixels.rect(44, 50, 40, 6, (130, 92, 62))
            pixels.rect(44, 50, 40, 1, (176, 130, 88))
        else:
            mole(pixels, MIDDLE - 6, FEET + 1, clock)
    elif kind == "reward" and room.get("prize", "chests") != "chests":
        if room["prize"] == "hoard":
            hoard(pixels, MIDDLE, clock, .12 if done else room.get("left", 1.0))
        else:
            {"armoury": armoury, "statues": statues}[room["prize"]](pixels, MIDDLE, clock, done)
    elif kind == "reward":
        for x, opened in zip((MIDDLE - 10, MIDDLE + 11), (0, 1)):
            chest(pixels, x, clock, done and room.get("opened") == opened, done, room.get("chosen") == ("thing", "other")[opened])
    elif kind == "corrupted" and not done:
        for index in range(12):
            life = (clock * .3 + index / 12) % 1
            pixels.dot(MIDDLE + math.sin(index * 2.4 + clock * .6) * (4 + 15 * life), 48 - life * 26, (226, 150, 255), .9 * math.sin(math.pi * life))
        pixels.disc(MIDDLE, 41 + math.sin(clock * 1.6) * 1.5, 4, (214, 120, 255), .9)
        pixels.disc(MIDDLE - 1, 40 + math.sin(clock * 1.6) * 1.5, 1.4, WHITE)
    elif kind == "crystals":
        ring(pixels, clock, asleep=done)
    elif kind == "forge":
        art.draw_fire(pixels, MIDDLE + 13, 51, clock, .8)
    elif kind == "well":
        pixels.line(MIDDLE, 41, MIDDLE, 44, (190, 160, 116))
        pixels.rect(MIDDLE - 2, 44 + round(math.sin(clock * 1.4) * .6), 5, 4, (134, 96, 66))
        pixels.disc(MIDDLE, 49, 9, colors[3], .14 + .06 * math.sin(clock * 2), soft=True)
    elif kind == "combat" and room["look"] == 2:
        for index in range(10):
            pixels.rect((index * 13.7 + clock * 4) % WIDTH, 62 + index % 5 * 2, 4, 1, mix(colors[3], WHITE, .5), .4)
    elif kind == "event" and not done:
        figure(pixels, room["event"], clock, stops)
    if room.get("down"):
        hole(pixels, clock, colors)
        rope(pixels, clock)


def dust(pixels, depth, clock):
    """Slow lights, and one drop that falls from the ceiling now and then."""
    glow = tone(depth)[3]
    for index in range(10):
        life = (clock * .09 + index * .1) % 1
        pixels.dot((index * 29 + math.sin(clock * .5 + index) * 5) % WIDTH, 48 - life * 34, glow, .55 * math.sin(math.pi * life))
    if depth == "mushrooms":
        for index in range(22):
            life = (clock * .06 * (1 + index % 3 * .3) + index * .143) % 1
            pixels.dot((index * 23.7 + 6 * math.sin(clock * .4 + index)) % WIDTH, 58 - life * 50, ((255, 176, 220), (176, 246, 214), (222, 196, 255))[index % 3], .8 * math.sin(math.pi * life))
    elif depth == "halls":
        for x in range(0, WIDTH, 3):
            if math.sin(x * .27 + clock * 1.1) > .6:
                pixels.rect(x, 56 + x % 4, 3, 1, (206, 246, 255), .4)
    elif depth == "vaults":
        for index in range(12):
            glint = max(0, math.sin(clock * .9 + index * 1.9)) ** 12
            x, y = (index * 43.3 + 9) % WIDTH, 12 + index * 17.7 % 36
            for dx, dy, soft in ((0, 0, 1), (1, 0, .5), (-1, 0, .5), (0, 1, .5), (0, -1, .5)):
                pixels.dot(x + dx, y + dy, ((255, 190, 226), (190, 240, 255), (255, 244, 190))[index % 3], glint * soft)
    drop = clock % 5.3
    x = 24 + int(clock / 5.3) * 37 % 80
    if drop < .7:
        pixels.rect(x, 14 + (drop / .7) ** 2 * 42, 1, 2, mix(glow, WHITE, .5), .8)
    elif drop < 1:
        pixels.rect(x - (drop - .7) * 9, 57, (drop - .7) * 18 + 1, 1, mix(glow, WHITE, .4), 1 - (drop - .7) / .3)


# ---------------------------------------------------------------------- map

def _map_doors(cells, floor):
    """Every door between two rooms of the map, once."""
    for cell in cells:
        for way in ("east", "south"):
            other = floor.rooms[cell].doors.get(way)
            if other in cells and (way in floor.rooms[cell].doors):
                yield cell, way, other


def little_map(pixels, trip, clock, left=97, top=2, toward=None):
    known, floor = trip.known(), trip.floor
    for (x, y), way, other in _map_doors(known, floor):
        if not (trip.was_in((x, y)) or trip.was_in(other)):
            continue
        if way == "east":
            pixels.rect(left + x * 7 + 5, top + y * 5 + 1, 2, 1, (150, 150, 164))
        else:
            pixels.rect(left + x * 7 + 2, top + y * 5 + 3, 1, 2, (150, 150, 164))
    for cell, kind in known.items():
        x, y = left + cell[0] * 7, top + cell[1] * 5
        ink = INKS[kind]
        if trip.was_in(cell):
            pixels.rect(x, y, 5, 3, dim(ink, .5) if trip.is_done(cell) else ink)
        else:
            pixels.rect(x, y, 5, 3, dim(ink, .8))
            pixels.rect(x + 1, y + 1, 3, 1, (16, 18, 26))
        if cell == toward and math.sin(clock * 6) > -.2:
            # The room behind the chosen door.
            for corner in ((x - 1, y - 1), (x + 5, y - 1), (x - 1, y + 3), (x + 5, y + 3)):
                pixels.dot(*corner, WHITE)
            pixels.rect(x + 1, y + 1, 3, 1, WHITE)
        if cell == trip.cell:
            pixels.rect(x + 1, y, 3, 3, mix(ink, WHITE, .75 + .25 * math.sin(clock * 5)))


def over_map(event):
    return 95 <= event.get("x", -1) <= 125 and 0 <= event.get("y", -1) <= 10


def map_cell(cell):
    """First column and row of a room on the large map."""
    return 9 + cell[0] * 29, 8 + cell[1] * 6


def map_canvas(trip, chosen, clock, back):
    canvas, pixels = Canvas(), cavern(setting(trip), 0, "map", 0, ()).copy()
    known, floor = trip.known(), trip.floor
    line = (164, 164, 180)
    for cell, way, other in _map_doors(known, floor):
        if not (trip.was_in(cell) or trip.was_in(other)):
            continue
        col, row = map_cell(cell)
        if way == "east":
            pixels.rect(col + 20, row * 2, 8, 1, line)
        else:
            pixels.rect(col + 9, row * 2 + 4, 2, 6, line)
    for cell, kind in known.items():
        col, row = map_cell(cell)
        ink, here = INKS[kind], cell == chosen
        if here:
            pixels.disc(col + 9, row * 2, 14, ink, .3 + .06 * math.sin(clock * 3), soft=True)
        for y in range(row * 2 - 4, row * 2 + 4):
            cut = 2 if y in (row * 2 - 4, row * 2 + 3) else 0
            pixels.rect(col - 1 + cut, y, 21 - cut * 2, 1, dim(ink, .34 if trip.was_in(cell) else .16))
        if here:
            pixels.rect(col + 1, row * 2 + 3, 17, 1, ink)
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, f"Floor {trip.depth}", tone(setting(trip))[3], clock=clock, right=124)
    for cell, kind in known.items():
        col, row = map_cell(cell)
        icon, name, _ = KINDS[kind]
        ink = INKS[kind] if trip.was_in(cell) or cell == chosen else mix(INKS[kind], MUTED, .5)
        words = f"{icon} {name}"
        lay(canvas, row, col + 10 - text_width(words) // 2, [(words, WHITE if cell == chosen else ink, True)])
        below = "you are here" if cell == trip.cell else "finished" if trip.is_done(cell) else "seen" if trip.was_in(cell) else ""
        if cell == floor.way_down and (trip.was_in(cell) or kind in ("boss", "elite")):
            below = below or "way down"
        lay(canvas, row + 1, col + 10 - len(below) // 2, [(below, mix(ink, MUTED, .5))])
    hint(canvas, 36, 1, WIDTH, (("← ↑ ↓ →", "look"), ("Enter", "walk there"), (back, "close the map")), ink=tone(setting(trip))[3])
    center(canvas, 34, [(trip.region.name, mix(tone(setting(trip))[3], WHITE, .3), True)])
    return canvas


def map_target(event, trip):
    x, y = event.get("x", -1), event.get("y", -1)
    for cell in trip.known():
        col, row = map_cell(cell)
        if col - 2 <= x <= col + 19 and row - 3 <= y <= row + 1:
            return cell
    return None


# -------------------------------------------------------------------- rooms

def door_spots(doors):
    """(name, middle, stand, left) of every door, from left to right."""
    return [(way, *DOORS[way], way in ("west", "north")) for way in ("west", "north", "south", "east") if way in doors]


def spots_of(doors, things):
    """All spots of a room from left to right. things are (name, label, middle, ink); doors are way -> (label, ink)."""
    placed = [(DOORS[way][0], way, doors[way][0], DOORS[way][1], doors[way][1], way in ("west", "north")) for way in doors]
    placed += [(middle, name, label, stand[0] if stand else max(12, middle - 22), ink, False) for name, label, middle, ink, *stand in things]
    return [Spot(name, str(index), label, 12, middle, stand, (middle - 8, 24, middle + 8, 70), ink, left)
            for index, (middle, name, label, stand, ink, left) in enumerate(sorted(placed), 1)]


def _behind(pixels, room, way, clock):
    """What waits behind a door glows in its dark. The chosen one shines."""
    from Scripts.Screens.cave_cards import ICONS, draw_icon

    x, icon, ink = DOORS[way][0], room.get("icons", {}).get(way), room["signs"].get(way) or WHITE
    here = room.get("chosen") == way
    if here:
        pulse = .5 + .5 * math.sin(clock * 4)
        pixels.disc(x, 50, 17, ink, .34 + .12 * pulse, soft=True)
        for y in range(62, 66):
            pixels.rect(x - 9 - (y - 62), y, 19 + 2 * (y - 62), 1, ink, .3 - .06 * (y - 62))
    if icon in ICONS:
        draw_icon(pixels, icon, x, 47 + (round(math.sin(clock * 3)) if here else 0), ink, alpha=1 if here else .42)


def room_pixels(room, clock, stops):
    pixels = cavern(room["depth"], room["seed"], room["kind"], room["look"], room["doors"]).copy()
    for way in room["doors"]:
        if way in ("north", "south"):
            _sign(pixels, DOORS[way][0], room["signs"][way])
        _behind(pixels, room, way, clock)
        if room["locked"]:
            x = DOORS[way][0]
            for bar in range(-6, 7, 3):
                pixels.rect(x + bar, 30, 1, WALL - 26 if way in ("north", "south") else 34, (126, 120, 132))
            pixels.rect(x - 7, 42, 15, 1, (150, 144, 156))
    living(pixels, room, clock, stops)
    dust(pixels, room["depth"], clock)
    return pixels


def room_canvas(room, look, clock):
    """One room with the hero in it. look holds what the screen knows about words and places."""
    pixels = room_pixels(room, clock, look["stops"])
    pixels.disc(look["hero"] + 5, 50, 17, (255, 214, 150), .12, soft=True)
    walk_hero(pixels, look, clock)
    little_map(pixels, look["trip"], clock, toward=look["trip"].room.doors.get(look["chosen"]))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    colors = tone(room["depth"])
    draw_title(canvas, 2, 3, room["name"], INKS[room["kind"]], clock=clock, right=94)
    for spot in room["spots"]:
        here = spot.name == look["chosen"]
        col = label_col(spot)
        lay(canvas, spot.row, col, [(f"[{spot.key}] ", mix(spot.ink, WHITE, .5 if here else 0), True), (spot.label, WHITE if here else spot.ink, here)])
        if here:
            middle = col + (text_width(spot.label) + 4) // 2
            lay(canvas, spot.row - 1, middle, [("▼", mix(spot.ink, WHITE, .5 + .5 * math.sin(clock * 4)), True)])
    foot(canvas, look, colors[3])
    return canvas


def foot(canvas, look, ink, keys=None):
    """What the hero carries, what they are looking at, and the keys."""
    lay(canvas, 31, 64 - text_width(look["story"]) // 2, [(look["story"], INK, True)])
    if look.get("detail"):
        lay(canvas, 32, 64 - text_width(look["detail"]) // 2, [(look["detail"], look.get("detail_ink", MUTED))])
    facts(canvas, 34, look["facts"])
    hint(canvas, 36, 1, WIDTH, keys or look["keys"], ink=ink)


def facts(canvas, row, entries):
    parts = []
    for index, (icon, label, value, ink) in enumerate(entries):
        parts += ([("     ", EDGE)] if index else []) + [(f"{icon} {label} ", ink), (value, WHITE, True)]
    lay(canvas, row, 64 - sum(text_width(part[0]) for part in parts) // 2, parts)


# ----------------------------------------------------- the raised picture

LIFT = 22  # how far the picture moves up to make room for words


def raised(pixels, depth):
    """The room, moved up, with dark ground below it for words."""
    dark, _, ground, _ = tone(depth)
    result = pixels.copy()
    result.rows = [row[:] for row in pixels.rows[LIFT:]] + [[dark] * WIDTH for _ in range(LIFT)]
    edge = TALL - LIFT
    for y in range(TALL):
        for x in range(WIDTH):
            if y >= edge - 10:
                below = mix(mix(ground, dark, .85), (10, 11, 16), clamp((y - edge + 10) / 16))
                old = result.rows[y][x] if y < edge else None
                result.rows[y][x] = mix(old, below, (y - edge + 10) / 10) if old is not None else below
    return result


def lifted(pixels, up=20, deep=(22, 16, 24)):
    """A scene moved up, melting into dark ground that has room for words."""
    tall = len(pixels.rows)
    result = Pixels(WIDTH, tall)
    for y in range(tall):
        under = pixels.rows[min(tall - 1, y + up)]
        result.rows[y] = [mix(color, deep, max(0, min(1, (y - 40) / 12))) for color in under]
    return result


def center(canvas, row, parts, middle=64):
    lay(canvas, row, max(2, middle - sum(text_width(part[0]) for part in parts) // 2), parts)


def splash(pixels, x, y, color, t):
    """A ring of light when something is won."""
    if 0 < t < 1:
        pixels.disc(x, y, 8 + 26 * ease_out(t), color, flare(.5, .25) * (1 - t), soft=True)
        for index in range(16):
            angle, reach = index * math.tau / 16, 6 + 28 * ease_out(t)
            pixels.dot(x + math.cos(angle) * reach, y + math.sin(angle) * reach * .8, mix(color, WHITE, .5), 1 - t)
