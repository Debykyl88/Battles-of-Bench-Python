"""The view from the village watchtower: a living map of the land around Newfair."""
from dataclasses import dataclass
from functools import lru_cache
import math
import random

from Scripts.railway import LINES
from Scripts.Screens.canvas import (
    EDGE, GOLD, GREEN, HEIGHT, INK, MUTED, ROSE, WIDTH, Canvas, Pixels, bake, clamp, dim, draw_title, ease_both, lay,
    mix, overshoot, span, text_width,
)

WHITE, SOFT = (255, 255, 255), (190, 206, 222)
DEEP, SEA, SHALLOW, SAND = (22, 42, 70), (28, 56, 88), (44, 92, 120), (214, 194, 142)
PANEL, PANEL_TOP, PANEL_END, BACK_ROW = (8, 119), 33, 34, 36
FOOTER_GAP = 5
TICKET = (34, 11, 93, 23)
PAPER, FOLD = (240, 226, 192), (206, 184, 140)


@dataclass(frozen=True)
class Place:
    name: str
    x: int
    y: int
    land: tuple
    ink: tuple
    story: str
    foe: str = ""
    station: bool = False


# In travel order. x and y are map pixels at the foot of each landmark.
PLACES = (
    Place("Newfair", 21, 39, (112, 156, 88), (255, 214, 146), "Home. The kettle is on and the aquarium is humming.", station=True),
    Place("Goblin Woods", 36, 26, (62, 110, 70), (164, 214, 123), "Crooked pines, stolen shoes, and eyes behind every trunk.", "Goblin"),
    Place("Orc Steppe", 40, 51, (176, 128, 80), (222, 190, 116), "Dry wind and war drums. The tents move, the grudges do not.", "Orc"),
    Place("Troll Caves", 57, 24, (112, 128, 130), (150, 206, 190), "Something very large snores under the glowing mushrooms.", "Troll"),
    Place("Barrow Field", 63, 52, (98, 112, 104), (210, 166, 240), "The graves are tidy. That is the unsettling part.", "Necromancer"),
    Place("Dragon Peak", 80, 25, (120, 74, 66), (250, 156, 108), "The mountain smokes. So does its landlord.", "Dragon"),
    Place("Black Keep", 86, 51, (92, 88, 122), (188, 182, 236), "One knight, one oath, and no visitors for a hundred years.", "Dark Knight"),
    Place("Evergreen City", 107, 42, (98, 168, 112), (150, 244, 170), "The absolute center of technological advancements.", station=True),
    Place("Elder Ruins", 97, 22, (184, 156, 106), (244, 204, 130), "Older than the maps. Its keeper remembers all of them.", "Ancient Dragon"),
)
HOME, CITY = 0, 7
RAILS = ((29, 39), (36, 37), (45, 34), (54, 32), (64, 33), (75, 36), (86, 36), (94, 39), (100, 41))
RIVER = ((67, 13), (66, 21), (69, 28), (71, 35), (74, 42), (75, 50), (73, 62))
HOUSE = ("..r..", ".rrr.", "rrrrr", ".wkw.", ".wkw.")
TOWER = ("v..v", "vvvv", ".ww.", ".kw.", ".ww.", ".wk.", ".ww.", ".ww.")
CAVE = ("...ssss....", "..ssssss...", ".sssssssss.", "ssskkkksss.", "ssskkkkkssS", "sskkkkkksSS")
KEEP = ("d.d.....d.d", "ddd..d..ddd", "ddd.ddd.ddd", "dyddddddddd", "ddddddddydd", "ddddkkddddd", "ddddkkddddd")
SPIRES = (
    ".....g.......", ".....g....g..", "....ggg...g..", "....gyg..ggg.", ".cc.ggg..gyg.", ".cy.gyg..ggg.",
    "gcccggg..gyg.", "gyccgygccggg.", "gccyggycyygyg", "gyccgggcccggg", "gcccgygycygyg",
)
PEAK = ("......kLLk......", ".....kkLLkk.....", ".....kkkLkkk....", "....kkkkLkkkk...", "...kkkkkkLkkk...", "..kkkkkkkLkkkk..", ".kkkkkkkLkkkkkk.", "kkkkkkkkkkkkkkkk")
RUIN = ("ppp.ppp..", ".p...p.pp", ".p...p.p.", ".p.p.p.p.", ".p.p.p.p.", "ppppppppp")
GRAVE = (".s.", "sss", ".s.", ".s.")
TINY_PINE = ("..#..", ".###.", ".###.", "#####", "..#..")
STATION = bake(("rrrrr", ".www.", ".wkw.", ".wkw."), (("r", (92, 172, 148)), ("w", (250, 236, 206)), ("k", (92, 66, 58))))
TINY_TENT = ("...#...", "..###..", ".##k##.", "##kkk##")


