"""Cross-platform single-key and terminal mouse input.

The public API is intentionally unchanged::

    key(timeout=None, mouse=False) -> str | dict | "TIMEOUT"

Windows uses Console Input Records so its established behavior is preserved.
macOS and Linux use the standard POSIX terminal APIs and decode the ANSI input
sequences emitted by terminal emulators.  Mouse coordinates are zero-based on
every platform.
"""

import atexit
import collections
import os
import math
import re
import sys
import time

_scroll_sensitivity = 10
_scroll_progress = 0


def set_scroll_sensitivity(value):
    """Set wheel delivery in tenths and discard progress from the old scale."""
    global _scroll_sensitivity, _scroll_progress
    sensitivity = max(1, min(10, round(float(value) * 10)))
    if sensitivity != _scroll_sensitivity:
        _scroll_sensitivity = sensitivity
        _scroll_progress = 0


# While a scene moves behind a screen, this draws what is due and returns how
# long the next picture may wait, or None when nothing moves.
idle_painter = None
# Called after a key or a click, so its result is shown without waiting.
answer = None
_hovering = _stepping = False
# Keys that only move a selection.
STEPS = {"up", "down", "left", "right", "tab", "shift/tab"}


def _deliver_event(event):
    global _scroll_progress
    if _scroll_sensitivity == 10 or not isinstance(event, dict) or event.get("event") != "wheel":
        return True
    delta = event.get("delta", 0)
    if not delta:
        return False
    direction = 1 if delta > 0 else -1
    if _scroll_progress * direction < 0:
        _scroll_progress = 0
    # ANSI reports 120 per tick. Win32 may report fractional wheel ticks.
    steps, remainder = divmod(abs(_scroll_progress) + abs(delta) * _scroll_sensitivity, 1200)
    _scroll_progress = direction * remainder
    return steps > 0


_event_queue = collections.deque()


# ---------------------------------------------------------------------------
# Pure POSIX-sequence parsing helpers
# ---------------------------------------------------------------------------
# These helpers do not import POSIX-only modules, which keeps the module
# importable and testable on Windows as well.
_NEED_MORE = object()
_IGNORED = object()
_POSIX_MOUSE_RE = re.compile(rb"^\x1b\[<(\d+);(\d+);(\d+)([Mm])")
_posix_input_buffer = bytearray()
_posix_ctrl_h_enabled = False
_posix_escape_started = None
_posix_pressed_button = None
_posix_last_click = None
_terminal_background_color = None
_terminal_background_checked = False
_BACKGROUND_REPLY = re.compile(rb"\x1b\]11;rgb:([0-9a-fA-F]{1,4})/([0-9a-fA-F]{1,4})/([0-9a-fA-F]{1,4})(?:\x07|\x1b\\)")


def _read_background_reply(buffer):
    global _terminal_background_color
    reply = _BACKGROUND_REPLY.search(buffer)
    if reply is None:
        return False
    _terminal_background_color = tuple(round(int(value, 16) * 255 / (16 ** len(value) - 1)) for value in reply.groups())
    del buffer[reply.start():reply.end()]
    return True


def terminal_background():
    global _terminal_background_checked, _terminal_background_color
    if _terminal_background_checked:
        return _terminal_background_color
    if not sys.stdin.isatty() or not sys.stdout.isatty():
        return None
    _terminal_background_checked = True
    try:
        if os.name == "nt":
            class ScreenInfo(ctypes.Structure):
                _fields_ = [
                    ("cbSize", wintypes.DWORD), ("dwSize", COORD),
                    ("dwCursorPosition", COORD), ("wAttributes", wintypes.WORD),
                    ("srWindow", ctypes.c_short * 4), ("dwMaximumWindowSize", COORD),
                    ("wPopupAttributes", wintypes.WORD), ("bFullscreenSupported", wintypes.BOOL),
                    ("ColorTable", wintypes.DWORD * 16),
                ]
            info = ScreenInfo()
            info.cbSize = ctypes.sizeof(info)
            query = _kernel32.GetConsoleScreenBufferInfoEx
            query.argtypes = [wintypes.HANDLE, ctypes.POINTER(ScreenInfo)]
            if query(_kernel32.GetStdHandle(-11), ctypes.byref(info)):
                color = info.ColorTable[(info.wAttributes >> 4) & 15]
                _terminal_background_color = (color & 255, (color >> 8) & 255, (color >> 16) & 255)
        else:
            descriptor = sys.stdin.fileno()
            _ensure_raw_mode(descriptor)
            sys.stdout.write("\x1b]11;?\x1b\\")
            sys.stdout.flush()
            deadline = time.monotonic() + 0.08
            while time.monotonic() < deadline:
                if _read_background_reply(_posix_input_buffer):
                    break
                remaining = max(0, deadline - time.monotonic())
                if not select.select([descriptor], [], [], remaining)[0]:
                    break
                data = os.read(descriptor, 4096)
                if not data:
                    break
                _posix_input_buffer.extend(data)
            _read_background_reply(_posix_input_buffer)
    except (AttributeError, OSError, ValueError):
        pass
    return _terminal_background_color



