"""Beta developer console, autocomplete and existing command handling."""
from Scripts.functions import VERSION_LABEL
import difflib
from Scripts.console_input import key
import os
import re
import shutil
import sys
import time


def internal_modify_beta():
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.functions import (
        bold, cls, game, italic, reset, shine, unbold, visible_len, x7, xa, xb, xb8, xc, xe,
        xf, xlred, xlyellow,
    )


    # prepare the console
    console_height = 31
    terminal_row = 34
    statusbar_row = 36
    lines = [""] * 36
    rendered_console = [None] * console_height
    autocomplete_rows = {}
    command_input = ""

    command_colors = {
        "exit": xlred,
        "experience": xlyellow,
        "xp": xlyellow,
        "quit": xlred,
        "help": xlyellow,
        "?": xlyellow,
        "commands": xlyellow,
    }

    command_descriptions = {
        "exit": "Exit the console and return to the main menu.",
        "quit": "Exit the console and return to the main menu.",
        "help": "Display a list of available commands.",
        "?": "Display a list of available commands.",
        "commands": "Display a list of available commands.",
        "experience": "Modify your in-game XP.",
        "xp": "Modify your in-game XP.",
    }

    def terminal_width():
        return max(20, shutil.get_terminal_size(fallback=(80, 36)).columns)

    def fit_line(line, width=None, background=""):
        width = width or terminal_width()
        line_width = width if background else width - 1
        padding = " " * max(0, line_width - visible_len(line))
        return f"{line}{background}{padding}{reset}"

    def write_frame(*parts):
        sys.stdout.write("".join(parts))
        sys.stdout.flush()

    def redraw_console(force=False):
        # only redraw rows that changed
        width = terminal_width()
        frame = []
        for index in range(console_height):
            is_autocomplete_row = index in autocomplete_rows
            line = autocomplete_rows.get(index, lines[index])
            background = xb8 if is_autocomplete_row else ""
            rendered = fit_line(line, width, background)
            if force or rendered != rendered_console[index]:
                frame.append(f"\x1b[{index + 1};1H\x1b[2K{rendered}")
                rendered_console[index] = rendered
        if frame:
            write_frame(*frame)

    def redraw_statusbar():
        write_frame(f"\x1b[{statusbar_row};1H{xf}{fit_line(lines[35])}")

    def redraw_terminal():
        write_frame(f"\x1b[{terminal_row};1H{fit_line(lines[33])}")

    def add_line(line):
        lines[:30] = lines[1:31]
        lines[30] = line

    def autocomplete(command):
        # show suggestions without adding them to command history
        nonlocal autocomplete_rows
        matches = sorted(
            name for name in command_colors
            if command and name.startswith(command)
        )
        overlay = {}
        if matches:
            longest = max(map(len, matches))
            overlay[0] = ""
            for index, match in enumerate(matches, start=1):
                spacing = " " * (longest + 2 - len(match))
                overlay[index] = (
                    f"{xb8}  {xe}· {bold}{match}{unbold}{spacing}"
                    f"{xf}- {italic}{command_descriptions[match]}{reset}"
                )
            overlay[len(matches) + 1] = ""

        if overlay != autocomplete_rows:
            changed_rows = set(autocomplete_rows) | set(overlay)
            for index in changed_rows:
                rendered_console[index] = None
            autocomplete_rows = overlay
            redraw_console()

    def check_command_validity(command):
        exact_match = command in command_colors
        possible_match = any(name.startswith(command) for name in command_colors)
        lines[35] = default_statusbar
        if exact_match:
            lines[33] = f"{xb8}{xa}› {xf}{command}{reset}"
            lines[35] = f"{xa}✓ {default_statusbar}"
        elif possible_match:
            lines[33] = f"{xb8}{xlyellow}› {xf}{command}{reset}"
        else:
            lines[33] = f"{xb8}{xc}› {xf}{command}{reset}"
            lines[35] = (
                f"{xc}⚠ {xlred}{bold}syntax error{reset} · {default_statusbar}"
            )

    def stylize_command(command, cursor_character="|"):
        if not command:
            hint = shine(
                text="type your command...",
                offset=time.time() / 4,
                color=(148, 148, 148),
                bold=False,
            )
            return f"{xb8}{xlyellow}› {xf}{xb8}{hint}"

        match = re.match(r"^(\S+)(.*)$", command.replace("\t", "    "))
        stylized = command
        if match:
            name, arguments = match.groups()
            if name in command_colors:
                stylized = f"{command_colors[name]}{bold}{name}{xf}{arguments}"
        return (
            f"{xb8}{xlyellow}› {xf}{xb8}{stylized}{reset}"
            f"{xlyellow}{xb8}{cursor_character}{reset}{xb8}"
        )

    def execute(command):
        lines[35] = default_statusbar
        add_line("")
        if command in {"exit", "quit"}:
            game.goto = mainmenu
        elif command in {"help", "?", "commands"}:
            add_line(f"{xa}{bold}· {reset}{xf}{bold}Executed {xa}{command}{reset}")
            add_line(f"{xa}╰{xf} Available commands: {', '.join(command_colors)}")
        else:
            closest = difflib.get_close_matches(
                command,
                command_colors,
                n=1,
                cutoff=0.6,
            )
            if closest:
                message = f"Did you mean to type '{closest[0]}'?"
            else:
                message = "Type 'help' for a list of available commands."
            add_line(
                f"{xc}{bold}· {reset}{xf}{command} - command not found! "
                f"{message}{reset}"
            )

    default_statusbar = (
        f"{xe}Battles of Bench {xf}· {x7}"
        f"v{VERSION_LABEL} {xf}·{xb} "
        f"{unbold}{os.getcwd()}{reset}"
    )
    lines[35] = default_statusbar
    lines[33] = stylize_command(command_input)

    cls()
    redraw_console(force=True)
    redraw_statusbar()
    redraw_terminal()

    cursor_character = "|"
    last_cursor_change = time.monotonic()
    last_hint_frame = last_cursor_change

    # handle console input
    while game.goto != mainmenu:
        pressed = key(timeout=0.05)
        now = time.monotonic()

        if pressed.lower() == "timeout":
            needs_redraw = False
            if command_input and now - last_cursor_change >= 0.5:
                cursor_character = " " if cursor_character == "|" else "|"
                last_cursor_change = now
                needs_redraw = True
            elif not command_input and now - last_hint_frame >= 0.1:
                last_hint_frame = now
                needs_redraw = True
            if needs_redraw:
                lines[33] = stylize_command(command_input, cursor_character)
                redraw_terminal()
            continue

        if pressed == "backspace":
            command_input = command_input[:-1]
        elif pressed == "space":
            command_input += " "
        elif pressed == "enter":
            execute(command_input)
            if game.goto == mainmenu:
                return
            command_input = ""
            autocomplete(command_input)
            redraw_console()
        elif pressed == "ctrl/c":
            command_input = ""
        elif pressed in {"esc", "escape"}:
            if not command_input:
                game.goto = mainmenu
                return
            command_input = ""
            lines[35] = (
                f"{xlred}{bold}Press esc again to exit{unbold} {xf}· "
                f"{default_statusbar}"
            )
            autocomplete(command_input)
            lines[33] = f"{xb8}{xc}› {xf}{reset}"
            redraw_terminal()
            redraw_statusbar()
            continue
        else:
            command_input += pressed

        cursor_character = "|"
        last_cursor_change = now
        check_command_validity(command_input)
        autocomplete(command_input)
        lines[33] = stylize_command(command_input, cursor_character)
        redraw_terminal()
        redraw_statusbar()
