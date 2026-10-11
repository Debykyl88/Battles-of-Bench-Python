"""Complete Settings navigation, rendering, editing actions and search interface."""
from Scripts.functions import PROJECT_ROOT, RGB
from Scripts.Settings.schema import CATEGORY_DESCRIPTIONS
from Scripts.Settings.schema import CATEGORY_ICONS
from Scripts.Settings.schema import CATEGORY_NAMES
from Scripts.Settings.schema import (
    SETTINGS_PAGES, BATTLE_CATEGORY, CONTROLS_CATEGORY, SOUND_CATEGORY, CATEGORY_SOUNDS,
)
from Scripts.Settings.text import SIMPLE_DESCRIPTIONS
from Scripts.Settings.editor import back_button_contains
from Scripts.Settings.editor import boolean_control_contains
from Scripts.Settings.editor import category_index_at
from Scripts.save_backups import create_backup
from Scripts.Settings.search import find_settings
from Scripts.Settings.editor import format_setting_value
from Scripts.console_input import key
from Scripts.Settings.editor import setting_index_at
from Scripts.Settings.editor import setting_is_off
from Scripts.Settings.editor import slider_step_count
import sys
from Scripts.console_input import terminal_background
import time
from Scripts.Settings.editor import volume_slider_parts
from Scripts.Settings.editor import volume_value_at_mouse




def simple_text(text, short_text):
    from Scripts.functions import setting

    return short_text if setting.simplify_tutorials else text


def setting_description(item):
    from Scripts.functions import setting

    if setting.simplify_tutorials:
        return SIMPLE_DESCRIPTIONS.get(item["attr"], item["description"])
    return item["description"]


def settings():
    from Scripts.functions import (
        bold, cls, d, game, move, reset, setting, settings_editor, unbold, x1, x7, xb, xc,
        xlred,
    )


    d.settings_difficulty_value = setting.battle_difficulty
    d.settings_extreme_started = None
    d.settings_value_texts = {}
    d.settings_value_changes = {}
    d.settings_audio_test_until = 0
    d.settings_unavailable_until = 0
    d.settings_selection = "category"
    d.settings_cursor = 1
    d.settings_category = 1
    d.settings_category_scroll = 0
    d.settings_category_manual_scroll = False
    d.settings_category_scrollbar_dragging = False
    d.settings_edit_flash = False
    d.settings_slider_dragging = False
    d.settings_scrollbar_dragging = False
    d.settings_click_sound = False
    d.settings_hover_attr = None
    d.settings_scroll = 0
    d.settings_manual_scroll = False
    settings_editor.clear()
    cls()
    move(1,1)
    print(f"""
#3{x1}                  ╭────────────────────────╮
#4{x1}                  ╭────────────────────────╮
#3{x1}                  │   {reset}{xb}⚙ {bold} Options & info {reset}{x1}   │
#4{x1}                  │   {reset}{xb}⚙ {bold} Options & info {reset}{x1}   │
#3{x1}                  ╰────────────────────────╯
#4{x1}                  ╰────────────────────────╯{x7}
╭───────────────────┬────────────────────────────────────────────────────────────────────────────────────────────────────────╮
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   │                                                                                                        │
│                   ├──────────────────────────────────────────────────────────────────────────┬─────────────────────────────┤
{xlred}│                   {x7}│                                                                          │                             │
{xlred}│  {xc}{bold} Back to house  {unbold} {xlred}{x7}│{x7}                                                                          │                             │
{xlred}│  {xc}[press {bold}{setting.back.upper()}{unbold} | {bold}ESC{unbold}]  {xlred}{x7}│{x7}                                                                          │                             │
{xlred}│                   {x7}│{x7}                                                                          │                             │
{xlred}╰───────────────────{x7}┴{x7}──────────────────────────────────────────────────────────────────────────┴─────────────────────────────╯
""".strip(),end="",flush=True)
    
    game.goto = settings2
    return


def run_settings_action(item):
    from Scripts.functions import (
        blank, d, draw_box_text, getx, reset, setting, settings_editor, sound, xf,
    )


    settings_editor.clear()
    blank(32, 23, 35, 94)
    if item["attr"] == "reset_settings":
        draw_box_text(f"{xf}Wipe your settings and key binds? Type YES if you're sure.{reset}", 32, 23, 33, 94)
        answer = getx(34, 23, prompt="Confirm: ", max_len=3, allow_none=True)
        if (answer or "").strip().lower() != "yes":
            settings_editor.message = "Reset cancelled."
            return
        setting.reset()
        setting.inventory_last_selections = {}
        d.settings_value_texts = {}
        d.settings_value_changes = {}
        settings_editor.message = "All settings reset to defaults."
        sound("REFRESH_AUDIO")
        sound("map_switch3")
    elif item["attr"] == "manual_backup":
        draw_box_text(f"{xf}Give this backup a name, or leave it blank.{reset}", 32, 23, 33, 94)
        name = getx(34, 23, prompt="Name: ", max_len=55, allow_none=True)
        try:
            create_backup(PROJECT_ROOT, name=name or "", manual=True)
        except OSError as error:
            settings_editor.message = f"Backup failed: {error}"
            sound("error2")
            return
        settings_editor.message = "Backup saved!"
        sound("map_switch2")


def open_settings_search():
    from Scripts.functions import (
        animation_sleep, animations_enabled, d, game, move, reset, rgb, settings_editor,
        unbold, x7,
    )


    if settings_editor.active:
        settings_editor.commit()
    settings_editor.clear()
    if d.settings_selection == "setting":
        d.settings_search_return = (d.settings_category, d.settings_cursor, d.settings_scroll, "setting")
    else:
        d.settings_search_return = getattr(d, "settings_last_visited", (d.settings_category, d.settings_cursor, d.settings_scroll, "setting"))
    d.settings_search_return_manual_scroll = getattr(d, "settings_manual_scroll", False)
    d.settings_slider_dragging = False
    d.settings_scrollbar_dragging = False
    d.settings_category_scrollbar_dragging = False
    if not hasattr(d, "settings_search_query"):
        d.settings_search_query = ""
        d.settings_search_caret = 0
        d.settings_search_focus = 0
        d.settings_search_scroll = 0

    # fade the tabs, leave the sidebar where it was
    first = getattr(d, "settings_category_scroll", 0)
    steps = 5 if animations_enabled() else 1
    for step in range(steps):
        # finish at x7, keep the same gray as the other tabs
        shade = round(186 + (148 - 186) * (step + 1) / steps)
        color = x7 if step == steps - 1 else rgb(shade, shade, shade)
        for index in range(6):
            category = first + index
            if category >= len(CATEGORY_NAMES):
                break
            label = CATEGORY_ICONS[category] + " " + CATEGORY_NAMES[category]
            row = 8 + index * 4
            for offset, text in ((0, " " * 19), (1, f"{label:^19}"), (2, " " * 19)):
                move(row + offset, 1)
                print(f"{reset}{unbold}{color}│{text}│{reset}", end="")
            # same divider as normal settings; the footer shares this frame
            move(row + 3, 1)
            ending = "┼" if index == 5 else "┤"
            print(f"{x7}├{'─' * 19}{ending}{reset}", end="")
        sys.stdout.flush()
        if steps > 1:
            animation_sleep(0.025)
    game.goto = settings_search


def settings_search_visit(category, index):
    # open the tab, highlight the result without toggling it
    from Scripts.functions import cursor, d, game, settings_editor, sound


    cursor(False)
    settings_editor.clear()
    d.settings_hover_attr = None
    d.settings_category = category + 1
    d.settings_category_manual_scroll = False
    d.settings_selection = "setting"
    d.settings_cursor = index + 1
    d.settings_scroll = max(0, index - 3)
    d.settings_manual_scroll = False
    sound("map_right")
    game.goto = settings2


