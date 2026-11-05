from Scripts.functions import CHARACTER_MAX_LEVEL, FRAGMENT_SLOTS, RGB
from Scripts.console_input import key
from Scripts.Screens.terminal_frame import render_ansi_title
import shutil


CHARACTER_TITLE_ART = (
    '\x1b[0;31m▄\x1b[0;90;41m▄▄▄▄\x1b[0;37m \x1b[0;31m█\x1b[0;37m                             \x1b[0;31m█\x1b[0;37m             \x1b[0m',
    '\x1b[0;31m█\x1b[0;37m     \x1b[0;31m█\x1b[0;90;41m▄▄▄\x1b[0;31m▄\x1b[0;37m  \x1b[0;31m▄\x1b[0;90;41m▄▄\x1b[0;31m▄\x1b[0;37m \x1b[0;31m█▄\x1b[0;90;41m▄▄\x1b[0;31m▄\x1b[0;37m  \x1b[0;31m▄\x1b[0;90;41m▄▄\x1b[0;31m▄\x1b[0;37m \x1b[0;31m▄\x1b[0;90;41m▄▄▄\x1b[0;37m \x1b[0;90;41m▄\x1b[0;31m█\x1b[0;90;41m▄\x1b[0;37m \x1b[0;31m▄\x1b[0;90;41m▄▄▄\x1b[0;31m▄\x1b[0;37m \x1b[0;31m█▄\x1b[0;90;41m▄▄\x1b[0;31m▄\x1b[0m',
    '\x1b[0;37;41m▒\x1b[0;37m     \x1b[0;37;41m▒\x1b[0;37m   \x1b[0;37;41m▒\x1b[0;37m \x1b[0;37;41m▒\x1b[0;90m▀\x1b[0;37m \x1b[0;31m▄\x1b[0;37;41m▒\x1b[0;37m \x1b[0;37;41m▒\x1b[0;90m▀\x1b[0;37m  \x1b[0;90m▀\x1b[0;37m \x1b[0;37;41m▒\x1b[0;90m▀\x1b[0;37m \x1b[0;31m▄\x1b[0;37;41m▒\x1b[0;37m \x1b[0;37;41m▒\x1b[0;90m▀\x1b[0;37m    \x1b[0;37;41m▒\x1b[0;37m  \x1b[0;37;41m▒\x1b[0;90;41m▄▄▄▄\x1b[0;37m \x1b[0;37;41m▒\x1b[0;90m▀\x1b[0;37m  \x1b[0;90m▀\x1b[0m',
    '\x1b[0;90m▀\x1b[0;90;47m▄▄▄▄\x1b[0;37m \x1b[0;90;47m▄\x1b[0;37m   \x1b[0;90;47m▄\x1b[0;37m \x1b[0;90m▀\x1b[0;90;47m▄▄\x1b[0;90m▀\x1b[0;90;47m▄\x1b[0;37m \x1b[0;90;47m▄\x1b[0;37m     \x1b[0;90m▀\x1b[0;90;47m▄▄\x1b[0;90m▀\x1b[0;90;47m▄\x1b[0;37m \x1b[0;90m▀\x1b[0;90;47m▄▄▄\x1b[0;37m  \x1b[0;90m▀\x1b[0;90;47m▄\x1b[0;37m \x1b[0;90m▀\x1b[0;90;47m▄▄▄▄\x1b[0;37m \x1b[0;90;47m▄\x1b[0;37m    \x1b[0m',
)


def draw_character_title():
    columns = shutil.get_terminal_size(fallback=(126, 36)).columns
    print(render_ansi_title(CHARACTER_TITLE_ART, 3, columns, (170, 177, 187)),
          end="", flush=True)


def draw_character_navigation(active):
    from Scripts.functions import bold, reset, rgb, x7, xa, xe, xf, xlyellow
    from Scripts.Screens.terminal_frame import fit_text, terminal_frame
    entries = (("📊", "Attributes"), ("⚔️", "Equipment & fragments"),
               ("🪖", "Classes & skill tree"), ("🎨", "Character personalization"),
               ("🔢", "Lifetime stats"))
    with terminal_frame():
        for index, (icon, label) in enumerate(entries, 1):
            row = 25 + index * 2
            selected = index == active
            if selected:
                symbol = '✅'
            else:
                symbol = icon
            if selected:
                key_color = rgb(197, 229, 200)
            else:
                key_color = xlyellow
            if selected:
                text_color = xa
            else:
                text_color = xe
            content = f" {xf}{symbol} {key_color}{bold}[{index}]{reset} {xf}– {text_color}{label}{reset}"
            print(f"\033[{row};3H{x7}│{fit_text(content, 36)}{x7}│{reset}", end="")


