"""What every walk-around room shares: its spots, the hero, the labels and the words below."""
import math

from Scripts.Screens.canvas import EDGE, INK, WIDTH, Pixels, draw_title, hint, lay, mix, text_width
from Scripts.Screens.home_scene import flipped_hero

WHITE = (255, 255, 255)


def outline(part):
    """The pixels one piece of furniture covers, so the chosen one can glow."""
    plain = Pixels(WIDTH, 72)
    part(plain)
    return tuple((x, y) for y, row in enumerate(plain.rows) for x, color in enumerate(row) if color is not None)


def shine(pixels, points, clock, color=(255, 240, 206)):
    glow = .12 + .05 * math.sin(clock * 3.2)
    for x, y in points:
        pixels.dot(x, y, color, glow)


def walk_hero(pixels, look, clock, feet=59):
    pose = "stride" if look["walking"] and int(clock * 8) % 2 else "stand"
    pixels.rect(round(look["hero"]), feet, 12, 1, (10, 8, 14), .4)
    flipped_hero(pixels, look["hero"], feet, look["stops"], look["left"], pose=pose, clock=clock, hand=(11, 14))


def label_col(spot, label=None):
    size = text_width(label or spot.label) + 4
    return max(2, min(WIDTH - size, spot.middle + 1 - size // 2))


def room_words(canvas, look, spots, title, tone, clock, entries):
    """Title, labels, story, detail, facts and the keys. look["labels"] may rename a spot."""
    draw_title(canvas, 2, 3, title, tone, clock=clock, right=124)
    labels = look.get("labels", {})
    for spot in spots:
        here, label = spot.name == look["chosen"], labels.get(spot.name, spot.label)
        key = look["back"].split("/")[0] if spot.name == "back" else spot.key
        lay(canvas, spot.row, label_col(spot, label), [(f"[{key.upper()}] ", mix(spot.ink, WHITE, .5 if here else 0), True), (label, WHITE if here else spot.ink, here)])
    lay(canvas, 31, 64 - text_width(look["story"]) // 2, [(look["story"], INK, True)])
    detail = look.get("detail") or ()
    if detail:
        lay(canvas, 32, 64 - sum(text_width(part[0]) for part in detail) // 2, detail)
    parts = []
    for index, (icon, label, value, ink) in enumerate(look["facts"]):
        parts += ([("     ", EDGE)] if index else []) + [(f"{icon} {label} ", ink), (value, WHITE, True)]
    lay(canvas, 34, 64 - sum(text_width(part[0]) for part in parts) // 2, parts)
    hint(canvas, 36, 1, WIDTH, entries, ink=tone)


def spot_target(event, spots, labels=()):
    """The spot under a zero-based mouse position."""
    x, y = event.get("x", -1), event.get("y", -1)
    names = dict(labels)
    for spot in spots:
        label = names.get(spot.name, spot.label)
        col = label_col(spot, label)
        if y == spot.row - 1 and col - 2 <= x < col + text_width(label) + 4:
            return spot.name
    for spot in spots:
        left, top, right, bottom = spot.zone
        if left <= x <= right and top <= y * 2 + 1 <= bottom:
            return spot.name
    return None
