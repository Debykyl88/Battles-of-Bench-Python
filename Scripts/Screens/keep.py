"""The Black Keep: a hall to walk through, a board of vows, and a very polite duel."""
from Scripts import functions as api, keep as rules
from Scripts.console_input import key
from Scripts.Screens import keep_scene as scene
from Scripts.Screens.canvas import MUTED, play_frames
from Scripts.Screens.cave_rooms import _back, _clicked, _cue, _esc, _Look, _skip, _stops, leave_caves
from Scripts.Screens.room_scene import spot_target
from Scripts.Screens.rooms import explore

LETTERS = (
    "“Dear knight. We bet you cannot stand still. Regards, the orcs.”", "“Dear knight. You are still standing still. Respect. Regards, the orcs.”",
    "This one is slightly burnt. It only says “ACHOO”.", "“You may have won a new shield! Reply within ninety years.”", "“Your library book is overdue.” It is dated a century ago.",
    "“Dear knight. Stop sending poems. Regards, the orcs.”", "“Dear neighbour. Your moat is leaking into my cave. So sorry. Mossy.”", "A drawing of the knight. The artist was four, and very fair.",
)
WON = ("“You win! I kneel, my cape goes swish. I had prepared a better... fish.”", "“Defeated! Oh, the noble pain! Do come tomorrow. Bring the rain.”", "“My helmet rings, my verse is spent. That was a lovely accident.”")
LOST = ("“You fell with style, you fell with grace. Please mind the carpet with your face.”", "“I win! I shall not gloat or sing. I wrote eight lines about the thing.”")
YIELDED = ("“You yield? A wise and gentle choice! It also saves my tired voice.”",)


def keep_sounds(playing):
    """An old hall breathes. The duel and the way home silence it."""
    game = api.game
    if playing == getattr(game, "keep_hall", False):
        return
    game.keep_hall = playing
    if playing:
        api.sound("STOP MUSIC")
        game.battle_music_paused, game.duel_music_started = True, False
        api.sound("scene_keep", channel="ambient")
    else:
        api.sound("STOP scene_keep")


def _feats():
    return getattr(api.player, "feats", None) or {}


def _pick(lines, salt=0):
    return lines[(_feats().get("keep_wins", 0) + salt) % len(lines)]


def _news(duel):
    """What the knight says when the hero comes back from a duel."""
    if duel is None or not duel.news:
        return ""
    how, *rest = duel.news
    if how == "won":
        gems = rest[2]
        return _pick(WON) + (f"  +{gems} gem{'s' if gems != 1 else ''}" if gems else "")
    return _pick(LOST if how == "lost" else YIELDED, len(duel.vows))


class _Hall:
    def __init__(self, notice=""):
        self.stops, self.notice, self.at = _stops(), notice, None
        self.letter = self.page = 0
        self.look = {}

    def words(self, name):
        sworn = api.game.keep_vows
        if name == "back":
            return "Back to the platform.", "He will wave until you are out of sight."
        if name == "book":
            return "The guest book. It has one very empty page.", ""
        if name == "letters":
            return "A hundred years of letters. None of them were opened.", ""
        if name == "board":
            return "Swear to fight without something, and the reward grows.", f"{len(sworn)} of 8 sworn." if sworn else "Every vow you ever kept lights a candle."
        return "A duel at equal strength, whatever you wear.", f"Reward ×{rules.sworn_pay(sworn):.4g}.  No potions, no helpers. Losing costs nothing."

    def facts(self):
        feats, number = _feats(), api.format_number
        return [("⚔", "Duels won", number(feats.get("keep_wins", 0)), scene.TONE), ("●", "Candles", f"{len(rules.kept(api.player))} of 8", (255, 206, 120)), ("◆", "Gems", number(getattr(api.player, "gems", 0)), (150, 200, 255))]

    def draw(self, state, clock):
        name, walk = state["chosen"], state["walk"]
        if name != self.at:
            self.at, self.notice = name, self.notice if self.at is None else ""
        story, detail = self.words(name)
        self.look = dict(stops=self.stops, hero=walk.place, left=walk.left, walking=walk.walking, chosen=name, spot=next(spot for spot in scene.SPOTS if spot.name == name),
                         lit=rules.kept(api.player), sworn=api.game.keep_vows, story=story, detail=self.notice or detail, detail_ink=(236, 226, 204) if self.notice else MUTED, facts=self.facts(),
                         keys=(("← →", "walk"), ("Enter", {"back": "leave", "knight": "duel", "board": "swear"}.get(name, "read")), (_esc(), "to the train")))
        return scene.hall_canvas(self.look, clock)

    def arrive(self, name):
        # A key can open something before the hero was seen there.
        self.at = name
        if name == "book":
            wins = _feats().get("keep_wins", 0)
            visits = f"{api.player.name}, {wins} time{'s' if wins != 1 else ''}. He drew a small star each time." if wins else f"{api.player.name}, just now. The ink is still wet."
            pages = ("The entry before yours is a hundred years old: “Wrong castle, sorry.”", f"Yours: {visits}", "In the back he practised rhymes for “visitor”. There are none.")
            self.notice, self.page = pages[self.page % len(pages)], self.page + 1
            _cue("keep_quill")
            return True
        if name == "letters":
            self.notice, self.letter = LETTERS[self.letter % len(LETTERS)], self.letter + 1
            _cue("keep_letter")
            return True
        if name == "board":
            _cue("scene_page")
            vow_board()
            return True
        return False


