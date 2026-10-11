"""The House menu, illustration and profile transition."""
from Scripts.console_input import key
import math
import time
import re
import shutil
import unicodedata
import random

def house():
    from Scripts.Screens.character_screen import character
    from Scripts.Screens.inventory_screen import inventory
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.Settings.screen import settings
    from Scripts.Screens.launch_menu import launch_menu
    from Scripts.functions import (
        animations_enabled, bind, cls, game, getx, player,
        rgb, setting, sound, xlyellow,
    )

    # Start with a clean screen and the saved player.
    from_profiles = getattr(game, "profiles_to_house", False)
    game.profiles_to_house = False
    player.load()
    if not from_profiles:
        cls()
        draw_house_scene()

    buttons = [
        {"name": "Character", "text": random.choice(["Check what you're wearing!", "Crunch numbers, see stats!", "View everything there's to know!", "Check levels, XP and everything else...", "See what gear needs to be thrown out...", "Check your stats and level up.", "See what you've unlocked so far.", "Check your character's stats and gear!"]),
         "key": setting.open_character, "screen": character, "color": rgb(186, 243, 219)},
        {"name": "Inventory", "text": random.choice(["Check what you've got!", "See what gear you have!", "View your items and equipment!", "Check your inventory and gear!", "See what you've collected so far!", "Check your items and equipment.", "View your inventory and gear."]),
         "key": setting.open_inventory, "screen": inventory, "color": rgb(184, 172, 246)},
        {"name": "Settings", "text": random.choice(["Adjust your preferences!", "Change your controls and audio.", "View and change game settings.", "Adjust your controls, audio and more!", "Change your settings and preferences.", "View and adjust game settings."]),
         "key": setting.open_settings, "screen": settings, "color": rgb(254, 163, 98)},
        {"name": "Level guide", "text": random.choice(["A guide to help you level up.", "Tips for leveling your character.", "How to progress in the game."]), "key": "e", "screen": None, "color": xlyellow},
        {"name": "Switch profile", "text": random.choice(["Choose a save or start a new adventure.", "Select a different profile to play.", "Change your current profile.", "Bored of your save? Switch it up!"]), "key": "p", "screen": launch_menu, "color": rgb(122, 195, 230)},
    ]

    if player.level >= 100:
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
        # Shine only the digits that changed, without blocking keyboard input.
        now = time.time()
        current_minute = time.localtime(now)[:5]
        if current_minute != previous_minute:
            minute_shine = now
            if current_minute[:4] != previous_minute[:4]:
                hour_shine = now
            previous_minute = current_minute
        draw_house_clock(now, minute_shine, hour_shine)

        # Draw again only when the selected button changes.
        if redraw_buttons:
            draw_house_buttons(buttons, selected_button)
            redraw_buttons = False

        pressed = key(timeout=1 / 30 if animations_enabled() else max(0.01, 1 - time.time() % 1), mouse=False)
        if not isinstance(pressed, str):
            continue
        pressed = pressed.lower()

        # Go back to the village.
        if pressed in (bind.back, "esc", "left"):
            game.goto = mainmenu
            return

        # Only arrows move the selection. S still opens Settings.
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

        # Enter opens the selection. A shortcut opens its own button.
        button_to_open = None
        if pressed in ("enter", "space", " ", "right"):
            button_to_open = selected_button
        else:
            for number, button in enumerate(buttons):
                if pressed == button["key"]:
                    button_to_open = number
                    break

        # Keep the XP / level guide button as a placeholder.
        if button_to_open == 3:
            continue

        if button_to_open == 4:
            game.house_to_profiles = True

        if button_to_open is not None:
            sound("map_switch2")
            game.goto = buttons[button_to_open]["screen"]
            return

        # Keep the old developer XP shortcut.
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
        # Keep the other options readable, but let the selection shine.
        brightness = 1 if selected else 0.52
        border = button["color"] if selected else x7
        text_color = rgb(*(round(value * brightness) for value in pastel_colors[number]))
        shortcut = "[" + button["key"].upper() + "] "
        arrow_color = white if selected else rgb(110, 110, 110)
        # Each emoji occupies two terminal columns.
        label_width = len(shortcut) + 2 + 2 + 1 + len(button["name"])
        emoji = button.get("icon", emojis[number])
        description = textwrap.shorten(button["text"], width=47, placeholder="…")
        label = ((button["color"] if selected else text_color) + bold + shortcut + arrow_color + "→ "
                 + text_color + emoji + " " + button["name"] + " " * (47 - label_width))

        # Two rows of text, with the frame around them.
        print(f"""[{row};74H{border}╭─────────────────────────────────────────────────╮{reset}
[{row + 1};74H{border}│{reset} {label}{reset} {border}│{reset}
[{row + 2};74H{border}│{reset} {text_color}{description:<47}{reset} {border}│{reset}
[{row + 3};74H{border}╰─────────────────────────────────────────────────╯{reset}""", end="", flush=True)


