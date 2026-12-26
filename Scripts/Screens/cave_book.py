"""Two pages at the entrance of the caves: the card book, and the choice of a difficulty step."""
from functools import lru_cache
from textwrap import wrap

from Scripts.Caves import steps
from Scripts.Caves.buffs import BEST, BUFFS, FAMILIES, FUSIONS, LEVELS, RARITIES, STEPS, TINTS
from Scripts.Caves.fusions import FUSED, PARTNER
from Scripts.Caves.regions import REGIONS
from Scripts.Screens import cave_scene as cave
from Scripts.Screens.canvas import GOLD, INK, MUTED, WIDTH, Canvas, Pixels, dim, draw_title, hint, lay, mix

WHITE, PINK, GRAY, SOFT = (255, 255, 255), TINTS[FUSED], (124, 128, 142), (200, 204, 216)
PAGES = (*FAMILIES, "", "fusions")
LIST_ROW, LIST_COL, SIDE = 9, 12, 52
RULE_ROW, RULE_COL = 12, 34


@lru_cache(maxsize=1)
def _dark():
    pixels = Pixels(WIDTH, cave.TALL)
    pixels.rows = [[dim(color, .5) for color in row] for row in cave.cavern(1, 0, "map", 0, ()).rows]
    return pixels


def _ground():
    """The cave wall behind the pages, darker than usual. A copy, so it can be drawn on."""
    return _dark().copy()


def page_cards(page):
    """What a page lists, common things first."""
    if page == "fusions":
        return list(FUSIONS)
    return sorted((key for key, buff in BUFFS.items() if buff.family == page), key=lambda key: (BUFFS[key].rarity, BUFFS[key].region != "", BUFFS[key].name))


def page_name(page):
    return "Fusions" if page == "fusions" else FAMILIES[page].name if page else "Odd ones"


def page_tint(page):
    return PINK if page == "fusions" else FAMILIES[page].tint if page else WHITE


def list_step(page):
    return 1 if len(page_cards(page)) > 10 else 2


def book_canvas(page, chosen, made, clock, keys):
    """One page of the card book. made holds the fusions the player has seen happen."""
    name, tint, names, step = page_name(page), page_tint(page), page_cards(page), list_step(page)
    pixels, key = _ground(), names[chosen]
    pixels.disc(LIST_COL + 3, (LIST_ROW + chosen * step) * 2 - 1, 9, tint, .34, soft=True)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Card book", tint, clock=clock, right=124)
    place = PAGES.index(page)
    cave.center(canvas, 7, [("‹  ", WHITE, True), (name, mix(tint, WHITE, .4), True), (f"  {place + 1} of {len(PAGES)}  ›", MUTED)])
    for index, card in enumerate(names):
        here, row = index == chosen, LIST_ROW + index * step
        thing = FUSIONS[card] if page == "fusions" else BUFFS[card]
        color = WHITE if here else TINTS[thing.rarity] if page != "fusions" or card in made else mix(PINK, GRAY, .75)
        lay(canvas, row, LIST_COL, [("› " if here else "  ", WHITE, True), (f"{thing.icon} {thing.name}", color, here), ("  ✓ made" if card in made else "", (150, 236, 170), True)])
    if page == "fusions":
        _fusion_side(canvas, FUSIONS[key], key in made)
    else:
        _buff_side(canvas, BUFFS[key], key, made)
    if page == "fusions":
        cave.center(canvas, 31, [("Raise both parts to level II, and the fusion lies in your next offer.", SOFT)])
        cave.center(canvas, 32, [(f"{len(made)} of {len(FUSIONS)} made so far", PINK, True)])
    elif page:
        kin = FAMILIES[page]
        cave.center(canvas, 30, [(f"{kin.icon} {kin.about}. Level III counts as two cards, a fusion as two for each part.", SOFT)])
        for row, (step, gift) in enumerate(zip(STEPS, kin.gifts), 31):
            cave.center(canvas, row, [(f"{step} cards: ", kin.tint, True), (gift, INK)])
    else:
        cave.center(canvas, 31, [("These count for whichever family is your largest.", SOFT)])
    hint(canvas, 36, 1, WIDTH, keys, ink=tint)
    return canvas


