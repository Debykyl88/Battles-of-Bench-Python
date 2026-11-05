from Scripts.functions import (
    PROJECT_ROOT, RGB, WEAPON_MAX_LEVEL, WEAPON_REFINEMENT_MAX,
    HEALING_POTION_HEAL_PERCENT, save_operation, xa, xb, xd, xe, xf,
)
from pathlib import Path
from Scripts.save_backups import backup_before_write
from Scripts.save_backups import backup_transaction
from copy import copy
from Scripts.console_input import key
import os
import random
import math
import re
import shutil
from Scripts.sort import ITEM_FILE_PATTERN, sort_inventory
import time
from Scripts.Screens.terminal_frame import render_ansi_title, terminal_frame


CATEGORY_TITLES = {
    "Weapons": "Weapons",
    "Bodywear": " Armor ",
    "Helmets": "Helmets",
    "Fragments": "Fragments",
}
ITEM_LABELS = {
    "Weapons": "weapon",
    "Bodywear": "armour",
    "Helmets": "helmet",
    "Fragments": "fragment",
}
ITEM_ICONS = {
    None: "❌", "": "❌", "None": "❌",
    "bracelet": "📿", "necklace": "🔗", "ring": "💍",
    "bow": "🏹", "sword": "⚔️", "knife": "🔪", "dagger": "🗡️",
    "helmet": "⛑️", "bodywear": "👗", "book": "📖", "wand": "🪄",
    "axe": "🪓", "hammer": "⚒️", "pistol": "🔫", "flower": "🌹",
}


INVENTORY_RARITY_STYLES = {
    "08": (xf, (255, 255, 255)),
    "02": (xa, (70, 198, 107)),
    "03": (xb, (122, 195, 230)),
    "0d": (xd, (214, 138, 230)),
    "0e": (xe, (240, 232, 158)),
}


ITEMS_TITLE_ART = (
    '\x1b[0;31m█\x1b[0;37m  \x1b[0;31m█\x1b[0;37m                       \x1b[0m',
    '\x1b[0;31m█\x1b[0;37m \x1b[0;90;41m▄\x1b[0;31m█\x1b[0;90;41m▄\x1b[0;37m \x1b[0;31m▄\x1b[0;90;41m▄▄▄\x1b[0;31m▄\x1b[0;37m \x1b[0;31m█▄\x1b[0;90;41m▄▄\x1b[0;31m▄▄\x1b[0;90;41m▄▄\x1b[0;31m▄\x1b[0;37m \x1b[0;31m▄\x1b[0;90;41m▄▄▄\x1b[0;37m \x1b[0m',
    '\x1b[0;37;41m▒\x1b[0;37m  \x1b[0;37;41m▒\x1b[0;37m  \x1b[0;37;41m▒\x1b[0;90;41m▄▄▄▄\x1b[0;37m \x1b[0;37;41m▒\x1b[0;90m▀\x1b[0;37m  \x1b[0;37;41m▒\x1b[0;90m▀\x1b[0;37m  \x1b[0;37;41m▒\x1b[0;37m \x1b[0;90m▀\x1b[0;90;41m▄▄▄\x1b[0;37m▄\x1b[0m',
    '\x1b[0;90;47m▄\x1b[0;37m  \x1b[0;90m▀\x1b[0;90;47m▄\x1b[0;37m \x1b[0;90m▀\x1b[0;90;47m▄▄▄▄\x1b[0;37m \x1b[0;90;47m▄\x1b[0;37m   \x1b[0;90;47m▄\x1b[0;37m   \x1b[0;90;47m▄\x1b[0;37m \x1b[0;90;47m▄▄▄▄\x1b[0;90m▀\x1b[0m',
)


GEAR_TITLE_ART = {
    "Weapons": (
        "\033[0;31m█\033[0;37m   \033[0;31m█\033[0;37m                                    \033[0m",
        "\033[0;31m█\033[0;37m   \033[0;31m█\033[0;37m \033[0;31m▄\033[0;90;41m▄▄▄\033[0;31m▄\033[0;37m  \033[0;31m▄\033[0;90;41m▄▄\033[0;31m▄\033[0;37m \033[0;31m▄\033[0;90;41m▄▄▄\033[0;31m▄\033[0;37m \033[0;31m▄\033[0;90;41m▄▄▄\033[0;31m▄\033[0;37m \033[0;31m█▄\033[0;90;41m▄▄\033[0;31m▄\033[0;37m \033[0;31m▄\033[0;90;41m▄▄▄\033[0;37m \033[0m",
        "\033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;90;41m▄▄▄▄\033[0;37m \033[0;37;41m▒\033[0;90m▀\033[0;37m \033[0;31m▄\033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;37m   \033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;37m   \033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;90m▀\033[0;37m  \033[0;37;41m▒\033[0;37m \033[0;90m▀\033[0;90;41m▄▄▄\033[0;37m▄\033[0m",
        "\033[0;90m▀\033[0;90;47m▄\033[0;90m▀\033[0;90;47m▄\033[0;90m▀\033[0;37m \033[0;90m▀\033[0;90;47m▄▄▄▄\033[0;37m \033[0;90m▀\033[0;90;47m▄▄\033[0;90m▀\033[0;90;47m▄\033[0;37m █\033[0;90;47m▄▄▄\033[0;90m▀\033[0;37m \033[0;90m▀\033[0;90;47m▄▄▄\033[0;90m▀\033[0;37m \033[0;90;47m▄\033[0;37m   \033[0;90;47m▄\033[0;37m \033[0;90;47m▄▄▄▄\033[0;90m▀\033[0m",
        "\033[0;37m                  \033[0;90;47m▄\033[0;37m                      \033[0m",
    ),
    "Bodywear": (
        "\033[0;31m▄\033[0;90;41m▄▄▄\033[0;31m▄\033[0;37m                            \033[0m",
        "\033[0;31m█▄▄▄█\033[0;37m \033[0;31m█▄\033[0;90;41m▄▄\033[0;31m▄\033[0;37m \033[0;31m█▄\033[0;90;41m▄▄\033[0;31m▄▄\033[0;90;41m▄▄\033[0;31m▄\033[0;37m \033[0;31m▄\033[0;90;41m▄▄▄\033[0;31m▄\033[0;37m \033[0;31m█▄\033[0;90;41m▄▄\033[0;31m▄\033[0m",
        "\033[0;37;41m▒\033[0;90m▀▀▀\033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;90m▀\033[0;37m  \033[0;90m▀\033[0;37m \033[0;37;41m▒\033[0;90m▀\033[0;37m  \033[0;37;41m▒\033[0;90m▀\033[0;37m  \033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;37m   \033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;90m▀\033[0;37m  \033[0;90m▀\033[0m",
        "\033[0;90;47m▄\033[0;37m   \033[0;90;47m▄\033[0;37m \033[0;90;47m▄\033[0;37m     \033[0;90;47m▄\033[0;37m   \033[0;90;47m▄\033[0;37m   \033[0;90;47m▄\033[0;37m \033[0;90m▀\033[0;90;47m▄▄▄\033[0;90m▀\033[0;37m \033[0;90;47m▄\033[0;37m    \033[0m",
    ),
    "Helmets": (
        "\033[0;31m█\033[0;37m   \033[0;31m█\033[0;37m       \033[0;31m█\033[0;37m                  \033[0;31m█\033[0;37m       \033[0m",
        "\033[0;31m█▄▄▄█\033[0;37m \033[0;31m▄\033[0;90;41m▄▄▄\033[0;31m▄\033[0;37m \033[0;31m█\033[0;37m \033[0;31m█▄\033[0;90;41m▄▄\033[0;31m▄▄\033[0;90;41m▄▄\033[0;31m▄\033[0;37m \033[0;31m▄\033[0;90;41m▄▄▄\033[0;31m▄\033[0;37m \033[0;90;41m▄\033[0;31m█\033[0;90;41m▄\033[0;37m \033[0;31m▄\033[0;90;41m▄▄▄\033[0;37m \033[0m",
        "\033[0;37;41m▒\033[0;90m▀▀▀\033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;90;41m▄▄▄▄\033[0;37m \033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;90m▀\033[0;37m  \033[0;37;41m▒\033[0;90m▀\033[0;37m  \033[0;37;41m▒\033[0;37m \033[0;37;41m▒\033[0;90;41m▄▄▄▄\033[0;37m  \033[0;37;41m▒\033[0;37m  \033[0;90m▀\033[0;90;41m▄▄▄\033[0;37m▄\033[0m",
        "\033[0;90;47m▄\033[0;37m   \033[0;90;47m▄\033[0;37m \033[0;90m▀\033[0;90;47m▄▄▄▄\033[0;37m \033[0;90;47m▄\033[0;37m \033[0;90;47m▄\033[0;37m   \033[0;90;47m▄\033[0;37m   \033[0;90;47m▄\033[0;37m \033[0;90m▀\033[0;90;47m▄▄▄▄\033[0;37m  \033[0;90m▀\033[0;90;47m▄\033[0;37m \033[0;90;47m▄▄▄▄\033[0;90m▀\033[0m",
    ),
}


def draw_gear_title(category):
    art = GEAR_TITLE_ART.get(category)
    if art is None:
        return False
    columns = shutil.get_terminal_size(fallback=(126, 36)).columns
    if category in ('Bodywear', 'Helmets'):
        accent = (82, 133, 183)
    else:
        accent = (240, 232, 158)
    title = render_ansi_title(art, 10, columns, accent)
    # leave space for the item panels.
    print(title + '\x1b[15;1H', end='', flush=True)
    return True


def inventory_item_count(category):
    count = 0
    for path in (PROJECT_ROOT / "Items" / category).glob("item*.txt"):
        if path.is_file() and ITEM_FILE_PATTERN.fullmatch(path.name):
            count += 1
    return count


@save_operation
def inventory():
    from Scripts.Screens.house import house
    from Scripts.functions import bind, cls, game, player, setting, sound, xlyellow

    player.color = getattr(player, "color", xa)
    if setting.sort_items_automatically:
        sorting = setting.inventory_sorting
    else:
        sorting = 'Off'
    id_maps = sort_inventory(
        PROJECT_ROOT / "Items", sorting, setting.inventory_sort_order,
        before_change=lambda path: backup_before_write(PROJECT_ROOT, path, "", setting.backup_count),
    )
    selections = dict(setting.inventory_last_selections)
    for category, id_map in id_maps.items():
        if category in selections:
            selections[category] = id_map.get(selections[category], selections[category])
    if selections != setting.inventory_last_selections:
        setting.inventory_last_selections = selections
    from Scripts.Screens.house import draw_house_buttons
    from Scripts.functions import rgb

    player.load()
    cls()
    draw_inventory_scene()
    buttons = [
        {"name": "Weapons", "text": "Choose the right weapon for your next battle.",
         "key": "1", "category": "Weapons", "icon": "🏹", "color": rgb(186, 243, 219)},
        {"name": "Armour", "text": "Check and equip your bodywear.",
         "key": "2", "category": "Bodywear", "icon": "🥋", "color": rgb(184, 172, 246)},
        {"name": "Helmets", "text": "Find something to protect your head.",
         "key": "3", "category": "Helmets", "icon": "🪖", "color": rgb(254, 163, 98)},
        {"name": "Fragments", "text": "Under construction.",
         "key": "4", "category": "Fragments", "icon": "🧩", "color": xlyellow},
        {"name": "Consumables", "text": "Under construction.",
         "key": "5", "category": "Consumables", "icon": "🧪", "color": rgb(192, 226, 248)},
    ]
    selected = 0
    redraw = True
    while True:
        if redraw:
            with terminal_frame():
                draw_house_buttons(buttons, selected)
            redraw = False

        pressed = key(mouse=getattr(setting, "mouse_controls", False), hover=True)
        if isinstance(pressed, dict):
            event = pressed.get("event")
            x = pressed.get("x", -1)
            y = pressed.get("y", -1)
            if event == "down" and pressed.get("button") == "left" and 2 <= x < 71 and 32 <= y < 35:
                pressed = bind.back
            elif event == "wheel" and 73 <= x < 124 and 7 <= y < 27:
                if pressed.get('delta', 0) > 0:
                    pressed = 'up'
                else:
                    pressed = 'down'
            elif event in ("move", "down") and 73 <= x < 124 and 7 <= y < 27:
                button = (y - 7) // 4
                if button != selected:
                    selected = button
                    redraw = True
                if event == "down" and pressed.get("button") == "left":
                    pressed = buttons[button]["key"]
                else:
                    continue
            else:
                continue
        if not isinstance(pressed, str):
            continue
        pressed = pressed.lower()
        if pressed in (bind.back, "esc", "left"):
            sound("map_switch3")
            game.goto = house
            return
        if pressed in ("up", "down"):
            selected = (selected + (-1 if pressed == "up" else 1)) % len(buttons)
            sound("map_switch1" if pressed == "up" else "map_switch2")
            redraw = True
            continue
        if pressed in ('enter', 'space', ' ', 'right'):
            chosen = selected
        else:
            chosen = None
        for number, button in enumerate(buttons):
            if pressed == button["key"]:
                chosen = number
                break
        if chosen is not None:
            if buttons[chosen]["category"] in ("Fragments", "Consumables"):
                sound("map_locked")
                continue
            sound("map_switch2")
            game.sel = buttons[chosen]["category"]
            game.goto = inventory_consumables if game.sel == "Consumables" else inventory_prep
            return


def inventory_consumables():
    from Scripts.functions import bind, game, player, setting

    player.load()
    frame = consumables_frame(
        max(0, int(getattr(player, "healing_potions", 0))),
        bind.back,
        bind.heal,
    )
    print("\x1b[?2026h" + frame + "\x1b[?2026l", end="", flush=True)
    while True:
        pressed = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(pressed, dict):
            if (pressed.get("event") == "down" and pressed.get("button") == "left"
                    and 3 <= pressed.get("x", -1) < 122 and pressed.get("y") == 33):
                pressed = bind.back
            else:
                continue
        if isinstance(pressed, str) and pressed.lower() in (bind.back.lower(), "esc", "left"):
            game.goto = inventory
            return


