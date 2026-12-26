"""The four regions of the caves: where a floor lies, who lives there and what is odd about it.

``Ground`` sits on a Fight like the war drum of the orc camp. Everywhere else
there is none, so ordinary battles know nothing about it.
"""
from dataclasses import dataclass
from functools import lru_cache
import random

TUNNELS = "tunnels"
RESTLESS = 3  # turns in a row until somebody falls asleep
HIGH_WATER, SHALLOW = 6, 60  # the turn the water arrives, and the speed it leaves alone
SHARDS, SHARD = 5, 8  # which hit a crystal throws back, and percent of health it takes


@dataclass(frozen=True)
class Region:
    key: str
    name: str
    # What is said on the way down, the rule in one line, and the foes that only live here.
    arrival: str
    rule: str
    foes: tuple = ()
    crew: str = ""


REGIONS = {region.key: region for region in (
    Region(TUNNELS, "Old Tunnels", "Stone, moss and somebody's lost shoe.", "Nothing unusual. For a cave."),
    Region("mushrooms", "Mushroom Forest", "It smells of rain and soup. Something is glowing.", "Spores: whoever acts three times in a row sleeps through the next turn.",
           ("Puffball", "Mushroom Knight"), "Fairy ring"),
    Region("halls", "Flooded Halls", "Your boots are full already.", "From your sixth turn on, the water slows the quick, puts out fires sooner and makes pushes stronger.",
           ("Pike in Armour", "Bubble Witch"), "Pond patrol"),
    Region("vaults", "Crystal Vaults", "You can see yourself in every wall. You look tired.", "Every fifth hit of a fight flies back from a crystal, at anyone.",
           ("Mirror Troll", "Glass Bat"), "Hall of mirrors"),
)}


@lru_cache(maxsize=64)
def region_of(seed, depth):
    """The region of a floor. It is never the same twice in a row."""
    here = ""
    # Far down it is enough to look back a little.
    for floor in range(max(1, depth - 12), depth + 1):
        here = random.Random(f"region|{seed}|{floor}").choice([key for key in REGIONS if key != here])
    return here


class Ground:
    """What the ground of a region does in one fight."""

    def __init__(self, key):
        self.key = key
        # Who acted last and how often in a row, the hero's turns, and hits so far.
        self.last, self.row, self.turns, self.hits = None, 0, 0, 0

    @property
    def flooded(self):
        return self.key == "halls" and self.turns >= HIGH_WATER

    def step(self, actor, immune=False):
        """A turn begins. actor is a foe, or None for the hero. Returns whether it is slept through."""
        self.turns += actor is None
        if self.key != "mushrooms":
            return False
        self.row = self.row + 1 if self.row and actor is self.last else 1
        self.last = actor
        if self.row <= RESTLESS or immune:
            return False
        self.row = 0
        return True

    def drowsy(self, actor=None):
        """How many turns in a row somebody had."""
        return self.row if self.key == "mushrooms" and self.row and self.last is actor else 0

    def words(self, crowded=False):
        """One line about what the ground is up to."""
        if self.key == "mushrooms":
            if self.last is None and self.row > 1:
                return "Spores: your third turn in a row. After it you will nod off." if self.row >= RESTLESS else "Spores: your second turn in a row. After the third you will nod off."
            return "Spores: whoever acts three times in a row sleeps through the next turn."
        if self.key == "halls":
            left = HIGH_WATER - self.turns
            return "High water: the quick are slower, fires go out sooner and pushes are stronger." if left <= 0 else f"The water rises. It is high in {left} turn{'s' if left > 1 else ''}."
        if self.key == "vaults":
            left = SHARDS - self.hits % SHARDS
            return "Crystals: the next hit flies back at anyone." if left == 1 else f"Crystals: {left} more hits, and one flies back at anyone."
        return ""

    def wade(self, speed):
        """Speed in the water: only the quick lose some."""
        return speed if not self.flooded or speed <= SHALLOW else SHALLOW + (speed - SHALLOW) * .6

    def push(self, amount):
        return amount * 1.5 if self.flooded else amount

    def rang(self):
        """A hit landed. Returns whether a crystal throws this one back."""
        self.hits += self.key == "vaults"
        return self.key == "vaults" and self.hits % SHARDS == 0

    def shard(self, player, foes, roll=random.random):
        """Whom the crystal hits, and how hard: (foe or None for the hero, damage). It never kills."""
        targets = [None, *foes]
        target = targets[min(len(targets) - 1, int(roll() * len(targets)))]
        health, full = (player.hp, player.total_hp) if target is None else (target.hp, target.max_hp)
        return target, max(0, min(health - 1, round(full * SHARD / 100)))


def ground_of(enemy):
    """The ground a foe stands on, or None."""
    return getattr(getattr(enemy, "fight", None), "ground", None)
