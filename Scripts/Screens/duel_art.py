"""Cell artwork for the expedition arenas. Each sprite rests on its last row."""
from Scripts.player_colors import portrait_colors

HERO = (
    "    ▄████▄", "   ██    ██", "   ██   •██", "    ▀████▀",
    "  ▄██ ██", " █▓▓█ ██▄▄██", " █▓▓█ ██", "  ▀▀ ▄██▄", "    ██  ██", "  ▄██    ██▄",
)
# Sprite, ink, distant landmark, contact effect
FOES = {
    "Goblin": ((" ▄▄     ▄▄", "  ▀█•█▓█▀", "   ▀██▀", "◀━━▄██▄", "   ▄▀ ▀▄"), "164;204;123", "╱╲   ╱╲  ╱╲", "╴╴◀━━"),
    "Orc": (("     ▄████▄", "    ██• ▓██", "    ▀▲██▲▀", "  ▄████████▄", " ██ ▓██▓  ██", "▄██  ███", "    ██ ██", "   ▄██ ██▄"), "193;183;112", "┌─┐  ╱╲  ┌─┐", "◜━━━━╯"),
    "Troll": (("      ▄▓██▓▄", "    ▄██• ▓██▄", "   ▄█████████▄", "  ████▓▓▓▓████", " ███ ▓███▓  ███", " ███  ███   ▀██", "▄██▀ ▄█ ██", "    ▄██ ██▄"), "151;185;152", "╭──╮  ╭────╮", "▁▂▅▂▁"),
    "Dragon": (("          ╱█", "     ▴   ╱▓█", "  ▄███▄ ╱▓▓█", "◀██•████▓▓█▀", "   ▀██████▄    ╱", "     ██████▄▄█▀", "    ▄█▀  ▀█▄"), "242;154;111", "▁╱╲___╱╲▁", "≋≋▓▒░"),
    "Dark Knight": (("     ▄▓▓▄", "    ██████", "    █━┉▓██", "    ▀█▓██▀", "   ▄██████▄", "◀━━██▓█▓▓██", "     ███▓█", "    ██  ██", "   ▄██  ██▄"), "179;174;221", "╓─╖   ╓──╖", "◀━━━━"),
    "Necromancer": ((" ◈     ▄▓▄", " │    ▓ • ▓", " │   ▄▓██▓▄", " ├━━▓▓█▓▓▓▓", " │   ▓█▓▒▓", " │  ▓▓▒▒▒▓▓", " │ ▄▓▓▒▒▒▓▓▄"), "201;151;223", "╥  ┼   ╥", "✧┄◈┄✧"),
    "Ancient Dragon": (("              ▄╱█", "     ▲   ▲   ╱▓▓█", "   ▄██████▄ ╱▓▓▓█", " ◀██•███████▓▓▓▓█", "   ▀▀▲▀██████▓▓█▀", "        ████████▄       ▄", "       ▄██▓▓██████▄▄▄██▀", "      ▄██▀▀▀▀████▀▀▀▀", "     ▄██     ▀██▄"), "226;178;128", "╱╲__╱▔╲___╱╲", "≋▓██▓≋"),
}
MOVES = {"attack": "━━━━▶", "skill": "╲━╲", "ult": "╱▅█▅╲", "riposte": "━━▷", "heal": "✚"}


