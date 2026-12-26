"""Achievements: what they ask for, how far the player is, and what they pay.

An achievement is earned while playing and only shows a popup then. Its reward
is handed over the next time the player reaches the village.
"""
from collections import deque
from dataclasses import dataclass, field
from typing import Callable

EARNED, CLAIMED = 1, 2


@dataclass(frozen=True)
class Achievement:
    key: str
    icon: str
    name: str
    text: str
    goal: int
    count: Callable = field(repr=False)
    gold: int = 0
    dust: int = 0
    potions: int = 0


def _stat(name):
    return lambda player: getattr(player, name, 0) or 0


def _feat(name):
    return lambda player: (getattr(player, "feats", None) or {}).get(name, 0)


def _kinds(prefix, names):
    """How many of the named kinds were met at least once."""
    return lambda player: sum((getattr(player, "feats", None) or {}).get(prefix + name, 0) > 0 for name in names)


FOES = ("Goblin", "Orc", "Troll", "Dragon", "Dark Knight", "Necromancer", "Ancient Dragon")
STATIONS = ("Goblin Woods", "Barrow Field", "Troll Caves", "Orc Steppe", "Black Keep", "Dragon Peak", "Elder Ruins")
CAVE_BOSSES = ("Mossy", "Goblin King", "Orc Warchief", "Dragon", "Dark Knight", "Necromancer", "Ancient Dragon")
CAVE_EVENTS = ("potions", "lost", "bridge", "mirror", "terms", "dragon", "queue", "hugs", "employee", "box", "picnic", "choir",
               "vending", "snails", "dentist", "bell", "ghost", "cat", "audit", "lift")
FUSED = ("wax", "questionable", "many", "hedge", "bribery", "talk", "third", "peel", "torch", "theft", "skin", "passive", "happy", "print", "unpaid", "dentist")
VOWS = ("guard", "ult", "crit", "again", "half", "first", "heavy", "poison")
ODDITIES = ("Somebody's Left Shoe", "Ladder, Barely Used", "Someone Else's Coat", "Welcome Mat", "Cooking Pot, Still Warm", "Traffic Cone")
FISH = ("minnow", "roach", "perch", "carp", "tench", "bream", "eel", "pike", "catfish", "gold", "moon", "gregory")
RELICS = ("whisper", "hinge", "chisel", "lantern", "robe", "pointer")
KINDS = ("warrior", "ranger", "mage", "paladin")


def _ranks(crowns):
    """Counts learned skill ranks, or finished crown skills."""
    def count(player):
        from Scripts.Classes.roster import CLASSES, learned

        ranks = [(kind, star, rank) for kind in CLASSES for star, rank in learned(player, kind).items()]
        if not crowns:
            return sum(rank for _, _, rank in ranks)
        return sum(star.endswith("crown") and rank >= CLASSES[kind].star(star).ranks for kind, star, rank in ranks)
    return count


