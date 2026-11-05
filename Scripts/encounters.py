"""Level-scaled encounters, readable intentions and session expedition rules.

Pure combat helpers live here; screens own navigation and functions.py owns saves.
"""
from dataclasses import dataclass, field
import random


TRAIT_DESCRIPTIONS = {
    "Keen Edge": "Main attacks deal 8% more damage.",
    "Mending": "Main attacks restore 2% of maximum HP.",
    "Iron Skin": "Incoming attack damage is reduced by 8%.",
    "Counterweight": "Guarding empowers your next skill by 35% (does not stack).",
    "Quickening": "A critical action restores 12 AV, once per action.",
    "Second Wind": "Potions restore 8% extra maximum HP while below half health.",
}
# name, HP factor, ATK factor, defense bonus, speed, personality, intention cycle
ROSTER = (
    ("Goblin", .80, .85, 0, 110, "Duelist", ("strike", "counter", "heavy")),
    ("Orc", 1.05, 1.05, 2, 90, "Berserker", ("strike", "strike", "heavy")),
    ("Troll", 1.35, .95, 0, 75, "Regenerator", ("strike", "mend", "heavy")),
    ("Dragon", 1.40, 1.15, 5, 80, "Firebreather", ("strike", "heavy", "guard")),
    ("Dark Knight", 1.15, 1.0, 12, 90, "Sentinel", ("guard", "heavy", "strike")),
    ("Necromancer", 1.0, .90, 2, 95, "Leech", ("drain", "strike", "mend")),
    ("Ancient Dragon", 1.7, 1.2, 8, 70, "Elder", ("heavy", "guard", "drain")),
)
PERSONALITIES = {
    "Duelist": "Counter hits harder if you repeat your last action.",
    "Berserker": "Deals 25% more damage below 40% health.",
    "Regenerator": "Mends 12% HP; a skill or ultimate interrupts mending.",
    "Firebreather": "Alternates heavy attacks and a defensive stance.",
    "Sentinel": "Guards against damage, then prepares a heavy attack.",
    "Leech": "Drain restores half the damage it deals.",
    "Elder": "Slow, durable; alternates heavy attacks, guard and drain.",
}
CONDITIONS = {
    "Clear skies": "Standard combat rules.",
    "Momentum": "Skills and ultimates cost 15 less AV (minimum 100).",
    "Dry ground": "All player healing is 25% weaker.",
    "Crosswind": "Enemies gain 12% speed; guard prevents 65% damage.",
    "Rising heat": "Enemy damage rises 4% per action, capped at 24%.",
}
INTENTS = {
    "strike": "Strike · normal attack",
    "heavy": "Heavy · 160% power; guard or interrupt",
    "counter": "Counter · 150% if you repeat an action",
    "mend": "Mend · recover 12% HP; skill/ultimate interrupts",
    "guard": "Guard · halve damage until next enemy action",
    "drain": "Drain · heal for half the damage dealt",
    "staggered": "Staggered · next action is skipped",
}


def base_health(level):
    level = max(1, min(100, int(level)))
    return round(50 + (level - 1) * 20 + (level - 1) * (level + 2) / 4)


def scaled_enemy(index, level, factory, difficulty=1, stage=0, condition="Clear skies"):
    from Scripts.battle import apply_difficulty
    level = max(1, min(100, int(level)))
    name, hp, atk, defense, speed, personality, cycle = ROSTER[index % len(ROSTER)]
    pressure = 1 + .09 * stage
    enemy = factory(
        name=name, level=level,
        hp=max(1, round((18 * level + 6) * (3.2 + .08 * level) * hp * pressure)),
        attack=max(1, round(base_health(level) * .12 * atk * pressure, 2)),
        defense=min(40, 4 + level * .16 + defense), speed=speed,
        xp_reward=round((12 + level * 3) * (1 + .15 * stage)),
        gold_reward=round((35 + level * 12) * (1 + .25 * stage)),
        personality=personality, intent_cycle=cycle, intent_index=0, intent=cycle[0],
        condition=condition, actions_taken=0, guarding=False,
        interrupted=False, last_player_action=None, repeated_action=False,
    )
    apply_difficulty(enemy, difficulty)
    if condition == "Crosswind":
        enemy.speed = round(enemy.speed * 1.12, 1)
    enemy.max_hp = enemy.hp
    enemy.av = 0
    return enemy


def intent_text(enemy):
    return INTENTS.get(getattr(enemy, "intent", "strike"), INTENTS["strike"])


def guard_key(bindings):
    used = {str(getattr(bindings, name, "")).lower()
            for name in ("attack", "skill", "ult", "heal", "forfeit")}
    return next(key for key in ("g", "v", "tab", "f9", "f10", "f11") if key not in used)


def focus_key(bindings):
    used = {str(getattr(bindings, name, "")).lower()
            for name in ("attack", "skill", "ult", "heal", "forfeit")}
    used.add(guard_key(bindings))
    return next(key for key in ("r", "tab", "f8", "f7", "f6", "f5", "f4") if key not in used)


def equipped_traits(*equipment):
    result = set()
    for item in equipment:
        ability = str(getattr(item, "ability", ""))
        name = str(getattr(item, "name", ""))
        for trait in TRAIT_DESCRIPTIONS:
            if ability == trait or name.startswith(trait + " "):
                result.add(trait)
    return result


def action_cost(enemy, cost, kind):
    discount = 15 if getattr(enemy, "condition", "") == "Momentum" and kind in ("skill", "ult") else 0
    return max(100, cost - discount) if discount else cost


