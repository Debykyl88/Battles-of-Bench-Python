"""One trip into the Troll Caves: where the hero is, what they carry, how it ends.

A trip is saved after every step as JSON in ``Player/cave.txt``, so it can be
paused. Every dice roll follows from the seed, the room and what is rolled for,
so opening the game again never changes a result.
"""
import json
import random

from Scripts.Caves import buffs, gems, layout, occurrences
from Scripts.Caves.buffs import BUFFS, COMMON, DEALS, LEGENDARY, RARE
from Scripts.journeys import Journey

LENGTHS = {1: "Short", 2: "Normal", 3: "Long"}
GEMS = {1: 1, 2: 3, 3: 6}
DEEPER_GEMS = 3
PAY = {1: 1.0, 2: 1.2, 3: 1.4}
# Gold and XP down here, compared to the same fights outside. Prices follow the gold.
SHARE = 1 / 3
FIGHTS = ("combat", "elite", "boss")
BOSSES = ("Mossy", "Goblin King", "Orc Warchief", "Dragon", "Dark Knight", "Necromancer", "Ancient Dragon")
# How much stronger foes get: at the first floor, and with every floor below it.
HEALTH, ATTACK = 1.06, 1.12
DEEPER = .09
# Every floor also makes them quicker and harder to hurt.
QUICKER, HARDER = .03, 2
DRILLED = .76
# How often an ordinary fight has a twist: from the second floor on, and with every floor below it.
ODD, ODDER = .12, .1
# Heroes of a high level outgrow ordinary foes. The caves keep up with them.
KEEP_UP = 1.9
STAIRS = 30  # percent of health a break on the stairs restores
TWISTS = {"Huge": "30% more health.", "Angry": "Hits 15% harder.", "Swift": "Acts 20% faster.", "Stony": "10% more defense."}
TRICKS = ("sign", "chest", "price")
TRICK_FROM = 60
# What a Reward room can be. Each has its own rules.
PRIZES = ("chests", "hoard", "armoury", "statues")
# The hoard: gold per handful, how likely it slides at the first one, and how much likelier with each.
HANDFUL, SLIDE, STEEPER, HANDFULS = .55, .06, .11, 7
STATUES = {"strong": "All damage +8%.", "whole": "Restore 45% health.", "bright": "Raise a random buff to level II.", "thirsty": "Two potions.", "odd": "Two common buffs."}
CHESTS = {"gold": "It jingles.", "gear": "It rattles.", "potion": "It gurgles.", "buff": "It hums."}
POISON = 5  # percent of health per new room
STORE = {COMMON: 1.3, RARE: 2.2, LEGENDARY: 3.8}
# Trips from version 1 keep the rooms they had.
VERSION, EDITION = 2, 2


def _path():
    from Scripts.functions import PROJECT_ROOT
    return PROJECT_ROOT / "Player" / "cave.txt"


def win_gold(level):
    """What one ordinary won fight pays. Prices and finds are counted in it."""
    return 35 + 12 * level


