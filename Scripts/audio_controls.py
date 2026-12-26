"""Small game-facing API for the audio helper's real-time effects."""
import json
import socket


AUDIO_ADDRESS = ("127.0.0.1", 65432)
QUEUE_WAKEUP = b"QUEUE_CHANGED"
# The game has no soundtrack at the moment. While this is off, every music
# command is skipped and the music settings are hidden.
MUSIC = False


def wake_audio_queue():
    """Hint that the durable queue grew. The helper also polls for lost hints."""
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sender:
            sender.setblocking(False)
            sender.sendto(QUEUE_WAKEUP, AUDIO_ADDRESS)
    except OSError:
        pass


def _send(operation, **options):
    from Scripts.functions import sound

    sound("DSP " + json.dumps({"operation": operation, **options}, allow_nan=False))


def effect(effect_name, value=None, *, intensity=1, duration=0, hold=None,
           release=.2, bus="master", layer=None):
    """Apply a named parameter on a bus, optionally releasing after a hold."""
    if value is None:
        value = {"bitcrush": 5, "lowpass": 800, "highpass": 900, "pitch": -6,
                 "speed": .65, "sample_rate": 5200, "gain": 0, "width": 0}.get(effect_name, 1)
    _send("effect", name=layer or f"{bus}:{effect_name}", values={effect_name: value},
          buses=[bus], duration=duration, hold=hold, release=release, intensity=intensity)


def muffle(intensity, duration=.3, *, bus="master"):
    effect("lowpass", 800, duration=duration, intensity=intensity, bus=bus)


def bitcrush(bits=6, duration=.15, *, bus="master"):
    effect("bitcrush", bits, duration=duration, bus=bus)


def fade(gain, duration=.3, *, bus="master"):
    effect("gain", gain, duration=duration, bus=bus)


def duck(bus="music", gain=.4, *, hold=.4, duration=.08, release=.25):
    effect("gain", gain, bus=bus, duration=duration, hold=hold, release=release, layer=f"{bus}:duck")


def reverb(intensity, duration=.5, *, bus="master"):
    effect("reverb", intensity, duration=duration, bus=bus)


def apply_preset(name, duration=None, *, intensity=1):
    _send("preset", name=name, duration=duration, intensity=intensity)


def reset_effects(duration=None, *, name=None):
    _send("clear", name=name, duration=duration)


# Name, what to listen for, intended use, and optional individual effect values.
SOUND_PREVIEWS = (
    ("Pause menu", "The background muffles while a menu click stays clear.", "Pause and settings.", "pause", {}, "scene_ready"),
    ("Aquarium", "Soft underwater filtering and a little reverb.", "Entering the aquarium and leaving it smoothly.", "underwater", {}, None),
    ("Critical hit", "The background briefly slows and muffles around the impact.", "Critical hits and finishing blows.", "critical_hit", {}, "duel_critical"),
    ("Defeat", "The mix deepens, reverberates, slows to a stop and fades.", "The defeat screen.", "death", {}, "duel_loss"),
    ("Low health", "The background narrows and pulses with a heartbeat.", "Warn the player as health falls.", "low_health", {}, None),
    ("Corruption", "A burst of digital crunch, distortion and stutter.", "Glitch or corruption events.", "corruption", {}, None),
    ("Legendary discovery", "The background ducks under a bright reward cue with a tail.", "Reveal a legendary item.", "legendary", {}, "duel_bonus"),
    ("Low-pass filter", "Cuts high frequencies. The mix sounds muffled.", "Water, stun or a pause transition.", None, {"lowpass": 800}, None),
    ("High-pass filter", "Cuts bass. The mix sounds thin or distant.", "Ghosts, memories or a far-away voice.", None, {"highpass": 1300}, None),
    ("Master fade", "The overall volume gradually reaches silence.", "Loading, scene changes or defeat.", None, {"gain": 0}, None),
    ("Bitcrusher", "Reduces bit depth and adds grain to quiet details.", "Retro sound or digital corruption.", None, {"bitcrush": 4}, None),
    ("Sample-rate reduction", "Holds samples longer for a rough digital texture.", "Glitches and degraded playback.", None, {"sample_rate": 3800}, None),
    ("Reverb", "Adds a lingering space around the cue.", "Caves, temples and large rooms.", None, {"reverb": .65}, "duel_critical"),
    ("Echo / delay", "Repeats the cue with a short gap.", "Magic and supernatural events.", None, {"delay": .72}, "duel_critical"),
    ("Distortion", "Adds a harsh edge to the background.", "Rage, heavy attacks and corruption.", None, {"distortion": .75}, None),
    ("Pitch shift", "Changes pitch while the original playback speed stays steady.", "Boss arrivals and transformations.", None, {"pitch": -7}, None),
    ("Slowdown", "Plays slower, with a matching drop in pitch.", "Heavy impacts and finishing blows.", None, {"speed": .55}, None),
    ("Tape stop", "Gradually slows the playback to a halt and fades.", "Dramatic interruptions and defeat.", None, {"speed": 0, "gain": 0}, None),
    ("Stutter / freeze", "Repeats a short slice of the mix.", "Glitches and time manipulation.", None, {"stutter": 1}, None),
    ("Stereo width", "Collapses the left and right channels toward the center.", "Tunnel vision and underwater focus.", None, {"width": 0}, None),
    ("Tremolo", "Rhythmically pulses the volume.", "Curses, unsafe environments and low health.", None, {"tremolo": .72}, None),
    ("Chorus", "Adds a slightly detuned, shimmering layer.", "Enchanting and magical locations.", None, {"chorus": .65}, "duel_bonus"),
    ("Ducking", "Lowers only the background to give a cue space.", "Dialogue, notifications and rewards.", None, {"gain": .28}, "duel_bonus"),
    ("Compression", "Narrows the gap between loud and quiet sounds.", "Keep dynamics consistent in a busy scene.", None, {"compression": 1}, None),
)


def preview_sound(index, *, dry=False):
    _send("preview", index=index, dry=dry)


def stop_sound_preview():
    _send("stop_preview")

