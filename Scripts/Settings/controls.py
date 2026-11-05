"""Menu input preferences."""

SETTINGS = [
    {
        "name": "Mouse controls",
        "attr": "mouse_controls",
        "type": "bool",
        "default": True,
        "description": "Enable mouse controls for menus and battles.",
        "accepted": ['Off', 'On'],
    },
    {
        "name": "Holding confirms after...",
        "attr": "confirmation_hold_duration",
        "type": "slider",
        "display": "duration",
        "min": 0.5,
        "max": 3.0,
        "step": 0.1,
        "default": 1.2,
        "description": "How long do you want to hold your keys to confirm important stuff?",
        "suffix": "s",
        "accepted": "0.5-3.0s",
    },
]
