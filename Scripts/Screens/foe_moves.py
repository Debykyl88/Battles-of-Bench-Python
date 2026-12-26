"""What foes plan, how strong foes change, and the helpers that weapons bring.

``battle_motion.direct`` calls ``perform`` for every move in MOVES. The hero's
attacks live in battle_motion and class_moves.
"""
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.battle_motion import FEET, HERO_X, IDLE_ANGLE, WHITE, Actor, burst, foe_left, ring, tremble
from Scripts.Screens.canvas import BLUE, GOLD, GREEN, ROSE, VIOLET, clamp, ease_both, ease_in, ease_out, mix, span

MOVES = ("nap", "shard", "splinter", "guard", "mend", "foe_guard", "staggered", "bleed", "shark", "pigeons", "phase", "fall")
# Moves that show what the foe goes through, without the hero attacking.
QUIET = ("shard", "splinter", "mend", "foe_guard", "staggered", "bleed", "phase", "fall")
BLOOD_RED, WATER, EMBER = (232, 70, 84), (120, 196, 232), (255, 96, 70)
AURAS = {"Dark Knight": EMBER, "Necromancer": (120, 240, 184), "Dragon": (255, 176, 96), "Ancient Dragon": (255, 140, 80)}

SHARK = (
    "............kk..............",
    "...........kss..............",
    "..........ksss..............",
    ".........kssss...........kk.",
    ".....kkkksssssskkkk.....kss.",
    "...kksssssssssssssskk..ksss.",
    "..ksssssssssssssssssskksss..",
    ".kswksssssssssssssssssssss..",
    "ksskksssssgsgsssssssssssss..",
    "kssssssssssgsgsssssskkksss..",
    ".kwtwtwtwwwwwwwwwwkk...ksss.",
    "..krrrrwwwwwwwwkk.......kss.",
    "...kwtwtwwwkkkk..........kk.",
    "....kkkkkk.kssk.............",
    "............kss.............",
    ".............kk.............",
)
SHARK_COLORS = (("k", (44, 62, 84)), ("s", (112, 150, 180)), ("w", (232, 240, 244)), ("t", (255, 255, 255)), ("r", (206, 84, 96)), ("g", (74, 104, 132)))
PIGEON = (
    ("..........", ".kk.......", "kykk......", "okvkggg...", ".kvggddgg.", "..gggdddgk", "...ggggg..", "....o.o..."),
    ("....dd....", ".kk.ddd...", "kykkgddd..", "okvkgggd..", ".kvgggggg.", "..ggggggkk", "...gggg...", ".........."),
)
PIGEON_COLORS = (("k", (92, 100, 122)), ("y", (255, 196, 84)), ("o", (240, 150, 110)), ("v", (120, 180, 150)), ("g", (170, 178, 194)), ("d", (124, 132, 152)))


def _middle(name):
    _, width, height, *_ = art.foe(name)
    return foe_left(name) + width / 2, FEET - art.heart(name), width, height


def flip(sprite, width):
    return tuple((width - 1 - dx, dy, color) for dx, dy, color in sprite)


def shield(pixels, name, alpha, clock, foe=None):
    """The guard a foe holds up between its moves."""
    x, y, width, height = _middle(name)
    left = x - width / 2 - 3 + (foe.x if foe else 0)
    top, tall = FEET - height * .9 + (foe.y if foe else 0), height * .9
    for step in range(round(tall)):
        part = step / max(1, tall - 1)
        bow = math.sin(math.pi * part) * 4
        glint = max(0, math.cos((part * 2 - clock * .7) * math.pi)) ** 8
        for layer in range(3):
            pixels.dot(left - bow + layer, top + step, mix(BLUE, WHITE, .25 + .6 * glint if layer == 0 else 0), alpha * (.95 - layer * .3))


def dazed(pixels, name, clock, foe=None):
    """Three stars circle over a foe that lost its move."""
    x, _, _, height = _middle(name)
    top = max(3, FEET - height + 1)
    for index in range(3):
        angle = clock * 3.2 + index * math.tau / 3
        px, py = x + math.cos(angle) * 9 + (foe.x if foe else 0), top + math.sin(angle) * 2.4
        front = .55 + .45 * (math.sin(angle) * .5 + .5)
        pixels.dot(px, py, WHITE, front)
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            pixels.dot(px + dx, py + dy, GOLD, front * .8)


