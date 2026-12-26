"""Offline audio checks. Never imports main.py or opens a real audio output.

Run from the project root: .venv/bin/python -m Scripts.check_audio_backends
"""
import contextlib
import io
import json
import math
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import Mock, patch
import wave

os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"
import numpy as np
from Scripts import sound_player as audio
from Scripts.Settings.schema import PERSISTENT_DEFAULTS, SETTINGS_BY_ATTR


class AudioChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.settings = self.root / "settings.json"
        self.settings.write_text("{}")
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        self.stack.enter_context(patch.object(audio, "VOLUME_FILE_PATH", str(self.settings)))
        self.stack.enter_context(patch.object(audio, "SOUNDS_DIR", str(self.root)))
        self.stack.enter_context(patch.object(audio, "_settings_snapshot", {}))
        self.stack.enter_context(patch.object(audio, "_settings_stamp", None))
        self.stack.enter_context(patch.object(audio, "_settings_preview", {}))
        self.stack.enter_context(patch.object(audio, "external_music_playing", False))
        self.stack.enter_context(patch.object(audio, "active_music_file", None))
        self.stack.enter_context(patch.object(audio, "active_ambient", {}))
        self.stack.enter_context(patch.object(audio, "ambient_fades", {}))
        self.stack.enter_context(patch.object(audio, "music_fade", None))
        self.stack.enter_context(patch.object(audio, "start_fade_worker"))
        self.stack.enter_context(contextlib.redirect_stdout(io.StringIO()))

    def save(self, **settings):
        self.settings.write_text(json.dumps(settings))

    def test_other_players_mute_only_music_and_restore_latest_volume(self):
        self.save(music=8, master=5, sound=6, ambient=7)
        old_effects = audio.get_volume("sound")
        old_ambient = audio.get_volume("ambient")
        saved = self.settings.read_bytes()
        with patch.object(audio, "refresh_audio_settings") as refresh:
            audio.set_external_music_playing(True)
            self.assertEqual(audio.get_volume("music"), 0)
            self.assertEqual(audio.get_volume("sound"), old_effects)
            self.assertEqual(audio.get_volume("ambient"), old_ambient)
            audio.set_external_music_playing(True)
            refresh.assert_called_once_with(clear_preview=False)
            self.assertEqual(self.settings.read_bytes(), saved)
            self.save(music=4, master=5)
            audio.set_external_music_playing(False)
            self.assertAlmostEqual(audio.get_volume("music"), 0.2 * audio.AUDIO_OUTPUT_HEADROOM)

    def test_other_player_mute_also_covers_outgoing_crossfade_music(self):
        incoming = object()
        new_music, old_music = Mock(), Mock()
        new_music.get_sound.return_value = incoming
        stop = Mock()
        stop.is_set.side_effect = [False, True]
        with patch.object(audio, "external_music_playing", True), \
             patch.object(audio, "shutdown_flag", stop), \
             patch.object(audio.time, "monotonic", side_effect=[0, 0.5]):
            audio.fade_music_channels(audio.music_transition_generation, 1,
                                      old_music, 0.8, new_music, incoming, [])
        old_music.set_volume.assert_called_once_with(0)
        new_music.set_volume.assert_called_once_with(0)

    def test_other_player_mute_respects_opt_out_and_preview(self):
        self.save(music=8, mute_music_for_other_apps=False)
        with patch.object(audio, "refresh_audio_settings"):
            audio.set_external_music_playing(True)
            self.assertEqual(audio.get_volume("music"), 0.8 * audio.AUDIO_OUTPUT_HEADROOM)
            self.save(music=8, mute_music_for_other_apps=True)
            audio._settings_preview["music"] = 3
            self.assertEqual(audio.get_volume("music"), 0)
            audio.set_external_music_playing(False)
            self.assertEqual(audio.get_volume("music"), 0.3 * audio.AUDIO_OUTPUT_HEADROOM)
            self.assertEqual(audio._settings_preview, {"music": 3})

    def test_player_watcher_reads_playback_and_recovers_from_errors(self):
        stop = Mock()
        stop.is_set.side_effect = [False, False, False, False, False, True]
        with patch.object(audio.sys, "platform", "darwin"), \
             patch.object(audio, "browser_audio_check", return_value=lambda: False), \
             patch.object(audio, "shutdown_flag", stop), \
             patch.object(audio.os.path, "isdir", return_value=True), \
             patch.object(audio, "set_external_music_playing") as apply, \
             patch.object(audio.subprocess, "run", side_effect=[
                 Mock(returncode=0, stdout="playing\n"),
                 subprocess.TimeoutExpired("osascript", 2),
                 Mock(returncode=1, stderr="Not authorized"),
             ]) as query:
            audio.watch_other_music_players()
        self.assertEqual([call.args for call in apply.call_args_list], [(True,), (False,)])
        self.assertEqual(query.call_count, 3)
        self.assertTrue(all("is running" in call.args[0][-1] for call in query.call_args_list))

    def test_browser_audio_mutes_and_restores_music(self):
        stop = Mock()
        stop.is_set.side_effect = [False, False, False, False, False, False, True]
        browser = Mock(side_effect=[True, False])
        with patch.object(audio.sys, "platform", "darwin"), \
             patch.object(audio, "shutdown_flag", stop), \
             patch.object(audio.os.path, "isdir", return_value=False), \
             patch.object(audio, "browser_audio_check", return_value=browser), \
             patch.object(audio, "set_external_music_playing") as apply:
            audio.watch_other_music_players()
        self.assertEqual([call.args for call in apply.call_args_list], [(True,), (False,)])

    def test_browser_check_recognizes_safari_webkit_audio(self):
        import ctypes
        core_audio, foundation = Mock(), Mock()
        bundle_id = b"com.apple.WebKit.GPU"
        running = 1

        def size(object_id, address, qualifier_size, qualifier, result):
            result._obj.value = 4
            return 0

        def data(object_id, address, qualifier_size, qualifier, size, result):
            selector = address._obj.selector.to_bytes(4, "big")
            if selector == b"prs#":
                result[0] = 42
            elif selector == b"piro":
                result._obj.value = running
            elif selector == b"pbid":
                result._obj.value = 1
            return 0

        def name(string, buffer, capacity, encoding):
            ctypes.memmove(buffer, bundle_id + b"\0", len(bundle_id) + 1)
            return True

        core_audio.AudioObjectGetPropertyDataSize.side_effect = size
        core_audio.AudioObjectGetPropertyData.side_effect = data
        foundation.CFStringGetCString.side_effect = name
        with patch.object(ctypes, "CDLL", side_effect=[core_audio, foundation]):
            check = audio.browser_audio_check()
        self.assertTrue(check())
        running = 0
        self.assertFalse(check())
        running = 1
        bundle_id = b"org.python.python"
        self.assertFalse(check())

    def test_schema_removes_directional_sound_and_dialogue_volume(self):
        self.assertNotIn("audio_mode", PERSISTENT_DEFAULTS)
        self.assertNotIn("audio_mode", SETTINGS_BY_ATTR)
        self.assertNotIn("spatial", SETTINGS_BY_ATTR)
        self.assertNotIn("dialogue", SETTINGS_BY_ATTR)

    def test_cache_eviction_is_lossless_and_honors_recency(self):
        cache = audio.SoundCache(8)
        first = bytes([0, 255, 128, 32])
        cache["a"] = first
        cache["b"] = b"bbbb"
        self.assertIs(cache.get("a"), first)
        cache["c"] = b"cccc"
        self.assertNotIn("b", cache)
        self.assertEqual(cache["a"], first)
        self.assertEqual(cache.bytes, 8)
        cache["a"] = b"aa"
        self.assertEqual(cache.bytes, 6)
        cache["too big"] = bytes(9)
        self.assertNotIn("too big", cache)
        cache.clear()
        self.assertEqual(cache.bytes, 0)

    def test_settings_reuse_and_partial_write_keep_previous_gain(self):
        self.save(master=5, sfx=8, spatial=True)
        self.assertEqual(audio.get_volume("sfx"), 0.4 * audio.AUDIO_OUTPUT_HEADROOM)
        with patch("builtins.open", side_effect=AssertionError("Settings were reread")):
            self.assertFalse(audio.spatial_audio_enabled())
            self.assertEqual(audio.get_volume("sfx"), 0.4 * audio.AUDIO_OUTPUT_HEADROOM)
        self.settings.write_text('{"master":')
        self.assertEqual(audio.get_volume("sfx"), 0.4 * audio.AUDIO_OUTPUT_HEADROOM)
        self.save(disable_audio_completely=True)
        self.assertEqual(audio.get_volume("music"), 0)

    def test_volume_preview_changes_playing_music_without_saving(self):
        self.save(master=10, music=3)
        saved = self.settings.read_bytes()
        with patch.object(audio.pygame.mixer.music, "set_volume") as set_volume:
            audio.handle_udp_command("PREVIEW_AUDIO music 8")
            set_volume.assert_called_with(0.8 * audio.AUDIO_OUTPUT_HEADROOM)
            self.assertEqual(audio.get_volume("music"), 0.8 * audio.AUDIO_OUTPUT_HEADROOM)
            self.assertEqual(self.settings.read_bytes(), saved)
            audio.handle_udp_command("REFRESH_AUDIO")
            set_volume.assert_called_with(0.3 * audio.AUDIO_OUTPUT_HEADROOM)
            self.assertEqual(audio.get_volume("music"), 0.3 * audio.AUDIO_OUTPUT_HEADROOM)


    def test_volume_preview_rejects_bad_values_without_changing_gain(self):
        self.save(master=10, music=3)
        for command in ("PREVIEW_AUDIO music nan", "PREVIEW_AUDIO music 11",
                        "PREVIEW_AUDIO music -1", "PREVIEW_AUDIO audio_mode 5",
                        "PREVIEW_AUDIO music nope", "PREVIEW_AUDIO music"):
            self.assertFalse(audio.preview_audio_settings(command))
        self.assertEqual(audio.get_volume("music"), 0.3 * audio.AUDIO_OUTPUT_HEADROOM)


    def test_pcm_cache_hit_does_not_wait_for_decoder_lock(self):
        cache = audio.SoundCache(8)
        cache["test"] = b"abcd"
        with patch.object(audio, "sound_cache", cache), \
             patch.object(audio, "mixer_lock") as lock:
            self.assertEqual(audio.load_cached_sound("test"), b"abcd")
            lock.__enter__.assert_not_called()

    def test_pygame_stop_survives_cache_eviction(self):
        # Dummy SDL driver exercises real channels without audible output.
        audio.ensure_pygame()
        audio.pygame.mixer.set_num_channels(4)
        self.addCleanup(audio.pygame.mixer.quit)
        samples = np.ones((44100, 2), dtype=np.int16) * 1000
        sound = audio.pygame.sndarray.make_sound(samples)
        channel = audio.pygame.mixer.Channel(1)
        channel.play(sound)
        with patch.object(audio, "channel_sound_names", {1: "evicted"}), \
             patch.object(audio, "sound_cache", audio.SoundCache(8)), \
             patch.object(audio, "pitched_sound_cache", audio.SoundCache(8)):
            self.assertTrue(channel.get_busy())
            audio.stop_specific_sound("evicted")
            self.assertFalse(channel.get_busy())

    def test_pygame_pitch_cache_leaves_base_samples_unchanged(self):
        audio.ensure_pygame()
        self.addCleanup(audio.pygame.mixer.quit)
        original = np.column_stack((np.arange(4000) % 2000, -(np.arange(4000) % 1000))).astype(np.int16)
        sound = audio.pygame.sndarray.make_sound(original)
        with patch.object(audio, "pitched_sound_cache", audio.SoundCache(65536)):
            first = audio.get_pitched_sound("generated", sound, 1.5)
            second = audio.get_pitched_sound("generated", sound, 1.5)
            self.assertIs(first, second)
            self.assertLess(first.get_length(), sound.get_length())
            np.testing.assert_array_equal(audio.pygame.sndarray.array(sound), original)


    def test_dummy_ambient_loop_and_fade_follow_volume_and_mute(self):
        audio.ensure_pygame()
        self.addCleanup(audio.pygame.mixer.quit)
        source = self.root / "ambient_test.wav"
        with wave.open(str(source), "wb") as stream:
            stream.setnchannels(2); stream.setsampwidth(2); stream.setframerate(44100)
            stream.writeframes(np.ones((4410, 2), dtype="<i2").tobytes())
        audio.play_sound_thread("ambient_test")
        channel, sound, start = audio.ambient_fades["ambient_test"]
        self.assertEqual(channel.get_volume(), 0)
        audio.update_standard_fades(start + 1.5)
        self.assertAlmostEqual(channel.get_volume(), 0.5 * audio.AUDIO_OUTPUT_HEADROOM, delta=0.01)
        self.save(master=5, ambient=4)
        audio.update_standard_fades(start + 1.5)
        self.assertAlmostEqual(channel.get_volume(), 0.1 * audio.AUDIO_OUTPUT_HEADROOM, delta=0.01)
        self.save(disable_audio_completely=True)
        audio.update_standard_fades(start + 2)
        self.assertEqual(channel.get_volume(), 0)
        self.save(master=5, ambient=4)
        audio.update_standard_fades(start + 4)
        self.assertAlmostEqual(channel.get_volume(), 0.2 * audio.AUDIO_OUTPUT_HEADROOM, delta=0.01)
        # File is only 100ms; channel remains busy beyond its natural end.
        import time
        time.sleep(0.15)
        self.assertTrue(channel.get_busy())
        audio.stop_ambient()
        self.assertFalse(channel.get_busy())

    def test_crossfade_music_keeps_its_name_when_ambience_is_fading(self):
        audio.ensure_pygame()
        self.addCleanup(audio.pygame.mixer.quit)
        (self.root / "Music").mkdir()
        for path in (self.root / "ambience_underwater.wav", self.root / "Music/day_test.wav"):
            with wave.open(str(path), "wb") as stream:
                stream.setnchannels(2); stream.setsampwidth(2); stream.setframerate(44100)
                stream.writeframes(bytes(44100 * 4))
        with patch.object(audio, "channel_sound_names", {}), \
             patch.object(audio, "channel_categories", {}), \
             patch.object(audio, "music_channel", None), \
             patch.object(audio, "music_channel_id", 0), \
             patch.object(audio.threading, "Thread", return_value=Mock()):
            audio.play_sound_thread("ambience_underwater")
            self.assertIn("ambience_underwater", audio.ambient_fades)
            audio.crossfade_music("day_test", 0.8)
            channel = audio.music_channel
            self.assertEqual(audio.channel_sound_names[audio.music_channel_id], "day_test")
            self.assertTrue(channel.get_busy())
            audio.stop_specific_sound("ambience_underwater")
            self.assertTrue(channel.get_busy())
            audio.stop_specific_sound("day_test")
            self.assertFalse(channel.get_busy())

    def test_stopping_an_effect_retains_unrelated_music_and_fade(self):
        audio.active_music_file = "music_xyz.wav"
        audio.music_fade = (123.0, 2.0)
        audio.stop_specific_sound("button")
        self.assertEqual(audio.active_music_file, "music_xyz.wav")
        self.assertEqual(audio.music_fade, (123.0, 2.0))
        audio.stop_specific_sound("music_xyz")
        self.assertIsNone(audio.active_music_file)
        self.assertIsNone(audio.music_fade)


    def test_standard_music_fade_uses_seconds(self):
        audio.ensure_pygame()
        self.addCleanup(audio.pygame.mixer.quit)
        source = self.root / "music_test.wav"
        with wave.open(str(source), "wb") as stream:
            stream.setnchannels(2); stream.setsampwidth(2); stream.setframerate(44100)
            stream.writeframes(np.ones((44100, 2), dtype="<i2").tobytes())
        audio.play_sound_thread("music_test", 2.0)
        start, duration = audio.music_fade
        self.assertEqual(duration, 2)
        self.assertEqual(audio.pygame.mixer.music.get_volume(), 0)
        audio.update_standard_fades(start + 1)
        self.assertAlmostEqual(audio.pygame.mixer.music.get_volume(), 0.5 * audio.AUDIO_OUTPUT_HEADROOM, delta=0.01)
        self.save(master=5, music=4)
        audio.refresh_audio_settings()
        self.assertLess(audio.pygame.mixer.music.get_volume(), 0.2)
        audio.update_standard_fades(start + 2)
        self.assertAlmostEqual(audio.pygame.mixer.music.get_volume(), 0.2 * audio.AUDIO_OUTPUT_HEADROOM, delta=0.01)
        audio.stop_music()
        self.assertIsNone(audio.music_fade)


