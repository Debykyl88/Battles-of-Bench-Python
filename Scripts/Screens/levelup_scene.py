"""The level-up scene: light gathers, bursts upward and paints the hero anew."""
from dataclasses import dataclass
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.battle_motion import burst, ring
from Scripts.Screens.canvas import (
    EDGE, GOLD, GREEN, HEIGHT, INK, MINT, WIDTH, Canvas, Pixels, clamp, dim, ease_both, ease_in, ease_out, flare, flashes,
    lettering, mix, overshoot, span, title_shade,
)
from Scripts.Screens.victory_scene import (
    PAPER, SOFT, WHITE, Timing, _centered, _confetti, _draw_heading, _frame, _leader, _prompt, _settle, _sky,
)
from Scripts.player_colors import PALETTE

GROUND, MIDDLE = 57, 63
GAINS, COLOR, CARD_ROW, CARD_END = (3, 46), (81, 124), 16, 26
TRACK_ROW, SWATCH, FIRST = 29, 5, 11
BURST, END = .95, 3.6
TIMING = Timing((.1, .75), (1.5, 1.9), (0, 0, 0), (BURST, 1.7), (0, 0), (0, 0), END, 2)
STILL = Timing((0, 0), (0, 0), (0, 0, 0), (0, 0), (0, 0), (0, 0), 0, 0)


@dataclass(frozen=True)
class Rise:
    """A finished level-up. gains holds (icon, label, before, after) lines."""
    before: int
    after: int
    gains: tuple
    chosen: bool = False

    @property
    def color(self):
        """The newest palette entry this level-up unlocked, if any."""
        return next((entry for entry in reversed(PALETTE) if self.before < entry[0] <= self.after), None)


def unlocks_color(before, after):
    return any(before < level <= after for level, *_ in PALETTE)


def next_color(level):
    return next((entry for entry in PALETTE if entry[0] > level), None)


def _huge(pixels, x, y, text, color, alpha=1.0, flash=0.0, squash=1.0):
    """Title lettering at twice its size, kept crisp."""
    points, _ = lettering(text)
    lit = set(points)
    for shadow in (True, False):
        for px, py in points:
            if shadow and (px, py + 1) in lit:
                continue
            tone = (20, 20, 30) if shadow else mix(title_shade(color, py), WHITE, flash)
            pixels.rect(x + px * 2, y + 7 + (py * 2 - 7 + shadow) * squash, 2, 2, tone, alpha * (.8 if shadow else 1))