def aura(pixels, name, foe, clock):
    """A changed foe burns with its own light. Drawn behind it."""
    x, y, width, height = _middle(name)
    tone = AURAS.get(name, EMBER)
    pixels.disc(x + foe.x, y + foe.y, max(width, height) * .62, tone, .3 + .06 * math.sin(clock * 3), soft=True)
    for index in range(12):
        life = (clock * (.5 + index % 4 * .09) + index * .31) % 1
        pixels.dot(x + foe.x + math.sin(index * 2.7) * width * .55 + math.sin(clock * 3 + index), FEET - 1 - life * (height + 3) + foe.y * life,
                   mix(tone, WHITE, .35 * (1 - life)), 1 - life)


def climb(pixels, name, part):
    """A raised foe digs itself out of the ground."""
    sprite, width, height, *_ = art.foe(name)
    left, top = foe_left(name), FEET - height * part
    for dx, dy, color in sprite:
        if top + dy < FEET:
            pixels.dot(left + dx + math.sin(part * 40) * (1 - part), top + dy, color)
    for index in range(10):
        pixels.dot(left + width / 2 + (index - 4.5) * 1.8, FEET - 1 - abs(math.sin(part * 20 + index * 2)) * 3 * (1 - part), (116, 104, 96), 1 - part * .6)


