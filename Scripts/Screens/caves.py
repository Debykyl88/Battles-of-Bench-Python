"""The entrance of the Troll Caves: how long a trip will be, and what gems buy."""
from functools import lru_cache
import math
import random
import time

from Scripts import functions as api
from Scripts import daily
from Scripts.Caves import gems, steps, today, trip as rules
from Scripts.Caves.buffs import FUSIONS
from Scripts.console_input import key
from Scripts.Screens import cave_book as book, cave_rooms as rooms, cave_scene as scene
from Scripts.Screens.armoury import draw_gear
from Scripts.Screens.canvas import GOLD, HEIGHT, INK, MUTED, WIDTH, Canvas, Pixels, clamp, dim, draw_title, hint, lay, mix
from Scripts.Screens.home_scene import Spot
from Scripts.Screens.room_scene import label_col, spot_target, walk_hero
from Scripts.Screens.rooms import explore

WHITE, TONE = (255, 255, 255), (150, 224, 206)
SIGNS = {1: ("Short trip", "One floor, and somebody at the bottom of it.", "About ten rooms  ·  1 gem"),
         2: ("Normal trip", "Two floors. Better pay, and more time to grow strong.", "About twenty rooms  ·  20% more gold  ·  3 gems"),
         3: ("Long trip", "Three floors. Take a sandwich.", "About thirty rooms  ·  40% more gold  ·  6 gems")}
HOME = Spot("back", "b", "To the train", 12, 11, 13, (1, 26, 21, 60), (255, 170, 160), True)
BOARD = Spot("board", "g", "Gem board", 12, 33, 22, (24, 26, 43, 60), (150, 200, 255))
TRIPS = tuple(Spot(f"trip{length}", str(length), SIGNS[length][0], 12, middle, middle - 17, (middle - 8, 26, middle + 8, 62), ink)
              for length, middle, ink in ((1, 66, (170, 236, 170)), (2, 82, (255, 220, 130)), (3, 98, (255, 160, 140))))
BOOK = Spot("book", "c", "Card book", 10, 51, 38, (47, 20, 56, 60), (255, 160, 200))
TODAY = Spot("today", "4", "Trip of the day", 10, 114, 97, (107, 20, 122, 62), (200, 180, 255))
PAUSED = (Spot("go", "1", "Continue the trip", 12, 78, 64, (60, 26, 94, 62), (255, 220, 130)), Spot("end", "2", "End it", 12, 107, 92, (97, 26, 122, 62), (255, 160, 140)))


