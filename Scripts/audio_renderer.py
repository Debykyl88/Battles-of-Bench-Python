"""Stream and mix independent audio buses in the game's audio helper."""
from contextlib import contextmanager, ExitStack
from dataclasses import dataclass
import math
import threading

import numpy as np
from pedalboard.io import AudioFile
import sounddevice as sd

if __package__:
    from .audio_effects import BUSES, DEFAULTS, BusDSP, Effects, heartbeat_envelopes
else:
    from audio_effects import BUSES, DEFAULTS, BusDSP, Effects, heartbeat_envelopes


SAMPLE_RATE = 44100
BLOCK_SIZE = 256
PREVIEW_FRAMES = SAMPLE_RATE * 5
RESERVED = {
    "end_excellent": "victory", "end_great": "victory", "end_good": "victory",
    "shop_enchant1": "enchant", "shop_enchant2": "enchant", "woosh_out": "intro",
}


def stereo(samples):
    if samples.shape[0] == 1:
        return np.repeat(samples.T, 2, axis=1)
    return np.ascontiguousarray(samples[:2].T)


@contextmanager
def open_audio(path):
    with ExitStack() as stack:
        reader = stack.enter_context(AudioFile(str(path)))
        if reader.samplerate != SAMPLE_RATE:
            reader = stack.enter_context(reader.resampled_to(SAMPLE_RATE))
        yield reader


@dataclass
class Ramp:
    start: int
    end: int
    initial: float
    target: float

    def gain(self, frame):
        if self.end <= self.start:
            return self.target
        amount = np.clip((frame - self.start) / (self.end - self.start), 0, 1)
        if self.initial == 0:
            return self.target * np.sin(amount * np.pi / 2)
        if self.target == 0:
            return self.initial * np.cos(amount * np.pi / 2)
        return self.initial + (self.target - self.initial) * amount


class Voice:
    def __init__(self, source, name, bus, loop, pitch, pan, ramp, resource, buffered):
        self.source = source
        self.resource = resource
        self.name = name
        self.bus = bus
        self.loop = loop
        self.pitch = pitch
        self.speed = 1.0
        self.pan = np.array([1 - max(0, pan), 1 + min(0, pan)], dtype=np.float32)
        self.ramp = ramp
        self.position = 0.0
        self.buffer = buffered
        self.done = False
        self.removing = False

    def samples(self, speed):
        previous, self.speed = self.speed, speed
        if previous == speed:
            if speed <= 0:
                return np.zeros((BLOCK_SIZE, 2), dtype=np.float32)
            step = speed * self.pitch
            positions = self.position + np.arange(BLOCK_SIZE) * step
            numerical_end = self.position + BLOCK_SIZE * step
        else:
            steps = np.linspace(previous, speed, BLOCK_SIZE) * self.pitch
            trajectory = self.position + np.cumsum(steps)
            positions = np.concatenate(([self.position], trajectory[:-1]))
            numerical_end = trajectory[-1]
        indices = positions.astype(np.int64)
        portion = (positions - indices)[:, None]
        if isinstance(self.source, np.ndarray):
            size = len(self.source)
            if self.loop:
                left = self.source[indices % size]
                right = self.source[(indices + 1) % size]
                self.position = numerical_end % size
            else:
                left = self.source[np.minimum(indices, size - 1)]
                right = self.source[np.minimum(indices + 1, size - 1)]
                self.position = numerical_end
                left[indices >= size] = 0
                right[indices >= size] = 0
                self.done = self.position >= size
        else:
            required = max(indices[-1] + 2, int(numerical_end))
            rewound = False
            while len(self.buffer) < required:
                chunk = stereo(self.source.read(max(4096, required - len(self.buffer))))
                if len(chunk):
                    self.buffer = np.concatenate((self.buffer, chunk))
                    rewound = False
                elif self.loop and not rewound:
                    self.source.seek(0)
                    rewound = True
                else:
                    self.done = True
                    break
            if len(self.buffer) < required:
                self.buffer = np.pad(self.buffer, ((0, required - len(self.buffer)), (0, 0)))
            left, right = self.buffer[indices], self.buffer[indices + 1]
            consumed = int(numerical_end)
            self.buffer = self.buffer[consumed:]
            self.position = numerical_end - consumed
        return (left + (right - left) * portion).astype(np.float32) * self.pan

    def close(self):
        if self.resource is not None:
            self.resource.close()