def consumables_frame(potion_count, back_key, heal_key):
    from Scripts.Screens.terminal_frame import compose_output, fit_text

    reset = "\x1b[0m"
    muted = "\x1b[38;2;135;143;156m"
    white = "\x1b[38;2;232;235;241m"
    mint = "\x1b[38;2;186;243;219m"
    blue = "\x1b[38;2;174;211;245m"
    gold = "\x1b[38;2;255;222;159m"
    output = ["".join(
        f"\x1b[{row};1H\x1b#5{reset}" + " " * 126
        for row in range(1, 37)
    )]
    output.append(f"\x1b[2;4H{muted}B A T T L E S   O F   B E N C H")
    output.append(f"\x1b[3;4H{mint}\x1b[1mINVENTORY  ·  CONSUMABLES{reset}")
    output.append(f"\x1b[5;4H{muted}Single-use items carried into battle.{reset}")

    col, width, row = 24, 79, 10
    inner = width - 2
    output.append(f"\x1b[{row};{col}H{blue}╭" + "─" * (width - 2) + "╮")
    title = f"{white}\x1b[1mHEALING POTION{reset}"
    output.append(f"\x1b[{row + 1};{col}H{blue}│{reset} "
                  + fit_text(title, inner - 2) + f" {blue}│")
    if potion_count:
        details = (
            f"{mint}🧪 Healing Potion{white}  ×{potion_count}",
            f"{gold}Restores {HEALING_POTION_HEAL_PERCENT}% of your maximum HP.",
            f"{muted}During battle, press [{heal_key.upper()}] to drink one.",
            f"{muted}It uses your turn and is spent only when it heals you.",
        )
    else:
        details = (
            f"{muted}No Healing Potions remain.",
            f"{gold}Each potion restores {HEALING_POTION_HEAL_PERCENT}% of your maximum HP.",
            f"{muted}The Heal key is [{heal_key.upper()}] during battle.",
            f"{muted}Potions are consumed when they restore health.",
        )
    for offset, text in enumerate(details, start=2):
        output.append(f"\x1b[{row + offset};{col}H{blue}│{reset} "
                      + fit_text(text, inner - 2) + f" {blue}│")
    output.append(f"\x1b[{row + len(details) + 2};{col}H{blue}╰" + "─" * (width - 2) + "╯")
    footer = f"[{back_key.upper()} / Esc] Back to inventory"
    output.append(f"\x1b[34;4H{muted}{fit_text(footer, 118)}{reset}")
    return compose_output("".join(output))


def draw_inventory_scene():
    from Scripts.functions import (
        bind, bold, format_number, player, reset, rgb, visible_len,
        x2, x3, x4, x5, x7, x8, x9, xa, xb, xc, xd, xe, xf, xlorange, xlred, xlyellow, xba, xb0,
    )


    # center the heading over the left inventory panel (columns 3–71).
    title = render_ansi_title(ITEMS_TITLE_ART, 3, 69, (214, 138, 230))
    title = re.sub(r"\x1b\[(\d+);(\d+)H",
                   lambda match: f"\x1b[{match[1]};{int(match[2]) + 2}H", title)
    print(title, end="", flush=True)

    # the wheelbarrow stands beside the player on the right.
    house_art = f"""[8;3H{x7}╭───────────────────────────────────────────────────────────────────╮{reset}
[9;3H{x7}│                                                                   │{reset}
[10;3H{x7}│                                                                   │{reset}
[11;3H{x7}│                                                                   │{reset}
[12;3H{x7}│                                                                   │{reset}
[13;3H{x7}│                                                                   │{reset}
[14;3H{x7}│                                                                   │{reset}
[15;3H{x7}│                                                                   │{reset}
[16;3H{x7}│                                                                   │{reset}
[17;3H{x7}│                                                                   │{reset}
[18;3H{x7}│                                                                   │{reset}
[19;3H{x7}│                                                                   │{reset}
[20;3H{x7}│                                                                   │{reset}
[21;3H{x7}│                                                                   │{reset}
[22;3H{x7}│                                                                   │{reset}
[23;3H{x7}│                                                                   │{reset}
[24;3H{x7}│                                                                   │{reset}
[25;3H{x7}│                                                                   │{reset}
[26;3H{x7}│                                                                   │{reset}
[27;3H{x7}├───────────────────────────────────────────────────────────────────┤{reset}
[17;8H[38;2;190;149;196m                                  _______{reset}
[18;8H[38;2;190;149;196m     ___________________________[38;2;190;149;196m.'.------`{reset}
[19;8H[38;2;190;149;196m    '---------------------------.'{reset}
[20;8H[38;2;190;149;196m      `.                      .'{reset}
[21;8H[38;2;190;149;196m    .-//`.                  .'{reset}
[22;8H[38;2;190;149;196m .' .//.'/`================'{reset}
[23;8H[38;2;120;127;136m=[=:====:=]=[38;2;162;184;197m           \\\\||{reset}
[24;8H[38;2;162;184;197m '. `--' .' [38;2;75;78;84mLGB[38;2;162;184;197m         \\_|{reset}
[25;8H[38;2;162;184;197m   `-  -'{reset}"""


    row, column = 1, 1
    ink = (220, 207, 184)
    output = []
    for part in re.findall(r"\x1b\[[0-9;]*[Hm]|[^\x1b]", house_art):
        if part.startswith(chr(27)):
            output.append(part)
            if part.endswith("H"):
                row, column = map(int, part[2:-1].split(";"))
            elif part.startswith(chr(27) + "[38;2;"):
                ink = tuple(map(int, part[7:-1].split(";")))
        elif part == "\n":
            output.append(part)
            row, column = row + 1, 1
        else:
            if 12 <= row <= 25 and 44 <= column <= 63 and part != " ":
                distance = math.hypot((column - 57) / 10, (row - 19) / 9)
                brightness = 1 - 0.65 * max(0, 1 - distance)
                output.append(rgb(*(round(value * brightness) for value in ink)) + part + rgb(*ink))
            else:
                output.append(part)
            column += 1
    print("".join(output), end="", flush=True)


    from Scripts.player_colors import color_values
    character_color = rgb(*color_values(player))

    figure = (
        "   ██████", " ██      ██", " ██ •  • ██", " ██      ██",
        "   ██████", "     ██", "     ██    ██", "     ██  ██",
        "  ███████", "██   ██", "     ██", "     ██",
        "   ██  ██", " ██      ██",
    )


    figure_width = max(len(line) for line in figure)
    for row, line in enumerate(figure, start=12):
        for column, character in enumerate(line.ljust(figure_width)[::-1], start=50):
            if character != " ":
                print(f"[{row};{column}H{character_color}{character}{reset}", end="")


    heading = random.choice(("Inventory categories:", "What are you looking for?", "Choose your gear:", "Time to check the bags:"))
    hint = "↑ arrows do the choosing, enter confirms! ↓"
    back_text = "Back to your house"
    back = "[" + bind.back.upper() + "] ← 🏠 " + back_text
    back_width = len(back) + 1

    counts = {}
    for category in ("Weapons", "Bodywear", "Helmets", "Fragments"):
        counts[category] = inventory_item_count(category)
    counts["Consumables"] = max(0, int(getattr(player, "healing_potions", 0)))
    total_items = sum(counts.values())
    if total_items == 0:
        item_note = "Your wheelbarrow is empty. Time for an adventure."
    elif total_items < 10:
        item_note = "A few good finds. Every collection starts somewhere."
    elif total_items < 25:
        item_note = "Enough gear to keep a few options open."
    elif total_items < 50:
        item_note = "The wheelbarrow is earning its keep."
    elif total_items < 100:
        item_note = "A well-stocked collection for the battles ahead."
    else:
        item_note = "A full wheelbarrow. There is always room for one more."

    mint = rgb(186, 243, 219)
    items_line = (f"{mint}✧ Total items{x8} · {xf}{bold}{total_items}{reset}"
                  f"   {xlyellow}◈ Gold{x8} · {xf}{bold}{format_number(player.money)}{reset}"
                  f"   {rgb(192, 226, 248)}✦ Magic dust{x8} · {xf}{bold}{format_number(player.dust)}{reset}")
    info = (items_line, "", f"{xf}\033[3m{item_note}\033[23m{reset}")

    gray = tuple(map(int, x7[7:-1].split(";")))
    red = tuple(map(int, xc[7:-1].split(";")))
    edges = {}
    for row in range(27, 36):
        amount = (row - 27) / 8
        edges[row] = rgb(*(round(a + (b - a) * amount) for a, b in zip(gray, red)))
    print(f"""[5;74H{xf}{bold}{heading}{reset}
[6;74H{x7}↑ [3m{hint[2:-2]}[23m ↓{reset}
[28;3H{edges[28]}│{' ' * 67}│{reset}""", end="")
    for row, line in enumerate(info, start=29):
        edge = edges[row]

        space = max(0, 67 - visible_len(line))
        left = space // 2
        right = space - left
        print(f"[{row};3H{edge}│{' ' * left}{line}{' ' * right}{edge}│{reset}", end="")
    print(f"""[32;3H{edges[32]}│{' ' * 67}│{reset}
[33;3H{edges[33]}├{'─' * 67}┤{reset}
[34;3H{edges[34]}│ {xlred}{bold}{back}{reset}{' ' * (65 - back_width)}{edges[34]} │{reset}
[35;3H{edges[35]}╰{'─' * 67}╯{reset}""", end="", flush=True)

    import textwrap
    welcome = random.choice((
        ("Welcome to your inventory!", "Your weapons, armour and fragments live here.",
         "Use the arrows and Enter, or an option's key."),
        ("Ready for the next battle?", "Choose a category to check your equipment.",
         "Pick an option with arrows and Enter, or its key."),
        ("Take a look through your gear.", "Equip, upgrade or sort the items you have.",
         "Arrows choose, Enter opens. Shortcuts work too."),
    ))
    title, summary, hint = welcome
    summary_lines = textwrap.wrap(summary, width=47)
    hint_lines = textwrap.wrap(hint, width=47)
    welcome_lines = [title, ""] + summary_lines
    if len(welcome_lines) + len(hint_lines) < 6:
        welcome_lines.append("")
    welcome_lines.extend(hint_lines)
    print(f"[28;74H{x7}╭{'─' * 49}╮{reset}", end="")
    for row in range(29, 35):
        index = row - 29
        if index < len(welcome_lines):
            text = welcome_lines[index]
        else:
            text = ''
        if index == 0:
            ink = xf + bold
        else:
            ink = rgb(193, 195, 201)
        print(f"[{row};74H{x7}│ {ink}{text:<47}{reset}{x7} │{reset}", end="")
    print(f"[35;74H{x7}╰{'─' * 49}╯{reset}", end="", flush=True)

def noitems():
    from Scripts.functions import (
        bind, bold, cls, cursor, game, player, reset, setting, unbold, x6, x7, x8, xe, xf, xlorange,
        xlyellow,
    )


    cls()
    cursor(False)
    print()

    category_title = CATEGORY_TITLES.get(game.sel, str(game.sel))


    if game.sel in ("Bodywear", "Helmets"):
        print("                                                      \033[38;5;4m██████████████        ")
        print("                                                      \033[38;5;4m██\033[38;5;6m██████████\033[38;5;4m██")
        print("                                                      \033[38;5;4m██\033[38;5;6m██████████\033[38;5;4m██")
        print("                                                      \033[38;5;4m ██\033[38;5;6m████████\033[38;5;4m██ ")
        print("                                                       \033[38;5;4m ██\033[38;5;6m██████\033[38;5;4m██  ")
        print("                                                         \033[38;5;4m ██\033[38;5;6m██\033[38;5;4m██    ")
        print("                                                            \033[38;5;4m██              ")
    elif game.sel == "Weapons":
        atksymbol1=f"{x6}██████{xlyellow}"
        atksymbol2=f"{x6}██{xlyellow}██{xe}██{xlyellow}██{x6}██{xlyellow}"
        atksymbol3=f"{x6}██{xlyellow}██████{xe}██{xlyellow}██{x6}██{xlyellow}"
        atksymbol4=f"{x6}██{xlyellow}{xe}██████████{xlyellow}{x6}██{xlyellow}"
        atksymbol5=f"{x6}██{xlyellow}██████{xe}██{xlyellow}██{x6}██{xlyellow}"
        atksymbol6=f"{x6}██{xlyellow}██{xe}██{xlyellow}██{x6}██{xlyellow}"
        atksymbol7=f"{x6}██████{xlyellow}"
        print(f"                                                          \033[38;2;2;74;48m{atksymbol1}")
        print(f"                                                        \033[38;2;2;74;48m{atksymbol2}")
        print(f"                                                      \033[38;2;2;74;48m{atksymbol3}")
        print(f"                                                      \033[38;2;2;74;48m{atksymbol4}")
        print(f"                                                      \033[38;2;2;74;48m{atksymbol5}")
        print(f"                                                        \033[38;2;2;74;48m{atksymbol6}")
        print(f"                                                          \033[38;2;2;74;48m{atksymbol7}")
    else:
        for _ in range(7):
            print()

    if not draw_gear_title(game.sel):
        print(f"\033#3{reset}                  {xlorange}╭───────────────────────{xlorange}╮")
        print(f"\033#4                  {xlorange}╭───────────────────────{xlorange}╮")
        print(f"\033#3                  {xlorange}│        {bold}{xlyellow}{category_title}        {xlorange}│")
        print(f"\033#4                  {xlorange}│        {bold}{xlyellow}{category_title}        {xlorange}│")
        print(f"\033#3                  {xlorange}╰───────────────────────{xlorange}╯")
        print(f"\033#4                  {xlorange}╰───────────────────────{xlorange}╯")

    print(f"{x8}",end="")
    print(f"{player.color}               {x8} ╭───────────────────────────────────────────┬─────────────────────────────────────────────────╮")
    print(f"{player.color}               {x8} │                                           │                                                 │")
    print(f"{player.color}      ██████   {x8} ├───────────────────────────────────────────┼─────────────────────────────────────────────────┤")
    print(f"{player.color}    ██      ██ {x8} │                                           │                                                 │")
    print(f"{player.color}    ██ •  • ██ {x8} │                                           │                                                 │")
    print(f"{player.color}    ██      ██ {x8} │                                           │                                                 │")
    print(f"{player.color}      ██████   {x8} │                                           │                                                 │")
    print(f"{player.color}        ██  ██ {x8} │                                           │                                                 │")
    print(f"{player.color}  ██    ██   ██{x8} │                                           │                                                 │")
    print(f"{player.color}    ██  ██  ██ {x8} │                                           │                                                 │")
    print(f"{player.color}      ██████   {x8} │                                           │                                                 │")
    print(f"{player.color}        ██     {x8} │                                           │                                                 │")
    print(f"{player.color}        ██     {x8} │                                           │                                                 │")
    print(f"{player.color}        ██     {x8} │                                           │                                                 │")
    print(f"{player.color}      ██  ██   {x8} │                                           │                                                 │")
    print(f"{player.color}    ██      ██ {x8} ├───────────────────────────────────────────┼─────────────────────────────────────────────────┤")
    print(f"{player.color}               {x8} │                                           │                                                 │")
    print(f"{player.color}               {x8} ╰───────────────────────────────────────────┴─────────────────────────────────────────────────╯\033[0m")

    print(f"{reset}\033[16;19H🔱 {bold}{xlorange}{category_title} {xlyellow}{unbold}→ {xlorange}{bold}Empty {x7}(items: {xf}{bold}0{x7}{unbold}){reset}")
    print(f"\033[23;26H{x8}{x7}— {xlyellow}No items in this category. {x7}—{reset}")
    print(f"\033[31;19H{xlorange}Go back → {xlyellow}{bold}{bind.back.upper()} {reset}{xlorange}or {xlyellow}{bold}ESC{reset}")

    while True:
        k = key(mouse=getattr(setting, "mouse_controls", False))
        if isinstance(k, dict):
            if (k.get("event") == "down" and k.get("button") == "left"
                    and 17 <= k.get("x", -1) < 61 and k.get("y") == 30):
                k = bind.back
            else:
                continue
        if not isinstance(k, str):
            continue
        if k.lower() == bind.back or k.lower() == "esc":
            game.goto = inventory
            return