ACHIEVEMENTS = (
    Achievement("first_win", "⚔", "Beginner's Luck", "Win your first battle", 1, _stat("battles_won"), gold=100),
    Achievement("wins_10", "⚔", "Known Troublemaker", "Win 10 battles", 10, _stat("battles_won"), gold=400, potions=1),
    Achievement("wins_50", "⚔", "Bench Veteran", "Win 50 battles", 50, _stat("battles_won"), gold=1500, dust=60),
    Achievement("wins_250", "⚔", "Local Legend", "Win 250 battles", 250, _stat("battles_won"), gold=8000, dust=300),
    Achievement("stars_1", "★", "Not a Scratch", "Win a battle with three stars", 1, _feat("stars3"), gold=150),
    Achievement("stars_25", "★", "Show-off", "Win 25 battles with three stars", 25, _feat("stars3"), gold=1500, dust=80),
    Achievement("close_call", "♥", "By a Thread", "Win with a tenth of your health or less", 1, _feat("close_calls"), gold=300, potions=2),
    Achievement("loss_1", "☁", "Learning Experience", "Lose a battle. It happens", 1, _stat("battles_lost"), potions=2),
    Achievement("foes", "◎", "Met the Neighbours", "Defeat every kind of opponent", len(FOES), _kinds("foe:", FOES), gold=2500, dust=120),
    Achievement("classes", "◈", "Identity Crisis", "Win a battle with every class", len(KINDS), _kinds("class:", KINDS), gold=1200, dust=60),
    Achievement("expedition_1", "▲", "There and Back", "Bring an expedition home", 1, _feat("expeditions"), gold=250),
    Achievement("expedition_15", "▲", "Frequent Wanderer", "Bring 15 expeditions home", 15, _feat("expeditions"), gold=2500, dust=100),
    Achievement("potion", "✚", "Down the Hatch", "Drink a potion in battle", 1, _feat("potions_drunk"), potions=1),
    Achievement("level_10", "✧", "Growing Pains", "Reach level 10", 10, _stat("level"), gold=500, dust=20),
    Achievement("level_25", "✧", "Quarter Pounder", "Reach level 25", 25, _stat("level"), gold=1500, dust=60),
    Achievement("level_50", "✧", "Halfway Hero", "Reach level 50", 50, _stat("level"), gold=4000, dust=150),
    Achievement("level_100", "✧", "Nothing Left to Prove", "Reach level 100", 100, _stat("level"), gold=15000, dust=500),
    Achievement("skill_1", "✦", "Star Pupil", "Learn your first skill", 1, _ranks(False), dust=20),
    Achievement("crown_1", "♛", "Crowning Moment", "Finish a crown skill", 1, _ranks(True), gold=2000, dust=100),
    Achievement("forge_10", "⚒", "Warm Anvil", "Add 10 levels to your gear", 10, _stat("gear_levels_added"), gold=200),
    Achievement("forge_100", "⚒", "Regular at the Forge", "Add 100 levels to your gear", 100, _stat("gear_levels_added"), gold=1500, dust=60),
    Achievement("forge_500", "⚒", "The Smith Knows Your Order", "Add 500 levels to your gear", 500, _stat("gear_levels_added"), gold=6000, dust=250),
    Achievement("refine_1", "◆", "A Finer Point", "Refine a weapon", 1, _stat("weapons_refined"), dust=80),
    Achievement("refine_5", "◆", "Crystal Clear", "Refine weapons 5 times", 5, _stat("weapons_refined"), dust=300),
    Achievement("salvage_10", "♻", "Spring Cleaning", "Salvage 10 pieces of gear", 10, _stat("gear_salvaged"), gold=300, dust=20),
    Achievement("salvage_100", "♻", "One Hero's Trash", "Salvage 100 pieces of gear", 100, _stat("gear_salvaged"), gold=2000, dust=120),
    Achievement("train_1", "▣", "All Aboard", "Ride the evening express", 1, _feat("train_rides"), gold=150),
    Achievement("train_10", "▣", "Window Seat", "Ride the evening express 10 times", 10, _feat("train_rides"), gold=800),
    Achievement("station_1", "▣", "Next Stop: Anywhere", "Have a new railway station built", 1, _kinds("station:", STATIONS), gold=600),
    Achievement("goblin_odd", "?", "Definitely Not Stolen", "Buy all six odd items from the goblins", 6, _kinds("odd:", ODDITIES), gold=6000, dust=200),
    Achievement("trades_10", "⇄", "Old for New", "Make 10 trades at Barrow Field", 10, _feat("trades"), gold=2500, dust=80),
    Achievement("bears_10", "♥", "Bear With Me", "Hear Bjorn mention the bear 10 times", 10, _feat("bears"), gold=1000, potions=2),
    Achievement("cave_1", "▼", "Daylight Again", "Bring a trip home from the Troll Caves", 1, _feat("cave_trips"), gold=1500, potions=2),
    Achievement("cave_deep", "▼", "Off the Map", "Reach floor 10 of the Troll Caves", 10, _feat("cave_deepest"), gold=8000, dust=250),
    Achievement("cave_bosses", "♛", "They Take Turns", "Defeat all seven bosses of the Troll Caves", 7, _kinds("boss:", CAVE_BOSSES), gold=8000, dust=250),
    Achievement("cave_events", "?", "Seen It All", "Live through all 20 Occurrences", 20, _kinds("event:", CAVE_EVENTS), gold=5000, dust=150),
    Achievement("cave_deals", "☾", "Fine Print", "Bring a trip home with three corrupted deals", 3, _feat("cave_deals"), gold=4000, dust=150),
    Achievement("cave_third", "★", "Third Time Lucky", "Raise a buff to level III", 1, _feat("cave_third"), gold=1500, potions=1),
    Achievement("cave_fused", "✹", "Do Not Try This at Home", "Fuse two buffs", 1, _kinds("fused:", FUSED), gold=3000, dust=80),
    Achievement("cave_all_fused", "✹", "Mad Science", "Make all 16 fusions", 16, _kinds("fused:", FUSED), gold=20000, dust=500),
    Achievement("cave_step_5", "▲", "Halfway Down", "Win a trip on difficulty step 5", 5, _feat("cave_step_won"), gold=8000, dust=250),
    Achievement("cave_step_10", "▲", "Nothing Left to Prove", "Win a trip on difficulty step 10", 10, _feat("cave_step_won"), gold=30000, dust=800),
    Achievement("awakened", "✦", "Good Morning", "Awaken a weapon", 1, _feat("awakened"), gold=10000, dust=300),
    Achievement("steppe_flag", "⚑", "Rudest Thing Ever", "Plant your flag in the orc camp", 1, _feat("steppe_flags"), gold=2500, potions=2),
    Achievement("steppe_ten", "♛", "End of Tuesday", "Hold the orc camp for all ten waves", 1, _feat("steppe_won"), gold=10000, dust=250),
    Achievement("steppe_beat", "♪", "Perfect Timing", "Win a wave with a hit on the drum beat", 1, _feat("beat_wins"), gold=2500, dust=100),
    Achievement("keep_win", "⚔", "Polite Applause", "Win a duel at the Black Keep", 1, _feat("keep_wins"), gold=3000, potions=2),
    Achievement("keep_vows", "✦", "All Eight Candles", "Keep every vow of the Black Keep", 8, _kinds("vow:", VOWS), gold=10000, dust=300),
    Achievement("dragon_1", "▲", "Sorry to Wake You", "Beat the dragon of Dragon Peak", 1, _feat("dragon_wins"), gold=6000, potions=3),
    Achievement("peak_quiet", "☾", "Mouse on a Mountain", "Beat the dragon with a noise below 20", 1, _feat("quiet_peaks"), gold=8000, dust=250),
    Achievement("ruins_perfect", "★", "Look Twice, Turn Once", "Solve 30 old machines with three stars", 30, _feat("perfect_rooms"), gold=10000, dust=300),
    Achievement("ruins_relics", "◇", "The Whole Shelf", "Take all six relics of the Elder Ruins", 6, _kinds("relic:", RELICS), gold=8000, dust=250),
    Achievement("story_end", "♥", "Sit Down", "Bring the bench home", 14, _feat("story"), gold=5000, potions=3),
    Achievement("jobs_1", "▤", "Helpful Stranger", "Finish a job from the notice board", 1, _feat("board_done"), gold=500),
    Achievement("jobs_30", "▤", "Pillar of the Village", "Finish 30 jobs from the notice board", 30, _feat("board_done"), gold=9000, dust=250),
    Achievement("fish_1", "≈", "Something Fishy", "Catch a fish in the pond", 1, _feat("fish_caught"), gold=300),
    Achievement("fish_all", "≈", "Full House", "Catch every kind of fish", len(FISH), _kinds("fish:", FISH), gold=9000, dust=250),
    Achievement("shards_10", "◇", "Valued Customer", "Buy 10 fragments from Fragment™ Corp.", 10, _feat("fragments_bought"), dust=80),
    Achievement("gold_10k", "◉", "Heavy Pockets", "Hold 10,000 gold at once", 10_000, _stat("money"), dust=40),
    Achievement("gold_100k", "◉", "Buy the Bench", "Hold 100,000 gold at once", 100_000, _stat("money"), dust=200),
)
BY_KEY = {achievement.key: achievement for achievement in ACHIEVEMENTS}

