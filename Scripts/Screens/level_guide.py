"""What every level brings, worked out from the same rules the game uses."""
import time

from Scripts.console_input import key
from Scripts.Screens import guide_scene as scene
from Scripts.Screens.canvas import Stage

LIMITS = (("⚔", "Weapon", "Weapons"), ("◇", "Armour", "Bodywear"), ("✦", "Fragment", "Fragments"))


def unlocks(level):
    """What is new at a level, as (icon, text)."""
    from Scripts.Classes.roster import points_earned
    from Scripts.functions import CHARACTER_MAX_LEVEL, max_item_level_for_player
    from Scripts.player_colors import GRADIENT_LEVEL, PALETTE

    new = [("●", f"{name} player color") for step, name, _ in PALETTE if step == level]
    if level > 1:
        for icon, label, category in LIMITS:
            limit = max_item_level_for_player(category, level)
            if limit > max_item_level_for_player(category, level - 1):
                new.append((icon, f"{label} level limit {limit}"))
        points = points_earned(level) - points_earned(level - 1)
        if points:
            new.append(("★", f"{points} skill point{'' if points == 1 else 's'}"))
    if level == GRADIENT_LEVEL:
        new.append(("◐", "Gradients and your own colors"))
    if level == CHARACTER_MAX_LEVEL:
        new.append(("◈", "The gold press at home"))
    return new


def totals(level):
    from Scripts.Classes.roster import points_earned
    from Scripts.encounters import base_health
    from Scripts.functions import format_number, max_item_level_for_player

    def at(place):
        return [format_number(round(base_health(place)))] + [str(max_item_level_for_player(category, place)) for *_, category in LIMITS] + [str(points_earned(place))]

    names = [("♥", "Health")] + [(icon, f"{label} limit") for icon, label, _ in LIMITS] + [("★", "Skill points")]
    now, before = at(level), at(max(1, level - 1))
    return [(icon, label, value, old if level > 1 else value) for (icon, label), value, old in zip(names, now, before)]


def level_guide():
    from Scripts.functions import CHARACTER_MAX_LEVEL, animations_enabled, bind, game, player, setting, sound
    from Scripts.player_colors import color_stops
    from Scripts.Screens.house import house
    from Scripts.Settings.key_labels import settings_key_label

    player.load()
    animated, stage, opened = animations_enabled(), Stage(), time.monotonic()
    chosen, back = min(CHARACTER_MAX_LEVEL, player.level + (player.level < CHARACTER_MAX_LEVEL)), settings_key_label(bind.back)
    stops, known = color_stops(player), {}

    def pick(level):
        nonlocal chosen
        level = max(1, min(CHARACTER_MAX_LEVEL, level))
        if level != chosen:
            sound(f"scene_tick {.85 + .4 * level / CHARACTER_MAX_LEVEL:.3f}", channel="sound")
            chosen = level
            stage.hurry()

    while True:
        if stage.due():
            if chosen not in known:
                known[chosen] = unlocks(chosen), totals(chosen)
            new, sums = known[chosen]
            stage.show(scene.guide_canvas(chosen, player.level, time.monotonic() - opened if animated else 0.0, stops, new=new, totals=sums,
                                          story="A little more health, and one step closer.", back="Esc" if bind.back == "esc" else f"{back}/Esc"))
        event = key(timeout=stage.pace() if animated else None, mouse=getattr(setting, "mouse_controls", False), hover=False)
        if isinstance(event, dict):
            if event.get("event") == "wheel" and event.get("delta"):
                pick(chosen + (1 if event["delta"] > 0 else -1))
                continue
            target = scene.guide_target(event)
            if event.get("event") not in ("down", "drag") or event.get("event") == "down" and event.get("button") != "left" or target is None:
                continue
            if target != "back":
                pick(target)
                continue
            event = "esc"
        if not isinstance(event, str):
            continue
        event = event.lower()
        if event in ("left", "right"):
            pick(chosen + (1 if event == "right" else -1))
        elif event in ("up", "down"):
            # Every fifth level brings a color, so those are the milestones.
            pick(chosen // 5 * 5 + 5 if event == "up" else (chosen - 1) // 5 * 5)
        elif event in ("esc", bind.back.lower()):
            game.house_place = "level_guide"
            sound("scene_shelf", channel="sfx")
            game.goto = house
            return
        elif event == "enter":
            pick(player.level)
