"""What gems buy at the entrance: lasting upgrades and rare things."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Upgrade:
    key: str
    icon: str
    name: str
    text: str
    price: int


UPGRADES = {upgrade.key: upgrade for upgrade in (
    Upgrade("potion", "✚", "Deeper Pocket", "Start every trip with one more potion.", 3),
    Upgrade("store", "◈", "Friend of the Mole", "Everything in Stores costs 20% less.", 4),
    Upgrade("reroll", "↺", "Second Look", "Once per trip, turn over three new buff cards.", 4),
    Upgrade("respite", "♥", "Softer Moss", "Respites heal 50% instead of 35%.", 5),
    Upgrade("buff", "★", "Early Start", "Choose a buff before the first room.", 5),
    Upgrade("choice", "✦", "Fourth Card", "Choose from four buffs instead of three.", 8),
)}
RARE_PRICE, BOSS_PRICE = 20, 12


@dataclass(frozen=True)
class Trophy:
    """A unique item, and which boss carries it."""
    boss: str
    category: str
    kind: str
    name: str
    ability: str
    story: str


TROPHIES = (
    Trophy("Mossy", "Weapons", "stick", "Sorry Stick", "Stopping a plan restores 5% of maximum HP.", "It apologises after every hit."),
    Trophy("Goblin King", "Helmets", "crown", "Bottle Cap Crown", "Royal Decree", "Every cap was collected by hand. Not his."),
    Trophy("Orc Warchief", "Weapons", "drumstick", "Drumstick of War", "Every fourth move deals 50% more damage.", "The other half of the pair is a chicken's."),
    Trophy("Dragon", "Bodywear", "cloak", "Slightly Singed Cloak", "Fireproof", "Only the outside is still warm."),
    Trophy("Dark Knight", "Helmets", "visor", "Unpolished Visor", "Chivalry", "He said the dust was part of it."),
    Trophy("Necromancer", "Weapons", "opinion", "Second Opinion", "Once per fight, a deadly hit leaves you 15% health.", "The first opinion was death."),
    Trophy("Ancient Dragon", "Bodywear", "scales", "Elder Scale Vest", "Old Age", "Older than the word 'vest'."),
)
SPECIAL = (
    ("book", "0e", "Befriend a Shark in 30 Days", "Contains sharks and... fanfics?!", "A shark will attack after you do!"),
    ("wand", "0e", "Wand of Galanb III.", "Government drones... ACTION!", "3 pigeons will aid you in battle!"),
    ("bow", "0e", "The En Passanter", "The chess player's ultimate trick.", "+30 percent skill DMG."),
)


def _feats(player):
    return getattr(player, "feats", None) or {}


def owned(player):
    return {key for key in UPGRADES if _feats(player).get(f"cave_up:{key}")}


def trophy_of(boss):
    return next((trophy for trophy in TROPHIES if trophy.boss == boss), None)


def item_parts(category, kind, rarity, name, story, ability, level, rng=None):
    """A strong item for the player's level, in the saved format."""
    from Scripts import wares

    growth, critical, _ = wares.RARITIES[rarity]
    item_level = wares._usual_level(category, level)
    if category == "Weapons":
        power = (8 + 3 * level) * 1.06 * (1 + growth) ** item_level * (1 + .25 * critical / 100)
    else:
        power, growth = (5 + level * .25) * 1.16, .035
    return category, wares._fields(category, kind, rarity, name, item_level, power, critical, story, ability, growth)


def trophy_parts(trophy, level):
    return item_parts(trophy.category, trophy.kind, "0e", trophy.name, trophy.story, trophy.ability, level)


def rare_goods(player):
    """(price, category, parts, reason) of everything on the merchant's side. reason says why it is not for sale yet."""
    goods = []
    for trophy in TROPHIES:
        beaten = _feats(player).get(f"boss:{trophy.boss}", 0)
        goods.append((BOSS_PRICE, *trophy_parts(trophy, player.level), "" if beaten else "Beat its owner first."))
    for kind, rarity, name, story, ability in SPECIAL:
        goods.append((RARE_PRICE, *item_parts("Weapons", kind, rarity, name, story, ability, player.level), ""))
    return goods


def buy_upgrade(player, key):
    """Pay for an upgrade and save. Returns 'owned', 'gems' or None when it worked."""
    from Scripts.achievements import record_feat

    if key in owned(player):
        return "owned"
    if player.gems < UPGRADES[key].price:
        return "gems"
    before = vars(player).copy()
    try:
        player.gems -= UPGRADES[key].price
        record_feat(player, **{f"cave_up:{key}": 1})
        player.save()
    except OSError:
        vars(player).clear()
        vars(player).update(before)
        raise
    return None


def buy_rare(player, index):
    """Pay for a rare item and store it. Returns a reason or None."""
    from Scripts import functions as api
    from Scripts.encounters import store_gear
    from Scripts.save_backups import backup_transaction

    price, category, parts, reason = rare_goods(player)[index]
    if reason:
        return reason
    if player.gems < price:
        return "gems"
    before, created = vars(player).copy(), None
    try:
        with backup_transaction(api.PROJECT_ROOT):
            created = store_gear(api.PROJECT_ROOT, (category, parts), getattr(api.setting, "backup_count", 3))
            player.gems -= price
            player.save()
    except OSError:
        vars(player).clear()
        vars(player).update(before)
        if created is not None:
            created.unlink(missing_ok=True)
        raise
    return None
