"""The achievement popup that slides over the top of whatever is shown."""
import time

from Scripts.achievements import popups
from Scripts.Screens.canvas import GOLD, INK, WIDTH, Canvas, ease_in, ease_out, mix, span, text_width

HOLD, SLIDE, GAP = 3.6, .3, .35
WHITE, DARK, LIGHT = (255, 255, 255), (30, 25, 36), (62, 48, 50)
_shown, _later = None, 0.0


def wait(seconds):
    """Keep new popups back for a while, so they do not cover something special."""
    global _later

    _later = time.monotonic() + seconds


def active():
    """Whether a popup is on its way or on the screen."""
    return bool(popups or _shown)


def clear():
    global _shown

    popups.clear()
    _shown = None


def _words(batch):
    if len(batch) == 1:
        return batch[0].icon, batch[0].name, batch[0].text
    names = ", ".join(achievement.name for achievement in batch[:2])
    more = len(batch) - 2
    return "★", f"{len(batch)} achievements earned", names + (f" and {more} more" if more > 0 else "")


def over(canvas):
    """Return the canvas with the popup on it. The given canvas is never changed."""
    global _shown

    if not active():
        return canvas
    from Scripts import functions as game

    now = time.monotonic()
    if _shown is None and now < _later:
        return canvas
    if _shown is None:
        # Several at once share one popup, so nothing blocks the view for long.
        batch = [popups.popleft() for _ in range(len(popups))]
        _shown = batch, now + (GAP if game.animations_enabled() else 0), False
    batch, began, heard = _shown
    since = now - began
    if since < 0:
        return canvas
    if not heard:
        _shown = batch, began, True
        game.sound("scene_trophy", channel="sfx")
    if since > SLIDE + HOLD + SLIDE:
        _shown = None
        return canvas
    return popup_canvas(canvas, batch, since, game.animations_enabled())


def popup_canvas(canvas, batch, since, animated=True):
    """Draw a batch without consuming queued achievements or starting a sound."""
    place = 1.0 if not animated else ease_out(span(since, 0, SLIDE)) - ease_in(span(since, SLIDE + HOLD, SLIDE * 2 + HOLD))
    icon, name, text = _words(batch)
    size = max(text_width(name) + text_width(icon) + 1, text_width(text), 24) + 8
    left = (WIDTH - size) // 2 + 1
    top = round(-4 + 5 * place)
    result = Canvas(canvas)
    right = left + size - 1
    glint = left + (since * 60) % 220 if animated else -99
    for row in range(max(1, top), top + 5):
        for col in range(left, right + 1):
            result.put(row, col, " ", back=mix(DARK, LIGHT, (row - top) / 5))
    if top >= 1:
        result.box(top, left, top + 4, right, lambda row: GOLD, clear=False)
        for row in (top, top + 4):
            for col in range(left, right + 1):
                glyph, ink, back, bold = result.rows[row - 1][col - 1]
                near = max(0, 1 - abs(col - glint) / 5)
                if near:
                    result.rows[row - 1][col - 1] = glyph, mix(ink, WHITE, near), back, bold
        result.center_spans(top, left, right, [("┤ ", GOLD), ("Achievement" + ("s" if len(batch) > 1 else ""), WHITE, True), (" ├", GOLD)])
    for row, parts in ((top + 1, [(icon + " ", GOLD, True), (name, WHITE, True)]), (top + 2, [(text, INK)]),
                       (top + 3, [("Reward waits in the village", mix(GOLD, DARK, .25))])):
        if row >= 1:
            result.center_spans(row, left + 1, right - 1, parts)
    return result

