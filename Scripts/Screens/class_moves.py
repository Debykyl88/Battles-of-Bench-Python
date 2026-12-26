"""Choreography of the Ranger, the Mage and the Paladin in the duel arena.

``battle_motion.direct`` calls ``perform`` for every move listed in MOVES. The
Warrior's own moves live in battle_motion.
"""
import math

from Scripts.Screens import duel_art as art
from Scripts.Screens.battle_motion import (
    FEET, HERO_X, IDLE_ANGLE, IDLE_HAND, WHITE, _hero_strike, _recoil, burst, foe_left, ring, tremble,
)
from Scripts.Screens.canvas import GOLD, clamp, dim, ease_both, ease_in, ease_out, mix, span

VENOM, FLAME, FROST, STAR, SUN = (150, 232, 108), (255, 158, 72), (160, 222, 255), (190, 168, 255), (255, 226, 140)
WOUNDS = {"poison": VENOM, "burn": FLAME, "rescue": SUN}
POWER_LIGHT = {"warrior": GOLD, "ranger": (190, 250, 150), "mage": STAR, "paladin": SUN}
MOVES = {(kind, move) for kind in ("ranger", "mage", "paladin") for move in ("attack", "skill", "ult", "riposte")}
MUZZLE = HERO_X + 14, FEET - 9
FLIGHT = .13


def perform(shot, kind, move, beat, t, name, amount, critical, blows):
    if move in WOUNDS:
        (_rescue if move == "rescue" else _wound)(shot, move, t, name, amount)
        return
    PERFORMERS[kind](shot, move, beat, t, name, amount, critical, blows)


def _target(name):
    """The middle of the foe, and its height."""
    _, width, height, *_ = art.foe(name)
    return foe_left(name) + width / 2, FEET - min(height * .55, 13), height


def _struck(shot, t, strength, *, color=WHITE, shake=1.4):
    """The foe recoils, flashes and the ground trembles after a hit."""
    if t <= 0:
        return
    shot.foe.x += _recoil(t, strength)
    shot.foe.flash, shot.foe.flash_color = 1 - span(t, .02, .2), color
    shot.shake = tremble(span(t, 0, .4), shake)


def _rest(hero, t, start=.5, hand=(13, 11), angle=90):
    """Ease the hero from a raised weapon back to the idle stance."""
    back = ease_both(span(t, start, start + .32))
    hero.hand = tuple(round(a + (b - a) * back) for a, b in zip(hand, IDLE_HAND))
    hero.angle = angle + (IDLE_ANGLE - angle) * back


def _gather(shot, x, y, t, color, count=20, reach=20, size=4):
    """Motes spiral into one point while power builds."""
    def paint(pixels):
        for index in range(count):
            phase = (t * 2.1 + index * .147) % 1
            angle, distance = index * 2.4 + t * 4, reach * (1 - phase) ** 1.3
            pixels.dot(x + math.cos(angle) * distance, y + math.sin(angle) * distance * .8, mix(color, WHITE, phase * .7), phase * span(t, 0, .25))
        pixels.disc(x, y, size * (.4 + t), color, .75 * t, soft=True)
    shot.over.append(paint)


# --------------------------------------------------------------------- ranger

def _arrow(pixels, x, y, dx, dy, color, alpha=1.0, length=11):
    """An arrow whose head is at x, y, with a fading streak behind it."""
    size = math.hypot(dx, dy) or 1
    ux, uy = dx / size, dy / size
    for step in range(length + 14):
        tone = STEEL_TIP if step < 2 else (222, 196, 150) if step < length else color
        pixels.dot(x - ux * step, y - uy * step, tone, alpha if step < length else alpha * .6 * (1 - (step - length) / 14))
    for step in (length - 2, length - 1):
        for side in (-1, 1):
            pixels.dot(x - ux * step - uy * side, y - uy * step + ux * side, color, alpha)


STEEL_TIP = (232, 240, 250)


def _rain(blows):
    """Where and when every arrow of the volley lands: (moment, offset)."""
    return [(.06 + .4 * index / max(1, blows - 1), (index * 7 + 3) % 17 - 8) for index in range(blows)]


