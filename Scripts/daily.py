"""What can only be done a few times a day, and how often it still can be today.

Every daily event holds three charges, and all of them are back at midnight.
The save keeps the day of the last use and how many charges it took.
"""
CHARGES = 3
# Saves from before the charges only know the day, which then counts as one use.
EVENTS = {"cloth": 1, "keep": 1, "goblin": 0, "cave": 1}


def _feats(player):
    return getattr(player, "feats", None) or {}


def used(player, name, day):
    feats = _feats(player)
    return min(CHARGES, feats.get(f"{name}_used", EVENTS[name])) if feats.get(f"{name}_day") == day else 0


def left(player, name, day):
    return CHARGES - used(player, name, day)


def spent(player, name, day):
    """The feats after one more use. The caller saves them."""
    return {**_feats(player), f"{name}_day": day, f"{name}_used": used(player, name, day) + 1}


def reset(player, day):
    """Give every charge back. Returns how many events had been used; the caller saves."""
    feats = dict(_feats(player))
    names = [name for name in EVENTS if feats.get(f"{name}_day") == day]
    for name in names:
        if name == "goblin":
            # The stalls get new goods instead of the same ones again.
            feats.update(goblin_batch=feats.get("goblin_batch", 0) + 1, goblin_sold=0, goblin_used=0)
        else:
            feats.pop(f"{name}_day", None)
            feats.pop(f"{name}_used", None)
    count = len(names)
    if feats.get("board_day") == day:
        # New notices go up as soon as somebody looks at the board.
        feats.pop("board_day")
        feats["board_batch"] = feats.get("board_batch", 0) + 1
        count += 1
    player.feats = feats
    return count
