"""Keyboard-driven edit state for the settings screen.

The renderer owns layout, the data objects own persistence, and this module
owns only the short-lived state of an edit (focused value, save, or cancel).
"""
from functools import lru_cache

from Scripts.haptics import slider_tick
from Scripts.Settings.keybinds import SETTINGS as KEYBIND_SETTINGS
from Scripts.Settings.controls import SETTINGS as CONTROL_SETTINGS


RESERVED_KEYBINDS = {"esc", "up", "down", "left", "right"}
KEYBIND_CONFLICT_GROUPS = {
    item["attr"]: item.get("conflict_group", "default")
    for item in KEYBIND_SETTINGS + CONTROL_SETTINGS
    if item["type"] == "keybind"
}


def setting_index_at(x, y, count, col, row, width, height):
    """Return the zero-based setting box under a zero-based mouse position."""
    col_start = col - 1
    col_end = col + width
    if not col_start <= x <= col_end:
        return None

    for index in range(count):
        box_top = row - 1 + index * height
        box_bottom = box_top + height - 1
        if box_top <= y <= box_bottom:
            return index
    return None


def category_index_at(x, y, count=6, height=4, offset=0):
    """Return the category button under a zero-based mouse position."""
    # The sidebar occupies mouse columns 1 through 19.
    if not 1 <= x <= 19:
        return None

    for index in range(count):
        button_top = 7 + index * height
        button_bottom = button_top + height - 2
        if button_top <= y <= button_bottom:
            return offset + index
    return None


def back_button_contains(x, y):
    """Return whether a zero-based mouse position is over Back to house."""
    return 1 <= x <= 19 and 31 <= y <= 34


def slider_step_count(item):
    """Return the number of intervals represented by a stepped slider."""
    minimum = item.get("min", 0)
    maximum = item.get("max", 10)
    step = item.get("step", 1)
    return max(1, round((maximum - minimum) / step))


def volume_slider_parts(item, value):
    """Return the track segments and label for a stepped slider."""
    minimum = item.get("min", 0)
    maximum = item.get("max", 10)
    span = maximum - minimum or 1
    steps = slider_step_count(item)
    position = round((value - minimum) * steps / span)
    position = max(0, min(steps, position))
    label = "Off" if value <= minimum else f"{round((value - minimum) * 100 / span)}%"
    return "─" * position, "●", "─" * (steps - position), label


def colored_slider_track(item, value, accent, muted, *, show_span=True):
    """Color the thumb and the track between the saved default and live value."""
    before, thumb, after, _ = volume_slider_parts(item, value)
    default = item.get("default")
    if default is None:
        return f"{muted}{before}{accent}{thumb}{muted}{after}"

    default_before, _, _, _ = volume_slider_parts(item, default)
    position = len(before)
    default_position = len(default_before)
    if not show_span:
        if default_position < position:
            before = before[:default_position] + "┼" + before[default_position + 1:]
        elif default_position > position:
            offset = default_position - position - 1
            after = after[:offset] + "┼" + after[offset + 1:]
        return f"{muted}{before}{accent}{thumb}{muted}{after}"
    if default_position < position:
        return f"{muted}{before[:default_position]}{accent}{before[default_position:]}{thumb}{muted}{after}"
    span = default_position - position
    return f"{muted}{before}{accent}{thumb}{after[:span]}{muted}{after[span:]}"


def setting_is_off(item, value):
    """Return whether a setting value represents its disabled/off state."""
    if item["type"] == "bool":
        return not value
    if item.get("display") == "volume":
        return value <= item.get("min", 0)
    return False


def volume_value_at_mouse(x, item, col, box_width, clamp=False, label_width=None):
    """Map a zero-based mouse column onto the rendered volume track."""
    if label_width is None:
        label_width = {
            "volume": 4,
            "duration": 5,
        }.get(item.get("display"), 7)
    steps = slider_step_count(item)
    display_width = steps + 1 + 1 + label_width
    track_start = col + box_width - display_width - 1
    track_end = track_start + steps
    if not clamp and not track_start <= x <= track_end:
        return None

    position = max(0, min(steps, x - track_start))
    minimum = item.get("min", 0)
    maximum = item.get("max", 10)
    raw_value = minimum + (maximum - minimum) * position / steps
    step = item.get("step", 1)
    stepped = round((raw_value - minimum) / step) * step + minimum
    stepped = max(minimum, min(maximum, stepped))
    if isinstance(step, int) and isinstance(stepped, float) and stepped.is_integer():
        return int(stepped)
    return stepped