def wounds(pixels, name, foe, marks, clock):
    """Bleeding and dizziness stay visible between moves."""
    x, y, width, height = _middle(name)
    for index in range(min(6, len(marks.bleeding))):
        life = (clock * .8 + index * .29) % 1
        pixels.dot(x + foe.x + math.sin(index * 2.1) * width * .3, y + life * (FEET - y), BLOOD_RED, 1 - life * .6)
    if marks.dizzy:
        colors = ((255, 120, 120), (255, 214, 110), (130, 226, 150), (130, 190, 255), (214, 150, 255))
        count = min(10, 3 + marks.dizzy // 3)
        for index in range(count):
            angle = clock * 1.8 + index * math.tau / count
            pixels.dot(x + foe.x + math.cos(angle) * (width * .4 + 2), max(2, FEET - height) + math.sin(angle) * 2, colors[index % 5], .9)


# ------------------------------------------------------------------- helpers

def helper_at_rest(pixels, gift, clock):
    """Companions keep the hero company between moves."""
    if gift == "shark":
        # Only a fin circles through the ground, the way sharks wait.
        x = 10 + 7 * math.sin(clock * .8)
        toward = 1 if math.cos(clock * .8) > 0 else -1
        for row in range(5):
            for col in range(5 - row):
                pixels.dot(x + toward * (col - 2 - row * .3), FEET - row, (128, 168, 198) if col else (78, 108, 136))
        for side in (-1, 1):
            pixels.line(x + side * 4, FEET + 1, x + side * (6 + math.sin(clock * 4)), FEET + 1, WATER, .7)
    elif gift == "pigeons":
        for index, (x, y) in enumerate(((3, FEET - 7), (11, FEET - 21), (1, FEET - 19))):
            flying = index > 0
            frame = int(clock * 7 + index) % 2 if flying else 0
            hop = math.sin(clock * 2.3 + index * 2) * 1.4 if flying else max(0, math.sin(clock * 5)) * (math.sin(clock * .9) > .6)
            pixels.sprite(flip(art.bake(PIGEON[frame], PIGEON_COLORS), 10), x, y + hop)


def _shark(shot, t, name, amount):
    """The shark dives out of the ground, bites, and is gone again."""
    x, y, width, _ = _middle(name)
    sprite = flip(art.bake(SHARK, SHARK_COLORS), 28)
    bite = span(t, .3, .8)
    shot.resting = False

    def paint(pixels):
        if t < .72:
            part = ease_both(span(t, .02, .7))
            px, py = HERO_X + 8 + (x - HERO_X - 4) * part, FEET + 2 - math.sin(math.pi * part) * 25
            for dx, dy, color in sprite:
                # What is still below the ground stays hidden.
                if py + dy < FEET + 1:
                    pixels.dot(px - 14 + dx, py + dy, color)
        for place, moment in ((HERO_X + 10, .02), (x + 6, .6)):
            burst(pixels, place, FEET - 1, span(t, moment, moment + .4), count=20, color=(226, 244, 252), end=WATER, speed=18, gravity=30,
                  seed=round(place), spread=1.6, aim=math.pi / 2)
        if 0 < bite < 1:
            for side in (-1, 1):
                gap = 9 * (1 - ease_out(span(bite, 0, .35)))
                for tooth in range(-3, 4):
                    for row in range(3):
                        pixels.dot(x + tooth * 3, y + side * (gap + row + 1), WHITE, 1 - span(bite, .45, 1))
    shot.over.append(paint)
    if bite > 0:
        shot.foe.x = 5 * math.exp(-bite * 6) * math.sin(min(math.pi, bite * 14))
        shot.foe.flash, shot.foe.flash_color = 1 - span(bite, .05, .4), (206, 236, 250)
        shot.shake = tremble(span(bite, 0, .5), 1.6)


def _pigeons(shot, t, name, amount):
    x, y, *_ = _middle(name)
    shot.resting = False

    def paint(pixels):
        for index in range(3):
            there, back = ease_both(span(t, index * .07, .34 + index * .07)), ease_both(span(t, .52 + index * .06, .95))
            start = (6 + index * 6, FEET - 10 - index * 7)
            goal = (x - 9 + index * 6, y - 8 + index * 5)
            part = there * (1 - back)
            px, py = start[0] + (goal[0] - start[0]) * part, start[1] + (goal[1] - start[1]) * part - math.sin(math.pi * part) * 6
            if there >= 1 and back <= 0:
                px += 2 * (math.sin(t * 60 + index * 2) > 0)
            sprite = art.bake(PIGEON[int(t * 26 + index) % 2], PIGEON_COLORS)
            pixels.sprite(flip(sprite, 10) if back <= 0 else sprite, px, py)
            burst(pixels, goal[0] + 6, goal[1] + 4, span(t, .36 + index * .06, .8), count=7, color=(236, 240, 248), end=(150, 158, 176), speed=9,
                  gravity=8, seed=index + 3)
    shot.over.append(paint)
    pecked = span(t, .36, .7)
    if 0 < pecked < 1:
        shot.foe.x = math.sin(t * 60) * (1 - pecked)
        shot.foe.flash, shot.foe.flash_color = .5 * (1 - pecked), (255, 190, 190)


# ---------------------------------------------------------------------- foes

def _guard(shot, t, name, amount):
    """The hero plants both feet behind a shield of light."""
    hero = shot.hero
    up = ease_out(span(t, 0, .25))
    hero.pose, hero.hand, hero.angle = "crouch" if t < .45 else "stand", (13, round(13 - 3 * up)), IDLE_ANGLE + 34 * up * (1 - span(t, .6, .9))
    shot.over.append(lambda pixels: hero_shield(pixels, 0, up, 1 - span(t, .1, .5)))
    shot.over.append(lambda pixels: ring(pixels, HERO_X + 6, FEET - 1, 4 + 20 * ease_out(span(t, .05, .6)), BLUE, 1 - span(t, .05, .6), .2))


def hero_shield(pixels, clock, alpha=1.0, bright=0.0):
    """A curved shield in front of the hero, for as long as the guard is up."""
    x, y = HERO_X + 7, FEET - 10
    for step in range(44):
        angle = -math.pi * .42 + math.pi * .84 * step / 43
        glint = max(0, math.cos(angle * 2 - clock * 2)) ** 10
        for layer in range(3):
            pixels.dot(x + math.cos(angle) * (13 - layer), y + math.sin(angle) * (13 - layer), mix(BLUE, WHITE, clamp(bright + .8 * glint - layer * .3)),
                       alpha * (.9 - layer * .27))


def _nap(shot, t, name, amount):
    """The hero nods off, and wakes up with a start."""
    asleep = 1 - ease_out(span(t, .78, .95))
    shot.hero.pose = "crouch" if asleep > .3 else "stand"
    shot.hero.angle = IDLE_ANGLE - 40 * asleep

    def paint(pixels):
        for index in range(3):
            life = span(t, .08 + index * .2, .55 + index * .2)
            if not 0 < life < 1:
                continue
            x, y, size = HERO_X + 12 + 9 * life + 2 * math.sin(life * 5 + index), FEET - 17 - 13 * life, 3 + index
            tone, alpha = mix((255, 176, 222), WHITE, .5 * life), math.sin(math.pi * life)
            pixels.rect(x, y, size, 1, tone, alpha)
            pixels.rect(x, y + size - 1, size, 1, tone, alpha)
            for step in range(1, size - 1):
                pixels.dot(x + size - 1 - step, y + step, tone, alpha)
    shot.over.append(paint)


def _ray(shot, x, y, t):
    """Light that jumps from a crystal above the arena to somebody."""
    def paint(pixels):
        fly, fade = ease_in(span(t, 0, .22)), 1 - span(t, .22, .6)
        for index, tone in enumerate(((255, 176, 214), (255, 240, 176), (170, 236, 255))):
            start = 62 + index * 2, -6
            pixels.line(start[0], start[1], start[0] + (x - start[0]) * fly, start[1] + (y - start[1]) * fly, mix(tone, WHITE, .4 * fade), alpha=.85 * fade)
        burst(pixels, x, y, span(t, .2, .8), count=22, color=(226, 214, 255), end=(120, 96, 190), speed=24, gravity=30, seed=8)
    shot.over.append(paint)


def _shard(shot, t, name, amount):
    x, y, _, _ = _middle(name)
    shot.foe.flash, shot.foe.flash_color = 1 - span(t, .2, .45) if t > .2 else 0, (226, 206, 255)
    _ray(shot, x, y, t)


def _splinter(shot, t, name, amount):
    shot.hero.flash, shot.hero.flash_color = 1 - span(t, .2, .45) if t > .2 else 0, (226, 206, 255)
    _ray(shot, HERO_X + 6, FEET - 11, t)


def _mend(shot, t, name, amount):
    x, y, width, height = _middle(name)
    glow = math.sin(math.pi * span(t, 0, .8))
    shot.foe.flash, shot.foe.flash_color = .4 * glow, GREEN

    def paint(pixels):
        pixels.disc(x, y, max(width, height) * .7, (110, 230, 150), .4 * glow, soft=True)
        for index in range(18):
            life = span(t, index * .025, .5 + index * .025)
            if 0 < life < 1:
                px, py = x + math.sin(index * 2.4) * width * .5, FEET - 2 - height * ease_out(life)
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)) if index % 3 == 0 else ((0, 0),):
                    pixels.dot(px + dx, py + dy, mix((226, 255, 224), (98, 222, 136), life), 1 - life ** 2)
    shot.over.append(paint)


