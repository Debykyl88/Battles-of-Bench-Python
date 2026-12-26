"""What the level sliders share: dragging, typed numbers and quiet ticks."""
import time

from Scripts import functions as game
from Scripts.haptics import slider_tick
from Scripts.Screens.canvas import clamp

# A fast drag passes many levels. Only some of them are heard.
REST = .07


class Slide:
    """Follows the pointer along a track for as long as the button is held."""

    def __init__(self, track):
        self.first, self.last = track
        self.held = False
        self.heard = 0.0

    def part(self, event, pressed):
        """Where the knob is held, from 0 to 1, or None. pressed marks a click on the track."""
        if pressed:
            self.held = True
        elif event.get("event") != "drag":
            self.held = False
        if not self.held:
            return None
        return clamp((event.get("x", 0) + 1 - self.first) / (self.last - self.first))

    def tick(self, before, after, highest):
        """One soft step, felt on the trackpad while dragging."""
        now = time.monotonic()
        if self.held:
            slider_tick(after, 1, highest)
            if now - self.heard < REST:
                return
        self.heard = now
        game.sound("map_switch2" if after > before else "map_switch3")


def type_number(text, pressed, confirm, back):
    """Add one key to a number being typed.

    Returns the text, the finished number or None, and whether the key was used up.
    """
    if len(pressed) == 1 and pressed in "0123456789" and pressed not in (confirm, back):
        return (text + pressed).lstrip("0")[:3], None, True
    if not text:
        return "", None, False
    if pressed == "backspace":
        return text[:-1], None, True
    if pressed in ("enter", confirm):
        return "", int(text), True
    # Escape only drops the number. Any other key drops it and does its own work.
    return "", None, pressed in ("esc", back)


def level_target(wanted, current, best, usable, maximum, needed):
    """Turn a typed level into levels to add, with a warning when it is out of reach.

    best counts the affordable levels. needed is the player level that wanted asks for.
    """
    if wanted <= current:
        return None, f"This item is already level {current}."
    if wanted <= current + best:
        return wanted - current, ""
    if wanted > maximum:
        reason = f"Level {maximum} is the highest there is."
        if current + best == maximum:
            return best, reason
    elif wanted > usable:
        reason = f"Level {wanted} needs player level {needed}."
    else:
        reason = f"You cannot afford level {wanted} yet."
    return (best, f"{reason} Set to {current + best}, your best for now.") if best else (1, reason)
