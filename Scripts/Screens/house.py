from Scripts.console_input import key
import math
import time
import re
import shutil
import unicodedata
import random
from Scripts.Screens.terminal_frame import terminal_frame

def house():
    from Scripts.Screens.character_screen import character
    from Scripts.Screens.inventory_screen import inventory
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.Settings.screen import settings
    from Scripts.Screens.launch_menu import launch_menu
    from Scripts.functions import (
        CHARACTER_MAX_LEVEL, animations_enabled, bind, cls, convert_excess_xp,
        format_number, game, getx, player,
        rgb, setting, sound, xlyellow,
    )


    from_profiles = getattr(game, "profiles_to_house", False)
    game.profiles_to_house = False
    player.load()
    if not from_profiles:
        cls()
        draw_house_scene()

    buttons = [
        {"name": "Character", "text": random.choice(["Check what you're wearing!", "Crunch numbers, see stats!", "View everything there's to know!", "Check levels, XP and everything else...", "See what gear needs to be thrown out...", "Check your stats and level up.", "See what you've unlocked so far.", "Check your character's stats and gear!"]),
         "key": "c", "screen": character, "color": rgb(186, 243, 219)},
        {"name": "Inventory", "text": random.choice(["Check what you've got!", "See what gear you have!", "View your items and equipment!", "Check your inventory and gear!", "See what you've collected so far!", "Check your items and equipment.", "View your inventory and gear."]),
         "key": "i", "screen": inventory, "color": rgb(184, 172, 246)},
        {"name": "Settings", "text": random.choice(["Adjust your preferences!", "Change your controls and audio.", "View and change game settings.", "Adjust your controls, audio and more!", "Change your settings and preferences.", "View and adjust game settings."]),
         "key": "s", "screen": settings, "color": rgb(254, 163, 98)},
        {"name": "Level guide", "text": random.choice(["A guide to help you level up.", "Tips for leveling your character.", "How to progress in the game."]), "key": "e", "screen": None, "color": xlyellow},
        {"name": "Switch profile", "text": random.choice(["Choose a save or start a new adventure.", "Select a different profile to play.", "Change your current profile.", "Bored of your save? Switch it up!"]), "key": "p", "screen": launch_menu, "color": rgb(122, 195, 230)},
    ]

    if player.level >= CHARACTER_MAX_LEVEL:
        buttons[3]["name"] = "Convert excess XP"
        buttons[3]["text"] = random.choice(["Convert your extra XP into gold.", "Turn your excess XP into coins.", "Trade your extra XP for gold.", "Use revolutionary tech to get extra money!"])

    selected_button = 0
    redraw_buttons = True
    if from_profiles:
        import contextlib
        import io
        picture = io.StringIO()
        with contextlib.redirect_stdout(picture):
            draw_house_scene()
            draw_house_buttons(buttons, selected_button)
        fade_into_house(picture.getvalue())
        redraw_buttons = False

    previous_minute = time.localtime()[:5]
    minute_shine = hour_shine = None
    while True:

        now = time.time()
        current_minute = time.localtime(now)[:5]
        if current_minute != previous_minute:
            minute_shine = now
            if current_minute[:4] != previous_minute[:4]:
                hour_shine = now
            previous_minute = current_minute
        draw_house_clock(now, minute_shine, hour_shine)


        if redraw_buttons:
            with terminal_frame():
                draw_house_buttons(buttons, selected_button)
            redraw_buttons = False

        if animations_enabled():
            timeout = 1 / 30
        else:
            timeout = max(0.01, 1 - time.time() % 1)
        pressed = key(timeout=timeout, mouse=getattr(setting, "mouse_controls", False), hover=True)
        if isinstance(pressed, dict):
            event = pressed.get("event")
            x = pressed.get("x", -1)
            y = pressed.get("y", -1)
            if event == "down" and pressed.get("button") == "left" and 2 <= x < 71 and 32 <= y < 35:
                pressed = bind.back
            elif event == "wheel" and 73 <= x < 124 and 7 <= y < 27:
                if pressed.get('delta', 0) > 0:
                    pressed = 'up'
                else:
                    pressed = 'down'
            elif event in ("move", "down") and 73 <= x < 124 and 7 <= y < 27:
                button = (y - 7) // 4
                if button != selected_button:
                    selected_button = button
                    redraw_buttons = True
                if event == "down" and pressed.get("button") == "left":
                    pressed = buttons[button]["key"]
                else:
                    continue
            else:
                continue
        if not isinstance(pressed, str):
            continue
        pressed = pressed.lower()


        if pressed in (bind.back, "esc", "left"):
            sound("door2")
            game.goto = mainmenu
            return


        if pressed in ("up", "down"):
            if pressed == "up":
                selected_button -= 1
                sound("map_switch1")
            else:
                selected_button += 1
                sound("map_switch2")
            selected_button %= len(buttons)
            redraw_buttons = True
            continue


        button_to_open = None
        if pressed in ("enter", "space", " ", "right"):
            button_to_open = selected_button
        else:
            for number, button in enumerate(buttons):
                if pressed == button["key"]:
                    button_to_open = number
                    break


        if button_to_open == 3:
            if player.level < CHARACTER_MAX_LEVEL:
                sound("map_locked")
                continue
            selected_button = 3
            try:
                converted_xp, gold = convert_excess_xp()
            except (OSError, ValueError):
                buttons[3]["text"] = "Could not save conversion. Please try again."
                sound("error2")
            else:
                if converted_xp:
                    buttons[3]["text"] = f"{format_number(converted_xp)} XP → {format_number(gold)} gold."
                    tier = next((index for index, limit in enumerate((1500, 2500, 5000, 7500), 1)
                                 if converted_xp <= limit), 5)
                    sound(f"reward_{tier}")
                else:
                    buttons[3]["text"] = "No XP to convert yet."
                    sound("map_locked")
            redraw_buttons = True
            continue

        if button_to_open == 4:
            game.house_to_profiles = True

        if button_to_open is not None:
            sound("map_switch2")
            game.goto = buttons[button_to_open]["screen"]
            return


        if setting.debug_shortcuts and pressed == "x":
            amount = getx(34, 6, prompt="Enter XP to earn: ", expect="int")
            player.xp += amount
            player.save()
            game.goto = house
            return


