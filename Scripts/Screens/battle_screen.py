"""Original battle state transitions, combat display and victory interface."""
from Scripts.functions import CHARACTER_MAX_LEVEL
from Scripts.battle import apply_difficulty
from Scripts.battle import attack_damage
from Scripts.console_input import key
import math
import random
import re
from Scripts.battle import short_action_log
import shutil
import sys
import time


def battle():
    from Scripts.Screens.character_screen import character
    from Scripts.functions import cls, d, game


    d.frombattle = True
    d.first_turn = True
    d.latest_action = ""
    d.battle_action_history = []
    cls()
    game.goto = character # load stuff then immediately jump to battle2() from there
    return


def whose_turn():
    from Scripts.functions import enemy, player

    if player.av >= 100 and player.av >= enemy.av:
        return "player" # player
    if enemy.av >= 100 and enemy.av > player.av:
        return "enemy" # enemy
    return "none"


def player_turn():
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import bind, d, enemy, game, player, reset, setting, xf, xlred, xlyellow


    d.latest_action += f"\n  {xf}→ Your turn, waiting for key..."
    battle_show_data()
    k = key()
    if k == "2" and setting.debug_shortcuts:
        player.hp = max(1, round(player.total_hp * 0.2))
        d.latest_action = f"{xlyellow}⚙  HP set to 20%{reset}"
        battle_show_data()
        return
    elif k == "6" and setting.debug_shortcuts:
        player.hp = max(1, round(player.total_hp * 0.6))
        d.latest_action = f"{xlyellow}⚙  HP set to 60%{reset}"
        battle_show_data()
        return
    elif k == "0" and setting.debug_shortcuts:
        enemy.hp = 0
        game.goto = battle_win
        return
    elif k.lower() == bind.attack:
        game.goto = battle_attack
        return
    elif k.lower() == bind.skill:
        game.goto = battle_skill
        return
    elif k.lower() == bind.ult:
        game.goto = battle_ult
        return
    elif k.lower() == bind.heal:
        game.goto = battle_heal
        return
    elif k.lower() == bind.forfeit:
        print(f"{xlred}Forfeit this battle? {bind.confirm.upper()} / {bind.deny.upper()}{reset}")
        while True:
            answer = key().lower()
            if answer in (bind.confirm, "enter"):
                game.goto = mainmenu
                return
            if answer in (bind.deny, bind.back, "esc"):
                game.goto = player_turn
                return


def enemy_turn():
    from Scripts.functions import d, game, xf

    d.latest_action += f"\n  {xf}→ Enemy's turn, attacking..."
    game.goto = enemy_attack
    return


def new_turn():
    from Scripts.functions import d, enemy, format_number, game, player, reset, xb, xf


    d.latest_action += f"\n  {xf}→ New turn started!"
    if not d.first_turn:
         if player.regen > 0:
             heal_amount = round(
                 player.total_hp
                 * (player.regen / 100)
                 * getattr(player, "healing_received_multiplier", 1)
             )
             player.hp = min(player.total_hp, player.hp + heal_amount)
             d.latest_action += f"\n  {xb}💧  Regenerated {format_number(heal_amount)} HP{reset}"
    d.first_turn = False
    
    # if player hp is above max, set it to max
    if player.hp >= player.total_hp:
        player.hp = player.total_hp
        
    # regen action values
    player.av += player.speed
    enemy.av += enemy.speed

    d.av_difference = player.av - enemy.av

    # check for whose turn it is
    turn = whose_turn()
    if turn == "player":
        game.goto = player_turn
        return
    elif turn == "enemy":
        game.goto = enemy_turn
        return
    else:
        game.goto = new_turn # keep regenerating until someone can act
        return


def battle_lose():
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import bold, cls, enemy, game, reset, x8, xb, xf


    cls()
    print(f"{xb}{bold}=== YOU LOSE ==={reset}")
    print(f"{xf}You have been defeated by the {enemy.name}.")
    print(f"{x8}Press any key to return to the main menu.{reset}")
    key()
    game.goto = mainmenu
    return


def battle_win_title(text, start_row):
    # draw the victory box
    from Scripts.functions import bold, reset, shine, xa, xlyellow


    print(f"""
[{start_row+1};1H#3{xlyellow}                 ╭────────────────────────╮
[{start_row+2};1H#4{xlyellow}                 ╭────────────────────────╮
[{start_row+3};1H#3{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{xa}{bold}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{reset}{xlyellow}{" " * ((24 - len(text)) // 2)}│
[{start_row+4};1H#4{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{xa}{bold}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{reset}{xlyellow}{" " * ((24 - len(text)) // 2)}│
[{start_row+5};1H#3{xlyellow}                 ╰────────────────────────╯
[{start_row+6};1H#4{xlyellow}                 ╰────────────────────────╯
""",flush=False)


def battle_win_progress(text_row, progress_text, bar, xp_bar_length,
                        xp_notification_column, levelup_notice_frame, color_notice_frame):
    # xp bar and the two notices beside it
    from Scripts.functions import reset, visible_len, xb0, xlyellow


    print(f"""
[{text_row+5};1H#5{xlyellow}{" "*(shutil.get_terminal_size(fallback=(128, 36)).columns - 1)}
[{text_row+6};1H#5{xlyellow}{" " * ((shutil.get_terminal_size(fallback=(128, 36)).columns - visible_len(progress_text)) // 2 - 3)}{progress_text}
[{text_row+7};1H#5{xlyellow}{" "*(shutil.get_terminal_size(fallback=(128, 36)).columns - 1)}
[{text_row+8};1H#5{xlyellow}{" "*33}{f"{xb0} "*(xp_bar_length+4)}{reset}
[{text_row+9};1H#5{xlyellow}{" "*33}{xb0}  {bar}{xb0}  {reset}
[{text_row+10};1H#5{xlyellow}{" "*33}{xb0}  {bar}{xb0}  {reset}
[{text_row+11};1H#5{xlyellow}{" "*33}{f"{xb0} "*(xp_bar_length+4)}{reset}
[{text_row+9};{xp_notification_column}H#5{levelup_notice_frame}
[{text_row+10};{xp_notification_column}H#5{color_notice_frame}
""",flush=True)


