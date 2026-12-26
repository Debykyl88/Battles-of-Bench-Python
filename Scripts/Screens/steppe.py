"""The orc camp: arriving, preparing for the next wave, the cook, and the way home."""
import time
from types import SimpleNamespace

from Scripts import functions as api
from Scripts.Steppe import cook, run as rules
from Scripts.audio_controls import effect, reset_effects
from Scripts.console_input import key
from Scripts.Screens import cave_cards as cards, steppe_scene as scene
from Scripts.Screens.canvas import GOLD, INK, MUTED, WIDTH, Pixels, ease_both, mix, play_frames
from Scripts.Screens.cave_rooms import BAD, GOOD, _back, _clicked, _cue, _esc, _Look, _skip, _stops, leave_caves, pick_card
from Scripts.Screens.rooms import explore

CUES = {"fence": "steppe_fence", "oil": "steppe_oil", "stew": "steppe_stew", "stone": "steppe_stone", "drum": "steppe_loose", "bribe": "scene_coins"}
VERBS = {"back": "leave", "cook": "talk", "gate": "open it"}


# --------------------------------------------------------- music and ambience

def steppe_sounds(playing):
    """Wind and a far drum while the hero prepares. Fights and the way home silence them."""
    game = api.game
    if playing == getattr(game, "steppe_wind", False):
        return
    game.steppe_wind = playing
    if playing:
        api.sound("STOP MUSIC")
        game.battle_music_paused, game.duel_music_started = True, False
        api.sound("scene_steppe", channel="ambient")
    else:
        api.sound("STOP scene_steppe")


def hurry_music(wave):
    """The war music gets faster with every wave."""
    effect("speed", 1 + .02 * min(rules.WAVES, wave), bus="music", duration=1.2, layer="steppe")


def leave_steppe():
    """Forget everything the camp changed about the hero and the sounds."""
    reset_effects(name="steppe")
    leave_caves()


# -------------------------------------------------------------- in the camp

def _count(number, word):
    return f"{number} {word}{'' if number == 1 else 's'}"


def _facts(run):
    player, number = api.player, api.format_number
    if run is None:
        feats = getattr(player, "feats", None) or {}
        best = feats.get("steppe_best", 0)
        return [("◈", "Gold", number(player.money), GOLD), ("●", "Drumsticks", number(cook.sticks(player)), (240, 206, 150)), ("⚑", "Best wave", str(best) if best else "none yet", scene.TONE)]
    gold, sticks, gems, _ = run.loot()
    parts = [("♥", "Health", f"{round(run.health * 100)}%", (255, 150, 160)), ("◈", "Gold", number(gold), GOLD), ("●", "Drumsticks", str(sticks), (240, 206, 150))]
    if gems:
        parts.append(("◆", "Gems", str(gems), (150, 200, 255)))
    parts.append(("✚", "Potions", str(run.potions_for(player)), (150, 240, 170)))
    return parts


def _wave_words(run):
    """(story, detail) about who comes next."""
    title, crew = run.coming()
    names = [called or name for name, called in crew]
    kinds = [name for name, _ in crew]
    every = rules.beat_of(run.wave) - (2 if "Drummer" in kinds else 0)
    who = title if len(names) == 1 else f"{title}: {', '.join(names[:-1])} and {names[-1]}"
    return f"Wave {run.wave} of {rules.WAVES}  ·  {who}", f"The drum falls on every {every}{'rd' if every == 3 else 'th'} turn. Whoever acts on it hits 50% harder."


