"""Input regressions using mocked terminal I/O; never starts the game."""
import collections
import contextlib
import os
import unittest
from unittest.mock import Mock, patch
from Scripts import console_input as console


@unittest.skipIf(os.name == 'nt', 'POSIX terminal input')
class PosixPollingChecks(unittest.TestCase):
    def setUp(self):
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        for name, value in (
            ('_posix_input_buffer', bytearray()), ('_posix_escape_started', None),
            ('_posix_pressed_button', None), ('_posix_last_click', None),
            ('_event_queue', collections.deque()),
        ):
            self.stack.enter_context(patch.object(console, name, value))
        self.stack.enter_context(patch.object(console.sys, 'stdin', Mock(fileno=lambda: 123)))
        for name in ('_ensure_raw_mode', '_set_mouse_mode', '_set_shortcut_mode'):
            self.stack.enter_context(patch.object(console, name))
        self.readable = self.stack.enter_context(patch.object(console.select, 'select', return_value=([], [], [])))
        self.read = self.stack.enter_context(patch.object(console.os, 'read'))
        self.clock = self.stack.enter_context(patch.object(console.time, 'monotonic', return_value=100.0))

    def poll(self, chunk=None, mouse=False):
        self.readable.side_effect = [([123], [], []), ([], [], [])] if chunk else None
        self.readable.return_value = ([], [], [])
        self.read.return_value = chunk
        return console.key(timeout=0, mouse=mouse)

    def test_split_mouse_reports_never_become_house_shortcut(self):
        report = b'\x1b[<0;10;20m'
        for split in range(1, len(report)):
            with self.subTest(split=split):
                console._posix_input_buffer.clear()
                console._posix_escape_started = None
                self.assertEqual(self.poll(report[:split]), 'TIMEOUT')
                self.assertEqual(bytes(console._posix_input_buffer), report[:split])
                # Incoming report completes after the next poll. Mouse is disabled
                # on the village screen, so only the subsequent real key survives.
                self.assertEqual(self.poll(report[split:] + b'q'), 'q')
                self.assertEqual(self.poll(), 'TIMEOUT')

    def test_fragmented_report_survives_slow_completion(self):
        self.assertEqual(self.poll(b'\x1b[<0;1'), 'TIMEOUT')
        self.clock.return_value += 1
        self.assertEqual(self.poll(), 'TIMEOUT')
        self.assertEqual(self.poll(b'0;20m' + b'q'), 'q')

    def test_mouse_enabled_still_receives_complete_event(self):
        self.assertEqual(self.poll(b'\x1b[<0;1', mouse=True), 'TIMEOUT')
        event = self.poll(b'0;20M', mouse=True)
        self.assertEqual(event['type'], 'mouse')
        self.assertEqual((event['x'], event['y']), (9, 19))
        self.assertEqual(event['event'], 'down')

    def test_real_escape_and_house_key_remain_available(self):
        self.assertEqual(self.poll(b'\x1b'), 'TIMEOUT')
        self.clock.return_value += .04
        self.assertEqual(self.poll(), 'esc')
        self.assertEqual(self.poll(b'1'), '1')

    def test_split_arrow_key_is_preserved(self):
        self.assertEqual(self.poll(b'\x1b['), 'TIMEOUT')
        self.assertEqual(self.poll(b'A'), 'up')
