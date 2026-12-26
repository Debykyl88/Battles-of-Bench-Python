"""Walk around a room and choose something in it."""
import time

from Scripts.Screens.canvas import Stage
from Scripts.console_input import key

PACE = 70
STEP = .27


HELD = .45  # seconds in which a key that is still held down counts for nothing


class Replay:
    """A screen's key() that can take one event back, so the next reader gets it."""

    def __init__(self, read):
        self.read, self.kept = read, None

    def __call__(self, **options):
        event, self.kept = self.kept, None
        return self.read(**options) if event is None else event

    def linger(self, show, pace, target, name=None, *, animated=True, mouse=False):
        """Keep a result in view until the player does something, and let that count.

        Nobody has to confirm that they saw it: whatever is pressed next is
        handled by the room itself. target(event) names what the mouse touches.
        """
        began = time.monotonic()
        while True:
            show()
            event = self.read(timeout=pace() if animated else None, mouse=mouse, hover=True)
            if event is None or event == "TIMEOUT":
                continue
            if isinstance(event, dict):
                if event.get("event") not in ("move", "down", "wheel") or event.get("event") == "move" and target(event) in (None, name):
                    continue
            elif animated and event in ("enter", "space", " ") and time.monotonic() - began < HELD:
                continue
            self.kept = event
            return


class Walk:
    """Where the hero is, and where they are going."""

    def __init__(self, place, left):
        self.place, self.left, self.walking = place, left, False
        self.stepped = 0.0

    def follow(self, spot, seconds):
        """Move toward a spot. Returns whether a foot lands now."""
        far = spot.stand - self.place
        reach = PACE * min(.2, seconds)
        self.walking = abs(far) > reach
        if not self.walking:
            self.place, self.left = spot.stand, spot.left
            self.stepped = STEP
            return False
        self.left = far < 0
        self.place += reach if far > 0 else -reach
        self.stepped += seconds
        if self.stepped >= STEP:
            self.stepped = 0.0
            return True
        return False


def explore(read, draw, spots, target, *, start, first=None, order=None, extra=(), arrive=None, quiet=False, ways=None):
    """Run a room until something is opened. Returns the name of the spot.

    read is the screen's own key(), draw(state, clock) returns a canvas and
    target(event) names the spot below the mouse. Names in extra are handled by
    arrive(name), which may keep the player in the room. ways names the spots
    that the up and down arrows lead to.
    """
    from Scripts.functions import animations_enabled, bind, setting, sound

    animated = animations_enabled()
    named = {spot.name: spot for spot in spots}
    order = order or [spot.name for spot in spots]
    walk = Walk(named[start].stand, named[start].left)
    state = dict(chosen=first or start, walk=walk)
    stage, opened = Stage(), time.monotonic()
    moved = opened

    def choose(name):
        if name != state["chosen"]:
            sound(f"scene_hop {.92 + .04 * order.index(name):.2f}", channel="sound")
            state["chosen"] = name
            stage.hurry()

    while True:
        now = time.monotonic()
        if stage.due(walk.walking):
            if animated:
                if walk.follow(named[state["chosen"]], now - moved) and not quiet:
                    sound(f"scene_step {.94 + .12 * (int(now * 9) % 3) / 2:.2f}", channel="sfx")
            else:
                walk.place, walk.left = named[state["chosen"]].stand, named[state["chosen"]].left
            moved = now
            stage.show(draw(state, now - opened if animated else 0.0))
        event = read(timeout=stage.pace(walk.walking) if animated else state.get("wait"), mouse=getattr(setting, "mouse_controls", False), hover=True)
        name = None
        if isinstance(event, dict):
            kind = event.get("event")
            if kind == "wheel":
                event = "left" if event.get("delta", 0) > 0 else "right"
            elif kind in ("move", "down"):
                name = target(event)
                if name is None:
                    continue
                choose(name)
                if kind != "down" or event.get("button") != "left":
                    continue
                event = "enter"
            else:
                continue
        if not isinstance(event, str) or event == "TIMEOUT":
            continue
        event = event.lower()
        if event in ("up", "left", "down", "right"):
            if ways and ways.get(event) in order:
                choose(ways[event])
                continue
            step = -1 if event in ("up", "left") else 1
            choose(order[(order.index(state["chosen"]) + step) % len(order)])
            continue
        if event in (bind.back.lower(), "esc"):
            return "back"
        if event in ("enter", "space", " "):
            name = state["chosen"]
        else:
            name = next((spot.name for spot in spots if event == spot.key and spot.name not in ("door", "back")), None)
            if name is None:
                if event not in extra:
                    continue
                name = event
            else:
                state["chosen"] = name
        if arrive is not None and arrive(name):
            # Whatever happened there drew over the room, so all of it is painted again.
            stage.reset()
            stage.hurry()
            moved = time.monotonic()
            continue
        return name
