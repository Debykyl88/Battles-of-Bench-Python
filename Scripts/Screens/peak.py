"""Dragon Peak: arriving, climbing from ledge to ledge, and coming home again."""
import time

from Scripts import functions as api
from Scripts.Peak import climb as rules, dragon as beast
from Scripts.console_input import key
from Scripts.Screens import cave_cards as cards, cave_scene, peak_scene as scene
from Scripts.Screens.canvas import GOLD, INK, MUTED, play_frames
from Scripts.Screens.cave_rooms import BAD, GOOD, _cue, _esc, _Look, _skip, _stops, ask, keep, leave_caves, pick_card
from Scripts.Screens.home_scene import Spot
from Scripts.Screens.room_scene import spot_target
from Scripts.Screens.rooms import explore

CUES = {"stones": "peak_stones", "crack": "peak_crack", "tiptoe": "peak_tiptoe", "heal": "peak_rest", "hum": "peak_hum"}
_START = Spot("start", "", "", 0, 0, scene.START, (0, 0, -1, -1), INK)


# --------------------------------------------------------- music and ambience

def peak_sounds(playing):
    """Cold wind, and somebody very large who snores. Fights and the way home silence both."""
    game = api.game
    if playing == getattr(game, "peak_snoring", False):
        return
    game.peak_snoring = playing
    if playing:
        api.sound("STOP MUSIC")
        game.battle_music_paused, game.duel_music_started = True, False
        api.sound("scene_peak", channel="ambient")
    else:
        api.sound("STOP scene_peak")


# --------------------------------------------------------------- at the foot

def _feats():
    return getattr(api.player, "feats", None) or {}


def _foot_words(name, waiting, house):
    if name == "back":
        return "Back to the platform.", "The conductor whispers."
    if name == "sign":
        return "“Please be quiet. It sleeps. It has slept through three kings and one duel.”", "Everything you do up there makes noise. Below 30 it sleeps deeply. At 100 it comes to you."
    if name == "house":
        return house or "“Bjorn, and friend. Please knock. Not you, bears.”", "Knock again whenever you like."
    if waiting is not None:
        return ("The dragon said thank you. Your bag is still up there.", "Bring it home.") if waiting.over else (f"Your rope still hangs at ledge {waiting.ledge}." if waiting.ledge < rules.NEST else "You left your rope right at the nest.", f"Noise {waiting.noise}  ·  health {round(waiting.health * 100)}%")
    return "Eight ledges, and a nest at the top.", "Falling costs half of what you carry. Ledges 3 and 6 lead home safely."


def dragon_peak():
    """Arrive at the mountain, or come back down from it."""
    from Scripts import story
    from Scripts.Screens.talk_scene import tell
    from Scripts.Screens.travel import depart

    player, game = api.player, api.game
    player.load()
    leave_caves()
    peak_sounds(True)
    while tell("Dragon Peak"):
        pass
    waiting, number = rules.paused(), api.format_number
    house = story.moved_in(player)
    spots, labels = scene.spots_at_foot(house), {} if waiting is None else {"climb": "Climb on" if not waiting.over else "Bring it home"}
    news, game.peak_news, said = getattr(game, "peak_news", ""), "", ""
    stops, best = _stops(), _feats().get("peak_best", 0)
    facts = [("◈", "Gold", number(player.money), GOLD), ("◆", "Gems", number(player.gems), (150, 200, 255)),
             ("▲", "Best climb", "the nest" if best >= rules.NEST else f"ledge {best}" if best else "none yet", scene.TONE)]

    def draw(state, clock):
        nonlocal news
        walk, name = state["walk"], state["chosen"]
        if name != "climb":
            news = ""
        words, detail = _foot_words(name, waiting, said)
        verb = {"back": "leave", "sign": "read", "house": "knock"}.get(name, "climb")
        return scene.foot_canvas(dict(stops=stops, hero=walk.place, left=walk.left, walking=walk.walking, chosen=name, spots=spots, house=house, labels=labels, story=words,
                                      detail=news or detail, detail_ink=BAD if news else MUTED, facts=facts, keys=(("← →", "walk"), ("Enter", verb), (_esc(), "to the train"))), clock)

    def arrive(name):
        nonlocal said
        if name == "house":
            _cue("scene_talk")
            said = story.neighbour(player)
        return name in ("house", "sign")

    result = explore(key, draw, spots, lambda event: spot_target(event, spots, labels), start="back", first="climb", arrive=arrive)
    if result == "back":
        peak_sounds(False)
        depart("Dragon Peak")
        return
    if waiting is None:
        waiting = rules.Climb.start(player)
        try:
            waiting.save()
        except OSError:
            _cue("scene_refuse")
            game.peak_news = "Could not save, so the climb did not start."
            game.goto = dragon_peak
            return
    game.expedition, game.goto = waiting, ledge


