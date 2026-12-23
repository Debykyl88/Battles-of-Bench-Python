"""Level-gated player colors shared across screens."""
import csv
from functools import cache, lru_cache
from pathlib import Path

PALETTE = (
    (1, 'Slate', (165, 175, 190)), (5, 'Silver', (202, 210, 220)),
    (10, 'Ice blue', (176, 218, 235)), (15, 'Sky blue', (134, 194, 228)),
    (20, 'Teal', (112, 190, 191)), (25, 'Seafoam', (143, 211, 198)),
    (30, 'Mint', (174, 224, 196)), (35, 'Sage', (172, 202, 161)),
    (40, 'Leaf', (134, 197, 139)), (45, 'Lime', (196, 215, 132)),
    (50, 'Soft yellow', (235, 222, 153)), (55, 'Gold', (232, 201, 127)),
    (60, 'Amber', (234, 181, 125)), (65, 'Peach', (241, 183, 156)),
    (70, 'Coral', (233, 156, 144)), (75, 'Rose', (222, 163, 178)),
    (80, 'Mauve', (199, 163, 193)), (85, 'Lavender', (194, 182, 226)),
    (90, 'Periwinkle', (165, 180, 229)), (95, 'Icy blue', (185, 220, 231)),
    (100, 'Warm ivory', (238, 226, 200)),
)


# Keep the existing preset and custom IDs stable for saved profiles.
SPECIAL_GRADIENTS = (
    ("Rainbow", (0xe40303, 0xff8c00, 0xffed00, 0x008026, 0x2448ef, 0x732982)),
    ("Cyan & rose", (0x5bcffa, 0xf5abb9, 0xffffff, 0xf5abb9, 0x5bcffa)),
    ("Rose & indigo", (0xd60270, 0x9b4f96, 0x0038a8)),
    ("Ember & rose", (0xd52d00, 0xff9a56, 0xffffff, 0xd362a4, 0xa30262)),
    ("Pink-gold-blue", (0xff218c, 0xffd800, 0x21b1ff)),
    ("Gray & violet", (0x000000, 0xa3a3a3, 0xffffff, 0x800080)),
    ("Gold & violet", (0xfff430, 0xffffff, 0x9c59d1, 0x2d2d2d)),
    ("Mint & indigo", (0x078d70, 0x98e8c1, 0xffffff, 0x7bade2, 0x3d1a78)),
    ("Lavender & lime", (0xb57edc, 0xffffff, 0x4a8123)),
)
BASIC_GRADIENTS = (
    ("Sunrise", (0xfa8e8b, 0xffd687)),
    ("Ocean", (0x76dccf, 0x2766a8)),
    ("Forest", (0xbfd891, 0x32765d)),
    ("Twilight", (0xc8a9ee, 0x504b97)),
    ("Monochrome", (0xe0e3e9, 0x494e59)),
)
CUSTOM_COLOR = len(PALETTE) + 1
FIRST_GRADIENT = CUSTOM_COLOR + 1
CUSTOM_GRADIENT = FIRST_GRADIENT + len(SPECIAL_GRADIENTS)
FIRST_BASIC_GRADIENT = CUSTOM_GRADIENT + 1
LAST_COLOR_CHOICE = CUSTOM_GRADIENT + len(BASIC_GRADIENTS)
DEFAULT_CUSTOM_COLOR = 0xb9dce7
DEFAULT_GRADIENT = (0xb9dce7, 0xc2b6e2)
GRADIENT_LEVEL = 100
MAX_GRADIENT_STOPS = 6


def unpack_color(packed):
    return tuple((packed >> shift) & 255 for shift in (16, 8, 0))


def pack_color(values):
    red, green, blue = values
    return (red << 16) | (green << 8) | blue


def color_hex(values):
    return f"#{pack_color(values):06X}"