@lru_cache(maxsize=2)
def mountain(bare=False):
    """A mountain at dusk that looks a little like a troll with its mouth open."""
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(12)
    for y in range(HEIGHT * 2):
        tone = mix((26, 28, 58), (196, 122, 116), round(clamp(y / 50) * 14) / 14) if y < 54 else mix((78, 88, 80), (32, 38, 46), (y - 54) / 18)
        pixels.rows[y] = [tone] * WIDTH
    for _ in range(40):
        pixels.dot(rng.randrange(WIDTH), rng.randrange(18), WHITE, rng.uniform(.2, .7))
    rock, light = (62, 70, 84), (92, 102, 112)
    for x in range(WIDTH):
        top = 10 + 34 * abs((x - 80) / 52) ** 2.6 + 1.6 * math.sin(x * .5) + 1.2 * math.sin(x * 1.3)
        for y in range(max(0, round(top)), 54):
            pixels.rows[y][x] = light if y < top + 1.5 else mix(rock, light, .5 * max(0, math.sin(x * .21 + y * .13)) * (1 - y / 70))
        if top < 26:
            # Moss, like a badly kept haircut.
            for y in range(round(top) - 1, round(top) + 2 + rng.randrange(3)):
                pixels.dot(x, y, rng.choice(((84, 124, 76), (108, 150, 86))))
    for x in (64, 96):
        pixels.disc(x, 17, 3.6, (34, 38, 48))
        pixels.rect(x - 5, 11, 11, 2, dim(rock, .7))
    pixels.rect(77, 19, 7, 3, mix(rock, WHITE, .16))
    for y in range(28, 55):
        half = 33 * math.sqrt(max(0, 1 - ((y - 52) / 25) ** 2))
        pixels.rect(80 - half - 1, y, half * 2 + 2, 1, light)
        pixels.rect(80 - half, y, half * 2, 1, mix((22, 30, 38), (8, 10, 16), clamp((y - 28) / 14)))
    for x in range(52, 110, 5):
        reach = 25 - 25 * math.sqrt(max(0, 1 - ((x - 80) / 33) ** 2))
        for step in range(rng.randrange(4, 7)):
            pixels.rect(x + step / 2, 28 + reach + step, max(1, 4 - step), 1, (214, 208, 190))
    pixels.disc(80, 52, 20, (112, 226, 206), .16, soft=True)
    for x in range(WIDTH):
        pixels.rows[54][x] = (116, 128, 112)
    for _ in range(120):
        x, y = rng.randrange(WIDTH), rng.randrange(56, 72)
        pixels.dot(x, y, mix(pixels.rows[y][x], (132, 152, 116), rng.uniform(.1, .3)))
    if not bare:
        for x in range(0, 23, 5):
            pixels.rect(x, 61, 4, 1, (116, 92, 72))
        pixels.rect(0, 59, 23, 2, (168, 142, 116))
        pixels.rect(9, 36, 2, 23, (86, 66, 56))
        pixels.rect(3, 32, 16, 7, (236, 226, 204))
        pixels.rect(4, 33, 14, 5, (72, 104, 126))
        for x in (25, 41):
            pixels.rect(x, 34, 2, 26, (112, 80, 56))
        pixels.rect(23, 33, 22, 17, (150, 108, 74))
        pixels.rect(24, 34, 20, 15, (92, 66, 50))
        for index, ink in enumerate(((132, 200, 255), (190, 150, 255), (140, 240, 190), (255, 170, 190), (255, 220, 130), (132, 200, 255))):
            x, y = 27 + index % 3 * 6, 37 + index // 3 * 6
            pixels.rect(x, y, 3, 3, ink)
            pixels.dot(x, y, WHITE)
    return pixels


def _lectern(pixels, x, chosen, clock):
    """The card book lies open on a stump."""
    if chosen:
        pixels.disc(x, 46, 12, BOOK.ink, .28 + .05 * math.sin(clock * 3), soft=True)
    pixels.rect(x - 2, 50, 5, 9, (104, 74, 52))
    pixels.rect(x - 2, 50, 1, 9, (140, 102, 72))
    pixels.rect(x - 5, 49, 11, 2, (158, 114, 78))
    for side in (-1, 1):
        for row in range(3):
            pixels.rect(x + (0 if side > 0 else -5) + (row == 0) * side * 0, 46 + row, 5, 1, mix((250, 240, 220), (200, 180, 170), row / 3))
    pixels.rect(x, 46, 1, 3, (160, 60, 90))
    for index, ink in enumerate(((255, 158, 96), (134, 222, 240))):
        pixels.rect(x - 4 + index * 6, 47, 2, 1, ink)


def _star(pixels, x, chosen, clock):
    """The sign for the trip of the day: a sun that is new every morning."""
    if chosen:
        pixels.disc(x, 43, 14, TODAY.ink, .26 + .05 * math.sin(clock * 3), soft=True)
    pixels.rect(x - 1, 46, 3, 13, (104, 74, 52))
    pixels.rect(x - 7, 37, 15, 11, (92, 78, 134))
    pixels.rect(x - 7, 37, 15, 1, (142, 124, 190))
    pixels.disc(x, 42, 2.4, (255, 220, 130))
    for index in range(8):
        angle = index * math.tau / 8 + clock * .25
        pixels.dot(x + math.cos(angle) * 4.4, 42 + math.sin(angle) * 4.2, (255, 232, 170))


