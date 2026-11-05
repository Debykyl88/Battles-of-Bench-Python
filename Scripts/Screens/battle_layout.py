import re
import textwrap
from Scripts.Screens.terminal_frame import fit_text, compose_output
from Scripts.encounters import CONDITIONS, PERSONALITIES, TRAIT_DESCRIPTIONS, action_cost, focus_key, guard_key, intent_text

RESET = '\x1b[0m'
BOLD = '\x1b[1m'
MUTED = '\x1b[38;2;135;143;156m'
WHITE = '\x1b[38;2;232;235;241m'
MINT = '\x1b[38;2;186;243;219m'
ROSE = '\x1b[38;2;255;173;173m'
BLUE = '\x1b[38;2;174;211;245m'
GOLD = '\x1b[38;2;255;222;159m'


def normal_rows():
    # use normal-width terminal rows.
    return ''.join(f'\x1b[{row};1H\x1b#5' for row in range(1, 37)) + RESET


def _number(value):
    if isinstance(value, (int, float)):
        return f'{value:,.0f}'
    else:
        return str(value)


def _box(row, col, width, title, lines, color=MINT):
    inner = width - 2
    output = [f'\x1b[{row};{col}H{color}╭' + '─' * inner + '╮']
    for i, text in enumerate([BOLD + title, *lines]):
        output.append(f'\x1b[{row+i+1};{col}H{color}│{RESET} '
                      + fit_text(text, inner - 2) + f' {color}│')
    output.append(f'\x1b[{row+len(lines)+2};{col}H{color}╰' + '─' * inner + '╯')
    return ''.join(output) + RESET


def _header(title, subtitle):
    # draw the background and heading together.
    return ''.join(f'\x1b[{r};1H\x1b#5{RESET}' + ' ' * 125 for r in range(1, 36)) + (
        f'\x1b[2;4H{MUTED}B A T T L E S   O F   B E N C H'
        f'\x1b[3;4H{MINT}{BOLD}{title}{RESET}'
        f'\x1b[5;4H{MUTED}{fit_text(subtitle, 118)}')


def preparation_frame(player, enemies, difficulty, back_key, selected=0, number=_number, expedition=False):
    output = [_header('BATTLE PREPARATION', ('EXPEDITION · 3–5 fights · carried loot at risk · [E] Single battle' if expedition else 'SINGLE BATTLE · choose an opponent · [E] Switch to expedition'))]
    chosen = enemies[selected]
    output.append(_box(8, 3, 68, 'YOUR FIGHTER', [
        WHITE + str(player.name),
        'Health   ' + number(player.total_hp),
        'Attack   ' + number(player.total_dmg),
        'Defense  ' + number(player.total_def) + '%',
        'Speed    ' + number(player.speed),
        '', GOLD + 'SELECTED OPPONENT',
        WHITE + str(chosen.name),
        MUTED + f'HP {number(chosen.hp)}  ·  ATK {number(chosen.attack)}  ·  DEF {number(chosen.defense)}%',
        MUTED + f'Speed {number(chosen.speed)}  ·  {difficulty} difficulty',
        BLUE + 'Intent: ' + intent_text(chosen),
        MUTED + PERSONALITIES.get(getattr(chosen, 'personality', ''), ''),
        GOLD + getattr(chosen, 'condition', 'Clear skies') + ':',
        MUTED + CONDITIONS.get(getattr(chosen, 'condition', ''), 'Standard combat rules.'),
    ]))
    for i, enemy in enumerate(enemies):
        is_selected = i == selected
        if is_selected:
            marker = '▶ '
        else:
            marker = '  '
        reward_label = f'+{number(enemy.xp_reward)} XP / {number(enemy.gold_reward)}g'
        title = f'{marker}[{i+1}] {enemy.name}  {reward_label}'
        detail = (f'HP {number(enemy.hp)} · ATK {number(enemy.attack)} · '
                  f'DEF {number(enemy.defense)}% · SPD {number(enemy.speed)}')
        output.append(_box(8 + i * 4, 75, 49, title, [
            (WHITE if is_selected else MUTED) + detail,
        ], color=GOLD if is_selected else (BLUE, MINT, GOLD, ROSE, BLUE)[i % 5]))
    output.append(_box(25, 3, 68, 'REWARDS', [
        GOLD + f'{number(chosen.xp_reward)} XP  ·  Gold {number(chosen.gold_reward)}',
        MUTED + 'Health bonus + a choice of gold, recovery or gear.',
        MUTED + ('XP secured each fight; cash out to secure gold and gear.' if expedition else 'Gold and chosen equipment are secured after victory.'),
    ], BLUE))
    output.append(f'\x1b[33;4H{MUTED}[↑/↓] Browse · [Enter] Fight · [1–{len(enemies)}] Pick')
    output.append(f'\x1b[34;4H{MUTED}[E] Change mode · [{back_key.upper()} / Esc] Back{RESET}')
    return normal_rows() + compose_output(''.join(output))


