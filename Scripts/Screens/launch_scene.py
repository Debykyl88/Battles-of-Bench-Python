"""The room where a save is chosen: a living tank or a window full of aurora."""
from functools import lru_cache
import math
import random

from Scripts.Screens.canvas import (
    HEIGHT, INK, MUTED, ROSE, WIDTH, Canvas, Pixels, clamp, dim, ease_out, mix, shorten, span,
)
from Scripts.Screens.village_scene import iris, lay_title

WHITE = (255, 255, 255)
# The tank keeps the size its fish are used to. Cells are one-based.
TANK_ROW, TANK_COL, TANK_WIDTH, TANK_HEIGHT = 9, 4, 81, 22
FRAME = TANK_COL - 3, TANK_ROW * 2 - 4, TANK_COL + TANK_WIDTH - 2, (TANK_ROW + TANK_HEIGHT) * 2 - 3
SLOTS_LEFT, SLOTS_RIGHT, SLOT_ROW, SLOT_SIZE = 89, 125, 8, 4
WALLS = {"day": ((44, 84, 98), (36, 72, 88)), "dusk": ((88, 56, 88), (74, 46, 78)), "night": ((42, 36, 74), (34, 30, 64))}
WOOD, WOOD_DARK, BRASS, BRASS_DARK = (132, 88, 62), (96, 62, 48), (222, 178, 102), (152, 110, 64)
BUTTONS = {
    "new": (28, 89, 125, "N", "New save", (126, 226, 170)), "rename": (31, 89, 106, "R", "Rename", (255, 207, 112)),
    "delete": (31, 108, 125, "⌫", "Delete", (255, 146, 151)),
}
PLAY, EXIT = (48, 64, 23, 6), (73, 64, 13, 6)
ENTER = 1.15
OPEN = .5
HEAD = ("..oooooo..", ".okkkkkko.", "okkkkkkkko", "okkkwkkwko", "okkkwkkwko", ".okkkkkko.", "..oooooo..")


def head(pixels, x, y, stops, *, clock=0.0, light=1.0, empty=False):
    """A portrait of a save's hero: ten pixels wide and seven high."""
    blink = clock % 4.6 < .13
    for dy, line in enumerate(HEAD):
        for dx, char in enumerate(line):
            if char == ".":
                continue
            if empty:
                if char == "o":
                    pixels.dot(x + dx, y + dy, WHITE, .16)
                continue
            color = {"k": (16, 18, 26), "w": (16, 18, 26) if blink else (246, 248, 255)}.get(char) or mix(stops[0], stops[-1], dy / 6)
            pixels.dot(x + dx, y + dy, dim(color, light))


@lru_cache(maxsize=3)
def _room(period):
    pixels = Pixels(WIDTH, HEIGHT * 2)
    first, second = WALLS[period]
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            # Striped wallpaper with small motifs over a wooden wainscot.
            stripe = first if x // 6 % 2 else second
            if (x % 12, y % 10) in ((3, 4), (2, 5), (4, 5), (3, 6), (9, 9), (9, 1)):
                stripe = mix(stripe, WHITE, .09)
            pixels.rows[y][x] = dim(stripe, .82 + .18 * (y / 60))
    for x in range(WIDTH):
        for y in range(70, HEIGHT * 2):
            pixels.rows[y][x] = dim(WOOD_DARK, .5 if x % 14 == 0 else .72)
        pixels.rect(x, 70, 1, 1, WOOD)
        pixels.rect(x, 71, 1, 1, WOOD_DARK)
    left, top, right, bottom = FRAME
    for y in range(top - 1, bottom + 5):
        for x in range(left, right + 5):
            pixels.dot(x + 1, y + 1, (8, 8, 14), .3)
    pixels.rect(left, top, right - left + 3, bottom - top + 3, BRASS_DARK)
    pixels.rect(left, top, right - left + 3, 1, BRASS)
    pixels.rect(left, top, 1, bottom - top + 3, BRASS)
    pixels.rect(left + 1, top + 1, right - left + 1, bottom - top + 1, (26, 24, 34))
    return pixels


@lru_cache(maxsize=8)
def _lit_room(period, pulse):
    """The room with the light from the glass washing over its wall and floor."""
    pixels = _room(period).copy()
    glow = {"day": (74, 170, 210), "dusk": (232, 140, 150), "night": (96, 220, 180)}[period]
    left, top, right, bottom = FRAME
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            if left <= x <= right + 2 and top <= y <= bottom + 2:
                continue
            away = max(left - x, x - right - 2, 0) + max(top - y, y - bottom - 2, 0) * 1.1
            if away < 22:
                strength = round((1 - away / 22) ** 2 * 6) / 6 * .3 * pulse / 20
                if strength > .03:
                    pixels.rows[y][x] = mix(pixels.rows[y][x], glow, strength)
    return pixels


