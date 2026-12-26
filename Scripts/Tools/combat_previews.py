"""Combat highlights on local fighters, without taking any turns."""
from types import SimpleNamespace

from Scripts import encounters
from Scripts.Classes.duel import ARROWS, DuelState
from Scripts.Classes.roster import CLASSES
from Scripts.Screens import battle_motion as motion, battle_screen as battle
from Scripts.Screens.battle_layout import combat_canvas
from Scripts.Screens.canvas import ease_out, flashes, span
from Scripts.Tools.preview import Clip

LEVEL = 25
DISPLAY = SimpleNamespace(battle_details="Detailed", battle_log=False, player_health_display="Both number and bar",
                          battle_health_display="Both number and bar")


def _hero(kind):
    hero = SimpleNamespace(name=CLASSES[kind].name, player_class=kind, level=LEVEL, total_hp=1000, hp=760,
                           total_dmg=310, total_def=18, speed=104, healing_potions=3)
    hero.duel_state = DuelState(hero)
    return hero


def _foe(name):
    return encounters.scaled_locals((name,), LEVEL, SimpleNamespace, condition="Clear skies")


def _action(title, move, foe, kind="warrior", *, amount=0, critical=False, blows=1, heading="", before=0, peak=.24):
    """One move, including its windup. Health trails are sampled from the same clock as the actors."""
    hero = _hero(kind)
    windup = battle.BEATS["windup"] if move in battle.WINDUP_CUES else 0
    beat = "finish" if move == "phase" else "impact"
    duration = battle.BEATS[beat] * battle.PACE.get(move, 1)
    if move == "ult":
        windup *= 1.7
        duration *= 1.3
        hero.duel_state.ultimate = hero.duel_state.full
    lands = .16 if move == "ult" else motion.lands_at(kind, move) + .02

    def draw(t):
        winding = t < windup
        part = t / windup if winding else span(t, windup, windup + duration)
        shot = motion.direct(move, "windup" if winding else beat, part, foe.name, kind=kind, amount=amount,
                             critical=critical, blows=blows, prevented=0, guard=kind, plan=foe.intent)
        shot.who, shot.before, shot.moved = foe, before, span(part, .35, .8)
        if not flashes():
            shot.hero.flash = shot.foe.flash = 0
            shot.shake, shot.light = (0, 0), 1
            shot.under.clear()
        view = {}
        if amount:
            hit = 0 if winding else part
            view[id(foe)] = foe.hp - amount * ease_out(span(hit, lands, lands + .2))
            view[id(foe), "ghost"] = foe.hp - amount * ease_out(span(hit, lands + .25, .9))
        return combat_canvas(hero, foe, DISPLAY, "space", True, clock=t, shot=shot, view=view,
                             banner=max(.001, part) if heading else 0, heading=heading)

    if move in battle.QUIET_CUES:
        cues = ((0, battle.QUIET_CUES[move]),)
    else:
        start, hit = battle.CLASS_CUES.get(kind, {}).get(move) or (battle.WINDUP_CUES[move], battle.IMPACT_CUES[move])
        cues = ((0, start), (windup, "duel_critical" if critical else hit))
    return Clip(title, windup + duration, draw, cues, still=(windup + peak * duration) / (windup + duration))


def _phases():
    for name, phase in encounters.PHASES.items():
        foe = _foe(name)
        foe.hp = foe.max_hp // 2
        encounters.enter_phase(foe)
        yield _action(f"{name}: {phase.name}", "phase", foe, before=1, heading=phase.name, peak=.61)


def groups():
    blows = {"ranger": ARROWS, "mage": 2}
    yield "Combat highlights", (
        *(_action(f"{hero.name}: {hero.moves['ult'].name}", "ult", _foe("Dark Knight"), kind,
                  amount=round(hero.moves["ult"].base * 2.5), blows=blows.get(kind, 1)) for kind, hero in CLASSES.items()),
        _action("Warrior: critical strike", "attack", _foe("Orc"), amount=460, critical=True),
        *_phases(),
    )