LANDSCAPES = {
    "Goblin": ("    ╱╲        ╱╲", "   ╱  ╲  ╱╲  ╱  ╲", "  ╱____╲╱  ╲╱____╲", "     │    │    │"),
    "Orc": ("    ╱╲      ╱╲", "   ╱  ╲____╱  ╲", "   │ ░ ║  ║ ░ │", "  ─┘   ║  ║   └─"),
    "Troll": ("      ____", "   __╱    ╲___", "  ╱   ╭──╮    ╲", " ╱____│  │_____╲"),
    "Dragon": ("          ╱╲", "    ╱╲ __╱  ╲", " __╱  ╲  ╱╲  ╲__", "╱      ╲╱  ╲    ╲"),
    "Dark Knight": ("  ╥ ╥ ╥    ╥ ╥ ╥", "  ║─╨─║    ║─╨─║", "  ║ ░ ╠═╤══╣ ░ ║", " ─╨───╨ │  ╨───╨─"),
    "Necromancer": ("        ┼", "   ┼   ╭┴╮     ┼", "  ╭┴╮  │ │    ╭┴╮", " ─┴─┴──┴─┴────┴─┴─"),
    "Ancient Dragon": ("       ╱╲     ╱╲", "  ╱╲  ╱  ╲___╱  ╲", " ╱  ╲╱  ╱╲    ╱╲ ╲", "╱___╱__╱  ╲__╱  ╲_╲"),
}


def sprite(enemy):
    return FOES.get(enemy.name, FOES["Goblin"])


def art_lines(lines, bottom, column, colors):
    return "".join(f"\x1b[{bottom-len(lines)+1+i};{column}H{color}{line}\x1b[0m"
                   for i, (line, color) in enumerate(zip(lines, colors)))


def arena(player, enemy, move="", phase=0):
    foe, ink, landmark, effect = sprite(enemy)
    foe_color = f"\x1b[38;2;{ink}m"
    hero_colors = portrait_colors(player, len(HERO))
    stone = "\x1b[38;2;70;81;92m"
    output = [art_lines(LANDSCAPES.get(enemy.name, (landmark,)), 18, 54, [stone]*4),
              art_lines(("▔" * 112,), 24, 8, [stone])]
    step = (0, -3, 14, 33, 8, 0)[phase]
    ranged = enemy.name in ("Dragon", "Ancient Dragon", "Necromancer")
    incoming = move == "enemy"
    player_x = 33 + (step if move in ("attack", "skill", "ult", "riposte") else -2 if incoming and phase == 3 else 0)
    enemy_x = 79 - (step if incoming and not ranged else -2 if phase == 3 and not incoming else 0)
    lift = 2 if move == "ult" and phase in (1, 2) else 0
    hero = ("   ▄████▄", "▄▄██ ▀▀▀▀██▄▄━━▷") if move == "defeat" else HERO
    hero = list(hero)
    if phase and move in ("attack", "skill", "ult", "riposte", "heal"):
        if phase in (1, 2):
            hero[5] = " █▓▓█ ██╱▀▀" if move in ("ult","heal") else " █▓▓█▄██"
            hero[-1] = "  ▄██   ▀██"
        elif phase == 3:
            hero[5] = " █▓▓█ ▀██━━━"
            hero[-1] = "▄██       ██▄"
    if incoming and phase in (1, 2) and ranged:
        output.append(art_lines(("· ✧ ·",), 19, enemy_x-5, [foe_color]))
    if incoming and not ranged and phase == 1:
        foe = (" " + foe[0], *foe[1:-2], foe[-1])
    output += [art_lines(hero, 23-lift, player_x, hero_colors), art_lines(foe, 23, enemy_x, [foe_color]*len(foe))]
    if move == "heal":
        output.append(art_lines((" ▄", "▐✚▌"), 18-phase%2, player_x+12, [hero_colors[0]]*2))
    elif incoming and phase in (2, 3):
        x = (62 if phase == 2 else 43) if ranged else enemy_x-5
        output.append(art_lines((effect,), 20, x, [foe_color]))
    elif not incoming:
        if move == "defeat":
            return "".join(output)
        blade = MOVES.get(move, "━━━▷")
        if move == "ult" and phase in (1, 2):
            blade = "▛██▜"
        if move == "ult" and phase == 3:
            output.append(art_lines(("▁▂▃▂▁  ▁▂▃▂▁",), 23, enemy_x-9, [foe_color]))
        output.append(art_lines((blade,), 19-lift, player_x+11, ["\x1b[38;2;255;217;117m" if getattr(getattr(player,"warrior_state",None),"armed",False) else hero_colors[0]]))
    return "".join(output)