def _ranger(shot, move, beat, t, name, amount, critical, blows):
    hero = shot.hero
    x, y, _ = _target(name)
    if beat == "windup":
        draw = ease_out(span(t, .08, .7))
        hero.pull, hero.hand = draw, (13, 11)
        hero.angle = IDLE_ANGLE + (90 - IDLE_ANGLE) * ease_both(span(t, 0, .25))
        hero.x = -2 * draw
        if move == "ult":
            hero.angle = IDLE_ANGLE + (152 - IDLE_ANGLE) * ease_both(span(t, 0, .3))
            hero.hand = (11, 6)
            shot.light = 1 - .35 * span(t, 0, .35)
            hero.glow = POWER_LIGHT["ranger"]
            _gather(shot, HERO_X + 9, FEET - 17, t, POWER_LIGHT["ranger"], 22, 24)
            loosed = span(t, .8, 1)
            if loosed > 0:
                hero.pull = 0
                shot.over.append(lambda pixels: [_arrow(pixels, HERO_X + 14 + 26 * loosed + index * 3, FEET - 18 - 34 * loosed + index * 2, .55, -1,
                                                        POWER_LIGHT["ranger"], 1 - loosed * .4) for index in range(3)])
        elif move == "skill":
            hero.glow = VENOM

            def drip(pixels):
                for index in range(6):
                    life = (t * 1.6 + index * .19) % 1
                    pixels.dot(HERO_X + 10 + index * 2 % 7, FEET - 9 + life * 8, VENOM, (1 - life) * draw)
            shot.over.append(drip)
        return
    if move == "ult":
        _rest(hero, t, .55, (11, 6), 152)
        shot.light = .65 + .35 * ease_out(span(t, .5, .8))
        for moment, offset in _rain(blows):
            landed = t - moment

            def fall(pixels, moment=moment, offset=offset, landed=landed):
                if -.09 < landed <= 0:
                    part = 1 + landed / .09
                    _arrow(pixels, x + offset - 16 * (1 - part), y + 5 - 46 * (1 - part), .35, 1, POWER_LIGHT["ranger"])
                elif 0 < landed < .4:
                    _arrow(pixels, x + offset + 1, y + 7, .35, 1, POWER_LIGHT["ranger"], 1 - span(landed, .2, .4), 8)
                    burst(pixels, x + offset, y + 4, landed / .4, count=12, color=(236, 255, 204), end=(74, 140, 70), speed=18, seed=round(offset) + 40)
            shot.over.append(fall)
            if 0 < landed < .16:
                _struck(shot, landed, 4, color=(230, 255, 200), shake=2)
        return
    _rest(hero, t, .4)
    hero.x = -3 * (1 - ease_out(span(t, 0, .3)))
    tint = VENOM if move == "skill" else GOLD if critical else (240, 236, 200)
    for index in range(blows):
        flown, landed = span(t, index * .12, FLIGHT + index * .12), span(t - index * .12, FLIGHT, 1)

        def shoot(pixels, flown=flown, landed=landed, index=index):
            if 0 < flown < 1:
                _arrow(pixels, MUZZLE[0] + (x - MUZZLE[0]) * flown, MUZZLE[1] + (y - MUZZLE[1]) * flown - 2 * math.sin(math.pi * flown), 1, .05, tint)
            elif landed > 0:
                if landed < .35:
                    _arrow(pixels, x + 1, y + index * 3, 1, .08, tint, 1 - span(landed, .15, .35), 8)
                burst(pixels, x - 2, y + index * 3, span(landed, 0, .5), count=30 if critical else 16, color=mix(tint, WHITE, .4), end=dim(tint, .5),
                      speed=26 if critical else 18, seed=round(amount) + index)
        shot.over.append(shoot)
        if landed > 0:
            _struck(shot, landed, 7 if critical else 4, shake=2.6 if critical else 1)
    if move == "skill":
        landed = span(t, FLIGHT, 1)

        def cloud(pixels):
            for index in range(9):
                life = span(landed, index * .03, .6 + index * .04)
                if 0 < life < 1:
                    angle = index * 2.4
                    pixels.disc(x + math.cos(angle) * 11 * ease_out(life), y + math.sin(angle) * 7 * ease_out(life) - 5 * life, 3 + 3 * life, VENOM,
                                .55 * (1 - life), soft=True)
        shot.over.append(cloud)


# ----------------------------------------------------------------------- mage

def _fireball(pixels, x, y, size, t, tone=FLAME):
    for step in range(9):
        pixels.disc(x - step * 2.1, y + math.sin(t * 40 + step) * .8 - step * .25, size * (1 - step * .1), mix(tone, (190, 50, 40), step / 9), .75 - step * .075, soft=True)
    pixels.disc(x, y, size * .48, mix(tone, WHITE, .75))


