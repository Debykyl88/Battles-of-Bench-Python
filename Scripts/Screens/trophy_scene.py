"""The trophy wall: every achievement, and the card that hands over rewards."""
from functools import lru_cache
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.battle_motion import burst
from Scripts.Screens.canvas import (
    BLUE, EDGE, GOLD, GREEN, HEIGHT, INK, MUTED, ROSE, WIDTH, Canvas, Pixels, caption, dim, draw_shaded, draw_title, ease_both, ease_out,
    hint, lay, lettering, mix, overshoot, shorten, span, text_width,
)
from Scripts.Screens.home_scene import BRASS, WOOD, WOOD_DARK

WHITE, TITLE = (255, 255, 255), (255, 214, 128)
ROWS, PAGE = 6, 12
COLUMNS = ((3, 62), (65, 124))
TOP = 10
# Seconds of the reward card.
LAND, COUNT, END = .55, 1.0, 2.1


@lru_cache(maxsize=1)
def _hall():
    """Dark panels with a long shelf of cups under the title."""
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(31)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            lane = x % 21
            tone = (46, 34, 48) if 2 <= lane <= 18 else (36, 27, 40)
            if lane in (2, 18) or 2 <= lane <= 18 and y % 30 in (17, 45):
                tone = (56, 42, 56)
            pixels.rows[y][x] = dim(tone, rng.uniform(.97, 1.03) * (1.1 - .35 * abs(y - 24) / 48))
    for x in range(8, WIDTH, 22):
        pixels.disc(x, 6, 16, (255, 206, 130), .16, soft=True)
    return pixels


def _cup(pixels, x, y, tone, size=1.0, alpha=1.0, flash=0.0):
    """A trophy cup standing on y, around twenty pixels tall at size one."""
    for step in range(round(20 * size)):
        part = step / max(1, 20 * size)
        half = 7.5 * size if part < .14 else 6.6 * size * (1 - ((part - .14) / .42) ** 2 * .72) if part < .56 else 1.2 * size if part < .74 else 4.2 * size if part < .84 else 5.6 * size
        base = part >= .84
        for dx in range(round(-half), round(half) + 1):
            across = (dx + half) / max(1, 2 * half)
            shade = (112, 76, 58) if base else mix(mix(tone, WHITE, .55), dim(tone, .55), min(1, abs(across - .28) * 1.5))
            pixels.dot(x + dx, y - 20 * size + step, mix(shade, WHITE, flash), alpha)
    for step in range(22):
        # Two round handles.
        angle = -math.pi / 2 + math.pi * step / 21
        for side in (-1, 1):
            pixels.dot(x + side * (6.4 * size + math.cos(angle) * 3.6 * size), y - 14 * size + math.sin(angle) * 3.6 * size, mix(dim(tone, .85), WHITE, flash), alpha)


def _motes(pixels, clock, count=12):
    for index in range(count):
        x = (index * 43 + clock * (1.1 + index % 3 * .5)) % WIDTH
        pixels.dot(x, 14 + (index * 17 + math.sin(clock * .6 + index) * 3) % 52, (255, 226, 160), .1 + .07 * math.sin(clock * .9 + index * 1.3))


def prize(achievement, number):
    """The reward as colored parts."""
    parts = []
    for icon, amount, ink in (("◈", achievement.gold, GOLD), ("✦", achievement.dust, BLUE), ("✚", achievement.potions, ROSE)):
        if amount:
            parts += ([("  ", EDGE)] if parts else []) + [(f"{icon} {number(amount)}", ink, True)]
    return parts


def _write_right(canvas, row, right, parts):
    lay(canvas, row, right - sum(text_width(part[0]) for part in parts) + 1, parts)


