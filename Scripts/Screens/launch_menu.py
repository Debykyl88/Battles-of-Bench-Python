"""Animated launch menu and existing profile selection/control flows."""
from Scripts.console_input import key
import math
import random
import re
import shutil
from Scripts.console_input import terminal_background
import time
import unicodedata


# Your title for returning from House. Keep imports quiet.
PROFILE_TITLE_LINES = (
    "\033[0;37m \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄\033[0;37m     \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄▄▄\033[0;37m       \033[0;34m▄▄▄▄▄\033[0;37m      \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m   \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄\033[0;37m     \033[0;34m▄▄▄▄▄\033[0m",
    "\033[0;94;44m░\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m█\033[0;94;44m░\033[0;37m    \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▀▀\033[0;97m█\033[0;97;44m▀▀\033[0;94;44m░\033[0;37m      \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m      \033[0;94;44m░\033[0;97m█\033[0;97;44m▀▀▄\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97m█\033[0;97;44m▀▀▄\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m \033[0;97;44m▀█▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m█\033[0;94;44m░\033[0;37m    \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0m",
    "\033[0;94;44m▒\033[0;97;44m▀▀▀█\033[0;94;44m▒\033[0;37m \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m  \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m    \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m  \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m      \033[0;94;44m▒\033[0;97m█\033[0;94;44m▒\033[0;37m        \033[0;94;44m▒\033[0;97;44m█▄▄█\033[0;94;44m▒\033[0;37m      \033[0;94;44m▒\033[0;97;44m█▀▀\033[0;94;44m░\033[0;34m▀\033[0;37m \033[0;94;44m▒\033[0;97;44m█▀▀▄\033[0;94m▄\033[0;37m \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m░▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m \033[0;94;44m▒\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m   \033[0;94;44m░\033[0;97;44m█\033[0;94;44m░\033[0;37m  \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m    \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m \033[0m",
    "\033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█▄▄▄\033[0;94;44m▒\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m█\033[0;97m█\033[0;97;44m▄▄▄\033[0;94;44m▓\033[0;37m   \033[0;94;44m▓\033[0;97m█\033[0;94;44m▓\033[0;37m        \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m      \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m    \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▓▓\033[0;97m█\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒\033[0;37m    \033[0;94;44m▒\033[0;97;44m▄█▄\033[0;94;44m▒\033[0;37m \033[0;94;44m▓\033[0;97;44m█▄▄▄\033[0;94;44m▒\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0m",
    "\033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m   \033[0;94m▀▀▀\033[0;37m        \033[0;94m▀▀▀▀▀▀\033[0;37m      \033[0;94m▀▀▀\033[0;37m    \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀\033[0;37m    \033[0;94m▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0m",
)


