"""Platform-specific key labels for the Settings interface."""
import re
import sys

MAC_MODIFIERS = {
    "ctrl": "⌃", "control": "⌃", "alt": "⌥", "option": "⌥", "opt": "⌥",
    "shift": "⇧", "cmd": "⌘", "command": "⌘", "super": "⌘", "meta": "⌘",
}
MODIFIER = "|".join(MAC_MODIFIERS)
MODIFIED_KEY = re.compile(rf"\b((?:(?:{MODIFIER})[+/])+)(\w+|[^\w\s])", re.IGNORECASE)
NAMED_KEYS = {"up": "↑", "down": "↓", "left": "←", "right": "→", "enter": "⏎"}


def settings_key_text(text):
    if sys.platform != "darwin":
        return text

    def format_combo(match):
        modifiers = re.split(r"[+/]", match[1][:-1].lower())
        key = match[2].lower()
        glyph = NAMED_KEYS.get(key, "⎋" if key in ("esc", "escape") else key.upper() if len(key) == 1 else key.capitalize())
        return "".join(MAC_MODIFIERS[modifier] for modifier in modifiers) + glyph

    text = MODIFIED_KEY.sub(format_combo, text)
    return re.sub(r"\b(?:esc|escape)\b", "⎋", text, flags=re.IGNORECASE)


def settings_key_label(key):
    key = str(key).lower()
    return NAMED_KEYS.get(key, settings_key_text(key.capitalize()))
