"""The end of the story: a village at dusk, a bench, and nothing to do."""
import time

from Scripts.Screens import village_scene
from Scripts.Screens.canvas import GOLD, INK, MUTED, WIDTH, Stage, caption, clamp, draw_title, mix, span
from Scripts.Screens.talk_scene import _pressed, _quiet

DARK = (12, 12, 17)
CARDS = (
    ("The smith", "sat down"),
    ("Snag", "never took furniture, and brought some back"),
    ("The gravekeeper", "kept the shovel"),
    ("Mossy", "is very sorry about the flowers"),
    ("The Warchief", "is looking forward to Tuesday"),
    ("The Black Knight", "is working on an ode. It has forty pages"),
    ("The dragon", "sleeps well, now that the window is closed"),
    ("The Elder", "is thinking about a second bench"),
    ("The surveyors", "wrote 'Ah' on the map"),
)
FIRST, EACH = 4.0, 3.2
THE_END = FIRST + EACH * len(CARDS) + 1


def _blend(first, second, part):
    """One picture turning into the other. Both have to use the same cells."""
    if part <= 0 or part >= 1:
        return first if part <= 0 else second
    for row, other in zip(first.rows, second.rows):
        for index, (cell, late) in enumerate(zip(row, other)):
            (top, low), (late_top, late_low) = _halves(cell), _halves(late)
            row[index] = "▀", mix(top, late_top, part), mix(low, late_low, part), False
    return first


def _halves(cell):
    """The upper and the lower pixel of a cell."""
    glyph, ink, back, _ = cell
    return (ink or DARK, back or DARK) if glyph == "▀" else (back or DARK, ink or DARK) if glyph == "▄" else (back or DARK, back or DARK)


def ending_canvas(t, clock, stops, name, ready=True):
    look = dict(hero=village_scene.SEAT, stops=stops, bench=True, sitting=True, labels=False)
    # The night comes slowly, while the names pass by.
    night = clamp((t - THE_END + 9) / 9)
    canvas = village_scene.village_canvas(clock, "dusk" if night < 1 else "night", **look)
    if 0 < night < 1:
        canvas = _blend(canvas, village_scene.village_canvas(clock, "night", **look), round(night * 40) / 40)
    since = t - FIRST
    if 0 <= since < EACH * len(CARDS):
        who, words = CARDS[int(since / EACH)]
        part = since % EACH
        glow = min(span(part, 0, .5), 1 - span(part, EACH - .5, EACH))
        _words(canvas, 4, who, GOLD, glow, True)
        _words(canvas, 5, words, INK, glow)
    if t >= THE_END:
        draw_title(canvas, 3, 3, "The End", GOLD, clock=clock, right=124)
        _words(canvas, 9, f"{name} sat down.", INK, span(t, THE_END + 1, THE_END + 2))
        if ready:
            _words(canvas, 35, "Press any key to stay a little longer", MUTED, span(t, THE_END + 3, THE_END + 4))
    if t < 1.2:
        canvas.fade(clamp(t / 1.2), DARK)
    return canvas


def _words(canvas, row, words, ink, glow, bold=False):
    if glow > 0:
        behind = canvas.rows[row - 1][WIDTH // 2][2] or DARK
        caption(canvas, row, [(words, mix(behind, ink, glow), bold)])


def ending():
    """Play the ending once. Any key moves on to its last picture, and from there to the village."""
    from Scripts.functions import animations_enabled, player, sound
    from Scripts.player_colors import color_stops

    animated, stage, stops = animations_enabled(), Stage(), color_stops(player)
    name = str(getattr(player, "name", "") or "Traveller")
    began, skipped = time.monotonic(), 0.0
    sound("scene_bench", channel="sfx")
    sound("scene_dusk", channel="ambient")
    try:
        while True:
            clock = time.monotonic() - began
            t = clock + skipped if animated else THE_END + 9
            stage.show(ending_canvas(t, clock if animated else 2.0, stops, name))
            pressed = _pressed(1 / 20 if animated else None)
            if pressed is None:
                continue
            if t >= THE_END + 1:
                break
            skipped += THE_END - t
            _quiet()
    finally:
        sound("STOP scene_dusk")
    stage.reset()