class _Camp:
    """The camp around a run, or around nobody yet."""

    def __init__(self, run=None):
        self.run, self.stops, self.notice, self.bad = run, _stops(), "", False
        self.spots = scene.SPOTS if run is not None else (scene.ROAD, scene.COOK, scene.GATE)
        self.labels = {} if run is not None else {"gate": "Hold the camp"}
        self.at, self.look = None, {}

    def say(self, words, bad=False):
        self.notice, self.bad = words, bad

    def words(self, name):
        run, player = self.run, api.player
        if name == "cook":
            return "“Drumsticks! Give. I have things.”", f"You have {_count(cook.sticks(player), 'drumstick')}." + (" The ones of this run count when you are home." if run else "")
        if run is None:
            if name == "back":
                return "Back to the platform.", "The wind goes the same way."
            return "Ten waves of orcs want their camp back.", "Stay as long as you like. After wave 5 you plant a flag, and your loot is safe."
        if name == "back":
            return "Take a break, or take everything home.", "Loot is only yours once you are home."
        if name == "gate":
            return _wave_words(run)
        left = run.left(player)
        time_left = f"Time for {_count(left, 'more job')} before the next wave." if left else "No time left for more jobs. Open the gate."
        return run.words(player, name), "Done." if name in run.jobs else time_left

    def draw(self, state, clock):
        run, walk, name = self.run, state["walk"], state["chosen"]
        if self.at != name:
            self.at, self.notice = name, self.notice if self.at is None else ""
        story, detail = self.words(name)
        pile = (0, 0, 0, False) if run is None else (run.loot()[0], len(run.loot()[3]), run.loot()[1], run.wave > rules.FLAG)
        verb = "start" if run is None and name == "gate" else VERBS.get(name, "do it")
        self.look = dict(
            stops=self.stops, hero=walk.place, left=walk.left, walking=walk.walking, chosen=name, spot=next(spot for spot in self.spots if spot.name == name), spots=self.spots,
            labels=self.labels, camp=run is not None, coming="x", wave=run.wave if run else 0, jobs=tuple(run.jobs) if run else (), owned=cook.owned(api.player), pile=pile,
            story=story, detail=self.notice or detail, detail_ink=(BAD if self.bad else GOOD) if self.notice else MUTED, facts=_facts(run),
            keys=(("← →", "walk"), ("Enter", verb), (_esc(), "leave" if run else "to the train")))
        return scene.camp_canvas(self.look, clock)

    def work(self, name):
        """Do a job, or say why not."""
        run, player, self.at = self.run, api.player, name
        reason = run.refusal(player, name)
        if reason:
            self.say(reason, True)
            _cue("scene_refuse")
            return
        gained = run.work(player, name)
        self.say(rules.JOBS[name].done + (f"  +{gained}% health" if gained else ""))
        try:
            run.save()
        except OSError:
            self.say("Could not save. This step may be lost if you close the game now.", True)
        _cue(CUES[name])
        if api.animations_enabled():
            clock = time.monotonic()
            self.look.update(jobs=tuple(run.jobs), busy=name, story=self.words(name)[0], detail=self.notice, detail_ink=BAD if self.bad else GOOD, facts=_facts(run))
            stage = _Look().stage
            play_frames(.55 / max(.1, api.animation_rate()), lambda t: stage.show(scene.camp_canvas(self.look, clock + t)), skip=_skip)

    def open_gate(self):
        _cue("steppe_gate")
        if api.animations_enabled():
            clock, stage = time.monotonic(), _Look().stage
            play_frames(.7 / max(.1, api.animation_rate()), lambda t: stage.show(scene.camp_canvas({**self.look, "opening": ease_both(t)}, clock + t)), skip=_skip)

    def visit(self, start, first):
        """Walk around until something ends the visit. Returns what it was."""
        def arrive(name):
            if name == "cook":
                _cue("scene_page")
                cook_table()
                return True
            if self.run is not None and name in rules.JOBS:
                self.work(name)
                return True
            return False
        return explore(key, self.draw, self.spots, lambda event: scene.spot_at(event, self.spots, self.labels), start=start, first=first, arrive=arrive)


def orc_steppe():
    """Arrive at the Orc Steppe, or come back out of the camp."""
    from Scripts.Screens.travel import depart
    from Scripts.Screens.talk_scene import tell

    player, game = api.player, api.game
    player.load()
    leave_steppe()
    steppe_sounds(True)
    while tell("Orc Steppe"):
        pass
    waiting = rules.paused()
    visit = _Camp()
    if waiting is not None:
        visit.labels = {"gate": f"Wave {waiting.wave} waits" if not waiting.over else "Bring it home"}
    news, game.steppe_news = getattr(game, "steppe_news", ""), ""
    if news:
        visit.say(news)
    result = visit.visit("back", "gate")
    if result == "back":
        steppe_sounds(False)
        depart("Orc Steppe")
        return
    if waiting is None:
        waiting = rules.Run.start(player)
        try:
            waiting.save()
        except OSError:
            _cue("scene_refuse")
            game.steppe_news = "Could not save, so the run did not start."
            game.goto = orc_steppe
            return
        if not waiting.hands(player):
            # Nothing can be prepared yet, so the first wave comes at once.
            game.expedition = waiting
            visit.open_gate()
            _fight(waiting)
            return
    game.expedition = waiting
    game.goto = camp


