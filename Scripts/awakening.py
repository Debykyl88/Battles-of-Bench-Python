"""Awakening a weapon: what it costs, which effects there are, and what they do in a fight.

A finished weapon (level 25, refinement 5) can be awakened once. The player pays
first and then takes one of three cards. The weapon file keeps both steps in an
optional 14th field: "?one,two,three" while the cards wait, then the key of the
chosen effect. Files without that field stay exactly as they are.
"""
from dataclasses import dataclass
import random

GEMS, GOLD, DUST = 10, 1_000_000, 5_000
ATTACK, CRITICAL = 1.12, 20
CARDS = 3
# What every rarity turns into. Old codes count as the rarity they look like.
HIGHER = {"08": "02", "02": "03", "0b": "03", "03": "0d", "07": "0d", "0c": "0d", "0d": "0e", "0e": "0f"}
ULTRA = "0f"
NAMES = {"08": "Common", "02": "Rare", "0b": "Rare", "03": "Special", "07": "Special", "0c": "Special", "0d": "Legendary", "0e": "Divine", ULTRA: "Ultra-divine"}
FAMILIES = {"sword": "blade", "knife": "blade", "dagger": "blade", "bow": "shot", "pistol": "shot", "wand": "wand", "book": "book", "opinion": "book"}


@dataclass(frozen=True)
class Effect:
    key: str
    icon: str
    name: str
    text: str
    # The weapon family it belongs to, or the gift of the one weapon that can have it.
    family: str = ""
    gift: str = ""


EFFECTS = {effect.key: effect for effect in (
    Effect("edge", "⚔", "Second Edge", "Every critical hit cuts again for 35% of its damage.", "blade"),
    Effect("quick", "→", "Already Gone", "Every fifth move is followed by another turn.", "blade"),
    Effect("thin", "◇", "Thin Air", "Your moves ignore 35% of defense.", "blade"),
    Effect("polite", "✶", "The Polite End", "Foes below 30% health take 50% more damage.", "blade"),
    Effect("clean", "✦", "Clean Cut", "Critical hits open three wounds that bleed for two turns.", "blade"),
    Effect("after", "▲", "Aftermath", "Stopping a plan also stops the next one.", "heavy"),
    Effect("weight", "◆", "Paperweight", "Every move pushes the foe back by 12%.", "heavy"),
    Effect("crater", "✹", "Crater", "Main attacks also hit all other foes for 35%.", "heavy"),
    Effect("slow", "◇", "Slow and Certain", "The first move after a Guard deals 60% more damage.", "heavy"),
    Effect("roof", "♥", "Roof Included", "Every ultimate leaves you a shield of 15% health.", "heavy"),
    Effect("through", "→", "Through and Through", "Skills deal 12% more damage and hit all other foes for 60%.", "shot"),
    Effect("breath", "◎", "Deep Breath", "Hits on a foe at full health are always critical.", "shot"),
    Effect("quiver", "↺", "Spare Quiver", "A skill is ready again at once 25% of the time.", "shot"),
    Effect("space", "⚑", "Comfortable Distance", "Critical hits push the foe back by 15%.", "shot"),
    Effect("pinned", "✶", "Pinned Down", "After a skill, the next hit you take is 25% weaker.", "shot"),
    Effect("sparks", "✦", "Leftover Sparks", "Every second empowered move costs no class power.", "wand"),
    Effect("static", "✹", "Static", "Every fourth move deals 40% more damage and hits all other foes for 40%.", "wand"),
    Effect("fog", "☾", "House Fog", "Below half health, foes miss you 20% of the time.", "wand"),
    Effect("battery", "▲", "Rechargeable", "Every fight starts with 2 ultimate charges.", "wand"),
    Effect("twice", "♪", "Say It Twice", "Ultimates strike again for 40% of their damage.", "wand"),
    Effect("notes", "★", "Footnotes", "Every skill deals 12% more damage than the last one, up to 60%.", "book"),
    Effect("margin", "✶", "Notes in the Margin", "Every hit you take makes your moves 4% stronger, up to 32%.", "book"),
    Effect("index", "↺", "Index", "Skills are ready one turn sooner.", "book"),
    Effect("happy", "♥", "Happy Ending", "Skills restore 4% health.", "book"),
    Effect("aloud", "♪", "Read Aloud", "Every move that differs from the last one adds 6% damage, up to 30%. A repeat starts over.", "book"),
    Effect("shark", "✶", "Bring a Friend", "A second shark attacks after the first one.", gift="shark"),
    Effect("pigeons", "→", "Union Meeting", "Two more pigeons join: five in all.", gift="pigeons"),
    Effect("undo", "↺", "Undo", "Once per fight, the first hit that would cost a third of your health never happened.", gift="dizzy"),
    Effect("promotion", "★", "Promotion", "Every eighth move strikes like an ultimate.", gift="passant"),
    Effect("chapter", "✦", "Chapter Two", "Weakened foes also lose 30% of their defense.", gift="diary"),
    Effect("right", "→", "The Right One", "The other shoe drops: main attacks stop a plan 50% of the time.", gift="shoe"),
    Effect("extension", "▲", "Extension", "Ultimates reach the other foes for 100% and push the first one back by 20%.", gift="ladder"),
    Effect("sorrier", "♥", "Very, Very Sorry", "Stopping a plan restores 8% health instead of 5%, and gives an ultimate charge.", gift="sorry"),
    Effect("drummer", "♪", "Second Drummer", "Every second move deals 50% more damage instead of every fourth.", gift="drum"),
    Effect("third", "♥", "Third Opinion", "A deadly hit leaves you 20% health, twice per fight.", gift="opinion"),
)}