def inv_type_icon(item_obj):
    type_raw = getattr(item_obj, "type_raw", None)
    return ITEM_ICONS.get(type_raw, type_raw)


def draw_confirmation_progress(filled, action):
    from Scripts.functions import d, reset, rgback, xb0, xba, xbc


    filled = max(0, min(43, int(filled)))
    d.hold_item = filled
    if action == "upgrade":
        filled_colour = xba
        empty_colour = rgback(17, 45, 69)
    else:
        filled_colour = xbc
        empty_colour = rgback(48, 18, 18)
    xpbar = (
        f"{filled_colour}{' ' * filled}"
        f"{empty_colour}{' ' * (43 - filled)}"
    )
    if getattr(d, "weapon_dialog_items", None) is not None:
        from Scripts.Screens.terminal_frame import fit_text
        with terminal_frame():
            print(f"\033[30;5H{fit_text(xpbar + reset, 63)}", end="")
        return
    print(f"\033[20;63H{xb0}  {xpbar}{xb0}  {reset}")
    print(f"\033[21;63H{xb0}  {xpbar}{xb0}  {reset}", end="", flush=True)


def hold_for_confirmation(action, duration=None, initial_confirm=False):
    from Scripts.functions import bind, d, setting

    if getattr(d, "inventory_action_mode", None) != action:
        return False
    if duration is None:
        duration = setting.confirmation_hold_duration
    duration = max(0.05, duration)

    double_tap = getattr(setting, "double_tap_confirmation", False)
    if initial_confirm:
        taps = 1
    else:
        taps = 0
    if initial_confirm:
        started = time.monotonic()
    else:
        started = None
    last_confirm = started
    repeating = False
    mouse_held = False
    last_filled = -1
    if double_tap and taps:
        last_filled = round(43 / 2)
        draw_confirmation_progress(last_filled, action)

    while True:
        if getattr(d, 'weapon_dialog_items', None) is not None:
            k = weapon_dialog_input(confirmation=True, timeout=0.05, mouse=getattr(setting, 'mouse_controls', False), hover=True)
        else:
            k = key(timeout=0.05, mouse=getattr(setting, 'mouse_controls', False), hover=True)
        now = time.monotonic()
        if isinstance(k, dict):
            event = k.get("event")
            x = k.get("x", -1)
            y = k.get("y", -1)
            over_confirm = 62 <= x < 111 and y in (19, 20, 23)
            if event == "down" and k.get("button") == "left" and y == 24 and 62 <= x < 111:
                k = "esc"
            elif event in ("down", "double") and k.get("button") == "left" and over_confirm:
                mouse_held = not double_tap
                k = "enter"
            elif event == "move" and mouse_held and over_confirm:
                k = "enter"
            elif event == "move" and not mouse_held:
                continue
            elif event == "up" and double_tap:
                continue
            else:
                mouse_held = False
                k = "released"
        elif k == "TIMEOUT" and mouse_held:
            k = "enter"

        if isinstance(k, str):
            lowered = k.lower()
        else:
            lowered = ''
        if lowered in ("esc", bind.back.lower()):
            draw_confirmation_progress(0, action)
            return False

        if double_tap:
            if lowered in ("enter", bind.confirm.lower()):
                taps += 1
                if taps >= 2:
                    filled = 43
                else:
                    filled = round(43 / 2)
                if filled != last_filled:
                    draw_confirmation_progress(filled, action)
                    last_filled = filled
                if taps >= 2:
                    return True
            elif k != "TIMEOUT":
                taps = 0
                if last_filled != 0:
                    draw_confirmation_progress(0, action)
                    last_filled = 0
            continue

        if lowered in ("enter", bind.confirm.lower()):
            if repeating:
                allowed_gap = 0.15
            else:
                allowed_gap = 0.7
            if last_confirm is None or now - last_confirm > allowed_gap:
                started = now
                repeating = False
            else:
                repeating = True
            last_confirm = now
            elapsed = now - started
            filled = round(43 * min(1.0, elapsed / duration))
            if filled != last_filled:
                draw_confirmation_progress(filled, action)
                last_filled = filled
            if elapsed >= duration:
                draw_confirmation_progress(43, action)
                return True
            continue

        if k == "TIMEOUT":
            if repeating:
                allowed_gap = 0.15
            else:
                allowed_gap = 0.7
            if last_confirm is None or now - last_confirm <= allowed_gap:
                continue
        started = None
        last_confirm = None
        repeating = False
        if last_filled != 0:
            draw_confirmation_progress(0, action)
            last_filled = 0