CRYSTAL = ("..w..", ".wLl.", ".wLl.", "wLLll", "wLLll", "wLLll", ".LLl.", ".LLl.")


def _crystals(pixels, x, landed):
    """Ice grows out of the ground around the foe, then breaks apart."""
    grown, broken = ease_out(span(landed, 0, .18)), span(landed, .42, .9)
    sprite = art.bake(CRYSTAL, (("w", (240, 252, 255)), ("L", (150, 214, 250)), ("l", (94, 158, 220))))
    for index, (offset, size) in enumerate(((-11, 6), (-6, 8), (0, 9), (6, 8), (11, 6))):
        for dx, dy, color in sprite:
            if 8 - dy > size * grown:
                continue
            if broken:
                angle = (dx * 5 + dy * 7 + index * 3) % 13 / 13 * math.tau
                pixels.dot(x + offset - 2 + dx + math.cos(angle) * 15 * broken, FEET - 8 + dy + math.sin(angle) * 9 * broken + 9 * broken ** 2, color, 1 - broken)
            else:
                pixels.dot(x + offset - 2 + dx, FEET - 8 + dy, color, .92)


def _mage(shot, move, beat, t, name, amount, critical, blows):
    hero = shot.hero
    x, y, _ = _target(name)
    tip = HERO_X + 14, FEET - 23
    tone = {"attack": FLAME, "skill": FROST, "ult": (255, 186, 110), "riposte": STAR}[move]
    if beat == "windup":
        raised = ease_out(span(t, 0, .4))
        hero.hand, hero.angle, hero.glow = (12, round(13 - 5 * raised)), IDLE_ANGLE + 30 * raised, tone
        if move != "ult":
            _gather(shot, *tip, t, tone, 16, 15, 4)
            if move == "skill":
                shot.over.append(lambda pixels: [pixels.line(tip[0] + 4 + 2 * abs(side), tip[1] + side * 4, tip[0] + 4 + 2 * abs(side) + 8 * raised, tip[1] + side * 4,
                                                            mix(FROST, WHITE, .4), raised * (.6 + .4 * math.sin(t * 20 + side))) for side in (-1, 0, 1)])
            return
        shot.light = 1 - .55 * span(t, 0, .4)
        hero.y, hero.pose = -5 * ease_both(span(t, .1, .7)), "air" if t > .12 else "stand"
        _gather(shot, tip[0], tip[1] - 4, t, STAR, 26, 26, 5)

        def omen(pixels):
            # The star appears high above and swells before it falls.
            grown = ease_in(span(t, .3, 1))
            pixels.disc(x - 26, 3, 3 + 6 * grown, tone, .8 * span(t, .3, .6), soft=True)
            pixels.disc(x - 26, 3, 1 + 2.4 * grown, (255, 246, 220), span(t, .3, .6))
        shot.over.append(omen)
        return
    hero.glow = tone if t < .5 else ()
    if move == "ult":
        _meteor(shot, t, x, tone, amount, blows)
        return
    _rest(hero, t, .4, (13, 9), 40)
    flown, landed = span(t, 0, FLIGHT), span(t, FLIGHT, 1)

    def fly(pixels):
        if flown >= 1:
            return
        px, py = tip[0] + (x - tip[0]) * flown, tip[1] + (y - tip[1]) * flown
        if move == "attack":
            _fireball(pixels, px, py, 5, t)
        elif move == "skill":
            for row in (-2, -1, 0, 1, 2):
                pixels.line(px - 20 + abs(row) * 3, py + row, px - abs(row) * 3, py + row, mix(FROST, WHITE, .7 - abs(row) * .25))
        else:
            for index in range(7):
                pixels.line(px - 9 - index, py + (index - 3) * 1.6, px - index, py + (index - 3) * 1.6, mix(STAR, WHITE, .4), .9)
    shot.over.append(fly)
    _struck(shot, landed, 8 if critical else 5, color=mix(tone, WHITE, .5), shake=2.6 if critical else 1.4)
    if landed <= 0:
        return
    if move == "skill":
        shot.over.append(lambda pixels: _crystals(pixels, x, landed))
    else:
        shot.over.append(lambda pixels: pixels.disc(x, y, 5 + 11 * ease_out(span(landed, 0, .3)), tone, .8 * (1 - span(landed, 0, .5)), soft=True))
        shot.over.append(lambda pixels: ring(pixels, x, y, 4 + 15 * ease_out(span(landed, 0, .4)), mix(tone, WHITE, .4), 1 - span(landed, 0, .4)))
    shot.over.append(lambda pixels: burst(pixels, x, y, span(landed, 0, .65), count=36 if critical else 24, color=mix(tone, WHITE, .4), end=dim(tone, .45),
                                          speed=30 if critical else 23, gravity=18, seed=round(amount) + 5))


