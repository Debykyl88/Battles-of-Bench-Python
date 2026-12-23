from Scripts.console_input import key
import os
import shutil
import time


def screensetup():
    from Scripts.functions import bold, cls, game, reset, setting, write_file, x2, x3, xa, xb, xc, xf


    cls()
    if setting.simplify_tutorials:
        print(f"{xb}{bold}Check your screen{reset}")
        print("Use a terminal at least 128 columns wide and 36 rows tall.")
        print("Maximize the window or make the font smaller if the game does not fit.")
        print("Wait two seconds after resizing, then check again.")
        print(f"{xf}Press Y to continue.{reset}")
        if key().lower() == "y":
            write_file("General/screensetup.txt", "okay")
            game.goto = startup
        else:
            game.goto = screensetup
        return
    print(f"""
[01;1H{xa}██████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████
[02;1H{xa}██                                                                                                                          ██
[03;1H{xa}██  {xb}{bold}--- DISPLAY AREA TESTING ---{reset}               {xa}                                                                             ██
[04;1H{xa}██  {x3}The entire area of the box must fit your window          {xa}                                                               ██
[05;1H{xa}██  {x3}for the game to display things properly.                 {xa}                                                               ██
[06;1H{xa}██  {xf}                                                         {xa}                                                               ██
[07;1H{xa}██  {xf}If the outer box is not displayed well, please:          {xa}                                                               ██
[08;1H{xa}██  {xf}   1. maximise the window of your terminal;              {xa}                                                               ██
[09;1H{xa}██  {xf}   2. if needed, adjust the zoom level with Ctrl+scroll; {xa}                                                               ██
[10;1H{xa}██  {xf}                                                         {xa}                                                               ██
[11;1H{xa}██  {xf}For the best viewing experience, please follow the       {xa}                                                               ██
[12;1H{xa}██  {xf}recommendations found in the readme file.                {xa}                                                               ██
[13;1H{xa}██  {xf}                                                         {xa}                                                               ██
[14;1H{xa}██  {x2}If you see the entire box well, press Y to continue.     {xa}                                                               ██
[15;1H{xa}██                                                                                                                          ██
[16;1H{xa}██  {bold}{xc}Wait one or two seconds after zooming to let the game redraw the UI!{reset}{xa}                                                    ██
[17;1H{xa}██                                                                                                                          ██
[18;1H{xa}██                                                                                                                          ██
[19;1H{xa}██                                                                                                                          ██
[20;1H{xa}██                                                                                                                          ██
[21;1H{xa}██                                                                                                                          ██
[22;1H{xa}██                                                                                                                          ██
[23;1H{xa}██                                                                                                                          ██
[24;1H{xa}██                                                                                                                          ██
[25;1H{xa}██                                                                                                                          ██
[26;1H{xa}██                                                                                                                          ██
[27;1H{xa}██                                                                                                                          ██
[28;1H{xa}██                                                                                                                          ██
[29;1H{xa}██                                                                                                                          ██
[30;1H{xa}██                                                                                                                          ██
[31;1H{xa}██                                                                                                                          ██
[32;1H{xa}██                                                                                                                          ██
[33;1H{xa}██                                                                                                                          ██
[34;1H{xa}██                                                                                                                          ██
[35;1H{xa}██████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████████[01;1H
    """.strip().replace("\n",""),end="",flush=True)
    while True:
        k = key(timeout=1)
        if k.lower() == "y":
            # create screensetup.txt with contents "okay"
            with open("General/screensetup.txt", "w") as f:
                f.write("okay")
            game.goto = startup
            return
        else:
            game.goto = screensetup
            return