def _post(pixels, x, ink, marks, chosen, clock):
    """A wooden sign. The marks on it count the floors."""
    if chosen:
        pixels.disc(x, 43, 14, ink, .26 + .05 * math.sin(clock * 3), soft=True)
    pixels.rect(x - 1, 46, 3, 13, (104, 74, 52))
    pixels.rect(x - 6, 38, 12, 9, (158, 114, 78))
    pixels.rect(x - 6, 38, 12, 1, (196, 148, 104))
    pixels.rect(x + 6, 39, 1, 7, (158, 114, 78))
    pixels.rect(x + 7, 40, 1, 5, (158, 114, 78))
    for index in range(marks):
        left = x - marks * 2 + 1 + index * 4
        for step in range(2):
            pixels.dot(left - step, 43 - step, ink)
            pixels.dot(left + step, 43 - step, ink)
        pixels.rect(left, 43, 1, 1, ink)


def dusk(pixels, clock):
    """The mountain breathes, blinks, and there are bats."""
    if clock % 7 > .22:
        for x in (64, 96):
            pixels.disc(x + 1.2 * math.sin(clock * .4), 17, 1.5, (255, 214, 120))
    for index in range(6):
        life = (clock * .12 + index / 6) % 1
        pixels.disc(80 + math.sin(index * 2.3) * 18 - life * 20, 48 - life * 12, 3 + 4 * life, (190, 226, 226), .1 * math.sin(math.pi * life), soft=True)
    for index in range(3):
        x, y = (clock * (7 + index * 2) + index * 47) % (WIDTH + 20) - 10, 9 + index * 4 + 3 * math.sin(clock * 1.7 + index)
        wing = int(clock * 7 + index) % 2
        pixels.dot(x, y, (30, 26, 42))
        for side in (-1, 1):
            pixels.dot(x + side, y - wing, (30, 26, 42))
            pixels.dot(x + side * 2, y - wing * 2 + 1, (30, 26, 42))


def entrance_canvas(look, clock):
    pixels = mountain().copy()
    dusk(pixels, clock)
    for spot in look["spots"]:
        if spot.name.startswith("trip"):
            _post(pixels, spot.middle, spot.ink, int(spot.name[-1]), spot.name == look["chosen"], clock)
        elif spot.name == "book":
            _lectern(pixels, spot.middle, spot.name == look["chosen"], clock)
        elif spot.name == "today":
            _star(pixels, spot.middle, spot.name == look["chosen"], clock)
        elif spot.name in ("go", "end"):
            _post(pixels, spot.middle, spot.ink, 1 if spot.name == "go" else 0, spot.name == look["chosen"], clock)
    if look["chosen"] == "board":
        pixels.disc(34, 41, 16, (150, 200, 255), .16 + .04 * math.sin(clock * 3), soft=True)
    walk_hero(pixels, look, clock, 59)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Troll Caves", TONE, clock=clock, right=124)
    for spot in look["spots"]:
        here = spot.name == look["chosen"]
        lay(canvas, spot.row, label_col(spot), [(f"[{spot.key.upper()}] ", mix(spot.ink, WHITE, .5 if here else 0), True), (spot.label, WHITE if here else spot.ink, here)])
    scene.foot(canvas, look, TONE)
    return canvas


def _facts():
    player, number = api.player, api.format_number
    deepest = (getattr(player, "feats", None) or {}).get("cave_deepest", 0)
    return [("◈", "Gold", number(player.money), GOLD), ("◆", "Gems", number(player.gems), (150, 200, 255)), ("▼", "Deepest floor", str(deepest) if deepest else "none yet", TONE),
            *([("▲", "Highest step", str(steps.unlocked(player)), (255, 160, 140))] if steps.unlocked(player) else [])]