def _posix_modifier_prefix(parameter):
    """Map terminal modifier bits to the public ctrl/alt names.

    CSI modifiers are encoded as one plus a bitmask: Alt/Option is bit 2,
    Ctrl is bit 4, and Super/Command is bit 8.  Command intentionally shares
    the existing Ctrl output name on macOS.
    """
    try:
        modifier_bits = int(parameter) - 1
    except (TypeError, ValueError):
        return ""
    if modifier_bits & (4 | 8 | 32):
        return "ctrl/"
    if modifier_bits & 2:
        return "alt/"
    return ""


def _posix_alt_character(buffer):
    """Consume and return an ESC-prefixed printable character, if complete."""
    if len(buffer) < 2:
        return _NEED_MORE
    first = buffer[1]
    if 33 <= first <= 126:
        del buffer[:2]
        return "alt/" + chr(first)

    if 0xC2 <= first <= 0xDF:
        width = 2
    elif 0xE0 <= first <= 0xEF:
        width = 3
    elif 0xF0 <= first <= 0xF4:
        width = 4
    else:
        return _IGNORED
    if len(buffer) < width + 1:
        return _NEED_MORE
    try:
        character = bytes(buffer[1:width + 1]).decode("utf-8")
    except UnicodeDecodeError:
        return _IGNORED
    if not character.isprintable():
        return _IGNORED
    del buffer[:width + 1]
    return "alt/" + character


_mouse_hover_enabled = False


def _posix_mouse_event(code, x, y, terminator):
    """Translate one SGR mouse report to the Win32-compatible public shape."""
    global _posix_last_click, _posix_pressed_button

    # SGR coordinates are one-based; the existing game API is zero-based.
    x = max(0, x - 1)
    y = max(0, y - 1)
    button_code = code & 0b11
    button = {0: "left", 1: "middle", 2: "right"}.get(button_code)

    if code & 64:  # wheel event (64 = up, 65 = down)
        delta = 120 if button_code == 0 else -120
        return {
            "type": "mouse",
            "event": "wheel",
            "delta": delta,
            "x": x,
            "y": y,
        }

    # no buttons held: this is hover, not a release
    if code & 32 and button_code == 3 and terminator != b"m":
        return {"type": "mouse", "event": "move", "x": x, "y": y}

    if terminator == b"m" or button_code == 3:
        released = _posix_pressed_button or button
        _posix_pressed_button = None
        if released:
            return {
                "type": "mouse",
                "event": "up",
                "button": released,
                "x": x,
                "y": y,
            }
        return _IGNORED

    if code & 32:  # motion while a button is held
        _posix_last_click = None
        dragged = button or _posix_pressed_button
        _posix_pressed_button = dragged
        # The Windows implementation intentionally exposes left-button drags
        # only, so do the same on POSIX terminals.
        if dragged == "left":
            return {
                "type": "mouse",
                "event": "drag",
                "button": "left",
                "x": x,
                "y": y,
            }
        return _IGNORED

    if button:
        _posix_pressed_button = button
        now = time.monotonic()
        click = (button, x, y)
        if (
            _posix_last_click is not None
            and _posix_last_click[:3] == click
            and now - _posix_last_click[3] <= 0.5
        ):
            _posix_last_click = None
            return {
                "type": "mouse",
                "event": "double",
                "button": button,
                "x": x,
                "y": y,
            }
        _posix_last_click = (*click, now)
        return {
            "type": "mouse",
            "event": "down",
            "button": button,
            "x": x,
            "y": y,
        }
    return _IGNORED