def levelup_canvas(rise, stops_at, t, clock, timing=STILL, *, number=str):
    lively = timing.lively
    if not lively:
        t = END + 9
    unlocked = rise.color
    old, new = stops_at(rise.before), stops_at(rise.after)
    fresh = unlocked[2] if unlocked else new[0]
    tint = mix(fresh, WHITE, .14)
    charge = ease_in(span(t, 0, BURST)) * (t < BURST)
    after = t - BURST
    # Without flashes the light rises slowly instead of bursting.
    open_ = span(after, 0, .5 if flashes() else 1.6) if after >= 0 else 0
    flash = flare(1 - span(after, 0, .6)) if after >= 0 else 0

    light = round(10 * (.25 + .15 * charge + .6 * ease_out(open_)))
    pixels = Pixels(WIDTH, HEIGHT * 2, source=_sky("Camp", light, tint, .5, .42))
    # A pillar of light leaves the ground, then narrows to a steady glow.
    wide = 0 if after < 0 else 5 + 17 * (1 - ease_out(span(after, 0, .9)))
    for column in range(-round(wide), round(wide) + 1):
        for y in range(GROUND):
            near = 1 - abs(column) / (wide + 1)
            wave = .8 + .2 * math.sin(y * .35 + clock * 7)
            pixels.dot(MIDDLE + column, y, mix(tint, WHITE, .3 + .5 * flash), near * wave * (.24 + .6 * flash) * ease_out(open_))
    if after >= 0:
        for delay, reach in ((0, 60), (.18, 44), (.36, 30)):
            wave = span(after, delay, delay + .85)
            if 0 < wave < 1:
                ring(pixels, MIDDLE, GROUND, 6 + reach * ease_out(wave), tint, (1 - wave) * .85, .15)
    # Motes stream in while the light gathers, and drift up forever after.
    rng = random.Random(rise.after)
    for index in range(64):
        angle, reach, late = rng.uniform(math.pi, math.tau) - .7, rng.uniform(28, 62), rng.uniform(0, .45)
        u = span(t, late, BURST)
        if t < BURST and u > 0:
            for tail in range(3):
                pull = 1 - ease_in(max(0, u - tail * .03))
                pixels.dot(MIDDLE + math.cos(angle + 1.4 * u) * reach * pull, 46 + math.sin(angle + 1.4 * u) * reach * pull * .7,
                           mix(tint, WHITE, u * .6), min(1, u * 4) * (1 - tail * .3))
    if after >= 0:
        for index in range(26):
            life = (clock * (.13 + index % 5 * .03) + index * .191) % 1
            sway = math.sin(index * 2.1 + life * 5) * (4 + index % 7 * 2)
            pixels.dot(MIDDLE + sway, GROUND - life * 50, mix(tint, WHITE, .4), math.sin(math.pi * life) * open_ * .85)
        burst(pixels, MIDDLE, 40, span(after, 0, 1.1), count=70, color=WHITE, end=tint, speed=46, gravity=22, seed=rise.after)
    if unlocked and after > .8:
        _confetti(pixels, clock, 22, .8 * span(after, .8, 1.5))

    # The hero kneels under the gathering light and rises with the blade held high.
    risen = span(after, 0, .4) if after >= 0 else 0
    painted = ease_both(span(after, .1, .9)) if after >= 0 else 0
    if old != new and painted < 1:
        # The new color climbs from the boots to the head.
        size = 10
        source = lambda stops, index: stops[min(len(stops) - 1, index * len(stops) // size)]
        stops = tuple(source(new if index >= size * (1 - painted) else old, index) for index in range(size))
    else:
        stops = new if painted else old
    pixels.rect(MIDDLE - 7, GROUND, 17, 1, (18, 18, 24), .6)
    pose = "crouch" if after < .05 else "stand"
    lift = overshoot(risen) if 0 < risen < 1 else risen
    hand = (12, round(13 - 10 * lift))
    x, y = art.draw_hero(pixels, MIDDLE - 5, GROUND, stops, pose, clock=clock, hand=hand, flash=max(.5 * charge, .85 * flash), flash_color=mix(tint, WHITE, .6))
    art.draw_weapon(pixels, x, y, 40 + 50 * lift, glow=tint if risen >= 1 or charge > .4 else None, length=11)

    # The number turns over as the light breaks through.
    counted = rise.before if after < 0 else rise.before + round((rise.after - rise.before) * ease_out(span(after, 0, .55)))
    shown = ease_out(span(t, .15, .5)) if lively else 1
    turning = 1 if after < 0 or not lively else max(.08, abs(math.cos(math.pi * span(after, 0, .3))))
    text = str(counted)
    width = lettering(text)[1] * 2
    _huge(pixels, MIDDLE - width // 2, 14, text, tint if after >= 0 else mix(old[0], WHITE, .14), shown, flash * .8, turning)

    appear = span(t, *timing.cards) if lively else 1
    side = ease_out(appear)
    top = CARD_ROW + round((1 - side) * 5)
    height = CARD_END - CARD_ROW
    if appear > 0:
        for limits in (GAINS, COLOR):
            _settle(pixels, limits, top, top + height, range(top + 1, top + height))
        _settle(pixels, (3, 124), TRACK_ROW, TRACK_ROW + 4, range(TRACK_ROW + 1, TRACK_ROW + 4))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    _draw_heading(canvas, "New color unlocked!" if unlocked else "Level up!", t, timing, clock, tint if unlocked else GOLD)
    if appear > 0:
        _gains(canvas, rise, top, height, side, t if lively else 99, number)
        _color_card(canvas, rise, unlocked, top, height, side, tint, clock)
        _track(canvas, rise, t if lively else 99, clock, side)
    _prompt(canvas, 1.0 if not lively else span(t, END - .4, END), clock)
    return canvas


def _gains(canvas, rise, top, height, alpha, t, number):
    count = rise.after - rise.before
    _frame(canvas, GAINS, top, top + height, mix(EDGE, MINT, .6), [("You grew stronger", MINT, True)], alpha)
    _centered(canvas, top + 2, GAINS, [("Level ", SOFT), (str(rise.before), INK, True), (" → ", SOFT), (str(rise.after), MINT, True),
                                      (f"  +{count}" if count > 1 else "", GREEN, True)], alpha)
    for index, (icon, label, before, after) in enumerate(rise.gains):
        shown = alpha * span(t, 1.8 + index * .16, 2.05 + index * .16)
        value = [(number(before), SOFT), (" → ", SOFT), (number(after), MINT, True)] if before != after else [(number(after), INK, True)]
        _leader(canvas, top + 4 + index, GAINS, icon, label, value, MINT if before != after else SOFT, shown)


def _color_card(canvas, rise, unlocked, top, height, alpha, tint, clock):
    coming = next_color(rise.after)
    _frame(canvas, COLOR, top, top + height, mix(EDGE, tint, .7), [("Your new color" if unlocked else "Next color", tint, True)], alpha)
    entry = unlocked or coming
    if entry is None:
        _centered(canvas, top + 5, COLOR, [("Every color is yours", tint, True)], alpha)
        return
    level, name, color = entry
    shade = color if unlocked else dim(color, .45)
    left = COLOR[0] + 10
    for row in range(3):
        for index in range(24):
            # A slow highlight glides across the swatch.
            glow = max(0, 1 - abs(index + row - (clock * 14) % 60) / 4) if unlocked else 0
            behind = canvas.rows[top + 1 + row][left + index - 1][2] or PAPER
            canvas.put(top + 2 + row, left + index, " ", back=mix(behind, mix(mix(dim(shade, .82), shade, index / 23), WHITE, glow * .5), alpha))
    _centered(canvas, top + 6, COLOR, [(name, mix(color, WHITE, .2), True)], alpha)
    if unlocked:
        lines = ("You keep wearing your chosen look.", "Change it on the character screen.") if rise.chosen else ("You are wearing it now.", "Others wait on the character screen.")
    else:
        away = level - rise.after
        lines = (f"Unlocks at level {level}", f"{away} level{'s' if away != 1 else ''} to go")
    for index, line in enumerate(lines):
        _centered(canvas, top + 8 + index, COLOR, [(line, SOFT)], alpha)


def _track(canvas, rise, t, clock, alpha):
    """All colors in order, with a flash on each one just earned."""
    coming = next_color(rise.after)
    owned = sum(level <= rise.after for level, *_ in PALETTE)
    _frame(canvas, (3, 124), TRACK_ROW, TRACK_ROW + 4, EDGE, [("Colors ", INK, True), (f"{owned} of {len(PALETTE)}", GOLD, True)], alpha)
    for index, (level, _, color) in enumerate(PALETTE):
        fresh = rise.before < level <= rise.after
        lit = 1.0 if level <= rise.before else ease_out(span(t, 2.0 + index * .015, 2.5 + index * .015)) if fresh else 0
        glow = (1 - span(t, 2.2, 3.1) + .25 * (.5 + .5 * math.sin(clock * 3))) if fresh else 0
        col = FIRST + index * SWATCH
        for step in range(SWATCH - 1):
            behind = canvas.rows[TRACK_ROW][col + step - 1][2] or PAPER
            tone = mix(mix(behind, color, .16), mix(color, WHITE, clamp(glow)), lit)
            canvas.put(TRACK_ROW + 1, col + step, " ", back=mix(behind, tone, alpha))
        label = str(level)
        behind = canvas.rows[TRACK_ROW + 1][col - 1][2] or PAPER
        canvas.put(TRACK_ROW + 2, col + (SWATCH - 1 - len(label)) // 2, label, mix(behind, mix(color, WHITE, .3) if lit else SOFT, alpha * (1 if lit else .55)), fresh)
        if fresh and t > 2.2:
            canvas.put(TRACK_ROW + 3, col + 1, "▲", mix(behind, mix(color, WHITE, .3), alpha), True)
        elif coming and level == coming[0]:
            canvas.put(TRACK_ROW + 3, col, "next", mix(behind, SOFT, alpha * .8))
