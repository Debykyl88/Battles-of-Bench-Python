"""The save room: choose, create, rename or delete a save, then walk into the village."""
from datetime import datetime
import re
import time
from types import SimpleNamespace

from Scripts.console_input import key
from Scripts.Screens import launch_scene as scene
from Scripts.Screens.canvas import GOLD, GREEN, VIOLET, Stage, read_text
from Scripts.Settings.sound import choose_house_music


TITLE_THEME_COLORS = {
    "day": ((122, 195, 230), (75, 122, 169)),
    "dusk": ((221, 153, 205), (104, 64, 129)),
    "night": ((192, 129, 235), (79, 48, 105)),
}


STARTUP_TITLE_LINES = (
    f"\033[0;34m▄▄▄▄▄\033[0;37m   \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄\033[0;37m     \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m       \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m      \033[0;34m▄▄▄▄▄\033[0;37m   \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄▄\033[0m",
    f"\033[0;94;44m░\033[0;97m█\033[0;97;44m▀▀▄\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▀▀\033[0;97m█\033[0;97;44m▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▀▀\033[0;97m█\033[0;97;44m▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m█\033[0;94;44m░\033[0;37m    \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m      \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m      \033[0;94;44m░\033[0;97m█\033[0;97;44m▀▀▄\033[0;94;44m░\033[0;37m \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97m█\033[0;94;44m░░\033[0;97;44m█\033[0;94;44m░\033[0m",
    f"\033[0;94;44m▒\033[0;97;44m█▀▀▄\033[0;94m▄\033[0;37m \033[0;94;44m▒\033[0;97;44m█▄▄█\033[0;94;44m▒\033[0;37m   \033[0;94;44m▒\033[0;97m█\033[0;94;44m▒\033[0;37m     \033[0;94;44m▒\033[0;97m█\033[0;94;44m▒\033[0;37m   \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m    \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m  \033[0;94;44m▒\033[0;97;44m▀▀▀█\033[0;94;44m▒\033[0;37m      \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m░▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m \033[0;94;44m▒\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m       \033[0;94;44m▒\033[0;97;44m█▀▀▄\033[0;94m▄\033[0;37m \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m  \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m░▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m    \033[0;94;44m▒\033[0;97;44m█▀▀█\033[0;94;44m▒\033[0m",
    f"\033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m   \033[0;94;44m▓\033[0;97m█\033[0;94;44m▓\033[0;37m     \033[0;94;44m▓\033[0;97m█\033[0;94;44m▓\033[0;37m   \033[0;94;44m▓\033[0;97;44m█▄▄▄\033[0;94;44m▒\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m      \033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒\033[0;37m         \033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m \033[0;94;44m█\033[0;97m█\033[0;97;44m▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒▓\033[0;97;44m█\033[0;94;44m▓\033[0m",
    f"\033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀▀▀▀\033[0;37m   \033[0;94m▀▀▀\033[0;37m     \033[0;94m▀▀▀\033[0;37m   \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀\033[0;37m       \033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀\033[0;37m         \033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0m",
)


PROFILE_TITLE_LINES = (
    "\033[0;37m \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄\033[0;37m     \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄▄▄\033[0;37m       \033[0;34m▄▄▄▄▄\033[0;37m      \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m   \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄\033[0;37m     \033[0;34m▄▄▄▄▄\033[0m",
    "\033[0;94;44m░\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m█\033[0;94;44m░\033[0;37m    \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▀▀\033[0;97m█\033[0;97;44m▀▀\033[0;94;44m░\033[0;37m      \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m      \033[0;94;44m░\033[0;97m█\033[0;97;44m▀▀▄\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97m█\033[0;97;44m▀▀▄\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m \033[0;97;44m▀█▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m█\033[0;94;44m░\033[0;37m    \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0m",
    "\033[0;94;44m▒\033[0;97;44m▀▀▀█\033[0;94;44m▒\033[0;37m \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m  \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m    \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m  \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m      \033[0;94;44m▒\033[0;97m█\033[0;94;44m▒\033[0;37m        \033[0;94;44m▒\033[0;97;44m█▄▄█\033[0;94;44m▒\033[0;37m      \033[0;94;44m▒\033[0;97;44m█▀▀\033[0;94;44m░\033[0;34m▀\033[0;37m \033[0;94;44m▒\033[0;97;44m█▀▀▄\033[0;94m▄\033[0;37m \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m░▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m \033[0;94;44m▒\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m   \033[0;94;44m░\033[0;97;44m█\033[0;94;44m░\033[0;37m  \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m    \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m \033[0m",
    "\033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█▄▄▄\033[0;94;44m▒\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m█\033[0;97m█\033[0;97;44m▄▄▄\033[0;94;44m▓\033[0;37m   \033[0;94;44m▓\033[0;97m█\033[0;94;44m▓\033[0;37m        \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m      \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m    \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▓▓\033[0;97m█\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒\033[0;37m    \033[0;94;44m▒\033[0;97;44m▄█▄\033[0;94;44m▒\033[0;37m \033[0;94;44m▓\033[0;97;44m█▄▄▄\033[0;94;44m▒\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0m",
    "\033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m   \033[0;94m▀▀▀\033[0;37m        \033[0;94m▀▀▀▀▀▀\033[0;37m      \033[0;94m▀▀▀\033[0;37m    \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀\033[0;37m    \033[0;94m▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0m",
)


