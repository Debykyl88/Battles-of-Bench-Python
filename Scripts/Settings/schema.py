"""Declarative settings schema shared by persistence and the settings screen."""

from Scripts.Settings.accessibility import SETTINGS as ACCESSIBILITY_SETTINGS
from Scripts.Settings.appearance import SETTINGS as APPEARANCE_SETTINGS
from Scripts.Settings.battles import SETTINGS as BATTLE_SETTINGS
from Scripts.Settings.inventory import SETTINGS as INVENTORY_SETTINGS
from Scripts.Settings.keybinds import SETTINGS as KEYBIND_SETTINGS
from Scripts.Settings.sound import SETTINGS as SOUND_SETTINGS
from Scripts.Settings.controls import SETTINGS as CONTROL_SETTINGS
from Scripts.Settings.save_data import SETTINGS as SAVE_SETTINGS
from Scripts.Settings.developer import SETTINGS as DEVELOPER_SETTINGS


# keep the same option definitions and saved attributes, grouped by purpose.
# key bindings follow choice controls; actions always finish a page.
SETTING_TYPE_ORDER = {"slider": 0, "bool": 1, "choice": 2, "keybind": 3, "action": 4}

CATEGORY_NAMES = ["Battles", "Controls", "Look & feel", "Sound & music",
                  "Accessibility", "Inventory", "Save & data"]
CATEGORY_ICONS = ["◆", "⌘", "◐", "◇", "∴", "▦", "▣"]
CATEGORY_DESCRIPTIONS = [
    "Choose how battles play out, and what you see during them.",
    "Make the keys, mouse and confirmations work your way.",
    "Change animations, text effects, and number formatting.",
    "Turn it up, turn it down, or enjoy the silence.",
    "Make the game easier to read and use.",
    "Keep your bag sorted just the way you like it.",
    "Keep a spare save, or give your settings a fresh start.",
]
CATEGORY_SOUNDS = ["setting_battles", "setting_keybinds", "settings_graphics",
                   "settings_music", "setting_accessibility", "switch", "switch"]

# screen indices are one-based; search result indices are zero-based.
BATTLE_CATEGORY = CATEGORY_NAMES.index("Battles") + 1
CONTROLS_CATEGORY = CATEGORY_NAMES.index("Controls") + 1
SOUND_CATEGORY = CATEGORY_NAMES.index("Sound & music") + 1

SETTINGS_PAGES = [
    sorted(page, key=lambda item: SETTING_TYPE_ORDER[item["type"]])
    for page in (
        BATTLE_SETTINGS,
        CONTROL_SETTINGS + KEYBIND_SETTINGS + DEVELOPER_SETTINGS,
        APPEARANCE_SETTINGS,
        SOUND_SETTINGS,
        ACCESSIBILITY_SETTINGS,
        INVENTORY_SETTINGS,
        SAVE_SETTINGS,
    )
]

SETTINGS_BY_ATTR = {
    item["attr"]: item
    for page in SETTINGS_PAGES
    for item in page
}

if sum(map(len, SETTINGS_PAGES)) != len(SETTINGS_BY_ATTR):
    raise ValueError("Every setting must have a unique 'attr' value.")

for attr, item in SETTINGS_BY_ATTR.items():
    if "default" not in item:
        raise ValueError(f"Setting {attr!r} is missing a default value.")

PERSISTENT_DEFAULTS = {
    attr: item["default"]
    for attr, item in SETTINGS_BY_ATTR.items()
    if item.get("persistent", True)
}

# keep navigation defaults for older saves; these are no longer editable settings.
PERSISTENT_DEFAULTS.update(menu_up="w", menu_down="s", menu_left="a", menu_right="d")

KEYBIND_DEFAULTS = {
    item["attr"]: item["default"]
    for item in SETTINGS_BY_ATTR.values()
    if item["type"] == "keybind"
}