def _fight(run):
    from Scripts.functions import EnemyData
    from Scripts.Screens.battle_screen import start_encounter

    steppe_sounds(False)
    hurry_music(run.wave)
    start_encounter(run.foes(EnemyData, getattr(api.setting, "battle_difficulty", 1), cook.owned(api.player)))


def camp():
    """The break before a wave."""
    game, player = api.game, api.player
    run = game.expedition
    if not isinstance(run, rules.Run):
        game.goto = orc_steppe
        return
    api.refresh_player_core_stats()
    player.boons = None
    steppe_sounds(True)
    if run.over:
        go_home(run)
        return
    raised, run.flag_shown = run.wave == rules.FLAG + 1 and not run.jobs and not getattr(run, "flag_shown", False), True
    visit = _Camp(run)
    if raised:
        _cue("steppe_flag")
        visit.say("You planted your flag. Everything you carry is safe now.")
        while _story():
            pass
    while True:
        result = visit.visit("back" if visit.at is None else visit.at, visit.at or ("stew" if run.health < .75 and run.left(player) else "gate"))
        if result == "gate":
            visit.open_gate()
            _fight(run)
            return
        gold, sticks, gems, gear = run.loot()
        bag = f"{api.format_number(gold)} gold, {_count(sticks, 'drumstick')}" + (f", {_count(gems, 'gem')}" if gems else "") + (f", {_count(len(gear), 'find')}" if gear else "")
        options = [cards.Card("→", (150, 240, 170), "Continue", (("Back to the camp and its jobs.", INK),), "the next wave waits"),
                   cards.Card("♥", (190, 220, 255), "Take a break", (("The camp waits exactly like this.", INK),), "the run goes on"),
                   cards.Card("⌂", (255, 206, 110), "Go home", ((bag + ".", INK),), "the run ends")]
        choice = pick_card("Pause", options, scene.ground(), words=[], keys=(("← →", "look"), ("Enter", "choose"), (_esc(), "stay")))
        if choice == 1:
            # Every step is already saved.
            game.expedition = None
            game.goto = orc_steppe
            return
        if choice == 2:
            go_home(run)
            return


def _story():
    from Scripts.Screens.talk_scene import tell
    return tell("Orc Steppe")


def go_home(run):
    """Bank the loot, show it, and return to the entrance."""
    game, player = api.game, api.player
    gold, sticks, gems, gear = run.loot()
    balance = player.money
    try:
        run.bank(player)
    except OSError:
        game.steppe_news = "Could not save. The run still waits for you."
        _cue("scene_refuse")
        leave_steppe()
        game.goto = orc_steppe
        return
    held = run.wave - 1
    title = "The camp is yours!" if run.over else "Homeward"
    words = "All ten waves. The orcs clap, slowly, and off the beat." if run.over else f"You held the camp for {_count(held, 'wave')}." if held else "You looked at the camp, and it was nice."
    leave_steppe()
    if held:
        from Scripts.Screens.homecoming import Return, finds_of, welcome

        treasure = (*((("◆", "Gem" if gems == 1 else "Gems", gems, (150, 220, 255)),) if gems else ()), *((("●", "Drumstick" if sticks == 1 else "Drumsticks", sticks, (244, 176, 120)),) if sticks else ()))
        welcome(Return(title, words, 3 if run.over else 2 if held >= rules.FLAG else 1, gold, balance, treasure, (("⚑", "Waves held", f"{held} of {rules.WAVES}", (255, 190, 130)),),
                       finds_of(gear), "All ten waves!" if run.over else "", land="Orc", cue="steppe_won" if run.over else "cave_home"))
    else:
        said(title, words, cue="scene_coins")
    game.goto = orc_steppe


