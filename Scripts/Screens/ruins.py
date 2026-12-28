"""The Elder Ruins: the hall, the machines behind its doors, and the shelf of relics."""
import time
from types import SimpleNamespace

from Scripts import functions as api
from Scripts.Ruins import relics, visit as rules
from Scripts.Ruins.machines import NAMES
from Scripts.console_input import key
from Scripts.Screens import machine_scene, ruins_scene as scene, steppe_scene
from Scripts.Screens.canvas import GOLD, INK, MUTED, play_frames
from Scripts.Screens.cave_rooms import BAD, GOOD, _back, _clicked, _cue, _esc, _Look, _skip, _stops, ask, keep, leave_caves
from Scripts.Screens.room_scene import spot_target
from Scripts.Screens.rooms import explore

TASKS = {"light": "Turn the mirrors until the light touches every crystal.", "rings": "Turn the rings until every gem stands below the arrow.",
         "scales": "Carry weights across until both sides weigh the same.", "stars": "Light every star. Each one also switches the stars it is tied to."}
CUES = {"light": "ruins_mirror", "rings": "ruins_turn", "scales": "ruins_weight", "stars": "ruins_star"}
VERBS = {"light": "turn", "rings": "turn it right", "scales": "carry", "stars": "touch"}
SAYINGS = (
    "“Sit down, if you find something. I have been looking for a while.”", "“There is no hurry. There never was. People keep telling me otherwise.”", "“The bird? It came for a rest. That was in spring. I forget which spring.”",
    "“I built the machines to have visitors. The dragon came once. It ate the instructions.”", "“You turn things very nicely.”", "“I once waited for a mountain. It was late.”",
    "“If you are stuck, look away. Then look back. The machine will feel watched.”", "“My beard is older than your village. We do not always agree.”",
)


def ruins_sounds(playing):
    """The hall breathes. Fights and the way home silence it."""
    game = api.game
    if playing == getattr(game, "ruins_hall", False):
        return
    game.ruins_hall = playing
    if playing:
        api.sound("STOP MUSIC")
        game.battle_music_paused, game.duel_music_started = True, False
        api.sound("scene_ruins", channel="ambient")
    else:
        api.sound("STOP scene_ruins")


def _facts():
    player = api.player
    feats = getattr(player, "feats", None) or {}
    return [("★", "Stars", str(relics.stars(player)), scene.TONE), ("◈", "Gold", api.format_number(player.money), GOLD), ("◇", "Machines solved", str(feats.get("machines", 0)), scene.GREEN)]


