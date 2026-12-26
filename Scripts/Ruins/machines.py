"""The four old machines of the Elder Ruins. No screen code.

A machine never changes after it was built. Its state is a tuple of small
numbers, a move is a number, and the solver walks through all states in
order of distance, so its answer is always one of the shortest.
"""
from collections import deque
from functools import cached_property
import random

KINDS = ("light", "rings", "scales", "stars")
NAMES = {"light": "The light", "rings": "The rings", "scales": "The scales", "stars": "The stars"}
RIGHT, UP, LEFT, DOWN = STEPS = ((1, 0), (0, -1), (-1, 0), (0, 1))
# Where light goes at a mirror: / and \ by the direction it came with.
BOUNCE = ((1, 0, 3, 2), (3, 2, 1, 0))
NOTCHES = 8  # places of a ring


class Machine:
    """What all machines share: finding the shortest way, and saying how good a way was."""
    kind = ""

    def moves(self):
        """The numbers of all moves."""
        return range(self.size)

    def after(self, state, move):
        """The state after a move. Most machines flip one thing."""
        return state[:move] + (1 - state[move],) + state[move + 1:]

    def solved(self, state):
        raise NotImplementedError

    def way(self, state):
        """The shortest list of moves that solves the machine from here."""
        if self.solved(state):
            return []
        came, queue = {state: None}, deque((state,))
        while queue:
            at = queue.popleft()
            for move in self.moves():
                to = self.after(at, move)
                if to in came:
                    continue
                came[to] = at, move
                if self.solved(to):
                    path = []
                    while came[to] is not None:
                        to, move = came[to]
                        path.append(move)
                    return path[::-1]
                queue.append(to)
        raise ValueError("this machine cannot be solved")

    @cached_property
    def par(self):
        return len(self.way(self.start))

    def limits(self):
        """The most moves that still give three stars, and two."""
        return self.par + self.par // 4, self.par + max(2, (self.par + 1) // 2)

    def stars(self, count, hints=0):
        """Stars for solving it after this many moves. A hint takes one, but never the last."""
        three, two = self.limits()
        return max(1, (3 if count <= three else 2 if count <= two else 1) - hints)


class Light(Machine):
    """Turn mirrors until one beam has touched every crystal. A state holds the slant of every mirror."""
    kind = "light"

    def __init__(self, wide, high, source, mirrors, crystals, start):
        # source is (row, column, direction) of the first field that the beam enters.
        self.wide, self.high, self.source = wide, high, source
        self.mirrors, self.crystals, self.start = tuple(mirrors), frozenset(crystals), tuple(start)
        self.size, self._place = len(self.mirrors), {field: index for index, field in enumerate(self.mirrors)}

    def beam(self, state):
        """Every (column, row, direction) that the light passes, in order."""
        x, y, way = self.source
        path, seen = [], set()
        while 0 <= x < self.wide and 0 <= y < self.high and (x, y, way) not in seen:
            seen.add((x, y, way))
            path.append((x, y, way))
            if (x, y) in self._place:
                way = BOUNCE[state[self._place[x, y]]][way]
            x, y = x + STEPS[way][0], y + STEPS[way][1]
        return path

    def solved(self, state):
        return self.crystals <= {(x, y) for x, y, _ in self.beam(state)}


