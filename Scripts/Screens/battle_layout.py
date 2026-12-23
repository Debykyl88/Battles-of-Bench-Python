from Scripts.Classes import warrior
from Scripts.battle import initiative
from Scripts.Screens.duel_art import arena, art_lines, sprite
from textwrap import wrap

from Scripts.Screens.terminal_frame import fit_text
from Scripts.Settings.key_labels import settings_key_label

RESET = "\x1b[0m"
BOLD = "\x1b[1m"
BORDER = "\x1b[38;2;92;105;125m"
MUTED = "\x1b[38;2;170;182;203m"
WHITE = "\x1b[38;2;232;235;241m"
MINT = "\x1b[38;2;186;243;219m"
ROSE = "\x1b[38;2;255;173;173m"
BLUE = "\x1b[38;2;174;211;245m"
GOLD = "\x1b[38;2;255;222;159m"

SIDEBAR = (3, 36)
DETAIL = (38, 124)
MODE_ROW = 9
OPPONENT_ROW = 13
DECISION_ROW = 11
ATTACK_ROW = 14
SHOP_ROW = 25


def normal_rows():
    # use normal-width terminal rows.
    return ''.join(f'\x1b[{row};1H\x1b#5' for row in range(1, 37)) + RESET


def _number(value):
    return f"{value:,.0f}" if isinstance(value, (int, float)) else str(value)


def _text(row, col, value, width, style=WHITE):
    return f"\x1b[{row};{col}H{RESET}{style}" + fit_text(value, width)


def _panel(top, bottom, columns):
    left, right = columns
    rule = "─" * (right - left - 1)
    lines = [_text(top, left, "╭" + rule + "╮", len(rule) + 2, BORDER)]
    for row in range(top + 1, bottom):
        lines.extend((_text(row, left, "│", 1, BORDER), _text(row, right, "│", 1, BORDER)))
    lines.append(_text(bottom, left, "╰" + rule + "╯", len(rule) + 2, BORDER))
    return "".join(lines)


def _shell(title, subtitle, accent, controls, hint):
    # Clear each row in place so shorter labels never leave stale cells behind.
    output = [normal_rows(), "".join(f"\x1b[{row};1H{RESET}\x1b[2K" for row in range(1, 37))]
    output.extend([
        _text(2, 4, title, 119, accent + BOLD),
        _text(4, 4, subtitle, 119, MUTED),
        _panel(7, 30, SIDEBAR),
        _panel(7, 30, DETAIL),
        _panel(32, 36, (3, 124)),
        _text(34, 6, hint, 56, MUTED),
        _text(34, 65, controls, 57, accent),
    ])
    return output


def _sidebar_choice(row, label, selected, accent):
    style = accent + BOLD if selected else WHITE
    marker = "› " if selected else "  "
    return _text(row, 3, "│", 1, accent if selected else BORDER) + _text(row, 5, marker + label, 30, style)


def sidebar_target(event, first, count, step=2):
    """Map the terminal's zero-based mouse coordinates to sidebar entries."""
    row, col = event.get("y", -1) + 1, event.get("x", -1) + 1
    offset = row - first
    if SIDEBAR[0] < col < SIDEBAR[1] and 0 <= offset < count * step:
        return offset // step
    return None


def _mode_label(expedition):
    return "Expedition" if expedition else "Single battle"