def _today_words():
    """What the sign of the trip of the day says."""
    player, day = api.player, today.day_of()
    good, mean = today.rules_of(day)
    left, best = today.left(player, day), today.best(player, day)
    tries = f"{left} of {daily.CHARGES} tries left today." if left else "No tries left. There is a new one tomorrow."
    if best:
        floor, health, won = best
        tries += f" Best result: the bottom, with {health}% health." if won else f" Best result: floor {floor}."
    return f"Two floors and three given cards. {today.words(good)} {today.words(mean)}", tries


def caves():
    """Arrive at the caves, or come back out of them."""
    from Scripts.player_colors import color_stops
    from Scripts.Screens.travel import depart
    from Scripts.Screens.talk_scene import tell

    player, game = api.player, api.game
    player.load()
    rooms.leave_caves()
    if getattr(game, "cave_place", None) is None:
        rooms._cue("scene_cavern")
    while tell("Troll Caves"):
        pass
    waiting = rules.paused()
    spots = (HOME, BOARD, BOOK) + (PAUSED if waiting else (*TRIPS, TODAY))
    names = [spot.name for spot in spots]
    first = "go" if waiting else "trip1"
    look = dict(spots=spots, stops=color_stops(player), facts=_facts())
    notice = ""

    def words(name):
        if name == "back":
            return "Back to the platform.", "The mountain looks sad about it."
        if name == "board":
            return "Spend gems on lasting help, or on something rare.", "Bosses carry gems."
        if name == "book":
            return "Every buff, every family and every fusion.", f"{len(_made())} of {len(FUSIONS)} fusions made so far."
        if name == "today":
            return _today_words()
        if name == "go":
            floor = f"floor {waiting.depth}, {round(waiting.health * 100)}% health, {waiting.gold:,} gold"
            return f"Your trip waits for you: {floor}.", "Everything is where you left it."
        if name == "end":
            return "End the paused trip.", "You keep half of its gold, and all finds but one."
        _, story, detail = SIGNS[int(name[-1])]
        return story, detail

    def draw(state, clock):
        nonlocal notice
        walk = state["walk"]
        if look.get("chosen") != state["chosen"]:
            notice = notice if look.get("chosen") is None else ""
        story, detail = words(state["chosen"])
        look.update(chosen=state["chosen"], hero=walk.place, left=walk.left, walking=walk.walking, story=story, detail=notice or detail, detail_ink=rooms.BAD if notice else MUTED,
                    keys=(("← →", "walk"), ("Enter", {"back": "take the train", "board": "look", "book": "read", "end": "end it", "today": "take a look"}.get(state["chosen"], "go in")), (rooms._esc(), "to the train")))
        return entrance_canvas(look, clock)

    def arrive(name):
        nonlocal notice
        if name == "board":
            rooms._cue("scene_page")
            gem_board()
            look["facts"] = _facts()
            return True
        if name == "book":
            rooms._cue("scene_page")
            card_book()
            return True
        if name.startswith("trip") or name == "today":
            before = getattr(player, "feats", None)
            if name == "today":
                if not today.left(player):
                    notice = "No tries left. There is a new one tomorrow."
                    rooms._cue("scene_refuse")
                    return True
                if not look_at_today():
                    return True
                trip = rules.Trip.start_today(player)
                player.feats = daily.spent(player, "cave", trip.day)
            else:
                step = choose_step(int(name[-1]))
                if step is None:
                    return True
                trip = rules.Trip.start(player, int(name[-1]), step=step)
            try:
                trip.save()
                if name == "today":
                    player.save()
            except OSError:
                player.feats = before
                rules.drop()
                notice = "Could not save, so the trip did not start."
                rooms._cue("scene_refuse")
                return True
            game.expedition = trip
        elif name == "go":
            game.expedition = waiting
        return False

    start = getattr(game, "cave_place", None)
    result = explore(key, draw, spots, lambda event: spot_target(event, spots), start=start if start in names else "back", first=first, arrive=arrive)
    if result == "back":
        game.cave_place = None
        depart("Troll Caves")
        return
    game.cave_place = result if result in ("go", "today") else "trip1"
    game.cave_came = game.cave_news = None
    if result == "end":
        end_paused(waiting)
        return
    rooms._cue("cave_ladder")
    if result != "go":
        rooms.welcome_to(game.expedition)
    game.goto = rooms.cave_room


