"""Draws the pictures of readme.md from the real game. The game itself never imports this.

    python Scripts/Tools/readme_art.py [name ...]

It copies the code to a temporary folder and runs there, with a made-up save, scripted
keys and its own clock. Several modules remember the project folder when they are imported,
so running in place would touch the real save. Needs macOS with Cascadia Code, ffmpeg, gifsicle and magick.
"""
import json
import math
import os
from pathlib import Path
import random
import re
import shutil
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("PYGAME_HIDE_SUPPORT_PROMPT", "1")

import pygame

from Scripts import console_input, functions as api
from Scripts.Screens.canvas import HEIGHT, VARIATION, WIDTH, Canvas, Pixels, clamp, dim, ease_both, mix, text_width

OUT = Path(os.environ.get("README_ART_OUT", ""))  # Set only inside the disposable copy.
# The colors of the same Terminal profile.
PAPER, TEXT, BOLD_TEXT = (43, 43, 43), (224, 224, 224), (237, 237, 237)
BASIC = ((53, 66, 76), (180, 86, 72), (108, 170, 113), (196, 172, 98), (109, 150, 180), (189, 123, 205), (124, 203, 205), (222, 229, 235),
         (70, 92, 109), (223, 108, 90), (121, 190, 126), (229, 200, 114), (103, 181, 237), (211, 137, 229), (132, 221, 224), (229, 239, 245))
BASELINE, SIDE = 17.5, -.5  # Points from the top left of a cell, measured in a real window.


# ------------------------------------------------------------ cells to image

DRAW_TEXT = """ObjC.import('AppKit');
function run(argv) {
    const [path, size, wide, tall, list] = [argv[0], +argv[1], +argv[2], +argv[3], JSON.parse(argv[4])];
    const bits = $.NSBitmapImageRep.alloc.initWithBitmapDataPlanesPixelsWidePixelsHighBitsPerSampleSamplesPerPixelHasAlphaIsPlanarColorSpaceNameBytesPerRowBitsPerPixel(
        null, wide, tall * list.length, 8, 4, true, false, $.NSCalibratedRGBColorSpace, 0, 0);
    $.NSGraphicsContext.setCurrentContext($.NSGraphicsContext.graphicsContextWithBitmapImageRep(bits));
    const regular = $.NSFont.fontWithNameSize('CascadiaCode-Regular', size);
    const fonts = [regular, $.NSFontManager.sharedFontManager.convertFontToHaveTrait(regular, $.NSBoldFontMask)];
    list.forEach(([text, bold], index) => {
        const style = $.NSMutableDictionary.dictionary;
        style.setObjectForKey(fonts[+bold], $.NSFontAttributeName);
        style.setObjectForKey($.NSColor.whiteColor, $.NSForegroundColorAttributeName);
        // From the baseline, so symbols borrowed from other fonts stay on the line.
        $(text).drawWithRectOptionsAttributes($.NSMakeRect(wide / 4, tall * (list.length - 1 - index) + tall / 2, wide, 0), 0, style);
    });
    bits.representationUsingTypeProperties($.NSBitmapImageFileTypePNG, $.NSDictionary.dictionary).writeToFileAtomically(path, true);
}"""


