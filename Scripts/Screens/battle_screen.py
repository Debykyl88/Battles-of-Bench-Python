from Scripts.Classes import warrior
from Scripts.functions import CHARACTER_MAX_LEVEL
from Scripts.battle import apply_difficulty
from Scripts.battle import attack_damage
from Scripts.console_input import key
import math
import random
from Scripts.encounters import (
    PERSONALITIES, TRAIT_DESCRIPTIONS, Expedition, action_cost,
    equipped_traits, focus_key, gear_drop, guard_key, healing_factor,
    player_action, resolve_enemy_action, scaled_enemy, store_gear,
)
from Scripts.battle import short_action_log
import shutil
import sys
import time


def _silence_battle_music():
    from Scripts.functions import game, sound
    if not getattr(game, "battle_music_paused", False):
        sound("STOP MUSIC")
        sound("STOP AMBIENT")
        game.battle_music_paused = True


def warrior_hit(player, enemy, power_percent=100, bonus_crit=0):
    base_damage, _ = attack_damage(player, enemy)
    damage = max(0, round(base_damage * power_percent / 100))
    if getattr(enemy, "guarding", False):
        damage = round(damage * .5)
    if getattr(player, "last_combat_action", "") == "skill" and getattr(player, "counterweight_ready", False):
        damage = round(damage * 1.35)
        player.counterweight_ready = False
    crit_rate = max(0, min(100, float(getattr(player, "crit_rate", 0)) + bonus_crit))
    critical = random.random() * 100 < crit_rate
    if critical:
        damage = round(damage * (1 + float(getattr(player, "crit_damage", 0)) / 100))
    if critical:
        player.action_critical = True
    return damage, critical


def finish_player_action(damage=0):
    from Scripts.functions import d, enemy, game, player, reset, x7

    if getattr(player, "action_critical", False) and "Quickening" in getattr(player, "combat_traits", ()):
        player.av += 12
        d.latest_action += "\nQuickening restored 12 AV."
    player.action_critical = False
    if damage > 0 and getattr(player, "life_steal", 0) > 0:
        stolen = round(
            damage * (player.life_steal / 100) * healing_factor(enemy)
            * getattr(player, "healing_received_multiplier", 1)
        )
        player.hp = min(player.total_hp, player.hp + stolen)
        d.latest_action += f"\n🩸 Life steal restored {stolen} HP."
    player.hp = min(player.total_hp, player.hp)
    enemy.hp = max(0, enemy.hp)
    d.av_difference = player.av - enemy.av
    d.latest_action += f"\n{x7}{'─' * 60}{reset}\n"
    lines = short_action_log(d.latest_action)
    if lines:
        history = list(getattr(d, "battle_action_history", []))
        history.append(("You", "  •  ".join(lines)))
        d.battle_action_history = history[-5:]
    battle_show_data()
    game.goto = after_attack


def battle():
    from Scripts.Screens.character_screen import character
    from Scripts.functions import cls, d, game


    _silence_battle_music()
    game.expedition = None
    d.frombattle = True
    d.first_turn = True
    d.latest_action = ""
    d.battle_action_history = []
    cls()
    game.goto = character # load stuff then immediately jump to battle2() from there
    return


def player_turn():
    from Scripts.Screens.battle_layout import command_target
    from Scripts.functions import bind, game, player, setting

    if not hasattr(player, "warrior_state"):
        player.warrior_state = warrior.WarriorState()
    keys = duel_keys(bind)
    battle_show_data(player_turn=True)
    while True:
        pressed = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(pressed, dict):
            index = command_target(pressed) if _left_click(pressed) else None
            move = tuple(keys)[index] if index is not None else None
        else:
            move = next((name for name, binding in keys.items() if binding == str(pressed).lower()), None)
        if move == "forfeit":
            if confirm_withdrawal():
                from Scripts.functions import record_lifetime
                record_lifetime(player, battles_withdrawn=1)
                player.save()
                abandon_expedition()
                return_from_adventure()
                return
            battle_show_data(True)
        elif move == "heal":
            if drink_potion():
                return
        elif move and player.warrior_state.available(move):
            if move == "empower":
                player.warrior_state.armed = not player.warrior_state.armed
                battle_show_data(True)
            else:
                game.goto = battle_attack if move == "attack" else lambda: battle_attack(move)
                return


def duel_keys(bind):
    return dict(warrior.bindings(bind), heal=getattr(bind, "heal", "h").lower(), forfeit=getattr(bind, "forfeit", "f").lower())


