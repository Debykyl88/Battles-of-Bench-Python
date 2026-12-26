"""The pond behind Newfair: who lives in it, who bites, and who swims at home. No screen code.

Every kind has two counters in the player's feats: fish:KEY is how many were
caught, fishlen:KEY the longest of them in millimetres.
"""
from dataclasses import dataclass
import random

GOLD = (120, 450, 1500, 6000)  # for the first one of each kind, by rarity
RANKS = ("common", "uncommon", "rare", "one of a kind")
SHOWN = 3  # of one kind in the aquarium


@dataclass(frozen=True)
class Fish:
    key: str
    name: str
    words: str
    rank: int
    # Length in millimetres.
    low: int
    high: int
    shape: str
    colors: tuple
    hours: tuple = ("day", "dusk", "night")


FISH = (
    Fish("minnow", "Minor Minnow", "It hopes to be a whale one day.", 0, 40, 90, "small", ((176, 196, 214), (120, 146, 176), (236, 244, 250))),
    Fish("roach", "Polite Roach", "It let the others bite first.", 0, 120, 320, "round", ((206, 196, 170), (214, 104, 84), (246, 240, 220))),
    Fish("perch", "Perched Perch", "Found sitting on a branch. Nobody knows why.", 0, 150, 420, "round", ((126, 160, 84), (226, 132, 66), (206, 220, 150))),
    Fish("carp", "Carpet Carp", "Soft, and mostly found on the floor.", 0, 300, 820, "round", ((198, 140, 74), (150, 92, 54), (240, 200, 130))),
    Fish("tench", "Tench Coat", "Two smaller fish on top of each other.", 0, 200, 560, "long", ((96, 116, 72), (62, 78, 56), (170, 178, 110)), ("dusk", "night")),
    Fish("bream", "Daydream Bream", "It was thinking of something else.", 0, 200, 600, "round", ((150, 170, 190), (98, 112, 146), (228, 234, 240)), ("day",)),
    Fish("eel", "I'll Be Back Eel", "It will.", 1, 400, 1100, "eel", ((84, 96, 104), (56, 66, 78), (170, 182, 160)), ("dusk", "night")),
    Fish("pike", "Take a Pike", "Do not put your ear near it.", 1, 450, 1250, "long", ((104, 142, 92), (70, 98, 70), (214, 220, 150))),
    Fish("catfish", "Cat, Fish", "It ignores you. Then it wants food.", 1, 500, 1500, "cat", ((132, 112, 118), (92, 76, 88), (214, 196, 190))),
    Fish("gold", "Payday Goldfish", "Not real gold. The smith bit it to check.", 2, 80, 260, "round", ((250, 170, 60), (232, 104, 48), (255, 232, 140)), ("day", "dusk")),
    Fish("moon", "Half a Moonfish", "The other half is up there.", 2, 250, 700, "moon", ((216, 222, 250), (150, 158, 220), (255, 255, 255)), ("night",)),
    Fish("gregory", "Gregory", "He has lived here longer than the village. He let you.", 3, 1800, 2400, "long", ((190, 92, 92), (120, 52, 72), (255, 214, 130))),
)
BY_KEY = {fish.key: fish for fish in FISH}
WEIGHTS = (100, 34, 11, 2)
# Seconds in which a bite can be answered. Rare ones are quicker, but never by much.
BITE = (1.5, 1.3, 1.15, 1.0)


def _feats(player):
    return getattr(player, "feats", None) or {}


def caught(player, key):
    return _feats(player).get("fish:" + key, 0)


def longest(player, key):
    return _feats(player).get("fishlen:" + key, 0)


def kinds(player):
    return sum(caught(player, fish.key) > 0 for fish in FISH)


def next_fish(player, period, rng=random):
    """(fish, millimetres) of whoever bites. Kinds that are still missing are a little hungrier."""
    pool = [fish for fish in FISH if period in fish.hours and not (fish.rank == 3 and (caught(player, fish.key) or kinds(player) < 6))]
    fish = rng.choices(pool, [WEIGHTS[fish.rank] * (1 if caught(player, fish.key) else 1.8) for fish in pool])[0]
    # Two rolls make middle sizes the usual ones.
    return fish, round(fish.low + (fish.high - fish.low) * (rng.random() + rng.random()) / 2)


def land(player, fish, size):
    """Keep a fish and save. Returns (gold, whether it is the first, whether it is the longest)."""
    feats = _feats(player)
    first, record = not caught(player, fish.key), size > longest(player, fish.key)
    gold = GOLD[fish.rank] if first else 0
    before = player.feats, player.money
    try:
        player.feats = {**feats, "fish:" + fish.key: caught(player, fish.key) + 1, "fishlen:" + fish.key: max(size, longest(player, fish.key)),
                        "fish_caught": feats.get("fish_caught", 0) + 1}
        player.money += gold
        player.save()
    except OSError:
        player.feats, player.money = before
        raise
    return gold, first, record


def tank(player):
    """The fish at home: up to three of each kind."""
    return [fish for fish in FISH for _ in range(min(SHOWN, caught(player, fish.key)))]


def star(player):
    """The fish in the place of honour, or None."""
    index = _feats(player).get("fish_star", 0) - 1
    return FISH[index] if 0 <= index < len(FISH) and caught(player, FISH[index].key) else None


def honour(player, fish):
    """Give a fish the place of honour, or take it away again. Saves."""
    before = player.feats
    try:
        player.feats = {**_feats(player), "fish_star": 0 if star(player) is fish else FISH.index(fish) + 1}
        player.save()
    except OSError:
        player.feats = before
        raise


def length(size):
    return f"{size / 10:.1f} cm" if size < 1000 else f"{size / 1000:.2f} m"