def _made():
    """The fusions the player has made at least once."""
    feats = getattr(api.player, "feats", None) or {}
    return {key for key in FUSIONS if feats.get(f"fused:{key}")}


def look_at_today():
    """Show the rules and the given cards of the day. Returns whether the trip begins."""
    from Scripts.Screens import cave_cards as cards

    good, mean = today.rules_of(today.day_of())
    dealt = today.cards_of(today.day_of())
    ranks = dict.fromkeys(dealt, 1)
    options = [cards.Card("★", (150, 236, 170), "Good news", ((today.words(good), INK),), "all day"), cards.Card("✶", (255, 150, 140), "Bad news", ((today.words(mean), INK),), "also all day"),
               *(cards.buff_card(key, {other: 1 for other in ranks if other != key}) for key in dealt)]
    words = [[(_today_words()[1], INK, True)], [(f"The first win of the day pays {today.GEMS} more gems. Nothing from the gem board helps here.", MUTED)]]
    return rooms.pick_card("Trip of the day", options, mountain(True), ink=TODAY.ink, words=words, keys=(("← →", "look"), ("Enter", "go in"), (rooms._esc(), "not now"))) is not None


def choose_step(length):
    """Ask how hard the trip should be. Without a single open step there is nothing to ask. Returns None for leaving."""
    highest = steps.unlocked(api.player)
    if not highest:
        return 0
    game = api.game
    chosen, look, shown = min(highest, getattr(game, "cave_step", 0)), rooms._Look(), None
    keys = (("← →", "choose the step"), ("Enter", "go in"), (rooms._esc(), "back"))
    rooms._cue("scene_page")
    while True:
        if look.stage.due() or shown != chosen:
            look.stage.show(book.steps_canvas(SIGNS[length][0], length, chosen, highest, rules.GEMS[length], look.clock(), keys))
            shown = chosen
        event, wanted = look.read(), None
        if isinstance(event, dict):
            if event.get("event") == "wheel":
                wanted = chosen + (1 if event.get("delta", 0) < 0 else -1)
            elif rooms._clicked(event):
                target = book.step_target(event)
                if target is not None:
                    # A second click on the same step takes it back.
                    wanted = target - 1 if target == chosen else target
                elif event.get("y", 0) + 1 == 36:
                    event = "enter"
        if isinstance(event, str) and event != "TIMEOUT":
            if rooms._back(event):
                return None
            if event in ("left", "down", "right", "up"):
                wanted = chosen + (1 if event in ("right", "down") else -1)
            elif event in ("enter", "space", " "):
                game.cave_step = chosen
                return chosen
        if wanted is not None:
            if not 0 <= wanted <= highest:
                rooms._cue("scene_refuse")
                continue
            chosen = wanted
            rooms._cue("scene_hop", .9 + .03 * chosen)


