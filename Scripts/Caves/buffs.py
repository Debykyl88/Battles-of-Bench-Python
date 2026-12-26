"""Everything that makes a hero stronger or stranger for one trip.

``Boons`` is what a fight sees: DuelState and incoming_damage ask it for help.
It never touches the save, and outside the caves there is none.
"""
from dataclasses import dataclass
import random

from Scripts.Caves.fusions import FUSIONS, gone, other_part, ready

COMMON, RARE, LEGENDARY = range(3)
RARITIES = ("Common", "Rare", "Legendary", "Fusion")
TINTS = ((172, 206, 178), (134, 190, 250), (255, 208, 112), (255, 128, 168))
BEST = 3  # the highest level of a buff
LEVELS = ("", "", " II", " III")


@dataclass(frozen=True)
class Family:
    """Buffs that belong together, and what two, four and six of them give."""
    key: str
    icon: str
    name: str
    tint: tuple
    about: str
    gifts: tuple


FAMILIES = {family.key: family for family in (
    Family("embers", "✹", "Embers", (255, 158, 96), "Fire and poison", (
        "Fire and poison last one turn longer.", "Burning or poisoned foes hit 12% weaker.", "Burning foes take 25% more, and explode when they fall.")),
    Family("works", "✦", "Fireworks", (255, 134, 190), "Ultimates and class power", (
        "Start every fight with 1 ultimate charge.", "Ultimates need only 4 charges.", "The first ultimate of a fight strikes twice.")),
    Family("stone", "◇", "Stone", (178, 188, 208), "Shields and Guard", (
        "Start every fight with a shield of 6% health.", "A Guard also softens the hit after it by 25%.", "When your shield breaks, it hits back hard.")),
    Family("kitchen", "✚", "Kitchen", (150, 232, 150), "Healing and health", (
        "Restore 3% health after every fight.", "Healing above full health becomes a shield.", "Once per fight, get up again with 40% health.")),
    Family("pockets", "◈", "Pockets", (255, 214, 110), "Gold", (
        "Find 20% more gold.", "Stores have two more goods.", "Every hit throws coins: up to 35% more, the richer you are.")),
    Family("feet", "→", "Quick Feet", (134, 222, 240), "Speed and dodging", (
        "Speed +6%.", "A dodge gives you the next turn.", "Every fourth turn is followed by a free one.")),
    Family("eyes", "◎", "Sharp Eyes", (150, 180, 255), "Critical hits and skills", (
        "Critical chance +6%.", "Critical hits make the skill ready one turn sooner.", "Critical chance above 100% makes double criticals.")),
    Family("fists", "⚔", "Fists", (236, 180, 140), "Main attacks and repeats", (
        "Main attacks deal 12% more.", "Every third main attack hits all foes.", "Main attacks count as skills, too.")),
    Family("mood", "✶", "Bad Mood", (200, 150, 250), "Grudges and low health", (
        "Deal 10% more below half health.", "Every hit you take gives 1 ultimate charge.", "Below half health, nothing can stop you: 60% more damage.")),
)}
STEPS = (2, 4, 6)  # how many cards of a family its three gifts need


@dataclass(frozen=True)
class Buff:
    key: str
    icon: str
    name: str
    rarity: int
    text: str
    # What {0} and {1} in the text are at level I, II and III.
    levels: tuple
    # What level III adds, and the family. A buff without one counts for the strongest.
    more: str
    family: str
    # The only region where it is found, or nothing.
    region: str = ""

    def values(self, rank):
        return self.levels[max(1, min(BEST, rank)) - 1]

    def words(self, rank=1):
        return self.text.format(*(f"{value:g}" for value in self.values(rank))) + (f" {self.more}" if rank >= BEST else "")


def _buff(key, icon, name, rarity, text, first, second, third, more, family, region=""):
    return Buff(key, icon, name, rarity, text, tuple(value if isinstance(value, tuple) else (value,) for value in (first, second, third)), more, family, region)