def preparation_frame(player, enemies, difficulty, back_key, selected=0, expedition=False):
    chosen = enemies[selected]
    accent = GOLD if expedition else BLUE
    output = _shell(
        "Battle preparation", f"{_mode_label(expedition)}   ·   {difficulty} difficulty", accent,
        f"[↑/↓] Browse   [⏎] Start   [1–{len(enemies)}] Fight   [{settings_key_label(back_key)}/Esc] Back",
        "[E] Switch between a single battle and an expedition",
    )
    output += [
        _sidebar_choice(29, "← Back", False, accent),
        _sidebar_choice(MODE_ROW, f"[E] {_mode_label(expedition)}", True, accent),
        _text(11, 7, "Opponents", 27, MUTED + BOLD),
        _text(9, 41, f"Lv {chosen.level}   {chosen.name}", 79, accent + BOLD),
        _text(11, 41, f"Health  {_number(chosen.hp)}    Attack  {_number(chosen.attack)}    Defense  {_number(chosen.defense)}%", 79),
        _text(14, 41, "Your fighter", 79, MUTED + BOLD),
        _text(16, 41, f"Lv {player.level}   {player.name}", 79, WHITE + BOLD),
        _text(18, 41, f"Health  {_number(player.total_hp)}    Attack  {_number(player.total_dmg)}    Defense  {_number(player.total_def)}%", 79),
        _text(21, 41, "Victory rewards", 79, MUTED + BOLD),
        _text(23, 41, f"{_number(chosen.xp_reward)} XP    {_number(chosen.gold_reward)} gold    One reward choice", 79, GOLD),
    ]
    figure, ink, landmark, _ = sprite(chosen)
    output += [art_lines(figure, 22, 94, [f"\x1b[38;2;{ink}m"] * len(figure)),
               _text(28, 41, getattr(chosen, "condition", "Clear skies") + "    " + landmark, 79, MUTED)]
    if expedition:
        output += [
            _text(26, 41, "Fight through 3–5 encounters. Your remaining health carries forward.", 79),
            _text(27, 41, "XP is secured after each win. Cash out at camp to keep carried loot.", 79, MUTED),
        ]
    else:
        output.append(_text(26, 41, "Face one opponent and secure your rewards after victory.", 79, MUTED))
    for index, opponent in enumerate(enemies):
        output.append(_sidebar_choice(
            OPPONENT_ROW + index * 2, f"[{index + 1}] {opponent.name}", selected == index, accent,
        ))
    return "".join(output)


def _health(actor, maximum, display, accent):
    hp = max(0, actor.hp)
    value = f"{_number(hp)} / {_number(maximum)} HP"
    if display == "Number":
        return value
    fill = round(17 * min(1, hp / max(1, maximum)))
    bar = accent + "━" * fill + BORDER + "─" * (17 - fill)
    return bar if display == "Bar" else f"{bar}  {WHITE}{value}"


def command_target(event):
    x, y = event.get("x", -1), event.get("y", -1)
    if 4 <= x < 124 and 29 <= y < 33:
        return (y - 29) // 2 * 3 + (x - 4) // 40


