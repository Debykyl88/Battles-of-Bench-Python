"""Conversations of the story: who stands where, and what they say on paper."""
import math
from textwrap import wrap
import time

from Scripts.console_input import key
from Scripts.Screens import barrow_scene, duel_art as art, welcome_scene, woods_scene
from Scripts.Screens.canvas import WIDTH, Canvas, Pixels, Stage, bake, caption, mix, play_frames
from Scripts.Screens.smithy_scene import SMITH

WHITE, PAPER, WORDS = (255, 255, 255), (246, 240, 226), (52, 44, 54)
SPEED, ENTER = 52, 1.1
BJORN = bake((
    "....hhhhhhh.....", "...hhhhhhhhh....", "...hssssssshh...", "...hsksssksh....", "...sssnnsss.....", "...BBBBBBBBB....", "...BBBmmmBBB....", "....BBBBBBB.....",
    "..ffffBBBffff...", ".ffffffBffffff..", ".fcccfffffcccf..", ".ccccccccccccc..", ".cccccCcccccc...", ".cc.cccCccc.cc..", ".cc.ccccccc.cc..", ".ss.bbbybbb.ss..",
    "....ccccccc.....", "....ddd.ddd.....", "....ddd.ddd.....", "....ddd.ddd.....", "...kkkk.kkkk....",
), (("h", (126, 82, 50)), ("s", (234, 186, 150)), ("k", (44, 34, 40)), ("n", (216, 150, 122)), ("B", (156, 102, 60)), ("m", (120, 60, 56)), ("f", (226, 214, 196)),
    ("c", (74, 104, 140)), ("C", (108, 140, 174)), ("b", (74, 52, 42)), ("y", (236, 196, 104)), ("d", (72, 62, 78))))
SURVEYOR = bake((
    "....yyyyyy......", "...yyYyyyyy.....", "..yyyyyyyyyyy...", "...hsssssss.....", "...sssksssk.....", "...ssssssnn.....", "....smmmss......", ".....ssss.......",
    "...oowwwwoo.....", "..oooowwoooo....", "..oolowwoloo....", "..oolooooloopp..", "..oolooooloopp..", "..ss.ooooo.spp..", ".....ooooo..pp..", ".....bbybb......",
    ".....ddddd......", ".....dd.dd......", ".....dd.dd......", "....kkk.kkk.....",
), (("y", (244, 200, 84)), ("Y", (255, 234, 150)), ("h", (92, 62, 46)), ("s", (222, 172, 134)), ("k", (44, 34, 40)), ("n", (198, 132, 104)), ("m", (150, 84, 70)), ("o", (226, 118, 62)),
    ("w", (232, 226, 214)), ("l", (250, 236, 150)), ("p", (240, 232, 212)), ("b", (74, 52, 42)), ("d", (82, 88, 108))))
INKS = {"chief": (160, 62, 40), "knight": (84, 62, 130), "surveyor": (150, 92, 24), "mossy": (62, 96, 70), "smith": (150, 78, 48), "snag": (74, 112, 48), "bjorn": (52, 84, 124), "keeper": (110, 66, 138), "dragon": (176, 58, 40), "elder": (74, 104, 58)}
# Where each speaker stands, and the top of the paper above them.
STANDS = {
    "Newfair": {"smith": 58},
    "Goblin Woods": {"snag": 58, "bjorn": 92},
    "Barrow Field": {"keeper": 58, "bjorn": 92},
    "Troll Caves": {"surveyor": 58, "mossy": 56, "bjorn": 96},
    "Orc Steppe": {"chief": 56, "bjorn": 96},
    "Black Keep": {"knight": 56, "bjorn": 96},
    "Dragon Peak": {"surveyor": 58, "bjorn": 90},
    "Nest": {"dragon": 60, "bjorn": 34},
    "Elder Ruins": {"elder": 66},
    "Homecoming": {"smith": 56, "snag": 68, "keeper": 80, "mossy": 72, "chief": 88, "knight": 106, "dragon": 98},
}
# Those who are too large for a paper above their head: its middle, its last row, and where the head is.
BESIDE = {"Nest": {"dragon": (34, 12, 60)}, "Elder Ruins": {"elder": (32, 13, 56)}, "Homecoming": {"dragon": (64, 12, 92)}}
BENCH_X = 37
FEET = {"Goblin Woods": 62, "Barrow Field": 62, "Troll Caves": 62, "Orc Steppe": 62, "Black Keep": 62, "Dragon Peak": 62, "Nest": 62, "Elder Ruins": 62}
# In a crowd some stand a little further back.
BACK_ROW = {"mossy", "chief", "knight"}
# Speakers who look the same here as in a fight.
FACES = {"mossy": "Mossy", "chief": "Orc Warchief", "knight": "Dark Knight"}


