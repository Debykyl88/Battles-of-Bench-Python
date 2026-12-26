"""The first minutes of a new game: window check, sunrise over Newfair and the name letter."""
from functools import lru_cache
import math
import random

from Scripts.Screens import duel_art as art
from Scripts.Screens.battle_motion import burst
from Scripts.Screens.canvas import (
    EDGE, GOLD, GREEN, HEIGHT, INK, LETTERS, MUTED, ROSE, WIDTH, Canvas, Pixels, caption, clamp, dim, draw_shaded,
    draw_title, ease_both, ease_in, ease_out, lettering, mix, overshoot, span,
)

WHITE, HOT = (255, 255, 255), (255, 236, 176)
NEW_HERO = ((165, 175, 190),)
CREAM, CREASE, SEPIA = (240, 226, 192), (212, 190, 146), (92, 64, 50)
SHEET = 26, 9, 101, 28
NAME_ROW = 17
SUNRISE = 4.2
TITLE, TITLE_SHADE = "Battles of Bench", (60, 92, 140)


# -------------------------------------------------------------- window check

def check_canvas(clock, columns, lines, *, simple=False):
    """A frame that touches every edge the game uses, with the measured size inside."""
    fits = columns >= WIDTH and lines >= HEIGHT
    ink = GREEN if fits else ROSE
    canvas = Canvas()
    size = 2 * (WIDTH + HEIGHT) - 4
    for row in range(1, HEIGHT + 1):
        for col in (range(1, WIDTH + 1) if row in (1, HEIGHT) else (1, WIDTH)):
            step = col - 1 if row == 1 else WIDTH - 2 + row if col == WIDTH else 2 * WIDTH + HEIGHT - 3 - col if row == HEIGHT else size - row + 1
            away = min((step - clock * 34) % size, (clock * 34 - step) % size)
            canvas.put(row, col, " ", back=mix(dim(ink, .42), mix(ink, WHITE, .4), clamp(1 - away / 26)))
    for row, col in ((2, 2), (2, WIDTH - 3), (HEIGHT - 1, 2), (HEIGHT - 1, WIDTH - 3)):
        canvas.put(row, col, "   ", back=ink)
    draw_title(canvas, 6, 3, "Does everything fit?", GOLD, clock=clock, right=124)
    canvas.center(13, 3, 124, "You should see a complete colored frame around the edge of the window.", INK)
    left = 38
    width = 50
    canvas.box(15, left, 21, left + width, mix(EDGE, ink, .6))
    canvas.center_spans(16, left, left + width, [("Your window  ", MUTED), (f"{columns} × {lines}", ink, True)])
    canvas.center_spans(17, left, left + width, [("The game needs  ", MUTED), (f"{WIDTH} × {HEIGHT}", INK, True)])
    for row, amount, need in ((19, columns, WIDTH), (20, lines, HEIGHT)):
        full = 36
        canvas.put(row, left + 3, "Width " if need == WIDTH else "Height", MUTED)
        canvas.put(row, left + 11, "━" * full, (58, 64, 76))
        canvas.put(row, left + 11, "━" * round(full * clamp(amount / need)), ink if amount >= need else ROSE)
    if fits:
        lines_ = ("Everything fits.",) if simple else ("Everything fits. This is how the game was meant to be seen.",)
    else:
        lines_ = ("Make the window larger, or the text smaller.",) if simple else (
            "Maximize the window. If that is not enough, make the text smaller", "with Cmd and minus on a Mac, or Ctrl and minus elsewhere.")
    for index, line in enumerate(lines_):
        canvas.center(23 + index, 3, 124, line, GREEN if fits else INK, fits)
    glow = .5 + .5 * math.sin(clock * 3.2)
    canvas.center_spans(28, 3, 124, [("[Y] ", GREEN, True), ("I can see the whole frame", mix(GREEN, WHITE, glow * .7) if fits else INK, True)])
    canvas.center(30, 3, 124, "The size above updates a moment after you resize.", MUTED)
    return canvas


# ------------------------------------------------------------------- sunrise