def fade_into_house(picture):
    """Use the profile menu's staggered color fade, in reverse."""
    from Scripts.functions import animation_rate, animations_enabled, setting, reset

    columns, rows = shutil.get_terminal_size(fallback=(126, 36))
    cells = {}
    row, column, style = 1, 1, reset
    for part in re.findall(r"\x1b\[[0-9;]*[Hm]|[^\x1b]", picture):
        if part.startswith(chr(27)):
            if part.endswith("H"):
                row, column = map(int, part[2:-1].split(";"))
            else:
                style = part if part == reset else style + part
        elif part == "\n":
            row, column = row + 1, 1
        elif part == "\ufe0f":
            # Keep emoji presentation without advancing another terminal column.
            previous = (row, column - 2)
            if previous in cells:
                character, previous_style = cells[previous]
                cells[previous] = (character + part, previous_style)
        else:
            cells[row, column] = (part, style)
            width = 2 if unicodedata.east_asian_width(part) in ("W", "F") or part == "⚙" else 1
            if width == 2:
                cells[row, column + 1] = (None, style)
            column += width

    from Scripts.console_input import terminal_background
    background = terminal_background() or (0, 0, 0)
    animate = animations_enabled() and setting.effective_setting("menu_transitions")
    rate = max(0.1, animation_rate())
    started = time.monotonic()
    last_colors = {}
    while True:
        elapsed = (time.monotonic() - started) * rate
        output = []
        for row in range(1, rows + 1):
            for column in range(1, columns + 1):
                delay = 0.20 * (columns - column) / columns
                delay += 0.04 * (0.5 + 0.5 * math.sin(row * 0.35))
                local = max(0, min(1, (elapsed - delay) / 0.72)) if animate else 1
                if local <= 0:
                    continue
                fade = 1 - (1 - local) ** 3
                pulse = 0.18 * math.sin(local * math.pi) ** 4
                character, style = cells.get((row, column), (" ", reset))
                if character is None:
                    continue
                # Keep gray shading gray while fading the foreground and background.
                style = style.replace(chr(27) + "[37m", chr(27) + "[38;2;193;193;193m")
                style = style.replace(chr(27) + "[90m", chr(27) + "[38;2;128;128;128m")
                style = style.replace(chr(27) + "[47m", chr(27) + "[48;2;193;193;193m")
                faded_style = style
                for match in re.finditer(r"\x1b\[(38|48);2;(\d+);(\d+);(\d+)m", style):
                    values = tuple(map(int, match.group(2, 3, 4)))
                    color = [round(max(0, min(255, bg + (value - bg) * fade + (255 - value) * pulse)))
                             for bg, value in zip(background, values)]
                    replacement = chr(27) + "[" + match[1] + ";2;" + ";".join(map(str, color)) + "m"
                    faded_style = faded_style.replace(match[0], replacement)
                if last_colors.get((row, column)) != faded_style:
                    output.append(f"[{row};{column}H#5{faded_style}{character}{reset}")
                    last_colors[row, column] = faded_style
        if output:
            print("".join(output), end="", flush=True)
        if not animate or elapsed >= 0.96:
            break
        time.sleep(1 / 144)

    # Finish with the original terminal colors, including gray shading.
    print(picture, end="", flush=True)