BUFFS = {buff.key: buff for buff in (
    _buff("pebble", "⚔", "Sharp Pebble", COMMON, "All damage +{0}%.", 10, 16,
          22, "Another 10% to Elites and bosses.", "fists"),
    _buff("club", "⚔", "Borrowed Club", COMMON, "Main attacks deal {0}% more.", 18, 28,
          38, "They ignore a quarter of all defense.", "fists"),
    _buff("textbook", "✦", "Skill Issue", COMMON, "Skills deal {0}% more.", 22, 34,
          46, "Stopping a plan gives 1 ultimate charge.", "eyes"),
    _buff("finale", "✹", "Grand Finale", COMMON, "Ultimates deal {0}% more.", 30, 45,
          60, "They ignore half of all defense.", "works"),
    _buff("breakfast", "♥", "Big Breakfast", COMMON, "Maximum health +{0}%.", 12, 20,
          28, "Restore 3% before every fight.", "kitchen"),
    _buff("moss", "◇", "Moss Coat", COMMON, "Start each fight with a shield of {0}% health.", 5, 8,
          11, "Every Guard adds 2% to it.", "stone"),
    _buff("lichen", "◇", "Thick Lichen", COMMON, "Take {0}% less damage.", 8, 13,
          18, "No hit takes more than 40% of your health.", "stone"),
    _buff("socks", "→", "Dry Socks", COMMON, "Speed +{0}%.", 8, 13,
          18, "Every fifth turn is followed by another one.", "feet"),
    _buff("glasses", "◎", "Cave Glasses", COMMON, "Critical chance +{0}%.", 8, 13,
          18, "Critical hits deal 15% more.", "eyes"),
    _buff("tooth", "◎", "Crystal Tooth", COMMON, "Critical hits deal {0}% more.", 20, 32,
          45, "The first one of a fight counts double.", "eyes"),
    _buff("bandage", "✚", "Used Bandage", COMMON, "Restore {0}% health after each fight.", 5, 8,
          11, "It also cures poison.", "kitchen"),
    _buff("leech", "✚", "Friendly Leech", COMMON, "Main attacks restore {0}% health.", 1.5, 2.5,
          3.5, "Twice as much from foes below half health.", "kitchen"),
    _buff("purse", "◈", "Bigger Pockets", COMMON, "Find {0}% more gold.", 20, 35,
          50, "Hills of gold slide half as often.", "pockets"),
    _buff("second", "✚", "Second Breakfast", COMMON, "Potions heal {0}% more.", 40, 65,
          90, "They also give a shield of 10% health.", "kitchen"),
    _buff("early", "⚔", "Early Bird", COMMON, "Your first move of a fight deals {0}% more.", 40, 65,
          90, "So does your second one.", "feet"),
    _buff("bully", "⚔", "Pick On Them", COMMON, "Deal {0}% more to foes below half health.", 15, 25,
          35, "Foes left with less than 8% give up. Bosses do not.", "mood"),
    _buff("fresh", "⚔", "First Impressions", COMMON, "Deal {0}% more to foes above 80% health.", 15, 25,
          35, "Unhurt foes always take a critical hit.", "mood"),
    _buff("crowd", "⚑", "Crowd Pleaser", COMMON, "Deal {0}% more to groups.", 18, 30,
          42, "Groups deal 10% less to you.", "fists"),
    _buff("duel", "⚔", "One On One", COMMON, "Deal {0}% more to a foe on its own.", 14, 22,
          30, "It deals 10% less to you.", "fists"),
    _buff("cactus", "✶", "Cactus Vest", COMMON, "Whoever hits you takes {0}% of your attack.", 25, 40,
          55, "Twice as much while you guard.", "stone"),
    _buff("knee", "◇", "Bent Knee", COMMON, "Guard blocks {0}% more.", 10, 16,
          22, "A guarded heavy hit goes back to its owner.", "stone"),
    _buff("umbrella", "◇", "Indoor Umbrella", COMMON, "The first hit of every fight is {0}% weaker.", 35, 55,
          75, "So is the second one.", "stone"),
    _buff("stairs", "✚", "Comfortable Stairs", COMMON, "Resting on the stairs restores {0}% more health.", 15, 25,
          35, "There is a potion on every step. You take one.", "kitchen"),
    _buff("candle", "✹", "Birthday Candle", COMMON, "Deal {0}% more while your health is above 80%.", 16, 25,
          34, "Above 60% is enough.", "works"),
    _buff("monday", "⚔", "Bad Morning", COMMON, "Deal {0}% more while your health is below half.", 22, 35,
          48, "And half as much on better mornings.", "mood"),
    _buff("soup", "✚", "Soup to Go", COMMON, "Restore {0}% health in every new room.", 2, 3.5,
          5, "And the same after every fight.", "kitchen"),
    _buff("stamp", "★", "Souvenir Stamp", COMMON, "All damage +{0}% for every floor you have climbed down.", 6, 10,
          14, "Each one adds 3% maximum health, too.", ""),
    _buff("snack", "✚", "Pocket Snack", COMMON, "Find a potion after every {0} fights.", 4, 3,
          2, "Potions no longer end your turn.", "kitchen"),
    _buff("echo", "↺", "Echo", RARE, "Every {0} main attacks, one hits twice.", 4, 3,
          2, "The echo is 50% louder.", "fists"),
    _buff("matches", "✹", "Damp Matches", RARE, "Main attacks set foes on fire {0}% of the time.", 30, 45,
          60, "The fire jumps to a second foe.", "embers"),
    _buff("mushroom", "✶", "Wrong Mushroom", RARE, "Skills poison foes for {0} turns.", 2, 3,
          4, "The poison bites 50% harder.", "embers"),
    _buff("kindling", "✹", "Kindling", RARE, "Deal {0}% more to burning or poisoned foes.", 20, 30,
          40, "Twice as much if they are both.", "embers"),
    _buff("loud", "♪", "Loud Footsteps", RARE, "Foes act first, but you deal {0}% more.", 26, 38,
          50, "Startled foes hit half as hard until one hits you.", "feet"),
    _buff("change", "◈", "Loose Change", RARE, "Deal {0}% more for every won fight's worth of gold you carry, up to {1}%.", (4, 24), (6, 36),
          (8, 56), "With all of it, take 10% less damage.", "pockets"),
    _buff("grudge", "⚔", "Grudge", RARE, "Every hit you take adds {0}% damage for the fight, up to five times.", 6, 9,
          12, "Up to eight times, now.", "mood"),
    _buff("rhythm", "♪", "Rhythm", RARE, "Deal {0}% more when you change your move.", 16, 25,
          34, "It also builds 1 class power.", "fists"),
    _buff("stubborn", "↺", "Stubborn", RARE, "Repeating a move adds {0}% damage, up to three times.", 10, 15,
          20, "Up to five times, now.", "fists"),
    _buff("thrift", "✦", "Thrifty Magic", RARE, "Skills are ready one turn sooner {0}% of the time.", 50, 80,
          100, "Half of the time, they give 1 ultimate charge.", "eyes"),
    _buff("static", "✹", "Static Moss", RARE, "Start each fight with {0} ultimate charges.", 2, 3,
          4, "Against Elites and bosses, with all of them.", "works"),
    _buff("breath", "▲", "Deep Breath", RARE, "Start each fight with {0}% of your class power.", 60, 100,
          100, "Its first use in a fight is free.", "works"),
    _buff("slippery", "→", "Slippery", RARE, "Avoid {0}% of all hits.", 12, 19,
          26, "A dodge gives 1 ultimate charge.", "feet"),
    _buff("cow", "✶", "Interrupting Cow", RARE, "Stopping a plan deals {0}% of your attack.", 60, 95,
          130, "It also pushes the foe back by 30%.", "eyes"),
    _buff("lastword", "✚", "Last Word", RARE, "Beating a foe restores {0}% health.", 4, 6,
          8, "It also gives 1 ultimate charge.", "kitchen"),
    _buff("hands", "→", "Cold Hands", RARE, "Main attacks push a foe's turn back by {0}%.", 6, 10,
          14, "Skills push twice as far.", "feet"),
    _buff("card", "◈", "Loyalty Card", RARE, "Stores are {0}% cheaper.", 25, 40,
          50, "One potion in every store is free.", "pockets"),
    _buff("shovel", "◈", "Very Good Shovel", RARE, "Dig up gold in every new room: {0}% of a won fight.", 30, 50,
          70, "Every fourth hole has a potion in it.", "pockets"),
    _buff("patience", "◇", "Patience", RARE, "After a Guard, your next move deals {0}% more.", 45, 70,
          95, "So does the one after it.", "stone"),
    _buff("library", "✦", "Library Fine", RARE, "Deal {0}% more for every buff you carry, up to {1}%.", (2.5, 30), (4, 45),
          (5.5, 60), "Level III counts twice.", ""),
    _buff("overtime", "→", "Overtime", RARE, "From your fifth move in a fight on, deal {0}% more.", 28, 42,
          56, "From your third move, now.", "feet"),
    _buff("map", "◎", "Finished Map", RARE, "You see every room of a floor on the map. Speed +{0}%.", 6, 11,
          16, "You act before the foes.", "feet"),
    _buff("invoice", "◈", "Invoice", RARE, "Elites and bosses pay {0}% more gold.", 60, 100,
          140, "Bosses pay 1 more gem.", "pockets"),
    _buff("encore", "✹", "Encore", LEGENDARY, "Ultimates deal {0}% more, and {1} of their charges come back.", (40, 3), (60, 4),
          (80, 4), "The first one gives back all of them.", "works"),
    _buff("feast", "♥", "Victory Feast", LEGENDARY, "Every fight you have won here adds {0}% maximum health, up to {1}%.", (4, 32), (6, 48),
          (8, 64), "Half of it counts as damage, too.", "kitchen"),
    _buff("sink", "★", "The Kitchen Sink", LEGENDARY, "All damage, speed and critical chance +{0}%.", 12, 19,
          26, "Take 8% less damage.", ""),
    _buff("lucky", "♥", "Somebody's Lucky Tooth", LEGENDARY, "Once per floor, survive a deadly hit with {0}% health.", 25, 50,
          75, "Your next move deals double damage.", "mood"),
    _buff("twin", "↺", "Twin Shadow", LEGENDARY, "Your shadow repeats every move for {0}% of its damage.", 22, 34,
          46, "Every third time, there are two of them.", "fists"),
    _buff("giant", "♥", "Giant's Appetite", LEGENDARY, "Deal {0}% more for every 1% of health you are missing.", .7, 1.1,
          1.5, "Below half health, main attacks restore 3%.", "mood"),
    _buff("minute", "→", "Stolen Minute", LEGENDARY, "An ultimate brings your next turn {0}% closer.", 60, 100,
          100, "Skills bring it 20% closer.", "works"),
    _buff("heart", "♥", "Crystal Heart", LEGENDARY, "Maximum health +{0}%, and every move restores {1}%.", (15, .8), (24, 1.3),
          (33, 1.8), "Twice as much below a third of your health.", "kitchen"),
    _buff("crown", "◎", "Paper Crown", LEGENDARY, "Critical chance +{0}%. Critical hits restore {1}% health.", (10, 3), (16, 5),
          (22, 7), "They also build 1 class power.", "eyes"),
    _buff("domino", "⚑", "Falling Dominoes", LEGENDARY, "Every move also hits the other foes for {0}%, and lone foes take {1}% more.", (35, 16), (55, 25),
          (75, 34), "Everyone hit this way is pushed back by 10%.", "fists"),
    _buff("picture", "★", "A Picture of the Bench", LEGENDARY, "All damage +{0}%. Take {1}% less damage.", (20, 8), (32, 13),
          (44, 18), "Maximum health +10%.", ""),
    _buff("pepper", "▲", "Ghost Pepper", COMMON, "Fire and poison bite {0}% harder.", 40, 65,
          100, "Foes are on fire when a fight begins.", "embers"),
    _buff("toast", "✚", "Burnt Toast", COMMON, "Restore {0}% health whenever fire or poison bites a foe.", .8, 1.3,
          1.8, "Twice as much below half health.", "embers"),
    _buff("spores", "✶", "Spore Print", RARE, "Main attacks poison foes {0}% of the time.", 25, 40,
          55, "Fire and poison bite in the same turn.", "embers", "mushrooms"),
    _buff("sparkler", "✹", "Leftover Sparkler", COMMON, "Ultimates set every foe on fire, {0} times.", 1, 2,
          3, "They also push everyone back by 15%.", "works"),
    _buff("applause", "✦", "Applause", RARE, "After an ultimate, your next two moves deal {0}% more.", 30, 45,
          60, "The third one, too.", "works"),
    _buff("fuse", "▲", "Wet Fuse", RARE, "Ultimates deal {0}% more for every turn they lay ready, up to three.", 15, 25,
          35, "Up to five, now.", "works", "halls"),
    _buff("bubble", "○", "Bubble Wrap", RARE, "An ultimate gives you a shield of {0}% health.", 6, 10,
          14, "A Guard gives you half of that.", "stone", "halls"),
    _buff("anchor", "◇", "Small Anchor", COMMON, "Take {0}% less damage from heavy hits.", 15, 25,
          35, "Guarding one gives 1 ultimate charge.", "stone", "halls"),
    _buff("tip", "◈", "Tip Jar", COMMON, "Fights that you win above half health pay {0}% more.", 25, 40,
          60, "They also restore 4% health.", "pockets"),
    _buff("interest", "◈", "Compound Interest", RARE, "Your gold grows by {0}% in every new room, by one won fight at most.", 3, 5,
          7, "By two at most, now.", "pockets"),
    _buff("truffle", "◈", "Truffle Hunter", COMMON, "Every beaten foe drops {0}% of a won fight in gold.", 12, 20,
          30, "Elites and bosses drop three times as much.", "pockets", "mushrooms"),
    _buff("geode", "◆", "Geode", RARE, "Critical hits throw out {0}% of a won fight in gold, up to five times per fight.", 4, 7,
          10, "Up to ten times, now.", "pockets", "vaults"),
    _buff("scooter", "➟", "Troll Scooter", RARE, "After a Guard, your next turn comes {0}% sooner.", 20, 30,
          40, "After a skill, too.", "feet"),
    _buff("monocle", "◎", "Dusty Monocle", COMMON, "Skills have {0}% more critical chance.", 15, 25,
          35, "Critical skills give 1 ultimate charge.", "eyes"),
    _buff("prism", "◆", "Prism", RARE, "Critical hits also reach the other foes for {0}%.", 25, 40,
          55, "A lone foe takes a third of that itself.", "eyes", "vaults"),
    _buff("shard", "◎", "Pocket Mirror", COMMON, "Every move without a critical hit adds {0}% critical chance until one lands.", 6, 10,
          14, "Then half of it stays.", "eyes", "vaults"),
    _buff("mutter", "✶", "Muttering", COMMON, "Take {0}% less damage while your health is below half.", 12, 20,
          28, "Below a quarter, twice that.", "mood"),
    _buff("nap", "♥", "Power Nap", RARE, "Once per fight, restore {0}% health when you fall below half.", 12, 20,
          28, "Your next move deals 80% more.", "mood", "mushrooms"),
)}
# Everything that can be carried and shown as a card.
CARDS = {**BUFFS, **FUSIONS}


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