def _foe_guard(shot, t, name, amount):
    up = ease_out(span(t, 0, .35))
    shot.foe.x = -2 * math.sin(math.pi * span(t, 0, .4))
    shot.foe.guard = up
    x = _middle(name)[0]
    shot.over.append(lambda pixels: ring(pixels, x, FEET - 1, 5 + 18 * ease_out(span(t, .05, .6)), BLUE, 1 - span(t, .05, .6), .2))


def _staggered(shot, t, name, amount):
    shot.foe.x = 2.4 * math.sin(t * 15) * (1 - span(t, .3, .95))
    shot.foe.y = abs(math.sin(t * 15)) * -.8 * (1 - t)


def _bleed(shot, t, name, amount):
    x, y, width, _ = _middle(name)
    shot.foe.flash, shot.foe.flash_color = .6 * math.sin(math.pi * span(t, 0, .4)), BLOOD_RED
    shot.over.append(lambda pixels: burst(pixels, x, y, span(t, 0, .6), count=18, color=(255, 130, 130), end=(140, 26, 44), speed=14, gravity=44, seed=6))


def _fall(shot, t, name, amount):
    shot.foe.dissolve = max(.001, ease_both(span(t, .02, .92)))
    shot.foe.flash = 1 - span(t, 0, .12)


