"""The defeat screen: the victory screen's cold twin, with the hero fallen under a cold moon."""
from dataclasses import dataclass
import math

from Scripts.Screens import duel_art as art
from Scripts.Screens.battle_motion import burst
from Scripts.Screens.canvas import (
    GOLD, GREEN, HEIGHT, INK, MINT, ROSE, WIDTH, Canvas, Pixels, ease_both, mix, span,
)
from Scripts.Screens.victory_scene import (
    CARD_ROW, GOLD_CARD, GROUND, SKY, WHITE, XP_CARD, Timing, _amount, _card, _coin, _draw_heading,
    _flying, _leader, _level_bar, _level_track, _panel, _part, _prompt, _sky, _star, advance,
)

MOONLIGHT = (96, 118, 190)
SHARD, DUST = (214, 178, 104), (74, 74, 92)
# The middle star breaks at stars[0]. bonus is unused here.
TIMING = Timing((.2, .8), (.7, 1.2), (.95,), (1.3, 2.3), (0, 0), (2.5, 3.2), 3.7)
STILL = Timing((0, 0), (0, 0), (0,), (0, 0), (0, 0), (0, 0), 0, 0)


@dataclass(frozen=True)
class Defeat:
    """What one loss earned and cost. The screen only displays these numbers."""
    foe: str
    foe_hp: int
    foe_max: int
    xp: int
    gold: int
    lost_gold: int
    lost_gear: int
    balance: int
    start: tuple
    journey: str = "your journey to level"
    place: str = ""  # the leader of a group, whose land is shown


def earned_xp(defeat, timing, t):
    return round(defeat.xp * ease_both(_part(t, timing.count)))


def _broken_star(pixels, since, clock):
    """The middle star flickers, cracks, and falls apart into dull shards."""
    x, y, size = SKY[0][0]
    if since < 0:
        _star(pixels, x, y, size, lit=.5 + .2 * math.sin(clock * 23), alpha=.9)
        return
    flash = 1 - span(since, 0, .3)
    _star(pixels, x, y, size, lit=.35 * flash, flash=flash * .7, alpha=.75)
    for dx, dy in ((0, -5), (1, -4), (0, -3), (-1, -2), (0, -1), (1, 0), (2, 1), (1, 2), (0, 3)):
        pixels.dot(x + dx, y + dy, (12, 13, 22))
    burst(pixels, x, y, span(since, 0, 1.3), count=26, color=SHARD, end=DUST, speed=15, gravity=62, seed=8)


def _hero(pixels, stops, foe, clock, looming):
    if looming > 0:
        art_width = art.foe(foe)[1]
        art.draw_portrait(pixels, foe, 63 - art_width // 2, GROUND, clock=clock * .6, alpha=.9 * looming, light=.4)
    pixels.rect(47, GROUND, 34, 1, (14, 14, 22), .6)
    # The sword stands where it fell.
    art.draw_weapon(pixels, 77, GROUND - 12, 262, length=11)
    art.draw_hero(pixels, 54, GROUND, stops, "fallen", gray=.45)


def defeat_canvas(defeat, stops_at, cap, t, clock, timing=STILL, *, leveled=None, number=str):
    """Draw the screen t seconds in. leveled is the seconds since a level-up."""
    lively = timing.lively
    earned = earned_xp(defeat, timing, t)
    state, _ = advance(defeat.start, earned, cap)
    stops = stops_at(state[0])
    tint = mix(stops[0], WHITE, .12)
    night = 1.0 if not lively else ease_both(span(t, 0, .7))
    place = next((name for name in (defeat.place, defeat.foe) if name in art.FOES), "Goblin")

    pixels = Pixels(WIDTH, HEIGHT * 2, source=_sky(place, round(night * 10), MOONLIGHT, .42, .2))
    for group in SKY[1:]:
        for x, y, size in group:
            _star(pixels, x, y, size, lit=0, alpha=.75 * night)
    _broken_star(pixels, t - timing.stars[0] if lively else 9, clock)
    _hero(pixels, stops, place, clock, night)

    appear = _part(t, timing.cards) if lively else 1.0
    paid = _part(t, timing.gold) if lively else 1.0
    glow = 0 if leveled is None or not lively else 1 - span(leveled, 0, .9)
    shine = math.sin(math.pi * paid) * .45 if 0 < paid < 1 else 0
    moved = ease_both(paid)
    cost = defeat.lost_gold or defeat.lost_gear
    if cost:
        title, ink = "Left behind" if defeat.lost_gold else "Gear left behind", ROSE
        amount = _amount(round(cost * moved), cost, 40, number, "-")
        if lively and defeat.lost_gold:
            # Coins drop out of the card and are gone.
            _flying(pixels, timing.gold, t, (90, 44), (73, 60), 14, _coin)
    elif defeat.gold:
        title, ink = "Gold", GOLD
        amount = _amount(round(defeat.gold * moved), defeat.gold, 40, number)
    else:
        title, ink = "Nothing lost", GOLD
        amount = _amount(defeat.balance, defeat.balance, 40, number, "")
    looks = ((XP_CARD, _amount(earned, defeat.xp, 40, number), "XP earned", tint, glow * .5), (GOLD_CARD, amount, title, ink, shine))
    top = CARD_ROW
    if appear > 0:
        for limits, text, _, color, flash in looks:
            top = _panel(pixels, limits, text, color, appear, flash)
        _level_track(pixels, appear)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    _draw_heading(canvas, "Defeat", t, timing, clock, ROSE)
    if appear > 0:
        for limits, text, name, color, flash in looks:
            _card(canvas, limits, top, name, color, text, appear, flash)
        counted = 1 if not lively else span(t, timing.count[0], timing.count[0] + .3)
        dealt = max(0, defeat.foe_max - defeat.foe_hp)
        left = math.ceil(100 * defeat.foe_hp / max(1, defeat.foe_max))
        _leader(canvas, top + 8, XP_CARD, "⚔", "Damage you dealt", [(number(dealt), INK, True)], tint, counted)
        _leader(canvas, top + 9, XP_CARD, "♥", f"{defeat.foe} survived", [(f"{left}% health", INK, True)], ROSE, counted)
        shown = 1 if not lively else span(t, timing.gold[0], timing.gold[0] + .3)
        if cost:
            if defeat.lost_gold:
                _leader(canvas, top + 8, GOLD_CARD, "◈", "Carried gold", [(f"-{number(defeat.lost_gold)}", ROSE, True)], ROSE, shown)
            if defeat.lost_gear:
                _leader(canvas, top + 9, GOLD_CARD, "◇", "Unbanked gear", [(f"{defeat.lost_gear} lost", ROSE, True)], ROSE, shown)
        else:
            _leader(canvas, top + 8, GOLD_CARD, "♥", "Your gold and gear", [("safe", MINT, True)], MINT, shown)
        if defeat.gold:
            _leader(canvas, top + (7 if defeat.lost_gear else 9), GOLD_CARD, "✦", "XP turned into gold",
                    [(f"+{number(defeat.gold)}", INK, True)], tint, shown)
        _leader(canvas, top + 10, GOLD_CARD, "→", "You still have" if cost or not defeat.gold else "You now have",
                [(number(defeat.balance + round(defeat.gold * moved)), GOLD, True)], GREEN, appear)
        _level_bar(canvas, defeat.start, state, cap, stops_at, defeat.journey, number, appear, glow, glow)
    _prompt(canvas, 1.0 if not lively else span(t, timing.end - .4, timing.end), clock)
    return canvas
