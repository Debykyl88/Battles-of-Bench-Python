"""The victory screen: hero at dawn, earned stars, and XP and gold being counted."""
from dataclasses import dataclass, field
from functools import lru_cache
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.battle_motion import burst, ring
from Scripts.Screens.canvas import (
    EDGE, GOLD, GREEN, HEIGHT, INK, LETTERS, MINT, WIDTH, Canvas, Pixels, clamp, dim, draw_shaded, draw_title,
    ease_both, ease_in, ease_out, flare, gradient_bar, lettering, mix, overshoot, span, text_width, shorten,
)

WHITE, HOT, AMBER = (255, 255, 255), (255, 236, 176), (232, 150, 58)
PAPER, SOFT = (16, 17, 22), (186, 192, 204)
GROUND, HERO_X = 57, 58
XP_CARD, GOLD_CARD, CARD_ROW, CARD_END = (3, 46), (81, 124), 17, 28
BAR_ROW, PROMPT_ROW = 30, 35
STARS = {
    13: ("......#......", ".....###.....", ".....###.....", "....#####....", "#############", ".###########.",
         "..#########..", "...#######...", "..#########..", "..####.####..", ".###.....###.", ".#.........#."),
    11: (".....#.....", "....###....", "....###....", "###########", ".#########.", "..#######..", "..#######..",
         ".####.####.", ".##.....##.", ".#.......#."),
    9: ("....#....", "...###...", "...###...", "#########", ".#######.", "..#####..", ".#######.", ".###.###.", ".#.....#."),
}
# The middle star comes first, then the pairs beside it.
SKY = (((63, 19, 13),), ((43, 22, 11), (83, 22, 11)), ((25, 26, 9), (101, 26, 9)))
CONFETTI = ((255, 214, 110), (186, 243, 219), (214, 138, 230), (122, 195, 230), (255, 131, 120))


@dataclass(frozen=True)
class Victory:
    """Everything one win earned. The screen only displays these numbers."""
    text: str
    tier: int
    foe: str
    battle_xp: int
    health_xp: int
    bonus_xp: int
    battle_gold: int
    extra_gold: int
    balance: int
    start: tuple
    carried: bool = False
    journey: str = "your journey to level"
    bonus_name: str = ""
    place: str = ""  # the leader of a group, whose land is shown

    @property
    def base_xp(self):
        return self.battle_xp + self.health_xp

    @property
    def xp(self):
        return self.base_xp + self.bonus_xp

    @property
    def gold(self):
        return self.battle_gold + self.extra_gold


@dataclass(frozen=True)
class Timing:
    """Seconds at which each part begins, or (begin, end)."""
    title: tuple
    cards: tuple
    stars: tuple
    count: tuple
    bonus: tuple
    gold: tuple
    end: float
    # 0 stands still, 1 only fades in, 2 celebrates and 3 celebrates with everything there is.
    lively: int = field(default=2)

    @property
    def counts(self):
        """Whether the numbers count up instead of simply being there."""
        return self.count[1] > 0


# Keyed by the Victory celebration setting: Minimal, Small, Normal, Extreme.
TIMINGS = {
    0: Timing((.3, .7), (.35, .85), (.15, .15, .15), (0, 0), (0, 0), (0, 0), 1.2, 1),
    1: Timing((.25, 1.0), (.7, 1.2), (1.0, 1.35, 1.75), (0, 0), (0, 0), (0, 0), 2.9, 2),
    # The gold counts along with the XP.
    2: Timing((.25, 1.0), (.7, 1.2), (1.0, 1.35, 1.75), (1.2, 2.9), (3.05, 3.5), (1.2, 2.9), 3.9, 2),
    3: Timing((.25, 1.0), (.7, 1.2), (1.0, 1.4, 1.85), (1.3, 3.2), (3.35, 3.85), (4.0, 4.9), 6.6, 3),
}
STILL = Timing((0, 0), (0, 0), (0, 0, 0), (0, 0), (0, 0), (0, 0), 0, 0)


