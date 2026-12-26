from dataclasses import dataclass, field
import math
import random


PALETTE = ((63, 153, 211), (64, 191, 218), (82, 218, 202), (146, 232, 214))
DUSK_PALETTE = ((226, 139, 117), (220, 151, 166), (161, 153, 211), (245, 193, 139))
FISH = (("🐠", (255, 191, 63)), ("🐟", (135, 193, 243)),
        ("🐡", (230, 192, 115)), ("🦈", (157, 182, 204)),
        ("🦐", (245, 151, 128)), ("🪼", (187, 162, 240)),
        ("🐬", (118, 193, 220)), ("🐙", (204, 132, 201)),
        ("🦀", (231, 125, 86)), ("🦞", (219, 91, 88)),
        ("🦑", (224, 163, 185)), ("🐢", (119, 191, 137)))
FISH_GLYPHS = tuple(emoji for emoji, _ in FISH)
# total stays 8.5, preserving puffer probability while shifting the mix.
FISH_WEIGHTS = (1.72, 1.72, 0.25, 0.6, 0.75, 1.0, 0.81, 0.33, 0.33, 0.275, 0.33, 0.385)
NON_SHARK_WEIGHTS = tuple(0.0 if glyph == "🦈" else weight
                          for (glyph, _), weight in zip(FISH, FISH_WEIGHTS))
MAX_SPEED_SCALE = 1.1
TREASURE_GLYPH = "🪎"


@dataclass(frozen=True)
class Treasure:
    x: int
    y: int


@dataclass(frozen=True)
class Shelter:
    x: float
    y: float
    kind: str


@dataclass
class Bubble:
    x: float
    y: float
    speed: float
    phase: float
    glyph: str = "°"


@dataclass
class Food:
    x: float
    y: float
    age: float = 0.0


@dataclass
class Habitat:
    shelter: Shelter
    emoji: str
    expires_at: float = float("inf")
    pearl_until: float = 0.0
    next_pearl_at: float = 0.0
    pockets: tuple = ()
    claimant: "Fish | None" = field(default=None, repr=False, compare=False)


@dataclass
class Visitor:
    emoji: str
    x: float
    y: float
    leaves_at: float


@dataclass
class Fish:
    emoji: str
    color: tuple
    x: float
    y: float
    speed: float
    phase: float
    up_down: float
    aggressiveness: float
    competition: float
    vertical_rate: float
    direction: int = -1
    fast_swimmer: bool = False
    bubble_rate: float = 0.0
    hide_ability: float = 0.0
    hide_target: Shelter | None = None
    rest_remaining: float = 0.0
    hide_cooldown: float = 0.0
    current_speed: float = 0.0
    burst_remaining: float = 0.0
    lane_offset: float = 0.0
    display_row: int | None = None
    vertical_cooldown: float = 0.0
    vertical_direction: int = 0
    overtake_target: "Fish | None" = None
    passing_row: int | None = None
    passing_cooldown: float = 0.0
    passing_elapsed: float = 0.0
    curiosity: float = 0.0
    treasure_target: Treasure | None = None
    immortal: bool = False
    treasure_laps_remaining: int = 0
    treasure_partial_lap: bool = False
    treasure_meals: int = 0
    defense_ready_at: float = 0.0
    flee_remaining: float = 0.0
    flee_x: float = 0.0
    flee_y: float = 0.0
    hunt_target: "Fish | None" = field(default=None, repr=False, compare=False)
    hunt_remaining: float = 0.0
    partner: "Fish | None" = field(default=None, repr=False, compare=False)
    pair_spot: tuple | None = None
    pair_stage: str = ""
    pair_wake_at: float = 0.0
    pair_met: bool = False
    pair_wants_rest: bool = False
    pair_dance_started: float = 0.0
    pair_dance_until: float = 0.0
    pair_progress_at: float = 0.0
    pair_best_gap: float = float("inf")
    pair_wait_started: float | None = None
    pair_moved_at: float = -1.0
    pair_lane_next_at: float = 0.0
    energy: float = 1.0
    personal_space: float = 0.5
    bravery: float = 1.0
    avoidance_lane: float = 0.0
    avoidance_pace: float = 1.0
    alert_ready_at: float = 0.0
    school_leader: "Fish | None" = field(default=None, repr=False, compare=False)
    school_until: float = 0.0
    school_slot: int = 0
    favorite_shelter: Shelter | None = None
    injury_baseline: dict = field(default_factory=dict)
    cleaning_target: "Fish | None" = field(default=None, repr=False, compare=False)
    cleaner: "Fish | None" = field(default=None, repr=False, compare=False)
    cleaning_remaining: float = 0.0
    cleaning_ready_at: float = 0.0
    play_until: float = 0.0
    play_started: float = 0.0
    play_base_y: float = 0.0
    play_companion: "Fish | None" = field(default=None, repr=False, compare=False)
    play_target_y: float | None = None
    treasure_safe: bool = True
    treasure_ready_at: float = 0.0
    food_target: Food | None = field(default=None, repr=False, compare=False)
    sinking: bool = False
    sink_started_at: float = 0.0
    sink_start_y: float = 0.0
    friend_scores: dict = field(default_factory=dict, repr=False, compare=False)
    friend: "Fish | None" = field(default=None, repr=False, compare=False)
    sleep_style: str = "balanced"
    sleep_sensitivity: float = 0.4
    rest_started_at: float = 0.0
    contested_shelter: Shelter | None = None
    shelter_wait_until: float = 0.0
    avoided_shelter: Shelter | None = None
    shelter_avoid_until: float = 0.0
    fed_until: float = 0.0
    escape_shelter: Shelter | None = None
    escape_until: float = 0.0
    escape_hidden: bool = False
    hunt_lost_since: float | None = None
    escort: "Fish | None" = field(default=None, repr=False, compare=False)
    escort_until: float = 0.0
    escort_ready_at: float = 0.0
    cleaning_station: Shelter | None = None
    station_until: float = 0.0
    station_client: "Fish | None" = field(default=None, repr=False, compare=False)
    station_target: "Fish | None" = field(default=None, repr=False, compare=False)
    station_wait_until: float = 0.0
    treasure_recover_until: float = 0.0
    treasure_recover_spot: tuple | None = None
    territory: Shelter | None = None
    territory_until: float = 0.0
    species_ready_at: float = 0.0
    visitor_pause_until: float = 0.0
    pearl_target: Habitat | None = field(default=None, repr=False, compare=False)