def confirm_withdrawal():
    from Scripts.functions import game, bind, setting
    from Scripts.Screens.battle_layout import _panel, _text, GOLD, WHITE
    run = getattr(game, "expedition", None)
    risk = f"Lose {run.gold} carried gold and {len(run.gear)} unbanked gear." if run else "Leave this battle without rewards."
    selected = False
    while True:
        box = [_text(row, 30, "", 68) for row in range(12, 22)]
        box.extend((_panel(12,21,(30,97)), _text(14,34,"Withdraw from battle?",58,GOLD),
                    _text(16,34,risk,58), _text(17,34,"No XP this encounter. Earlier XP stays.",58),
                    _text(19,34,("  " if selected else "› ") + "Keep fighting",24,WHITE if selected else GOLD),
                    _text(19,65,("› " if selected else "  ") + "Withdraw",25,GOLD if selected else WHITE)))
        _draw_battle_frame("".join(box))
        event = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(event, dict):
            if _left_click(event) and event.get("y")==18:
                if 33 <= event["x"] < 57: return False
                if 64 <= event["x"] < 89: return True
        elif event in ("esc", bind.back, bind.deny):
            return False
        elif event in ("left","right","tab"):
            selected = not selected
        elif event in ("enter",bind.confirm):
            return selected


def drink_potion():
    from Scripts.functions import player, enemy, game, HEALING_POTION_HEAL_PERCENT
    if not player.healing_potions or player.hp >= player.total_hp:
        battle_show_data(True, notice="Pouch empty" if not player.healing_potions else "Health full")
        return False
    free = player.duel_turn >= player.next_free_drink
    percent = HEALING_POTION_HEAL_PERCENT
    if "Second Wind" in player.combat_traits and player.hp * 2 < player.total_hp:
        percent += 8
    amount = min(player.total_hp-player.hp, round(player.total_hp*percent/100*healing_factor(enemy)*player.healing_received_multiplier))
    animate("heal", (1,2))
    player.healing_potions -= 1
    player.hp += amount
    player.next_free_drink = player.duel_turn + 2
    if not free:
        player.potion_slow = 2
    player.save()
    _record_battle_action("player", f"Drank a potion. Recovered {amount} HP.")
    animate("heal", (3,4), f"+{amount} HP")
    if free:
        battle_show_data(True)
    else:
        game.goto = battle_loop
    return not free


def battle_lose():
    from Scripts.functions import enemy, game, player, record_lifetime, setting
    from Scripts.Screens.battle_layout import _text, _panel, ROSE, GOLD
    from Scripts.Screens.duel_art import arena
    earned = round(enemy.xp_reward * .5 * (1 - enemy.hp / enemy.max_hp))
    starting = player.level
    if starting == CHARACTER_MAX_LEVEL:
        player.money += xp_conversion_gold(earned)
    else:
        player.xp += earned
        while player.level < CHARACTER_MAX_LEVEL and player.xp >= player.xpneeded:
            player.xp -= player.xpneeded
            player.level += 1
            if player.level < CHARACTER_MAX_LEVEL:
                player.xpneeded = round(player.xpneeded + 15 + player.level / 4)
            else:
                player.money += xp_conversion_gold(player.xp)
                player.xp = 0
    run = getattr(game, "expedition", None)
    lost = f"Lost {run.gold} carried gold and {len(run.gear)} gear." if run else ""
    record_lifetime(player, battles_lost=1, battle_xp_earned=earned)
    player.save()
    abandon_expedition()
    bar = battle_win_xp_bar(player.level,player.xp,player.xpneeded,42,"\x1b[48;2;177;135;141m","\x1b[48;2;62;58;70m")
    _draw_battle_frame("".join(("\x1b[2J",_panel(3,8,(30,96)),_text(5,54,"D E F E A T",25,ROSE),
        arena(player, enemy,"defeat"),_text(26,42,f"{enemy.name} won the duel.   +{earned} XP",70,GOLD),
        _text(28,42,bar,46),_text(29,42,f"Lv {player.level}   {player.xp}/{player.xpneeded} XP   " + ("Level up!" if player.level>starting else ""),55),
        _text(31,42,lost,65),_text(34,42,"Press a key or click to return home",55))))
    while True:
        event = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(event, dict):
            if _left_click(event):
                break
        elif isinstance(event, str) and event != "TIMEOUT":
            break
    return_from_adventure()


def battle_win_title(text, start_row):
    # draw the victory box
    from Scripts.functions import bold, reset, shine, xa, xlyellow


    print(f"""
[{start_row+1};1H#3{xlyellow}                 ╭────────────────────────╮
[{start_row+2};1H#4{xlyellow}                 ╭────────────────────────╮
[{start_row+3};1H#3{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{xa}{bold}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{reset}{xlyellow}{" " * (24 - len(text) - (24 - len(text)) // 2)}│
[{start_row+4};1H#4{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{xa}{bold}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{reset}{xlyellow}{" " * (24 - len(text) - (24 - len(text)) // 2)}│
[{start_row+5};1H#3{xlyellow}                 ╰────────────────────────╯
[{start_row+6};1H#4{xlyellow}                 ╰────────────────────────╯
""",flush=False)