def _feet(place, x):
    return FEET.get(place) or welcome_scene._hill(min(WIDTH - 1, round(x) + 7)) + 1


def bench(pixels, x, feet):
    """The bench. Oak, four legs, very comfortable."""
    wood, light, dark = (158, 108, 66), (196, 144, 92), (104, 68, 48)
    for dx in (1, 15):
        pixels.rect(x + dx, feet - 10, 1, 10, dark)
    for dy in (10, 8):
        pixels.rect(x, feet - dy, 17, 1, light)
    pixels.rect(x, feet - 5, 17, 1, light)
    pixels.rect(x, feet - 4, 17, 1, wood)
    for dx in (0, 16):
        pixels.rect(x + dx, feet - 3, 1, 4, dark)


def _dragon(pixels, place, arrive, clock, talking):
    from types import SimpleNamespace

    from Scripts.Screens import dragon_art

    mouth = SimpleNamespace(x=0, y=0, flash=0, guard=0, flash_color=WHITE, dissolve=0, mouth=talking and int(clock * 6) % 2 == 1)
    looks = {dragon_art.HEAD: (mouth, 0)}
    if place == "Nest":
        dragon_art.draw(pixels, clock, looks, x=10, y=34)
        return
    # Far too large for the hill, so it looks over it.
    ground = [row[:] for row in pixels.rows]
    dragon_art.draw(pixels, clock, looks, x=50 + 40 * (1 - arrive), y=24 + 26 * (1 - arrive))
    for x in range(WIDTH):
        for y in range(welcome_scene._hill(x) - 1, len(ground)):
            pixels.rows[y][x] = ground[y][x]


def _figure(pixels, who, x, feet, clock):
    if who == "smith":
        pixels.sprite(SMITH, x, feet - 17)
    elif who == "keeper":
        barrow_scene.keeper(pixels, round(x), feet, clock)
    elif who == "surveyor":
        pixels.sprite(SURVEYOR, x, feet - 20 + max(0, round(math.sin(clock * 2.3) * .55)))
    elif who == "elder":
        from Scripts.Screens import ruins_scene
        ruins_scene.elder(pixels, round(x), feet, clock)
    elif who in FACES:
        art.draw_portrait(pixels, FACES[who], round(x) - 5, feet, clock=clock)
    elif who == "bjorn":
        pixels.sprite(BJORN, x, feet - 21 + max(0, round(math.sin(clock * 1.9) * .55)))
    else:
        woods_scene.goblin(pixels, round(x), feet, clock)


def _tall(who):
    return {"smith": 17, "keeper": 22, "bjorn": 21, "surveyor": 20}.get(who) or (art.foe(FACES[who])[2] if who in FACES else art.foe("Goblin")[2] + 4)


def _dents(pixels):
    """Four dents in the grass. Whatever stood here, it was loved."""
    for x, y in ((38, 4), (50, 4), (37, 7), (51, 7)):
        feet = welcome_scene._hill(x) + y
        pixels.rect(x, feet, 3, 1, (52, 78, 44))
        pixels.rect(x, feet + 1, 3, 1, (84, 62, 44))


def _people(pixels, place, people, line, clock, speaking, acts=()):
    crowd = place == "Homecoming"
    if "dragon" in people:
        _dragon(pixels, place, people["dragon"], clock, speaking and line.who == "dragon")
    if crowd and "mossy" in people:
        # It comes up the hill with whoever carries it, and stops in its own four dents.
        x = BENCH_X + (WIDTH + 4 - BENCH_X) * (1 - people["mossy"])
        lift = 0 if people["mossy"] >= 1 else 4 + abs(math.sin(clock * 9))
        bench(pixels, round(x), _feet(place, x + 1) + 5 - round(lift))
    for who in sorted(people, key=lambda name: crowd and name not in BACK_ROW):
        arrive, stand = people[who], STANDS[place][who]
        if who == "dragon":
            continue
        if crowd and who == "smith" and "sit" in acts and "rise" not in acts:
            _figure(pixels, who, BENCH_X + 2, _feet(place, BENCH_X + 1) + 2, clock)
            continue
        x = stand + (WIDTH + 4 - stand) * (1 - arrive)
        hop = abs(math.sin(clock * 9)) if arrive < 1 else int(clock * 6) % 2 * .8 if speaking and who == line.who else 0
        feet = _feet(place, x) + (4 if crowd and who not in BACK_ROW else 0)
        pixels.rect(round(x) + 1, feet, 13, 1, (10, 8, 14), .3)
        _figure(pixels, who, x, feet - hop, clock)