def draw_house_buttons(buttons, selected_button):
    from Scripts.functions import bold, reset, rgb, x7
    import textwrap

    pastel_colors = ((200, 240, 221), (213, 204, 248),
                     (255, 212, 181), (255, 231, 171), (192, 226, 248))
    emojis = ("🧍", "🎒", "🔧", "💰" if buttons[3]["name"] == "Convert excess XP" else "📈", "👥")
    white = rgb(255, 255, 255)

    for number, button in enumerate(buttons):
        row = 8 + number * (5 if len(buttons) == 4 else 4)
        selected = number == selected_button

        if selected:
            brightness = 1
        else:
            brightness = 0.52
        if selected:
            border = button['color']
        else:
            border = x7
        text_color = rgb(*(round(value * brightness) for value in pastel_colors[number]))
        shortcut = "[" + button["key"].upper() + "] "
        if selected:
            arrow_color = white
        else:
            arrow_color = rgb(110, 110, 110)

        label_width = len(shortcut) + 2 + 2 + 1 + len(button["name"])
        emoji = button.get("icon", emojis[number])
        description = textwrap.shorten(button["text"], width=47, placeholder="…")
        label = ((button["color"] if selected else text_color) + bold + shortcut + arrow_color + "→ "
                 + text_color + emoji + " " + button["name"] + " " * (47 - label_width))


        print(f"""[{row};74H{border}╭─────────────────────────────────────────────────╮{reset}
[{row + 1};74H{border}│{reset} {label}{reset} {border}│{reset}
[{row + 2};74H{border}│{reset} {text_color}{description:<47}{reset} {border}│{reset}
[{row + 3};74H{border}╰─────────────────────────────────────────────────╯{reset}""", end="", flush=True)