def battle_win_progress(text_row, progress_text, bar, xp_bar_length,
                        xp_notification_column, levelup_notice_frame, color_notice_frame):
    # xp bar and the two notices beside it
    from Scripts.functions import reset, visible_len, xb0, xlyellow


    from Scripts.Screens.terminal_frame import compose_output
    frame = f"""
[{text_row+5};1H#5\x1b[0m\x1b[2K{xlyellow}{" "*(shutil.get_terminal_size(fallback=(126, 36)).columns - 1)}
[{text_row+6};1H#5\x1b[0m\x1b[2K{xlyellow}{" " * ((shutil.get_terminal_size(fallback=(126, 36)).columns - visible_len(progress_text)) // 2 - 3)}{progress_text}
[{text_row+7};1H#5\x1b[0m\x1b[2K{xlyellow}{" "*(shutil.get_terminal_size(fallback=(126, 36)).columns - 1)}
[{text_row+8};1H#5\x1b[0m\x1b[2K{xlyellow}{" "*33}{f"{xb0} "*(xp_bar_length+4)}{reset}
[{text_row+9};1H#5\x1b[0m\x1b[2K{xlyellow}{" "*33}{xb0}  {bar}{xb0}  {reset}
[{text_row+10};1H#5\x1b[0m\x1b[2K{xlyellow}{" "*33}{xb0}  {bar}{xb0}  {reset}
[{text_row+11};1H#5\x1b[0m\x1b[2K{xlyellow}{" "*33}{f"{xb0} "*(xp_bar_length+4)}{reset}
[{text_row+9};{xp_notification_column}H#5{levelup_notice_frame}
[{text_row+10};{xp_notification_column}H#5{color_notice_frame}
"""
    row_modes = "".join(f"\x1b[{row};1H\x1b#5" for row in range(text_row + 5, text_row + 12))
    print("\x1b[?2026h" + row_modes + compose_output(frame) + "\x1b[?2026l", end="", flush=True)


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
    if strong:
        style = bold
    else:
        style = unbold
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
    from Scripts.functions import bold, format_number, game, reset, visible_len, x7, xf, xlyellow


    amount_text = format_number(amount)
    balance_text = format_number(balance + amount)
    if getattr(game, 'expedition', None) is not None:
        label = 'carried'
    else:
        label = 'gold'
    plain_text = f"¤ +{amount_text} {label} → {balance_text}"
    # double-size text uses twice the cells
    column = max(1, (shutil.get_terminal_size(fallback=(128, 36)).columns - visible_len(plain_text) * 2) // 4)
    plus = f"{xlyellow}{bold}+{reset}"
    number = f"{xlyellow}{bold}{amount_text}{reset}"
    text = f"{xf}¤ {reset}{plus}{number}{xlyellow} {label}{reset}{xf} → {reset}{x7}{balance_text}{reset}"
    if counting:
        color = xlyellow
    else:
        color = ''
    if counting:
        ending = reset
    else:
        ending = ''
    print(f"""
\x1b[{row};1H\x1b[2K\x1b#3{color}{" " * (column - 1)}{text}{ending}
\x1b[{row + 1};1H\x1b[2K\x1b#4{color}{" " * (column - 1)}{text}{ending}
""", end="", flush=True)


def battle_win_colors(level, colors):
    from Scripts.functions import rgback, x8


    from Scripts.functions import player, rgb
    from Scripts.player_colors import color_values
    values = color_values(player, level)
    color = rgb(*values)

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


def xp_conversion_gold(xp):
    xp = max(0, int(xp))
    if xp <= 200:
        return xp
    return round(200 + 200 * math.log1p((xp - 200) / 200))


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
        frame.append(f"\x1b[{row + offset};1H\x1b#5\x1b[0m\x1b[2K\x1b[{row + offset};{column}H{rendered}{suffix}")
    print("\n".join(frame), end="", flush=False)


def battle_win():
    # check remaining hp percentage
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.Screens.progression import reward_number_art
    from Scripts.functions import (
        animations_enabled, bold, cls, enemy, format_number, game, move, pad_visible, player, record_lifetime,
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
    
    from Scripts.Screens.battle_layout import normal_rows
    print(normal_rows(), end="", flush=True)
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
    converted_xp = 0
    xp_required_for_next = animated_xpneeded
    if animated_level >= CHARACTER_MAX_LEVEL:
        xp_required_for_next = 0

    from Scripts.player_colors import PALETTE
    new_level_colors = []
    for (listed_level, listed__, listed_values) in PALETTE:
        new_level_colors.append((listed_level, rgb(*listed_values), listed_values))
    level_colors = new_level_colors
    new_color_milestones = []
    for (listed_level, listed___, listed___) in PALETTE:
        if listed_level > 1:
            new_color_milestones.append(listed_level)
    color_milestones = new_color_milestones
    player_color, xp_color, xp_dark_color = battle_win_colors(animated_level, level_colors)
    levelup_notice = ""
    color_notice = ""
    levelup_notice_start = 0.0
    color_notice_start = 0.0
    notice_width = len("New color unlocked!")
    levelup_notice_frame = " " * notice_width
    color_notice_frame = " " * notice_width

    def battle_add_xp(amount):
        nonlocal animated_xp, animated_level, animated_xpneeded, converted_xp
        nonlocal levelup_notice, levelup_notice_start, color_notice, color_notice_start
        nonlocal player_color, xp_color, xp_dark_color

        # xp earned at the cap converts directly; existing stored xp is preserved.
        if animated_level >= CHARACTER_MAX_LEVEL:
            converted_xp += amount
            return
        animated_xp += amount
        while (
            animated_level < CHARACTER_MAX_LEVEL
            and animated_xp >= animated_xpneeded
        ):
            xp_for_next = animated_xpneeded
            animated_xp -= xp_for_next
            animated_level += 1
            sound("craft1")
            levelup_notice = "Level up!"
            levelup_notice_start = time.perf_counter()
            if animated_level in color_milestones:
                color_notice = "New color unlocked!"
                color_notice_start = time.perf_counter()
            if animated_level < CHARACTER_MAX_LEVEL:
                xp_for_next = round(xp_for_next + 15 + animated_level / 4)
            animated_xpneeded = round(xp_for_next)
            player_color, xp_color, xp_dark_color = battle_win_colors(animated_level, level_colors)
            if animated_level >= CHARACTER_MAX_LEVEL:
                converted_xp += animated_xp
                animated_xp = 0

    run = getattr(game, "expedition", None)
    if run is not None and run.active:
        gold_balance_start = run.gold
    else:
        gold_balance_start = int(getattr(player, 'money', 0))
    gold_row = 31

    title_text = random.choice([
        "your progress to level",
        "your advancement to level",
        "here's your progress to level",
        "your journey to level",
        "your path to level",
        "your quest to level",
    ])

    def victory_progress_text():
        if animated_level >= CHARACTER_MAX_LEVEL:
            return f"{bold}{player_color}XP earned - automatically converted into gold:{reset}"
        next_level = animated_level + 1
        return (
            f"{bold}{player_color}XP earned{unbold} {xf}· {title_text} "
            f"{bold}{player_color}{next_level}:{reset}"
        )
    
    if celebration_mode > 0:
        move(4,1)

        print(f"""
#5{" "*120}
#3{xlyellow}                 ╭────────────────────────╮
#4{xlyellow}                 ╭────────────────────────╮
#3{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{xa}{bold}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{reset}{xlyellow}{" " * (24 - len(text) - (24 - len(text)) // 2)}│
#4{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{xa}{bold}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{reset}{xlyellow}{" " * (24 - len(text) - (24 - len(text)) // 2)}│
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
    progress_text = victory_progress_text()
    if totalxp > 0:
        xp_animation_tick_count = max(1, math.ceil(totalxp / xp_animation_tick_amount))
    else:
        xp_animation_tick_count = 1
    xp_animation_start = time.perf_counter()

    if totalxp > 0:
        milestone_values = sorted(set((round(totalxp * milestone_ratio) for milestone_ratio in (0.8, 0.85, 0.9, 0.95, 0.98, 0.99, 1))))
    else:
        milestone_values = []
    if celebration_mode > 0:
        xp_milestones = milestone_values
    else:
        xp_milestones = []
    milestone_index = 0
    if celebration_mode == 0:
        # match the animated resting coordinates
        milestone_count = min(max_title_shifts, len(set(milestone_values)))
        start_row += milestone_count
        text_row += min(max_number_shifts, milestone_count)
    # animate the earned reward at every level. at the level cap, the level
    # progress bar remains full while the number and moving title still animate.
    animate_xp = celebration_mode > 0
    if animate_xp:
        count_values = range(xp_animation_tick_count)
    else:
        count_values = range(1)
    extra_xp = 0
    bonus_label = ""
    bonus_text = " "

    # count the earned xp
    for xp_tick in count_values:
        if totalxp > 0:
            if not animate_xp:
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
        if bonus_label:
            bonus_text = shine(text=bonus_label, offset=time.time(), bold=True, color=(242, 242, 242))
        else:
            bonus_text = ' '
        art = reward_number_art(earned_xp, background=xp_color)
        length = max(visible_len(art[0]), visible_len(art[1]), visible_len(art[2]), visible_len(art[3]), visible_len(art[4]))
        text_column = max(1, shutil.get_terminal_size(fallback=(128, 36)).columns // 2 - (length // 2) - 3)
        progress_text = victory_progress_text()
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
        
        
        if animate_xp and totalxp > 0:
            target = xp_animation_start + (xp_tick + 1) * xp_animation_duration / xp_animation_tick_count
            time.sleep(max(0, target - time.perf_counter()))
    progress_text = victory_progress_text()
    print(f"""
    [{start_row+3};1H#3{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{xlyellow}{" " * (24 - len(text) - (24 - len(text)) // 2)}│
    [{start_row+4};1H#4{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{xlyellow}{" " * (24 - len(text) - (24 - len(text)) // 2)}│
    """,flush=True)
    extra_xp = 0
    bonus_label = ""
    bonus_text = " "
    if remaining_hp_pct >= 80:
        star_tier = 3
        if animated_level >= CHARACTER_MAX_LEVEL:
            extra_xp = 100
        else:
            extra_xp = round(xp_required_for_next * 0.1)
        bonus_label = f"[+{format_number(extra_xp)} XP - excellent!]"
    elif remaining_hp_pct >= 50:
        star_tier = 2
        if animated_level >= CHARACTER_MAX_LEVEL:
            extra_xp = 50
        else:
            extra_xp = round(xp_required_for_next * 0.05)
        bonus_label = f"[+{format_number(extra_xp)} XP - great!]"
    else:
        star_tier = 1
    if bonus_label:
        bonus_text = f"{reset}{bold}{xf}{bonus_label}{reset}"

    # show how well we did
    battle_win_stars(star_tier, celebration_mode)
    levelup_notice_frame = battle_win_notice(levelup_notice, levelup_notice_start, notice_width, notice_fade_duration)
    color_notice_frame = battle_win_notice(color_notice, color_notice_start, notice_width, notice_fade_duration)
    if bonus_label:
        bonus_text = shine(text=bonus_label, offset=time.time(), bold=True, color=(242, 242, 242))
    else:
        bonus_text = ' '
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
                progress_text = victory_progress_text()
                raw_number_lines = battle_win_number_lines(earned_xp)
                extra_xp_applied = True
            levelup_notice_frame = battle_win_notice(levelup_notice, levelup_notice_start, notice_width, notice_fade_duration)
            color_notice_frame = battle_win_notice(color_notice, color_notice_start, notice_width, notice_fade_duration)
            if bonus_label:
                bonus_text = shine(text=bonus_label, offset=time.time(), bold=True, color=(242, 242, 242))
            else:
                bonus_text = ' '
            battle_win_draw_number(raw_number_lines, text_row, text_column, length, xp_color, bonus_text, highlight_rows)
            progress_text = victory_progress_text()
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
        if bonus_label:
            bonus_text = shine(text=bonus_label, offset=time.time(), bold=True, color=(242, 242, 242))
        else:
            bonus_text = ' '
        progress_text = victory_progress_text()
        raw_number_lines = battle_win_number_lines(earned_xp)
        battle_win_draw_number(raw_number_lines, text_row, text_column, length, xp_color, bonus_text)
        progress_text = victory_progress_text()
        bar = battle_win_xp_bar(animated_level, animated_xp, animated_xpneeded,
                                xp_bar_length, xp_color, xp_dark_color)
        battle_win_title(text, start_row)
        battle_win_progress(text_row, progress_text, bar, xp_bar_length,
                            xp_notification_column, levelup_notice_frame, color_notice_frame)
    # gold next, then the continue prompt
    totalgold += xp_conversion_gold(converted_xp)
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
    run = getattr(game, "expedition", None)
    if run is not None and run.active:
        if run.reward(totalgold):
            record_lifetime(player, battles_won=1, battle_xp_earned=earned_xp)
    else:
        player.money += totalgold
        record_lifetime(player, battles_won=1, battle_xp_earned=earned_xp, battle_gold_earned=totalgold)
    player.save()
    game.battle_reward_offer = gear_drop(player.level)
    game.battle_reward_claimed = False

    # keep the title animated while waiting
    # show the rewards
    while True:
        print(f"""
[{start_row+3};1H#3{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{xlyellow}{" " * (24 - len(text) - (24 - len(text)) // 2)}│
[{start_row+4};1H#4{xlyellow}                 │{" " * ((24 - len(text)) // 2)}{shine(text=text,offset=time.time(),bold=True,color=(240, 232, 158))}{xlyellow}{" " * (24 - len(text) - (24 - len(text)) // 2)}│
""", flush=True)
        if celebration_mode >= 3 and totalgold > 0:
            battle_win_gold(totalgold, gold_balance_start, gold_row)
        if celebration_mode > 0 and animations_enabled():
            pressed_key = key(timeout=title_animation_timeout, mouse=getattr(setting, "mouse_controls", False))
            if pressed_key == "TIMEOUT":
                continue
        else:
            pressed_key = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(pressed_key, dict):
            if pressed_key.get("event") != "down" or pressed_key.get("button") != "left":
                continue
        elif not isinstance(pressed_key, str) or pressed_key == "TIMEOUT":
            continue
        break
    game.goto = battle_rewards
    return


def after_attack():
    from Scripts.functions import d, enemy, game, player
    from Scripts.functions import setting

    if player.hp <= 0:
        game.goto = battle_lose
    elif enemy.hp <= 0:
        game.goto = battle_win
    else:
        game.goto = battle_loop


def _draw_battle_frame(frame):
    print("\x1b[?2026h" + frame + "\x1b[?2026l", end="", flush=True)


def _left_click(event):
    return event.get("event") == "down" and event.get("button") == "left"


def battle_preparation():
    from Scripts import functions as api
    from Scripts.Screens.battle_layout import MODE_ROW, OPPONENT_ROW, preparation_frame, sidebar_target
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import EnemyData, bind, d, game, player, setting

    _silence_battle_music()
    d.frombattle = False
    player.load()
    api.refresh_player_core_stats()
    player.hp = player.total_hp
    game.expedition = None
    enemies = [
        scaled_enemy(index, player.level, EnemyData, setting.battle_difficulty)
        for index in range(7)
    ]
    expedition = False
    selected = 0
    drawn = None
    while True:
        if drawn != (selected, expedition):
            frame = preparation_frame(player, enemies, enemies[selected].difficulty, bind.back,
                                      selected=selected, expedition=expedition)
            _draw_battle_frame(frame)
            drawn = (selected, expedition)
        pressed = key(mouse=getattr(setting, "mouse_controls", False), hover=True)
        if isinstance(pressed, dict):
            clicked = _left_click(pressed)
            if clicked and sidebar_target(pressed, 29, 1, step=1) == 0:
                game.goto = mainmenu
                return
            if clicked and sidebar_target(pressed, MODE_ROW, 1, step=1) == 0:
                expedition = not expedition
            elif clicked or pressed.get("event") == "move":
                target = sidebar_target(pressed, OPPONENT_ROW, len(enemies))
                if target is not None:
                    selected = target
                    if clicked:
                        break
            continue
        if not isinstance(pressed, str):
            continue
        pressed = pressed.lower()
        if pressed in (bind.back.lower(), "esc"):
            game.goto = mainmenu
            return
        if pressed == "e":
            expedition = not expedition
        elif pressed in ("up", "down"):
            selected = (selected + (-1 if pressed == "up" else 1)) % len(enemies)
        elif pressed == "enter":
            break
        elif len(pressed) == 1 and "1" <= pressed <= str(len(enemies)):
            selected = int(pressed) - 1
            break
    if expedition:
        game.expedition = Expedition.create(selected)
        game.expedition.conditions[0] = "Clear skies"
    api.enemy = enemies[selected]
    prepare_combat_state()
    encounter_arrival()
    game.goto = battle_loop


def encounter_arrival():
    from Scripts.functions import enemy, game, animations_enabled, animation_rate, setting
    from Scripts.Screens.battle_layout import _text, BORDER, GOLD
    run = getattr(game, "expedition", None)
    label = f"Stage {run.stage+1}/{run.length}" if run else "Single battle"
    if animations_enabled() and setting.effective_setting("menu_transitions"):
        for width in (6, 14, 26):
            _draw_battle_frame("\x1b[2J" + _text(16, 63-width, "─"*(width*2),width*2,BORDER)
                               + _text(18,43,f"{label}   ·   {enemy.name}",48,GOLD)
                               + _text(20,63-width,"─"*(width*2),width*2,BORDER))
            time.sleep(.095/max(.1,animation_rate()))


def battle_show_data(player_turn=False, move="", phase=0, notice=""):
    from Scripts.Screens.battle_layout import combat_frame
    from Scripts.functions import bind, d, enemy, game, player, setting

    _silence_battle_music()
    _draw_battle_frame(combat_frame(
        player, enemy, setting, bind.attack, player_turn,
        getattr(d, "battle_action_history", ()), getattr(game, "expedition", None), duel_keys(bind), move, phase, notice,
    ))


def animate(move, phases, notice=""):
    from Scripts.functions import setting, animations_enabled, animation_rate
    if not animations_enabled():
        if 3 in phases:
            battle_show_data(move != "enemy", move, 3, notice)
        return
    for phase in phases:
        battle_show_data(move != "enemy", move, phase, notice)
        duration = getattr(setting, "battle_turn_delay", 0) * (.34 if phase == 3 else .22) / max(.1, animation_rate()) if getattr(setting, "battle_turn_delay", 0) else 0
        deadline = time.monotonic() + duration
        while time.monotonic() < deadline:
            if key(timeout=max(.001, deadline-time.monotonic()), mouse=setting.mouse_controls) == "TIMEOUT":
                break


def _record_battle_action(actor, detail):
    from Scripts.functions import d

    d.battle_action_history = [*getattr(d, "battle_action_history", ()), (actor, detail)][-5:]


def enemy_attack():
    from Scripts.functions import d, enemy, game, player
    animate("enemy",(1,2))
    defense = max(0, min(75, float(getattr(player, "total_def", 0))))
    damage = enemy.attack * (1 - defense / 100) * getattr(player, "damage_taken_multiplier", 1)
    if "Iron Skin" in getattr(player, "combat_traits", ()):
        damage *= .92
    damage = max(1, round(damage))
    state = getattr(player, "warrior_state", None)
    prevented = counter = 0
    if state is not None:
        state.gained_from_hit = False
        prevented, riposte = state.absorb(damage, warrior.mastery(player))
        damage -= prevented
        if player.hp > damage and riposte:
            counter = max(1, round(attack_damage(player, enemy)[0] * riposte / 100))

    damage = min(player.hp, damage)
    player.hp -= damage
    d.latest_action = f"{enemy.name} attacks for {damage} damage."
    d.last_battle_actor = "enemy"
    _record_battle_action("enemy", f"Dealt {damage} damage.")
    animate("enemy",(3,4),f"−{damage} HP" + (f" · Brace blocked {prevented}" if prevented else ""))
    if counter:
        animate("riposte",(1,2))
        counter = min(enemy.hp, counter)
        enemy.hp -= counter
        animate("riposte",(3,4),f"−{counter} HP")
    if prevented or counter:
        _record_battle_action("player", f"Brace blocked {prevented} damage." + (f" Riposte dealt {counter}." if counter else ""))
    game.goto = after_attack


def battle_attack(move="attack"):
    from Scripts.functions import d, enemy, game, player
    state = getattr(player, "warrior_state", None)
    if state is None:
        state = player.warrior_state = warrior.WarriorState()
    if not state.available(move):
        game.goto = player_turn
        return
    animate(move,(1,2))
    boost = state.spend(move, warrior.mastery(player))
    defense = enemy.defense / 2 if move == "skill" else enemy.defense
    base = max(0, int(player.total_dmg * (100 - defense) / 100))
    damage = base * warrior.power(player, move) / 100 * (1 + boost / 100)
    critical = random.random() * 100 < getattr(player, "crit_rate", 0)
    if critical:
        damage *= 1 + getattr(player, "crit_damage", 0) / 100
    if move == "attack" and "Keen Edge" in getattr(player, "combat_traits", ()):
        damage *= 1.08
    damage = max(1, round(damage))
    actual_damage = min(enemy.hp, damage)
    enemy.hp -= actual_damage
    healing = round(damage * max(0, getattr(player, "life_steal", 0)) / 100)
    if move == "attack" and "Mending" in getattr(player, "combat_traits", ()):
        healing += max(1, round(player.total_hp * .02))
    healing = round(healing * healing_factor(enemy) * getattr(player, "healing_received_multiplier", 1))
    healing = min(player.total_hp-player.hp, healing)
    player.hp += healing
    d.latest_action = f"{warrior.NAMES[move]} dealt {actual_damage} damage." + (" Critical hit!" if critical else "")
    if healing:
        d.latest_action += f" Recovered {healing} HP."
    d.last_battle_actor = "player"
    _record_battle_action("player", d.latest_action.replace("You attack for ", "Dealt ", 1))
    animate(move,(3,4),f"−{actual_damage} HP" + (" · Critical!" if critical else ""))
    game.goto = after_attack


def battle_loop():
    from Scripts.functions import game, player, enemy
    from Scripts.battle import initiative
    hero, player.av, enemy.av = initiative(player.av, enemy.av, player.speed, enemy.speed, player.potion_slow)
    if hero:
        player.duel_turn += 1
        player.potion_slow = max(0, player.potion_slow-1)
    game.goto = player_turn if hero else enemy_attack


def prepare_combat_state(carry=False):
    from Scripts.functions import armor, d, enemy, head, item, player, refresh_player_core_stats
    old = getattr(player, "warrior_state", None) if carry else None
    player.warrior_state = warrior.WarriorState(old.resolve, old.ultimate) if old else warrior.WarriorState()
    previous_max, previous_hp = player.total_hp, player.hp
    refresh_player_core_stats()
    # level-ups grant the new maximum's extra hp; existing damage carries forward.
    player.hp = min(player.total_hp, previous_hp + max(0, player.total_hp - previous_max))
    player.combat_traits = equipped_traits(item, armor, head)
    player.guarding = False
    player.counterweight_ready = False
    player.action_critical = False
    player.last_combat_action = None
    player.duel_turn = player.potion_slow = 0
    player.next_free_drink = 1
    player.av = enemy.av = 0
    d.first_turn = True
    d.latest_action = ""
    d.battle_action_history = []


def abandon_expedition():
    from Scripts.functions import game
    run = getattr(game, "expedition", None)
    if run is not None:
        run.abandon()
    game.expedition = None


def bank_expedition():
    from Scripts.functions import PROJECT_ROOT, game, player, record_lifetime, setting
    from Scripts.save_backups import backup_transaction
    run = getattr(game, "expedition", None)
    if run is None or not run.active:
        return
    created = []
    previous_player = vars(player).copy()
    try:
        with backup_transaction(PROJECT_ROOT):
            for drop in run.gear:
                created.append(store_gear(PROJECT_ROOT, drop, getattr(setting, "backup_count", 3)))
            player.money += run.gold
            record_lifetime(player, battle_gold_earned=run.gold)
            player.save()
    except OSError:
        # a failed bank can be retried without duplicating earlier item writes.
        vars(player).clear()
        vars(player).update(previous_player)
        for path in created:
            path.unlink(missing_ok=True)
        raise
    run.gold = 0
    run.gear.clear()
    run.active = False
    game.expedition = None


def battle_decision(title, lines, options, shop=False):
    from Scripts.Screens.battle_layout import DECISION_ROW, SHOP_ROW, decision_frame, sidebar_target
    from Scripts.functions import game, player, setting

    selected = 0
    message = ""
    drawn = None
    while True:
        if drawn != (selected, message):
            _draw_battle_frame(decision_frame(title, lines, options, selected, shop=shop, message=message))
            drawn = (selected, message)
        event = key(mouse=getattr(setting, "mouse_controls", False), hover=True)
        if isinstance(event, dict):
            clicked = _left_click(event)
            if clicked and shop and sidebar_target(event, SHOP_ROW, 1, step=1) == 0:
                event = "p"
            else:
                if clicked or event.get("event") == "move":
                    target = sidebar_target(event, DECISION_ROW, len(options))
                    if target is not None:
                        selected = target
                        if clicked:
                            return selected
                continue
        if not isinstance(event, str):
            continue
        event = event.lower()
        if event in ("up", "down"):
            selected = (selected + (-1 if event == "up" else 1)) % len(options)
        elif event in ("enter", "space"):
            return selected
        elif len(event) == 1 and "1" <= event <= str(len(options)):
            return int(event) - 1
        elif event == "p" and shop:
            run = getattr(game, "expedition", None)
            price = 50 + 8 * player.level
            if run is not None and run.active and run.gold >= price:
                run.gold -= price
                player.healing_potions += 1
                player.save()
                lines = [f"At risk: {run.gold} gold and {len(run.gear)} pieces of gear." if line.startswith("At risk:") else f"Health {player.hp} / {player.total_hp}; potions {player.healing_potions}." if line.startswith("Health ") else line for line in lines]
                message = f"Bought a potion. Carried gold: {run.gold}. Potions: {player.healing_potions}."
            else:
                message = f"Need {price} carried gold."


def battle_rewards():
    from Scripts.functions import PROJECT_ROOT, enemy, game, player, setting
    from Scripts.functions import record_lifetime
    from Scripts.save_backups import backup_transaction
    run = getattr(game, "expedition", None)
    in_run = run is not None and run.active
    offer = getattr(game, "battle_reward_offer", None)
    if offer is None:
        offer = game.battle_reward_offer = gear_drop(player.level)
    if not getattr(game, "battle_reward_claimed", False):
        category, parts = offer
        choice = battle_decision("CHOOSE YOUR SPOILS", [
            "Victory! XP is already secured.",
            f"Health: {player.hp} / {player.total_hp}",
            f"Carried gold: {run.gold}" if in_run else "Battle gold has been secured.",
            "Choose one reward. Gear can be salvaged later for gold and magic dust.",
            "Magic dust upgrades fragments; gold upgrades equipment.",
            f"Offered gear: {category}, level {parts[3]}.",
            f"Base {'ATK' if category == 'Weapons' else 'DEF'}: {parts[4]} (scales with item level).",
        ], [
            ("Gold", f"Gain {round(enemy.gold_reward * .5)} extra gold."),
            ("Rest and supplies", "Restore 30% HP and receive 1 Healing Potion."),
            (parts[2], TRAIT_DESCRIPTIONS[parts[10] if category == "Weapons" else parts[6]]),
        ])
        previous_player = vars(player).copy()
        previous_gold = run.gold if in_run else None
        previous_gear = list(run.gear) if in_run else None
        created_path = None
        try:
            with backup_transaction(PROJECT_ROOT):
                if choice == 0:
                    bonus = round(enemy.gold_reward * .5)
                    if in_run:
                        run.gold += bonus
                    else:
                        player.money += bonus
                        record_lifetime(player, battle_gold_earned=bonus)
                elif choice == 1:
                    player.hp = min(player.total_hp, player.hp + round(player.total_hp * .30))
                    player.healing_potions += 1
                elif in_run:
                    run.gear.append(offer)
                else:
                    created_path = store_gear(PROJECT_ROOT, offer, getattr(setting, "backup_count", 3))
                player.save()
        except Exception:
            vars(player).clear()
            vars(player).update(previous_player)
            if in_run:
                run.gold = previous_gold
                run.gear[:] = previous_gear
            if created_path is not None:
                created_path.unlink(missing_ok=True)
            raise
        game.battle_reward_claimed = True
    if in_run:
        game.goto = expedition_camp
    else:
        return_from_adventure()


def expedition_camp():
    from Scripts.functions import EnemyData, game, player, setting
    run = getattr(game, "expedition", None)
    if run is None or not run.active:
        return_from_adventure()
        return
    if run.complete:
        bank_expedition()
        return_from_adventure()
        return
    next_stage = run.stage + 1
    upcoming = scaled_enemy(run.route[next_stage], player.level, EnemyData,
                            setting.battle_difficulty, next_stage, run.conditions[next_stage])
    choice = battle_decision("CAMP · LEAVE OR PUSH ON?", [
        f"Cleared {run.stage + 1} / {run.length} encounters.",
        f"Health {player.hp} / {player.total_hp}; potions {player.healing_potions}.",
        f"At risk: {run.gold} gold and {len(run.gear)} pieces of gear.",
        "Defeat, forfeit or closing the game loses unbanked loot. XP stays.",
        f"NEXT: Lv{upcoming.level} {upcoming.name} · {upcoming.personality}",
        f"HP {upcoming.hp} · ATK {upcoming.attack} · DEF {upcoming.defense}%",
        f"Encounter condition: {upcoming.condition}",
        f"Camp shop: Healing Potion for {50 + 8 * player.level} carried gold.",
    ], [("Continue", "Carry your current HP forward; rewards and danger increase."),
        ("Cash out", "Secure all carried gold and gear, then return home.")], shop=True)
    if choice == 1:
        bank_expedition()
        return_from_adventure()
        return
    if not run.advance():
        return
    from Scripts import functions
    functions.enemy = upcoming
    prepare_combat_state(carry=True)
    game.battle_reward_claimed = False
    encounter_arrival()
    game.goto = battle_loop


def return_from_adventure():
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import game
    game.circle_transition_to_mainmenu = True
    game.goto = mainmenu