def draw_upgrade_menu(
    item_obj,
    category,
    levels,
    message="",
    draw_title=False,
):
    from Scripts.functions import d
    if getattr(d, "weapon_dialog_items", None) is not None:
        draw_weapon_action_menu(item_obj, "upgrade", levels, message)
        return

    from Scripts.Settings.screen import simple_text
    from Scripts.functions import (
        bind, blank, bold, clamp_item_level, format_fragment_stat, format_number,
        get_fragment_substats, get_item_max_level, item_stat_preview, item_upgrade_cost,
        normalize_fragment_stat, player, reset, rgback, x7, xa, xb0, xbb, xf, xlorange, xlred,
        xlyellow,
    )


    current_level = clamp_item_level(getattr(item_obj, "level", 0), category)
    max_level = get_item_max_level(category)
    target_level = min(max_level, current_level + levels)
    total_cost = item_upgrade_cost(item_obj, category, levels)
    current_stat = item_stat_preview(item_obj, category, current_level)
    target_stat = item_stat_preview(item_obj, category, target_level)
    if category == "Weapons":
        stat_name = "ATK"
    elif category == "Fragments":
        stat_name = normalize_fragment_stat(item_obj.main_stat)
    else:
        stat_name = "DEF"

    blank(18, 63, 29, 110)
    blank(31, 63, 31, 110)
    if draw_title:
        blank(16, 63, 16, 110)
        print(f"\033[16;63H{bold}↑ {xlyellow}Upgrade {item_obj.name}{reset}")

    filled = round((target_level * 43) / max_level)
    xpbar = f"{xbb}{' ' * filled}{rgback(17,45,69)}{' ' * (43 - filled)}"
    print(f"\033[19;63H{xb0}{' ' * 47}{reset}")
    print(f"\033[20;63H{xb0}  {xpbar}{xb0}  {reset}")
    print(f"\033[21;63H{xb0}  {xpbar}{xb0}  {reset}")
    print(f"\033[22;63H{xb0}{' ' * 47}{reset}")

    print(f"\033[24;63H{xf}{simple_text('Target level', 'New level')}: {x7}{current_level} {xf}→ {xlyellow}{bold}{target_level}/{max_level}{reset}")
    print(f"\033[25;63H{xf}Levels: {xlyellow}{bold}+{levels}{reset}{x7}  (+ increase / - decrease){reset}")
    if category == "Fragments":
        current_display = format_fragment_stat(stat_name, current_stat)
        target_display = format_fragment_stat(stat_name, target_stat)
        print(f"\033[27;63H{xf}Main stat: {x7}{current_display} {xf}→ {xa}{bold}{target_display}{reset}")
    else:
        print(f"\033[27;63H{xf}{stat_name}: {x7}{format_number(current_stat)} {xf}→ {xa}{bold}{format_number(target_stat)}{reset}")
    if category == 'Fragments':
        currency = player.dust
    else:
        currency = player.money
    if category == 'Fragments':
        currency_name = 'magic dust'
    else:
        currency_name = 'gold'
    if currency >= total_cost:
        cost_colour = xlyellow
    else:
        cost_colour = xlred
    print(f"\033[28;63H{xf}Cost: {cost_colour}{bold}{format_number(total_cost)} {currency_name}{reset}{x7}  (you have {format_number(currency)}){reset}")
    if category == "Fragments":
        existing_count = len(get_fragment_substats(item_obj))
        target_count = min(3, target_level // 5)
        new_substat_count = max(0, target_count - existing_count)
        if new_substat_count:
            if new_substat_count != 1:
                plural = 'substats'
            else:
                plural = 'substat'
            print(
                f"\033[29;63H{xf}{simple_text('After confirmation', 'New bonuses')}: "
                f"{xa}{bold}{new_substat_count} random {plural}{reset}"
            )
    if message:
        print(f"\033[31;63H{message}{reset}")
    else:
        print(f"\033[31;63H{xlorange}Confirm → {xlyellow}{bold}Enter/{bind.confirm.title()} {reset}{xlorange}| Back → {xlyellow}{bold}{bind.back.title()}/Esc{reset}")


def draw_refinement_menu(item_obj, message="", draw_title=False):
    from Scripts.functions import d
    if getattr(d, "weapon_dialog_items", None) is not None:
        draw_weapon_action_menu(item_obj, "refine", message=message)
        return

    from Scripts.Settings.screen import simple_text
    from Scripts.functions import (
        bind, blank, bold, compact_number, format_number, get_actual_atk, player, reset,
        rgback, weapon_refinement_preview, x7, xb0, xbd, xd, xf, xlorange, xlred, xlyellow,
    )


    preview = weapon_refinement_preview(item_obj)
    current_stage = preview["current_stage"]
    target_stage = preview["target_stage"]
    current_atk = get_actual_atk(item_obj)
    current_crit = compact_number(getattr(item_obj, "atkcrit", 0))
    target_crit = compact_number(preview["target_crit_damage"])


    blank(18, 63, 29, 110)
    blank(31, 63, 31, 110)
    if draw_title:
        blank(16, 63, 16, 110)
        print(f"\033[16;63H{bold}✦ {xd}Refine {item_obj.name}{reset}")

    filled = round((target_stage * 43) / WEAPON_REFINEMENT_MAX)
    refine_bar = (
        f"{xbd}{' ' * filled}"
        f"{rgback(54,18,49)}{' ' * (43 - filled)}"
    )
    print(f"\033[19;63H{xb0}{' ' * 47}{reset}")
    print(f"\033[20;63H{xb0}  {refine_bar}{xb0}  {reset}")
    print(f"\033[21;63H{xb0}  {refine_bar}{xb0}  {reset}")
    print(f"\033[22;63H{xb0}{' ' * 47}{reset}")

    print(
        f"\033[24;63H{xf}{simple_text('Refinement', 'Weapon boost')}: {x7}R{current_stage} {xf}→ "
        f"{xd}{bold}R{target_stage}/{WEAPON_REFINEMENT_MAX}{reset}"
    )
    print(
        f"\033[26;63H{xf}ATK: {x7}{current_atk} {xf}→ "
        f"{xd}{bold}{preview['target_actual_atk']}{reset}"
    )
    print(
        f"\033[27;63H{xf}Crit DMG: {x7}{current_crit}% {xf}→ "
        f"{xd}{bold}{target_crit}%{reset}"
    )
    if player.money >= preview['gold_cost']:
        gold_colour = xd
    else:
        gold_colour = xlred
    if player.dust >= preview['dust_cost']:
        dust_colour = xd
    else:
        dust_colour = xlred
    print(
        f"\033[28;63H{xf}Gold: {gold_colour}{bold}{preview['gold_cost']}"
        f"{reset}{x7}  (you have {format_number(player.money)}){reset}"
    )
    print(
        f"\033[29;63H{xf}Magic dust: {dust_colour}{bold}"
        f"{preview['dust_cost']}"
        f"{reset}{x7}  (you have {format_number(player.dust)}){reset}"
    )

    if message:
        print(f"\033[31;63H{message}{reset}")
    elif current_stage >= WEAPON_REFINEMENT_MAX:
        print(f"\033[31;63H{xd}{bold}Maximum refinement reached.{reset}")
    else:
        print(
            f"\033[31;63H{xd}Refine → {bold}Enter/{bind.confirm.title()} "
            f"{reset}{xlorange}| Back → {xlyellow}{bold}"
            f"{bind.back.title()}/Esc{reset}"
        )


def upgrade_selected_item():
    from Scripts.functions import d


    if getattr(d, "inventory_action_mode", "inventory") != "inventory":
        return False
    d.inventory_action_mode = "upgrade"
    try:
        from Scripts.functions import (
            apply_item_upgrade, apply_weapon_refinement, bind, clamp_item_level, d, game,
            get_item_max_level, item_upgrade_cost, load_item, max_affordable_upgrade_levels,
            max_item_level_for_player, player, refresh_player_core_stats,
            required_player_level_for_item, reset, save_item, setting, sound,
            weapon_refinement_preview, xa, xd, xlred, xlyellow,
        )


        item_obj = load_item(d.currsel, game.sel)
        max_level = get_item_max_level(game.sel)
        if not item_obj or max_level is None:
            return False

        levels = 1
        message = ""
        draw_title = True
        screen_mode = None


        while True:
            item_obj = load_item(d.currsel, game.sel)
            current_level = clamp_item_level(
                getattr(item_obj, "level", 0),
                game.sel,
            )

            if game.sel == "Weapons" and current_level >= WEAPON_MAX_LEVEL:
                if screen_mode != "refinement":
                    screen_mode = "refinement"
                    draw_title = True
                    message = ""

                draw_refinement_menu(
                    item_obj,
                    message,
                    draw_title=draw_title,
                )
                draw_title = False
                if getattr(d, 'weapon_dialog_items', None) is not None:
                    k = weapon_dialog_input(mouse=getattr(setting, 'mouse_controls', False))
                else:
                    k = key(mouse=getattr(setting, 'mouse_controls', False))
                if isinstance(k, dict):
                    if k.get("event") != "down" or k.get("button") != "left":
                        continue
                    if k.get("y") == 30 and 62 <= k.get("x", -1) < 83:
                        k = "enter"
                    elif k.get("y") == 30 and 83 <= k.get("x", -1) < 111:
                        k = "esc"
                    else:
                        continue
                if isinstance(k, str):
                    lowered = k.lower()
                else:
                    lowered = ''

                if lowered in ("esc", bind.back.lower()):
                    sound("map_left")
                    game.preserve_offset = True
                    displaynewsel()
                    return False
                if lowered not in ("enter", bind.confirm.lower()):
                    continue

                preview = weapon_refinement_preview(item_obj)
                if preview["current_stage"] >= WEAPON_REFINEMENT_MAX:
                    message = f"{xd}Maximum refinement reached.{reset}"
                    sound("error2")
                    continue
                missing_costs = []
                if player.dust < preview["dust_cost"]:
                    missing_costs.append(
                        f"{preview['dust_cost'] - player.dust} more magic dust"
                    )
                if missing_costs:
                    message = (
                        f"{xlred}🚫 You need {' and '.join(missing_costs)}.{reset}"
                    )
                    sound("payment_failed")
                    continue

                refined, _ = apply_weapon_refinement(item_obj)
                if not refined:
                    message = f"{xlred}🚫 This refinement is no longer available.{reset}"
                    sound("error2")
                    continue

                with backup_transaction(PROJECT_ROOT):
                    save_item(d.currsel, "Weapons")
                    player.save()
                item_obj = copy(item_obj)
                refresh_player_core_stats()
                sound(("loot_rare", "loot_epic", "loot_legendary")[preview["target_stage"] - 1])
                message = ""
                continue

            if screen_mode != "upgrade":
                screen_mode = "upgrade"
                draw_title = True
                message = ""

            usable_level = min(
                max_level,
                max_item_level_for_player(game.sel, player.level),
            )
            available_levels = max(0, usable_level - current_level)
            if game.sel == 'Fragments':
                currency = player.dust
            else:
                currency = player.money

            if available_levels <= 0:
                levels = 0
                if not message:
                    if current_level >= max_level:
                        message = (
                            f"{xlyellow}This item is already at its maximum level."
                            f"{reset}"
                        )
                    else:
                        next_level = min(max_level, current_level + 1)
                        required_level = required_player_level_for_item(
                            next_level,
                            game.sel,
                        )
                        message = (
                            f"{xlred}🚫 Reach player level {required_level} "
                            f"to upgrade this item again.{reset}"
                        )
            else:
                levels = max(1, min(levels, available_levels))
                if getattr(setting, "item_level_up_mode", "One at a time") == "All":
                    affordable_levels = max_affordable_upgrade_levels(
                        item_obj,
                        game.sel,
                        available_levels,
                        currency,
                    )
                    levels = max(1, affordable_levels)

            draw_upgrade_menu(
                item_obj,
                game.sel,
                levels,
                message,
                draw_title=draw_title,
            )
            draw_title = False
            if getattr(d, 'weapon_dialog_items', None) is not None:
                k = weapon_dialog_input(mouse=getattr(setting, 'mouse_controls', False))
            else:
                k = key(mouse=getattr(setting, 'mouse_controls', False))
            if isinstance(k, dict):
                event = k.get("event")
                x = k.get("x", -1)
                y = k.get("y", -1)
                if event == "wheel" and 62 <= x < 111 and 18 <= y < 29:
                    if k.get("delta", 0) == 0:
                        continue
                    if k.get('delta', 0) > 0:
                        k = '+'
                    else:
                        k = '-'
                elif event == "down" and k.get("button") == "left":
                    if y == 30 and 62 <= x < 83:
                        k = "enter"
                    elif y == 30 and 83 <= x < 111:
                        k = "esc"
                    else:
                        continue
                else:
                    continue
            if isinstance(k, str):
                lowered = k.lower()
            else:
                lowered = ''

            if lowered == "+":
                if levels < available_levels:
                    levels += 1
                    message = ""
                    sound("map_switch2")
                else:
                    sound("map_switch2_end")
            elif lowered == "-":
                if levels > 1:
                    levels -= 1
                    message = ""
                    sound("map_switch3")
                else:
                    sound("map_switch1_end")
            elif lowered in ("esc", bind.back.lower()):
                sound("map_left")
                game.preserve_offset = True
                displaynewsel()
                return False
            elif lowered in ("enter", bind.confirm.lower()):
                if available_levels <= 0 or levels <= 0:
                    sound("error2")
                    continue

                total_cost = item_upgrade_cost(item_obj, game.sel, levels)
                if game.sel == 'Fragments':
                    currency = player.dust
                else:
                    currency = player.money
                if game.sel == 'Fragments':
                    currency_name = 'magic dust'
                else:
                    currency_name = 'gold'
                if currency < total_cost:
                    message = f"{xlred}🚫 You need {total_cost - currency} more {currency_name}.{reset}"
                    sound("payment_failed")
                    continue

                target_level = min(max_level, current_level + levels)
                if target_level <= current_level:
                    sound("error2")
                    continue

                upgraded, _ = apply_item_upgrade(
                    item_obj,
                    game.sel,
                    levels,
                )
                if not upgraded:
                    message = f"{xlred}🚫 This upgrade is no longer available.{reset}"
                    sound("error2")
                    continue
                with backup_transaction(PROJECT_ROOT):
                    save_item(d.currsel, game.sel)
                    player.save()
                item_obj = copy(item_obj)
                refresh_player_core_stats()
                new_level = current_level + levels
                pitch = 0.5 + 0.75 * (new_level - 1) / max(1, max_level - 1)
                sound(f"smith {pitch:.4f}")
                message = ""
                levels = 1

    finally:

        d.inventory_action_mode = "inventory"


def draw_delete_menu(item_obj, category):
    from Scripts.functions import d
    if getattr(d, "weapon_dialog_items", None) is not None:
        draw_weapon_action_menu(item_obj, "delete")
        return

    from Scripts.functions import (
        bind, blank, bold, format_number, item_salvage_rewards, reset, rgb, setting, x0, x3,
        x7, xb, xc, xf, xlorange, xlred, xlyellow,
    )


    blank(16, 63, 16, 110)
    blank(18, 63, 29, 110)
    blank(31, 63, 31, 110)
    print(f"\033[16;63H{bold}🗑️ {xlred}Salvage {item_obj.name}?{reset}")
    print(f"\033[19;63H{x0}███████████████████████████████████████████████")
    draw_confirmation_progress(0, "delete")
    print(f"\033[22;63H{x0}███████████████████████████████████████████████{reset}")

    item_label = ITEM_LABELS.get(category, "item")
    if getattr(setting, "double_tap_confirmation", False):
        confirmation_prompt = f"Enter/{bind.confirm.upper()} twice, or click here twice"
    else:
        confirmation_prompt = f"Hold Enter/{bind.confirm.upper()}, or hold here"
    print(f"\033[24;63H{reset}{xc}→ {confirmation_prompt}{reset}")
    print(f"\033[25;63H{reset}{xb}→ [{bind.back.upper()} / Esc] Cancel · or click here{reset}")

    gold, dust = item_salvage_rewards(item_obj, category)
    print(f"\033[27;63H{reset}{xf}{rgb(255, 206, 124)}📦 Salvaging this {item_label} gives:{reset}")
    if category == "Fragments":
        print(f"\033[28;66H{reset}{x7}╰─ ✨ {xlyellow}{bold}{format_number(dust)} {reset}{xlyellow}magic dust")
    else:
        print(f"\033[28;66H{reset}{x7}├─ 🪙 {xlyellow}{bold}{format_number(gold)} {reset}{xlyellow}gold")
        print(f"\033[29;66H{reset}{x7}╰─ ✨ {xlyellow}{bold}{format_number(dust)} {reset}{xlyellow}magic dust")
    print(f"\033[31;63H{xlorange}⚠️ You will lose this {item_label} permanently!{reset}")


def delete_selected_item():
    from Scripts.functions import d
    from Scripts.save_backups import backup_transaction
    from Scripts.functions import PROJECT_ROOT


    if getattr(d, "inventory_action_mode", "inventory") != "inventory":
        return False
    d.inventory_action_mode = "delete"
    try:

        with backup_transaction(PROJECT_ROOT):
            from Scripts.functions import (
                blank, d, game, item_salvage_rewards, load_item, player, remove_inventory_item, reset,
                sound, xlred,
            )


            item_obj = load_item(d.currsel, game.sel)
            if not item_obj:
                return False
            if int(getattr(item_obj, "locked", 0)) == 1:
                blank(31, 63, 31, 110)
                print(f"\033[31;63H{xlred}🔒 Unlock this item before deleting it.{reset}")
                sound("error2")
                return False

            draw_delete_menu(item_obj, game.sel)
            sound("salvage_on_1")
            if not hold_for_confirmation("delete"):
                sound("salvage_undo")
                game.preserve_offset = True
                displaynewsel()
                return False

            gold, dust = item_salvage_rewards(item_obj, game.sel)
            if not remove_inventory_item(d.currsel, game.sel, d.length):
                sound("error2")
                game.preserve_offset = True
                displaynewsel()
                return False

            player.money += gold
            player.dust += dust
            player.save()
            d.length -= 1
            game.comparing.clear()
            game.is_comparing = False
            d.inventory_equip_blocked_until = time.monotonic() + 1.0
            sound(f"salvage{random.randint(1, 3)}")
            if dust > 0:
                sound("pickup_gem")

            if d.length <= 0:
                game.goto = noitems
                return True

            d.preserved_item_id = max(1, min(d.currsel, d.length))
            game.goto = reload_items
            return True

    finally:

        d.inventory_action_mode = "inventory"


WEAPONS_PER_PAGE = 9
WEAPON_CONTROL_HINT = "Enter Equip · U Upgrade · ⌫ Salvage · Space Compare · L Lock"


def weapon_card_line(item_obj, item_id, selected=False, offset=0, hovered=False, equipped=False):
    from Scripts.functions import bold, reset, rgb, shine, x7, xf
    from Scripts.Screens.terminal_frame import fit_text, cell_width

    ink, values = INVENTORY_RARITY_STYLES.get(item_obj.rarity, (xf, (255, 255, 255)))
    if equipped:
        marker = '✓'
    else:
        if selected:
            marker = '→'
        else:
            marker = '›'
    if selected:
        name = shine(text=item_obj.name, color=values, bold=True, offset=offset)
        label = f"{xf}{bold}[{item_id}] {marker} {inv_type_icon(item_obj)} {name}{reset}"
    else:
        ink = rgb(*(max(75, round(value * 0.48 + 65 * 0.52)) for value in values))
        if hovered:
            ink = rgb(*(round(value * 0.35 + 255 * 0.65) for value in values))
        label = f"{ink}[{item_id}] {marker} {inv_type_icon(item_obj)} {item_obj.name}{reset}"
    level = "↑" + str(item_obj.level)
    level_width = sum(cell_width(char) for char in level)
    return fit_text(label, 46 - level_width) + " " + (xf if selected else rgb(112, 115, 124)) + level + reset


def weapon_dialog_input(confirmation=False, **kwargs):
    pressed = key(**kwargs)
    if not isinstance(pressed, dict):
        return pressed
    x, y = pressed.get("x", -1), pressed.get("y", -1)
    if pressed.get("event") == "down" and pressed.get("button") == "left" and 2 <= x < 71 and y == 33:
        return "esc"
    event = dict(pressed)
    if y == 31 and 4 <= x < 34:
        event.update(x=63, y=23 if confirmation else 30)
    elif y == 31 and 37 <= x < 67:
        event.update(x=63 if confirmation else 90, y=24 if confirmation else 30)
    elif event.get("event") == "wheel" and 2 <= x < 71 and 25 <= y < 30:
        event.update(x=63, y=20)
    return event


def draw_weapon_action_menu(item_obj, action, levels=1, message=""):
    from Scripts.functions import (
        bind, bold, d, format_number, game, get_actual_atk, get_actual_defense, get_item_max_level, item_salvage_rewards,
        item_upgrade_cost, player, reset, setting, unbold, visible_len, weapon_refinement_preview, xba, xb0,
        x7, xa, xe, xf, xlorange, xlred, xlyellow,
    )
    from Scripts.Screens.terminal_frame import fit_text

    category = game.sel
    item_label = ITEM_LABELS.get(category, "item")
    if category == 'Weapons':
        stat_name = 'ATK'
    else:
        stat_name = 'DEF'
    if category == 'Weapons':
        stat_value = get_actual_atk
    else:
        stat_value = get_actual_defense
    items = d.weapon_dialog_items
    items[d.currsel] = copy(item_obj)
    lines = []
    if action in ("refine", "upgrade"):
        from Scripts.functions import rgback, rgb
        rarity = INVENTORY_RARITY_STYLES.get(item_obj.rarity, (xf, (255, 255, 255)))[1]
        if action == "refine":
            preview = weapon_refinement_preview(item_obj)
            current, target, maximum = preview['current_stage'], preview['target_stage'], WEAPON_REFINEMENT_MAX
            before, after = get_actual_atk(item_obj), preview['target_actual_atk']
            cost, currency = preview['dust_cost'], "dust"
            heading = f"✦ Refinement: R{current} → R{target}"
            extra = ""
            confirm_action = "Refine"
        else:
            maximum = get_item_max_level(category)
            current, target = item_obj.level, min(maximum, item_obj.level + levels)
            before, after = stat_value(item_obj), stat_value(item_obj, level=target)
            cost, currency = item_upgrade_cost(item_obj, category, levels), "gold"
            heading = f"⌬ Upgrade: level {current} → {target}"
            extra = ""
            confirm_action = "Upgrade"
        shown_after = after
        if action == 'refine':
            wallet = player.dust
        else:
            wallet = player.money
        filled = round(current * 48 / maximum)
        dark = tuple(round(channel * .15) for channel in rarity)
        bar = ""
        for index in range(48):
            if index < filled:
                mix = index / max(1, filled - 1)
                color = tuple(round(255 + (channel - 255) * mix) for channel in rarity)
            else:
                color = dark
            bar += rgback(*color) + " "
        bar += reset
        lines = [
            (26, f"{xf}{bold}{heading}{reset}"),
            (28, bar),
            (29, f"{xf}{stat_name}: {format_number(before)} → {xa}{bold}{format_number(shown_after)}{reset}   "
                 f"{xf}Cost: {rgb(122, 195, 230) if action == 'refine' else xe}{bold}{format_number(cost)}{reset}{x7}/{format_number(wallet)}{reset} {xf}{currency}{reset}"),
        ]
        if extra:
            lines.append((30, xf + extra + reset))
        if message:
            lines.append((30, xlyellow + message + reset))
    else:
        gold, dust = item_salvage_rewards(item_obj, category)
        if setting.double_tap_confirmation:
            gesture = 'Press twice'
        else:
            gesture = 'Hold'
        lines = [
            (26, f"{xlred}{bold}⌫ Salvage {item_label}?{reset}"),
            (28, f"{xf}Returns: {xlyellow}{bold}{format_number(gold)} gold  ·  {format_number(dust)} dust{reset}"),
            (29, f"{xlred}Permanently removes this {item_label}.{reset}"),
            (30, f"{x7}{gesture} Enter/{bind.confirm.upper()} to confirm.{reset}"),
        ]
        confirm_action = "Salvage"
    if action == "delete" and message:
        lines.append((30, f"{xlred}{message}{reset}"))
    confirm = f"{xlyellow}{bold}Enter/{bind.confirm.upper()}{unbold} {xlorange}{confirm_action}{reset}"
    cancel = f"{xlyellow}{bold}{bind.back.upper()}/Esc{unbold} {xlorange}Cancel{reset}"
    with terminal_frame():
        draw_weapons_menu(items, d.currsel)
        for row in range(25, 31):
            print(f"\033[{row};5H{reset}{' ' * 63}", end="")
        for row, line in lines:
            if action in ('upgrade', 'refine', 'delete'):
                padding = max(0, (63 - visible_len(line)) // 2)
            else:
                padding = 0
            print(f"\033[{row};5H{fit_text(' ' * padding + line, 63)}", end="")
        print(f"\033[32;5H{fit_text(' ' * max(0, 30 - visible_len(confirm) - 3) + confirm, 30)}{x7}{unbold} · {fit_text(' ' * max(0, 3) + cancel, 30)}", end="")


def draw_weapons_menu(items, selected, comparing=(), notice="", hovered=None, shine_offset=0):
    from Scripts.functions import (
        bind, bold, format_number, game, get_actual_atk, get_actual_defense, inv_active_path, inv_compare_value,
        player, read, required_player_level_for_item, reset, rgb, setting, unbold, italic, visible_len, x2, x3, x4,
        x5, x7, x8, x9, xa, xb, xc, xd, xe, xf,
        xlorange, xlred, xlyellow,
    )
    from Scripts.Screens.terminal_frame import fit_text
    from Scripts.encounters import TRAIT_DESCRIPTIONS
    import textwrap

    category = game.sel
    category_title = CATEGORY_TITLES.get(category, str(category)).strip()
    if category == 'Weapons':
        stat_value = get_actual_atk
    else:
        stat_value = get_actual_defense
    if category == 'Weapons':
        stat_name = 'ATK'
    else:
        stat_name = 'DEF'
    page = (selected - 1) // WEAPONS_PER_PAGE
    page_count = (len(items) + WEAPONS_PER_PAGE - 1) // WEAPONS_PER_PAGE
    item_obj = items[selected]
    item_ink, _ = INVENTORY_RARITY_STYLES.get(item_obj.rarity, (xf, (255, 255, 255)))
    equipped_id = str(read(inv_active_path(category), default="none")).strip()
    equipped = equipped_id == str(selected)
    required_level = required_player_level_for_item(item_obj.level, category)

    gray = tuple(map(int, x7[7:-1].split(";")))
    red = tuple(map(int, xc[7:-1].split(";")))
    new_edges = {}
    for listed_row in range(24, 36):
        new_edges[listed_row] = rgb(*(round(a + (b - a) * (listed_row - 24) / 11) for a, b in zip(gray, red)))
    edges = new_edges
    with terminal_frame():
        # house's frame and bottom fade, with more room for the illustration.
        for row in range(7, 36):
            edge = edges.get(row, x7)
            print(f"\033[{row};3H{edge}│{' ' * 67}│{reset}", end="")
        print(f"\033[7;3H{x7}╭{'─' * 67}╮{reset}", end="")
        print(f"\033[24;3H{edges[24]}├{'─' * 67}┤{reset}", end="")
        print(f"\033[33;3H{edges[33]}├{'─' * 67}┤{reset}", end="")
        print(f"\033[35;3H{edges[35]}╰{'─' * 67}╯{reset}", end="")

        # the supplied axe keeps its shape; its handle rests on the divider.
        axe = (
            "          A", "         /!\\", "        / ! \\",
            " /\\     )___(", "(  `.____(_)_________", '|           __..--""',
            "(       _.-|", " \\    ,' | |", "  \\  /   | |",
            "   \\(    | |", "    `    | |", "         | |",
        )
        steel = rgb(176, 207, 225)
        if category == "Weapons":
            for row, line in enumerate(axe, start=12):
                print(f"\033[{row};6H{xf}{line}{reset}", end="")
        else:
            if category == "Bodywear":
                art = ("   ___ ___", " /| |/|\\| |\\", "/_| ´ |.` |_\\",
                       "  |   |.  |", "  |   |.  |", "  |___|.__|")
                start_row = 16
            else:
                art = ('     ,~"""~.', '  ,-/       \\-.' , ".' '`._____.'` `.",
                       "`-._         _,-'", "    `--...--'")
                start_row = 16
                print(f"\033[14;5H{x7}hjw{reset}", end="")
            for row, line in enumerate(art, start=start_row):
                if category == 'Helmets':
                    art_column = 6
                else:
                    art_column = 8
                print(f"\033[{row};{art_column}H{steel}{line}{reset}", end="")

        figure = (
            "   ██████", " ██      ██", " ██ •  • ██", " ██      ██",
            "   ██████", "     ██", "     ██    ██", "     ██  ██",
            "  ███████", "██   ██", "     ██", "     ██",
            "   ██  ██", " ██      ██",
        )
        from Scripts.player_colors import color_values
        character_color = rgb(*color_values(player))
        if category == 'Bodywear':
            shift = 4
        else:
            if category == 'Helmets':
                shift = 2
            else:
                shift = 0
        for row, line in enumerate(figure, start=10):
            print(f"\033[{row};{27 - shift}H{character_color}{line}{reset}", end="")

        rarity = {"08": "common", "02": "rare", "03": "special", "0d": "legendary", "0e": "divine"}.get(item_obj.rarity, "common")
        type_name = str(getattr(item_obj, "type_raw", "weapon")).lower()
        crit = format_number(float(getattr(item_obj, "atkcrit", 0)))
        name = item_obj.name
        if visible_len(name) > 23 + shift:
            short_name = ""
            for char in name:
                if visible_len(short_name + char) > 20 + shift:
                    break
                short_name += char
            name = short_name.rstrip() + "..."
        print(f"\033[14;{43 - shift}H{fit_text(xf + bold + inv_type_icon(item_obj) + ' ' + name + reset, 26 + shift)}", end="")
        summary = [(15, f"{rgb(193, 195, 201)}({rarity} {type_name}){reset}")]
        stats_row = 17
        stats = [(stats_row, "⇲", stat_name, format_number(stat_value(item_obj))),
                 (stats_row + 1, "𐫰", "Crit damage", crit + "%"), (stats_row + 2, "⌬", "Level", str(item_obj.level))]
        if category != "Weapons":
            stats = [stats[0], (stats_row + 1, "⌬", "Level", str(item_obj.level))]
        new_counts = []
        for (listed___, listed_icon, listed_label, listed___) in stats:
            new_counts.append(max(1, 13 - visible_len(listed_icon + ' ' + listed_label)) + 2 + (1 if listed_label != 'Crit damage' and category == 'Weapons' else 0))
        counts = new_counts
        if 3 in counts:
            new_counts = []
            for listed_count in counts:
                new_counts.append(listed_count + 1)
            counts = new_counts
        for (row, icon, label, value), count in zip(stats, counts):
            dashes = "." * count
            summary.append((row, f"{xf}{icon} {rgb(255, 219, 187)}{label}{x8}{dashes}{xlyellow}{bold}{value}{reset}"))
        status_row = stats[-1][0] + 2
        statuses = []
        if equipped:
            statuses.append(f"✅ {rgb(170, 225, 184)}{bold}Equipped{reset}")
        if int(getattr(item_obj, "locked", 0)):
            statuses.append(f"🔒 {rgb(242, 169, 169)}{bold}Locked{reset}")
        summary.extend((status_row + index, text) for index, text in enumerate(statuses[:3]))
        for row, text in summary:
            print(f"\033[{row};{43 - shift}H{fit_text(text, 26 + shift)}", end="")

        ability = str(item_obj.ability or "None").strip()
        ability_text = TRAIT_DESCRIPTIONS.get(ability, ability)
        special_descriptions = {
            "Befriend a Shark in 30 Days": "A phantom shark attacks after you. Phantom beings cannot be killed.",
            "Krita User Manual": "Hits make the enemy dizzy permanently. Each stack slows it by 1% and increases damage taken by 1%.",
            "Wand of Galanb III.": "Three phantom pigeons aid you. Each inflicts two turns of bleeding every turn.",
        }
        ability_text = special_descriptions.get(item_obj.name, ability_text)
        ability_lines = textwrap.wrap("✦ Ability: " + ability_text, 63)
        if len(ability_lines) > 2:
            ability_lines = ability_lines[:2]
            ability_lines[-1] = ability_lines[-1][:60].rstrip() + "..."
        new_details = []
        for (listed_index, listed_line) in enumerate(ability_lines):
            new_details.append((26 + listed_index, xf + (listed_line.replace('Ability:', bold + 'Ability:' + unbold, 1) if listed_index == 0 else listed_line) + reset))
        details = new_details

        growth = format_number(float(getattr(item_obj, "level_power", 0)) * 100) + "%/level"
        advanced = [
            (("⇲ Base " + stat_name, format_number(getattr(item_obj, "atk" if category == "Weapons" else "defense", 0))), ("↗ Growth", growth)),
            (("⌬ Required Lv", str(required_level)), ("✦ Refinement", f"{getattr(item_obj, 'refine', 0)}/{WEAPON_REFINEMENT_MAX}")),
        ]
        if category != "Weapons":
            advanced[1] = (advanced[1][0], ("", ""))
        new_counts = []
        for listed_fields in advanced:
            for (listed_label, listed__) in listed_fields:
                if listed_label:
                    new_counts.append(max(1, 15 - visible_len(listed_label)) + 2)
        counts = new_counts
        if 3 in counts:
            extra = 1
        else:
            extra = 0
        for row, fields in zip((28, 29), advanced):
            columns = []
            for label, value in fields:
                if label:
                    dashes = '.' * (max(1, 15 - visible_len(label)) + 2 + extra)
                else:
                    dashes = ''
                columns.append(fit_text(f"{rgb(255, 219, 187)}{label}{x8}{dashes}{xlyellow}{bold}{value}{reset}", 30))
            details.append((row, "   ".join(columns)))
        details.append((30, f"{xlorange}{notice}{reset}"))
        control_parts = []
        for key_label, action in (("Enter", "Equip"), ("U", "Upgrade"), ("⌫", "Salvage"), ("Space", "Compare"), ("L", "Lock")):
            control_parts.append(f"{xlorange}{bold}{key_label}{unbold} {xf}{italic}{action}{reset}")
        controls = f"{x7}{unbold} · ".join(control_parts) + reset
        control_padding = ""
        details.append((32, control_padding + controls))

        if len(comparing) == 2:
            first, second = (items[item_id] for item_id in comparing)
            first_value = inv_compare_value(first, category)
            second_value = inv_compare_value(second, category)
            if category == 'Weapons':
                metric = setting.weapon_comparison_metric
            else:
                metric = 'Defense'
            width = 29
            if visible_len(first.name) <= width:
                first_name = first.name
            else:
                first_name = first.name[:width - 3] + '...'
            if visible_len(second.name) <= width:
                second_name = second.name
            else:
                second_name = second.name[:width - 3] + '...'
            title = f"{category_title} comparison · {metric}"
            left_value = format_number(first_value)
            right_value = format_number(second_value)
            if first_value == second_value:
                outcome = 'Equal values'
            else:
                if first_value > second_value:
                    outcome = '← Higher'
                else:
                    outcome = 'Higher →'
            details = [
                (26, " " * max(0, (63 - visible_len(title)) // 2) + f"{xlyellow}{bold}{title}{reset}"),
                (28, fit_text(f"{xf}{first_name}{reset}", width) + f"{x7}  │  {reset}" + fit_text(f"{xf}{second_name}{reset}", width)),
                (29, fit_text(f"{xlyellow}{bold}{left_value}{reset}", width) + f"{x7}  │  {reset}" + fit_text(f"{xlyellow}{bold}{right_value}{reset}", width)),
                (30, " " * max(0, (63 - visible_len(outcome)) // 2) + f"{xa}{bold}{outcome}{reset}"),
                (32, control_padding + controls),
            ]
        for row, text in details:
            edge = edges[row]
            print(f"\033[{row};3H{edge}│  {fit_text(text, 63)}{edge}  │{reset}", end="")
        print(f"\033[31;3H{edges[31]}├{'─' * 67}┤{reset}", end="")
        back = f"{xlred}{bold}[{bind.back.upper()}] ← 🏠 Back to inventory{reset}"
        print(f"\033[34;3H{edges[34]}│ {fit_text(back, 65)}{edges[34]} │{reset}", end="")

        print(f"\033[5;74H{fit_text(f'{xf}{bold}{category_title} → Page {page + 1}/{page_count} (items: {len(items)})', 51)}", end="")
        print(f"\033[6;74H{fit_text(f'{x7}↑ ↓ choose · Enter equips · ← → pages', 51)}", end="")
        for slot in range(WEAPONS_PER_PAGE):
            row = 8 + slot * 3
            item_id = page * WEAPONS_PER_PAGE + slot + 1
            if item_id not in items:
                for empty_row in range(row, row + 3):
                    print(f"\033[{empty_row};74H{reset}{' ' * 51}", end="")
                continue
            chosen = item_id == selected
            _, values = INVENTORY_RARITY_STYLES.get(items[item_id].rarity, (xf, (255, 255, 255)))
            if chosen:
                border = rgb(*(round(value * 0.25 + 255 * 0.75) for value in values))
            else:
                border = x7
            if item_id == hovered and not chosen:
                border = rgb(*(round(value * 0.55 + 190 * 0.45) for value in values))
            label = weapon_card_line(items[item_id], item_id, chosen, shine_offset, hovered=item_id == hovered, equipped=str(item_id) == equipped_id)
            print(f"\033[{row};74H{border}╭{'─' * 49}╮{reset}", end="")
            print(f"\033[{row + 1};74H{border}│ {label}{border} │{reset}", end="")
            print(f"\033[{row + 2};74H{border}╰{'─' * 49}╯{reset}", end="")
        print(f"\033[35;74H{reset}{' ' * 51}", end="")


def weapons_menu():
    from Scripts.functions import (
        animations_enabled, bind, cls, cursor, d, duplicate_inventory_item, game,
        inv_active_path, load_item, menu_navigation_key, player, read,
        refresh_player_core_stats, remove_inventory_item, save_item, setting, sound,
        required_player_level_for_item, update,
    )

    category = game.sel
    d.inventory_action_mode = "inventory"
    d.length = inventory_item_count(category)
    if not d.length:
        game.goto = noitems
        return
    new_items = {}
    for listed_item_id in range(1, d.length + 1):
        new_items[listed_item_id] = copy(load_item(listed_item_id, category))
    items = new_items
    remembered = 1
    if setting.remember_last_inventory_selection:
        remembered = setting.inventory_last_selections.get(category, 1)
    selected = getattr(d, "preserved_item_id", None) or remembered
    d.preserved_item_id = None
    selected = max(1, min(int(selected), d.length))
    comparing = []
    notice = ""
    hovered = None
    redraw = True
    cls()
    cursor(False)
    title = render_ansi_title(GEAR_TITLE_ART[category], 2, 69, (240, 232, 158) if category == "Weapons" else (82, 133, 183))
    title = re.sub(r"\x1b\[(\d+);(\d+)H", lambda match: f"\x1b[{match[1]};{int(match[2]) + 2}H", title)
    print(title, end="", flush=True)
    equipped_id = str(read(inv_active_path(category), default="none")).strip()
    shine_started = time.monotonic()
    last_shine_frame = 0
    while True:
        d.currsel = selected
        page = (selected - 1) // WEAPONS_PER_PAGE
        begin = page * WEAPONS_PER_PAGE + 1
        end = min(d.length, begin + WEAPONS_PER_PAGE - 1)
        now = time.monotonic()
        shine_offset = (now - shine_started) * 0.36
        if redraw:
            draw_weapons_menu(items, selected, comparing, notice, hovered, shine_offset)
            redraw = False
            last_shine_frame = now
        animate = animations_enabled() and getattr(setting, "text_shine", True)
        if animate and now - last_shine_frame >= 1 / 30:
            label = weapon_card_line(items[selected], selected, True, shine_offset, equipped=str(selected) == equipped_id)
            row = 9 + (selected - begin) * 3
            with terminal_frame():
                print(f"\033[{row};76H{label}", end="")
            last_shine_frame = now
        if animate:
            timeout = max(0, 1 / 30 - (time.monotonic() - last_shine_frame))
        else:
            timeout = None
        pressed = key(timeout=timeout, mouse=getattr(setting, "mouse_controls", False), hover=True)
        if pressed in (None, "TIMEOUT"):
            continue
        if isinstance(pressed, dict):
            event = pressed.get("event")
            x, y = pressed.get("x", -1), pressed.get("y", -1)
            if event == "move":
                if 73 <= x < 124 and 7 <= y < 34:
                    target_hover = begin + (y - 7) // 3
                else:
                    target_hover = None
                if target_hover is not None and target_hover > end:
                    target_hover = None
                if target_hover != hovered:
                    hovered = target_hover
                    redraw = True
                continue
            if event == "wheel" and 73 <= x < 124 and 7 <= y < 34:
                if pressed.get('delta', 0) > 0:
                    direction = -1
                else:
                    direction = 1
                target = max(1, min(d.length, selected + direction))
                pressed = None
            elif event in ("down", "double") and pressed.get("button") == "left" and 73 <= x < 124 and 7 <= y < 34:
                target = begin + (y - 7) // 3
                if target > end:
                    continue
                if event == 'double':
                    pressed = 'enter'
                else:
                    pressed = None
            elif event == "down" and pressed.get("button") == "left" and 2 <= x < 71 and y == 33:
                target = selected
                pressed = bind.back
            elif event == "down" and pressed.get("button") == "left" and y == 31:
                target = selected
                action = None
                for label, shortcut in (("Enter Equip", "enter"), ("U Upgrade", "u"), ("⌫ Salvage", "backspace"), ("Space Compare", "space"), ("L Lock", "l")):
                    start = 4 + WEAPON_CONTROL_HINT.index(label)
                    if start <= x < start + len(label):
                        action = shortcut
                        break
                if action is None:
                    continue
                pressed = action
            else:
                continue
            if target != selected:
                selected = target
                if len(comparing) == 2:
                    comparing.clear()
                notice = ""
                redraw = True
            if pressed is None:
                continue
        if not isinstance(pressed, str):
            continue
        pressed = menu_navigation_key(pressed.lower())
        target = selected
        if pressed == "up":
            target = max(begin, selected - 1)
        elif pressed == "down":
            target = min(end, selected + 1)
        elif pressed == "left":
            target = max(1, begin - WEAPONS_PER_PAGE)
        elif pressed == "right" and end < d.length:
            target = end + 1
        elif pressed in "1234567890" and len(pressed) == 1:
            if pressed == '0':
                slot = 10
            else:
                slot = int(pressed)
            if slot <= WEAPONS_PER_PAGE and begin + slot - 1 <= end:
                target = begin + slot - 1
        elif pressed in (bind.back.lower(), "esc"):
            if setting.remember_last_inventory_selection:
                selections = dict(setting.inventory_last_selections)
                selections[category] = selected
                setting.inventory_last_selections = selections
            game.goto = inventory
            return
        elif pressed == "enter":
            if time.monotonic() < getattr(d, "inventory_equip_blocked_until", 0):
                continue
            item_obj = items[selected]
            required = required_player_level_for_item(item_obj.level, category)
            if required > player.level:
                notice = ""
                sound("error2")
            else:
                path = inv_active_path(category, item_obj)
                equipped = str(read(path, default="none")).strip() == str(selected)
                update(path, "none" if equipped else selected)
                refresh_player_core_stats()
                if equipped:
                    equipped_id = 'none'
                else:
                    equipped_id = str(selected)
                notice = ""
                if not equipped:
                    sound("equip_1")
            redraw = True
        elif pressed == "l":
            item_obj = load_item(selected, category)
            item_obj.locked = 0 if int(getattr(item_obj, "locked", 0)) else 1
            save_item(selected, category)
            items[selected] = copy(item_obj)
            sound("lock 1")
            redraw = True
        elif pressed == "space":
            if len(comparing) == 2:
                comparing.clear()
            if selected in comparing:
                comparing.remove(selected)
            else:
                comparing.append(selected)
            notice = f"Comparison: {len(comparing)}/2 {CATEGORY_TITLES.get(category, str(category)).strip().lower()} selected."
            sound("pop_2")
            redraw = True
        elif pressed in ("u", "backspace"):
            if pressed == "backspace" and int(getattr(items[selected], "locked", 0)):
                notice = "Unlock this item before salvaging it."
                sound("error2")
                redraw = True
                continue
            d.weapon_dialog_items = items
            game.comparing = []
            game.is_comparing = False
            try:
                if pressed == "u":
                    upgrade_selected_item()
                else:
                    delete_selected_item()
            finally:
                d.weapon_dialog_items = None
            d.preserved_item_id = max(1, min(d.currsel, d.length))
            game.goto = inventory_prep
            return
        elif setting.debug_shortcuts and pressed in ("ctrl/d", "ctrl/x"):
            if pressed == 'ctrl/d':
                changed = duplicate_inventory_item(selected, category, d.length)
            else:
                changed = remove_inventory_item(selected, category, d.length)
            if changed:
                d.preserved_item_id = selected
                game.goto = inventory_prep
                return
        elif setting.debug_shortcuts and pressed == "e":
            from Scripts.Tools.modify import open_text_file
            open_text_file(str(PROJECT_ROOT / "Items" / category / f"item{selected}.txt"))
        if target != selected:
            selected = target
            hovered = None
            if len(comparing) == 2:
                comparing.clear()
            notice = ""
            redraw = True


def inventory_prep():
    from Scripts.functions import (
        bold, cls, cursor, d, game, player, reset, setting, unbold, visible_len, x6, x7, x8,
        xe, xf, xlorange, xlyellow,
    )


    if game.sel in ("Weapons", "Bodywear", "Helmets") and not getattr(d, "weapon_legacy_action", False):
        game.goto = weapons_menu
        return

    d.massdelete = 0
    d.current = 0
    d.hold_item = 0
    d.inventory_action_mode = "inventory"
    d.length = inventory_item_count(game.sel)

    if d.length == 0:
        game.goto = noitems
        return

    cls()
    cursor(False)
    print()

    category_title = CATEGORY_TITLES.get(game.sel, str(game.sel))


    if game.sel in ("Bodywear", "Helmets"):
        print("                                                      \033[38;5;4m██████████████        ")
        print("                                                      \033[38;5;4m██\033[38;5;6m██████████\033[38;5;4m██")
        print("                                                      \033[38;5;4m██\033[38;5;6m██████████\033[38;5;4m██")
        print("                                                      \033[38;5;4m ██\033[38;5;6m████████\033[38;5;4m██ ")
        print("                                                       \033[38;5;4m ██\033[38;5;6m██████\033[38;5;4m██  ")
        print("                                                         \033[38;5;4m ██\033[38;5;6m██\033[38;5;4m██    ")
        print("                                                            \033[38;5;4m██              ")
    elif game.sel == "Weapons":
        atksymbol1=f"{x6}██████{xlyellow}"
        atksymbol2=f"{x6}██{xlyellow}██{xe}██{xlyellow}██{x6}██{xlyellow}"
        atksymbol3=f"{x6}██{xlyellow}██████{xe}██{xlyellow}██{x6}██{xlyellow}"
        atksymbol4=f"{x6}██{xlyellow}{xe}██████████{xlyellow}{x6}██{xlyellow}"
        atksymbol5=f"{x6}██{xlyellow}██████{xe}██{xlyellow}██{x6}██{xlyellow}"
        atksymbol6=f"{x6}██{xlyellow}██{xe}██{xlyellow}██{x6}██{xlyellow}"
        atksymbol7=f"{x6}██████{xlyellow}"
        print(f"                                                          \033[38;2;2;74;48m{atksymbol1}")
        print(f"                                                        \033[38;2;2;74;48m{atksymbol2}")
        print(f"                                                      \033[38;2;2;74;48m{atksymbol3}")
        print(f"                                                      \033[38;2;2;74;48m{atksymbol4}")
        print(f"                                                      \033[38;2;2;74;48m{atksymbol5}")
        print(f"                                                        \033[38;2;2;74;48m{atksymbol6}")
        print(f"                                                          \033[38;2;2;74;48m{atksymbol7}")
    elif game.sel == "Fragments":
        fragment_colour = RGB + "186;243;219m"
        print(f"                                                            {fragment_colour}╭──╮")
        print(f"                                                          {fragment_colour}╭─╯  ╰─╮")
        print(f"                                                        {fragment_colour}╭─╯  🧩  ╰─╮")
        print(f"                                                        {fragment_colour}│          │")
        print(f"                                                        {fragment_colour}╰─╮      ╭─╯")
        print(f"                                                          {fragment_colour}╰─╮  ╭─╯")
        print(f"                                                            {fragment_colour}╰──╯")


    if not draw_gear_title(game.sel):
        title_inner_width = 23
        title_padding = max(0, title_inner_width - visible_len(category_title))
        title_left = " " * (title_padding // 2)
        title_right = " " * (title_padding - len(title_left))
        print(f"\033#3{reset}                  {xlorange}╭───────────────────────{xlorange}╮")
        print(f"\033#4                  {xlorange}╭───────────────────────{xlorange}╮")
        print(f"\033#3                  {xlorange}│{title_left}{bold}{xlyellow}{category_title}{title_right}{xlorange}│")
        print(f"\033#4                  {xlorange}│{title_left}{bold}{xlyellow}{category_title}{title_right}{xlorange}│")
        print(f"\033#3                  {xlorange}╰───────────────────────{xlorange}╯")
        print(f"\033#4                  {xlorange}╰───────────────────────{xlorange}╯")

    d.moving_progress = 0
    remembered = 1
    if getattr(setting, "remember_last_inventory_selection", False):
        remembered = getattr(setting, "inventory_last_selections", {}).get(
            game.sel,
            1,
        )
    d.currsel = max(1, min(int(remembered), d.length))
    d.page = (d.currsel - 1) // 10
    d.begin = d.page * 10 + 1
    d.end = d.begin + 9
    d.current = d.begin - 1


    print(f"{x8}",end="")
    print(f"{player.color}               {x8} ╭───────────────────────────────────────────┬─────────────────────────────────────────────────╮")
    print(f"{player.color}               {x8} │                                           │                                                 │")
    print(f"{player.color}      ██████   {x8} ├───────────────────────────────────────────┼─────────────────────────────────────────────────┤")
    print(f"{player.color}    ██      ██ {x8} │                                           │                                                 │")
    print(f"{player.color}    ██ •  • ██ {x8} │                                           │                                                 │")
    print(f"{player.color}    ██      ██ {x8} │                                           │                                                 │")
    print(f"{player.color}      ██████   {x8} │                                           │                                                 │")
    print(f"{player.color}        ██  ██ {x8} │                                           │                                                 │")
    print(f"{player.color}  ██    ██   ██{x8} │                                           │                                                 │")
    print(f"{player.color}    ██  ██  ██ {x8} │                                           │                                                 │")
    print(f"{player.color}      ██████   {x8} │                                           │                                                 │")
    print(f"{player.color}        ██     {x8} │                                           │                                                 │")
    print(f"{player.color}        ██     {x8} │                                           │                                                 │")
    print(f"{player.color}        ██     {x8} │                                           │                                                 │")
    print(f"{player.color}      ██  ██   {x8} │                                           │                                                 │")
    print(f"{player.color}    ██      ██ {x8} ├───────────────────────────────────────────┼─────────────────────────────────────────────────┤")
    print(f"{player.color}               {x8} │                                           │                                                 │")
    print(f"{player.color}               {x8} ╰───────────────────────────────────────────┴─────────────────────────────────────────────────╯\033[0m")


    print(f"{reset}\033[16;19H🔱 {bold}{xlorange}{category_title} {xlyellow}{unbold}→ {xlorange}{bold}Page {bold}{d.page + 1} {unbold}{x7}(items: {xf}{bold}{d.length}{x7}{unbold}){reset}")
    print(f"\033[31;19H{xlorange}Move {xlyellow}{bold}{setting.menu_up.upper()}/{setting.menu_down.upper()} {setting.menu_left.upper()}/{setting.menu_right.upper()} {reset}{xlorange}| Upgrade {xlyellow}{bold}U {reset}{xlorange}| Salvage {xlyellow}{bold}⌫{reset}")

    game.preserve_offset = False


    game.comparing = []

    game.is_comparing = False

    item_pager()


def get_specials(name):


    from Scripts.functions import (
        blank, bold, d, draw_box_border, draw_box_text, rainbow, reset, shine, x7, xc, xf,
        xlbrown, xlorange, xlred, xlyellow,
    )


    d.ability_line1 = None
    d.ability_line2 = None
    d.notice = None
    d.notice_text = None
    blank(1,80,8,126)
    from Scripts.encounters import TRAIT_DESCRIPTIONS
    import textwrap
    for trait, description in TRAIT_DESCRIPTIONS.items():
        if name.startswith(trait + " "):
            lines = textwrap.wrap(description, 43)
            d.ability_line1 = lines[0]
            d.ability_line2 = lines[1] if len(lines) > 1 else None
            break
    if name == "Befriend a Shark in 30 Days":
        d.ability_line1 = f"A cute shark will attack after you do!"
        d.ability_line2 = f"He's considered a {rainbow(text='phantom', bold=True, offset=d.offset)} during a battle."
        d.notice = "Phantom"
        d.notice_text = f"Phantom beings can't be killed. They appear {shine(text='invisible', bold=True, offset=d.offset+0.2)} to all enemies."
    elif name == "Krita User Manual":
        d.ability_line1 = f"Hitting an enemy makes it panic about"
        d.ability_line2 = f"color theory → it gets {xlbrown}dizzy{reset} permanently."
        d.notice = "Dizzy"
        d.notice_text = f"Every stack makes the target move 1% slower and take 1% more damage from attacks."
    elif name == "Wand of Galanb III.":
        d.ability_line1 = f"3 pigeons will aid you in battle! Each one"
        d.ability_line2 = f"inflicts 2 turns of {xc}{bold}bleeding{reset} every turn."
        d.notice = "Bleeding"
        d.notice_text = f"Every stack chops away {xlred}{bold}0-1% {x7}(randomized) {reset}of the enemy's remaining HP every turn."


    if d.ability_line1:
        print(f"\033[27;64H› {xf}{d.ability_line1}")
    if d.ability_line2:
        print(f"\033[28;64H  {xf}{d.ability_line2}")
    if d.notice:
        draw_box_border(2,90,8,126,text=f"{d.notice}",text_color=xlyellow,border_color=xlorange,bold=True,align="right")
    if d.notice_text:
        draw_box_text(text=d.notice_text,y1=4,x1=93,y2=6,x2=123)


def inventory_waitkey():

    from Scripts.Tools.modify import open_text_file
    from Scripts.functions import (
        animations_enabled, bind, blank, bold, d, duplicate_inventory_item, format_number,
        game, inv_active_path, inv_category_supports_comparison, inv_compare_value,
        inv_item_number_marker, load_item, menu_navigation_key, player, read,
        refresh_player_core_stats, remove_inventory_item, required_player_level_for_item,
        reset, save_item, setting, shine, sound, unbold, update, x7, x8, xa, xf, xlorange,
        xlred, xlyellow,
    )


    if not game.preserve_offset:
        d.offset = 0
    else:
        game.preserve_offset = False
    animate_inventory_effects = animations_enabled()
    last_shine = 0

    while True:
        now = time.monotonic()
        if now - last_shine >= 1 / 30:
            last_shine = now
            item = load_item(d.currsel, game.sel)
            ityped = inv_type_icon(item)
            number_marker = inv_item_number_marker(game.sel, d.currsel, item)
            itemcolour, itemcolour_rgb = INVENTORY_RARITY_STYLES.get(
                getattr(item, "rarity", None),
                (xf, (255, 255, 255)),
            )
            if animate_inventory_effects:
                d.offset += 0.012
            print(f"\033[{d.currselrow};20H{bold}{itemcolour}{d.currsel} {unbold}{number_marker} {ityped} {shine(text=item.name,bold=True,offset=d.offset,color=itemcolour_rgb)}",end="",flush=True)
        if animate_inventory_effects:
            timeout = max(0, 1 / 30 - (time.monotonic() - last_shine))
        else:
            timeout = None
        k = key(timeout=timeout, mouse=getattr(setting, "mouse_controls", False), hover=True)
        if isinstance(k, dict):
            event = k.get("event")
            x = k.get("x", -1)
            y = k.get("y", -1)
            if event == "wheel" and 16 <= x < 111 and 17 <= y < 30:
                delta = k.get("delta", 0)
                if delta == 0:
                    continue
                if delta < 0 and d.currsel == d.end and d.currsel < d.length:
                    change_inventory_page(1)
                elif delta > 0 and d.currsel == d.begin and d.page > 0:
                    change_inventory_page(-1)
                    unselect_current()
                    d.currsel = min(d.length, d.end)
                    d.currselrow = 19 + d.currsel - d.begin
                    displaynewsel()
                else:
                    move_item_selection(-1 if delta > 0 else 1)
                continue
            if event not in ("down", "double") or k.get("button") != "left":
                continue
            if 19 <= x < 60 and 18 <= y < 28:
                target = d.begin + y - 18
                if target > min(d.length, d.end):
                    continue
                if target != d.currsel:
                    unselect_current()
                    d.currsel = target
                    d.currselrow = 19 + target - d.begin
                    displaynewsel()
                if event == "double":
                    k = "enter"
                else:
                    continue
            elif y == 30:
                hint = (f"Move {setting.menu_up.upper()}/{setting.menu_down.upper()} "
                        f"{setting.menu_left.upper()}/{setting.menu_right.upper()} "
                        "| Upgrade U | Salvage ⌫")
                upgrade_start = 18 + hint.index("Upgrade")
                salvage_start = 18 + hint.index("Salvage")
                if upgrade_start <= x < upgrade_start + len("Upgrade U"):
                    k = "u"
                elif salvage_start <= x < salvage_start + len("Salvage ⌫"):
                    k = "backspace"
                else:
                    continue
            else:
                continue
        if not isinstance(k, str):
            continue
        k = menu_navigation_key(k)
        if k == "up":
            move_item_selection(-1)
        elif k == "down":
            move_item_selection(1)
        elif k == "left":
            change_inventory_page(-1)
        elif k == "right":
            change_inventory_page(1)
        elif k in (bind.back, "esc"):
            if getattr(setting, "remember_last_inventory_selection", False):
                selections = dict(
                    getattr(setting, "inventory_last_selections", {})
                )
                selections[game.sel] = d.currsel
                setting.inventory_last_selections = selections
            game.goto = inventory
            return
        elif k in ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0"]:

            target = (d.page * 10) + int(k)
            if target <= d.length and target >= d.begin:
                unselect_current()
                d.currsel = target
                d.currselrow = 19 + (d.currsel - d.begin)
                displaynewsel()

            if k == "0":
                target = (d.page * 10) + 10
                if target <= d.length and target >= d.begin:
                    unselect_current()
                    d.currsel = target
                    d.currselrow = 19 + (d.currsel - d.begin)
                    displaynewsel()

        elif setting.debug_shortcuts and k.lower() == "e":
            item_path = f"Items/{game.sel}/item{d.currsel}.txt"
            sound("positive7")
            if os.path.exists(item_path):
                open_text_file(item_path)

        elif k.lower() == "enter":
            if time.monotonic() < getattr(d, "inventory_equip_blocked_until", 0):
                continue
            item = load_item(d.currsel, game.sel)
            equipped_path = inv_active_path(game.sel, item)
            if not equipped_path:
                continue
            req_level = required_player_level_for_item(item.level, game.sel)
            if req_level <= player.level:
                current_equipped = str(read(equipped_path, default="none")).strip()
                if current_equipped == str(d.currsel):
                    update(equipped_path, "none")
                else:
                    sound(f"equip_{random.choice(['1','2','3'])}")
                    update(equipped_path, d.currsel)
                refresh_player_core_stats()

                game.preserve_offset = True
                displaynewsel()
            else:
                blank(31,62, 31,62+48)
                item_label = ITEM_LABELS.get(game.sel, "item")
                print(f"\033[31;63H🚫 {xlred}This {item_label} requires level {bold}{req_level}{reset}{xlorange} (+{req_level-player.level} more){reset}{xlred}!")
                sound("error2")

        elif k.lower() == "l":
            item = load_item(d.currsel, game.sel)
            if getattr(item, "locked", None) is None:
                continue
            if int(getattr(item, "locked", 0)) == 1:
                item.locked = 0
                sound("lock 1")
            else:
                item.locked = 1
                sound("lock 1")

            save_item(item_id=d.currsel, category=game.sel)
            game.preserve_offset = True
            displaynewsel()
        elif k.lower() == "u":
            if upgrade_selected_item():
                return

        elif setting.debug_shortcuts and k == "ctrl/d":
            if not duplicate_inventory_item(d.currsel, game.sel, d.length):
                sound("error2")
                continue
            d.length += 1
            sound("pop_2")
            game.preserve_offset = True
            game.goto = reload_items
            d.preserved_item_id = d.currsel
            return


        elif setting.debug_shortcuts and k == "ctrl/x":
            if remove_inventory_item(d.currsel, game.sel, d.length):
                d.length -= 1
                sound("pop_1")
                if d.length <= 0:
                    game.goto = noitems
                else:
                    game.goto = reload_items
                    d.preserved_item_id = max(1, min(d.currsel, d.length))
                return
            sound("error2")


        elif k == "backspace":
            if delete_selected_item():
                return


        elif k == "space" and inv_category_supports_comparison(game.sel):


            if len(game.comparing) >= 2:
                game.comparing.clear()
                game.is_comparing = False

            if d.currsel not in game.comparing:
                game.comparing.append(d.currsel)
                blank(31,63, 31,110)
                print(f"\033[31;63H{reset}{xa}✅ Item {bold}added{unbold} to comparison! {x7}({len(game.comparing)}/2){reset}")
                sound("pop_2")


            else:
                game.comparing.remove(d.currsel)
                blank(31,63, 31,110)
                print(f"\033[31;63H{reset}{xlred}❌ Item {bold}removed{unbold} from comparison! {x7}({len(game.comparing)}/2){reset}")
                sound("pop_1")


            if len(game.comparing) == 2:
                game.is_comparing = True
                sound("pop_3")

                game.preserve_offset = True

                try:
                    del item1
                    del item2
                    del item1_value
                    del item2_value
                    del comparison_winner
                    del stat_diff_percentage
                except NameError:
                    pass

                item1 = copy(load_item(game.comparing[0], game.sel))
                item1_value = inv_compare_value(item1, game.sel)
                item2 = copy(load_item(game.comparing[1], game.sel))
                item2_value = inv_compare_value(item2, game.sel)
                if game.sel == 'Weapons':
                    stat_label = 'DMG'
                else:
                    stat_label = 'DEF'


                if item2_value > item1_value:
                    comparison_winner = 2
                elif item2_value < item1_value:
                    comparison_winner = 1
                else:
                    comparison_winner = 0

                if comparison_winner == 2:
                    if item1_value:
                        stat_diff_percentage = round((item2_value - item1_value) / item1_value * 100)
                    else:
                        stat_diff_percentage = 0
                elif comparison_winner == 1:
                    if item2_value:
                        stat_diff_percentage = round((item1_value - item2_value) / item2_value * 100)
                    else:
                        stat_diff_percentage = 0
                else:
                    stat_diff_percentage = 0
                blank(16,63, 16,110)
                blank(18,63, 29,110)
                blank(31,63, 31,110)
                item_label_title = ITEM_LABELS.get(game.sel, "item").title()
                print(f"\033[16;63H{bold}⚖ {xlyellow}{bold} {item_label_title} comparison complete!{reset}")


                item1_tag = ""
                item2_tag = ""
                if comparison_winner == 1:
                    item1_color = xlyellow
                    item2_color = xlorange
                    item1_tag = f"{xf}← {bold}Winner{reset}"
                    winner_name = item1.name
                elif comparison_winner == 2:
                    item1_color = xlorange
                    item2_color = xlyellow
                    item2_tag = f"{xf}← {bold}Winner{reset}"
                    winner_name = item2.name
                else:
                    item1_color = xlorange
                    item2_color = xlorange
                    item1_tag = f"{xf}← {bold}Tie{reset}"
                    item2_tag = f"{xf}← {bold}Tie{reset}"
                item1 = copy(load_item(game.comparing[0], game.sel))
                item1_icon = inv_type_icon(item1)
                print(f"\033[19;63H{reset}{item1_icon} {x7}↑{item1.level} {item1_color}{bold}{item1.name}{unbold} {item1_tag}{reset}")

                item2 = copy(load_item(game.comparing[1], game.sel))
                item2_icon = inv_type_icon(item2)
                print(f"\033[21;63H{reset}{item2_icon} {x7}↑{item2.level} {item2_color}{bold}{item2.name}{unbold} {item2_tag}{reset}")
                print(f"\033[23;61H{reset}{x8}├─────────────────────────────────────────────────┤{reset}")
                item_label = ITEM_LABELS.get(game.sel, "item")
                if game.sel == 'Weapons':
                    stat_caption = setting.weapon_comparison_metric.lower()
                else:
                    stat_caption = 'defense'
                if not comparison_winner == 0:
                    print(f"\033[25;63H{reset}{xlorange}⇝ {xf}Using {item_label} {bold}{xlorange}#{comparison_winner}{reset} will give you {bold}{xlorange}{format_number(stat_diff_percentage)}% more {stat_label}{reset}")
                    print(f"\033[26;63H{reset}{xf}  compared to the other selected {item_label} ({bold}#{3 - comparison_winner}{unbold}).{reset}")
                    if comparison_winner == 1:
                        print(f"\033[28;63H{reset}{xlorange}• {xlyellow}{bold}{round(item1_value)} {reset}vs {bold}{xlorange}{round(item2_value)} {reset}{stat_caption}{reset}")
                    if comparison_winner == 2:
                        print(f"\033[28;63H{reset}{xlorange}• {xlorange}{bold}{round(item1_value)} {reset}vs {bold}{xlyellow}{round(item2_value)} {reset}{stat_caption}{reset}")
                else:
                    print(f"\033[25;63H{reset}{xlorange}⇝ {xf}Both items have the {bold}{xlorange}exact same{reset} {stat_label}!{reset}")
                    print(f"\033[26;63H{reset}{xf}  Check other stats to determine your choice.{reset}")
                    print(f"\033[28;63H{reset}{xlorange}• {bold}{round(item1_value)} {reset}{stat_caption} for both items{reset}")

                print(f"\033[31;63H{reset}{xf}📜 Navigate any way to exit comparison.{reset}")


def unselect_current():
    from Scripts.functions import (
        d, game, inv_item_number_marker, load_item, player, required_player_level_for_item,
        rgb, x7, xlred,
    )


    item = load_item(d.currsel, game.sel)
    if not item:
        return
    ityped = inv_type_icon(item)
    number_marker = inv_item_number_marker(game.sel, d.currsel, item)

    req_level = required_player_level_for_item(item.level, game.sel)
    if req_level <= int(player.level):
        colour = x7
    else:
        colour = xlred
    print(f"\033[{d.currselrow};20H\033[38;5;8m{d.currsel} {number_marker} {ityped} \033[0m{rgb(110, 113, 122)}{item.name} \033[{d.currselrow};56H{colour}↑{item.level}")


def move_item_selection(direction):
    from Scripts.functions import d

    unselect_current()
    d.currsel += direction
    if direction > 0:
        if d.currsel > d.length:
            d.currsel = d.length
        elif d.currsel > d.current:
            d.currsel = d.current
        else:
            d.currselrow += 1
    else:
        if d.currsel < d.begin:
            d.currsel = (d.page * 10) + 1
        elif d.currsel == 0:
            d.currsel = 1
        else:
            d.currselrow -= 1
    displaynewsel()


def reload_items():
    from Scripts.functions import d


    if d.moving_progress not in (1, 2):
        if getattr(d, 'preserved_item_id', None) is not None:
            d.currsel = d.preserved_item_id
            d.page = (d.currsel - 1) // 10
            d.begin = (d.page * 10) + 1
            d.end = d.begin + 9
            d.preserved_item_id = None
        else:
            d.currsel = (d.page * 10) + 1
    d.current = d.begin - 1

    if d.moving_progress not in (1, 2):
        for r in range(19, 29):
            print(f"\033[{r};20H                                        ")
    item_pager()


def change_inventory_page(direction):
    from Scripts.functions import d


    if direction > 0:
        if d.length <= 10 + (d.page * 10):
            return
    elif d.page < 1:
        return

    d.page += direction
    d.begin += 10 * direction
    d.end += 10 * direction
    d.currsel = (d.page * 10) + 1
    d.current = d.begin - 1
    reload_items()


def item_pager():
    from Scripts.functions import (
        bold, d, game, inv_item_number_marker, load_item, player,
        required_player_level_for_item, reset, rgb, unbold, x7, x8, xf, xlred,
    )

    d.rowdisplay = 18
    d.currselrow = 19 + (d.currsel - d.begin)
    while d.current < min(d.length, d.end):
        d.current += 1
        d.rowdisplay += 1
        item = load_item(d.current, game.sel)
        if not item:
            break

        icon = inv_type_icon(item)
        marker = inv_item_number_marker(game.sel, d.current, item)
        required_level = required_player_level_for_item(item.level, game.sel)
        if required_level <= int(player.level):
            colour = x7
        else:
            colour = xlred
        print(f"\033[{d.rowdisplay};20H{x8}{' ' * 40}{xf}", end="")
        print(f"\033[{d.rowdisplay};20H\033[38;5;8m{bold}{d.current} {unbold}{rgb(110, 113, 122)}{marker} {icon} {rgb(110, 113, 122)}{item.name} {reset}\033[{d.rowdisplay};56H{colour}↑{item.level}")

    displaynewsel()
    game.goto = inventory_waitkey


def displaynewsel():

    from Scripts.functions import (
        blank, bold, d, format_fragment_stat, format_number, fragment_stat_icon, game,
        get_actual_atk, get_actual_defense, get_fragment_main_stat_value,
        get_fragment_substats, get_item_max_level, inv_active_path, inv_item_number_marker,
        item_level_display, load_item, move, player, read, required_player_level_for_item,
        reset, rgback, scale_fragment_stat, shine, unbold, underline, x7, x8, xa, xb, xb0,
        xbb, xd, xf, xlorange, xlred, xlyellow,
    )


    if getattr(d, "weapon_dialog_items", None) is not None and game.sel in ("Weapons", "Bodywear", "Helmets"):
        items = d.weapon_dialog_items
        items[d.currsel] = copy(load_item(d.currsel, game.sel))
        draw_weapons_menu(items, d.currsel)
        return

    print(f"\033[23;61H{reset}{x8}│                                                 │{reset}")

    if game.is_comparing:
        game.is_comparing = False
        game.comparing.clear()
    category_title = CATEGORY_TITLES.get(game.sel, str(game.sel))
    print(f"{reset}\033[16;19H🔱 {bold}{xlorange}{category_title} {xlyellow}{unbold}→ {xlorange}{bold}Page {bold}{d.page + 1} {unbold}{x7}(items: {xf}{bold}{d.length}{x7}{unbold}){reset}")

    d.currselrow = 8 + d.currsel - ((d.page - 1) * 10)

    for r in range(18, 30):
        if r != 30:
            print(f"\033[{r};62H                                                ")
    print(f"\033[31;62H                                                ")

    item = load_item(d.currsel, game.sel)
    if not item:
        return

    ityped = inv_type_icon(item)
    type_raw = getattr(item, "type_raw", None)
    if not type_raw or type_raw == 'None':
        type_label = 'None'
    else:
        type_label = str(type_raw).title()
    number_marker = inv_item_number_marker(game.sel, d.currsel, item)


    indicator = "↑"
    req_level = required_player_level_for_item(item.level, game.sel)
    if req_level <= int(player.level):
        colour = x7
    else:
        colour = xlred
    itemcolour, itemcolour_rgb = INVENTORY_RARITY_STYLES.get(
        getattr(item, "rarity", None),
        (xf, (255, 255, 255)),
    )
    req_level = required_player_level_for_item(item.level, game.sel)
    if req_level <= int(player.level):
        colour = x7
    else:
        colour = xlred
    if not game.preserve_offset:
        d.offset = 0
    else:
        game.preserve_offset = False
    print(f"\033[{d.currselrow};20H{bold}{itemcolour}{d.currsel} {unbold}{number_marker} {ityped} {shine(text=item.name, color=itemcolour_rgb,bold=True,offset=d.offset)} {reset}\033[{d.currselrow};56H{colour}{indicator}{item.level}")


    blank(16,63, 16,110)
    blank(18,63, 29,110)


    xpbar = ""
    max_lvl = get_item_max_level(game.sel) or 1
    filled = round((item.level*43)/max_lvl)
    empty = 43-filled

    for i in range(filled):
        xpbar += f"{xbb} "
    for i in range(empty):
        xpbar += f"{rgback(17,45,69)} "

    print(f"[19;63H{xb0}{' ' * 47}{reset}")
    print(f"[20;63H{xb0}  {xpbar}{xb0}  {reset}")
    print(f"[21;63H{xb0}  {xpbar}{xb0}  {reset}")
    print(f"[22;63H{xb0}{' ' * 47}{reset}")
    indicators = ""

    equipped_path = inv_active_path(game.sel, item)
    if equipped_path and str(d.currsel) == str(read(equipped_path)):
        indicators += "✅"

    if str(getattr(item, "locked", 0)) == "1":
        indicators += "🔒"

    req_level = required_player_level_for_item(item.level, game.sel)
    if req_level > int(player.level):
        indicators += f"🚫"

    if d.currsel in game.comparing:
        indicators += f"⚔️"
    if not indicators == "":
        print(f"\033[16;63H{ityped} {bold}{underline}{itemcolour}{item.name}{reset}{x7} ({type_label} → {reset}{indicators}{reset}{x7}){reset}")

    if indicators == "":
        print(f"\033[16;63H{ityped} {bold}{underline}{itemcolour}{item.name}{reset}{x7} ({type_label}){reset}")
    if game.sel == "Weapons":
        item.actual_atk = get_actual_atk()
        print(f"\033[24;66H❇️ {xa}{bold}{format_number(item.actual_atk)}{unbold} ATK")

        try:
            atkcrit = int(float(item.atkcrit))
        except ValueError:
            atkcrit = item.atkcrit
        print(f"\033[24;80H✴️ {xlyellow}{bold}{atkcrit}{unbold}% Crit")

        if item.level >= WEAPON_MAX_LEVEL:
            print(
                f"\033[24;94H{xd}✦ Ref. {bold}"
                f"{int(getattr(item, 'refine', 0))}"
                f"/{WEAPON_REFINEMENT_MAX}{reset}"
            )
        else:
            print(
                f"\033[24;94H📶 {xf}Lv {bold}"
                f"{item_level_display(item, game.sel)}{unbold}{x7}"
            )

        if item.ability and item.ability.strip():
            ability = item.ability
        else:
            ability = 'None'
        from Scripts.encounters import TRAIT_DESCRIPTIONS
        import textwrap
        ability_lines = textwrap.wrap(TRAIT_DESCRIPTIONS.get(ability, ability), 43)
        print(f"\033[26;63H🍹 {bold}{xf}Combat ability:{reset}")
        print(f"\033[27;64H› {xf}{ability_lines[0]}")
        if len(ability_lines) > 1:
            print(f"\033[28;64H  {xf}{ability_lines[1]}")
        print(f"\033[31;63H📜{xlorange} {item.description}\033[0m")
    elif game.sel == "Fragments":
        main_value = scale_fragment_stat(
            item.main_stat,
            get_fragment_main_stat_value(item),
        )
        main_display = format_fragment_stat(item.main_stat, main_value, signed=True)
        main_icon = fragment_stat_icon(item.main_stat)
        print(
            f"\033[24;63H{main_icon} {xa}{bold}{main_display}{unbold}"
            f"{reset}{x7}  ↑ Lv {xf}{item_level_display(item, game.sel)}"
            f"{reset}{x7}  ◈ {xlyellow}{item.set_name}{reset}"
        )
        substats = get_fragment_substats(item)
        print(f"\033[26;63H✦ {bold}{xf}Substats:{reset}")
        for index, unlock_level in enumerate((5, 10, 15)):
            row = 27 + index
            if index < len(substats):
                stat_name, value = substats[index]
                effective_value = scale_fragment_stat(stat_name, value)
                stat_display = format_fragment_stat(
                    stat_name,
                    effective_value,
                    signed=True,
                )
                stat_icon = fragment_stat_icon(stat_name)
                print(f"\033[{row};64H{stat_icon} {xf}{stat_display}{reset}")
            else:
                print(
                    f"\033[{row};64H◇ {x7}Unlocks at Lv {unlock_level}{reset}"
                )
        print(f"\033[31;63H📜{xlorange} {item.description}\033[0m")
    else:
        item.actual_defense = get_actual_defense(item)
        print(f"\033[24;66H🛡️ {xb}{bold}{format_number(item.actual_defense)}{unbold}% DEF")
        print(f"\033[24;94H📶 {xf}Lv {bold}{item_level_display(item, game.sel)}{unbold}{x7}")
        if item.ability and item.ability.strip():
            ability = item.ability
        else:
            ability = 'None'
        from Scripts.encounters import TRAIT_DESCRIPTIONS
        import textwrap
        ability_lines = textwrap.wrap(TRAIT_DESCRIPTIONS.get(ability, ability), 43)
        if item.description and item.description.strip():
            description = item.description
        else:
            description = 'None'
        print(f"\033[26;63H🍹 {bold}{xf}Combat ability:{reset}")
        print(f"\033[27;64H› {xf}{ability_lines[0]}")
        if len(ability_lines) > 1:
            print(f"\033[28;64H  {xf}{ability_lines[1]}")
        print(f"\033[31;63H📜{xlorange} {description}\033[0m")

    get_specials(item.name)
