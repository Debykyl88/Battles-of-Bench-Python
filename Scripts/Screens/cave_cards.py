"""Cards, shelves and counters of the caves: everything that is chosen on a closer look."""
from dataclasses import dataclass
from functools import lru_cache
import math
from textwrap import wrap

from Scripts.Caves.buffs import BUFFS, RARITIES, TINTS
from Scripts.Screens import cave_scene as cave
from Scripts.Screens.armoury import draw_gear
from Scripts.Screens.canvas import GOLD, INK, MUTED, WIDTH, Canvas, Pixels, bake, clamp, dim, draw_title, ease_out, hint, lay, mix, overshoot, span, text_width
from Scripts.Screens.woods_scene import bubble

WHITE = (255, 255, 255)
GREEN, RED = (156, 236, 170), (255, 156, 150)
TOP, TALL = 16, 42  # the cards in pixels
ICONS = {
    "♛": ("w...w...w", "ww..w..ww", "www.w.www", "wwwwwwwww", "wwwwwwwww", ".wwwwwww.", ".bwbwbwb.", ".wwwwwww.", ".bbbbbbb."),
    "◆": ("....w....", "...www...", "..wwwww..", ".wwwwwwb.", "wwwwwwbbb", ".wwwwbbb.", "..wwbbb..", "...bbb...", "....b...."),
    "○": ("...www...", "..w...w..", ".w.bbb.w.", "w.bbbbb.w", "w.bbbbb.w", "w.bbbbb.w", ".w.bbb.w.", "..w...w..", "...www..."),
    "⚔": ("w.......w", "ww.....ww", ".ww...ww.", "..ww.ww..", "...www...", "..wwwww..", "bww...wwb", ".bb...bb.", "b.b...b.b"),
    "✦": ("....w....", "....w....", "...www...", "..wwwww..", "wwwwwwwww", "..wwwww..", "...www...", "....w....", "....w...."),
    "✹": ("w...w...w", ".w..w..w.", "..wwwww..", "..wwwww..", "wwwwwwwww", "..wwwww..", "..wwwww..", ".w..w..w.", "w...w...w"),
    "♥": (".ww...ww.", "wwww.wwww", "wwwwwwwww", "wwwwwwwww", "wwwwwwwww", ".wwwwwww.", "..wwwww..", "...www...", "....w...."),
    "◉": (".wwwwwww.", "wbbbbbbbw", "wwwwwwwww", "bwbwbwbwb", "bbwbbbwbb", "bwbwbwbwb", "bbwbbbwbb", "bwbwbwbwb", ".bbbbbbb."),
    "●": ("....w....", "...www...", "...www...", "..wwwww..", ".wwwwwww.", ".wwwwwwb.", ".wwwwwwb.", ".wwwwwbb.", "..wwbbb.."),
    "➟": ("....ww...", "bb..www..", "wwwwwwww.", "wwwwwwwww", "wwwwwwww.", "bb..www..", "....ww...", ".........", ".b.b.b.b."),
    "◇": ("wwwwwwwww", "wbbbwbbbw", "wbbbwbbbw", "wbbbwbbbw", "wwwwwwwww", ".wbbwbbw.", ".wbbwbbw.", "..wbwbw..", "...www..."),
    "→": ("....ww...", "....www..", "wwwwwwww.", "wwwwwwwww", "wwwwwwww.", "....www..", "bbb.ww...", ".........", "bbbb....."),
    "◎": ("..wwwww..", ".w.....w.", "w..www..w", "w.w...w.w", "w.w.w.w.w", "w.w...w.w", "w..www..w", ".w.....w.", "..wwwww.."),
    "✚": ("...www...", "...www...", "...www...", "wwwwwwwww", "wwwwwwwww", "wwwwwwwww", "...www...", "...www...", "...www..."),
    "◈": ("..wwwww..", ".wbbbbbw.", "wbbwwwbbw", "wbwbbbbbw", "wbbwwbbbw", "wbbbbwbbw", "wbwwwbbbw", ".wbbbbbw.", "..wwwww.."),
    "✶": ("w...w...w", ".w..w..w.", "..w.w.w..", "...www...", "wwwwwwwww", "...www...", "..w.w.w..", ".w..w..w.", "w...w...w"),
    "⚑": ("bwwwwww..", "bwwwwwwww", "bwwwwwww.", "bwwwwww..", "bwwwww...", "b........", "b........", "b........", "bb......."),
    "↺": ("..wwwww..", ".ww...ww.", "ww.....w.", "w........", "w.....www", "w......w.", "ww.....w.", ".ww...ww.", "..wwwww.."),
    "♪": ("...wwwwww", "...wwwwww", "...w....w", "...w....w", "...w....w", ".www..www", "wwww.wwww", "wwww.wwww", ".ww...ww."),
    "▲": ("....w....", "....w....", "...www...", "...www...", "..wwwww..", "..wwwww..", ".wwwwwww.", ".wwwwwww.", "wwwwwwwww"),
    "★": ("....w....", "...www...", "...www...", "wwwwwwwww", ".wwwwwww.", "..wwwww..", ".wwwwwww.", ".www.www.", ".w.....w."),
    "?": ("..wwwww..", ".www.www.", ".ww...ww.", "......ww.", ".....ww..", "....ww...", "....ww...", ".........", "....ww..."),
    "⌂": ("....w....", "...www...", "..wwwww..", ".wwwwwww.", "wwwwwwwww", ".wwwwwww.", ".wwbbbww.", ".wwbbbww.", ".wwbbbww."),
}


