"""The notice board in Newfair: three sheets of paper, three small jobs."""
from functools import lru_cache
import math
import random
from textwrap import wrap
import time

from Scripts import board, functions as api
from Scripts.Screens import cave_scene, talk_scene
from Scripts.Screens.canvas import GOLD, HEIGHT, MUTED, WIDTH, Canvas, Pixels, caption, dim, draw_title, ease_out, mix, overshoot, span
from Scripts.Screens.cave_rooms import BAD, _back, _clicked, _cue, _esc, _Look

WHITE, TONE, PAPER, WORDS = (255, 255, 255), (255, 218, 146), (246, 238, 218), (58, 48, 54)
LEFT, WIDE, TOP, LOW = (5, 46, 87), 36, 8, 29
PINS = ((214, 84, 72), (92, 148, 196), (226, 170, 72))


@lru_cache(maxsize=1)
def _wood():
    pixels, rng = Pixels(WIDTH, HEIGHT * 2), random.Random(6)
    for y in range(HEIGHT * 2):
        plank = y // 12
        for x in range(WIDTH):
            grain = math.sin(x * .11 + math.sin(y * .9 + plank * 3) * 1.2 + plank * 5)
            tone = mix((126, 86, 60), (104, 70, 50), .5 + .5 * grain)
            pixels.rows[y][x] = dim(tone, .62 if y % 12 == 11 else (1.04 if y % 12 == 0 else .94) - .35 * abs(x - 63) / 90)
    for _ in range(26):
        # Holes of older notices.
        pixels.dot(rng.randrange(4, 122), rng.randrange(14, 62), (62, 42, 36))
    for left in LEFT:
        pixels.rect(left, TOP * 2, WIDE, (LOW - TOP + 1) * 2, (24, 16, 18), .4)
    return pixels