# --------------------------------------------------------------- on a ledge

def _facts(climb):
    parts = [("♥", "Health", f"{round(climb.health * 100)}%", (255, 150, 160)), ("◈", "Gold", api.format_number(climb.gold), GOLD)]
    if climb.gems:
        parts.append(("◆", "Gems", str(climb.gems), (150, 200, 255)))
    if climb.gear:
        parts.append(("◇", "Finds", str(len(climb.gear)), (190, 236, 214)))
    parts.append(("✚", "Potions", str(climb.potions_for(api.player)), GOOD))
    return parts


class _Ledge:
    """What stands on the ledge the hero is on."""

    def __init__(self, climb):
        self.climb, self.stops, self.crew = climb, _stops(), climb.lineup()[1]
        self.paths = climb.paths()
        self.spots = scene.WAKE if climb.ledge >= rules.NEST else scene.REST if climb.resting else scene.path_spots(self.paths, self.crew)
        self.news, climb.news, self.at = climb.news, "", None
        self.look = self.state(self.spots[0].name, scene.START, False, False)

    def path(self, name):
        return self.paths[int(name) - 1] if self.paths else None

    def after(self, name):
        climb, path = self.climb, self.path(name)
        change = path.noise if path else -rules.LULLABY if name == "hum" else 0
        return max(0, min(rules.LOUDEST, climb.noise + change))

    def words(self, name):
        climb, path = self.climb, self.path(name)
        if path is not None:
            asked = path.kind.startswith("scene:")
            return path.text, "Every answer says how loud it is." if asked else f"{path.noise} noise"
        if name == "heal":
            return "Warm your hands, and everything else.", f"Heal {rules.HEAL}%  ·  no noise"
        if name == "hum":
            return "Something slow. Your grandmother knew the words.", f"{rules.LULLABY} noise less"
        if name == "home":
            return "Everything you carry comes home safely.", "This ends the climb."
        naps = beast.naps(climb.noise)
        return ("It sleeps with one blanket, one bench, and one open window." if naps else "It has been waiting. It made tea, and then it drank the tea."), climb.announced() + "."

    def state(self, name, hero, left, walking):
        if self.at is not None and self.at != name:
            self.news = ""
        self.at = name
        story, detail = self.words(name)
        verb = {"heal": "rest", "hum": "hum", "home": "go home", "wake": "fight"}.get(name, "go on")
        return dict(climb=self.climb, stops=self.stops, hero=hero, left=left, walking=walking, chosen=name, spots=self.spots, paths=self.paths, crew=self.crew, after=self.after(name),
                    story=self.news or story, detail=detail, facts=_facts(self.climb), keys=(("← →", "look"), ("Enter", verb), (_esc(), "pause")))

    def draw(self, state, clock):
        walk = state["walk"]
        self.look = self.state(state["chosen"], walk.place, walk.left, walk.walking)
        return scene.ledge_canvas(self.look, clock)


def _climb_to(before, climb):
    """Slide from the old ledge up to the next one."""
    if not api.animations_enabled():
        return
    after = _Ledge.__new__(_Ledge)
    news = climb.news
    after.__init__(climb)
    climb.news = news
    clock, stage = time.monotonic() % 3600, _Look().stage
    first, last = scene.ledge_pixels({**before, "hero": -40}, clock), scene.ledge_pixels(after.look, clock)
    _cue("peak_climb")
    play_frames(.75 / max(.1, api.animation_rate()), lambda t: stage.show(scene.ledge_canvas(after.look, clock, scene.climbing(first, last, t))), skip=_skip)


def _fight(climb):
    from Scripts.functions import EnemyData
    from Scripts.Screens.battle_screen import start_encounter

    peak_sounds(False)
    start_encounter(climb.foes(EnemyData, getattr(api.setting, "battle_difficulty", 1)))


def _question(climb, name):
    """One of the small scenes. It is answered here and now."""
    event, stops = rules.SCENES[name], _stops()
    options = [(answer.label, _cost(answer)) for answer in event.answers]
    picked = ask(event.title, (event.story,), options, ink=scene.TONE, picture=lambda clock: scene.told_pixels(name, stops, clock, climb.ledge), keys=(("↑ ↓", "choose"), ("Enter", "answer")))
    return climb.answer(picked)