def fade_into_house(picture):
    from Scripts.functions import animation_rate, animations_enabled, setting, reset

    columns, rows = shutil.get_terminal_size(fallback=(126, 36))
    cells = {}
    row, column, style = 1, 1, reset
    for part in re.findall(r"\x1b\[[0-9;]*[Hm]|[^\x1b]", picture):
        if part.startswith(chr(27)):
            if part.endswith("H"):
                row, column = map(int, part[2:-1].split(";"))
            else:
                if part == reset:
                    style = part
                else:
                    style = style + part
        elif part == "\n":
            row, column = row + 1, 1
        elif part == "\ufe0f":

            previous = (row, column - 2)
            if previous in cells:
                character, previous_style = cells[previous]
                cells[previous] = (character + part, previous_style)
        else:
            cells[row, column] = (part, style)
            if unicodedata.east_asian_width(part) in ('W', 'F') or part == '⚙':
                width = 2
            else:
                width = 1
            if width == 2:
                cells[row, column + 1] = (None, style)
            column += width

    from Scripts.console_input import terminal_background
    background = terminal_background() or (0, 0, 0)
    animate = animations_enabled() and setting.effective_setting("menu_transitions")
    rate = max(0.1, animation_rate())
    # Parse styles and spatial timing once, rather than once per cell/frame.
    styles = {}
    prepared = []
    for row in range(1, rows + 1):
        row_delay = 0.04 * (0.5 + 0.5 * math.sin(row * 0.35))
        for column in range(1, columns + 1):
            character, style = cells.get((row, column), (" ", reset))
            if character is None:
                continue
            if style not in styles:
                normalized = style.replace("\x1b[37m", "\x1b[38;2;193;193;193m")
                normalized = normalized.replace("\x1b[90m", "\x1b[38;2;128;128;128m")
                normalized = normalized.replace("\x1b[47m", "\x1b[48;2;193;193;193m")
                colors = tuple(
                    (match[0], match[1], tuple(map(int, match.group(2, 3, 4))))
                    for match in re.finditer(r"\x1b\[(38|48);2;(\d+);(\d+);(\d+)m", normalized))
                styles[style] = (normalized, colors)
            prepared.append((row, column, character, styles[style],
                             0.20 * (columns - column) / columns + row_delay))
    started = time.monotonic()
    last_colors = {}
    while True:
        elapsed = (time.monotonic() - started) * rate
        output = []
        pending = []
        for row, column, character, style_data, delay in prepared:
            local = max(0, min(1, (elapsed - delay) / 0.72)) if animate else 1
            if local < 1:
                pending.append((row, column, character, style_data, delay))
            if local <= 0:
                continue
            fade = 1 - (1 - local) ** 3
            pulse = 0.18 * math.sin(local * math.pi) ** 4
            faded_style, colors = style_data
            for original, mode, values in colors:
                color = [round(max(0, min(255, bg + (value - bg) * fade + (255 - value) * pulse)))
                         for bg, value in zip(background, values)]
                replacement = "\x1b[" + mode + ";2;" + ";".join(map(str, color)) + "m"
                faded_style = faded_style.replace(original, replacement)
            if last_colors.get((row, column)) != faded_style:
                output.append(f"\x1b[{row};{column}H\x1b#5{faded_style}{character}{reset}")
                last_colors[row, column] = faded_style
        prepared = pending
        if output:
            print("".join(output), end="", flush=True)
        if not animate or elapsed >= 0.96:
            break
        time.sleep(1 / 144)


    print(picture, end="", flush=True)