def _extract_posix_event(buffer):
    """Remove and return one decoded event from a byte buffer."""
    if not buffer:
        return _NEED_MORE

    first = buffer[0]
    if first == 0x1B:
        if bytes(buffer).startswith(b"\x1b]11;"):
            if _read_background_reply(buffer):
                return _IGNORED
            terminator = re.search(rb"\x07|\x1b\\", buffer)
            if terminator is None:
                return _NEED_MORE
            del buffer[:terminator.end()]
            return _IGNORED
        mouse_match = _POSIX_MOUSE_RE.match(buffer)
        if mouse_match:
            code, x, y = (int(value) for value in mouse_match.groups()[:3])
            terminator = mouse_match.group(4)
            match_end = mouse_match.end()
            del buffer[:match_end]
            # Keep only the newest contiguous hover position. Never pass over
            # a click, release, drag, wheel report, key or incomplete sequence.
            if code & 32 and code & 3 == 3 and not code & 64 and terminator == b"M":
                while True:
                    following = _POSIX_MOUSE_RE.match(buffer)
                    if following is None:
                        break
                    next_code = int(following.group(1))
                    if not (next_code & 32 and next_code & 3 == 3
                            and not next_code & 64 and following.group(4) == b"M"):
                        break
                    code, x, y = (int(value) for value in following.groups()[:3])
                    del buffer[:following.end()]
            return _posix_mouse_event(
                code,
                x,
                y,
                terminator,
            )

        if bytes(buffer).startswith(b"\x1b[<"):
            # An SGR report is still arriving unless its M/m terminator is
            # present.  A malformed completed report is discarded safely.
            terminator_index = next(
                (
                    index
                    for index, value in enumerate(buffer[3:], start=3)
                    if value in (ord("M"), ord("m"))
                ),
                None,
            )
            if terminator_index is None:
                return _NEED_MORE
            del buffer[:terminator_index + 1]
            return _IGNORED

        if bytes(buffer).startswith(b"\x1b["):
            final_index = next(
                (
                    index
                    for index, value in enumerate(buffer[2:], start=2)
                    if 0x40 <= value <= 0x7E
                ),
                None,
            )
            if final_index is None:
                return _NEED_MORE
            final = chr(buffer[final_index])
            parameters = bytes(buffer[2:final_index]).decode("ascii", "ignore")
            del buffer[:final_index + 1]

            # Kitty/CSI-u enhanced keyboard reports expose modifiers that a
            # terminal can distinguish, including macOS Option and Command.
            if final == "u":
                fields = parameters.split(";")
                if len(fields) > 1 and fields[1].partition(":")[2] == "3":
                    return _IGNORED
                try:
                    character = chr(int(fields[0].split(":", 1)[0]))
                except (ValueError, OverflowError):
                    return _IGNORED
                prefix = _posix_modifier_prefix(
                    fields[1].split(":", 1)[0] if len(fields) > 1 else 1
                )
                key_name = {
                    "\r": "enter",
                    "\n": "enter",
                    " ": "space",
                    "\t": "tab",
                    "\x1b": "esc",
                    "\x08": "backspace",
                    "\x7f": "backspace",
                }.get(character, character)
                if key_name == "tab" and len(fields) > 1 and fields[1].split(":", 1)[0] == "2":
                    return "shift/tab"
                if key_name != character or character.isprintable():
                    return prefix + key_name
                return _IGNORED

            if final == "~":
                fields = parameters.split(";")
                if fields[0] == "27" and len(fields) == 3:
                    try:
                        character = chr(int(fields[2]))
                    except (ValueError, OverflowError):
                        return _IGNORED
                    if character in ("\r", "\n"):
                        character = "enter"
                    return _posix_modifier_prefix(fields[1]) + character.lower() if character.isprintable() else _IGNORED
                key_name = {"1": "home", "7": "home", "4": "end", "8": "end", "3": "delete", "5": "pageup", "6": "pagedown", "24": "f12"}.get(fields[0])
                if key_name:
                    prefix = _posix_modifier_prefix(fields[1]) if len(fields) > 1 else ""
                    return prefix + key_name
                return _IGNORED

            if final == "Z":
                return "shift/tab"
            key_name = {
                "A": "up",
                "B": "down",
                "C": "right",
                "D": "left",
                "H": "home",
                "F": "end",
            }.get(final)
            if key_name is None:
                return _IGNORED
            fields = parameters.split(";")
            prefix = _posix_modifier_prefix(fields[-1]) if len(fields) > 1 else ""
            return prefix + key_name

        if bytes(buffer).startswith(b"\x1bO"):
            if len(buffer) < 3:
                return _NEED_MORE
            final = chr(buffer[2])
            del buffer[:3]
            return {
                "A": "up",
                "B": "down",
                "C": "right",
                "D": "left",
            }.get(final, _IGNORED)

        if len(buffer) == 1:
            return _NEED_MORE
        alt_character = _posix_alt_character(buffer)
        if alt_character is _NEED_MORE:
            return _NEED_MORE
        if alt_character is not _IGNORED:
            return alt_character
        del buffer[0]
        return "esc"

    if first == 9:
        del buffer[0]
        return "tab"
    if first in (10, 13):
        del buffer[0]
        # Some terminals can produce CRLF. Treat it as one Enter press.
        if first == 13 and buffer[:1] == b"\n":
            del buffer[0]
        return "enter"
    if first in (8, 127):
        del buffer[0]
        return "ctrl/h" if first == 8 and _posix_ctrl_h_enabled else "backspace"
    if first == 32:
        del buffer[0]
        return "space"
    if 1 <= first <= 26:
        del buffer[0]
        return "ctrl/" + chr(first + 96)
    if 33 <= first <= 126:
        del buffer[0]
        return chr(first)

    if 0xC2 <= first <= 0xDF:
        width = 2
    elif 0xE0 <= first <= 0xEF:
        width = 3
    elif 0xF0 <= first <= 0xF4:
        width = 4
    else:
        del buffer[0]
        return _IGNORED

    if len(buffer) < width:
        return _NEED_MORE
    encoded = bytes(buffer[:width])
    del buffer[:width]
    try:
        character = encoded.decode("utf-8")
    except UnicodeDecodeError:
        return _IGNORED
    return character if character.isprintable() else _IGNORED