def profile_menu_period(now=None):
    try:
        hour = (datetime.now() if now is None else now).hour
    except (AttributeError, OSError, OverflowError, TypeError, ValueError):
        return "day"
    if isinstance(hour, bool) or not isinstance(hour, int) or not 0 <= hour < 24:
        return "day"
    if hour >= 18 or hour < 7:
        return "night"
    if hour < 8 or hour >= 17:
        return "dusk"
    return "day"


def profile_menu_theme():
    from Scripts import functions

    settings = getattr(functions, "setting", None)
    preference = getattr(settings, "profile_menu_theme", "Automatic")
    if isinstance(preference, str) and preference.lower() in TITLE_THEME_COLORS:
        return preference.lower()
    period = profile_menu_period()
    if period in TITLE_THEME_COLORS:
        return period
    else:
        return 'day'


def profile_title_colors(period=None):
    return TITLE_THEME_COLORS.get(period or profile_menu_theme(), TITLE_THEME_COLORS["day"])


def title_canvas(period=None, lines=STARTUP_TITLE_LINES, row=2):
    """The game's title art in the colors of the hour, centered."""
    from Scripts.functions import rgb, rgback, visible_len

    accent, background = profile_title_colors(period)
    codes = {0: "", 34: rgb(*accent), 94: rgb(*accent), 37: rgb(193, 193, 193), 97: rgb(242, 242, 242), 44: rgback(*background)}
    recolor = lambda match: "\033[0m" + "".join(codes.get(int(code or 0), "") for code in match[1].split(";"))
    left = (scene.WIDTH - max(visible_len(line) for line in lines)) // 2 + 1
    return read_text("".join(f"\033[{row + index};{left}H" + re.sub(r"\033\[([0-9;]*)m", recolor, line) + "\033[0m" for index, line in enumerate(lines)))


def describe_save(profile):
    """What a shelf and the plaque show about one save."""
    from Scripts.functions import format_number
    from Scripts.player_colors import color_stops

    shown = dict(name=profile["name"], occupied=profile["occupied"], error=profile["error"], stops=((150, 158, 172),), line="Start a new story", facts=())
    if profile["error"]:
        shown["line"] = "Cannot be opened"
        return shown
    if not profile["occupied"]:
        return shown
    count = lambda name: profile["stats"].get(name) if type(profile["stats"].get(name)) is int else 0
    level = max(1, count("level"))
    try:
        look = {"color_choice": 0, "custom_color": 0, "custom_gradient": (0, 0), **profile["stats"], "level": level}
        shown["stops"] = tuple(color_stops(SimpleNamespace(**look)))
    except (AttributeError, KeyError, TypeError, ValueError):
        # An old or edited save still gets a plain portrait.
        pass
    items, wins = profile["items"], count("battles_won")
    worn = [profile["equipment"].get(slot, "None") for slot in ("weapon", "body", "head")]
    worn = [name for name in worn if name and name != "None"]
    shown["line"] = f"Level {level}"
    shown["facts"] = (
        (("Level", str(level), shown["stops"][0]), ("Gold", format_number(count("money")), GOLD), ("Dust", format_number(count("dust")), VIOLET)),
        (("Items", str(items), None), ("Battles won", format_number(wins), GREEN)),
        (("Wears", worn[0], None),) if worn else (("Wears", "nothing yet", None),),
    )
    return shown


