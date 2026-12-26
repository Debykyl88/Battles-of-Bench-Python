"""What the orc cook gives for drumsticks: lasting help in the camp, and three things of his own."""
from dataclasses import dataclass

from Scripts.Caves.gems import Trophy, Upgrade, trophy_parts

UPGRADES = {upgrade.key: upgrade for upgrade in (
    Upgrade("skin", "◉", "Dented Drum", "A loosened drum skips two beats instead of one.", 6),
    Upgrade("face", "◈", "Honest Face", "Guards ask for only half the bribe.", 6),
    Upgrade("pot", "♥", "Bigger Pot", "Stew heals 40% instead of 25%.", 10),
    Upgrade("spikes", "▲", "Better Spikes", "The fence takes 20% instead of 12%.", 10),
    Upgrade("early", "✦", "Head Start", "Prepare the camp before the first wave, too.", 14),
    Upgrade("hand", "✚", "Third Hand", "Time for one more job in every break.", 24),
)}
GEAR = tuple((price, Trophy("", *fields)) for price, *fields in (
    (22, "Helmets", "muffs", "Ear Muffs", "Cannot Hear You", "Made for people who live beside a drum."),
    (26, "Bodywear", "tent", "Tent, Folded", "Good Tent", "Folding it took nine orcs. Do not unfold it."),
    (30, "Weapons", "mallet", "Tenderiser", "Meat Is Meat", "The cook wants it back on Thursday."),
))


def _feats(player):
    return getattr(player, "feats", None) or {}


def owned(player):
    return {key for key in UPGRADES if _feats(player).get(f"camp_up:{key}")}


def sticks(player):
    """Drumsticks at hand. What was earned and what was spent are counted apart."""
    return max(0, _feats(player).get("sticks", 0) - _feats(player).get("sticks_spent", 0))


def gear(player):
    """(price, category, parts) of the cook's own things, made for the player's level."""
    return [(price, *trophy_parts(thing, player.level)) for price, thing in GEAR]


def buy_upgrade(player, key):
    """Pay for an upgrade and save. Returns 'owned', 'sticks' or None when it worked."""
    from Scripts.achievements import record_feat

    if key in owned(player):
        return "owned"
    price = UPGRADES[key].price
    if sticks(player) < price:
        return "sticks"
    before = vars(player).copy()
    try:
        record_feat(player, **{f"camp_up:{key}": 1, "sticks_spent": price})
        player.save()
    except OSError:
        vars(player).clear()
        vars(player).update(before)
        raise
    return None


def buy_gear(player, index):
    """Pay for one of the cook's things and store it. Returns 'sticks' or None when it worked."""
    from Scripts import functions as api
    from Scripts.achievements import record_feat
    from Scripts.encounters import store_gear
    from Scripts.save_backups import backup_transaction

    price, category, parts = gear(player)[index]
    if sticks(player) < price:
        return "sticks"
    before, created = vars(player).copy(), None
    try:
        with backup_transaction(api.PROJECT_ROOT):
            created = store_gear(api.PROJECT_ROOT, (category, parts), getattr(api.setting, "backup_count", 3))
            record_feat(player, sticks_spent=price)
            player.save()
    except OSError:
        vars(player).clear()
        vars(player).update(before)
        if created is not None:
            created.unlink(missing_ok=True)
        raise
    return None
