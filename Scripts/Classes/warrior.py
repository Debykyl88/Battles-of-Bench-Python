"""Warrior move scaling and encounter resources."""
from dataclasses import dataclass

MOVES = ("attack", "skill", "ult")
NAMES = dict(zip(MOVES, ("Driving Strike", "Shieldbreaker", "Hammerfall")))
FIELDS = dict(zip(MOVES, ("skill_main", "skill_skill", "skill_ult")))


def rank(player, move):
    return getattr(player, FIELDS[move], 1)


def mastery(player):
    return max(1, min(10, (10 * sum(rank(player, m) for m in MOVES) + player.level) // 40))


def power(player, move):
    base, step = {"attack": (100, 5), "skill": (120, 5), "ult": (220, 10)}[move]
    return base + step * (rank(player, move) - 1)


def bonuses(level):
    return (10 + 2 * (level - 1), 20 + 3 * (level - 5) if level >= 5 else 0,
            50 + 20 * (level - 9) if level >= 9 else 0)


def bindings(bind):
    keys = [getattr(bind, move, default).lower() for move, default in zip(MOVES, ("space", "s", "w"))]
    used = {*keys, *(getattr(bind, field, "").lower() for field in ("heal", "forfeit", "back", "confirm", "deny"))}
    empower = next(k for k in ("e", "r", "g", "v", "f", "t", "z", "f6", "f7", "f8") if k not in used)
    return dict(zip((*MOVES, "empower"), (*keys, empower)))


@dataclass
class WarriorState:
    resolve: int = 0
    ultimate: int = 0
    cooldown: int = 0
    previous: str = ""
    armed: bool = False
    braced: bool = False

    gained_from_hit: bool = False

    def absorb(self, damage, level):
        if damage <= 0:
            return 0, 0
        if not self.gained_from_hit:
            self.resolve = min(8, self.resolve + 1)
            self.gained_from_hit = True
        if not self.braced:
            return 0, 0
        self.braced = False
        _, reduction, counter = bonuses(level)
        return round(damage * reduction / 100), counter

    def available(self, move):
        return {"attack": True, "skill": self.cooldown == 0, "ult": self.ultimate == 5,
                "empower": self.resolve == 8}[move]

    def spend(self, move, level):
        bonus, reduction, _ = bonuses(level)
        empowered = self.armed
        if empowered:
            self.resolve = 0
            self.armed = False
            self.braced = bool(reduction)
        self.resolve = min(8, self.resolve + 2 + int(bool(self.previous) and self.previous != move))
        self.previous = move
        self.cooldown = 2 if move == "skill" else max(0, self.cooldown - 1)
        self.ultimate = 0 if move == "ult" else min(5, self.ultimate + 1)
        return bonus if empowered else 0