def _buff_side(canvas, buff, key, made):
    row = LIST_ROW
    lay(canvas, row, SIDE, [(f"{buff.icon} {buff.name}", mix(TINTS[buff.rarity], WHITE, .4), True), (f"  ·  {RARITIES[buff.rarity]}", MUTED)])
    row += 2
    for rank in range(1, BEST + 1):
        words = wrap(buff.words(rank), 60)
        lay(canvas, row, SIDE, [((LEVELS[rank].strip() or "I").ljust(5), GOLD, True), (words[0], INK)])
        for line in words[1:]:
            row += 1
            lay(canvas, row, SIDE + 5, [(line, INK)])
        row += 2
    if key in PARTNER:
        fusion = FUSIONS[PARTNER[key]]
        other = next(part for part in fusion.parts if part != key)
        lay(canvas, row, SIDE, [(f"With {BUFFS[other].name}: ", SOFT), (fusion.name, PINK, True), ("  ✓ made" if fusion.key in made else "", (150, 236, 170), True)])
        for line in wrap(fusion.text, 64):
            row += 1
            lay(canvas, row, SIDE, [(line, SOFT)])
        row += 2
    if buff.region:
        lay(canvas, row, SIDE, [(f"Only found in the {REGIONS[buff.region].name}.", cave.LANDS[buff.region][3])])


def _fusion_side(canvas, fusion, made):
    row = LIST_ROW
    lay(canvas, row, SIDE, [(f"{fusion.icon} {fusion.name}", mix(PINK, WHITE, .4), True), ("  ✓ made" if made else "", (150, 236, 170), True)])
    row += 2
    for line in wrap(fusion.text, 66):
        lay(canvas, row, SIDE, [(line, INK, True)])
        row += 1
    row += 1
    lay(canvas, row, SIDE, [("It keeps everything both parts do at level III:", SOFT)])
    for part in fusion.parts:
        buff = BUFFS[part]
        row += 2
        kin = FAMILIES[buff.family]
        lay(canvas, row, SIDE, [(f"{buff.icon} {buff.name}", TINTS[buff.rarity], True), (f"  {kin.icon} {kin.name}", kin.tint)])
        for line in wrap(buff.words(BEST), 64):
            row += 1
            lay(canvas, row, SIDE + 2, [(line, SOFT)])


def book_target(event, page):
    """The card, or 'left' and 'right' for the arrows beside the name of the page."""
    x, y = event.get("x", -1), event.get("y", -1) + 1
    if y == 7 and 40 <= x <= 88:
        return "left" if x < 64 else "right"
    index, rest = divmod(y - LIST_ROW, list_step(page))
    return index if 0 <= index < len(page_cards(page)) and not rest and LIST_COL - 2 <= x <= SIDE - 4 else None


def steps_canvas(title, length, chosen, unlocked, gems, clock, keys):
    """The ten difficulty steps, and what the chosen one pays."""
    heat = mix((170, 236, 170), (255, 110, 110), chosen / steps.HIGHEST)
    canvas, pixels = Canvas(), _ground()
    pixels.disc(WIDTH // 2, 32, 44, heat, .12, soft=True)
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, title, heat, clock=clock, right=124)
    cave.center(canvas, 8, [("‹ " if chosen else "  ", WHITE, True), (f"Step {chosen}" if chosen else "No extra rules", mix(heat, WHITE, .4), True), (" ›" if chosen < unlocked else "  ", WHITE, True)])
    cave.center(canvas, 9, [("Every step adds a rule. All rules up to it count.", MUTED)])
    for index, rule in enumerate(steps.STEPS, 1):
        active, closed = index <= chosen, index > unlocked
        ink = WHITE if active else GRAY if closed else SOFT
        lay(canvas, RULE_ROW + index - 1, RULE_COL, [(f"{index:>2} ", heat if active else GRAY, active), ("● " if active else "○ ", heat if active else GRAY, True), (rule, ink, active), ("  not reached yet" if index == unlocked + 1 else "", (150, 154, 170))])
    more = steps.gems(chosen)
    cave.center(canvas, 24, [("◈ ", GOLD, True), (f"+{chosen * 10}% gold" if chosen else "Ordinary gold", GOLD if chosen else SOFT, True), ("     ◆ ", (150, 200, 255), True),
                             (f"{gems + more} gem{'s' if gems + more != 1 else ''} at the bottom", (150, 200, 255), True)])
    if unlocked < steps.HIGHEST:
        words = f"Reach the bottom on step {unlocked} to open step {unlocked + 1}." if length > 1 else "Short trips open no new steps. Normal and long ones do."
        cave.center(canvas, 26, [(words, SOFT)])
    hint(canvas, 36, 1, WIDTH, keys, ink=heat)
    return canvas


def step_target(event):
    x, y = event.get("x", -1), event.get("y", -1) + 1
    return y - RULE_ROW + 1 if RULE_ROW <= y < RULE_ROW + steps.HIGHEST and RULE_COL - 2 <= x <= RULE_COL + 62 else None
