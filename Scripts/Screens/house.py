"""The player's house: a room whose furniture leads to every other menu."""
import random
import time

from Scripts.console_input import key
from Scripts.Screens import home_scene as scene
from Scripts.Screens.rooms import explore

STORIES = {
    "door": ("Out into the village.", "Fresh air and bad ideas.", "The road is right outside."),
    "character": ("Check what you're wearing!", "Crunch numbers, see stats!", "View everything there's to know!", "Check your stats and gear up."),
    "inventory": ("Check what you've got!", "See what gear you have!", "Everything you've collected so far."),
    "settings": ("Adjust your preferences!", "Change your controls and audio.", "A few screws to turn."),
    "experience": ("Trade your extra XP for gold.", "Turn your excess XP into coins.", "Revolutionary tech for extra money!"),
    "guide": ("See what every level brings.", "A hundred steps, one at a time.", "What is waiting further up?"),
    "asleep": ("Battles give XP. It turns into gold here once you reach level {top}.", "The press wakes up at level {top}. Win battles to get there."),
    "aquarium": ("See who followed you home from the pond.", "Quiet neighbours. Very wet.", "Somebody in there is looking at you."),
    "profiles": ("Choose a save or start a new adventure.", "Bored of your save? Switch it up!"),
}


def clock_text(now, blink=True):
    """The time on the chimney, in the player's own format."""
    from Scripts.functions import clock_uses_12_hours

    local = time.localtime(now)
    colon = ":" if not blink or now % 1 < .6 else " "
    if clock_uses_12_hours():
        return f"{local.tm_hour % 12 or 12:02d}{colon}{local.tm_min:02d} {'AM' if local.tm_hour < 12 else 'PM'}"
    return f"{local.tm_hour:02d}{colon}{local.tm_min:02d}"


def house():
    from Scripts import functions
    from Scripts import fishing
    from Scripts.Screens.fish_tank import fish_tank
    from Scripts.Screens.character_screen import character, character_exp_progress
    from Scripts.Screens.inventory_screen import inventory
    from Scripts.Screens.launch_menu import launch_menu, profile_menu_theme
    from Scripts.Screens.level_guide import level_guide
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.Settings.key_labels import settings_key_label
    from Scripts.Settings.screen import settings
    from Scripts.functions import (
        CHARACTER_MAX_LEVEL, animations_enabled, bind, convert_excess_xp, format_number, game, player, read_terminal_input, setting, sound,
    )
    from Scripts.player_colors import color_stops

    screens = {"character": character, "inventory": inventory, "settings": settings, "profiles": launch_menu, "guide": level_guide, "aquarium": fish_tank, "door": mainmenu, "back": mainmenu}
    came_from, game.profiles_to_house = getattr(game, "profiles_to_house", False), False
    player.load()
    period, stops = profile_menu_theme(), color_stops(player)
    finished = player.level >= CHARACTER_MAX_LEVEL
    stories = {name: random.choice(lines).format(top=CHARACTER_MAX_LEVEL) for name, lines in STORIES.items()}
    if not finished:
        stories["experience"] = stories["asleep"]
    profiles = getattr(functions, "profiles", None)
    try:
        saves = tuple(bool(save["occupied"]) for save in profiles.previews())
    except (AttributeError, OSError, ValueError):
        saves = (True,)
    first = {"character": "character", "inventory": "inventory", "settings": "settings", "launch_menu": "profiles", "level_guide": "guide", "aquarium": "aquarium"}.get(getattr(game, "house_place", ""), "character")
    if came_from:
        first = "profiles"
    back = settings_key_label(bind.back)
    swimmers = sorted(fishing.tank(player), key=lambda fish: (fish is not fishing.star(player), -fish.rank))
    look = dict(stops=stops, fish=tuple(dict.fromkeys(swimmers)), labels={}, keys={"door": back}, back="Esc" if bind.back == "esc" else f"{back}/Esc",
                saves=saves, active=max(0, getattr(profiles, "active", 1) - 1), pressed=9.0)
    pressed_at = -99.0

    def draw(state, clock):
        now = time.time()
        progress = character_exp_progress(player.level, player.xp, player.xpneeded, 40)
        look.update(
            chosen=state["chosen"], hero=state["walk"].place, left=state["walk"].left, walking=state["walk"].walking, story=stories[state["chosen"]],
            pressed=time.monotonic() - pressed_at, excess=min(1, player.xp / 3000) if finished else player.xp / max(1, player.xpneeded),
            facts=(("✧", "Level", f"{player.level}/{CHARACTER_MAX_LEVEL}", stops[0]), ("◈", "Gold", format_number(getattr(player, "money", 0)), (255, 207, 112)),
                   ("✦", "Magic dust", format_number(getattr(player, "dust", 0)), (192, 226, 248))),
            progress=None if progress is None else (progress[1] / 40, f"{format_number(player.xp)}/{format_number(player.xpneeded)} XP to level {player.level + 1}"))
        # Without motion the clock still has to follow the minute.
        state["wait"] = max(.05, 60 - now % 60)
        return scene.home_canvas(look, clock, period, clock_text(now, animations_enabled()))

    def press():
        """Turn stored experience into gold."""
        nonlocal pressed_at
        if not finished:
            sound("scene_refuse", channel="sfx")
            return
        try:
            experience, gold = convert_excess_xp()
        except (OSError, ValueError):
            stories["experience"] = "Could not save conversion. Please try again."
            sound("scene_refuse", channel="sfx")
            return
        if not experience:
            stories["experience"] = "No XP to convert yet."
            sound("scene_refuse", channel="sfx")
            return
        stories["experience"] = f"{format_number(experience)} XP → {format_number(gold)} gold."
        pressed_at = time.monotonic()
        sound("scene_press", channel="sfx")

    def arrive(name):
        if name != "experience":
            return False
        press()
        return True

    sound("scene_hearth", channel="ambient")
    try:
        name = explore(key, draw, scene.SPOTS, lambda event: scene.home_target(event, look["labels"]), start=first,
                       extra=("x",) if getattr(setting, "debug_shortcuts", False) else (), arrive=arrive)
    finally:
        sound("STOP scene_hearth")
    if name == "x":
        player.xp += read_terminal_input(34, 6, prompt="Enter XP to earn: ", expect="int")
        player.save()
        game.goto = house
        return
    game.house_place = name
    if name == "profiles":
        game.house_to_profiles = True
    cue = {"character": "scene_mirror", "inventory": "scene_chest", "settings": "scene_gears", "profiles": "scene_book", "guide": "scene_page", "aquarium": "scene_nibble"}.get(name, "scene_door")
    sound(cue, channel="sfx")
    game.goto = screens[name]