# ----------------------------------------------------------------- the item

def family_of(kind):
    return FAMILIES.get(str(kind or "").lower(), "heavy")


def effect_of(item):
    """The effect of an awakened weapon, or None."""
    return EFFECTS.get(str(getattr(item, "awake", "") or ""))


def waiting(item):
    """The cards that are paid for and wait to be chosen from."""
    text = str(getattr(item, "awake", "") or "")
    keys = text[1:].split(",") if text.startswith("?") else []
    return keys if keys and all(key in EFFECTS for key in keys) else []


def clean(text):
    """What a weapon file may hold. Anything unknown counts as not awakened."""
    text = str(text or "").strip()
    return text if text in EFFECTS or waiting(type("Text", (), {"awake": text})) else ""


def finished(item):
    """Whether a weapon has nothing left to gain but this."""
    from Scripts.functions import WEAPON_MAX_LEVEL, WEAPON_REFINEMENT_MAX

    return int(getattr(item, "level", 0) or 0) >= WEAPON_MAX_LEVEL and int(getattr(item, "refine", 0) or 0) >= WEAPON_REFINEMENT_MAX


def ready(item):
    return finished(item) and effect_of(item) is None and getattr(item, "rarity", "") in HIGHER


def missing(player):
    """What the player still lacks, as short words."""
    from Scripts.functions import format_number

    short = [(GEMS - int(getattr(player, "gems", 0) or 0), "gem"), (GOLD - int(player.money), "gold"), (DUST - int(getattr(player, "dust", 0) or 0), "magic dust")]
    return [f"{format_number(amount)} more {name}{'s' if name == 'gem' and amount > 1 else ''}" for amount, name in short if amount > 0]


def deal(item, rng=random):
    """Three effects that suit a weapon. A weapon with a gift always gets its own card."""
    from Scripts.Classes.companions import gift_of

    gift, family = gift_of(item), family_of(getattr(item, "type_raw", ""))
    own = [effect.key for effect in EFFECTS.values() if effect.gift and effect.gift == gift]
    return own + rng.sample([effect.key for effect in EFFECTS.values() if effect.family == family], CARDS - len(own))


def after(item):
    """(rarity, base attack, critical damage) once a weapon is awake."""
    atk = int(item.atk)
    return HIGHER[item.rarity], max(atk + 1, round(atk * ATTACK)), round(float(item.atkcrit) + CRITICAL, 6)


def undo(item):
    """Take an awakening back: the effect, the rarity, the attack and the critical damage."""
    if effect_of(item) is None:
        return
    atk = int(item.atk)
    guess = round(atk / ATTACK)
    item.atk = next((base for base in (guess, guess - 1, guess + 1) if base > 0 and max(base + 1, round(base * ATTACK)) == atk), max(1, guess))
    item.atkcrit = round(float(item.atkcrit) - CRITICAL, 6)
    # Several old codes rise to the same rarity. The usual one of them comes back.
    item.rarity = {"0f": "0e", "0e": "0d", "0d": "03", "03": "02", "02": "08"}.get(item.rarity, item.rarity)
    item.awake = ""


# ------------------------------------------------------------------- saving

def _rewrite(player, number, change):
    """Change a weapon file and the player together. When one cannot be saved, neither changes."""
    from Scripts import functions as api
    from Scripts.save_backups import backup_transaction

    path = api.PROJECT_ROOT / "Items" / "Weapons" / f"item{number}.txt"
    before, text = vars(player).copy(), path.read_text(encoding="utf-8")
    line, identity = api.read_item_record(path)
    parts = line.strip().split(";;")
    parts += ["0"] * (13 - len(parts))
    parts = parts[:13] + parts[13:14] + [""] * (14 - len(parts))
    try:
        with backup_transaction(api.PROJECT_ROOT):
            change(parts)
            api.write_file(str(path), ";;".join(parts) + (f"\ngear-id={identity}" if identity else ""))
            player.save()
    except OSError:
        vars(player).clear()
        vars(player).update(before)
        try:
            path.write_text(text, encoding="utf-8")
        except OSError:
            pass
        raise


def begin(player, number, rng=random):
    """Pay, and lay three cards out. They are saved with the payment. Returns their keys."""
    from Scripts.functions import read_inventory_item

    item = read_inventory_item(number, "Weapons")
    if waiting(item):
        return waiting(item)
    if not ready(item) or missing(player):
        raise ValueError("This weapon cannot be awakened now.")
    keys = deal(item, rng)

    def change(parts):
        player.gems -= GEMS
        player.money -= GOLD
        player.dust -= DUST
        # Nobody should salvage or trade it by accident.
        parts[11], parts[13] = "1", "?" + ",".join(keys)
    _rewrite(player, number, change)
    return keys


