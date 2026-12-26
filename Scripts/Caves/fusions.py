"""Two buffs that become one: which ones fit, and what they turn into.

A fusion keeps everything its two parts do at level III and adds its own effect.
The effects themselves are in ``buffs.Boons``.
"""
from dataclasses import dataclass

FUSED = 3  # its rarity, one above Legendary


@dataclass(frozen=True)
class Fusion:
    key: str
    icon: str
    name: str
    parts: tuple
    text: str
    rarity: int = FUSED

    def words(self, rank=1):
        return self.text


FUSIONS = {fusion.key: fusion for fusion in (
    Fusion("wax", "✹", "Wax Catastrophe", ("matches", "candle"), "Every main attack sets everyone on fire. Fire burns up to six times as hot."),
    Fusion("questionable", "✶", "Questionable Soup", ("mushroom", "soup"), "Your poison heals you for what it deals."),
    Fusion("many", "↺", "Too Many of You", ("echo", "twin"), "Three shadows repeat every move, each for 30% of its damage."),
    Fusion("hedge", "◇", "Hedge", ("cactus", "moss"), "Your shield returns everything it swallows."),
    Fusion("bribery", "◈", "Bribery", ("change", "purse"), "Once per fight, pay a foe to leave. Bosses are too proud."),
    Fusion("talk", "⚔", "Do Not Talk to Me", ("monday", "giant"), "At half health or less, deal double damage and take half."),
    Fusion("third", "✹", "Third Encore", ("finale", "encore"), "The first two ultimates of a fight give back all their charges."),
    Fusion("peel", "→", "Banana Peel", ("slippery", "cow"), "Dodging a foe stops its next plan."),
    Fusion("torch", "▲", "Angry Torch", ("kindling", "club"), "Main attacks always set the foe on fire, and deal 60% more to anything that burns."),
    Fusion("theft", "→", "Time Theft", ("minute", "socks"), "An ultimate is followed by two more turns."),
    Fusion("skin", "♥", "Thick Skin", ("lichen", "breakfast"), "Maximum health +20%. No hit takes more than a quarter of it."),
    Fusion("passive", "◇", "Passive Aggression", ("patience", "grudge"), "After a Guard, your next move deals double damage. Every Guard counts as a grudge."),
    Fusion("happy", "✚", "Happy Hour", ("second", "card"), "After a potion, your next three moves deal 50% more. Stores sell potions for half."),
    Fusion("print", "◎", "Fine Print", ("invoice", "glasses"), "Every critical hit adds 5% damage for the fight, up to ten times, and pays a little gold."),
    Fusion("unpaid", "♪", "Unpaid Overtime", ("overtime", "stubborn"), "Every move of a fight makes the next ones 6% stronger, up to twelve times."),
    Fusion("dentist", "◎", "Grumpy Dentist", ("tooth", "bully"), "Foes below half health always take critical hits, and 40% more of them."),
)}
# Which fusion a buff can become a part of.
PARTNER = {part: fusion.key for fusion in FUSIONS.values() for part in fusion.parts}


def other_part(key):
    """The buff that a buff can be fused with, or an empty string."""
    fusion = FUSIONS.get(PARTNER.get(key, ""))
    return "" if fusion is None else next(part for part in fusion.parts if part != key)


def ready(ranks):
    """Fusions whose parts are both good enough."""
    return [key for key, fusion in FUSIONS.items() if all(ranks.get(part, 0) >= 2 for part in fusion.parts)]


def gone(ranks):
    """Buffs that already went into a fusion. They are not found again."""
    return {part for key in ranks if key in FUSIONS for part in FUSIONS[key].parts}