class Aquarium:

    def __init__(self, width, height, rng=None, theme="day"):
        self.width, self.height = width, height
        self.rng = rng if rng is not None else random.Random()
        self.dusk = theme == "dusk"
        self.palette = DUSK_PALETTE if self.dusk else PALETTE
        self.population_limits = (4, 9) if self.dusk else (6, 14)
        self.speed_scale = 0.6 if self.dusk else 1.0
        self.activity_scale = 0.5 if self.dusk else 1.0
        self.sleep_limit = 3 if self.dusk else 2
        self.treasure_limit = 1
        self.bubble_limit = 8 if self.dusk else 24
        self.elapsed = 0.0
        self._glass_colors = None
        self._reflection_fish = None
        self._water_colors = {}
        self.fish = [self._spawn(self.rng.uniform(0, width - 2))
                     for _ in range(self.rng.randint(*self.population_limits))]
        self.bubbles = []
        self.treasures = []
        self.treasure_next_at = None
        self.treasure_ripples = []
        self.species_ripples = []
        self._species_next_at = 1.0
        self._replacement_count = 0
        self._non_shark_replacements = 0
        self._eaten_step = set()
        self._water_rows = {}
        self.current_x = self.current_y = 0.0
        self.current_target_x = self.current_target_y = 0.0
        self.current_next_at = 8.0
        self.food = [Food(self.rng.uniform(3, width - 4), self.rng.uniform(1, height / 2))
                     for _ in range(3 if self.dusk else 5)]
        self.food_limit = 5 if self.dusk else 8
        self.food_next_at = 5.0
        self.habitats = []
        self.visitors = []
        self.ink_clouds = []
        self.habitat_next_at = self.rng.uniform(45, 75)
        self.visitor_next_at = self.rng.uniform(45, 80)
        self.decorations = {}
        self.shelters = []
        self._decorate()
        for glyph in ("🐚", "🦪"):
            self._add_habitat(glyph)
        self._resolve_spacing()

    def _stamp(self, x, bottom, lines, color):
        for dy, line in enumerate(reversed(lines)):
            for dx, char in enumerate(line):
                if char != " " and 0 <= x + dx < self.width and 0 <= bottom - dy < self.height:
                    self.decorations[bottom - dy, x + dx] = (char, color)

    def _decorate(self):
        # independent, unevenly spaced rock and plant clusters, with several
        # silhouettes rather than a repeating plant-on-rock tile.
        x = self.rng.randint(1, 4)
        greens = ((61, 181, 135), (85, 205, 152), (48, 162, 155), (113, 192, 126))
        while x < self.width - 3:
            height = self.rng.randint(2, 6)
            color = self.rng.choice(greens)
            bend = self.rng.choice((-1, 1))
            kind = self.rng.randrange(3)
            for level in range(height):
                stem_x = x + (bend if level >= height // 2 else 0)
                y = self.height - 2 - level
                if level % 2:
                    stem = ('|', '(', ')')[kind]
                else:
                    stem = '|'
                self._stamp(stem_x, y, [stem], color)
                if level % 2 == kind % 2:
                    self._stamp(stem_x - 1, y, [self.rng.choice(("\\|/", " |/", "\\| "))], color)
            self.shelters.append(Shelter(x, self.height - 3, "seaweed"))
            x += self.rng.randint(5, 12) + (4 if self.dusk else 0)
        rocks = ((" .--. ", "/____\\"), (" _ ", "(_)"),
                 ("  __  ", " /  \\ ", "/_.o_\\"), ("/\\", "~~"),
                 (" .---. ", "(o___.)"))
        x = self.rng.randint(1, 6)
        while x < self.width - 7:
            color = self.rng.choice(((126, 157, 172), (156, 175, 177), (104, 151, 164)))
            rock = self.rng.choice(rocks)
            self._stamp(x, self.height - 2, rock, color)
            self.shelters.append(Shelter(x + max(map(len, rock)) // 2 - 1,
                                         self.height - 2, "rock"))
            # rest visibly on the upper surface, or shelter behind the rock.
            self.shelters.append(Shelter(x + max(map(len, rock)) // 2 - 1,
                                         self.height - 2 - len(rock), "perch"))
            x += self.rng.randint(10, 19) + (5 if self.dusk else 0)
        for x in range(self.width):
            color = self.rng.choice(((159, 185, 175), (184, 193, 169), (134, 161, 153)))
            self.decorations[self.height - 1, x] = (self.rng.choice("..,:`'   "), color)
            if (self.height - 2, x) not in self.decorations and self.rng.random() < 0.22:
                self.decorations[self.height - 2, x] = (self.rng.choice(".,:"), color)

    def _spawn(self, x, entering=False, exclude_shark=False):
        if exclude_shark:
            weights = NON_SHARK_WEIGHTS
        else:
            weights = FISH_WEIGHTS
        emoji, color = self.rng.choices(FISH, weights=weights, k=1)[0]
        if emoji in ('🪼', '🐙', '🦀', '🦞'):
            direction = self.rng.choice((-1, 1))
        else:
            direction = -1
        if entering:
            if direction == 1:
                x = -1
            else:
                x = self.width - 1
        fast_swimmer = self.rng.random() < (0.1 if self.dusk else 0.2)
        if fast_swimmer:
            speed = self.rng.uniform(5.6 * 0.9, 9.216 * 0.9 * MAX_SPEED_SCALE)
        else:
            speed = self.rng.uniform(1.6, 5.6 * 0.9 * MAX_SPEED_SCALE)
        speed *= self.speed_scale
        fish = Fish(emoji, color, x, self.rng.uniform(2, self.height - 8),
                    speed, self.rng.uniform(0, math.tau),
                    up_down=self.rng.uniform(0.15, 0.9) * (0.7 if self.dusk else 1),
                    aggressiveness=self.rng.uniform(0.04, 0.4) * self.activity_scale,
                    competition=self.rng.random(),
                    vertical_rate=self.rng.uniform(0.18, 0.4) * (0.7 if self.dusk else 1), current_speed=speed,
                    hide_ability=(self.rng.uniform(0.55, 1.0) if self.dusk
                                  else (0.0 if self.rng.random() < 0.2 else self.rng.random())),
                    hide_cooldown=self.rng.uniform(1, 5) if self.dusk else self.rng.uniform(3, 10),
                    direction=direction, fast_swimmer=fast_swimmer, curiosity=self.rng.random() * (0.6 if self.dusk else 1),
                    bubble_rate=(self.rng.uniform(0.06, 0.12)
                                 if emoji not in ("🪼", "🦈") and self.rng.random() < 0.65 else 0.0))

        if emoji in ("🦀", "🦞"):
            fish.y = self.height - 3
        fish.personal_space = self.rng.random()
        fish.bravery = self.rng.random()
        fish.sleep_style = self.rng.choices(("napper", "balanced", "deep"), weights=(0.3, 0.45, 0.25))[0]
        fish.sleep_sensitivity = {"napper": 0.85, "balanced": 0.4, "deep": 0.15}[fish.sleep_style]
        return fish

    def start_treasures(self, now):
        if self.treasure_next_at is None:
            self.treasure_next_at = now
            return self.advance_treasures(now)
        return False

    def advance_treasures(self, now):
        if self.treasure_next_at is None or now < self.treasure_next_at:
            return False
        # do not replace uncollected chests or run catch-up spawn loops.
        self.treasure_next_at = now + 15.0
        if len(self.treasures) >= self.treasure_limit:
            return False
        new_candidates = []
        for listed_x in range(2, self.width - 3):
            if all(((self.height - 2, listed_x + dx) not in self.decorations for dx in (0, 1))) and all((abs(listed_x - t.x) > 3 for t in self.treasures)):
                new_candidates.append((listed_x, self.height - 2))
        candidates = new_candidates
        if not candidates:
            return False
        x, y = self.rng.choice(candidates)
        self.treasures.append(Treasure(x, y))
        self._assign_treasure_claims()
        return True

    def _treasure_eligible(self, fish):
        shark = fish.emoji == "🦈"
        return not (fish.rest_remaining > 0 or (fish.curiosity <= 0 and not shark)
                    or fish.partner is not None or (fish.hunt_target is not None and not shark)
                    or fish.flee_remaining > 0 or fish.cleaning_target is not None
                    or fish.play_until > self.elapsed or fish.sinking
                    or fish.cleaning_station is not None or fish.station_target is not None
                    or fish.escape_shelter is not None or fish.treasure_recover_until > self.elapsed
                    or (not fish.treasure_safe and not shark) or fish.energy < 0.25
                    or fish.treasure_meals >= 2 or fish.treasure_laps_remaining > 0)

    def _assign_treasure_claims(self):
        if not self.treasures:
            for fish in self.fish:
                fish.treasure_target = None
            return
        new_eligible = []
        for listed_fish in self.fish:
            if self._treasure_eligible(listed_fish):
                new_eligible.append(listed_fish)
        eligible = new_eligible
        new_eligible_ids = set()
        for listed_fish in eligible:
            new_eligible_ids.add(id(listed_fish))
        eligible_ids = new_eligible_ids
        claimed = set()
        for fish in self.fish:
            target = fish.treasure_target
            if target is None:
                continue
            if (id(fish) not in eligible_ids or not any(t is target for t in self.treasures)
                    or id(target) in claimed
                    or (fish.emoji != "🦈" and fish.direction * (target.x - fish.x) < -0.6)):
                fish.treasure_target = None
            else:
                claimed.add(id(target))
        for target in self.treasures:
            if id(target) in claimed:
                continue
            new_sharks = []
            for listed_fish in eligible:
                if listed_fish.emoji == '🦈' and listed_fish.treasure_target is None:
                    new_sharks.append(listed_fish)
            sharks = new_sharks
            winner = None
            if sharks:
                winner = min(sharks, key=lambda fish:
                             ((fish.x - target.x) ** 2 + (self.fish_row(fish) - target.y) ** 2)
                             / (0.1 + fish.curiosity))
            else:
                candidates = []
                for fish in eligible:
                    if fish.treasure_target is not None:
                        continue
                    dx = fish.direction * (target.x - fish.x)
                    distance = math.hypot(dx, (self.fish_row(fish) - target.y) * 1.2)
                    if dx >= 0 and distance < 8 + fish.curiosity * 30:
                        candidates.append((fish.curiosity / (1 + distance), fish))
                if candidates:
                    winner = max(candidates, key=lambda item: item[0])[1]
            if winner is not None:
                row = self.fish_row(winner)
                self._clear_intentions(winner)
                winner.hunt_target = None
                winner.hunt_lost_since = None
                winner.y = row
                winner.treasure_target = target
                winner.treasure_ready_at = (
                    self.elapsed + (1 - winner.bravery) * self.rng.uniform(0.4, 1.4)
                    if winner.emoji != "🦈" and winner.bravery < 0.45 else self.elapsed)
                claimed.add(id(target))

    def _update_burst(self, fish, dt):
        fish.burst_remaining = max(0.0, fish.burst_remaining - dt)
        rate = fish.aggressiveness * (0.3 if fish.emoji == "🦈" and self.elapsed < fish.fed_until
                                       and fish.treasure_target is None else 1)
        if fish.energy > 0.25 and fish.burst_remaining == 0 and self.rng.random() < -math.expm1(-rate * dt):
            fish.burst_remaining = self.rng.uniform(0.25, 0.55)

    def _treasure_drive(self, fish, dt, assign=True):
        if assign:
            self._assign_treasure_claims()
        target = fish.treasure_target
        if target is None:
            return False
        if self.elapsed < fish.treasure_ready_at:
            fish.current_speed = 0
            return True
        self._update_burst(fish, dt)
        target_speed = fish.speed * self._energy_pace(fish) * (2.1 if fish.burst_remaining > 0 else 1.0)
        fish.current_speed += (target_speed - fish.current_speed) * (1 - math.exp(-dt * 10))
        if fish.emoji == '🦈':
            if target.x >= fish.x:
                heading = 1
            else:
                heading = -1
        else:
            heading = fish.direction
        dx, dy = max(0.0, heading * (target.x - fish.x)), target.y - fish.y
        distance = math.hypot(dx, dy)
        if distance > 0:
            travel = min(distance, fish.current_speed * dt)
            fish.x += heading * dx / distance * travel
            vertical = dy / distance * travel
            fish.y += max(-1.8 * self.speed_scale * dt, min(1.8 * self.speed_scale * dt, vertical))
        return True

    def _collect_treasures(self):
        if not self.treasures:
            self.treasure_ripples = [r for r in self.treasure_ripples if self.elapsed - r[2] < 0.6]
            return
        for fish in self.fish:
            target = fish.treasure_target
            if target is None:
                continue
            if fish.treasure_meals >= 2:
                fish.treasure_target = None
                continue
            if not any(t is target for t in self.treasures):
                fish.treasure_target = None
                continue
            if abs(fish.x - target.x) < 0.6 and abs(self.fish_row(fish) - target.y) <= 1:
                self.treasures = [t for t in self.treasures if t is not target]
                fish.speed *= 1.25
                fish.current_speed *= 1.25
                fish.treasure_meals += 1
                fish.competition *= 2.0
                fish.aggressiveness *= 2.0
                fish.curiosity = min(1.0, fish.curiosity + 0.35)
                fish.immortal = True
                fish.treasure_laps_remaining = 2
                fish.treasure_partial_lap = True
                fish.treasure_target = None
                if fish.energy < 0.4:
                    fish.treasure_recover_until = self.elapsed + self.rng.uniform(1.5, 3)
                    fish.treasure_recover_spot = (fish.x, self.fish_row(fish))
                    fish.current_speed = 0.0
                self.treasure_ripples.append((target.x, target.y, self.elapsed))
        self.treasure_ripples = [r for r in self.treasure_ripples if self.elapsed - r[2] < 0.6]

    def _distance_squared(self, first, second):
        return ((first.x - second.x) ** 2
                + (self.fish_row(first) - self.fish_row(second)) ** 2)

    def _clear_intentions(self, fish):
        if fish.pearl_target is not None:
            fish.pearl_target.claimant = None
            fish.pearl_target = None
        self._leave_station(fish)
        fish.escape_shelter = None
        fish.escape_hidden = False
        fish.contested_shelter = None
        fish.escort = None
        fish.treasure_recover_until = 0.0
        fish.treasure_recover_spot = None
        if fish.cleaning_target is not None:
            self._stop_cleaning(fish)
        if fish.cleaner is not None:
            self._stop_cleaning(fish.cleaner)
        fish.school_leader = None
        fish.food_target = None
        fish.play_until = 0.0
        fish.hide_target = fish.treasure_target = fish.overtake_target = None
        fish.passing_row = None
        fish.lane_offset = fish.rest_remaining = 0.0

    def _species_turn(self):
        if self._replacement_count:
            self.fish.extend(self._spawn(self.width - 1, entering=True)
                             for _ in range(self._replacement_count))
            self._replacement_count = 0
        if self._non_shark_replacements:
            self.fish.extend(self._spawn(self.width - 1, entering=True, exclude_shark=True)
                             for _ in range(self._non_shark_replacements))
            self._non_shark_replacements = 0
        puffers, sharks, shrimp = [], [], []
        shrimp_count = 0
        for fish in self.fish:
            if fish.emoji == "🐡":
                puffers.append(fish)
            elif fish.emoji == "🦈":
                sharks.append(fish)
            elif fish.emoji == "🦐":
                shrimp_count += 1
                if fish.partner is None:
                    shrimp.append(fish)
        self._try_shark_exhaustion(sharks)
        for puffer in puffers:
            if puffer.rest_remaining > 0 or self.elapsed < puffer.defense_ready_at:
                continue
            new_nearby = []
            for listed_fish in self.fish:
                if listed_fish is not puffer and listed_fish.emoji not in ('🦈', '🐡') and (self._distance_squared(puffer, listed_fish) < 5 ** 2):
                    new_nearby.append(listed_fish)
            nearby = new_nearby
            if not nearby:
                continue
            self._defense_cost(puffer)
            self.species_ripples.append((puffer.x, self.fish_row(puffer), self.elapsed, (255, 221, 92)))
            for fish in nearby:
                self._defensive_injury(fish, recoil=True)
        for crab in self.fish:
            if (crab.emoji != "🦀" or crab.rest_remaining > 0
                    or self.elapsed < crab.defense_ready_at):
                continue
            new_nearby = []
            for listed_fish in self.fish:
                if listed_fish is not crab and listed_fish.emoji not in ('🦈', '🐡') and (not listed_fish.sinking) and (not self._hidden(listed_fish)) and (self._distance_squared(crab, listed_fish) < 5 ** 2):
                    new_nearby.append(listed_fish)
            nearby = new_nearby
            if nearby and self.rng.random() < 0.08 * self.activity_scale:
                victim = self.rng.choice(nearby)
                self._defense_cost(crab)
                self._defensive_injury(victim, recoil=False)
                self.species_ripples.append((crab.x, self.fish_row(crab), self.elapsed, (255, 156, 65)))
        for shark in sharks:
            if (shark.sinking or shark.hunt_target is not None or shark.rest_remaining > 0
                    or shark.energy < 0.3 or self.elapsed < shark.fed_until
                    or shark.treasure_target is not None):
                continue
            if self.rng.random() >= 0.025 * self.activity_scale:
                continue
            new_prey = []
            for listed_fish in self.fish:
                if listed_fish.emoji not in ('🦈', '🐡', '🐬') and listed_fish.partner is None and (not self._hidden(listed_fish)) and (0 <= listed_fish.x < self.width - 1):
                    new_prey.append(listed_fish)
            prey = new_prey
            if prey:
                self._clear_intentions(shark)
                shark.hunt_target = min(prey, key=lambda fish: self._distance_squared(shark, fish))
                shark.hunt_lost_since = None
                shark.hunt_remaining = 8.0
        # one pairing roll per turn, only when more than two shrimp are present.
        if shrimp_count > 2 and len(shrimp) >= 2 and self.rng.random() < 0.15:
            first, second = self.rng.sample(shrimp, 2)
            for fish in (first, second):
                self._clear_intentions(fish)
            first.partner, second.partner = second, first
            for member in (first, second):
                member.energy = min(1.0, member.energy + 0.15)
                member.pair_met = False
                member.pair_wants_rest = False
                member.pair_dance_until = 0.0
            self._plan_pair_meeting(first, second)
            # pair immunity begins immediately, including the rendezvous.
            for shark in sharks:
                if shark.hunt_target is first or shark.hunt_target is second:
                    shark.hunt_target = None
        self._ecology_turn()
        self._resident_turn()

    def _defense_cost(self, fish):
        fish.defense_ready_at = self.elapsed + 10
        fish.speed = max(0.6 * self.speed_scale, fish.speed * 0.96)
        fish.up_down *= 0.9
        fish.hide_ability = min(1.0, fish.hide_ability + 0.12)
        fish.hide_cooldown = 0
        fish.energy = max(0.0, fish.energy - 0.12)

    def _defensive_injury(self, fish, recoil):
        self._clear_intentions(fish)
        if recoil:
            angle = self.rng.uniform(0, math.tau)
            fish.flee_x, fish.flee_y = math.cos(angle), math.sin(angle)
            fish.flee_remaining = self.rng.uniform(0.7, 1.2)
        for attr in self.rng.sample(("speed", "up_down", "aggressiveness",
                                     "competition", "curiosity"), self.rng.randint(2, 4)):
            fish.injury_baseline[attr] = max(fish.injury_baseline.get(attr, 0), getattr(fish, attr))
            value = getattr(fish, attr) * self.rng.uniform(0.75, 0.95)
            setattr(fish, attr, max(0.6 * self.speed_scale, value) if attr == "speed" else value)
        if fish.partner is not None:
            partner = fish.partner
            self._clear_intentions(partner)
            if recoil:
                partner.flee_x, partner.flee_y = fish.flee_x, fish.flee_y
                partner.flee_remaining = fish.flee_remaining
            for attr in ("speed", "up_down", "aggressiveness", "competition", "curiosity"):
                partner.injury_baseline[attr] = max(partner.injury_baseline.get(attr, 0), getattr(partner, attr))
                setattr(partner, attr, getattr(fish, attr))
            # a bite interrupts the pair too, but never adds a recoil movement.
            self._plan_pair_meeting(fish, partner)

    def _try_shark_exhaustion(self, sharks):
        # roll once per species turn, never once per rendered frame.
        if len(sharks) < 3 or any(shark.sinking for shark in sharks):
            return
        new_candidates = []
        for listed_shark in sharks:
            if 0 <= listed_shark.x < self.width - 1:
                new_candidates.append(listed_shark)
        candidates = new_candidates
        if not candidates:
            return
        crowding = 2 ** min(len(sharks) - 3, 10)
        if len(sharks) > 4:
            group_chance = min(0.1, 0.002 * crowding / 4) * self.activity_scale
            if self.rng.random() < group_chance:
                for shark in sharks:
                    self._start_shark_exhaustion(shark)
                return
        weakest = min(candidates, key=lambda shark: shark.energy)
        chance = min(0.5, (0.015 + 0.04 * (1 - weakest.energy)) * crowding) * self.activity_scale
        if self.rng.random() < chance:
            self._start_shark_exhaustion(weakest)

    def _start_shark_exhaustion(self, shark):
        row = self.fish_row(shark)
        self._clear_intentions(shark)
        shark.hunt_target = None
        shark.energy = 0.0
        shark.up_down = 0.0
        shark.sinking = True
        shark.sink_started_at = self.elapsed
        shark.sink_start_y = shark.y = row

    def _sink_drive(self, fish):
        # absolute progress prevents spacing adjustments from trapping a sinking fish.
        fish.y = fish.sink_start_y + (self.elapsed - fish.sink_started_at) * 1.8
        fish.display_row = min(self.height - 2, max(1, round(fish.y)))
        fish.current_speed = 0.0
        if fish.y >= self.height - 1:
            self.species_ripples.append((fish.x, self.height - 4, self.elapsed, (195, 130, 240)))
            self._clear_intentions(fish)
            self.fish = [other for other in self.fish if other is not fish]
            self._eaten_step.add(id(fish))
            self._non_shark_replacements += 1
        return True

    def _swim_to(self, fish, x, y, speed, dt):
        dx, dy = x - fish.x, y - fish.y
        distance = math.hypot(dx, dy)
        travel = min(distance, speed * dt)
        if distance:
            fish.x += dx / distance * travel
            fish.y += dy / distance * travel
        fish.display_row = max(1, min(self.height - 2, round(fish.y)))
        fish.current_speed = speed if distance > 0.3 else 0.0
        return distance - travel < 0.3

    def _plan_pair_meeting(self, first, second):
        new_others = []
        for listed_other in self.fish:
            if listed_other is not first and listed_other is not second:
                new_others.append((listed_other.x, self.fish_row(listed_other)))
        others = new_others
        others.extend(other.pair_spot for other in self.fish
                      if other is not first and other is not second and other.partner is not None
                      and other.pair_spot is not None and other.pair_stage != "journey")
        center = (first.x * second.speed + second.x * first.speed) / max(0.1, first.speed + second.speed)
        center_y = (self.fish_row(first) + self.fish_row(second)) / 2
        candidates = []
        for attempt in range(24):
            if attempt < 12:
                x = max(3, min(self.width - 6, round(center - 1.5) + self.rng.randint(-7, 7)))
                y = max(2, min(self.height - 8, round(center_y) + self.rng.randint(-3, 3)))
            else:
                x = self.rng.randint(3, max(3, self.width - 6))
                y = self.rng.randint(2, max(2, self.height - 8))
            if all(abs(row - y) > 1 or (abs(col - x) > 2 and abs(col - x - 3) > 2)
                   for col, row in others):
                candidates.append((x, y))
        if not candidates:
            candidates = [(max(3, min(self.width - 6, round(center - 1.5))),
                           max(2, min(self.height - 8, round(center_y))))]
        def cost(point):
            x, y = point
            return max(math.hypot(first.x - x, self.fish_row(first) - y) / max(0.1, first.speed),
                       math.hypot(second.x - x - 3, self.fish_row(second) - y) / max(0.1, second.speed))
        x, y = min(candidates, key=cost)
        left, right = sorted((first, second), key=lambda fish: fish.x)
        left.pair_spot, right.pair_spot = (x, y), (x + 3, y)
        for member in (first, second):
            member.pair_stage = "meeting"
            member.pair_progress_at = self.elapsed
            member.pair_best_gap = float("inf")
            member.pair_wait_started = None
            member.pair_moved_at = -1.0

    def _check_pair_meeting(self, first, second):
        # normalize even legacy/fractional targets before spacing rounds their cells.
        left, right = sorted((first, second), key=lambda fish: fish.pair_spot[0])
        x, y = round(left.pair_spot[0]), round(left.pair_spot[1])
        left.pair_spot, right.pair_spot = (x, y), (x + 3, y)
        gap = sum(math.hypot(member.x - member.pair_spot[0], member.y - member.pair_spot[1])
                  for member in (first, second))
        if gap < first.pair_best_gap - 0.15:
            for member in (first, second):
                member.pair_best_gap = gap
                member.pair_progress_at = self.elapsed
        elif self.elapsed - first.pair_progress_at >= 3:
            self._plan_pair_meeting(first, second)

    def _pair_journey(self, first, second, dt):
        # move both exactly once per simulation step; spacing cannot stretch a pair
        # into two independent swimmers continually resetting to a blocked row.
        if first.pair_moved_at == self.elapsed:
            return
        left, right = sorted((first, second), key=lambda fish: fish.x)
        target_row = round(first.pair_spot[1])
        new_others = []
        for listed_other in self.fish:
            if listed_other is not first and listed_other is not second:
                new_others.append((listed_other.x, self.fish_row(listed_other)))
        others = new_others
        new_corridor = []
        for (listed_x, listed_y) in others:
            if left.x - 7 < listed_x < right.x + 3:
                new_corridor.append((listed_x, listed_y))
        corridor = new_corridor
        if self.elapsed >= first.pair_lane_next_at:
            if any(abs(y - target_row) <= 1 for _, y in corridor):
                rows = sorted(range(1, max(2, self.height - 6)), key=lambda y: abs(y - target_row))
                target_row = next((row for row in rows
                                   if all(abs(y - row) > 1 for _, y in corridor)), target_row)
                for member in (first, second):
                    member.pair_spot = (member.pair_spot[0], target_row)
            first.pair_lane_next_at = second.pair_lane_next_at = self.elapsed + 0.5
        speed = min(first.speed, second.speed)
        blocked = any(left.x - 4 < x < right.x + 2
                      and (abs(y - self.fish_row(first)) <= 1 or abs(y - self.fish_row(second)) <= 1)
                      for x, y in corridor)
        if blocked:
            pace = 0.0
        else:
            pace = speed
        for member in (first, second):
            member.y += max(-1.2 * dt, min(1.2 * dt, target_row - member.y))
            member.display_row = max(1, min(self.height - 2, round(member.y)))
            member.x -= pace * dt
            member.current_speed = pace
            member.pair_moved_at = self.elapsed
        # restore a safe, close formation gradually after a collision adjustment.
        error = (left.x + 3) - right.x
        right.x += max(-speed * 0.35 * dt, min(speed * 0.35 * dt, error))

    def _settle_pair(self, fish):
        partner = fish.partner
        if fish.pair_wants_rest:
            if self._sleep_slots(exclude=(fish, partner)) >= self.sleep_limit:
                fish.pair_stage = partner.pair_stage = "waiting"
                if fish.pair_wait_started is None:
                    fish.pair_wait_started = partner.pair_wait_started = self.elapsed
                fish.current_speed = partner.current_speed = 0.0
                return
            duration = self.rng.uniform(3, 6)
            for member in (fish, partner):
                member.pair_stage = "resting"
                member.pair_wait_started = None
                member.rest_remaining = duration
                member.hide_target = Shelter(*member.pair_spot, "perch")
                member.pair_wake_at = self.elapsed + duration
                member.current_speed = 0.0
        else:
            fish.pair_stage = partner.pair_stage = "journey"
            fish.pair_wait_started = partner.pair_wait_started = None
            fish.pair_moved_at = partner.pair_moved_at = self.elapsed

    def _pair_drive(self, fish, dt):
        partner = fish.partner
        if partner is None:
            return False
        if partner.partner is not fish or not any(other is partner for other in self.fish):
            fish.partner = None
            fish.pair_stage = ""
            fish.hide_target, fish.rest_remaining = None, 0.0
            return False
        if fish.pair_stage == "meeting":
            self._check_pair_meeting(fish, partner)
            x, y = fish.pair_spot
            # clear the partner's wide emoji horizontally before entering its
            # adjacent rows; diagonal approaches can otherwise be reset forever.
            if (abs(round(fish.x) - round(partner.x)) < 3
                    and abs(round(y) - self.fish_row(partner)) <= 1):
                self._swim_to(fish, x, fish.y, fish.speed, dt)
                arrived = math.hypot(fish.x - x, fish.y - y) < 0.3
            else:
                arrived = self._swim_to(fish, x, y, fish.speed, dt)
            if arrived:
                fish.x, fish.y = fish.pair_spot
                fish.display_row = round(fish.y)
                partner_arrived = math.hypot(partner.x - partner.pair_spot[0],
                                             partner.y - partner.pair_spot[1]) < 0.3
                if partner_arrived:
                    if not fish.pair_met:
                        for attr in ("speed", "up_down", "aggressiveness", "competition",
                                     "vertical_rate", "hide_ability", "curiosity", "bubble_rate", "energy"):
                            shared = (getattr(fish, attr) + getattr(partner, attr)) / 2
                            setattr(fish, attr, shared)
                            setattr(partner, attr, shared)
                        wants_rest = self.rng.random() < 0.1 + 0.85 * (1 - fish.energy)
                        dance = fish.energy > 0.35 and self.rng.random() < 0.15 + 0.4 * fish.energy
                        for member in (fish, partner):
                            member.pair_met = True
                            member.pair_wants_rest = wants_rest
                            member.direction = -1
                        if dance:
                            duration = self.rng.uniform(2, 3)
                            for member in (fish, partner):
                                member.pair_stage = "dancing"
                                member.pair_dance_started = self.elapsed
                                member.pair_dance_until = self.elapsed + duration
                                member.current_speed = 0.0
                            return True
                    self._settle_pair(fish)
        elif fish.pair_stage == "dancing":
            if self.elapsed >= fish.pair_dance_until:
                for member in (fish, partner):
                    member.x, member.y = member.pair_spot
                    member.display_row = round(member.y)
                self._settle_pair(fish)
            else:
                phase = (self.elapsed - fish.pair_dance_started) * math.tau / 1.6
                progress = (self.elapsed - fish.pair_dance_started) / (fish.pair_dance_until - fish.pair_dance_started)
                sway = math.sin(phase) * math.sin(math.pi * progress)
                if fish.pair_spot[0] < partner.pair_spot[0]:
                    side = -1
                else:
                    side = 1
                fish.x = fish.pair_spot[0] + 0.45 * sway
                fish.y = fish.pair_spot[1] + side * 0.8 * sway
                fish.display_row = max(1, min(self.height - 2, round(fish.y)))
                fish.current_speed = 0.0
        elif fish.pair_stage == "waiting":
            self._swim_to(fish, *fish.pair_spot, fish.speed, dt)
            if fish.pair_wait_started is not None and self.elapsed - fish.pair_wait_started >= 6:
                fish.pair_wants_rest = partner.pair_wants_rest = False
            self._settle_pair(fish)
        elif fish.pair_stage == "resting":
            fish.current_speed = 0
            fish.rest_remaining = max(0, fish.pair_wake_at - self.elapsed)
            if fish.rest_remaining == 0:
                for member in (fish, partner):
                    member.pair_stage = "journey"
                    member.hide_target = None
                    member.rest_remaining = 0.0
                    member.pair_moved_at = self.elapsed
        else:
            self._pair_journey(fish, partner, dt)
        return True

    def _species_drive(self, fish, dt):
        if fish.sinking:
            return self._sink_drive(fish)
        if self._escape_drive(fish, dt):
            return True
        if fish.flee_remaining > 0:
            fish.flee_remaining = max(0, fish.flee_remaining - dt)
            recoil_pace = max(4, fish.speed * (2 if fish.emoji == "🦑" else 1))
            fish.x = max(0, min(self.width - 2, fish.x + fish.flee_x * recoil_pace * dt))
            fish.y = max(1, min(self.height - 2, fish.y + fish.flee_y * 3 * dt))
            fish.display_row = round(fish.y)
            fish.current_speed = fish.speed
            return True
        if self._treasure_recovery_drive(fish):
            return True
        if self._pair_drive(fish, dt):
            return True
        if self._station_customer_drive(fish, dt) or self._station_drive(fish, dt):
            return True
        if self._cleaning_drive(fish, dt):
            return True
        if fish.emoji == "🐬" and self._dolphin_drive(fish, dt):
            return True
        prey = fish.hunt_target
        if prey is None:
            return False
        fish.hunt_remaining -= dt
        if (fish.hunt_remaining <= 0 or not any(other is prey for other in self.fish)
                or prey.partner is not None or self.elapsed < fish.fed_until):
            fish.hunt_target = None
            return False
        if self._hidden(prey):
            if fish.hunt_lost_since is None:
                fish.hunt_lost_since = self.elapsed
            fish.current_speed = 0
            if self.elapsed - fish.hunt_lost_since >= 1.2:
                fish.hunt_target = None
                fish.hunt_lost_since = None
            return True
        fish.hunt_lost_since = None
        self._swim_to(fish, prey.x, self.fish_row(prey), fish.speed * 2.4 * self._energy_pace(fish), dt)
        if (abs(fish.x - prey.x) < 3.2 and abs(self.fish_row(fish) - self.fish_row(prey)) <= 1):
            self.species_ripples.append((prey.x, self.fish_row(prey), self.elapsed, (255, 93, 97)))
            self._clear_intentions(prey)
            self.fish = [other for other in self.fish if other is not prey]
            self._replacement_count += 1
            self._eaten_step.add(id(prey))
            fish.speed *= 1.03
            fish.competition *= 1.05
            fish.aggressiveness *= 1.05
            fish.hunt_target = None
            fish.fed_until = self.elapsed + self.rng.uniform(12, 20)
        return True

    def _leave_station(self, fish):
        owner = fish.station_target
        if owner is not None:
            if owner.station_client is fish:
                owner.station_client = None
            if fish.cleaner is owner:
                self._stop_cleaning(owner)
            fish.station_target = None
        if fish.cleaning_station is not None:
            client = fish.station_client
            if client is not None:
                client.station_target = None
            fish.station_client = None
            if fish.cleaning_target is not None:
                self._stop_cleaning(fish)
            fish.cleaning_station = None

    def _wake_fish(self, fish):
        fish.rest_remaining = 0.0
        fish.hide_target = None
        fish.hide_cooldown = self.rng.uniform(5, 10)
        if fish.emoji == "🪼":
            fish.direction = self.rng.choice((-1, 1))

    def _social_life_turn(self, visible, alive):
        # scores hold references until pruning, so recycled object ids cannot
        # transfer an old friendship to a newly spawned fish.
        for fish in self.fish:
            fish.friend_scores = {identity: (other, score * 0.998)
                                  for identity, (other, score) in fish.friend_scores.items()
                                  if identity in alive}
            if fish.friend is not None and id(fish.friend) not in alive:
                fish.friend = None
        new_friendly = []
        for listed_fish in visible:
            if listed_fish.emoji not in ('🦈', '🐡'):
                new_friendly.append(listed_fish)
        friendly = new_friendly
        for index, first in enumerate(friendly):
            for second in friendly[index + 1:]:
                if self._distance_squared(first, second) > 8 ** 2:
                    continue
                shared_school = first.school_leader is not None and first.school_leader is second.school_leader
                shared_rest = first.rest_remaining > 0 and second.rest_remaining > 0
                familiar = first.friend is second or second.friend is first
                if shared_school or shared_rest or familiar:
                    for fish, other in ((first, second), (second, first)):
                        previous = fish.friend_scores.get(id(other), (other, 0))[1]
                        fish.friend_scores[id(other)] = (other, min(20, previous + 1))
        for fish in friendly:
            best = max(fish.friend_scores.values(), key=lambda item: item[1], default=None)
            if best is not None and best[1] >= 6:
                fish.friend = best[0]
            elif fish.friend is not None and fish.friend_scores.get(id(fish.friend), (None, 0))[1] < 2:
                fish.friend = None
        # light sleepers may wake to a nearby rush, but not while being cleaned
        # or during the coordinated sleep of a shrimp pair.
        for fish in visible:
            if (fish.rest_remaining <= 0 or fish.partner is not None or fish.cleaner is not None
                    or self.elapsed - fish.rest_started_at < 1 or fish.sleep_sensitivity <= 0.5):
                continue
            disturbed = any(other is not fish and other.rest_remaining <= 0
                            and other.current_speed > 3
                            and self._distance_squared(fish, other) < 4 ** 2 for other in visible)
            if disturbed and self.rng.random() < fish.sleep_sensitivity * 0.3:
                self._wake_fish(fish)
        new_dolphins = []
        for listed_fish in visible:
            if listed_fish.emoji in ('🐬', '🐢') and (not self._busy(listed_fish)):
                new_dolphins.append(listed_fish)
        dolphins = new_dolphins
        follower_counts = {}
        for fish in visible:
            escort = fish.escort
            if escort is not None:
                if (id(escort) not in alive or self.elapsed >= fish.escort_until or self._busy(fish)
                        or self._busy(escort) or escort.direction != fish.direction
                        or self._distance_squared(fish, escort) > 22 ** 2):
                    fish.escort = None
                    fish.escort_ready_at = self.elapsed + 6
                else:
                    follower_counts[id(escort)] = follower_counts.get(id(escort), 0) + 1
        for fish in visible:
            if (fish.emoji not in ("🐟", "🐠") or self._busy(fish) or fish.escort is not None
                    or fish.energy < 0.3 or self.elapsed < fish.escort_ready_at):
                continue
            new_choices = []
            for listed_dolphin in dolphins:
                if listed_dolphin.direction == fish.direction and follower_counts.get(id(listed_dolphin), 0) < 2 and (self._distance_squared(fish, listed_dolphin) < 14 ** 2):
                    new_choices.append(listed_dolphin)
            choices = new_choices
            if choices and self.rng.random() < 0.05 + 0.15 * (1 - fish.bravery):
                escort = min(choices, key=lambda dolphin: self._distance_squared(fish, dolphin))
                fish.escort = escort
                fish.escort_until = self.elapsed + self.rng.uniform(6, 12)
                fish.school_leader = None
                fish.overtake_target = None
                fish.passing_row = None
                follower_counts[id(escort)] = follower_counts.get(id(escort), 0) + 1
        self._station_turn(visible, alive)

    def _station_turn(self, visible, alive):
        stations = []
        for shrimp in visible:
            if shrimp.cleaning_station is not None:
                if (self.elapsed >= shrimp.station_until and shrimp.cleaning_target is None):
                    self._leave_station(shrimp)
                    shrimp.cleaning_ready_at = self.elapsed + 8
                else:
                    stations.append(shrimp)
        for shrimp in visible:
            if (len(stations) >= (1 if self.dusk else 2) or shrimp.emoji != "🦐"
                    or self._busy(shrimp) or self.elapsed < shrimp.cleaning_ready_at
                    or self.rng.random() >= 0.08 * self.activity_scale):
                continue
            new_spots = []
            for listed_spot in self.shelters:
                if listed_spot.kind in ('perch', 'coral') and 1 <= shrimp.direction * (listed_spot.x - shrimp.x) <= 18 and (self._shelter_owner(shrimp, listed_spot) is None):
                    new_spots.append(listed_spot)
            spots = new_spots
            if spots:
                spot = min(spots, key=lambda spot: (shrimp.x - spot.x) ** 2 + (shrimp.y - spot.y) ** 2)
                self._clear_intentions(shrimp)
                shrimp.cleaning_station = spot
                shrimp.station_until = self.elapsed + self.rng.uniform(20, 30)
                stations.append(shrimp)
        for shrimp in stations:
            if self.elapsed < shrimp.cleaning_ready_at and shrimp.cleaning_target is None:
                continue
            client = shrimp.station_client
            if client is not None:
                if (id(client) not in alive or client.station_target is not shrimp
                        or (self.elapsed > client.station_wait_until and shrimp.cleaning_target is None)):
                    if client.station_target is shrimp:
                        client.station_target = None
                    shrimp.station_client = None
                continue
            new_clients = []
            for listed_fish in visible:
                if listed_fish.emoji not in ('🦈', '🐡') and listed_fish is not shrimp and listed_fish.injury_baseline and (not self._busy(listed_fish)) and (listed_fish.cleaner is None) and (listed_fish.station_target is None) and (listed_fish.direction * (shrimp.cleaning_station.x - 3 - listed_fish.x) >= 0) and ((listed_fish.x - shrimp.cleaning_station.x) ** 2 + (self.fish_row(listed_fish) - shrimp.cleaning_station.y) ** 2 < 18 ** 2):
                    new_clients.append(listed_fish)
            clients = new_clients
            if clients:
                client = min(clients, key=lambda fish: abs(fish.x - shrimp.cleaning_station.x))
                self._clear_intentions(client)
                client.station_target = shrimp
                client.station_wait_until = self.elapsed + 14
                shrimp.station_client = client

    def _station_customer_drive(self, fish, dt):
        owner = fish.station_target
        if owner is None or fish.cleaner is not None:
            return False
        if (not any(other is owner for other in self.fish) or owner.cleaning_station is None
                or owner.station_client is not fish or self.elapsed > fish.station_wait_until):
            self._leave_station(fish)
            return False
        spot = owner.cleaning_station
        x = max(1, spot.x - 3)
        if self._swim_to(fish, x, spot.y, min(2, fish.speed * 0.8), dt):
            fish.current_speed = 0.0
            if (math.hypot(owner.x - spot.x, owner.y - spot.y) < 0.4
                    and self._sleep_slots(exclude=(fish,)) < self.sleep_limit):
                fish.x, fish.y = x, spot.y
                fish.hide_target = Shelter(x, spot.y, "perch")
                fish.rest_remaining = 3.2
                fish.rest_started_at = self.elapsed
                fish.cleaner = owner
                owner.cleaning_target = fish
                owner.cleaning_remaining = 2.5
        return True

    def _station_drive(self, shrimp, dt):
        spot = shrimp.cleaning_station
        if spot is None or shrimp.cleaning_target is not None:
            return False
        if self.elapsed >= shrimp.station_until:
            self._leave_station(shrimp)
            shrimp.cleaning_ready_at = self.elapsed + 8
            return False
        self._swim_to(shrimp, spot.x, spot.y, min(2, shrimp.speed * 0.8), dt)
        return True

    def _shelter_owner(self, fish, spot):
        for other in self.fish:
            if other is fish:
                continue
            reserved = other.hide_target or other.cleaning_station or other.territory or other.escape_shelter
            if (reserved is not None and abs(spot.x - reserved.x) <= 2
                    and abs(spot.y - reserved.y) <= 1):
                return other
        return None

    def _shelter_score(self, fish, spot):
        score = math.hypot(fish.x - spot.x, (fish.y - spot.y) * 2)
        score *= 0.3 if spot is fish.favorite_shelter else 1
        score *= 0.7 if spot.kind == "perch" and fish.hide_ability < 0.65 else 1
        friend = fish.friend
        if friend is not None and friend.rest_remaining > 0:
            nearby = math.hypot(spot.x - friend.x, (spot.y - self.fish_row(friend)) * 2)
            score *= 0.7 if 3 <= nearby <= 9 else 1
        return score

    def _seek_escape(self, fish):
        reach = min(16, fish.speed * 1.8 * self._energy_pace(fish) * 6.5)
        vertical_reach = min(6, 7 * 1.2 * self.speed_scale - 0.4)
        new_candidates = []
        for listed_spot in self.shelters:
            if listed_spot.kind in ('rock', 'seaweed', 'shell', 'coral') and self._shelter_available(listed_spot, fish) and (0 <= fish.direction * (listed_spot.x - fish.x) <= reach) and (abs(listed_spot.y - self.fish_row(fish)) <= vertical_reach) and (self._shelter_owner(fish, listed_spot) is None):
                new_candidates.append(listed_spot)
        candidates = new_candidates
        if not candidates:
            return False
        spot = min(candidates, key=lambda spot: self._shelter_score(fish, spot))
        fish.y = self.fish_row(fish)
        fish.escape_shelter = fish.hide_target = spot
        fish.escape_until = self.elapsed + 7
        fish.escape_hidden = False
        fish.flee_remaining = 0
        return True

    def _escape_drive(self, fish, dt):
        spot = fish.escape_shelter
        if spot is None:
            return False
        if self.elapsed >= fish.escape_until:
            fish.escape_shelter = fish.hide_target = None
            fish.escape_hidden = False
            fish.hide_cooldown = max(fish.hide_cooldown, 4)
            return False
        if fish.escape_hidden:
            fish.x, fish.y = spot.x, spot.y
            fish.display_row = round(spot.y)
            fish.current_speed = 0
            return True
        dx = max(0, fish.direction * (spot.x - fish.x))
        dy = spot.y - fish.y
        fish.current_speed = fish.speed * 1.8 * self._energy_pace(fish)
        fish.x += fish.direction * min(dx, fish.current_speed * dt)
        fish.y += math.copysign(min(abs(dy), 1.2 * self.speed_scale * dt), dy)
        fish.display_row = max(1, min(self.height - 2, round(fish.y)))
        if abs(fish.x - spot.x) < 0.4 and abs(fish.y - spot.y) < 0.3:
            fish.x, fish.y = spot.x, spot.y
            fish.escape_hidden = True
            fish.escape_until = self.elapsed + 3
            fish.current_speed = 0
        return True

    def _treasure_recovery_drive(self, fish):
        if fish.treasure_recover_until <= self.elapsed or fish.treasure_recover_spot is None:
            fish.treasure_recover_spot = None
            return False
        fish.x, fish.y = fish.treasure_recover_spot
        fish.display_row = max(1, min(self.height - 2, round(fish.y)))
        fish.current_speed = 0
        return True

    def _sleep_slots(self, exclude=()):
        new_excluded = set()
        for listed_fish in exclude:
            new_excluded.add(id(listed_fish))
        excluded = new_excluded
        groups = set()
        for fish in self.fish:
            if fish.rest_remaining <= 0 or id(fish) in excluded:
                continue
            if fish.partner is not None:
                group = min(id(fish), id(fish.partner))
            else:
                group = id(fish)
            groups.add(group)
        return len(groups)

    def _busy(self, fish):
        return (fish.sinking or fish.rest_remaining > 0 or fish.hide_target is not None
                or fish.partner is not None or fish.hunt_target is not None
                or fish.flee_remaining > 0 or fish.cleaning_target is not None
                or fish.play_until > self.elapsed or fish.treasure_target is not None
                or fish.cleaning_station is not None or fish.station_target is not None
                or fish.escape_shelter is not None or fish.treasure_recover_until > self.elapsed
                or fish.contested_shelter is not None or fish.pearl_target is not None)

    def _stop_cleaning(self, shrimp):
        client = shrimp.cleaning_target
        if client is not None and client.cleaner is shrimp:
            client.cleaner = None
        if client is not None and client.station_target is shrimp:
            client.station_target = None
        if shrimp.station_client is client:
            shrimp.station_client = None
        shrimp.cleaning_target = None
        shrimp.cleaning_remaining = 0.0
        shrimp.cleaning_ready_at = self.elapsed + 10.0

    def _ecology_turn(self):
        new_alive = set()
        for listed_fish in self.fish:
            new_alive.add(id(listed_fish))
        alive = new_alive
        new_visible = []
        for listed_fish in self.fish:
            if 0 <= listed_fish.x < self.width - 1:
                new_visible.append(listed_fish)
        visible = new_visible
        new_sharks = []
        for listed_fish in visible:
            if listed_fish.emoji == '🦈' and (not listed_fish.sinking) and (self.elapsed >= listed_fish.fed_until) and (listed_fish.treasure_target is None):
                new_sharks.append(listed_fish)
        sharks = new_sharks
        ordinary = []
        for fish in self.fish:
            if (fish.school_leader is not None
                    and (self.elapsed >= fish.school_until or id(fish.school_leader) not in alive
                         or self._busy(fish) or self._busy(fish.school_leader))):
                fish.school_leader = None
            fish.treasure_safe = (fish.bravery >= 0.45 or not any(
                self._distance_squared(fish, shark) < 12 ** 2 for shark in sharks))
            fish.avoidance_lane, fish.avoidance_pace = 0.0, 1.0
            if fish.personal_space > 0 and not self._busy(fish):
                radius = 3.0 + fish.personal_space * 4
                distance2 = radius * radius
                nearest = None
                for other in visible:
                    if other is not fish:
                        candidate = self._distance_squared(fish, other)
                        if candidate < distance2:
                            nearest, distance2 = other, candidate
                if nearest is not None:
                    away = self.fish_row(fish) - self.fish_row(nearest)
                    if away == 0:
                        if fish.phase < math.pi:
                            sign = 1
                        else:
                            sign = -1
                    else:
                        sign = math.copysign(1, away)
                    fish.avoidance_lane = sign * fish.personal_space * 0.7
                    if fish.direction * (nearest.x - fish.x) > 0:
                        fish.avoidance_pace = 1 - fish.personal_space * 0.08
            if (fish.emoji not in ("🦈", "🐡", "🐬") and fish.partner is None
                    and fish.escape_shelter is None and fish.rest_remaining <= 0
                    and self.elapsed >= fish.alert_ready_at):
                new_approaching = []
                for listed_shark in sharks:
                    if listed_shark.hunt_target is not None or listed_shark.direction * (fish.x - listed_shark.x) > 0:
                        new_approaching.append(listed_shark)
                approaching = new_approaching
                if approaching:
                    shark = min(approaching, key=lambda other: self._distance_squared(fish, other))
                    radius = 5 + (1 - fish.bravery) * 7
                    if any(t.emoji == "🐢" and self._distance_squared(t, fish) < 8 ** 2 for t in visible):
                        radius *= 0.8
                    if self._distance_squared(fish, shark) < radius ** 2:
                        self._clear_intentions(fish)
                        dx = fish.x - shark.x
                        dy = self.fish_row(fish) - self.fish_row(shark)
                        norm = math.hypot(dx, dy) or 1
                        fish.flee_x = dx / norm
                        fish.flee_y = dy / norm if dy else (1 if fish.phase < math.pi else -1) * 0.5
                        fish.flee_remaining = 0.8 + (1 - fish.bravery) * 0.5
                        fish.alert_ready_at = self.elapsed + 3
                        self._seek_escape(fish)
            if fish.emoji in ("🐠", "🐟") and not self._busy(fish) and fish.energy > 0.35:
                ordinary.append(fish)
        new_candidates = []
        for listed_fish in ordinary:
            if listed_fish.school_leader is None:
                new_candidates.append(listed_fish)
        candidates = new_candidates
        if len(candidates) >= 2 and self.rng.random() < 0.12 * self.activity_scale:
            leader = self.rng.choice(candidates)
            new_members = []
            for listed_fish in candidates:
                if listed_fish is not leader and listed_fish.direction == leader.direction and (self._distance_squared(listed_fish, leader) < 18 ** 2) and (0.65 <= listed_fish.speed / leader.speed <= 1.5):
                    new_members.append(listed_fish)
            members = new_members
            if members:
                leader = max([leader, *members], key=lambda fish: fish.direction * fish.x)
                members = [fish for fish in candidates if fish is not leader
                           and fish.direction == leader.direction
                           and self._distance_squared(fish, leader) < 18 ** 2
                           and 0.65 <= fish.speed / leader.speed <= 1.5][:3]
                until = self.elapsed + self.rng.uniform(8, 16)
                for slot, member in enumerate([leader, *members]):
                    member.school_leader = leader
                    member.school_slot = slot
                    member.school_until = until
                    member.overtake_target = None
                    member.passing_row = None
        # a cleaner chooses an injured, already-resting client; one per client.
        for shrimp in visible:
            if (shrimp.emoji != "🦐" or self._busy(shrimp)
                    or self.elapsed < shrimp.cleaning_ready_at or self.rng.random() >= 0.25):
                continue
            new_clients = []
            for listed_fish in visible:
                if listed_fish is not shrimp and listed_fish.emoji not in ('🦈', '🐡') and (listed_fish.partner is None) and (listed_fish.rest_remaining > 1.5) and listed_fish.injury_baseline and (listed_fish.cleaner is None) and (self._distance_squared(shrimp, listed_fish) < 16 ** 2) and (shrimp.direction * (listed_fish.x - shrimp.x) >= 0):
                    new_clients.append(listed_fish)
            clients = new_clients
            if clients:
                client = min(clients, key=lambda fish: self._distance_squared(shrimp, fish))
                shrimp.cleaning_target, client.cleaner = client, shrimp
                shrimp.cleaning_remaining = 2.5
                shrimp.school_leader = None
        for dolphin in visible:
            if (dolphin.emoji != "🐬" or self._busy(dolphin) or dolphin.energy < 0.5
                    or self.rng.random() >= 0.08 * self.activity_scale):
                continue
            new_companions = []
            for listed_fish in visible:
                if listed_fish is not dolphin and listed_fish.emoji == '🐬' and (listed_fish.direction == dolphin.direction) and (self._distance_squared(dolphin, listed_fish) < 20 ** 2):
                    new_companions.append(listed_fish)
            companions = new_companions
            dolphin.play_companion = (min(companions, key=lambda fish: self._distance_squared(dolphin, fish))
                                       if companions else None)
            bubble = min(self.bubbles, key=lambda bubble:
                         (bubble.x - dolphin.x) ** 2 + (bubble.y - dolphin.y) ** 2, default=None)
            dolphin.play_target_y = bubble.y if bubble is not None and abs(bubble.x - dolphin.x) < 12 else None
            dolphin.play_started = self.elapsed
            dolphin.play_until = self.elapsed + self.rng.uniform(2.5, 4)
            dolphin.play_base_y = self.fish_row(dolphin)
            dolphin.y = dolphin.play_base_y
            dolphin.overtake_target = None
            dolphin.passing_row = None
        # food has one claimant, favoring hungry fish rather than treasure curiosity.
        claimed = set()
        for fish in self.fish:
            target = fish.food_target
            if target is not None:
                if (not any(item is target for item in self.food) or self._busy(fish)
                        or fish.energy >= 0.9 or id(target) in claimed):
                    fish.food_target = None
                else:
                    claimed.add(id(target))
        for food in self.food:
            if id(food) in claimed:
                continue
            new_hungry = []
            for listed_fish in visible:
                if listed_fish.food_target is None and (not self._busy(listed_fish)) and (listed_fish.energy < 0.8) and (listed_fish.emoji != '🪼') and (listed_fish.direction * (food.x - listed_fish.x) >= 0) and ((listed_fish.x - food.x) ** 2 + (self.fish_row(listed_fish) - food.y) ** 2 < 16 ** 2):
                    new_hungry.append(listed_fish)
            hungry = new_hungry
            if hungry:
                winner = min(hungry, key=lambda fish: fish.energy + abs(fish.x - food.x) / 30)
                winner.food_target = food
        self._social_life_turn(visible, alive)

    def _add_habitat(self, emoji, lifetime=float("inf")):
        # reuse clear floor cells; habitat count is bounded independently of fish.
        new_spots = []
        for listed_x in range(2, self.width - 3):
            if all(((self.height - 2, listed_x + dx) not in self.decorations for dx in (0, 1))) and all((abs(h.shelter.x - listed_x) >= 5 for h in self.habitats)):
                new_spots.append(listed_x)
        spots = new_spots
        if not spots:
            return None
        x = self.rng.choice(spots)
        shelter = Shelter(x, self.height - 3, "shell" if emoji == "🐚" else
                          "coral" if emoji == "🪸" else "perch")
        habitat = Habitat(shelter, emoji, self.elapsed + lifetime,
                          next_pearl_at=self.elapsed + self.rng.uniform(20, 35))
        self.habitats.append(habitat)
        if emoji != "🦪":
            habitat.pockets = (shelter,)
            if emoji == "🪸" and x + 4 < self.width - 2:
                habitat.pockets += (Shelter(x + 3, self.height - 3, "coral"),)
            self.shelters.extend(habitat.pockets)
        return habitat

    def _resident_turn(self):
        new_visible = []
        for listed_f in self.fish:
            if 0 <= listed_f.x < self.width - 1 and (not listed_f.sinking):
                new_visible.append(listed_f)
        visible = new_visible
        new_sharks = []
        for listed_f in visible:
            if listed_f.emoji == '🦈' and self.elapsed >= listed_f.fed_until:
                new_sharks.append(listed_f)
        sharks = new_sharks
        self.ink_clouds = [cloud for cloud in self.ink_clouds if cloud[2] > self.elapsed]
        if self.elapsed >= self.habitat_next_at:
            if sum(h.emoji == "🪸" for h in self.habitats) < (1 if self.dusk else 2):
                self._add_habitat("🪸", self.rng.uniform(50, 90))
            self.habitat_next_at = self.elapsed + self.rng.uniform(60, 100)
        for habitat in list(self.habitats):
            spot = habitat.shelter
            occupied = any(any(f.hide_target is pocket or f.escape_shelter is pocket
                               or f.cleaning_station is pocket or f.territory is pocket
                               for pocket in habitat.pockets) for f in self.fish)
            if self.elapsed >= habitat.expires_at and not occupied:
                self.habitats.remove(habitat)
                for fish in self.fish:
                    for attr in ("favorite_shelter", "contested_shelter", "avoided_shelter"):
                        if any(getattr(fish, attr) is pocket for pocket in habitat.pockets):
                            setattr(fish, attr, None)
                self.shelters = [s for s in self.shelters
                                 if not any(s is pocket for pocket in habitat.pockets)]
                continue
            if habitat.emoji == "🐚" and self.rng.random() < 0.04 and len(self.bubbles) < self.bubble_limit:
                self.bubbles.append(Bubble(spot.x, spot.y, 3.0, self.rng.uniform(0, math.tau)))
            if habitat.emoji == "🦪":
                new_particles = []
                for listed_p in self.food:
                    if abs(listed_p.x - spot.x) < 3 and listed_p.y > self.height - 6:
                        new_particles.append(listed_p)
                particles = new_particles
                if particles:
                    self.food.remove(particles[0])
                if self.elapsed >= habitat.next_pearl_at:
                    habitat.pearl_until = self.elapsed + 8
                    habitat.next_pearl_at = self.elapsed + self.rng.uniform(25, 40)
                claimant = habitat.claimant
                if claimant is not None:
                    if (not any(f is claimant for f in visible) or habitat.pearl_until <= self.elapsed
                            or claimant.pearl_target is not habitat or claimant.rest_remaining > 0
                            or claimant.treasure_target is not None or claimant.flee_remaining > 0
                            or claimant.escape_shelter is not None):
                        claimant.pearl_target = None
                        habitat.claimant = None
                if habitat.pearl_until > self.elapsed and habitat.claimant is None:
                    new_curious = []
                    for listed_f in visible:
                        if listed_f.curiosity > 0.4 and (not self._busy(listed_f)) and (abs(listed_f.x - spot.x) < 7) and (abs(self.fish_row(listed_f) - spot.y) < 4) and (listed_f.direction * (spot.x - listed_f.x) >= 0 or listed_f.emoji in ('🐙', '🦀', '🦞')):
                            new_curious.append(listed_f)
                    curious = new_curious
                    if curious:
                        winner = min(curious, key=lambda f: abs(f.x - spot.x))
                        habitat.claimant = winner
                        winner.pearl_target = habitat
        for visitor in self.visitors:
            if visitor.emoji == "🐋":
                for fish in visible:
                    if (fish.emoji in ("🐟", "🐠") and not self._busy(fish)
                            and abs(fish.x - visitor.x) < 8):
                        fish.visitor_pause_until = self.elapsed + 0.6
                continue
            for fish in visible:
                if abs(fish.x - visitor.x) < 6 and abs(self.fish_row(fish) - visitor.y) < 3:
                    if fish.rest_remaining > 0 and fish.sleep_style == "napper" and fish.partner is None:
                        self._wake_fish(fish)
                    if fish.school_leader is not None:
                        fish.school_until = self.elapsed
                        fish.school_leader = None
                    if fish.emoji == "🐬" and fish.play_until <= self.elapsed:
                        fish.play_started = self.elapsed
                        fish.play_until = self.elapsed + 2.5
                        fish.play_base_y = fish.y

        new_turtles = []
        for listed_f in visible:
            if listed_f.emoji == '🐢':
                new_turtles.append(listed_f)
        turtles = new_turtles
        for fish in visible:
            if any(t is not fish and self._distance_squared(t, fish) < 8 ** 2 for t in turtles):
                if fish.rest_remaining > 0:
                    fish.energy = min(1, fish.energy + 0.015)
                fish.avoidance_pace = max(0.9, fish.avoidance_pace)
            if (fish.emoji not in ("🐙", "🦑") or self.elapsed < fish.species_ready_at
                    or self._hidden(fish)):
                continue
            new_threats = []
            for listed_shark in sharks:
                if self._distance_squared(listed_shark, fish) < 9 ** 2:
                    new_threats.append(listed_shark)
            threats = new_threats
            if not threats:
                continue
            fish.species_ready_at = self.elapsed + 12
            if fish.emoji == "🐙":
                self.ink_clouds.append((fish.x, self.fish_row(fish), self.elapsed + 3))
                self.ink_clouds = self.ink_clouds[-4:]
                for shark in threats:
                    if shark.hunt_target is fish:
                        shark.hunt_target = None
                new_spots = []
                for listed_s in self.shelters:
                    if listed_s.kind in ('rock', 'seaweed', 'coral') and self._shelter_available(listed_s, fish):
                        new_spots.append(listed_s)
                spots = new_spots
                if spots:
                    fish.escape_shelter = min(spots, key=lambda s: (s.x - fish.x) ** 2 + (s.y - fish.y) ** 2)
                    fish.escape_until = self.elapsed + 7
            else:
                closest = min(threats, key=lambda s: self._distance_squared(s, fish))
                fish.flee_x = 1 if fish.x >= closest.x else -1
                fish.flee_y = -0.4
                fish.flee_remaining = 0.8
                fish.energy = max(0, fish.energy - 0.1)
                for other in visible:
                    if other is not fish and self._distance_squared(other, fish) < 4 ** 2:
                        other.vertical_cooldown = max(other.vertical_cooldown, 0.6)
                for bubble in self.bubbles:
                    if abs(bubble.x - fish.x) < 5 and abs(bubble.y - fish.y) < 3:
                        bubble.x = max(1, min(self.width - 2, bubble.x - fish.flee_x))

    def _shelter_available(self, spot, fish):
        if spot.kind == "shell" and fish.emoji not in ("🐟", "🐠", "🦐"):
            return False
        return not any(other is not fish and (other.hide_target is spot or other.escape_shelter is spot
                       or other.territory is spot) for other in self.fish)

    def _pearl_drive(self, fish, dt):
        habitat = fish.pearl_target
        if habitat is None:
            return False
        if (habitat.claimant is not fish or habitat.pearl_until <= self.elapsed
                or fish.treasure_target is not None):
            if habitat.claimant is fish:
                habitat.claimant = None
            fish.pearl_target = None
            return False
        spot = habitat.shelter
        if self._swim_to(fish, spot.x, spot.y, fish.speed * self._energy_pace(fish), dt):
            fish.energy = min(1, fish.energy + 0.15)
            for attr, baseline in fish.injury_baseline.items():
                value = getattr(fish, attr)
                setattr(fish, attr, value + max(0, baseline - value) * 0.15)
            habitat.pearl_until = 0
            habitat.claimant = None
            fish.pearl_target = None
            self.species_ripples.append((spot.x, spot.y, self.elapsed, (232, 221, 248)))
        return True

    def _bottom_drive(self, fish, dt):
        if fish.emoji not in ("🦀", "🦞") or fish.treasure_target is not None:
            return False
        if (fish.direction == -1 and fish.x < 0) or (fish.direction == 1 and fish.x > self.width - 2):
            self._repopulate([fish])
            return True
        pace = fish.speed * 0.45 * self._energy_pace(fish)
        fish.food_target = None
        floor = self.height - 3
        new_particles = []
        for listed_p in self.food:
            if listed_p.y >= self.height - 5:
                new_particles.append(listed_p)
        particles = new_particles
        if particles:
            target = min(particles, key=lambda p: abs(p.x - fish.x))
            self._swim_to(fish, target.x, floor, pace, dt)
            if abs(fish.x - target.x) < 1 and abs(fish.y - floor) < 1:
                self._eat_food(fish, target)
            return True
        if fish.emoji == "🦞":
            if fish.territory is None or self.elapsed >= fish.territory_until:
                new_spots = []
                for listed_s in self.shelters:
                    if listed_s.kind in ('rock', 'perch') and self._shelter_available(listed_s, fish):
                        new_spots.append(listed_s)
                spots = new_spots
                new_alternatives = []
                for listed_s in spots:
                    if listed_s is not fish.territory:
                        new_alternatives.append(listed_s)
                alternatives = new_alternatives
                fish.territory = self.rng.choice(alternatives or spots) if spots else None
                fish.territory_until = self.elapsed + self.rng.uniform(12, 22)
            if fish.territory is not None:
                spot = fish.territory
                self._swim_to(fish, spot.x, floor, pace, dt)
                for other in self.fish:
                    if other is not fish and other.emoji in ("🦀", "🦞") and abs(other.x - spot.x) < 4:
                        other.x += math.copysign(dt * 0.8, other.x - spot.x or 1)
                return True
        else:
            if self.elapsed >= fish.species_ready_at:
                fish.species_ready_at = self.elapsed + self.rng.uniform(12, 20)
                if len(self.food) < self.food_limit and self.rng.random() < 0.25:
                    self.food.append(Food(max(1, min(self.width - 2, fish.x + 2)), floor))
                for other in self.fish:
                    if (other.treasure_target is not None and other.bravery < 0.4
                            and self._distance_squared(other, fish) < 5 ** 2):
                        other.treasure_ready_at = self.elapsed + 0.8
        fish.x += fish.direction * pace * dt
        fish.y = floor
        fish.display_row = floor
        fish.current_speed = fish.speed
        if fish.x < -1 or fish.x > self.width - 1:
            self._repopulate([fish])
        return True

    def _update_visitors(self, dt):
        self.visitors = [v for v in self.visitors if self.elapsed < v.leaves_at
                         and -5 < v.x < self.width + 5]
        if self.elapsed >= self.visitor_next_at:
            if not self.visitors:
                glyph = self.rng.choice(("🦭", "🐋"))
                self.visitors.append(Visitor(glyph, self.width - 2, self.height / 3,
                                             self.elapsed + (22 if glyph == "🦭" else 30)))
            self.visitor_next_at = self.elapsed + self.rng.uniform(65, 110) * (1.5 if self.dusk else 1)
        for visitor in self.visitors:
            visitor.x -= (2 if visitor.emoji == "🦭" else 1.2) * self.speed_scale * dt
            if visitor.emoji == "🐋":
                self.current_target_x = -0.28 * self.speed_scale
                continue
            if self.bubbles:
                target = min(self.bubbles, key=lambda b: abs(b.x - visitor.x))
                visitor.x += max(-dt, min(dt, (target.x - visitor.x) * 0.25))
                visitor.y += max(-dt, min(dt, target.y - visitor.y))
                visitor.y = max(2, min(self.height - 6, visitor.y))
    def _ecosystem_sprites(self):
        for habitat in self.habitats:
            spot = habitat.shelter
            yield habitat.emoji, round(spot.x), self.height - 2, (182, 176, 215)
            if habitat.pearl_until > self.elapsed:
                yield "◦", round(spot.x), self.height - 4, (240, 229, 250)
        for visitor in self.visitors:
            # a background visitor yields its sprite to foreground residents.
            if not any(abs(f.x - visitor.x) < 3 and abs(self.fish_row(f) - visitor.y) < 2
                       and not self._hidden(f) for f in self.fish):
                yield visitor.emoji, round(visitor.x), round(visitor.y), (137, 183, 211)

    def _update_environment(self, dt):
        if self.elapsed >= self.current_next_at:
            if self.rng.random() < 0.7:
                if self.dusk:
                    strength = 0.6
                else:
                    strength = 1.0
            else:
                strength = 0.0
            self.current_target_x = self.rng.uniform(-0.24, 0.24) * strength
            self.current_target_y = self.rng.uniform(-0.06, 0.06) * strength
            self.current_next_at = self.elapsed + self.rng.uniform(12, 22)
        ease = 1 - math.exp(-dt * 0.8)
        self.current_x += (self.current_target_x - self.current_x) * ease
        self.current_y += (self.current_target_y - self.current_y) * ease
        if self.elapsed >= self.food_next_at:
            if len(self.food) < self.food_limit:
                self.food.append(Food(self.rng.uniform(3, self.width - 4), 0.5))
            self.food_next_at = self.elapsed + self.rng.uniform(6, 10) * (1.5 if self.dusk else 1)
        for food in self.food:
            food.age += dt
            food.x = max(1, min(self.width - 2, food.x + self.current_x * dt))
            food.y = min(self.height - 2.5, food.y + (0.5 + self.current_y) * dt)
        self.food = [food for food in self.food if food.y < self.height - 2 and food.age < 45]

    def _update_energy(self, fish, dt):
        if fish.rest_remaining > 0:
            fish.energy = min(1.0, fish.energy + 0.09 * dt)
        elif fish.treasure_recover_until > self.elapsed:
            fish.energy = min(1.0, fish.energy + 0.045 * dt)
        else:
            cost = (0.003 + (0.035 if fish.burst_remaining > 0 else 0)
                    + (0.05 if fish.hunt_target is not None else 0)
                    + (0.02 if (fish.flee_remaining > 0 or fish.play_until > self.elapsed
                                    or fish.pair_stage == "dancing"
                                    or (fish.escape_shelter is not None and not fish.escape_hidden)) else 0))
            fish.energy = max(0.0, fish.energy - cost * dt)

    @staticmethod
    def _energy_pace(fish):
        if fish.energy >= 0.35:
            return 1.0
        else:
            return 0.6 + 0.4 * fish.energy / 0.35

    def _cleaning_drive(self, shrimp, dt):
        client = shrimp.cleaning_target
        if client is None:
            return False
        if (not any(fish is client for fish in self.fish) or client.rest_remaining <= 0
                or shrimp.partner is not None):
            self._stop_cleaning(shrimp)
            return False
        if shrimp.direction == -1:
            side = 3
        else:
            side = -3
        if self._swim_to(shrimp, client.x + side, self.fish_row(client), shrimp.speed * 0.8, dt):
            shrimp.current_speed = 0
            client.rest_remaining = max(client.rest_remaining, shrimp.cleaning_remaining + dt + 0.2)
            shrimp.cleaning_remaining -= dt
            if shrimp.cleaning_remaining <= 0:
                for attr, baseline in list(client.injury_baseline.items()):
                    value = getattr(client, attr)
                    if value < baseline:
                        setattr(client, attr, min(baseline, value + (baseline - value) * 0.35))
                    else:
                        client.injury_baseline.pop(attr, None)
                client.energy = min(1, client.energy + 0.12)
                shrimp.energy = min(1, shrimp.energy + 0.08)
                self._stop_cleaning(shrimp)
        return True

    def _eat_food(self, fish, food):
        self.food = [item for item in self.food if item is not food]
        for resident in self.fish:
            if resident.food_target is food:
                resident.food_target = None
        fish.energy = min(1.0, fish.energy + 0.2)

    def _eat_contact_food(self, positions):
        if not self.food:
            return
        new_previous = {}
        for (listed_fish, listed_x, listed_y, listed__) in positions:
            new_previous[id(listed_fish)] = (listed_x, listed_y)
        previous = new_previous
        new_swimmers = []
        for listed_f in self.fish:
            if listed_f.rest_remaining <= 0 and (not listed_f.sinking) and (not self._hidden(listed_f)):
                new_swimmers.append(listed_f)
        swimmers = new_swimmers
        for food in tuple(self.food):
            for fish in swimmers:
                old_x, old_y = previous.get(id(fish), (fish.x, self.fish_row(fish)))
                x, y = fish.x, self.fish_row(fish)
                if old_x < 0 or old_x >= self.width - 1 or abs(x - old_x) > self.width / 2:
                    old_x, old_y = x, y
                # reject distant particles before swept contact math. the sweep
                # catches fast swimmers crossing a dot between simulation steps.
                if not (min(old_x, x) - 1 <= food.x <= max(old_x, x) + 2
                        and min(old_y, y) - 1 <= food.y <= max(old_y, y) + 1):
                    continue
                ax, ay = (old_x + 0.5 - food.x) / 1.2, (old_y - food.y) / 0.65
                dx, dy = (x - old_x) / 1.2, (y - old_y) / 0.65
                length = dx * dx + dy * dy
                if length:
                    t = max(0, min(1, -(ax * dx + ay * dy) / length))
                else:
                    t = 0
                if (ax + t * dx) ** 2 + (ay + t * dy) ** 2 <= 1:
                    self._eat_food(fish, food)
                    break

    def _food_drive(self, fish, dt):
        target = fish.food_target
        if target is None:
            return False
        if (not any(food is target for food in self.food)
                or fish.direction * (target.x - fish.x) < -0.6):
            fish.food_target = None
            return False
        dx, dy = max(0, fish.direction * (target.x - fish.x)), target.y - fish.y
        distance = math.hypot(dx, dy)
        travel = min(distance, fish.speed * self._energy_pace(fish) * dt)
        if distance:
            fish.x += fish.direction * dx / distance * travel
            vertical = dy / distance * travel
            fish.y += max(-0.9 * dt, min(0.9 * dt, vertical))
        fish.display_row = max(1, min(self.height - 2, round(fish.y)))
        if abs(fish.x - target.x) < 0.8 and abs(fish.y - target.y) < 0.8:
            self._eat_food(fish, target)
        return True

    def _dolphin_drive(self, fish, dt):
        if fish.play_until <= self.elapsed:
            return False
        duration = fish.play_until - fish.play_started
        progress = min(1, max(0, (self.elapsed - fish.play_started) / duration))
        baseline = fish.play_base_y
        companion = fish.play_companion
        companion_present = companion is not None and any(other is companion for other in self.fish)
        if companion_present:
            baseline += max(-1, min(1, self.fish_row(companion) - baseline)) * 0.4
        elif fish.play_target_y is not None:
            baseline += max(-1.5, min(1.5, fish.play_target_y - baseline)) * 0.4
        desired = max(1, min(self.height - 7, baseline - math.sin(progress * math.pi) * 1.8))
        fish.y += max(-1.0 * dt, min(1.0 * dt, desired - fish.y))
        pace = fish.speed * 1.1
        if companion_present:
            gap = fish.direction * (companion.x - fish.x) - 5
            pace = max(fish.speed * 0.85, min(fish.speed * 1.25, companion.current_speed + gap * 0.12))
        fish.current_speed = pace * self._energy_pace(fish)
        fish.x += fish.direction * fish.current_speed * dt
        fish.display_row = round(fish.y)
        return True

    def _update_shelter(self, fish, dt):
        if fish.overtake_target is not None and fish.energy >= 0.25:
            return False
        fish.hide_cooldown = max(0.0, fish.hide_cooldown - dt)
        yielded = False
        if fish.rest_remaining > 0:
            fish.rest_remaining = max(0.0, fish.rest_remaining - dt)
            fish.current_speed = 0.0
            fish.burst_remaining = 0.0
            if fish.rest_remaining == 0:
                fish.hide_target = None
                if fish.emoji in ("🪼", "🐙", "🦀", "🦞"):
                    fish.direction = self.rng.choice((-1, 1))
                fish.hide_cooldown = self.rng.uniform(5, 12) if self.dusk else self.rng.uniform(8, 18)
            return True
        if fish.contested_shelter is not None:
            spot = fish.contested_shelter
            if self._shelter_owner(fish, spot) is None:
                fish.contested_shelter = None
                fish.hide_target = spot
                fish.y = self.fish_row(fish)
            elif self.elapsed < fish.shelter_wait_until:
                fish.current_speed = 0.0
                return True
            else:
                fish.avoided_shelter = spot
                fish.shelter_avoid_until = self.elapsed + 8
                fish.contested_shelter = None
                fish.hide_cooldown = 0.0
                yielded = True
        if fish.energy < 0.25:
            fish.hide_cooldown = 0.0
            fish.overtake_target = None
            fish.passing_row = None
            if fish.hide_target is None and (fish.hide_ability == 0 or fish.energy < 0.15):
                fish.hide_target = Shelter(fish.x, self.fish_row(fish), "perch")
        elif fish.hide_ability <= 0:
            fish.hide_target = None
            return False
        if fish.hide_target is None and fish.hide_cooldown == 0:
            rate = 0.18 * 1.2 * fish.hide_ability ** 2 * (2 if self.dusk else 1)
            rate *= {"napper": 1.4, "deep": 0.65}.get(fish.sleep_style, 1)
            if fish.energy < 0.25:
                rate += 1.0
            if self.rng.random() < -math.expm1(-rate * dt):
                new_candidates = []
                for listed_spot in self.shelters:
                    if (listed_spot.kind != 'shell' or fish.emoji in ('🐟', '🐠', '🦐')) and 1 < fish.direction * (listed_spot.x - fish.x) < 28 and (not (listed_spot is fish.avoided_shelter and self.elapsed < fish.shelter_avoid_until)) and (not yielded or self._shelter_owner(fish, listed_spot) is None):
                        new_candidates.append(listed_spot)
                candidates = new_candidates
                if candidates:
                    spot = min(candidates, key=lambda spot: self._shelter_score(fish, spot))
                    if self._shelter_owner(fish, spot) is not None:
                        fish.contested_shelter = spot
                        fish.shelter_wait_until = self.elapsed + self.rng.uniform(0.6, 1.2)
                        fish.current_speed = 0.0
                        return True
                    fish.y = self.fish_row(fish)
                    fish.hide_target = spot
                elif yielded:
                    fish.hide_cooldown = 3.0
        spot = fish.hide_target
        if spot is None:
            return False
        fish.burst_remaining = 0.0
        fish.lane_offset = 0.0
        dx, dy = max(0.0, fish.direction * (spot.x - fish.x)), spot.y - fish.y
        fish.current_speed = min(fish.speed * 0.65, dx * 2)
        fish.x += fish.direction * min(dx, fish.current_speed * dt)
        fish.y += math.copysign(min(abs(dy), 0.65 * self.speed_scale * dt), dy)
        if dx < 0.3 and abs(dy) < 0.3:
            if self._sleep_slots() >= self.sleep_limit:
                fish.hide_target = None
                fish.hide_cooldown = self.rng.uniform(3, 6)
                return False
            fish.x, fish.y = spot.x, spot.y
            if any(shelter is spot for shelter in self.shelters):
                fish.favorite_shelter = spot
            fish.current_speed = 0.0
            if spot.kind in ('rock', 'seaweed'):
                sleep_boost = 1.2
            else:
                sleep_boost = 1.0
            style_scale = {"napper": 0.65, "deep": 1.5}.get(fish.sleep_style, 1)
            fish.rest_remaining = self.rng.uniform(3, 7) * sleep_boost * (1.6 if self.dusk else 1) * style_scale
            fish.rest_started_at = self.elapsed
        return True

    def _social_drive(self, fish, positions):
        leader = fish.school_leader
        if leader is not None and self.elapsed < fish.school_until:
            if leader is fish:
                return fish.speed * fish.avoidance_pace, fish.avoidance_lane
            desired_x = leader.x - fish.direction * fish.school_slot * 4
            correction = fish.direction * (desired_x - fish.x) * 0.18
            pace = max(fish.speed * 0.8, min(fish.speed * 1.2, leader.speed + correction))
            desired_y = self.fish_row(leader) + (2 if fish.school_slot % 2 else -2)
            lane = max(-0.8, min(0.8, (desired_y - fish.y) * 0.15))
            return pace, lane + fish.avoidance_lane * 0.4
        companion = fish.escort
        if companion is None and fish.friend is not None and not self._busy(fish.friend):
            companion = fish.friend
        if (companion is not None and companion.direction == fish.direction
                and self._distance_squared(fish, companion) < 20 ** 2):
            gap = fish.direction * (companion.x - fish.x) - 5
            pace = max(fish.speed * 0.85, min(fish.speed * 1.15, companion.current_speed + gap * 0.12))
            row = self.fish_row(companion) + (2 if fish.phase < math.pi else -2)
            lane = max(-0.7, min(0.7, (row - fish.y) * 0.15))
            return pace, lane + fish.avoidance_lane * 0.3
        # exactly zero opts out. low positive values gently favor nearby company;
        # the small speed/lane adjustments never become flocking or pursuit.
        if not 0 < fish.hide_ability < 0.5:
            return fish.speed * fish.avoidance_pace, fish.avoidance_lane
        new_neighbors = []
        for (listed_other, listed_x, listed_y, listed_speed) in positions:
            if listed_other is not fish and listed_other.hide_target is None and (listed_other.treasure_target is None) and (not listed_other.sinking) and (listed_other.direction == fish.direction):
                new_neighbors.append((math.hypot(fish.x - listed_x, (self.fish_row(fish) - listed_y) * 2), listed_x, listed_y, listed_speed))
        neighbors = new_neighbors
        if not neighbors:
            return fish.speed * fish.avoidance_pace, fish.avoidance_lane
        distance, x, y, speed = min(neighbors)
        if distance > 10:
            return fish.speed * fish.avoidance_pace, fish.avoidance_lane
        strength = (1 - fish.hide_ability * 2) * 0.15
        pace = max(fish.speed * 0.85, min(fish.speed * 1.15, speed))
        lane = max(-0.6, min(0.6, (y - fish.y) * strength))
        return (fish.speed + (pace - fish.speed) * strength) * fish.avoidance_pace, lane + fish.avoidance_lane

    def _passing_lane(self, fish, leader, positions):
        leader_row = self.fish_row(leader)
        new_candidates = []
        for listed_offset in (-2, 2, -3, 3, -4, 4):
            new_candidates.append(leader_row + listed_offset)
        candidates = new_candidates
        candidates.sort(key=lambda row: abs(row - self.fish_row(fish)))
        for row in candidates:
            if not 1 <= row <= self.height - 7:
                continue
            if all(other is fish or other is leader
                   or not (fish.direction * fish.x - 4 < fish.direction * x < fish.direction * leader.x + 5 and
                           (abs(y - row) <= 1 or (other.passing_row is not None
                                                and abs(other.passing_row - row) <= 1)))
                   for other, x, y, _ in positions):
                return row
        return None

    def _overtake_drive(self, fish, positions, dt):
        fish.passing_cooldown = max(0.0, fish.passing_cooldown - dt)
        leader = fish.overtake_target
        if leader is not None:
            fish.passing_elapsed += dt
            if (fish.competition <= 0 or not any(other is leader for other in self.fish)
                    or fish.direction * (fish.x - leader.x) > 4 or fish.passing_elapsed > 12
                    or leader.sinking or leader.treasure_target is not None or leader.direction != fish.direction
                    or fish.speed * 2.6 <= leader.current_speed + 0.4):
                fish.overtake_target = None
                fish.passing_row = None
                fish.passing_cooldown = 2.0
                fish.passing_elapsed = 0.0
                return None
        elif (fish.competition > 0 and fish.energy > 0.3
              and fish.school_leader is None and fish.escort is None and fish.passing_cooldown == 0):
            new_ahead = []
            for (listed_other, listed_x, listed_y, listed_speed) in positions:
                if listed_other is not fish and listed_other.direction == fish.direction and (listed_other.treasure_target is None) and (not listed_other.sinking) and (0 < fish.direction * (listed_x - fish.x) < 14) and (abs(self.fish_row(fish) - listed_y) <= 1) and (fish.speed * 2.6 > listed_speed + 0.4):
                    new_ahead.append((listed_x, listed_other))
            ahead = new_ahead
            if ahead:
                leader = min(ahead, key=lambda pair: abs(pair[0] - fish.x))[1]
                row = self._passing_lane(fish, leader, positions)
                if row is not None:
                    fish.overtake_target = leader
                    fish.passing_row = row
                    fish.passing_elapsed = 0.0
        leader = fish.overtake_target
        if leader is None:
            return None
        # commit to the separate lane until fully ahead. the old short lane
        # nudge vanished as soon as fish separated vertically, trapping them.
        if abs(fish.passing_row - self.fish_row(leader)) < 2:
            row = self._passing_lane(fish, leader, positions)
            if row is not None:
                fish.passing_row = row
        if abs(self.fish_row(fish) - self.fish_row(leader)) < 2:
            return min(fish.speed, leader.current_speed)
        return max(fish.speed, leader.current_speed + max(1.2, fish.competition * 3.2) * self.speed_scale)

    def _resolve_spacing(self):
        occupied = set()
        ordered = sorted(self.fish, key=lambda fish:
                         (fish.rest_remaining <= 0 and not fish.escape_hidden, fish.partner is None,
                          fish.treasure_target is not None,
                          fish.hide_target is None, -fish.direction * fish.x))
        for fish in ordered:
            x, y = round(fish.x), self.fish_row(fish)
            if not 0 <= x < self.width - 1:
                continue  # wrapped newcomers wait outside the visible right edge.
            def clear(col, row):
                return (0 <= col < self.width - 1 and 1 <= row <= self.height - 2
                        and (row, col) not in occupied)
            if not clear(x, y):
                # first yield slightly to the right or use a neighboring lane.
                new_candidates = []
                for listed_radius in range(1, 5):
                    for (listed_dx, listed_dy) in ((0, -listed_radius), (0, listed_radius), (fish.direction * listed_radius, 0), (fish.direction * listed_radius, -1), (fish.direction * listed_radius, 1)):
                        new_candidates.append((x + listed_dx, y + listed_dy))
                candidates = new_candidates
                position = next(((col, row) for col, row in candidates if clear(col, row)), None)
                if position is None:
                    position = min(((col, row) for row in range(1, self.height - 1)
                                    for col in range(self.width - 1) if clear(col, row)),
                                   key=lambda p: abs(p[0] - x) + 2 * abs(p[1] - y))
                x, y = position
                if fish.hide_target is not None:
                    fish.hide_target, fish.rest_remaining = None, 0.0
                    fish.escape_shelter = None
                    fish.escape_hidden = False
                    fish.hide_cooldown = max(3.0, fish.hide_cooldown)
                fish.x = float(x)
                fish.display_row = y
                fish.vertical_cooldown = 0.4
                fish.y = (float(y) if fish.partner is not None else
                          y - fish.lane_offset - fish.up_down * math.sin(
                              self.elapsed * fish.vertical_rate + fish.phase))
            # origins within two columns and one row would touch or overlap a
            # two-column emoji, so reserve that neighborhood for this fish.
            occupied.update((y + dy, x + dx) for dy in (-1, 0, 1)
                            for dx in (-2, -1, 0, 1, 2))

    def _repopulate(self, departed):
        # change the count only at an edge departure. shrinking removes an
        # outgoing fish; growing brings newcomers in at the opposite edge.
        count = len(self.fish)
        desired = count
        if self.population_limits[0] <= count <= self.population_limits[1]:
            target = self.rng.randint(*self.population_limits)
            desired += (target > count) - (target < count)
        new_survivors = []
        for listed_fish in departed:
            if listed_fish.immortal:
                new_survivors.append(listed_fish)
        survivors = new_survivors
        new_gone = set()
        for listed_fish in departed:
            if not listed_fish.immortal:
                new_gone.add(id(listed_fish))
        gone = new_gone
        for fish in departed:
            if not fish.immortal:
                self._clear_intentions(fish)
        self.fish = [fish for fish in self.fish if id(fish) not in gone]
        for fish in survivors:
            self._clear_intentions(fish)
            fish.hunt_target = None
            if fish.emoji in ("🪼", "🐙", "🦀", "🦞"):
                fish.direction = self.rng.choice((-1, 1))
            fish.x = -1 if fish.direction == 1 else self.width - 1
            fish.y = self.rng.uniform(2, self.height - 8)
            fish.display_row = None
            fish.hide_target = fish.overtake_target = fish.treasure_target = None
            fish.passing_row = None
            fish.rest_remaining = fish.lane_offset = fish.vertical_cooldown = 0.0
            fish.current_speed = fish.speed
            if fish.treasure_partial_lap:
                fish.treasure_partial_lap = False
            else:
                fish.treasure_laps_remaining = max(0, fish.treasure_laps_remaining - 1)
        desired = max(len(self.fish), desired)
        self.fish.extend(self._spawn(self.width - 1, entering=True)
                         for _ in range(desired - len(self.fish)))

    def _update_bubbles(self, dt):
        for fish in self.fish:
            if fish.emoji in ("🪼", "🦈"):
                continue
            sleeping = fish.rest_remaining > 0
            rate = (max(0.45, fish.bubble_rate * 4) if sleeping else fish.bubble_rate) * 1.5
            rate *= self.activity_scale * 0.8
            if (len(self.bubbles) < self.bubble_limit and rate > 0 and (sleeping or not self._hidden(fish))
                    and 1 <= fish.x < self.width - 2
                    and self.rng.random() < -math.expm1(-rate * dt)):
                # hidden sleepers breathe from just above their shelter.
                y = self.fish_row(fish) - (1.2 if sleeping else 0.3)
                if sleeping:
                    glyphs = ('o', '°', '·', 'O', '○')
                else:
                    glyphs = ('o', '°')
                self.bubbles.append(Bubble(fish.x - 0.4, y,
                                           self.rng.uniform(2.5, 4.0), self.rng.uniform(0, math.tau),
                                           glyph=self.rng.choice(glyphs)))
        for bubble in self.bubbles:
            wobble = 0.25 * math.sin(self.elapsed * 0.9 + bubble.phase)
            bubble.x = max(0.0, min(self.width - 1, bubble.x + (wobble + self.current_x) * dt))
            bubble.y -= (bubble.speed - self.current_y) * dt
        self.bubbles = [bubble for bubble in self.bubbles if bubble.y >= 0]

    def update(self, seconds):
        self._glass_colors = None
        self._reflection_fish = None
        self._water_colors.clear()
        self._water_rows.clear()
        # short simulation steps keep bursts and overtaking stable across frame
        # rates, including a delayed terminal redraw.
        remaining = max(0.0, seconds)
        while remaining > 0:
            dt = min(0.1, remaining)
            remaining = max(0.0, remaining - dt)
            self.elapsed += dt
            self._update_environment(dt)
            self._update_visitors(dt)
            self.species_ripples = [r for r in self.species_ripples if self.elapsed - r[2] < 0.6]
            if self.elapsed >= self._species_next_at:
                self._species_turn()
                self._species_next_at += 1.0
            new_positions = []
            for listed_fish in self.fish:
                new_positions.append((listed_fish, listed_fish.x, self.fish_row(listed_fish), listed_fish.current_speed))
            positions = new_positions
            departed = []
            for fish in self.fish:
                self._update_energy(fish, dt)
            self._eaten_step.clear()
            self._assign_treasure_claims()
            for fish in tuple(self.fish):
                if id(fish) in self._eaten_step:
                    continue
                if self._species_drive(fish, dt):
                    if fish.partner is not None and fish.x < -4:
                        departed.extend((fish, fish.partner))
                    continue
                if self._treasure_drive(fish, dt, assign=False):
                    continue
                if self._update_shelter(fish, dt):
                    continue
                if self.elapsed < fish.visitor_pause_until:
                    fish.current_speed = 0
                    continue
                if self._pearl_drive(fish, dt):
                    continue
                if self._bottom_drive(fish, dt):
                    continue
                if self._food_drive(fish, dt):
                    continue
                if fish.emoji == "🪼":
                    phase = (self.elapsed + fish.phase) % 4
                    if phase < 0.7:
                        velocity = -0.65
                    else:
                        velocity = 0.65 * 0.7 / 3.3
                    fish.y = max(1, min(self.height - 7, fish.y + velocity * self.speed_scale * dt))
                # fish leaving bottom cover rise gradually back into open water.
                if fish.y > self.height - 8:
                    fish.y = max(self.height - 8, fish.y - 0.45 * self.speed_scale * dt)
                self._update_burst(fish, dt)
                target_speed, lane = self._social_drive(fish, positions)
                passing_speed = self._overtake_drive(fish, positions, dt)
                if passing_speed is not None:
                    target_speed = passing_speed
                    lane = 0.0
                if fish.burst_remaining > 0:
                    target_speed = max(target_speed, fish.speed * 2.1)
                target_speed = min(fish.speed * 2.6, target_speed) * self._energy_pace(fish)
                if fish.emoji == "🐢":
                    target_speed *= 0.5
                if fish.emoji == "🦈" and self.elapsed < fish.fed_until:
                    target_speed *= 0.85
                fish.current_speed += (target_speed - fish.current_speed) * (1 - math.exp(-dt * 10))
                fish.lane_offset += max(-0.35 * dt, min(0.35 * dt, lane - fish.lane_offset))
                fish.x += fish.direction * fish.current_speed * dt
                leader = fish.overtake_target
                if (leader is not None and fish.direction * (fish.x - leader.x) <= 4
                        and abs(self.fish_row(fish) - self.fish_row(leader)) < 2):
                    fish.x = (max(fish.x, leader.x + 3.1) if fish.direction == -1
                              else min(fish.x, leader.x - 3.1))
                if (fish.direction == -1 and fish.x < -1) or (fish.direction == 1 and fish.x > self.width - 1):
                    departed.append(fish)
            for fish in self.fish:
                if (fish.rest_remaining <= 0 and not fish.sinking and not fish.escape_hidden
                        and fish.treasure_recover_until <= self.elapsed):
                    fish.x += self.current_x * dt
                    fish.y = max(1, min(self.height - 2, fish.y + self.current_y * dt))
                if fish.partner is None and ((fish.direction == -1 and fish.x < -1)
                                            or (fish.direction == 1 and fish.x > self.width - 1)):
                    departed.append(fish)
            if departed:
                departed = list({id(fish): fish for fish in departed}.values())
                for fish in departed:
                    fish.partner = None
                    fish.pair_stage = ""
                self._repopulate(departed)
            for fish in self.fish:
                if (not fish.sinking and fish.partner is None and fish.hunt_target is None and fish.flee_remaining == 0
                        and fish.cleaning_target is None and fish.food_target is None
                        and fish.play_until <= self.elapsed and fish.escape_shelter is None
                        and fish.station_target is None and fish.cleaning_station is None
                        and fish.treasure_recover_until <= self.elapsed):
                    self._update_vertical(fish, dt)
            self._resolve_spacing()
            self._eat_contact_food(positions)
            self._collect_treasures()
            self._update_bubbles(dt)

    def _update_vertical(self, fish, dt):
        desired = self._desired_row(fish)
        if fish.display_row is None:
            fish.display_row = desired
        fish.vertical_cooldown = max(0.0, fish.vertical_cooldown - dt)
        direction = (desired > fish.display_row) - (desired < fish.display_row)
        if not direction or fish.vertical_cooldown > 0:
            return
        if fish.vertical_direction and direction != fish.vertical_direction:
            fish.vertical_direction = direction
            fish.vertical_cooldown = 0.6
            return
        fish.display_row += direction
        fish.vertical_direction = direction
        fish.vertical_cooldown = 0.4

    def fish_row(self, fish):
        if fish.display_row is not None:
            return fish.display_row
        else:
            return self._desired_row(fish)

    def _desired_row(self, fish):
        if fish.emoji in ("🦀", "🦞") and not self._busy(fish):
            return max(1, min(self.height - 2, round(fish.y)))
        if fish.treasure_target is not None:
            return max(1, min(self.height - 2, round(fish.y)))
        if fish.passing_row is not None:
            return fish.passing_row
        if fish.hide_target is not None:
            if fish.rest_remaining > 0:
                bob = 0.15 * math.sin(self.elapsed * 0.7 + fish.phase)
            else:
                bob = 0
            return max(1, min(self.height - 2, round(fish.y + bob)))
        return max(1, min(self.height - 2, round(fish.y + fish.lane_offset
                         + fish.up_down * math.sin(self.elapsed * fish.vertical_rate + fish.phase))))

    def _hidden(self, fish):
        if fish.escape_hidden:
            return True
        if fish.rest_remaining <= 0 or fish.hide_target is None:
            return False
        if fish.hide_target.kind in ("rock", "shell", "coral"):
            return True
        if fish.hide_target.kind == "perch":
            return False
        row, col = self.fish_row(fish), round(fish.x)
        # occlude a whole two-column emoji, never half of one.
        return any((row, col + dx) in self.decorations for dx in (0, 1))

    def water(self, row, col, pointer=None):
        key = (row, col)
        color = self._water_colors.get(key)
        if color is None:
            depth = row / max(1, self.height - 1)
            if not self.dusk:
                light = round(3 * math.sin(col * 0.19 + row * 0.31 + self.elapsed * 0.4))
                color = (8, max(20, round(78 - depth * 39) + light),
                         max(50, round(132 - depth * 53) + light * 2))
            else:
                # underwater dusk: cool depth and tilted, broken light shafts.
                # no visible sky, horizon or solar disc. cached per frame.
                row_light = self._water_rows.get(row)
                if row_light is None:
                    anchors = ((74, 61, 109), (87, 65, 111), (53, 54, 97), (23, 39, 69))
                    position = depth * 3
                    index = min(2, int(position))
                    blend = position - index
                    base = tuple(round(a + (b - a) * blend)
                                 for a, b in zip(anchors[index], anchors[index + 1]))
                    center = self.width * 0.68 - row * 0.65
                    drift = math.sin(row * 0.8 + self.elapsed * 0.25) * 1.2
                    broken = 0.65 + 0.35 * math.sin(row * 2.1 + self.elapsed * 0.3)
                    row_light = base, center, drift, broken
                    self._water_rows[row] = row_light
                color, center, drift, broken = row_light
                main = max(0, 1 - abs(col - center - drift) / 5) * 0.36
                secondary = max(0, 1 - abs(col - center + 17 - drift * 0.5) / 3) * 0.19
                glow = max(main, secondary) * broken * (1 - depth * 0.65)
                if glow > 0:
                    color = tuple(round(a + (b - a) * glow) for a, b in zip(color, (249, 184, 107)))
            for visitor in self.visitors:
                if visitor.emoji == "🐋":
                    shade = 0.16 * max(0, 1 - abs(col - visitor.x) / 16)
                    color = tuple(round(c * (1 - shade)) for c in color)
            for x, y, until in self.ink_clouds:
                if abs(col - x) < 5 and abs(row - y) < 5:
                    shade = 0.4 * max(0, 1 - math.hypot(col - x, row - y) / 5)
                    color = tuple(round(c * (1 - shade)) for c in color)
            self._water_colors[key] = color
        if pointer is not None:
            dx, dy = col - pointer[0], (row - pointer[1]) * 2
            if abs(dx) >= 9 or abs(dy) >= 9:
                return color
            distance = math.hypot(dx, dy)
            if distance >= 9:
                return color
            shine = 0.0864 * max(0.0, 1 - distance / 9) ** 2
            color = tuple(round(value + (255 - value) * shine) for value in color)
        return color

    def prepare_reflections(self):
        if self._glass_colors is not None:
            return
        new_edges = set()
        for listed_row in (0, self.height - 1):
            for listed_col in range(self.width):
                new_edges.add((listed_row, listed_col))
        edges = new_edges
        edges.update((row, col) for row in range(self.height) for col in (0, self.width - 1))
        new_visible = []
        for listed_fish in self.fish:
            if not self._hidden(listed_fish):
                new_visible.append((listed_fish.x, self.fish_row(listed_fish), listed_fish.color))
        visible = new_visible
        self._reflection_fish = visible
        new_colors = {}
        for listed_point in edges:
            new_colors[listed_point] = tuple((min(255, value + lift) for value, lift in zip(self.water(*listed_point), (57, 83, 91))))
        colors = new_colors
        # each fish only touches a small span of each glass edge. preserve fish
        # order so overlapping tints match the uncached calculation exactly.
        for x, y, tint in visible:
            points = set()
            rows = range(max(0, math.floor(y - 4) + 1), min(self.height, math.ceil(y + 4)))
            if x < 24:
                points.update((r, 0) for r in rows)
            if self.width - 2 - x < 24:
                points.update((r, self.width - 1) for r in rows)
            cols = range(max(0, math.floor(x + 0.5 - 8) + 1),
                         min(self.width, math.ceil(x + 0.5 + 8)))
            if y < 8:
                points.update((0, c) for c in cols)
            if self.height - 1 - y < 8:
                points.update((self.height - 1, c) for c in cols)
            for row, col in points:
                glow = 0.0
                if col == 0 or col == self.width - 1:
                    if col == 0:
                        distance = x
                    else:
                        distance = self.width - 2 - x
                    glow = max(0, 1 - abs(row - y) / 4) * max(0, 1 - distance / 24)
                if row == 0 or row == self.height - 1:
                    if row == 0:
                        distance = y
                    else:
                        distance = self.height - 1 - y
                    glow = max(glow, max(0, 1 - abs(col - x - 0.5) / 8) * max(0, 1 - distance / 8))
                if glow > 0:
                    colors[row, col] = tuple(round(a + (b - a) * min(0.315, glow * 0.315))
                                             for a, b in zip(colors[row, col], tint))
        self._glass_colors = colors

    def glass(self, row, col):
        if self._glass_colors is not None and (row, col) in self._glass_colors:
            return self._glass_colors[row, col]
        water = self.water(row, col)
        color = tuple(min(255, value + lift) for value, lift in zip(water, (57, 83, 91)))
        visible = self._reflection_fish
        if visible is None:
            visible = ((fish.x, self.fish_row(fish), fish.color)
                       for fish in self.fish if not self._hidden(fish))
        for x, y, tint in visible:
            glow = 0.0
            if col == 0 or col == self.width - 1:
                vertical = max(0, 1 - abs(row - y) / 4)
                if col == 0:
                    glow = max(glow, vertical * max(0, 1 - x / 24))
                else:
                    glow = max(glow, vertical * max(0, 1 - (self.width - 2 - x) / 24))
            if row == 0 or row == self.height - 1:
                horizontal = max(0, 1 - abs(col - x - 0.5) / 8)
                if row == 0:
                    glow = max(glow, horizontal * max(0, 1 - y / 8))
                else:
                    glow = max(glow, horizontal * max(0, 1 - (self.height - 1 - y) / 8))
            if glow > 0:
                color = tuple(round(a + (b - a) * min(0.315, glow * 0.315))
                              for a, b in zip(color, tint))
        return color

    def control_color(self, base, row, col):
        if col >= self.width:
            edge_row, edge_col = max(0, min(self.height - 1, row)), self.width - 1
        elif row >= self.height:
            edge_row, edge_col = self.height - 1, max(0, min(self.width - 1, col))
        elif col < 0:
            edge_row, edge_col = max(0, min(self.height - 1, row)), 0
        else:
            edge_row, edge_col = 0, max(0, min(self.width - 1, col))
        reflected = self.glass(edge_row, edge_col)
        plain = tuple(min(255, value + lift) for value, lift in
                      zip(self.water(edge_row, edge_col), (57, 83, 91)))
        return tuple(max(0, min(255, round(value + (tint - original) * 0.85)))
                     for value, tint, original in zip(base, reflected, plain))

    def cells(self, pointer=None):
        # each cell is (glyph, foreground, background). empty glyphs are the
        # trailing column of a wide emoji and must never be painted separately.
        new_cells = []
        for listed_y in range(self.height):
            new_cells.append([(' ', (130, 200, 221), self.water(listed_y, x, pointer)) for x in range(self.width)])
        cells = new_cells
        for (y, x), (char, color) in self.decorations.items():
            cells[y][x] = (char, color, cells[y][x][2])
        for food in self.food:
            x, y = round(food.x), round(food.y)
            if 0 <= y < self.height and 0 <= x < self.width and cells[y][x][0] == " ":
                cells[y][x] = ("·", (224, 200, 139), cells[y][x][2])
        occupied = set()
        for treasure in self.treasures:
            x, y = treasure.x, treasure.y
            bg = self.water(y, x, pointer)
            cells[y][x] = (TREASURE_GLYPH, (242, 199, 95), bg)
            cells[y][x + 1] = ("", (242, 199, 95), bg)
            occupied.update(((y, x), (y, x + 1)))
        new_ripples = []
        for (listed_x, listed_y, listed_started) in self.treasure_ripples:
            new_ripples.append((listed_x, listed_y, listed_started, (168, 226, 239)))
        ripples = new_ripples
        for x, y, started, color in (*ripples, *self.species_ripples):
            x, y = round(x), round(y)
            radius = 1 + int((self.elapsed - started) * 6)
            for dx, dy, glyph in ((-radius, 0, "("), (radius + 1, 0, ")"),
                                  (0, -max(1, radius // 2), "~")):
                col, row = x + dx, y + dy
                if (0 <= row < self.height and 0 <= col < self.width
                        and cells[row][col][0] == " "):
                    cells[row][col] = (glyph, color, cells[row][col][2])
        for glyph, x, y, color in self._ecosystem_sprites():
            if (0 <= x < self.width - 1 and 0 <= y < self.height
                    and not {(y, x), (y, x + 1)} & occupied):
                bg = cells[y][x][2]
                cells[y][x] = (glyph, color, bg)
                if ord(glyph[0]) > 0xffff:
                    cells[y][x + 1] = ("", color, bg)
                    occupied.update(((y, x), (y, x + 1)))
                else:
                    occupied.add((y, x))
        for fish in self.fish:
            if self._hidden(fish):
                continue
            x, y = round(fish.x), self.fish_row(fish)
            if 0 <= x < self.width - 1 and not {(y, x), (y, x + 1)} & occupied:
                bg = self.water(y, x, pointer)
                cells[y][x] = (fish.emoji, fish.color, bg)
                cells[y][x + 1] = ("", fish.color, bg)
                occupied.update(((y, x), (y, x + 1)))
        for shrimp in self.fish:
            client = shrimp.cleaning_target
            if client is not None and shrimp.cleaning_remaining < 2.5:
                x = min(round(shrimp.x), round(client.x)) + 2
                y = self.fish_row(client)
                if 0 <= x < self.width and cells[y][x][0] == " ":
                    cells[y][x] = ("+", (155, 228, 205), cells[y][x][2])
        new_bubble_clearance = set()
        for (listed_row, listed_col) in occupied:
            for listed_dy in (-1, 0, 1):
                for listed_dx in (-1, 0, 1):
                    new_bubble_clearance.add((listed_row + listed_dy, listed_col + listed_dx))
        bubble_clearance = new_bubble_clearance
        for bubble in self.bubbles:
            x, y = round(bubble.x), round(bubble.y)
            if (0 <= x < self.width and 0 <= y < self.height
                    and (y, x) not in bubble_clearance and cells[y][x][0] == " "):
                cells[y][x] = (bubble.glyph, (190, 226, 245), cells[y][x][2])
        for fish in self.fish:
            hiding = self._hidden(fish)
            markers = []
            if hiding:
                markers.append("." * (1 + int(self.elapsed * 2) % 3))
            if fish.rest_remaining > 0 and fish.hide_target is not None:
                markers.append("zzz")
            x = max(0, min(self.width - 3, round(fish.x)))
            for marker in markers:
                # search clear water; never overwrite a plant or half an emoji.
                for offset in range(1, 9):
                    y = self.fish_row(fish) - offset
                    if y < 0:
                        break
                    if all(cells[y][x + dx][0] == " " for dx in range(3)):
                        for dx, char in enumerate(marker):
                            cells[y][x + dx] = (char, (177, 202, 216), cells[y][x + dx][2])
                        break
        return cells

    def render(self, row, col, cache, pointer=None, reveal=None,
               background=(0, 0, 0), ui_width=None):
        output = []
        if reveal is not None:
            width = max(1, ui_width or self.width)
            column_delays = [0.20 * (x + 2) / width for x in range(self.width)]
        for y, cells in enumerate(self.cells(pointer)):
            if reveal is not None:
                faded = []
                row_delay = 0.04 * (0.5 + 0.5 * math.sin((row + y) * 0.35))
                for x, (char, fg, bg) in enumerate(cells):
                    delay = column_delays[x] + row_delay
                    local = max(0.0, min(1.0, (reveal - delay) / 0.72))
                    fade = 1 - (1 - local) ** 3
                    pulse = 0.18 * math.sin(local * math.pi) ** 4
                    tint = lambda color: tuple(round(max(0, min(255,
                        b + (v - b) * fade + (255 - v) * pulse)))
                        for b, v in zip(background, color))
                    # emoji cannot be alpha blended by a terminal. reveal each
                    # fish once its surrounding water has begun to fade in.
                    if char and ord(char[0]) > 0xffff and local < 0.18:
                        char = "  "
                    if not char:
                        fg, bg = faded[-1][1:]
                    else:
                        fg, bg = tint(fg), tint(bg)
                    faded.append((char, fg, bg))
                cells = faded
            previous = cache.get(y)
            if previous == cells:
                continue
            cache[y] = cells
            new_changed = set()
            for (listed_x, listed_cell) in enumerate(cells):
                if previous is None or previous[listed_x] != listed_cell:
                    new_changed.add(listed_x)
            changed = new_changed
            # repaint whole emoji whenever either its old or new footprint
            # changes, including the water exposed by a moving fish.
            for x in list(changed):
                if x > 0 and (cells[x][0] == "" or (previous is not None and previous[x][0] == "")):
                    changed.add(x - 1)
                if x + 1 < self.width and (cells[x + 1][0] == "" or
                        (previous is not None and previous[x + 1][0] == "")):
                    changed.add(x + 1)
            indices = sorted(changed)
            start = 0
            while start < len(indices):
                end = start + 1
                while end < len(indices) and indices[end] == indices[end - 1] + 1:
                    end += 1
                left, right = indices[start], indices[end - 1] + 1
                output.append(f"\033[{row + y};{col + left}H\033[22m")
                foreground = backdrop = None
                for char, fg, bg in cells[left:right]:
                    if not char:
                        continue
                    if fg != foreground:
                        output.append(f"\033[38;2;{fg[0]};{fg[1]};{fg[2]}m")
                        foreground = fg
                    if bg != backdrop:
                        output.append(f"\033[48;2;{bg[0]};{bg[1]};{bg[2]}m")
                        backdrop = bg
                    output.append(char)
                output.append("\033[0m")
                start = end
        return "".join(output)