def card_book():
    """Turn the pages of the card book."""
    look, page, chosen, shown, made = rooms._Look(), 0, 0, None, _made()
    keys = (("← →", "turn the page"), ("↑ ↓", "look"), (rooms._esc(), "close the book"))
    while True:
        name = book.PAGES[page]
        if look.stage.due() or shown != (page, chosen):
            look.stage.show(book.book_canvas(name, chosen, made, look.clock(), keys))
            shown = page, chosen
        event, count = look.read(), len(book.page_cards(name))
        if isinstance(event, dict):
            target = book.book_target(event, name)
            if event.get("event") == "wheel":
                event = "up" if event.get("delta", 0) > 0 else "down"
            elif target in ("left", "right"):
                event = target if rooms._clicked(event) else None
            elif target is not None and target != chosen:
                chosen = target
                rooms._cue("scene_hop", .94 + .01 * chosen)
        if not isinstance(event, str) or event == "TIMEOUT":
            continue
        if rooms._back(event):
            return
        if event in ("left", "right", "tab"):
            page, chosen = (page + (-1 if event == "left" else 1)) % len(book.PAGES), 0
            rooms._cue("scene_page")
        elif event in ("up", "down"):
            chosen = (chosen + (1 if event == "down" else -1)) % count
            rooms._cue("scene_hop", .94 + .01 * chosen)


def end_paused(trip):
    """Give a paused trip up from outside, after asking once more."""
    from Scripts.Screens import cave_cards as cards

    ground = mountain(True)
    options = [cards.Card("⌂", (190, 220, 255), "Keep it", (("The trip goes on waiting.", INK),), "nothing changes"),
               cards.Card("⚑", (255, 150, 140), "End it", (("Half of the gold and one random find stay in the cave.", INK),), "your XP stays")]
    if rooms.pick_card("End the trip?", options, ground, words=[], keys=(("← →", "look"), ("Enter", "choose"), (rooms._esc(), "keep it"))) != 1:
        api.game.goto = caves
        return
    trip.lose()
    try:
        trip.bank(api.player, home=False)
        rooms._cue("scene_coins")
    except OSError:
        rooms._cue("scene_refuse")
    api.game.goto = caves


# ---------------------------------------------------------------- gem board

GEM = (150, 200, 255)
ROW, COL = 10, 14


def _entries(side):
    """(name, tint, price, reason it cannot be bought, category, item, lines) of one side of the board."""
    from Scripts.Screens import markets
    from types import SimpleNamespace

    player = api.player
    if side == 0:
        have = gems.owned(player)
        return [SimpleNamespace(key=upgrade.key, icon=upgrade.icon, name=upgrade.name, tint=TONE, price=upgrade.price, owned=upgrade.key in have, reason="", thing=None,
                                lines=[[(upgrade.name, TONE, True)], [(upgrade.text, INK)]]) for upgrade in gems.UPGRADES.values()]
    goods = []
    for index, (price, category, parts, reason) in enumerate(gems.rare_goods(player)):
        thing = markets._shown(category, parts)
        goods.append(SimpleNamespace(key=index, icon="◆", name=thing.name, tint=thing.tint, price=price, owned=False, reason=reason, thing=thing, lines=markets._stat_lines(thing)[:3]))
    return goods