class Renderer:
    def __init__(self, cache, failure=None, *, effects=True):
        self.cache = cache
        self.cache_lock = threading.Lock()
        self.lock = threading.Lock()
        self.voices = []
        self.frame = 0
        self.effects = Effects(SAMPLE_RATE)
        self.processors = {name: BusDSP(SAMPLE_RATE) for name in (*BUSES, "master")}
        self.gains = dict.fromkeys(BUSES, 1.0)
        self.previous_gains = self.gains.copy()
        self.effect_gains = dict.fromkeys((*BUSES, "master"), 1.0)
        self.reduced = False
        self.muted = False
        self.limiter_gain = 1.0
        self.underruns = 0
        self.stop_event = threading.Event()
        self.stream = None
        self.worker = None
        self.failure = failure
        self.audition = None
        # Without effects every sound plays as it was recorded.
        self.with_effects = effects

    def start(self):
        self.stream = sd.OutputStream(
            samplerate=SAMPLE_RATE, blocksize=BLOCK_SIZE, channels=2,
            dtype="float32", latency=.01,
        )
        try:
            self.stream.start()
        except BaseException:
            self.stream.close()
            raise
        self.worker = threading.Thread(target=self._output, name="game-audio", daemon=True)
        self.worker.start()

    def _output(self):
        failed = None
        try:
            while not self.stop_event.is_set():
                self.underruns += bool(self.stream.write(self.render()))
        except Exception as error:
            failed = error
        finally:
            self.stream.close()
            self.stop()
        if failed is not None and not self.stop_event.is_set() and self.failure is not None:
            self.failure(self, failed)

    def close(self):
        self.stop_event.set()
        if self.worker is not None:
            self.worker.join(timeout=1)
            if self.worker.is_alive():
                self.stream.abort()
                self.worker.join(timeout=1)
        else:
            self.stop()

    def decode(self, path):
        with self.cache_lock:
            samples = self.cache.get(path)
        if samples is None:
            with open_audio(path) as reader:
                samples = stereo(reader.read(reader.frames))
            if not len(samples):
                raise ValueError(f"Empty audio file: {path}")
            with self.cache_lock:
                self.cache[path] = samples
        return samples

    def warm_track(self, path):
        with open_audio(path) as reader:
            reader.read(4096)

    def play(self, path, name, bus, pitch=1, pan=0, fade=0, crossfade=False, *, start=0):
        resource = ExitStack()
        with resource:
            source = resource.enter_context(open_audio(path)) if bus == "music" else self.decode(path)
            if bus == "music" and start:
                source.seek(min(start, max(0, source.frames - 1)))
            buffered = stereo(source.read(4096)) if bus == "music" else None
            if buffered is not None and not len(buffered):
                raise ValueError(f"Empty audio file: {path}")
            return self._start_voice(source, name, bus, pitch, pan, fade, crossfade, resource, buffered)

    def _start_voice(self, source, name, bus, pitch, pan, fade, crossfade, resource, buffered):
        with self.lock:
            if self.stop_event.is_set():
                return 0
            if bus == "music":
                for voice in self.voices[:]:
                    if voice.bus == "music" or (crossfade and voice.bus == "ambient"):
                        if crossfade:
                            gain = float(voice.ramp.gain(self.frame))
                            voice.ramp = Ramp(self.frame, self.frame + round(fade * SAMPLE_RATE), gain, 0)
                            voice.removing = True
                        else:
                            self.voices.remove(voice)
                            voice.close()
            else:
                reserved = RESERVED.get(name)
                for voice in self.voices[:]:
                    if ((bus == "ambient" and voice.name == name)
                            or (reserved is not None and RESERVED.get(voice.name) == reserved)):
                        self.voices.remove(voice)
                        voice.close()
            ramp = Ramp(self.frame, self.frame + round(fade * SAMPLE_RATE), 0, 1)
            self.voices.append(Voice(source, name, bus, bus in ("ambient", "music"),
                                     min(4, max(.05, pitch)), pan, ramp, resource.pop_all(), buffered))
        return 0 if bus == "music" else len(source) / (SAMPLE_RATE * pitch)

    def start_preview(self, track, cue, preset, values, dry=False):
        preview = Renderer({})
        try:
            preview.play(track, "preview_music", "music", fade=.02, start=SAMPLE_RATE * 2)
            if cue is not None:
                cue_bus = "ui" if preset == "pause" else "sfx"
                preview.play(cue, "preview_cue", cue_bus)
            if not dry:
                if preset is not None:
                    preview.effects.preset(preset, 0)
                elif values:
                    # Duck only the backing track. Master fades have no cue.
                    bus = "music" if cue is not None and "gain" in values else "master"
                    attack = 1.8 if bus == "master" and "gain" in values else .12
                    preview.effects.add("preview", (bus,), values, 0, attack=attack)
        except BaseException:
            preview.close()
            raise
        with self.lock:
            self._stop_preview()
            self.audition = preview

    def stop_preview(self):
        with self.lock:
            self._stop_preview()

    def _stop_preview(self):
        if self.audition is not None:
            self.audition.close()
            self.audition = None

    def stop(self, *, name=None, bus=None):
        with self.lock:
            kept = []
            for voice in self.voices:
                if (name is None or name == voice.name) and (bus is None or bus == voice.bus):
                    voice.close()
                else:
                    kept.append(voice)
            self.voices = kept
            if name is None and bus is None:
                self._stop_preview()
                self.effects.layers.clear()
                for processor in self.processors.values():
                    processor.reset()
                self.effect_gains = dict.fromkeys((*BUSES, "master"), 1.0)
                self.limiter_gain = 1.0

    def fade_out(self, bus, seconds):
        with self.lock:
            for voice in self.voices:
                if voice.bus == bus:
                    voice.ramp = Ramp(self.frame, self.frame + round(seconds * SAMPLE_RATE), float(voice.ramp.gain(self.frame)), 0)
                    voice.removing = True

    def update_settings(self, gains, reduced, muted):
        with self.lock:
            self.gains, self.reduced, self.muted = gains, reduced, muted

    def command(self, command):
        with self.lock:
            operation = command["operation"]
            duration = command.get("duration")
            if duration is not None and (not math.isfinite(duration) or not 0 <= duration <= 3600):
                raise ValueError("Invalid effect duration")
            if operation == "preset":
                self.effects.preset(command["name"], self.frame, duration, command.get("intensity", 1))
            elif operation == "clear":
                self.effects.clear(self.frame, command.get("name"), duration)
            elif operation == "effect":
                name = command["name"]
                values = command["values"]
                self.effects.add(name, tuple(command["buses"]), values, self.frame,
                                 0 if duration is None else duration, command.get("hold"),
                                 command.get("release", .2), command.get("intensity", 1))
            else:
                raise ValueError("Unknown effect command")

    def render(self):
        with self.lock:
            if self.audition is not None:
                preview = self.audition
                if preview.frame < PREVIEW_FRAMES:
                    preview.update_settings(self.gains, self.reduced, self.muted)
                    block = preview.render()
                    end = min(1.0, max(0.0, (PREVIEW_FRAMES - preview.frame) / (SAMPLE_RATE * .04)))
                    if end < 1:
                        start = min(1.0, end + BLOCK_SIZE / (SAMPLE_RATE * .04))
                        block *= np.linspace(start, end, BLOCK_SIZE, dtype=np.float32)[:, None]
                    return block
                self._stop_preview()
            frame = self.frame
            values = (self.effects.values(frame + BLOCK_SIZE, self.reduced) if self.with_effects
                      else dict.fromkeys((*BUSES, "master"), DEFAULTS))
            self.frame += BLOCK_SIZE
            master = values["master"]
            buses = {name: np.zeros((BLOCK_SIZE, 2), dtype=np.float32) for name in BUSES}
            positions = frame + np.arange(BLOCK_SIZE)
            for voice in self.voices[:]:
                if voice.removing and frame >= voice.ramp.end:
                    voice.done = True
                if not voice.done:
                    bus = voice.bus
                    try:
                        samples = voice.samples(values[bus]["speed"] * master["speed"])
                        ramp = voice.ramp
                        gain = ramp.gain(positions)[:, None] if ramp.end > ramp.start else ramp.target
                        buses[bus] += samples * gain
                    except Exception as error:
                        print(f"[Audio] Could not continue playing {voice.name}: {error}")
                        voice.done = True
                if voice.done:
                    self.voices.remove(voice)
                    voice.close()
            output = np.zeros_like(buses["music"])
            for name, block in buses.items():
                block = self.processors[name].process(block, values[name], frame)
                gain = np.linspace(self.previous_gains[name], self.gains[name], BLOCK_SIZE, dtype=np.float32)
                effect_gain = np.linspace(self.effect_gains[name], values[name]["gain"], BLOCK_SIZE, dtype=np.float32)
                block = block * (gain * effect_gain)[:, None]
                output += block
                self.effect_gains[name] = values[name]["gain"]
            self.previous_gains = self.gains.copy()
            heartbeat = max(values["music"]["heartbeat"], values["ambient"]["heartbeat"])
            if heartbeat:
                phase, first, second = heartbeat_envelopes(positions, SAMPLE_RATE)
                thump = (first + second) * np.sin(2 * np.pi * 53 * phase)
                output += (thump * heartbeat * self.gains["sfx"] * .12)[:, None]
            output = self.processors["master"].process(output, master, frame)
            gain = np.linspace(self.effect_gains["master"], master["gain"], BLOCK_SIZE, dtype=np.float32)
            self.effect_gains["master"] = master["gain"]
            if self.muted:
                output.fill(0)
            else:
                output *= gain[:, None]
                peak = float(np.max(np.abs(output)))
                ceiling = min(1.0, .98 / peak) if peak else 1.0
                release = min(1.0, self.limiter_gain + BLOCK_SIZE / (SAMPLE_RATE * .08))
                end = min(ceiling, release)
                start = min(self.limiter_gain, end)
                output *= np.linspace(start, end, BLOCK_SIZE, dtype=np.float32)[:, None]
                self.limiter_gain = end
            return output
