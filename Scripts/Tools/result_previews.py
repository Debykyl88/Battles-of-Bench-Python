"""Read-only victories, defeats, level-ups and trophies with made-up numbers."""
from Scripts.achievements import ACHIEVEMENTS
from Scripts.functions import CHARACTER_MAX_LEVEL, format_number
from Scripts.player_colors import PALETTE
from Scripts.Screens import award_popup, defeat_scene, levelup_scene, trophy_scene, victory_scene
from Scripts.Screens.progression import level_gains
from Scripts.Screens.village_scene import village_canvas
from Scripts.Tools.preview import Clip

TICK = .085  # seconds between two counting sounds, as after a real battle


def _stops(level):
    """The palette color of a level, so a new one repaints the hero."""
    return (next(color for need, _, color in reversed(PALETTE) if need <= level),)


def _counted(scene, result, timing, total, low, rise, loud=True):
    """Sounds of the counting XP, and when the level went up."""
    cues, level, leveled, last, ticked = [], result.start[0], None, 0, -1.0
    for step in range(round(timing.end * 60) + 1):
        t = step / 60
        earned = scene.earned_xp(result, timing, t)
        now = victory_scene.advance(result.start, earned, CHARACTER_MAX_LEVEL)[0][0]
        if now > level and t >= timing.cards[1]:
            level, leveled = now, t
            cues.append((t, "duel_level"))
        elif loud and earned != last and t - ticked >= TICK and t < timing.count[1]:
            cues.append((t, f"duel_count {low + rise * earned / max(1, total):.3f}"))
            ticked = t
        last = earned
    return cues, leveled


def _since(t, moment):
    return None if moment is None or t < moment else t - moment


def _victory(title, tier, mode, foe, start=(24, 300, 1000)):
    timing = victory_scene.TIMINGS[mode]
    won = victory_scene.Victory("You win!", tier, foe, 420, 60 * tier, 150 if tier > 1 else 0, 640, 0, 12500, start,
                                bonus_name="Excellent fight" if tier == 3 else "Great fight")
    cues, leveled = _counted(victory_scene, won, timing, won.xp, 1, .5)
    cues += [(0, f"duel_win_{tier}"), *((timing.stars[i] + .24, f"duel_star_{i + 1}") for i in range(tier))]
    if won.bonus_xp:
        cues.append((timing.bonus[0], "duel_bonus"))
    if mode == 3:
        cues += [(timing.gold[0], "duel_coins"), *((timing.gold[0] + .4 + i * .5, "duel_firework") for i in range(4))]
    return Clip(title, timing.end + 1.5, lambda t: victory_scene.victory_canvas(
        won, _stops, CHARACTER_MAX_LEVEL, t, t, timing, leveled=_since(t, leveled), number=format_number), tuple(sorted(cues)), still=1)


def _defeat():
    timing = defeat_scene.TIMING
    lost = defeat_scene.Defeat("Orc Warchief", 310, 1400, 180, 0, 750, 0, 12500, (24, 300, 1000))
    cues, leveled = _counted(defeat_scene, lost, timing, lost.xp, .75, .2)
    cues += [(0, "duel_lose"), (timing.stars[0], "duel_star_break"), (timing.gold[0], "duel_loss")]
    return Clip("Defeat: the star breaks", timing.end + 1.5, lambda t: defeat_scene.defeat_canvas(
        lost, _stops, CHARACTER_MAX_LEVEL, t, t, timing, leveled=_since(t, leveled), number=format_number), tuple(sorted(cues)), still=1)


def level_up(before, after):
    rise = levelup_scene.Rise(before, after, level_gains(before, after))
    title = f"Level {before} → {after}" + (f": {rise.color[1]}" if rise.color else "")
    return Clip(title, levelup_scene.END + 1.5, lambda t: levelup_scene.levelup_canvas(
        rise, _stops, t, t, levelup_scene.TIMING, number=format_number), ((0, "scene_color" if rise.color else "scene_level"),), still=1)


def _popup(title, batch):
    background = village_canvas(2, "dusk", labels=False)
    return Clip(title, award_popup.SLIDE * 2 + award_popup.HOLD, lambda t: award_popup.popup_canvas(background, batch, t),
                ((0, "scene_trophy"),), still=.5)


def _reward(title, paid):
    amounts = tuple(sum(getattr(entry, name) for entry in paid) for name in ("gold", "dust", "potions"))
    return Clip(title, trophy_scene.END + 1.5, lambda t: trophy_scene.reward_canvas(
        paid, amounts, t, t, number=format_number, stops=_stops(25)), ((trophy_scene.LAND, "scene_trophy"), (trophy_scene.COUNT, "duel_coins")), still=1)


def groups():
    # The test menu offers its custom level-up on this first group.
    yield "Results & level-ups", (
        _victory("Victory: one star", 1, 2, "Goblin"),
        _victory("Victory: two stars", 2, 2, "Orc"),
        _victory("Victory: three stars, level up", 3, 2, "Troll", (24, 700, 1000)),
        _victory("Victory: extreme, with fireworks", 3, 3, "Dragon", (24, 700, 1000)),
        _defeat(),
        level_up(22, 23),
        level_up(24, 25),
        level_up(49, 55),
    )
    yield "Achievements", (
        _popup("Popup: one achievement", ACHIEVEMENTS[:1]),
        _popup("Popup: several at once", ACHIEVEMENTS[:4]),
        _reward("Trophy: one reward", ACHIEVEMENTS[:1]),
        _reward("Trophies: seven rewards", ACHIEVEMENTS[:7]),
    )