class _Hall:
    def __init__(self, trip, notice=""):
        self.trip, self.stops, self.notice, self.bad, self.at, self.said = trip, _stops(), notice, False, None, 0
        self.look = {}

    def say(self, words, bad=False):
        self.notice, self.bad = words, bad

    def can_swap(self, door):
        trip = self.trip
        return "hinge" in relics.owned(api.player) and trip.swapped < 0 and not trip.done[door] and trip.open_to(door)

    def words(self, name):
        trip = self.trip
        if name == "back":
            return "Back to the platform.", "Every star is yours already. The next visit has new machines."
        if name == "elder":
            return ("“All six. I had just tidied them away.”", "Ask for six new machines.") if trip.over else ("He is far too large for the room, and far too polite to mention it.", "He seems to have something to say.")
        if name == "shelf":
            return "Things that were waiting for somebody clever.", f"{len(relics.owned(api.player))} of {relics.ALL} taken."
        door = int(name[-1])
        if trip.done[door]:
            return "This one is solved. It hums a little.", f"{trip.done[door]} of 3 stars."
        if not trip.open_to(door):
            return "Closed. It opens when you solve one of the others.", "The further to the right, the harder."
        if self.guard_at(door):
            return "A stone guardian sits in front of it. It takes doors seriously.", "Win a fight for one more star, or walk past."
        if trip.door == door:
            return TASKS[trip.kind(door)], f"You left it after {trip.count} move{'' if trip.count == 1 else 's'}."
        return TASKS[trip.kind(door)], "Up to three stars, and gold." + ("  [X] swaps what is behind it, once." if self.can_swap(door) else "")

    def guard_at(self, door):
        return door == self.trip.guarded and not self.trip.done[door] and self.trip.guard not in ("won", "passed")

    def draw(self, state, clock):
        name, walk = state["chosen"], state["walk"]
        if name != self.at:
            self.at, self.notice = name, self.notice if self.at is None else ""
        story, detail = self.words(name)
        verb = {"back": "leave", "elder": "talk", "shelf": "look"}.get(name, "open")
        self.look = dict(trip=self.trip, stops=self.stops, hero=walk.place, left=walk.left, walking=walk.walking, chosen=name, labels=scene.labels(self.trip), owned=relics.owned(api.player),
                         story=self.notice if self.notice and not self.bad else story, detail=self.notice if self.bad else detail, detail_ink=BAD if self.bad and self.notice else MUTED,
                         facts=_facts(), keys=(("← →", "walk"), ("Enter", verb), (_esc(), "to the train")))
        return scene.hall_canvas(self.look, clock)

    def arrive(self, name):
        """Do what can be done without leaving the hall. Only the guardian's fight and the train leave it."""
        trip = self.trip
        if name == "x":
            door = scene.DOOR_X.index(next(spot.middle for spot in scene.DOORS if spot.name == self.at)) if self.at and self.at.startswith("door") else -1
            if door >= 0 and self.can_swap(door):
                trip.swap(api.player, door)
                _cue("ruins_door")
                self.say(keep(trip) or f"The hinge gives way. Now it is {NAMES[trip.kind(door)].lower()}.")
            return True
        self.at, self.notice, self.bad = name, "", False
        if name == "elder":
            _cue("scene_talk", .5)
            if trip.over:
                self.trip = rules.Visit.start(api.player)
                _cue("ruins_door")
                self.say(keep(self.trip) or "“Here. I put them back slightly wrong. I am sure of it.”")
            else:
                feats = (getattr(api.player, "feats", None) or {}).get("machines", 0)
                self.say(SAYINGS[(feats + self.said) % len(SAYINGS)])
                self.said += 1
            return True
        if name == "shelf":
            _cue("scene_page")
            shelf()
            return True
        if not name.startswith("door"):
            return False
        door = int(name[-1])
        if trip.done[door] or not trip.open_to(door):
            _cue("scene_refuse")
            return True
        if self.guard_at(door):
            picked = self.question()
            if picked == 0:
                return False
            if picked is None:
                return True
            trip.guard = "passed"
        trip.enter(door)
        warning = keep(trip)
        _cue("ruins_door")
        said = work(trip, warning)
        if said:
            self.say(said)
        return True

    def question(self):
        prize = "two more stars" if "chisel" in relics.owned(api.player) else "one more star"
        return ask("The doorstop", ("“Halt,” says the guardian. Then it thinks for a while. “Or do not. The sign only says that somebody has to say it.”",),
                   [("Fight it", f"Winning gives {prize}. Losing costs nothing."), ("Walk past", "It salutes. The star stays with it.")], ink=scene.TONE, leave=True,
                   picture=lambda clock: scene.guard_pixels(self.stops, clock), keys=(("↑ ↓", "choose"), ("Enter", "answer"), (_esc(), "not now")))


def elder_ruins():
    """Arrive in the hall, or come back to it after a fight."""
    from Scripts.functions import EnemyData
    from Scripts.Screens.battle_screen import start_encounter
    from Scripts.Screens.talk_scene import tell
    from Scripts.Screens.travel import depart

    game, player = api.game, api.player
    back = game.expedition if isinstance(getattr(game, "expedition", None), rules.Visit) else None
    if back is None:
        player.load()
    trip = back or rules.paused()
    leave_caves()
    ruins_sounds(True)
    while tell("Elder Ruins"):
        pass
    news = back.news if back else ""
    if trip is None:
        trip = rules.Visit.start(player)
        news = keep(trip)
    trip.news = ""
    view = _Hall(trip, news)
    start = f"door{trip.guarded}" if back else "back"
    first = start if back else next((f"door{door}" for door in range(rules.DOORS) if not trip.done[door]), "elder")
    while True:
        result = explore(key, view.draw, scene.SPOTS, lambda event: spot_target(event, scene.SPOTS, scene.labels(view.trip)), start=start, first=first, extra=("x",), arrive=view.arrive)
        trip = view.trip
        if result == "back":
            break
        ruins_sounds(False)
        foe = trip.foes(EnemyData, getattr(api.setting, "battle_difficulty", 1))
        keep(trip)
        game.expedition = trip
        start_encounter(foe)
        return
    try:
        rules.leave()
    except OSError:
        pass  # The old doors stay, which harms nobody.
    ruins_sounds(False)
    depart("Elder Ruins")