def settings_search():
    from Scripts.functions import (
        blank, bold, cursor, d, draw_box_text, game, move, pad_visible, reset, setting,
        unbold, x7, xa, xc, xf, xlorange, xlred, xlyellow,
    )


    # prepare the search page
    col = 23
    width = 100
    result_count = 6
    input_col = col + 10
    input_width = width - 12
    query = d.settings_search_query
    caret = min(len(query), d.settings_search_caret)
    focus = d.settings_search_focus
    scroll = d.settings_search_scroll

    try:
        # handle search input
        while True:
            results = find_settings(query)
            focus = max(0, min(focus, len(results)))
            max_scroll = max(0, len(results) - result_count)
            scroll = max(0, min(scroll, max_scroll))
            if focus > 0:
                if focus - 1 < scroll:
                    scroll = focus - 1
                elif focus - 1 >= scroll + result_count:
                    scroll = focus - result_count
            visible = results[scroll:scroll + result_count]

            # keep this window for the next Ctrl/Cmd+F
            d.settings_search_query = query
            d.settings_search_caret = caret
            d.settings_search_focus = focus
            d.settings_search_scroll = scroll
            cursor(False)
            # stop before the outer border, draw it back if search cleared it
            blank(8, col, 30, col + width + 2)
            for row in range(8, 31):
                move(row, col + width + 3)
                print(f"{x7}│{reset}", end="")
            blank(32, col, 35, 94)
            move(33, 2)
            print(f"{xc}{bold}{'Back to settings':^19}{reset}", end="")
            move(34, 2)
            back_hint = "[click | Esc]" if setting.mouse_controls else "[Esc]"
            print(f"{xc}{back_hint:^19}{reset}", end="")

            # query field, same size as a setting
            color = xlyellow if focus == 0 else x7
            move(8, col)
            print(f"{color}╭{'─' * width}╮{reset}", end="")
            move(9, col)
            print(f"{color}│{reset} {xf}Search: {reset}", end="")
            # slide the text when the cursor reaches the edge
            text_start = max(0, caret - input_width + 1)
            text = query[text_start:text_start + input_width]
            move(9, input_col)
            print(f"{xf}{pad_visible(text, input_width)}{reset}", end="")
            move(9, col + width + 1)
            print(f"{color}│{reset}", end="")
            move(10, col)
            print(f"{color}╰{'─' * width}╯{reset}", end="")

            # top matches below, use gray boxes for all of them
            for index, result in enumerate(visible):
                score, category, setting_index, item = result
                selected = focus == scroll + index + 1
                row = 11 + index * 3
                move(row, col)
                print(f"{x7}╭{'─' * width}╮{reset}", end="")
                move(row + 1, col)
                print(f"{x7}│{reset}", end="")
                move(row + 1, col + 2)
                prefix = "→ " if selected else "  "
                name_color = xa if selected else xf
                print(f"{name_color}{bold if selected else unbold}{prefix}{item['name']}{reset}", end="")
                category_name = CATEGORY_ICONS[category] + " " + CATEGORY_NAMES[category]
                move(row + 1, col + width - len(category_name))
                print(f"{x7}{category_name}{reset}", end="")
                move(row + 1, col + width + 1)
                print(f"{x7}│{reset}", end="")
                move(row + 2, col)
                print(f"{x7}╰{'─' * width}╯{reset}", end="")

            if not results:
                message = "Nothing found yet — try a different word!" if query.strip() else "Looking for something? Try a name, an effect, or whatever you remember!"
                draw_box_text(f"{x7}{message}{reset}", 12, col + 2, 14, col + width - 2)
            if len(results) > result_count:
                move(30, col + 2)
                print(f"{x7}{scroll + 1}–{scroll + len(visible)} of {len(results)} results{reset}", end="")

            if focus > 0:
                item = results[focus - 1][3]
                title = item['name']
                description = setting_description(item)
            else:
                title = "What would you like to change?"
                description = "Type whatever comes to mind — it doesn't have to be the exact name! Use ↑/↓ to pick a result, then ⏎ or click to open it."
            move(32, col)
            print(f"{xlorange}{bold}{title}{reset}", end="")
            draw_box_text(f"{xf}{unbold}{description}{reset}", 33, col, 34, 94)
            hint = "Want to start over? Esc clears your search." if query else "All done? Esc takes you back to where you left off."
            draw_box_text(f"{x7}{hint}{reset}", 35, col, 35, 94)
            help_lines = [("←/→", "move text cursor"), ("↑/↓", "choose result"), ("⏎", "open result"), ("Esc", "clear / return")]
            for index, (control, action) in enumerate(help_lines):
                move(32 + index, 96)
                line = f"{xlyellow}{bold}{control}{unbold}{x7} - {xf}{action}"
                print(f"{reset}{x7}│ {reset}", end="")
                draw_box_text(line, 32 + index, 98, 32 + index, 124)
                move(32 + index, 125)
                print(f"{reset}{x7} │{reset}", end="")
            move(36, 1)
            print(f"{xlred}╰{'─' * 19}{x7}┴{reset}", end="")

            if focus == 0:
                move(9, input_col + caret - text_start)
                cursor(True)
            sys.stdout.flush()
            k = key(mouse=setting.mouse_controls, shortcuts=True)
            if isinstance(k, dict):
                if k.get("event") == "wheel" and results:
                    if k.get("delta", 0) > 0:
                        focus = max(0, focus - 1)
                    else:
                        focus = min(len(results), focus + 1)
                    continue
                if k.get("event") != "down" or k.get("button") != "left":
                    continue
                if back_button_contains(k["x"], k["y"]):
                    category, selected, position, selection = d.settings_search_return
                    d.settings_category = category
                    d.settings_cursor = selected
                    d.settings_scroll = position
                    d.settings_manual_scroll = getattr(d, "settings_search_return_manual_scroll", False)
                    d.settings_selection = selection
                    d.settings_category_manual_scroll = False
                    d.settings_hover_attr = None
                    game.goto = settings2
                    return
                if col - 1 <= k.get("x", -1) <= col + width and 7 <= k.get("y", -1) <= 9:
                    focus = 0
                    caret = max(0, min(len(query), text_start + k["x"] + 1 - input_col))
                    continue
                index = setting_index_at(k["x"], k["y"], len(visible), col, 11, width, 3)
                if index is not None:
                    focus = scroll + index + 1
                    d.settings_search_focus = focus
                    category = visible[index][1]
                    setting_index = visible[index][2]
                    settings_search_visit(category, setting_index)
                    return
                continue

            if k in ("ctrl/f", "cmd/f", "command/f", "super/f", "meta/f"):
                focus = 0
            elif k == "esc":
                if query:
                    query = ""
                    caret = 0
                    focus = 0
                    scroll = 0
                else:
                    category, selected, position, selection = d.settings_search_return
                    d.settings_category = category
                    d.settings_cursor = selected
                    d.settings_scroll = position
                    d.settings_manual_scroll = getattr(d, "settings_search_return_manual_scroll", False)
                    d.settings_selection = selection
                    d.settings_category_manual_scroll = False
                    d.settings_hover_attr = None
                    game.goto = settings2
                    return
            elif k == "down":
                focus = min(len(results), focus + 1)
            elif k == "up":
                focus = max(0, focus - 1)
            elif k == "enter":
                if focus > 0:
                    settings_search_visit(results[focus - 1][1], results[focus - 1][2])
                    return
            elif focus == 0:
                changed = False
                if k == "left":
                    caret = max(0, caret - 1)
                elif k == "right":
                    caret = min(len(query), caret + 1)
                elif k == "home":
                    caret = 0
                elif k == "end":
                    caret = len(query)
                elif k == "backspace" and caret > 0:
                    query = query[:caret - 1] + query[caret:]
                    caret -= 1
                    changed = True
                elif k == "delete" and caret < len(query):
                    query = query[:caret] + query[caret + 1:]
                    changed = True
                else:
                    text = " " if k == "space" else k
                    if len(text) == 1 and text.isprintable() and len(query) < 256:
                        query = query[:caret] + text + query[caret:]
                        caret += 1
                        changed = True
                if changed:
                    scroll = 0
    finally:
        cursor(False)