def draw_house_scene():
    from Scripts.functions import (
        bind, bold, format_number, player, reset, rgb, visible_len,
        x2, x3, x4, x5, x7, x8, x9, xa, xb, xc, xd, xe, xf, xlorange, xlred, xlyellow, xba, xb0,
    )

    # Keep the original shading and change red to light yellow.
    print(f"""[3;8H[0m[38;2;255;198;105m█[0m[37m   [0m[38;2;255;198;105m█[0m[37m                        [0m[38;2;255;198;105m█[0m[37m                     [0m[38;2;255;198;105m[0m[38;2;255;198;105m [0m[0m[38;2;255;198;105m[0m[0m[37m      [0m
[4;8H[0m[38;2;255;198;105m[0m[90m[48;2;255;198;105m▄[0m[0m[38;2;255;198;105m[0m[38;2;255;198;105m▄▄▄█[0m[37m [0m[38;2;255;198;105m▄[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m▄[0m[37m [0m[38;2;255;198;105m█[0m[37m   [0m[38;2;255;198;105m█[0m[37m [0m[38;2;255;198;105m█▄[0m[90m[48;2;255;198;105m▄▄[0m[38;2;255;198;105m▄[0m[37m      [0m[38;2;255;198;105m█[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m▄[0m[37m [0m[38;2;255;198;105m▄[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m▄[0m[37m [0m[38;2;255;198;105m█[0m[37m   [0m[38;2;255;198;105m█[0m[37m [0m[38;2;255;198;105m▄[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m[0m[37m[0m[38;2;255;198;105m [0m[0m[37m[0m[0m[38;2;255;198;105m[0m[37m [0m[38;2;255;198;105m▄[0m[90m[48;2;255;198;105m▄▄▄[0m[38;2;255;198;105m▄[0m
[5;8H[0m[38;2;255;198;105m[0m[37m [0m[0m[38;2;255;198;105m[0m[90m▀▀▀[0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[90m▀[0m[37m  [0m[90m▀[0m[37m      [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[37m[48;2;255;198;105m▒[0m[37m   [0m[37m[48;2;255;198;105m▒[0m[37m [0m[90m▀[0m[90m[48;2;255;198;105m▄▄▄[0m[37m▄ [0m[37m[48;2;255;198;105m▒[0m[90m[48;2;255;198;105m▄▄▄▄[0m
[6;8H[0m[90m[47m▄▄▄▄[0m[90m▀[0m[37m [0m[90m▀[0m[90m[47m▄▄▄[0m[90m▀[0m[37m [0m[90m▀[0m[90m[47m▄▄▄[0m[90m▀[0m[37m [0m[90m[47m▄[0m[37m          [0m[90m[47m▄[0m[37m   [0m[90m[47m▄[0m[37m [0m[90m▀[0m[90m[47m▄▄▄[0m[90m▀[0m[37m [0m[90m▀[0m[90m[47m▄▄▄[0m[90m▀[0m[37m [0m[90m[47m▄▄▄▄[0m[90m▀[0m[37m [0m[90m▀[0m[90m[47m▄▄▄▄[0m""", end="", flush=True)

    # The sign identifies the current profile.
    name = "".join(character for character in player.name if character.isprintable())
    sign_name = ""
    sign_width = 0
    for character in name:
        width = 2 if unicodedata.east_asian_width(character) in ("W", "F") else 1
        if sign_width + width > 12:
            break
        sign_name += character
        sign_width += width
    sign = "<_" + sign_name + "_>"
    sign_width += 4
    sign_left = max(0, 7 - (sign_width - 1) // 2)
    sign_top = " " * (sign_left + 1) + "_" * (sign_width - 2)
    sign_text = " " * sign_left + sign

    # The caption sits in the upper border, like the name prompt.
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

    # Darken the scenery near the player, without erasing any of it.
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

    # Match the level colors used in the character menu.
    thresholds = (
        (0, x8), (5, x7), (10, xf), (15, x3), (20, x9), (25, xb),
        (30, x2), (35, xa), (40, xlorange), (45, xlyellow), (50, xe),
        (55, x5), (60, xd), (65, xlred), (70, xc), (75, x4),
        (80, rgb(184, 172, 246)), (85, rgb(254, 163, 98)),
        (90, rgb(186, 243, 219)), (95, rgb(255, 131, 101)),
        (100, rgb(227, 62, 57)),
    )
    character_color = x8
    for level, color in thresholds:
        if player.level >= level:
            character_color = color

    figure = (
        "   ██████", " ██      ██", " ██ •  • ██", " ██      ██",
        "   ██████", "     ██", "     ██    ██", "     ██  ██",
        "  ███████", "██   ██", "     ██", "     ██",
        "   ██  ██", " ██      ██",
    )

    # Draw only the solid parts so the fence and grass stay behind the player.
    for row, line in enumerate(figure, start=12):
        for column, character in enumerate(line, start=55):
            if character != " ":
                print(f"[{row};{column}H{character_color}{character}{reset}", end="")



    # These prompts change when you enter, not while choosing an option.
    heading = random.choice(("Available options:", "What's the plan?", "Pick your next bad idea:", "Things to press:"))
    hint = "↑ arrows do the choosing, enter confirms! ↓"
    back_text = random.choice(("Back to main menu", "Back to the village", "Back into the world"))
    back = "[" + bind.back.upper() + "] ← 🏠 " + back_text
    back_width = len(back) + 1
    # Use the character menu's EXP calculation, colors and filled background cells.
    from Scripts.Screens.character_screen import character_exp_progress
    mint = rgb(186, 243, 219)
    progress = character_exp_progress(player.level, player.xp, player.xpneeded, 30)
    level_line = (f"{mint}✧ Level{x8} · {xa}{bold}{player.level}{reset}{mint}/100{reset}"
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
            background = xba if index < filled else xb0
            digit = percentage[index] if index < len(percentage) else " "
            bar += background + xf + bold + digit
        exp_line = f"{mint}✚ {xf}{bold}EXP: {bar}{reset}"
        exp_note = (f"{mint}↑ {bold}{format_number(player.xp)}/{format_number(player.xpneeded)}{reset}"
                    f" {xf}XP to get level {player.level + 1}{reset}")
    info = (level_line, exp_line, exp_note)
    # One frame, with the lower edges gradually warming toward the exit.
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
        # Center by visible width so colors do not affect the alignment.
        space = max(0, 67 - visible_len(line))
        left = space // 2
        right = space - left
        print(f"[{row};3H{edge}│{' ' * left}{line}{' ' * right}{edge}│{reset}", end="")
    print(f"""[32;3H{edges[32]}│{' ' * 67}│{reset}
[33;3H{edges[33]}├{'─' * 67}┤{reset}
[34;3H{edges[34]}│ {xlred}{bold}{back}{reset}{' ' * (65 - back_width)}{edges[34]} │{reset}
[35;3H{edges[35]}╰{'─' * 67}╯{reset}""", end="", flush=True)
    # Keep the welcome text short, with room between each thought.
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
        text = welcome_lines[index] if index < len(welcome_lines) else ""
        ink = xf + bold if index == 0 else rgb(193, 195, 201)
        print(f"[{row};74H{x7}│ {ink}{text:<47}{reset}{x7} │{reset}", end="")
    print(f"[35;74H{x7}╰{'─' * 49}╯{reset}", end="", flush=True)
    draw_house_clock(time.time())


def draw_house_clock(now, minute_shine=None, hour_shine=None, *, top=16, left=39, post=True):
    from Scripts.functions import animations_enabled, bold, reset, rgb, shine, x7, xf

    local = time.localtime(now)
    fence = rgb(180, 170, 155)
    gray = tuple(map(int, x7[7:-1].split(";")))
    white = tuple(map(int, xf[7:-1].split(";")))

    # Ease between gray and white over each second instead of switching instantly.
    amount = (1 - math.cos(now * math.tau)) / 2 if animations_enabled() else 1
    colon = rgb(*(round(a + (b - a) * amount) for a, b in zip(gray, white)))
    hours = f"{xf}{bold}{local.tm_hour:02d}"
    minutes = f"{xf}{bold}{local.tm_min:02d}"
    if hour_shine is not None and 0 <= now - hour_shine < 1:
        hours = shine(f"{local.tm_hour:02d}", offset=now - hour_shine,
                      color=(255, 255, 255), start_color=white, bold=True, speed=1)
    if minute_shine is not None and 0 <= now - minute_shine < 1:
        minutes = shine(f"{local.tm_min:02d}", offset=now - minute_shine,
                        color=(255, 255, 255), start_color=white, bold=True, speed=1)
    clock = f"{hours}{colon}{bold}:{minutes}{colon}{bold}:{xf}{bold}{local.tm_sec:02d}"
    print(f"""[{top};{left}H{fence}╭──────────╮{reset}
[{top + 1};{left}H{fence}│ {clock}{reset}{fence} │{reset}
[{top + 2};{left}H{fence}{'╰─────┬────╯' if post else '╰──────────╯'}{reset}""", end="", flush=True)
    if post:
        print(f"[{top + 3};{left + 6}H{fence}│{reset}[{top + 4};{left + 6}H{fence}┴{reset}", end="", flush=True)