class Printer:
    """Draws cells like the Terminal profile the game is made in.

    That is Cascadia Code at 19 points in cells of 10 by 21 points. macOS draws the glyphs
    itself, so weights and borrowed symbols are the real ones.
    """
    drawn = {}

    def __init__(self, scale):
        self.scale, self.w, self.h = scale, 10 * scale, 21 * scale
        self.wide, self.tall = self.w * 8, self.h * 4
        self.seen = {}

    def prepare(self, cells):
        """Draw all glyphs that are still missing with one call."""
        new = sorted({(text, bold) for text, bold in cells if (self.scale, text, bold) not in self.drawn})
        for start in range(0, len(new), 100):
            part = new[start:start + 100]
            with tempfile.TemporaryDirectory() as folder:
                path = f"{folder}/text.png"
                subprocess.run(["osascript", "-l", "JavaScript", "-e", DRAW_TEXT, path, str(19 * self.scale), str(self.wide), str(self.tall), json.dumps(part)], check=True)
                sheet = pygame.image.load(path)
            for index, (text, bold) in enumerate(part):
                self.drawn[self.scale, text, bold] = sheet.subsurface((0, index * self.tall, self.wide, self.tall)).copy()

    def glyph(self, text, ink, bold, colored):
        """A glyph in its ink, and where its picture starts in the cell."""
        found = self.seen.get((text, ink, bold))
        if found is None:
            art = self.drawn[self.scale, text, bold]
            box = art.get_bounding_rect()
            art = art.subsurface(box).copy()
            if not colored and box.width:
                pygame.surfarray.pixels3d(art)[:] = ink
            found = self.seen[text, ink, bold] = art, box.x - self.wide // 4 + int(SIDE * self.scale), box.y - self.tall // 2 + int(BASELINE * self.scale)
        return found

    def draw(self, canvas, top=1, bottom=HEIGHT, left=1, right=WIDTH):
        w, h, half = self.w, self.h, (self.h + 1) // 2
        image = pygame.Surface(((right - left + 1) * w, (bottom - top + 1) * h), pygame.SRCALPHA)
        image.fill(PAPER)
        late = []
        for row in range(top, bottom + 1):
            for col in range(left, right + 1):
                char, ink, back, bold = canvas.rows[row - 1][col - 1]
                x, y = (col - left) * w, (row - top) * h
                ink = ink or (BOLD_TEXT if bold else TEXT)
                if back:
                    image.fill(back, (x, y, w, h))
                if not char or char == " ":
                    continue
                part = {"█": (0, 0, w, h), "▀": (0, 0, w, half), "▄": (0, half, w, h - half), "▌": (0, 0, w // 2, h), "▐": (w // 2, 0, w - w // 2, h)}.get(char)
                eighth = "▁▂▃▄▅▆▇".find(char) + 1
                side = "▏▎▍▌▋▊▉".find(char) + 1
                if part:
                    image.fill(ink, (x + part[0], y + part[1], part[2], part[3]))
                elif eighth:
                    tall = h * eighth // 8
                    image.fill(ink, (x, y + h - tall, w, tall))
                elif side:
                    image.fill(ink, (x, y, max(1, w * side // 8), h))
                elif char in "░▒▓":
                    image.fill(mix(back or PAPER, ink, " ░▒▓".index(char) / 4), (x, y, w, h))
                else:
                    late.append((char, tuple(ink), bool(bold), x, y, VARIATION in char or col < WIDTH and canvas.rows[row - 1][col][0] == ""))
        self.prepare({(char, bold) for char, _, bold, *_ in late})
        for char, ink, bold, x, y, colored in late:
            art, dx, dy = self.glyph(char, ink, bold, colored)
            if char in "─│├┤┬┴┼╭╮╯╰":
                # Lines are wider than their cells. Cut the sides, so that half clear ends do not add up.
                image.set_clip((x, 0, w, image.get_height()))
            image.blit(art, (x + dx, y + dy))
            image.set_clip(None)
        return image


def picture(pixels, scale):
    """A pixel layer as an image. Empty pixels stay transparent."""
    image = pygame.Surface((pixels.width * scale, pixels.height * scale), pygame.SRCALPHA)
    for y, row in enumerate(pixels.rows):
        for x, color in enumerate(row):
            if color is not None:
                image.fill(color, (x * scale, y * scale, scale, scale))
    return image


def chop(image, size):
    """Cut one square out of each corner, which reads as a rounded edge."""
    w, h = image.get_size()
    for x in (0, w - size):
        for y in (0, h - size):
            image.fill((0, 0, 0, 0), (x, y, size, size))
    return image


def save(name, image):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.png"
    pygame.image.save(image, str(path))
    subprocess.run(["magick", str(path), "-strip", "-define", "png:compression-level=9", str(path)], check=True)
    print(f"{path.name:26}{image.get_width()}x{image.get_height()}  {path.stat().st_size // 1024} KB", flush=True)


def film(name, images, fps, *, lossy=0, colors=256):
    """Write a looping GIF with its transparent corners."""
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.gif"
    with tempfile.TemporaryDirectory() as folder:
        for index, image in enumerate(images):
            pygame.image.save(image, f"{folder}/{index:04}.png")
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", str(fps), "-i", f"{folder}/%04d.png", "-filter_complex",
                        f"split[a][b];[a]palettegen=max_colors={colors}:stats_mode=full[p];[b][p]paletteuse=dither=none:diff_mode=rectangle", "-loop", "0", str(path)], check=True)
    subprocess.run(["gifsicle", "-O3", *([f"--lossy={lossy}"] if lossy else []), "-b", str(path)], check=True)
    print(f"{path.name:26}{images[0].get_width()}x{images[0].get_height()}  {len(images)} frames  {path.stat().st_size // 1024} KB", flush=True)


# ------------------------------------------------------- playing the real game

class Terminal:
    """Keeps what the game printed as a canvas."""
    TOKEN = re.compile(r"\x1b\[([0-9;?]*)([A-Za-z])|\x1b\][^\x07]*\x07|\x1b#.|\x1b.|([^\x1b]+)", re.S)

    def __init__(self):
        self.canvas, self.row, self.col = Canvas(), 1, 1
        self.ink = self.back = None
        self.bold = self.flip = False
        self.watch = None

    def isatty(self):
        return False

    def flush(self):
        if self.watch:
            self.watch(self.canvas)

    def fill(self, row, first, last):
        if 1 <= row <= HEIGHT:
            for x in range(max(1, first), min(WIDTH, last) + 1):
                self.canvas.rows[row - 1][x - 1] = (" ", None, self.back, False)

    def write(self, text):
        for codes, kind, words in self.TOKEN.findall(text):
            if words:
                for part in re.split(r"([\r\n\x07])", words):
                    if part == "\n":
                        self.row, self.col = self.row + 1, 1
                    elif part == "\r":
                        self.col = 1
                    elif part and part != "\x07":
                        size = text_width(part)
                        self.fill(self.row, self.col, self.col + size - 1)
                        ink, back = (self.back or PAPER, self.ink or TEXT) if self.flip else (self.ink, self.back)
                        self.canvas.put(self.row, self.col, part, ink, self.bold, back)
                        self.col += size
            elif kind == "H":
                self.row, self.col = (int(value or 1) for value in (codes + ";1").split(";")[:2])
            elif kind == "J":
                for row in range(1 if codes else self.row, HEIGHT + 1):
                    self.fill(row, 1, WIDTH)
            elif kind == "K":
                self.fill(self.row, self.col if codes in ("", "0") else 1, self.col if codes == "1" else WIDTH)
            elif kind == "X":
                self.fill(self.row, self.col, self.col + int(codes or 1) - 1)
            elif kind == "m":
                self.style([int(value or 0) for value in codes.split(";")])
        return len(text)

    # Screens only put their moving scene behind the text where a whole picture can be painted.
    paint = write

    def style(self, values):
        while values:
            code = values.pop(0)
            if code == 0:
                self.ink = self.back = None
                self.bold = self.flip = False
            elif code in (1, 22):
                self.bold = code == 1
            elif code in (7, 27):
                self.flip = code == 7
            elif code in (38, 48):
                if values[:1] == [2]:
                    color, values = tuple(values[1:4]), values[4:]
                else:
                    number, values = values[1], values[2:]
                    level = lambda part: 55 + part * 40 if part else 0
                    color = (BASIC[number] if number < 16 else (8 + (number - 232) * 10,) * 3 if number > 231
                             else tuple(level((number - 16) // step % 6) for step in (36, 6, 1)))
                self.ink, self.back = (color, self.back) if code == 38 else (self.ink, color)
            elif code == 39:
                self.ink = None
            elif code == 49:
                self.back = None
            elif code // 10 in (3, 9):
                self.ink = BASIC[code % 10 + (8 if code >= 90 else 0)]
            elif code // 10 in (4, 10):
                self.back = BASIC[code % 10 + (8 if code >= 100 else 0)]


class Done(BaseException):
    """The script of a screen has ended."""


class Game:
    """The real screens, with scripted keys and a clock that only moves when they wait."""

    def __init__(self):
        import importlib

        self.now, self.script, self.due, self.next = 1000.0, iter(()), 0, None
        self.terminal = Terminal()
        if not os.environ.get("README_ART_OUT") or (ROOT / ".git").exists():
            raise SystemExit("Run this file as a script. It plays only in a disposable copy.")
        api.initialize()
        time.monotonic = time.perf_counter = lambda: self.now
        time.sleep = self.wait
        api.sound = lambda *args, **kwargs: None
        for package in ("Screens", "Settings", "Tools"):
            for path in (ROOT / "Scripts" / package).glob("*.py"):
                if path.stem != "readme_art":
                    module = importlib.import_module(f"Scripts.{package}.{path.stem}")
                    if hasattr(module, "key"):
                        module.key = self.key
        api.key = self.key
        from Scripts.Screens import award_popup, talk_scene

        # Achievements would cover the titles.
        award_popup.over, award_popup.active = lambda canvas: canvas, lambda: False

        talk_scene.tell = lambda *args, **kwargs: False
        api.game.awards_failed = True
        api.setting.mouse_controls = False

    def wait(self, seconds):
        self.now += max(0, seconds or 0)

    def key(self, timeout=None, **_options):
        while self.next is None or self.next[1] is None and self.now >= self.due:
            step = next(self.script, None)
            if step is None:
                raise Done
            self.next, self.due = step, self.now + step[0]
        if self.now >= self.due:
            pressed, self.next = self.next[1], None
            if console_input.answer:
                console_input.answer()
            if callable(pressed):
                # A step may also change the made-up hero.
                pressed()
                return "TIMEOUT"
            return pressed
        until = min(self.due + .001, self.now + (1 / 12 if timeout is None else max(.001, timeout)))
        while self.now < until:
            # A scene behind a printed screen moves while the screen waits.
            pause = console_input.idle_painter() if console_input.idle_painter else None
            self.wait(until - self.now if pause is None else min(pause, until - self.now))
        return "TIMEOUT"

    def play(self, screen, keys, record=None):
        """Run a screen, and return what it shows after (seconds, key) steps.

        With a list as record, every frame is added as (seconds since the start, canvas).
        """
        random.seed(7)
        self.terminal.__init__()
        start = self.now
        if record is not None:
            self.terminal.watch = lambda canvas: record.append((self.now - start, Canvas(canvas)))
        self.script, self.next, self.due = iter((*keys, (.01, None))), None, 0
        real, sys.stdout = sys.stdout, self.terminal
        try:
            screen()
            while True:
                api.game.goto()
        except Done:
            pass
        finally:
            sys.stdout = real
        return Canvas(self.terminal.canvas)


WEAPONS = (
    ("wand", "0e", "Wand of Galanb III.", 16, 96, 62, "Crit Rate", 12, "Three pigeons, one wand.", "Pigeons"),
    ("sword", "0d", "Unfinished Business", 15, 88, 58, "ATK", 9, "It still has things to do.", ""),
    ("bow", "0e", "The En Passanter", 14, 91, 55, "Speed", 7, "Forced.", ""),
    ("toothpick", "0e", "Dragon Toothpick", 13, 94, 60, "Crit Rate", 10, "Used once. Rinsed never.", "First Bite"),
    ("axe", "03", "The Late Lumberjack's Axe", 12, 70, 48, "ATK", 6, "He never saw it coming.", ""),
    ("book", "0d", "Diary of Inner Thoughts", 12, 74, 52, "HP", 80, "Hits where it hurts.", ""),
    ("hammer", "02", "Coffin Hammer", 9, 62, 40, "Defence", 5, "The final nail.", ""),
    ("dagger", "08", "Polite Dagger", 5, 48, 36, "Speed", 4, "Excuse me.", ""),
)
ARMOR = {
    "Helmets": (("crown", "0e", "Bottle Cap Crown", 12, 17.5, "Every cap was collected by hand. Not his.", "Royal Decree"),
                ("helmet", "03", "Flower Pot", 6, 9, "Drainage hole included.", "")),
    "Bodywear": (("scales", "0e", "Elder Scale Vest", 12, 22, "Older than the mountain.", ""),
                 ("bodywear", "03", "Quiet Mail", 8, 14, "Shh.", "")),
}


def made_up_save(folder):
    """A hero who has seen a lot, written like the game writes one."""
    for name in ("General", "Player", "Settings", *(f"Items/{kind}" for kind in ("Weapons", "Helmets", "Bodywear", "Fragments"))):
        (folder / name).mkdir(parents=True, exist_ok=True)
    (folder / "General/playername.txt").write_text("Ember")
    for index, item in enumerate(WEAPONS, 1):
        kind, rarity, name, level, attack, crit, stat, value, words, ability = item
        (folder / f"Items/Weapons/item{index}.txt").write_text(";;".join(map(str, (kind, rarity, name, level, attack, crit, stat, value, words, .03, ability, 0, 2 if index < 4 else 0))))
    for category, items in ARMOR.items():
        for index, (kind, rarity, name, level, defense, words, ability) in enumerate(items, 1):
            (folder / f"Items/{category}/item{index}.txt").write_text(";;".join(map(str, (kind, rarity, name, level, defense, words, ability, 0, .035))))
    for index, slot in enumerate(("Bracelet", "Necklace", "Ring"), 1):
        (folder / f"Items/Fragments/item{index}.txt").write_text(f"{slot};;Guardian {slot};;10;;ATK %;;4.0;;Guardian;;0;;HP;;48;;Speed;;3")


def hero():
    """Fill in the numbers once the game is running."""
    from Scripts.character_equipment import SLOT_CATEGORIES, apply_equipment

    player = api.player
    player.level, player.xp, player.xpneeded = 64, 5200, 9000
    player.money, player.dust, player.gems, player.healing_potions = 48250, 3120, 14, 6
    player.player_class, player.color_choice = "warrior", 9
    player.battles_won = 212
    from Scripts import railway
    from Scripts.fishing import FISH
    from Scripts.Screens import award_popup

    player.feats = {**{railway.feat(name): 1 for name in railway.LINES}, "story": 3, "steppe_best": 9, "keep_wins": 3, "peak_best": 6, "cave_deepest": 5, "ruin_stars": 11, "machines": 5, "fish_caught": 47}
    for place, fish in enumerate(FISH[:10]):
        player.feats.update({f"fish:{fish.key}": 1 + place % 3, f"fishlen:{fish.key}": (fish.low + fish.high * 2) // 3})
    player.save()
    apply_equipment({slot: 1 if slot not in ("Necklace", "Ring") else {"Necklace": 2, "Ring": 3}[slot] for slot in SLOT_CATEGORIES}, player.level)
    api.setting.profile_menu_theme = "Dusk"
    api.setting.mouse_controls = False
    api.setting.save()
    award_popup.popups.clear()


def shelves():
    """Three more made-up saves for the profile menu."""
    player, store, name = api.player, api.profiles, ROOT / "General/playername.txt"
    fields = ("level", "color_choice", "money", "dust", "battles_won")
    kept = [getattr(player, field) for field in fields]
    store.initialize()
    for slot, (title, *values) in enumerate((("Juniper", 41, 6, 18400, 960, 131), ("Moss", 23, 4, 5210, 340, 48), ("Pip", 7, 1, 320, 15, 6)), 2):
        for field, value in zip(fields, values):
            setattr(player, field, value)
        player.save()
        name.write_text(title)
        store._save_slot(slot, store._working_files())
    for field, value in zip(fields, kept):
        setattr(player, field, value)
    player.save()
    name.write_text("Ember")


def frames(record, start, end, fps):
    """Evenly spaced frames of a recording."""
    result = []
    for index in range(round((end - start) * fps)):
        moment = start + index / fps
        result.append(next((canvas for at, canvas in reversed(record) if at <= moment), record[0][1]))
    return result


# ------------------------------------------------------------- the pictures

SMALL = 1  # Pixels per point.
HAMMER = ("..wwwwww.", ".wwwwwwww", ".wwwwwwww", "..wwwwww.", "....bb...", "....bb...", "....bb...", "....bb...", "....bb...")
TINTS = {"fight": ("⚔", (255, 146, 151)), "win": ("★", (255, 207, 112)), "delve": ("◆", (139, 202, 248)), "forge": (None, (255, 164, 96)),
         "explore": ("⚑", (126, 226, 150)), "live": ("⌂", (217, 173, 240)), "play": ("⚙", (178, 190, 210)), "yours": ("✦", (150, 214, 214)), "ai": ("?", (255, 218, 128))}


TITLES = {"yours": "Make it yours", "ai": "AI disclaimer"}


def headings():
    """The section titles: plaques like the button, but flat, so nobody tries to press them."""
    from Scripts.Screens.canvas import lettering
    from Scripts.Screens.cave_cards import ICONS

    for name, (mark, tint) in TINTS.items():
        points, wide = lettering(TITLES.get(name, name.title()))
        width, height, dark = wide + 26, 19, dim(tint, .27)
        pixels = Pixels(width, height)
        pixels.rect(0, 0, width, height, dark)
        for y in range(1, height - 1):
            pixels.rect(1, y, width - 2, 1, mix(mix(tint, (255, 255, 255), .22), dim(tint, .84), (y - 1) / (height - 3)))
        pixels.rect(1, 1, width - 2, 1, mix(tint, (255, 255, 255), .6))
        for y, line in enumerate(ICONS[mark] if mark else HAMMER):
            for x, part in enumerate(line):
                if part != ".":
                    pixels.dot(6 + x, 5 + y, dark if part == "w" else mix(tint, dark, .6))
        for dy, ink in ((1, mix(tint, (255, 255, 255), .55)), (0, dark)):
            for x, y in points:
                pixels.dot(20 + x, 5 + y + dy, ink)
        save(f"title-{name}", chop(picture(pixels, 6), 6))


def button():
    from Scripts.Screens.canvas import lettering

    points, wide = lettering("Get the latest release!")
    width, height = wide + 35, 23
    pixels = Pixels(width, height)
    pixels.rect(0, 0, width, height, (74, 42, 34))
    for y in range(1, height - 4):
        pixels.rect(1, y, width - 2, 1, mix((255, 218, 128), (240, 160, 74), y / (height - 5)))
    pixels.rect(1, 1, width - 2, 1, (255, 240, 190))
    pixels.rect(1, height - 4, width - 2, 3, (176, 96, 52))
    # An arrow that lands in a tray.
    dark = (84, 44, 38)
    for y, (x, size) in enumerate(((5, 3), (5, 3), (5, 3), (2, 9), (3, 7), (4, 5), (5, 3), (6, 1))):
        pixels.rect(7 + x, 3 + y, size, 1, dark)
    pixels.rect(7, 13, 13, 2, dark)
    pixels.rect(7, 11, 2, 2, dark)
    pixels.rect(18, 11, 2, 2, dark)
    for dx, dy, ink in ((0, 1, (255, 232, 170)), (0, 0, dark)):
        for x, y in points:
            pixels.dot(26 + x + dx, 6 + y + dy, ink)
    image = picture(pixels, 6)
    save("button", chop(image, 6))


def banner():
    """The title over the village at dusk, with a light that crosses the letters."""
    from Scripts.Screens.launch_menu import title_canvas
    from Scripts.Screens.village_scene import village_canvas

    fps, length, blend, bottom = 12, 6.0, 1.0, 28
    title, printer = title_canvas("dusk"), Printer(SMALL)

    def scene(t):
        canvas = village_canvas(20 + t, "dusk", labels=False, title=title)
        light = -20 + 190 * clamp((t % length - .6) / 1.7)
        for row in range(1, 6):
            for x, (char, ink, back, bold) in enumerate(canvas.rows[row]):
                near = max(0, 1 - abs(x + row * 1.5 - light) / 9)
                if near and (title.rows[row][x][0] != " " or title.rows[row][x][2]):
                    white = (255, 250, 255)
                    canvas.rows[row][x] = char, ink and mix(ink, white, near * .8), back and mix(back, white, near * .6), bold
        return printer.draw(canvas, bottom=bottom)

    images = []
    for index in range(round(fps * length)):
        t = index / fps
        image = scene(t)
        if t < blend:
            # The first second grows out of what would follow the last one.
            # Blended as raw bytes, because surfaces with transparency mix differently.
            share = 1 - ease_both(t / blend)
            colors, after = pygame.surfarray.pixels3d(image), pygame.surfarray.array3d(scene(t + length))
            colors[:] = (colors * (1 - share) + after * share).astype("uint8")
            del colors
        images.append(chop(image, printer.w * 2))
    film("banner", images, fps)


def release():
    """The header of the release notes: the title and the version under the northern lights."""
    from Scripts.functions import subversion, version
    from Scripts.Screens import launch_scene as lights
    from Scripts.Screens.canvas import draw_letters, lettering
    from Scripts.Screens.launch_menu import title_canvas

    # The window of the profile menu, as wide as the screen. This only runs in the disposable copy.
    lights.TANK_WIDTH = WIDTH
    lights._night.cache_clear()
    lights._open_sky.cache_clear()
    fps, length, words = 10, 8, f"The {version}.{subversion} release"
    title, printer, images = title_canvas("night"), Printer(SMALL), []
    left = (WIDTH - lettering(words)[1]) // 2
    for index in range(fps * length):
        # Forth and back, so the loop has no seam.
        t = 20 + length / 2 * (1 - math.cos(2 * math.pi * index / (fps * length))) / 2
        pixels = lights.aurora(t)
        draw_letters(pixels, left, 15, words, ((255, 232, 150), (250, 250, 255)))
        canvas = Canvas()
        canvas.pixels(1, 1, pixels)
        for row in range(1, 6):
            for x, cell in enumerate(title.rows[row]):
                if cell[0] != " " or cell[2]:
                    canvas.rows[row][x] = cell
        images.append(chop(printer.draw(canvas, bottom=lights.TANK_HEIGHT), printer.w * 2))
    film("release", images, fps, colors=128)


def clip(name, clip, start, end, fps=15, hold=0.0, colors=256):
    printer = Printer(SMALL)
    images = [chop(printer.draw(clip.draw(start + index / fps)), printer.w * 2) for index in range(round((end - start) * fps))]
    film(name, images + images[-1:] * round(hold * fps), fps, colors=colors)


def together(name, pieces, fps=12, colors=128):
    """Several clips after each other in one GIF."""
    printer = Printer(SMALL)
    film(name, [chop(printer.draw(piece.draw(index / fps)), printer.w * 2) for piece in pieces for index in range(round(piece.seconds * fps))], fps, colors=colors)


def shots(wanted):
    """Everything that is photographed in the running game."""
    from Scripts.Caves import trip as cave_rules
    from Scripts.Screens import battle_screen, cave_rooms, character_screen, class_screen, house, inventory_screen, keep, launch_menu, peak, pond, steppe, travel, trophies
    from Scripts.Settings import screen as settings_page

    game = Game()
    hero()

    def trip(seed, cards=False):
        def start():
            run = cave_rules.Trip.start(api.player, 2, seed=seed)
            for key in ("glasses", "heart", "cactus"):
                if key in cave_rules.CARDS:
                    run.give(key)
            run.gold = 640
            if cards:
                run.offer(api.player, "boss")
            else:
                run.pending = {}
                rooms = [list(cell) for cell in run.floor.rooms]
                run.visited = run.done = [run.here] + [cell for cell in rooms if cell != run.here][:4]
            api.game.expedition, api.game.goto = run, cave_rooms.cave_room
        return start

    foe = lambda count: [(1, "down"), *[(.2, "down")] * (count - 1), (.8, "enter")]

    def movie(name, screen, keys, start=0.0, fps=12, colors=128):
        """Film a screen while (seconds, key) steps are played, until the last step."""
        if wanted and name not in wanted:
            return
        record = []
        game.play(screen, keys, record)
        printer, end = Printer(SMALL), sum(seconds for seconds, _ in keys)
        film(name, [chop(printer.draw(canvas), printer.w * 2) for canvas in frames(record, start, end, fps)], fps, colors=colors)

    step = lambda *names, pause=.9: [(pause, name) for name in names]
    movie("potion", battle_screen.battle, [*foe(2), (3, lambda: setattr(api.player, "hp", 640)), (1, "+"), (3.2, None)], start=4)
    movie("cave", trip(11), [*step("right", "right", "left", pause=1.1), (1.2, "m"), *step("right", "up", "left", pause=.8), (1, None)])
    movie("cards", trip(5, True), [*step("right", "right", "left", pause=1.3), (1.5, None)])
    movie("steppe", steppe.orc_steppe, [*step("right", "right", "right", "right", pause=1.3), (1.5, None)])
    movie("keep", keep.black_keep, [*step("right", "right", "right", "right", pause=1.3), (1.5, None)])
    movie("peak", peak.dragon_peak, [*step("right", "right", pause=1.6), (2, None)])
    movie("house", house.house, [*step("right", "right", "right", "right", "right", pause=1.1), (1.4, None)])
    movie("weapons", inventory_screen.inventory, [(1.2, "right"), (.8, "left"), (1, "enter"), *step("down", "down", "down", "down", "down", pause=1), (1.4, None)])
    movie("trophies", trophies.achievements_screen, [*step("right", "right", "right", pause=1.5), (1.5, None)])
    if not wanted or "profiles" in wanted:
        shelves()
        api.setting.profile_menu_theme, api.game.house_to_profiles = "Night", True
        movie("profiles", launch_menu.launch_menu, [(1.8, "down"), *step("down", "down", "down", "up", "up", "up", "up", pause=1), (1.2, "enter"), (3, None)])
        api.setting.profile_menu_theme = "Dusk"
    # Look & feel: a night theme for the menu, then faster animations and rainbow text.
    movie("settings", settings_page.settings, [
        (1, "down"), (.8, "down"), (1.2, "right"), *step("down", "down", "down", pause=.45), (.7, "enter"), (.8, "down"), (.8, "enter"),
        (1, "tab"), (1, "enter"), *step("right", "right", "right", pause=.3), (.6, "enter"), (.7, "down"), (.7, "enter"), (3, None)])
    api.d.character_view, api.d.frombattle = 1, False
    movie("switching", character_screen.character, [(1.2, "3"), (1.2, "right"), *step("enter", "right", "enter", "right", "enter", "right", "enter", pause=1.1), (1.5, None)])
    # Up to the stars: spend points along two branches, take one back, then look at another class.
    movie("tree", class_screen.skillie_hq, [
        (1, "right"), (.8, "right"), (1, "enter"), (2.2, "enter"), *step("enter", "enter", pause=.45), (.8, "up"), *step("enter", "enter", "enter", pause=.45), (.8, "up"), (.8, "enter"),
        (1.6, "down"), (.4, "down"), (.4, "right"), *step("enter", "enter", "enter", pause=.45), (1, "backspace"), (1.2, "tab"), (1.6, "tab"), (1.6, None)])
    movie("accessibility", settings_page.settings, [
        *step("down", "down", "down", "down", pause=.6), (1, "right"), (1, "enter"), (1.8, "enter"), (1, "down"), (.8, "down"), (1, "tab"), (1, "enter"), (1, "down"), (.8, "enter"), (.9, "down"), (.9, "enter"), (1.8, None)])
    movie("search", settings_page.settings, [
        (1.2, "ctrl/f"), (.9, "f"), *step("l", "a", "s", "h", pause=.22), (1.5, "down"), (1, "enter"), (2, None)])
    api.setting.high_contrast_colors = False
    if not wanted or "journey" in wanted:
        # Open the map, find Evergreen City, stamp the ticket, and stay awake for the whole ride.
        from Scripts.Screens import lookout_scene as lookout, ride_scene as ride, station_scene as station

        place, steps = lookout.HOME, 0
        while lookout.PLACES[place].name != "Evergreen City":
            place, steps = lookout.step_toward(place, "right"), steps + 1
        record, ticket = [], 1.6 + .45 * steps + .9
        leave = ticket + 1.7 + .9
        arrive = leave + station.SECONDS + ride.seconds(1.0, 0.0)
        game.play(travel.travel_map, [(1.6, None), *[(.45, "right")] * steps, (.9, "enter"), (1.7, "enter"), (arrive - leave + 6, None)], record)
        printer = Printer(SMALL)
        print(f"journey: ticket {ticket:.1f}s, leaves {leave:.1f}s, arrives {arrive:.1f}s")
        film("journey", [chop(printer.draw(canvas), printer.w * 2) for canvas in frames(record, 0, arrive + 3, 12)], 12, colors=128)
    if not wanted or "fishing" in wanted:
        # Look for an evening on which Gregory bites, after a nibble or two.
        rod = pond.Fishing
        for seed in range(100000):
            visit = rod(api.player, "dusk", random.Random(seed))
            visit.cast(0)
            if visit.fish.key == "gregory" and visit.nibbles and 3 < visit.bites < 4.2:
                break
        pond.Fishing = lambda player, period: rod(player, period, random.Random(seed))
        record, bite = [], 1.4 + .7 + visit.bites
        game.play(pond.pond, [(1.4, "enter"), (bite + .6 - 1.4, "enter"), (5, None)], record)
        pond.Fishing = rod
        printer = Printer(SMALL)
        film("fishing", [chop(printer.draw(canvas), printer.w * 2) for canvas in frames(record, 0, bite + 5, 12)], 12, colors=128)
    if not wanted or "fight" in wanted:
        record = []
        game.play(battle_screen.battle, [*foe(3), (3, "space"), (4.6, "s"), (4, None)], record)
        printer = Printer(SMALL)
        film("fight", [chop(printer.draw(canvas), printer.w * 2) for canvas in frames(record, 5.0, 12.8, 15)], 15)


def clips(wanted):
    from Scripts.Tools import combat_previews, forge_previews, result_previews, town_previews

    named = {piece.title: piece for module in (combat_previews, forge_previews, town_previews) for _, group in module.groups() for piece in group}
    find = lambda words: next(piece for title, piece in named.items() if words in title)
    if not wanted or "classes" in wanted:
        together("classes", [find(words) for words in ("Hammerfall", "Arrow Rain", "Meteor", "Dawnbreaker")])
    if not wanted or "skills" in wanted:
        clip("skills", find("Skillie HQ"), 0, find("Skillie HQ").seconds, fps=12, colors=128)
    if not wanted or "refine" in wanted:
        clip("refine", find("Refinement"), 0, find("Refinement").seconds, fps=10, colors=96)
    if not wanted or "awaken" in wanted:
        together("awaken", forge_previews.groups()[3][1][:2])
    if not wanted or "win" in wanted:
        piece = result_previews._victory("", 3, 2, "Dragon", (24, 700, 1000))
        clip("win", piece, 0, piece.seconds, hold=1.5)
    if not wanted or "levelup" in wanted:
        piece = result_previews.level_up(20, 23)
        clip("levelup", piece, 0, piece.seconds, hold=1.5)
    if not wanted or "upgrade" in wanted:
        piece = find("Upgrade all weapons")
        clip("upgrade", piece, 0, piece.seconds, fps=12, hold=1, colors=96)


def main():
    if OUT.name:
        wanted = set(sys.argv[1:])
        shots(wanted)
        for name, draw in (("titles", headings), ("button", button), ("banner", banner), ("release", release)):
            if not wanted or name in wanted:
                draw()
        clips(wanted)
        return
    with tempfile.TemporaryDirectory() as folder:
        copy = Path(folder).resolve() / "game"
        shutil.copytree(ROOT / "Scripts", copy / "Scripts", ignore=shutil.ignore_patterns("__pycache__", "tests"))
        made_up_save(copy)
        tool = copy / "Scripts" / "Tools" / Path(__file__).name
        environment = {**os.environ, "README_ART_OUT": str(ROOT / ".github" / "readme"), "PYTHONDONTWRITEBYTECODE": "1"}
        raise SystemExit(subprocess.run([sys.executable, str(tool), *sys.argv[1:]], cwd=copy, env=environment).returncode)


if __name__ == "__main__":
    main()