def settings2():

    from Scripts.Screens.house import house
    from Scripts.functions import (
        animation_rate, animations_enabled, bind, blank, bold, d, draw_box_text, flipboard,
        game, menu_navigation_key, move, rainbow, reset, rgb, setting, settings_editor, shine,
        sound, unbold, visible_len, x3, x7, x8, xa, xc, xf, xlorange, xlred, xlyellow,
    )


    # prepare the settings page
    category_height = 4
    category_view_size = 6
    category_track_height = category_view_size * category_height - 1
    category_scrollbar_col = 21
    category_max_scroll = max(0, len(CATEGORY_NAMES) - category_view_size)
    # prepare category names with their icons
    CATEGORY_LABELS = []
    for icon, name in zip(CATEGORY_ICONS, CATEGORY_NAMES):
        label = icon + " " + name
        CATEGORY_LABELS.append(f"{label:^19}")
    d.settings_category_scroll = max(0, min(getattr(d, "settings_category_scroll", 0), category_max_scroll))
    if not getattr(d, "settings_category_manual_scroll", False):
        focused_index = d.settings_category - 1
        if focused_index < d.settings_category_scroll:
            d.settings_category_scroll = focused_index
        elif focused_index >= d.settings_category_scroll + category_view_size:
            d.settings_category_scroll = focused_index - category_view_size + 1
    visible_categories = CATEGORY_LABELS[d.settings_category_scroll:d.settings_category_scroll + category_view_size]
    for local_index, label in enumerate(visible_categories):
        selected = d.settings_category == d.settings_category_scroll + local_index + 1
        if selected and d.settings_selection == "category":
            color = rgb(186, 243, 219)
        elif selected:
            color = x3
        else:
            color = x7
        style = bold if selected else unbold
        top = 8 + local_index * category_height
        for row, text in ((top, " " * 19), (top + 1, label), (top + 2, " " * 19)):
            move(row, 1)
            print(f"{reset}{color}{style}│{text}│{reset}", end="")
        move(top + 3, 1)
        print(f"{reset}{x7}├{'─' * 19}{'┼' if local_index == category_view_size - 1 else '┤'}{reset}", end="")
    category_thumb_height = max(2, round(category_track_height * category_view_size / len(CATEGORY_NAMES)))
    category_thumb_travel = category_track_height - category_thumb_height
    category_thumb_offset = round(category_thumb_travel * d.settings_category_scroll / max(1, category_max_scroll))
    for index in range(category_track_height):
        move(8 + index, category_scrollbar_col)
        thumb = category_thumb_offset <= index < category_thumb_offset + category_thumb_height
        print(f"{xlorange}{bold}┃{reset}" if thumb else f"{x8}{unbold}│{reset}", end="")

    page_list = SETTINGS_PAGES
    max_settings = [len(p) for p in page_list] # max settings per category
    max_settings[SOUND_CATEGORY - 1] += 1  # Test audio is a button, but participates in navigation.

    

    page = page_list[d.settings_category - 1]

    SETTINGS_COL = 23
    SETTINGS_ROW = 8
    BOX_WIDTH = 100
    BOX_HEIGHT = 3
    SETTINGS_VIEW_SIZE = 7
    SETTINGS_SCROLLBAR_COL = SETTINGS_COL + BOX_WIDTH + 2
    SLIDER_DISPLAYS = (
        "volume",
        "animation_speed",
        "duration",
        "difficulty",
        "victory_celebration",
        "number",
    )
    CATEGORY_SELECTED_RGB = (186, 243, 219)
    scroll_item_count = len(page) + (1 if d.settings_category == SOUND_CATEGORY else 0)
    d.settings_cursor = max(1, min(d.settings_cursor, scroll_item_count))
    max_scroll = max(0, scroll_item_count - SETTINGS_VIEW_SIZE)
    d.settings_scroll = max(0, min(getattr(d, "settings_scroll", 0), max_scroll))
    if d.settings_selection == "setting" and not getattr(d, "settings_manual_scroll", False):
        cursor_index = d.settings_cursor - 1
        if cursor_index < d.settings_scroll:
            d.settings_scroll = cursor_index
        elif cursor_index >= d.settings_scroll + SETTINGS_VIEW_SIZE:
            d.settings_scroll = cursor_index - SETTINGS_VIEW_SIZE + 1
    visible_page = page[
        d.settings_scroll:d.settings_scroll + SETTINGS_VIEW_SIZE
    ]
    focused_visible = d.settings_scroll <= d.settings_cursor - 1 < d.settings_scroll + SETTINGS_VIEW_SIZE
    test_audio_visible = (
        d.settings_category == SOUND_CATEGORY
        and d.settings_scroll == max_scroll
        and len(visible_page) < SETTINGS_VIEW_SIZE
    )
    if d.settings_selection == "setting":
        d.settings_last_visited = (d.settings_category, d.settings_cursor, d.settings_scroll, "setting")
    test_audio_row = SETTINGS_ROW + len(visible_page) * BOX_HEIGHT
    category_focused = d.settings_selection == "category"
    visually_editing = (
        settings_editor.active
        and not getattr(d, "settings_slider_dragging", False)
    )

    slider_label_width = 3
    for slider_item in page:
        if slider_item["type"] != "slider":
            continue
        for index in range(slider_step_count(slider_item) + 1):
            possible = slider_item["min"] + index * slider_item.get("step", 1)
            if isinstance(possible, float):
                possible = round(possible, 6)
            slider_label_width = max(slider_label_width, len(format_setting_value(slider_item, possible)))

    def draw_description_line(row, text, color=xf, strong=False):
        text = str(text).replace("\n", " ")
        if len(text) > 72:
            text = text[:69].rstrip() + "..."
        move(row, 23)
        print(f"{reset}{color}{bold if strong else unbold}{text:<72}{reset}", end="")

    def inventory_sort_order_label(value):
        sorting = getattr(setting, "inventory_sorting", "Name")
        if not getattr(setting, "sort_items_automatically", True):
            return "Sorting off"
        labels = {
            "Level": {
                "Ascending": "Lowest first",
                "Descending": "Highest first",
            },
            "Name": {
                "Ascending": "A to Z",
                "Descending": "Z to A",
            },
            "Rarity": {
                "Ascending": "Common first",
                "Descending": "Divine first",
            },
        }
        return labels.get(sorting, {}).get(value, str(value))

    def choice_options(item):
        options = []
        for choice in item.get("choices", []):
            if item["attr"] == "inventory_sort_order":
                label = inventory_sort_order_label(choice)
            else:
                label = format_setting_value(item, choice)
            options.append((choice, label))
        return options

    def choice_regions(item):
        options = choice_options(item)
        start = SETTINGS_COL + BOX_WIDTH - (sum(len(label) + 2 for _, label in options) + max(0, len(options) - 1))
        regions = []
        for choice, label in options:
            regions.append((choice, label, start - 1, len(label)))
            start += len(label) + 3
        return regions

    def unavailable_active(item):
        return item["attr"] == getattr(d, "settings_unavailable_attr", None) and time.monotonic() < getattr(d, "settings_unavailable_until", 0)

    def show_unavailable(item):
        d.settings_unavailable_attr = item["attr"]
        d.settings_unavailable_until = time.monotonic() + 0.8
        if settings_editor.active:
            settings_editor.commit()
        settings_editor.clear()
        settings_editor.message = "Coming soon!"
        sound("error2")

    def extreme_animating():
        started = getattr(d, "settings_extreme_started", None)
        return (
            d.settings_category == BATTLE_CATEGORY
            and started is not None
            and animations_enabled()
            and getattr(setting, "flipboard_animations", True)
            and (time.monotonic() - started) * animation_rate() < 0.45
        )

    def animated_setting_value(item, label, color, selected=False):
        if not hasattr(d, "settings_value_texts"):
            d.settings_value_texts = {}
            d.settings_value_changes = {}
        attr = item["attr"]
        old = d.settings_value_texts.get(attr, label)
        d.settings_value_texts[attr] = label
        # on/off and numbers should never flipboard in settings
        can_flip = (
            animations_enabled()
            and getattr(setting, "flipboard_animations", True)
            and item["type"] != "bool"
            and label.strip().casefold() not in {"on", "off", "off / on"}
            and not any(char.isdigit() for char in label + old)
        )
        if old != label:
            if can_flip and label != "[press a key]":
                duration = 0.42 if item["type"] == "keybind" else 0.22
                d.settings_value_changes[attr] = (old, label, time.monotonic(), duration)
            else:
                d.settings_value_changes.pop(attr, None)
        change = d.settings_value_changes.get(attr)
        if change is None or not can_flip:
            d.settings_value_changes.pop(attr, None)
            if label == "[press a key]":
                return f"{reset}{rgb(255, 255, 255)}{label}{reset}", len(label)
            return f"{reset}{color}{bold if selected else ''}{label}{reset}", len(label)
        old, label, started, duration = change
        offset = min(1, (time.monotonic() - started) * animation_rate() / duration)
        width = max(len(old), len(label))
        if offset >= 1:
            d.settings_value_changes.pop(attr, None)
            return f"{color}{bold if selected else ''}{label.rjust(width)}{reset}", width
        if item["type"] == "keybind" and old == "[press a key]":
            old = old.rjust(width)
            prefix = old[:-len(label)]
            prefix = "".join(" " if offset * 1.6 - index / max(1, len(prefix) - 1) >= 0.6 else char for index, char in enumerate(prefix))
            background = terminal_background()
            faded = shine(prefix, offset=offset, color=background if background is not None else (128, 128, 128), start_color=(255, 255, 255), fade_out=True)
            ending = flipboard(label, offset=offset, color=(255, 255, 255), start_text=old[-len(label):], quick=True)
            return reset + faded + ending, width
        if old.endswith(" first") and label.endswith(" first"):
            prefix = flipboard(label[:-6].rjust(width - 6), offset=offset, color=color, bold=selected, start_text=old[:-6].rjust(width - 6), quick=True)
            return prefix + f"{color}{bold if selected else ''} first{reset}", width
        return flipboard(label.rjust(width), offset=offset, color=color, bold=selected, start_text=old.rjust(width), quick=item.get("display") != "victory_celebration"), width

    def value_animations_active():
        return any(
            item["attr"] in getattr(d, "settings_value_changes", {})
            for item in visible_page
        )

    def audio_test_active():
        return test_audio_visible and time.monotonic() < getattr(d, "settings_audio_test_until", 0)

    def draw_slider_setting_value(item, raw_value, row, selected, flash=False):
        before_dot, dot, after_dot, _ = volume_slider_parts(item, raw_value)
        label_width = slider_label_width
        formatted_value = format_setting_value(item, raw_value)
        label = f"{formatted_value:>{label_width}}"
        slider_width = slider_step_count(item) + 1 + 1 + label_width
        move(row + 1, SETTINGS_COL + BOX_WIDTH - slider_width)
        state_color = (
            xlred
            if flash or setting_is_off(item, raw_value)
            else xa
        )
        if item.get("display") == "volume" and not flash:
            # blend the volume tip from red to blue
            minimum = item.get("min", 0)
            span = max(1, item.get("max", 10) - minimum)
            position = max(0.0, min(1.0, (raw_value - minimum) / span)) * 4
            colors = ((255, 71, 76), (255, 163, 98), (255, 202, 102),
                      (70, 198, 107), (59, 149, 219))
            index = min(3, int(position))
            fraction = position - index
            state_color = rgb(*(round(a + (b - a) * fraction)
                                for a, b in zip(colors[index], colors[index + 1])))
        label_style = f"{state_color}{bold}" if selected else xf
        if item.get("display") == "difficulty":
            previous = getattr(d, "settings_difficulty_value", raw_value)
            if raw_value != previous:
                d.settings_extreme_started = time.monotonic() if raw_value == 3 else None
            d.settings_difficulty_value = raw_value
            if raw_value == 3:
                if hasattr(d, "settings_value_texts"):
                    d.settings_value_texts[item["attr"]] = label
                    d.settings_value_changes.pop(item["attr"], None)
                started = getattr(d, "settings_extreme_started", None)
                offset = 1 if started is None else min(1, (time.monotonic() - started) * animation_rate() / 0.45)
                label_style = ""
                label = unbold + flipboard(label, offset=offset, color=xlred, bold=False, start_text="Hard".rjust(label_width))
                if offset >= 1:
                    d.settings_extreme_started = None
            else:
                label, _ = animated_setting_value(item, label, state_color if selected else xf, selected)
        else:
            label, _ = animated_setting_value(item, label, state_color if selected else xf, selected)
        print(
            f"{x8}{before_dot}{state_color}{dot}{x8}{after_dot} "
            f"{label_style}{label}{reset}",
            end="",
            flush=True,
        )

    preview_attrs = {"text_shine", "rainbow_text", "flipboard_animations", "animation_speed"}

    def name_preview_active(item):
        selected = d.settings_selection == "setting" and d.settings_cursor - 1 == page.index(item)
        return item["attr"] in preview_attrs and (selected or item["attr"] == getattr(d, "settings_hover_attr", None))

    def draw_setting_name(item, row, selected=False, editing=False, flash=False, locked=False):
        move(row + 1, SETTINGS_COL + 2)
        prefix = "✎ " if editing else "→ " if selected else ""
        color = xlred if flash else x7 if locked else xlyellow if editing else xa if selected else xf
        name = f"{color}{bold if selected or editing else unbold}{item['name']}{reset}"
        if not flash and not locked and name_preview_active(item):
            # preview the effect on its name, leave on/off and numbers alone
            offset = time.monotonic()
            if item["attr"] == "rainbow_text":
                name = rainbow(item["name"], offset=offset * 0.3, bold=True, preview=True)
            elif item["attr"] == "flipboard_animations":
                offset = (offset * animation_rate()) % 2
                name = flipboard(item["name"], offset=min(1, offset), color=(186, 243, 219), bold=True, preview=True)
            else:
                rate = animation_rate()
                if item["attr"] == "animation_speed" and settings_editor.active and settings_editor.item is item:
                    rate = settings_editor.value
                name = shine(item["name"], offset=offset * 0.65, color=(186, 243, 219), bold=True, preview=True, speed=rate)
        elif editing and not flash:
            name = shine(item["name"], offset=(time.monotonic() * 0.65) % 1, color=(255, 202, 102), bold=True)
        lock_icon = "🔒 " if locked and selected else ""
        print(f"{color}{prefix}{lock_icon}{name}{reset}" + "  ", end="", flush=True)


    def play_boolean_toggle_sound(value):
        sound("map_switch2" if value else "map_switch3")

    def setting_value_contains(x, item, value):
        if item.get("display") in SLIDER_DISPLAYS:
            label_width = slider_label_width
            width = slider_step_count(item) + 2 + label_width
        elif item["type"] == "bool":
            return boolean_control_contains(x, SETTINGS_COL, BOX_WIDTH, slider_label_width)
        elif item["type"] == "choice":
            return any(left <= x < left + width + 2 for _, _, left, width in choice_regions(item))
        else:
            display_value = format_setting_value(item, value)
            if item["attr"] == "inventory_sort_order":
                display_value = inventory_sort_order_label(value)
            width = max(3, len(str(display_value)))
        return x >= SETTINGS_COL + BOX_WIDTH - width - 1

    def draw_setting_value(item, raw_value, value, row, is_selected, is_editing, is_edit_flash, is_locked):
        if is_locked or item.get("disabled"):
            getattr(d, "settings_value_changes", {}).pop(item["attr"], None)
        if is_locked:
            value = f"🔒 {value}"
            move(row + 1, SETTINGS_COL + BOX_WIDTH - len(value) - 1)
            print(f"{x7}{bold if is_selected else ''}{value}{reset}", end="")
        elif item.get("disabled"):
            active = unavailable_active(item)
            value = "Coming soon!" if active else "Coming soon"
            move(row + 1, SETTINGS_COL + BOX_WIDTH - 12)
            print(f"{xlyellow if active else x7}{bold if active else ''}{value:>12}{reset}", end="", flush=True)
        elif item.get("display") in SLIDER_DISPLAYS:
            draw_slider_setting_value(
                item,
                raw_value,
                row,
                selected=is_selected,
                flash=is_edit_flash,
            )
        elif item["type"] == "bool":
            before_dot, dot, after_dot, label = ("──", "●", "", "On") if raw_value else ("", "●", "──", "Off")
            label = f"{label:>{slider_label_width}}"
            slider_width = 3 + 1 + slider_label_width
            move(row + 1, SETTINGS_COL + BOX_WIDTH - slider_width)
            state_color = (
                xlred
                if is_edit_flash or setting_is_off(item, raw_value)
                else xa
            )
            label_style = f"{state_color}{bold}" if is_selected else xf
            label, _ = animated_setting_value(item, label, state_color if is_selected else xf, is_selected)
            print(
                f"{x8}{before_dot}{state_color}{dot}{x8}{after_dot} "
                f"{label_style}{label}{reset}",
                end="",
                flush=True,
            )
        elif item["type"] == "choice":
            getattr(d, "settings_value_changes", {}).pop(item["attr"], None)
            for choice, label, left, width in choice_regions(item):
                move(row + 1, left + 1)
                color = xa if choice == raw_value else x7
                print(f"{reset}{color}{bold if choice == raw_value and is_selected else ''}[{label}]{reset}", end="", flush=True)
        else:
            value_color = xlred if is_edit_flash else xa if is_selected else xf
            rendered, width = animated_setting_value(item, value, value_color, is_selected and not is_editing)
            move(row + 1, SETTINGS_COL + BOX_WIDTH - width)
            print(rendered, end="", flush=True)


    # blanks from top left to bottom right (row, col style)
    blank(SETTINGS_ROW, SETTINGS_COL,  30, SETTINGS_COL + BOX_WIDTH + 2)
    
    for visible_index, item in enumerate(visible_page):
        item_index = d.settings_scroll + visible_index

        try:
            obj = setting

            value = getattr(obj, item["attr"], item.get("default"))
        except Exception as e:
            move(10, 40)
            print(f"ERROR: {e}", end="")
            return

        if (
            settings_editor.active
            and item_index == d.settings_cursor - 1
            and settings_editor.item is item
        ):
            value = settings_editor.value
        is_locked = setting.setting_is_locked(item["attr"])
        if is_locked:
            value = setting.effective_setting(item["attr"])
        raw_value = value
        value = format_setting_value(item, value)
        if (
            is_locked
            and item["attr"] in {"inventory_sorting", "inventory_sort_order"}
        ):
            value = "Sorting off"
        if item["attr"] == "inventory_sort_order":
            value = inventory_sort_order_label(raw_value)

        row = SETTINGS_ROW + visible_index * BOX_HEIGHT
        is_selected = (
            item_index == d.settings_cursor - 1
            and d.settings_selection == "setting"
        )
        is_editing = is_selected and (visually_editing or unavailable_active(item))
        is_edit_flash = is_editing and getattr(d, "settings_edit_flash", False)
        edit_border_color = xc if is_edit_flash else xlyellow

        # Top
        print(reset, end="")
        move(row, SETTINGS_COL)
        if is_editing:
            print(f"{edit_border_color}{bold}╔" + "═" * BOX_WIDTH + f"╗{reset}", end="")
        elif is_selected:
            print(f"{RGB}186;243;219m╭" + "─" * BOX_WIDTH + "╮", end="")
        else:
            print("╭" + "─" * BOX_WIDTH + "╮", end="")

        # Middle
        move(row + 1, SETTINGS_COL)
        if is_editing:
            print(f"{edit_border_color}{bold}║{reset}", end="")
        elif is_selected:
            print(f"{RGB}186;243;219m│", end="")
        else:
            print("│", end="")

        move(row + 1, SETTINGS_COL + 2)

        draw_setting_name(item, row, selected=is_selected, editing=is_editing, flash=is_edit_flash, locked=is_locked)

        if is_editing and item["type"] == "keybind":
            value = "[press a key]"
        value = str(value)
        draw_setting_value(item, raw_value, value, row, is_selected, is_editing, is_edit_flash, is_locked)

        move(row + 1, SETTINGS_COL + BOX_WIDTH + 1)
        if is_editing:
            print(f"{edit_border_color}{bold}║{reset}", end="")
        elif is_selected:
            print(f"{RGB}186;243;219m│", end="")
        else:
            print("│", end="")

        # Bottom
        if visible_index != 7:
            move(row + 2, SETTINGS_COL)
            if is_editing:
                print(f"{edit_border_color}{bold}╚" + "═" * BOX_WIDTH + f"╝{reset}", end="")
            elif is_selected:
                print(f"{RGB}186;243;219m╰" + "─" * BOX_WIDTH + "╯", end="")
            else:
                print("╰" + "─" * BOX_WIDTH + "╯", end="")
        if visible_index != len(visible_page) - 1:
            continue

        current_is_test_audio = (
            d.settings_category == SOUND_CATEGORY
            and d.settings_cursor == len(page) + 1
        )
        if current_is_test_audio:
            current = {
                "name": "Test audio",
                "attr": "test_audio",
                "description": "Play the configured audio test sound.",
                "accepted": ["Enter", "Click"],
            }
            current_is_locked = False
        else:
            current = page[d.settings_cursor - 1]
            current_is_locked = setting.setting_is_locked(current["attr"])
        # Description
        blank(32,22, 35,95)
        if d.settings_selection == "setting":
            title = "Editing" if visually_editing else "Currently selected"
            draw_description_line(32, f"{title}: {current['name']}", xlyellow if visually_editing else xlorange, True)
            description = setting_description(current)
            if current_is_locked:
                description = setting.setting_lock_message(current["attr"]) + " " + description
            elif settings_editor.message and not settings_editor.message.startswith("Press a key."):
                message = settings_editor.message
                if d.settings_category == CONTROLS_CATEGORY:
                    for key_item in page:
                        message = message.replace(f"assigned to {key_item['attr']}.", f"assigned to {key_item['name']}.")
                description = message + " " + description
            draw_box_text(f"{reset}{unbold}{xf}{description}{reset}", 33, 23, 34, 94)
            accepted = current["accepted"]
            if current.get("disabled"):
                accepted = "Coming soon"
            elif current_is_locked:
                accepted = "Locked — " + setting.setting_lock_reason(current["attr"])
            elif current.get("type") == "choice":
                accepted = [label for _, label in choice_options(current)]
            if isinstance(accepted, list):
                accepted = " / ".join(accepted)
            accepted = str(accepted).replace("Enter", "⏎")
            draw_box_text(f"{reset}{xa}✓ {bold}Accepted values{unbold}{xa}: {xf}{accepted}{reset}", 35, 23, 35, 94)
        else:
            settings_category = CATEGORY_NAMES
            settings_category_descriptions = CATEGORY_DESCRIPTIONS
            draw_description_line(32, f"Currently selected: {settings_category[d.settings_category - 1]}", xlorange, True)
            draw_box_text(f"{reset}{unbold}{xf}{settings_category_descriptions[d.settings_category - 1]}{reset}", 33, 23, 34, 94)

    def draw_test_audio():
        selected = d.settings_selection == "setting" and d.settings_cursor == len(page) + 1
        active = audio_test_active()
        color = (xlred if setting.disable_audio_completely else xlyellow) if active else RGB + "186;243;219m" if selected else xf
        move(test_audio_row, SETTINGS_COL)
        print(f"{color}{bold if active else ''}╭" + "─" * BOX_WIDTH + f"╮{reset}", end="")
        move(test_audio_row + 1, SETTINGS_COL)
        print(f"{color}│{reset}", end="")
        move(test_audio_row + 1, SETTINGS_COL + 2)
        name = "✓ Test audio" if active else "→ Test audio" if selected else "Test audio"
        print(f"{color}{bold if active or selected else ''}{name.ljust(13)}{reset}", end="")
        status = 'Muted' if active and setting.disable_audio_completely else 'Sound played!' if active else 'Click'
        move(test_audio_row + 1, SETTINGS_COL + BOX_WIDTH - 13)
        print(f"{color}{status:>13}{reset}", end="")
        move(test_audio_row + 1, SETTINGS_COL + BOX_WIDTH + 1)
        print(f"{color}│{reset}", end="")
        move(test_audio_row + 2, SETTINGS_COL)
        print(f"{color}╰" + "─" * BOX_WIDTH + f"╯{reset}", end="", flush=True)

    if test_audio_visible:
        draw_test_audio()

    if scroll_item_count > SETTINGS_VIEW_SIZE:
        track_height = SETTINGS_VIEW_SIZE * BOX_HEIGHT
        thumb_height = max(
            2,
            round(track_height * SETTINGS_VIEW_SIZE / scroll_item_count),
        )
        thumb_offset = round(
            (track_height - thumb_height)
            * d.settings_scroll
            / max(1, max_scroll)
        )
        scrollbar_col = SETTINGS_SCROLLBAR_COL
        for track_index in range(track_height):
            move(SETTINGS_ROW + track_index, scrollbar_col)
            if thumb_offset <= track_index < thumb_offset + thumb_height:
                print(f"{xlorange}{bold}┃{reset}", end="")
            else:
                print(f"{x8}│{reset}", end="")
    else:
        track_height = SETTINGS_VIEW_SIZE * BOX_HEIGHT
        for track_index in range(track_height):
            move(SETTINGS_ROW + track_index, SETTINGS_SCROLLBAR_COL)
            print(" ", end="")

    if visually_editing:
        if settings_editor.item["type"] == "keybind":
            help_lines = [("Key", "use this key"), ("Esc", "cancel"), ("↑/↓", "keep & move"), ("Ctrl/Cmd+F", "search")]
        else:
            help_lines = [("↑/↓", "keep & move"), ("←/→", "change value"), (f"⏎/{bind.back.upper()}", "keep change"), ("Esc", "cancel")]
    elif d.settings_selection == "setting":
        help_lines = [("↑/↓", "switch setting"), ("←/Esc", "categories")]
        action = "see help on left" if current_is_locked else "test audio" if current_is_test_audio else "coming soon" if current.get("disabled") else "run action" if current["type"] == "action" else "toggle switch" if current["type"] == "bool" else "edit setting"
        help_lines.append(("Locked" if current_is_locked else "⏎", action))
        help_lines.append(("Ctrl/Cmd+F", "search"))
    else:
        help_lines = [("↑/↓", "switch category"), ("→", "enter category"), ("⏎", "enter category"), ("Esc", "exit settings")]
    for index, (control, action) in enumerate(help_lines):
        gap = 24 - visible_len(control) - len(action)
        text = f"{xlyellow}{bold}{control}{unbold}{x7} - {xf}{unbold}{action}{" "*gap if gap > 0 else ""}{reset}"
        # keep long controls inside the box, never wrap into the bottom border
        move(32 + index, 96)
        print(f"{reset}{x7}│ {reset}", end="")
        draw_box_text(text, 32 + index, 98, 32 + index, 124)
        move(32 + index, 125)
        print(f"{reset}{x7} │{reset}", end="")
    move(36, 1)
    print(f"{xlred}╰{'─' * 19}{x7}┴{reset}", end="")

    move(33, 2)
    print(f"{reset}{xc}{bold}{'Back to house':^19}{reset}", end="")
    move(34, 2)
    if not setting.mouse_controls:
        back_hint = "[ESC - cancel edit]" if visually_editing else "[ESC twice]" if d.settings_selection == "setting" else f"[{bind.back.upper()} | ESC]"
    else:
        back_hint = "[click to go back]" if visually_editing else "[click | ESC twice]" if d.settings_selection == "setting" else f"[{bind.back.upper()} | ESC]"
    print(f"{reset}{xc}{back_hint:^19}{reset}", end="")

    print("", end="", flush=True)
    if getattr(d, "settings_edit_flash", False):
        d.settings_edit_flash = False
        time.sleep(0.18)
        game.goto = settings2
        return

    # handle settings input
    while True:
            k = key(
                timeout=(
                    0.04
                    if (animations_enabled() and (visually_editing or category_focused or extreme_animating() or value_animations_active() or any(name_preview_active(item) for item in visible_page)))
                    or (test_audio_visible and getattr(d, "settings_audio_test_until", 0))
                    or getattr(d, "settings_unavailable_until", 0)
                    else None
                ),
                mouse=setting.mouse_controls,
                hover=True,
                shortcuts=True,
            )

            if k == "TIMEOUT":
                for index, item in enumerate(visible_page):
                    if name_preview_active(item):
                        selected = d.settings_selection == "setting" and d.settings_cursor - 1 == d.settings_scroll + index
                        editing = visually_editing and selected
                        draw_setting_name(item, SETTINGS_ROW + index * BOX_HEIGHT, selected=selected, editing=editing, locked=setting.setting_is_locked(item["attr"]))
                if getattr(d, "settings_unavailable_until", 0):
                    if time.monotonic() >= d.settings_unavailable_until:
                        d.settings_unavailable_until = 0
                    game.goto = settings2
                    return
                if test_audio_visible and getattr(d, "settings_audio_test_until", 0):
                    draw_test_audio()
                    if not audio_test_active():
                        d.settings_audio_test_until = 0
                if value_animations_active():
                    for index, animated_item in enumerate(visible_page):
                        if animated_item["attr"] not in d.settings_value_changes:
                            continue
                        raw = getattr(setting, animated_item["attr"])
                        editing = settings_editor.active and settings_editor.item is animated_item
                        if editing:
                            raw = settings_editor.value
                        locked = setting.setting_is_locked(animated_item["attr"])
                        if locked:
                            raw = setting.effective_setting(animated_item["attr"])
                        label = format_setting_value(animated_item, raw)
                        if animated_item["attr"] == "inventory_sort_order":
                            label = inventory_sort_order_label(raw)
                        draw_setting_value(animated_item, raw, str(label), SETTINGS_ROW + index * BOX_HEIGHT,
                            d.settings_selection == "setting" and d.settings_cursor - 1 == d.settings_scroll + index,
                            editing, False, locked)
                sys.stdout.flush()
                if d.settings_category == BATTLE_CATEGORY and d.settings_scroll == 0 and getattr(d, "settings_extreme_started", None) is not None:
                    difficulty_item = page[0]
                    difficulty_value = (
                        settings_editor.value
                        if settings_editor.active and settings_editor.item["attr"] == "battle_difficulty"
                        else setting.battle_difficulty
                    )
                    draw_slider_setting_value(
                        difficulty_item, difficulty_value, SETTINGS_ROW,
                        selected=d.settings_selection == "setting" and d.settings_cursor == 1,
                    )
                if visually_editing:
                    if not focused_visible:
                        continue
                    focused_item = page[d.settings_cursor - 1]
                    focused_row = (
                        SETTINGS_ROW
                        + (d.settings_cursor - 1 - d.settings_scroll) * BOX_HEIGHT
                    )
                    draw_setting_name(focused_item, focused_row, selected=True, editing=True)
                    continue
                if category_focused:
                    category_index = d.settings_category - 1
                    if not d.settings_category_scroll <= category_index < d.settings_category_scroll + category_view_size:
                        continue
                    move(9 + (category_index - d.settings_category_scroll) * category_height, 2)
                    label = shine(
                        CATEGORY_LABELS[category_index],
                        offset=(time.monotonic() * 0.65) % 1.0,
                        color=CATEGORY_SELECTED_RGB,
                        bold=True,
                    )
                    print(label, end="", flush=True)
                    continue
                continue

            if isinstance(k, str) and k.lower() in ("ctrl/f", "cmd/f", "command/f", "super/f", "meta/f"):
                open_settings_search()
                return

            if isinstance(k, dict):
                mouse_event = k.get("event")
                if mouse_event == "move":
                    index = setting_index_at(k["x"], k["y"], len(visible_page), SETTINGS_COL, SETTINGS_ROW, BOX_WIDTH, BOX_HEIGHT)
                    hovered = visible_page[index]["attr"] if index is not None else None
                    if hovered != getattr(d, "settings_hover_attr", None):
                        d.settings_hover_attr = hovered
                        game.goto = settings2
                        return
                    continue
                if mouse_event == "up" and k.get("button") == "left":
                    d.settings_category_scrollbar_dragging = False
                    d.settings_scrollbar_dragging = False
                over_category_sidebar = 0 <= k.get("x", -1) <= category_scrollbar_col - 1 and 7 <= k.get("y", -1) < 7 + category_track_height
                if mouse_event == "wheel" and over_category_sidebar:
                    direction = -1 if k.get("delta", 0) > 0 else 1
                    new_scroll = max(0, min(category_max_scroll, d.settings_category_scroll + direction))
                    if new_scroll != d.settings_category_scroll:
                        d.settings_category_scroll = new_scroll
                        d.settings_category_manual_scroll = True
                        sound("map_switch3" if direction < 0 else "map_switch2")
                        game.goto = settings2
                        return
                    continue
                dragging_categories = getattr(d, "settings_category_scrollbar_dragging", False)
                on_category_scrollbar = over_category_sidebar and k.get("x") == category_scrollbar_col - 1
                if k.get("button") == "left" and ((mouse_event == "down" and on_category_scrollbar) or (mouse_event == "drag" and dragging_categories)):
                    position = max(0, min(category_track_height - 1, k["y"] - 7))
                    if mouse_event == "down":
                        on_thumb = category_thumb_offset <= position < category_thumb_offset + category_thumb_height
                        d.settings_category_scrollbar_grab = position - category_thumb_offset if on_thumb else category_thumb_height // 2
                    grab = getattr(d, "settings_category_scrollbar_grab", category_thumb_height // 2)
                    d.settings_category_scroll = max(0, min(category_max_scroll, round((position - grab) * category_max_scroll / max(1, category_thumb_travel))))
                    d.settings_category_manual_scroll = True
                    d.settings_category_scrollbar_dragging = True
                    game.goto = settings2
                    return
                if mouse_event == "down":
                    d.settings_category_scrollbar_dragging = False
                if mouse_event in ("down", "drag") and k.get("button") == "left" and max_scroll and (
                    (mouse_event == "drag" and getattr(d, "settings_scrollbar_dragging", False))
                    or (mouse_event == "down" and k.get("x") == SETTINGS_SCROLLBAR_COL - 1 and SETTINGS_ROW - 1 <= k.get("y", -1) < SETTINGS_ROW - 1 + SETTINGS_VIEW_SIZE * BOX_HEIGHT)
                ):
                    d.settings_slider_dragging = False
                    d.settings_scrollbar_dragging = True
                    position = max(0, min(SETTINGS_VIEW_SIZE * BOX_HEIGHT - 1, k["y"] - SETTINGS_ROW + 1))
                    thumb_travel = track_height - thumb_height
                    if mouse_event == "down":
                        on_thumb = thumb_offset <= position < thumb_offset + thumb_height
                        d.settings_scrollbar_grab = position - thumb_offset if on_thumb else thumb_height // 2
                    grab = getattr(d, "settings_scrollbar_grab", thumb_height // 2)
                    d.settings_scroll = max(0, min(max_scroll, round((position - grab) * max_scroll / max(1, thumb_travel))))
                    d.settings_manual_scroll = True
                    game.goto = settings2
                    return
                if mouse_event == "down":
                    d.settings_scrollbar_dragging = False
                if mouse_event == "drag" and k.get("button") == "left":
                    if getattr(d, "settings_slider_dragging", False) and settings_editor.active:
                        item = settings_editor.item
                        value = volume_value_at_mouse(k["x"], item, SETTINGS_COL, BOX_WIDTH, clamp=True, label_width=slider_label_width)
                        if value != settings_editor.value:
                            settings_editor.set_value(value)
                            row = SETTINGS_ROW + (d.settings_cursor - 1 - d.settings_scroll) * BOX_HEIGHT
                            draw_slider_setting_value(item, value, row, selected=True)
                    continue
                if mouse_event == "wheel" and (getattr(d, "settings_slider_dragging", False) or getattr(d, "settings_scrollbar_dragging", False)):
                    continue
                if (
                    mouse_event == "down"
                    and k.get("button") == "left"
                    and test_audio_visible
                    and SETTINGS_COL - 1 <= k.get("x", -1) <= SETTINGS_COL + BOX_WIDTH
                    and test_audio_row - 1 <= k.get("y", -1) <= test_audio_row + 1
                ):
                    if settings_editor.active:
                        settings_editor.commit()
                        sound("REFRESH_AUDIO")
                    settings_editor.clear()
                    d.settings_slider_dragging = False
                    d.settings_selection = "setting"
                    d.settings_cursor = len(page) + 1
                    d.settings_audio_test_until = time.monotonic() + 0.45
                    sound("sound_test")
                    game.goto = settings2
                    return
                if (
                    mouse_event == "down"
                    and k.get("button") == "left"
                    and back_button_contains(k["x"], k["y"])
                ):
                    settings_editor.clear()
                    d.settings_slider_dragging = False
                    sound("map_left")
                    game.goto = house
                    return

                if mouse_event == "wheel":
                    local_hovered_index = setting_index_at(
                        k["x"],
                        k["y"],
                        len(visible_page),
                        SETTINGS_COL,
                        SETTINGS_ROW,
                        BOX_WIDTH,
                        BOX_HEIGHT,
                    )
                    on_scrollbar = (
                        max_scroll > 0
                        and k.get("x", -1) == SETTINGS_SCROLLBAR_COL - 1
                        and SETTINGS_ROW - 1
                        <= k.get("y", -1)
                        < SETTINGS_ROW - 1 + SETTINGS_VIEW_SIZE * BOX_HEIGHT
                    )
                    wheel_up = k.get("delta", 0) > 0
                    hovered_index = None
                    hovered = None
                    current_value = None
                    over_value = False
                    if local_hovered_index is not None:
                        hovered_index = d.settings_scroll + local_hovered_index
                        hovered = page[hovered_index]
                        current_value = getattr(setting, hovered["attr"], hovered.get("default"))
                        if settings_editor.active and settings_editor.item is hovered:
                            current_value = settings_editor.value
                        over_value = (
                            d.settings_selection == "setting"
                            and d.settings_cursor - 1 == hovered_index
                            and k.get("y")
                            == SETTINGS_ROW
                            + local_hovered_index * BOX_HEIGHT
                            and setting_value_contains(
                                k.get("x", -1),
                                hovered,
                                current_value,
                            )
                        )

                    inside_settings_area = (
                        SETTINGS_COL - 1
                        <= k.get("x", -1)
                        <= SETTINGS_SCROLLBAR_COL
                        and SETTINGS_ROW - 1 <= k.get("y", -1) < 31
                    )

                    if on_scrollbar or (inside_settings_area and not over_value):
                        scroll_direction = -1 if wheel_up else 1
                        new_scroll = max(
                            0,
                            min(max_scroll, d.settings_scroll + scroll_direction),
                        )
                        if new_scroll != d.settings_scroll:
                            d.settings_scroll = new_scroll
                            d.settings_manual_scroll = True
                            sound("map_switch3" if wheel_up else "map_switch2")
                            game.goto = settings2
                            return
                        continue

                    if hovered is None:
                        continue

                    if (
                        hovered.get("disabled")
                        or setting.setting_is_locked(hovered["attr"])
                        or hovered["type"] in ("keybind", "action")
                    ):
                        sound("error2")
                        continue

                    if settings_editor.active and settings_editor.item is not hovered:
                        settings_editor.commit()
                    direction = 1 if wheel_up else -1

                    if hovered["type"] == "bool":
                        new_value = not current_value
                    elif hovered["type"] == "choice":
                        choices = hovered.get("choices", ())
                        if not choices:
                            continue
                        try:
                            current_index = choices.index(current_value)
                        except ValueError:
                            current_index = 0
                        new_value = choices[
                            (current_index + direction) % len(choices)
                        ]
                    elif hovered["type"] == "slider":
                        step = hovered.get("step", 1)
                        new_value = max(
                            hovered.get("min", current_value),
                            min(
                                hovered.get("max", current_value),
                                current_value + direction * step,
                            ),
                        )
                        if isinstance(step, float):
                            decimals = max(
                                0,
                                len(str(step).partition(".")[2]),
                            )
                            new_value = round(new_value, decimals)
                    else:
                        continue

                    if new_value == current_value:
                        continue
                    if settings_editor.active and settings_editor.item is hovered:
                        settings_editor.set_value(new_value)
                        game.goto = settings2
                        return
                    setattr(setting, hovered["attr"], new_value)
                    setting.save()
                    settings_editor.clear()
                    d.settings_selection = "setting"
                    d.settings_cursor = hovered_index + 1
                    if d.settings_category == SOUND_CATEGORY:
                        sound("REFRESH_AUDIO")
                    if hovered["type"] == "bool":
                        play_boolean_toggle_sound(new_value)
                    else:
                        sound("map_switch2" if direction > 0 else "map_switch3")
                    game.goto = settings2
                    return

                if mouse_event == "up" and k.get("button") in ("left", "right"):
                    # the click sound already played on mouse down
                    d.settings_click_sound = False
                    if k.get("button") == "left" and getattr(d, "settings_slider_dragging", False):
                        d.settings_slider_dragging = False
                        if (
                            settings_editor.active
                            and settings_editor.item.get("display")
                            in SLIDER_DISPLAYS
                        ):
                            settings_editor.commit()
                            if d.settings_category == SOUND_CATEGORY:
                                sound("REFRESH_AUDIO")
                            game.goto = settings2
                            return
                    continue

                if mouse_event == "down" and k.get("button") == "right":
                    if (
                        test_audio_visible
                        and SETTINGS_COL - 1 <= k.get("x", -1) <= SETTINGS_COL + BOX_WIDTH
                        and test_audio_row - 1 <= k.get("y", -1) <= test_audio_row + 1
                    ):
                        if settings_editor.active:
                            settings_editor.commit()
                            sound("REFRESH_AUDIO")
                        settings_editor.clear()
                        d.settings_slider_dragging = False
                        d.settings_selection = "setting"
                        d.settings_cursor = len(page) + 1
                        game.goto = settings2
                        return
                    right_clicked_index = setting_index_at(
                        k["x"], k["y"], len(visible_page),
                        SETTINGS_COL, SETTINGS_ROW, BOX_WIDTH, BOX_HEIGHT,
                    )
                    if right_clicked_index is not None:
                        if settings_editor.active:
                            settings_editor.commit()
                            if d.settings_category == SOUND_CATEGORY:
                                sound("REFRESH_AUDIO")
                        settings_editor.clear()
                        d.settings_slider_dragging = False
                        d.settings_selection = "setting"
                        d.settings_cursor = d.settings_scroll + right_clicked_index + 1
                        game.goto = settings2
                        return
                    continue

                if mouse_event == "down" and k.get("button") == "left":
                    # mouse starts at 0, drawing starts at 1
                    clicked_index = setting_index_at(
                        k["x"],
                        k["y"],
                        len(visible_page),
                        SETTINGS_COL,
                        SETTINGS_ROW,
                        BOX_WIDTH,
                        BOX_HEIGHT,
                    )

                    if clicked_index is not None:
                        local_clicked_index = clicked_index
                        clicked_index = d.settings_scroll + local_clicked_index
                        clicked = page[clicked_index]
                        owner = setting
                        if clicked["type"] == "action":
                            if settings_editor.active:
                                settings_editor.commit()
                            d.settings_selection = "setting"
                            d.settings_cursor = clicked_index + 1
                            run_settings_action(clicked)
                            game.goto = settings2
                            return
                        same_active_setting = (
                            settings_editor.active
                            and clicked_index == d.settings_cursor - 1
                            and settings_editor.item is clicked
                        )
                        value_row = SETTINGS_ROW + local_clicked_index * BOX_HEIGHT
                        over_value_row = k["y"] == value_row

                        if mouse_event == "down" and clicked.get("disabled"):
                            d.settings_selection = "setting"
                            d.settings_cursor = clicked_index + 1
                            show_unavailable(clicked)
                            game.goto = settings2
                            return

                        if mouse_event == "down" and clicked["type"] == "choice" and over_value_row and not owner.setting_is_locked(clicked["attr"]):
                            for choice, _, left, width in choice_regions(clicked):
                                if not left <= k["x"] < left + width + 2:
                                    continue
                                if settings_editor.active:
                                    settings_editor.commit()
                                previous = getattr(owner, clicked["attr"])
                                setattr(owner, clicked["attr"], choice)
                                owner.save()
                                if d.settings_category == SOUND_CATEGORY:
                                    sound("REFRESH_AUDIO")
                                settings_editor.clear()
                                d.settings_selection = "setting"
                                d.settings_cursor = clicked_index + 1
                                if previous != choice:
                                    sound("map_switch2" if clicked["choices"].index(choice) > clicked["choices"].index(previous) else "map_switch3")
                                    d.settings_click_sound = True
                                game.goto = settings2
                                return

                        if (
                            clicked.get("display") in SLIDER_DISPLAYS
                            and over_value_row
                            and not clicked.get("disabled")
                            and not owner.setting_is_locked(clicked["attr"])
                        ):
                            clicked_value = volume_value_at_mouse(
                                k["x"],
                                clicked,
                                SETTINGS_COL,
                                BOX_WIDTH,
                                label_width=slider_label_width,
                            )
                            if clicked_value is not None:
                                was_same_active_setting = same_active_setting
                                if settings_editor.active and not same_active_setting:
                                    settings_editor.commit()
                                    if d.settings_category == SOUND_CATEGORY:
                                        sound("REFRESH_AUDIO")

                                d.settings_selection = "setting"
                                d.settings_cursor = clicked_index + 1
                                if not same_active_setting:
                                    settings_editor.begin(clicked, owner)
                                previous_value = settings_editor.value
                                settings_editor.set_value(clicked_value)
                                settings_editor.message = ""
                                d.settings_slider_dragging = True
                                if mouse_event == "down":
                                    d.settings_click_sound = True
                                    sound("map_switch3" if clicked_value < previous_value else "map_switch2")
                                if was_same_active_setting and not visually_editing:
                                    draw_slider_setting_value(
                                        clicked,
                                        clicked_value,
                                        value_row,
                                        selected=True,
                                    )
                                    continue
                                game.goto = settings2
                                return

                        if (
                            mouse_event == "down"
                            and clicked["type"] == "bool"
                            and over_value_row
                            and boolean_control_contains(k["x"], SETTINGS_COL, BOX_WIDTH, slider_label_width)
                            and not clicked.get("disabled")
                            and not owner.setting_is_locked(clicked["attr"])
                        ):
                            settings_editor.message = ""
                            if settings_editor.active:
                                if same_active_setting:
                                    settings_editor.clear()
                                else:
                                    settings_editor.commit()
                            d.settings_selection = "setting"
                            d.settings_cursor = clicked_index + 1
                            new_value = not getattr(owner, clicked["attr"])
                            setattr(
                                owner,
                                clicked["attr"],
                                new_value,
                            )
                            owner.save()
                            if d.settings_category == SOUND_CATEGORY:
                                sound("REFRESH_AUDIO")
                            play_boolean_toggle_sound(new_value)
                            d.settings_click_sound = True
                            game.goto = settings2
                            return

                        if (
                            settings_editor.active and same_active_setting
                        ):
                            continue

                        if settings_editor.active:
                            settings_editor.commit()
                            if d.settings_category == SOUND_CATEGORY:
                                sound("REFRESH_AUDIO")

                        d.settings_selection = "setting"
                        d.settings_cursor = clicked_index + 1
                        if clicked["type"] in ("slider", "bool", "choice") and not owner.setting_is_locked(clicked["attr"]):
                            settings_editor.clear()
                            game.goto = settings2
                            return
                        result = settings_editor.begin(clicked, owner)
                        sound(
                            "error2"
                            if result in ("disabled", "locked")
                            else "map_right"
                        )
                        game.goto = settings2
                        return

                    if mouse_event == "down":
                        clicked_category = category_index_at(k["x"], k["y"], count=len(visible_categories), height=category_height, offset=d.settings_category_scroll)
                        if clicked_category is not None:
                            if settings_editor.active:
                                settings_editor.commit()
                                if d.settings_category == SOUND_CATEGORY:
                                    sound("REFRESH_AUDIO")

                            previous_category = d.settings_category
                            d.settings_category = clicked_category + 1
                            d.settings_category_manual_scroll = False
                            d.settings_selection = "category"
                            d.settings_cursor = 1
                            d.settings_scroll = 0
                            d.settings_manual_scroll = False
                            settings_editor.clear()
                            sounds_list = CATEGORY_SOUNDS
                            direction_sound = (
                                "map_switch3"
                                if d.settings_category < previous_category
                                else "map_switch2"
                            )
                            sound(direction_sound)
                            sound(sounds_list[d.settings_category - 1])
                            game.goto = settings2
                            return
                continue
            else:
                # Keyboard navigation follows focus; pointer scrolling only
                # moves the viewport and leaves the focused control alone.
                d.settings_manual_scroll = False
                if not (settings_editor.active and settings_editor.item["type"] == "keybind"):
                    k = menu_navigation_key(k)
                d.settings_scrollbar_dragging = False
                d.settings_category_scrollbar_dragging = False
                if d.settings_category == CONTROLS_CATEGORY and k.lower() == "ctrl/r":
                    # add this back when the reset confirmation screen is ready
                    # if not confirm_keybind_reset():
                    #     continue
                    bind.reset()
                    settings_editor.clear()
                    settings_editor.message = "All keybinds reset to defaults."
                    sound("map_switch3")
                    game.goto = settings2
                    return

                if settings_editor.active:
                    if k.lower() in ("up", "down"):
                        d.settings_slider_dragging = False
                        settings_editor.commit()
                        sound("map_switch3")
                        if d.settings_category == SOUND_CATEGORY:
                            sound("REFRESH_AUDIO")

                        if k.lower() == "up":
                            d.settings_cursor = max(1, d.settings_cursor - 1)
                        else:
                            d.settings_cursor = min(
                                max_settings[d.settings_category - 1],
                                d.settings_cursor + 1,
                            )
                        d.settings_selection = "setting"
                        game.goto = settings2
                        return

                    edit_key = k
                    if settings_editor.item["type"] != "keybind":
                        if k.lower() == bind.confirm.lower():
                            edit_key = "enter"
                        elif k.lower() == bind.deny.lower():
                            edit_key = "esc"
                    result = settings_editor.handle_key(edit_key)
                    if result == "saved":
                        d.settings_slider_dragging = False
                        if d.settings_category == SOUND_CATEGORY:
                            sound("REFRESH_AUDIO")
                        if settings_editor.item["type"] == "bool":
                            play_boolean_toggle_sound(settings_editor.value)
                        else:
                            sound("map_switch3")
                    elif result == "cancelled":
                        d.settings_slider_dragging = False
                        getattr(d, "settings_value_texts", {}).pop(settings_editor.item["attr"], None)
                        getattr(d, "settings_value_changes", {}).pop(settings_editor.item["attr"], None)
                        sound("map_left")
                    elif result == "error":
                        d.settings_edit_flash = True
                        sound("error2")
                    elif result == "changed":
                        sound("map_switch3" if edit_key.lower() in ("left", "a") else "map_switch2")
                        if settings_editor.item.get("display") in SLIDER_DISPLAYS:
                            if not focused_visible:
                                game.goto = settings2
                                return
                            focused_row = (
                                SETTINGS_ROW
                                + (d.settings_cursor - 1 - d.settings_scroll)
                                * BOX_HEIGHT
                            )
                            draw_slider_setting_value(
                                settings_editor.item,
                                settings_editor.value,
                                focused_row,
                                selected=True,
                            )
                            continue
                    elif result == "ignored":
                        continue
                    game.goto = settings2
                    return
                if k.lower() == "down":
                    settings_editor.message = ""
                    if d.settings_selection == "category":
                        d.settings_category_manual_scroll = False
                        d.settings_category += 1
                        d.settings_scroll = 0
                        if d.settings_category > len(CATEGORY_NAMES):
                            d.settings_category = len(CATEGORY_NAMES)
                            sound("map_switch2_end")
                        else:
                            sounds_list = CATEGORY_SOUNDS
                            sound("map_switch2")
                            sound(sounds_list[d.settings_category - 1])
                    elif d.settings_selection == "setting":
                        d.settings_cursor += 1
                        if d.settings_cursor > max_settings[d.settings_category - 1]:
                            d.settings_cursor = max_settings[d.settings_category - 1]
                            if (
                                d.settings_category == SOUND_CATEGORY
                                and d.settings_scroll < max_scroll
                            ):
                                d.settings_scroll = max_scroll
                                sound("map_switch2")
                            else:
                                sound("map_switch2_end")
                        else:
                            sound("map_switch2")
                    game.goto = settings2
                    return
                if k.lower() == "up":
                    settings_editor.message = ""
                    if d.settings_selection == "category":
                        d.settings_category_manual_scroll = False
                        d.settings_category -= 1
                        d.settings_scroll = 0
                        if d.settings_category < 1:
                            d.settings_category = 1
                            sound("map_switch1_end")
                        else:
                            sounds_list = CATEGORY_SOUNDS
                            sound("map_switch3")
                            sound(sounds_list[d.settings_category - 1])
                    elif d.settings_selection == "setting":
                        d.settings_cursor -= 1
                        if d.settings_cursor < 1:
                            d.settings_cursor = 1
                            sound("map_switch1_end")
                        else:
                            sound("map_switch3")
                    game.goto = settings2
                    return    
                if d.settings_selection == "category" and k.lower() in (
                    "enter", bind.confirm.lower(), "right"
                ):
                    settings_editor.message = ""
                    d.settings_selection = "setting"
                    d.settings_cursor = d.settings_scroll + 1
                    sound("map_right")
                    game.goto = settings2
                    return
                if d.settings_selection == "setting" and k.lower() in (
                    "enter", bind.confirm.lower()
                ):
                    if (
                        d.settings_category == SOUND_CATEGORY
                        and d.settings_cursor == len(page) + 1
                    ):
                        d.settings_audio_test_until = time.monotonic() + 0.45
                        sound("sound_test")
                        game.goto = settings2
                        return
                    current = page[d.settings_cursor - 1]
                    owner = setting
                    if current["type"] == "action":
                        run_settings_action(current)
                        game.goto = settings2
                        return
                    if current.get("disabled"):
                        show_unavailable(current)
                        game.goto = settings2
                        return
                    result = settings_editor.begin(current, owner)
                    if result == "focused" and current["type"] == "bool":
                        result = settings_editor.handle_key("enter")
                        if result == "saved" and d.settings_category == SOUND_CATEGORY:
                            sound("REFRESH_AUDIO")
                        play_boolean_toggle_sound(settings_editor.value)
                    else:
                        sound(
                            "error2"
                            if result in ("disabled", "locked")
                            else "map_right"
                        )
                    game.goto = settings2
                    return
                if d.settings_selection == "setting" and k.lower() in (
                    "esc", "left", "a", bind.back.lower(), bind.deny.lower()
                ): # go left
                    settings_editor.message = ""
                    d.settings_selection = "category"
                    d.settings_cursor = 1
                    sound("map_left")
                    game.goto = settings2
                    return
                if d.settings_selection == "category" and k.lower() in (
                    bind.back.lower(), bind.deny.lower(), "esc"
                ):
                    game.goto = house
                    return


def settings_old():
    """Keep the legacy entry point routed to the current Settings interface."""
    return settings()
