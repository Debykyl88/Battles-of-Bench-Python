"""Menu input preferences."""

SETTINGS = [
    {
        "name": "Mouse controls",
        "attr": "mouse_controls",
        "type": "bool",
        "default": True,
        "description": "Turns on/off your mouse for menu navigation... don't forget, you can only use the keyboard if you turn this off!",
        "accepted": ['Off', 'On'],
    },
    {
        "name": "Hold duration",
        "attr": "confirmation_hold_duration",
        "type": "slider",
        "display": "duration",
        "min": 0.5,
        "max": 3.0,
        "step": 0.1,
        "default": 1.2,
        "description": "If you set your confirmation method to 'Hold', this is how long you need to hold a key or button to confirm an action.",
        "suffix": "s",
        "accepted": "0.5-3.0s",
    },
    {
        "name": "Scroll sensitivity",
        "attr": "scroll_sensitivity",
        "type": "slider",
        "display": "number",
        "min": 0.1,
        "max": 1.0,
        "step": 0.1,
        "default": 1.0,
        "description": "Have a mouse that's slow or have a Mac that's forcing smooth scroll on you? Adjust how fast you scroll! 0.5x means 'two ticks = one scroll'.",
        "suffix": "x",
        "accepted": "0.1x–1x",
    },
]