def _phase(shot, t, name, amount):
    """The foe gathers its strength, then bursts out changed."""
    x, y, width, height = _middle(name)
    tone = AURAS.get(name, EMBER)
    gather, out = span(t, 0, .45), span(t, .42, 1)
    shot.light = 1 - .55 * span(t, 0, .2) * (1 - ease_out(span(t, .5, .85)))
    shot.foe.x = math.sin(t * 70) * 1.2 * gather * (1 - span(t, .42, .5))
    shot.foe.flash, shot.foe.flash_color = (.6 * gather if out <= 0 else 1 - span(out, 0, .4)), mix(tone, WHITE, .5)
    shot.foe.changed = ease_both(span(t, .42, .8))
    shot.shake = tremble(span(out, 0, .7), 4) if out > 0 else (0, 0)

    def paint(pixels):
        if out <= 0:
            for index in range(30):
                phase = (t * 2.4 + index * .137) % 1
                angle, distance = index * 2.4 + t * 3, 34 * (1 - phase) ** 1.3
                pixels.dot(x + math.cos(angle) * distance, y + math.sin(angle) * distance * .7, mix(tone, WHITE, phase * .6), phase * span(t, 0, .12))
            return
        for layer in range(3):
            ring(pixels, x, FEET - 1, 6 + (60 - layer * 9) * ease_out(out), mix(tone, WHITE, .4 - layer * .1), (1 - out) * .9, .24)
        pieces = (196, 204, 226) if name == "Dark Knight" else mix(tone, WHITE, .4)
        burst(pixels, x, y, span(out, 0, .9), count=60, color=pieces, end=tone if name != "Dark Knight" else (70, 74, 100), speed=42, gravity=40, seed=13)
        if name == "Necromancer":
            for index in range(26):
                life = span(out, index * .012, .6 + index * .012)
                if 0 < life < 1:
                    pixels.dot(x + 6 + index * 2.1 % 44, FEET - 1 - 16 * ease_out(life), mix((214, 255, 232), tone, life), 1 - life)
    shot.over.append(paint)


PERFORMERS = {"nap": _nap, "shard": _shard, "splinter": _splinter, "guard": _guard, "mend": _mend, "foe_guard": _foe_guard, "staggered": _staggered, "bleed": _bleed, "shark": _shark, "pigeons": _pigeons,
              "phase": _phase, "fall": _fall}


def perform(shot, move, beat, t, name, amount):
    PERFORMERS[move](shot, t, name, amount)


def dress(shot, plan, beat, t, name, amount):
    """Show in a foe's attack what kind of attack it is."""
    x, y, width, height = _middle(name)
    if plan == "heavy":
        if beat == "windup":
            held = span(t, 0, .4) * (1 - span(t, .7, 1))
            shot.light = min(shot.light, 1 - .35 * held)
            foe = shot.foe
            shot.under.append(lambda pixels: pixels.disc(x + foe.x, y, max(width, height) * .7, EMBER, .6 * held, soft=True))
            shot.foe.x += math.sin(t * 60) * held
            shot.foe.flash, shot.foe.flash_color = .4 * held, EMBER
        else:
            shot.shake = tremble(span(t, 0, .5), 4.5)
            shot.over.append(lambda pixels: ring(pixels, HERO_X + 6, FEET - 1, 5 + 34 * ease_out(span(t, .02, .5)), (255, 190, 140), 1 - span(t, .02, .5), .2))
            shot.over.append(lambda pixels: burst(pixels, HERO_X + 7, FEET - 6, span(t, .02, .6), count=30, color=(255, 210, 160), end=(190, 60, 50), speed=30,
                                                  gravity=30, seed=21, spread=2.6, aim=math.pi / 2))
    elif plan == "counter" and beat == "windup":
        held = math.sin(math.pi * span(t, .05, .5))
        shot.over.append(lambda pixels: ring(pixels, x, y, 5 + 12 * (1 - held), VIOLET, held * .9))
        shot.foe.flash, shot.foe.flash_color = .35 * held, VIOLET
    elif plan == "drain" and beat == "impact":
        def flow(pixels):
            rng = random.Random(3)
            for index in range(22):
                life = span(t, .12 + index * .018, .5 + index * .018)
                lift = rng.uniform(4, 13)
                if 0 < life < 1:
                    part = ease_in(life) * .5 + life * .5
                    px, py = HERO_X + 7 + (x - HERO_X - 7) * part, FEET - 11 + (y - FEET + 11) * part - math.sin(math.pi * part) * lift
                    pixels.disc(px, py, 1.4, mix(ROSE, (120, 240, 184), part), .9, soft=True)
                    pixels.dot(px, py, mix(WHITE, (170, 255, 210), part))
        shot.over.append(flow)


def struck(t, late=0.0):
    """How a foe beside the target takes its part of an ultimate."""
    hit = span(t, .12 + late, 1)
    if hit <= 0:
        return Actor()
    return Actor(x=5 * math.exp(-hit * 7) * math.sin(min(math.pi, hit * 16)), flash=1 - span(hit, .02, .25), flash_color=(255, 240, 200))
