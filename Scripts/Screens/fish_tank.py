"""The aquarium at home: look at the fish, feed them, and give one the place of honour."""
import time

from Scripts import fishing, functions as api
from Scripts.Screens import fish_art, pond_scene as scene
from Scripts.Screens.cave_rooms import _back, _clicked, _cue, _esc, _Look

HOURS = {"day": "by day", "dusk": "at dusk", "night": "at night"}


def _where(fish):
    if len(fish.hours) == 3:
        return "Somebody is still missing here. They have been seen in the pond."
    return "Somebody is still missing here. They bite " + " and ".join(HOURS[hour] for hour in fish.hours) + "."


def fish_tank():
    from Scripts.Screens.house import house

    player = api.player
    look, order = _Look(), list(fishing.FISH)
    chosen, note, fed, shown = fishing.star(player) or next((fish for fish in order if fishing.caught(player, fish.key)), order[0]), "", -99.0, None

    def choose(fish):
        nonlocal chosen, note
        if fish is not chosen:
            chosen, note = fish, ""
            _cue("scene_hop", .92 + .015 * order.index(fish))

    while True:
        since, star, mine = time.monotonic() - fed if look.animated else 99.0, fishing.star(player), bool(fishing.caught(player, chosen.key))
        state = chosen, note, star
        if look.stage.due() or since < 6 or shown != state:
            longest = fishing.length(fishing.longest(player, chosen.key)) if mine else "?"
            facts = [("≈", "Kinds", f"{fishing.kinds(player)}/{len(order)}", scene.TONE), ("●", "Caught", str(fishing.caught(player, chosen.key)), (196, 226, 170)), ("↔", "Longest", longest, (255, 220, 150))]
            keys = (("← →", "look"), *((("Enter", "back to the others" if star is chosen else "place of honour"),) if mine else ()), ("F", "feed"), (_esc(), "back to the room"))
            clock = look.clock()
            canvas = scene.tank_canvas(dict(fishes=fishing.tank(player), star=star, chosen=chosen, known=lambda fish: fishing.caught(player, fish.key) > 0, fed=since,
                                            name=chosen.name if mine else "? ? ?", words=note or (chosen.words if mine else _where(chosen)), facts=facts, keys=keys), clock)
            look.stage.show(canvas)
            shown = state
        event, honour = look.read(since < 6), False
        if isinstance(event, dict):
            if event.get("event") == "wheel":
                event = "left" if event.get("delta", 0) > 0 else "right"
            else:
                x, y = event.get("x", -9), event.get("y", -9) * 2
                clock = look.clock()
                for fish, scale, left, top, _ in reversed(scene.swimmers(fishing.tank(player), clock, star)):
                    wide, tall = fish_art.size(fish, scale)
                    if left - 1 <= x <= left + wide and top - 2 <= y <= top + tall + 1:
                        choose(fish)
                        honour = _clicked(event)
                        break
        if isinstance(event, str) and event != "TIMEOUT":
            if _back(event):
                break
            if event in ("left", "up", "right", "down"):
                choose(order[(order.index(chosen) + (1 if event in ("right", "down") else -1)) % len(order)])
            elif event in ("enter", "space", " "):
                honour = True
            elif event == "f":
                fed = time.monotonic()
                note = "Everybody comes for dinner. Nobody queues." if fishing.tank(player) else "The food sinks. It is a quiet dinner."
                _cue("scene_nibble")
        if honour:
            if not fishing.caught(player, chosen.key):
                _cue("scene_refuse")
                continue
            try:
                fishing.honour(player, chosen)
                note = "This one swims in front now." if fishing.star(player) is chosen else ""
                _cue("scene_catch", 1.08) if note else _cue("scene_hop")
            except OSError:
                note = "Could not save. Nothing has changed."
                _cue("scene_refuse")
    look.stage.reset()
    api.game.house_place = "aquarium"
    api.game.goto = house
