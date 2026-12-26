"""The trip of the day: two floors, one good rule, one mean one and three cards that fit together."""
import datetime
import random

from Scripts import daily
from Scripts.Caves.buffs import BUFFS, LEGENDARY
from Scripts.Caves.fusions import FUSIONS

LENGTH, GEMS = 2, 2
GOOD = {
    "rich": "Gold is worth twice as much.", "strong": "All damage +30%.", "healthy": "Maximum health +25%.", "quick": "Speed +12%.",
    "sharp": "Critical chance +20%.", "charged": "Every fight starts with a full ultimate.", "flask": "You find four potions at the entrance.",
    "kind": "Every won fight restores 6% health.", "choice": "Every offer has one more card.", "lucky": "Every offer has better cards.",
}
MEAN = {
    "huge": "Foes have 25% more health.", "angry": "Foes hit 15% harder.", "swift": "Foes act 10% faster.", "thirst": "Potions heal only half.",
    "sleepless": "Respites heal only half.", "stony": "Foes have 10% more defense.", "odd": "Every foe has a trait.", "dear": "Stores cost twice as much.",
    "thin": "Maximum health −15%.", "signs": "Somebody has painted over all signs.",
}


def day_of(date=None):
    return (date or datetime.date.today()).toordinal()


def seed_of(day):
    return random.Random(f"today|{day}").randrange(1 << 40)


def rules_of(day):
    """The good rule and the mean one."""
    rng = random.Random(f"rules|{day}")
    good, mean = rng.choice(tuple(GOOD)), rng.choice(tuple(MEAN))
    # Rules that cancel each other out would be a wasted day.
    while (good, mean) in (("healthy", "thin"), ("flask", "thirst")):
        mean = rng.choice(tuple(MEAN))
    return good, mean


def words(rule):
    return GOOD.get(rule) or MEAN[rule]


def cards_of(day):
    """Both halves of a fusion, and one more of their kind."""
    rng = random.Random(f"cards|{day}")
    parts = FUSIONS[rng.choice(tuple(FUSIONS))].parts
    family = BUFFS[rng.choice(parts)].family
    third = rng.choice([key for key, buff in BUFFS.items() if buff.family == family and key not in parts and buff.rarity < LEGENDARY and not buff.region])
    return (*parts, third)


def left(player, day=None):
    return daily.left(player, "cave", day_of() if day is None else day)


def best(player, day=None):
    """The best result of the day as (floor, percent of health, whether the bottom was reached), or None."""
    feats, day = getattr(player, "feats", None) or {}, day_of() if day is None else day
    score = feats.get("today_best", 0) if feats.get("today_day") == day else 0
    return (score // 1000, score % 1000 // 2, bool(score % 2)) if score else None


def noted(player, day, depth, health, won):
    """The feats with a result of the day in them. Only a better one replaces the old one."""
    feats = dict(getattr(player, "feats", None) or {})
    score = depth * 1000 + 2 * max(0, min(100, round(health * 100))) + bool(won)
    if feats.get("today_day") != day or feats.get("today_best", 0) < score:
        feats.update(today_day=day, today_best=score)
    return feats