def _cost(answer):
    noise = f"{answer.noise} noise" if answer.noise > 0 else f"{-answer.noise} noise less" if answer.noise else "No noise"
    return noise + (f"  ·  costs {-answer.heal}% health" if answer.heal < 0 else "")


def _news(words, notes):
    return words + ("  " + ", ".join(notes) + "." if notes else "")


def ledge():
    """Every ledge, until a fight, a break or the way home."""
    game, player = api.game, api.player
    climb = game.expedition
    if not isinstance(climb, rules.Climb):
        game.goto = dragon_peak
        return
    api.refresh_player_core_stats()
    player.boons = None
    while True:
        if climb.over:
            go_home(climb)
            return
        if climb.spot in ("fight", "dragon"):
            if climb.spot == "dragon" and climb.ledge < rules.NEST:
                _cue("peak_wake")
            _fight(climb)
            return
        peak_sounds(True)
        view, words, notes = _Ledge(climb), "", ()
        if climb.spot:
            words, notes = _question(climb, climb.spot[6:])
        else:
            result = explore(key, view.draw, view.spots + (_START,), lambda event: spot_target(event, view.spots), start="start", first=view.spots[0].name, order=[spot.name for spot in view.spots])
            if result == "back":
                if _pause(climb, view):
                    return
                continue
            if result == "wake":
                climb.spot = "dragon"
                _cue("peak_wake")
                keep(climb)
                continue
            if result == "home":
                go_home(climb)
                return
            if result in ("heal", "hum"):
                _cue(CUES[result])
                words = climb.rest(result)
            else:
                path = view.path(result)
                if path.kind in CUES:
                    _cue(CUES[path.kind])
                    _act(view)
                words, notes = climb.take(path)
        climb.news = _news(words, notes)
        warning = keep(climb)
        if warning:
            climb.news = warning
        if words and climb.spot != "dragon":
            _climb_to(view.look, climb)


def _act(view):
    """The chosen way answers before the hero is gone."""
    if api.animations_enabled():
        clock, stage = time.monotonic() % 3600, _Look().stage
        play_frames(.4 / max(.1, api.animation_rate()), lambda t: stage.show(scene.ledge_canvas({**view.look, "busy": t}, clock + t)), skip=_skip)


def _pause(climb, view):
    """Continue, or leave everything exactly like this. Returns whether the hero leaves."""
    options = [cards.Card("→", (150, 240, 170), "Continue", (("Back to the ledge.", INK),), f"ledge {climb.ledge}" if climb.ledge < rules.NEST else "the nest"),
               cards.Card("♥", (190, 220, 255), "Take a break", (("Your rope stays where it is.", INK),), "the climb goes on")]
    if pick_card("Pause", options, scene.ledge_pixels(view.look, 0), words=[], keys=(("← →", "look"), ("Enter", "choose"), (_esc(), "stay"))) != 1:
        return False
    # Every step is already saved.
    api.game.expedition, api.game.goto = None, dragon_peak
    return True


def go_home(climb):
    """Bank the loot, show it, and return to the foot of the mountain."""
    from Scripts.Screens.homecoming import Return, finds_of, welcome

    game, player = api.game, api.player
    gold, gems, gear = climb.loot()
    gear, balance, won = list(gear), player.money, climb.over
    peak_sounds(False)
    try:
        climb.bank(player)
    except OSError:
        game.peak_news = "Could not save. The climb still waits for you."
        _cue("scene_refuse")
        leave_caves()
        game.goto = dragon_peak
        return
    leave_caves()
    quiet = won and climb.ledge >= rules.NEST and climb.noise < rules.QUIET
    welcome(Return("The dragon yawns!" if won else "Homeward", "It gives you a few things so that you let it sleep." if won else "You climb down very, very quietly.", 3 if won else 1, gold, balance,
                   (("◆", "Gem" if gems == 1 else "Gems", gems, (150, 220, 255)),) if gems else (),
                   (("▲", "Height", "The nest" if climb.ledge >= rules.NEST else f"Ledge {climb.ledge} of {rules.LEDGES}", scene.TONE), ("♪", "Noise", str(climb.noise), scene.CALM)),
                   finds_of(gear), "Quiet as a mouse!" if quiet else "", land="Dragon", cue="peak_won" if won else "cave_home"))
    game.goto = dragon_peak
