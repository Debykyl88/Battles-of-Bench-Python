"""The blacksmith upgrades a whole category at once."""
from Scripts.console_input import key
from Scripts.Screens import smithy_scene as scene
from Scripts.Screens.rooms import explore

STORIES = {
    "back": "The smith nods without looking up.",
    "Weapons": "Every blade, bow and book you own, one level sharper.",
    "Bodywear": "Dents out, plates thicker. All of it.",
    "Helmets": "Your head will thank you later.",
    "Fragments": "Crystal work. The smith charges dust for this one.",
}


def smithy():
    from Scripts import story
    from Scripts.functions import bind, cls, d, format_number, game, player, sound
    from Scripts.player_colors import color_stops
    from Scripts.Screens.batch_upgrade import eligible_items, run_batch_upgrade
    from Scripts.Screens.inventory_screen import inventory, inventory_item_count, storeroom_tints
    from Scripts.Screens.main_menu import mainmenu
    from Scripts.Screens.talk_scene import tell
    from Scripts.Settings.key_labels import settings_key_label

    player.load()
    if tell("Newfair") and story.over(player):
        from Scripts.Screens.ending import ending

        ending()
        game.goto = mainmenu
        return
    categories = [spot.name for spot in scene.SPOTS if spot.name != "back"]
    ready = {category: len(list(eligible_items(category))) for category in categories}
    back = settings_key_label(bind.back)
    look = dict(stops=color_stops(player), counts={category: inventory_item_count(category) for category in categories}, tints=storeroom_tints(),
                back="Esc" if bind.back == "esc" else f"{back}/Esc", facts=(
                    ("◈", "Gold", format_number(getattr(player, "money", 0)), (255, 207, 112)),
                    ("✦", "Magic dust", format_number(getattr(player, "dust", 0)), (192, 226, 248))))

    def draw(state, clock):
        name = state["chosen"]
        amount = ready.get(name, 0)
        detail = "" if name == "back" else f"{amount} of {look['counts'][name]} can be upgraded" if amount else "Nothing to upgrade here right now"
        look.update(chosen=name, hero=state["walk"].place, left=state["walk"].left, walking=state["walk"].walking, story=STORIES[name],
                    detail=((detail, (174, 180, 196)),) if detail else (), heat=1 if amount else 0)
        return scene.smithy_canvas(look, clock)

    first = getattr(game, "sel", None)
    name = explore(key, draw, scene.SPOTS, scene.smithy_target, start=first if first in categories else "Weapons", extra=("i",))
    if name == "back":
        game.items_from = ""
        sound("scene_door", channel="sfx")
        game.goto = mainmenu
    elif name == "i":
        game.items_from = "smithy"
        sound("scene_chest", channel="sfx")
        game.goto = inventory
    else:
        game.sel = name
        run_batch_upgrade(name)
        # The smith's own report is on that screen, so the storeroom stays quiet.
        d.inventory_result = ""
        cls()
        game.goto = smithy
