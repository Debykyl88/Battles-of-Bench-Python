"""The notice board in Newfair: three small jobs a day, from people of the story. No screen code.

The jobs of a day are kept as numbers in the player's feats: which ones they
are (board_job0 to 2), how much they ask for, what the counter showed when they
were pinned up, and which of them are paid (board_paid, one bit each).
"""
from dataclasses import dataclass, field
import random
from typing import Callable

from Scripts.achievements import _feat, _stat
from Scripts.wares import today

SLOTS = 3
GEMS = 1  # for all three on one day


@dataclass(frozen=True)
class Job:
    who: str
    task: str
    words: str
    goals: tuple
    count: Callable = field(repr=False)
    # A station that has to be built first, or how far the story has to be.
    station: str = ""
    chapter: int = 0


# Saves know a job by its place in this list, counted from 1 because a counter of 0
# is not saved. New ones belong at the end.
JOBS = (
    Job("smith", "Win {n} battles", "Somebody is making noise on the road. Go and make more noise.", (2, 4), _stat("battles_won")),
    Job("smith", "Add {n} levels to your gear", "The forge is warm anyway. It would be a pity about the coal.", (4, 9), _stat("gear_levels_added")),
    Job("smith", "Salvage {n} pieces of gear", "I need scrap. You have scrap. You call it an inventory.", (2, 5), _stat("gear_salvaged")),
    Job("surveyor", "Catch {n} fish in the pond", "We are measuring the pond. The fish keep moving it.", (2, 4), _feat("fish_caught")),
    Job("surveyor", "Ride the train {n} times", "Please test the rails. Nobody said anything is wrong with them.", (1, 2), _feat("train_rides")),
    Job("surveyor", "Drink {n} potions in battle", "It is for a study. The study is about who does what we ask.", (1, 2), _feat("potions_drunk")),
    Job("snag", "Buy {n} things from the goblins", "Our stall is full. Suspiciously full. Please help before somebody asks.", (1, 2), _feat("goblin_deals"), "Goblin Woods", 2),
    Job("keeper", "Make {n} trade at Barrow Field", "Old things are piling up. The guests are starting to complain.", (1, 1), _feat("trades"), "Barrow Field", 3),
    Job("mossy", "Bring {n} trip home from the Troll Caves", "It gets lonely at the bottom. I would wave. From behind a rock.", (1, 1), _feat("cave_trips"), "Troll Caves", 5),
    Job("chief", "Defend the orc camp {n} time", "It will be Tuesday again. It is always nearly Tuesday.", (1, 1), _feat("steppe_runs"), "Orc Steppe", 7),
    Job("knight", "Win {n} duel at the Black Keep", "My sword is bored, my knees are cold. Come duel me, before I am old.", (1, 1), _feat("keep_wins"), "Black Keep", 9),
    Job("knight", "Win {n} battles with three stars", "Fight well today, and fight with grace. Avoid all damage to the face.", (1, 2), _feat("stars3")),
    Job("dragon", "Climb Dragon Peak {n} time", "THE STAIRS NEED SOMEBODY ON THEM. BRING A SCARF.", (1, 1), _feat("peak_climbs"), "Dragon Peak", 11),
    Job("elder", "Solve {n} old machines", "One of them has started to whistle. I am fairly sure it should not.", (2, 3), _feat("machines"), "Elder Ruins", 12),
)


def _feats(player):
    return getattr(player, "feats", None) or {}


def fits(player, job):
    feats = _feats(player)
    return (not job.station or feats.get("station:" + job.station, 0) > 0) and feats.get("story", 0) >= job.chapter


def pin(player, day=None):
    """Put up the jobs of a new day. Returns whether anything changed; the caller saves."""
    day, feats = today() if day is None else day, _feats(player)
    if feats.get("board_day") == day:
        return False
    rng = random.Random(day * 131 + feats.get("board_batch", 0) * 7919)
    pool = [index for index, job in enumerate(JOBS) if fits(player, job)]
    # Three different people, as long as there are enough of them.
    rng.shuffle(pool)
    chosen = []
    for fresh in (True, False):
        for index in pool:
            if len(chosen) < SLOTS and index not in chosen and (not fresh or JOBS[index].who not in [JOBS[other].who for other in chosen]):
                chosen.append(index)
    fresh = {**feats, "board_day": day, "board_paid": 0}
    for slot, index in enumerate(chosen):
        fresh |= {f"board_job{slot}": index + 1, f"board_goal{slot}": rng.randint(*JOBS[index].goals), f"board_base{slot}": JOBS[index].count(player)}
    player.feats = fresh
    return True


@dataclass(frozen=True)
class Notice:
    slot: int
    job: Job
    goal: int
    done: int
    paid: bool

    @property
    def ready(self):
        return self.done >= self.goal and not self.paid

    @property
    def task(self):
        words = self.job.task.format(n=self.goal)
        return words if self.goal != 1 else words.replace(" times", " time").replace("potions", "potion").replace("things", "thing").replace(" battles", " battle")


def notices(player):
    feats, found = _feats(player), []
    for slot in range(SLOTS):
        index = feats.get(f"board_job{slot}", 0) - 1
        if 0 <= index < len(JOBS):
            goal = max(1, feats.get(f"board_goal{slot}", 1))
            done = max(0, JOBS[index].count(player) - feats.get(f"board_base{slot}", 0))
            found.append(Notice(slot, JOBS[index], goal, min(goal, done), bool(feats.get("board_paid", 0) >> slot & 1)))
    return found


def pay(player):
    """(gold, dust) for one job."""
    level = max(1, getattr(player, "level", 1) or 1)
    return round((150 + 22 * level) / 10) * 10, 8 + level // 5


def waiting(player, day=None):
    """How many jobs are done but not paid yet."""
    return sum(notice.ready for notice in notices(player)) if _feats(player).get("board_day") == (today() if day is None else day) else 0


def claim(player, slot):
    """Pay one finished job and save. Returns (gold, dust, gems), or None if there is nothing to pay."""
    notice = next((entry for entry in notices(player) if entry.slot == slot), None)
    if notice is None or not notice.ready:
        return None
    gold, dust = pay(player)
    feats = _feats(player)
    paid = feats.get("board_paid", 0) | 1 << slot
    gems = GEMS if all(paid >> entry.slot & 1 for entry in notices(player)) else 0
    before = player.feats, player.money, player.dust, player.gems
    try:
        player.feats = {**feats, "board_paid": paid, "board_done": feats.get("board_done", 0) + 1}
        player.money += gold
        player.dust += dust
        player.gems += gems
        player.save()
    except OSError:
        player.feats, player.money, player.dust, player.gems = before
        raise
    return gold, dust, gems