@lru_cache(maxsize=128)
def _icon(icon, tint):
    return bake(ICONS[icon], (("w", mix(tint, WHITE, .35)), ("b", dim(tint, .62))))


def draw_icon(pixels, icon, x, y, tint, *, alpha=1.0, big=False):
    """An emblem around a middle. Big ones are drawn twice as large."""
    if not big:
        pixels.sprite(_icon(icon, tint), x - 4, y - 4, alpha=alpha)
        return
    for row, line in enumerate(ICONS[icon]):
        for col, mark in enumerate(line):
            if mark != ".":
                pixels.rect(x - 9 + col * 2, y - 9 + row * 2, 2, 2, mix(tint, WHITE, .42 - row * .035) if mark == "w" else dim(tint, .62), alpha)


@dataclass(frozen=True)
class Card:
    icon: str
    tint: tuple
    name: str
    # (words, color) of every paragraph.
    lines: tuple
    tag: str = ""


def buff_card(key, rank=1, tag=None):
    buff = BUFFS[key]
    return Card(buff.icon, TINTS[buff.rarity], buff.name + (" II" if rank > 1 else ""), ((buff.words(rank), INK),), tag or RARITIES[buff.rarity])


def deal_card(deal):
    return Card("✶", (206, 124, 250), deal.name, ((deal.gain, GREEN), (deal.price, RED)), "for the whole trip")


def columns(count):
    """(left, width) of every card in pixels, spread over the middle of the screen."""
    wide = {1: 32, 2: 32, 3: 32, 4: 28, 5: 23}[count]
    gap = 3 if count < 5 else 1
    left = (WIDTH - count * wide - (count - 1) * gap) // 2
    return [(left + index * (wide + gap), wide) for index in range(count)]


def _tablet(pixels, x, y, wide, tall, tint, bright, alpha=1.0):
    """A slab of dark stone with a coloured rim."""
    if bright:
        for reach in (3, 2, 1):
            pixels.rect(x - reach, y - reach, wide + 2 * reach, tall + 2 * reach, tint, .08 * bright * alpha)
    pixels.rect(x + 1, y, wide - 2, tall, tint, alpha)
    pixels.rect(x, y + 1, wide, tall - 2, tint, alpha)
    for row in range(1, tall - 1):
        pixels.rect(x + 1, y + row, wide - 2, 1, mix(mix((40, 40, 54), tint, .2), (20, 21, 30), clamp(row / tall * 1.5)), alpha)
    for corner in ((x + 2, y + 2), (x + wide - 3, y + 2), (x + 2, y + tall - 3), (x + wide - 3, y + tall - 3)):
        pixels.dot(*corner, tint, .8 * alpha)