def healing_factor(enemy):
    return .75 if getattr(enemy, "condition", "") == "Dry ground" else 1.0


def player_action(enemy, player, kind):
    enemy.repeated_action = getattr(enemy, "last_player_action", None) == kind
    enemy.last_player_action = kind
    if kind in ("skill", "ult") and getattr(enemy, "intent", "") in ("heavy", "mend"):
        enemy.interrupted = True
        enemy.intent = "staggered"
    player.last_combat_action = kind


def incoming_damage(player, enemy):
    power = {"heavy": 1.6, "counter": 1.5 if getattr(enemy, "repeated_action", False) else 1}.get(getattr(enemy, "intent", "strike"), 1)
    if getattr(enemy, "personality", "") == "Berserker" and enemy.hp < enemy.max_hp * .4:
        power *= 1.25
    if getattr(enemy, "condition", "") == "Rising heat":
        power *= 1 + min(.24, .04 * getattr(enemy, "actions_taken", 0))
    weakened = max(0, min(100, float(getattr(enemy, "attack_debuff_percent", 0))))
    defense = max(0, min(75, float(getattr(player, "total_def", 0))))
    guard = 1
    if getattr(player, "guarding", False):
        guard = .35 if getattr(enemy, "condition", "") == "Crosswind" else .45
    return max(0, round(enemy.attack * power * (1 - weakened / 100) * (1 - defense / 100)
                        * getattr(player, "damage_taken_multiplier", 1) * guard))


def resolve_enemy_action(player, enemy):
    """Return a log line and advance exactly one visible intention."""
    intent = getattr(enemy, "intent", "strike")
    enemy.guarding = False
    if getattr(enemy, "interrupted", False):
        message = "Interrupted! The enemy loses its action."
        enemy.interrupted = False
    elif intent == "guard":
        enemy.guarding = True
        message = "Enemy guards: incoming damage halved until its next action."
    elif intent == "mend":
        healed = min(enemy.max_hp - enemy.hp, max(1, round(enemy.max_hp * .12)))
        enemy.hp += healed
        message = f"Enemy mends {healed} HP."
    else:
        damage = incoming_damage(player, enemy)
        player.hp = max(0, player.hp - damage)
        message = f"{intent.title()}: enemy deals {damage} damage."
        if intent == "drain":
            healed = min(enemy.max_hp - enemy.hp, round(damage * .5))
            enemy.hp += healed
            message += f" Drains {healed} HP."
        if getattr(player, "guarding", False):
            message += " Your guard reduced the hit."
            player.guarding = False
    enemy.actions_taken = getattr(enemy, "actions_taken", 0) + 1
    cycle = getattr(enemy, "intent_cycle", ("strike",))
    enemy.intent_index = (getattr(enemy, "intent_index", 0) + 1) % len(cycle)
    enemy.intent = cycle[enemy.intent_index]
    return message


@dataclass
class Expedition:
    """Unbanked gold and gear are lost on defeat/forfeit; XP is always secured."""
    length: int
    route: list
    conditions: list
    stage: int = 0
    gold: int = 0
    gear: list = field(default_factory=list)
    rewarded_stages: set = field(default_factory=set)
    active: bool = True

    @classmethod
    def create(cls, first, rng=random):
        length = rng.randint(3, 5)
        return cls(length, [first] + [rng.randrange(len(ROSTER)) for _ in range(length - 1)],
                   [rng.choice(tuple(CONDITIONS)) for _ in range(length)])

    @property
    def complete(self):
        return self.stage + 1 >= self.length

    def reward(self, gold):
        if self.stage in self.rewarded_stages:
            return False
        self.gold += max(0, int(gold))
        self.rewarded_stages.add(self.stage)
        return True

    def advance(self):
        if self.complete or self.stage not in self.rewarded_stages:
            return False
        self.stage += 1
        return True

    def abandon(self):
        self.gold = 0
        self.gear.clear()
        self.active = False


def gear_drop(level, rng=random):
    category = rng.choice(("Weapons", "Bodywear", "Helmets"))
    trait = rng.choice(tuple(TRAIT_DESCRIPTIONS))
    noun = {"Weapons": "Blade", "Bodywear": "Coat", "Helmets": "Helm"}[category]
    item_level = max(1, min(25 if category == "Weapons" else 20, int(level) // (4 if category == "Weapons" else 5)))
    name = f"{trait} {noun}"
    if category == "Weapons":
        parts = ["sword", "03", name, item_level, 8 + 3 * level, 25, "None", 0,
                 f"{trait} expedition weapon.", .04, trait, 0, 0]
    else:
        parts = ["bodywear" if category == "Bodywear" else "helmet", "03", name, item_level,
                 round((5 + level * .25) / 1.035 ** item_level, 2), f"{trait} expedition equipment.", trait, 0, .035]
    return category, tuple(map(str, parts))


def store_gear(root, drop, backup_count=3):
    """Append a drop using the existing item format; never overwrite an item."""
    from Scripts.save_backups import backup_before_write
    category, parts = drop
    folder = root / "Items" / category
    folder.mkdir(parents=True, exist_ok=True)
    index = 1
    while True:
        path = folder / f"item{index}.txt"
        created = False
        try:
            if not path.exists():
                backup_before_write(root, path, ";;".join(parts), backup_count)
            with path.open("x", encoding="utf-8") as file:
                created = True
                file.write(";;".join(parts))
            return path
        except FileExistsError:
            index += 1
        except OSError:
            if created:
                path.unlink(missing_ok=True)
            raise