def finish(player, number, key):
    """Take one of the waiting cards: the weapon awakens and rises by one rarity."""
    from Scripts.achievements import record_feat
    from Scripts.functions import read_inventory_item

    item = read_inventory_item(number, "Weapons")
    if key not in waiting(item):
        raise ValueError("No such card.")
    rarity, atk, critical = after(item)

    def change(parts):
        parts[1], parts[4], parts[5], parts[11], parts[13] = rarity, str(atk), str(critical), "1", key
        record_feat(player, awakened=1)
    _rewrite(player, number, change)
    return read_inventory_item(number, "Weapons")


# ----------------------------------------------------------------- in fights

class Edge:
    """The effect of the weapon in the hero's hand during one fight."""

    def __init__(self, key):
        self.key = key
        self.skills = self.chain = self.empowered = self.pinned = 0
        self.primed = self.undone = False
        self.rises = 0

    def begin(self, player, state):
        if self.key == "battery":
            state.ultimate = min(state.full, max(2, state.ultimate))

    def base(self, state, move, power):
        """Percent of attack a move deals."""
        return max(power, state.power("ult")) if self.promoted(state) and move != "ult" else power

    def promoted(self, state):
        return self.key == "promotion" and state.moves % 8 == 7

    def pierce(self, state):
        return 35 if self.key == "thin" else 30 if self.key == "chapter" and state.weakened else 0

    def times(self, state, enemy, move):
        key = self.key
        if key == "polite":
            return 1.5 if enemy.hp < enemy.max_hp * .3 else 1
        if key == "slow":
            return 1.6 if self.primed else 1
        if key == "through":
            return 1.12 if move == "skill" else 1
        if key == "static":
            return 1.4 if state.moves % 4 == 3 else 1
        if key == "notes":
            return 1 + min(.6, .12 * self.skills) if move == "skill" else 1
        if key == "margin":
            return 1 + min(.32, .04 * state.hurt)
        if key == "aloud":
            return 1 + min(.3, .06 * (self.chain + 1 if state.previous != move else 0))
        return 1

    def aim(self, enemy):
        return 100 if self.key == "breath" and enemy.hp >= enemy.max_hp else 0

    def reach(self, state, move):
        """Percent of a move that also hits the other foes."""
        if self.promoted(state):
            return 60
        return {"crater": 35 * (move == "attack"), "through": 60 * (move == "skill"), "static": 40 * (state.moves % 4 == 3), "extension": 100 * (move == "ult")}.get(self.key, 0)

    def blows(self, move, hits):
        """What strikes again: (damage, whether critical) of every extra blow."""
        if self.key == "edge":
            return [(max(1, round(damage * .35)), False) for damage, critical in hits if critical]
        if self.key == "twice" and move == "ult":
            return [(max(1, round(sum(damage for damage, _ in hits) * .4)), False)]
        return []

    def struck(self, player, state, move, result, empowered, roll):
        """A move was carried out and paid for."""
        key = self.key
        if key == "quick" and state.moves % 5 == 0:
            player.av = getattr(player, "av", 0) + 100
            result.notes.append("Already gone: you act again.")
        elif key == "clean" and result.critical:
            state.marks.bleeding += [2] * 3
            result.notes.append(f"Bleeding ×{len(state.marks.bleeding)}.")
        elif key == "weight":
            result.push += 12
        elif key == "space" and result.critical:
            result.push += 15
        elif key == "extension" and move == "ult":
            result.push += 20
        elif key == "roof" and move == "ult":
            state.tent += round(player.total_hp * .15)
        elif key == "quiver" and move == "skill" and roll() < .25:
            state.cooldown = 0
            result.notes.append("Your skill is ready again.")
        elif key == "index" and move == "skill":
            state.cooldown = max(0, state.cooldown - 1)
        elif key == "pinned" and move == "skill":
            self.pinned = 1
        elif key == "happy" and move == "skill":
            result.healing += player.total_hp * .04
        elif key == "sparks" and empowered:
            self.empowered += 1
            if self.empowered % 2 == 0:
                state.resolve = state.limit
                result.notes.append("Leftover sparks: your power is back.")
        self.skills += move == "skill"
        self.primed = False

    def moved(self, previous, move):
        """Count how long the moves have kept changing."""
        self.chain = min(5, self.chain + 1) if previous != move else 0

    def misses(self, player, roll):
        return self.key == "fog" and player.hp * 2 < player.total_hp and roll() < .2

    def eased(self, rest):
        """What a pinned foe's hit loses."""
        if not self.pinned:
            return 0
        self.pinned -= 1
        return round(rest * .25)

    def undo(self, player, rest):
        """Whether a hit never happened."""
        if self.key != "undo" or self.undone or rest * 3 < player.total_hp:
            return False
        self.undone = True
        return True


def edge_of(player):
    key = getattr(player, "awake", "")
    return Edge(key) if key in EFFECTS else None
