"""Pixel fish, and the glass box they live in."""
from functools import lru_cache
import math

from Scripts.Screens.canvas import Pixels, bake, mix

# b body, f fins, l belly and light, k eye, w white of the eye. All of them swim to the right.
SHAPES = {
    "small": ("f.bbb.", "fbbbkb", "f.lll."),
    "round": ("....ff....", "f..bbbbb..", "ffbbbbbbb.", ".fbbbbbwkb", "ffbbbbbbbb", "f..lllll..", "....f.f..."),
    "long": (".....fff......", "f..bbbbbbbb...", "ffbbbbbbbbwkb.", ".fbbbbbbbbbbbb", "ffllllllllll..", "f....f..f....."),
    "eel": ("..............bb..", "...bbb......bbbwkb", ".bbbbbbb..bbbbbbbb", "bbl...lbbbbbl.....", "f......lllll......"),
    "cat": ("......ff........", "f..bbbbbbbb.....", "ffbbbbbbbbbwkb..", ".fbbbbbbbbbbbbbf", "ffbbbbbbbbbbbb..", "f..llllllllllf.f", "....f...f......."),
    "moon": ("...bbbb..", ".bbbbbb..", "fbbbbb...", "fbbbwkb..", "fbbbbb...", "fbbbbbb..", ".bblbbbb.", "...llbbbb"),
}


@lru_cache(maxsize=64)
def sprite(fish, left=False, scale=1):
    body, fin, light = fish.colors
    rows = [("".join(mark * scale for mark in (line[::-1] if left else line))) for line in SHAPES[fish.shape] for _ in range(scale)]
    return bake(tuple(rows), (("b", body), ("f", fin), ("l", light), ("k", (22, 24, 34)), ("w", (246, 248, 252))))


def size(fish, scale=1):
    art = SHAPES[fish.shape]
    return len(art[0]) * scale, len(art) * scale


def swim(fish, index, clock, box, calm=1.0, food=None):
    """(x, y, left) of a fish in a box (left, top, width, height). It follows from the clock alone."""
    left, top, wide, tall = box
    w, h = size(fish)
    pace = (.05 + index * 37 % 11 * .005) * calm
    phase = index * .619 + clock * pace
    way = max(0, wide - w - 2)
    x = left + 1 + way * (.5 - .5 * math.cos(phase * math.tau))
    room = max(0, tall - h - 2)
    y = top + 1 + room * (.5 + .5 * math.sin(index * 2.4 + clock * (.11 + index % 5 * .02)))
    turned = math.sin(phase * math.tau) < 0
    if food is not None:
        # Everybody comes for dinner, and nobody queues.
        near, spot = food
        goal = left + spot * wide - w / 2 + (index % 5 - 2) * 5
        if abs(goal - x) > 1.5:
            turned = goal < x if near < .9 else turned
        x += (goal - x) * near
        y += (top + 2 + index % 4 * 3 - y) * near
    return max(left + 1, min(left + wide - w - 1, x)), max(top + 1, min(top + tall - h - 1, y)), turned


def draw(pixels, fish, x, y, left=False, scale=1, flash=0.0, alpha=1.0):
    pixels.sprite(sprite(fish, left, scale), round(x), round(y), flash=flash, alpha=alpha)


@lru_cache(maxsize=8)
def water(wide, tall, top=(70, 150, 186), low=(22, 62, 104)):
    """Still water with plants and sand. It is copied for every picture."""
    pixels = Pixels(wide, tall)
    for y in range(tall):
        pixels.rows[y] = [mix(top, low, round(y / tall * 10) / 10)] * wide
    sand = max(1, tall // 9)
    for x in range(wide):
        hill = round(sand + math.sin(x * .21) * sand * .35)
        pixels.rect(x, tall - hill, 1, hill, (206, 182, 132) if (x * 7) % 5 else (180, 154, 110))
    return pixels


def plants(pixels, box, clock, count):
    left, top, wide, tall = box
    for index in range(count):
        x, high = left + 2 + (index * 29 + 5) % max(1, wide - 4), tall * (.25 + index * 3 % 5 * .08)
        for step in range(round(high)):
            sway = math.sin(clock * 1.1 + step * .35 + index) * step / high * 1.6
            pixels.rect(x + sway, top + tall - 2 - step, 1 + (step % 3 == 0), 1, mix((38, 104, 84), (112, 190, 120), step / high))


def bubbles(pixels, box, clock, count):
    left, top, wide, tall = box
    for index in range(count):
        life = (clock * (.13 + index % 3 * .03) + index * .37) % 1
        x = left + 3 + (index * 41 + 7) % max(1, wide - 6) + math.sin(clock * 2 + index) * .8
        pixels.dot(x, top + tall - 4 - life * (tall - 6), (206, 236, 250), .55)


def small_tank(pixels, x, y, clock, fishes, chosen=False):
    """The aquarium as it stands in the house: 24 by 13 pixels of glass, on a table."""
    pixels.rect(x - 2, y + 13, 28, 2, (134, 88, 60))
    for leg in (x, x + 22):
        pixels.rect(leg, y + 15, 2, 5, (92, 58, 46))
    box = (x + 1, y + 1, 22, 11)
    pixels.sprite(still(22, 11), x + 1, y + 1)
    plants(pixels, box, clock, 3)
    for index, fish in enumerate(fishes[:4]):
        fx, fy, left = swim(fish, index, clock, box)
        draw(pixels, fish, fx, fy, left)
    bubbles(pixels, box, clock, 2)
    edge = (236, 248, 252) if chosen else (176, 204, 216)
    pixels.rect(x, y, 24, 1, edge)
    pixels.rect(x, y + 12, 24, 1, edge)
    for side in (x, x + 23):
        pixels.rect(side, y, 1, 13, edge)


@lru_cache(maxsize=4)
def still(wide, tall):
    """The empty water as a sprite."""
    return tuple((x, y, color) for y, row in enumerate(water(wide, tall).rows) for x, color in enumerate(row))