def cards_canvas(ground, title, cards, chosen, clock, *, ink=GOLD, appear=1.0, taken=None, words=(), keys=()):
    """Cards in front of a room. taken runs from 0 to 1 while the chosen one is picked up."""
    pixels, places = ground.copy(), []
    for index, (card, (left, wide)) in enumerate(zip(cards, columns(len(cards)))):
        rise = overshoot(span(appear, index * .13, .6 + index * .13))
        here = index == chosen
        gone = ease_out(taken) if taken is not None and not here else 0
        up = -9 * ease_out(taken) if taken is not None and here else -2 if here else 0
        # Cards sit on even pixels, so their words stay in the middle of a row.
        y = 2 * round((TOP + (1 - rise) * 62 + up + 30 * gone) / 2)
        if y < cave.TALL:
            tint = card.tint if here else mix(card.tint, (70, 70, 84), .45)
            _tablet(pixels, left, y, wide, TALL, tint, (1 + .4 * math.sin(clock * 3)) if here else 0, 1 - gone)
            pixels.disc(left + wide / 2, y + 12, 11, card.tint, (.3 if here else .14) * (1 - gone), soft=True)
            draw_icon(pixels, card.icon, left + wide // 2, y + 12 + (round(math.sin(clock * 2.2) * .8) if here else 0), tint, alpha=1 - gone, big=True)
            if here and taken is not None:
                cave.splash(pixels, left + wide / 2, y + 14, card.tint, taken)
        places.append((left, wide, y, gone))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, title, ink, clock=clock, right=124)
    for index, (card, (left, wide, y, gone)) in enumerate(zip(cards, places)):
        if gone > .3 or y > 40:
            continue
        here, middle, row = index == chosen, left + wide // 2 + 1, y // 2 + 12
        for line in wrap(card.name, wide - 3):
            cave.center(canvas, row, [(line, mix(card.tint, WHITE, .5) if here else card.tint, True)], middle)
            row += 1
        for text, color in card.lines:
            row += 1
            for line in wrap(text, wide - 4):
                cave.center(canvas, row, [(line, color if here else mix(color, MUTED, .5))], middle)
                row += 1
        tag = card.tag or f"[{index + 1}]"
        cave.center(canvas, y // 2 + 20, [(tag, mix(card.tint, MUTED, .4))], middle)
    if appear >= 1 and taken is None:
        for row, parts in enumerate(words, 32):
            cave.center(canvas, row, parts)
        hint(canvas, 36, 1, WIDTH, keys, ink=ink)
    return canvas


def cards_target(event, count):
    x, y = event.get("x", -1), event.get("y", -1)
    for index, (left, wide) in enumerate(columns(count)):
        if left <= x < left + wide and TOP // 2 - 1 <= y <= (TOP + TALL) // 2:
            return index
    return None


# -------------------------------------------------------------------- shelf

SHELF_ROWS, SHELF_TOP = 8, 9


def shelf_place(index, count):
    """Column and row of a buff on the shelf."""
    columns = min(3, math.ceil(count / SHELF_ROWS))
    return (WIDTH - columns * 39) // 2 + 6 + index // SHELF_ROWS * 39, SHELF_TOP + index % SHELF_ROWS * 2


def shelf_canvas(ground, title, ranks, chosen, clock, *, ink=GOLD, marked=(), usable=None, words=(), keys=()):
    """All buffs of the trip. marked ones are already in the fire, the others may be dimmed."""
    pixels = Pixels(WIDTH, cave.TALL)
    pixels.rows = [[dim(color, .5) for color in row] for row in ground.rows]
    names = list(ranks)
    start = max(0, (chosen // SHELF_ROWS - 2) * SHELF_ROWS)
    for index, key in enumerate(names[start:start + SHELF_ROWS * 3]):
        col, row = shelf_place(index, len(names))
        buff, here = BUFFS[key], index + start == chosen
        if here:
            pixels.disc(col + 3, row * 2 - 1, 9, TINTS[buff.rarity], .4, soft=True)
        if key in marked:
            pixels.disc(col + 4, row * 2 - 1, 8, (255, 130, 60), .7, soft=True)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, title, ink, clock=clock, right=124)
    for index, key in enumerate(names[start:start + SHELF_ROWS * 3]):
        col, row = shelf_place(index, len(names))
        buff, here = BUFFS[key], index + start == chosen
        color = TINTS[buff.rarity] if usable is None or key in usable else (112, 114, 126)
        lay(canvas, row, col + 3, [(f"{buff.icon} {buff.name}", WHITE if here else color, here), (" II" if ranks[key] > 1 else "", GOLD, True), ("  in the fire" if key in marked else "", (255, 170, 110))])
    if names:
        buff = BUFFS[names[chosen]]
        cave.center(canvas, 28, [(buff.name + (" II" if ranks[names[chosen]] > 1 else ""), mix(TINTS[buff.rarity], WHITE, .4), True), (f"  ·  {RARITIES[buff.rarity]}", MUTED)])
        cave.center(canvas, 29, [(buff.words(ranks[names[chosen]]), INK)])
    else:
        cave.center(canvas, 16, [("No buffs yet. Win a fight and pick one.", INK, True)])
    for row, parts in enumerate(words, 31):
        cave.center(canvas, row, parts)
    hint(canvas, 36, 1, WIDTH, keys, ink=ink)
    return canvas


def shelf_target(event, count, chosen):
    x, y = event.get("x", -1), event.get("y", -1)
    start = max(0, (chosen // SHELF_ROWS - 2) * SHELF_ROWS)
    for index in range(min(count - start, SHELF_ROWS * 3)):
        col, row = shelf_place(index, count)
        if col - 1 <= x <= col + 36 and row - 1 <= y <= row:
            return index + start
    return None


# -------------------------------------------------------------- occurrences

ANSWER_ROW = 27


def event_canvas(room, title, story, options, chosen, clock, stops, *, ink, refused=(), told=1.0, keys=()):
    """What happens, and the possible answers. options are (label, hint)."""
    pixels = cave.raised(event_pixels(room, clock, stops), room["depth"])
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, title, ink, clock=clock, right=124)
    lines = [line for part in story for line in wrap(part, 108)]
    shown = round(sum(map(len, lines)) * told)
    for row, line in enumerate(lines, ANSWER_ROW - 1 - len(lines)):
        if shown > 0:
            # The whole line keeps its place while it is being written.
            lay(canvas, row, 65 - text_width(line) // 2, [(line[:shown], INK)])
        shown -= len(line)
    if told >= 1:
        for index, (label, _) in enumerate(options):
            here, closed = index == chosen, bool(refused and refused[index])
            color = (120, 122, 134) if closed else WHITE if here else mix(ink, INK, .5)
            cave.center(canvas, ANSWER_ROW + index, [("› " if here else "  ", ink, True), (f"[{index + 1}] ", ink if not closed else color, True), (label, color, here), (" ‹" if here else "  ", ink, True)])
        note = refused[chosen] if refused and refused[chosen] else options[chosen][1] if options else ""
        for row, line in enumerate(wrap(note, 108)[:3], ANSWER_ROW + 4):
            cave.center(canvas, row, [(line, RED if refused and refused[chosen] else (188, 192, 206))])
        hint(canvas, 36, 1, WIDTH, keys, ink=ink)
    return canvas


def event_pixels(room, clock, stops):
    """The room of an Occurrence without doors, with the hero to the left."""
    pixels = cave.cavern(room["depth"], room["seed"], room["kind"], room["look"], ()).copy()
    cave.living(pixels, {**room, "done": False, "down": False}, clock, stops)
    pixels.rect(13, cave.FEET, 12, 1, (10, 8, 14), .4)
    cave.flipped_hero(pixels, 12, cave.FEET, stops, False, clock=clock, hand=(11, 14))
    cave.dust(pixels, room["depth"], clock)
    return pixels


def event_target(event, count):
    y = event.get("y", -1) + 1
    return y - ANSWER_ROW if ANSWER_ROW <= y < ANSWER_ROW + count and 8 <= event.get("x", -1) <= 118 else None


def told_canvas(room, title, words, notes, clock, stops, *, ink, t=1.0, picture=None):
    """How it went. notes are (words, color) and appear one after the other."""
    pixels = picture or cave.raised(event_pixels(room, clock, stops), room["depth"])
    cave.splash(pixels, cave.MIDDLE, 22, ink, t / .7)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, title, ink, clock=clock, right=124)
    lines = wrap(words, 100)
    for row, line in enumerate(lines, 23):
        cave.center(canvas, row, [(line, INK, True)])
    for index, (note, color) in enumerate(notes):
        if t >= .45 + index * .22:
            cave.center(canvas, 24 + len(lines) + index, [(note, color, True)])
    if t >= 1:
        hint(canvas, 36, 1, WIDTH, (("Enter", "continue"),), ink=ink)
    return canvas


# -------------------------------------------------------------------- store

GOODS_LEFT, GOODS_STEP = 23, 16


def _good(pixels, ware, item, x, clock, here):
    y = 47 + (math.sin(clock * 2.4) * .7 if here else 0)
    if ware["sold"]:
        pixels.rect(x - 3, 53, 7, 1, (90, 70, 56))
        return
    if here:
        pixels.disc(x, y, 11, GOLD, .3, soft=True)
    if ware["kind"] == "buff":
        buff = BUFFS[ware["what"]]
        pixels.rect(x - 6, y - 6, 13, 13, TINTS[buff.rarity])
        pixels.rect(x - 5, y - 5, 11, 11, (30, 30, 42))
        draw_icon(pixels, buff.icon, x, round(y), TINTS[buff.rarity])
    elif ware["kind"] == "potion":
        pixels.rect(x - 1, y - 5, 3, 3, (188, 214, 226))
        pixels.disc(x, y + 2, 4, (232, 84, 104))
        pixels.dot(x - 2, y + 1, (255, 190, 200))
    elif ware["kind"] == "soup":
        pixels.rect(x - 6, y, 13, 2, (236, 176, 96))
        for row in range(4):
            pixels.rect(x - 6 + row, y + 2 + row, 13 - row * 2, 1, (166, 122, 82))
        for index in range(2):
            pixels.dot(x - 2 + index * 4 + math.sin(clock * 2 + index), y - 3 - (clock * 3 + index * 2) % 5, WHITE, .4)
    else:
        draw_gear(pixels, item["item"], item["category"], item["tint"], x, y, clock, 1)


def store_canvas(room, goods, items, chosen, clock, stops, *, says, lines, facts, keys):
    """The mole behind a counter with six things on it."""
    ink = cave.INKS["store"]
    pixels = cave.cavern(room["depth"], room["seed"], "counter", 0, ()).copy()
    pixels.disc(cave.MIDDLE, 34, 34, (255, 196, 116), .2, soft=True)
    cave.mole(pixels, 111, 55, clock)
    pixels.rect(12, 55, 106, 5, (130, 92, 62))
    pixels.rect(12, 54, 106, 2, (176, 130, 88))
    for x in (16, 62, 110):
        pixels.rect(x, 60, 4, 10, (92, 66, 48))
    for index, ware in enumerate(goods):
        _good(pixels, ware, items[index], GOODS_LEFT + index * GOODS_STEP, clock, index == chosen)
    cave.dust(pixels, room["depth"], clock)
    canvas = Canvas()
    canvas.pixels(1, 1, cave.raised(pixels, room["depth"]))
    draw_title(canvas, 2, 3, room["name"], ink, clock=clock, right=124)
    if says:
        bubble(canvas, 107, 7, says)
    for index, ware in enumerate(goods):
        words = "sold" if ware["sold"] else f"{ware['price']:,}"
        cave.center(canvas, 20, [(words, WHITE if index == chosen else (120, 122, 134) if ware["sold"] else GOLD, index == chosen)], GOODS_LEFT + index * GOODS_STEP + 1)
    for row, parts in enumerate(lines, 23):
        cave.center(canvas, row, parts)
    cave.facts(canvas, 34, facts)
    hint(canvas, 36, 1, WIDTH, keys, ink=ink)
    return canvas


def store_target(event, count):
    x, y = event.get("x", -1), event.get("y", -1)
    index = round((x - GOODS_LEFT) / GOODS_STEP)
    return index if 0 <= index < count and 9 <= y <= 20 and abs(x - GOODS_LEFT - index * GOODS_STEP) <= 7 else None


# ----------------------------------------------------------------- crystals

def crystal_canvas(room, clock, stops, *, lit, chosen, words, done, needed, keys):
    """The ring of crystals during the puzzle. done and needed count the notes."""
    pixels = cave.cavern(room["depth"], room["seed"], "crystals", 0, ()).copy()
    cave.ring(pixels, clock, lit)
    if lit is not None:
        pixels.disc(cave.MIDDLE - 32 + lit * 16, 46, 22, cave.CRYSTALS[lit], .35, soft=True)
    cave.dust(pixels, room["depth"], clock)
    pixels.rect(13, cave.FEET, 12, 1, (10, 8, 14), .4)
    cave.flipped_hero(pixels, 12, cave.FEET, stops, False, clock=clock, hand=(11, 14))
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    ink = cave.INKS["crystals"]
    draw_title(canvas, 2, 3, room["name"], ink, clock=clock, right=124)
    for index, color in enumerate(cave.CRYSTALS):
        here = index == chosen
        cave.center(canvas, 14, [(f"[{index + 1}] ", mix(color, WHITE, .5 if here else 0), True), (cave.SYMBOLS[index], WHITE if here or lit == index else color, True)], cave.MIDDLE - 31 + index * 16)
    cave.center(canvas, 31, [(words, INK, True)])
    cave.center(canvas, 33, [part for step in range(needed) for part in (("● " if step < done else "○ ", ink if step < done else MUTED, True),)])
    hint(canvas, 36, 1, WIDTH, keys, ink=ink)
    return canvas


def crystal_target(event):
    x, y = event.get("x", -1), event.get("y", -1)
    index = round((x - cave.MIDDLE + 32) / 16)
    return index if 0 <= index < 5 and 12 <= y <= 30 and abs(x - cave.MIDDLE + 32 - index * 16) <= 7 else None