if os.name == "nt":
    import ctypes
    from ctypes import wintypes

    # -----------------------------------------------------------------------
    # Windows Console Input backend
    # -----------------------------------------------------------------------
    STD_INPUT_HANDLE = -10
    INFINITE = 0xFFFFFFFF
    WAIT_OBJECT_0 = 0
    WAIT_TIMEOUT = 0x00000102

    ENABLE_PROCESSED_INPUT = 0x0001
    ENABLE_LINE_INPUT = 0x0002
    ENABLE_ECHO_INPUT = 0x0004
    ENABLE_MOUSE_INPUT = 0x0010
    ENABLE_EXTENDED_FLAGS = 0x0080
    ENABLE_QUICK_EDIT_MODE = 0x0040

    KEY_EVENT = 0x0001
    MOUSE_EVENT = 0x0002

    MOUSE_MOVED = 0x0001
    DOUBLE_CLICK = 0x0002
    MOUSE_WHEELED = 0x0004

    FROM_LEFT_1ST_BUTTON_PRESSED = 0x0001
    RIGHTMOST_BUTTON_PRESSED = 0x0002
    FROM_LEFT_2ND_BUTTON_PRESSED = 0x0004

    SHIFT_PRESSED = 0x0010
    LEFT_CTRL_PRESSED = 0x0008
    RIGHT_CTRL_PRESSED = 0x0004

    VK_LEFT = 0x25
    VK_UP = 0x26
    VK_RIGHT = 0x27
    VK_DOWN = 0x28
    VK_RETURN = 0x0D
    VK_ESCAPE = 0x1B
    VK_BACK = 0x08
    VK_SPACE = 0x20

    class COORD(ctypes.Structure):
        _fields_ = [("X", ctypes.c_short), ("Y", ctypes.c_short)]

    class CHAR_UNION(ctypes.Union):
        _fields_ = [
            ("UnicodeChar", wintypes.WCHAR),
            ("AsciiChar", ctypes.c_char),
        ]

    class KEY_EVENT_RECORD(ctypes.Structure):
        _fields_ = [
            ("bKeyDown", ctypes.c_int),
            ("wRepeatCount", wintypes.WORD),
            ("wVirtualKeyCode", wintypes.WORD),
            ("wVirtualScanCode", wintypes.WORD),
            ("uChar", CHAR_UNION),
            ("dwControlKeyState", wintypes.DWORD),
        ]

    class MOUSE_EVENT_RECORD(ctypes.Structure):
        _fields_ = [
            ("dwMousePosition", COORD),
            ("dwButtonState", wintypes.DWORD),
            ("dwControlKeyState", wintypes.DWORD),
            ("dwEventFlags", wintypes.DWORD),
        ]

    class WINDOW_BUFFER_SIZE_RECORD(ctypes.Structure):
        _fields_ = [("dwSize", COORD)]

    class MENU_EVENT_RECORD(ctypes.Structure):
        _fields_ = [("dwCommandId", wintypes.UINT)]

    class FOCUS_EVENT_RECORD(ctypes.Structure):
        _fields_ = [("bSetFocus", ctypes.c_int)]

    class EVENT_UNION(ctypes.Union):
        _fields_ = [
            ("KeyEvent", KEY_EVENT_RECORD),
            ("MouseEvent", MOUSE_EVENT_RECORD),
            ("WindowBufferSizeEvent", WINDOW_BUFFER_SIZE_RECORD),
            ("MenuEvent", MENU_EVENT_RECORD),
            ("FocusEvent", FOCUS_EVENT_RECORD),
        ]

    class INPUT_RECORD(ctypes.Structure):
        _fields_ = [("EventType", wintypes.WORD), ("Event", EVENT_UNION)]

    _kernel32 = ctypes.windll.kernel32
    _kernel32.GetStdHandle.argtypes = [wintypes.DWORD]
    _kernel32.GetStdHandle.restype = wintypes.HANDLE
    _kernel32.GetConsoleMode.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    _kernel32.SetConsoleMode.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    _kernel32.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    _kernel32.WaitForSingleObject.restype = wintypes.DWORD
    _kernel32.GetNumberOfConsoleInputEvents.argtypes = [wintypes.HANDLE, ctypes.POINTER(wintypes.DWORD)]
    _kernel32.ReadConsoleInputW.argtypes = [wintypes.HANDLE, ctypes.POINTER(INPUT_RECORD), wintypes.DWORD, ctypes.POINTER(wintypes.DWORD)]
    _stdin_handle = None
    _original_mode = None
    _base_mode = None
    _current_mouse_enabled = None
    _prev_button_state = 0

    def _restore_console():
        if _original_mode is not None and _stdin_handle is not None:
            _kernel32.SetConsoleMode(_stdin_handle, _original_mode)

    def _init_console():
        global _stdin_handle, _original_mode, _base_mode
        global _current_mouse_enabled

        _stdin_handle = _kernel32.GetStdHandle(STD_INPUT_HANDLE)
        if _stdin_handle == wintypes.HANDLE(-1).value:
            raise OSError("GetStdHandle failed")

        mode = wintypes.DWORD()
        if not _kernel32.GetConsoleMode(_stdin_handle, ctypes.byref(mode)):
            raise OSError("GetConsoleMode failed")
        _original_mode = mode.value

        _base_mode = _original_mode
        _base_mode &= ~(
            ENABLE_LINE_INPUT | ENABLE_ECHO_INPUT | ENABLE_PROCESSED_INPUT | ENABLE_MOUSE_INPUT
        )
        _base_mode &= ~ENABLE_QUICK_EDIT_MODE
        _base_mode |= ENABLE_EXTENDED_FLAGS

        _kernel32.SetConsoleMode(_stdin_handle, _base_mode)
        _current_mouse_enabled = False
        atexit.register(_restore_console)

    def _set_mouse_mode(enable):
        global _current_mouse_enabled
        if _current_mouse_enabled == enable:
            return
        new_mode = (_base_mode & ~ENABLE_MOUSE_INPUT) | (ENABLE_MOUSE_INPUT if enable else 0)
        _kernel32.SetConsoleMode(_stdin_handle, new_mode)
        _current_mouse_enabled = enable

    def _button_name(state_bits):
        if state_bits & FROM_LEFT_1ST_BUTTON_PRESSED:
            return "left"
        if state_bits & RIGHTMOST_BUTTON_PRESSED:
            return "right"
        if state_bits & FROM_LEFT_2ND_BUTTON_PRESSED:
            return "middle"
        return None

    def _process_key_event(record):
        event = record.Event.KeyEvent
        virtual_key = event.wVirtualKeyCode
        ctrl_held = event.dwControlKeyState & (
            LEFT_CTRL_PRESSED | RIGHT_CTRL_PRESSED
        )

        if ctrl_held and 0x41 <= virtual_key <= 0x5A:
            return "ctrl/" + chr(virtual_key + 32)

        if virtual_key == 0x09:
            if event.dwControlKeyState & SHIFT_PRESSED:
                return "shift/tab"
            return "tab"

        special = {
            0x21: "pageup",
            0x22: "pagedown",
            0x7B: "f12",
            VK_LEFT: "left",
            VK_RIGHT: "right",
            VK_UP: "up",
            VK_DOWN: "down",
            VK_RETURN: "enter",
            VK_ESCAPE: "esc",
            VK_BACK: "backspace",
            VK_SPACE: "space",
            0x24: "home",
            0x23: "end",
            0x2E: "delete",
        }
        if virtual_key in special:
            return special[virtual_key]

        character = event.uChar.UnicodeChar
        if character and character != "\x00" and character.isprintable():
            return character
        return None

    def _process_mouse_event(record):
        global _prev_button_state

        mouse_event = record.Event.MouseEvent
        flags = mouse_event.dwEventFlags
        x = mouse_event.dwMousePosition.X
        y = mouse_event.dwMousePosition.Y

        if flags & DOUBLE_CLICK:
            button = _button_name(mouse_event.dwButtonState)
            if button:
                _prev_button_state = mouse_event.dwButtonState
                return {
                    "type": "mouse",
                    "event": "double",
                    "button": button,
                    "x": x,
                    "y": y,
                }
            return None

        if flags & MOUSE_WHEELED:
            delta = ctypes.c_short(mouse_event.dwButtonState >> 16).value
            return {
                "type": "mouse",
                "event": "wheel",
                "delta": delta,
                "x": x,
                "y": y,
            }

        if flags & MOUSE_MOVED:
            _prev_button_state = mouse_event.dwButtonState
            if mouse_event.dwButtonState & FROM_LEFT_1ST_BUTTON_PRESSED:
                return {
                    "type": "mouse",
                    "event": "drag",
                    "button": "left",
                    "x": x,
                    "y": y,
                }
            if _mouse_hover_enabled and not mouse_event.dwButtonState:
                return {"type": "mouse", "event": "move", "x": x, "y": y}
            return None

        current = mouse_event.dwButtonState
        previous = _prev_button_state
        _prev_button_state = current
        events = []

        changed_down = (current ^ previous) & current
        for bit, button in (
            (FROM_LEFT_1ST_BUTTON_PRESSED, "left"),
            (RIGHTMOST_BUTTON_PRESSED, "right"),
            (FROM_LEFT_2ND_BUTTON_PRESSED, "middle"),
        ):
            if changed_down & bit:
                events.append(
                    {
                        "type": "mouse",
                        "event": "down",
                        "button": button,
                        "x": x,
                        "y": y,
                    }
                )

        changed_up = (current ^ previous) & previous
        for bit, button in (
            (FROM_LEFT_1ST_BUTTON_PRESSED, "left"),
            (RIGHTMOST_BUTTON_PRESSED, "right"),
            (FROM_LEFT_2ND_BUTTON_PRESSED, "middle"),
        ):
            if changed_up & bit:
                events.append(
                    {
                        "type": "mouse",
                        "event": "up",
                        "button": button,
                        "x": x,
                        "y": y,
                    }
                )
        return events if events else None

    def _drain_console_events():
        available = wintypes.DWORD(0)
        if not _kernel32.GetNumberOfConsoleInputEvents(
            _stdin_handle,
            ctypes.byref(available),
        ):
            return
        if available.value == 0:
            return

        records = (INPUT_RECORD * available.value)()
        read_count = wintypes.DWORD(0)
        if not _kernel32.ReadConsoleInputW(
            _stdin_handle,
            records,
            len(records),
            ctypes.byref(read_count),
        ):
            raise OSError("ReadConsoleInputW failed")

        for index in range(read_count.value):
            record = records[index]
            if record.EventType == KEY_EVENT and record.Event.KeyEvent.bKeyDown:
                parsed = _process_key_event(record)
                if parsed is not None:
                    _event_queue.append(parsed)
            elif record.EventType == MOUSE_EVENT:
                parsed = _process_mouse_event(record)
                if parsed is None:
                    continue
                if isinstance(parsed, list):
                    _event_queue.extend(parsed)
                else:
                    _event_queue.append(parsed)

    def _read_key(timeout=None, mouse=False, hover=False, shortcuts=False):
        """Return one key/mouse event, or ``"TIMEOUT"`` when none arrives."""
        global _stdin_handle

        if _stdin_handle is None:
            _init_console()
        _set_mouse_mode(mouse)
        global _mouse_hover_enabled
        _mouse_hover_enabled = mouse and hover

        deadline = None if timeout is None else time.monotonic() + max(0, timeout)
        polled = False
        while True:
            while _event_queue:
                event = _event_queue.popleft()
                if isinstance(event, dict) and (not mouse or (event.get("event") == "move" and not _mouse_hover_enabled)):
                    continue
                if _deliver_event(event):
                    return event
                _set_mouse_mode(mouse)
                _mouse_hover_enabled = mouse and hover
            if polled and deadline is not None and time.monotonic() >= deadline:
                return "TIMEOUT"
            milliseconds = INFINITE if deadline is None else max(0, math.ceil((deadline - time.monotonic()) * 1000))
            result = _kernel32.WaitForSingleObject(_stdin_handle, milliseconds)
            if result == WAIT_TIMEOUT:
                return "TIMEOUT"
            if result != WAIT_OBJECT_0:
                raise RuntimeError("WaitForSingleObject returned unexpected value")
            _drain_console_events()
            polled = True
            # Coalesce only adjacent hover events; retain clicks, drags and wheels.
            events = type(_event_queue)()
            for event in _event_queue:
                if (events and isinstance(event, dict) and event.get("event") == "move"
                        and isinstance(events[-1], dict) and events[-1].get("event") == "move"):
                    events[-1] = event
                else:
                    events.append(event)
            _event_queue.clear()
            _event_queue.extend(events)