@lru_cache(maxsize=20)
def _valley(step):
    """Hills around the village as the sun comes up. step runs from 0 to 12."""
    dawn = step / 12
    pixels = Pixels(WIDTH, HEIGHT * 2)
    top, low = mix((14, 18, 44), (88, 142, 200), dawn), mix((38, 46, 86), (255, 206, 150), dawn)
    for y in range(HEIGHT * 2):
        band = round(clamp(y / 46) * 14) / 14
        pixels.rows[y] = [mix(top, low, band ** 1.5)] * WIDTH
    for tone, base, swing, pace, phase in ((mix((30, 38, 72), (150, 138, 168), dawn), 38, 9, .052, 1.0), (mix((24, 34, 58), (104, 138, 128), dawn), 45, 6, .08, 3.1),
                                           (mix((18, 32, 44), (84, 134, 86), dawn), 53, 4, .06, .4)):
        for x in range(WIDTH):
            crest = round(base - swing * (math.sin(x * pace + phase) + .45 * math.sin(x * pace * 2.2 + phase * 2)) * .6)
            for y in range(max(0, crest), HEIGHT * 2):
                pixels.rows[y][x] = tone
    rng = random.Random(9)
    ground = mix((16, 28, 34), (70, 116, 70), dawn)
    for x in range(WIDTH):
        crest = _hill(x)
        for y in range(crest, HEIGHT * 2):
            pixels.rows[y][x] = mix(ground, WHITE, .14 * dawn) if y == crest else ground
    for _ in range(70):
        x = rng.randrange(WIDTH)
        y = rng.randrange(_hill(x) + 1, HEIGHT * 2)
        pixels.dot(x, y, rng.choice(((240, 200, 120), (230, 150, 170), (150, 190, 120))), .2 + .6 * dawn)
    roof, wall, window = mix((60, 36, 48), (206, 98, 78), dawn), mix((56, 54, 74), (240, 218, 184), dawn), (255, 222, 130)
    for x, y, tall in ((62, 52, 0), (72, 54, 0), (83, 51, 0), (93, 54, 1), (52, 55, 0)):
        if tall:
            pixels.rect(x, y - 13, 6, 14, mix((50, 46, 76), (206, 184, 220), dawn))
            for gap in (0, 2, 4):
                pixels.rect(x + gap, y - 15, 1 + (gap == 4), 2, mix((64, 50, 84), (176, 134, 206), dawn))
            pixels.rect(x + 2, y - 10, 2, 2, window)
            continue
        for step_ in range(4):
            pixels.rect(x - step_, y - 7 + step_, 3 + step_ * 2, 1, roof)
        pixels.rect(x - 2, y - 3, 7, 4, wall)
        pixels.rect(x - 1, y - 2, 2, 2, window)
        pixels.rect(x + 3, y - 2, 1, 3, mix((40, 30, 40), (110, 76, 62), dawn))
    return pixels


def _hill(x):
    """The knoll in front, where the traveller stops to look."""
    return round(62 - 9 * math.exp(-((x - 24) / 17) ** 2) + 1.4 * math.sin(x * .11))


def _sunlit(step, dawn):
    """The valley with the sun and its glow behind the hills, and the colors of the sky."""
    pixels = Pixels(WIDTH, HEIGHT * 2, source=_valley(step))
    glow_y = 48 - 24 * dawn
    front, shown = _valley(step).rows, step / 12
    sun = Pixels(WIDTH, HEIGHT * 2)
    sun.disc(96, glow_y, 6, mix((255, 170, 110), (255, 244, 206), dawn))
    top, low = mix((14, 18, 44), (88, 142, 200), shown), mix((38, 46, 86), (255, 206, 150), shown)
    bands = [mix(top, low, (round(clamp(y / 46) * 14) / 14) ** 1.5) for y in range(56)]
    for y, band in enumerate(bands):
        for x in range(WIDTH):
            away = math.hypot(x - 96, y - glow_y)
            if away < 26 and _close(front[y][x], band):
                pixels.rows[y][x] = sun.rows[y][x] or mix(front[y][x], (255, 226, 160), .5 * (1 - away / 26))
    return pixels, bands


@lru_cache(maxsize=1)
def _day():
    """Once the sun is up it stays where it is."""
    return _sunlit(12, 1.0)