def combat_frame(player, enemy, settings, attack_key, player_turn, history=(), expedition=None,
                 bindings=None, move="", phase=0, notice=""):
    keys = bindings or dict(attack=attack_key, skill="s", ult="w", empower="e", heal="h", forfeit="f")
    state = getattr(player, "warrior_state", warrior.WarriorState())
    output = [normal_rows(), "".join(f"\x1b[{row};1H\x1b[2K" for row in range(1,37)), _panel(6, 25, (3, 124)), _panel(29, 35, (3, 124))]
    for actor, maximum, col, accent, display in (
        (player, player.total_hp, 5, MINT, settings.player_health_display),
        (enemy, enemy.max_hp, 78, ROSE, settings.battle_health_display),
    ):
        output.extend((_text(2, col, f"Lv {actor.level}   {actor.name}", 45, accent+BOLD),
                       _text(3, col, _health(actor, maximum, display, accent), 45)))
    mode = f"Expedition  {expedition.stage+1}/{expedition.length}" if expedition else "Single battle"
    output.extend((_text(7, 6, mode + "   ·   " + getattr(enemy, "condition", "Clear skies"), 60, MUTED),
                   arena(player, enemy, move, phase)))
    slow = getattr(player, "potion_slow", 0)
    pav, eav = getattr(player, "av", 0), getattr(enemy, "av", 0)
    order = []
    for _ in range(3):
        hero, pav, eav = initiative(pav, eav, getattr(player,"speed",100), getattr(enemy,"speed",100), slow)
        order.append("You" if hero else enemy.name)
        if hero:
            slow = max(0, slow-1)
    output.append(_text(5, 5, ("Your turn" if player_turn else "Opponent’s turn") + "     Next   " + "  ›  ".join(order), 116, BLUE))
    if settings.battle_details == "Detailed":
        output.append(_text(8, 6, f"ATK {player.total_dmg}   DEF {player.total_def}%     Opponent ATK {enemy.attack}   DEF {enemy.defense}%", 116, MUTED))
    output.append(_text(25, 6, " Action log ", 12, BLUE))
    count = 1 if getattr(settings, "battle_short_action_log", False) else 2
    for i, (_, detail) in enumerate(history[-count:]):
        output.append(_text(26+i, 6, detail, 115))
    if notice:
        output.append(_text(11, 12 if move in ("enemy","heal") else 69, notice, 49, GOLD+BOLD))
    free = getattr(player,"duel_turn",1) >= getattr(player,"next_free_drink",1)
    labels = [warrior.NAMES["attack"], warrior.NAMES["skill"] + (f" · {state.cooldown} turns" if state.cooldown else ""),
              warrior.NAMES["ult"] + f" · {state.ultimate}/5", f"Empower · {state.resolve}/8" + (" armed" if state.armed else ""),
              f"Drink ×{getattr(player,'healing_potions',0)} · " + ("Free" if free else "Ends turn, −15% speed"), "Forfeit"]
    can_heal = getattr(player, "healing_potions", 0) > 0 and player.hp < player.total_hp
    if not can_heal:
        labels[4] = "Drink · " + ("Pouch empty" if not getattr(player, "healing_potions", 0) else "Health full")
    for i, ((action, binding), label) in enumerate(zip(keys.items(), labels)):
        enabled = player_turn and (action not in (*warrior.MOVES,"empower") or state.available(action))
        if action == "heal":
            enabled = enabled and can_heal
        output.append(_text(30+2*(i//3), 5+40*(i%3), f"[{settings_key_label(binding)}] {label}", 38, MINT if enabled else MUTED))
    status = "Brace ready   " if state.braced else ""
    if getattr(player,"potion_slow",0):
        status += f"Slowed · {player.potion_slow} turns"
    output.append(_text(34, 6, status, 100, BLUE))
    return "".join(output)


def decision_frame(title, lines, options, selected=0, shop=False, message=""):
    name, description = options[selected]
    hint = "Spend carried gold on a Healing Potion with [P]." if shop else "Choose one reward."
    output = _shell(title, "Expedition" if shop else "Battle rewards", GOLD,
                    "[↑/↓] Browse   [⏎/Space] Confirm   [1–{}] Choose".format(len(options)), hint)
    output.append(_text(9, 7, "Choices", 26, MUTED + BOLD))
    for index, (label, _) in enumerate(options):
        output.append(_sidebar_choice(DECISION_ROW + index * 2, f"[{index + 1}] {label}", selected == index, GOLD))
    if shop:
        output.append(_text(SHOP_ROW, 7, "[P] Camp shop", 26, GOLD))
    output.append(_text(9, 41, "Expedition status" if shop else "Victory rewards", 79, BLUE + BOLD))
    illustration = (("       ▴", "     ▄▓ ▴", "    ▐▓█▓▌", "   ▀▀╲╱▀▀") if shop else
                    ("   ▄━━━━━━▄", "  ▐▓▓▓▓▓▓▓▓▌", "  ┣━━━▣━━━━┫", "  ▀━━━━━━━━▀"))
    output.append(art_lines(illustration, 23, 12, [GOLD] * len(illustration)))
    wrapped = [part for line in lines for part in wrap(line, 79)]
    for row, line in enumerate(wrapped[:12], start=11):
        output.append(_text(row, 41, line, 79))
    if message:
        output.append(_text(23, 41, message, 79, GOLD))
    output.append(_text(25, 41, name, 79, GOLD + BOLD))
    for row, line in enumerate(wrap(description, 79)[:2], start=27):
        output.append(_text(row, 41, line, 79))
    return "".join(output)
