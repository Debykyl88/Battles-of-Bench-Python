from Scripts.console_input import key
from Scripts.Settings.sound import choose_house_music
from datetime import datetime
import math
import random
import re
import shutil
from Scripts.console_input import terminal_background
import time
import unicodedata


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


def launch_menu():
    from Scripts.Screens.main_menu import mainmenu, village_art
    from Scripts.Screens.setup import player_name_prompt, startup
    from Scripts.functions import (
        _clear_object, animation_rate, animations_enabled, armor, bold, cls, fragment,
        fragment_bracelet, fragment_necklace, fragment_ring, game, head, italic, item, player,
        profiles, read_text, reset, rgb, rgback, setting, sound, visible_len, xb, xc, xf, xlorange,
        xlred,
    )


    # keep the same theme while this menu is open.
    period = profile_menu_theme()
    # prepare the selected theme.
    aquarium = None
    if period == "night":  # 18:00–07:00
        pass
    elif period in ("day", "dusk"):
        from Scripts.Screens.aquarium import Aquarium

    from_house = getattr(game, "house_to_profiles", False)
    game.house_to_profiles = False
    wipe_from_house = from_house and animations_enabled() and setting.effective_setting("menu_transitions")
    if not wipe_from_house:
        cls()
    profiles.initialize()
    profile_list = profiles.previews()
    selected_profile = profiles.active - 1
    if not from_house:
        sound("stop")
    upcoming_music = choose_house_music(getattr(setting, "music_selection", "Automatic"))
    menu_music = {"day": "day1", "dusk": "dusk1", "night": "night_1"}[period]
    if period in ('day', 'dusk'):
        warmup_music = menu_music
    else:
        warmup_music = upcoming_music
    if from_house:

        sound(f"PRECACHE_MUSIC {warmup_music}")
    else:
        sound(f"WARMUP {warmup_music}", wait=True)
    if period in ("day", "dusk"):
        # keep the destination music ready while the aquarium track plays.
        sound(f"PRECACHE_MUSIC {upcoming_music}")
    if period in ("day", "dusk"):
        sound("STOP AMBIENT")
    else:
        sound("ambience_1", channel="ambient")
    if period == "night":
        if from_house:
            sound(f"CROSSFADE {menu_music} 0.8")
        else:
            sound(menu_music)

    active_profile = profile_list[selected_profile]
    if (not from_house and setting.effective_setting("disable_startup_animation")
            and active_profile["occupied"] and not active_profile["error"]):
        profiles.activate(selected_profile + 1)
        player.load()
        player.name = read_text("General/playername", default="Player")
        for equipped in (item, armor, head, fragment, fragment_bracelet,
                         fragment_necklace, fragment_ring):
            _clear_object(equipped)
        setting.inventory_last_selections.clear()
        game.house_music = upcoming_music
        if period in ("day", "dusk"):
            sound("ambience_underwater", channel="ambient")
        game.circle_transition_to_mainmenu = True
        game.goto = mainmenu
        return

    terminal = shutil.get_terminal_size(fallback=(126, 36))
    columns = terminal.columns
    animate = animations_enabled()
    rate = max(0.1, animation_rate())
    title_row = max(1, min(2, terminal.lines - 34))
    title_lines = STARTUP_TITLE_LINES
    if from_house:
        title_lines = PROFILE_TITLE_LINES


    title_accent, title_background = profile_title_colors(period)
    title_sgr = {0: "", 34: rgb(*title_accent), 94: rgb(*title_accent),
                 37: rgb(193, 193, 193), 97: rgb(242, 242, 242), 44: rgback(*title_background)}
    title_lines = tuple(re.sub(r"\x1b\[([0-9;]*)m",
                        lambda match: "\033[0m" + "".join(title_sgr.get(int(code or 0), "")
                                                       for code in match.group(1).split(";")), line)
                        for line in title_lines)
    title_width = max(visible_len(line) for line in title_lines)
    title_padding = " " * max(0, (columns - title_width) // 2)
    for row, line in enumerate(title_lines, title_row):
        if not animate:
            print(f"\033[{row};1H" + title_padding + line, end="")
    frame_row = title_row + len(title_lines) + 1
    aurora_art = r'''

  ` : | | | |:  ||  :     `  :  |  |+|: | : : :|   .        `              .
      ` : | :|  ||  |:  :    `  |  | :| : | : |:   |  .                    :
         .' ':  ||  |:  |  '       ` || | : | |: : |   .  `           .   :.
                `'  ||  |  ' |   *    ` : | | :| |*|  :   :               :|
        *    *       `  |  : :  |  .      ` ' :| | :| . : :         *   :.||
             .`            | |  |  : .:|       ` | || | : |: |          | ||
      '          .         + `  |  :  .: .         '| | : :| :    .   |:| ||
         .                 .    ` *|  || :       `    | | :| | :      |:| |
 .                .          .        || |.: *          | || : :     :|||
        .            .   . *    .   .  ` |||.  +        + '| |||  .  ||`
     .             *              .     +:`|!             . ||||  :.||`
 +                      .                ..!|*          . | :`||+ |||`
     .                         +      : |||`        .| :| | | |.| ||`     .
       *     +   '               +  :|| |`     :.+. || || | |:`|| `
                            .      .||` .    ..|| | |: '` `| | |`  +
  .       +++                      ||        !|!: `       :| |
              +         .      .    | .      `|||.:      .||    .      .    `
          '                           `|.   .  `:|||   + ||'     `
  __    +      *                         `'       `'|.    `:
"'  `---"""----....____,..^---`^``----.,.___          `.    `.  .    ____,.,-
    ___,--'""`---"'   ^  ^ ^        ^       """'---,..___ __,..---""'
--"'                           ^                         ``--..,__ D. Rice

'''
    lines = aurora_art.strip("\n").splitlines()
    if period in ("day", "dusk"):
        # preserve the night frame dimensions and every control position.
        width = max(len(line) for line in lines)
        aquarium = Aquarium(width + 2, len(lines), theme=period)
        new_lines = []
        for listed__ in lines:
            new_lines.append(' ' * width)
        lines = new_lines
    ground_start = len(lines) - 3
    new_aurora = set()
    for (listed_row, listed_line) in enumerate(lines[:ground_start]):
        for (listed_col, listed_char) in enumerate(listed_line):
            if listed_char in '|:!':
                new_aurora.add((listed_row, listed_col))
    aurora = new_aurora

    pending = list(aurora)

    while pending:
        row, col = pending.pop()
        for next_row in range(max(0, row - 1), min(ground_start, row + 2)):
            for next_col in range(max(0, col - 1), min(len(lines[next_row]), col + 2)):
                point = (next_row, next_col)
                if point not in aurora and lines[next_row][next_col] in ".`'":
                    aurora.add(point)
                    pending.append(point)

    palette = ((170, 119, 235), (94, 191, 233), (69, 224, 177), (154, 242, 164))
    if aquarium is not None:
        palette = aquarium.palette
    star_colors = ((210, 235, 255), (224, 244, 255), (193, 225, 252), (235, 249, 255))
    art_width = max(len(line) for line in lines)
    frame_width = art_width + 4
    frame_padding = " " * max(0, len(title_padding) - 1)

    curtain_colors = {}
    for row in range(ground_start):
        for col in range(art_width):
            height = row / max(1, ground_start - 1)
            blend = max(0.0, min(1.0, height * 0.85 + 0.16 * math.sin(col * 0.13 + row * 0.14)))
            position = blend * (len(palette) - 1)
            index = min(int(position), len(palette) - 2)
            fraction = position - index
            curtain_colors[row, col] = tuple(round(a + (b - a) * fraction)
                                             for a, b in zip(palette[index], palette[index + 1]))
    top_frame = "".join(rgb(*curtain_colors[0, max(0, min(art_width - 1, col - 2))]) + "▄"
                        for col in range(frame_width))
    bottom_frame = "".join(rgb(*curtain_colors[ground_start - 1, max(0, min(art_width - 1, col - 2))]) + "▀"
                           for col in range(frame_width))
    rendered = [frame_padding + top_frame + "\033[0m"]
    stars = []
    for row, line in enumerate(lines):
        colored = ["\033[1m"]
        watermark_col = line.find("D. Rice")

        for col, char in enumerate(line):
            if col == watermark_col:
                colored.append("\033[22m")
            if char.isspace():
                colored.append(char)
                continue
            if row >= ground_start:
                depth = row - ground_start
                color = (78 - depth * 12, 104 - depth * 14, 137 - depth * 18)
                if char == "^":
                    color = (56, 91, 89)
            elif (row, col) in aurora:
                color = curtain_colors[row, col]
            else:
                color = random.choice(star_colors)
                stars.append((row, col, char, color, random.uniform(0, math.tau), random.uniform(4.5, 7.0)))
            colored.append(f"\033[38;2;{color[0]};{color[1]};{color[2]}m{char}")
        frame_height = min(row, ground_start - 1)
        left_color = rgb(*curtain_colors[frame_height, 0])
        right_color = rgb(*curtain_colors[frame_height, art_width - 1])
        rendered.append(frame_padding + left_color + "█ " + "".join(colored)
                        + " " * (art_width - len(line)) + "\033[22m" + right_color + " █\033[0m")
    rendered.append(frame_padding + bottom_frame + "\033[0m")
    if not animate:
        print(f"\033[{frame_row};1H" + "\n".join(rendered), end="", flush=True)

    play_row = frame_row + len(lines) + 2
    profile_col = len(frame_padding) + frame_width + 3
    side_width = max(12, min(columns - profile_col + 1,
                            len(title_padding) + title_width + 2 - profile_col))
    left_col = profile_col
    ui_width = profile_col + side_width - len(frame_padding) - 1
    if play_row + 5 <= terminal.lines and frame_width >= 76:
        button_scale = 2
    else:
        button_scale = 1
    play_col = max(1, len(frame_padding) + 1 + (frame_width - 38 * button_scale) // 2)

    if button_scale == 2:
        play_col = (play_col - 1) // 2 * 2 + 1
    exit_row, exit_col = play_row, play_col + 26 * button_scale
    slot_row = frame_row + 2
    control_row = slot_row + 15
    hits = [("play", play_row, play_col, 24 * button_scale, 3 * button_scale),
            ("exit", exit_row, exit_col, 12 * button_scale, 3 * button_scale)]
    hits += [(f"slot-{slot}", slot_row + (slot - 1) * 3, left_col, side_width, 3)
             for slot in range(1, 6)]
    control_width = (side_width - 1) // 2
    hits += [("new", control_row, left_col, side_width, 3),
             ("rename", control_row + 3, left_col, control_width, 3),
             ("delete", control_row + 3, left_col + control_width + 1, side_width - control_width - 1, 3)]
    new_hit_bounds = {}
    for listed_hit in hits:
        new_hit_bounds[listed_hit[0]] = listed_hit[1:]
    hit_bounds = new_hit_bounds
    focused, hovered, pressed = "play", None, None
    pointer = None
    message = ""
    side_dirty, buttons_dirty = True, True
    background = terminal_background() or (0, 0, 0)
    started = time.monotonic()
    entrance = animate
    title_styles = {}
    next_star = next_effect = last_effect = started
    star_cache = {}
    ui_rows = {}
    ripples = []
    profile_effect = None
    double_cells = {}
    heavy_cells = set()
    muted_cells = set()

    aquarium_cache = {}
    aquarium_pointer = None
    aquarium_revealing = False
    control_reflections = {}
    aquarium_last = started
    aquarium_next = started
    if aquarium is not None:
        button_colors = {'exit': palette[0], 'new': palette[2], 'rename': (224, 170, 184) if period == 'dusk' else (143, 205, 226), 'delete': (210, 153, 170)}
    else:
        button_colors = {}

    border_cells = {}
    for col in range(frame_width):
        source_col = max(0, min(art_width - 1, col - 2))
        border_cells[frame_row, len(frame_padding) + col + 1] = ("▄", curtain_colors[0, source_col])
        border_cells[frame_row + len(lines) + 1, len(frame_padding) + col + 1] = ("▀", curtain_colors[ground_start - 1, source_col])
    for row in range(len(lines)):
        border_cells[frame_row + row + 1, len(frame_padding) + 1] = ("█", curtain_colors[min(row, ground_start - 1), 0])
        border_cells[frame_row + row + 1, len(frame_padding) + frame_width] = ("█", curtain_colors[min(row, ground_start - 1), art_width - 1])
    painting_border = set(border_cells)

    for row, line in enumerate(lines):
        watermark = line.find("D. Rice")
        for col, char in enumerate(line):
            if char.isspace():
                continue
            point = (frame_row + row + 1, len(frame_padding) + col + 3)
            if row >= ground_start:
                depth = row - ground_start
                if char == '^':
                    base = (56, 91, 89)
                else:
                    base = (78 - depth * 12, 104 - depth * 14, 137 - depth * 18)
            elif (row, col) in aurora:
                base = curtain_colors[row, col]
            else:
                base = next(color for sr, sc, _, color, _, _ in stars if (sr, sc) == (row, col))
            border_cells[point] = (char, base)
            if watermark >= 0 and col >= watermark:
                muted_cells.add(point)
            else:
                heavy_cells.add(point)
    for row, line in enumerate(title_lines, title_row):
        col = len(title_padding) + 1
        foreground, backdrop, blue = (242, 242, 242), None, False
        for part in re.split(r"(\x1b\[[0-9;]*m)", line):
            if part.startswith("\033["):
                new_codes = []
                for listed_value in part[2:-1].split(';'):
                    new_codes.append(int(listed_value or 0))
                codes = new_codes
                index = 0
                while index < len(codes):
                    code = codes[index]
                    if code == 0:
                        foreground, backdrop, blue = (242, 242, 242), None, False
                    elif code in (38, 48) and codes[index + 1:index + 2] == [2] and len(codes) >= index + 5:
                        color = tuple(codes[index + 2:index + 5])
                        if code == 38:
                            foreground, blue = color, color == title_accent
                        else:
                            backdrop = color
                        index += 4
                    index += 1
                continue
            for char in part:
                point = (row, col)
                if not char.isspace() or backdrop is not None:
                    title_styles[point] = (foreground, backdrop, blue)
                    if blue or backdrop is None:
                        base = foreground
                    else:
                        base = backdrop
                    border_cells[point] = (char, base)
                    if not blue and backdrop is None:
                        muted_cells.add(point)
                col += 1
    new_border_state = {}
    for (listed_point, (listed__, listed_color)) in border_cells.items():
        new_border_state[listed_point] = listed_color
    border_state = new_border_state
    border_cache = dict(border_state)
    border_targets = dict(border_state)
    border_dirty, border_moving = False, False
    action = None
    house_cells_cleared = set()
    started = time.monotonic()
    next_star = next_effect = last_effect = started
    if entrance:
        if from_house:
            sound("woosh_out")
        else:
            playback_started = sound("woosh_out", wait=True)
            if playback_started is not None:
                time.sleep(max(0.0, playback_started + 0.3 - time.monotonic()))
        started = time.monotonic()
        next_star = next_effect = last_effect = started

    # schedule the day track relative to the visual entrance, without blocking input.
    if aquarium is not None:
        music_due = started
    else:
        music_due = None
    if aquarium is not None:
        aquarium.start_treasures(started)
    try:
        while action is None:
            now = time.monotonic()
            output = []
            if music_due is not None and now >= music_due:
                sound(f"CROSSFADE {menu_music} 0.8" if from_house else f"{menu_music} 0.8")
                # start after the crossfade, which clears outgoing ambience.
                sound("ambience_underwater", channel="ambient")
                music_due = None
            aquarium_due = aquarium is not None and (now >= aquarium_next if animate else not aquarium_cache)
            if aquarium_due:
                control_reflections.clear()
                if animate:
                    aquarium.update((now - aquarium_last) * rate)
                aquarium_last = now
                aquarium_next = now + 1 / 30
                aquarium.prepare_reflections()
                for point in painting_border:
                    char, _ = border_cells[point]
                    y = max(0, min(aquarium.height - 1, point[0] - frame_row - 1))
                    x = max(0, min(aquarium.width - 1, point[1] - len(frame_padding) - 2))
                    border_cells[point] = (char, aquarium.glass(y, x))
                border_dirty = True
            if animate and now >= next_star:
                elapsed = (now - started) * rate * 2
                for row, col, char, color, phase, period in stars:
                    brightness = 0.72 + 0.28 * (0.5 + 0.5 * math.sin(elapsed * math.tau / period + phase))
                    twinkle = tuple(round(value * brightness) for value in color)
                    point = (row, col)
                    if star_cache.get(point) != twinkle:
                        screen_point = (frame_row + row + 1, len(frame_padding) + col + 3)
                        border_cells[screen_point] = (char, twinkle)
                        border_dirty = True
                        star_cache[point] = twinkle
                next_star = now + 0.08 / rate

            if side_dirty:
                ui_rows.clear()

                for point in list(border_cells):
                    if frame_row < point[0] <= frame_row + len(lines) + 1 and left_col <= point[1] < left_col + side_width:
                        border_cells.pop(point)
                        border_state.pop(point, None)
                        border_cache.pop(point, None)
                        border_targets.pop(point, None)
                        heavy_cells.discard(point)
                        muted_cells.discard(point)
                for row in range(frame_row + 1, frame_row + len(lines) + 2):
                    output.append(f"\033[{row};{left_col}H" + " " * side_width)
                ui_rows["profiles-title"] = (frame_row + 1, left_col, "Profiles".center(side_width), curtain_colors[0, art_width - 1], True)
                for index, profile in enumerate(profile_list):
                    slot = index + 1
                    row = slot_row + index * 3
                    base = curtain_colors[min(row - frame_row, ground_start - 1), art_width - 1]
                    if index != selected_profile:
                        if aquarium is not None and aquarium.dusk:
                            base = (142, 111, 144)
                        else:
                            if aquarium is not None:
                                base = (76, 137, 164)
                            else:
                                base = (101, 125, 159)
                    name = profile["name"]
                    available = side_width - 8
                    if len(name) > available:
                        name = name[:available - 1] + "…"
                    label = f" {slot} › {name}".ljust(side_width - 2)
                    ui_rows[f"slot-{slot}"] = (row + 1, left_col + 1, label, base, index == selected_profile)
                    box = ("╭" + "─" * (side_width - 2) + "╮", "│" + " " * (side_width - 2) + "│",
                           "╰" + "─" * (side_width - 2) + "╯")
                    for offset, line in enumerate(box):
                        output.append(f"\033[{row + offset};{left_col}H" + rgb(*base) + line + "\033[0m")
                        for col, char in enumerate(line):
                            if char != " ":
                                point = (row + offset, left_col + col)
                                border_cells[point] = (char, base)
                                border_state[point] = border_cache[point] = base
                                if index != selected_profile:
                                    muted_cells.add(point)
                if message:
                    output.append(f"\033[{control_row + 6};{left_col}H" + rgb(*star_colors[0])
                                  + message[:side_width] + "\033[0m")

                side_dirty = False
                border_dirty = True
                buttons_dirty = True
                draw_labels = True
            else:
                draw_labels = False

            if buttons_dirty:
                for name, row, col, width, label, base in (
                        ("play", play_row, play_col, 24, "Play ⏎ / ␣", palette[3]),
                        ("exit", exit_row, exit_col, 12, "Exit" if from_house else "Exit ⎋", tuple(map(int, re.findall(r"\d+", xc)[2:]))),
                        ("new", control_row, left_col, side_width, "New save", tuple(map(int, re.findall(r"\d+", xb)[2:]))),
                        ("rename", control_row + 3, left_col, control_width, "Label", tuple(map(int, re.findall(r"\d+", xlorange)[2:]))),
                        ("delete", control_row + 3, left_col + control_width + 1, side_width - control_width - 1, "Delete ⌫", tuple(map(int, re.findall(r"\d+", xlred)[2:])))):
                    base = button_colors.get(name, base)
                    if focused == name:
                        base = tuple(round(value + (255 - value) * 0.15) for value in base)
                    bind = {"new": "[⌘+N]", "rename": "R", "delete": "⌫"}.get(name)
                    if bind:
                        label = {"new": "New save", "rename": "Label", "delete": "Delete"}[name]
                    if bind:
                        top = (' ' + bind + ' ').center(width - 2, '─')
                    else:
                        top = '─' * (width - 2)
                    box = ("╭" + top + "╮", "│" + " " * (width - 2) + "│",
                           "╰" + "─" * (width - 2) + "╯")
                    if name in ('play', 'exit'):
                        scale = button_scale
                    else:
                        scale = 1
                    for offset, line in enumerate(box):
                        for half in range(scale):
                            screen_row = row + offset * scale + half
                            if scale == 2:
                                screen_col = (col + 1) // 2
                            else:
                                screen_col = col
                            if scale == 2:
                                mode = f'\x1b#{3 + half}'
                            else:
                                mode = ''
                            output.append(f"\033[{screen_row};{screen_col}H" + mode + rgb(*base) + line + "\033[0m")
                            for cell, char in enumerate(line):
                                if char != " ":
                                    point = (screen_row, col + cell * scale)
                                    border_cells[point] = (char, base)
                                    border_state[point] = border_cache[point] = base
                                    if scale == 2:
                                        double_cells[point] = (screen_row, screen_col + cell, mode)
                    ui_rows[name] = (row + scale, col + scale, label.center(width - 2), base, True)
                buttons_dirty = False
                border_dirty = True
                draw_labels = True

            if draw_labels:
                for name, (row, col, label, base, heavy) in ui_rows.items():
                    if name in ('play', 'exit'):
                        scale = button_scale
                    else:
                        scale = 1
                    for half in range(scale):
                        screen_row = row + half
                        if scale == 2:
                            screen_col = (col + 1) // 2
                        else:
                            screen_col = col
                        if scale == 2:
                            mode = f'\x1b#{3 + half}'
                        else:
                            mode = ''
                        for offset, char in enumerate(label):
                            point = (screen_row, col + offset * scale)
                            border_cells[point] = (char, base)
                            border_state[point] = border_cache[point] = base
                            if scale == 2:
                                double_cells[point] = (screen_row, screen_col + offset, mode)
                            if name.startswith("slot-") and int(name[5:]) - 1 != selected_profile:
                                muted_cells.add(point)
                            if heavy:
                                heavy_cells.add(point)
                            else:
                                heavy_cells.discard(point)
                        output.append(f"\033[{screen_row};{screen_col}H" + mode + ("\033[1m" if heavy else "\033[22m")
                                      + rgb(*base) + label + "\033[0m")
                border_dirty = True

            if entrance:
                output = []
                if wipe_from_house:

                    for row in range(1, terminal.lines + 1):
                        for column in range(1, columns + 1):
                            point = (row, column)
                            delay = 0.20 * (column - len(frame_padding)) / max(1, ui_width)
                            delay += 0.04 * (0.5 + 0.5 * math.sin(row * 0.35))
                            if point not in house_cells_cleared and (now - started) * rate > delay:
                                output.append(f"\033[{row};{column}H" + rgback(*background) + " \033[0m")
                                house_cells_cleared.add(point)
            effect_due = now >= next_effect
            had_ripples = bool(ripples)
            new_ripples = []
            for listed_ripple in ripples:
                if now - listed_ripple[2] < 0.65:
                    new_ripples.append(listed_ripple)
            ripples = new_ripples
            if profile_effect is not None and effect_due:
                if (now - profile_effect[2]) * rate >= 0.55:
                    profile_effect = None
                border_dirty = True
            if had_ripples and effect_due:
                border_dirty = True
            if border_dirty:
                for point, (_, base) in border_cells.items():
                    if aquarium is not None and point not in painting_border and point not in title_styles:
                        local_row = point[0] - frame_row - 1
                        local_col = point[1] - len(frame_padding) - 2
                        if local_col >= aquarium.width:
                            edge_row, edge_col = max(0, min(aquarium.height - 1, local_row)), aquarium.width - 1
                        elif local_row >= aquarium.height:
                            edge_row, edge_col = aquarium.height - 1, max(0, min(aquarium.width - 1, local_col))
                        elif local_col < 0:
                            edge_row, edge_col = max(0, min(aquarium.height - 1, local_row)), 0
                        else:
                            edge_row, edge_col = 0, max(0, min(aquarium.width - 1, local_col))
                        reflection_key = (base, edge_row, edge_col)
                        if reflection_key not in control_reflections:
                            control_reflections[reflection_key] = aquarium.control_color(base, local_row, local_col)
                        base = control_reflections[reflection_key]
                    strength = 0.0
                    if pointer is not None:
                        distance = math.hypot(point[1] - pointer[0], (point[0] - pointer[1]) * 2)
                        peak = (0.65 * 1.6 if point in painting_border else 0.78) * 1.2
                        strength = peak * max(0.0, 1 - distance / 9) ** 2
                    for x, y, start, name in ripples:
                        row, col, width, height = hit_bounds[name]
                        if col <= point[1] < col + width and row <= point[0] < row + height:
                            age = now - start
                            distance = math.hypot(point[1] - x, (point[0] - y) * 2)
                            ring = max(0.0, 1 - abs(distance - age * 35) / 3)
                            strength += (0.78 * 1.5) * ring * max(0.0, 1 - age / 0.65)
                    if point in muted_cells:
                        strength = 0.0
                    else:
                        strength = min(1.0, strength)
                    target = tuple(value + (255 - value) * strength for value in base)
                    if profile_effect is not None:
                        slot, operation, start = profile_effect
                        row, col, width, height = hit_bounds[f"slot-{slot}"]
                        if col <= point[1] < col + width and row <= point[0] < row + height:
                            progress = min(1.0, (now - start) * rate / 0.55)
                            sweep = (1 - (1 - progress) ** 3) * (width + 12) - 6
                            glow = max(0.0, 1 - abs(point[1] - col - sweep) / 6) * (1 - progress)
                            if operation == 'delete':
                                tint = (244, 145, 151)
                            else:
                                tint = (205, 245, 224)
                            target = tuple(a + (b - a) * glow for a, b in zip(target, tint))
                            if operation == "new":
                                fade = 1 - (1 - progress) ** 3
                                target = tuple(a + (b - a) * fade for a, b in zip(background, target))
                    border_targets[point] = target
                border_dirty = False
                border_moving = True
                next_effect = min(next_effect, now)

            if (border_moving or entrance) and (effect_due or not animate):
                if animate:
                    amount = min(1.0, max(1 / 144, now - last_effect) * 60)
                else:
                    amount = 1.0
                border_moving = False
                for point, target in border_targets.items():
                    old = border_state[point]
                    color = tuple(a + (b - a) * amount if abs(a - b) > 0.5 else b for a, b in zip(old, target))
                    border_state[point] = color
                    border_moving |= any(abs(a - b) > 0.5 for a, b in zip(color, target))
                    local = 1.0
                    if entrance:
                        delay = 0.20 * (point[1] - len(frame_padding)) / max(1, ui_width)
                        delay += 0.04 * (0.5 + 0.5 * math.sin(point[0] * 0.35))
                        local = max(0.0, min(1.0, ((now - started) * rate - delay) / 0.72))
                        if wipe_from_house and local <= 0:
                            continue
                        fade = 1 - (1 - local) ** 3
                        pulse = 0.18 * math.sin(local * math.pi) ** 4
                        color = tuple(max(0, min(255, bg + (value - bg) * fade + (255 - value) * pulse))
                                      for bg, value in zip(background, color))
                    visible = tuple(round(value) for value in color)
                    if border_cache.get(point) != visible or (entrance and wipe_from_house):
                        row, col = point
                        style = rgb(*visible)
                        if point in title_styles:
                            foreground, backdrop, blue = title_styles[point]
                            if backdrop is not None:
                                if not blue:
                                    fg = tuple(round(bg + (value - bg) * (1 - (1 - local) ** 3))
                                               for bg, value in zip(background, foreground))
                                    style = rgb(*fg) + rgback(*visible)
                                else:
                                    bg_color = tuple(round(bg + (value - bg) * (1 - (1 - local) ** 3))
                                                     for bg, value in zip(background, backdrop))
                                    style += rgback(*bg_color)
                        mode = ""
                        if point in double_cells:
                            row, col, mode = double_cells[point]
                        output.append(f"\033[{row};{col}H" + mode + style
                                      + ("\033[1m" if point in heavy_cells else "\033[22m")
                                      + border_cells[point][0] + "\033[0m")
                        border_cache[point] = visible

            if entrance and (now - started) * rate >= 0.96:
                entrance = False
                border_dirty = True
            if aquarium is not None:
                if aquarium.advance_treasures(now):
                    aquarium_cache.clear()
                if pointer is not None:
                    water_pointer = (pointer[0] - len(frame_padding) - 2, pointer[1] - frame_row - 1)
                else:
                    water_pointer = None
                if (aquarium_due or water_pointer != aquarium_pointer or entrance
                        or aquarium_revealing or not aquarium_cache):
                    output.append(aquarium.render(
                        frame_row + 1, len(frame_padding) + 2, aquarium_cache,
                        pointer=water_pointer, reveal=(now - started) * rate if entrance else None,
                        background=background, ui_width=ui_width))
                    aquarium_pointer = water_pointer
                    aquarium_revealing = entrance
            if effect_due:
                last_effect = now
                next_effect = now + 1 / 144
            if output:
                print("".join(output), end="", flush=True)

            deadlines = []
            if music_due is not None:
                deadlines.append(music_due)
            if aquarium is not None and aquarium.treasure_next_at is not None:
                deadlines.append(aquarium.treasure_next_at)
            if animate:
                deadlines.append(next_star)
                if aquarium is not None:
                    deadlines.append(aquarium_next)
                if entrance or ripples or border_moving or profile_effect is not None:
                    deadlines.append(next_effect)
            if deadlines:
                timeout = max(0.0, min(deadlines) - time.monotonic())
            else:
                timeout = None
            k = key(timeout=timeout, mouse=setting.mouse_controls, hover=True, shortcuts=True)
            command = None
            if isinstance(k, dict):
                x, y = k.get("x", -1), k.get("y", -1)
                new_pointer = (x + 1, y + 1)
                if pointer != new_pointer:
                    pointer = new_pointer
                    border_dirty = True
                over = next((name for name, row, col, width, height in hits
                             if col - 1 <= x < col + width - 1 and row - 1 <= y < row + height - 1), None)
                if over != hovered:
                    hovered = over
                if k.get("button") == "left":
                    if k.get("event") in ("down", "double"):
                        if over and animate:
                            ripples.append((x + 1, y + 1, time.monotonic(), over))
                            ripples = ripples[-6:]
                            border_dirty = True
                        pressed = over
                    elif k.get("event") == "up":
                        if pressed is not None and pressed == over:
                            command = over
                        pressed = None
            else:
                k = k.lower()
                if from_house and k in (setting.back, "esc"):

                    command = "house"
                elif k in ("enter", "space", " ", "\r", "\n"):
                    command = focused
                elif k in ("up", "left", "down", "right"):
                    if k in ('up', 'left'):
                        direction = -1
                    else:
                        direction = 1
                    target_profile = selected_profile + direction
                    if direction < 0:
                        cue = 'map_switch1'
                    else:
                        cue = 'map_switch2'
                    if 0 <= target_profile < len(profile_list):
                        sound(cue)
                        selected_profile = target_profile
                        message = ""
                        side_dirty = True
                    else:
                        sound(cue + "_end")
                elif k in ("1", "2", "3", "4", "5"):
                    target_profile = int(k) - 1
                    if target_profile != selected_profile:
                        sound("map_switch1" if target_profile < selected_profile else "map_switch2")
                    selected_profile = target_profile
                    message = ""
                    side_dirty = True
                elif k == "tab":
                    if focused == 'play':
                        focused = 'exit'
                    else:
                        focused = 'play'
                    buttons_dirty = True
                elif k == "esc":
                    command = "exit"
                elif k in ("n", "ctrl/n", "cmd/n", "r", "backspace"):
                    command = {"n": "new", "ctrl/n": "new", "cmd/n": "new", "r": "rename", "backspace": "delete"}[k]

            if command is None:
                continue
            try:
                profile = profile_list[selected_profile]
                if command == "house":
                    action = "house"
                elif command == "exit":
                    action = "exit"
                elif command == "play":
                    if profile["error"]:
                        raise ValueError("Save unreadable.")
                    if not profile["occupied"]:
                        profiles.create(selected_profile + 1, f"Profile {selected_profile + 1}", player._persistent_fields)
                    profiles.activate(selected_profile + 1)
                    player.load()
                    player.name = read_text("General/playername", default="Player")
                    for equipped in (item, armor, head, fragment, fragment_bracelet, fragment_necklace, fragment_ring):
                        _clear_object(equipped)
                    setting.inventory_last_selections.clear()
                    action = "play"
                elif command.startswith("slot-"):
                    target_profile = int(command[5:]) - 1
                    sound("map_switch1" if target_profile < selected_profile else "map_switch2")
                    selected_profile = target_profile
                    message = ""
                    side_dirty = True
                elif command in ("new", "rename", "delete"):
                    target_slot = selected_profile + 1
                    if command == "new" and profile["occupied"]:
                        target_slot = next((index + 1 for index, slot in enumerate(profile_list)
                                            if not slot["occupied"] and not slot["error"]), None)
                        if target_slot is None:
                            raise ValueError("All five saves are full!")
                    if command != "new" and not profile["occupied"]:
                        raise ValueError("No save here just yet.")
                    if command == "delete" and selected_profile + 1 == profiles.active:
                        raise ValueError("Pick another save first.")
                    name = player_name_prompt(
                        title="Delete this save?" if command == "delete" else "What's your name?",
                        initial=profile["name"] if command == "rename" else "",
                        required_name=profile["name"] if command == "delete" else None,
                        cancelable=True)
                    if name is not None:
                        if command == "new":
                            profiles.create(target_slot, name, player._persistent_fields)
                            selected_profile = target_slot - 1
                        elif command == "rename":
                            profiles.rename(selected_profile + 1, name)
                            if selected_profile + 1 == profiles.active:
                                player.name = name
                        else:
                            profiles.delete(selected_profile + 1)
                        if command == "delete":
                            sound(random.choice(("salvage1", "salvage2", "salvage3")))
                        else:
                            sound(random.choice(("salvage_on_1", "salvage_on_2")))
                        profile_list = profiles.previews()
                    cls()
                    aquarium_cache.clear()
                    for row, line in enumerate(title_lines, title_row):
                        print(f"\033[{row};1H" + title_padding + line, end="")
                    print(f"\033[{frame_row};1H" + "\n".join(rendered), end="", flush=True)
                    entrance = False
                    pointer, hovered, pressed = None, None, None
                    ripples.clear()
                    if name is not None and animate:
                        profile_effect = (target_slot, command, time.monotonic())
                    else:
                        profile_effect = None
                    new_border_state = {}
                    for (listed_point, (listed__, listed_color)) in border_cells.items():
                        new_border_state[listed_point] = listed_color
                    border_state = new_border_state
                    border_cache.clear()
                    border_targets = dict(border_state)
                    side_dirty = buttons_dirty = border_dirty = True
                    message = ""
            except (OSError, ValueError, KeyError) as error:
                if command in ("new", "rename", "delete"):
                    cls()
                    aquarium_cache.clear()
                    for row, line in enumerate(title_lines, title_row):
                        print(f"\033[{row};1H" + title_padding + line, end="")
                    print(f"\033[{frame_row};1H" + "\n".join(rendered), end="", flush=True)
                    pointer = None
                    border_cache.clear()
                    border_dirty = buttons_dirty = True
                message = str(error)
                side_dirty = True
    finally:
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
    if button_scale == 2:

        for row in range(play_row, play_row + 6):
            print(f"\033[{row};1H\033#5\033[2K", end="")
        normal_col = max(1, len(frame_padding) + 1 + (frame_width - 38) // 2)
        for col, width, label, color in ((normal_col, 24, "Play ⏎ / ␣", rgb(*palette[3])),
                                          (normal_col + 26, 12, "Exit" if from_house else "Exit ⎋",
                                           rgb(*button_colors["exit"]) if aquarium is not None else xc)):
            for offset, line in enumerate(("╭" + "─" * (width - 2) + "╮",
                                           "│" + label.center(width - 2) + "│",
                                           "╰" + "─" * (width - 2) + "╯")):
                print(f"\033[{play_row + offset};{col}H{color}{bold}{line}{reset}", end="", flush=True)
    enchant = random.choice(("shop_enchant1", "shop_enchant2"))
    duration = max(0.2, 1.1 / (rate * 1.5))
    village = village_art()
    with open("Scripts/tips.txt", "r", encoding="utf-8") as stream:
        new_tips = []
        for listed_line in stream:
            if listed_line.strip():
                new_tips.append(listed_line.strip())
        tips = new_tips
    tip = random.choice(tips)
    village += f"\033[8;{max(1, (columns - len(tip)) // 2 + 1)}H{xf}{italic}{tip}{reset}"
    if animate and setting.effective_setting("menu_transitions"):

        new_cells = {}
        for listed_row in range(1, terminal.lines + 1):
            for listed_col in range(1, columns + 1):
                new_cells[(listed_row, listed_col)] = (' ', '\x1b[0m')
        cells = new_cells
        row, col, style = 1, 1, "\033[0m"
        for token in re.findall(r"\x1b\[[0-9;]*[Hm]|[^\x1b]\ufe0f?", village):
            if token.startswith("\033["):
                if token.endswith("H"):
                    coordinates = token[2:-1].split(";")
                    row, col = int(coordinates[0] or 1), int(coordinates[1] or 1)
                elif token.endswith("m"):
                    if token in ('\x1b[0m', '\x1b[m'):
                        style = token
                    else:
                        style = style + token
            elif token == "\n":
                row, col = row + 1, 1
            elif token == "\r":
                col = 1
            else:
                if '️' in token or unicodedata.east_asian_width(token[0]) in 'WF':
                    width = 2
                else:
                    width = 1
                if 1 <= row <= terminal.lines and 1 <= col <= columns:
                    cells[row, col] = (token, style)
                    if width == 2 and col < columns:
                        cells[row, col + 1] = ("", style)
                col += width
        center_x, center_y = (columns + 1) / 2, (terminal.lines + 1) / 2
        reveal = sorted((math.hypot(col - center_x, (row - center_y) * 2), row, col, char, style)
                        for (row, col), (char, style) in cells.items())
        radius_max = reveal[-1][0]
        enchant_started = sound(enchant, wait=True)
        sound(f"CROSSFADE {upcoming_music} {max(0.9, duration):.3f}")
        transition_start = time.monotonic()
        index = 0
        previous_outline = set()
        box_connections = {0: "─", 1: "│", 2: "─", 3: "╰", 4: "│", 5: "│", 6: "╭", 7: "├",
                           8: "─", 9: "╯", 10: "─", 11: "┴", 12: "╮", 13: "┤", 14: "┬", 15: "┼"}
        while index < len(reveal):
            progress = min(1.0, (time.monotonic() - transition_start) / duration)
            eased = progress ** 3 * (10 - 15 * progress + 6 * progress ** 2)
            radius = radius_max * eased
            output = []

            for row, col in previous_outline:
                char, style = cells[row, col]
                if not char and col > 1:
                    col -= 1
                    char, style = cells[row, col]
                output.append(f"\033[{row};{col}H" + style + char + "\033[0m")
            while index < len(reveal) and reveal[index][0] <= radius:
                _, row, col, char, style = reveal[index]
                if char:
                    output.append(f"\033[{row};{col}H" + style + char + "\033[0m")
                index += 1
            outline = set()
            if progress < 1 and radius >= 1:
                spans = {}
                for row in range(math.ceil(center_y - radius / 2), math.floor(center_y + radius / 2) + 1):
                    half_width = math.sqrt(max(0, radius ** 2 - ((row - center_y) * 2) ** 2))
                    left, right = math.ceil(center_x - half_width), math.floor(center_x + half_width)
                    if left <= right:
                        spans[row] = (left, right)
                        outline.update(((row, left), (row, right)))
                if spans:
                    for row in (min(spans), max(spans)):
                        left, right = spans[row]
                        outline.update((row, col) for col in range(left, right + 1))
                    for row, (left, right) in spans.items():
                        if row - 1 not in spans:
                            continue
                        old_left, old_right = spans[row - 1]
                        if left < old_left:
                            bridge_row = row
                        else:
                            bridge_row = row - 1
                        outline.update((bridge_row, col) for col in range(min(left, old_left), max(left, old_left) + 1))
                        if right > old_right:
                            bridge_row = row
                        else:
                            bridge_row = row - 1
                        outline.update((bridge_row, col) for col in range(min(right, old_right), max(right, old_right) + 1))
                new_visible_outline = set()
                for (listed_row, listed_col) in outline:
                    if 1 <= listed_row <= terminal.lines and 1 <= listed_col <= columns:
                        new_visible_outline.add((listed_row, listed_col))
                visible_outline = new_visible_outline
                for row, col in visible_outline:
                    connections = (int((row - 1, col) in outline) + 2 * int((row, col + 1) in outline)
                                   + 4 * int((row + 1, col) in outline) + 8 * int((row, col - 1) in outline))
                    base = curtain_colors[min(max(0, row - frame_row), ground_start - 1),
                                          min(max(0, col - len(frame_padding)), art_width - 1)]
                    color = tuple(round(value + (255 - value) * 0.25) for value in base)
                    output.append(f"\033[{row};{col}H" + rgb(*color) + "\033[1m"
                                  + box_connections[connections] + "\033[0m")
                previous_outline = visible_outline
            else:
                previous_outline.clear()
            if output:
                print("".join(output), end="", flush=True)
            if index < len(reveal):
                time.sleep(1 / 144)
    else:
        enchant_started = sound(enchant, wait=True)
        sound(f"CROSSFADE {upcoming_music} {max(0.9, duration):.3f}")
        cls()
        print(village, end="", flush=True)
    game.house_music = upcoming_music
    game.skip_mainmenu_cls = True
    game.goto = mainmenu
    return