class Rings(Machine):
    """Turn stone rings until every notch points up. Some rings drag another one along.

    Move 2 * n turns ring n to the right, 2 * n + 1 to the left.
    """
    kind = "rings"

    def __init__(self, links, start):
        # links[n] holds how far every ring goes when ring n is turned by one place.
        self.links, self.start = tuple(map(tuple, links)), tuple(start)
        self.size = 2 * len(self.links)

    def after(self, state, move):
        sign = -1 if move % 2 else 1
        return tuple((value + sign * step) % NOTCHES for value, step in zip(state, self.links[move // 2]))

    def solved(self, state):
        return not any(state)


class Scales(Machine):
    """Carry weights from one side to the other until both weigh the same. 1 means the right side."""
    kind = "scales"

    def __init__(self, weights, start):
        self.weights, self.start = tuple(weights), tuple(start)
        self.size = len(self.weights)

    def sides(self, state):
        right = sum(weight for weight, side in zip(self.weights, state) if side)
        return sum(self.weights) - right, right

    def solved(self, state):
        left, right = self.sides(state)
        return left == right


class Stars(Machine):
    """Light every star. Touching one also switches all stars it is tied to."""
    kind = "stars"

    def __init__(self, places, lines, start):
        # places are (column, row) on a small sky; lines join two stars.
        self.places, self.lines, self.start = tuple(places), tuple(lines), tuple(start)
        self.size = len(self.places)
        self.ties = tuple(frozenset({index, *(b if a == index else a for a, b in self.lines if index in (a, b))}) for index in range(self.size))

    def after(self, state, move):
        return tuple(1 - value if index in self.ties[move] else value for index, value in enumerate(state))

    def solved(self, state):
        return all(state)


# ------------------------------------------------------------------ building

def _light(rng, level):
    """A path for the light first, then crystals on it, then somebody plays with the mirrors."""
    wide, high = 7 + level // 2, 5
    count, wanted = 4 + level, 2 + level // 2
    fields = [(x, y) for x in range(wide) for y in range(high)]
    mirrors = sorted(rng.sample(fields, count))
    source = rng.choice([(0, y, 0) for y in range(high)])
    right = tuple(rng.randrange(2) for _ in mirrors)
    plan = Light(wide, high, source, mirrors, (), right)
    path = plan.beam(right)
    used = [index for index, (x, y, _) in enumerate(path) if (x, y) in plan._place]
    if len({path[index][:2] for index in used}) < wanted:
        return None
    # Crystals stand behind the mirrors they need, the first of them late on the way.
    free = [(x, y) for x, y, _ in path[used[wanted - 1] + 1:] if (x, y) not in plan._place]
    free = [field for field in dict.fromkeys(free) if field != source[:2]]
    crystals = 1 + (level > 1) + (level > 4)
    if len(free) < crystals:
        return None
    touched = {plan._place[path[index][:2]] for index in used}
    start = tuple(value if index not in touched or rng.random() < .3 else 1 - value for index, value in enumerate(right))
    return Light(wide, high, source, mirrors, rng.sample(free, crystals), start)


def _rings(rng, level):
    count = 3 + (level > 2)
    links = []
    for ring in range(count):
        row = [0] * count
        row[ring] = 1
        if ring + 1 < count and (level > 0 or ring == 0):
            row[ring + 1] = rng.choice((1, 1, -1) if level > 1 else (1,))
        if level > 3 and ring > 1 and rng.random() < .5:
            row[0] = rng.choice((1, -1))
        links.append(row)
    machine = Rings(links, (0,) * count)
    state = machine.start
    for _ in range(3 + level * 2 + rng.randrange(3)):
        ring = rng.randrange(count)
        for _ in range(rng.randrange(1, 3)):
            state = machine.after(state, ring * 2 + 1)
    return Rings(links, state)


def _scales(rng, level):
    count, top = 5 + (level + 1) // 2, 7 + level * 3
    weights = [rng.randint(1, top) for _ in range(count - 1)]
    sides = [rng.randrange(2) for _ in weights]
    gap = sum(weight if side else -weight for weight, side in zip(weights, sides))
    if not 0 < abs(gap) <= top + 3:
        return None
    # The last weight makes the solution, and hides among the others.
    weights.append(abs(gap))
    sides.append(int(gap < 0))
    order = rng.sample(range(count), count)
    weights, sides = [weights[index] for index in order], [sides[index] for index in order]
    moved = set(rng.sample(range(count), min(count - 1, 2 + (level + 1) // 2)))
    return Scales(weights, [1 - side if index in moved else side for index, side in enumerate(sides)])


def _stars(rng, level):
    count = 5 + level
    cells = [(x, y) for x in range(5) for y in range(3)]
    places = sorted(rng.sample(cells, count))
    # A tree joins all of them by short lines, and a few more lines make it interesting.
    def far(pair):
        (ax, ay), (bx, by) = places[pair[0]], places[pair[1]]
        return (ax - bx) ** 2 + (ay - by) ** 2
    joined, lines = {0}, []
    while len(joined) < count:
        pair = min(((a, b) for a in joined for b in range(count) if b not in joined), key=lambda pair: (far(pair), rng.random()))
        lines.append(tuple(sorted(pair)))
        joined.add(pair[1])
    more = sorted((pair for pair in ((a, b) for a in range(count) for b in range(a + 1, count)) if pair not in lines and far(pair) <= 5 and not _over(places, pair)), key=far)
    lines += more[:max(0, level - 1)]
    lines = [line for line in lines if not _over(places, line)]
    machine = Stars(places, lines, (1,) * count)
    state = machine.start
    for move in rng.sample(range(count), min(count, 2 + (level + 1) // 2 + rng.randrange(2))):
        state = machine.after(state, move)
    return Stars(places, lines, state)


def _over(places, pair):
    """Whether a line would run through a third star."""
    (ax, ay), (bx, by) = places[pair[0]], places[pair[1]]
    return any((x - ax) * (by - ay) == (y - ay) * (bx - ax) and min(ax, bx) <= x <= max(ax, bx) and min(ay, by) <= y <= max(ay, by)
               for index, (x, y) in enumerate(places) if index not in pair)


MAKERS = {"light": _light, "rings": _rings, "scales": _scales, "stars": _stars}
# The fewest and the most moves that a door may ask for, by its difficulty from 0 to 5.
WANTED = {"light": ((2, 3), (2, 3), (3, 4), (3, 5), (4, 6), (5, 8)), "rings": ((3, 5), (4, 7), (6, 9), (7, 11), (9, 13), (10, 15)),
          "scales": ((2, 2), (2, 3), (2, 3), (3, 4), (3, 4), (3, 5)), "stars": ((2, 3), (3, 4), (3, 4), (4, 5), (4, 6), (5, 7))}


def build(kind, level, seed):
    """The machine of a door. The same words always build the same one."""
    rng, (low, high) = random.Random(f"{kind}|{level}|{seed}"), WANTED[kind][level]
    for attempt in range(4000):
        if attempt == 3000:
            low = 1
        machine = MAKERS[kind](rng, level)
        if machine is None or machine.solved(machine.start):
            continue
        if low <= machine.par <= high:
            return machine
    raise ValueError(f"no {kind} for level {level}")