def trophy_canvas(entries, page, pages, clock, *, earned, total, number, back="B", appear=1.0):
    """entries holds (achievement, reached, state) for one page. State is 0, 1 or 2."""
    pixels = _hall().copy()
    _motes(pixels, clock)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Achievements", TITLE, clock=clock, right=124)
    caption(canvas, 8, [(f"★ {earned}", GOLD, True), (f" of {total} earned", INK), ("  ·  ", EDGE), ("rewards wait in the village", MUTED)])
    for index, (achievement, reached, state) in enumerate(entries):
        left, right = COLUMNS[index // ROWS]
        row = TOP + index % ROWS * 4
        shown = ease_out(span(appear, index % ROWS * .08, index % ROWS * .08 + .5))
        if shown <= 0:
            continue
        done = state > 0
        tone = GOLD if done else (142, 148, 166)
        edge = mix((78, 66, 84), GOLD, .75) if done else (84, 74, 94)
        canvas.box(row, left, row + 3, right, edge, clear=False)
        lay(canvas, row + 1, left + 2, [(achievement.icon + " ", tone, True), (achievement.name, WHITE if done else INK, True)])
        lay(canvas, row + 2, left + 4, [(shorten(achievement.text, 40), mix(MUTED, INK, .5) if done else MUTED)])
        _write_right(canvas, row + 1, right - 2, prize(achievement, number))
        status = [("✓ Earned", GREEN, True)] if done else [(f"{number(reached)}/{number(achievement.goal)}", mix(INK, GOLD, .3))]
        _write_right(canvas, row + 2, right - 2, status)
        if not done:
            # The lower edge of the card fills as the goal comes closer.
            size = right - left - 1
            for step in range(round(size * reached / achievement.goal)):
                canvas.put(row + 3, left + 1 + step, "━", mix((190, 130, 70), GOLD, step / size), True)
    if pages > 1:
        dots = [part for index in range(pages) for part in (("●" if index == page else "○", GOLD if index == page else MUTED), (" ", EDGE))]
        caption(canvas, 35, dots[:-1])
    hint(canvas, 36, 1, WIDTH, ((("← →", "pages"),) if pages > 1 else ()) + ((back, "back to your items"),), ink=TITLE)
    return canvas


def reward_canvas(paid, amounts, clock, t, *, number, stops, name=""):
    """Rewards for everything earned since the last visit. t runs from 0 to END and beyond."""
    pixels = _hall().copy()
    _motes(pixels, clock)
    drop, since = span(t, 0, LAND), t - LAND
    middle, floor = 63, 45
    lit = span(since, 0, .5)
    for index in range(16):
        # Rays turn slowly behind the cup.
        angle = clock * .25 + index * math.tau / 16
        for reach in range(8, 34):
            pixels.dot(middle + math.cos(angle) * reach, 33 + math.sin(angle) * reach * .8, (255, 214, 130), .3 * lit * (1 - reach / 34))
    pixels.disc(middle, 34, 22, (255, 206, 120), .3 * lit, soft=True)
    for y, half, tone in ((45, 15, WOOD), (46, 17, dim(WOOD, .8)), (47, 14, WOOD_DARK), (48, 14, WOOD_DARK), (49, 16, BRASS)):
        pixels.rect(middle - half, y, half * 2 + 1, 1, tone)
    fall = -34 * (1 - ease_both(drop)) if t < LAND else 0
    _cup(pixels, middle, floor + fall, (250, 200, 96), 1.15, flash=max(0, 1 - since / .35) if since >= 0 else 0)
    if since >= 0:
        burst(pixels, middle, floor, span(since, 0, 1.2), count=54, color=(255, 236, 170), end=(196, 120, 60), speed=34, gravity=30, seed=7)
    cheer = math.sin(math.pi * span(since, 0, .5)) * 5 if since >= 0 else 0
    pixels.rect(26, 50, 12, 1, (10, 8, 14), .35)
    art.draw_hero(pixels, 26, 50 - cheer, stops, clock=clock, hand=(12, 9 if since >= 0 else 13))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    title = "Achievement!" if len(paid) == 1 else "Achievements!"
    draw_title(canvas, 2, 3, title, TITLE, clock=clock, right=124)
    shown = ease_out(span(since, .1, .5))
    if shown > 0:
        listed = paid[:5]
        for row, achievement in enumerate(listed, start=12 if len(listed) > 2 else 14):
            lay(canvas, row, 85, [(achievement.icon + " ", GOLD, True), (shorten(achievement.name, 34), INK, True)])
        if len(paid) > 5:
            lay(canvas, 17, 87, [(f"and {len(paid) - 5} more", MUTED)])
        if name:
            lay(canvas, 10, 85, [(f"Well done, {shorten(name, 22)}!", mix(GOLD, WHITE, .5), True)])
    share = ease_both(span(t, COUNT, END))
    rewards = [entry for entry in (("◈ Gold", amounts[0], GOLD), ("✦ Magic dust", amounts[1], BLUE), ("✚ Potions", amounts[2], ROSE)) if entry[1]]
    # Every column is as wide as its finished number, and the row as a whole is centered.
    finals = [lettering(f"+{number(amount)}")[1] for _, amount, _ in rewards]
    large = sum(finals) + 9 * (len(rewards) - 1) <= WIDTH - 6
    widths = [max(13, width if large else 0) for width in finals]
    left = 1 + (WIDTH - sum(widths) - 9 * (len(rewards) - 1)) // 2
    for index, (label, amount, ink) in enumerate(rewards):
        width, start = widths[index], left
        left += width + 9
        rise = span(t, COUNT - .3 + index * .1, COUNT + .1 + index * .1)
        if rise <= 0:
            continue
        canvas.center(27, start - 3, start + width + 2, label, ink, True)
        text = f"+{number(round(amount * share))}"
        if large:
            view = Pixels(width + 2, 10)
            draw_shaded(view, (width - lettering(text)[1]) // 2 + 1, 0, text, ink)
            canvas.pixels(28, start, view)
        else:
            canvas.center(29, start - 3, start + width + 2, text, ink, True)
    if t >= END:
        hint(canvas, 35, 1, WIDTH, (("Enter", "continue"),), ink=TITLE)
    return canvas
