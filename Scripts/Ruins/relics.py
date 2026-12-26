"""What the Elder gives away for stars: three things to wear, and three lasting helpers."""
from Scripts.Caves.gems import Trophy, Upgrade, trophy_parts

HELPERS = {helper.key: helper for helper in (
    Upgrade("whisper", "♪", "Pocket Elder", "One hint on every visit costs no star.", 15),
    Upgrade("hinge", "↺", "Loose Hinge", "Once per visit, swap what is behind a door.", 20),
    Upgrade("chisel", "▲", "Polite Chisel", "Stone guardians give two stars instead of one.", 25),
)}
GEAR = tuple((price, Trophy("", *fields)) for price, *fields in (
    (40, "Helmets", "lantern", "Lamp of Knowledge", "Bright Idea", "It lights up when you have an idea. It flickers a lot."),
    (50, "Bodywear", "robe", "Robe for Sitting", "Well Rested", "Nobody has ever stood up in it on purpose."),
    (60, "Weapons", "pointer", "Pointing Stick", "Point Made", "Three thousand years of being right."),
))
ALL = len(HELPERS) + len(GEAR)


def _feats(player):
    return getattr(player, "feats", None) or {}


def stars(player):
    """Stars at hand. What was earned and what was spent are counted apart."""
    return max(0, _feats(player).get("ruin_stars", 0) - _feats(player).get("ruin_spent", 0))


def owned(player):
    """Every relic the player ever took, helpers and gear."""
    return {key for key in (*HELPERS, *(thing.kind for _, thing in GEAR)) if _feats(player).get(f"relic:{key}")}


def gear(player):
    """(price, category, parts) of the things to wear, made for the player's level."""
    return [(price, *trophy_parts(thing, player.level)) for price, thing in GEAR]


def take(player, key):
    """Pay stars for a relic and save. Returns 'owned', 'stars' or None when it worked.

    Gear can be taken again, because it is made for the level the player has now.
    """
    from Scripts import functions as api
    from Scripts.achievements import record_feat
    from Scripts.encounters import store_gear
    from Scripts.save_backups import backup_transaction

    if key in HELPERS and key in owned(player):
        return "owned"
    place = next((index for index, (_, thing) in enumerate(GEAR) if thing.kind == key), None)
    price = HELPERS[key].price if place is None else GEAR[place][0]
    if stars(player) < price:
        return "stars"
    before, created = vars(player).copy(), None
    try:
        with backup_transaction(api.PROJECT_ROOT):
            if place is not None:
                created = store_gear(api.PROJECT_ROOT, gear(player)[place][1:], getattr(api.setting, "backup_count", 3))
            record_feat(player, ruin_spent=price, **({} if key in owned(player) else {f"relic:{key}": 1}))
            player.save()
    except OSError:
        vars(player).clear()
        vars(player).update(before)
        if created is not None:
            created.unlink(missing_ok=True)
        raise
    return None
