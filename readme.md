# Battles of Bench

A terminal RPG with equipment, fragments, local profile saves, keyboard/mouse
controls, and pygame or Apple spatial audio playback.

On macOS, launch `./run.command` using the existing `.venv` (Python 3.13).
Alternatively, use Python 3.12+:

```sh
python -m pip install -r requirements.txt
python main.py
```

Use a UTF-8 terminal; the established UI fits 126 columns by 36 rows.

UI modules live under `Scripts/Screens/`, `Scripts/Settings/screen.py`, and
`Scripts/Tools/`. Shared functions and runtime globals live in `Scripts/functions.py`;
screens use ordinary names such as `player.hp` and `game.goto`. Saves, settings and assets remain
in their existing root folders. See [the documentation](Docs/README.md) for the
[module architecture](Docs/usage-and-architecture.md),
[data formats](Docs/data-and-file-reference.md), and
[validation results](Docs/refactor-validation.md).