def color_is_bright_enough(values):
    mixed = [channel for channel, value in enumerate(values) if value >= 10]
    if not mixed:
        return False
    if len(mixed) == 1:
        minimum = (50, 70, 40)[mixed[0]]
    else:
        minimum = 100 if len(mixed) == 2 else 140
    return sum(values) >= minimum


def can_equip_color(stops):
    return any(color_is_bright_enough(values) for values in stops)


def validate_gradient(stops):
    if isinstance(stops, (tuple, list)) and 2 <= len(stops) <= MAX_GRADIENT_STOPS:
        if all(type(stop) is int and 0 <= stop <= 0xffffff for stop in stops):
            return tuple(stops)
    return DEFAULT_GRADIENT


def gradient_stops(player, choice):
    if choice == CUSTOM_GRADIENT:
        packed = validate_gradient(getattr(player, "custom_gradient", DEFAULT_GRADIENT))
    elif choice >= FIRST_BASIC_GRADIENT:
        packed = BASIC_GRADIENTS[choice - FIRST_BASIC_GRADIENT][1]
    else:
        packed = SPECIAL_GRADIENTS[choice - FIRST_GRADIENT][1]
    return tuple(map(unpack_color, packed))


def equipped_choice(player, level=None):
    level = max(1, int(getattr(player, "level", 1) if level is None else level))
    choice = int(getattr(player, "color_choice", 0))
    if 1 <= choice <= len(PALETTE) and level >= PALETTE[choice - 1][0]:
        return choice
    if CUSTOM_COLOR <= choice <= LAST_COLOR_CHOICE and level >= GRADIENT_LEVEL:
        return choice
    return 0


def color_stops(player, choice=None, *, level=None):
    """Resolve the equipped style, or an explicit menu selection for preview."""
    if choice is None:
        choice = equipped_choice(player, level)
    if choice >= FIRST_GRADIENT:
        return gradient_stops(player, choice)
    if choice == CUSTOM_COLOR:
        packed = max(0, min(0xffffff, int(getattr(player, "custom_color", DEFAULT_CUSTOM_COLOR))))
        return (unpack_color(packed),)
    if choice:
        return (PALETTE[choice - 1][2],)
    level = max(1, int(getattr(player, "level", 1) if level is None else level))
    return (next(values for required, _, values in reversed(PALETTE) if level >= required),)


def color_values(player, level=None):
    """Use the top color as the accent for UI elements with a single color."""
    return color_stops(player, level=level)[0]


@lru_cache(maxsize=256)
def color_rows(stops, count):
    """Sample evenly spaced gradient stops, including both endpoints."""
    if len(stops) == 1 or count <= 1:
        return (stops[0],) * count
    rows = [stops[0]]
    for row in range(1, count - 1):
        index, remainder = divmod(row * (len(stops) - 1), count - 1)
        rows.append(tuple(
            round(start + (end - start) * remainder / (count - 1))
            for start, end in zip(stops[index], stops[index + 1])
        ))
    return (*rows, stops[-1])


def portrait_colors(player, count):
    from Scripts.functions import rgb

    return tuple(rgb(*values) for values in color_rows(color_stops(player), count))


@cache
def color_database():
    with Path(__file__).with_name("color_names.csv").open(encoding="utf-8", newline="") as source:
        return {
            unpack_color(int(row["hex"].removeprefix("#"), 16)): row["name"]
            for row in csv.DictReader(source)
        }


@lru_cache(maxsize=256)
def color_name(values):
    """Return the exact or nearest name from the bundled color database."""
    database = color_database()
    if values in database:
        return database[values]
    red, green, blue = values

    def distance(match):
        other_red, other_green, other_blue = match
        # Redmean distance weights the channels by their perceived difference.
        red_mean = (red + other_red) / 2
        return ((2 + red_mean / 256) * (red - other_red) ** 2
                + 4 * (green - other_green) ** 2
                + (2 + (255 - red_mean) / 256) * (blue - other_blue) ** 2)

    return database[min(database, key=distance)]
