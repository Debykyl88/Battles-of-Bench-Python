"""One read-only scene in the village's animation gallery."""
from collections.abc import Callable
from dataclasses import dataclass

from Scripts.Screens.canvas import Canvas


@dataclass(frozen=True)
class Clip:
    title: str
    seconds: float
    # Frames and sound cues use elapsed scene seconds, independent of playback speed.
    draw: Callable[[float], Canvas]
    cues: tuple[tuple[float, str], ...] = ()
    still: float = .7  # Fraction to show with Reduce motion.