def welcome_canvas(t, clock, *, still=False, leaving=None, talk=None):
    """The sun rises, the traveller walks in, and the title settles over the village.

    talk is (class, painter, optional colors) while the smith speaks. The words of the sunrise stay away then.
    """
    if still:
        t = SUNRISE + 5
    dawn = ease_both(span(t, .1, 3.0))
    step = round(dawn * 12)
    shown = step / 12
    glow_y = 48 - 24 * dawn
    front = _valley(step).rows
    pixels, bands = _day() if dawn >= 1 else _sunlit(step, dawn)
    pixels = pixels.copy()
    for index in range(60):
        x, y = index * 47 % WIDTH, index * index * 7 % 43
        if dawn < 1 and _close(front[y][x], bands[y]):
            pixels.dot(x, y, WHITE, (1 - dawn) * (.4 + .4 * math.sin(clock * 2 + index)))
    for index in range(3):
        x = (index * 53 + 10 + clock * (1.1 + index * .3)) % 160 - 20
        for dx, size in ((0, 2), (4, 3), (9, 2.4), (13, 1.5)):
            pixels.disc(x + dx, 22 + index * 5 - (size > 2), size, mix((70, 74, 118), (255, 240, 226), dawn), .5)
    for index in range(4):
        # Birds cross once the light is up.
        x = (clock * 7 + index * 6 + index % 2 * 2) % 210 - 30
        y = 27 + index % 2 * 3 + math.sin(clock * 1.3 + index)
        flap = int(clock * 5 + index) % 2
        for dx, dy in ((-2, -flap), (-1, 0), (0, 1 - flap), (1, 0), (2, -flap)):
            pixels.dot(x + dx, y + dy, (44, 48, 70), .75 * dawn)
    for index in range(5):
        # Breakfast fires: smoke rises from the chimneys.
        life = (clock * .2 + index / 5) % 1
        pixels.disc(74 + math.sin(life * 6 + index) * 2, 46 - life * 12, 1 + life * 1.6, (230, 226, 232), (1 - life) * .5 * dawn)
    walk = ease_out(span(t, .3, 2.6))
    x = -12 + 32 * walk
    feet = _hill(round(clamp(x + 5, 0, WIDTH - 1))) + 1
    moving = walk < .985
    pose = "stride" if moving and int(t * 6) % 2 else "stand"
    wave = 0 if moving else span(t, 2.9, 3.2)
    hand = (12, round(13 - 12 * wave + (math.sin(clock * 7) * 1.2 if 0 < wave and t < 5.2 else 0)))
    if wave and t >= 5.2 and not still:
        hand = (12, round(1 + 12 * ease_both(span(t, 5.2, 5.6))))
    art.draw_hero(pixels, x, feet, talk[2] if talk and len(talk) > 2 else NEW_HERO, pose, clock=clock, hand=hand, kind=talk[0] if talk else "warrior")
    if talk:
        talk[1](pixels)
    if t <= 2.6:
        _drop_title(pixels, t)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    if talk:
        return canvas
    if t > 2.6:
        draw_title(canvas, 3, 3, TITLE, GOLD, clock=clock, right=124, shadow=TITLE_SHADE)
    said = span(t, 3.1, 3.5)
    if said > 0:
        _bubble(canvas, 66, 20, "Hello! You must be new here.", said)
    ready = span(t, SUNRISE - .5, SUNRISE)
    if ready > 0:
        behind = canvas.rows[32][62][2]
        glow = .6 + .4 * math.sin(clock * 3)
        text = " Press A to begin your story "
        caption(canvas, 33, [(text, mix(behind or INK, WHITE, ready * glow), True)])
    if leaving is not None:
        canvas.fade(1 - ease_both(clamp(leaving)), (12, 12, 17))
    return canvas


def _close(a, b):
    return a is not None and abs(a[0] - b[0]) + abs(a[1] - b[1]) + abs(a[2] - b[2]) < 4