def _along(points, part):
    """The spot a share of the way along a line of points, and its direction."""
    lengths = [math.dist(a, b) for a, b in zip(points, points[1:])]
    left = clamp(part) * sum(lengths)
    for (a, b), size in zip(zip(points, points[1:]), lengths):
        if left <= size:
            u = left / size
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u, (b[0] - a[0]) / size
        left -= size
    return *points[-1], 1.0


def _height(x, y):
    """Above zero is land. The bays come from a few slow waves."""
    shore = (.16 * math.sin(x * .17 + 1.3) + .11 * math.sin(x * .31 + y * .21) + .1 * math.sin(y * .37 - x * .09 + 2))
    return 1 - ((x - 63) / 57) ** 4 - ((y - 36.5) / 22) ** 2 + shore


@lru_cache(maxsize=1)
def _land():
    pixels = Pixels(WIDTH, HEIGHT * 2)
    rng = random.Random(3)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            rise = _height(x, y)
            if rise <= 0:
                pixels.rows[y][x] = SHALLOW if rise > -.16 else SEA if rise > -.42 else DEEP
                continue
            if rise < .09:
                pixels.rows[y][x] = SAND
                continue
            wobble = 3 * math.sin(x * .4 + y * .23), 3 * math.sin(y * .5 - x * .19)
            near = min(PLACES, key=lambda place: math.hypot((x + wobble[0] - place.x) / 1.25, y + wobble[1] - place.y + 4))
            tone = near.land
            speck = rng.random()
            pixels.rows[y][x] = dim(tone, .9) if speck < .13 else mix(tone, WHITE, .07) if speck > .9 else tone
    for step in range(120):
        x, y, _ = _along(RIVER, step / 119)
        for dx in (0, 1):
            if _height(x + dx, y) > 0:
                pixels.dot(x + dx, y, (76, 140, 176) if dx else (58, 116, 156))
    # Scattered trees and hills make the land feel lived in.
    for _ in range(46):
        x, y = rng.randrange(12, 114), rng.randrange(18, 60)
        if _height(x, y) < .22 or any(abs(x - place.x) < 11 and -11 < y - place.y < 8 for place in PLACES):
            continue
        if min(math.dist((x, y), _along(RAILS, step / 40)[:2]) for step in range(41)) < 4 or abs(x - _along(RIVER, clamp((y - 13) / 45))[0]) < 5:
            continue
        tone = pixels.rows[y][x]
        for dy, reach in ((0, 1), (-1, 1), (-2, 0)):
            for dx in range(-reach, reach + 1):
                pixels.dot(x + dx, y + dy, mix(dim(tone, .66), (40, 90, 60), .4))
    for step in range(260):
        x, y, _ = _along(RAILS, step / 259)
        pixels.dot(x, y + 1, (74, 56, 50))
        pixels.dot(x, y, (206, 196, 190) if round(x) % 3 else (110, 84, 70))

    def stamp(rows, x, bottom, **colors):
        sprite = bake(rows, tuple(colors.items()))
        width = max(map(len, rows))
        pixels.rect(x - width // 2, bottom, width, 1, (24, 30, 34), .35)
        pixels.sprite(sprite, x - width // 2, bottom - len(rows))
    roof = dict(r=(196, 92, 74), w=(236, 214, 178), k=(92, 66, 58))
    x, y = 21, 39
    stamp(HOUSE, x - 5, y - 3, **roof)
    stamp(HOUSE, x + 1, y, **{**roof, "r": (222, 142, 82)})
    stamp(TOWER, x + 7, y, v=(178, 132, 206), w=(214, 190, 226), k=(80, 62, 100))
    for dx, dy in ((-8, -2), (-3, 0), (3, -3), (8, 0), (-5, 3), (0, 3), (6, 3)):
        stamp(TINY_PINE, 36 + dx, 26 + dy, **{"#": (26, 66, 46) if (dx + dy) % 2 else (88, 142, 84)})
    for dx, dy in ((-6, 0), (3, -2), (6, 3)):
        stamp(TINY_TENT, 40 + dx, 49 + dy - 1, **{"#": (150, 70, 52), "k": (66, 38, 36)})
    stamp(CAVE, 57, 24, s=(138, 152, 152), S=(98, 112, 116), k=(28, 34, 42))
    for dx, dy in ((-6, -1), (-1, 1), (4, -2), (7, 2)):
        stamp(GRAVE, 63 + dx, 50 + dy - 1, s=(186, 194, 200))
    stamp(PEAK, 80, 25, k=(74, 46, 50), L=(255, 140, 70))
    stamp(KEEP, 86, 51, d=(54, 50, 82), k=(24, 22, 38), y=(255, 206, 120))
    stamp(SPIRES, 107, 42, g=(76, 152, 136), c=(122, 204, 170), y=(236, 250, 190))
    stamp(RUIN, 97, 22, p=(236, 216, 172))
    return pixels


def _branch(pixels, name, part=1.0):
    """The side track to a place, laid up to a share of its length, with its station at the end."""
    track = LINES[name].track
    for step in range(round(40 * clamp(part)) + 1):
        x, y, _ = _along(track, step / 40)
        pixels.dot(x, y + 1, (74, 56, 50))
        pixels.dot(x, y, (110, 84, 70) if step % 9 > 5 else (206, 196, 190))
    if part >= 1:
        x, y = track[-1]
        pixels.rect(x + 2, y, 5, 1, (24, 30, 34), .35)
        pixels.sprite(STATION, x + 2, y - 4)


CLOUDS = tuple((seed * 37 % 150, 9 + seed * 11 % 40, 2.2 + seed % 3 * .7) for seed in range(6))
PUFFS = ((0, 0, 5), (5, -2, 6), (11, 0, 5), (6, 1, 7), (15, 1, 3))


def _alive(pixels, clock):
    """Water, smoke, windows and the little train between the two stations."""
    for index in range(44):
        x, y = index * 53 % WIDTH, index * 29 % (HEIGHT * 2)
        shine = math.sin(clock * 1.3 + index * 1.7)
        if shine > .35 and _height(x, y) <= 0:
            pixels.rect(x, y, 3, 1, mix(pixels.rows[y][x], (150, 200, 220), .5), shine * .6)
    for index in range(9):
        life = (clock * .16 + index / 9) % 1
        pixels.disc(80 + life * 9 + math.sin(life * 7 + index), 16 - life * 9, 1 + life * 2, (150, 134, 140), (1 - life) * .55)
    glow = .5 + .5 * math.sin(clock * 2.2)
    pixels.disc(80, 17, 3 + glow, (255, 140, 70), .35, soft=True)
    for index in range(7):
        if math.sin(clock * 1.1 + index * 2.4) > .3:
            pixels.dot(102 + index * 5 % 11, 34 + index * 3 % 7, (255, 246, 190))
    part = clock * .035 % 2
    forward = part < 1
    part = part if forward else 2 - part
    # The train waits a little while at each end.
    part = clamp((part - .08) / .84)
    for car in range(4):
        x, y, _ = _along(RAILS, clamp(part - (car if forward else -car) * .021))
        tone = (236, 92, 78) if car == 0 else (250, 236, 206) if car % 2 else (214, 176, 120)
        pixels.rect(x, y - 1, 2, 2, tone)
    x, y, _ = _along(RAILS, part)
    if 0 < part < 1:
        for puff in range(5):
            life = (clock * .9 + puff / 5) % 1
            pixels.disc(x - (life * 7 if forward else -life * 7), y - 3 - life * 4, .8 + life, (240, 240, 244), (1 - life) * .7)
    for start, height, pace in CLOUDS:
        x = (start + clock * pace) % 160 - 24
        for dx, dy, size in PUFFS:
            for layer, color, alpha in ((7, (14, 24, 34), .1), (0, (236, 242, 250), .3)):
                pixels.disc(x + dx, height + dy + layer, size * .62, color, alpha)


def _label_place(place):
    """Row and first column of a place name."""
    size = text_width(place.name) + 2
    return (place.y + 1) // 2 + 2, max(2, min(WIDTH - size, place.x + 1 - size // 2))


def _label(canvas, place, chosen):
    """A place name that rests on the ground below its landmark."""
    row, left = _label_place(place)
    lay(canvas, row, left, [(f" {place.name} ", mix(place.ink, WHITE, .45) if chosen else place.ink, True)])


def draw_mark(pixels, x, y, clock):
    """The story goes on here."""
    y -= math.sin(clock * 4) > 0
    pixels.rect(x - 1, y - 1, 4, 6, (92, 48, 20))
    pixels.rect(x - 1, y + 4, 4, 3, (92, 48, 20))
    for dy in (0, 1, 2, 3, 5):
        pixels.rect(x, y + dy, 2, 1, (255, 208, 72))


def _mark(pixels, name, clock):
    place = next(place for place in PLACES if place.name == name)
    row, left = _label_place(place)
    draw_mark(pixels, min(WIDTH - 3, left + text_width(name) + 2), row * 2 - 5, clock)


def lookout_canvas(chosen, clock, *, opened=1.0, moved=1.0, hovered=None, notice="", confirm="Enter", back="B", facts=(), stations=(), entry=None, laying=None, mark=None, cheerful=False, here="Newfair"):
    """The map. opened runs the spyglass reveal and moved the hop to a new place.

    stations names the places with a paid station, entry is what the last line offers
    ("train", "permit" or None), laying is (name, share) of a track being built and
    mark is the place where the story goes on. here is the station the player stands in.
    """
    place = PLACES[chosen]
    pixels = Pixels(WIDTH, HEIGHT * 2, source=_land())
    for name in stations:
        if laying is None or name != laying[0]:
            _branch(pixels, name)
    _alive(pixels, clock)
    if laying is not None:
        _works(pixels, *laying, clock)
    pulse = .5 + .5 * math.sin(clock * 3.4)
    for wave in range(2):
        part = (clock * .55 + wave / 2) % 1
        for step in range(48):
            turn = math.tau * step / 48
            pixels.dot(place.x + math.cos(turn) * (8 + 7 * part), place.y - 3 + math.sin(turn) * (2.6 + 1.8 * part), mix(place.ink, WHITE, .3), (1 - part) * .8)
    bounce = overshoot(moved) if moved < 1 else 1
    tall = {5: 11, 7: 12}.get(chosen, 10)
    top = place.y - tall - 6 - 9 * (1 - bounce) - 1.5 * pulse
    for dy, reach in enumerate((2, 2, 2, 1, 0)):
        for dx in range(-reach, reach + 1):
            pixels.dot(place.x + dx, top + dy, mix(place.ink, WHITE, .5 if dx < 0 else .15))
    # Open water below the coast carries the words, so they need no box.
    left, right = PANEL
    for row in range(PANEL_TOP, PANEL_END + 1):
        for x in range(left - 1, right):
            pixels.rows[row * 2 - 2][x] = pixels.rows[row * 2 - 1][x] = DEEP
    for x in range(WIDTH):
        for y in range(68, 72):
            pixels.rows[y][x] = DEEP
    if mark is not None:
        _mark(pixels, mark, clock)
    if here != "Newfair" and here != place.name:
        spot = next(spot for spot in PLACES if spot.name == here)
        for dy, reach in enumerate((1, 1, 0)):
            pixels.rect(spot.x - reach, spot.y - (15 if here == "Evergreen City" else 11) + dy + (math.sin(clock * 3) > 0), 2 * reach + 1, 1, WHITE)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    for index in sorted(range(len(PLACES)), key=lambda index: index == chosen):
        _label(canvas, PLACES[index], index == chosen or index == hovered)
    draw_title(canvas, 2, 3, "Viewpoint" if here == "Newfair" else "Where to?", GOLD, clock=clock, right=124)

    details = [part for fact in facts for part in (("  ·  ", EDGE), (fact, SOFT))]
    canvas.center_spans(PANEL_TOP, left, right, [(place.name, mix(place.ink, WHITE, .2), True), *details])
    # A notice takes the place of the story, so the water never fills up with lines.
    canvas.center(PANEL_TOP + 1, left, right, notice or place.story, (GREEN if cheerful else ROSE) if notice else INK, bool(notice))
    for _, col, parts in footer(chosen, confirm, back, entry, glow=mix(GREEN, WHITE, pulse * .7), here=here):
        canvas.spans(BACK_ROW, col, parts)
    if opened < 1:
        _spyglass(canvas, ease_both(opened))
    return canvas


ENTRIES = {"train": " take the train", "permit": " plan a station"}


def footer(chosen, confirm="Enter", back="B", entry=None, glow=GREEN, here="Newfair"):
    """(name, first column, parts) of every entry on the last line."""
    entries = [("look", [("← ↑ ↓ →", GOLD, True), (" look around", MUTED)])]
    entry = "train" if chosen == CITY and here != "Evergreen City" else entry
    if entry:
        entries.append((entry, [(confirm, GREEN, True), (ENTRIES[entry], glow, True)]))
    if entry == "train":
        entries.append(("teleport", [("T", GOLD, True), (" hold to teleport", MUTED)]))
    entries.append(("back", [(back, GOLD, True), (" climb down" if here == "Newfair" else " stay here", MUTED)]))
    sizes = [sum(text_width(part[0]) for part in parts) for _, parts in entries]
    col, placed = (WIDTH - sum(sizes) - FOOTER_GAP * (len(sizes) - 1)) // 2 + 1, []
    for (name, parts), size in zip(entries, sizes):
        placed.append((name, col, parts))
        col += size + FOOTER_GAP
    return placed


def _spyglass(canvas, part):
    """A round view that widens from the tower, with a brass rim."""
    middle_x, middle_y = 21 + 42 * part, 39 - 3 * part
    radius = 3 + 86 * part
    for row, cells in enumerate(canvas.rows):
        for col in range(WIDTH):
            away = math.hypot(col - middle_x, row * 2 + .5 - middle_y)
            if away > radius + 3:
                cells[col] = (" ", None, (12, 12, 17), False)
            elif away > radius:
                cells[col] = (" ", None, mix((214, 168, 92), (92, 64, 44), (away - radius) / 3), False)


def _works(pixels, name, part, clock):
    """A new line is laid sleeper by sleeper, with hammers and dust at its end."""
    _branch(pixels, name, part)
    if not 0 < part < 1:
        return
    x, y, _ = _along(LINES[name].track, part)
    for index in range(6):
        life = (clock * 1.7 + index / 6) % 1
        pixels.disc(x + (index - 2.5) * (1 + life * 2), y - life * 4, .7 + life * 1.3, (214, 198, 168), (1 - life) * .6)
    for side in (-1, 1):
        lift = abs(math.sin(clock * 9 + side))
        pixels.line(x + side * 4, y - 1, x + side * 2, y - 2 - 3 * lift, (150, 104, 70))
        pixels.rect(x + side * 2 - 1, y - 3 - 3 * lift, 3, 1, (226, 232, 240))


def _paper(canvas, top, bottom, paper=PAPER, fold=FOLD):
    """A sheet with a perforated edge and a stub, lying on the map."""
    left, _, right, _ = TICKET
    first = top
    for row in range(max(1, top), min(HEIGHT, bottom) + 1):
        for col in range(left, right + 1):
            edge = row in (top, bottom) or col in (left, right)
            if col in (left, right) and (row - first) % 2:
                continue
            canvas.put(row, col, " ", back=mix(paper, fold, .35 if edge else .05 + .2 * (row - first) / 12))
        for col in (left - 1, right + 1):
            if 0 < col <= WIDTH and row > top:
                glyph, ink, behind, bold = canvas.rows[row - 1][col - 1]
                canvas.rows[row - 1][col - 1] = glyph, ink, behind and dim(behind, .6), bold
        canvas.put(row, right - 15, "┊", dim(fold, .72))


def _slide(t, stamped):
    drop = round((1 - overshoot(clamp(t / .35))) * 24) if t < .35 else 0
    return drop if stamped is None else drop - round(30 * span(stamped, .55, .85) ** 2)


def _stamp(canvas, top, word, stamped, ink):
    right = TICKET[2]
    if stamped is not None and stamped > .06:
        wide = len(word) + 2
        for index, line in enumerate((f"╔{'═' * wide}╗", f"║ {word} ║", f"╚{'═' * wide}╝")):
            canvas.center(top + 7 + index, right - 14, right - 1, line, ink, True)


BLUEPRINT, CREASE = (214, 228, 240), (166, 190, 212)


def permit_canvas(chosen, clock, t, *, price, gold, usual=0, reason="", refused=None, number=1, stamped=None, confirm="Enter", back="B", hovered=None, name="", money=str, **look):
    """A building permit for a new station. refused is why it cannot be signed, reason why it is or could be cheaper."""
    canvas = lookout_canvas(chosen, clock, confirm=confirm, back=back, **look)
    left, top, right, bottom = TICKET
    drop, stub, place = _slide(t, stamped), right - 15, PLACES[chosen]
    top, bottom = top + drop, bottom + drop
    _paper(canvas, top, bottom, BLUEPRINT, CREASE)
    dark, blue, green, red = (32, 46, 72), (82, 108, 142), (24, 100, 70), (170, 48, 52)
    canvas.center(top + 1, left + 1, stub - 1, "✦  NEWFAIR RAILWAYS  ✦", blue, True)
    canvas.put(top + 2, left + 3, "┈" * (stub - left - 5), blue)
    canvas.put(top + 4, left + 4, "A new station at", blue)
    canvas.put(top + 5, left + 4, place.name, dark, True)
    canvas.put(top + 4, stub - 17, "Costs", blue)
    canvas.put(top + 5, stub - 17, f"◈ {money(price)}", red if refused == "gold" else dark, True)
    if usual:
        canvas.put(top + 6, stub - 17, "◈ " + "".join(digit + "\u0336" for digit in money(usual)), blue)
    if reason:
        canvas.put(top + 10, left + 4, reason, green if usual else blue)
    canvas.spans(top + 7, left + 4, [("Paid by  ", blue), (name, dark, True)])
    canvas.spans(top + 8, left + 4, [("Your gold  ", blue), (f"◈ {money(gold)}", dark, True)])
    canvas.put(top + 9, left + 3, "┈" * (stub - left - 5), blue)
    if refused:
        words = f"{money(price - gold)} gold short."
        canvas.put(top + 11, left + 4, words, red, True)
    else:
        canvas.spans(top + 11, left + 4, [(f"{confirm} ", green, True), ("Build it!", (12, 70, 46) if hovered == "go" else green, True)])
    canvas.spans(top + 11, stub - 17, [(f"{back} ", red, True), ("Not now", (130, 30, 34) if hovered == "stay" else red, True)])
    for index, line in enumerate(("PERMIT", "", f"№ {number} of {len(LINES)}")):
        canvas.center(top + 3 + index, stub + 1, right - 1, line, dark if not index else blue, not index)
    _stamp(canvas, top, "PAID", stamped, mix(red, BLUEPRINT, .15))
    return canvas


def ticket_canvas(chosen, clock, t, *, stamped=None, confirm="Enter", back="B", hovered=None, name="", **look):
    """A paper ticket slides over the map. stamped is the time since it was punched."""
    canvas = lookout_canvas(chosen, clock, confirm=confirm, back=back, **look)
    left, top, right, bottom = TICKET
    drop, stub = _slide(t, stamped), right - 15
    top, bottom = top + drop, bottom + drop
    _paper(canvas, top, bottom)
    dark, brown, red = (64, 46, 40), (132, 102, 72), (190, 62, 58)
    canvas.center(top + 1, left + 1, stub - 1, "✦  NEWFAIR RAILWAYS  ✦", brown, True)
    canvas.put(top + 2, left + 3, "┈" * (stub - left - 5), brown)
    canvas.spans(top + 4, left + 4, [("From", brown)])
    canvas.spans(top + 5, left + 4, [(look.get("here", "Newfair"), dark, True)])
    canvas.put(top + 4, stub - 17, "To", brown)
    canvas.put(top + 5, stub - 17, PLACES[chosen].name, (34, 110, 74), True)
    start, end = left + 6 + max(7, text_width(look.get("here", "Newfair"))), stub - 20
    for col in range(start, end + 1):
        canvas.put(top + 5, col, "═" if (col - start) % 3 else "╪", brown)
    canvas.put(top + 5, start + round((clock * 6) % (end - start)), "■", red, True)
    canvas.spans(top + 7, left + 4, [("Passenger  ", brown), (name, dark, True)])
    canvas.spans(top + 8, left + 4, [("Seat  ", brown), ("7A, by the window", dark, True)])
    canvas.put(top + 9, left + 3, "┈" * (stub - left - 5), brown)
    canvas.spans(top + 11, left + 4, [(f"{confirm} ", (34, 110, 74), True), ("All aboard!", (20, 80, 52) if hovered == "go" else (34, 110, 74), True)])
    canvas.spans(top + 11, stub - 17, [(f"{back} ", red, True), ("Stay here", (150, 40, 40) if hovered == "stay" else red, True)])
    for index, line in enumerate(("ADMIT", "ONE", "", "№ 0282")):
        canvas.center(top + 3 + index * 2 - (index == 3), stub + 1, right - 1, line, dark if index < 2 else brown, index < 2)
    _stamp(canvas, top, "VALID", stamped, mix(red, PAPER, .15))
    return canvas


def map_target(event, chosen=0, confirm="Enter", back="B", entry=None, here="Newfair"):
    """The place, or an entry of the last line, under a zero-based mouse position."""
    x, y = event.get("x", -1), event.get("y", -1)
    if y + 1 == BACK_ROW:
        for name, col, parts in footer(chosen, confirm, back, entry, here=here):
            if col - 1 <= x + 1 <= col + sum(text_width(part[0]) for part in parts):
                return {"back": "back", "train": "panel", "permit": "panel", "teleport": "teleport"}.get(name)
        return None
    if PANEL_TOP <= y + 1 <= PANEL_END and PANEL[0] <= x < PANEL[1]:
        return "panel"
    near = min(range(len(PLACES)), key=lambda index: math.hypot(PLACES[index].x - x, PLACES[index].y - 3 - y * 2))
    return near if math.hypot(PLACES[near].x - x, PLACES[near].y - 3 - y * 2) < 12 else None


def ticket_target(event):
    x, y = event.get("x", -1) + 1, event.get("y", -1) + 1
    left, top, right, bottom = TICKET
    if not (left <= x <= right and top <= y <= bottom):
        return None
    if y >= top + 10:
        return "go" if x < right - 34 else "stay" if x < right - 15 else None
    return None


def step_toward(chosen, direction):
    """The closest place in an arrow's direction, or the same place at the edge."""
    dx, dy = {"left": (-1, 0), "right": (1, 0), "up": (0, -1), "down": (0, 1)}[direction]
    here, best = PLACES[chosen], None
    for index, place in enumerate(PLACES):
        x, y = place.x - here.x, (place.y - here.y) * 1.3
        ahead, aside = x * dx + y * dy, abs(x * dy) + abs(y * dx)
        if ahead <= 3 or aside > ahead * 2.6:
            continue
        cost = ahead + aside * (1.4 if dx else .9)
        if best is None or cost < best[0]:
            best = cost, index
    return chosen if best is None else best[1]
