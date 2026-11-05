"""Level-gated player colors shared across screens."""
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


def color_values(player, level=None):
    level = max(1, int(level if level is not None else player.level))
    choice = int(getattr(player, 'color_choice', 0))
    if choice == len(PALETTE) + 1 and level >= 100:
        packed = max(0, min(0xffffff, int(getattr(player, 'custom_color', 0xb9dce7))))
        return (packed >> 16, (packed >> 8) & 255, packed & 255)
    if 1 <= choice <= len(PALETTE) and level >= PALETTE[choice - 1][0]:
        return PALETTE[choice - 1][2]
    return next(entry[2] for entry in reversed(PALETTE) if level >= entry[0])