def advance(start, amount, cap):
    """Add XP to (level, xp, needed). Returns the new state and the XP past the cap."""
    level, xp, needed = start
    if level >= cap:
        return start, amount
    xp, spare = xp + amount, 0
    while level < cap and xp >= needed:
        xp -= needed
        level += 1
        if level < cap:
            needed = round(needed + 15 + level / 4)
        else:
            xp, spare = 0, xp
    return (level, xp, needed), spare


def earned_xp(victory, timing, t):
    """The XP counted so far, including the bonus once it arrives."""
    counted = victory.base_xp * ease_both(_part(t, timing.count)) ** .9
    return round(counted) + round(victory.bonus_xp * ease_out(_part(t, timing.bonus)))


def _part(t, limits):
    return 1.0 if t >= limits[1] else span(t, *limits)


@lru_cache(maxsize=24)
def _sky(name, step, glow_color=(255, 190, 104), strength=.55, base=.3):
    """The battlefield as light grows behind the hero. step runs from 0 to 10."""
    # The left part of a wider arena keeps its moon or volcano clear of the title.
    pixels = Pixels(WIDTH, HEIGHT * 2)
    pixels.rows = [row[:WIDTH] for row in art.backdrop(name, 236, HEIGHT * 2, GROUND).rows]
    light = step / 10
    for y, row in enumerate(pixels.rows):
        for x, color in enumerate(row):
            if color == (244, 196, 108):
                # Lit tower windows would shine through the text on the cards.
                color = (24, 24, 43)
            away = math.hypot((x - 63) / 1.5, y - 44) / 44
            glow = clamp(1 - away) ** 1.4 * light
            row[x] = mix(dim(color, base + .32 * light), glow_color, glow * strength)
    return pixels


def _star(pixels, x, y, size, *, scale=1.0, lit=1.0, flash=0.0, alpha=1.0):
    shape, flash = STARS[size], flare(flash, .25)
    height = len(shape)
    reach_x, reach_y = size * scale / 2, height * scale / 2
    for py in range(math.floor(y - reach_y), math.ceil(y + reach_y) + 1):
        for px in range(math.floor(x - reach_x), math.ceil(x + reach_x) + 1):
            column, row = math.floor((px - x) / scale + size / 2), math.floor((py - y) / scale + height / 2)
            if 0 <= row < height and 0 <= column < size and shape[row][column] == "#":
                part = row / height
                gold = mix(HOT, GOLD, part * 2) if part < .5 else mix(GOLD, AMBER, part * 2 - 1)
                if column > size / 2 + 1:
                    gold = dim(gold, .86)
                color = mix((40, 42, 56), gold, lit)
                pixels.dot(px, py, mix(color, WHITE, flash), alpha)


def _rays(pixels, clock, strength):
    if strength <= 0:
        return
    for index in range(14):
        angle = index * math.tau / 14 + clock * .11
        for offset in (-.045, 0, .045):
            ux, uy = math.cos(angle + offset), math.sin(angle + offset)
            for step in range(16, 66, 2):
                y = 40 + uy * step
                if y < GROUND:
                    pixels.dot(63 + ux * step, y, HOT, strength * (.2 if offset else .3) * (1 - step / 68))


def _confetti(pixels, clock, amount, alpha):
    for index in range(amount):
        pace = 7 + index % 5 * 2.2
        y = (index * 17.3 + clock * pace) % 80 - 6
        x = (index * 29.7 + math.sin(clock * 1.7 + index) * 4) % WIDTH
        turned = math.sin(clock * 5 + index * 1.3)
        color = mix(CONFETTI[index % 5], WHITE, .4 * max(0, turned))
        # Confetti is faint behind the cards so it never hides a word.
        shown = alpha * .3 if _covered(x, y) else alpha
        pixels.dot(x, y, color, shown)
        if turned > 0:
            pixels.dot(x + 1, y, color, shown * .8)


def _fireworks(pixels, clock):
    for slot in range(3):
        beat = clock / 1.5 + slot / 3
        turn, progress = int(beat), beat % 1
        rng = random.Random(turn * 7 + slot)
        x, y, color = rng.choice((rng.uniform(8, 38), rng.uniform(88, 118))), rng.uniform(9, 24), rng.choice(CONFETTI)
        if progress < .25:
            rise = ease_out(progress / .25)
            for tail in range(5):
                pixels.dot(x, GROUND - (GROUND - y) * rise + tail, mix(HOT, color, tail / 5), .8 - tail * .15)
        else:
            burst(pixels, x, y, (progress - .25) / .75, count=34, color=mix(color, WHITE, .35), end=dim(color, .5), speed=17, gravity=12, seed=turn + slot * 31)