def spread(ranks):
    """What the hero really has: a fusion stands for both of its parts at the highest level."""
    owned = {key: rank for key, rank in ranks.items() if key in BUFFS}
    for key in ranks:
        if key in FUSIONS:
            owned.update(dict.fromkeys(FUSIONS[key].parts, BEST))
    return owned


def counts(ranks):
    """How many cards of every family there are. Level III counts twice, odd ones join the strongest."""
    found, odd = dict.fromkeys(FAMILIES, 0), 0
    for key, rank in spread(ranks).items():
        worth = 2 if rank >= BEST else 1
        if BUFFS[key].family:
            found[BUFFS[key].family] += worth
        else:
            odd += worth
    best = max(found, key=found.get)
    if found[best]:
        found[best] += odd
    return found


class Boons:
    """The buffs and deals of a trip, as a fight sees them."""

    def __init__(self, ranks=None, deals=(), *, attack=0, gold=0, saved=False, depth=1, fights=0, kind=""):
        self.ranks, self.deals = dict(ranks or {}), set(deals)
        self.owned, self.families = spread(self.ranks), counts(self.ranks)
        # attack is the bonus from strange potions; gold is counted in won fights.
        self.attack, self.gold, self.saved = attack, gold, saved
        # kind is the kind of room: Elites and bosses are treated differently now and then.
        self.depth, self.fights, self.kind = depth, fights, kind
        self.lost_gold = 0
        self.begin()

    def begin(self):
        """Forget what only counts for one fight."""
        self.moves = self.swings = self.hurt = self.streak = self.turns = 0
        self.crits = self.blasts = self.waited = self.missed = self.thrown = 0
        # Moves that are still stronger: after an ultimate, a Guard and a potion, and right after waking up.
        self.clap = self.calm = self.merry = 0
        self.fury = self.linger = self.napped = self.risen = self.bribed = self.used = False
        self.owed = 0
        self.shield = 0
        # Gold that was found during the fight, in won fights.
        self.found = 0.0

    def of(self, key, place=0):
        rank = self.owned.get(key, 0)
        return BUFFS[key].values(rank)[place] if rank else 0

    def best(self, key):
        """Whether a buff is at level III."""
        return self.owned.get(key, 0) >= BEST

    def fused(self, key):
        return key in self.ranks

    def gift(self, family, cards):
        """Whether a family is large enough for one of its gifts."""
        return self.families[family] >= cards

    @property
    def full(self):
        """Charges an ultimate needs."""
        return 4 if self.gift("works", 4) else 5

    @property
    def burns(self):
        """How many burns a foe can have."""
        return 6 if self.fused("wax") else 3

    def skilled(self, move):
        return move == "skill" or move == "attack" and self.gift("fists", 6)

    # ------------------------------------------------------- before a fight

    def dress(self, player):
        """Change the hero's core stats. They were just read fresh from the equipment."""
        more = self.of("breakfast") + self.of("heart") + min(self.of("feast", 1), self.of("feast") * self.fights)
        more += 3 * (self.depth - 1) * self.best("stamp") + 10 * self.best("picture") + 20 * self.fused("skin") + 25 * ("day:healthy" in self.deals) - 15 * ("day:thin" in self.deals)
        player.total_hp = max(1, round(player.total_hp * (1 + more / 100) * (.85 if "glass" in self.deals else 1)))
        player.crit_rate = getattr(player, "crit_rate", 0) + self.of("glasses") + self.of("crown") + self.of("sink") + 35 * ("sharp" in self.deals) + 20 * ("day:sharp" in self.deals) + 6 * self.gift("eyes", 2)
        player.crit_damage = getattr(player, "crit_damage", 0) + self.of("tooth") + 15 * self.best("glasses")
        quick = self.of("socks") + self.of("map") + self.of("sink") + 6 * self.gift("feet", 2) + 12 * ("day:quick" in self.deals)
        player.speed = round(getattr(player, "speed", 100) * (1 + quick / 100) * (.85 if "lead" in self.deals else 1), 1)

    def open(self, player, state, foes=()):
        """The first moment of a fight."""
        self.begin()
        self.shield = round(player.total_hp * (self.of("moss") + 6 * self.gift("stone", 2)) / 100)
        charge = state.full if self.deals & {"throat", "day:charged"} or self.best("static") and self.kind in ("elite", "boss") else self.of("static") + self.gift("works", 2)
        state.ultimate = max(state.ultimate, min(state.full, charge))
        state.resolve = max(state.resolve, round(state.limit * self.of("breath") / 100))
        if self.best("breakfast"):
            player.hp = min(player.total_hp, player.hp + round(player.total_hp * .03))
        if self.of("loud"):
            player.av = -30
        elif self.best("map"):
            player.av = 100
        if self.best("pepper"):
            for foe in foes:
                self.light(state.marks_of(foe))

    def light(self, marks, times=1):
        """Set a foe on fire."""
        marks.burns, marks.burning = min(self.burns, marks.burns + times), max(marks.burning, 3 + self.gift("embers", 2))

    def drug(self, marks, turns):
        marks.poison = max(marks.poison, turns + self.gift("embers", 2))

    # --------------------------------------------------------- while striking

    def pierce(self, move):
        """Percent of a foe's defense that a move ignores."""
        return 25 * self.best("club") if move == "attack" else 50 * self.best("finale") if move == "ult" else 0

    def power(self, player, state, enemy, move, crowded=False):
        """Percent more damage for a move. All of these are added up."""
        left = enemy.hp / max(1, getattr(enemy, "max_hp", enemy.hp))
        extra = self.attack + self.of("pebble") + self.of("picture") + self.of("loud")
        extra += self.of("club") * (move == "attack") + self.of("textbook") * self.skilled(move) + 10 * (self.best("pebble") and self.kind in ("elite", "boss"))
        extra += self.of("sink") + self.of("stamp") * (self.depth - 1)
        carried = sum(2 if rank >= BEST else 1 for rank in self.owned.values()) if self.best("library") else len(self.owned)
        extra += min(self.of("library", 1), self.of("library") * carried)
        if move == "ult":
            extra += self.of("finale") + self.of("encore") + self.of("fuse") * min(5 if self.best("fuse") else 3, self.waited)
        extra += self.of("overtime") * (self.moves >= (2 if self.best("overtime") else 4)) + self.of("patience") * bool(self.calm)
        extra += self.of("applause") * bool(self.clap)
        health = player.hp / max(1, player.total_hp)
        extra += self.of("candle") * (health > (.6 if self.best("candle") else .8))
        extra += self.of("monday") * (1 if health < .5 else .5 * self.best("monday"))
        extra += min(self.of("feast", 1), self.of("feast") * self.fights) / 2 * self.best("feast")
        extra += 60 * ("glass" in self.deals) + 50 * ("norest" in self.deals) + 30 * ("day:strong" in self.deals)
        if self.moves < 1 + self.best("early"):
            extra += self.of("early")
        extra += self.of("bully") * (left < .5) + self.of("fresh") * (left > .8)
        extra += self.of("crowd") if crowded else self.of("duel") + self.of("domino", 1)
        marks = state.marks_of(enemy)
        if marks.poison or marks.burns:
            extra += self.of("kindling") * (2 if marks.poison and marks.burns and self.best("kindling") else 1)
        if self.of("change"):
            extra += min(self.of("change", 1), self.of("change") * self.gold)
        extra += self.of("grudge") * min(8 if self.best("grudge") else 5, self.hurt)
        if state.previous == move:
            extra += self.of("stubborn") * min(5 if self.best("stubborn") else 3, self.streak)
        elif state.previous:
            extra += self.of("rhythm")
        return extra + self.of("giant") * 100 * max(0, 1 - health)

    def times(self, player, state, enemy, move):
        """What damage is multiplied with. Families and fusions do not share a sum, so they add up to a lot."""
        health, marks, factor = player.hp / max(1, player.total_hp), state.marks_of(enemy), 1.0
        if move == "attack":
            factor *= 1.12 if self.gift("fists", 2) else 1
            factor *= 1.6 if self.fused("torch") and marks.burns else 1
        if health < .5:
            factor *= 1.6 if self.gift("mood", 6) else 1.1 if self.gift("mood", 2) else 1
        if health <= .5 and self.fused("talk"):
            factor *= 2
        if marks.burns and self.gift("embers", 6):
            factor *= 1.25
        if self.gift("pockets", 6):
            factor *= 1 + min(.35, .035 * self.gold)
        if self.fused("passive") and state.previous == "guard":
            factor *= 2
        if self.fused("unpaid"):
            factor *= 1 + .06 * min(12, self.moves)
        if self.fused("print"):
            factor *= 1 + .05 * min(10, self.crits)
        if self.merry:
            factor *= 1.5
        if self.fury:
            factor *= 2 if self.best("lucky") else 1.8
        return factor

    def aim(self, state, enemy, move):
        """Percent more critical chance against a foe."""
        if self.best("fresh") and enemy.hp >= enemy.max_hp or self.fused("dentist") and enemy.hp < enemy.max_hp * .5:
            return 100
        return self.of("monocle") * self.skilled(move) + self.of("shard") * self.missed

    def sharp(self, enemy):
        """Percent more damage of a critical hit against a foe."""
        return 40 * (self.fused("dentist") and enemy.hp < enemy.max_hp * .5)

    def blows(self, move, damage):
        """Extra blows that follow a move."""
        shadow = damage * self.of("twin") / 100
        extra = [damage * .3] * 3 if self.fused("many") else [shadow] * (2 if self.best("twin") and self.moves % 3 == 2 else 1) if shadow else []
        if move == "attack" and self.of("echo") and self.swings % self.of("echo") == self.of("echo") - 1:
            extra.append(damage * (1.5 if self.best("echo") else 1))
        if move == "ult" and self.gift("works", 6) and not self.blasts:
            extra.append(damage)
        return extra

    def reach(self, move):
        """Percent of a move that the other foes take, too."""
        return 100 if move == "attack" and self.gift("fists", 4) and self.swings % 3 == 2 else self.of("domino")

    def finish(self, player, enemy, strike, others):
        """Damage that only exists because of how the blows landed."""
        if strike.critical and self.of("prism"):
            shine = strike.damage * self.of("prism") / 100
            taken = dict((id(foe), damage) for foe, damage in strike.splash)
            strike.splash = [(foe, taken.get(id(foe), 0) + max(1, round(shine))) for foe in others]
            if not others and self.best("prism"):
                strike.hits.append((max(1, round(shine / 3)), False))
        left = enemy.hp - strike.damage
        if self.best("bully") and self.kind != "boss" and 0 < left < enemy.max_hp * .08:
            strike.hits.append((left, False))
            strike.notes.append("It gave up.")

    def struck(self, player, state, enemy, move, strike, roll=random.random, others=()):
        """What follows a move. state still knows the move before it."""
        self.streak = self.streak + 1 if state.previous == move else 1
        self.moves += 1
        self.clap, self.calm, self.merry, self.fury = max(0, self.clap - 1), max(0, self.calm - 1), max(0, self.merry - 1), False
        health, marks = player.hp / max(1, player.total_hp), state.marks_of(enemy)
        heal = self.of("heart", 1) * (2 if self.best("heart") and health < 1 / 3 else 1) + self.of("crown", 1) * strike.critical
        if strike.critical:
            self.crits += 1
            self.missed = self.missed / 2 if self.best("shard") else 0
            if self.of("geode") and self.thrown < (10 if self.best("geode") else 5):
                self.thrown += 1
                self.found += self.of("geode") / 100
            self.found += .03 * (self.fused("print") and self.crits <= 10)
        else:
            self.missed += 1
        if move == "attack":
            self.swings += 1
            heal += self.of("leech") * (2 if self.best("leech") and enemy.hp < enemy.max_hp * .5 else 1) + 3 * (self.best("giant") and health < .5)
            strike.push += self.of("hands")
            if self.fused("wax") or self.fused("torch") or self.of("matches") and roll() * 100 < self.of("matches"):
                self.light(marks)
                strike.notes.append("It caught fire.")
                jump = others if self.fused("wax") else others[:1] if self.best("matches") else ()
                for foe in jump:
                    self.light(state.marks_of(foe))
            if self.of("spores") and roll() * 100 < self.of("spores"):
                self.drug(marks, 3)
                strike.notes.append("Poisoned.")
        elif move == "skill" and self.best("hands"):
            strike.push += 2 * self.of("hands")
        if self.skilled(move) and self.of("mushroom"):
            self.drug(marks, self.of("mushroom"))
            strike.notes.append("Poisoned.")
        if move == "ult":
            self.blasts += 1
            self.waited, self.clap = 0, (3 if self.best("applause") else 2) if self.of("applause") else 0
            if self.of("bubble"):
                self.cover(player, self.of("bubble"))
            if self.of("sparkler"):
                for foe in (enemy, *others):
                    self.light(state.marks_of(foe), self.of("sparkler"))
                    if self.best("sparkler"):
                        foe.av = getattr(foe, "av", 0) - 15
        elif state.ultimate >= state.full:
            self.waited += 1
        if self.best("domino"):
            for foe, _ in strike.splash:
                foe.av = getattr(foe, "av", 0) - 10
        strike.healing += player.total_hp * heal / 100

    def rested(self, state, move, roll=random.random, *, strike=None, empowered=False):
        """After the move was paid for: charges, class power and the skill may come back."""
        critical, charges, power = bool(strike and strike.critical), 0, 0
        if self.skilled(move) and self.of("thrift"):
            if move == "skill" and roll() * 100 < self.of("thrift"):
                state.cooldown = max(0, state.cooldown - 1)
            charges += self.best("thrift") and roll() < .5
        if critical:
            power += self.best("crown")
            charges += self.best("monocle") and self.skilled(move)
            if self.gift("eyes", 4) and move != "skill":
                state.cooldown = max(0, state.cooldown - 1)
        if self.best("rhythm") and self.streak == 1 and self.moves > 1:
            power += 1
        if empowered and self.best("breath") and not self.used:
            self.used, power = True, state.limit
        state.resolve = min(state.limit, state.resolve + power)
        if move == "ult":
            whole = self.fused("third") and self.blasts <= 2 or self.best("encore") and self.blasts <= 1
            # Later ones always miss a charge, or a family that needs fewer would never stop.
            back = state.full if whole else min(state.full - 1, self.of("encore", 1))
            state.ultimate = max(state.ultimate, min(state.full, back))
        state.ultimate = min(state.full, state.ultimate + charges)

    def haste(self, move):
        """How much closer the next turn comes, in percent. Every turn of the hero asks once."""
        self.turns += 1
        closer = 100 * bool(self.owed)
        self.owed = max(0, self.owed - 1)
        if move == "ult":
            closer += self.of("minute")
            if self.fused("theft"):
                closer, self.owed = 100, 1
        if self.best("minute") and self.skilled(move):
            closer += 20
        if move == "guard" or self.best("scooter") and self.skilled(move):
            closer += self.of("scooter")
        if self.best("socks") and self.turns % 5 == 0 or self.gift("feet", 6) and self.turns % 4 == 0:
            closer = 100
        return min(100, closer)

    def guarded(self, player, state):
        """The hero raised a guard instead of striking."""
        self.calm = 2 if self.best("patience") else 1
        self.waited += state.ultimate >= state.full
        self.hurt += self.fused("passive")
        if self.best("moss"):
            self.cover(player, 2)
        if self.best("bubble"):
            self.cover(player, self.of("bubble") / 2)

    def stopped(self, player, state, enemy):
        """Damage for stopping a plan."""
        if self.best("textbook"):
            state.ultimate = min(state.full, state.ultimate + 1)
        if self.best("cow"):
            enemy.av = getattr(enemy, "av", 0) - 30
        return round(state.reach(player, enemy) * self.of("cow") / 100)

    def felled(self, player, count=1, state=None):
        """Health for beating foes."""
        if self.best("lastword") and state is not None:
            state.ultimate = min(state.full, state.ultimate + count)
        self.found += count * self.of("truffle") / 100 * (3 if self.best("truffle") and self.kind in ("elite", "boss") else 1)
        return round(player.total_hp * self.of("lastword") / 100) * count

    def burst(self, player, state, fallen, standing):
        """What foes that die burning do to the others. Returns (foe, damage) pairs."""
        if not self.gift("embers", 6):
            return []
        fires = sum(1 for foe in fallen if state.marks_of(foe).burns)
        return [(foe, max(1, round(state.reach(player, foe) * .8 * fires))) for foe in standing] if fires else []

    def fed(self, player, kind, damage):
        """Health that comes from a foe being bitten by fire or poison."""
        if not damage or kind not in ("poison", "burn"):
            return 0
        health = player.total_hp * self.of("toast") / 100 * (2 if self.best("toast") and player.hp < player.total_hp * .5 else 1)
        return round(health + (damage if self.fused("questionable") and kind == "poison" else 0))

    def bite(self, kind):
        """What the damage of fire and poison is multiplied with."""
        return (1 + self.of("pepper") / 100) * (1.5 if kind == "poison" and self.best("mushroom") else 1)

    def drank(self, player):
        """A potion was drunk in the fight."""
        self.merry = 3 * self.fused("happy")
        if self.best("second"):
            self.cover(player, 10)

    def cover(self, player, percent):
        self.shield += round(player.total_hp * percent / 100)

    def overflow(self, player, amount):
        """Healing that found no room becomes a shield. Returns how much."""
        if not self.gift("kitchen", 4) or amount <= 0:
            return 0
        kept = max(0, min(round(amount), round(player.total_hp * .25) - self.shield))
        self.shield += kept
        return kept

    # --------------------------------------------------------- while enduring

    def taken(self, player, enemy):
        """What the hits of a foe are multiplied with."""
        from Scripts.Classes.fight import fight_of
        state, health = getattr(player, "duel_state", None), player.hp / max(1, player.total_hp)
        less = [self.of("lichen"), self.of("picture", 1), 30 * ("lead" in self.deals), 8 * self.best("sink")]
        if self.hurt < 1 + self.best("umbrella"):
            less.append(self.of("umbrella"))
        if self.best("loud") and not self.hurt:
            less.append(50)
        if getattr(enemy, "intent", "") == "heavy":
            less.append(self.of("anchor"))
        if health < .5:
            less.append(self.of("mutter") * (2 if self.best("mutter") and health < .25 else 1))
        if self.best("crowd") or self.best("duel"):
            less.append(10 * self.best("crowd" if fight_of(enemy).crowded else "duel"))
        if self.best("change") and self.of("change") * self.gold >= self.of("change", 1):
            less.append(10)
        if health <= .5 and self.fused("talk"):
            less.append(50)
        if self.gift("embers", 4) and state is not None:
            marks = state.marks_of(enemy)
            less.append(12 * bool(marks.burns or marks.poison))
        left = 1.0
        for percent in less:
            left *= 1 - percent / 100
        return left

    def slips(self, roll=random.random):
        return bool(self.of("slippery")) and roll() * 100 < self.of("slippery")

    def dodged(self, player, state, enemy):
        """A hit was avoided altogether."""
        if self.best("slippery"):
            state.ultimate = min(state.full, state.ultimate + 1)
        if self.gift("feet", 4):
            player.av = max(100, getattr(player, "av", 0))
        if self.fused("peel") and enemy is not None:
            enemy.tripped = True

    def braced(self, damage, guarding):
        """The hit after a guarded one is softer, too. Returns what it loses."""
        soft = round(damage * .25) if self.linger and not guarding else 0
        self.linger = guarding and self.gift("stone", 4)
        return soft

    def soak(self, damage, player=None):
        """The shield takes what it can. Returns (what it took, whether it broke)."""
        soaked = min(self.shield, damage)
        self.shield -= soaked
        return soaked, bool(soaked and not self.shield)

    def ceiling(self, player):
        """The most health one hit can take."""
        return player.total_hp * (.25 if self.fused("skin") else .4 if self.best("lichen") else 9)

    def hit(self, state=None):
        """A foe's hit got through."""
        self.hurt += 1
        if state is not None and self.gift("mood", 4):
            state.ultimate = min(state.full, state.ultimate + 1)
        if "hungry" in self.deals:
            self.lost_gold += 1

    def nap(self, player, damage):
        """Health for falling below half, once per fight."""
        if self.napped or not self.of("nap") or not 0 < player.hp - damage < player.total_hp * .5:
            return 0
        self.napped = True
        self.fury = self.fury or self.best("nap")
        return round(player.total_hp * self.of("nap") / 100)

    def rescue(self):
        """Percent of health after a deadly hit: once per floor from the tooth, once per fight from the kitchen."""
        if self.of("lucky") and not self.saved:
            self.saved, self.fury = True, self.best("lucky")
            return self.of("lucky")
        if self.gift("kitchen", 6) and not self.risen:
            self.risen = True
            return 40
        return 0

    @property
    def unstoppable(self):
        """Whether the hero could shrug off a push, once health is low."""
        return self.gift("mood", 6)