@lru_cache(maxsize=1)
def _night():
    """The unmoving part of the view: stars, mountains, pines and a frozen lake."""
    rng = random.Random(4)
    width, height = TANK_WIDTH, TANK_HEIGHT * 2
    pixels = Pixels(width, height)
    for y in range(height):
        pixels.rows[y] = [mix((8, 10, 32), (30, 52, 88), (round(clamp(y / 32) * 11) / 11) ** 1.4)] * width
    for tone, base, swing, pace, phase in (((34, 48, 84), 31, 9, .09, .6), ((22, 34, 62), 35, 6, .13, 2.2)):
        for x in range(width):
            crest = round(base - swing * abs(math.sin(x * pace + phase)) - 1.5 * math.sin(x * .5))
            for y in range(max(0, crest), height):
                pixels.rows[y][x] = tone if y > crest + 2 or swing < 8 else mix(tone, (196, 214, 244), .55)
    for x in range(-1, width + 2, 3):
        tall = rng.randrange(4, 9)
        for step in range(tall):
            reach = .4 + step * .33
            for dx in range(round(-reach), round(reach) + 1):
                pixels.dot(x + dx, 37 - tall + step, (12, 24, 40))
    return pixels


@lru_cache(maxsize=1)
def _open_sky():
    still = _night().rows
    return [[still[y][x] == mix((8, 10, 32), (30, 52, 88), (round(clamp(y / 32) * 11) / 11) ** 1.4) for x in range(TANK_WIDTH)] for y in range(36)]


