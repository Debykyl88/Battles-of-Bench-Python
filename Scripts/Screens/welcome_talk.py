"""The smith greets a new hero, asks for a name and a class, and shows the way home."""
import math
from textwrap import wrap
import time

from Scripts.Classes.roster import CLASSES
from Scripts.console_input import key
from Scripts.Screens import welcome_scene as scene
from Scripts.Screens.canvas import INK, WIDTH, Pixels, Stage, caption, mix, play_frames
from Scripts.Screens.smithy_scene import SMITH

WHITE, PAPER, WORDS = (255, 255, 255), (246, 240, 226), (52, 44, 54)
SPEED = 48
KINDS = tuple(CLASSES)


def talk_canvas(text, shown, clock, *, kind="warrior", arrive=1.0, choice=None, leaving=None):
    """The hero and the smith on the knoll. choice is the index of the class being looked at."""
    speaking = shown < len(text)

    def smith(pixels):
        x = 62 - 16 * arrive
        hop = abs(math.sin(clock * 9)) if arrive < 1 else (int(clock * 6) % 2) * .8 if speaking else 0
        pixels.sprite(SMITH, x, scene._hill(round(x) + 7) - 16 - hop)

    canvas = scene.welcome_canvas(scene.SUNRISE + 9, clock, talk=(kind, smith))
    lines = wrap(text, 46)
    if arrive >= 1 and shown > 0:
        width, top, left = max(map(len, lines)) + 4, 20 - len(lines), 52
        for row in range(top - 1, top + len(lines) + 1):
            canvas.put(row, left, " " * width, back=PAPER)
        canvas.put(top + len(lines) + 1, left + 4, "▀▀", PAPER)
        for row, line in enumerate(lines):
            canvas.put(top + row, left + 2, line[:max(0, shown)], WORDS, True, back=PAPER)
            shown -= len(line) + 1
    if choice is not None:
        parts = []
        for index, name in enumerate(KINDS):
            hero = CLASSES[name]
            parts += ([("     ", INK)] if parts else []) + [(f"‹ {hero.name} ›" if index == choice else f"  {hero.name}  ", mix(hero.color, WHITE, .55) if index == choice else (236, 240, 230), True)]
        caption(canvas, 33, parts)
        caption(canvas, 34, [(CLASSES[KINDS[choice]].motto, WHITE)])
        caption(canvas, 36, [("← → look  ·  Enter choose", (214, 222, 204))])
    elif not speaking and arrive >= 1:
        glow = .5 + .5 * math.sin(clock * 3.4)
        caption(canvas, 35, [("Enter continue", mix((206, 214, 200), WHITE, glow), True)])
    return canvas if leaving is None else canvas.fade(1 - leaving, (12, 12, 17))


class Talk:
    """Says one line at a time. Any key finishes a line, the next one moves on."""

    def __init__(self):
        self.stage, self.began, self.kind, self.last = Stage(), time.monotonic(), "warrior", None

    def _show(self, text, shown, **look):
        from Scripts.functions import animations_enabled
        clock = time.monotonic() - self.began if animations_enabled() else 0.0
        self.last = talk_canvas(text, shown, clock, kind=self.kind, **look)
        self.stage.show(self.last)

    def _pressed(self, wait):
        from Scripts.functions import setting
        event = key(timeout=wait, mouse=getattr(setting, "mouse_controls", False))
        if isinstance(event, dict):
            return "enter" if event.get("event") == "down" and event.get("button") == "left" else None
        return event.lower() if isinstance(event, str) and event != "TIMEOUT" else None

    def enter(self):
        from Scripts.functions import animation_rate, animations_enabled
        if animations_enabled():
            play_frames(1.1 / max(.1, animation_rate()), lambda part: self._show("", 0, arrive=part), skip=lambda wait: self._pressed(wait) is not None)

    def fade(self, text=""):
        from Scripts.functions import animation_rate, animations_enabled
        if animations_enabled():
            play_frames(.4 / max(.1, animation_rate()), lambda part: self._show(text, len(text), leaving=part))
        self.stage.reset()

    def say(self, text, choose=False):
        from Scripts.functions import animation_rate, animations_enabled, setting, sound
        animated, rate = animations_enabled(), max(.1, animation_rate())
        automatic = getattr(setting, "auto_advance_dialogue", False) and not choose
        started, focus, word = time.monotonic(), 0, -1
        while True:
            since = time.monotonic() - started
            shown = min(len(text), int(since * SPEED * rate)) if animated else len(text)
            done = shown >= len(text)
            if choose and done:
                self.kind = KINDS[focus]
            if animated and not done and text[:shown].count(" ") // 2 != word:
                word = text[:shown].count(" ") // 2
                sound(f"scene_talk {.92 + word * 5 % 7 * .03:.3f}", channel="sound")
            self._show(text, shown, choice=focus if choose and done else None)
            rest = 1.4 + len(text) * .045
            if automatic and done and since > rest + (len(text) / SPEED / rate if animated else 0):
                return None
            pressed = self._pressed(1 / 24 if animated else .2 if automatic else None)
            if pressed is None:
                continue
            if not done:
                started = -1e9
            elif choose and pressed in ("left", "right", "up", "down", "tab"):
                focus = (focus + (-1 if pressed in ("left", "up") else 1)) % len(KINDS)
                sound(f"scene_hop {.94 + .05 * focus:.2f}", channel="sfx")
            elif choose and pressed in ("1", "2", "3", "4"):
                focus = int(pressed) - 1
            elif not choose or pressed in ("enter", "space", " "):
                return KINDS[focus]
