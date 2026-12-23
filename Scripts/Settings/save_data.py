"""Save recovery preferences."""

BACKUP_COUNT = {
    "name": "Automatic backups to keep",
    "attr": "backup_count",
    "type": "slider",
    "display": "number",
    "min": 0,
    "max": 25,
    "step": 1,
    "default": 3,
    "description": "How many automatic backups do you want to keep? KEEP IN MIND: reducing this number WILL delete any older backups beyond the new limit!",
    "suffix": "",
    "accepted": "0-25",
}

SETTINGS = [
    {
        "name": "Backups",
        "attr": "browse_backups",
        "type": "action",
        "default": "",
        "persistent": False,
        "description": "Create, restore, and delete backups, recover deleted profiles, and set automatic backup retention.",
        "accepted": ["Enter", "Click"],
    },
    {
        "name": "Reset all settings",
        "attr": "reset_settings",
        "type": "action",
        "default": "",
        "persistent": False,
        "description": "Restore default preferences and key bindings.",
        "accepted": ["Enter", "Click"],
    },
]
