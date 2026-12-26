import random

from Scripts.audio_controls import MUSIC


HOUSE_MUSIC_TRACKS = {
    "Nightly": "night_3",
    "Memories": "night_2",
    "Brave Haven (Day)": "night_4",
    "Home": "night_5",
    "Shores": "night_6",
    "Ebb": "night_7",
    "Escape by Night": "escape_by_night",
}


def choose_house_music(selection):
    return HOUSE_MUSIC_TRACKS.get(selection) or random.choice(tuple(HOUSE_MUSIC_TRACKS.values()))


def volume_setting(name, attr, default, description):
    return {
        "name": name,
        "attr": attr,
        "type": "slider",
        "min": 0,
        "max": 10,
        "step": 1,
        "display": "volume",
        "default": default,
        "description": description,
        "accepted": "Off / 10%-100%",
    }


SETTINGS = [
    {
        "name": "Master volume",
        "attr": "master",
        "type": "slider",
        "min": 0,
        "max": 10,
        "step": 1,
        "display": "volume",
        "default": 10,
        "description": "The main dial. Controls how loud the entire game is.",
        "accepted": "Off / 10%-100%",
    },
    {
        "name": "Mute all audio",
        "attr": "disable_audio_completely",
        "type": "bool",
        "default": False,
        "description": "Silence all game audio temporarily. Turning this back off will revert your previous sound preferences!",
        "accepted": ['Off', 'On'],
    },
    {
        "name": "Music volume",
        "attr": "music",
        "type": "slider",
        "min": 0,
        "max": 10,
        "step": 1,
        "display": "volume",
        "default": 3,
        "description": "Adjust the soundtrack volume.",
        "accepted": "Off / 10%-100%",
    },
    {
        "name": "UI sound volume",
        "attr": "sound",
        "type": "slider",
        "min": 0,
        "max": 10,
        "step": 1,
        "display": "volume",
        "default": 10,
        "description": "Controls button clicks, selection chimes, and UI feedback. Basically everything that isn't combat.",
        "accepted": "Off / 10%-100%",
    },
    {
        "name": "Menu feedback sounds",
        "attr": "menu_feedback_sounds",
        "type": "bool",
        "default": True,
        "description": "Play a cue when you navigate menus or change a selection.",
        "accepted": ['Off', 'On'],
    },
    {
        "name": "Battle SFX volume",
        "attr": "sfx",
        "type": "slider",
        "min": 0,
        "max": 10,
        "step": 1,
        "display": "volume",
        "default": 10,
        "description": "Adjust the volume of combat hits and abilities.",
        "accepted": "Off / 10%-100%",
    },
    {
        "name": "Ambient sound volume",
        "attr": "ambient",
        "type": "slider",
        "min": 0,
        "max": 10,
        "step": 1,
        "display": "volume",
        "default": 10,
        "description": "Controls looping ambient sounds... those little noises the aquarium or animals in the night make.",
        "accepted": "Off / 10%-100%",
    },
    {
        "name": "Mute music for other apps",
        "attr": "mute_music_for_other_apps",
        "type": "bool",
        "default": True,
        "description": "On macOS, mute the game soundtrack while another app is playing audio.",
        "accepted": ["Off", "On"],
    },
    {
        "name": "Music selection",
        "attr": "music_selection",
        "type": "choice",
        "default": "Automatic",
        "choices": ("Automatic", *HOUSE_MUSIC_TRACKS),
        "description": "Choose the soundtrack for the house and village.",
        "accepted": "Automatic or a track from the rotation",
        "choice_descriptions": {
            "Automatic": "Pick a random track from the rotation.",
        },
    },
]

# Kept in the settings file, so they return as they were once the game has music again.
MUSIC_SETTINGS = {item["attr"]: item["default"] for item in SETTINGS
                  if item["attr"] in ("music", "mute_music_for_other_apps", "music_selection")}
if not MUSIC:
    SETTINGS = [item for item in SETTINGS if item["attr"] not in MUSIC_SETTINGS]