else:
    import select
    import termios
    import tty

    # -----------------------------------------------------------------------
    # macOS/Linux terminal backend
    # -----------------------------------------------------------------------
    _posix_mouse_enabled = None
    _posix_terminal_descriptor = None
    _posix_original_attributes = None

    def _ensure_raw_mode(descriptor):
        """Keep terminal input raw so bytes cannot be echoed between reads."""
        global _posix_terminal_descriptor, _posix_original_attributes

        if not os.isatty(descriptor):
            return
        if (
            _posix_terminal_descriptor == descriptor
            and _posix_original_attributes is not None
        ):
            return

        # There should only be one stdin terminal, but restore a previous
        # descriptor before switching if an embedding application replaces it.
        if (
            _posix_terminal_descriptor is not None
            and _posix_original_attributes is not None
        ):
            try:
                termios.tcsetattr(
                    _posix_terminal_descriptor,
                    termios.TCSANOW,
                    _posix_original_attributes,
                )
            except (OSError, termios.error):
                pass

        _posix_terminal_descriptor = descriptor
        _posix_original_attributes = termios.tcgetattr(descriptor)
        # Cbreak mode provides immediate, no-echo input while preserving the
        # output processing (notably ONLCR) that keeps printed newlines aligned
        # on macOS terminals. Full raw mode disables that output translation.
        tty.setcbreak(descriptor, termios.TCSANOW)
        # Darwin's extended line discipline consumes Ctrl+O as VDISCARD
        # even in cbreak mode. Keep signals and newline handling, but give
        # extended editing shortcuts to the game.
        attributes = termios.tcgetattr(descriptor)
        attributes[3] &= ~(termios.IEXTEN | getattr(termios, "FLUSHO", 0))
        termios.tcsetattr(descriptor, termios.TCSANOW, attributes)

    def _set_mouse_mode(enable, hover=False):
        """Toggle basic, drag, and SGR-coordinate mouse reporting."""
        global _posix_mouse_enabled
        mode = 3 if enable and hover else 2 if enable else False
        if _posix_mouse_enabled == mode:
            return
        if _posix_mouse_enabled is None and not enable:
            _posix_mouse_enabled = False
            return
        if getattr(sys.stdout, "isatty", lambda: False)():
            if enable:
                sequence = "\x1b[?1002l\x1b[?1003l\x1b[?1000h\x1b[?1006h"
                sequence += "\x1b[?1003h" if hover else "\x1b[?1002h"
            else:
                sequence = "\x1b[?1006l\x1b[?1003l\x1b[?1002l\x1b[?1000l"
            try:
                sys.stdout.write(sequence)
                sys.stdout.flush()
            except (OSError, ValueError):
                pass
        _posix_mouse_enabled = mode

    # A moving mouse reports far more often than a screen can usefully redraw.
    # Positions closer together than this are merged into the newest one.
    HOVER_INTERVAL = 1 / 30
    _hover_delivered = 0.0
    _posix_shortcuts_enabled = False

    def _set_shortcut_mode(enable):
        global _posix_shortcuts_enabled
        if enable == _posix_shortcuts_enabled:
            return
        if not getattr(sys.stdout, "isatty", lambda: False)():
            return
        # ask supporting terminals to send modified keys, including Command
        sequence = "\x1b[>1u" if enable else "\x1b[<u"
        try:
            sys.stdout.write(sequence)
            sys.stdout.flush()
        except (OSError, ValueError):
            return
        _posix_shortcuts_enabled = enable

    def _restore_console():
        _set_shortcut_mode(False)
        if _posix_mouse_enabled:
            _set_mouse_mode(False)
        if (
            _posix_terminal_descriptor is not None
            and _posix_original_attributes is not None
        ):
            try:
                termios.tcsetattr(
                    _posix_terminal_descriptor,
                    termios.TCSANOW,
                    _posix_original_attributes,
                )
            except (OSError, termios.error):
                pass

    atexit.register(_restore_console)

    def _queued_event(mouse, hover=False):
        global _mouse_hover_enabled
        while _event_queue:
            event = _event_queue.popleft()
            if isinstance(event, dict) and (not mouse or (event.get("event") == "move" and not _mouse_hover_enabled)):
                continue
            if _deliver_event(event):
                return event
            _set_mouse_mode(mouse, hover=hover)
            _mouse_hover_enabled = mouse and hover
        return None

    def _read_key(timeout=None, mouse=False, hover=False, shortcuts=False):
        """Return one key/mouse event, or ``"TIMEOUT"`` when none arrives."""
        try:
            descriptor = sys.stdin.fileno()
        except (AttributeError, OSError, ValueError) as error:
            raise OSError("Standard input does not expose a terminal handle") from error

        _ensure_raw_mode(descriptor)
        _set_mouse_mode(mouse, hover=hover)
        _set_shortcut_mode(True)
        global _mouse_hover_enabled, _posix_escape_started, _hover_delivered
        _mouse_hover_enabled = mouse and hover

        queued = _queued_event(mouse, hover)
        if queued is not None:
            return queued

        start = time.monotonic()
        deadline = None if timeout is None else start + max(0.0, float(timeout))
        escape_deadline = None
        immediate_poll_pending = timeout is not None and float(timeout) <= 0
        held = None

        try:
            while True:
                event = _extract_posix_event(_posix_input_buffer)
                if held is not None and event is _NEED_MORE:
                    # Wait for a newer position, but never past the next frame.
                    until = _hover_delivered + HOVER_INTERVAL
                    if deadline is not None:
                        until = min(until, deadline)
                    now = time.monotonic()
                    if now < until and select.select([descriptor], [], [], until - now)[0]:
                        incoming = os.read(descriptor, 4096)
                        if not incoming:
                            raise EOFError("Standard input closed")
                        _posix_input_buffer.extend(incoming)
                        continue
                    _hover_delivered = time.monotonic()
                    return held
                if event is not _NEED_MORE:
                    escape_deadline = None
                    _posix_escape_started = None
                    if event is _IGNORED:
                        continue
                    if isinstance(event, dict) and (not mouse or (event.get("event") == "move" and not _mouse_hover_enabled)):
                        continue
                    if isinstance(event, dict) and event.get("event") == "move":
                        if held is not None or time.monotonic() - _hover_delivered < HOVER_INTERVAL:
                            held = event
                            continue
                        _hover_delivered = time.monotonic()
                    elif held is not None:
                        # A click or key follows the newest position at once.
                        _event_queue.append(event)
                        return held
                    if _deliver_event(event):
                        return event
                    _set_mouse_mode(mouse, hover=hover)
                    _mouse_hover_enabled = mouse and hover
                    continue

                now = time.monotonic()
                if _posix_input_buffer == b"\x1b":
                    # A lone Escape needs a short grace period, including across
                    # nonblocking polls: it may be the first byte of a report.
                    if _posix_escape_started is None:
                        _posix_escape_started = now
                    escape_deadline = _posix_escape_started + 0.03
                    if now >= escape_deadline:
                        del _posix_input_buffer[0]
                        _posix_escape_started = None
                        return "esc"
                else:
                    # Once a sequence prefix has arrived, wait for its ending.
                    # Removing ESC would expose mouse coordinates as key presses.
                    escape_deadline = None
                    _posix_escape_started = None

                if (
                    deadline is not None
                    and now >= deadline
                    and not immediate_poll_pending
                ):
                    return "TIMEOUT"

                waits = []
                if deadline is not None:
                    waits.append(max(0.0, deadline - now))
                if escape_deadline is not None:
                    waits.append(max(0.0, escape_deadline - now))
                wait_time = min(waits) if waits else None

                readable, _, _ = select.select([descriptor], [], [], wait_time)
                immediate_poll_pending = False
                if not readable:
                    if deadline is not None and time.monotonic() >= deadline:
                        return "TIMEOUT"
                    continue
                incoming = os.read(descriptor, 4096)
                if not incoming:
                    raise EOFError("Standard input closed")
                _posix_input_buffer.extend(incoming)
        finally:
            # Raw/no-echo mode intentionally remains active between key()
            # calls. Restoring it here creates a window where macOS echoes a
            # key or mouse report at the current cursor position.
            pass