def draw_house_scene():
    from Scripts.functions import (
        bind, bold, format_number, player, reset, rgb, visible_len,
        x2, x3, x4, x5, x7, x8, x9, xa, xb, xc, xd, xe, xf, xlorange, xlred, xlyellow, xba, xb0,
    )


    print(f"""[3;8H[0m[38;2;255;198;105m█[0m[37m   [0m[38;2;255;198;105m█[0m[37m                        [0m[38;2;255;198;105m█[0m[37m                     [0m[38;2;255;198;105m[0m[38;2;255;198;105m [0m[0m[38;2;255;198;105m[0m[0m[37m      [0m
[4;8H[0m[38;2;255;198;105m[0m[90m[48;2;255;198;105m▄[0m[0m[38;2;255;198;105m[0m[38;2;255;198;105m▄▄▄█[0m[37m [0m[38;2;255;198;105m▄[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m▄[0m[37m [0m[38;2;255;198;105m█[0m[37m   [0m[38;2;255;198;105m█[0m[37m [0m[38;2;255;198;105m█▄[0m[90m[48;2;255;198;105m▄▄[0m[38;2;255;198;105m▄[0m[37m      [0m[38;2;255;198;105m█[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m▄[0m[37m [0m[38;2;255;198;105m▄[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m▄[0m[37m [0m[38;2;255;198;105m█[0m[37m   [0m[38;2;255;198;105m█[0m[37m [0m[38;2;255;198;105m▄[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m[0m[37m[0m[38;2;255;198;105m [0m[0m[37m[0m[0m[38;2;255;198;105m[0m[37m [0m[38;2;255;198;105m▄[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m▄[0m
[5;8H[0m[38;2;255;198;105m[0m[37m [0m[0m[38;2;255;198;105m[0m[90m▀▀▀[0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[90m▀[0m[37m  [0m[90m▀[0m[37m      [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[90m▀[0m[90m[48;2;255;198;105m▄▄▄[0m[37m▄ [0m[37m[48;2;255;198;105m▒[0m[90m[48;2;255;198;105m▄▄▄▄[0m
[6;8H[0m[90m[47m▄▄▄▄[0m[90m▀[0m[37m [0m[90m▀[0m[90m[47m▄▄▄[0m[90m▀[0m[37m [0m[90m▀[0m[90m[47m▄▄▄[0m[90m▀[0m[37m [0m[90m[47m▄[0m[37m          [0m[90m[47m▄[0m[37m   [0m[90m[47m▄[0m[37m [0m[90m▀[0m[90m[47m▄▄▄[0m[90m▀[0m[37m [0m[90m▀[0m[90m[47m▄▄▄[0m[90m▀[0m[37m [0m[90m[47m▄▄▄▄[0m[90m▀[0m[37m [0m[90m▀[0m[90m[47m▄▄▄▄[0m""", end="", flush=True)


    name = "".join(character for character in player.name if character.isprintable())
    sign_name = ""
    sign_width = 0
    for character in name:
        if unicodedata.east_asian_width(character) in ('W', 'F'):
            width = 2
        else:
            width = 1
        if sign_width + width > 12:
            break
        sign_name += character
        sign_width += width
    sign = "<_" + sign_name + "_>"
    sign_width += 4
    sign_left = max(0, 7 - (sign_width - 1) // 2)
    sign_top = " " * (sign_left + 1) + "_" * (sign_width - 2)
    sign_text = " " * sign_left + sign


    house_art = f"""[8;3H{x7}╭{'─' * 67}╮{reset}
[9;3H{x7}│                                                                   │{reset}
[10;3H{x7}│                                                                   │{reset}
[11;3H{x7}│ [38;2;176;180;187m            )                                                    {x7} │{reset}
[12;3H{x7}│ [38;2;176;180;187m         ([38;2;177;116;105m _  [38;2;198;139;124m _._                                               {x7} │{reset}
[13;3H{x7}│ [38;2;198;139;124m          [38;2;177;116;105m|_|-[38;2;198;139;124m'_~_`-._                                           {x7} │{reset}
[14;3H{x7}│ [38;2;198;139;124m       _.-'-_~_-~_-~-_`-._                                       {x7} │{reset}
[15;3H{x7}│ [38;2;198;139;124m   _.-'_~-_~-_-~-_~_~-_~-_`-._                                   {x7} │{reset}
[16;3H{x7}│ [38;2;198;139;124m  ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~                                  {x7} │{reset}
[17;3H{x7}│ [38;2;220;207;184m    |  [38;2;248;219;148m[][38;2;220;207;184m  [38;2;248;219;148m[][38;2;220;207;184m   [38;2;248;219;148m[][38;2;220;207;184m   [38;2;248;219;148m[][38;2;220;207;184m  [38;2;248;219;148m[][38;2;220;207;184m |                                    {x7} │{reset}
[18;3H{x7}│ [38;2;75;78;84mjgs[38;2;220;207;184m |          [38;2;180;143;109m __ [38;2;220;207;184m   ___   |                                    {x7} │{reset}
[19;3H{x7}│ [38;2;220;207;184m  ._|  [38;2;248;219;148m[][38;2;220;207;184m  [38;2;248;219;148m[][38;2;220;207;184m  [38;2;180;143;109m| .|[38;2;220;207;184m  [38;2;248;219;148m[___][38;2;220;207;184m [38;2;180;170;155m |_._._._._._._._._._._._._._._._._.  {x7} │{reset}
[20;3H{x7}│ [38;2;220;207;184m  |=|________[38;2;144;188;149m()[38;2;180;143;109m|__|[38;2;144;188;149m()[38;2;220;207;184m______[38;2;180;170;155m_|=|=|=|=|=|=|=|=|=|=|=|=|=|=|=|=|=|  {x7} │{reset}
[21;3H{x7}│ [38;2;144;188;149m^^^^^^^^^^^^^^^ [38;2;172;180;188m===[38;2;144;188;149m ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^{x7} │{reset}
[22;3H{x7}│ [38;2;218;183;135m{sign_top:<17}[38;2;172;180;188m===                                             {x7} │{reset}
[23;3H{x7}│ [38;2;218;183;135m{sign_text}{' ' * (19 - sign_left - sign_width)}[38;2;172;180;188m===                                           {x7} │{reset}
[24;3H{x7}│ [38;2;218;183;135m      ^|^             [38;2;172;180;188m===                                        {x7} │{reset}
[25;3H{x7}│ [38;2;218;183;135m       |                 [38;2;172;180;188m===                                     {x7} │{reset}
[26;3H{x7}│ [38;2;218;183;135m                                                                 {x7} │{reset}
[27;3H{x7}├───────────────────────────────────────────────────────────────────┤{reset}"""


    row, column = 1, 1
    ink = (220, 207, 184)
    output = []
    for part in re.findall(r"\x1b\[[0-9;]*[Hm]|[^\x1b]", house_art):
        if part.startswith(chr(27)):
            output.append(part)
            if part.endswith("H"):
                row, column = map(int, part[2:-1].split(";"))
            elif part.startswith(chr(27) + "[38;2;"):
                ink = tuple(map(int, part[7:-1].split(";")))
        elif part == "\n":
            output.append(part)
            row, column = row + 1, 1
        else:
            if 12 <= row <= 25 and 48 <= column <= 67 and part != " ":
                distance = math.hypot((column - 61) / 10, (row - 19) / 9)
                brightness = 1 - 0.65 * max(0, 1 - distance)
                output.append(rgb(*(round(value * brightness) for value in ink)) + part + rgb(*ink))
            else:
                output.append(part)
            column += 1
    print("".join(output), end="", flush=True)


    from Scripts.player_colors import color_values, portrait_colors

    figure = (
        "   ██████", " ██      ██", " ██ •  • ██", " ██      ██",
        "   ██████", "     ██", "     ██    ██", "     ██  ██",
        "  ███████", "██   ██", "     ██", "     ██",
        "   ██  ██", " ██      ██",
    )


    for row, (line, figure_ink) in enumerate(zip(figure, portrait_colors(player, len(figure))), start=12):
        for column, character in enumerate(line, start=55):
            if character != " ":
                print(f"[{row};{column}H{figure_ink}{character}{reset}", end="")


    heading = random.choice(("Available options:", "What's the plan?", "Pick your next bad idea:", "Things to press:"))
    hint = "↑ arrows do the choosing, enter confirms! ↓"
    back_text = random.choice(("Back to main menu", "Back to the village", "Back into the world"))
    back = "[" + bind.back.upper() + "] ← 🏠 " + back_text
    back_width = len(back) + 1

    from Scripts.Screens.character_screen import character_exp_progress
    from Scripts.functions import rgback
    player_values = color_values(player)
    character_color = rgb(*player_values)
    player_bar = rgback(*player_values)
    player_bar_dark = rgback(*(round(value * .22) for value in player_values))
    mint = rgb(186, 243, 219)
    progress = character_exp_progress(player.level, player.xp, player.xpneeded, 30)
    level_line = (f"{character_color}✧ Level{x8} · {character_color}{bold}{player.level}{reset}{character_color}/100{reset}"
                  f"   {xlyellow}◈ Gold{x8} · {xf}{bold}{format_number(player.money)}{reset}"
                  f"   {rgb(192, 226, 248)}✦ Magic dust{x8} · {xf}{bold}{format_number(player.dust)}{reset}")
    if progress is None:
        max_note = "XP full. No more levels. Plenty more battles."
        exp_line = ""
        exp_note = f"{xf}[3m{max_note}[23m{reset}"
    else:
        percent, filled = progress
        percentage = f"{percent}%"
        bar = ""
        for index in range(30):
            if index < filled:
                background = player_bar
            else:
                background = player_bar_dark
            if index < len(percentage):
                digit = percentage[index]
            else:
                digit = ' '
            bar += background + xf + bold + digit
        exp_line = f"{character_color}✚ {xf}{bold}EXP: {bar}{reset}"
        exp_note = (f"{character_color}↑ {bold}{format_number(player.xp)}/{format_number(player.xpneeded)}{reset}"
                    f" {xf}XP to get level {player.level + 1}{reset}")
    info = (level_line, exp_line, exp_note)

    gray = tuple(map(int, x7[7:-1].split(";")))
    red = tuple(map(int, xc[7:-1].split(";")))
    edges = {}
    for row in range(27, 36):
        amount = (row - 27) / 8
        edges[row] = rgb(*(round(a + (b - a) * amount) for a, b in zip(gray, red)))
    print(f"""[5;74H{xf}{bold}{heading}{reset}
[6;74H{x7}↑ [3m{hint[2:-2]}[23m ↓{reset}
[28;3H{edges[28]}│{' ' * 67}│{reset}""", end="")
    for row, line in enumerate(info, start=29):
        edge = edges[row]

        space = max(0, 67 - visible_len(line))
        left = space // 2
        right = space - left
        print(f"[{row};3H{edge}│{' ' * left}{line}{' ' * right}{edge}│{reset}", end="")
    print(f"""[32;3H{edges[32]}│{' ' * 67}│{reset}
[33;3H{edges[33]}├{'─' * 67}┤{reset}
[34;3H{edges[34]}│ {xlred}{bold}{back}{reset}{' ' * (65 - back_width)}{edges[34]} │{reset}
[35;3H{edges[35]}╰{'─' * 67}╯{reset}""", end="", flush=True)

    import textwrap
    welcome = random.choice((
        ("Welcome to your house!", "Your character, gear and settings live here.",
         "Use the arrows and Enter, or an option's key."),
        ("Home between battles.", "Rest here and prepare for your next battle.",
         "Pick an option with arrows and Enter, or its key."),
        ("Welcome back to your house!", "Rest, check your gear and plan your next battle.",
         "Arrows choose, Enter opens. Shortcuts work too."),
    ))
    title, summary, hint = welcome
    summary_lines = textwrap.wrap(summary, width=47)
    hint_lines = textwrap.wrap(hint, width=47)
    welcome_lines = [title, ""] + summary_lines
    if len(welcome_lines) + len(hint_lines) < 6:
        welcome_lines.append("")
    welcome_lines.extend(hint_lines)
    print(f"[28;74H{x7}╭{'─' * 49}╮{reset}", end="")
    for row in range(29, 35):
        index = row - 29
        if index < len(welcome_lines):
            text = welcome_lines[index]
        else:
            text = ''
        if index == 0:
            ink = xf + bold
        else:
            ink = rgb(193, 195, 201)
        print(f"[{row};74H{x7}│ {ink}{text:<47}{reset}{x7} │{reset}", end="")
    print(f"[35;74H{x7}╰{'─' * 49}╯{reset}", end="", flush=True)
    draw_house_clock(time.time())


def draw_house_clock(now, minute_shine=None, hour_shine=None, *, top=16, left=39, post=True):
    from Scripts.functions import animations_enabled, bold, clock_uses_12_hours, reset, rgb, shine, x7, xf

    local = time.localtime(now)
    fence = rgb(180, 170, 155)
    gray = tuple(map(int, x7[7:-1].split(";")))
    white = tuple(map(int, xf[7:-1].split(";")))


    if animations_enabled():
        amount = (1 - math.cos(now * math.tau)) / 2
    else:
        amount = 1
    colon = rgb(*(round(a + (b - a) * amount) for a, b in zip(gray, white)))
    twelve_hour = clock_uses_12_hours()
    hour = (local.tm_hour % 12 or 12) if twelve_hour else local.tm_hour
    hours = f"{xf}{bold}{hour:02d}"
    minutes = f"{xf}{bold}{local.tm_min:02d}"
    if hour_shine is not None and 0 <= now - hour_shine < 1:
        hours = shine(f"{hour:02d}", offset=now - hour_shine,
                      color=(255, 255, 255), start_color=white, bold=True, speed=1)
    if minute_shine is not None and 0 <= now - minute_shine < 1:
        minutes = shine(f"{local.tm_min:02d}", offset=now - minute_shine,
                        color=(255, 255, 255), start_color=white, bold=True, speed=1)
    clock = f"{hours}{colon}{bold}:{minutes}{colon}{bold}:{xf}{bold}{local.tm_sec:02d}"
    if twelve_hour:
        clock += f" {'AM' if local.tm_hour < 12 else 'PM'}"
    width = 13 if twelve_hour else 10
    stem = (width + 2) // 2
    bottom = "─" * (stem - 1) + "┬" + "─" * (width - stem) if post else "─" * width
    print(f"""[{top};{left}H{fence}╭{'─' * width}╮{reset}
[{top + 1};{left}H{fence}│ {clock}{reset}{fence} │{reset}
[{top + 2};{left}H{fence}╰{bottom}╯{reset}""", end="", flush=True)
    if post:
        print(f"[{top + 3};{left + stem}H{fence}│{reset}[{top + 4};{left + stem}H{fence}┴{reset}", end="", flush=True)