class DedicatedRendererChecks(unittest.TestCase):
    def setUp(self):
        try:
            from Scripts.audio_renderer import BLOCK_SIZE, Renderer, SAMPLE_RATE
        except (ImportError, OSError) as error:
            self.skipTest(f"Dedicated audio unavailable: {error}")
        self.block, self.rate = BLOCK_SIZE, SAMPLE_RATE
        self.renderer = Renderer(audio.SoundCache(1024 * 1024))
        self.addCleanup(self.renderer.close)
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.track = str(Path(directory.name) / "mono-48khz.wav")
        with wave.open(self.track, "wb") as stream:
            stream.setnchannels(1)
            stream.setsampwidth(2)
            stream.setframerate(48000)
            stream.writeframes(np.full(2400, 8192, dtype="<i2").tobytes())

    def test_streamed_music_keeps_looping_through_crossfade(self):
        renderer = self.renderer
        renderer.play(self.track, "music_1", "music")
        for _ in range(12):
            block = renderer.render()
            self.assertEqual(block.shape, (self.block, 2))
            self.assertGreater(float(np.abs(block).max()), .15)
        renderer.play(self.track, "music_2", "music", fade=.06, crossfade=True)
        self.assertEqual(len(renderer.voices), 2)
        for _ in range(math.ceil(.08 * self.rate / self.block)):
            self.assertGreater(float(np.abs(renderer.render()).max()), .15)
        self.assertEqual([voice.name for voice in renderer.voices], ["music_2"])

    def test_music_effects_leave_ui_clear_and_release_to_underlying_gain(self):
        renderer = self.renderer
        renderer.play(self.track, "music_1", "music")
        renderer.effects.add("base", ("music",), {"gain": .5}, 0)
        renderer.effects.add("duck", ("music",), {"gain": .5}, 0, hold=.02, release=.04)
        self.assertEqual(renderer.effects.values(self.block)["ui"]["gain"], 1)
        self.assertEqual(renderer.effects.values(self.block)["music"]["gain"], .25)
        for _ in range(math.ceil(.08 * self.rate / self.block)):
            renderer.render()
        self.assertEqual(renderer.effects.values(renderer.frame)["music"]["gain"], .5)
        renderer.effects.add("base", ("music",), {"gain": 1}, renderer.frame, attack=.15)
        midpoint = renderer.frame + round(self.rate * .075)
        self.assertAlmostEqual(renderer.effects.values(midpoint)["music"]["gain"], .75, places=3)

    def test_all_presets_and_dsp_plugins_produce_finite_limited_blocks(self):
        from Scripts.audio_effects import PRESETS

        renderer = self.renderer
        for preset in (*PRESETS, "normal"):
            renderer.play(self.track, "music_1", "music")
            renderer.effects.preset(preset, renderer.frame, duration=0)
            for _ in range(6):
                output = renderer.render()
                self.assertTrue(np.all(np.isfinite(output)), preset)
                self.assertLessEqual(float(np.abs(output).max()), .981, preset)
        renderer.effects.add("extra", ("master",), {
            "highpass": 140, "delay": .5, "compression": .4, "chorus": .17,
            "distortion": .4, "pitch": 3, "tremolo": .35, "stutter": .2,
        }, renderer.frame)
        for _ in range(25):
            self.assertTrue(np.all(np.isfinite(renderer.render())))

    def test_sound_preview_compares_the_same_sample_without_advancing_game_music(self):
        renderer = self.renderer
        renderer.play(self.track, "game_music", "music")
        renderer.render()
        position = renderer.frame, renderer.voices[0].position
        with patch("Scripts.audio_renderer.PREVIEW_FRAMES", self.block * 7):
            renderer.start_preview(self.track, None, None, {"gain": 0}, dry=True)
            dry = [renderer.render() for _ in range(6)]
            renderer.start_preview(self.track, None, None, {"lowpass": 30})
            wet = [renderer.render() for _ in range(6)]
            self.assertTrue(any(not np.allclose(a, b) for a, b in zip(dry, wet)))
            self.assertEqual((renderer.frame, renderer.voices[0].position), position)
            renderer.render()
            renderer.render()
            self.assertIsNone(renderer.audition)
            self.assertGreater(renderer.frame, position[0])

    def test_dedicated_music_uses_slider_gain_and_preserves_external_mute(self):
        renderer = self.renderer
        settings = {"music": 3, "master": 8, "sound": 6}
        with patch.object(audio, "external_music_playing", False):
            audio.update_dedicated_settings(renderer, settings)
            self.assertAlmostEqual(renderer.gains["music"], .24)
            self.assertAlmostEqual(renderer.gains["ui"], .24)
        with patch.object(audio, "external_music_playing", True):
            audio.update_dedicated_settings(renderer, settings)
            self.assertEqual(renderer.gains["music"], 0)
            self.assertAlmostEqual(renderer.gains["ui"], .24)
        settings["mute_music_for_other_apps"] = False
        with patch.object(audio, "external_music_playing", True):
            audio.update_dedicated_settings(renderer, settings)
            self.assertAlmostEqual(renderer.gains["music"], .24)

    def test_noise_cancellation_resists_master_effects_and_leaves_ui_clear(self):
        renderer = self.renderer
        renderer.command({"operation": "noise_control", "mode": "cancellation", "strength": 3})
        renderer.effects.add("silence", ("master",), {"gain": 0}, 0)
        renderer.play(self.track, "background", "music")
        for _ in range(math.ceil(.45 * self.rate / self.block)):
            background = renderer.render()
        peak = float(np.abs(background).max())
        self.assertGreater(peak, .06)
        self.assertLess(peak, .14)
        renderer.play(self.track, "menu_cue", "ui")
        self.assertGreater(float(np.abs(renderer.render()).max()), peak + .18)
        renderer.stop()
        self.assertEqual(renderer.noise_control.mode, "cancellation")

    def test_adaptive_strength_changes_loud_music(self):
        loud = str(Path(self.track).with_name("loud.wav"))
        with wave.open(loud, "wb") as stream:
            stream.setnchannels(1)
            stream.setsampwidth(2)
            stream.setframerate(48000)
            stream.writeframes(np.full(2400, 28000, dtype="<i2").tobytes())
        renderer = self.renderer
        renderer.play(loud, "background", "music")
        for value in (1, 5):
            renderer.command({"operation": "noise_control", "mode": "adaptive", "strength": value})
            for _ in range(35):
                block = renderer.render()
            if value == 1:
                slight = float(np.abs(block).max())
            else:
                self.assertLess(float(np.abs(block).max()), slight * .7)
        renderer.command({"operation": "noise_control", "mode": "transparency", "strength": 3})
        for _ in range(110):
            block = renderer.render()
        self.assertGreater(float(np.abs(block).max()), slight + .12)

    def test_reduced_audio_and_master_mute(self):
        renderer = self.renderer
        renderer.play(self.track, "music_1", "music")
        renderer.effects.preset("corruption", 0, duration=0)
        reduced = renderer.effects.values(0, reduced=True)["master"]
        self.assertEqual((reduced["bitcrush"], reduced["stutter"], reduced["distortion"]), (16, 0, 0))
        renderer.update_settings(renderer.gains, False, True)
        self.assertFalse(np.any(renderer.render()))


if __name__ == "__main__":
    unittest.main()