def _drop_title(pixels, t):
    """Each letter falls into place and cools from white to gold."""
    left = 3 + max(0, (124 - 3 + 1 - lettering(TITLE)[1]) // 2) - 1
    for index, char in enumerate(TITLE):
        u = span(t, 1.0 + index * .07, 1.35 + index * .07)
        if u > 0 and char != " ":
            draw_shaded(pixels, left, 4 - round((1 - overshoot(u)) * 10), char, mix(GOLD, WHITE, 1 - u), alpha=min(1, u * 2), shadow=TITLE_SHADE)
        left += lettering(char)[1] + 1


def _bubble(canvas, col, row, text, part):
    shown = text[:round(len(text) * part)]
    paper, ink = (246, 240, 226), (52, 44, 54)
    width = len(text) + 4
    for line in range(3):
        canvas.put(row + line, col, " " * width, back=paper)
        if line != 1:
            for edge in (col, col + width - 1):
                old = canvas.rows[row + line - 1][edge - 1]
                canvas.put(row + line, edge, " ", back=mix(old[2] or paper, paper, .55))
    canvas.put(row + 1, col + 2, shown, ink, True, back=paper)
    canvas.put(row + 3, col + 6, "▀▀", paper)


# --------------------------------------------------------------- name letter

@lru_cache(maxsize=2)
def _desk(danger):
    """A writing desk by candlelight."""
    pixels = Pixels(WIDTH, HEIGHT * 2)
    rng = random.Random(2)
    for y in range(HEIGHT * 2):
        board = y // 9
        tone = mix((52, 34, 32), (62, 42, 36), (board * 37 % 10) / 10)
        if danger:
            tone = mix(tone, (70, 26, 34), .45)
        for x in range(WIDTH):
            light = clamp(1 - math.hypot((x - 112) / 1.5, y - 22) / 62)
            grain = .93 if (x * 3 + board * 17 + round(2 * math.sin(x * .13 + board))) % 23 == 0 else 1
            color = dim(tone, (.55 if y % 9 == 0 else 1) * grain)
            pixels.rows[y][x] = mix(dim(color, .62), mix(color, (255, 176, 96), .22), light)
    left, top, right, bottom = SHEET
    for y in range(top * 2 - 2, bottom * 2):
        for x in range(left - 1, right):
            pixels.dot(x + 2, y + 2, (16, 10, 14), .5)
    for y in range(top * 2 - 2, bottom * 2):
        ragged = (y * 7 + y // 3) % 5 == 0
        for x in range(left - 1 + ragged, right - ((y * 5) % 7 == 0)):
            edge = min(x - left + 1, right - 1 - x, y - top * 2 + 2, bottom * 2 - 1 - y)
            fold = y == top * 2 + 11 or y == bottom * 2 - 12
            pixels.rows[y][x] = mix(CREAM, CREASE, .75 if edge < 1 else .4 if edge < 2 or fold else 0)
    for _ in range(18):
        x, y = rng.randrange(left + 2, right - 3), rng.randrange(top * 2 + 2, bottom * 2 - 3)
        pixels.dot(x, y, CREASE, .5)
    # An ink pot stands on the left and a candle on the right.
    pixels.rect(9, 40, 9, 8, (38, 44, 66))
    pixels.rect(9, 40, 1, 8, (80, 92, 128))
    pixels.rect(11, 37, 5, 3, (58, 66, 94))
    pixels.rect(12, 37, 3, 1, (18, 18, 30))
    pixels.rect(110, 22, 5, 18, (238, 226, 200))
    pixels.rect(114, 22, 1, 18, (206, 186, 150))
    pixels.rect(110, 26, 1, 5, (250, 242, 222))
    pixels.rect(106, 40, 13, 2, (196, 148, 82))
    pixels.rect(108, 42, 9, 2, (140, 100, 60))
    return pixels


def _quill(pixels, x, y, sway):
    """x, y is the nib."""
    for step in range(17):
        cx, cy = x + step * .8 + sway * step * .04, y - step * .85
        if step > 4:
            reach = 2.6 * math.sin(math.pi * (step - 4) / 14) + .4
            for dx in range(round(-reach), round(reach) + 1):
                pixels.dot(cx + dx, cy, (246, 240, 232) if dx <= 0 else (206, 204, 214))
        pixels.dot(cx, cy, (150, 128, 104) if step > 2 else (46, 40, 50))


def drawable(text):
    """Whether the large letters can show this text."""
    return all(char in LETTERS for char in text) and lettering(text)[1] <= SHEET[2] - SHEET[0] - 6


def letter_canvas(heading, name, clock, *, typed=9.0, wrong=9.0, danger=False, lines=(), foot="", ready=False, appear=1.0, signed=None, limit=15):
    """The name is written on the letter as it is typed.

    typed and wrong count seconds since the last letter and the last refusal.
    signed counts seconds since the name was accepted.
    """
    left, top, right, bottom = SHEET
    pixels = Pixels(WIDTH, HEIGHT * 2, source=_desk(danger))
    flicker = .85 + .1 * math.sin(clock * 9) + .05 * math.sin(clock * 23)
    pixels.disc(112, 18, 17, (255, 190, 100), .34 * flicker, soft=True)
    for step in range(7):
        reach = (0, 1, 1.6, 1.6, 1.2, .6, 0)[step]
        lean = math.sin(clock * 6 + step * .5) * (6 - step) * .16
        for dx in range(round(-reach), round(reach) + 1):
            pixels.dot(112 + dx + lean, 15 + step, mix((255, 246, 200), (255, 150, 70), step / 9))
    tone = (166, 48, 52) if danger else (46, 62, 112)
    middle = (left + right) // 2 - 1
    big = drawable(name)
    width = lettering(name)[1] if big else len(name)
    shake = math.sin(wrong * 60) * 2.4 * (1 - span(wrong, 0, .4)) if wrong < .4 else 0
    if wrong < .8:
        tone = mix((196, 48, 48), tone, span(wrong, .3, .8))
    start = middle - width // 2 + round(shake)
    base = NAME_ROW * 2 - 2
    if big and name:
        last = lettering(name[:-1])[1] + 1 if len(name) > 1 else 0
        fresh = clamp(typed / .16)
        points, _ = lettering(name)
        for px, py in points:
            # The newest letter is still wet.
            wet = px >= last and typed < .5
            if px >= last and px - last > fresh * 7:
                continue
            color = mix(mix(tone, (120, 150, 220), .55), tone, span(typed, .1, .5)) if wet else tone
            pixels.dot(start + px, base + py, color)
            pixels.dot(start + px, base + py + 1, tone, .16)
    line_width = 70
    for x in range(middle - line_width // 2, middle + line_width // 2):
        if (x * 13) % 17:
            pixels.dot(x, base + 10, SEPIA, .75 if (x * 7) % 5 else .45)
    if signed is None:
        nib = start + width + (2 if name else 0)
        press = 1 - span(typed, 0, .2)
        nib_x = nib + math.sin(clock * 1.6) * .6 - press * 2
        nib_y = base + 6 - math.sin(clock * 2.1) * .5 + math.sin(typed * 50) * press * 1.6
    else:
        # The finished letter gets a wax seal and the quill returns to its pot.
        back = ease_both(span(signed, .05, .5))
        nib_x, nib_y = start + width + 2 + (13 - start - width - 2) * back, base + 6 + (39 - base - 6) * back - 14 * math.sin(math.pi * back)
    _quill(pixels, nib_x, nib_y, math.sin(clock * 1.6))
    if signed is not None:
        fall = span(signed, .45, .65)
        if fall > 0:
            size = 5.4 + 7 * (1 - ease_in(fall))
            seal = middle, bottom * 2 - 8
            pixels.disc(*seal, size, (150, 34, 44), min(1, fall * 1.5))
            pixels.disc(*seal, size - 1.6, (190, 52, 58), min(1, fall * 1.5))
            if fall >= 1:
                for dx, dy in ((0, -2), (-1, -1), (0, -1), (1, -1), (-2, 0), (-1, 0), (0, 0), (1, 0), (2, 0), (-1, 1), (1, 1)):
                    pixels.dot(seal[0] + dx, seal[1] + dy, (236, 120, 112))
                burst(pixels, *seal, span(signed, .65, 1.5), count=40, color=HOT, end=GOLD, speed=30, gravity=12, seed=4)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, heading, ROSE if danger else GOLD, clock=clock, right=124, shadow=(22, 13, 14))
    if name and not big:
        canvas.center(NAME_ROW + 2, left, right, name, tone, True)
    for index, (text, strong) in enumerate(lines):
        canvas.center(top + 2 + index, left + 2, right - 2, text, (140, 40, 44) if danger and strong else SEPIA, strong)
    if signed is None:
        count = f"{len(name)} of {limit} letters"
        canvas.center(NAME_ROW + 6, left + 2, right - 2, count, (166, 48, 52) if wrong < 1.6 else (150, 122, 86))
        canvas.center_spans(bottom - 2, left + 2, right - 2, [("Enter ", (166, 48, 52) if danger else (34, 110, 74), True),
                                                              (foot, SEPIA if ready else (176, 154, 116), ready)])
    return canvas if appear >= 1 else canvas.fade(ease_both(appear), (12, 12, 17))
