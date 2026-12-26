"""Ten difficulty steps. Their rules add up: step 4 has the rules of 1, 2 and 3, too."""

STEPS = (
    "Foes have 20% more health.",
    "Elites have two traits.",
    "Respites and stairs heal a third less.",
    "Stores cost 30% more.",
    "Bosses change at 65% health instead of 50%.",
    "Foes hit 8% harder.",
    "One more Elite waits on every floor.",
    "Foes act 6% faster.",
    "Every offer has one card fewer.",
    "Two bosses wait at the bottom, one after the other.",
)
HIGHEST = len(STEPS)
TOUGH, TRAITS, TIRED, DEAR, EARLY, ROUGH, CROWDED, HASTY, SCARCE, DOUBLE = range(1, HIGHEST + 1)


def unlocked(player):
    """The highest step a player may choose."""
    return max(0, min(HIGHEST, (getattr(player, "feats", None) or {}).get("cave_step", 0)))


def pay(step):
    """What gold is multiplied with."""
    return 1 + .1 * step


def gems(step):
    """How many more gems the bottom holds."""
    return step // 2
