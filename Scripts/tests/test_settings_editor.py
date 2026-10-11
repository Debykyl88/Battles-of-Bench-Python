import unittest

from Scripts.Settings.editor import SettingEditor
from Scripts.Settings.keybinds import SETTINGS
from Scripts.Settings.schema import (
    SETTINGS_BY_ATTR, SETTINGS_PAGES, CATEGORY_NAMES, SETTING_TYPE_ORDER,
    BATTLE_CATEGORY, CONTROLS_CATEGORY, SOUND_CATEGORY,
)
from Scripts.Settings.search import find_settings


KEYBINDS_BY_ATTR = {item["attr"]: item for item in SETTINGS}


class FakeSettings:
    _keybind_fields = tuple(KEYBINDS_BY_ATTR)

    def __init__(self):
        for attr, item in KEYBINDS_BY_ATTR.items():
            setattr(self, attr, item["default"])
        self.saved = False

    def save(self):
        self.saved = True


class KeybindConflictTests(unittest.TestCase):
    def setUp(self):
        self.owner = FakeSettings()
        self.editor = SettingEditor()

    def test_menu_bind_can_share_key_with_battle_bind(self):
        self.editor.begin(KEYBINDS_BY_ATTR["confirm"], self.owner)

        result = self.editor.handle_key("space")

        self.assertEqual(result, "saved")
        self.assertEqual(self.owner.confirm, "space")
        self.assertTrue(self.owner.saved)

    def test_menu_binds_still_conflict_with_each_other(self):
        self.owner.deny = "space"
        self.editor.begin(KEYBINDS_BY_ATTR["confirm"], self.owner)

        result = self.editor.handle_key("space")

        self.assertEqual(result, "error")
        self.assertEqual(self.owner.confirm, "y")
        self.assertIn("deny", self.editor.message)

    def test_battle_binds_still_conflict_with_each_other(self):
        self.editor.begin(KEYBINDS_BY_ATTR["skill"], self.owner)

        result = self.editor.handle_key("space")

        self.assertEqual(result, "error")
        self.assertEqual(self.owner.skill, "s")
        self.assertIn("attack", self.editor.message)


