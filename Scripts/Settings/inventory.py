SETTINGS = [
    {
        "name": "Protect equipped gear",
        "attr": "protect_equipped_gear",
        "type": "bool",
        "default": True,
        "description": "Like to delete your gear by accident? This will prevent you from salvaging your equipped items.",
        "accepted": ["Off", "On"],
    },
    {
        "name": "Sort items automatically",
        "attr": "sort_items_automatically",
        "type": "bool",
        "default": True,
        "description": "It's in the name. Sorts items automatically!",
        "accepted": ['Off', 'On'],
    },
    {
        "name": "Sort items by...",
        "attr": "inventory_sorting",
        "type": "choice",
        "choices": ['Name', 'Level', 'Rarity'],
        "default": "Name",
        "description": "What do you most want to see when sorting your inventory? Choose a method to sort your items by.",
        "accepted": ['Name', 'Level', 'Rarity'],
    },
    {
        "name": "...and in what order?",
        "attr": "inventory_sort_order",
        "type": "choice",
        "choices": ['Ascending', 'Descending'],
        "default": "Ascending",
        "description": "Reverse the order of your sorting rules!",
        "accepted": ['Ascending', 'Descending'],
    },
    {
        "name": "Remember last selection",
        "attr": "remember_last_inventory_selection",
        "type": "bool",
        "default": False,
        "description": "Busy as a bee, switching between screens? This will remember the last selected item in your inventory.",
        "accepted": ['Off', 'On'],
    },
    {
        "name": "Weapon comparison",
        "attr": "weapon_comparison_metric",
        "type": "choice",
        "choices": ['Normal damage', 'Critical damage', 'Average damage'],
        "default": "Average damage",
        "description": "What do you deem most important when comparing weapons? Choose a metric to compare your weapons by.",
        "accepted": ['Normal damage', 'Critical damage', 'Average damage'],
    },
    {
        "name": "Gear upgrade mode",
        "attr": "item_level_up_mode",
        "type": "choice",
        "choices": ['All', 'One at a time'],
        "value_labels": {'All': 'To max possible level', 'One at a time': 'One level at a time'},
        "default": "All",
        "description": "Upgrade one level at a time or buy as many levels as you can afford.",
        "accepted": ['All', 'One at a time'],
    },
]


SORT_ORDER_LABELS = {
    "Level": {"Ascending": "1 → 100", "Descending": "100 → 1"},
    "Name": {"Ascending": "A → Z", "Descending": "Z → A"},
    "Rarity": {"Ascending": "Common first", "Descending": "Divine first"},
}


def inventory_sort_order_label(settings, value):
    if not getattr(settings, "sort_items_automatically", True):
        return "Sorting off"
    sorting = getattr(settings, "inventory_sorting", "Name")
    return SORT_ORDER_LABELS.get(sorting, {}).get(value, str(value))