# ------------------------------------------------------------------ a machine

def _links(machine, ring):
    """Which other rings turn when this one does."""
    others = [(index + 1, step) for index, step in enumerate(machine.links[ring]) if step and index != ring]
    if not others:
        return "This ring turns alone."
    return "It drags " + " and ".join(f"ring {number}" + (" the other way" if step < 0 else " along") for number, step in others) + ". Counted from the inside."


def _solved(trip, show):
    """Pay for the machine and celebrate. Returns what the hall says next."""
    try:
        stars, gold, gems = trip.solve(api.player, trip.machine)
    except OSError:
        _cue("scene_refuse")
        return "Could not save. The machine still waits for its last move."
    _cue("ruins_solved")
    words = "Three stars. The Elder raises an eyebrow, and a bird falls out." if stars == 3 else "It hums. It has not hummed for a very long time."
    detail = f"+{stars} star{'s' if stars > 1 else ''}  ·  +{api.format_number(gold)} gold" + (f"  ·  +{gems} gems for all six" if gems else "")
    look, ends = _Look(), 1.1
    while True:
        t = look.since()
        show(look, stars, words, detail, min(1.0, t / ends))
        event = look.read(t < ends)
        if _clicked(event) if isinstance(event, dict) else isinstance(event, str) and event != "TIMEOUT":
            if t >= .5 or not look.animated:
                return ""


def work(trip, notice=""):
    """Stand in front of a machine until it is solved or the player steps back."""
    machine, look = trip.machine, _Look()
    kind, state = machine.kind, trip.state(machine)
    chosen, hinted, shown, before, moved = 0, None, None, state, -9.0
    pace = .24 / max(.1, api.animation_rate())
    count, title = machine_scene.parts(machine), NAMES[kind]
    if trip.log and machine.solved(state):
        # The game was closed, or saving failed, right after the last move.
        trip.undo()
        state = before = trip.state(machine)

    def words():
        if notice:
            return notice
        if hinted is not None:
            return "“Perhaps this one,” says a very old voice."
        return _links(machine, chosen) if kind == "rings" else "Undo is free. A hint costs one star." if not trip.hints else f"Hints so far: {trip.hints}."

    def canvas(clock, part=1.0, **more):
        return machine_scene.machine_canvas(machine, state, chosen, clock, title=title, stars=trip.worth(machine), count=trip.count, words=TASKS[kind], detail=words(), facts=_facts(), hinted=hinted,
                                            keys=keys, before=before, t=part, **more)

    turn = (("↑ ↓", "ring"), ("← →", "turn")) if kind == "rings" else (("← ↑ ↓ →", "look"), ("Enter", VERBS[kind]))
    keys = (*turn, ("U", "undo"), ("R", "start again"), ("H", "hint"), (_esc(), "step back"))

    def change(to):
        nonlocal before, state, moved, hinted, notice
        before, state, moved, hinted = state, to, time.monotonic(), None
        notice = keep(trip)

    while True:
        part = min(1.0, (time.monotonic() - moved) / pace) if look.animated else 1.0
        if part >= 1 and before != state:
            before = state
            shown = None
        if part >= 1 and machine.solved(state):
            count_then, final = trip.count, state
            def show(view, stars, line, detail, won):
                view.stage.show(machine_scene.machine_canvas(machine, final, None, view.clock(), title=title, stars=stars, count=count_then, words=line, detail=detail, facts=_facts(),
                                                             keys=(("Enter", "back to the hall"),), won=won))
            return _solved(trip, show)
        now = chosen, state, hinted, trip.count, notice
        if part < 1 or look.stage.due() or shown != now:
            look.stage.show(canvas(look.clock(), part))
            shown = now
        event, move = look.read(part < 1), None
        if isinstance(event, dict):
            if event.get("event") == "wheel" and kind == "rings":
                event = "right" if event.get("delta", 0) > 0 else "left"
            else:
                found = machine_scene.target(machine, event, state)
                if found is None:
                    continue
                if found != chosen:
                    chosen = found
                    _cue("scene_hop", .94 + .03 * chosen)
                if _clicked(event):
                    # The right half of a ring turns it to the right.
                    move = chosen if kind != "rings" else chosen * 2 + (event.get("x", 0) < machine_scene.MIDDLE)
        if isinstance(event, str) and event != "TIMEOUT":
            if _back(event):
                return ""
            if event in ("left", "right") and kind == "rings":
                move = chosen * 2 + (event == "left")
            elif event in ("up", "down", "left", "right"):
                to = machine_scene.step(machine, chosen, event, state)
                if to != chosen:
                    chosen = to
                    _cue("scene_hop", .94 + .03 * chosen)
            elif event in ("enter", "space", " "):
                move = chosen * 2 if kind == "rings" else chosen
            elif len(event) == 1 and "1" <= event <= str(min(9, count)):
                chosen = int(event) - 1
                _cue("scene_hop", .94 + .03 * chosen)
            elif event in ("u", "backspace"):
                if trip.undo():
                    _cue(CUES[kind], .9)
                    change(trip.state(machine))
                else:
                    _cue("scene_edge")
            elif event == "r" and trip.log:
                trip.again()
                _cue("ruins_door", 1.2)
                change(machine.start)
            elif event == "h" and hinted is None and not machine.solved(state):
                hinted, free = trip.hint(api.player, machine)
                chosen = hinted // 2 if kind == "rings" else hinted
                notice = keep(trip) or ("“Perhaps this one,” says your pocket. That one was free." if free else "")
                _cue("ruins_hint")
        if move is not None:
            # A quick player does not have to wait for the stone.
            before = state
            trip.move(move)
            _cue(CUES[kind], .97 + .01 * (move % 6))
            change(machine.after(state, move))