class SettingsInteractionTests(unittest.TestCase):
    def setUp(self):
        self.owner = FakeSettings()
        self.owner.music = 3
        self.previews = []
        self.editor = SettingEditor(preview=lambda item, value: self.previews.append((item["attr"], value)))

    def test_back_keeps_slider_and_choice_edits_for_both_back_keys(self):
        for back in ("b", "q"):
            for attr in ("music", "number_format"):
                with self.subTest(back=back, attr=attr):
                    item = SETTINGS_BY_ATTR[attr]
                    setattr(self.owner, attr, item["default"])
                    self.owner.back = back
                    self.owner.saved = False
                    self.editor.begin(item, self.owner)
                    self.assertEqual(self.editor.handle_key("right"), "changed")
                    selected = self.editor.value
                    self.assertEqual(self.editor.handle_key(back), "saved")
                    self.assertEqual(getattr(self.owner, attr), selected)
                    self.assertTrue(self.owner.saved)

    def test_back_toggles_a_boolean_like_enter(self):
        self.owner.mouse_controls = False
        self.editor.begin(SETTINGS_BY_ATTR["mouse_controls"], self.owner)
        self.assertEqual(self.editor.handle_key("b"), "saved")
        self.assertTrue(self.owner.mouse_controls)

    def test_back_remains_a_real_key_when_rebinding(self):
        self.owner.back = "q"
        self.editor.begin(KEYBINDS_BY_ATTR["back"], self.owner)
        self.assertEqual(self.editor.handle_key("b"), "saved")
        self.assertEqual(self.owner.back, "b")

    def test_volume_preview_is_provisional_and_escape_restores_saved_audio(self):
        self.editor.begin(SETTINGS_BY_ATTR["music"], self.owner)
        self.editor.handle_key("right")
        self.assertEqual(self.previews, [("music", 4)])
        self.assertEqual(self.owner.music, 3)
        self.assertFalse(self.owner.saved)
        self.assertEqual(self.editor.handle_key("esc"), "cancelled")
        self.assertEqual(self.previews[-1], ("music", None))
        self.assertEqual(self.owner.music, 3)

    def test_volume_drag_previews_each_distinct_value_and_commits_once(self):
        self.editor.begin(SETTINGS_BY_ATTR["music"], self.owner)
        self.editor.set_value(6)
        self.editor.set_value(6)
        self.editor.set_value(8)
        self.assertEqual(self.previews, [("music", 6), ("music", 8)])
        self.assertFalse(self.owner.saved)
        self.assertEqual(self.editor.commit(), "saved")
        self.assertEqual(self.owner.music, 8)
        self.assertEqual(self.previews[-1], ("music", None))

    def test_volume_thumb_runs_through_all_five_gradient_colors(self):
        import ast
        import contextlib
        import io
        from pathlib import Path
        from Scripts.Settings.editor import volume_slider_parts, slider_step_count, format_setting_value, setting_is_off

        source = Path(__file__).resolve().parents[1] / "Settings/screen.py"
        tree = ast.parse(source.read_text())
        renderer = next(node for node in ast.walk(tree)
                        if isinstance(node, ast.FunctionDef) and node.name == "draw_slider_setting_value")
        namespace = dict(volume_slider_parts=volume_slider_parts, slider_step_count=slider_step_count,
                         format_setting_value=format_setting_value, setting_is_off=setting_is_off,
                         slider_label_width=4, SETTINGS_COL=22, BOX_WIDTH=90,
                         move=lambda *args: None, rgb=lambda *color: str(color),
                         animated_setting_value=lambda item, label, *args: (label, False),
                         xlred="", xa="", bold="", xf="", x8="", reset="")
        exec(compile(ast.Module(body=[renderer], type_ignores=[]), str(source), "exec"), namespace)
        item = SETTINGS_BY_ATTR["music"]
        for value, color in zip((0, 2.5, 5, 7.5, 10, 11),
                                ((255, 71, 76), (255, 163, 98), (255, 202, 102),
                                 (70, 198, 107), (59, 149, 219), (59, 149, 219))):
            with self.subTest(value=value), contextlib.redirect_stdout(io.StringIO()) as output:
                namespace["draw_slider_setting_value"](item, value, 1, True)
            self.assertIn(str(color) + "●", output.getvalue())

    def test_categories_merge_and_relocate_settings_without_duplicates(self):
        controls = {item["attr"] for item in SETTINGS_PAGES[CONTROLS_CATEGORY - 1]}
        self.assertTrue(set(KEYBINDS_BY_ATTR) <= controls)
        self.assertTrue({"mouse_controls", "menu_up", "open_inventory", "debug_shortcuts",
                         "confirmation_hold_duration", "double_tap_confirmation"} <= controls)
        self.assertNotIn("Key binds", CATEGORY_NAMES)
        self.assertNotIn("Developer", CATEGORY_NAMES)
        enemy_health = find_settings("enemy health")[0]
        self.assertEqual(enemy_health[1], BATTLE_CATEGORY - 1)
        audio_test = find_settings("test audio")[0]
        self.assertEqual(audio_test[1], SOUND_CATEGORY - 1)
        self.assertEqual(audio_test[2], len(SETTINGS_PAGES[SOUND_CATEGORY - 1]))

    def test_pages_put_sliders_toggles_choices_keys_and_actions_in_order(self):
        for name, page in zip(CATEGORY_NAMES, SETTINGS_PAGES):
            with self.subTest(category=name):
                ranks = [SETTING_TYPE_ORDER[item["type"]] for item in page]
                self.assertEqual(ranks, sorted(ranks))

if __name__ == "__main__":
    unittest.main()