def _open_music(period, from_house, upcoming):
    """Start or prepare the room's sound. Returns the room's track."""
    from Scripts.functions import sound

    track = {"day": "day1", "dusk": "dusk1", "night": "night_1"}[period]
    aquatic = period != "night"
    if not from_house:
        sound("stop")
        sound(f"WARMUP {track if aquatic else upcoming}", wait=True)
    else:
        sound(f"PRECACHE_MUSIC {track if aquatic else upcoming}")
    if aquatic:
        # The village track is ready before the tank's own music starts.
        sound(f"PRECACHE_MUSIC {upcoming}")
        sound("STOP AMBIENT")
    else:
        # The night starts after the crossfade, which clears older ambience.
        sound(f"CROSSFADE {track} 0.8" if from_house else track, channel="sound" if from_house else "music")
        sound("ambience_1", channel="ambient")
    return track


def _activate(slot):
    """Make a save the current one."""
    from Scripts.functions import (
        _clear_object, armor, fragment, fragment_bracelet, fragment_necklace, fragment_ring, head, item, player,
        profiles, read_text as read_file, setting,
    )

    profiles.activate(slot)
    player.load()
    player.name = read_file("General/playername", default="Player")
    for equipped in (item, armor, head, fragment, fragment_bracelet, fragment_necklace, fragment_ring):
        _clear_object(equipped)
    setting.inventory_last_selections.clear()


def _edit_save(command, selected, saves):
    """Run New save, Rename or Delete. Returns (slot, selected) or None when cancelled."""
    from Scripts.functions import player, profiles, sound
    from Scripts.Screens.setup import player_name_prompt

    profile, slot = saves[selected], selected + 1
    if command == "new" and profile["occupied"]:
        slot = next((index + 1 for index, save in enumerate(saves) if not save["occupied"] and not save["error"]), None)
        if slot is None:
            raise ValueError("All five shelves are full!")
    if command != "new" and not profile["occupied"]:
        raise ValueError("No save here just yet.")
    if command == "delete" and slot == profiles.active:
        raise ValueError("Pick another save first.")
    name = player_name_prompt(
        title="Delete this save?" if command == "delete" else "What's your name?",
        initial=profile["name"] if command == "rename" else "",
        required_name=profile["name"] if command == "delete" else None, cancelable=True)
    if name is None:
        return None
    if command == "new":
        profiles.create(slot, name, player._persistent_fields)
        selected = slot - 1
    elif command == "rename":
        profiles.rename(slot, name)
        if slot == profiles.active:
            player.name = name
    else:
        profiles.delete(slot)
    sound("scene_gone" if command == "delete" else "scene_shelve", channel="sfx")
    return slot, selected