def character_exp_progress(level, xp, xp_needed, bar_length=30):
    # no xp bar after reaching max level
    if int(level) >= CHARACTER_MAX_LEVEL:
        return None
    if xp_needed <= 0:
        return 0, 0
    percent = min(100, max(0, round((xp / xp_needed) * 100)))
    filled = min(bar_length, max(0, (xp * bar_length) // xp_needed))
    return percent, filled


def character():
    from Scripts.Screens.battle_screen import battle_preparation
    from Scripts.Screens.house import house
    from Scripts.functions import (
        armor, background_blocks, bind, bold, char_round, cls, d, format_number, game, head,
        item, item_level_display, load_binds, load_item, player, read,
        refresh_player_core_stats, reset, rgb, rgback, sound, visible_len, x2, x3, x4, x5, x6,
        x7, x8, x9, xa, xb, xb0, xba, xc, xd, xe, xf, xlorange, xlred, xlyellow,
    )


    player.load()
    load_binds()
    load_item(0)
    cls()
    from Scripts.player_colors import color_values
    player.color = rgb(*color_values(player))

    # get skill levels
    lvl_main = player.skill_main
    lvl_skill = player.skill_skill
    lvl_ult = player.skill_ult
    player.playerclass = "warrior" # for now, only one, hardcode but hope it works

    if player.playerclass == "warrior":
        from Scripts.Classes import warrior as playerclass
        d.classicon = f"{xlyellow}🪖{reset}"
        player.main_dmg = playerclass.main_damage[lvl_main - 1]
        player.skill_dmg = playerclass.skill_damage[lvl_skill - 1]
        player.ult_dmg = playerclass.ult_damage[lvl_ult - 1]

        player.main_name = playerclass.main_name
        player.skill_name = playerclass.skill_name
        player.ult_name = playerclass.ult_name

        player.main_cost = playerclass.main_cost[lvl_main - 1]
        player.skill_cost = playerclass.skill_cost[lvl_skill - 1]
        player.ult_cost = playerclass.ult_cost[lvl_ult - 1]

        player.double_tap = playerclass.double_tap[lvl_main - 1]
        player.stronger_skill = playerclass.stronger_skill[lvl_skill - 1]
        player.stronger_ult = playerclass.stronger_ult[lvl_ult - 1]

        player.double_tap_cost = playerclass.double_tap_cost[lvl_main - 1]
        player.mastery = max(1, (lvl_main + lvl_skill + lvl_ult) // 3) # average of all skill levels, rounded down

        player.double_tap_crit = playerclass.double_tap_crit[player.mastery - 1]
        player.skill_atk_decrease = playerclass.skill_atk_decrease[player.mastery - 1]
        player.ult_crit_percent = playerclass.ult_crit_percent[player.mastery - 1]

    core_stats = refresh_player_core_stats(reload_equipment=False)
    basehp = core_stats["base_hp"]
    baseatk = core_stats["base_atk"]
    basedef = core_stats["base_def"]

    atksymbol1=f"    {x6}██████{xlyellow}"
    atksymbol2=f"  {x6}██{xlyellow}██{xe}██{xlyellow}██{x6}██{xlyellow}"
    atksymbol3=f"{x6}██{xlyellow}██████{xe}██{xlyellow}██{x6}██{xlyellow}"
    atksymbol4=f"{x6}██{xlyellow}{xe}██████████{xlyellow}{x6}██{xlyellow}"
    atksymbol5=f"{x6}██{xlyellow}██████{xe}██{xlyellow}██{x6}██{xlyellow}"
    atksymbol6=f"  {x6}██{xlyellow}██{xe}██{xlyellow}██{x6}██{xlyellow}"
    atksymbol7=f"    {x6}██████{xlyellow}"

    defsymbol1=f"{x3}██████████████        "
    defsymbol2=f"{x3}██{xb}██████████{x3}██"
    defsymbol3=f"{x3}██{xb}██████████{x3}██"
    defsymbol4=f"{x3} ██{xb}████████{x3}██ "
    defsymbol5=f" {x3} ██{xb}██████{x3}██  "
    defsymbol6=f"   {x3} ██{xb}██{x3}██    "
    defsymbol7=f"      {x3}██              "


    hpsymbol1=f"  {x4}██{x4}██  {x4}██{x4}██"
    hpsymbol2=f"{x4}██{xc}██{xc}██{x4}██{xc}██{xc}██{x4}██"
    hpsymbol3=f"{x4}██{xc}████{xc}██{xc}██{xc}██{x4}██"
    hpsymbol4=f"{x4}██{xc}██████████{x4}██  "
    hpsymbol5=f"  {x4}██{xc}██████{x4}██    "
    hpsymbol6=f"   {x4} ██{xc}██{x4}██      "
    hpsymbol7=f"      {x4}██  "

    lvsymbol1=f"{RGB}195;255;253m  {RGB}192;253;248m  {RGB}190;251;242m  {RGB}189;249;237m  {RGB}187;247;231m  {RGB}186;245;225m  {RGB}186;243;219m██"
    lvsymbol2=f"{RGB}195;255;253m  {RGB}192;253;248m  {RGB}190;251;242m  {RGB}189;249;237m  {RGB}187;247;231m  {RGB}186;245;225m██{RGB}186;243;219m██"
    lvsymbol3=f"{RGB}195;255;253m  {RGB}192;253;248m  {RGB}190;251;242m  {RGB}189;249;237m  {RGB}187;247;231m██{RGB}186;245;225m██{RGB}186;243;219m██"
    lvsymbol4=f"{RGB}195;255;253m  {RGB}192;253;248m  {RGB}190;251;242m  {RGB}189;249;237m██{RGB}187;247;231m██{RGB}186;245;225m██{RGB}186;243;219m██"
    lvsymbol5=f"{RGB}195;255;253m  {RGB}192;253;248m  {RGB}190;251;242m██{RGB}189;249;237m██{RGB}187;247;231m██{RGB}186;245;225m██{RGB}186;243;219m██"
    lvsymbol6=f"{RGB}195;255;253m  {RGB}192;253;248m██{RGB}190;251;242m██{RGB}189;249;237m██{RGB}187;247;231m██{RGB}186;245;225m██{RGB}186;243;219m██"
    lvsymbol7=f"{RGB}195;255;253m██{RGB}192;253;248m██{RGB}190;251;242m██{RGB}189;249;237m██{RGB}187;247;231m██{RGB}186;245;225m██{RGB}186;243;219m██"
    abilityatk=0
    abilitydef=0
    abilityhp=0
    totaldmg = core_stats["total_dmg"]
    totalcritdmg=round(totaldmg*(1+player.crit_damage/100))
    critrate = round(player.crit_rate)
    expected = round(totaldmg * (1 + (critrate / 100) * (player.crit_damage / 100)))
    number = 1
    totaldef = core_stats["total_def"]
    totalhp = core_stats["total_hp"]
    # ===== inputs =====
    EXP = player.xp
    EXP_NEEDED = player.xpneeded

    # ===== config =====
    BAR_LENGTH = 30
    player_values = color_values(player)
    player_bar = rgback(*player_values)
    FILLED_SEG = f"{player_bar} "
    EMPTY_SEG = f"{rgback(*(round(value * .22) for value in player_values))} "

    # ===== calculate filled segments =====
    if EXP_NEEDED > 0:
        FILLED = (EXP * BAR_LENGTH) // EXP_NEEDED
    else:
        FILLED = 0

    if FILLED > BAR_LENGTH:
        FILLED = BAR_LENGTH
    if FILLED < 0:
        FILLED = 0

    # ===== build bar =====
    EXP_BAR = ""

    for i in range(1, BAR_LENGTH + 1):
        if i <= FILLED:
            EXP_BAR += FILLED_SEG
        else:
            EXP_BAR += EMPTY_SEG

    # make dodge, effect res, life steal and regen work normally

    # dodge rate = base dodge + (dodge from item) - (enemy accuracy debuff)
    # base dodge rate is 2% and 0.1% per player level
    base_dodge = 2 + (player.level * 0.1)
    # for every 10 levels in armor, +0.3% dodge rate
    armor_dodge = (getattr(armor, "level", 0) // 10) * 0.3
    # weapon if substat if dodge, add the same
    weapon_dodge = 0
    if getattr(item, "substat", None) == "Dodge":
        weapon_dodge = item.substat_value
    # headwear dodge functions exactly like armor
    head_dodge = (getattr(head, "level", 0) // 10) * 0.3
    player.dodge = base_dodge + armor_dodge + weapon_dodge + head_dodge
    player.dodge = round(player.dodge, 1)
    del base_dodge, armor_dodge, weapon_dodge, head_dodge

    # let's do effect res
    # effect res has a x% chance to negate enemy debuffs (if negation fails, its potency is reduced by x% instead)
    # for every 1 player level => 0.2% effect res
    base_effect_res = player.level * 0.2
    # armor gives 1% effect res per 20 levels
    armor_effect_res = (getattr(armor, "level", 0) // 20) * 1
    # headwear gives 1% effect res per 20 levels
    head_effect_res = (getattr(head, "level", 0) // 20) * 1
    # bonus effect res, random stuff
    bonus_effect_res = 0
    # so finally,
    player.effect_res = base_effect_res + armor_effect_res + head_effect_res + bonus_effect_res
    del base_effect_res, armor_effect_res, head_effect_res, bonus_effect_res

    # life steal
    # base life steal is 0
    base_life_steal = 0
    # for every 10 levels in weapon, +0.05% life steal
    weapon_life_steal = (getattr(item, "level", 0) // 10) * 0.05
    # weapon life steal multiplier based on rarity of weapon
    rarity_multiplier = {
        "08": 1.0, # common
        "02": 1.5, # uncommon
        "03": 2.0, # rare
        "0d": 2.5, # epic
        "0e": 3.0, # legendary
    }
    weapon_life_steal *= rarity_multiplier.get(getattr(item, "rarity", "08"), 1.0)
    # round it to at most one decimal place
    weapon_life_steal = round(weapon_life_steal, 1)
    # if weapon substat, add the same
    if getattr(item, "substat", None) == "Life Steal":
        weapon_life_steal += item.substat_value    
    # if any bonuses:
    bonus_life_steal = 0
    player.life_steal = base_life_steal + weapon_life_steal + bonus_life_steal

    # regeneration is the percentage of your max hp you heal back after each battle round
    # base is 0.2% max hp regen after each battle round
    base_regen = 0.2
    # if weapon substat is regen, add the same
    weapon_regen = 0
    if getattr(item, "substat", None) == "Regeneration":
        weapon_regen = item.substat_value
    # any bonuses:
    bonus_regen = 0
    player.regen = base_regen + weapon_regen + bonus_regen
    del base_regen, weapon_regen, bonus_regen

    # make total atk, def and hp actually global
    player.total_dmg = totaldmg
    player.total_def = totaldef
    player.total_hp = totalhp

    # if "from battle" is defined, jump straight to battle (easier loading; no need to write a separate battle loading function)
    if d.frombattle == True:
        game.goto = battle_preparation
        return

    # comes the insane part: page switching!
    if d.character_view == 1:
        pass # attributes
    elif d.character_view == 2:
        game.goto = character2
        return # equipment
    elif d.character_view == 3:
        game.goto = character3
        return # skills & classes
    elif d.character_view == 4:
        game.goto = character4
        return

    draw_character_title()
    print(background_blocks(f"""
[1;{number}H{reset}
[08;3H{xf}{bold}╭────────────────────────────────────╮{reset}
[09;3H{xf}{bold}│                                    │{reset}
[10;3H{xf}{bold}│ {player.color}   ██████                        {xf}  │{reset}
[11;3H{xf}{bold}│ {player.color} ██      ██                      {xf}  │{reset}
[12;3H{xf}{bold}│ {player.color} ██ •  • ██                      {xf}  │{reset}
[13;3H{xf}{bold}│ {player.color} ██      ██                      {xf}  │{reset}
[14;3H{xf}{bold}│ {player.color}   ██████                        {xf}  │{reset}
[15;3H{xf}{bold}│ {player.color}     ██                          {xf}  │{reset}
[16;3H{xf}{bold}│ {player.color}     ██    ██                    {xf}  │{reset}
[17;3H{xf}{bold}│ {player.color}     ██  ██                      {xf}  │{reset}
[18;3H{xf}{bold}│ {player.color}  ███████                        {xf}  │{reset}
[19;3H{xf}{bold}│ {player.color}██   ██                          {xf}  │{reset}
[20;3H{xf}{bold}│ {player.color}     ██                          {xf}  │{reset}
[21;3H{xf}{bold}│ {player.color}     ██                          {xf}  │{reset}
[22;3H{xf}{bold}│ {player.color}   ██  ██                        {xf}  │{reset}
[23;3H{xf}{bold}│ {player.color} ██      ██                      {xf}  │{reset}
[24;3H{xf}{bold}│                                    │{reset}
[25;3H{xf}{bold}╰────────────────────────────────────╯{reset}
[26;3H{x7}{bold}╭────────────────────────────────────╮
[27;3H{x7}{bold}│ {reset}{xf}✅ {rgb(197, 229, 200)}{bold}[1] {reset}{xf}-{xa} Attributes               {xf}{x7}{bold} │
[28;3H{x7}{bold}│                                    │
[29;3H{x7}{bold}│ {reset}{xf}{item.type} {xlyellow}{bold}[2]{reset}{xe} {xf}-{xe} Equipment & fragments     {x7}{bold}│
[30;3H{x7}{bold}│                                    │{reset}
[31;3H{x7}{bold}│ {reset}{xf}{d.classicon} {xlyellow}{bold}[3]{reset}{xe} {xf}-{xe} Classes & skill tree      {x7}{bold}│
[32;3H{x7}{bold}│                                    │
[33;3H{x7}{bold}│ {reset}{xf}🎨 {xlyellow}{bold}[4]{reset}{xe} {xf}-{xe} Character personalization {x7}{bold}│
[34;3H{x7}{bold}│                                    │
[35;3H{x7}{bold}│ {reset}{xf}🔢 {xlyellow}{bold}[5] {reset}{xe}{xf}-{xe} Lifetime stats{reset}{x7}{bold}            │
[15;20H{item.type} {xlyellow}Attack{reset}{x8}.....{bold}{xe}{char_round(round(totaldmg))}{reset}
[16;20H🛡️ {x3}Defence{reset}{x8}....{bold}{xb}{char_round(round(totaldef,1))}%{reset}
[17;20H❤️ {xc}Health{reset}{x8}.....{bold}{xlred}{char_round(round(totalhp))}{reset}
[08;42H{xf}{bold}{RGB}255;219;187m╭───────────────────────────────────────╮ {RGB}186;243;219m╭─────────────────────────────────────────╮
[09;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[10;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[11;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[12;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[13;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[14;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[15;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[16;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[17;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[18;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[19;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[20;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[21;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[22;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[23;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[24;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[25;42H{xf}{bold}{RGB}255;219;187m╰───────────────────────────────────────╯ {RGB}186;243;219m╰─────────────────────────────────────────╯
[08;43H{RGB}255;219;187m{bold}┤ Attack ├
[08;85H{RGB}186;243;219m{bold}┤ Levelling ├
[26;42H{RGB}173;216;225m╭───────────────────────────────────────╮ {RGB}255;203;204m╭─────────────────────────────────────────╮
[27;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[28;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[29;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[30;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[31;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[32;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[33;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[34;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[35;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[26;43H{RGB}173;216;225m{bold}┤ Defence ├
[26;85H{RGB}255;203;204m{bold}┤ Health ├
[28;45H{defsymbol1}
[29;45H{defsymbol2}
[30;45H{defsymbol3}
[31;45H{defsymbol4}
[32;45H{defsymbol5}
[33;45H{defsymbol6}
[34;45H{defsymbol7}
[28;86H{hpsymbol1}
[29;86H{hpsymbol2}
[30;86H{hpsymbol3}
[31;86H{hpsymbol4}
[32;86H{hpsymbol5}
[33;86H{hpsymbol6}
[34;86H{hpsymbol7}
[10;45H{atksymbol1}
[11;45H{atksymbol2}
[12;45H{atksymbol3}
[13;45H{atksymbol4}
[14;45H{atksymbol5}
[15;45H{atksymbol6}
[16;45H{atksymbol7}
[10;86H{lvsymbol1}
[11;86H{lvsymbol2}
[12;86H{lvsymbol3}
[13;86H{lvsymbol4}
[14;86H{lvsymbol5}
[15;86H{lvsymbol6}
[16;86H{lvsymbol7}
[11;60H{reset}☺ 
[11;62H{RGB}255;219;187mBase ATK{x8}------{xlyellow}{bold}{char_round(baseatk)}{reset}
[12;60H{reset}† 
[12;62H{RGB}255;219;187mWeapon{x8}--------{xlyellow}{bold}{char_round(item.actual_atk)}{reset}
[13;60H{reset}✸ 
[13;62H{RGB}255;219;187mCrit Rate{x8}-----{xlyellow}{bold}{char_round(player.crit_rate)}%{reset}
[14;60H{reset}※ 
[14;62H{RGB}255;219;187mCrit DMG{x8}------{xlyellow}{bold}{char_round(player.crit_damage)}%{reset}
[15;60H{reset}⟐ 
[15;62H{RGB}255;219;187mSpeed{x8}---------{xlyellow}{bold}{char_round(player.speed)}{reset}
[16;60H{reset}+
[16;62H{RGB}255;219;187mBonus ATK{x8}-----{xlyellow}{bold}{char_round(player.bonus_atk + abilityatk)}{reset}
[18;44H{reset}{RGB}255;219;187m⇝{xf} 
[13;101H{reset}⌬ 
[13;103H{RGB}186;243;219mSkill Lv.{x8}-----{xa}{bold}soon!{reset}{RGB}186;243;219m/15{reset}
[14;101H{reset}⇋ 
[14;103H{RGB}186;243;219mWeapon Lv.{x8}----{xa}{bold}{item_level_display(item, "Weapons")}{reset}{RGB}186;243;219m{reset}
[21;86H{reset}{RGB}186;243;219m⇝{xf} 
[21;88HHigher levels provide upgrades to {reset}
[22;86H{reset}{RGB}255;219;187m {xf} 
[22;88Hhealth, defence and power. Moreover{reset}
[23;86H{reset}{RGB}255;219;187m {xf} 
[23;88Hthey also unlock skill tree items.{reset}
[21;44H{reset}{RGB}255;219;187m•{xf} 
[21;46HDamage every normal hit: {RGB}255;219;187m{bold}{char_round(totaldmg)}{reset}

[29;60H{reset}◇ 
[29;62H{RGB}173;216;225mBase DEF{x8}------{xb}{bold}{char_round(basedef)}%{reset}
[30;60H{reset}∆ 
[30;62H{RGB}173;216;225mArmour DEF{x8}----{xb}{bold}{char_round(getattr(armor, "actual_defense", 0))}%{reset}
[31;60H{reset}⦿ 
[31;62H{RGB}173;216;225mHelmet DEF{x8}----{xb}{bold}{char_round(getattr(head, "actual_defense", 0))}%{reset}
[32;60H{reset}★ 
[32;62H{RGB}173;216;225mBonus DEF{x8}-----{xb}{bold}{char_round(abilitydef + player.bonus_def)}{reset}
[33;60H{reset}⊗ 
[33;62H{RGB}173;216;225mDodge Rate{x8}----{xb}{bold}{char_round(player.dodge)}%{reset}
[29;101H{reset}♥ 
[29;103H{RGB}255;203;204mBase HP{x8}---------{xlred}{bold}{char_round(basehp)}{reset}
[30;101H{reset}♡ 
[30;103H{RGB}255;203;204mBonus HP{x8}--------{xlred}{bold}{char_round(abilityhp + player.bonus_hp)}{reset}
[31;101H{reset}⬣ 
[31;103H{RGB}255;203;204mEffect RES{x8}------{xlred}{bold}{char_round(round(player.effect_res))}%{reset}
[32;101H{reset}↺ 
[32;103H{RGB}255;203;204mRegeneration{x8}----{xlred}{bold}{char_round(round(player.regen,1))}%{reset}
[33;101H{reset}⸕ 
[33;103H{RGB}255;203;204mLife Steal{x8}------{xlred}{bold}{char_round(round(player.life_steal,1))}%{reset}
[36;42H{RGB}173;216;225m╰───────────────────────────────────────╯ {RGB}255;203;204m╰─────────────────────────────────────────╯
[36;3H{x7}╰────────────────────────────────────╯{reset}
""").strip().replace("\n", ""),end="",flush=True)
    if item.type_raw is not None:
        print(f"""
[18;46HYour {item.type_raw} {bold}crits {RGB}255;219;187m{char_round(player.crit_rate)}%{reset} of the time,{reset}
[19;46H{reset}in which case you deal {RGB}255;219;187m{bold}+{char_round(player.crit_damage)}%{reset} DMG:
[22;44H{reset}{RGB}255;219;187m•{xf} 
[22;46HDamage every critical hit: {RGB}255;219;187m{bold}{char_round(totalcritdmg)}{reset}
[23;44H{reset}{RGB}255;219;187m•{xf} 
[23;46HExpected average damage: {RGB}255;219;187m{bold}{char_round(expected)}{reset}
""".strip().replace("\n",""),end="",flush=True)  # noqa: E701
    if item.type_raw is None or item.type_raw == "None":
        print(f"""
[18;46HYour fists are {xlred}too weak{reset} to crit,{reset}
[19;46H{reset}so all your hits perform the same:
""".strip().replace("\n",""),end="",flush=True)  # noqa: E701
        # ===== result =====
    print(f"[12;101H{reset}✧ [12;103H{RGB}186;243;219mLevel{x8}---------{xa}{bold}{player.level}{reset}{RGB}186;243;219m/100{reset}")
    EXP = player.xp
    EXP_NEEDED = player.xpneeded

    BAR_LENGTH = 30
    player_values = color_values(player)
    player_bar = rgback(*player_values)
    FILLED_SEG = f"{player_bar} "
    EMPTY_SEG = f"{rgback(*(round(value * .22) for value in player_values))} "

    exp_progress = character_exp_progress(
        player.level,
        EXP,
        EXP_NEEDED,
        BAR_LENGTH,
    )
    if exp_progress is None:
        print(f"\033[18;86H{reset}{rgb(186,243,219)}✦ \033[18;88H{bold}MAX LEVEL{reset}")
        print(f"\033[19;88H{reset}{x7}Level cap reached.{reset}")
    else:
        percent, FILLED = exp_progress
        percentage = f"{percent}%"
        EXP_BAR = "".join(
            (player_bar if index < FILLED else rgback(*(round(value * .22) for value in player_values)))
            + xf + bold + (percentage[index] if index < len(percentage) else " ")
            for index in range(BAR_LENGTH)
        )
        print(f"\033[18;86H{reset}{rgb(186,243,219)}✚{xf}\033[18;88H{bold}EXP: {EXP_BAR}{reset} ", end="")
        print(f"\033[19;93H{reset}{x7}{rgb(186,243,219)}↑ {bold}{format_number(EXP)}/{format_number(EXP_NEEDED)} {reset}XP to get level {player.level+1}{reset} ")
    print(f"""
[15;20H{item.type} {xlyellow}Attack{reset}{x8}.....{bold}{xe}{char_round(round(totaldmg))}{reset}
[16;20H🛡️ {x3}Defence{reset}{x8}....{bold}{xb}{char_round(round(totaldef,1))}%{reset}
[17;20H❤️ {xc}Health{reset}{x8}.....{bold}{xlred}{char_round(round(totalhp))}{reset}
""".strip().replace("\n",""),end="",flush=True)
    del hpsymbol1,hpsymbol2,hpsymbol3,hpsymbol4,hpsymbol5,hpsymbol6,hpsymbol7, atksymbol1,atksymbol2,atksymbol3,atksymbol4,atksymbol5,atksymbol6,atksymbol7,defsymbol1,defsymbol2,defsymbol3,defsymbol4,defsymbol5,defsymbol6,defsymbol7,lvsymbol1,lvsymbol2,lvsymbol3,lvsymbol4,lvsymbol5,lvsymbol6,lvsymbol7
    draw_character_navigation(1)
    from Scripts.functions import setting
    while True:
        k = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(k, dict):
            event = k.get("event")
            x = k.get("x", -1)
            y = k.get("y", -1)
            if event == "down" and k.get("button") == "left":
                if 2 <= x < 39 and 26 <= y < 34:
                    k = str((y - 26) // 2 + 1)
                else:
                    continue
            elif event == "wheel" and 2 <= x < 39 and 25 <= y < 36:
                delta = k.get("delta", 0)
                if delta == 0:
                    continue
                target = 1 + (-1 if delta > 0 else 1)
                k = str(max(1, min(4, target)))
            else:
                continue
        if not isinstance(k, str):
            continue
        if k.lower() == bind.back or k.lower() == "esc":
            game.goto = house
            return
        if k.lower() == "4":
            d.character_view = 4
            game.goto = character
            return
        if k.lower() == bind.back or k.lower() == "2":
            d.character_view = 2
            sound("map_switch2")
            game.goto = character
            return
        if k.lower() == bind.back or k.lower() == "3":
            d.character_view = 3
            sound("map_switch2")
            game.goto = character
            return


def equipment_number(value):
    from decimal import Decimal, ROUND_CEILING, InvalidOperation
    try:
        number = Decimal(str(round(float(value), 10))).quantize(Decimal("0.01"), rounding=ROUND_CEILING)
        if number % 1:
            return format(number, 'f').rstrip('0').rstrip('.')
        else:
            return str(int(number))
    except (InvalidOperation, ValueError, TypeError):
        return "0"


def equipment_excerpt(text, width):
    from Scripts.Screens.terminal_frame import cell_width
    text = " ".join(str(text or "None").split())
    if sum(cell_width(char) for char in text) <= width:
        return text
    result = ""
    for char in text:
        if sum(cell_width(c) for c in result + char) > width - 3:
            break
        result += char
    return result.rstrip() + "..."


def draw_equipment_panels():
    from Scripts.functions import (
        armor, head, item, FRAGMENT_EQUIPPED_OBJECTS, FRAGMENT_SETS, bold, reset, rgb, x7, x8, xa, xb, xf,
        xlred, xlyellow, visible_len, format_fragment_set_effect, scale_fragment_bonus,
    )
    from Scripts.Screens.inventory_screen import inv_type_icon
    from Scripts.Screens.terminal_frame import cell_width, fit_text, terminal_frame
    from Scripts.encounters import TRAIT_DESCRIPTIONS
    colors = (rgb(255, 219, 187), rgb(173, 216, 225), rgb(255, 203, 204), rgb(186, 243, 219))
    rarity_names = {"08": "Common", "02": "Rare", "03": "Special", "0d": "Legendary", "0e": "Divine",
                    "07": "Special", "0b": "Rare", "0c": "Special"}




    equipment_panels = [
        [item, 8, 25, 42, 41, colors[0], "Weapon", True],
        [head, 26, 36, 42, 41, colors[1], "Helmet", False],
        [armor, 26, 36, 84, 43, colors[2], "Armor", False],
        [None, 8, 25, 84, 43, colors[3], "🧩 Set bonuses", False],
    ]
    with terminal_frame():
        for obj, top, bottom, col, width, color, fallback, weapon in equipment_panels:
            name = getattr(obj, "name", None)
            if obj is None:
                title = fallback
            else:
                title = inv_type_icon(obj) + " " + str(name or fallback)
            print(f"\x1b[{top};{col}H{fit_text(color + '╭' + '─' * (width - 2) + '╮', width)}{reset}", end='')
            for row in range(top + 1, bottom):
                print(f"\x1b[{row};{col}H{fit_text(color + '│' + ' ' * (width - 2) + '│', width)}{reset}", end='')
            print(f"\x1b[{bottom};{col}H{fit_text(color + '╰' + '─' * (width - 2) + '╯', width)}{reset}", end='')
            title = equipment_excerpt(title, width - 6)
            heading = "┤ " + title + " ├"
            print(f"\x1b[{top};{col + 1}H{fit_text(color + bold + heading + '─' * max(0, width - 2 - visible_len(heading)) + reset, width - 2)}{reset}", end='')
            if obj is None:
                continue
            inner = width - 4
            if not name:
                print(f"\x1b[{top + 2};{col + 2}H{fit_text(x7 + 'No item equipped', inner)}{reset}", end='')
                continue
            rarity = rarity_names.get(getattr(obj, "rarity", ""), "Common")
            data_rows = [[top + 2, "☆ Rarity", rarity]]
            if weapon:
                stats = [("⇲ Base ATK", equipment_number(getattr(obj, "atk", 0))),
                         ("𐫰 Crit DMG", equipment_number(getattr(obj, "atkcrit", 0)) + "%"),
                         ("🟃 Substat", equipment_number(getattr(obj, "substat_value", 0)) + " " + str(getattr(obj, "substat", "None"))),
                         ("⌬ Level", str(getattr(obj, "level", 0))),
                         ("♆ Growth", equipment_number(100 * float(getattr(obj, "level_power", 0))) + "%"),
                         ("♅ Refinement", str(getattr(obj, "refine", 0)) + "/3")]
                rows = (top + 5, top + 6, top + 7, top + 9, top + 10, top + 11)
            else:
                stats = [("◇ Base DEF", equipment_number(getattr(obj, "defense", 0))),
                         ("⌬ Level", str(getattr(obj, "level", 0))),
                         ("♆ Growth", equipment_number(100 * float(getattr(obj, "level_power", 0))) + "%")]
                rows = (top + 4, top + 5, top + 6)
            for row, (label, value) in zip(rows, stats):
                data_rows.append([row, label, value])
            data_col = col + 3
            data_width = inner - 1
            data_color = color
            for data_row, label, value in data_rows:
                label_width = sum((cell_width(char) for char in label))
                value_column = 18
                value = equipment_excerpt(value, data_width - value_column)
                dots = '.' * max(2, value_column - label_width)
                value_color = {colors[0]: xlyellow, colors[1]: xb, colors[2]: xlred, colors[3]: xa}.get(data_color, x7)
                print(f'\x1b[{data_row};{data_col}H{fit_text(data_color + label + x8 + dots + value_color + bold + value + reset, data_width)}{reset}', end='')
            ability = str(getattr(obj, "ability", "None") or "None")
            ability = TRAIT_DESCRIPTIONS.get(ability, ability)
            import textwrap
            if weapon:
                ability_row = top + 13
            else:
                ability_row = top + 8
            text = "Ability: " + ability
            wrapped = textwrap.wrap(text, width=inner, break_long_words=True, break_on_hyphens=False) or ["Ability: None"]
            available = bottom - ability_row
            if len(wrapped) > available:
                wrapped = wrapped[:available]
                wrapped[-1] = equipment_excerpt(wrapped[-1] + " ...", inner)
            for offset, part in enumerate(wrapped):
                if offset == 0:
                    styled = bold + 'Ability:' + reset + xf + part[len('Ability:'):]
                else:
                    styled = xf + part
                print(f'\x1b[{ability_row + offset};{col + 2}H{fit_text(xf + styled + reset, inner)}{reset}', end='')

        counts = {}
        for slot in FRAGMENT_SLOTS:
            fragment = FRAGMENT_EQUIPPED_OBJECTS[slot]
            if not getattr(fragment, "name", None):
                continue
            name = getattr(fragment, "set_name", getattr(fragment, "set", None))
            if name in FRAGMENT_SETS:
                counts[name] = counts.get(name, 0) + 1
        if not counts:
            print(f"\x1b[{11};{86}H{fit_text(x7 + 'No sets equipped.', 38)}{reset}", end='')
            print(f"\x1b[{13};{86}H{fit_text(x7 + 'Equip matching fragments for bonuses.', 38)}{reset}", end='')
        for index, (name, count) in enumerate(counts.items()):
            row = 10 + index * 5
            print(f"\x1b[{row};{86}H{fit_text(colors[3] + bold + f'{name}  ·  {count}/3 equipped' + reset, 38)}{reset}", end='')
            for offset, pieces in enumerate((2, 3), start=1):
                effects = FRAGMENT_SETS[name][pieces]
                description = ", ".join(format_fragment_set_effect(key, scale_fragment_bonus(key, value))
                                        for key, value in effects.items())
                unlocked = count >= pieces
                if unlocked:
                    ink = colors[3]
                else:
                    ink = x7
                if unlocked:
                    marker = '✓'
                else:
                    marker = '○'
                data_row = row + offset
                data_col = 87
                data_width = 37
                data_color = ink
                label = f"{marker} {pieces} pieces"
                value = description
                label_width = sum((cell_width(char) for char in label))
                value_column = 18
                value = equipment_excerpt(value, data_width - value_column)
                dots = '.' * max(2, value_column - label_width)
                value_color = {colors[0]: xlyellow, colors[1]: xb, colors[2]: xlred, colors[3]: xa}.get(data_color, x7)
                print(f'\x1b[{data_row};{data_col}H{fit_text(data_color + label + x8 + dots + value_color + bold + value + reset, data_width)}{reset}', end='')


def character2():
    from Scripts.Screens.house import house
    from Scripts.functions import (
        background_blocks, bind, bold, d, game, player, reset, rgb, sound,
        x7, xa, xe, xf, xlyellow,
    )
    draw_character_title()
    print(background_blocks(f"""
[08;3H{xf}{bold}╭────────────────────────────────────╮{reset}
[09;3H{xf}{bold}│                                    │{reset}
[10;3H{xf}{bold}│ {player.color}            ██████               {xf}  │{reset}
[11;3H{xf}{bold}│ {player.color}          ██      ██             {xf}  │{reset}
[12;3H{xf}{bold}│ {player.color}          ██ •  • ██             {xf}  │{reset}
[13;3H{xf}{bold}│ {player.color}          ██      ██             {xf}  │{reset}
[14;3H{xf}{bold}│ {player.color}            ██████               {xf}  │{reset}
[15;3H{xf}{bold}│ {player.color}              ██                 {xf}  │{reset}
[16;3H{xf}{bold}│ {player.color}              ██    ██           {xf}  │{reset}
[17;3H{xf}{bold}│ {player.color}              ██  ██             {xf}  │{reset}
[18;3H{xf}{bold}│ {player.color}           ███████               {xf}  │{reset}
[19;3H{xf}{bold}│ {player.color}         ██   ██                 {xf}  │{reset}
[20;3H{xf}{bold}│ {player.color}              ██                 {xf}  │{reset}
[21;3H{xf}{bold}│ {player.color}              ██                 {xf}  │{reset}
[22;3H{xf}{bold}│ {player.color}            ██  ██               {xf}  │{reset}
[23;3H{xf}{bold}│ {player.color}          ██      ██             {xf}  │{reset}
[24;3H{xf}{bold}│                                    │{reset}
[25;3H{xf}{bold}╰────────────────────────────────────╯{reset}
[26;3H{x7}{bold}╭────────────────────────────────────╮
[27;3H{x7}{bold}│ {reset}{xf}📊 {xlyellow}{bold}[1] {reset}{xf}-{xe} Attributes               {xf}{x7}{bold} │
[28;3H{x7}{bold}│                                    │
[29;3H{x7}{bold}│ {reset}{xf}✅ {rgb(197, 229, 200)}{bold}[2]{reset}{xe} {xf}-{xa} Equipment & fragments     {x7}{bold}│
[30;3H{x7}{bold}│                                    │{reset}
[31;3H{x7}{bold}│ {reset}{xf}{d.classicon} {xlyellow}{bold}[3]{reset}{xe} {xf}-{xe} Classes & skill tree      {x7}{bold}│
[32;3H{x7}{bold}│                                    │
[33;3H{x7}{bold}│ {reset}{xf}🎨 {xlyellow}{bold}[4]{reset}{xe} {xf}-{xe} Character personalization {x7}{bold}│
[34;3H{x7}{bold}│                                    │
[35;3H{x7}{bold}│ {reset}{xf}🔢 {xlyellow}{bold}[5] {reset}{xe}{xf}-{xe} Lifetime stats{reset}{x7}{bold}            │

[36;3H{x7}╰────────────────────────────────────╯{reset}
""").strip().replace("\n",""),end="",flush=True)
    draw_character_navigation(2)
    draw_equipment_panels()
    from Scripts.functions import setting
    while True:
        k = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(k, dict):
            event = k.get("event")
            x = k.get("x", -1)
            y = k.get("y", -1)
            if event == "down" and k.get("button") == "left":
                if 2 <= x < 39 and 26 <= y < 34:
                    k = str((y - 26) // 2 + 1)
                else:
                    continue
            elif event == "wheel" and 2 <= x < 39 and 25 <= y < 36:
                delta = k.get("delta", 0)
                if delta == 0:
                    continue
                target = 2 + (-1 if delta > 0 else 1)
                k = str(max(1, min(4, target)))
            else:
                continue
        if not isinstance(k, str):
            continue
        if k.lower() == bind.back or k.lower() == "esc":
            sound("map_switch3")
            game.goto = house
            return
        if k.lower() == "4":
            d.character_view = 4
            game.goto = character
            return
        if k.lower() == bind.back or k.lower() == "1":
            d.character_view = 1
            sound("map_switch3")
            game.goto = character
            return
        if k.lower() == bind.back or k.lower() == "3":
            d.character_view = 3
            sound("map_switch2")
            game.goto = character
            return


def character3():
    from Scripts.Screens.house import house
    from Scripts.functions import (
        background_blocks, bind, bold, d, game, item, player, read, reset, rgb, sound,
        visible_len, x7, xa, xe, xf, xlyellow,
    )


    number = 1
    draw_character_title()
    print(background_blocks(f"""
[1;{number}H{reset}
[08;3H{xf}{bold}╭────────────────────────────────────╮{reset}
[09;3H{xf}{bold}│                                    │{reset}
[10;3H{xf}{bold}│ {player.color}            ██████               {xf}  │{reset}
[11;3H{xf}{bold}│ {player.color}          ██      ██             {xf}  │{reset}
[12;3H{xf}{bold}│ {player.color}          ██ •  • ██             {xf}  │{reset}
[13;3H{xf}{bold}│ {player.color}          ██      ██             {xf}  │{reset}
[14;3H{xf}{bold}│ {player.color}            ██████               {xf}  │{reset}
[15;3H{xf}{bold}│ {player.color}              ██                 {xf}  │{reset}
[16;3H{xf}{bold}│ {player.color}              ██    ██           {xf}  │{reset}
[17;3H{xf}{bold}│ {player.color}              ██  ██             {xf}  │{reset}
[18;3H{xf}{bold}│ {player.color}           ███████               {xf}  │{reset}
[19;3H{xf}{bold}│ {player.color}         ██   ██                 {xf}  │{reset}
[20;3H{xf}{bold}│ {player.color}              ██                 {xf}  │{reset}
[21;3H{xf}{bold}│ {player.color}              ██                 {xf}  │{reset}
[22;3H{xf}{bold}│ {player.color}            ██  ██               {xf}  │{reset}
[23;3H{xf}{bold}│ {player.color}          ██      ██             {xf}  │{reset}
[24;3H{xf}{bold}│                                    │{reset}
[25;3H{xf}{bold}╰────────────────────────────────────╯{reset}
[26;3H{x7}{bold}╭────────────────────────────────────╮
[27;3H{x7}{bold}│ {reset}{xf}📊 {xlyellow}{bold}[1] {reset}{xf}-{xe} Attributes               {xf}{x7}{bold} │
[28;3H{x7}{bold}│                                    │
[29;3H{x7}{bold}│ {reset}{xf}{item.type} {xlyellow}{bold}[2]{reset}{xe} {xf}-{xe} Equipment & fragments     {x7}{bold}│
[30;3H{x7}{bold}│                                    │{reset}
[31;3H{x7}{bold}│ {reset}{xf}✅ {rgb(197, 229, 200)}{bold}[3]{reset}{xe} {xf}-{xa} Classes & skill tree      {x7}{bold}│
[32;3H{x7}{bold}│                                    │
[33;3H{x7}{bold}│ {reset}{xf}🎨 {xlyellow}{bold}[4]{reset}{xe} {xf}-{xe} Character personalization {x7}{bold}│
[34;3H{x7}{bold}│                                    │
[35;3H{x7}{bold}│ {reset}{xf}🔢 {xlyellow}{bold}[5] {reset}{xe}{xf}-{xe} Lifetime stats{reset}{x7}{bold}            │

[08;42H{xf}{bold}{RGB}255;219;187m╭───────────────────────────────────────╮ {RGB}186;243;219m╭─────────────────────────────────────────╮
[09;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[10;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[11;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[12;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[13;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[14;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[15;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[16;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[17;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[18;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[19;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[20;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[21;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[22;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[23;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[24;42H{xf}{bold}{RGB}255;219;187m│                                       │ {RGB}186;243;219m│                                         │
[25;42H{xf}{bold}{RGB}255;219;187m╰───────────────────────────────────────╯ {RGB}186;243;219m╰─────────────────────────────────────────╯
[08;43H{RGB}255;219;187m{bold}┤ {item.type} Main Attack - {player.main_name if player.main_name is not None else "Unnamed"} ├
[08;85H{RGB}186;243;219m{bold}┤ ⚒️ Skill Mastery ├
[26;42H{RGB}173;216;225m╭───────────────────────────────────────╮ {RGB}255;203;204m╭─────────────────────────────────────────╮
[27;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[28;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[29;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[30;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[31;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[32;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[33;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[34;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[35;42H{RGB}173;216;225m│                                       │ {RGB}255;203;204m│                                         │
[26;43H{RGB}173;216;225m{bold}┤ 💥 Skill - {player.skill_name if player.skill_name is not None else "Unnamed"} ├
[26;85H{RGB}255;203;204m{bold}┤ 🔥 Ultimate - {player.ult_name if player.ult_name is not None else "Unnamed"} ├
[36;42H{RGB}173;216;225m╰───────────────────────────────────────╯ {RGB}255;203;204m╰─────────────────────────────────────────╯
[36;3H{x7}╰────────────────────────────────────╯{reset}
""").strip().replace("\n",""),end="",flush=True)


    draw_character_navigation(3)
    from Scripts.functions import setting
    while True:
        k = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(k, dict):
            event = k.get("event")
            x = k.get("x", -1)
            y = k.get("y", -1)
            if event == "down" and k.get("button") == "left":
                if 2 <= x < 39 and 26 <= y < 34:
                    k = str((y - 26) // 2 + 1)
                else:
                    continue
            elif event == "wheel" and 2 <= x < 39 and 25 <= y < 36:
                delta = k.get("delta", 0)
                if delta == 0:
                    continue
                target = 3 + (-1 if delta > 0 else 1)
                k = str(max(1, min(4, target)))
            else:
                continue
        if not isinstance(k, str):
            continue
        if k.lower() == bind.back or k.lower() == "esc":
            sound("map_switch3")
            game.goto = house
            return
        if k.lower() == "4":
            d.character_view = 4
            game.goto = character
            return
        if k.lower() == bind.back or k.lower() == "1":
            d.character_view = 1
            sound("map_switch3")
            game.goto = character
            return
        if k.lower() == "4":
            d.character_view = 4
            game.goto = character
            return
        if k.lower() == bind.back or k.lower() == "2":
            d.character_view = 2
            sound("map_switch3")
            game.goto = character
            return


def draw_personalization(selected, channel):
    from Scripts.Screens.terminal_frame import terminal_frame
    with terminal_frame():
        from Scripts.functions import background_blocks, bold, d, player, reset, rgb, rgback, x7, xa, xe, xf, xlyellow
        from Scripts.player_colors import PALETTE, color_values
        from Scripts.Screens.terminal_frame import cell_width, fit_text
        import colorsys

        player.color = rgb(*color_values(player))
        draw_character_title()
        print(background_blocks(f"""
[08;3H{xf}{bold}╭────────────────────────────────────╮{reset}
[09;3H{xf}{bold}│                                    │{reset}
[10;3H{xf}{bold}│ {player.color}            ██████               {xf}  │{reset}
[11;3H{xf}{bold}│ {player.color}          ██      ██             {xf}  │{reset}
[12;3H{xf}{bold}│ {player.color}          ██ •  • ██             {xf}  │{reset}
[13;3H{xf}{bold}│ {player.color}          ██      ██             {xf}  │{reset}
[14;3H{xf}{bold}│ {player.color}            ██████               {xf}  │{reset}
[15;3H{xf}{bold}│ {player.color}              ██                 {xf}  │{reset}
[16;3H{xf}{bold}│ {player.color}              ██    ██           {xf}  │{reset}
[17;3H{xf}{bold}│ {player.color}              ██  ██             {xf}  │{reset}
[18;3H{xf}{bold}│ {player.color}           ███████               {xf}  │{reset}
[19;3H{xf}{bold}│ {player.color}         ██   ██                 {xf}  │{reset}
[20;3H{xf}{bold}│ {player.color}              ██                 {xf}  │{reset}
[21;3H{xf}{bold}│ {player.color}              ██                 {xf}  │{reset}
[22;3H{xf}{bold}│ {player.color}            ██  ██               {xf}  │{reset}
[23;3H{xf}{bold}│ {player.color}          ██      ██             {xf}  │{reset}
[24;3H{xf}{bold}│                                    │{reset}
[25;3H{xf}{bold}╰────────────────────────────────────╯{reset}
[26;3H{x7}{bold}╭────────────────────────────────────╮
[27;3H{x7}{bold}│ {reset}{xf}📊 {xlyellow}{bold}[1] {reset}{xf}-{xe} Attributes               {xf}{x7}{bold} │
[28;3H{x7}{bold}│                                    │
[29;3H{x7}{bold}│ {reset}{xf}📦 {xlyellow}{bold}[2]{reset}{xe} {xf}-{xe} Equipment & fragments     {x7}{bold}│
[30;3H{x7}{bold}│                                    │{reset}
[31;3H{x7}{bold}│ {reset}{xf}{getattr(d, "classicon", "🪖")} {xlyellow}{bold}[3]{reset}{xe} {xf}-{xe} Classes & skill tree      {x7}{bold}│
[32;3H{x7}{bold}│                                    │
[33;3H{x7}{bold}│ {reset}{xf}✅ {rgb(197, 229, 200)}{bold}[4]{reset}{xe} {xf}-{xa} Character personalization {x7}{bold}│
[34;3H{x7}{bold}│                                    │
[35;3H{x7}{bold}│ {reset}{xf}🔢 {xlyellow}{bold}[5] {reset}{xe}{xf}-{xe} Lifetime stats{reset}{x7}{bold}            │

[36;3H{x7}╰────────────────────────────────────╯{reset}
""").strip().replace("\n",""),end="",flush=True)
        draw_character_navigation(4)
        options = [(1, "Automatic")] + [(level, name) for level, name, _ in PALETTE] + [(100, "Custom RGB")]
        accent = rgb(186, 243, 219)
        muted = rgb(148, 148, 148)
        active = int(getattr(player, "color_choice", 0))
        if selected == 0:
            preview = next((values for level, _, values in reversed(PALETTE) if player.level >= level))
        else:
            if selected <= len(PALETTE):
                preview = PALETTE[selected - 1][2]
            else:
                preview = (getattr(player, 'custom_color', 12180711) >> 16 & 255, getattr(player, 'custom_color', 12180711) >> 8 & 255, getattr(player, 'custom_color', 12180711) & 255)

        print(f"\x1b[{8};{42}H{fit_text(accent + '╭' + '─' * 82 + '╮', 84)}{reset}", end='')
        for row in range(9, 36):
            print(f"\x1b[{row};{42}H{fit_text(accent + '│' + ' ' * 82 + '│', 84)}{reset}", end='')
        print(f"\x1b[{36};{42}H{fit_text(accent + '╰' + '─' * 82 + '╯', 84)}{reset}", end='')
        heading = "┤ 🎨 Character personalization ├"
        heading_width = sum(cell_width(char) for char in heading)
        print(f"\x1b[{8};{43}H{fit_text(accent + bold + heading + '─' * max(0, 82 - heading_width), 82)}{reset}", end='')
        print(f"\x1b[{10};{45}H{fit_text(accent + bold + '✦  YOUR COLOR' + reset + muted + '   ·   Unlock a new color every 5 levels', 76)}{reset}", end='')
        level, name = options[selected]
        if player.level < level:
            state = 'Locked · unlocks at level ' + str(level)
        else:
            if selected == active:
                state = 'Selected'
            else:
                state = 'Press Enter to select'
        print(f"\x1b[{12};{45}H{fit_text(rgb(*preview) + bold + '████  ' + name + reset + '   ' + muted + state, 76)}{reset}", end='')
        print(f"\x1b[{14};{45}H{fit_text(accent + '◇  COLOR COLLECTION' + reset + f'   {min(21, 1 + player.level // 5)}/21 unlocked', 76)}{reset}", end='')
        for index, (required, label) in enumerate(options):
            col = 45 + (index % 3) * 25
            row = 16 + (index // 3)
            locked = player.level < required
            if 1 <= index <= len(PALETTE):
                swatch = PALETTE[index - 1][2]
            else:
                swatch = preview
            if active == index:
                check = ' ✓'
            else:
                check = ''
            if locked:
                suffix = f' {required}'
            else:
                suffix = check
            if selected == index:
                background = rgback(82, 94, 101)
            else:
                background = rgback(48, 53, 62)
            if locked:
                ink = muted
            else:
                ink = rgb(*swatch)
            if selected == index:
                marker = '▶'
            else:
                marker = ' '
            label_text = f"{marker} {label}{suffix}"
            pill = background + ink + (bold if selected == index else "") + " " + label_text + " " + reset
            print(f'\x1b[{row};{col}H{fit_text(pill, 24)}{reset}', end='')
        if selected == len(PALETTE) + 1:
            packed = getattr(player, "custom_color", 0xb9dce7)
            channels = [(packed >> 16) & 255, (packed >> 8) & 255, packed & 255]
            hue = "".join(rgb(*[round(c * 255) for c in colorsys.hsv_to_rgb(i / 30, .55, .92)]) + "█" for i in range(30))
            print(f"\x1b[{25};{45}H{fit_text(accent + 'CUSTOM COLOR' + reset + '   ' + hue, 76)}{reset}", end='')
            values = "   ".join(("[" + label + " " + str(value) + "]" if i == channel else label + " " + str(value)) for i, (label, value) in enumerate(zip(("R", "G", "B"), channels)))
            print(f'\x1b[{27};{45}H{fit_text(xf + values + reset, 76)}{reset}', end='')
            print(f"\x1b[{29};{45}H{fit_text(muted + 'H hue · R/G/C channel · Left/Right adjust', 76)}{reset}", end='')
        else:
            next_unlock = next(((lv, label) for lv, label, _ in PALETTE if lv > player.level), None)
            if next_unlock:
                info = f'Next unlock: {next_unlock[1]} at level {next_unlock[0]}'
            else:
                info = 'All presets unlocked · Custom RGB is available'
            print(f'\x1b[{26};{45}H{fit_text(muted + info, 76)}{reset}', end='')
            print(f"\x1b[{28};{45}H{fit_text(muted + 'Automatic follows your level; presets stay until you change them.', 76)}{reset}", end='')
        print(f"\x1b[{31};{45}H{fit_text(muted + '─' * 76, 76)}{reset}", end='')
        print(f"\x1b[{33};{45}H{fit_text(xlyellow + bold + '↑ ↓ ← →' + reset + xf + ' Browse   ' + xlyellow + bold + 'Enter' + reset + xf + ' Select   ' + xlyellow + bold + 'B / Esc' + reset + xf + ' Back', 76)}{reset}", end='')


def character4():
    from Scripts.Screens.house import house
    from Scripts.functions import bind, cls, d, game, player, reset, rgb, setting, sound
    from Scripts.player_colors import PALETTE, color_values

    selected = max(0, min(len(PALETTE) + 1, getattr(player, "color_choice", 0)))
    channel = 0
    import colorsys
    cls()
    while True:
        draw_personalization(selected, channel)
        options = [(1, "Automatic")] + [(level, name) for level, name, _ in PALETTE] + [(100, "Custom RGB")]
        pressed = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(pressed, dict):
            x, y = pressed.get("x", -1), pressed.get("y", -1)
            if pressed.get("event") == "down" and pressed.get("button") == "left":
                if 2 <= x < 39 and 26 <= y < 34:
                    pressed = str((y - 26) // 2 + 1)
                elif 44 <= x < 119 and 15 <= y < 23:
                    target = (y - 15) * 3 + (x - 44) // 25
                    if target < len(options):
                        selected = target
                        pressed = "enter"
                    else:
                        continue
                else:
                    continue
            else:
                continue
        if not isinstance(pressed, str):
            continue
        pressed = pressed.lower()
        if pressed in (bind.back.lower(), "esc"):
            game.goto = house
            return
        if pressed in ("1", "2", "3"):
            d.character_view = int(pressed)
            game.goto = character
            return
        if pressed in ("up", "down"):
            selected = max(0, min(len(options) - 1, selected + (-3 if pressed == "up" else 3)))
        elif pressed in ("left", "right") and selected != len(PALETTE) + 1:
            selected = max(0, min(len(options) - 1, selected + (-1 if pressed == "left" else 1)))
        elif pressed in ("h", "r", "g", "c") and selected == len(PALETTE) + 1:
            channel = ("r", "g", "c", "h").index(pressed)
        elif pressed in ("left", "right") and selected == len(PALETTE) + 1 and player.level >= 100:
            packed = getattr(player, "custom_color", 0xb9dce7)
            values = [(packed >> 16) & 255, (packed >> 8) & 255, packed & 255]
            if channel == 3:
                h, saturation, brightness = colorsys.rgb_to_hsv(*(v / 255 for v in values))
                new_values = []
                for listed_v in colorsys.hsv_to_rgb((h + (-1 if pressed == 'left' else 1) / 72) % 1, max(0.55, saturation), max(0.8, brightness)):
                    new_values.append(round(listed_v * 255))
                values = new_values
            else:
                values[channel] = max(0, min(255, values[channel] + (-5 if pressed == "left" else 5)))
            player.custom_color = (values[0] << 16) | (values[1] << 8) | values[2]
            player.color_choice = selected
            player.color = rgb(*color_values(player))
            player.save()
        elif pressed == "enter" and player.level < options[selected][0]:
            sound("map_locked")
        elif pressed == "enter" and player.level >= options[selected][0]:
            player.color_choice = selected
            player.color = rgb(*color_values(player))
            player.save()
