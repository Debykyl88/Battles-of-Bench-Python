"""Random floors of the Troll Caves. The same seed always builds the same floor."""
from dataclasses import dataclass, field
import random

SIZE = 4
WAYS = {"north": (0, -1), "east": (1, 0), "south": (0, 1), "west": (-1, 0)}
BACK = {"north": "south", "south": "north", "east": "west", "west": "east"}
# Every kind of room: its sign, its name and how many layouts it has.
KINDS = {
    "start": ("⌂", "Way in", 1), "combat": ("⚔", "Combat", 3), "elite": ("✹", "Elite", 2), "boss": ("♛", "Boss", 1),
    "event": ("?", "Occurrence", 1), "reward": ("★", "Reward", 3), "corrupted": ("◆", "Corrupted", 2), "respite": ("♥", "Respite", 2),
    "store": ("◈", "Store", 2), "crystals": ("✦", "Crystals", 1), "forge": ("▲", "Forge", 1), "well": ("○", "Wishing well", 1),
}
ALWAYS = ("combat", "combat", "combat", "event", "event", "respite")
# What else a floor may hold, how likely it is, and how often it may appear.
EXTRAS = (("store", 9, 1), ("corrupted", 6, 1), ("crystals", 3, 1), ("forge", 3, 1), ("well", 3, 1), ("combat", 4, 2), ("event", 4, 2), ("elite", 2, 1))


# Floors of newer trips can have a second Reward room.
NEWER = ("reward", 3, 1)


@dataclass
class Room:
    kind: str
    look: int = 0
    doors: dict = field(default_factory=dict)  # direction -> cell


@dataclass
class Floor:
    rooms: dict
    start: tuple
    way_down: tuple

    def steps(self, origin):
        """How many doors away every room is."""
        far, line = {origin: 0}, [origin]
        for cell in line:
            for neighbor in self.rooms[cell].doors.values():
                if neighbor not in far:
                    far[neighbor] = far[cell] + 1
                    line.append(neighbor)
        return far


def _neighbors(cell):
    for name, (dx, dy) in WAYS.items():
        x, y = cell[0] + dx, cell[1] + dy
        if 0 <= x < SIZE and 0 <= y < SIZE:
            yield name, (x, y)


def _join(rooms, cell, name, other):
    rooms[cell].doors[name], rooms[other].doors[BACK[name]] = other, cell


def _tunnels(rng, fewest=9, most=12):
    """Connected rooms with some loops, or None when the shape is no good."""
    start = rng.randrange(SIZE), SIZE - 1
    rooms = {start: Room("start")}
    for _ in range(rng.randint(fewest, most) - 1):
        options = [(cell, name, other) for cell in rooms for name, other in _neighbors(cell) if other not in rooms and len(rooms[cell].doors) < 3]
        if not options:
            return None
        cell, name, other = rng.choice(options)
        rooms[other] = Room("")
        _join(rooms, cell, name, other)
    floor = Floor(rooms, start, start)
    far = floor.steps(start)
    ends = sorted((cell for cell in rooms if len(rooms[cell].doors) == 1 and cell != start), key=lambda cell: (-far[cell], cell))
    if len(ends) < 2 or far[ends[0]] < 4:
        return None
    floor.way_down = ends[0]
    # A few extra doors, so there is more than one way. Two dead ends stay dead ends.
    for cell in sorted(rooms):
        for name, other in _neighbors(cell):
            if other in rooms and other not in rooms[cell].doors.values() and not {cell, other} & set(ends[:2]) and rng.random() < .22:
                _join(rooms, cell, name, other)
    # A new door may have made the way down too short.
    return (floor, ends[1]) if floor.steps(start)[floor.way_down] > 2 else None


def build(seed, depth, boss, edition=3, elites=0):
    """The floor of a trip at a depth. boss says who waits at the way down.

    Every floor of edition 3 has a Forge. elites asks for that many more Elites.
    """
    rng = random.Random(f"floor|{seed}|{depth}")
    made = None
    while made is None:
        made = _tunnels(rng) if edition < 3 else _tunnels(rng, 10 + elites, 13)
    floor, hidden = made
    floor.rooms[floor.way_down].kind = "boss" if boss else "elite"
    floor.rooms[hidden].kind = "reward"
    rest = [cell for cell in sorted(floor.rooms) if not floor.rooms[cell].kind]
    kinds, extras = list(ALWAYS), [list(extra) for extra in (EXTRAS if edition < 2 else (*EXTRAS, NEWER))]
    if edition > 2:
        kinds += ["forge"] + ["elite"] * elites
        extras = [extra for extra in extras if extra[0] != "forge"]
    while len(kinds) < len(rest):
        pick = rng.choices(extras, [weight for _, weight, _ in extras])[0]
        kinds.append(pick[0])
        pick[2] -= 1
        extras = [extra for extra in extras if extra[2] > 0]
    rng.shuffle(kinds)
    for cell, kind in zip(rest, kinds):
        floor.rooms[cell].kind = kind
    for cell in sorted(floor.rooms):
        room = floor.rooms[cell]
        room.look = rng.randrange(KINDS[room.kind][2])
        room.doors = {name: room.doors[name] for name in WAYS if name in room.doors}
    return floor