def launch_menu():
    from Scripts.Screens.main_menu import mainmenu, village_art
    from Scripts.Screens.setup import player_name_prompt, startup
    from Scripts.functions import (
        _clear_object, animation_rate, animations_enabled, armor, bold, cls, fragment,
        fragment_bracelet, fragment_necklace, fragment_ring, game, head, italic, item, player,
        profiles, read, reset, rgb, rgback, setting, sound, visible_len, xb, xc, xf, xlorange,
        xlred,
    )


    # prepare the launch menu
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
    upcoming_music = random.choice(["night_3", "night_2", "night_4"])
    if from_house:
        # The menu should appear immediately; prepare music in the background.
        sound(f"PRECACHE_MUSIC {upcoming_music}")
    else:
        sound(f"WARMUP {upcoming_music}", wait=True)
    sound("ambience_1", channel="ambient")
    if from_house:
        sound("CROSSFADE night_1 0.8")
    else:
        sound("night_1")
    terminal = shutil.get_terminal_size(fallback=(126, 36))
    columns = terminal.columns
    animate = animations_enabled()
    rate = max(0.1, animation_rate())
    title_row = max(1, min(2, terminal.lines - 34))
    title_lines = (
        f"\033[0;34m▄▄▄▄▄\033[0;37m   \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄\033[0;37m     \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m       \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m      \033[0;34m▄▄▄▄▄\033[0;37m   \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m  \033[0;34m▄▄▄▄▄\033[0;37m \033[0;34m▄▄▄▄▄▄\033[0m",
        f"\033[0;94;44m░\033[0;97m█\033[0;97;44m▀▀▄\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▀▀\033[0;97m█\033[0;97;44m▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▀▀\033[0;97m█\033[0;97;44m▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m█\033[0;94;44m░\033[0;37m    \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m      \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m      \033[0;94;44m░\033[0;97m█\033[0;97;44m▀▀▄\033[0;94;44m░\033[0;37m \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97;44m▄▀▀█\033[0;94;44m░\033[0;37m \033[0;94;44m▒\033[0;97;44m▄▀▀▀\033[0;94;44m░\033[0;37m \033[0;94;44m░\033[0;97m█\033[0;94;44m░░\033[0;97;44m█\033[0;94;44m░\033[0m",
        f"\033[0;94;44m▒\033[0;97;44m█▀▀▄\033[0;94m▄\033[0;37m \033[0;94;44m▒\033[0;97;44m█▄▄█\033[0;94;44m▒\033[0;37m   \033[0;94;44m▒\033[0;97m█\033[0;94;44m▒\033[0;37m     \033[0;94;44m▒\033[0;97m█\033[0;94;44m▒\033[0;37m   \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m    \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m  \033[0;94;44m▒\033[0;97;44m▀▀▀█\033[0;94;44m▒\033[0;37m      \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m░▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m \033[0;94;44m▒\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m       \033[0;94;44m▒\033[0;97;44m█▀▀▄\033[0;94m▄\033[0;37m \033[0;94;44m▓\033[0;97;44m█▀▀\033[0;94;44m▒\033[0;37m  \033[0;94;44m▒\033[0;97;44m█\033[0;94;44m░▒\033[0;97;44m█\033[0;94;44m▒\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m    \033[0;94;44m▒\033[0;97;44m█▀▀█\033[0;94;44m▒\033[0m",
        f"\033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m   \033[0;94;44m▓\033[0;97m█\033[0;94;44m▓\033[0;37m     \033[0;94;44m▓\033[0;97m█\033[0;94;44m▓\033[0;37m   \033[0;94;44m▓\033[0;97;44m█▄▄▄\033[0;94;44m▒\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m      \033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒\033[0;37m         \033[0;94;44m▓\033[0;97;44m█▄▄▀\033[0;94;44m▓\033[0;37m \033[0;94;44m█\033[0;97;44m█▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒▓\033[0;97;44m█\033[0;94;44m▓\033[0;37m \033[0;94;44m█\033[0;97m█\033[0;97;44m▄▄▄\033[0;94;44m▓\033[0;37m \033[0;94;44m▓\033[0;97;44m█\033[0;94;44m▒▓\033[0;97;44m█\033[0;94;44m▓\033[0m",
        f"\033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀▀▀▀\033[0;37m   \033[0;94m▀▀▀\033[0;37m     \033[0;94m▀▀▀\033[0;37m   \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀\033[0;37m       \033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀\033[0;37m         \033[0;94m▀▀▀▀▀\033[0;37m  \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0;37m \033[0;94m▀▀▀▀▀▀\033[0m",
    )
    if from_house:
        title_lines = PROFILE_TITLE_LINES

    # Use the same RGB blues for initial drawing and the cursor glow.
    title_sgr = {0: "", 34: rgb(122, 195, 230), 94: rgb(122, 195, 230),
                 37: rgb(193, 193, 193), 97: rgb(242, 242, 242), 44: rgback(75, 122, 169)}
    title_lines = tuple(re.sub(r"\x1b\[([0-9;]*)m",
                        lambda match: "\033[0m" + "".join(title_sgr.get(int(code or 0), "")
                                                       for code in match.group(1).split(";")), line)
                        for line in title_lines)
    title_width = max(visible_len(line) for line in title_lines)
    title_padding = " " * max(0, (columns - title_width) // 2)
    for row, line in enumerate(title_lines, title_row):
        if not animate:
            print(f"\033[{row};1H" + title_padding + line, end="")
    frame_row = title_row + len(title_lines) + 1  # One blank row after the title.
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
    ground_start = len(lines) - 3
    aurora = {
        (row, col)
        for row, line in enumerate(lines[:ground_start])
        for col, char in enumerate(line)
        if char in "|:!"
    }
    # Follow punctuation that continues a strand; isolated dots remain stars.
    pending = list(aurora)
    # handle menu input
    while pending:
        row, col = pending.pop()
        for next_row in range(max(0, row - 1), min(ground_start, row + 2)):
            for next_col in range(max(0, col - 1), min(len(lines[next_row]), col + 2)):
                point = (next_row, next_col)
                if point not in aurora and lines[next_row][next_col] in ".`'":
                    aurora.add(point)
                    pending.append(point)

    palette = ((170, 119, 235), (94, 191, 233), (69, 224, 177), (154, 242, 164))
    star_colors = ((210, 235, 255), (224, 244, 255), (193, 225, 252), (235, 249, 255))
    art_width = max(len(line) for line in lines)
    frame_width = art_width + 4
    frame_padding = " " * max(0, len(title_padding) - 1)
    # The frame uses the same colors as the light strands beside it.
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
    button_scale = 2 if play_row + 5 <= terminal.lines and frame_width >= 76 else 1
    play_col = max(1, len(frame_padding) + 1 + (frame_width - 38 * button_scale) // 2)
    # DEC double-width rows need an odd physical column for exact placement.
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
    hit_bounds = {hit[0]: hit[1:] for hit in hits}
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
    # Cache the frame geometry and original colors. Only changed cells are sent.
    border_cells = {}
    for col in range(frame_width):
        source_col = max(0, min(art_width - 1, col - 2))
        border_cells[frame_row, len(frame_padding) + col + 1] = ("▄", curtain_colors[0, source_col])
        border_cells[frame_row + len(lines) + 1, len(frame_padding) + col + 1] = ("▀", curtain_colors[ground_start - 1, source_col])
    for row in range(len(lines)):
        border_cells[frame_row + row + 1, len(frame_padding) + 1] = ("█", curtain_colors[min(row, ground_start - 1), 0])
        border_cells[frame_row + row + 1, len(frame_padding) + frame_width] = ("█", curtain_colors[min(row, ground_start - 1), art_width - 1])
    painting_border = set(border_cells)
    # Text and light strands share the same cursor glow as their surrounding frame.
    for row, line in enumerate(lines):
        watermark = line.find("D. Rice")
        for col, char in enumerate(line):
            if char.isspace():
                continue
            point = (frame_row + row + 1, len(frame_padding) + col + 3)
            if row >= ground_start:
                depth = row - ground_start
                base = (56, 91, 89) if char == "^" else (78 - depth * 12, 104 - depth * 14, 137 - depth * 18)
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
                codes = [int(value or 0) for value in part[2:-1].split(";")]
                index = 0
                while index < len(codes):
                    code = codes[index]
                    if code == 0:
                        foreground, backdrop, blue = (242, 242, 242), None, False
                    elif code in (38, 48) and codes[index + 1:index + 2] == [2] and len(codes) >= index + 5:
                        color = tuple(codes[index + 2:index + 5])
                        if code == 38:
                            foreground, blue = color, color == (122, 195, 230)
                        else:
                            backdrop = color
                        index += 4
                    index += 1
                continue
            for char in part:
                point = (row, col)
                if not char.isspace() or backdrop is not None:
                    title_styles[point] = (foreground, backdrop, blue)
                    base = foreground if blue or backdrop is None else backdrop
                    border_cells[point] = (char, base)
                    if not blue and backdrop is None:
                        muted_cells.add(point)
                col += 1
    border_state = {point: color for point, (_, color) in border_cells.items()}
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

    try:
        while action is None:
            now = time.monotonic()
            output = []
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
                # Remove prior labels before rebuilding, so renamed text cannot leave glow ghosts.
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
                    if focused == name:
                        base = tuple(round(value + (255 - value) * 0.15) for value in base)
                    bind = {"new": "[⌘+N]", "rename": "R", "delete": "⌫"}.get(name)
                    if bind:
                        label = {"new": "New save", "rename": "Label", "delete": "Delete"}[name]
                    top = (" " + bind + " ").center(width - 2, "─") if bind else "─" * (width - 2)
                    box = ("╭" + top + "╮", "│" + " " * (width - 2) + "│",
                           "╰" + "─" * (width - 2) + "╯")
                    scale = button_scale if name in ("play", "exit") else 1
                    for offset, line in enumerate(box):
                        for half in range(scale):
                            screen_row = row + offset * scale + half
                            screen_col = (col + 1) // 2 if scale == 2 else col
                            mode = f"\033#{3 + half}" if scale == 2 else ""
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
                    scale = button_scale if name in ("play", "exit") else 1
                    for half in range(scale):
                        screen_row = row + half
                        screen_col = (col + 1) // 2 if scale == 2 else col
                        mode = f"\033#{3 + half}" if scale == 2 else ""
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
                    # Erase old cells on the same stagger as the normal fade-in.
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
            ripples = [ripple for ripple in ripples if now - ripple[2] < 0.65]
            if profile_effect is not None and effect_due:
                if (now - profile_effect[2]) * rate >= 0.55:
                    profile_effect = None
                border_dirty = True
            if had_ripples and effect_due:
                border_dirty = True
            if border_dirty:
                for point, (_, base) in border_cells.items():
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
                    strength = 0.0 if point in muted_cells else min(1.0, strength)
                    target = tuple(value + (255 - value) * strength for value in base)
                    if profile_effect is not None:
                        slot, operation, start = profile_effect
                        row, col, width, height = hit_bounds[f"slot-{slot}"]
                        if col <= point[1] < col + width and row <= point[0] < row + height:
                            progress = min(1.0, (now - start) * rate / 0.55)
                            sweep = (1 - (1 - progress) ** 3) * (width + 12) - 6
                            glow = max(0.0, 1 - abs(point[1] - col - sweep) / 6) * (1 - progress)
                            tint = (244, 145, 151) if operation == "delete" else (205, 245, 224)
                            target = tuple(a + (b - a) * glow for a, b in zip(target, tint))
                            if operation == "new":
                                fade = 1 - (1 - progress) ** 3
                                target = tuple(a + (b - a) * fade for a, b in zip(background, target))
                    border_targets[point] = target
                border_dirty = False
                border_moving = True
                next_effect = min(next_effect, now)

            if (border_moving or entrance) and (effect_due or not animate):
                amount = min(1.0, max(1 / 144, now - last_effect) * 22) if animate else 1.0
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
            if effect_due:
                last_effect = now
                next_effect = now + 1 / 144  # Independent from the slow star updates.
            if output:
                print("".join(output), end="", flush=True)

            deadlines = []
            if animate:
                deadlines.append(next_star)
                if entrance or ripples or border_moving or profile_effect is not None:
                    deadlines.append(next_effect)
            timeout = max(0.0, min(deadlines) - time.monotonic()) if deadlines else None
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
                    # Return to House without activating the highlighted save.
                    command = "house"
                elif k in ("enter", "space", " ", "\r", "\n"):
                    command = focused
                elif k in ("up", "left", "down", "right"):
                    direction = -1 if k in ("up", "left") else 1
                    target_profile = selected_profile + direction
                    cue = "map_switch1" if direction < 0 else "map_switch2"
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
                    focused = "exit" if focused == "play" else "play"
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
                    player.name = read("General/playername", default="Player")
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
                    if command == "new":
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
                    for row, line in enumerate(title_lines, title_row):
                        print(f"\033[{row};1H" + title_padding + line, end="")
                    print(f"\033[{frame_row};1H" + "\n".join(rendered), end="", flush=True)
                    entrance = False
                    pointer, hovered, pressed = None, None, None
                    ripples.clear()
                    profile_effect = (target_slot, command, time.monotonic()) if name is not None and animate else None
                    border_state = {point: color for point, (_, color) in border_cells.items()}
                    border_cache.clear()
                    border_targets = dict(border_state)
                    side_dirty = buttons_dirty = border_dirty = True
                    message = ""
            except (OSError, ValueError, KeyError) as error:
                if command in ("new", "rename", "delete"):
                    cls()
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
        key(mouse=False)
        game.goto = startup
        return
    if button_scale == 2:
        # The village and circle renderer use normal terminal cells.
        for row in range(play_row, play_row + 6):
            print(f"\033[{row};1H\033#5\033[2K", end="")
        normal_col = max(1, len(frame_padding) + 1 + (frame_width - 38) // 2)
        for col, width, label, color in ((normal_col, 24, "Play ⏎ / ␣", rgb(*palette[3])),
                                          (normal_col + 26, 12, "Exit" if from_house else "Exit ⎋", xc)):
            for offset, line in enumerate(("╭" + "─" * (width - 2) + "╮",
                                           "│" + label.center(width - 2) + "│",
                                           "╰" + "─" * (width - 2) + "╯")):
                print(f"\033[{play_row + offset};{col}H{color}{bold}{line}{reset}", end="", flush=True)
    enchant = random.choice(("shop_enchant1", "shop_enchant2"))
    duration = max(0.2, 1.1 / (rate * 1.5))
    village = village_art()
    with open("Scripts/tips.txt", "r", encoding="utf-8") as stream:
        tips = [line.strip() for line in stream if line.strip()]
    tip = random.choice(tips)
    village += f"\033[8;{max(1, (columns - len(tip)) // 2 + 1)}H{xf}{italic}{tip}{reset}"
    if animate and setting.effective_setting("menu_transitions"):
        # Build the destination once; a circular aperture reveals its real cells.
        cells = {(row, col): (" ", "\033[0m")
                 for row in range(1, terminal.lines + 1) for col in range(1, columns + 1)}
        row, col, style = 1, 1, "\033[0m"
        for token in re.findall(r"\x1b\[[0-9;]*[Hm]|[^\x1b]\ufe0f?", village):
            if token.startswith("\033["):
                if token.endswith("H"):
                    coordinates = token[2:-1].split(";")
                    row, col = int(coordinates[0] or 1), int(coordinates[1] or 1)
                elif token.endswith("m"):
                    style = token if token in ("\033[0m", "\033[m") else style + token
            elif token == "\n":
                row, col = row + 1, 1
            elif token == "\r":
                col = 1
            else:
                width = 2 if "\ufe0f" in token or unicodedata.east_asian_width(token[0]) in "WF" else 1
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
            # The previous outline is inside the aperture: restore its village cells.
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
                        bridge_row = row if left < old_left else row - 1
                        outline.update((bridge_row, col) for col in range(min(left, old_left), max(left, old_left) + 1))
                        bridge_row = row if right > old_right else row - 1
                        outline.update((bridge_row, col) for col in range(min(right, old_right), max(right, old_right) + 1))
                visible_outline = {(row, col) for row, col in outline
                                   if 1 <= row <= terminal.lines and 1 <= col <= columns}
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
