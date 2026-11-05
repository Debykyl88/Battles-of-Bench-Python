"""Level-up interface and reward number artwork."""
from Scripts.console_input import key


def reward_number_art(value, background):
    from Scripts.functions import bignumber, bold, format_number, reset, xf


    art = bignumber(str(value), background=background)
    if art is not None:
        return art
    label = format_number(value)
    width = max(17, len(label))
    return [" " * width, " " * width, f"{xf}{bold}{label:^{width}}{reset}", " " * width, " " * width]


def levelup():
    # don't overflow :c
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import (
        animation_sleep, animations_enabled, background_blocks, bignumber, bold, center, cls, game, player, reset,
        rgb, screen_wipe, sound, x2, x3, x4, x5, x7, x8, x9, xa, xb, xbf, xc, xd, xe, xf,
        xlorange, xlred, xlyellow,
    )


    max_level = 100
    if player.level >= max_level or player.xp < player.xpneeded:
        game.goto = mainmenu
        return

    # calculate how many times we can level up based on current XP and required XP for next level
    level = player.level
    levels_gained = 0
    xp_for_next = player.xpneeded
    player.xp -= xp_for_next
    level += 1
    levels_gained += 1
    while level < max_level:
        xp_for_next = round(xp_for_next + 15 + level / 4) # determines curve
        if player.xp >= xp_for_next:
            player.xp -= xp_for_next
            level += 1
            levels_gained += 1
        else:
            break

    player.level = level
    player.xpneeded = round(xp_for_next)
    player.save()
    
    # if that's done, "level" should show the new level
    # (player.level only updates when we save)
    
    
    
    # get how you look!
    player.load() # just for safety
    thresholds = [
        (0, x8), (5, x7), (10, xf),(15, x3),(20, x9),(25, xb),(30, x2),(35, xa),(40, xlorange),(45, xlyellow),(50, xe),(55, x5),(60, xd),(65, xlred),(70, xc),(75, x4),(80, rgb(184, 172, 246)),(85, rgb(254, 163, 98)),(90, rgb(186, 243, 219)),(95, rgb(255, 131, 101)),(100, rgb(227, 62, 57)),
    ]
    player.color = None
    for req_level, color in thresholds:
        if player.level >= req_level:
            player.color = color
    sound("craft1")
    sound("swish")
    if animations_enabled():
        import time
        time.sleep(0.3)
    screen_wipe("center", 15)
    cls()
    delay = 0.05
    print(f"[10;1H{xf}                                  | |   _ / /__\\\\[ \\ [  ]/ /__\\\\ | |  [  | | |[ '/'`\\ \\| | ")
    animation_sleep(delay)
    print(f"[10;1H{xf}{player.color}                                  | |   _ / /__\\\\[ \\ [  ]/ /__\\\\ | |  [  | | |[ '/'`\\ \\| | ")
    print(f"[9;1H{xf}                                  | |      .---.  _   __  .---.  | |   __   _  _ .--.  | | ")
    print(f"[11;1H{xf}                                 _| |__/ || \\__., \\ \\/ / | \\__., | |   | \\_/ |,| \\__/ ||_| ")
    animation_sleep(delay)
    print(f"[9;1H{xf}{player.color}                                  | |      .---.  _   __  .---.  | |   __   _  _ .--.  | | ")
    print(f"[11;1H{xf}{player.color}                                 _| |__/ || \\__., \\ \\/ / | \\__., | |   | \\_/ |,| \\__/ ||_| ")
    animation_sleep(delay)
    print(f"[8;1H{xf}                                |_   _|                         [  |                   | | ")
    print(f"[12;1H{xf}                                |________| '.__.'  \\__/   '.__.'[___]  '.__.'_/| ;.__/ (_) ")
    animation_sleep(delay)
    print(f"[8;1H{xf}{player.color}                                |_   _|                         [  |                   | | ")
    print(f"[12;1H{xf}{player.color}                                |________| '.__.'  \\__/   '.__.'[___]  '.__.'_/| ;.__/ (_) ")
    print(f"[7;1H{xf}{bold}                                 _____                           __                     _  ")
    print(f"[13;1H{xf}                                                                              [__|         {reset}")
    animation_sleep(delay)
    print(f"[7;1H{xf}{bold}{player.color}                                 _____                           __                     _  ")
    print(f"[13;1H{xf}{player.color}                                                                              [__|         {reset}")
    
    added_attack = levels_gained * 10
    added_defense = levels_gained * 5
    x = player.level
    basehp = round(50 + (x-1)*20 + ((x-1)*(x+2))/4)
    a = player.level
    b = level
    added_health=round((b - a)*20 + ((b - 1)*(b + 2) - (a - 1)*(a + 2)) / 4)
    
    added_defense = levels_gained * 0.3
    
    # keep level-up numbers white
    graph = bignumber(str(level), display=False, background=xbf)

    print(background_blocks(f"""
{player.color}[15;1H                                                  ██████
{player.color}                                                ██      ██  
{player.color}                                                ██ •  • ██  
{player.color}                                                ██      ██  
{player.color}                                                  ██████      {xf}{graph[0]}
{player.color}                                                    ██        {xf}{graph[1]}                                     
{player.color}                                                    ██    ██  {xf}{graph[2]}   
{player.color}                                                    ██  ██    {xf}{graph[3]}                                        
{player.color}                                                 ███████      {xf}{graph[4]}
{player.color}                                               ██   ██       
{player.color}                                                    ██      
{player.color}                                                    ██      
{player.color}                                                  ██  ██    
{player.color}                                                ██      ██  
""").strip(), end="")
    center(f"{xf}› press any key to confirm ‹", 31)
    pause = key()
    game.goto = mainmenu
    return
