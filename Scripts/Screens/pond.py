"""Fishing: cast, wait for the bite, press in time."""
import random
import time

from Scripts import fishing, functions as api
from Scripts.console_input import key
from Scripts.Screens import pond_scene as scene
from Scripts.Screens.canvas import MUTED
from Scripts.Screens.cave_rooms import _back, _clicked, _cue, _esc, _Look, _stops

IDLE = ("Nobody is in a hurry here.", "The water is flat, and so is the afternoon.", "Somewhere below, somebody is thinking about lunch.", "A good place to do nothing on purpose.")
EARLY = "Nothing on the hook yet. It was only being curious."
LATE = ("Too late. It took the worm and left a thank-you bubble.", "Gone. It looked very pleased with itself.", "Gone. The worm went willingly.")


def _facts():
    player = api.player
    return [("≈", "Kinds", f"{fishing.kinds(player)}/{len(fishing.FISH)}", scene.TONE), ("●", "Caught", api.format_number((getattr(player, "feats", None) or {}).get("fish_caught", 0)), (196, 226, 170)),
            ("◈", "Gold", api.format_number(player.money), (255, 207, 112))]


class Fishing:
    """One visit to the pond. The clock is passed in, so that it can be tested."""

    def __init__(self, player, period, rng=None):
        self.player, self.period, self.rng = player, period, rng or random.Random()
        self.phase, self.since, self.words, self.catch = "idle", 0.0, self.rng.choice(IDLE), {}
        self.bites, self.nibbles, self.fish, self.size = 0.0, (), None, 0

    def go(self, phase, now, words=""):
        self.phase, self.since, self.words = phase, now, words

    def cast(self, now):
        self.fish, self.size = fishing.next_fish(self.player, self.period, self.rng)
        self.bites = self.rng.uniform(2.4, 7.0)
        self.nibbles = tuple(sorted(self.rng.uniform(1.0, self.bites - .7) for _ in range(self.rng.randrange(0, 3)))) if self.bites > 2.6 else ()
        self.go("cast", now, "...")
        return "scene_cast"

    def dip(self, now):
        """How far a curious fish pulls at the float, from 0 to 1."""
        return max((1 - abs(now - self.since - at) / .2 for at in self.nibbles), default=0) if self.phase == "wait" else 0

    def tick(self, now):
        """Let time pass. Returns a sound, or None."""
        t = now - self.since
        if self.phase == "cast" and t >= .7:
            self.go("wait", now, "Wait for it...")
        elif self.phase == "wait" and t >= self.bites:
            self.go("bite", now, "Something is pulling!")
            return "scene_bite"
        elif self.phase == "bite" and t >= fishing.BITE[self.fish.rank]:
            self.go("idle", now, self.rng.choice(LATE))
            return "scene_edge"
        return None

    def press(self, now):
        """The one button. Returns a sound, or None."""
        if self.phase == "idle":
            return self.cast(now)
        if self.phase == "wait":
            self.go("idle", now, EARLY)
            return "scene_nibble"
        if self.phase == "bite":
            try:
                gold, first, record = fishing.land(self.player, self.fish, self.size)
            except OSError:
                self.go("idle", now, "Could not save. The fish went back in, to be safe.")
                return "scene_refuse"
            self.catch = dict(fish=self.fish, size=self.size, gold=gold, first=first, record=record)
            self.go("caught", now, "It swims in your aquarium at home now." if first else "It knows the way to your aquarium already.")
            return "scene_catch"
        if self.phase == "caught" and now - self.since > .8:
            self.go("idle", now, self.rng.choice(IDLE))
        return None


def pond():
    from Scripts.Screens.launch_menu import profile_menu_theme
    from Scripts.Screens.main_menu import mainmenu

    api.player.load()
    look, game, stops = _Look(), Fishing(api.player, profile_menu_theme()), _stops()
    verbs = {"idle": "cast", "cast": "", "wait": "pull in", "bite": "pull!", "caught": "on we go"}
    api.sound("scene_pond", channel="ambient")
    shown, nibbled = None, False
    try:
        while True:
            now = time.monotonic()
            sound = game.tick(now)
            if sound:
                _cue(sound)
            dip = max(0.0, game.dip(now))
            if dip > .3 and not nibbled:
                _cue("scene_nibble", random.uniform(.94, 1.06))
            nibbled = dip > .3
            busy = game.phase in ("cast", "bite") or nibbled or game.phase == "caught" and now - game.since < 1.6
            state = game.phase, game.words, nibbled
            if shown != state or look.animated and (busy or look.stage.due()):
                keys = (*((("Enter", verbs[game.phase]),) if verbs[game.phase] else ()), (_esc(), "back to the village"))
                t = now - game.since if look.animated else {"cast": .5, "caught": 9}.get(game.phase, 0)
                look.stage.show(scene.pond_canvas(dict(period=game.period, stops=stops, phase=game.phase, t=t, dip=dip, story=game.words, detail="Rare fish are quicker. Never by much." if game.phase == "idle" else "",
                                                       detail_ink=MUTED, facts=_facts(), keys=keys, **(game.catch if game.phase == "caught" else {})), look.clock()))
                shown = state
            wait = .035 if busy else look.stage.pace() if look.animated else .1
            if game.phase == "idle" and not look.animated:
                wait = None
            event = key(timeout=wait, mouse=getattr(api.setting, "mouse_controls", False))
            if isinstance(event, dict):
                if not _clicked(event):
                    continue
                event = "enter"
            if not isinstance(event, str) or event == "TIMEOUT":
                continue
            event = event.lower()
            if _back(event):
                break
            if event in ("enter", "return", "space", " ", "f"):
                sound = game.press(time.monotonic())
                if sound:
                    _cue(sound)
    finally:
        api.sound("STOP scene_pond")
    _cue("scene_door")
    api.game.goto = mainmenu