def battle_win_notice(text, started, width, duration, strong=True):
    from Scripts.functions import bold, reset, rgb, unbold


    if not text:
        return " " * width
    elapsed = time.perf_counter() - started
    if elapsed >= duration:
        return " " * width

    # fade from light to dark
    progress = max(0.0, min(1.0, elapsed / duration))
    shade = round(242 + (55 - 242) * progress)
    style = bold if strong else unbold
    return f"{rgb(shade, shade, shade)}{style}{text.ljust(width)}{reset}"


def battle_win_xp_bar(level, xp, xpneeded, length, color, dark_color):
    from Scripts.functions import reset

    if level >= CHARACTER_MAX_LEVEL:
        progress = 1.0
    else:
        progress = max(0.0, min(max(0, xp) / max(1, xpneeded), 1.0))

    # filled cells, then the dark part
    filled = round(progress * length)
    bar = f"{reset}{color} " * filled
    bar += f"{dark_color} " * (length - filled)
    return bar + reset


def battle_win_stars(star_tier, celebration_mode):
    # star groups for the three fills
    from Scripts.functions import unbg, xb6, xb7, xbe, xbf, xblyellow

    star_groups = (
        ((2, 24, 25), (3, 22, 27), (4, 20, 29), (5, 22, 27), (6, 24, 25)),
        ((1, 40, 41), (2, 38, 43), (3, 36, 45), (4, 34, 47),
         (5, 36, 45), (6, 38, 43), (7, 40, 41)),
        ((0, 60, 61), (1, 58, 63), (2, 56, 65), (3, 54, 67),
         (4, 52, 69), (5, 54, 67), (6, 56, 65), (7, 58, 63),
         (8, 60, 61)),
        ((1, 80, 81), (2, 78, 83), (3, 76, 85), (4, 74, 87),
         (5, 76, 85), (6, 78, 83), (7, 80, 81)),
        ((2, 96, 97), (3, 94, 99), (4, 92, 101), (5, 94, 99),
         (6, 96, 97)),
    )
    star_stages = ((2,), (1, 3), (0, 4))
    star_stage_colours = (xb6, xblyellow, xbe)

    star_tier = max(1, min(3, int(star_tier)))
    print(
        "".join(
            f"[{row};1H#5[2K"
            for row in range(2, 11)
        ),
        end="",
    )
    star_rows = {}
    for star_group in range(len(star_groups)):
        for row, start_col, end_col in star_groups[star_group]:
            star_rows.setdefault(row, []).append((start_col, end_col))
    for row in star_rows:
        star_rows[row].sort()
    # paint the gray star catalog once
    for row in sorted(star_rows):
        for start_col, end_col in star_rows[row]:
            print(
                f"[{2 + row};{start_col}H#5"
                f"{xb7}{' ' * (end_col - start_col + 1)}{unbg}",
                end="",
                flush=False,
            )
    sys.stdout.flush()
    total_star_duration = {1: 0.0, 2: 0.3, 3: 0.7}[star_tier]
    star_stage_duration = total_star_duration / star_tier
    stage_delays = (0, 0.3, 0.4)

    # fill the middle star first, then the pairs beside it
    for star_stage in range(star_tier):
        if celebration_mode > 0 and celebration_mode < 3:
            time.sleep(stage_delays[star_stage])

        star_stage_rows = {}
        for star_group in star_stages[star_stage]:
            for row, start_col, end_col in star_groups[star_group]:
                star_stage_rows.setdefault(row, []).append((start_col, end_col))
        for row in star_stage_rows:
            star_stage_rows[row].sort()
        rows = sorted(star_stage_rows)
        stage_start = time.perf_counter()

        for row_index, row in enumerate(rows, start=1):
            if celebration_mode >= 3:
                # extreme: flash the row white before filling it
                for start_col, end_col in star_stage_rows[row]:
                    print(f"\x1b[{2 + row};{start_col}H\x1b#5{xbf}{' ' * (end_col - start_col + 1)}{unbg}", end="")
                sys.stdout.flush()
                star_hold = min(0.04, star_stage_duration / len(rows) * 0.45)
                if star_hold > 0:
                    time.sleep(star_hold)

            for start_col, end_col in star_stage_rows[row]:
                color = star_stage_colours[star_stage]
                print(f"\x1b[{2 + row};{start_col}H\x1b#5{color}{' ' * (end_col - start_col + 1)}{unbg}", end="")
            if celebration_mode >= 3:
                sys.stdout.flush()
                deadline = stage_start + star_stage_duration * row_index / len(rows)
                time.sleep(max(0, deadline - time.perf_counter()))
        sys.stdout.flush()


def battle_win_number_lines(number):
    from Scripts.functions import bignumber_db


    lines = []
    for row in range(5):
        digits = []
        for digit in str(number):
            digits.append(bignumber_db(digit)[row])
        lines.append("  ".join(digits))
    return lines


