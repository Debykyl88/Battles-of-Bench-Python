"""Which places the railway reaches, and what a new station costs. No screen code."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Line:
    price: int
    # Where the line leaves the main track, up to the new station, in map pixels.
    track: tuple
    # Share of the way to Evergreen City at which the train stops.
    stop: float
    # A better price once a feat was reached, who made it possible, and what to do for it.
    friendly: int = 0
    needs: str = ""
    thanks: str = ""
    tip: str = ""


LINES = {
    "Goblin Woods": Line(1_500, ((40, 35), (42, 33), (43, 31)), .27),
    "Barrow Field": Line(6_000, ((62, 33), (59, 37), (60, 43)), .5),
    "Troll Caves": Line(14_000, ((54, 32), (55, 30), (57, 29)), .57),
    "Orc Steppe": Line(150_000, ((45, 34), (41, 38), (41, 43)), .33),
    "Black Keep": Line(350_000, ((82, 36), (85, 39), (86, 42)), .72),
    "Dragon Peak": Line(400_000, ((76, 36), (79, 33), (80, 30)), .68, friendly=200_000, needs="keep_wins",
                        thanks="The knight carried the rails up.", tip="Half of that once the knight is beaten."),
    "Elder Ruins": Line(700_000, ((94, 39), (96, 33), (97, 27)), .84, friendly=280_000, needs="dragon_wins",
                        thanks="The dragon melted the rails for free.", tip="Much cheaper once the dragon is beaten."),
}
# These had a station from the start.
ALWAYS = ("Newfair", "Evergreen City")


def stop(name):
    """Where on the main track a place lies, from 0 in Newfair to 1 in Evergreen City."""
    return LINES[name].stop if name in LINES else float(name == "Evergreen City")


def feat(name):
    return f"station:{name}"


def is_open(player, name):
    return name in ALWAYS or bool((getattr(player, "feats", None) or {}).get(feat(name)))


def opened(player):
    """The places the player paid a station for."""
    return tuple(name for name in LINES if is_open(player, name))


def is_friendly(player, name):
    """Whether somebody helps to build this station, so it costs less."""
    needs = LINES[name].needs
    return bool(needs and (getattr(player, "feats", None) or {}).get(needs))


def price(player, name):
    """What the station costs this player today."""
    return LINES[name].friendly if is_friendly(player, name) else LINES[name].price


def refusal(player, name):
    """Why a station cannot be built now: 'open', 'gold' or None."""
    if name not in LINES or is_open(player, name):
        return "open"
    return "gold" if player.money < price(player, name) else None


def build(player, name):
    """Pay for a station and save. Returns the reason if nothing was built."""
    from Scripts.achievements import record_feat

    reason = refusal(player, name)
    if reason:
        return reason
    before = vars(player).copy()
    try:
        player.money -= price(player, name)
        record_feat(player, **{feat(name): 1})
        player.save()
    except OSError:
        # No station, no payment.
        vars(player).clear()
        vars(player).update(before)
        raise
    return None
