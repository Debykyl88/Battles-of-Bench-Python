"""Village artwork, startup animation and main gameplay menu."""
from Scripts.console_input import key
import random
import re
import shutil
import sys
import time


def village_art():
    from Scripts.functions import (
        bold, italic, reset, rgb, unbold, x3, x5, x7, x8, x9, xa, xb, xd, xe, xf, xlorange,
    )


    return f"""
    [2;4H{xb}{bold}                         ____        _   _   _             {x8}    {xe}{bold} ____                  _     {reset}
    [3;4H{xb}{bold}                        | __ )  __ _| |_| |_| | ___  ___   {x8}    {xe}{bold}| __ )  ___ _ __   ___| |__  {reset}
    [4;4H{xb}{bold}                        |  _ \\ / _` | __| __| |/ _ \\/ __|  {x7}o   {xe}{bold}|  _ \\ / _ \\ '_ \\ / __| '_ \\ {reset} 
    [5;4H{xb}{bold}                        | |_) | (_| | |_| |_| |  __/\\__ \\  {x7} f  {xe}{bold}| |_) |  __/ | | | (__| | | |{reset}
    [6;4H{xb}{bold}                        |____/ \\__,_|\\__|\\__|_|\\___||___/  {x8}    {xe}{bold}|____/ \\___|_| |_|\\___|_| |_|{reset}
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


def startup_animation():
    from Scripts.functions import (
        animation_sleep, animations_enabled, center, cls, cursor, game, italic, move, reset,
        setting, xf,
    )


    if setting.effective_setting("disable_startup_animation"):
        game.goto = mainmenu
        return

    # Quick fade in.
    cls()
    fade_duration = 1.25
    steps = 15 if animations_enabled() else 1
    step_delay = fade_duration / steps
    
    art = village_art()

    with open("Scripts/tips.txt", "r", encoding="utf-8") as f:
        tips = [line.strip() for line in f if line.strip()]
    tip_text = f"{xf}{italic}{random.choice(tips)}{reset}"
    
    cursor(False)
    for step in range(1, steps + 1):
        t = step / steps
        def shift_color(match):
            r, g, b = int(match.group(1)), int(match.group(2)), int(match.group(3))
            return f"\x1b[38;2;{int(r * t)};{int(g * t)};{int(b * t)}m"
        
        frame = re.sub(r'\x1b\[38;2;(\d+);(\d+);(\d+)m', shift_color, art)
        
        move(1, 1)
        print(frame, end="", flush=True)
        center(re.sub(r'\x1b\[38;2;(\d+);(\d+);(\d+)m', shift_color, tip_text), 8)
        sys.stdout.flush()
        animation_sleep(step_delay)

    game.skip_mainmenu_cls = True
    game.goto = mainmenu
    return


def mainmenu():
    from Scripts.Screens.battle_screen import battle
    from Scripts.Screens.character_screen import character
    from Scripts.Screens.console_screen import internal_modify_beta
    from Scripts.Screens.house import house
    from Scripts.Screens.inventory_screen import inventory
    from Scripts.Screens.progression import levelup
    from Scripts.Settings.screen import settings
    from Scripts.Tools.debug import testsounds
    from Scripts.Tools.modify import internal_modify
    from Scripts.functions import (
        animations_enabled, bold, center, cls, game, italic, player, reset, rgb, screen_wipe,
        setting, shine, sound, x7, x8, xf, xlred,
    )


    if not getattr(game, "skip_mainmenu_cls", False):
        cls()
        # if it's nighttime (between 8pm and 6am), display stars in the background (but only if there is space and isn't already being occupied)
        current_hour = time.localtime().tm_hour
        if setting.menu_background_decoration and (current_hour >= 20 or current_hour < 6):
            for _ in range(random.randint(30, 100)):
                x = random.randint(1, shutil.get_terminal_size(fallback=(128, 36)).columns)
                y = random.randint(1, 15)
                # make the stars more random in shape
                star_shape = random.choice(["⁺", "⋆", "₊"])
                # and variable in color with randint RGB values to keep them gray-to-white
                star_color = rgb(random.randint(200, 255), random.randint(200, 255), random.randint(200, 255))
                print(f"\033[{y};{x}H{star_color}{star_shape}\x1b[0m", end="", flush=True)
        print(village_art())
        with open("Scripts/tips.txt", "r", encoding="utf-8") as f:
            tips = [line.strip() for line in f if line.strip()]
        center(f"{xf}{italic}{random.choice(tips)}{reset}", 8)
    else:
        game.skip_mainmenu_cls = False    

    offset = 0
    animate_menu_effects = animations_enabled()
    
    # check if you can level up
    if player.xp >= player.xpneeded and player.level < 100:
        game.goto = levelup
        return
    
    while True:
        if animate_menu_effects:
            offset += 0.005
        print(f"[33;1H{x8}______│_____│_______│_____│_______│__[ == ==]/{x7}.::::::;;; {xlred}{bold}{shine('[B] to battle',offset=offset, color=(255, 71, 76), bold=True)}{reset}{x7} ;;;:::::::.{x8}\\[=  == ]___│_______│_______│_______│___│__{reset}")
        #shortcut_hint = f"[{setting.open_inventory.upper()}] Inventory  [{setting.open_character.upper()}] Character  [{setting.open_settings.upper()}] Settings"
        #draw_text(2, 35, f"{xf}{shortcut_hint[:47]:<47}{reset}")
        k = key(timeout=0 if animate_menu_effects else None)
        if k.lower() == "b":
            sound("woosh")
            screen_wipe("normal", 10)
            game.goto = battle
            return
        if k.lower() == "1":
            game.goto = house
            return
        if k.lower() == setting.open_inventory:
            game.goto = inventory
            return
        if k.lower() == setting.open_character:
            game.goto = character
            return
        if k.lower() == setting.open_settings:
            game.goto = settings
            return
        # cheats interface (terminal) => Ctrl+T
        if setting.debug_shortcuts and k.lower() in ("ctrl/t", "t"):
            game.goto = internal_modify
            return
        if setting.debug_shortcuts and k.lower() == "k":
            game.goto = internal_modify_beta
            return
        if animate_menu_effects:
            time.sleep(0.01)
        # play sound: ctrl+R
        if setting.debug_shortcuts and k.lower() == "ctrl/r":
            game.goto = testsounds
            return
        # force levelup: ctrl+L
        if setting.debug_shortcuts and k.lower() == "ctrl/l":
            player.xp = player.xpneeded
            player.save()
            game.goto = mainmenu
            return