def _meteor(shot, t, x, tone, amount, blows):
    hero = shot.hero
    settled = ease_both(span(t, .45, .8))
    hero.y, hero.pose = -5 * (1 - settled), "air" if settled < 1 else "stand"
    _rest(hero, t, .5, (13, 8), 30)
    fallen, landed = ease_in(span(t, 0, .1)), span(t, .09, 1)
    if landed <= 0:
        shot.light = .45
    else:
        shot.light = .45 + .55 * ease_out(span(landed, .05, .55))
        _struck(shot, landed, 9, color=(255, 226, 180), shake=4)

    def fall(pixels):
        if fallen < 1:
            _fireball(pixels, x - 26 * (1 - fallen), 3 + (FEET - 9) * fallen, 9, t, tone)
            return
        wave, fade = ease_out(span(landed, 0, .6)), 1 - span(landed, .08, .7)
        pixels.disc(x, FEET - 6, 8 + 16 * ease_out(span(landed, 0, .25)), (255, 214, 140), fade * .85, soft=True)
        for side in (-1, 1):
            for step in range(13):
                px = x + side * (3 + 48 * wave - step * 1.5)
                for row in range(round((9 - step * .55) * fade)):
                    pixels.dot(px, FEET - 1 - row, mix((255, 240, 190), (214, 70, 44), step / 12), fade * (1 - row / 11))
        ring(pixels, x, FEET - 1, 4 + 46 * wave, (255, 214, 150), fade * .7, .2)
        burst(pixels, x, FEET - 4, span(landed, 0, .9), count=60, color=(255, 226, 160), end=(170, 50, 40), speed=46, gravity=46, seed=round(amount) + 9, spread=2.7, aim=math.pi / 2)
        if blows > 1:
            second, after = ease_in(span(t, .26, .38)), span(t, .37, .9)
            if 0 < second < 1:
                _fireball(pixels, x + 7 - 24 * (1 - second), 3 + (FEET - 9) * second, 6, t, STAR)
            burst(pixels, x + 7, FEET - 4, after, count=34, color=(232, 220, 255), end=(96, 70, 190), speed=34, gravity=40, seed=71, spread=2.6, aim=math.pi / 2)
    shot.over.append(fall)


# -------------------------------------------------------------------- paladin

def _glitter(pixels, x, t, count=12):
    """Healing light climbs around the hero."""
    for index in range(count):
        life = span(t, index * .035, .5 + index * .035)
        if 0 < life < 1:
            pixels.dot(x + math.sin(index * 2.4) * 10 + math.sin(life * 6 + index), FEET - 2 - 23 * ease_out(life), mix(WHITE, SUN, life), 1 - life * life)


def _sun(pixels, y, size, alpha, clock, center=60):
    pixels.disc(center, y, size * 2.4, (255, 190, 104), .5 * alpha, soft=True)
    for index in range(16):
        angle = index * math.tau / 16 + clock * .8
        for step in range(round(size), round(size * (2.3 if index % 2 else 1.8))):
            pixels.dot(center + math.cos(angle) * step, y + math.sin(angle) * step, (255, 228, 150), alpha * .7 * (1 - step / (size * 2.5)))
    pixels.disc(center, y, size, (255, 232, 158), alpha)
    pixels.disc(center - 1, y - 1, size * .6, (255, 250, 222), alpha)