# Earned achievements whose popup has not been shown yet.
popups = deque()


def validate_state(value):
    """Keep only known achievements with a known state."""
    if not isinstance(value, dict):
        return {}
    return {key: state for key, state in value.items() if key in BY_KEY and type(state) is int and state in (EARNED, CLAIMED)}


def validate_feats(value):
    if not isinstance(value, dict):
        return {}
    return {name: count for name, count in value.items() if isinstance(name, str) and len(name) <= 40 and type(count) is int and count > 0}


def record_feat(player, **feats):
    """Count things the lifetime stats do not track. The caller saves the player."""
    counts = dict(getattr(player, "feats", None) or {})
    for name, amount in feats.items():
        counts[name] = counts.get(name, 0) + amount
    # A new dictionary, because a failed save puts the previous one back.
    player.feats = counts


def progress(player, achievement):
    """How much of the goal is reached. Something earned stays complete."""
    if achievement.key in (getattr(player, "achievements", None) or {}):
        return achievement.goal
    return min(achievement.goal, max(0, int(achievement.count(player))))


def check(player):
    """Mark everything the player has just reached and queue its popup."""
    state = getattr(player, "achievements", None)
    if state is None:
        return ()
    fresh = [achievement for achievement in ACHIEVEMENTS if achievement.key not in state and achievement.count(player) >= achievement.goal]
    if fresh:
        player.achievements = {**state, **{achievement.key: EARNED for achievement in fresh}}
    return fresh


def waiting(player):
    """Earned achievements whose reward is still to be handed over."""
    state = getattr(player, "achievements", None) or {}
    return [achievement for achievement in ACHIEVEMENTS if state.get(achievement.key) == EARNED]


def claim(player):
    """Pay every waiting reward and save. Returns (achievements, gold, dust, potions)."""
    paid = waiting(player)
    gold, dust, potions = (sum(getattr(achievement, name) for achievement in paid) for name in ("gold", "dust", "potions"))
    if paid:
        before = vars(player).copy()
        player.achievements = {**player.achievements, **{achievement.key: CLAIMED for achievement in paid}}
        player.money += gold
        player.dust += dust
        player.healing_potions += potions
        try:
            player.save()
        except OSError:
            vars(player).clear()
            vars(player).update(before)
            raise
    return paid, gold, dust, potions
