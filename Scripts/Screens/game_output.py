"""Keeps everything the game prints inside its 126 by 36 cells."""
from contextlib import contextmanager, redirect_stdout
import shutil
import sys

from Scripts.Screens.terminal_frame import GameViewport, MAX_COLUMNS, MAX_ROWS


class ScreenOutput:
    """Stands in for standard output while the game runs."""
    records_terminal_bytes = True

    def __init__(self, stream):
        self.stream = stream
        size = shutil.get_terminal_size(fallback=(MAX_COLUMNS, MAX_ROWS))
        self.viewport = GameViewport(size.lines, size.columns)

    def __getattr__(self, name):
        return getattr(self.stream, name)

    def write(self, text):
        self.stream.write(self.viewport.render(text))
        return len(text)

    def paint(self, text):
        """Write a frame that is known to stay inside the game area.

        Animated scenes address every cell themselves and leave the cursor at
        the top left, so there is nothing for the viewport to correct.
        """
        if self.viewport.rows < MAX_ROWS or self.viewport.columns < MAX_COLUMNS:
            self.write(text)
            return
        if "\x1b#5" in text:
            self.viewport.double.clear()
        self.viewport.row = self.viewport.col = 1
        self.stream.write(text)


@contextmanager
def game_output():
    output = ScreenOutput(sys.stdout)
    output.stream.write("\x1b[?7l\x1b[H")
    try:
        with redirect_stdout(output):
            yield
    finally:
        output.stream.write("\x1b[H\x1b[?7h")
        output.stream.flush()