def aurora(clock):
    """The night window: curtains of light over a lake."""
    pixels = Pixels(TANK_WIDTH, TANK_HEIGHT * 2, source=_night())
    open_sky = _open_sky()
    for index in range(60):
        x, y = (index * 7919 + index * index * 31) % TANK_WIDTH, (index * 104729 // 97) % 31
        if open_sky[y][x]:
            pixels.dot(x, y, (232, 240, 255), .3 + .5 * abs(math.sin(clock * .8 + index * 1.7)))
    for band, (base, swing, pace, hue) in enumerate(((13, 6, .055, 0), (19, 5, .075, .35))):
        for x in range(TANK_WIDTH):
            wave = math.sin(x * pace + clock * .22 + band * 2) + .5 * math.sin(x * pace * 2.3 - clock * .3)
            foot = base + swing * wave
            fold = .5 + .5 * math.sin(x * .55 + math.sin(clock * .5 + x * .09) * 3 + band)
            strength = (.42 + .7 * fold) * (.6 + .4 * math.sin(x * .05 - clock * .35 + band * 3))
            tall = 8 + 7 * fold
            for step in range(round(tall)):
                y = round(foot - step)
                if 0 <= y < 36 and open_sky[y][x]:
                    part = step / tall
                    color = mix((104, 244, 176), (96, 170, 240), part * 1.6) if part < .6 else mix((96, 170, 240), (184, 112, 236), (part - .6) * 2.5)
                    pixels.dot(x, y, mix(color, (240, 160, 220), hue * part), round(strength * (1 - part) ** .8 * min(1, (step + 1) / 5) * 14) / 14)
    shot = clock % 9
    if shot < .7:
        # Now and then a star falls.
        for step in range(8):
            x, y = 14 + clock // 9 * 23 % 46 + shot * 34 - step, 3 + shot * 13 - step * .4
            if 0 <= x < TANK_WIDTH and 0 <= y < 30 and open_sky[round(y)][round(x) % TANK_WIDTH]:
                pixels.dot(x, y, WHITE, (1 - step / 8) * (1 - shot / .7))
    for y in range(37, TANK_HEIGHT * 2):
        depth = y - 37
        source = pixels.rows[max(0, 36 - depth * 4)]
        for x in range(TANK_WIDTH):
            shift = round(math.sin(y * 1.7 + clock * 1.2 + x * .08) * (.4 + depth * .25))
            pixels.rows[y][x] = mix(dim(source[max(0, min(TANK_WIDTH - 1, x + shift))], .72), (60, 90, 130), .16 + (.2 if depth == 0 else 0))
    return pixels


def _button(pixels, box, tone, lit, pressed):
    """A raised plaque."""
    left, top, width, height = box
    lift = 1 if pressed else 0
    face = mix(dim(tone, .34), tone, .22 if lit else .08)
    pixels.rect(left + 1, top + 1, width, height, (8, 8, 14), .5)
    pixels.rect(left, top + lift, width, height, face)
    pixels.rect(left, top + lift, width, 1, mix(tone, WHITE, .3 if lit else 0))
    pixels.rect(left, top + lift + height - 1, width, 1, dim(tone, .5))


def launch_canvas(period, clock, saves, selected, *, view, title, focused="play", hovered=None, pressed=None, message="", t=9.0, pops=(), exit_label="Exit", labels=("Enter", "Esc")):
    """saves are dictionaries with name, stops, facts, occupied and error. view is a tank's cells or None."""
    pixels = Pixels(WIDTH, HEIGHT * 2, source=_lit_room(period, round((.85 + .15 * math.sin(clock * .8)) * 20)))
    left, top, right, bottom = FRAME
    slide = lambda index: 1 if t >= ENTER else ease_out(span(t, .15 + index * .09, .62 + index * .09))
    heads = []
    for index, save in enumerate(saves):
        row = SLOT_ROW + index * SLOT_SIZE
        y = row * 2 - 2
        chosen, over = index == selected, hovered == f"slot-{index + 1}"
        shift = round((1 - slide(index)) * 44)
        x = SLOTS_LEFT - 1 + shift
        tone = save["stops"][0] if save["occupied"] and not save["error"] else (150, 160, 180)
        # Each save rests on its own little shelf.
        pixels.rect(x, y + 7, SLOTS_RIGHT - SLOTS_LEFT + 1, 1, mix(WOOD, tone, .45) if chosen else WOOD)
        pixels.rect(x + 1, y + 8, SLOTS_RIGHT - SLOTS_LEFT - 1, 1, (10, 8, 14), .4)
        if chosen or over:
            for step in range(SLOTS_RIGHT - SLOTS_LEFT + 1):
                pixels.rect(x + step, y, 1, 7, tone, (.34 if chosen else .16) * (1 - step / 46))
            if chosen:
                pixels.rect(x, y, 1, 8, mix(tone, WHITE, .35))
        bob = math.sin(clock * 3) * .6 if chosen else 0
        heads.append((x, y, bob, save, chosen, shift))
        head(pixels, x + 3, round(y + (0 if bob < .3 else -1)), save["stops"], clock=clock + index * 1.3, light=1 if chosen or over else .72, empty=not save["occupied"])
    for slot, kind, age in pops:
        # A fresh, renamed or removed save gives a small burst.
        y = (SLOT_ROW + (slot - 1) * SLOT_SIZE) * 2 + 1
        tone = (255, 130, 130) if kind == "delete" else (255, 236, 160)
        for spark in range(26):
            angle = spark * 2.4
            reach = ease_out(clamp(age / .8)) * (6 + spark % 5 * 4)
            pixels.dot(SLOTS_LEFT + 8 + math.cos(angle) * reach, y + math.sin(angle) * reach * .6, tone, 1 - clamp(age / .8))
    rise = round((1 - (1 if t >= ENTER else ease_out(span(t, .5, .95)))) * 10)
    play, leave = [(box[0], box[1] + rise, *box[2:]) for box in (PLAY, EXIT)]
    _button(pixels, play, (110, 214, 140), focused == "play" or hovered == "play", pressed == "play")
    _button(pixels, leave, (232, 116, 124), focused == "exit" or hovered == "exit", pressed == "exit")
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    if view is None:
        # The lights start to move once the room is open.
        canvas.pixels(TANK_ROW, TANK_COL, aurora(clock if t >= OPEN else 0.0))
    else:
        for offset, cells in enumerate(view):
            canvas.rows[TANK_ROW - 1 + offset][TANK_COL - 1:TANK_COL - 1 + TANK_WIDTH] = [(glyph, ink, back, False) for glyph, ink, back in cells[:TANK_WIDTH]]
    _glass(canvas, clock, t)
    lay_title(canvas, title, pixels)
    for index, (x, y, bob, save, chosen, shift) in enumerate(heads):
        row, col = SLOT_ROW + index * SLOT_SIZE, x + 17
        room_left = SLOTS_RIGHT - col - 1
        if room_left < 3:
            continue
        name = save["name"] if save["occupied"] else "Empty shelf"
        tone = mix(save["stops"][0], WHITE, .3 if chosen else 0) if save["occupied"] and not save["error"] else ROSE if save["error"] else MUTED
        canvas.put(row + 1, col, shorten(name, room_left - 4), tone if chosen or save["occupied"] else mix(MUTED, WHITE, .1), chosen)
        canvas.right(row + 1, SLOTS_RIGHT - 1 + shift, str(index + 1), mix(MUTED, WHITE, .4 if chosen else 0), chosen)
        canvas.put(row + 2, col, shorten(save["line"], room_left), mix(MUTED, WHITE, .35 if chosen else .05))
    _controls(canvas, clock, hovered, pressed, focused, exit_label, labels, play, leave, slide)
    _plaque(canvas, saves[selected], message, 1 if t >= ENTER else span(t, .7, 1.0))
    if t < OPEN:
        # The room opens out of its window. A growing circle sends each cell
        # about once, where a fade would send the whole screen every frame.
        return iris(Canvas(), canvas, span(t, 0, OPEN), ((left + right) / 2, (top + bottom) / 2))
    return canvas


def _glass(canvas, clock, t):
    """A thin slanted shine glides over the glass, once at the start and then rarely."""
    place = span(t, OPEN, 1.1) if t < ENTER else clock % 11 / 1.3
    if place >= 1:
        return
    for row in range(TANK_ROW, TANK_ROW + TANK_HEIGHT):
        middle = -14 + place * (TANK_WIDTH + 34) - (row - TANK_ROW) * .9
        for col in range(max(0, round(middle - 4)), min(TANK_WIDTH, round(middle + 4))):
            cells = canvas.rows[row - 1]
            glyph, ink, back, bold = cells[TANK_COL - 1 + col]
            strength = .2 * (1 - abs(col - middle) / 4.5)
            cells[TANK_COL - 1 + col] = glyph, ink and mix(ink, WHITE, strength), back and mix(back, WHITE, strength), bold


def _controls(canvas, clock, hovered, pressed, focused, exit_label, labels, play, leave, slide):
    for index, (name, (row, left, right, bind, label, tone)) in enumerate(BUTTONS.items()):
        shift = round((1 - slide(4 + index * .5)) * 44)
        lit = hovered == name
        ink = mix(tone, WHITE, .45 if lit else 0)
        middle = [(f"[{bind}] ", ink, True), (label, mix(ink, WHITE, .25), lit)]
        shade = mix((70, 66, 84), tone, .95 if lit else .55)
        if right + shift <= WIDTH:
            canvas.box(row, left, row + 2, right, shade, clear=False)
            canvas.center_spans(row + 1, left + 1, right - 1, middle)
    for (left, top, width, height), text, bind, tone, name in ((play, "Play", labels[0], (150, 240, 176), "play"), (leave, exit_label, labels[1], (255, 160, 164), "exit")):
        row = top // 2 + 2 + (pressed == name)
        if row > HEIGHT:
            continue
        lit = focused == name or hovered == name
        ink = mix(tone, WHITE, .5 + .3 * math.sin(clock * 3) if lit else .1)
        canvas.center_spans(row, left + 1, left + width, [("▸ " if focused == name else "", ink, True), (text, ink, True), (f"  {bind}" if width > 14 else "", mix(tone, (90, 100, 110), .35))])


def _plaque(canvas, save, message, appear):
    """What is inside the chosen save."""
    if appear <= 0:
        return
    left, right = 4, 45
    paper = canvas.rows[33][2][2] or (40, 30, 34)
    tone = lambda color: mix(paper, color, appear)
    if message:
        canvas.put(34, left, shorten(message, right - left), tone(ROSE), True)
        return
    if save["error"]:
        canvas.put(34, left, "This save cannot be read.", tone(ROSE), True)
        canvas.put(35, left, "It is kept safe and untouched.", tone(MUTED))
        return
    if not save["occupied"]:
        canvas.put(34, left, "Nothing here yet.", tone(INK), True)
        canvas.put(35, left, "Play begins a new story on this shelf.", tone(MUTED))
        return
    lines = save["facts"]
    for row, parts in zip((33, 34, 35), lines):
        col = left
        for index, (label, value, color) in enumerate(parts):
            col = canvas.spans(row, col, [("  ·  " if index else "", tone((110, 100, 110))), (label + " " if label else "", tone(MUTED)), (value, tone(color or INK), True)], right - col + 1)


def launch_target(event):
    """The control under a zero-based mouse position, or None."""
    x, y = event.get("x", -1), event.get("y", -1)
    for name, (left, top, width, height) in (("play", PLAY), ("exit", EXIT)):
        if left <= x < left + width and top // 2 <= y <= (top + height) // 2:
            return name
    for name, (row, left, right, *_) in BUTTONS.items():
        if left - 1 <= x < right and row - 1 <= y <= row + 1:
            return name
    slot, inside = divmod(y - SLOT_ROW + 1, SLOT_SIZE)
    if SLOTS_LEFT - 1 <= x < SLOTS_RIGHT and 0 <= slot < 5:
        return f"slot-{slot + 1}"
    return None