def board_canvas(notices, chosen, clock, *, story, detail, detail_ink, facts, keys, rewards, name="", stamped=None):
    """stamped is (slot, seconds since its reward was handed over)."""
    pixels = _wood().copy()
    for index, notice in enumerate(notices):
        here = index == chosen
        left, lift = LEFT[index] - 1, 1 if here else 0
        pixels.rect(left, (TOP - 1) * 2 - lift, WIDE, (LOW - TOP + 1) * 2, PAPER if not notice.paid else mix(PAPER, (180, 166, 150), .45))
        if here:
            pixels.rect(left, (TOP - 1) * 2 - lift, WIDE, 1, WHITE)
        # Whoever wrote it, drawn below their own words.
        feet, middle = LOW * 2 - 2, left + WIDE // 2
        if notice.job.who == "dragon":
            talk_scene.art.draw_portrait(pixels, "Dragon", middle - talk_scene.art.foe("Dragon")[1] // 2, feet, clock=clock if here else 0)
        elif notice.job.who == "elder":
            from Scripts.Screens import ruins_scene
            face = Pixels(WIDTH, HEIGHT * 2)
            ruins_scene.elder(face, 63, 57, clock if here else 1)
            for y in range(17, 35):
                for x in range(50, 77):
                    if face.rows[y][x] is not None:
                        pixels.dot(middle + x - 63, feet - 17 + y - 17, face.rows[y][x])
        else:
            talk_scene._figure(pixels, notice.job.who, middle - 7, feet, clock if here else 0)
        pixels.disc(middle, TOP * 2 - 2 - lift, 1.6, PINS[index])
        pixels.dot(middle - 1, TOP * 2 - 3 - lift, WHITE)
        if notice.paid:
            t = stamped[1] if stamped and stamped[0] == notice.slot else 9
            _stamp(pixels, middle, 34, overshoot(span(t, 0, .28)) if t < .28 else 1)
            if t < 1.3:
                for coin in range(18):
                    angle, part = coin * 2.4, t / 1.3
                    pixels.rect(middle + math.cos(angle) * 22 * ease_out(part), 34 + math.sin(angle) * 12 * ease_out(part) + 20 * part * part, 1, 1, (255, 216, 110), 1 - part)
    canvas = Canvas()
    canvas.pixels(1, 1, pixels)
    draw_title(canvas, 2, 3, "Notices", TONE, clock=clock, right=124)
    from Scripts.story import NAMES
    for index, notice in enumerate(notices):
        left, middle = LEFT[index], LEFT[index] + WIDE // 2
        ink = WORDS if not notice.paid else mix(WORDS, PAPER, .4)
        put = lambda row, words, tone, bold=False: canvas.put(row, middle - len(words) // 2, words, tone, bold)
        put(TOP + 1, NAMES[notice.job.who], talk_scene.INKS[notice.job.who], True)
        row = TOP + 3
        for line in wrap(notice.task, WIDE - 4):
            put(row, line, ink, True)
            row += 1
        if not notice.paid:
            for line in wrap(notice.job.words, WIDE - 4):
                put(row, line, mix(ink, PAPER, .25))
                row += 1
            size = 16
            full = round(size * notice.done / notice.goal)
            words = f" {notice.done}/{notice.goal}"
            start = middle - (size + len(words)) // 2
            canvas.put(row + 1, start, "━" * size, (206, 192, 168))
            canvas.put(row + 1, start, "━" * full, (74, 142, 88), True)
            canvas.put(row + 1, start + size, words, (54, 112, 66) if notice.ready else ink, True)
    caption(canvas, 31, [(story, WHITE, True)])
    if detail:
        caption(canvas, 32, [(detail, detail_ink)])
    cave_scene.facts(canvas, 34, facts)
    cave_scene.hint(canvas, 36, 1, WIDTH, keys, ink=TONE)
    return canvas


def _stamp(pixels, x, y, size):
    ink = (74, 142, 88)
    for step in range(96):
        angle = step * math.tau / 96
        for reach in (8, 9):
            pixels.dot(x + math.cos(angle) * reach * size, y + math.sin(angle) * reach * size, ink, .9)
    for dx, dy in ((-4, 0), (-3, 1), (-2, 2), (-1, 3), (0, 2), (1, 1), (2, 0), (3, -1), (4, -2), (5, -3)):
        pixels.rect(x + dx * size, y + dy * size, 1, 3, ink)


def target(event, count):
    x, y = event.get("x", -9) + 1, event.get("y", -9) + 1
    return next((index for index in range(count) if LEFT[index] <= x < LEFT[index] + WIDE and TOP <= y <= LOW), None)


def notice_board():
    from Scripts.Screens.main_menu import mainmenu

    player = api.player
    player.load()
    note, bad, look = "", False, _Look()
    before = player.feats
    if board.pin(player):
        try:
            player.save()
        except OSError:
            # The same jobs are pinned up again next time.
            player.feats = before
            board.pin(player)
    chosen, stamped, at, shown = next((index for index, notice in enumerate(board.notices(player)) if notice.ready), 0), None, -9.0, None
    while True:
        notices = board.notices(player)
        chosen = min(chosen, len(notices) - 1)
        notice, (gold, dust) = notices[chosen], board.pay(player)
        paid = sum(entry.paid for entry in notices)
        if note:
            story, detail, ink = note, "", MUTED
        elif notice.paid:
            story, detail, ink = "Done, stamped and paid.", "New notices go up at midnight.", MUTED
        elif notice.ready:
            story, detail, ink = "Finished! Take your reward.", f"{gold:,} gold and {dust} magic dust" + ("  ·  and a gem, because it is the last one" if paid == len(notices) - 1 else ""), GOLD
        else:
            story, detail, ink = f"{notice.goal - notice.done} to go. It counts by itself.", f"{gold:,} gold and {dust} magic dust. All three together also give a gem.", MUTED
        since = time.monotonic() - at if look.animated else 9.0
        state = chosen, note, paid
        if look.stage.due() or since < 1.4 or shown != state:
            facts = [("✓", "Today", f"{paid}/{len(notices)}", (156, 226, 170)), ("◈", "Gold", api.format_number(player.money), GOLD), ("✦", "Magic dust", api.format_number(player.dust), (192, 226, 248)),
                     ("◆", "Gems", str(player.gems), (206, 180, 255))]
            keys = (("← →", "look"), *((("Enter", "take the reward"),) if notice.ready else ()), (_esc(), "back to the village"))
            look.stage.show(board_canvas(notices, chosen, look.clock(), story=story, detail=detail, detail_ink=BAD if bad else ink, facts=facts, keys=keys, rewards=(gold, dust), stamped=(stamped, since)))
            shown = state
        event, take = look.read(since < 1.4), False
        if isinstance(event, dict):
            if event.get("event") == "wheel":
                event = "left" if event.get("delta", 0) > 0 else "right"
            else:
                found = target(event, len(notices))
                if found is None:
                    continue
                if found != chosen:
                    chosen, note, bad = found, "", False
                    _cue("scene_hop", .94 + .05 * chosen)
                take = _clicked(event)
        if isinstance(event, str) and event != "TIMEOUT":
            if _back(event):
                break
            if event in ("left", "up", "right", "down"):
                chosen, note, bad = (chosen + (1 if event in ("right", "down") else -1)) % len(notices), "", False
                _cue("scene_hop", .94 + .05 * chosen)
            elif len(event) == 1 and "1" <= event <= str(len(notices)):
                chosen, note, bad = int(event) - 1, "", False
                _cue("scene_hop", .94 + .05 * chosen)
            elif event in ("enter", "space", " "):
                take = True
        if take and notices[chosen].ready:
            try:
                won = board.claim(player, notices[chosen].slot)
            except OSError:
                note, bad = "Could not save. The reward is still here.", True
                _cue("scene_refuse")
                continue
            note, bad = f"+{won[0]:,} gold  ·  +{won[1]} magic dust" + (f"  ·  +{won[2]} gem" if won[2] else ""), False
            stamped, at = notices[chosen].slot, time.monotonic()
            _cue("scene_stamp")
        elif take:
            _cue("scene_edge")
    _cue("scene_door")
    api.game.goto = mainmenu