# -------------------------------------------------------------------- offers

def rarity(rng, luck=0.0, least=COMMON):
    """Draw a rarity. luck goes from 0 to 1 and makes good things less rare."""
    weights = (62 - 26 * luck, 31 + 16 * luck, 7 + 10 * luck)
    return max(least, rng.choices(range(3), weights)[0])


def _pool(owned, region=""):
    """Every buff that can still be found or improved."""
    lost = gone(owned)
    return [key for key, buff in BUFFS.items() if key not in lost and owned.get(key, 0) < BEST and (key in owned or buff.region in ("", region))]


def choices(rng, owned, count=3, luck=0.0, least=COMMON, *, region="", fresh=False, without=()):
    """Different buffs that the hero can use. fresh leaves out everything that is owned."""
    ranks = owned if isinstance(owned, dict) else dict.fromkeys(owned, BEST)
    usable = [key for key in _pool(ranks, region) if key not in without and not (fresh and key in ranks)]
    found = []
    while len(found) < count:
        wanted = rarity(rng, luck, least)
        for step in (0, 1, 2, -1, -2):
            pool = [key for key in usable if BUFFS[key].rarity == wanted + step and key not in found]
            if pool:
                found.append(rng.choice(pool))
                break
        else:
            break
    return found


def strongest(ranks):
    """The largest family, or an empty string."""
    found = counts(ranks)
    best = max(found, key=found.get)
    return best if found[best] else ""


def fits(key, ranks):
    """Why a card suits what the hero carries: 'fusion', 'level', 'half', 'family' or nothing."""
    if key in FUSIONS:
        return "fusion"
    if key in ranks:
        return "level"
    if ranks.get(other_part(key)):
        return "half"
    return "family" if BUFFS[key].family and BUFFS[key].family == strongest(ranks) else ""


def offer(rng, ranks, count=3, luck=0.0, least=COMMON, *, region=""):
    """The cards of an offer: a finished fusion, something that fits, and surprises."""
    cards = ready(ranks)[:2]
    suited = {}
    for key in _pool(ranks, region) if ranks else ():
        reason = fits(key, ranks)
        if reason:
            suited.setdefault(reason, []).append(key)
    if suited:
        reasons = sorted(suited)
        cards.append(rng.choice(suited[rng.choices(reasons, [{"level": 55, "half": 25, "family": 20}[reason] for reason in reasons])[0]]))
    cards += choices(rng, ranks, max(0, count - len(cards)), luck, least, region=region, without=cards)
    cards = cards[:count]
    rng.shuffle(cards)
    return cards
