"""Everything that makes a hero stronger or stranger for one trip.

``Boons`` is what a fight sees: DuelState and incoming_damage ask it for help.
It never touches the save, and outside the caves there is none.
"""
from dataclasses import dataclass
import random

COMMON, RARE, LEGENDARY = range(3)
RARITIES = ("Common", "Rare", "Legendary")
TINTS = ((172, 206, 178), (134, 190, 250), (255, 208, 112))


@dataclass(frozen=True)
class Buff:
    key: str
    icon: str
    name: str
    rarity: int
    text: str
    # What {0} and {1} in the text are at level I and level II.
    first: tuple
    second: tuple

    def values(self, rank):
        return self.second if rank > 1 else self.first

    def words(self, rank=1):
        return self.text.format(*(f"{value:g}" for value in self.values(rank)))


def _buff(key, icon, name, rarity, text, first, second):
    pair = lambda value: value if isinstance(value, tuple) else (value,)
    return Buff(key, icon, name, rarity, text, pair(first), pair(second))


BUFFS = {buff.key: buff for buff in (
    _buff("pebble", "⚔", "Sharp Pebble", COMMON, "All damage +{0}%.", 10, 16),
    _buff("club", "⚔", "Borrowed Club", COMMON, "Main attacks deal {0}% more.", 18, 28),
    _buff("textbook", "✦", "Skill Issue", COMMON, "Skills deal {0}% more.", 22, 34),
    _buff("finale", "✹", "Grand Finale", COMMON, "Ultimates deal {0}% more.", 30, 45),
    _buff("breakfast", "♥", "Big Breakfast", COMMON, "Maximum health +{0}%.", 12, 20),
    _buff("moss", "◇", "Moss Coat", COMMON, "Start each fight with a shield of {0}% health.", 5, 8),
    _buff("lichen", "◇", "Thick Lichen", COMMON, "Take {0}% less damage.", 8, 13),
    _buff("socks", "→", "Dry Socks", COMMON, "Speed +{0}%.", 8, 13),
    _buff("glasses", "◎", "Cave Glasses", COMMON, "Critical chance +{0}%.", 8, 13),
    _buff("tooth", "◎", "Crystal Tooth", COMMON, "Critical hits deal {0}% more.", 20, 32),
    _buff("bandage", "✚", "Used Bandage", COMMON, "Restore {0}% health after each fight.", 5, 8),
    _buff("leech", "✚", "Friendly Leech", COMMON, "Main attacks restore {0}% health.", 1.5, 2.5),
    _buff("purse", "◈", "Bigger Pockets", COMMON, "Find {0}% more gold.", 20, 35),
    _buff("second", "✚", "Second Breakfast", COMMON, "Potions heal {0}% more.", 40, 65),
    _buff("early", "⚔", "Early Bird", COMMON, "Your first move of a fight deals {0}% more.", 40, 65),
    _buff("bully", "⚔", "Pick On Them", COMMON, "Deal {0}% more to foes below half health.", 15, 25),
    _buff("fresh", "⚔", "First Impressions", COMMON, "Deal {0}% more to foes above 80% health.", 15, 25),
    _buff("crowd", "⚑", "Crowd Pleaser", COMMON, "Deal {0}% more to groups.", 18, 30),
    _buff("duel", "⚔", "One On One", COMMON, "Deal {0}% more to a foe on its own.", 14, 22),
    _buff("cactus", "✶", "Cactus Vest", COMMON, "Whoever hits you takes {0}% of your attack.", 25, 40),
    _buff("knee", "◇", "Bent Knee", COMMON, "Guard blocks {0}% more.", 10, 16),
    _buff("umbrella", "◇", "Indoor Umbrella", COMMON, "The first hit of every fight is {0}% weaker.", 35, 55),
    _buff("stairs", "✚", "Comfortable Stairs", COMMON, "Resting on the stairs restores {0}% more health.", 15, 25),
    _buff("candle", "✹", "Birthday Candle", COMMON, "Deal {0}% more while your health is above 80%.", 16, 25),
    _buff("monday", "⚔", "Bad Morning", COMMON, "Deal {0}% more while your health is below half.", 22, 35),
    _buff("soup", "✚", "Soup to Go", COMMON, "Restore {0}% health in every new room.", 2, 3.5),
    _buff("stamp", "★", "Souvenir Stamp", COMMON, "All damage +{0}% for every floor you have climbed down.", 6, 10),
    _buff("snack", "✚", "Pocket Snack", COMMON, "Find a potion after every {0} fights.", 4, 3),
    _buff("echo", "↺", "Echo", RARE, "Every {0} main attacks, one hits twice.", 4, 3),
    _buff("matches", "✹", "Damp Matches", RARE, "Main attacks set foes on fire {0}% of the time.", 30, 45),
    _buff("mushroom", "✶", "Wrong Mushroom", RARE, "Skills poison foes for {0} turns.", 2, 3),
    _buff("kindling", "✹", "Kindling", RARE, "Deal {0}% more to burning or poisoned foes.", 20, 30),
    _buff("loud", "♪", "Loud Footsteps", RARE, "Foes act first, but you deal {0}% more.", 26, 38),
    _buff("change", "◈", "Loose Change", RARE, "Deal {0}% more for every won fight's worth of gold you carry, up to {1}%.", (4, 24), (6, 36)),
    _buff("grudge", "⚔", "Grudge", RARE, "Every hit you take adds {0}% damage for the fight, up to five times.", 6, 9),
    _buff("rhythm", "♪", "Rhythm", RARE, "Deal {0}% more when you change your move.", 16, 25),
    _buff("stubborn", "↺", "Stubborn", RARE, "Repeating a move adds {0}% damage, up to three times.", 10, 15),
    _buff("thrift", "✦", "Thrifty Magic", RARE, "Skills are ready one turn sooner {0}% of the time.", 50, 80),
    _buff("static", "✹", "Static Moss", RARE, "Start each fight with {0} ultimate charges.", 2, 3),
    _buff("breath", "▲", "Deep Breath", RARE, "Start each fight with {0}% of your class power.", 60, 100),
    _buff("slippery", "→", "Slippery", RARE, "Avoid {0}% of all hits.", 12, 19),
    _buff("cow", "✶", "Interrupting Cow", RARE, "Stopping a plan deals {0}% of your attack.", 60, 95),
    _buff("lastword", "✚", "Last Word", RARE, "Beating a foe restores {0}% health.", 4, 6),
    _buff("hands", "→", "Cold Hands", RARE, "Main attacks push a foe's turn back by {0}%.", 6, 10),
    _buff("card", "◈", "Loyalty Card", RARE, "Stores are {0}% cheaper.", 25, 40),
    _buff("shovel", "◈", "Very Good Shovel", RARE, "Dig up gold in every new room: {0}% of a won fight.", 30, 50),
    _buff("patience", "◇", "Patience", RARE, "After a Guard, your next move deals {0}% more.", 45, 70),
    _buff("library", "✦", "Library Fine", RARE, "Deal {0}% more for every buff you carry, up to {1}%.", (2.5, 30), (4, 45)),
    _buff("overtime", "→", "Overtime", RARE, "From your fifth move in a fight on, deal {0}% more.", 28, 42),
    _buff("map", "◎", "Finished Map", RARE, "You see every room of a floor on the map. Speed +{0}%.", 6, 11),
    _buff("invoice", "◈", "Invoice", RARE, "Elites and bosses pay {0}% more gold.", 60, 100),
    _buff("encore", "✹", "Encore", LEGENDARY, "Ultimates deal {0}% more, and {1} of their charges come back.", (40, 3), (60, 4)),
    _buff("feast", "♥", "Victory Feast", LEGENDARY, "Every fight you have won here adds {0}% maximum health, up to {1}%.", (4, 32), (6, 48)),
    _buff("sink", "★", "The Kitchen Sink", LEGENDARY, "All damage, speed and critical chance +{0}%.", 12, 19),
    _buff("lucky", "♥", "Somebody's Lucky Tooth", LEGENDARY, "Once per floor, survive a deadly hit with {0}% health.", 25, 50),
    _buff("twin", "↺", "Twin Shadow", LEGENDARY, "Your shadow repeats every move for {0}% of its damage.", 22, 34),
    _buff("giant", "♥", "Giant's Appetite", LEGENDARY, "Deal {0}% more for every 1% of health you are missing.", .7, 1.1),
    _buff("minute", "→", "Stolen Minute", LEGENDARY, "An ultimate brings your next turn {0}% closer.", 60, 100),
    _buff("heart", "♥", "Crystal Heart", LEGENDARY, "Maximum health +{0}%, and every move restores {1}%.", (15, .8), (24, 1.3)),
    _buff("crown", "◎", "Paper Crown", LEGENDARY, "Critical chance +{0}%. Critical hits restore {1}% health.", (10, 3), (16, 5)),
    _buff("domino", "⚑", "Falling Dominoes", LEGENDARY, "Every move also hits the other foes for {0}%, and lone foes take {1}% more.", (35, 16), (55, 25)),
    _buff("picture", "★", "A Picture of the Bench", LEGENDARY, "All damage +{0}%. Take {1}% less damage.", (20, 8), (32, 13)),
)}


