"""Interactive sound-testing utility."""


def testsounds():
    from Scripts.audio_controls import apply_preset
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import cls, game, read_terminal_input, sound


    while True:
        # enter sound
        cls()
        name = (read_terminal_input(1, 1, prompt="Sound name, preset <name>, or back: ", allow_none=True) or "").strip()
        # if name is back, go back to main menu
        if name.lower() == "back":
            apply_preset("normal", duration=.15)
            game.goto = mainmenu
            return
        if name.lower().startswith("preset "):
            apply_preset(name.split(maxsplit=1)[1].lower())
            continue
        pitch = read_terminal_input(
            2,
            1,
            prompt="Enter pitch: ",
            expect="float",
            allow_none=True,
        )
        if pitch is None:
            pitch = 1.0
        sound(f"{name} {pitch}")


def sound_effects_tester():
    from Scripts.audio_controls import SOUND_PREVIEWS, preview_sound, stop_sound_preview
    from Scripts.console_input import key
    from Scripts.functions import bold, cls, game, reset, rgb, setting
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.Screens.terminal_frame import fit_text, terminal_frame
    from textwrap import wrap

    accent = rgb(186, 243, 219)
    subtle = rgb(151, 166, 182)
    white = rgb(240, 244, 249)
    selected = 0
    status = ""
    cls()

    def line(row, col, width, text):
        print(f"\x1b[{row};{col}H{fit_text(text, width)}", end="")

    try:
        while True:
            title, listen, usage, _, _, _ = SOUND_PREVIEWS[selected]
            with terminal_frame():
                line(3, 6, 112, f"{accent}{bold}Sound effects tester{reset}")
                line(4, 6, 112, f"{subtle}Compare the same sample with and without processing.{reset}")
                for index, (name, *_) in enumerate(SOUND_PREVIEWS):
                    focused = index == selected
                    mark = "› " if focused else "  "
                    color = accent + bold if focused else white
                    line(7 + index, 6, 37, f"{color}{mark}{name}{reset}")
                line(7, 48, 69, f"{accent}{bold}{title}{reset}")
                for row in range(9, 19):
                    line(row, 48, 69, "")
                line(9, 48, 69, f"{subtle}Listen for{reset}")
                for row, text in enumerate(wrap(listen, 65), 10):
                    line(row, 48, 69, f"{white}{text}{reset}")
                line(14, 48, 69, f"{subtle}Intended use{reset}")
                for row, text in enumerate(wrap(usage, 65), 15):
                    line(row, 48, 69, f"{white}{text}{reset}")
                if getattr(setting, "reduce_dramatic_audio", False):
                    line(20, 48, 69, f"{subtle}Reduce dramatic audio is on.{reset}")
                if getattr(setting, "disable_audio_completely", False) or getattr(setting, "master", 10) == 0:
                    line(21, 48, 69, f"{subtle}Audio is muted in Settings.{reset}")
                line(24, 48, 69, f"{accent}{status}{reset}")
                line(26, 48, 69, f"{subtle}Previews use the dedicated audio renderer.{reset}")
                line(27, 48, 69, f"{subtle}The output limiter protects against peaks in both modes.{reset}")
                line(33, 6, 112, f"{white}↑ ↓ Select   Enter Preview effect   Space Compare dry   S Stop   Esc Back{reset}")

            event = key(mouse=getattr(setting, "mouse_controls", False))
            if isinstance(event, dict):
                index = event.get("y", 0) - 6
                if event.get("button") == "left" and event.get("event") in ("down", "double") \
                        and 5 <= event.get("x", -1) < 42 and 0 <= index < len(SOUND_PREVIEWS):
                    if event["event"] == "double":
                        selected = index
                        event = "enter"
                    else:
                        selected, status = index, ""
                        continue
                else:
                    continue
            if event in ("esc", "ctrl/o"):
                return
            if event in ("up", "down"):
                selected = (selected + (-1 if event == "up" else 1)) % len(SOUND_PREVIEWS)
                status = ""
            elif event in ("enter", "space"):
                dry = event == "space"
                preview_sound(selected, dry=dry)
                status = f"{'Dry comparison' if dry else 'Effect preview'} · {SOUND_PREVIEWS[selected][0]}"
            elif event == "s":
                stop_sound_preview()
                status = "Preview stopped."
    finally:
        try:
            stop_sound_preview()
        finally:
            game.goto = mainmenu