# --------------------------------------------------------------------- relics

def _entries():
    from Scripts.Screens import markets

    player = api.player
    have, goods = relics.owned(player), []
    for helper in relics.HELPERS.values():
        goods.append(SimpleNamespace(key=helper.key, icon=helper.icon, name=helper.name, tint=scene.GREEN, price=helper.price, owned=helper.key in have, thing=None,
                                     lines=[[(helper.name, scene.GREEN, True)], [(helper.text, INK)]]))
    for (_, thing), (price, category, parts) in zip(relics.GEAR, relics.gear(player)):
        shown = markets._shown(category, parts)
        goods.append(SimpleNamespace(key=thing.kind, icon="◆", name=shown.name, tint=shown.tint, price=price, owned=False, thing=shown,
                                     lines=markets._stat_lines(shown)[:3] + ([[("You had one before. This one fits your level now.", MUTED)]] if thing.kind in have else [])))
    return goods


def shelf():
    """Look at the relics and take what the stars allow."""
    look, chosen, note, shown, entries, taken = _Look(), 0, "", None, _entries(), -9.0
    keys = (("↑ ↓", "look"), ("Enter", "take it"), (_esc(), "step back"))
    while True:
        since = time.monotonic() - taken if look.animated else 9.0
        if since < .9 or look.stage.due() or shown != (chosen, note):
            look.stage.show(steppe_scene.cook_canvas(entries, chosen, look.clock(), note, _facts(), keys, since, title="Relics", tone=scene.TONE, unit="stars", split=3, second="Things to wear", cloth=((40, 58, 50), (66, 84, 62))))
            shown = chosen, note
        event, take = look.read(since < .9), False
        if isinstance(event, dict):
            if event.get("event") == "wheel":
                event = "up" if event.get("delta", 0) > 0 else "down"
            else:
                row = steppe_scene.cook_row(event.get("y", -9) + 1, 3, 3)
                if row is None or not 8 <= event.get("x", -1) <= 62:
                    continue
                if row != chosen:
                    chosen, note = row, ""
                    _cue("scene_hop", .94 + .02 * chosen)
                take = _clicked(event)
        if isinstance(event, str) and event != "TIMEOUT":
            if _back(event):
                return
            if event in ("up", "down"):
                chosen, note = (chosen + (1 if event == "down" else -1)) % len(entries), ""
                _cue("scene_hop", .94 + .02 * chosen)
            elif event in ("enter", "space", " "):
                take = True
        if take:
            try:
                reason = relics.take(api.player, entries[chosen].key)
            except OSError:
                reason = "save"
            if reason:
                note = {"owned": "That one is yours already.", "stars": f"{entries[chosen].price - relics.stars(api.player)} more stars, and it is yours.", "save": "Could not save. Nothing was taken."}[reason]
                _cue("scene_refuse")
            else:
                note, taken, entries = "", time.monotonic(), _entries()
                _cue("ruins_hint", 1.2)