def board_canvas(side, entries, chosen, clock, note, keys, bought=9.0, *, gems):
    from Scripts.Screens.cave_cards import draw_icon

    pixels = Pixels(WIDTH, HEIGHT * 2)
    for y in range(HEIGHT * 2):
        for x in range(WIDTH):
            grain = math.sin(x * .07 + math.sin(y * .9) * .8 + y // 12 * 2.1)
            pixels.rows[y][x] = mix((58, 42, 38), (76, 55, 46), round(clamp(.5 + .5 * grain) * 4) / 4)
        if y % 12 == 0:
            pixels.rows[y] = [(40, 29, 28)] * WIDTH
    entry = entries[chosen]
    pixels.disc(97, 33, 24, entry.tint, .28 + .04 * math.sin(clock * 2.4), soft=True)
    lift = math.sin(clock * 2.2) * 1.2
    if entry.thing is not None:
        layer = Pixels(40, 40)
        draw_gear(layer, entry.thing.item, entry.thing.category, entry.thing.tint, 20, 20, clock, 1)
        for y in range(8, 32):
            for x in range(6, 34):
                if layer.rows[y][x]:
                    pixels.rect(97 + (x - 20) * 2, 33 + (y - 20) * 2 + lift, 2, 2, layer.rows[y][x] if not entry.reason else dim(layer.rows[y][x], .4))
    else:
        draw_icon(pixels, entry.icon, 97, round(33 + lift), entry.tint, big=True)
    scene.splash(pixels, 97, 33, entry.tint, bought / .8)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Gem board", GEM, clock=clock, right=124)
    for index, name in enumerate(("Lasting help", "Rare things")):
        here = index == side
        lay(canvas, 7, 14 + index * 20, [(f"‹ {name} ›" if here else f"  {name}  ", WHITE if here else (190, 176, 170), here)])
    for index, item in enumerate(entries):
        here = index == chosen
        ink = (150, 236, 170) if item.owned else (140, 128, 124) if item.reason else item.tint
        lay(canvas, ROW + index * (2 if side == 0 else 1), COL, [("› " if here else "  ", WHITE, True), (f"{item.icon} {item.name}", WHITE if here else ink, here),
                                                                 ("  yours" if item.owned else f"  ◆ {item.price}", ink if item.owned else GEM, True)])
    lines = [*entry.lines, [(note or entry.reason, (255, 170, 160), True)] if note or entry.reason else []]
    for row, parts in enumerate(lines, 27):
        if parts:
            scene.center(canvas, row, parts)
    scene.facts(canvas, 33, [("◆", "Gems", str(gems), GEM)])
    hint(canvas, 36, 1, WIDTH, keys, ink=GEM)
    return canvas


def gem_board():
    """Browse and buy until the player steps back."""
    look, side, chosen, note, shown, bought = rooms._Look(), 0, 0, "", None, -99.0
    entries = _entries(side)
    keys = (("↑ ↓", "look"), ("← →", "other side"), ("Enter", "buy"), (rooms._esc(), "step back"))
    while True:
        busy = time.monotonic() - bought < .8
        if busy or look.stage.due() or shown != (side, chosen, note):
            look.stage.show(board_canvas(side, entries, chosen, look.clock(), note, keys, time.monotonic() - bought if look.animated else 9.0, gems=api.player.gems))
            shown = side, chosen, note
        event = look.read(busy)
        buying = False
        if isinstance(event, dict):
            x, y = event.get("x", -1), event.get("y", -1) + 1
            if y == 7 and rooms._clicked(event) and 12 <= x <= 52:
                event = "right" if (x >= 33) != bool(side) else None
            else:
                index, rest = divmod(y - ROW, 2 if side == 0 else 1)
                if not (0 <= index < len(entries) and COL - 2 <= x <= COL + 50) or rest:
                    continue
                if index != chosen:
                    chosen, note = index, ""
                    rooms._cue("scene_hop")
                buying = rooms._clicked(event)
        if isinstance(event, str) and event != "TIMEOUT":
            if rooms._back(event):
                return
            if event in ("left", "right", "tab"):
                side, chosen, note = 1 - side, 0, ""
                entries = _entries(side)
                rooms._cue("scene_page")
            elif event in ("up", "down"):
                chosen, note = (chosen + (1 if event == "down" else -1)) % len(entries), ""
                rooms._cue("scene_hop", .94 + .02 * chosen)
            elif event in ("enter", "space", " "):
                buying = True
        if not buying:
            continue
        entry = entries[chosen]
        try:
            refused = gems.buy_upgrade(api.player, entry.key) if side == 0 else gems.buy_rare(api.player, entry.key)
        except OSError:
            refused = "Could not save. Nothing was bought and nothing was paid."
        if refused:
            missing = entry.price - api.player.gems
            note = {"owned": "This is already yours.", "gems": f"You need {missing} more gem{'s' if missing != 1 else ''}."}.get(refused, refused)
            rooms._cue("scene_refuse")
        else:
            note, bought = "", time.monotonic()
            rooms._cue("scene_coins")
            entries = _entries(side)
            if side:
                note = "It is in your storeroom."
