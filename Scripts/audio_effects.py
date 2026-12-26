"""Preset definitions and sample-clock DSP for the dedicated audio renderer."""
from dataclasses import dataclass
import math

import numpy as np
import pedalboard as pb

BUSES = ("music", "sfx", "ambient", "ui", "dialogue")
DEFAULTS = {
    "gain": 1.0, "lowpass": 20000.0, "highpass": 20.0, "speed": 1.0,
    "pitch": 0.0, "bitcrush": 16.0, "sample_rate": 44100.0,
    "distortion": 0.0, "reverb": 0.0, "delay": 0.0, "chorus": 0.0,
    "compression": 0.0, "width": 1.0, "tremolo": 0.0, "stutter": 0.0, "heartbeat": 0.0,
}
LIMITS = {
    "gain": (0, 1), "lowpass": (30, 20000), "highpass": (20, 12000),
    "speed": (0, 2), "pitch": (-12, 12), "bitcrush": (1, 16),
    "sample_rate": (500, 44100), "width": (0, 2),
}
DRAMATIC = {"distortion", "tremolo", "stutter", "pitch", "speed", "bitcrush", "sample_rate", "heartbeat"}
GAMEPLAY = ("music", "sfx", "ambient", "dialogue")
# A layer has an attack, optional hold and release. A missing hold stays
# active until that layer is cleared. Different layers can share a bus.
PRESETS = {
    "pause": (GAMEPLAY, {"lowpass": 800, "gain": .4}, .25, None, .3),
    "underwater": (GAMEPLAY, {"lowpass": 2400, "reverb": .23}, .5, None, .5),
    "critical_hit": (("music", "ambient"), {"speed": .65, "lowpass": 1200}, .025, .04, .18),
    "death": (("master",), {"gain": 0, "speed": 0, "pitch": -10, "reverb": .65,
                          "lowpass": 450}, 2, None, .3),
    "low_health": (("music", "ambient"), {"lowpass": 3200, "width": .65, "heartbeat": .35},
                   .35, None, .35),
    "corruption": (("master",), {"bitcrush": 5, "sample_rate": 5200, "stutter": .65,
                               "distortion": .4}, .04, .35, .02),
    "legendary": (("music",), {"gain": .45}, .06, .35, .65),
    "legendary_tail": (("sfx",), {"reverb": .4, "chorus": .2}, .04, .4, .45),
}


def heartbeat_envelopes(frames, rate):
    time = (frames / rate) % .68
    first = np.exp(-((time - .035) / .025) ** 2)
    second = .67 * np.exp(-((time - .16) / .021) ** 2)
    return time, first, second


@dataclass
class Layer:
    buses: tuple
    initial: dict
    target: dict
    start: int
    attack: int
    hold: int | None
    release: int

    def finished(self, frame):
        return self.hold is not None and frame >= self.start + self.attack + self.hold + self.release

    def coefficients(self, frame):
        """Return scale and offset so overlapping layers can restore cleanly."""
        age = frame - self.start
        if age < self.attack:
            progress = age / self.attack
            keys = self.initial.keys() | self.target.keys()
            return {
                key: (
                    self.initial.get(key, (1, 0))[0] * (1 - progress)
                    + self.target.get(key, (1, 0))[0] * progress,
                    self.initial.get(key, (1, 0))[1] * (1 - progress)
                    + self.target.get(key, (1, 0))[1] * progress,
                )
                for key in keys
            }
        if self.hold is None or age <= self.attack + self.hold:
            return self.target
        amount = max(0, 1 - (age - self.attack - self.hold) / max(1, self.release))
        return {key: (1 + (scale - 1) * amount, offset * amount)
                for key, (scale, offset) in self.target.items()}


class Effects:
    def __init__(self, rate):
        self.rate = rate
        self.layers = {}

    def add(self, name, buses, values, frame, attack=0, hold=None, release=.2, intensity=1):
        times = (attack, release) if hold is None else (attack, release, hold)
        if not all(math.isfinite(value) and 0 <= value <= 3600 for value in times):
            raise ValueError("Invalid effect duration")
        if not math.isfinite(intensity) or not 0 <= intensity <= 1:
            raise ValueError("Invalid effect intensity")
        for key, value in values.items():
            low, high = LIMITS.get(key, (0, 1))
            if key not in DEFAULTS or not math.isfinite(value) or not low <= value <= high:
                raise ValueError(f"Invalid {key} value")
        if not buses or any(bus not in (*BUSES, "master") for bus in buses):
            raise ValueError("Unknown audio bus")
        previous = self.layers.get(name)
        initial = previous.coefficients(frame) if previous is not None and previous.buses == buses else {}
        target = {
            key: (1 + (value - 1) * intensity, 0) if key == "gain"
            else (1 - intensity, value * intensity)
            for key, value in values.items()
        }
        self.layers[name] = Layer(
            buses, initial, target, frame, round(attack * self.rate),
            None if hold is None else round(hold * self.rate), round(release * self.rate),
        )

    def clear(self, frame, name=None, duration=None):
        for key, layer in list(self.layers.items()):
            if name is not None and key != name and not (name == "legendary" and key == "legendary_tail"):
                continue
            if duration is None and layer.hold == 0 and layer.attack == 0:
                continue
            release = layer.release if duration is None else round(duration * self.rate)
            self.layers[key] = Layer(layer.buses, {}, layer.coefficients(frame), frame, 0, 0, release)

    def preset(self, name, frame, duration=None, intensity=1):
        if name == "normal":
            self.clear(frame, duration=duration)
            return
        names = ("legendary", "legendary_tail") if name == "legendary" else (name,)
        for key in names:
            buses, values, attack, hold, release = PRESETS[key]
            self.add(key, buses, values, frame, attack if duration is None else duration,
                     hold, release, intensity)

    def values(self, frame, reduced=False):
        result = {bus: DEFAULTS.copy() for bus in (*BUSES, "master")}
        for name, layer in list(self.layers.items()):
            if layer.finished(frame):
                del self.layers[name]
                continue
            coefficients = layer.coefficients(frame)
            for bus in layer.buses:
                for key, (scale, offset) in coefficients.items():
                    if not reduced or key not in DRAMATIC:
                        result[bus][key] = result[bus][key] * scale + offset
        return result