def talk_canvas(place, stops, line, shown, clock, people, *, name="", kind=None, skip="Esc", leaving=None, acts=(), choice=None):
    """people maps everybody here to how far they have walked in. line may be None while nobody speaks."""
    text = "" if line is None else line.text.format(name=name)
    speaking = shown < len(text)
    if place in ("Newfair", "Homecoming"):
        def painter(pixels):
            _dents(pixels)
            _people(pixels, place, people, line, clock, speaking, acts)
        canvas = welcome_scene.welcome_canvas(welcome_scene.SUNRISE + 9, clock, talk=(kind, painter, stops))
    else:
        if place == "Goblin Woods":
            pixels = woods_scene.clearing(True).copy()
            woods_scene.lanterns(pixels, clock)
        elif place == "Troll Caves":
            from Scripts.Screens import caves
            pixels = caves.mountain(True).copy()
            caves.dusk(pixels, clock)
        elif place == "Orc Steppe":
            from Scripts.Screens import steppe_scene
            pixels = steppe_scene.steppe(True).copy()
        elif place == "Black Keep":
            from Scripts.Screens import keep_scene
            pixels = keep_scene.hall(True).copy()
            keep_scene.dust(pixels, clock)
        elif place in ("Dragon Peak", "Nest"):
            from Scripts.Screens import peak_scene
            pixels = (peak_scene.nest() if place == "Nest" else peak_scene.foot(False)).copy()
        elif place == "Elder Ruins":
            from Scripts.Screens import ruins_scene
            pixels = ruins_scene.hall(True).copy()
            ruins_scene.motes(pixels, clock)
        else:
            pixels = barrow_scene.field(True).copy()
            barrow_scene.dusk(pixels, clock)
        pixels.rect(19, 62, 12, 1, (10, 8, 14), .4)
        art.draw_hero(pixels, 18, 62, stops, clock=clock, hand=(12, 13), kind=kind)
        _people(pixels, place, people, line, clock, speaking)
        canvas = Canvas()
        canvas.pixels(1, 1, pixels)
    if line is not None and shown > 0:
        _paper(canvas, place, line, text, shown)
    if choice is not None and not speaking:
        _answers(canvas, line, choice, skip)
    elif line is not None and not speaking:
        glow = .5 + .5 * math.sin(clock * 3.4)
        caption(canvas, 35, [("Enter continue", mix((206, 214, 200), WHITE, glow), True), (f"   ·   {skip} skip", (196, 200, 206))])
    return canvas if leaving is None else canvas.fade(1 - leaving, (12, 12, 17))


def _answers(canvas, line, choice, skip):
    """What the hero could say, below everybody."""
    for index, (words, _) in enumerate(line.answers):
        here = index == choice
        caption(canvas, 32 + index, [("› " if here else "  ", WHITE, True), (f"[{index + 1}] ", (255, 214, 130), True), (words, WHITE if here else (206, 206, 200), here), (" ‹" if here else "  ", WHITE, True)])
    caption(canvas, 36, [("↑ ↓ choose   ·   Enter answer", (196, 200, 206)), (f"   ·   {skip} skip", (196, 200, 206))])