def battle_win_gold(amount, balance, row, counting=False):
    from Scripts.functions import bold, format_number, reset, visible_len, x7, xf, xlyellow


    amount_text = format_number(amount)
    balance_text = format_number(balance + amount)
    plain_text = f"¤ +{amount_text} gold → {balance_text}"
    # double-size text uses twice the cells
    column = max(1, (shutil.get_terminal_size(fallback=(128, 36)).columns - visible_len(plain_text) * 2) // 4)
    plus = f"{xlyellow}{bold}+{reset}"
    number = f"{xlyellow}{bold}{amount_text}{reset}"
    text = f"{xf}¤ {reset}{plus}{number}{xlyellow} gold{reset}{xf} → {reset}{x7}{balance_text}{reset}"
    color = xlyellow if counting else ""
    ending = reset if counting else ""
    print(f"""
\x1b[{row};1H\x1b[2K\x1b#3{color}{" " * (column - 1)}{text}{ending}
\x1b[{row + 1};1H\x1b[2K\x1b#4{color}{" " * (column - 1)}{text}{ending}
""", end="", flush=True)


def battle_win_colors(level, colors):
    from Scripts.functions import rgback, x8


    color = x8
    values = (94, 94, 94)
    for required_level, text_color, rgb_values in colors:
        if level >= required_level:
            color = text_color
            values = rgb_values

    dark_values = []
    for value in values:
        dark_values.append(max(0, round(value * 0.22)))
    return color, rgback(*values), rgback(*dark_values)


def battle_win_count_gold(totalgold, gold_balance_start, gold_row, celebration_mode):
    # timing and sound controls for the gold count
    from Scripts.functions import animations_enabled, draw_text, reset, rgb, sound, visible_len, xf


    gold_animation_duration = 0.675
    gold_animation_tick_amount = 25
    gold_animation_max_ticks = 10
    gold_animation_acceleration = 1.20
    gold_animation_pitch_rise = 0.16
    gold_animation_delay = 0.3
    confirmation_fade_duration = 0.5
    gold_animation_tick_amount = max(1, int(gold_animation_tick_amount))

    if totalgold > 0 and celebration_mode >= 2:
        gold_animation_tick_count = max(1, math.ceil(totalgold / gold_animation_tick_amount))
        gold_animation_tick_count = min(gold_animation_max_ticks, gold_animation_tick_count)
    else:
        gold_animation_tick_count = 0
    gold_animation_pitches = []

    gold_animation_started = False
    gold_animation_start = 0.0
    gold_animation_tick = 0
    gold_count = 0
    # gold next, then the continue prompt
    confirmation_prompt_text = "› press any key to continue ‹"
    confirmation_prompt = f"{xf}{confirmation_prompt_text}"
    confirmation_column = max(1, (shutil.get_terminal_size(fallback=(128, 36)).columns - visible_len(confirmation_prompt)) // 2 - 2)
    confirmation_prompt_frame = " " * visible_len(confirmation_prompt)
    draw_text(confirmation_column, 34, confirmation_prompt_frame)
    if totalgold > 0 and celebration_mode >= 2:
        # precache after the stars so the opening animation stays responsive
        for gold_tick in range(gold_animation_tick_count):
            gold_progress = (gold_tick + 1) / gold_animation_tick_count
            if gold_tick == 0:
                gold_pitch = 1.0
            else:
                gold_pitch = 1.0 + gold_animation_pitch_rise * (gold_progress ** 1.15)
            gold_animation_pitches.append(gold_pitch)
            sound(f"PRECACHE pickup_silver {gold_pitch:.4f}")
        time.sleep(gold_animation_delay)
        gold_animation_started = True
        gold_animation_start = time.perf_counter()

    # finish remaining gold ticks
    if totalgold > 0 and gold_animation_started:
        while gold_animation_tick < gold_animation_tick_count:
            gold_animation_tick += 1
            gold_progress = gold_animation_tick / gold_animation_tick_count
            gold_target = (
                gold_animation_start
                + gold_progress * gold_animation_duration
            )
            time.sleep(max(0, gold_target - time.perf_counter()))
            gold_count = min(totalgold, max(gold_count, 1, round(totalgold * gold_progress ** gold_animation_acceleration)))
            sound(
                f"pickup_silver "
                f"{gold_animation_pitches[gold_animation_tick - 1]:.4f}"
            )
            battle_win_gold(gold_count, gold_balance_start, gold_row, counting=True)
            confirmation_shade = round(55 + (242 - 55) * gold_progress)
            confirmation_prompt_frame = f"{rgb(confirmation_shade, confirmation_shade, confirmation_shade)}{confirmation_prompt_text}{reset}"
            print(f"\x1b[34;{confirmation_column}H\x1b#5{confirmation_prompt_frame}", end="", flush=True)

    battle_win_gold(totalgold, gold_balance_start, gold_row)

    if not gold_animation_started:
        if animations_enabled():
            for confirmation_step in range(1, 11):
                confirmation_progress = confirmation_step / 10
                confirmation_shade = round(55 + (242 - 55) * confirmation_progress)
                confirmation_prompt_frame = f"{rgb(confirmation_shade, confirmation_shade, confirmation_shade)}{confirmation_prompt_text}{reset}"
                draw_text(confirmation_column, 34, confirmation_prompt_frame)
                time.sleep(confirmation_fade_duration / 10)
        else:
            confirmation_prompt_frame = f"{xf}{confirmation_prompt_text}{reset}"
            draw_text(confirmation_column, 34, confirmation_prompt_frame)


def battle_win_draw_number(lines, row, column, width, color, bonus_text, highlight_rows=()):
    from Scripts.functions import background_blocks, pad_visible, reset, xbf


    frame = []
    for offset, raw_line in enumerate(lines):
        background = color
        if offset in highlight_rows:
            background = xbf
        rendered = pad_visible(background_blocks(raw_line, background), width)
        suffix = ""
        if offset == 4:
            suffix = f" {bonus_text}{reset}"
        frame.append(f"\x1b[{row + offset};{column}H\x1b#5{rendered}{suffix}")
    print("\n".join(frame), end="", flush=False)


def battle_win():
    # check remaining hp percentage
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.Screens.progression import reward_number_art
    from Scripts.functions import (
        animations_enabled, bold, cls, enemy, format_number, game, move, pad_visible, player,
        reset, rgb, screen_wipe, setting, shine, sound, unbold, visible_len, x2, x3, x4, x5,
        x7, x8, x9, xa, xb, xc, xd, xe, xf, xlorange, xlred, xlyellow,
    )


    # prepare the rewards
    remaining_hp_pct = (player.hp / player.total_hp) * 100
    if remaining_hp_pct >= 80:
        text = random.choice(["Excellent!", "Stellar performance!", "Outstanding!", "Perfect!", "Battle over!", "Well done!", "Nice work!", "You win!", "Victory!"])
        sound("end_excellent")
    elif remaining_hp_pct >= 50:
        text = random.choice(["Great job!", "Quick victory!", "Well played!", "Great performance!", "Battle over!", "Well done!", "Nice work!", "You win!", "Victory!"])
        sound("end_great")
    else:
        sound("end_good")
        text = random.choice(["Battle over!", "Well done!", "Nice work!", "You win!", "Victory!"])

    # celebration levels: 0 = minimal, 1 = small, 2 = regular, 3 = extreme
    celebration_mode = getattr(setting, "victory_celebration", 2)
    effective_setting = getattr(setting, "effective_setting", None)
    if callable(effective_setting):
        celebration_mode = effective_setting("victory_celebration")
    try:
        celebration_mode = max(0, min(3, int(celebration_mode)))
    except (TypeError, ValueError):
        celebration_mode = 2
    # keep reduced motion local to this animation
    if getattr(setting, "reduce_motion", False) or not animations_enabled():
        celebration_mode = 0
    
    # scale the xp reward from remaining health
    level_progress = max(0.0, (float(player.level) - 1.0) / 89.0)
    full_health_bonus = 8.0 * (150.0 / 8.0) ** (level_progress ** 1.33)
    health_ratio = max(0.0, min(1.0, remaining_hp_pct / 100.0))
    health_xp_bonus = round(full_health_bonus * health_ratio ** 0.75)
    if celebration_mode == 0:
        cls()
    else:
        screen_wipe("normal",10)
    
    totalxp = round(enemy.xp_reward + health_xp_bonus)
    gold_reward = max(0, int(enemy.gold_reward))
    totalgold = max(0, round(gold_reward * health_ratio ** 0.75))

    # local animation controls
    xp_animation_duration = 1.8
    xp_animation_tick_amount = 1
    star_to_number_delay = 0.2
    notice_fade_duration = 0.5
    title_animation_timeout = 0.05

    xp_animation_tick_amount = max(1, int(xp_animation_tick_amount))

    # keep live xp separate from the reward number
    animated_level = min(CHARACTER_MAX_LEVEL, max(1, int(getattr(player, "level", 1))))
    animated_xp = max(0, int(getattr(player, "xp", 0)))
    animated_xpneeded = max(1, int(getattr(player, "xpneeded", 1)))
    earned_xp = 0
    xp_required_for_next = animated_xpneeded
    if animated_level >= CHARACTER_MAX_LEVEL:
        xp_required_for_next = 0

    thresholds = [
        (0, x8), (5, x7), (10, xf), (15, x3), (20, x9), (25, xb),
        (30, x2), (35, xa), (40, xlorange), (45, xlyellow), (50, xe),
        (55, x5), (60, xd), (65, xlred), (70, xc), (75, x4),
        (80, rgb(184, 172, 246)), (85, rgb(254, 163, 98)),
        (90, rgb(186, 243, 219)), (95, rgb(255, 131, 101)),
        (100, rgb(227, 62, 57)),
    ]
    # remember rgb values too, no need to read ansi codes at every level-up
    level_colors = []
    color_milestones = []
    for required_level, color in thresholds:
        match = re.search(r"38;2;(\d+);(\d+);(\d+)m", color)
        if match:
            values = tuple(int(value) for value in match.groups())
        else:
            values = (94, 94, 94)
        level_colors.append((required_level, color, values))
        if required_level > 0:
            color_milestones.append(required_level)
    player_color, xp_color, xp_dark_color = battle_win_colors(animated_level, level_colors)
    levelup_notice = ""
    color_notice = ""
    levelup_notice_start = 0.0
    color_notice_start = 0.0
    notice_width = len("New color unlocked!")
    levelup_notice_frame = " " * notice_width
    color_notice_frame = " " * notice_width

    def battle_add_xp(amount):
        nonlocal animated_xp, animated_level, animated_xpneeded
        nonlocal levelup_notice, levelup_notice_start, color_notice, color_notice_start
        nonlocal player_color, xp_color, xp_dark_color

        # add xp, keep leveling until we don't have enough anymore
        animated_xp += amount
        while (
            animated_level < CHARACTER_MAX_LEVEL
            and animated_xp >= animated_xpneeded
        ):
            xp_for_next = animated_xpneeded
            animated_xp -= xp_for_next
            animated_level += 1
            sound("inside_levelup")
            levelup_notice = "Level up!"
            levelup_notice_start = time.perf_counter()
            if animated_level in color_milestones:
                color_notice = "New color unlocked!"
                color_notice_start = time.perf_counter()
            if animated_level < CHARACTER_MAX_LEVEL:
                xp_for_next = round(xp_for_next + 15 + animated_level / 4)
            animated_xpneeded = round(xp_for_next)
            player_color, xp_color, xp_dark_color = battle_win_colors(animated_level, level_colors)

    gold_balance_start = int(getattr(player, "money", 0))
    gold_row = 31

    title_text = random.choice([
        "your progress to level",
        "your advancement to level",
        "here's your progress to level",
        "your journey to level",
        "your path to level",
        "your quest to level",
    ])
    
    if celebration_mode > 0:
        move(4,1)

        print(f"""
#5{" "*120}
#3{xlyellow}                 ╭────────────────────────╮
#4{xlyellow}                 ╭────────────────────────╮
#3{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{xa}{bold}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{reset}{xlyellow}{" " * ((24 - len(text)) // 2)}│
#4{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{xa}{bold}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{reset}{xlyellow}{" " * ((24 - len(text)) // 2)}│
#3{xlyellow}                 ╰────────────────────────╯
#4{xlyellow}                 ╰────────────────────────╯
""")
    
    move(15,30)

    # minimal uses the final animated layout
    start_row = 5
    text_row = 13
    milestone_shifts = 0
    max_title_shifts = 5
    max_number_shifts = 5
    xp_bar_length = 50
    xp_notification_column = 33 + xp_bar_length + 6
    next_level = str(animated_level + 1) if animated_level < CHARACTER_MAX_LEVEL else "MAX"
    progress_text = f"{bold}{player_color}XP earned{unbold} {xf}· {title_text} {bold}{player_color}{next_level}:{reset}"
    xp_animation_tick_count = max(1, math.ceil(totalxp / xp_animation_tick_amount)) if totalxp > 0 else 1
    xp_animation_start = time.perf_counter()

    milestone_values = sorted(set(
        round(totalxp * milestone_ratio) for milestone_ratio in (0.8, 0.85, 0.9, 0.95, 0.98, 0.99, 1)
    )) if totalxp > 0 else []
    xp_milestones = milestone_values if celebration_mode > 0 else []
    milestone_index = 0
    if celebration_mode == 0:
        # match the animated resting coordinates
        milestone_count = min(max_title_shifts, len(set(milestone_values)))
        start_row += milestone_count
        text_row += min(max_number_shifts, milestone_count)
    if celebration_mode > 0:
        count_values = range(xp_animation_tick_count)
    else:
        count_values = range(1)
    extra_xp = 0
    bonus_label = ""
    bonus_text = " "

    # count the earned xp
    for xp_tick in count_values:
        if totalxp > 0:
            if celebration_mode == 0:
                xp_tick_start = 0
                xp_tick_end = totalxp
            else:
                xp_tick_start = xp_tick * xp_animation_tick_amount
                xp_tick_end = min(totalxp, (xp_tick + 1) * xp_animation_tick_amount)
            xp_tick_amount = max(0, xp_tick_end - xp_tick_start)
        else:
            xp_tick_amount = 0
        earned_xp = min(totalxp, earned_xp + xp_tick_amount)
        battle_add_xp(xp_tick_amount)

        while (
            milestone_index < len(xp_milestones)
            and earned_xp >= xp_milestones[milestone_index]
            and milestone_shifts < max_title_shifts
        ):
            print(
                "".join(
                    f"[{start_row + 1 + offset};1H[2K#5"
                    for offset in range(6)
                ),
                end="",
            )
            start_row += 1
            if milestone_shifts < max_number_shifts:
                print(
                    "".join(
                        f"[{row};1H#5[2K"
                        for row in range(text_row, text_row + 12)
                    ),
                    end="",
                )
                text_row += 1
            milestone_shifts += 1
            milestone_index += 1

        levelup_notice_frame = battle_win_notice(levelup_notice, levelup_notice_start, notice_width, notice_fade_duration)
        color_notice_frame = battle_win_notice(color_notice, color_notice_start, notice_width, notice_fade_duration)
        bonus_text = shine(text=bonus_label, offset=time.time(), bold=True, color=(242, 242, 242)) if bonus_label else " "
        art = reward_number_art(earned_xp, background=xp_color)
        length = max(visible_len(art[0]), visible_len(art[1]), visible_len(art[2]), visible_len(art[3]), visible_len(art[4]))
        text_column = max(1, shutil.get_terminal_size(fallback=(128, 36)).columns // 2 - (length // 2) - 3)
        next_level = str(animated_level + 1) if animated_level < CHARACTER_MAX_LEVEL else "MAX"
        progress_text = f"{bold}{player_color}XP earned{unbold} {xf}· {title_text} {bold}{player_color}{next_level}:{reset}"
        print(f"""
[{text_row};1H#5[2K[{text_row};{text_column}H{pad_visible(art[0], length)}
[{text_row+1};1H#5[2K[{text_row+1};{text_column}H{pad_visible(art[1], length)}
[{text_row+2};1H#5[2K[{text_row+2};{text_column}H{pad_visible(art[2], length)}
[{text_row+3};1H#5[2K[{text_row+3};{text_column}H{pad_visible(art[3], length)}
[{text_row+4};1H#5[2K[{text_row+4};{text_column}H{pad_visible(art[4], length)}{reset}
""",flush=False)
        
        battle_win_title(text, start_row)
        
        # xp bar - fill in the bar based on the current xp
        bar = battle_win_xp_bar(animated_level, animated_xp, animated_xpneeded,
                                xp_bar_length, xp_color, xp_dark_color)
        
        battle_win_progress(text_row, progress_text, bar, xp_bar_length,
                            xp_notification_column, levelup_notice_frame, color_notice_frame)
        
        
        if celebration_mode > 0 and totalxp > 0:
            target = xp_animation_start + (xp_tick + 1) * xp_animation_duration / xp_animation_tick_count
            time.sleep(max(0, target - time.perf_counter()))
    next_level = str(animated_level + 1) if animated_level < CHARACTER_MAX_LEVEL else "MAX"
    progress_text = f"{bold}{player_color}XP earned{unbold} {xf}· {title_text} {bold}{player_color}{next_level}:{reset}"
    print(f"""
    [{start_row+3};1H#3{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{xlyellow}{" " * ((24 - len(text)) // 2)}│
    [{start_row+4};1H#4{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{xlyellow}{" " * ((24 - len(text)) // 2)}│
    """,flush=True)
    extra_xp = 0
    bonus_label = ""
    bonus_text = " "
    if remaining_hp_pct >= 80:
        star_tier = 3
        extra_xp = 100 if animated_level >= CHARACTER_MAX_LEVEL else round(xp_required_for_next * 0.10)
        bonus_label = f"[+{format_number(extra_xp)} XP - excellent!]"
    elif remaining_hp_pct >= 50:
        star_tier = 2
        extra_xp = 50 if animated_level >= CHARACTER_MAX_LEVEL else round(xp_required_for_next * 0.05)
        bonus_label = f"[+{format_number(extra_xp)} XP - great!]"
    else:
        star_tier = 1
    if bonus_label:
        bonus_text = f"{reset}{bold}{xf}{bonus_label}{reset}"

    # show how well we did
    battle_win_stars(star_tier, celebration_mode)
    levelup_notice_frame = battle_win_notice(levelup_notice, levelup_notice_start, notice_width, notice_fade_duration)
    color_notice_frame = battle_win_notice(color_notice, color_notice_start, notice_width, notice_fade_duration)
    bonus_text = shine(text=bonus_label, offset=time.time(), bold=True, color=(242, 242, 242)) if bonus_label else " "
    final_art = reward_number_art(totalxp + extra_xp, background=xp_color)
    raw_number_lines = battle_win_number_lines(earned_xp)
    length = max(visible_len(line) for line in final_art)
    text_column = max(1, shutil.get_terminal_size(fallback=(128, 36)).columns // 2 - (length // 2) - 3)

    print(
        "".join(
            f"[{row};1H#5[2K"
            for row in range(text_row, text_row + 5)
        ),
        end="",
    )
    battle_win_draw_number(raw_number_lines, text_row, text_column, length, xp_color, bonus_text)
    bar = battle_win_xp_bar(animated_level, animated_xp, animated_xpneeded,
                            xp_bar_length, xp_color, xp_dark_color)
    battle_win_title(text, start_row)
    battle_win_progress(text_row, progress_text, bar, xp_bar_length,
                        xp_notification_column, levelup_notice_frame, color_notice_frame)

    if remaining_hp_pct >= 50 and celebration_mode >= 2:
        extra_xp_applied = False
        # sweep the big number
        shine_frames = (
            (0,),
            (0, 1),
            (0, 1, 2),
            (1, 2, 3),
            (2, 3, 4),
            (3, 4),
            (4,),
            (),
        )
        # keep the shine quick
        number_shine_delay = 0.04896
        number_shine_target = time.perf_counter() + (star_to_number_delay if celebration_mode >= 3 else number_shine_delay)
        for shine_index, highlight_rows in enumerate(shine_frames):
            if shine_index == 0:
                time.sleep(max(0, number_shine_target - time.perf_counter()))
            else:
                time.sleep(number_shine_delay)

            # apply the bonus when the shine begins
            if not extra_xp_applied:
                earned_xp = totalxp + extra_xp
                battle_add_xp(extra_xp)
                next_level = str(animated_level + 1) if animated_level < CHARACTER_MAX_LEVEL else "MAX"
                progress_text = f"{bold}{player_color}XP earned{unbold} {xf}· {title_text} {bold}{player_color}{next_level}:{reset}"
                raw_number_lines = battle_win_number_lines(earned_xp)
                extra_xp_applied = True
            levelup_notice_frame = battle_win_notice(levelup_notice, levelup_notice_start, notice_width, notice_fade_duration)
            color_notice_frame = battle_win_notice(color_notice, color_notice_start, notice_width, notice_fade_duration)
            bonus_text = shine(text=bonus_label, offset=time.time(), bold=True, color=(242, 242, 242)) if bonus_label else " "
            battle_win_draw_number(raw_number_lines, text_row, text_column, length, xp_color, bonus_text, highlight_rows)
            next_level = str(animated_level + 1) if animated_level < CHARACTER_MAX_LEVEL else "MAX"
            progress_text = f"{bold}{player_color}XP earned{unbold} {xf}· {title_text} {bold}{player_color}{next_level}:{reset}"
            bar = battle_win_xp_bar(animated_level, animated_xp, animated_xpneeded,
                                    xp_bar_length, xp_color, xp_dark_color)
            battle_win_title(text, start_row)
            battle_win_progress(text_row, progress_text, bar, xp_bar_length,
                                xp_notification_column, levelup_notice_frame, color_notice_frame)

    else:
        # apply the bonus after the stars
        earned_xp = totalxp + extra_xp
        battle_add_xp(extra_xp)
        levelup_notice_frame = battle_win_notice(levelup_notice, levelup_notice_start, notice_width, notice_fade_duration)
        color_notice_frame = battle_win_notice(color_notice, color_notice_start, notice_width, notice_fade_duration)
        bonus_text = shine(text=bonus_label, offset=time.time(), bold=True, color=(242, 242, 242)) if bonus_label else " "
        next_level = str(animated_level + 1) if animated_level < CHARACTER_MAX_LEVEL else "MAX"
        progress_text = f"{bold}{player_color}XP earned{unbold} {xf}· {title_text} {bold}{player_color}{next_level}:{reset}"
        raw_number_lines = battle_win_number_lines(earned_xp)
        battle_win_draw_number(raw_number_lines, text_row, text_column, length, xp_color, bonus_text)
        next_level = str(animated_level + 1) if animated_level < CHARACTER_MAX_LEVEL else "MAX"
        progress_text = f"{bold}{player_color}XP earned{unbold} {xf}· {title_text} {bold}{player_color}{next_level}:{reset}"
        bar = battle_win_xp_bar(animated_level, animated_xp, animated_xpneeded,
                                xp_bar_length, xp_color, xp_dark_color)
        battle_win_title(text, start_row)
        battle_win_progress(text_row, progress_text, bar, xp_bar_length,
                            xp_notification_column, levelup_notice_frame, color_notice_frame)
    # gold next, then the continue prompt
    battle_win_count_gold(totalgold, gold_balance_start, gold_row, celebration_mode)

    # fade the notices when needed
    if celebration_mode >= 1 and (bonus_label or levelup_notice or color_notice):
        bonus_column = text_column + length + 1
        fade_duration = notice_fade_duration
        fade_steps = 10
        for fade_step in range(1, fade_steps + 1):
            fade_progress = fade_step / fade_steps
            shade = round(242 + (55 - 242) * fade_progress)
            if bonus_label:
                print(f"[{text_row+4};{bonus_column}H#5{rgb(shade, shade, shade)}{unbold}{bonus_label}{reset}",end="",flush=True)
            levelup_notice_frame = battle_win_notice(levelup_notice, levelup_notice_start, notice_width, notice_fade_duration, strong=False)
            color_notice_frame = battle_win_notice(color_notice, color_notice_start, notice_width, notice_fade_duration, strong=False)
            print(f"[{text_row+9};{xp_notification_column}H#5{levelup_notice_frame}[{text_row+10};{xp_notification_column}H#5{color_notice_frame}",end="",flush=True)
            time.sleep(fade_duration / fade_steps)
        if bonus_label:
            print(f"[{text_row+4};{bonus_column}H#5{' ' * len(bonus_label)}{reset}",end="",flush=True)
        print(f"[{text_row+9};{xp_notification_column}H#5{' ' * notice_width}[{text_row+10};{xp_notification_column}H#5{' ' * notice_width}",end="",flush=True)

    # save xp and gold
    player.level = animated_level
    player.xp = animated_xp
    player.xpneeded = animated_xpneeded
    player.color = player_color
    player.money += totalgold
    player.save()

    # keep the title animated while waiting
    # show the rewards
    while True:
        print(f"""
[{start_row+3};1H#3{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{xlyellow}{" " * ((24 - len(text)) // 2)}│
[{start_row+4};1H#4{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{xlyellow}{" " * ((24 - len(text)) // 2)}│
""", flush=True)
        if celebration_mode >= 3 and totalgold > 0:
            battle_win_gold(totalgold, gold_balance_start, gold_row)
        if celebration_mode > 0 and animations_enabled():
            pressed_key = key(timeout=title_animation_timeout)
            if pressed_key == "TIMEOUT":
                continue
        else:
            pressed_key = key()
        break
    game.goto = mainmenu
    return


def after_attack():
    # if dead:
    from Scripts.functions import enemy, game, player, setting

    if player.hp <= 0:
        game.goto = battle_lose
        return
    elif enemy.hp <= 0:
        game.goto = battle_win
        return
    battle_show_data()
    time.sleep(setting.battle_turn_delay)
    if player.av >= 100 or enemy.av >= 100:
        # someone can still act
        turn = whose_turn()
        if turn == "player":
            battle_show_data()
            game.goto = player_turn
            return
        elif turn == "enemy":
            battle_show_data()
            game.goto = enemy_turn
            return
    else:
        game.goto = new_turn
        return


def battle_preparation():
    from Scripts import functions
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import (
        EnemyData, bind, bold, cls, d, enemy, format_number, game, player, reset, setting,
        unbold, xa, xb, xc, xf, xlred,
    )


    d.frombattle = False
    player.load()
    # Shared assignments live in 

    # test for now, nothing special:
    player.hp = player.total_hp
    cls()
    print("Entering battle...")

    # enemy data for testing:
    
    #
    enemies_list = [
        EnemyData(name="Goblin", hp=7000, attack=1000, defense=10, xp_reward=20, gold_reward=100, speed=110),
        EnemyData(name="Orc", hp=5000, attack=2, defense=1, xp_reward=50, gold_reward=250, speed=80),
        EnemyData(name="Troll", hp=8000, attack=3, defense=2, xp_reward=100, gold_reward=500, speed=60),
        EnemyData(name="Dragon", hp=15000, attack=5, defense=3, xp_reward=200, gold_reward=1000, speed=40),
        EnemyData(name="Dark Knight", hp=12000, attack=4, defense=4, xp_reward=150, gold_reward=750, speed=50),
        EnemyData(name="Necromancer", hp=10000, attack=3, defense=2, xp_reward=120, gold_reward=600, speed=70),
        EnemyData(name="Ancient Dragon", hp=20000, attack=6, defense=5, xp_reward=500, gold_reward=250, speed=30),
    ]    
    for enemy_data in enemies_list:
        apply_difficulty(enemy_data, setting.battle_difficulty)

    # give the player the option to choose an enemy to fight
    cls()
    difficulty = ("Easy", "Normal", "Hard", "Extreme")[setting.battle_difficulty]
    if setting.battle_difficulty == 3:
        difficulty = f"{unbold}{xlred}{difficulty}{xb}{bold}"
    print(f"{xb}{bold}=== CHOOSE AN ENEMY ({difficulty}) ==={reset}")
    for idx, enemy_data in enumerate(enemies_list, start=1):
        print(f"{xa}[{idx}]{xf} {enemy_data.name} (HP: {format_number(enemy_data.hp)}, ATK: {format_number(enemy_data.attack)}, DEF: {format_number(enemy_data.defense)}, SPD: {format_number(enemy_data.speed)})")
    print(f"{xc}[{bind.back.upper()}]{xf} Back to main menu")
    while True:
        k = key()
        if k.lower() in (bind.back, "esc"):
            game.goto = mainmenu
            return
        try:
            choice = int(k)
            if 1 <= choice <= len(enemies_list):
                enemy = enemies_list[choice - 1]
                functions.enemy = enemy
                break
        except ValueError:
            pass

    # and load!
    enemy.max_hp = enemy.hp
    # prepare action values
    player.av = 0
    enemy.av = 0
    d.av_difference = player.av - enemy.av
    av_required = 100
    d.av_required = av_required
    # simulate battle
    game.goto = battle_loop
    return


def record_battle_action(actor):
    from Scripts.functions import d

    lines = short_action_log(d.latest_action)
    if not lines:
        return
    history = list(getattr(d, "battle_action_history", []))
    history.append((actor, "  •  ".join(lines)))
    d.battle_action_history = history[-5:]


def battle_show_data():
    from Scripts.Settings.screen import simple_text
    from Scripts.functions import (
        bind, bold, cls, d, enemy, format_number, player, reset, setting, visible_len, x7, x8,
        xa, xb, xb4, xbb, xbc, xe, xf, xlred,
    )


    cls()

    def hp_bar(current, maximum, width=20):
        if maximum <= 0:
            pct = 0.0
        else:
            pct = max(0.0, min(1.0, current / maximum))
        fill = int(width * pct)
        empty = width - fill
        return f"{xa}{'█' * fill}{x8}{'░' * empty}{reset}"

    enemy_max_hp = max(getattr(enemy, "max_hp", getattr(enemy, "hp", 1)), 1)
    player_max_hp = max(getattr(player, "total_hp", getattr(player, "hp", 1)), 1)

    # status indicator of turns
    # get console width
    console_width = shutil.get_terminal_size(fallback=(128, 36)).columns//2
    if player.av >= enemy.av:
        # your turn
        turn_indicator = f"{xf}{xbb}{bold}→ Your turn! →"
        d.temp_player_turn_indicator = turn_indicator
        fill = f"{xbb} "
    else:
        turn_indicator = f"{xf}{xbc}{bold}← Enemy's turn! ←"
        d.temp_enemy_turn_indicator = turn_indicator
        fill = f"{xbc} "
    length = visible_len(turn_indicator)
    side = max(0, (console_width - length) // 2)
    extra = max(0, console_width - length - side)
    turn_text = fill * side + turn_indicator + fill * extra
    print(f"[1;1H#3{turn_text}")
    print(f"[2;1H#4{turn_text}")
    
    print()
    print()
    print(f"{reset}{bold}{xf}  → Battle ←{reset}")
    print()

    print(f"{bold}{xlred}{enemy.name}{reset}")
    print(f"  {xb4}⚔️ Enemy 1 of 1{reset}")
    health_display = setting.battle_health_display
    enemy_health = []
    if health_display in ("Bar", "Both number and bar"):
        enemy_health.append(hp_bar(enemy.hp, enemy_max_hp))
    if health_display in ("Number", "Both number and bar"):
        enemy_health.append(f"{xf}{format_number(enemy.hp)}/{format_number(enemy_max_hp)}{reset}")
    print(f"  {x7}HP{reset}  {'  '.join(enemy_health)}")
    if setting.battle_details == "Detailed":
        print(f"  {x7}{simple_text('ATK', 'Damage')}{reset} {xf}{format_number(enemy.attack)}{reset}  |  {x7}{simple_text('DEF', 'Block %')}{reset} {xf}{format_number(enemy.defense)}{reset}  |  {x7}{simple_text('SPD', 'Speed')}{reset} {xf}{format_number(enemy.speed)}{reset}")
    if setting.battle_details == "Detailed":
        print(f"  {x7}{simple_text('Action Value', 'Action points')}{reset}  {xb}{format_number(enemy.av)}{reset}  ({xf}{"+" if d.av_difference >= 0 else ""}{format_number(d.av_difference)}{reset})")
    print(f"  {x7}Reward:{reset} {xa}{format_number(enemy.xp_reward)} XP{reset} and {xe}{format_number(max(0, int(enemy.gold_reward)))} gold coins{reset}")
    print()

    print(f"{bold}{xa}▸ {player.name}{reset}")
    player_health = []
    if setting.player_health_display in ("Bar", "Both number and bar"):
        player_health.append(hp_bar(player.hp, player_max_hp))
    if setting.player_health_display in ("Number", "Both number and bar"):
        player_health.append(f"{xf}{format_number(player.hp)}/{format_number(player_max_hp)}{reset}")
    print(f"  {x7}HP{reset}  {'  '.join(player_health)}")
    av_label = simple_text("Action Value", "Action points")
    if setting.battle_details == "Detailed":
        print(f"  {x7}{av_label}{reset}  {xb}{format_number(player.av)}{reset}")
    if setting.battle_details == "Detailed":
        print(f"  {x7}{simple_text('ATK', 'Damage')}{reset} {xf}{format_number(player.total_dmg)}{reset}  |  {x7}{simple_text('DEF', 'Block %')}{reset} {xf}{format_number(player.total_def)}{reset}  |  {x7}{simple_text('SPD', 'Speed')}{reset} {xf}{format_number(player.speed)}{reset}")
    if setting.battle_details == "Detailed":
        print(f"  {x7}Regen{reset} {xf}{format_number(player.regen)}%{reset}  |  {x7}Lifesteal{reset} {xf}{format_number(player.life_steal)}%{reset}  |  {x7}Crit{reset} {xf}{format_number(player.crit_rate)}%{reset}")
    print()

    print(f"{bold}{xb}⚙️ {simple_text('Keybinds you can use:', 'Battle controls:')}{reset}")
    print(f"  {xf}{bind.attack.upper()}{reset} {x7}Attack{reset}  •  {xf}{bind.skill.upper()}{reset} {x7}Skill{reset}  •  {xf}{bind.ult.upper()}{reset} {x7}Ultimate{reset}  •  {xf}{bind.heal.upper()}{reset} {x7}Heal{reset}  •  {xf}{bind.forfeit.upper()}{reset} {x7}Forfeit{reset}")
    if setting.debug_shortcuts:
        print(f"  {xf}2{reset} {x7}Set HP to 20%{reset}  •  {xf}6{reset} {x7}Set HP to 60%{reset}  •  {xf}0{reset} {x7}Win battle{reset}")
    print()
    # if it's your turn or not,
    if player.av >= enemy.av:
        turn_indicator = f"{xa} Your turn!{reset}"
    else:
        turn_indicator = f"{xlred} Enemy's turn!{reset}"
    print(f"{bold}{x7}● Last action:{reset}{turn_indicator}")
    history_length = setting.battle_action_history_length
    history = getattr(d, "battle_action_history", [])
    if history_length > 1 and history:
        print(f"  {x7}Recent actions (last {history_length}):{reset}")
        for actor, action in history[-history_length:]:
            summary = re.sub(r"\x1b\[[0-9;]*m", "", action)
            print(f"  {xf}{actor}: {summary[:95]}{reset}")
    elif getattr(d, "latest_action", "").strip():
        lines = (short_action_log(d.latest_action) if setting.battle_short_action_log
                 else [line.strip() for line in d.latest_action.splitlines() if line.strip()][:4])
        for line in lines:
            print(f"  {line[:95]}")
        if not lines:
            print(f"  {x7}No action yet.{reset}")
    else:
        print(f"  {x7}Still nothing! Maybe try pressing some of the keys above, hmm?{reset}")


def enemy_attack():
    from Scripts.functions import d, enemy, format_number, game, player, reset, sound, x7, xa, xlred


    d.latest_action = ""
    sound("shield", channel="sfx", pan=0.35)
    dmgdealt = max(
        0,
        round(
            enemy.attack
            * (100 - player.total_def)
            / 100
            * getattr(player, "damage_taken_multiplier", 1)
        ),
    )
    player.hp -= dmgdealt
    if dmgdealt > 0:
        d.latest_action += f"{xlred}⚔  {format_number(dmgdealt)}{xa} DMG RCV{reset}"
    else:
        d.latest_action += f"{x7}⚔  Blocked{reset}"
    
    # if player hp is above max, set it to max
    if player.hp >= player.total_hp:
        player.hp = player.total_hp
    
    # add separator to latest action
    d.latest_action += f"\n{x7}{'─' * 60}{reset}\n"
    # action value decrease
    enemy.av -= 100
    d.av_difference = player.av - enemy.av
    record_battle_action("Enemy")
    battle_show_data()
    game.goto = after_attack
    return


def battle_attack():
    
    # add action value to enemy based on his speed
    from Scripts.functions import (
        d, enemy, format_number, game, player, reset, rgb, sound, x7, xa, xf, xlred,
    )


    player.av -= 100
    d.av_difference = player.av - enemy.av
    
    # normal hits (enemy.defense is a % reduction to damage, so 5 defense means 5% damage reduction):
    normal_damage, critical_damage = attack_damage(player, enemy)
    dmgdealt = normal_damage
    
    # if critical (chance triggers: random int 0-100, if it's less than player's crit chance, it's a crit):
    is_crit = random.random() * 100 < player.crit_rate
    if is_crit:
        dmgdealt = critical_damage
        d.latest_action = f"{rgb(255, 215, 0)}✴  CRIT!{reset} {format_number(dmgdealt)}{xa} DMG{reset}"
    else:
        d.latest_action = f"{xf}⚔  {format_number(dmgdealt)}{xa} DMG{reset}"
    
    enemy.hp -= dmgdealt
    sound("sword2", channel="sfx", pan=-0.35)
    
    # then, life steal (steal is float = % of damage dealt that is returned to you as HP):
    if player.life_steal > 0:
        steal_amount = round(
            dmgdealt
            * (player.life_steal / 100)
            * getattr(player, "healing_received_multiplier", 1)
        )
        player.hp = min(player.total_hp, player.hp + steal_amount)
        d.latest_action += f"\n{xlred}🩸 Life steal: {format_number(steal_amount)} HP stolen!{reset}"
        
    # if player hp is above max, set it to max
    if player.hp >= player.total_hp:
        player.hp = player.total_hp
    
    # add separator to latest action
    d.latest_action += f"\n{x7}{chr(9472) * 60}{reset}\n"
    record_battle_action("You")
    battle_show_data()
    game.goto = after_attack
    return


def battle_skill():
    from Scripts.functions import d, game, reset, x7

    d.latest_action = f"{x7}Skills are not available yet.{reset}"
    game.goto = player_turn
    return


def battle_ult():
    from Scripts.functions import d, game, reset, x7

    d.latest_action = f"{x7}Ultimates are not available yet.{reset}"
    game.goto = player_turn
    return


def battle_heal():
    from Scripts.functions import d, game, reset, x7

    d.latest_action = f"{x7}Healing items are not available yet.{reset}"
    game.goto = player_turn
    return


def battle_loop():
    from Scripts.functions import game

    game.goto = new_turn
    return