def hovering():
    """Whether the latest input was only the mouse moving."""
    return _hovering


def browsing():
    """Whether the latest input only moved a selection, with the mouse, the wheel or the arrow keys."""
    return _hovering or _stepping


def key(timeout=None, mouse=False, hover=False, shortcuts=False):
    """Return one key/mouse event, or ``"TIMEOUT"`` when none arrives."""
    global _hovering, _stepping

    event = _wait_for_key(timeout, mouse, hover, shortcuts)
    _hovering = isinstance(event, dict) and event.get("event") == "move"
    _stepping = event.get("event") == "wheel" if isinstance(event, dict) else str(event).lower() in STEPS
    if answer is not None and event != "TIMEOUT" and not _hovering:
        answer()
    return event


def _wait_for_key(timeout, mouse, hover, shortcuts):
    if idle_painter is None:
        return _read_key(timeout, mouse, hover, shortcuts)
    deadline = None if timeout is None else time.monotonic() + max(0.0, float(timeout))
    while True:
        wait = idle_painter()
        if deadline is not None:
            left = max(0.0, deadline - time.monotonic())
            wait = left if wait is None else min(wait, left)
        event = _read_key(wait, mouse, hover, shortcuts)
        if event != "TIMEOUT" or deadline is not None and time.monotonic() >= deadline:
            return event
