"""Battles of Bench entry point and compatibility exports for the original API."""
import os
import sys
from pathlib import Path


def ensure_game_dependencies():
    """Use the project environment when the launch interpreter is missing dependencies."""
    os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")
    try:
        if sys.version_info < (3, 12):
            raise ImportError("Python 3.12 or newer is required")
        import mutagen
        import numpy
        import pygame.mixer
        import pygame.sndarray
    except (ImportError, NotImplementedError, OSError) as error:
        root = Path(__file__).resolve().parent
        environments = [root / ".venv"]
        if sys.platform.startswith("linux"):
            environments.insert(0, root / ".venv-linux")
        windows = os.name == "nt"
        executable = "Scripts/python.exe" if windows else "bin/python"
        current = Path(sys.prefix).resolve()
        failure = str(error)
        if current not in {environment.resolve() for environment in environments}:
            for environment in environments:
                interpreter = environment / executable
                if interpreter.is_file():
                    arguments = [str(interpreter), str(root / "main.py"), *sys.argv[1:]]
                    try:
                        if windows:
                            from subprocess import call

                            raise SystemExit(call(arguments))
                        os.execv(str(interpreter), arguments)
                    except OSError as launch_error:
                        failure = str(launch_error)
        requirements = root / "requirements.txt"
        raise SystemExit(
            f"Battles of Bench requires Python 3.12 or newer and its game dependencies ({failure}).\n"
            f'With a supported Python, run: python -m pip install -r "{requirements}"'
        ) from None


if __name__ == "__main__":
    ensure_game_dependencies()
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
    # Open audio output while player/settings/profile data are still loading.
    start_sound_process()
    initialize()
    from Scripts.functions import game, cls, cursor, reset
    from Scripts.Screens.setup import startup
    from Scripts.Screens.game_output import game_output

    game.goto = startup  # adjust to change your landing!
    try:
        with game_output():
            cls()
            cursor(False)
            while True:
                game.goto()
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        cursor(True)
        print(reset, end="", flush=True)


if __name__ == "__main__":
    run()
