from Scripts.console_input import key
import math
import random
import re
import shutil
import sys
import time
import unicodedata
from Scripts.Screens.terminal_frame import terminal_frame


def village_art():
    from Scripts.functions import (
        bold, italic, reset, rgb, unbold, x3, x5, x7, x8, x9, xa, xb, xd, xe, xf, xlorange,
    )


    art = f"""
    [10;4H{xlorange}                                                      _│=│__________
    [11;4H{xlorange}                                                     /              \\
    [12;4H                            {x9}{italic}{bold}[2]{unbold}{x9}⤵️{unbold}                   {xlorange}/ {rgb(255,202,102)}{bold}{italic}[1]{reset}{rgb(255,202,102)}{italic} Your House{unbold}{xlorange} \\   {xd}      │>>>
    [13;4H{x9}                         {italic}Blacksmith{unbold}{xlorange}                /__________________\\{unbold}  {xd}      │ 
    [14;4H{x3}                        ____________ .' '.   {xlorange}       ││  ││ /--\\ ││  ││ {unbold}      {xd} / \\     {x5}{bold}{italic}[3]{unbold}{x5}⤵️{reset}         
    [15;4H{x3}                       //// ////// /V_.-._\\  {xlorange}       ││[]││ │ .│ ││[]││ {unbold}      {xd}/___\\ {x5}{italic}Viewpoint{reset}             
    [16;4H{x3}                      // /// // ///==\\ u │.  {xlorange}       ││__││_│__│_││__││ {unbold}      {xd}│ u │_ _ _ _ _ _    
    [17;4H{x3}                     ///////-\\////====\\==│{x7}:::::::::::::::::::::::::::::::::::{xd}│u u│ U U U U U     
    [18;4H{x3}                     │----/\\u │--│++++│..│{x7}'''''''''''{x7}::::::::::::::{x7}''''''''''{xd}│+++│+-+-+-+-+-+    
    [19;4H{x3}                     │u u│u │ │u ││││││..│     {xa}\\│/{x7}      {x7}'::::::::'   {xa}\\│/{x7}     {xd}│===│>=== _ _ ==    
    [20;4H{x3}                     │===│  │u│==│++++│==│ {xa}\\│/          {x7}.::::::::.{xa}\\│/{x7}        {xd}│ T │....│ V │..    
    [21;4H{x3}                     │u u│u │ │u ││HH││         {xa}\\│/{x7}    {x7}.::::::::::.            {xa}\\│/                       
    [22;4H{x3}                     │===│_.│u│_.│+HH+│{x8}_              {x7}.::::::::::::.       {xa}\\│/{x7}   {x8} _                  
    [23;4H{xe}                                    {x8}__(_)___  {xa}\\│/{x7}    {x7}.::::::::::::::.        {x8} ___(_)__               
    [24;1H{x8}--------------------------------------/  / \\  /│       {x7}.:::::;;;:::;;:::.       {x8}│\\  / \\  \\------------------------------------   
    [25;1H{x8}_____________________________________/_______/ │      {x7}.::::::;;:::::;;:::.      {x8}│ \\_______\\___________________________________{x7}   
    [26;1H{x8}   │     │       │     │       │     [===  =] /│    {x7} .:::::;;;::::::;;;:::.     {x8}│\\ [==  = ]   │       │       │       │   │   {x7}   
    [27;1H{x8}___│_____│_______│_____│_______│_____[ = == ]/ │    {x7}.:::::;;;:::::::;;;::::.    {x8}│ \\[ ===  ]___│_______│_______│_______│___│___{x7}   
    [28;1H{x8}│       │     │       │     │       │[  === ] /│   {x7}.:::::;;;::::::::;;;:::::.   {x8}│\\ [=  ===] │       │       │       │   │     {x7}   
    [29;1H{x8}│_______│_____│_______│_____│_______│[== = =]/ │  {x7}.:::::;;;::::::::::;;;:::::.  {x8}│ \\[ ==  =]_│_______│_______│_______│___│_____{x7}   
    [30;1H{x8}    │     │       │     │       │    [ == = ] /│ {x7}.::::::;;:::::::::::;;;::::::. {x8}│\\ [== == ]      │       │       │           │{x7}   
    [31;1H{x8}____│_____│_______│_____│_______│____[=  == ]/ │{x7}.::::::;;:::::::::::::;;;::::::.{x8}│ \\[  === ]______│_______│_______│___________│{x7}   
    [32;1H{x8}      │     │       │     │       │  [ === =] /{x7}.::::::;;::::::::::::::;;;:::::::.{x8}\\ [===  =]   │       │       │       │   │   {x9}
    [33;1H{x8}______│_____│_______│_____│_______│__[ == ==]/{x7}.::::::;;; {xf}{bold}[B] to battle{reset}{x7} ;;;:::::::.{x8}\\[=  == ]___│_______│_______│_______│___│__{reset}
    """

    # keep the drawing in place while giving each material its own color.
    from Scripts.Screens.launch_menu import STARTUP_TITLE_LINES, profile_title_colors
    from Scripts.functions import rgback, visible_len, setting
    output = []
    hour = time.localtime().tm_hour
    if setting.menu_background_decoration and (hour >= 18 or hour < 7):
        columns = shutil.get_terminal_size(fallback=(126, 36)).columns
        middle = columns // 2
        # these rows stay clear of the title, tip and village drawing.
        rows = (1, 7, 9)
        left_positions = []
        right_positions = []
        for row in rows:
            left_positions.extend((row, column) for column in range(1, middle + 1))
            right_positions.extend((row, column) for column in range(middle + 1, columns + 1))

        left_count = min(28, len(left_positions))
        right_count = min(27, len(right_positions))
        stars = random.sample(left_positions, left_count) + random.sample(right_positions, right_count)
        for row, column in stars:
            shade = random.randint(155, 205)
            output.append(f"[{row};{column}H{rgb(shade, shade, shade)}{random.choice(('⁺', '⋆', '₊'))}{reset}")
    for line in art.splitlines():
        position = re.search(r"\[(\d+);(\d+)H", line)
        if not position:
            continue
        row, left = map(int, position.groups())
        text = re.sub(r"\[[0-9;]*m", "", line[position.end():])
        # clear the old labels; the controls below use one consistent style.
        for label in ("[2]⤵️", "Blacksmith", "[1] Your House", "[3]⤵️", "Viewpoint"):
            text = text.replace(label, " " * visible_len(label))
        if row == 33:
            text = text.replace("[B] to battle", " " * 13)
        output.append(f"[{row};{left}H")
        grass_columns = set()
        if 19 <= row <= 23:
            for grass in re.finditer(r"\\│/", text):
                grass_columns.update(range(left + grass.start(), left + grass.end()))
        for column, character in enumerate(text, left):
            color = (148, 143, 133)
            if row >= 23:
                if (column < 48 or column > 80):
                    # small, repeatable variations avoid flickering stones.
                    shade = ((row // 2 + column // 8) % 3 - 1) * 2
                    color = tuple(value + shade for value in (108, 112, 119))
                else:
                    shade = ((row + column * 3) % 5 - 2) * 5
                    color = tuple(value + shade for value in (163, 153, 135))
            elif 10 <= row <= 16 and 55 <= column <= 74:
                # house: terracotta roof and cream walls.
                roof = (202, 139, 117)
                wall = (218, 204, 179)
                if row <= 13:
                    color = roof
                else:
                    color = wall
            elif 14 <= row <= 22 and 25 <= column <= 46:
                # blacksmith: slate roof and the same cream walls.
                roof = (137, 172, 184)
                wall = (218, 204, 179)
                on_roof = (row <= 15 or (row == 16 and column <= 41)
                           or (row == 17 and column <= 42)
                           or (row == 18 and column in (30, 31)))
                if on_roof:
                    color = roof
                else:
                    color = wall
            elif 12 <= row <= 20 and 81 <= column <= 96:
                # viewpoint: lavender roof and the same cream walls.
                roof = (180, 153, 193)
                wall = (218, 204, 179)
                if row <= 15:
                    color = roof
                else:
                    color = wall
            if column in grass_columns:
                color = (132, 184, 129)
            output.append(rgb(*color) + character)
        output.append(reset)

    # use exactly the startup profile logo, centered above the village.
    title_accent, title_background = profile_title_colors()
    logo_colors = {0: "", 34: rgb(*title_accent), 94: rgb(*title_accent),
                   37: rgb(193, 193, 193), 97: rgb(242, 242, 242), 44: rgback(*title_background)}
    width = max(visible_len(line) for line in STARTUP_TITLE_LINES)
    left = max(1, (shutil.get_terminal_size(fallback=(126, 36)).columns - width) // 2 + 1)
    for row, line in enumerate(STARTUP_TITLE_LINES, 2):
        line = re.sub(r"\[([0-9;]*)m",
                      lambda match: reset + "".join(logo_colors.get(int(code or 0), "")
                                                    for code in match[1].split(";")), line)
        output.append(f"[{row};{left}H{line}{reset}")

    # small flower beds beside the path below the house.
    for column, petals in ((54, (227, 159, 184)), (76, (213, 177, 229))):
        output.append(f"[19;{column}H{rgb(*petals)}✿{reset}"
                      f"[20;{column}H{rgb(139, 182, 128)}│{reset}")

    # shortcuts stay on their buildings without the old emoji arrows.
    for row, column, label, color in (
        (12, 57, "[1] → Your House", (255, 218, 146)),
        (12, 28, "[2] → Blacksmith", (168, 211, 232)),
        (14, 89, "[3] → Viewpoint", (214, 181, 236)),
    ):
        output.append(f"[{row};{column}H{rgb(*color)}{bold}{label}{reset}")
    output.append(f"[33;58H{rgb(255, 155, 153)}{bold}[B] → Battle{reset}")
    return "".join(output)


def circle_reveal_scene(scene, destination_music="night_3"):
    from Scripts.functions import (
        animation_rate, animations_enabled, cls, reset, rgb, setting, sound,
    )

    columns, rows = shutil.get_terminal_size(fallback=(126, 36))
    duration = max(0.2, 1.1 / (max(0.1, animation_rate()) * 1.5))
    enchant = random.choice(("shop_enchant1", "shop_enchant2"))
    sound(enchant, wait=True)
    sound(f"CROSSFADE {destination_music} {max(0.9, duration):.3f}")

    animate = animations_enabled() and setting.effective_setting("menu_transitions")
    if not animate:
        cls()
        print(scene, end="", flush=True)
        return

    # terminals do not expose opacity for text that has already been painted.
    # clear the outgoing screen in short, center-out bands while its original
    # dec row modes are still active; this gives the text a soft dissolve before
    # switching those rows back to normal width for the circle reveal.
    new_fade_bands = []
    for listed_first_row in range(1, rows + 1, 4):
        new_fade_bands.append(list(range(listed_first_row, min(listed_first_row + 4, rows + 1))))
    fade_bands = new_fade_bands
    screen_center = (rows + 1) / 2
    fade_bands.sort(key=lambda band: abs((band[0] + band[-1]) / 2 - screen_center))
    fade_duration = max(0.12, min(0.24, 0.20 / max(0.1, animation_rate())))
    for index, band in enumerate(fade_bands):
        clear_rows = "".join(
            f"\x1b[{line};1H\x1b[2K" for line in band
        )
        print(f"\x1b[0m{clear_rows}", end="", flush=True)
        if index + 1 < len(fade_bands):
            time.sleep(fade_duration / max(1, len(fade_bands) - 1))

    # dec line modes are terminal state, not part of the drawn characters. a
    # previous screen may have left rows in double-width or double-height mode;
    # the cell-by-cell reveal cannot inherit those modes without distorting the
    # village. restore every row before writing any part of the next scene.
    normal_rows = "".join(
        f"\x1b[{line};1H\x1b#5" for line in range(1, rows + 1)
    )
    print(f"\x1b[0m{normal_rows}\x1b[1;1H", end="", flush=True)

    new_cells = {}
    for listed_row in range(1, rows + 1):
        for listed_column in range(1, columns + 1):
            new_cells[(listed_row, listed_column)] = (' ', reset)
    cells = new_cells
    row = column = 1
    style = reset
    tokens = re.findall(r"\x1b\[[0-9;?]*[A-Za-z]|\x1b#[3456]|[^\x1b]", scene)
    for token in tokens:
        if token.startswith("\x1b["):
            if token.endswith("H"):
                coordinates = token[2:-1].split(";")
                row = int(coordinates[0] or 1)
                if len(coordinates) > 1:
                    column = int(coordinates[1] or 1)
                else:
                    column = 1
            elif token.endswith("m"):
                if token in ('\x1b[0m', '\x1b[m'):
                    style = reset
                else:
                    style = style + token
            continue
        if token.startswith("\x1b#"):
            continue
        if token == "\n":
            row, column = row + 1, 1
            continue
        if token == "\r":
            column = 1
            continue
        if token in ("\ufe0e", "\ufe0f"):
            previous_column = column - 1
            if (row, previous_column) not in cells:
                previous_column -= 1
            if (row, previous_column) in cells:
                glyph, glyph_style = cells[row, previous_column]
                cells[row, previous_column] = (glyph + token, glyph_style)
            continue
        if unicodedata.east_asian_width(token) in ('W', 'F'):
            char_width = 2
        else:
            char_width = 1
        if 1 <= row <= rows and 1 <= column <= columns:
            cells[row, column] = (token, style)
            if char_width == 2 and column < columns:
                cells[row, column + 1] = (None, style)
        column += char_width

    center_x, center_y = (columns + 1) / 2, (rows + 1) / 2
    reveal = sorted(
        (math.hypot(column - center_x, (row - center_y) * 2), row, column, char, style)
        for (row, column), (char, style) in cells.items()
    )
    if reveal:
        radius_max = reveal[-1][0]
    else:
        radius_max = 0
    transition_start = time.monotonic()
    index = 0
    previous_outline = set()
    box_connections = {
        0: "─", 1: "│", 2: "─", 3: "╰", 4: "│", 5: "│", 6: "╭", 7: "├",
        8: "─", 9: "╯", 10: "─", 11: "┴", 12: "╮", 13: "┤", 14: "┬", 15: "┼",
    }
    while index < len(reveal):
        progress = min(1.0, (time.monotonic() - transition_start) / duration)
        eased = progress ** 3 * (10 - 15 * progress + 6 * progress ** 2)
        radius = radius_max * eased
        output = []
        for old_row, old_column in previous_outline:
            char, old_style = cells[old_row, old_column]
            if char is None and old_column > 1:
                char, old_style = cells[old_row, old_column - 1]
                old_column -= 1
            output.append(f"\x1b[{old_row};{old_column}H" + old_style + char + reset)
        while index < len(reveal) and reveal[index][0] <= radius:
            _, reveal_row, reveal_column, char, cell_style = reveal[index]
            if char is not None:
                output.append(f"\x1b[{reveal_row};{reveal_column}H" + cell_style + char + reset)
            index += 1

        outline = set()
        if progress < 1 and radius >= 1:
            spans = {}
            for span_row in range(
                math.ceil(center_y - radius / 2),
                math.floor(center_y + radius / 2) + 1,
            ):
                half_width = math.sqrt(max(0, radius ** 2 - ((span_row - center_y) * 2) ** 2))
                left, right = math.ceil(center_x - half_width), math.floor(center_x + half_width)
                if left <= right:
                    spans[span_row] = (left, right)
                    outline.update(((span_row, left), (span_row, right)))
            if spans:
                for edge_row in (min(spans), max(spans)):
                    left, right = spans[edge_row]
                    outline.update((edge_row, edge_column) for edge_column in range(left, right + 1))
                for span_row, (left, right) in spans.items():
                    if span_row - 1 not in spans:
                        continue
                    old_left, old_right = spans[span_row - 1]
                    if left < old_left:
                        bridge_row = span_row
                    else:
                        bridge_row = span_row - 1
                    outline.update((bridge_row, edge_column)
                                   for edge_column in range(min(left, old_left), max(left, old_left) + 1))
                    if right > old_right:
                        bridge_row = span_row
                    else:
                        bridge_row = span_row - 1
                    outline.update((bridge_row, edge_column)
                                   for edge_column in range(min(right, old_right), max(right, old_right) + 1))
            new_visible_outline = set()
            for listed_point in outline:
                if 1 <= listed_point[0] <= rows and 1 <= listed_point[1] <= columns:
                    new_visible_outline.add(listed_point)
            visible_outline = new_visible_outline
            for outline_row, outline_column in visible_outline:
                connections = (
                    int((outline_row - 1, outline_column) in outline)
                    + 2 * int((outline_row, outline_column + 1) in outline)
                    + 4 * int((outline_row + 1, outline_column) in outline)
                    + 8 * int((outline_row, outline_column - 1) in outline)
                )
                base_style = cells.get((outline_row, outline_column), (" ", reset))[1]
                match = re.search(r"\x1b\[38;2;(\d+);(\d+);(\d+)m", base_style)
                if match:
                    base = tuple(map(int, match.groups()))
                else:
                    base = (148, 148, 148)
                color = tuple(round(value + (255 - value) * 0.25) for value in base)
                output.append(
                    f"\x1b[{outline_row};{outline_column}H{rgb(*color)}\x1b[1m"
                    f"{box_connections[connections]}{reset}"
                )
            previous_outline = visible_outline
        else:
            previous_outline.clear()
        if output:
            print("".join(output), end="", flush=True)
        if index < len(reveal):
            time.sleep(1 / 144)


def startup_animation():
    from Scripts.functions import (
        animation_sleep, animations_enabled, center, cls, cursor, game, italic, move, reset,
        xf,
    )


    # quick fade in.
    cls()
    fade_duration = 1.25
    if animations_enabled():
        steps = 15
    else:
        steps = 1
    step_delay = fade_duration / steps

    art = village_art()

    with open("Scripts/tips.txt", "r", encoding="utf-8") as f:
        new_tips = []
        for listed_line in f:
            if listed_line.strip():
                new_tips.append(listed_line.strip())
        tips = new_tips
    tip_text = f"{xf}{italic}{random.choice(tips)}{reset}"

    cursor(False)
    for step in range(1, steps + 1):
        amount = step / steps
        faded = []
        for text in (art, tip_text):
            pieces = []
            previous_end = 0
            for match in re.finditer(r'\x1b\[38;2;(\d+);(\d+);(\d+)m', text):
                pieces.append(text[previous_end:match.start()])
                red = int(int(match.group(1)) * amount)
                green = int(int(match.group(2)) * amount)
                blue = int(int(match.group(3)) * amount)
                pieces.append(f"\x1b[38;2;{red};{green};{blue}m")
                previous_end = match.end()
            pieces.append(text[previous_end:])
            faded.append("".join(pieces))

        move(1, 1)
        print(faded[0], end="", flush=True)
        center(faded[1], 8)
        sys.stdout.flush()
        animation_sleep(step_delay)

    game.skip_mainmenu_cls = True
    game.goto = mainmenu
    return


def level_tester():
    from Scripts.functions import CHARACTER_MAX_LEVEL, cls, game, getx, player

    cls()
    print("Level tester")
    print(f"Current level: {player.level}")
    print("Changing level resets XP to zero. Esc cancels.")
    level = getx(5, 1, prompt=f"New level (1–{CHARACTER_MAX_LEVEL}): ",
                 expect="int", min_val=1, max_val=CHARACTER_MAX_LEVEL,
                 max_len=3, cancelable=True)
    if level is not None:
        xpneeded = 25
        for previous_level in range(2, level):
            xpneeded = round(xpneeded + 15 + previous_level / 4)
        player.level = level
        player.xp = 0
        player.xpneeded = xpneeded
        player.save()
    game.goto = mainmenu


def battle_under_construction():
    from Scripts.functions import cls, game, reset, xf
    cls()
    print(f"{xf}Battle is under construction.\n\nPress any key to return.{reset}")
    while True:
        pressed = key(mouse=False)
        if isinstance(pressed, str) and pressed != "TIMEOUT":
            break
    game.goto = mainmenu


def victory_test():
    from copy import copy
    from types import SimpleNamespace
    from Scripts import functions as api
    from Scripts.Screens.battle_screen import battle_win
    original_player, original_enemy, original_game = api.player, api.enemy, api.game
    try:
        api.player = copy(original_player)
        api.player.save = lambda: None
        api.player.total_hp = max(1, getattr(original_player, "total_hp", 100))
        api.player.hp = api.player.total_hp
        api.enemy = SimpleNamespace(name="Practice", xp_reward=150, gold_reward=150)
        api.game = copy(original_game)
        api.game.expedition = None
        battle_win()
    finally:
        api.player, api.enemy, api.game = original_player, original_enemy, original_game
        original_game.goto = mainmenu


def mainmenu():
    from Scripts.Screens.battle_screen import battle
    from Scripts.Screens.console_screen import internal_modify_beta
    from Scripts.Screens.house import house
    from Scripts.Screens.progression import levelup
    from Scripts.Tools.modify import internal_modify
    from Scripts.functions import (
        animations_enabled, bold, center, cls, game, italic, player, reset, rgb, screen_wipe,
        setting, shine, sound, visible_len, xf,
    )


    circle_transition = bool(getattr(game, "circle_transition_to_mainmenu", False))
    if getattr(game, "battle_music_paused", False):
        if not circle_transition:
            sound(f"CROSSFADE {getattr(game, 'house_music', 'night_3')} 0.8")
        game.battle_music_paused = False

    if circle_transition:
        game.circle_transition_to_mainmenu = False
        game.skip_mainmenu_cls = False
        scene = village_art()
        with open("Scripts/tips.txt", "r", encoding="utf-8") as stream:
            new_tips = []
            for listed_line in stream:
                if listed_line.strip():
                    new_tips.append(listed_line.strip())
            tips = new_tips
        tip = f"{xf}{italic}{random.choice(tips)}{reset}"
        columns = shutil.get_terminal_size(fallback=(126, 36)).columns
        scene += f"\x1b[8;{max(1, (columns - visible_len(tip)) // 2 + 1)}H{tip}"
        circle_reveal_scene(scene, getattr(game, "house_music", "night_3"))
    elif not getattr(game, "skip_mainmenu_cls", False):
        cls()
        print(village_art())
        with open("Scripts/tips.txt", "r", encoding="utf-8") as f:
            new_tips = []
            for listed_line in f:
                if listed_line.strip():
                    new_tips.append(listed_line.strip())
            tips = new_tips
        center(f"{xf}{italic}{random.choice(tips)}{reset}", 8)
    else:
        game.skip_mainmenu_cls = False

    offset = 0
    animate_menu_effects = animations_enabled()
    hovered = None
    redraw_links = True
    last_shine = 0
    # check if you can level up
    if player.xp >= player.xpneeded and player.level < 100:
        game.goto = levelup
        return

    while True:
        now = time.monotonic()
        if redraw_links:
            with terminal_frame():
                if hovered == '1':
                    colour = xf
                else:
                    colour = rgb(255, 218, 146)
                print(f"\033[12;57H{colour}{bold}[1] → Your House{reset}", end="")
            redraw_links = False
        if now - last_shine >= 1 / 30:
            last_shine = now
            if animate_menu_effects:
                offset += 0.017
            if hovered == 'b':
                colour = (255, 255, 255)
            else:
                colour = (255, 155, 153)
            print(f"\033[33;58H{bold}{shine('[B] → Battle', offset=offset, color=colour, bold=True)}{reset}", end="", flush=True)
        if animate_menu_effects:
            timeout = max(0, 1 / 30 - (time.monotonic() - last_shine))
        else:
            timeout = None
        k = key(timeout=timeout, mouse=getattr(setting, "mouse_controls", False), hover=True)
        if isinstance(k, dict):
            if k.get("event") not in ("move", "down"):
                continue
            x = k.get("x", -1)
            y = k.get("y", -1)
            target = None
            # the house and battle links are clickable here.
            if 55 <= x < 75 and 9 <= y < 20:
                target = "1"
            elif 57 <= x < 71 and y == 32:
                target = "b"
            if hovered != target:
                hovered = target
                redraw_links = True
                last_shine = 0
            if k.get("event") == "down" and k.get("button") == "left" and target is not None:
                k = target
            else:
                continue
        if not isinstance(k, str):
            continue
        if k.lower() == "b":
            sound("map_locked")
            screen_wipe("normal", 10)
            game.goto = battle_under_construction
            return
        if k.lower() == "1":
            sound("door1")
            game.goto = house
            return
        if k.lower() == "4":
            game.goto = level_tester
            return
        if k.lower() == "5":
            game.goto = victory_test
            return
        # graphical data editor: ctrl+t
        if setting.debug_shortcuts and k.lower() in ("ctrl/t", "t"):
            game.goto = internal_modify
            return
        if setting.debug_shortcuts and k.lower() in ("k", "ctrl/r"):
            game.goto = internal_modify_beta
            return
        # force levelup: ctrl+l
        if setting.debug_shortcuts and k.lower() == "ctrl/l":
            player.xp = player.xpneeded
            player.save()
            game.goto = mainmenu
            return
