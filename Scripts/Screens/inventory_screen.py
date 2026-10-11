"""Inventory rendering/navigation, selection, equipment actions and item dialogs."""
from Scripts.functions import (
    PROJECT_ROOT, RGB, WEAPON_MAX_LEVEL, WEAPON_REFINEMENT_MAX, save_operation, xa, xb, xd,
    xe, xf,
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
from Scripts.sort import sort_inventory
import time


INVENTORY_RARITY_STYLES = {
    "08": (xf, (255, 255, 255)),
    "02": (xa, (70, 198, 107)),
    "03": (xb, (122, 195, 230)),
    "0d": (xd, (214, 138, 230)),
    "0e": (xe, (240, 232, 158)),
}


@save_operation
def inventory():
    from Scripts.Screens.house import house
    from Scripts.functions import bind, cls, game, player, setting, sound, xlyellow

    player.color = getattr(player, "color", xa)
    sorting = setting.inventory_sorting if setting.sort_items_automatically else "Off"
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
        {"name": "Fragments", "text": "Explore the fragments you have collected.",
         "key": "e", "category": "Fragments", "icon": "🧩", "color": xlyellow},
    ]
    selected = 0
    redraw = True
    while True:
        if redraw:
            draw_house_buttons(buttons, selected)
            redraw = False

        pressed = key(mouse=False)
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
        chosen = selected if pressed in ("enter", "space", " ", "right") else None
        for number, button in enumerate(buttons):
            if pressed == button["key"]:
                chosen = number
                break
        if chosen is not None:
            sound("map_switch2")
            game.sel = buttons[chosen]["category"]
            game.goto = inventory_prep
            return


