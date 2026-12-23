"""Descriptions for the choices shown in expanded Settings rows."""
DESCRIPTIONS = {
    "Number": "Show the exact health value.",
    "Bar": "Show remaining health as a bar.",
    "Both number and bar": "Show the exact value beside the health bar.",
    "Basic": "Show the essential enemy and battle information.",
    "Detailed": "Include extra enemy stats and battle details.",
    "24-hour": "Show times such as 17:30.",
    "12-hour": "Show times such as 05:30 PM.",
    "Automatic": "Follows your clock for a more immersive experience.",
    "Day": "The lively aquarium, with bright blue and lots of fish.",
    "Dusk": "The same aquarium, but with a warm orange glow and fewer fish.",
    "Night": "No fish this time - northern lights instead!",
    "Full": "Write out the full number, such as 1,000,000.",
    "Compact": "Abbreviate large numbers, such as 1M.",
    "Single-tap": "Confirm immediately with one press or click.",
    "Double-tap": "Press or click twice to confirm.",
    "Hold": "Hold the key or button until the progress fills.",
    "Name": "Sort gear alphabetically by name.",
    "Level": "Sort gear by its current level.",
    "Rarity": "Sort gear by its rarity tier.",
    "Ascending": "Show lower values or earlier names first.",
    "Descending": "Show higher values or later names first.",
    "Normal damage": "Compare damage from a non-critical hit.",
    "Critical damage": "Compare damage from a critical hit.",
    "Average damage": "Compare expected damage across normal and critical hits.",
    "All": "Upgrade as many levels as your cap and balance allow.",
    "One at a time": "Upgrade one level per confirmation.",
    "Slashes": "Suggest short flags such as /s.",
    "Words": "Suggest full words such as set.",
}


def choice_description(item, choice):
    return item.get("choice_descriptions", {}).get(choice, DESCRIPTIONS.get(choice, item["description"]))