@dataclass(frozen=True)
class Deal:
    """A tempting offer: something good, and what it costs for the whole trip."""
    key: str
    name: str
    gain: str
    price: str


DEALS = {deal.key: deal for deal in (
    Deal("glass", "Glass Heart", "All damage +60%.", "Maximum health −15%."),
    Deal("norest", "No Rest", "All damage +50%.", "Respites heal only half as much."),
    Deal("hungry", "Hungry Purse", "Find twice as much gold.", "Every hit you take loses 2% of it."),
    Deal("throat", "Dry Throat", "Start every fight with a full ultimate.", "Potions no longer work."),
    Deal("heavy", "Heavy Crown", "Take two buffs after every fight.", "All foes have 25% more health."),
    Deal("sharp", "Sharp Deal", "Critical chance +35%.", "All foes have 15% more health."),
    Deal("lead", "Lead Boots", "Take 30% less damage.", "Speed −15%."),
    Deal("print", "Small Print", "A legendary buff, right now.", "Fights pay no more gold."),
)}


class Boons:
    """The buffs and deals of a trip, as a fight sees them."""

    def __init__(self, ranks=None, deals=(), *, attack=0, gold=0, saved=False, depth=1, fights=0):
        self.ranks, self.deals = dict(ranks or {}), set(deals)
        # attack is the bonus from strange potions; gold is counted in won fights.
        self.attack, self.gold, self.saved = attack, gold, saved
        self.depth, self.fights = depth, fights
        self.lost_gold = 0
        self.begin()

    def begin(self):
        """Forget what only counts for one fight."""
        self.moves = self.swings = self.hurt = self.streak = 0
        self.shield = 0

    def of(self, key, place=0):
        rank = self.ranks.get(key, 0)
        return BUFFS[key].values(rank)[place] if rank else 0

    # ------------------------------------------------------- before a fight

    def dress(self, player):
        """Change the hero's core stats. They were just read fresh from the equipment."""
        more = self.of("breakfast") + self.of("heart") + min(self.of("feast", 1), self.of("feast") * self.fights)
        player.total_hp = max(1, round(player.total_hp * (1 + more / 100) * (.85 if "glass" in self.deals else 1)))
        player.crit_rate = getattr(player, "crit_rate", 0) + self.of("glasses") + self.of("crown") + self.of("sink") + 35 * ("sharp" in self.deals)
        player.crit_damage = getattr(player, "crit_damage", 0) + self.of("tooth")
        player.speed = round(getattr(player, "speed", 100) * (1 + (self.of("socks") + self.of("map") + self.of("sink")) / 100) * (.85 if "lead" in self.deals else 1), 1)

    def open(self, player, state, charge=5):
        """The first moment of a fight."""
        self.begin()
        self.shield = round(player.total_hp * self.of("moss") / 100)
        state.ultimate = max(state.ultimate, charge if "throat" in self.deals else self.of("static"))
        state.resolve = max(state.resolve, round(state.limit * self.of("breath") / 100))
        if self.of("loud"):
            player.av = -30

    # --------------------------------------------------------- while striking

    def power(self, player, state, enemy, move, crowded=False):
        """Percent more damage for a move."""
        left = enemy.hp / max(1, getattr(enemy, "max_hp", enemy.hp))
        extra = self.attack + self.of("pebble") + self.of("picture") + self.of("loud") + self.of({"attack": "club", "skill": "textbook", "ult": "finale"}[move])
        extra += self.of("sink") + self.of("stamp") * (self.depth - 1) + min(self.of("library", 1), self.of("library") * len(self.ranks))
        extra += self.of("encore") * (move == "ult") + self.of("overtime") * (self.moves >= 4) + self.of("patience") * (state.previous == "guard")
        health = player.hp / max(1, player.total_hp)
        extra += self.of("candle") * (health > .8) + self.of("monday") * (health < .5)
        extra += 60 * ("glass" in self.deals) + 50 * ("norest" in self.deals)
        if not self.moves:
            extra += self.of("early")
        extra += self.of("bully") * (left < .5) + self.of("fresh") * (left > .8)
        extra += self.of("crowd") if crowded else self.of("duel") + self.of("domino", 1)
        marks = state.marks_of(enemy)
        if marks.poison or marks.burns:
            extra += self.of("kindling")
        if self.of("change"):
            extra += min(self.of("change", 1), self.of("change") * self.gold)
        extra += self.of("grudge") * min(5, self.hurt)
        if state.previous == move:
            extra += self.of("stubborn") * min(3, self.streak)
        elif state.previous:
            extra += self.of("rhythm")
        return extra + self.of("giant") * 100 * max(0, 1 - health)

    def blows(self, move, damage):
        """Extra blows that follow a move."""
        extra = [damage * self.of("twin") / 100] if self.of("twin") else []
        if move == "attack" and self.of("echo") and self.swings % self.of("echo") == self.of("echo") - 1:
            extra.append(damage)
        return extra

    def struck(self, player, state, enemy, move, strike, roll=random.random):
        """What follows a move. state still knows the move before it."""
        self.streak = self.streak + 1 if state.previous == move else 1
        self.moves += 1
        heal = self.of("heart", 1) + self.of("crown", 1) * strike.critical
        if move == "attack":
            self.swings += 1
            heal += self.of("leech")
            strike.push += self.of("hands")
            if roll() * 100 < self.of("matches"):
                marks = state.marks_of(enemy)
                marks.burns, marks.burning = min(3, marks.burns + 1), 3
                strike.notes.append("It caught fire.")
        if move == "skill" and self.of("mushroom"):
            marks = state.marks_of(enemy)
            marks.poison = max(marks.poison, self.of("mushroom"))
            strike.notes.append("Poisoned.")
        strike.healing += player.total_hp * heal / 100

    def rested(self, state, move, roll=random.random):
        """After the move was paid for: a skill may be ready sooner."""
        if move == "skill" and roll() * 100 < self.of("thrift"):
            state.cooldown = max(0, state.cooldown - 1)
        if move == "ult":
            state.ultimate = max(state.ultimate, self.of("encore", 1))

    def haste(self, move):
        return self.of("minute") if move == "ult" else 0

    def stopped(self, player, state, enemy):
        """Damage for stopping a plan."""
        return round(state.reach(player, enemy) * self.of("cow") / 100)

    def felled(self, player, count=1):
        """Health for beating foes."""
        return round(player.total_hp * self.of("lastword") / 100) * count

    # --------------------------------------------------------- while enduring

    @property
    def taken(self):
        """What hits are multiplied with."""
        return (1 - self.of("lichen") / 100) * (1 - self.of("picture", 1) / 100) * (.7 if "lead" in self.deals else 1) * (1 if self.hurt else 1 - self.of("umbrella") / 100)

    def slips(self, roll=random.random):
        return roll() * 100 < self.of("slippery")

    def soak(self, damage):
        """The moss shield takes what it can. Returns how much."""
        soaked = min(self.shield, damage)
        self.shield -= soaked
        return soaked

    def hit(self):
        """A foe's hit got through."""
        self.hurt += 1
        if "hungry" in self.deals:
            self.lost_gold += 1

    def rescue(self):
        """Percent of health after a deadly hit, once per floor."""
        if self.saved or not self.of("lucky"):
            return 0
        self.saved = True
        return self.of("lucky")


def rarity(rng, luck=0.0, least=COMMON):
    """Draw a rarity. luck goes from 0 to 1 and makes good things less rare."""
    weights = (62 - 26 * luck, 31 + 16 * luck, 7 + 10 * luck)
    return max(least, rng.choices(range(3), weights)[0])


def choices(rng, owned, count=3, luck=0.0, least=COMMON):
    """Different buffs the hero does not have yet."""
    found = []
    while len(found) < count:
        wanted = rarity(rng, luck, least)
        for step in (0, 1, 2, -1, -2):
            pool = [key for key, buff in BUFFS.items() if buff.rarity == wanted + step and key not in owned and key not in found]
            if pool:
                found.append(rng.choice(pool))
                break
        else:
            break
    return found