class Trip(Journey):
    # What the file holds. Everything else follows from it.
    FIELDS = {
        "seed": int, "length": int, "depth": int, "level": int, "health": float, "gold": int, "gems": int, "potions": int, "brought": int,
        "mind": int, "attack": int, "poison": int, "fights": int, "snack": int, "rerolls": int, "upset": int, "story": bool, "energy": bool,
        "instant": bool, "saved": bool, "tricked": bool, "over": bool, "here": list, "visited": list, "done": list, "gear": list, "seen": list,
        "deals": list, "beaten": list, "ranks": dict, "pending": dict, "lie": list, "wares": dict,
        "edition": int, "taken": int,
    }

    def __init__(self, **state):
        for name, kind in self.FIELDS.items():
            setattr(self, name, state.get(name, kind()))
        self._floor = None
        # Set while a fight runs: what the fight sees of the buffs.
        self.boons = None
        self.active = True

    # ------------------------------------------------------- start and save

    @classmethod
    def start(cls, player, length, seed=None):
        owned = gems.owned(player)
        potions = 1 + ("potion" in owned)
        feats = getattr(player, "feats", None) or {}
        trip = cls(seed=random.randrange(1 << 40) if seed is None else seed, length=length, depth=1, level=int(player.level), health=1.0,
                   potions=potions, brought=potions, edition=EDITION, rerolls=int("reroll" in owned), story=not feats.get("boss:Mossy"))
        trip.here = list(trip.floor.start)
        trip.visited = [trip.here]
        trip.done = [trip.here]
        if "buff" in owned:
            trip.offer(player, "start")
        return trip

    def to_text(self):
        return json.dumps({"version": VERSION, **{name: getattr(self, name) for name in self.FIELDS}}, separators=(",", ":"))

    @classmethod
    def from_text(cls, text):
        """Read a saved trip. Raises ValueError when anything in it makes no sense."""
        try:
            state = json.loads(text)
            version = state.pop("version", None) if isinstance(state, dict) else None
            if version == 1:
                state = {**state, "edition": 1, "taken": 0}
            if version not in (1, VERSION) or set(state) != set(cls.FIELDS):
                raise ValueError("not a trip")
            for name, kind in cls.FIELDS.items():
                value = state[name]
                if kind is float and type(value) is int:
                    value = state[name] = float(value)
                if type(value) is not kind or kind is int and value < 0:
                    raise ValueError(name)
            trip = cls(**state)
            trip._check()
            return trip
        except (KeyError, TypeError, IndexError, AttributeError, OverflowError) as error:
            raise ValueError("not a trip") from error

    def _check(self):
        cells = set(self.floor.rooms) if 1 <= self.depth <= 10_000 else set()
        places = [self.here, *self.visited, *self.done, *([self.lie[:2]] if self.lie else [])]
        fine = (
            self.length in LENGTHS and 1 <= self.edition <= EDITION and 0 < self.health <= 1 and self.mind <= 100 and all(tuple(place) in cells for place in places)
            and self.here in self.visited and set(self.ranks) <= set(BUFFS) and all(rank in (1, 2) for rank in self.ranks.values())
            and set(self.deals) <= set(DEALS) and set(self.seen) <= set(occurrences.EVENTS) and set(self.beaten) <= set(BOSSES)
            and (not self.lie or self.lie[2] in layout.KINDS)
            and all(category in ("Weapons", "Bodywear", "Helmets") and all(isinstance(part, str) and ";;" not in part and "\n" not in part for part in parts)
                    and len(parts) == (13 if category == "Weapons" else 9) for category, parts in self.gear)
            and all(set(offer) == {"cards", "take"} and set(offer["cards"]) <= set(BUFFS) and 0 < offer["take"] <= 2 for offer in ([self.pending] if self.pending else []))
        )
        if not fine:
            raise ValueError("not a trip")
        for ware in self.wares.get("goods", ()):
            if ware["kind"] not in ("buff", "potion", "soup", "gear") or type(ware["price"]) is not int or type(ware["sold"]) is not bool:
                raise ValueError("wares")

    def save(self):
        from Scripts.functions import write_file
        write_file(_path(), self.to_text())

    # ------------------------------------------------------------- the floor

    @property
    def floor(self):
        if self._floor is None or self._floor[0] != self.depth:
            self._floor = self.depth, layout.build(self.seed, self.depth, self.boss_floor, self.edition)
        return self._floor[1]

    @property
    def boss_floor(self):
        return self.depth == self.length or self.depth > self.length and (self.depth - self.length) % 3 == 0

    @property
    def cell(self):
        return tuple(self.here)

    @property
    def room(self):
        return self.floor.rooms[self.cell]

    def was_in(self, cell):
        return list(cell) in self.visited

    def is_done(self, cell=None):
        return list(cell or self.cell) in self.done

    @property
    def locked(self):
        """Whether foes still keep the doors shut."""
        return self.room.kind in FIGHTS and not self.is_done()

    @property
    def at_way_down(self):
        return self.cell == self.floor.way_down and self.is_done()

    def sign(self, cell):
        """What the sign on a door says. It is almost always true."""
        if self.lie and tuple(self.lie[:2]) == tuple(cell) and not self.was_in(cell):
            return self.lie[2]
        return self.floor.rooms[tuple(cell)].kind

    def known(self):
        """Rooms on the small map: seen ones, and what the signs of their doors say."""
        if "map" in self.ranks:
            return {cell: room.kind for cell, room in self.floor.rooms.items()}
        cells = {tuple(cell): self.sign(cell) for cell in self.visited}
        for cell in list(cells):
            for neighbor in self.floor.rooms[cell].doors.values():
                cells.setdefault(neighbor, self.sign(neighbor))
        return cells

    def rng(self, *words):
        return random.Random("|".join(map(str, (self.seed, self.depth, *self.here, *words))))

    # ------------------------------------------------------------ Sentience

    def stir(self, amount):
        """Change how awake the cave is. Nothing on the screen ever tells."""
        self.mind = max(0, min(100, self.mind + amount))

    @property
    def luck(self):
        return self.mind / 100

    def _trick(self, kind):
        """Whether the cave cheats here, which happens at most once per trip."""
        rng = random.Random(f"{self.seed}|trick")
        if self.tricked or self.mind <= TRICK_FROM or rng.random() >= .2 or rng.choice(TRICKS) != kind:
            return False
        self.tricked = True
        return True

    # --------------------------------------------------------------- walking

    def go(self, way):
        """Walk through a door. Returns what happened in a new room, as short notes."""
        if self.locked:
            raise ValueError("The doors are shut.")
        self.here = list(self.room.doors[way])
        return self._arrive()

    def _arrive(self):
        if self.was_in(self.cell):
            return []
        self.visited.append(list(self.cell))
        notes = []
        self.stir({"elite": 5, "corrupted": 7}.get(self.room.kind, 2))
        rank = self.ranks.get("shovel")
        if rank:
            notes.append(self._earn(BUFFS["shovel"].values(rank)[0] / 100))
        if "soup" in self.ranks:
            gained = self.heal(BUFFS["soup"].values(self.ranks["soup"])[0])
            notes += [f"Soup: +{gained}% health"] if gained else []
        if self.poison:
            self.poison -= 1
            self.hurt(POISON)
            notes.append(f"Poison: −{POISON}% health")
        self._lie()
        return notes

    def _lie(self):
        plain = {"combat": "event", "event": "combat", "reward": "combat", "well": "event"}
        doors = [cell for cell in self.room.doors.values() if not self.was_in(cell) and self.floor.rooms[cell].kind in plain]
        if doors and self._trick("sign"):
            cell = self.rng("lie").choice(doors)
            self.lie = [*cell, plain[self.floor.rooms[cell].kind]]

    def finish_room(self):
        if not self.is_done():
            self.done.append(list(self.cell))

    def descend(self):
        """Climb down to the next floor, with a short break. Returns the percent healed."""
        if not self.at_way_down:
            raise ValueError("This is not the way down.")
        self.depth += 1
        self.here = list(self.floor.start)
        self.visited, self.done, self.lie, self.wares, self.saved = [self.here], [self.here], [], {}, False
        self.taken = 0
        self.stir(4 if self.depth <= self.length else 6)
        return self.heal(STAIRS + (BUFFS["stairs"].values(self.ranks["stairs"])[0] if "stairs" in self.ranks else 0))

    # ---------------------------------------------------------- health, gold

    def heal(self, percent):
        """Restore health. Returns the percent that was really gained."""
        before = self.health
        self.health = min(1.0, self.health + percent / 100)
        return round((self.health - before) * 100)

    def hurt(self, percent, floor=.01):
        """Lose health outside of a fight. That never kills."""
        self.health = max(min(self.health, floor), self.health - percent / 100)

    def _earn(self, wins):
        gold = self.worth(wins)
        self.gold += gold
        return f"+{gold:,} gold"

    def worth(self, wins):
        """Gold for a find, with everything that makes the cave generous."""
        more = 1 + .5 * self.luck
        more *= 1 + (BUFFS["purse"].values(self.ranks["purse"])[0] / 100 if "purse" in self.ranks else 0)
        return round(win_gold(self.level) * SHARE * wins * more * PAY[self.length] * (2 if "hungry" in self.deals else 1))

    def price(self, wins):
        return max(1, round(win_gold(self.level) * SHARE * wins))

    # ----------------------------------------------------------------- buffs

    def give(self, key):
        """Add a buff. A second one of the same kind raises it to level II."""
        self.ranks[key] = min(2, self.ranks.get(key, 0) + 1)

    def offer(self, player, reason, least=COMMON, take=1, extra=0):
        """Lay out buff cards. They wait in the file until some are taken."""
        count = 3 + ("choice" in gems.owned(player)) + extra
        cards = buffs.choices(self.rng("cards", reason, len(self.ranks), self.rerolls), self.ranks, count, self.luck, least)
        self.pending = {"cards": cards, "take": min(take, len(cards))} if cards else {}

    def take(self, key):
        """Take one of the cards that lie there."""
        if key not in self.pending.get("cards", ()):
            raise ValueError("No such card.")
        self.give(key)
        self.pending["cards"].remove(key)
        self.pending["take"] -= 1
        if self.pending["take"] <= 0 or not self.pending["cards"]:
            self.pending = {}

    def pass_cards(self):
        self.pending = {}

    def reroll(self, player):
        """Turn over new cards, once per trip."""
        if not self.rerolls or not self.pending:
            return False
        self.rerolls -= 1
        least = min(BUFFS[key].rarity for key in self.pending["cards"])
        self.offer(player, "again", least, self.pending["take"])
        return True

    def upgradable(self):
        return [key for key, rank in self.ranks.items() if rank == 1]

    def upgrade(self, key):
        if self.ranks.get(key) != 1:
            raise ValueError("Nothing to improve.")
        self.ranks[key] = 2

    def melt(self, first, second):
        """Melt two buffs into one of the next rarity. Returns the new one."""
        if first == second or not {first, second} <= set(self.ranks):
            raise ValueError("Two different buffs are needed.")
        least = min(LEGENDARY, max(BUFFS[first].rarity, BUFFS[second].rarity) + 1)
        both = self.ranks.pop(first) + self.ranks.pop(second)
        made = next(iter(buffs.choices(self.rng("melt", first, second), {*self.ranks, first, second}, 1, 1, least)))
        self.ranks[made] = 2 if both == 4 else 1
        return made

    def accept(self, key):
        """Agree to a deal of a Corrupted room."""
        self.deals.append(key)
        self.stir(15)
        if key == "print":
            self.give(buffs.choices(self.rng("deal"), self.ranks, 1, 1, LEGENDARY)[0])
        self.finish_room()

    def deal_offers(self):
        """Up to two deals. One of them may be taken."""
        left = [key for key in DEALS if key not in self.deals]
        return [] if self.is_done() else self.rng("deals").sample(left, min(2, len(left)))

    # ---------------------------------------------------------------- fights

    def sight(self):
        """The buffs as the next fight sees them."""
        self.boons = buffs.Boons(self.ranks, self.deals, attack=self.attack, gold=self.gold / self.price(1), saved=self.saved, depth=self.depth, fights=self.fights)
        return self.boons

    def boss(self):
        """Who waits at the bottom of this floor. The first one is always Mossy."""
        if self.story and not self.beaten:
            return "Mossy"
        rng = random.Random(f"{self.seed}|boss|{self.depth}")
        return rng.choice([name for name in BOSSES if name not in self.beaten[-3:]])

    def foes(self, factory, difficulty=1):
        """Whoever waits in this room. Returns the leader, whose fight holds everyone."""
        from Scripts import encounters as rules
        from Scripts.Classes.fight import fight_of

        rng, kind = self.rng("foes"), self.room.kind
        deep = self.depth - 1
        if kind == "boss":
            leader = rules._foe(rules.boss_row(self.boss()), self.level, factory, difficulty)
            health, attack, pay = rules.BOSS_STRENGTH[leader.name] + (3,)
        else:
            index = rng.choices(range(7), (30, 26, 22, 0, 8 + 4 * deep, 8 + 4 * deep, 0))[0]
            gang = kind == "combat" and rng.random() < .3 + .25 * self.luck
            condition = rng.choice(tuple(rules.CONDITIONS)) if rng.random() < .3 else "Clear skies"
            leader = (rules.scaled_gang if gang else rules.scaled_enemy)(index, self.level, factory, difficulty, 0, condition)
            health, attack, pay = (1.15, 1.08, 1.8) if kind == "elite" else (.8, .92, 1)
        awake = 1 + .4 * self.luck
        grown = 1 + KEEP_UP * (self.level / 100) ** 3
        health *= HEALTH * (1 + DEEPER * deep) * awake * (1.25 if "heavy" in self.deals else 1) * (1.15 if "sharp" in self.deals else 1)
        attack *= ATTACK * (1 + DEEPER * .7 * deep) * awake * grown
        odd = kind == "combat" and deep and self.edition > 1 and rng.random() < ODD + ODDER * deep
        if fight_of(leader).together:
            # They strike in a row, and nobody rests between two rooms.
            attack *= DRILLED
        twist = rng.choice(tuple(TWISTS)) if kind == "elite" or odd else ""
        if kind != "combat" and "invoice" in self.ranks:
            pay *= 1 + BUFFS["invoice"].values(self.ranks["invoice"])[0] / 100
        for foe in fight_of(leader).foes:
            foe.max_hp = foe.hp = max(1, round(foe.hp * health * (1.3 if twist == "Huge" else 1)))
            foe.attack = round(foe.attack * attack * (1.15 if twist == "Angry" else 1), 2)
            foe.speed = round(foe.speed * min(1.35, 1 + QUICKER * deep) * (1.2 if twist == "Swift" else 1), 1)
            foe.defense = min(60, foe.defense + round(HARDER * deep) + (10 if twist == "Stony" else 0))
            foe.gold_reward = 0 if "print" in self.deals else round(foe.gold_reward * pay * (self.worth(1) / win_gold(self.level)))
            foe.xp_reward = max(1, round(foe.xp_reward * SHARE * (1 if kind == "combat" else 1.6)))
        if twist:
            leader.title = f"{twist} {leader.name}"
        return leader

    # ------------------------------------------------- what a battle asks

    word = "Floor"

    @property
    def stage(self):
        return self.depth - 1

    def announced(self):
        return f"Floor {self.depth}"

    def warning(self):
        return f"You lose half of your {self.gold:,} gold and one random find.", super().warning()[1]

    # The caves have their own potions. The ones from home stay at home.
    def potions_for(self, player):
        return self.usable_potions

    def use_potion(self, player):
        self.potions -= 1

    def begin(self, player, fight):
        from Scripts.Classes.duel import CHARGE

        player.boons.dress(player)
        player.hp = max(1, round(player.total_hp * self.health))
        player.boons.open(player, player.duel_state, CHARGE)
        if self.energy:
            player.duel_state.ultimate = CHARGE

    def fall(self):
        # Half of the gold and one find stay below. Everything else comes home.
        gone, find = self.lose()
        return gone, int(find is not None)

    def carried_home(self, player):
        self.bank(player, home=False)
        return True

    def tally(self):
        self.count_losses()

    def settled(self, player, share):
        self.won(player, share)
        self.save()

    def onward(self):
        from Scripts.Screens.cave_rooms import cave_room
        return cave_room

    @property
    def usable_potions(self):
        return 0 if "throat" in self.deals else self.potions

    @property
    def potion_power(self):
        """What a potion heals here, compared to one at home."""
        return 1 + (BUFFS["second"].values(self.ranks["second"])[0] / 100 if "second" in self.ranks else 0)

    def drink(self, percent):
        """Drink a potion outside of a fight. Returns the percent gained, or None."""
        if not self.usable_potions or self.health >= 1:
            return None
        self.potions -= 1
        return self.heal(percent * self.potion_power)

    def count_losses(self):
        """A hungry purse pays for every hit of the last fight."""
        if self.boons:
            self.gold -= round(self.gold * min(.6, .02 * self.boons.lost_gold))
            self.boons.lost_gold = 0

    def reward(self, gold):
        """A fight in this room was won. It only counts once."""
        if self.is_done():
            return False
        kind = self.room.kind
        self.count_losses()
        self.gold += max(0, int(gold))
        self.fights += 1
        self.energy = False
        if self.boons:
            self.saved = self.boons.saved
        self.boons = None
        self.finish_room()
        return kind

    def won(self, player, share):
        """What follows a won fight, before anything is shown. share is the health that is left."""
        kind = self.room.kind
        self.health = max(.01, min(1.0, share))
        if "bandage" in self.ranks:
            self.heal(BUFFS["bandage"].values(self.ranks["bandage"])[0])
        self.level = int(player.level)
        if "snack" in self.ranks:
            self.snack += 1
            if self.snack >= BUFFS["snack"].values(self.ranks["snack"])[0]:
                self.snack, self.potions = 0, self.potions + 1
        if kind == "elite":
            self.gear.append(self.find(player, "elite"))
        if kind == "boss":
            name = self.boss()
            self.beaten.append(name)
            self.gems += GEMS[self.length] if self.depth == self.length else DEEPER_GEMS
            trophy = gems.trophy_of(name)
            if self.rng("trophy").random() < .25 + .15 * self.luck:
                category, parts = gems.trophy_parts(trophy, self.level)
                self.gear.append([category, list(parts)])
            else:
                self.gear.append(self.find(player, "boss"))
        self.offer(player, "won", RARE if kind != "combat" else COMMON, take=2 if "heavy" in self.deals else 1, extra="heavy" in self.deals)

    def find(self, player, reason):
        """Equipment that suits the player. An awake cave has better things."""
        from Scripts import wares

        rng = self.rng("gear", reason)
        rarity = rng.choices(wares.ORDER, (.25 * (1 - self.luck), .45, .25 + .15 * self.luck, .05 + .1 * self.luck))[0]
        category = rng.choice(wares.CATEGORIES)
        carried = {parts[2] for _, parts in self.gear}
        kind, name, story = rng.choice([find for find in FINDS[category] if find[1] not in carried] or FINDS[category])
        category, parts = gems.item_parts(category, kind, rarity, name, story, rng.choice(wares._traits()), self.level)
        return [category, list(parts)]

    # ----------------------------------------------------------------- rooms

    @property
    def prize(self):
        """What kind of Reward room this is."""
        return self.rng("prize").choices(PRIZES, (3, 2, 2, 2))[0] if self.edition > 1 else "chests"

    def slide(self):
        """How likely the hoard slides at the next handful, in percent."""
        return round(100 * min(.9, SLIDE + STEEPER * self.taken))

    def gathered(self):
        """What the handfuls from this hoard were worth so far."""
        return sum(self.worth(HANDFUL * (1 + .12 * index)) for index in range(self.taken))

    def grab(self):
        """Take a handful from the hoard. Returns (gold, whether it slid). Then it is over."""
        gold, slid = self.worth(HANDFUL * (1 + .12 * self.taken)), self.rng("hoard", self.taken).random() * 100 < self.slide()
        if slid:
            # What was taken here goes back, and it hurts a little.
            gold = -min(self.gold, self.gathered())
            self.hurt(12, floor=.05)
        self.gold += gold
        self.taken += 1
        if slid or self.taken >= HANDFULS:
            self.leave_hoard()
        return gold, slid

    def leave_hoard(self):
        self.taken = 0
        self.finish_room()

    def rack(self, player):
        """Three pieces of equipment that hang on the wall."""
        found, carried = [], self.gear
        try:
            for index in range(3):
                found.append(self.find(player, f"rack{index}"))
                self.gear = [*carried, *found]
        finally:
            self.gear = carried
        return found

    def unhook(self, player, index):
        """Take one of them. The other two are gone."""
        self.gear.append(self.rack(player)[index])
        self.finish_room()
        return self.gear[-1][1][2]

    def statues(self):
        """The three statues of a hall, and what each of them gives."""
        rng = self.rng("statues")
        return rng.sample([key for key in STATUES if key != "bright" or self.upgradable()], 3)

    def bow(self, player, index):
        """Bow to a statue. Returns notes."""
        key, rng = self.statues()[index], self.rng("statue")
        steps = {"strong": [("attack", 8)], "whole": [("health", 45)], "bright": [("improve", 1)], "thirsty": [("potion", 2)], "odd": [("buff", 0), ("buff", 0)]}[key]
        notes = [note for step in steps for note in self.apply(player, step, rng)]
        self.finish_room()
        return notes

    def chests(self):
        """What the two chests of a Reward room hold."""
        rng = self.rng("chests")
        return rng.sample(tuple(CHESTS), 2)

    def open_chest(self, player, index):
        """Open one chest; the other one locks. Returns (notes, whether it bit)."""
        kind, bit = self.chests()[index], self._trick("chest")
        if bit:
            self.hurt(10, floor=.3)
        if kind == "gold":
            notes = [self._earn(2)]
        elif kind == "potion":
            self.potions += 2
            notes = ["+2 potions"]
        elif kind == "gear":
            self.gear.append(self.find(player, "chest"))
            notes = [self.gear[-1][1][2]]
        else:
            self.offer(player, "chest", RARE)
            notes = []
        self.finish_room()
        return notes, bit

    def rest(self, player):
        """Heal at a Respite. Returns the percent gained."""
        gained = self.heal((50 if "respite" in gems.owned(player) else 35) / (2 if "norest" in self.deals else 1))
        self.poison = 0
        self.finish_room()
        return gained

    def store(self, player):
        """The goods of the Store on this floor, always the same until bought."""
        if self.wares.get("cell") != self.here:
            rng = self.rng("store")
            cheaper = (.8 if "store" in gems.owned(player) else 1) * (1 - (BUFFS["card"].values(self.ranks["card"])[0] / 100 if "card" in self.ranks else 0))
            goods = [{"kind": "buff", "what": key, "wins": STORE[BUFFS[key].rarity]} for key in buffs.choices(rng, self.ranks, 3, self.luck)]
            goods += [{"kind": "potion", "wins": .8}, {"kind": "soup", "wins": .9}, {"kind": "gear", "what": self.find(player, "store"), "wins": 2.5}]
            for ware in goods:
                ware.update(price=max(1, round(self.price(ware.pop("wins")) * cheaper * rng.uniform(.92, 1.08))), sold=False)
            if self._trick("price"):
                rng.choice(goods[:3]).update(price=self.gold + 1)
            self.wares = {"cell": list(self.here), "goods": goods}
        return self.wares["goods"]

    def buy(self, player, index):
        """Buy from the mole. Returns None, 'sold', 'gold' or 'full'."""
        ware = self.store(player)[index]
        if ware["sold"]:
            return "sold"
        if self.gold < ware["price"]:
            return "gold"
        if ware["kind"] == "soup" and self.health >= 1:
            return "full"
        self.gold -= ware["price"]
        ware["sold"] = True
        if ware["kind"] == "buff":
            self.give(ware["what"])
        elif ware["kind"] == "potion":
            self.potions += 1
        elif ware["kind"] == "soup":
            self.heal(30)
        else:
            self.gear.append(ware["what"])
        return None

    def melody(self):
        """The order the crystals ring in."""
        rng = self.rng("melody")
        notes = [rng.randrange(5)]
        while len(notes) < min(6, 3 + self.depth):
            notes.append(rng.choice([note for note in range(5) if note != notes[-1]]))
        return notes

    def vault(self, player, solved):
        """The crystals fell silent. A solved melody opens the vault."""
        notes = []
        if solved:
            notes = [self._earn(1.5)]
            self.offer(player, "vault", RARE)
        self.finish_room()
        return notes

    # ------------------------------------------------------------ Occurrences

    def event(self):
        """The Occurrence of this room. None repeats before all were seen."""
        fresh = [key for key in occurrences.FOUND if key not in self.seen] or list(occurrences.FOUND)
        return occurrences.EVENTS[self.rng("event").choice(fresh)]

    def refusal(self, option):
        """Why an answer cannot be given, or an empty string."""
        if option.price and self.gold < self.price(option.price):
            return f"You need {self.price(option.price):,} gold."
        return "You have no buffs yet." if option.buff and not self.ranks else ""

    def answer(self, player, event, index):
        """Give an answer. Returns (words, notes, the key of a following page or '')."""
        option = event.options[index]
        if self.refusal(option):
            raise ValueError(self.refusal(option))
        if option.price:
            self.gold -= self.price(option.price)
        rng = self.rng("answer", event.key, index)
        outcome = occurrences.pick(event, index, rng.random())
        notes, page = [], ""
        if option.price:
            notes.append(f"−{self.price(option.price):,} gold")
        for step in outcome.steps:
            if step[0] == "page":
                page = step[1]
            else:
                notes += self.apply(player, step, rng)
        if event.key in occurrences.FOUND:
            if set(self.seen) >= set(occurrences.FOUND):
                self.seen.clear()
            self.seen.append(event.key)
        if not page:
            self.finish_room()
        return outcome.words, notes, page

    def apply(self, player, step, rng):
        """Carry out one step of an outcome. Returns notes for the screen."""
        kind, amount = step[0], step[1] if len(step) > 1 else 0
        if kind == "mind":
            self.stir(amount)
        elif kind == "gold":
            if amount > 0:
                return [self._earn(amount)]
            lost = min(self.gold, self.price(-amount))
            self.gold -= lost
            return [f"−{lost:,} gold"] if lost else []
        elif kind == "purse":
            lost = round(self.gold * -amount / 100)
            self.gold -= lost
            return [f"−{lost:,} gold"] if lost else ["Your purse was empty anyway."]
        elif kind == "health":
            if amount > 0:
                gained = self.heal(amount)
                return [f"+{gained}% health"] if gained else ["Your health was full already."]
            self.hurt(-amount)
            return [f"−{-amount}% health"]
        elif kind == "nearly":
            self.health = max(.01, self.health * .01)
            return ["−99% of your current health"]
        elif kind == "poison":
            self.poison += amount
            return [f"Poisoned for {self.poison} new rooms"]
        elif kind == "attack":
            self.attack += amount
            return [f"All damage +{amount}%"]
        elif kind == "energy":
            self.energy = True
            return ["Full ultimate in the next battle"]
        elif kind == "instant":
            self.instant = True
            return ["The next battle wins itself"]
        elif kind == "potion":
            self.potions += amount
            return [f"+{amount} potion{'s' if amount > 1 else ''}"]
        elif kind == "gear":
            self.gear.append(self.find(player, "event"))
            return [f"Found: {self.gear[-1][1][2]}"]
        elif kind == "buff":
            found = buffs.choices(rng, self.ranks, 1, 0, amount)
            found = [key for key in found if BUFFS[key].rarity == amount] or found
            if found:
                self.give(found[0])
                return [f"New buff: {BUFFS[found[0]].name}"]
        elif kind == "improve":
            chosen = rng.sample(self.upgradable(), min(amount, len(self.upgradable())))
            for key in chosen:
                self.upgrade(key)
            return [f"{BUFFS[key].name} II" for key in chosen] or [self._earn(1)]
        elif kind in ("swap", "trade"):
            old = rng.choice(sorted(self.ranks))
            rank = self.ranks.pop(old)
            notes = [f"Gone: {BUFFS[old].name}"]
            if amount >= 0:
                new = buffs.choices(rng, {*self.ranks, old}, 1, 0, min(LEGENDARY, BUFFS[old].rarity + amount))
                if new:
                    self.ranks[new[0]] = rank
                    notes.append(f"New buff: {BUFFS[new[0]].name}{' II' if rank > 1 else ''}")
            return notes
        return []

    # --------------------------------------------------------------- the end

    def lose(self):
        """Half of the gold and one random find stay in the cave. Returns both."""
        lost = self.gold - self.gold // 2
        self.gold -= lost
        rng = random.Random(f"{self.seed}|lost|{self.depth}")
        item = self.gear.pop(rng.randrange(len(self.gear))) if self.gear else None
        return lost, item

    def bank(self, player, *, home):
        """Hand everything over and end the trip. Nothing changes when saving fails."""
        from Scripts import functions as api
        from Scripts.achievements import record_feat
        from Scripts.encounters import store_gear
        from Scripts.save_backups import backup_transaction

        path, created = _path(), []
        before = vars(player).copy()
        content = path.read_text(encoding="utf-8") if path.exists() else None
        try:
            with backup_transaction(api.PROJECT_ROOT):
                allocation = {}
                for category, parts in self.gear:
                    created.append(store_gear(api.PROJECT_ROOT, (category, tuple(parts)), getattr(api.setting, "backup_count", 3), allocation=allocation))
                player.money += self.gold
                player.gems += self.gems
                player.healing_potions += max(0, self.potions - self.brought)
                api.record_lifetime(player, battle_gold_earned=self.gold)
                feats = dict(getattr(player, "feats", None) or {})
                feats["cave_deepest"] = max(feats.get("cave_deepest", 0), self.depth)
                if home:
                    feats["cave_deals"] = max(feats.get("cave_deals", 0), len(self.deals))
                player.feats = {name: count for name, count in feats.items() if count > 0}
                record_feat(player, **{f"event:{key}": 1 for key in self.seen}, **{f"boss:{name}": self.beaten.count(name) for name in set(self.beaten)},
                            **({"cave_trips": 1} if home else {}))
                # The file goes first: a trip must never be paid out twice.
                path.unlink(missing_ok=True)
                player.save()
        except OSError:
            vars(player).clear()
            vars(player).update(before)
            for item in created:
                item.unlink(missing_ok=True)
            if content is not None:
                path.write_text(content, encoding="utf-8")
            raise
        self.active = False