def _paladin(shot, move, beat, t, name, amount, critical, blows):
    hero = shot.hero
    x, y, height = _target(name)
    if move in ("attack", "riposte"):
        _hero_strike(shot, move, beat, t, name, amount, critical, tint=SUN)
        if move == "attack" and beat == "impact":
            shot.over.append(lambda pixels: _glitter(pixels, HERO_X + 5 + hero.x, span(t, .3, 1), 8))
            if blows > 1:
                again = span(t, .2, .7)
                shot.over.append(lambda pixels: [ring(pixels, x, y, 3 + 17 * ease_out(again) - 3 * step, mix(SUN, WHITE, .4), 1 - again) for step in range(2)] if 0 < again < 1 else None)
        return
    raised = ease_out(span(t, 0, .35))
    if beat == "windup":
        hero.hand, hero.angle, hero.glow = (12, round(13 - 12 * raised)), IDLE_ANGLE + 32 * raised, SUN
        if move == "skill":
            _gather(shot, x, 3, t, SUN, 18, 22, 5)
            return
        shot.light = 1 - .45 * span(t, 0, .3) * (1 - span(t, .45, 1))
        shot.under.append(lambda pixels: _sun(pixels, FEET + 9 - 25 * ease_both(span(t, .15, 1)), 9, span(t, .1, .4), t))
        return
    _rest(hero, t, .5, (12, 1), 90)
    hero.glow = SUN if t < .6 else ()
    landed = span(t, .03 if move == "skill" else .09, 1)
    _struck(shot, landed, 6 if move == "skill" else 9, color=(255, 246, 206), shake=2 if move == "skill" else 4)
    if move == "skill":
        def verdict(pixels):
            fade = 1 - span(t, .12, .6)
            for col in range(-7, 8):
                strength = clamp(1.15 - abs(col) / (7 * fade + .3)) * fade
                for row in range(FEET):
                    pixels.dot(x + col, row, mix((255, 206, 104), (255, 248, 214), strength), strength * .85)
            wave = span(t, .02, .55)
            if 0 < wave < 1:
                ring(pixels, x, FEET - 1, 5 + 20 * ease_out(wave), SUN, 1 - wave, .22)
            burst(pixels, x, y, span(landed, 0, .5), count=22, color=(255, 252, 226), end=(220, 160, 70), speed=22, gravity=10, seed=round(amount))
        shot.over.append(verdict)
        return
    shot.under.append(lambda pixels: _sun(pixels, FEET - 16 + 28 * ease_in(span(t, .5, 1)), 9 + 3 * math.sin(math.pi * span(t, 0, .4)), 1 - span(t, .6, 1), t + 1))

    def dawn(pixels):
        fade = 1 - span(t, .08, .62)
        wave = ease_out(span(t, 0, .5))
        for index in range(11):
            # Rays sweep out of the sun and across the arena.
            angle = math.radians(-30 + index * 10 + 6 * wave)
            for step in range(8, round(12 + 62 * wave)):
                pixels.dot(60 + math.cos(angle) * step, FEET - 16 + math.sin(angle) * step, (255, 238, 170), fade * .6 * (1 - step / 78))
        ring(pixels, x, FEET - 1, 4 + 34 * wave, SUN, fade * .8, .2)
        burst(pixels, x, y, span(landed, 0, .8), count=52, color=(255, 252, 226), end=(236, 150, 60), speed=36, gravity=14, seed=round(amount) + 4)
        _glitter(pixels, HERO_X + 5, span(t, .15, 1), 16)
    shot.over.append(dawn)


PERFORMERS = {"ranger": _ranger, "mage": _mage, "paladin": _paladin}


# --------------------------------------------------------------------- shared

def _wound(shot, move, t, name, amount):
    """Poison or fire bites the foe before it acts."""
    x, y, height = _target(name)
    tone = WOUNDS[move]
    shot.foe.flash, shot.foe.flash_color = .75 * math.sin(math.pi * span(t, 0, .45)), tone
    shot.foe.x = 1.4 * math.sin(t * 42) * (1 - span(t, 0, .4))

    def paint(pixels):
        for index in range(20):
            life = span(t, index * .02, .5 + index * .02)
            if 0 < life < 1:
                px = x + math.sin(index * 2.3) * 11 + math.sin(life * 7 + index) * 1.6
                color = mix(mix(tone, WHITE, .5), tone, life) if move == "burn" else tone
                pixels.dot(px, FEET - 3 - (height * .9) * life, color, 1 - life)
                if index % 3 == 0:
                    pixels.disc(px, FEET - 3 - (height * .9) * life, 2.2, tone, .6 * (1 - life), soft=True)
    shot.over.append(paint)