def draw_hero(pixels, stops, clock, *, flash=0.0, raised=1.0):
    """The hero lifts the sword. raised runs from resting to overhead."""
    bob = round(math.sin(clock * 2.2) * .5)
    pixels.rect(HERO_X - 3, GROUND, 17, 1, (20, 18, 22), .6)
    lift = overshoot(raised) if raised < 1 else 1
    hand = (12, round(13 - 14 * lift))
    x, y = art.draw_hero(pixels, HERO_X, GROUND + min(0, bob), stops, clock=clock, hand=hand, flash=flash, flash_color=HOT)
    tip = art.draw_weapon(pixels, x, y, 62 + 28 * lift, glow=GOLD if raised >= 1 else None, length=11)
    if raised >= 1:
        # Light runs along the blade now and then.
        glint = clock % 3.1 / .5
        if glint < 1:
            pixels.disc(tip[0], tip[1], 3.4 * math.sin(math.pi * glint), WHITE, .9, soft=True)


def _settle(pixels, limits, top, bottom, lines):
    """Even out the scene behind text and borders, whose cells hold one background color."""
    left, right = limits
    for row in range(top, bottom + 1):
        upper, lower = pixels.rows[row * 2 - 2], pixels.rows[row * 2 - 1]
        across = range(left - 1, right) if row in (top, bottom) or row in lines else (left - 1, right - 1)
        for x in across:
            upper[x] = lower[x] = mix(upper[x], lower[x], .5)


def _write(canvas, row, col, parts, alpha=1.0):
    """Write text that fades in from whatever lies behind it."""
    for part in parts:
        behind = canvas.rows[row - 1][col - 1][2] or PAPER
        col = canvas.put(row, col, part[0], mix(behind, part[1], alpha), len(part) > 2 and part[2])
    return col