def draw_inventory_scene():
    from Scripts.functions import (
        bind, bold, format_number, player, reset, rgb, visible_len,
        x2, x3, x4, x5, x7, x8, x9, xa, xb, xc, xd, xe, xf, xlorange, xlred, xlyellow, xba, xb0,
    )

    # Magenta Inventory title, with the original gray shading.
    print(f"""[2;14H[0m[38;2;214;138;230m█[0m[37m                          [0m[38;2;214;138;230m█[0m[37m                   [0m
[3;14H[0m[38;2;214;138;230m█[0m[37m [0m[38;2;214;138;230m█▄[0m[90m[48;2;214;138;230m▄▄[0m[38;2;214;138;230m▄[0m[37m [0m[38;2;214;138;230m█[0m[37m   [0m[38;2;214;138;230m█[0m[37m [0m[38;2;214;138;230m▄[0m[90m[48;2;214;138;230m▄▄▄[0m[38;2;214;138;230m▄[0m[37m [0m[38;2;214;138;230m█▄[0m[90m[48;2;214;138;230m▄▄[0m[38;2;214;138;230m▄[0m[37m [0m[90m[48;2;214;138;230m▄[0m[38;2;214;138;230m█[0m[90m[48;2;214;138;230m▄[0m[37m [0m[38;2;214;138;230m▄[0m[90m[48;2;214;138;230m▄▄▄[0m[38;2;214;138;230m▄[0m[37m [0m[38;2;214;138;230m█▄[0m[90m[48;2;214;138;230m▄▄[0m[38;2;214;138;230m▄[0m[37m [0m[38;2;214;138;230m▄[0m[37m   [0m[38;2;214;138;230m█[0m
[4;14H[0m[37m[48;2;214;138;230m▒[0m[37m [0m[37m[48;2;214;138;230m▒[0m[90m▀[0m[37m  [0m[37m[48;2;214;138;230m▒[0m[37m [0m[37m[48;2;214;138;230m▒[0m[37m▄ ▄[0m[37m[48;2;214;138;230m▒[0m[37m [0m[37m[48;2;214;138;230m▒[0m[90m[48;2;214;138;230m▄▄▄▄[0m[37m [0m[37m[48;2;214;138;230m▒[0m[90m▀[0m[37m  [0m[37m[48;2;214;138;230m▒[0m[37m  [0m[37m[48;2;214;138;230m▒[0m[37m  [0m[37m[48;2;214;138;230m▒[0m[37m   [0m[37m[48;2;214;138;230m▒[0m[37m [0m[37m[48;2;214;138;230m▒[0m[90m▀[0m[37m  [0m[90m▀[0m[37m [0m[37m[48;2;214;138;230m▒[0m[90m▄[0m[37m  [0m[37m[48;2;214;138;230m▒[0m
[5;14H[0m[90m[47m▄[0m[37m [0m[90m[47m▄[0m[37m   [0m[90m[47m▄[0m[37m  [0m[90m▀[0m[90m[47m▄[0m[90m▀[0m[37m  [0m[90m▀[0m[90m[47m▄▄▄▄[0m[37m [0m[90m[47m▄[0m[37m   [0m[90m[47m▄[0m[37m  [0m[90m▀[0m[90m[47m▄[0m[37m [0m[90m▀[0m[90m[47m▄▄▄[0m[90m▀[0m[37m [0m[90m[47m▄[0m[37m     [0m[90m▀[0m[90m[47m▄▄▄[0m[37m█[0m
[6;14H[0m[37m                                          [0m[90m▄[0m[37m▄▄▄[0m[90m[47m▄[0m
[7;14H[0m[37m                                           [0m[90m▀▀▀[0m[37m [0m""", end="", flush=True)

    # The wheelbarrow stands beside the player on the right.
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
[17;8H[38;2;218;183;135m                                  _______{reset}
[18;8H[38;2;190;149;196m     ___________________________[38;2;218;183;135m.'.------`{reset}
[19;8H[38;2;190;149;196m    '---------------------------.'{reset}
[20;8H[38;2;190;149;196m      `.                      .'{reset}
[21;8H[38;2;190;149;196m    .-//`.                  .'{reset}
[22;8H[38;2;190;149;196m .' .//.'/`================'{reset}
[23;8H[38;2;120;127;136m=[=:====:=]=[38;2;162;184;197m           \\\\||{reset}
[24;8H[38;2;162;184;197m '. `--' .' [38;2;75;78;84mLGB[38;2;162;184;197m         \\_|{reset}
[25;8H[38;2;162;184;197m   `-  -'{reset}"""

    # Darken the scenery near the player, without erasing any of it.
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
            if 12 <= row <= 25 and 48 <= column <= 67 and part != " ":
                distance = math.hypot((column - 61) / 10, (row - 19) / 9)
                brightness = 1 - 0.65 * max(0, 1 - distance)
                output.append(rgb(*(round(value * brightness) for value in ink)) + part + rgb(*ink))
            else:
                output.append(part)
            column += 1
    print("".join(output), end="", flush=True)

    # Match the level colors used in the character menu.
    thresholds = (
        (0, x8), (5, x7), (10, xf), (15, x3), (20, x9), (25, xb),
        (30, x2), (35, xa), (40, xlorange), (45, xlyellow), (50, xe),
        (55, x5), (60, xd), (65, xlred), (70, xc), (75, x4),
        (80, rgb(184, 172, 246)), (85, rgb(254, 163, 98)),
        (90, rgb(186, 243, 219)), (95, rgb(255, 131, 101)),
        (100, rgb(227, 62, 57)),
    )
    character_color = x8
    for level, color in thresholds:
        if player.level >= level:
            character_color = color

    figure = (
        "   ██████", " ██      ██", " ██ •  • ██", " ██      ██",
        "   ██████", "     ██", "     ██    ██", "     ██  ██",
        "  ███████", "██   ██", "     ██", "     ██",
        "   ██  ██", " ██      ██",
    )

    # Draw only the solid parts so the fence and grass stay behind the player.
    for row, line in enumerate(figure, start=12):
        for column, character in enumerate(line, start=54):
            if character != " ":
                print(f"[{row};{column}H{character_color}{character}{reset}", end="")



    # These prompts change when you enter, not while choosing an option.
    heading = random.choice(("Inventory categories:", "What are you looking for?", "Choose your gear:", "Time to check the bags:"))
    hint = "↑ arrows do the choosing, enter confirms! ↓"
    back_text = "Back to your house"
    back = "[" + bind.back.upper() + "] ← 🏠 " + back_text
    back_width = len(back) + 1
    # Count item files, leaving active selections and other data out.
    counts = {}
    for category in ("Weapons", "Bodywear", "Helmets", "Fragments"):
        counts[category] = sum(
            1 for path in (PROJECT_ROOT / "Items" / category).glob("item*.txt")
            if path.is_file() and re.fullmatch(r"item\d+\.txt", path.name)
        )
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
    categories_line = (f"{x7}Weapons {counts['Weapons']} · Armour {counts['Bodywear']}"
                       f" · Helmets {counts['Helmets']} · Fragments {counts['Fragments']}{reset}")
    info = (items_line, categories_line, f"{xf}[3m{item_note}[23m{reset}")
    # One frame, with the lower edges gradually warming toward the exit.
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
        # Center by visible width so colors do not affect the alignment.
        space = max(0, 67 - visible_len(line))
        left = space // 2
        right = space - left
        print(f"[{row};3H{edge}│{' ' * left}{line}{' ' * right}{edge}│{reset}", end="")
    print(f"""[32;3H{edges[32]}│{' ' * 67}│{reset}
[33;3H{edges[33]}├{'─' * 67}┤{reset}
[34;3H{edges[34]}│ {xlred}{bold}{back}{reset}{' ' * (65 - back_width)}{edges[34]} │{reset}
[35;3H{edges[35]}╰{'─' * 67}╯{reset}""", end="", flush=True)
    # Keep the welcome text short, with room between each thought.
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
        text = welcome_lines[index] if index < len(welcome_lines) else ""
        ink = xf + bold if index == 0 else rgb(193, 195, 201)
        print(f"[{row};74H{x7}│ {ink}{text:<47}{reset}{x7} │{reset}", end="")
    print(f"[35;74H{x7}╰{'─' * 49}╯{reset}", end="", flush=True)

def noitems():
    from Scripts.functions import (
        bind, bold, cls, cursor, game, player, reset, unbold, x6, x7, x8, xe, xf, xlorange,
        xlyellow,
    )


    cls()
    cursor(False)
    print()

    category_title = inv_category_title(game.sel)

    # top symbols for stuff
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
        k = key()
        if k.lower() == bind.back or k.lower() == "esc":
            game.goto = inventory
            return


def inv_category_title(category):
    return {
        "Weapons": "Weapons",
        "Bodywear": " Armor ",
        "Helmets": "Helmets",
        "Fragments": "Fragments",
    }.get(category, str(category))


def inv_item_label(category):
    return {
        "Weapons": "weapon",
        "Bodywear": "armour",
        "Helmets": "helmet",
        "Fragments": "fragment",
    }.get(category, "item")


def inv_type_icon(item_obj):
    type_raw = getattr(item_obj, "type_raw", None)
    fragment_icons = {
        "bracelet": "📿",
        "necklace": "🔗",
        "ring": "💍",
    }
    if type_raw in fragment_icons:
        return fragment_icons[type_raw]
    type_map = {
        None: "❌",
        "None": "❌",
        "bow": "🏹",
        "sword": "⚔️",
        "knife": "🔪",
        "dagger": "🗡️",
        "helmet": "⛑️",
        "bodywear": "👗",
        "book": "📖",
        "wand": "🪄",
        "axe": "🪓",
        "hammer": "⚒️",
        "pistol": "🔫",
        "flower": "🌹",
    }
    if type_raw in (None, "", "None"):
        return "❌"
    return type_map.get(type_raw, type_raw)


def equipped_item_comparison(item_id, category):
    from Scripts.functions import (
        format_number, inv_active_path, inv_category_supports_comparison, inv_compare_value,
        load_item, read, setting,
    )


    if not setting.compare_equipped_item or not inv_category_supports_comparison(category):
        return ""
    selected = load_item(item_id, category)
    if selected is None:
        return ""
    selected = copy(selected)
    path = inv_active_path(category, selected)
    equipped_id = str(read(path, default="none")).strip() if path else "none"
    if equipped_id == str(item_id):
        return "Currently equipped"
    if not equipped_id.isdigit() or int(equipped_id) <= 0:
        return "No equipped item to compare"
    try:
        selected_value = inv_compare_value(selected, category)
        try:
            equipped = load_item(int(equipped_id), category)
        except (FileNotFoundError, UnicodeError, ValueError, IndexError):
            return "No equipped item to compare"
        if equipped is None:
            return "No equipped item to compare"
        difference = selected_value - inv_compare_value(equipped, category)
        metric = setting.weapon_comparison_metric if category == "Weapons" else "Defense"
        unit = " percentage points" if category != "Weapons" else ""
        sign = "+" if difference > 0 else ""
        return f"{metric}: {sign}{format_number(difference)}{unit} vs equipped"
    finally:
        load_item(item_id, category)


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
    print(f"\033[20;63H{xb0}  {xpbar}{xb0}  {reset}")
    print(f"\033[21;63H{xb0}  {xpbar}{xb0}  {reset}", end="", flush=True)


def hold_for_confirmation(action, duration=None, initial_confirm=False):
    # wait for holding the key or tapping it twice, depending on settings
    from Scripts.functions import bind, d, getx, setting


    if duration is None:
        duration = setting.confirmation_hold_duration
    if getattr(d, "inventory_action_mode", None) != action:
        return False

    if getattr(setting, "double_tap_confirmation", False):
        taps = 1 if initial_confirm else 0
        last_filled = -1
        if taps:
            last_filled = round(43 / 2)
            draw_confirmation_progress(last_filled, action)

        while True:
            k = getx(0, 0, expect="key", timeout=0.05)
            lowered = k.lower() if isinstance(k, str) else ""

            if lowered in ("esc", bind.back.lower()):
                draw_confirmation_progress(0, action)
                return False

            if lowered in ("enter", bind.confirm.lower()):
                taps += 1
                filled = 43 if taps >= 2 else round(43 / 2)
                if filled != last_filled:
                    draw_confirmation_progress(filled, action)
                    last_filled = filled
                if taps >= 2:
                    return True
                continue

            if k == "TIMEOUT":
                continue

            taps = 0
            if last_filled != 0:
                draw_confirmation_progress(0, action)
                last_filled = 0

    started = time.monotonic() if initial_confirm else None
    last_confirm = started
    repeating = False
    last_filled = -1

    while True:
        k = getx(0, 0, expect="key", timeout=0.05)
        now = time.monotonic()
        lowered = k.lower() if isinstance(k, str) else ""

        if lowered in ("esc", bind.back.lower()):
            draw_confirmation_progress(0, action)
            return False

        if lowered in ("enter", bind.confirm.lower()):
            allowed_gap = 0.15 if repeating else 0.7
            if last_confirm is None or now - last_confirm > allowed_gap:
                started = now
                repeating = False
            elif last_confirm is not None:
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
            allowed_gap = 0.15 if repeating else 0.7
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
    currency = player.dust if category == "Fragments" else player.money
    currency_name = "magic dust" if category == "Fragments" else "gold"
    cost_colour = xlyellow if currency >= total_cost else xlred
    print(f"\033[28;63H{xf}Cost: {cost_colour}{bold}{format_number(total_cost)} {currency_name}{reset}{x7}  (you have {format_number(currency)}){reset}")
    if category == "Fragments":
        existing_count = len(get_fragment_substats(item_obj))
        target_count = min(3, target_level // 5)
        new_substat_count = max(0, target_count - existing_count)
        if new_substat_count:
            plural = "substats" if new_substat_count != 1 else "substat"
            print(
                f"\033[29;63H{xf}{simple_text('After confirmation', 'New bonuses')}: "
                f"{xa}{bold}{new_substat_count} random {plural}{reset}"
            )
    if message:
        print(f"\033[31;63H{message}{reset}")
    else:
        confirm_action = "Confirm"
        print(f"\033[31;63H{xlorange}{confirm_action} → {xlyellow}{bold}Enter/{bind.confirm.title()} {reset}{xlorange}| Back → {xlyellow}{bold}{bind.back.title()}/Esc{reset}")


def draw_refinement_menu(item_obj, message="", draw_title=False):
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

    # clear above and below row 30, keep the inventory border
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
    gold_colour = xd if player.money >= preview["gold_cost"] else xlred
    dust_colour = xd if player.dust >= preview["dust_cost"] else xlred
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

    # keep other inventory actions out until this one finishes
    # prepare the upgrade
    if getattr(d, "inventory_action_mode", "inventory") != "inventory":
        return False
    d.inventory_action_mode = "upgrade"
    try:
        from Scripts.functions import (
            apply_item_upgrade, apply_weapon_refinement, bind, clamp_item_level, d, game,
            get_item_max_level, getx, item_upgrade_cost, load_item, max_affordable_upgrade_levels,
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

        # handle upgrade input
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
                k = getx(0, 0, expect="key")
                lowered = k.lower() if isinstance(k, str) else ""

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
                if player.money < preview["gold_cost"]:
                    missing_costs.append(
                        f"{preview['gold_cost'] - player.money} more gold"
                    )
                if player.dust < preview["dust_cost"]:
                    missing_costs.append(
                        f"{preview['dust_cost'] - player.dust} more magic dust"
                    )
                if missing_costs:
                    message = (
                        f"{xlred}🚫 You need {' and '.join(missing_costs)}.{reset}"
                    )
                    sound("error2")
                    continue

                refined, _ = apply_weapon_refinement(item_obj)
                if not refined:
                    message = f"{xlred}🚫 This refinement is no longer available.{reset}"
                    sound("error2")
                    continue

                with backup_transaction(PROJECT_ROOT):
                    save_item(d.currsel, "Weapons")
                    player.save()
                refresh_player_core_stats()
                sound("positive7")
                message = (
                    f"{xd}✦ Refined to R{preview['target_stage']}! "
                    f"Stats updated.{reset}"
                )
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
            currency = player.dust if game.sel == "Fragments" else player.money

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
            k = getx(0, 0, expect="key")
            lowered = k.lower() if isinstance(k, str) else ""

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
                currency = player.dust if game.sel == "Fragments" else player.money
                currency_name = "magic dust" if game.sel == "Fragments" else "gold"
                if currency < total_cost:
                    message = f"{xlred}🚫 You need {total_cost - currency} more {currency_name}.{reset}"
                    sound("error2")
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
                refresh_player_core_stats()
                sound("positive7")
                new_level = current_level + levels
                message = (
                    f"{xa}✓ Upgraded to level {new_level}. Stats updated.{reset}"
                )
                levels = 1

    finally:
        # always return to normal inventory input
        d.inventory_action_mode = "inventory"


def draw_delete_menu(item_obj, category):
    from Scripts.functions import (
        bind, blank, bold, format_number, item_salvage_rewards, reset, rgb, setting, x0, x3,
        x7, xb, xc, xf, xlorange, xlred, xlyellow,
    )


    blank(16, 63, 16, 110)
    blank(18, 63, 29, 110)
    blank(31, 63, 31, 110)
    print(f"\033[16;63H{bold}🗑️ {xlred}Delete {item_obj.name}?{reset}")
    print(f"\033[19;63H{x0}███████████████████████████████████████████████")
    draw_confirmation_progress(0, "delete")
    print(f"\033[22;63H{x0}███████████████████████████████████████████████{reset}")

    item_label = inv_item_label(category)
    confirm_label = bind.confirm.upper()
    if getattr(setting, "double_tap_confirmation", False):
        confirmation_prompt = (
            f"Press {bold}{xlred}Enter / {confirm_label}{reset}{xc} twice"
        )
    else:
        confirmation_prompt = (
            f"Hold {bold}{xlred}Enter / {confirm_label}{reset}{xc}"
        )
    print(f"\033[24;63H{reset}{xf}→ {xc}📛 {confirmation_prompt} to delete {item_label}.{reset}")
    print(f"\033[25;63H{reset}{xf}→ {xb}💤 Press {bold}{x3}{bind.back.upper()} / ESC{reset}{xb} to cancel deletion.{reset}")

    gold, dust = item_salvage_rewards(item_obj, category)
    print(f"\033[27;63H{reset}{xf}{rgb(255, 206, 124)}📦 Deleting this {item_label} will give you:{reset}")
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

    # keep other inventory actions out until this one finishes
    # prepare the deletion
    if getattr(d, "inventory_action_mode", "inventory") != "inventory":
        return False
    d.inventory_action_mode = "delete"
    try:
        # make one backup for the whole deletion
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
            if not hold_for_confirmation("delete"):
                sound("map_left")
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
            sound("pop_1")

            if d.length <= 0:
                game.goto = noitems
                return True

            d.preserved_item_id = max(1, min(d.currsel, d.length))
            game.goto = reload_items
            return True

    finally:
        # always return to normal inventory input
        d.inventory_action_mode = "inventory"


def inventory_prep():
    from Scripts.functions import (
        bold, cls, cursor, d, game, player, reset, setting, unbold, visible_len, x6, x7, x8,
        xe, xf, xlorange, xlyellow,
    )


    d.massdelete = 0
    d.current = 0
    d.hold_item = 0
    d.inventory_action_mode = "inventory"
    d.length = len(list(Path(f"Items/{game.sel}").glob("item*.txt")))

    if d.length == 0:
        game.goto = noitems
        return

    cls()
    cursor(False)
    print()

    category_title = inv_category_title(game.sel)

    # top symbols for stuff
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
    
    # title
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

    # border & character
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

    #print(f"\n                         {italic}{xlorange}Equip an item with {xlyellow}Enter{xlorange}, delete it with {xlyellow}Backspace{xlorange} or level it up with {xlyellow}Space{xlorange}.")

    print(f"{reset}\033[16;19H🔱 {bold}{xlorange}{category_title} {xlyellow}{unbold}→ {xlorange}{bold}Page {bold}{d.page + 1} {unbold}{x7}(items: {xf}{bold}{d.length}{x7}{unbold}){reset}")
    print(f"\033[31;19H{xlorange}Move {xlyellow}{bold}{setting.menu_up.upper()}/{setting.menu_down.upper()} {setting.menu_left.upper()}/{setting.menu_right.upper()} {reset}{xlorange}| Upgrade {xlyellow}{bold}U {reset}{xlorange}| Delete {xlyellow}{bold}⌫{reset}")

    game.preserve_offset = False
    
    # make comparison array empty
    game.comparing = []
    # comparing is false
    game.is_comparing = False
    
    item_pager()


def get_specials(name):
    # weapons:
    # if d.ability_line1, d.ability_line2, d.notice, or d.notice_text are defined, delete them
    from Scripts.functions import (
        blank, bold, d, draw_box_border, draw_box_text, rainbow, reset, shine, x7, xc, xf,
        xlbrown, xlorange, xlred, xlyellow,
    )


    d.ability_line1 = None
    d.ability_line2 = None
    d.notice = None
    d.notice_text = None
    blank(1,80,8,126)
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
    
    
    # if d.ability_line1 is defined:
    if d.ability_line1:
        print(f"\033[27;64H› {xf}{d.ability_line1}")
    if d.ability_line2:
        print(f"\033[28;64H  {xf}{d.ability_line2}")
    if d.notice:
        draw_box_border(2,90,8,126,text=f"{d.notice}",text_color=xlyellow,border_color=xlorange,bold=True,align="right")
    if d.notice_text:
        draw_box_text(text=d.notice_text,y1=4,x1=93,y2=6,x2=123)


def inventory_waitkey():
    # only reset offset if preservation was off
    from Scripts.Tools.modify import open_text_file
    from Scripts.functions import (
        animations_enabled, bind, blank, bold, d, duplicate_inventory_item, format_number,
        game, getx, inv_active_path, inv_category_supports_comparison, inv_compare_value,
        inv_item_number_marker, load_item, menu_navigation_key, player, read,
        refresh_player_core_stats, remove_inventory_item, required_player_level_for_item,
        reset, save_item, setting, shine, sound, unbold, update, x7, x8, xa, xf, xlorange,
        xlred, xlyellow,
    )


    # prepare inventory controls
    if not game.preserve_offset:
        d.offset = 0
    else:
        game.preserve_offset = False
    animate_inventory_effects = animations_enabled()
    # handle inventory input
    while True:
        item = load_item(d.currsel, game.sel)
        ityped = inv_type_icon(item)
        number_marker = inv_item_number_marker(game.sel, d.currsel, item)
        itemcolour, itemcolour_rgb = INVENTORY_RARITY_STYLES.get(
            getattr(item, "rarity", None),
            (xf, (255, 255, 255)),
        )
        if animate_inventory_effects:
            d.offset += 0.0035
        print(f"\033[{d.currselrow};20H{bold}{itemcolour}{d.currsel} {unbold}{number_marker} {ityped} {shine(text=item.name,bold=True,offset=d.offset,color=itemcolour_rgb)}",end="",flush=True)
        k = getx(
            0,
            0,
            expect="key",
            timeout=0 if animate_inventory_effects else None
        )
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
            # switch cursor to select that item on the page, if it exists
            target = (d.page * 10) + int(k)
            if target <= d.length and target >= d.begin:
                unselect_current()
                d.currsel = target
                d.currselrow = 19 + (d.currsel - d.begin)
                displaynewsel()
            # if pressed 0, treat as 10
            if k == "0":
                target = (d.page * 10) + 10
                if target <= d.length and target >= d.begin:
                    unselect_current()
                    d.currsel = target
                    d.currselrow = 19 + (d.currsel - d.begin)
                    displaynewsel()
        # E opens the item file in a text editor
        elif setting.debug_shortcuts and k.lower() == "e":
            item_path = f"Items/{game.sel}/item{d.currsel}.txt"
            sound("positive7")
            if os.path.exists(item_path):
                open_text_file(item_path)
        # equip directly, no hold confirmation needed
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
                    sound("pop_1")
                    update(equipped_path, "none")
                else:
                    sound(f"equip_{random.choice(['1','2','3'])}")
                    update(equipped_path, d.currsel)
                refresh_player_core_stats()
                # preserve current offset for shine effect
                game.preserve_offset = True
                displaynewsel()
            else:
                blank(31,62, 31,62+48)
                item_label = inv_item_label(game.sel)
                print(f"\033[31;63H🚫 {xlred}This {item_label} requires level {bold}{req_level}{reset}{xlorange} (+{req_level-player.level} more){reset}{xlred}!")
                sound("error2")
        # when you press L, lock the item (item.locked = 1)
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
            # save the locked status into the item file
            save_item(item_id=d.currsel, category=game.sel)
            game.preserve_offset = True
            displaynewsel()
        elif k.lower() == "u":
            if upgrade_selected_item():
                return
        # Ctrl+D duplicates selected item (developer function). The dupe will be saved as the next item (duping item 5 will create item 6, shifting all subsequent items up by one if they exist)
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
            
        # Ctrl+X deletes selected item (developer function). Shifts subsequent items down.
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
        
        # Backspace: production version to delete with confirmation
        elif k == "backspace":
            if delete_selected_item():
                return
        
        # Pressing space adds comparable equipment to comparison.
        elif k == "space" and inv_category_supports_comparison(game.sel):
            # append current selection to comparison array if it's not already in there
            # if 2 items are in the comparison array already, delete the array and start over with the new selection
            
            if len(game.comparing) >= 2:
                game.comparing.clear()
                game.is_comparing = False
                
            if d.currsel not in game.comparing:
                game.comparing.append(d.currsel)
                blank(31,63, 31,110)
                print(f"\033[31;63H{reset}{xa}✅ Item {bold}added{unbold} to comparison! {x7}({len(game.comparing)}/2){reset}")
                sound("pop_2")
                #game.preserve_offset = True
                #displaynewsel()
            else:
                game.comparing.remove(d.currsel)
                blank(31,63, 31,110)
                print(f"\033[31;63H{reset}{xlred}❌ Item {bold}removed{unbold} from comparison! {x7}({len(game.comparing)}/2){reset}")
                sound("pop_1")
                #game.preserve_offset = True
                #displaynewsel()
                
            if len(game.comparing) == 2:
                game.is_comparing = True
                sound("pop_3")
                # preserve offset for shine effect
                game.preserve_offset = True
                # delete all past comparison variables, if applicable
                try:
                    del item1
                    del item2
                    del item1_value
                    del item2_value
                    del comparison_winner
                    del stat_diff_percentage
                except NameError:
                    pass
                # load first item for comparison
                item1 = copy(load_item(game.comparing[0], game.sel))
                item1_value = inv_compare_value(item1, game.sel)
                item2 = copy(load_item(game.comparing[1], game.sel))
                item2_value = inv_compare_value(item2, game.sel)
                stat_label = "DMG" if game.sel == "Weapons" else "DEF"
                
                
                # determine if item2 is an upgrade or downgrade
                if item2_value > item1_value:
                    comparison_winner = 2
                elif item2_value < item1_value:
                    comparison_winner = 1
                else:
                    comparison_winner = 0
                # if item 2 wins, calculate its win percentage
                if comparison_winner == 2:
                    stat_diff_percentage = round(((item2_value - item1_value) / item1_value) * 100) if item1_value else 0
                elif comparison_winner == 1:
                    stat_diff_percentage = round(((item1_value - item2_value) / item2_value) * 100) if item2_value else 0
                else:
                    stat_diff_percentage = 0
                blank(16,63, 16,110)
                blank(18,63, 29,110)
                blank(31,63, 31,110)
                item_label_title = inv_item_label(game.sel).title()
                print(f"\033[16;63H{bold}⚖ {xlyellow}{bold} {item_label_title} comparison complete!{reset}")
                
                # line 18: display only item 1 type, name in bold and level
                # determine item1 color based on whether it's an upgrade or downgrade compared to item2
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
                item_label = inv_item_label(game.sel)
                stat_caption = setting.weapon_comparison_metric.lower() if game.sel == "Weapons" else "defense"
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
                # finally, in row 31, print instructions for the user
                print(f"\033[31;63H{reset}{xf}📜 Navigate any way to exit comparison.{reset}")
        if animate_inventory_effects:
            time.sleep(0.01)


def unselect_current():
    from Scripts.functions import (
        d, game, inv_item_number_marker, load_item, player, required_player_level_for_item,
        x7, xlred,
    )


    item = load_item(d.currsel, game.sel)
    if not item: return
    ityped = inv_type_icon(item)
    number_marker = inv_item_number_marker(game.sel, d.currsel, item)

    req_level = required_player_level_for_item(item.level, game.sel)
    colour = x7 if req_level <= int(player.level) else xlred
    print(f"\033[{d.currselrow};20H\033[38;5;8m{d.currsel} {number_marker} {ityped} \033[0m{x7}{item.name} \033[{d.currselrow};56H{colour}↑{item.level}")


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
    from Scripts.functions import d, game

    d.rowdisplay = 18
    d.currselrow = 19 + (d.currsel - d.begin)

    for a in range(d.begin, d.end + 1):
        render_items()
    displaynewsel()
    game.goto = inventory_waitkey


def render_items():
    from Scripts.functions import (
        bold, d, game, inv_item_number_marker, load_item, player,
        required_player_level_for_item, reset, unbold, x7, x8, xf, xlred,
    )


    while True:
        if d.length == d.current:
            break
        
        d.current += 1
        d.rowdisplay += 1
        
        item = load_item(d.current, game.sel)
        if not item: 
            break

        ityped = inv_type_icon(item)
        number_marker = inv_item_number_marker(game.sel, d.current, item)

        print(f"\033[{d.rowdisplay};20H{x8}{' '*40}{xf}",end="")
        
        indicator = "↑"
        req_level = required_player_level_for_item(item.level, game.sel)
        colour = x7 if req_level <= int(player.level) else xlred
        print(f"\033[{d.rowdisplay};20H\033[38;5;8m{bold}{d.current} {unbold}{x7}{number_marker} {ityped} {x7}{item.name} {reset}\033[{d.rowdisplay};56H{colour}{indicator}{item.level}")
        
        if d.current >= d.end:
            break
        #print(f"\033[1;1H{x8}page: {d.page} | current: {d.current} | begin: {d.begin} | end: {d.end}        ")
        if d.current >= (d.page) * 10:
            break


def displaynewsel():
    # clear the line the comparison made, if any
    from Scripts.functions import (
        blank, bold, d, format_fragment_stat, format_number, fragment_stat_icon, game,
        get_actual_atk, get_actual_defense, get_fragment_main_stat_value,
        get_fragment_substats, get_item_max_level, inv_active_path, inv_item_number_marker,
        item_level_display, load_item, move, player, read, required_player_level_for_item,
        reset, rgback, scale_fragment_stat, shine, unbold, underline, x7, x8, xa, xb, xb0,
        xbb, xd, xf, xlorange, xlred, xlyellow,
    )


    print(f"\033[23;61H{reset}{x8}│                                                 │{reset}")
    # if compared, set compared to false and clear variable
    if game.is_comparing:
        game.is_comparing = False
        game.comparing.clear()
    category_title = inv_category_title(game.sel)
    print(f"{reset}\033[16;19H🔱 {bold}{xlorange}{category_title} {xlyellow}{unbold}→ {xlorange}{bold}Page {bold}{d.page + 1} {unbold}{x7}(items: {xf}{bold}{d.length}{x7}{unbold}){reset}")
    # Always re-calculate current row to prevent cursor drift
    d.currselrow = 8 + d.currsel - ((d.page - 1) * 10)
    
    for r in range(18, 30):
        if r != 30:
            print(f"\033[{r};62H                                                ")
    print(f"\033[31;62H                                                ")

    item = load_item(d.currsel, game.sel)
    if not item: return

    ityped = inv_type_icon(item)
    type_raw = getattr(item, "type_raw", None)
    type_label = (
        "None"
        if not type_raw or type_raw == "None"
        else str(type_raw).title()
    )
    number_marker = inv_item_number_marker(game.sel, d.currsel, item)

    # Write selection in list
    indicator = "↑"
    req_level = required_player_level_for_item(item.level, game.sel)
    colour = x7 if req_level <= int(player.level) else xlred
    itemcolour, itemcolour_rgb = INVENTORY_RARITY_STYLES.get(
        getattr(item, "rarity", None),
        (xf, (255, 255, 255)),
    )
    req_level = required_player_level_for_item(item.level, game.sel)
    colour = x7 if req_level <= int(player.level) else xlred
    if not game.preserve_offset:
        d.offset = 0
    else:
        game.preserve_offset = False
    print(f"\033[{d.currselrow};20H{bold}{itemcolour}{d.currsel} {unbold}{number_marker} {ityped} {shine(text=item.name, color=itemcolour_rgb,bold=True,offset=d.offset)} {reset}\033[{d.currselrow};56H{colour}{indicator}{item.level}")
    #print(f"\033[{d.currselrow};20H{d.current} {unbold}{xa}› {ityped}{itemcolour}{bold} \033[0m{item.name} {reset}\033[{d.rowdisplay};56H{colour}{indicator}{item.level}")
    # Write Description UI
    blank(16,63, 16,110)
    blank(18,63, 29,110)
    
    # Create XP bar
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
    # If equipped, show equipped indicator
    equipped_path = inv_active_path(game.sel, item)
    if equipped_path and str(d.currsel) == str(read(equipped_path)):
        indicators += "✅"
    # If locked (item.locked = 1), show locked indicator
    if str(getattr(item, "locked", 0)) == "1":
        indicators += "🔒"
    # If the player's level is below this item's requirement, show lock indicator.
    req_level = required_player_level_for_item(item.level, game.sel)
    if req_level > int(player.level):
        indicators += f"🚫"
    # If item is currently in comparison, show comparison indicator
    if d.currsel in game.comparing:
        indicators += f"⚔️"
    if not indicators == "":
        print(f"\033[16;63H{ityped} {bold}{underline}{itemcolour}{item.name}{reset}{x7} ({type_label} → {reset}{indicators}{reset}{x7}){reset}")
    # if no indicators, don't show any, neither the arrow
    if indicators == "":
        print(f"\033[16;63H{ityped} {bold}{underline}{itemcolour}{item.name}{reset}{x7} ({type_label}){reset}")
    if game.sel == "Weapons":
        item.actual_atk = get_actual_atk()
        print(f"\033[24;66H❇️ {xa}{bold}{format_number(item.actual_atk)}{unbold} ATK")
        # if item.atkcrit can also be an int (0 after decimal point), convert to int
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
        
        ability = item.ability if item.ability and item.ability.strip() else "None"
        print(f"\033[26;63H🍹 {bold}{xf}Combat ability:{reset}")
        print(f"\033[27;64H› {xf}{ability}")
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
        ability = item.ability if item.ability and item.ability.strip() else "None"
        description = item.description if item.description and item.description.strip() else "None"
        print(f"\033[26;63H🍹 {bold}{xf}Combat ability:{reset}")
        print(f"\033[27;64H› {xf}{ability}")
        print(f"\033[31;63H📜{xlorange} {description}\033[0m")
    # finally, call function to display item ability specials, if applicable
    get_specials(item.name)
    comparison = equipped_item_comparison(d.currsel, game.sel)
    if comparison:
        move(29, 63)
        print(f"{xf}{comparison[:47]:<47}{reset}", end="")