def combat_frame(player, enemy, settings, bindings, latest_action='', history=(), number=_number):
    your_turn = player.av >= enemy.av
    condition = getattr(enemy, 'condition', 'Clear skies')
    if your_turn:
        turn = 'YOUR TURN'
    else:
        turn = 'ENEMY TURN'
    output = [_header('BATTLE', f'{turn} · {condition}: {CONDITIONS.get(condition, CONDITIONS["Clear skies"])}')]
    for row, actor, title, color, maximum, display in (
        (8, player, 'YOUR FIGHTER', MINT, player.total_hp, settings.player_health_display),
        (16, enemy, 'NEXT: ' + intent_text(enemy), ROSE, getattr(enemy, 'max_hp', enemy.hp), settings.battle_health_display),
    ):
        attack = getattr(actor, 'total_dmg', getattr(actor, 'attack', 0))
        defense = getattr(actor, 'total_def', getattr(actor, 'defense', 0))
        detail = f'ATK {number(attack)}  ·  DEF {number(defense)}%  ·  SPD {number(actor.speed)}'
        if actor is player:
            extra = (f'Regen {number(getattr(player, "regen", 0))}%  ·  Lifesteal {number(getattr(player, "life_steal", 0))}%  ·  Crit {number(getattr(player, "crit_rate", 0))}%')
        else:
            extra = f'Reward  {number(enemy.xp_reward)} XP  ·  {number(enemy.gold_reward)} gold'
            weakened = float(getattr(enemy, 'attack_debuff_percent', 0))
            turns_left = int(getattr(enemy, 'attack_debuff_turns', 0))
            if weakened > 0 and turns_left > 0:
                extra += f'  ·  ATK −{number(weakened)}% ({turns_left} hits)'
        hp = max(0, actor.hp)
        ratio = max(0, min(1, hp / max(1, maximum)))
        fill = round(34 * ratio)
        bar = MINT + '━' * fill + MUTED + '─' * (34 - fill)
        number_text = WHITE + number(hp) + MUTED + ' / ' + number(maximum)
        if display == 'Number':
            health = number_text
        elif display == 'Bar':
            health = bar
        else:
            health = bar + '  ' + number_text
        output.append(_box(row, 3, 68, title, [
            WHITE + BOLD + str(actor.name), health,
            MUTED + (detail if settings.battle_details == 'Detailed' else ''),
            MUTED + (f'Action value  {number(actor.av)} / 100' if settings.battle_details == 'Detailed' else ''),
            MUTED + (extra if settings.battle_details == 'Detailed' or actor is enemy else ''),
        ], color))
    main_level = max(1, min(10, int(getattr(player, 'skill_main', 1))))
    skill_level = max(1, min(10, int(getattr(player, 'skill_skill', 1))))
    ult_level = max(1, min(10, int(getattr(player, 'skill_ult', 1))))
    main_cost = getattr(player, 'main_cost', 100)
    double_tap_cost = getattr(player, 'double_tap_cost', main_cost)
    skill_cost = action_cost(enemy, getattr(player, 'skill_cost', 125), 'skill')
    ult_cost = action_cost(enemy, getattr(player, 'ult_cost', 150), 'ult')
    skill_name = getattr(player, 'skill_name', 'Skill') or 'Skill'
    ult_name = getattr(player, 'ult_name', 'Ultimate') or 'Ultimate'
    main_name = getattr(player, 'main_name', 'Attack') or 'Attack'
    main_damage = getattr(player, 'main_dmg', 100)
    skill_damage = getattr(player, 'skill_dmg', 150)
    ult_damage = getattr(player, 'ult_dmg', 15)
    if getattr(player, 'stronger_ult', False):
        ult_pulses = 5
    else:
        ult_pulses = 4
    potion_count = max(0, int(getattr(player, 'healing_potions', 0)))
    action_cards = (
        ('attack', main_name, f'{main_damage}% power · {main_cost} AV' + (f' · 2-hit at {double_tap_cost}' if getattr(player, 'double_tap', False) else '')),
        ('skill', skill_name, f'Lv{skill_level} · {skill_damage}% · {skill_cost} AV' + (' · ATK down' if getattr(player, 'stronger_skill', False) else '')),
        ('ult', ult_name, f'100% + {ult_pulses}×{ult_damage}% · +{getattr(player, "ult_crit_percent", 0)}% crit · {ult_cost} AV'),
        ('heal', 'Healing Potion', f'{potion_count} left · restores 24% max HP · 100 AV'),
        ('guard_action', 'Guard', f'100 AV · reduce next hit by {65 if condition == "Crosswind" else 55}%; does not stack.'),
        ('forfeit', 'Forfeit', 'Leave; unbanked expedition loot is lost.'),
    )
    for i, (attr, name, description) in enumerate(action_cards):
        row = 6 + i * 3
        if attr == 'guard_action':
            button = guard_key(bindings)
        else:
            button = getattr(bindings, attr)
        if attr == 'forfeit':
            color = ROSE
        else:
            color = BLUE
        output.append(f'\x1b[{row};75H{color}{BOLD}' + fit_text(f'[{button.upper()}] {name}', 49))
        output.append(f'\x1b[{row+1};75H{MUTED}' + fit_text(description, 49))
    traits = ', '.join(sorted(getattr(player, 'combat_traits', ()))) or 'None'
    output.append(f'\x1b[24;4H{GOLD}' + fit_text('Gear: ' + traits, 65))
    output.append(f'\x1b[24;75H{BLUE}' + fit_text(f'[{focus_key(bindings).upper()}] Focus: +35 AV; enemy acts next', 49))
    count = max(1, min(5, settings.battle_action_history_length))
    if count > 1 and history:
        new_lines = []
        for (listed_actor, listed_action) in history[-count:]:
            new_lines.append(WHITE + str(listed_actor) + MUTED + '  ·  ' + re.sub('\\x1b\\[[0-9;]*m', '', listed_action).replace('\n', ' '))
        lines = new_lines
    else:
        lines = [line.strip() for line in latest_action.splitlines() if line.strip() and not set(line.strip()) <= {'─'}][-5:]
    lines = (lines or [MUTED + 'Your next move starts here.'])[-5:]
    output.append(_box(25, 3, 121, 'BATTLE LOG', lines + [''] * (5 - len(lines)), BLUE))
    hint = 'Skill / ultimate interrupts Heavy or Mend. Guard reduces the next hit.'
    if getattr(settings, 'debug_shortcuts', False):
        hint += '  Debug: [2] 20% HP  [6] 60% HP  [0] Win'
    output.append(f'\x1b[34;4H{MUTED}{fit_text(hint, 118)}{RESET}')
    return normal_rows() + compose_output(''.join(output))


def decision_frame(title, lines, options, selected=0, shop=False):
    output = [_header(title, 'Choose with arrows and Enter, or press an option number.')]
    new_wrapped = []
    for listed_line in lines:
        for listed_part in textwrap.wrap(listed_line, 62) or ['']:
            new_wrapped.append(WHITE + listed_part)
    wrapped = new_wrapped
    output.append(_box(8, 3, 68, 'YOUR JOURNEY', wrapped[:22], BLUE))
    for index, (name, description) in enumerate(options):
        output.append(_box(8 + index * 5, 75, 49,
                           f'[{index + 1}] {name}', [MUTED + line for line in textwrap.wrap(description, 43)[:2]],
                           GOLD if index == selected else BLUE))
    hint = '[↑/↓] Choose  ·  [Enter] Confirm'
    if shop:
        hint += '  ·  [P] Buy a potion with carried gold'
    output.append(f'\x1b[34;4H{MUTED}' + fit_text(hint, 118))
    return normal_rows() + compose_output(''.join(output))