class BusDSP:
    def __init__(self, rate):
        self.rate = rate
        self.plugins = {
            "lowpass": (pb.LowpassFilter(), "cutoff_frequency_hz"),
            "highpass": (pb.HighpassFilter(), "cutoff_frequency_hz"),
            "pitch": (pb.PitchShift(), "semitones"),
            "reverb": (pb.Reverb(room_size=.65, wet_level=1, dry_level=0), None),
            "delay": (pb.Delay(delay_seconds=.22, feedback=.32, mix=1), None),
            "chorus": (pb.Chorus(mix=1), None),
            "compression": (pb.Compressor(threshold_db=-15, ratio=3), None),
            "distortion": (pb.Distortion(drive_db=22), None),
        }
        self.history = np.zeros((round(rate * .08), 2), dtype=np.float32)
        self.history_pos = 0
        self.frozen = None
        self.freeze_pos = 0
        self.held = np.zeros(2, dtype=np.float32)
        self.hold_phase = 0.0
        self.active = set()

    def reset(self):
        for key in self.active:
            self.plugins[key][0].reset()
        self.active.clear()
        self.history.fill(0)
        self.history_pos = 0
        self.frozen = None
        self.held.fill(0)
        self.hold_phase = 0.0

    def process(self, block, values, frame):
        indices = np.arange(len(block))
        for key in ("lowpass", "highpass", "pitch"):
            block = self.plugin(block, key, values[key])
        bits = values["bitcrush"]
        if bits < 15.99:
            steps = 2 ** (bits - 1)
            block = np.round(block * steps) / steps
        sample_rate = values["sample_rate"]
        if sample_rate < self.rate:
            cycles = self.hold_phase + (indices + 1) * sample_rate / self.rate
            crossed = np.diff(np.floor(cycles), prepend=0) > 0
            samples = np.maximum.accumulate(np.where(crossed, indices, -1))
            held = block[np.maximum(samples, 0)].copy()
            held[samples == -1] = self.held
            self.held, self.hold_phase = held[-1].copy(), cycles[-1] % 1
            block = held
        else:
            self.held, self.hold_phase = block[-1].copy(), 0.0
        for key in ("distortion", "chorus", "reverb", "delay", "compression"):
            block = self.plugin(block, key, values[key])
        width = values["width"]
        if width != 1:
            center = block.mean(axis=1, keepdims=True)
            block = center + (block - center) * width
        depth = values["tremolo"]
        if depth:
            pulse = (1 + np.cos((frame + indices) * (2 * np.pi * 1.7 / self.rate))) / 2
            block = block * (1 - depth * pulse[:, None])
        heartbeat = values["heartbeat"]
        if heartbeat:
            _, first, second = heartbeat_envelopes(frame + indices, self.rate)
            block *= (1 - heartbeat * (first + second)[:, None])
        amount = values["stutter"]
        history_indices = (self.history_pos + indices) % len(self.history)
        if amount > 0:
            if self.frozen is None:
                self.frozen = np.roll(self.history, -self.history_pos, axis=0)
                edge = round(self.rate * .003)
                self.frozen[:edge] *= np.linspace(0, 1, edge)[:, None]
                self.frozen[-edge:] *= np.linspace(1, 0, edge)[:, None]
                self.freeze_pos = 0
            repeated = (self.freeze_pos + indices) % len(self.frozen)
            output = block * (1 - amount) + self.frozen[repeated] * amount
            self.freeze_pos = (self.freeze_pos + len(block)) % len(self.frozen)
        else:
            self.frozen = None
            output = block
        self.history[history_indices] = block
        self.history_pos = (self.history_pos + len(block)) % len(self.history)
        return output

    def plugin(self, block, key, value):
        plugin, attribute = self.plugins[key]
        if abs(value - DEFAULTS[key]) < .0001:
            if key in self.active:
                plugin.reset()
                self.active.remove(key)
            return block
        self.active.add(key)
        if attribute is not None:
            setattr(plugin, attribute, value)
            mix = min(1, abs(value) * 2) if key == "pitch" else 1
        else:
            mix = value
        effect = plugin(block.astype(np.float32, copy=False), self.rate, reset=False)
        # Latency-bearing plugins can return less than a block while priming.
        # Keep the output clock running and blend into the available samples.
        if len(effect) < len(block):
            result = block.copy()
            if len(effect):
                result[-len(effect):] += (effect - result[-len(effect):]) * mix
            return result
        return block + (effect - block) * mix