def _paper(canvas, place, line, text, shown):
    from Scripts.story import NAMES

    lines, title = wrap(text, 46), NAMES[line.who]
    beside = BESIDE.get(place, {}).get(line.who)
    middle = beside[0] if beside else STANDS[place][line.who] + 8
    if beside:
        lines = wrap(text, 40)
    width = max(*map(len, lines), len(title)) + 4
    left = max(3, min(WIDTH - width - 2, middle - width // 2))
    if beside:
        left = min(left, beside[2] - width - 2)
    bottom = beside[1] if beside else (_feet(place, STANDS[place][line.who]) - _tall(line.who)) // 2 - 2
    top = bottom - len(lines) - 1
    for row in range(top - 1, bottom + 1):
        canvas.put(row, left, " " * width, back=PAPER)
    if beside:
        canvas.put(bottom, left + width, "▀▘", PAPER)
    else:
        canvas.put(bottom + 1, middle - 1, "▀▀", PAPER)
    canvas.put(top, left + 2, title, INKS[line.who], True, back=PAPER)
    for row, words in enumerate(lines, top + 1):
        canvas.put(row, left + 2, words[:max(0, shown)], WORDS, back=PAPER)
        shown -= len(words) + 1


def _pressed(wait, answers=0):
    """The next key, or a click. With answers on the screen, a click has to hit one of them."""
    from Scripts.functions import setting
    event = key(timeout=wait, mouse=getattr(setting, "mouse_controls", False))
    if isinstance(event, dict) and answers:
        row = event.get("y", -9) + 2 - 32
        return str(row) if 1 <= row <= answers and event.get("event") == "down" and event.get("button") == "left" else None
    if isinstance(event, dict):
        return "enter" if event.get("event") == "down" and event.get("button") == "left" else None
    return event.lower() if isinstance(event, str) and event != "TIMEOUT" else None


def _quiet(seconds=.35):
    """Swallow the keys of someone who hurries, so they do not press anything in the next screen."""
    ends = time.monotonic() + seconds
    while time.monotonic() < ends:
        _pressed(.05)


PITCH = {"chief": .66, "knight": .84, "surveyor": 1.12, "mossy": .62, "smith": .9, "snag": 1.3, "bjorn": .74, "keeper": 1.02, "dragon": .5, "elder": .56}


def play_chapter(chapter):
    """Run a conversation. Returns how many of its lines were on the screen."""
    from Scripts.functions import animation_rate, animations_enabled, player, setting, sound
    from Scripts.player_colors import color_stops

    animated, rate = animations_enabled(), max(.1, animation_rate())
    stage, began, stops = Stage(), time.monotonic(), color_stops(player)
    place, acts = chapter.scene or chapter.place, set()
    name, people = str(getattr(player, "name", "") or "Traveller"), {}
    automatic = getattr(setting, "auto_advance_dialogue", False)

    def show(line, shown, **look):
        clock = time.monotonic() - began if animated else 0.0
        stage.show(talk_canvas(place, stops, line, shown, clock, people, name=name, acts=acts, **look))

    def leave(line):
        if animated:
            play_frames(.4 / rate, lambda part: show(line, 999, leaving=part))
        stage.reset()
        _quiet()

    queue = list(enumerate(chapter.lines, 1))
    while queue:
        number, line = queue.pop(0)
        if line.who not in people:
            if animated:
                def walk_in(part, who=line.who):
                    people[who] = part
                    show(None, 0)
                play_frames(ENTER / rate, walk_in, skip=lambda wait: _pressed(wait) is not None)
            people[line.who] = 1.0
        if line.act:
            acts.add(line.act)
            if line.act == "sit":
                sound("scene_bench", channel="sfx")
        choice = 0 if line.answers else None
        text = line.text.format(name=name)
        started, word = time.monotonic(), -1
        while True:
            since = time.monotonic() - started
            shown = min(len(text), int(since * SPEED * rate)) if animated else len(text)
            done = shown >= len(text)
            if animated and not done and text[:shown].count(" ") // 2 != word:
                word = text[:shown].count(" ") // 2
                sound(f"scene_talk {PITCH[line.who] + word * 5 % 7 * .03:.3f}", channel="sound")
            show(line, shown, choice=choice)
            if automatic and done and choice is None and since > 1.4 + len(text) * .045 + (len(text) / SPEED / rate if animated else 0):
                break
            pressed = _pressed(1 / 24 if animated else .2 if automatic else None, len(line.answers) if choice is not None and done else 0)
            if pressed is None:
                continue
            if choice is not None and done:
                if pressed in ("up", "down"):
                    choice = (choice + (1 if pressed == "down" else -1)) % len(line.answers)
                    sound(f"scene_hop {.94 + .04 * choice:.3f}", channel="sfx")
                    continue
                if len(pressed) == 1 and "1" <= pressed <= str(len(line.answers)):
                    choice = int(pressed) - 1
                elif pressed not in ("enter", "return", " ", "space", "esc", "escape"):
                    continue
            if pressed in ("esc", "escape"):
                leave(line)
                return number
            if done:
                if choice is not None:
                    queue.insert(0, (number, type(line)(line.who, line.answers[choice][1])))
                break
            started = -1e9
    leave(chapter.lines[-1])
    return len(chapter.lines)


def tell(place):
    """Play the chapter that waits at this place, if there is one. Returns whether there was."""
    from Scripts import story
    from Scripts.functions import player

    chapter = story.waiting(player, place)
    if chapter is None:
        return False
    heard = play_chapter(chapter)
    try:
        story.finish(player, chapter, heard)
    except OSError:
        pass  # Told again next time.
    return True