def launch_menu():
    from Scripts.audio_controls import apply_preset, reset_effects
    from Scripts.functions import animation_rate, animations_enabled, cls, game, player, profiles, setting, sound
    from Scripts.Screens.main_menu import mainmenu

    # The room keeps its light while it is open.
    period = profile_menu_theme()
    aquatic = period != "night"
    from_house = getattr(game, "house_to_profiles", False)
    game.house_to_profiles = False
    profiles.initialize()
    saves = profiles.previews()
    selected = profiles.active - 1
    upcoming = choose_house_music(getattr(setting, "music_selection", "Automatic"))
    from_setup, game.setup_to_profiles = getattr(game, "setup_to_profiles", False), False
    track = _open_music(period, from_house or from_setup, upcoming)

    current = saves[selected]
    if not from_house and setting.effective_setting("disable_startup_animation") and current["occupied"] and not current["error"]:
        _activate(selected + 1)
        game.house_music = upcoming
        if aquatic:
            sound("ambience_underwater", channel="ambient")
        game.circle_transition_to_mainmenu = True
        game.goto = mainmenu
        return

    cls()
    animate, rate = animations_enabled(), max(.1, animation_rate())
    title = title_canvas(period, PROFILE_TITLE_LINES if from_house else STARTUP_TITLE_LINES)
    stage, shelves = Stage(), [describe_save(save) for save in saves]
    aquarium = None
    if aquatic:
        from Scripts.Screens.aquarium import Aquarium
        aquarium = Aquarium(scene.TANK_WIDTH, scene.TANK_HEIGHT, theme=period)
    # The room opens on its own sound. Only a helper that never answers lets go.
    if sound("scene_wake", wait=True) is not None and animate:
        time.sleep(.06)
    opened = updated = time.monotonic()
    focused, hovered, pressed, pointer = "play", None, None, None
    message, pops, action, picture = "", [], None, None

    def draw():
        nonlocal picture, updated
        now = time.monotonic()
        view = None
        if aquarium is not None:
            if animate:
                aquarium.update(min(.5, (now - updated) * rate))
            aquarium.advance_treasures(now)
            water = (pointer[0] - scene.TANK_COL + 1, pointer[1] - scene.TANK_ROW + 1) if pointer else None
            view = aquarium.cells(water)
        updated = now
        pops[:] = [pop for pop in pops if now - pop[2] < .8]
        # The slow northern lights need fewer steps than the fish.
        clock = (int((now - opened) * (12 if aquarium is None else 24)) / (12 if aquarium is None else 24)) if animate else 1.0
        picture = scene.launch_canvas(
            period, clock, shelves, selected, view=view, title=title, focused=focused, hovered=hovered, pressed=pressed, message=message,
            t=(now - opened) * rate if animate else 9.0, pops=[(slot, kind, now - since) for slot, kind, since in pops], labels=("Enter", ""))
        stage.show(picture)

    def choose(target):
        nonlocal selected, message
        if not 0 <= target < len(saves):
            sound("scene_edge", channel="sfx")
            return
        if target != selected:
            sound(f"scene_shelf {1.12 - target * .06:.3f}", channel="sfx")
        selected, message = target, ""

    if aquarium is not None:
        apply_preset("underwater")
        aquarium.start_treasures(opened)
    try:
        if aquatic:
            draw()
            sound(f"CROSSFADE {track} 0.8" if from_house else f"{track} 0.8", channel="sound" if from_house else "music")
            # The water starts after the crossfade, which clears older ambience.
            sound("ambience_underwater", channel="ambient")
        while action is None:
            draw()
            quick = time.monotonic() - opened < scene.ENTER / rate or pops
            pressed_key = key(timeout=stage.pace(quick) if animate else None, mouse=setting.mouse_controls, hover=True, shortcuts=True)
            command = None
            if isinstance(pressed_key, dict):
                pointer = pressed_key.get("x", -1), pressed_key.get("y", -1)
                hovered = scene.launch_target(pressed_key)
                if pressed_key.get("button") == "left":
                    if pressed_key.get("event") in ("down", "double"):
                        pressed = hovered
                    elif pressed_key.get("event") == "up":
                        command, pressed = (hovered if pressed is not None and pressed == hovered else None), None
            elif isinstance(pressed_key, str) and pressed_key not in ("", "TIMEOUT"):
                pressed_key = pressed_key.lower()
                if from_house and pressed_key in (setting.back, "esc"):
                    command = "house"
                elif pressed_key in ("enter", "space", " ", "\r", "\n"):
                    command = focused
                elif pressed_key in ("up", "left", "down", "right"):
                    choose(selected + (-1 if pressed_key in ("up", "left") else 1))
                elif pressed_key in ("1", "2", "3", "4", "5"):
                    choose(int(pressed_key) - 1)
                elif pressed_key == "tab":
                    focused = "exit" if focused == "play" else "play"
                    sound("scene_hop", channel="sfx")
                else:
                    command = {"esc": "exit", "n": "new", "ctrl/n": "new", "cmd/n": "new", "r": "rename", "backspace": "delete"}.get(pressed_key)
            if command is None:
                continue
            if command.startswith("slot-"):
                choose(int(command[5:]) - 1)
                continue
            try:
                if command in ("house", "exit"):
                    action = command
                elif command == "play":
                    if saves[selected]["error"]:
                        raise ValueError("Save unreadable.")
                    if not saves[selected]["occupied"]:
                        profiles.create(selected + 1, f"Profile {selected + 1}", player._persistent_fields)
                    _activate(selected + 1)
                    action = "play"
                else:
                    message = ""
                    result = _edit_save(command, selected, saves)
                    if result is not None:
                        slot, selected = result
                        saves = profiles.previews()
                        shelves = [describe_save(save) for save in saves]
                        if animate:
                            pops.append((slot, command, time.monotonic()))
                    cls()
                    stage.reset()
                    pointer = hovered = pressed = None
                    updated = time.monotonic()
            except (OSError, ValueError, KeyError) as error:
                message = str(error)
                sound("scene_refuse", channel="sfx")
                stage.reset()
    finally:
        if aquarium is not None:
            reset_effects(name="underwater")
        print("\033[0m", end="", flush=True)

    if action == "house":
        from Scripts.Screens.house import house
        game.profiles_to_house = True
        sound(f"CROSSFADE {getattr(game, 'house_music', 'night_3')} 0.8")
        game.goto = house
        return
    if action == "exit":
        sound("stop")
        cls()
        raise SystemExit(0)
    # The village opens out of this room.
    game.house_music = upcoming
    game.village_curtain = picture
    game.circle_transition_to_mainmenu = True
    game.goto = mainmenu
