"""Integration checks run in a subprocess with disposable copies of save data."""
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

PROJECT = Path(__file__).resolve().parents[1]

HARNESS = r'''
import importlib
import inspect
import json
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

# Set the root before importing implementation modules. No real save is loaded.
from Scripts import functions as api
api.PROJECT_ROOT = Path.cwd()
state = api
initialize = api.initialize
initialize()
assert state._initialized
original_player = state.player
initialize()
assert state.player is original_player
assert Path(state.player._path) == Path.cwd() / "Player/data.txt"
assert Path(state.setting._path) == Path.cwd() / "Settings/settings.txt"
assert state.bind._owner is state.setting
assert inspect.signature(api.draw_box_border).parameters["border_color"].default == state.x7
import main
assert main.player is state.player
assert main.game is state.game
assert main.inventory is api.inventory
state.setting.reduce_motion = True
state.setting.mouse_controls = False
api.sound = lambda *args, **kwargs: None
keys = iter(())
def key(*args, **kwargs):
    try:
        event = next(keys)
        return event() if callable(event) else event
    except StopIteration:
        raise AssertionError("Screen requested unexpected extra input")
api.key = key
for package in ("Screens", "Settings", "Tools"):
    for path in (Path(sys.argv[1]) / "Scripts" / package).glob("*.py"):
        module = importlib.import_module(f"Scripts.{package}.{path.stem}")
        if hasattr(module, "key"):
            module.key = key

def invoke(function, *events):
    global keys
    keys = iter(events)
    function()
    assert list(keys) == [], (function.__name__, "unused input")

def assert_confirmation():
    assert api.hold_for_confirmation("delete")

case = sys.argv[2]
if case == "first_run":
    invoke(api.startup)
    assert state.game.goto is api.screensetup
    invoke(state.game.goto, "y")
    invoke(state.game.goto)
    assert state.game.goto is api.first_time_setup
    # Use the real name dialog and its input validation.
    invoke(state.game.goto, "a", "T", "e", "s", "t", "enter")
    invoke(state.game.goto)
    assert state.game.goto is api.launch_menu
    assert api.read("General/playername") == "Test"
    assert Path(state.player._path).is_file()
    assert Path(state.setting._path).is_file()
elif case == "screens":
    # A screen imported before a palette change must render the new colors.
    from contextlib import redirect_stdout
    from io import StringIO
    from Scripts.Screens.character_screen import draw_equipment_title_bar
    for high_contrast in (False, True):
        state.setting.high_contrast_colors = high_contrast
        state.setting.save()
        rendered = StringIO()
        with redirect_stdout(rendered):
            draw_equipment_title_bar()
        assert state.x7 + "╭" in rendered.getvalue()
    invoke(api.settings_old)
    assert state.game.goto is api.settings2
    invoke(state.game.goto, "right")
    state.setting.battle_difficulty = 1
    invoke(state.game.goto, "enter")
    assert state.settings_editor.active
    invoke(state.game.goto, "right", "enter")
    assert state.setting.battle_difficulty == 2
    assert json.loads(Path(state.setting._path).read_text())["battle_difficulty"] == 2
    invoke(state.game.goto, "esc")
    invoke(state.game.goto, "esc")
    assert state.game.goto is api.house
    invoke(api.settings)
    invoke(api.open_settings_search)
    assert state.game.goto is api.settings_search
    invoke(state.game.goto, "v", "o", "l", "down", "enter")
    assert state.game.goto is api.settings2
    invoke(api.house, state.setting.open_character)
    assert state.game.goto is api.character
    invoke(state.game.goto, "2")
    invoke(state.game.goto)
    assert state.game.goto is api.character2
    invoke(state.game.goto, "3")
    invoke(state.game.goto)
    assert state.game.goto is api.character3
    invoke(state.game.goto, "esc")
    assert state.game.goto is api.house
    state.player.xp = 0
    invoke(api.mainmenu, state.setting.open_inventory)
    assert state.game.goto is api.inventory
    invoke(state.game.goto, "1")
    invoke(state.game.goto)
    assert state.game.goto is api.inventory_waitkey
    invoke(state.game.goto, "down", "right", "esc")
    assert state.game.goto is api.inventory
    invoke(api.internal_modify, "b")
    assert state.game.goto is api.mainmenu
    state.game.goto = api.internal_modify_beta
    invoke(state.game.goto, "h", "e", "l", "p", "enter", "e", "x", "i", "t", "enter")
    assert state.game.goto is api.mainmenu
elif case == "battle":
    invoke(api.battle)
    assert state.game.goto is api.character
    invoke(state.game.goto)
    assert state.game.goto is api.battle_preparation
    previous_enemy = state.enemy
    invoke(state.game.goto, "1")
    assert state.enemy is not previous_enemy
    assert state.game.goto is api.battle_loop
    invoke(state.game.goto)
    assert state.game.goto is api.new_turn
    invoke(state.game.goto)
    assert callable(state.game.goto)
    state.player.av = 100
    state.enemy.av = 0
    state.enemy.hp = 1
    state.player.crit_rate = 0
    invoke(api.battle_attack)
    assert state.game.goto is api.after_attack
    invoke(state.game.goto)
    assert state.game.goto is api.battle_win
    invoke(state.game.goto, "enter")
    assert state.game.goto is api.mainmenu
elif case == "profiles":
    invoke(api.startup)
    assert state.game.goto is api.launch_menu
    with patch("time.sleep", return_value=None):
        invoke(state.game.goto, "enter")
    assert state.game.goto is api.mainmenu
    assert state.profiles.active >= 1
    target = next(slot for slot in range(1, 6) if slot != state.profiles.active)
    if state.profiles.previews()[target - 1]["occupied"]:
        state.profiles.delete(target)
    state.profiles.create(target, "Module Test", state.player._persistent_fields)
    state.profiles.activate(target)
    state.player.load()
    state.profiles.rename(target, "Renamed Test")
    assert state.profiles.previews()[target - 1]["name"] == "Renamed Test"
    other = next(slot for slot in range(1, 6) if slot != target)
    if not state.profiles.previews()[other - 1]["occupied"]:
        state.profiles.create(other, "Other Test", state.player._persistent_fields)
    state.profiles.activate(other)
    state.profiles.delete(target)
    assert not state.profiles.previews()[target - 1]["occupied"]
elif case == "inventory":
    state.player.level = 100
    state.player.dust = 10000
    state.player.money = 1000000
    state.setting.sort_items_automatically = False
    created = api.create_fragment("Ring", "ATK", "Warrior", 1)
    item_id = api.spawn_fragment(created)
    state.game.sel = "Fragments"
    state.player.color = state.xa
    invoke(api.inventory_prep)
    state.d.currsel = item_id
    state.d.page = (item_id - 1) // 10
    state.d.begin = state.d.page * 10 + 1
    state.d.end = state.d.begin + 9
    state.d.current = state.d.begin - 1
    invoke(api.item_pager)
    invoke(api.inventory_waitkey, "enter", "esc")
    assert api.read("Items/active_fragment_ring") == item_id
    assert state.fragment_ring.name == created.name
    selected = api.load_item(item_id, "Fragments")
    assert api.apply_item_upgrade(selected, "Fragments", 4)[0]
    api.save_item(item_id, "Fragments")
    api.refresh_player_core_stats()
    assert state.fragment_ring.level == 5
    assert len(api.get_fragment_substats(state.fragment_ring)) == 1
    invoke(api.inventory_prep)
    state.d.currsel = item_id
    invoke(api.inventory_waitkey, "enter", "esc")
    assert api.read("Items/active_fragment_ring") == "none"
    state.d.inventory_action_mode = "delete"
    state.setting.double_tap_confirmation = True
    invoke(lambda: assert_confirmation(), "enter", "enter")
    state.d.inventory_action_mode = "upgrade"
    assert not api.hold_for_confirmation("delete")
elif case == "settings_input":
    from Scripts.Settings.schema import SETTINGS_PAGES, CONTROLS_CATEGORY, SOUND_CATEGORY
    commands = []
    api.sound = lambda command, *args, **kwargs: commands.append(command)
    state.setting.mouse_controls = True
    state.setting.disable_audio_completely = False
    state.setting.double_tap_confirmation = False
    invoke(api.settings)
    state.d.settings_category = CONTROLS_CATEGORY
    state.d.settings_selection = "setting"
    invoke(api.settings2, "enter")
    assert state.settings_editor.active
    invoke(api.settings2, {"event": "wheel", "x": 40, "y": 12, "delta": -1})
    assert (state.d.settings_cursor, state.d.settings_scroll) == (1, 1)
    assert state.settings_editor.active
    assert state.settings_editor.item["attr"] == "confirmation_hold_duration"
    # Hover changes the preview under the pointer, not keyboard focus.
    invoke(api.settings2, {"event": "move", "x": 40, "y": 13})
    assert (state.d.settings_cursor, state.d.settings_scroll) == (1, 1)
    count = len(SETTINGS_PAGES[CONTROLS_CATEGORY - 1])
    thumb_height = max(2, round(21 * 7 / count))
    travel = 21 - thumb_height
    offset = round(travel * state.d.settings_scroll / (count - 7))
    invoke(api.settings2, {"event": "down", "button": "left", "x": 124, "y": 7 + offset})
    assert (state.d.settings_cursor, state.d.settings_scroll) == (1, 1)
    invoke(api.settings2, {"event": "drag", "button": "left", "x": 124, "y": 7 + offset + 4})
    assert state.d.settings_cursor == 1
    assert state.d.settings_scroll > 1
    invoke(api.settings2, {"event": "up", "button": "left", "x": 124, "y": 12},
           {"event": "move", "x": 40, "y": 8})
    invoke(api.settings2, "down")
    invoke(api.settings2, "down")
    assert state.d.settings_cursor == 3
    assert state.d.settings_scroll == 1

    state.d.settings_category = SOUND_CATEGORY
    state.d.settings_cursor = 1
    state.d.settings_scroll = 0
    state.d.settings_manual_scroll = False
    state.setting.master = 10
    state.setting.music = 3
    state.setting.save()
    saved = Path(state.setting._path).read_bytes()
    invoke(api.settings2, "enter")
    def keep_volume():
        assert "PREVIEW_AUDIO master 9" in commands
        assert state.setting.master == 10
        assert Path(state.setting._path).read_bytes() == saved
        return state.bind.back
    invoke(api.settings2, "left", keep_volume)
    assert state.setting.master == 9
    assert commands[-1] in ("REFRESH_AUDIO", "map_switch3")
    invoke(api.settings2, "enter")
    invoke(api.settings2, "right", "esc")
    assert state.setting.master == 9
    assert json.loads(Path(state.setting._path).read_text())["master"] == 9
    invoke(api.settings2, "enter")
    invoke(api.settings2, "left", {"event": "wheel", "x": 110, "y": 8, "delta": -1})
    assert state.settings_editor.active and state.settings_editor.value == 7
    assert state.setting.master == 9
    assert "PREVIEW_AUDIO master 7" in commands
    invoke(api.settings2, "esc")

    # Click and drag the music thumb; preview before release, then commit once.
    invoke(api.settings2, {"event": "down", "button": "left", "x": 110, "y": 11})
    assert state.settings_editor.active and state.settings_editor.value == 4
    assert "PREVIEW_AUDIO music 4" in commands
    assert state.setting.music == 3
    assert state.settings_editor.message == ""
    invoke(api.settings2, {"event": "drag", "button": "left", "x": 114, "y": 11},
           {"event": "up", "button": "left", "x": 114, "y": 11})
    assert "PREVIEW_AUDIO music 8" in commands
    assert state.setting.music == 8
    assert json.loads(Path(state.setting._path).read_text())["music"] == 8

    # The audio action remains reachable after the category reorder.
    state.d.settings_cursor = len(SETTINGS_PAGES[SOUND_CATEGORY - 1]) + 1
    invoke(api.settings2, "enter")
    assert commands[-1] == "sound_test"

print("PASS", case)
'''


