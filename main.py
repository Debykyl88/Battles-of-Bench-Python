"""Battles of Bench entry point and compatibility exports for the original API."""
import sys

if __name__ == "__main__":
    # Clear before imports, save loading, or audio startup touch the terminal.
    sys.stdout.write("\033c\033[2J\033[3J\033[1;1H")
    sys.stdout.flush()

from Scripts import functions
from Scripts.functions import initialize, start_sound_process


def __getattr__(name):
    """Keep legacy reads such as main.player and main.inventory available."""
    if name.startswith("__"):
        raise AttributeError(name)
    initialize()
    return getattr(functions, name)


def run():
    initialize()
    from Scripts.functions import game, cls, cursor, reset
    from Scripts.Screens.setup import startup

    start_sound_process()
    cls()
    cursor(False)
    game.goto = startup  # adjust to change your landing!
    try:
        while True:
            game.goto()
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        cursor(True)
        print(reset, end="", flush=True)


if __name__ == "__main__":
    run()