def player_name_prompt(title="What's your name?", initial="", required_name=None, cancelable=False):
    from Scripts.functions import (
        animation_rate, animations_enabled, bold, center, cls, flash_prompt, getx, reset, rgb,
        sound, x7, xb, xe, xf, xlorange, xlyellow,
    )


    cls()
    sound("map_right")
    terminal = shutil.get_terminal_size(fallback=(126, 36))
    top = max(1, (terminal.lines - 22) // 2 + 1)
    parchment = (
        "(\\", "\\'\\", " \\'\\     __________", " / '|   ()_________)",
        " \\ '/    \\ ~~~~~~~~ \\", "   \\       \\ ~~~~~~   \\",
        "   ==).      \\__________\\", "  (__)       ()__________)",
    )
    art_width = max(len(line) for line in parchment)
    art_col = max(1, (terminal.columns - art_width) // 2 + 1)
    for offset, line in enumerate(parchment):
        print(f"\033[{top + offset};{art_col}H{xe}" + line, end="")
    heading = ("╭" + "─" * 25 + "╮",
               "│" + title.center(25) + "│", "╰" + "─" * 25 + "╯")
    heading_padding = " " * max(0, (terminal.columns // 2 - 27) // 2)
    prompt_motion = cancelable and animations_enabled()
    edge, ink = (rgb(36, 40, 49), rgb(36, 40, 49)) if prompt_motion else (xlyellow, xf)
    for offset, line in enumerate(heading):
        for half, mode in enumerate(("3", "4")):
            row = top + 9 + offset * 2 + half
            if offset != 1:
                colored_line = edge + line
            else:
                colored_line = edge + '│' + ink + title.center(25) + edge + '│'
            print(f"\033[{row};1H\033#{mode}" + heading_padding + bold + colored_line + reset, end="")
    if required_name:
        instruction = f"{xlorange}Ready to let this save go? Type {xf}{bold}{required_name}{reset}{xlorange} and press {bold}Enter{reset}{xlorange}.{reset}"
        note = "Changed your mind? Press Escape to cancel."
        input_hint = "Type this save's name"
    else:
        instruction = f"{xlorange}What should we call you? Pick a name with 2–15 characters, then press {bold}Enter{reset}{xlorange}.{reset}"
        if cancelable:
            note = 'Changed your mind? Type back or press Escape to get out of here.'
        else:
            note = 'Make yourself at home!'
        input_hint = "Your name goes here"
    center(instruction, top + 16)
    center(f"{xlorange}{note}{reset}", top + 17)
    input_width = min(54, terminal.columns - 4)
    input_col = max(1, (terminal.columns - input_width) // 2 + 1)
    caption = f"┤ {input_hint} ├"
    border = caption.center(input_width - 2, "─")
    for offset, line in enumerate(("╭" + border + "╮", "│" + " " * (input_width - 2) + "│", "╰" + "─" * (input_width - 2) + "╯")):
        print(f"\033[{top + 19 + offset};{input_col}H{x7}" + line + reset, end="", flush=True)
    input_row, text_col = top + 20, input_col + 2
    if prompt_motion:
        duration = 0.28 / max(0.1, animation_rate())
        started = time.monotonic()
        while True:
            progress = min(1.0, (time.monotonic() - started) / duration)
            glow = 1 - (1 - progress) ** 3
            edge = rgb(*(round(a + (b - a) * glow) for a, b in zip((36, 40, 49), (238, 205, 117))))
            ink = rgb(*(round(a + (b - a) * glow) for a, b in zip((36, 40, 49), (242, 242, 242))))
            output = []
            for offset, line in enumerate(heading):
                if offset != 1:
                    colored_line = edge + line
                else:
                    colored_line = edge + '│' + ink + title.center(25) + edge + '│'
                for half, mode in enumerate(("3", "4")):
                    output.append(f"\033[{top + 9 + offset * 2 + half};1H\033#{mode}" + heading_padding + bold + colored_line + reset)
            print("".join(output), end="", flush=True)
            if progress == 1:
                break
            time.sleep(1 / 144)
    while True:
        name = getx(input_row, text_col, f"{xb}{bold}› {xf}{bold}", max_len=15,
                    initial=initial, cancelable=cancelable)
        if name is None:
            return None
        name = name.strip()
        if cancelable and name.lower() == "back" and name != required_name:
            return None
        if 2 <= len(name) <= 15 and (required_name is None or name == required_name):
            return name
        flash_prompt(input_row, text_col, f"{xb}{bold}› {xf}{bold}")
        initial = name


def first_time_setup():
    from Scripts.Settings.screen import simple_text
    from Scripts.functions import center, cls, game, player, screen_wipe, sound, x6, xe, xlorange


    cls()
    print(f"""
[10;1H
{x6}                                                       
{x6}           ████████████                ████████████                  ██████████████                  ██████████████    
{x6}         ██            ██            ██            ██              ██              ██              ██              ██  
{x6}       ██                ████████████                ██████████████                  ██████████████                  ██


{xe}                                       ██    ██    ████    ██  ██            ██
{xe}                                       ██    ██  ██    ██  ██  ██    ████    ██
{xe}                                       ████████  ██████    ██  ██  ██    ██  ██
{xe}                                       ██    ██  ██        ██  ██  ██    ██  
{xe}                                       ██    ██    █████   ██  ██    ████    ██


{x6}       ██                ████████████                ██████████████                  ██████████████                  ██
{x6}         ██            ██            ██            ██              ██              ██              ██              ██  
{x6}           ████████████                ████████████                  ██████████████                  ██████████████    
""".strip(),end="",flush=True)
    setup_prompt = simple_text("press A on your keyboard to start setup", "Press A to choose your name")
    center(f"{xlorange}🔸 {setup_prompt} 🔸",row=29)
    while True:
        k = key()
        if k.lower() == "a":
            break
    player.name = player_name_prompt()
    # save player name into settings (General/playername.txt)
    with open("General/playername.txt", "w", encoding="utf-8") as f:
        f.write(player.name)
    # setup confirmed! write into setup
    with open("General/setup.txt", "w") as f:
        f.write("okay")
    sound("payment_success")
    # wipe screen with animation (using Scripts/wipe.py)
    screen_wipe("normal", 20)
    game.goto = startup
    return


def startup():
    # check if <cd>/General/screensetup.txt exists
    from Scripts.Screens.launch_menu import launch_menu
    from Scripts.functions import game


    if not os.path.exists("General/screensetup.txt"):
        game.goto = screensetup
        return
    # check if <cd>/General/setup.txt exists
    if not os.path.exists("General/setup.txt"):
        game.goto = first_time_setup
        return
    game.goto = launch_menu
    return