class ModularRuntimeTests(unittest.TestCase):
    def check_case(self, case):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for folder in ("General", "Items", "Player", "Profiles", "Settings"):
                if case == "first_run":
                    (root / folder).mkdir()
                else:
                    shutil.copytree(PROJECT / folder, root / folder)
            (root / "Scripts").mkdir()
            if case == "screens":
                import json
                path = root / "Settings/settings.txt"
                settings = json.loads(path.read_text())
                settings["high_contrast_colors"] = True
                path.write_text(json.dumps(settings))
            shutil.copyfile(PROJECT / "Scripts/tips.txt", root / "Scripts/tips.txt")
            environment = {**os.environ, "PYTHONPATH": str(PROJECT),
                           "PYTHONDONTWRITEBYTECODE": "1"}
            result = subprocess.run(
                [sys.executable, "-c", HARNESS, str(PROJECT), case],
                cwd=root, env=environment, stdout=subprocess.PIPE,
                stderr=subprocess.PIPE, text=True, timeout=30,
            )
            self.assertEqual(result.returncode, 0, result.stderr[-4000:])
            self.assertIn(f"PASS {case}", result.stdout)

    def test_settings_character_inventory_console_and_developer_navigation(self):
        self.check_case("screens")

    def test_battle_loop_and_reassigned_enemy_share_state(self):
        self.check_case("battle")

    def test_launch_menu_and_profile_lifecycle(self):
        self.check_case("profiles")

    def test_fragment_equipping_persistence_and_confirmation(self):
        self.check_case("inventory")

    def test_first_run_creates_data_at_the_original_root(self):
        self.check_case("first_run")

    def test_mouse_focus_keyboard_back_and_live_volume_preview(self):
        self.check_case("settings_input")

    def test_implementation_imports_do_not_initialize_data(self):
        code = '''
from Scripts.Screens import inventory_screen, launch_menu, console_screen
from Scripts.Settings import screen
from Scripts import functions as api
assert not api._initialized
assert api.inventory is inventory_screen.inventory
assert api.settings is screen.settings
'''
        result = subprocess.run([sys.executable, "-c", code], cwd=PROJECT,
                                env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
                                capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