def _rescue(shot, move, t, name, amount):
    """Last light: a pillar of gold lifts the fallen Paladin."""
    hero = shot.hero
    up = ease_both(span(t, .15, .5))
    hero.pose = "crouch" if up < .6 else "stand"
    hero.flash, hero.flash_color, hero.glow = 1 - span(t, .1, .7), SUN, SUN
    shot.light = .6 + .4 * span(t, .3, .9)

    def pillar(pixels):
        fade = 1 - span(t, .45, .95)
        for col in range(-10, 11):
            for row in range(FEET):
                pixels.dot(HERO_X + 5 + col, row, (255, 238, 176), fade * .75 * (1 - abs(col) / 11) * span(t, 0, .12))
        ring(pixels, HERO_X + 5, FEET - 1, 4 + 26 * ease_out(span(t, .05, .6)), SUN, fade, .2)
        _glitter(pixels, HERO_X + 5, t, 18)
    shot.over.append(pillar)


def guarded(shot, kind, landed, x, y):
    """Each class answers an enemy hit in its own way."""
    hero = shot.hero
    if kind == "ranger":
        # A quick hop out of reach that leaves an image behind.
        away = math.sin(math.pi * span(landed, 0, .6))
        hero.x, hero.y, hero.pose = -9 * away, -5 * away, "air" if away > .1 else "stand"
        hero.flash = 0
        hero.ghosts = tuple((-9 * away + 4 * step, (.4 - step * .1) * away) for step in (1, 2, 3))
        shot.over.append(lambda pixels: burst(pixels, HERO_X + 5, FEET - 1, span(landed, 0, .5), count=12, color=(206, 220, 176), end=(80, 96, 70),
                                              speed=12, gravity=-3, seed=3, spread=2.2, aim=math.pi / 2))
        return
    tone = STAR if kind == "mage" else SUN
    hero.flash_color = tone

    def shield(pixels):
        fade = 1 - span(landed, .1, .7)
        for layer in range(3):
            ring(pixels, x - 1, y, 14 - layer + 2 * ease_out(span(landed, 0, .2)), mix(WHITE, tone, layer / 2), fade * (1 - layer * .28), 1.0)
        for index in range(7):
            # The struck side cracks into bright pieces.
            angle = (index - 3) * .22
            pixels.disc(x + math.cos(angle) * 14, y + math.sin(angle) * 14, 2.4, WHITE, fade * .8 * (1 - span(landed, 0, .35)), soft=True)
        burst(pixels, x + 13, y, span(landed, 0, .5), color=mix(tone, WHITE, .6), end=tone, seed=8)
    shot.over.append(shield)


def draw_ward(pixels, x, y, clock):
    """The Arcane Ward while it still holds."""
    pulse = .5 + .5 * math.sin(clock * 2.6)
    for step in range(64):
        angle = math.tau * step / 64
        glint = max(0, math.cos(angle - clock * 1.4)) ** 6
        pixels.dot(x + math.cos(angle) * 12, y + math.sin(angle) * 13, mix(STAR, WHITE, glint), .3 + .15 * pulse + .5 * glint)


def draw_ailments(pixels, name, foe, state, clock):
    """Poison, burns and judgement stay visible on the foe between moves."""
    _, width, height, *_ = art.foe(name)
    left, reach = foe_left(name) + foe.x, max(8, width - 6)
    if state.poison:
        for index in range(7):
            life = (clock * (.45 + index % 3 * .1) + index * .37) % 1
            pixels.dot(left + 3 + index * 13 % reach, FEET - 3 - life * height * .8 + foe.y, mix(VENOM, WHITE, .3 * (index % 2)), math.sin(math.pi * life) * .9)
    for index in range(state.burns * 4):
        life = (clock * (.9 + index % 4 * .13) + index * .29) % 1
        px, py = left + 3 + index * 7 % reach + math.sin(clock * 5 + index) * .8, FEET - 2 - life * 11 + foe.y
        color = mix((255, 236, 150), (232, 74, 40), life)
        pixels.dot(px, py, color, 1 - life * life)
        pixels.dot(px, py + 1, color, (1 - life) * .7)
    if state.weakened:
        # A ring of golden light holds the foe down.
        middle, low = left + width / 2, FEET - min(height * .45, 9) + foe.y
        for step in range(48):
            angle = math.tau * step / 48
            front = math.sin(angle)
            glint = max(0, math.cos(angle - clock * 2)) ** 5
            if front > -.25:
                pixels.dot(middle + math.cos(angle) * (width / 2 + 3), low + front * 3, mix(SUN, WHITE, glint), .55 + .45 * glint)