def boolean_control_contains(x, col, box_width, label_width=3):
    """Return whether a zero-based column is over the tiny boolean control."""
    display_width = 4 + label_width
    control_start = col + box_width - display_width - 1
    return control_start <= x < control_start + display_width


def format_setting_value(item, value):
    """Return a compact display value for one declarative setting."""
    if item.get("disabled"):
        return "Coming soon"
    if item["type"] == "action":
        return "Run"
    if item["type"] == "bool":
        return "On" if value else "Off"
    if item["type"] == "keybind":
        return {"up": "↑", "down": "↓", "left": "←", "right": "→", "enter": "⏎"}.get(str(value).lower(), str(value).capitalize())
    if value in item.get("value_labels", {}):
        return item["value_labels"][value]
    if item.get("display") == "animation_speed":
        return f"{value:g}x"
    if item.get("display") == "difficulty":
        return ("Easy", "Normal", "Hard", "Extreme")[max(0, min(3, int(value)))]
    if item.get("display") == "victory_celebration":
        return ("Minimal", "Small", "Normal", "Extreme")[
            max(0, min(3, int(value)))
        ]
    if item.get("display") == "volume":
        return volume_slider_parts(item, value)[3]
    if isinstance(value, float):
        return f"{value:g}{item.get('suffix', '')}"
    return f"{value}{item.get('suffix', '')}"


def slider_label_width_for_page(page):
    return max(3, max((
        _slider_label_width(item["min"], item["max"], item.get("step", 1),
                            item.get("display"), item.get("suffix", ""), bool(item.get("disabled")),
                            tuple(item.get("value_labels", {}).items()))
        for item in page if item["type"] == "slider"
    ), default=0))


@lru_cache(maxsize=64)
def _slider_label_width(minimum, maximum, step, display, suffix, disabled, labels):
    item = {"type": "slider", "min": minimum, "max": maximum, "step": step,
            "display": display, "suffix": suffix, "disabled": disabled, "value_labels": dict(labels)}
    width = 0
    for index in range(slider_step_count(item) + 1):
        possible = minimum + index * step
        if isinstance(possible, float):
            possible = round(possible, 6)
        width = max(width, len(format_setting_value(item, possible)))
    return width