def black_keep():
    """Arrive in the hall, or come back to it after a duel."""
    from Scripts.functions import EnemyData
    from Scripts.Screens.battle_screen import start_encounter
    from Scripts.Screens.travel import depart
    from Scripts.Screens.talk_scene import tell
    from Scripts.wares import today

    game, player = api.game, api.player
    duel = game.expedition if isinstance(getattr(game, "expedition", None), rules.Duel) else None
    if duel is None:
        player.load()
    game.keep_vows = duel.vows if duel else getattr(game, "keep_vows", frozenset())
    leave_caves()
    keep_sounds(True)
    while tell("Black Keep"):
        pass
    visit = _Hall(_news(duel))
    result = explore(key, visit.draw, scene.SPOTS, lambda event: spot_target(event, scene.SPOTS), start="knight" if duel else "back", first="knight", arrive=visit.arrive)
    keep_sounds(False)
    if result == "back":
        game.keep_vows = frozenset()
        depart("Black Keep")
        return
    _cue("keep_bow")
    if api.animations_enabled():
        stage, began = _Look().stage, _Look().clock()
        play_frames(.8 / max(.1, api.animation_rate()), lambda t: stage.show(scene.hall_canvas({**visit.look, "bow": min(1, 2.6 * min(t, 1 - t))}, began + t)), skip=_skip)
    game.expedition = rules.Duel(game.keep_vows, today())
    start_encounter(game.expedition.opponent(player, EnemyData))


def vow_board():
    """Swear and take back until the player steps away."""
    game, look, chosen, shown = api.game, _Look(), 0, None
    names, lit = list(rules.VOWS), rules.kept(api.player)
    keys = (("← ↑ ↓ →", "look"), ("Enter", "swear"), (_esc(), "step back"))
    while True:
        if look.stage.due() or shown != (chosen, game.keep_vows):
            on = names[chosen] in game.keep_vows
            look.stage.show(scene.board_canvas(game.keep_vows, lit, chosen, look.clock(), rules.sworn_pay(game.keep_vows), (keys[0], ("Enter", "take it back" if on else "swear"), keys[2])))
            shown = chosen, game.keep_vows
        event = look.read()
        swear = False
        if isinstance(event, dict):
            if event.get("event") == "wheel":
                event = "up" if event.get("delta", 0) > 0 else "down"
            else:
                index = scene.vow_at(event)
                if index is None:
                    continue
                if index != chosen:
                    chosen = index
                    _cue("scene_hop")
                swear = _clicked(event)
        if isinstance(event, str) and event != "TIMEOUT":
            if _back(event):
                return
            step = {"up": -1, "down": 1, "left": -4, "right": 4}.get(event)
            if step:
                chosen = (chosen + step) % len(names)
                _cue("scene_hop", .94 + .02 * chosen)
            elif len(event) == 1 and "1" <= event <= "8":
                chosen, swear = int(event) - 1, True
            elif event in ("enter", "space", " "):
                swear = True
        if swear:
            fresh = names[chosen] not in game.keep_vows
            game.keep_vows = game.keep_vows ^ {names[chosen]}
            _cue("keep_candle" if fresh else "keep_snuff", 1 + .03 * len(game.keep_vows) if fresh else 1)