def _centered(canvas, row, limits, parts, alpha=1.0):
    width = sum(text_width(part[0]) for part in parts)
    _write(canvas, row, limits[0] + (limits[1] - limits[0] + 1 - width) // 2, parts, alpha)


def _frame(canvas, limits, top, bottom, ink, title, appear):
    """An open frame with its title parts centered on the upper border."""
    behind = canvas.rows[top - 1][limits[0]][2] or PAPER
    canvas.box(top, limits[0], bottom, limits[1], mix(behind, ink, appear), clear=False)
    _centered(canvas, top, limits, [("┤ ", ink), *title, (" ├", ink)], appear)


def _leader(canvas, row, limits, icon, label, value, ink, alpha):
    """A house-style line: label, dotted leader, value."""
    if alpha <= 0:
        return
    left, right = limits[0] + 2, limits[1] - 2
    width = sum(text_width(part[0]) for part in value)
    label = shorten(label, right - left - width - 6)
    col = _write(canvas, row, left, [(icon + " ", ink), (label, INK)], alpha)
    behind = canvas.rows[row - 1][col - 1][2] or PAPER
    _write(canvas, row, col, [("." * max(0, right - width + 1 - col), mix(behind, INK, .4))], alpha)
    _write(canvas, row, right - width + 1, value, alpha)


def _amount(value, final, space, number, sign="+"):
    """Choose one way to write a count, so its look never changes midway."""
    fits = lambda text: all(char == " " or char in LETTERS for char in text) and lettering(text)[1] <= space
    if fits(f"{sign}{number(final)}"):
        return f"{sign}{number(value)}"
    return f"{sign}{value}" if fits(f"{sign}{final}") else f"{sign}{number(value)}"


def _panel(pixels, limits, number, ink, appear, flash):
    """Prepare one card in the scene and draw its large counted number."""
    top = CARD_ROW + round((1 - ease_out(appear)) * 6)
    _settle(pixels, limits, top, top + CARD_END - CARD_ROW, (top + 8, top + 9, top + 10))
    _, width = lettering(number)
    space = limits[1] - limits[0] - 1
    if width <= space - 2:
        draw_shaded(pixels, limits[0] + (space - width) // 2, top * 2 + 2, number, mix(ink, WHITE, flash * .8), alpha=appear, shadow=(18, 18, 26))
    return top


def _card(canvas, limits, top, title, ink, number, appear, flash):
    _frame(canvas, limits, top, top + CARD_END - CARD_ROW, mix(mix(EDGE, ink, .7), WHITE, flash), [(title, ink, True)], appear)
    if lettering(number)[1] > limits[1] - limits[0] - 3:
        _centered(canvas, top + 4, limits, [(number, mix(ink, WHITE, flash), True)], appear)


def _flying(pixels, limits, t, start, goal, count, draw):
    """Send small treasures from the hero along arcs into a card."""
    begin, end = limits
    travel = min(.55, (end - begin) * .6)
    for index in range(count):
        leave = begin - travel * .6 + (end - begin) * index / count
        u = span(t, leave, leave + travel)
        if 0 < u < 1:
            part = ease_both(u)
            sway = math.sin(index * 2.4)
            x = start[0] + sway * 5 + (goal[0] + sway * 9 - start[0] - sway * 5) * part
            y = start[1] + (goal[1] - start[1]) * part - math.sin(math.pi * part) * (13 + index % 4 * 3)
            draw(pixels, x, y, u, index)


def _coin(pixels, x, y, u, index):
    wide = abs(math.cos(u * 11 + index))
    for dy in (-1, 0, 1):
        reach = round((1.4 if dy == 0 else .9) * wide)
        for dx in range(-reach, reach + 1):
            pixels.dot(x + dx, y + dy, HOT if dx < 0 or dy < 0 else GOLD if dy == 0 else AMBER)


def victory_canvas(victory, stops_at, cap, t, clock, timing=STILL, *, leveled=None, number=str):
    """Draw the screen t seconds in. leveled is the seconds since the last level-up."""
    lively = timing.lively
    earned = earned_xp(victory, timing, t)
    (level, xp, needed), _ = advance(victory.start, earned, cap)
    stops = stops_at(level)
    tint = mix(stops[0], WHITE, .12)
    dawn = 1.0 if not lively else ease_both(span(t, 0, .7))
    # In the calmest celebration only the hero moves.
    quiet = lively == 1
    party = lively > 1 and t >= timing.end

    pixels = Pixels(WIDTH, HEIGHT * 2, source=_sky(next((name for name in (victory.place, victory.foe) if name in art.FOES), "Goblin"), round(dawn * 10)))
    if not quiet:
        _rays(pixels, clock, dawn * (.75 + .12 * math.sin(clock * 1.3)))
    if lively >= 3 and t > timing.gold[0]:
        _fireworks(pixels, clock)
    shake = 0
    for index, group in enumerate(SKY):
        won = index < victory.tier
        since = t - timing.stars[index] if lively > 1 else 9
        for order, (x, y, size) in enumerate(group):
            if not won or since < .28:
                _star(pixels, x, y, size, lit=0, alpha=.75 * dawn)
            if not won or since < 0:
                continue
            settle = span(since, 0, .28)
            bob = math.sin(clock * 1.7 + x) * .5 if party else 0
            _star(pixels, x, y + bob, size, scale=1 + flare(1.5, .2) * (1 - ease_in(settle)) if settle < 1 else 1 + .22 * math.exp(-9 * (since - .28)) * math.cos((since - .28) * 26),
                  flash=1 - span(since, .2, .55), alpha=dawn if quiet else min(1, settle * 1.6))
            if lively > 1:
                after = span(since, .26, .95)
                burst(pixels, x, y, after, count=16 + 6 * lively, color=HOT, end=AMBER, speed=15 + size, gravity=16, seed=index * 9 + order)
                if 0 < after < 1:
                    ring(pixels, x, y, size * (.5 + 1.5 * ease_out(after)), HOT, (1 - after) * .55, .8)
                    if lively >= 3:
                        shake = max(shake, (1 - after) ** 4 * (1 + lively * .6))
            twinkle = (clock * .7 + x * .37) % 3.4
            if party and twinkle < .4:
                pixels.disc(x - size * .2, y - 2, 2.6 * math.sin(math.pi * twinkle / .4), WHITE, .8, soft=True)
    cheer = 1.0 if not lively else span(t, timing.title[0], timing.title[0] + .45)
    glow = 0 if leveled is None or lively < 2 else flare(1 - span(leveled, 0, .9))
    if glow > 0:
        # A level-up lifts a column of light around the hero.
        for column in range(-9, 10):
            for y in range(GROUND):
                pixels.dot(63 + column, y, mix(tint, WHITE, .5), glow * (1 - abs(column) / 10) * .5)
        ring(pixels, 63, GROUND, 6 + 40 * ease_out(1 - glow), mix(tint, WHITE, .4), glow * .8, .16)
    draw_hero(pixels, stops, clock, flash=glow * .7, raised=cheer)
    if not quiet and (not lively or t > timing.stars[victory.tier - 1]):
        fade = 1 if not lively else span(t, timing.stars[victory.tier - 1], timing.stars[victory.tier - 1] + .8)
        _confetti(pixels, clock, (0, 16, 30)[victory.tier - 1] * (2 if lively >= 3 else 1), .85 * fade)
    if shake > .4:
        pixels = pixels.shifted(round(math.sin(t * 61) * shake), round(math.cos(t * 47) * shake * .6))
    if lively > 1 and t < timing.end:
        # Treasure flies in behind the numbers on the cards.
        mote = mix(tint, WHITE, .3)
        if timing.counts:
            _flying(pixels, timing.count, t, (60, 44), (36, 40), 20,
                    lambda layer, x, y, u, index: (layer.disc(x, y, 1, mote, .9), layer.dot(x - .8, y + 1, dim(mote, .6), .6)))
        if victory.gold and lively >= 3:
            _flying(pixels, timing.gold, t, (66, 50), (90, 40), 20, _coin)
    appear = _part(t, timing.cards) if lively else 1.0
    bonus = _part(t, timing.bonus) if lively else 1.0
    paid = _part(t, timing.gold) if lively else 1.0
    gold = round(victory.gold * ease_both(paid) ** 1.1)
    spark = math.sin(math.pi * span(t, *timing.bonus)) if lively and victory.bonus_xp and 0 < bonus < 1 else 0
    shine = math.sin(math.pi * paid) * .45 if 0 < paid < 1 else 0
    top = CARD_ROW
    xp_look = _amount(earned, victory.xp, 40, number), appear, max(spark, glow * .5)
    gold_look = _amount(gold, victory.gold, 40, number), appear, shine
    if appear > 0:
        top = _panel(pixels, XP_CARD, xp_look[0], tint, *xp_look[1:])
        _panel(pixels, GOLD_CARD, gold_look[0], GOLD, *gold_look[1:])
        _level_track(pixels, appear)
    if quiet:
        # The title fades in as part of the sky instead of dropping letter by letter.
        shown, (_, width) = ease_both(span(t, *timing.title)), lettering(victory.text)
        if shown > 0:
            draw_shaded(pixels, 2 + max(0, (122 - width) // 2), 2, victory.text, GOLD, alpha=shown)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)

    if not quiet:
        _draw_heading(canvas, victory.text, t, timing, clock)
    elif shown >= 1:
        draw_title(canvas, 2, 3, victory.text, GOLD, right=124)
    if appear > 0:
        _card(canvas, XP_CARD, top, "XP earned", tint, *xp_look)
        # Without a count, every line arrives together with its card.
        timed = lively and timing.counts
        counted = span(t, timing.count[0], timing.count[0] + .3) if timed else appear
        _leader(canvas, top + 8, XP_CARD, "⚔", f"{victory.foe} defeated", [(f"+{number(victory.battle_xp)}", INK, True)], tint, counted)
        _leader(canvas, top + 9, XP_CARD, "♥", "Health you kept", [(f"+{number(victory.health_xp)}", INK, True)], (255, 131, 140),
                counted if not timed else span(t, timing.count[0] + .3, timing.count[0] + .6))
        if victory.bonus_xp:
            _leader(canvas, top + 10, XP_CARD, "★", victory.bonus_name, [(f"+{number(victory.bonus_xp)}", mix(GOLD, WHITE, spark), True)], GOLD,
                    appear if not timed else span(t, timing.bonus[0], timing.bonus[0] + .2))

        _card(canvas, GOLD_CARD, top, "Carried gold" if victory.carried else "Gold", GOLD, *gold_look)
        shown = span(t, timing.gold[0], timing.gold[0] + .3) if timed else appear
        _leader(canvas, top + 8, GOLD_CARD, "◈", "Battle reward", [(f"+{number(victory.battle_gold)}", INK, True)], GOLD, shown)
        if victory.extra_gold:
            _leader(canvas, top + 9, GOLD_CARD, "✦", "XP turned into gold", [(f"+{number(victory.extra_gold)}", INK, True)], tint, shown)
        _leader(canvas, top + 10, GOLD_CARD, "→", "You carry" if victory.carried else "You now have",
                [(number(victory.balance + gold), GOLD, True)], GREEN, appear)

        _level_bar(canvas, victory.start, (level, xp, needed), cap, stops_at, victory.journey, number, appear, glow, max(spark, glow))
    _prompt(canvas, 1.0 if not lively else span(t, timing.end - .4, timing.end), 0 if quiet else clock)
    return canvas


def _level_bar(canvas, start, state, cap, stops_at, journey, number, appear, glow=0.0, flash=0.0):
    """Progress toward the next level, across the whole width."""
    level, xp, needed = state
    capped = level >= cap
    tint = mix(stops_at(level)[0], WHITE, .12)
    title = [(f"Level {level}", tint, True)]
    if level > start[0]:
        title += [(" · ", SOFT), ("▲ Level up!", mix(MINT, WHITE, glow), True)]
        if stops_at(level) != stops_at(start[0]):
            title += [(" · ", SOFT), ("New color unlocked!", tint, True)]
    _frame(canvas, (3, 124), BAR_ROW, BAR_ROW + 3, mix(mix(EDGE, tint, .7), WHITE, glow), title, appear)
    gradient_bar(canvas, BAR_ROW + 1, 5, 118, 1.0 if capped else xp / max(1, needed), mix(tint, WHITE, flash * .6), empty=None)
    if capped:
        words = [("Highest level reached", tint, True), (" · XP turns into gold", SOFT)]
    else:
        words = [(f"{number(xp)} / {number(needed)} XP", INK, True), (f" · {journey} ", SOFT), (str(level + 1), tint, True)]
    _centered(canvas, BAR_ROW + 2, (4, 123), words, appear)


def _level_track(pixels, appear):
    _settle(pixels, (3, 124), BAR_ROW, BAR_ROW + 3, (BAR_ROW + 1, BAR_ROW + 2))
    # Only the level bar itself gets a track, so the missing part is visible.
    pixels.rect(4, BAR_ROW * 2, 118, 2, (14, 15, 22), .5 * appear)


def _prompt(canvas, ready, clock):
    if ready > 0:
        pulse = .72 + .28 * math.sin(clock * 3)
        canvas.center(PROMPT_ROW, 3, 124, "› press any key to continue ‹", mix(PAPER, WHITE, ready * pulse), True)


def _covered(x, y):
    """Whether a drifting speck is behind a card, where it must stay faint."""
    return CARD_ROW * 2 - 2 <= y < BAR_ROW * 2 + 6 and (x < XP_CARD[1] or x >= GOLD_CARD[0] - 2 or y >= BAR_ROW * 2 - 2)


def _draw_heading(canvas, text, t, timing, clock, color=GOLD):
    """Letters drop in one after another, then rest as a normal title."""
    if not timing.lively or t >= timing.title[1] + .3:
        draw_title(canvas, 2, 3, text, color, clock=clock, right=124)
        return
    _, width = lettering(text)
    pixels = Pixels(WIDTH, 24)
    left = 2 + max(0, (122 - width) // 2)
    begin, end = timing.title
    for index, char in enumerate(text):
        size = lettering(char)[1]
        u = span(t, begin + (end - begin) * index / len(text), begin + (end - begin) * index / len(text) + .3)
        if u > 0 and char != " ":
            draw_shaded(pixels, left, 2 - round((1 - overshoot(u)) * 9), char, mix(color, WHITE, 1 - u), alpha=min(1, u * 2))
        left += size + 1
    canvas.pixels(1, 1, pixels)