class SettingEditor:
    def __init__(self, preview=None):
        self.preview = preview
        self._previewed = False
        self.active = False
        self.item = None
        self.owner = None
        self.value = None
        self.original_value = None
        self.message = ""

    def clear(self):
        self._finish_preview()
        self.active = False
        self.item = None
        self.owner = None
        self.value = None
        self.original_value = None
        self.message = ""

    def begin(self, item, owner):
        if item["type"] == "action":
            return "ignored"
        if item.get("disabled"):
            self.message = "Coming soon!"
            return "disabled"
        if getattr(owner, "setting_is_locked", lambda attr: False)(item["attr"]):
            self.message = getattr(
                owner,
                "setting_lock_message",
                lambda attr: "This setting is currently locked.",
            )(item["attr"])
            return "locked"

        self.active = True
        self.item = item
        self.owner = owner
        self.value = getattr(owner, item["attr"])
        self.original_value = self.value
        if item["type"] == "keybind":
            self.message = "Press a key. Esc cancels."
        else:
            self.message = ""
        return "focused"

    def set_value(self, value):
        """Change an edit without saving; volume changes can preview live."""
        if not self.active or value == self.value:
            return False
        self.value = value
        self.message = ""
        if self.item.get("type") == "slider":
            slider_tick(value, self.item.get("min", 0), self.item.get("max", 10))
        if self.preview is not None and self.item.get("display") == "volume":
            self._previewed = True
            self.preview(self.item, value)
        return True

    def _finish_preview(self):
        if self._previewed:
            self._previewed = False
            self.preview(self.item, None)

    def cancel(self):
        if not self.active:
            return "ignored"
        self.active = False
        self._finish_preview()
        self.message = "Changes discarded."
        return "cancelled"

    def commit(self):
        if not self.active:
            return "ignored"
        if getattr(self.owner, "setting_is_locked", lambda attr: False)(self.item["attr"]):
            self.active = False
            self._finish_preview()
            self.message = self.owner.setting_lock_message(self.item["attr"])
            return "locked"
        setattr(self.owner, self.item["attr"], self.value)
        self.owner.save()
        self.active = False
        self._finish_preview()
        self.message = ""
        return "saved"

    def _keybind_conflict(self, candidate):
        current_attr = self.item["attr"]
        current_group = self.item.get(
            "conflict_group",
            KEYBIND_CONFLICT_GROUPS.get(current_attr, "default"),
        )
        fields = getattr(
            self.owner,
            "_keybind_fields",
            getattr(self.owner, "_persistent_fields", {}),
        )
        for attr in fields:
            if attr == current_attr:
                continue
            if KEYBIND_CONFLICT_GROUPS.get(attr, "default") != current_group:
                continue
            existing = str(getattr(self.owner, attr, "")).lower()
            if existing == candidate:
                return attr
        return None

    def handle_key(self, pressed):
        """Apply one key event and return a small UI action string."""
        if not self.active or not isinstance(pressed, str):
            return "ignored"

        key_name = pressed.lower()
        setting_type = self.item["type"]

        # key(mouse=true) can return this sentinel after consuming a mouse-only
        # console event. it is not a key the player attempted to bind.
        if key_name == "timeout":
            return "ignored"

        if setting_type == "keybind":
            if key_name == "esc":
                return self.cancel()
            allowed_keys = self.item.get("allowed_keys")
            if allowed_keys and key_name not in allowed_keys:
                choices = " or ".join(key.upper() for key in allowed_keys)
                self.message = (
                    f"{self.item['name']} can only be assigned to {choices}."
                )
                return "error"
            if (key_name in RESERVED_KEYBINDS or key_name in self.item.get("reserved_keys", ())
                    or key_name.startswith("ctrl/")):
                self.message = f"{pressed!r} is reserved; press another key."
                return "error"
            conflict = self._keybind_conflict(key_name)
            if conflict:
                self.message = f"That key is already assigned to {conflict}."
                return "error"
            self.value = key_name
            return self.commit()

        if key_name == "esc":
            return self.cancel()

        # back keeps a non-keybinding edit, just like enter. when rebinding a
        # key, b/q above still mean the actual key being assigned.
        if key_name == str(getattr(self.owner, "back", "b")).lower():
            key_name = "enter"

        if setting_type == "bool":
            if key_name not in ("enter", "space"):
                return "ignored"
            self.value = not self.value
            return self.commit()

        if key_name == "enter":
            return self.commit()

        if setting_type == "choice":
            choices = self.item.get("choices", [])
            if not choices:
                self.message = "This setting has no available choices."
                return "error"

            direction = 0
            if key_name in ("left", "a"):
                direction = -1
            elif key_name in ("right", "d"):
                direction = 1
            if not direction:
                return "ignored"

            try:
                current_index = choices.index(self.value)
            except ValueError:
                current_index = 0
            new_index = (current_index + direction) % len(choices)
            self.set_value(choices[new_index])
            return "changed"

        if setting_type == "slider":
            direction = 0
            if key_name in ("left", "a"):
                direction = -1
            elif key_name in ("right", "d"):
                direction = 1
            if not direction:
                return "ignored"

            step = self.item.get("step", 1)
            minimum = self.item.get("min", self.value)
            maximum = self.item.get("max", self.value)
            new_value = max(
                minimum,
                min(maximum, self.value + direction * step),
            )
            if isinstance(step, float):
                decimals = max(0, len(str(step).partition(".")[2]))
                new_value = round(new_value, decimals)
            if new_value == self.value:
                return "ignored"
            self.set_value(new_value)
            return "changed"

        self.message = f"Unsupported setting type: {setting_type}."
        return "error"
