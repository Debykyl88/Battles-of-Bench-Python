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
INKS = {"chief": (160, 62, 40), "knight": (84, 62, 130), "surveyor": (150, 92, 24), "mossy": (62, 96, 70), "smith": (150, 78, 48), "snag": (74, 112, 48), "bjorn": (52, 84, 124), "keeper": (110, 66, 138)}
# Where each speaker stands, and the top of the paper above them.
STANDS = {
    "Newfair": {"smith": 58},
    "Goblin Woods": {"snag": 58, "bjorn": 92},
    "Barrow Field": {"keeper": 58, "bjorn": 92},
    "Troll Caves": {"surveyor": 58, "mossy": 56, "bjorn": 96},
    "Orc Steppe": {"chief": 56, "bjorn": 96},
    "Black Keep": {"knight": 56, "bjorn": 96},
}
FEET = {"Goblin Woods": 62, "Barrow Field": 62, "Troll Caves": 62, "Orc Steppe": 62, "Black Keep": 62}
# Speakers who look the same here as in a fight.
FACES = {"mossy": "Mossy", "chief": "Orc Warchief", "knight": "Dark Knight"}


def _feet(place, x):
    return FEET.get(place) or welcome_scene._hill(min(WIDTH - 1, round(x) + 7)) + 1


def _figure(pixels, who, x, feet, clock):
    if who == "smith":
        pixels.sprite(SMITH, x, feet - 17)
    elif who == "keeper":
        barrow_scene.keeper(pixels, round(x), feet, clock)
    elif who == "surveyor":
        pixels.sprite(SURVEYOR, x, feet - 20 + max(0, round(math.sin(clock * 2.3) * .55)))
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


def _people(pixels, place, people, line, clock, speaking):
    for who, arrive in people.items():
        stand = STANDS[place][who]
        x = stand + (WIDTH + 4 - stand) * (1 - arrive)
        hop = abs(math.sin(clock * 9)) if arrive < 1 else int(clock * 6) % 2 * .8 if speaking and who == line.who else 0
        feet = _feet(place, x)
        pixels.rect(round(x) + 1, feet, 13, 1, (10, 8, 14), .3)
        _figure(pixels, who, x, feet - hop, clock)


def talk_canvas(place, stops, line, shown, clock, people, *, name="", kind=None, skip="Esc", leaving=None):
    """people maps everybody here to how far they have walked in. line may be None while nobody speaks."""
    text = "" if line is None else line.text.format(name=name)
    speaking = shown < len(text)
    if place == "Newfair":
        def painter(pixels):
            _dents(pixels)
            _people(pixels, place, people, line, clock, speaking)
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
    if line is not None and not speaking:
        glow = .5 + .5 * math.sin(clock * 3.4)
        caption(canvas, 35, [("Enter continue", mix((206, 214, 200), WHITE, glow), True), (f"   ·   {skip} skip", (196, 200, 206))])
    return canvas if leaving is None else canvas.fade(1 - leaving, (12, 12, 17))


def _paper(canvas, place, line, text, shown):
    from Scripts.story import NAMES

    lines, title = wrap(text, 46), NAMES[line.who]
    middle = STANDS[place][line.who] + 8
    width = max(*map(len, lines), len(title)) + 4
    left = max(3, min(WIDTH - width - 2, middle - width // 2))
    bottom = (_feet(place, STANDS[place][line.who]) - _tall(line.who)) // 2 - 2
    top = bottom - len(lines) - 1
    for row in range(top - 1, bottom + 1):
        canvas.put(row, left, " " * width, back=PAPER)
    canvas.put(bottom + 1, middle - 1, "▀▀", PAPER)
    canvas.put(top, left + 2, title, INKS[line.who], True, back=PAPER)
    for row, words in enumerate(lines, top + 1):
        canvas.put(row, left + 2, words[:max(0, shown)], WORDS, back=PAPER)
        shown -= len(words) + 1


def _pressed(wait):
    from Scripts.functions import setting
    event = key(timeout=wait, mouse=getattr(setting, "mouse_controls", False))
    if isinstance(event, dict):
        return "enter" if event.get("event") == "down" and event.get("button") == "left" else None
    return event.lower() if isinstance(event, str) and event != "TIMEOUT" else None


def _quiet(seconds=.35):
    """Swallow the keys of someone who hurries, so they do not press anything in the next screen."""
    ends = time.monotonic() + seconds
    while time.monotonic() < ends:
        _pressed(.05)


PITCH = {"chief": .66, "knight": .84, "surveyor": 1.12, "mossy": .62, "smith": .9, "snag": 1.3, "bjorn": .74, "keeper": 1.02}


def play_chapter(chapter):
    """Run a conversation. Returns how many of its lines were on the screen."""
    from Scripts.functions import animation_rate, animations_enabled, player, setting, sound
    from Scripts.player_colors import color_stops

    animated, rate = animations_enabled(), max(.1, animation_rate())
    stage, began, stops = Stage(), time.monotonic(), color_stops(player)
    name, people = str(getattr(player, "name", "") or "Traveller"), {}
    automatic = getattr(setting, "auto_advance_dialogue", False)

    def show(line, shown, **look):
        clock = time.monotonic() - began if animated else 0.0
        stage.show(talk_canvas(chapter.place, stops, line, shown, clock, people, name=name, **look))

    def leave(line):
        if animated:
            play_frames(.4 / rate, lambda part: show(line, 999, leaving=part))
        stage.reset()
        _quiet()

    for number, line in enumerate(chapter.lines, 1):
        if line.who not in people:
            if animated:
                def walk_in(part, who=line.who):
                    people[who] = part
                    show(None, 0)
                play_frames(ENTER / rate, walk_in, skip=lambda wait: _pressed(wait) is not None)
            people[line.who] = 1.0
        text = line.text.format(name=name)
        started, word = time.monotonic(), -1
        while True:
            since = time.monotonic() - started
            shown = min(len(text), int(since * SPEED * rate)) if animated else len(text)
            done = shown >= len(text)
            if animated and not done and text[:shown].count(" ") // 2 != word:
                word = text[:shown].count(" ") // 2
                sound(f"scene_talk {PITCH[line.who] + word * 5 % 7 * .03:.3f}", channel="sound")
            show(line, shown)
            if automatic and done and since > 1.4 + len(text) * .045 + (len(text) / SPEED / rate if animated else 0):
                break
            pressed = _pressed(1 / 24 if animated else .2 if automatic else None)
            if pressed is None:
                continue
            if pressed in ("esc", "escape"):
                leave(line)
                return number
            if done:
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