def paused():
    """The trip that waits to be continued, or None. A damaged file is no trip."""
    try:
        trip = Trip.from_text(_path().read_text(encoding="utf-8"))
    except (OSError, ValueError, UnicodeError):
        return None
    return trip


FINDS = {
    "Weapons": (("sword", "Stalactite, Sharpened", "It took the cave nine thousand years. And you, one afternoon."), ("axe", "Miner's Second Best Axe", "He took the best one with him."),
                ("hammer", "Rock on a Stick", "Honest work."), ("dagger", "Letter Opener of Doom", "Mostly bills."),
                ("wand", "Glowing Twig", "Do not lick it."), ("bow", "Bow of Echoes", "Twang. Twang. Twang.")),
    "Bodywear": (("bodywear", "Surveyor's Vest", "There is an 'Oh' written on the last page of the notebook."), ("bodywear", "Mushroom Mail", "Grows with you."),
                 ("bodywear", "Bat-Proof Coat", "The bats disagree."), ("bodywear", "Gravel Hauberk", "Falls apart a little. Has plenty left.")),
    "Helmets": (("helmet", "Miner's Helmet", "The candle is new."), ("helmet", "Half a Geode", "The pretty half is inside."),
                ("helmet", "Drip Hat", "Made for one specific drip."), ("helmet", "Helm of Low Ceilings", "Many dents. All from above.")),
}
