"""Keycap layout and directional movement for the Controls pane."""
from dataclasses import dataclass

from Scripts.Screens.terminal_frame import fit_text

TILE_WIDTH = 17
TILE_HEIGHT = 5
GAP = 3
ACTION_ICONS = {
    "Back": "↶", "Confirm": "✓", "Cancel": "×", "Attack": "⚔",
    "Skill": "✦", "Ultimate": "◆", "Heal": "+", "Forfeit": "⚑",
}


@dataclass(frozen=True)
class Tile:
    index: int
    row: int
    col: int
    width: int = TILE_WIDTH

    @property
    def center(self):
        return self.col + self.width / 2

    def contains(self, x, y):
        return (
            self.col - 1 <= x < self.col - 1 + self.width
            and self.row - 1 <= y < self.row - 1 + TILE_HEIGHT
        )


def keybind_grid(items):
    tiles = []
    headings = []
    for row, group, heading in ((13, "menu", "Menu"), (22, "battle", "Battle")):
        indices = [index for index, item in enumerate(items) if item.get("conflict_group") == group]
        if not indices:
            continue
        headings.append((row - 1, heading))
        width = len(indices) * TILE_WIDTH + (len(indices) - 1) * GAP
        left = 23 + (102 - width) // 2
        for offset, index in enumerate(indices):
            tiles.append(Tile(index, row, left + offset * (TILE_WIDTH + GAP)))
    return tiles, headings


def neighboring_tile(tiles, index, direction):
    tile = next(tile for tile in tiles if tile.index == index)
    if direction in ("left", "right"):
        sign = -1 if direction == "left" else 1
        candidates = [other for other in tiles if other.row == tile.row and (other.col - tile.col) * sign > 0]
    else:
        sign = -1 if direction == "up" else 1
        candidates = [other for other in tiles if (other.row - tile.row) * sign > 0]
    if candidates:
        return min(candidates, key=lambda other: (abs(other.row - tile.row), abs(other.center - tile.center))).index
    return None


def draw_keybind_tile(tile, name, value, selected, editing, flash, accent):
    from Scripts.functions import bold, move, reset, xlred, xf, x7

    border = xlred if flash else accent if selected else x7
    width = tile.width - 2
    icon = ACTION_ICONS.get(name, "")
    keycap = "Press a key" if editing else f"[{value}]"
    title = f"{icon} {name}".strip().center(width)
    if selected:
        title = "›" + title[1:]
    for offset, line in enumerate((
        "╭" + "─" * width + "╮",
        "│" + (accent if selected else xf) + fit_text(title, width) + border + "│",
        "│" + " " * width + "│",
        "│" + (accent if selected else xf) + bold + fit_text(keycap.center(width), width) + border + "│",
        "╰" + "─" * width + "╯",
    )):
        move(tile.row + offset, tile.col)
        print(f"{reset}{border}{line}{reset}", end="")