def said(title, words, notes=(), *, ink=GOLD, cue="cave_result", picture=None, name="Orc Warchief"):
    """Say how something ended, over the scene, until the player goes on."""
    from Scripts.Screens import duel_art as art
    look, ends = _Look(), max(1.0, .6 + .22 * len(notes))
    base = picture or raised(scene.steppe(True))
    if cue:
        _cue(cue)
    while True:
        t, clock = look.since(), look.clock()
        pixels = base.copy()
        art.draw_hero(pixels, 45, 41, _stops(), clock=clock, hand=(12, 13))
        art.draw_portrait(pixels, name, 70, 41, clock=clock)
        look.stage.show(cards.told_canvas(None, title, words, [(note, GOOD) for note in notes], clock, (), ink=ink, t=t if t < ends else ends, picture=pixels))
        event = look.read(t < ends)
        if _clicked(event) if isinstance(event, dict) else isinstance(event, str) and event != "TIMEOUT":
            if t >= ends or not look.animated:
                return
            look.began -= 9


def raised(pixels, up=20, deep=(22, 16, 24)):
    """A scene moved up, melting into dark ground that has room for words."""
    tall = len(pixels.rows)
    result = Pixels(WIDTH, tall)
    for y in range(tall):
        under = pixels.rows[min(tall - 1, y + up)]
        result.rows[y] = [mix(color, deep, max(0, min(1, (y - 40) / 12))) for color in under]
    return result


# ------------------------------------------------------------------ the cook

def _entries():
    from Scripts.Screens import markets

    player = api.player
    have, goods = cook.owned(player), []
    for upgrade in cook.UPGRADES.values():
        goods.append(SimpleNamespace(key=upgrade.key, icon=upgrade.icon, name=upgrade.name, tint=scene.TONE, price=upgrade.price, owned=upgrade.key in have, thing=None,
                                     lines=[[(upgrade.name, scene.TONE, True)], [(upgrade.text, INK)]]))
    for index, (price, category, parts) in enumerate(cook.gear(player)):
        thing = markets._shown(category, parts)
        goods.append(SimpleNamespace(key=index, icon="◆", name=thing.name, tint=thing.tint, price=price, owned=False, thing=thing, lines=markets._stat_lines(thing)[:4]))
    return goods


def cook_table():
    """Swap drumsticks until the player steps back."""
    look, chosen, note, shown, bought = _Look(), 0, "", None, -99.0
    entries = _entries()
    keys = (("↑ ↓", "look"), ("Enter", "swap"), (_esc(), "step back"))
    while True:
        busy = time.monotonic() - bought < .8
        if busy or look.stage.due() or shown != (chosen, note):
            look.stage.show(scene.cook_canvas(entries, chosen, look.clock(), note, [("●", "Drumsticks", str(cook.sticks(api.player)), (240, 206, 150))], keys, time.monotonic() - bought if look.animated else 9.0))
            shown = chosen, note
        event = look.read(busy)
        buying = False
        if isinstance(event, dict):
            if event.get("event") == "wheel":
                event = "up" if event.get("delta", 0) > 0 else "down"
            else:
                x, index = event.get("x", -1), scene.cook_row(event.get("y", -1) + 1)
                if index is None or not scene.COL - 2 <= x <= scene.COL + 46:
                    continue
                if index != chosen:
                    chosen, note = index, ""
                    _cue("scene_hop")
                buying = _clicked(event)
        if isinstance(event, str) and event != "TIMEOUT":
            if _back(event):
                return
            if event in ("up", "down", "left", "right"):
                chosen, note = (chosen + (1 if event in ("down", "right") else -1)) % len(entries), ""
                _cue("scene_hop", .94 + .02 * chosen)
            elif event in ("enter", "space", " "):
                buying = True
        if not buying:
            continue
        entry = entries[chosen]
        try:
            refused = cook.buy_gear(api.player, entry.key) if entry.thing is not None else cook.buy_upgrade(api.player, entry.key)
        except OSError:
            refused = "Could not save. Nothing was swapped."
        if refused:
            missing = entry.price - cook.sticks(api.player)
            note = {"owned": "This is already yours.", "sticks": f"You need {_count(missing, 'more drumstick')}."}.get(refused, refused)
            _cue("scene_refuse")
        else:
            note, bought = "It is in your storeroom." if entry.thing is not None else "", time.monotonic()
            _cue("steppe_swap")
            entries = _entries()
