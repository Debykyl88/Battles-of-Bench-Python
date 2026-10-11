"""Offline audio checks. Never imports main.py or opens a real audio output.

Run from the project root: .venv/bin/python -m Scripts.check_audio_backends
"""
import contextlib
import io
import json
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
        self.stack.enter_context(patch.object(audio, "apple_audio_backend", None))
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
            self.assertEqual(audio.apple_settings()["gains"]["music"], 0)
            self.assertEqual(audio.get_volume("sound"), old_effects)
            self.assertEqual(audio.get_volume("ambient"), old_ambient)
            audio.set_external_music_playing(True)
            refresh.assert_called_once_with(clear_preview=False)
            self.assertEqual(self.settings.read_bytes(), saved)
            self.save(music=4, master=5)
            audio.set_external_music_playing(False)
            self.assertAlmostEqual(audio.get_volume("music"), 0.2)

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
            self.assertEqual(audio.get_volume("music"), 0.8)
            self.save(music=8, mute_music_for_other_apps=True)
            audio._settings_preview["music"] = 3
            self.assertEqual(audio.get_volume("music"), 0)
            audio.set_external_music_playing(False)
            self.assertEqual(audio.get_volume("music"), 0.3)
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

    def test_schema_exposes_persistent_mode(self):
        self.assertEqual(PERSISTENT_DEFAULTS["audio_mode"], "Pygame")
        self.assertIn("Apple Spatialize Stereo", SETTINGS_BY_ATTR["audio_mode"]["choices"])
        self.assertEqual(SETTINGS_BY_ATTR["spatial"]["name"], "Directional sound cues")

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
        self.assertEqual(audio.get_volume("sfx"), 0.4)
        with patch("builtins.open", side_effect=AssertionError("Settings were reread")):
            self.assertTrue(audio.spatial_audio_enabled())
            self.assertEqual(audio.get_volume("sfx"), 0.4)
        self.settings.write_text('{"master":')
        self.assertEqual(audio.get_volume("sfx"), 0.4)
        self.save(disable_audio_completely=True)
        self.assertEqual(audio.get_volume("music"), 0)

    def test_volume_preview_changes_playing_music_without_saving(self):
        self.save(master=10, music=3, audio_mode="Pygame")
        saved = self.settings.read_bytes()
        with patch.object(audio.pygame.mixer.music, "set_volume") as set_volume:
            audio.handle_udp_command("PREVIEW_AUDIO music 8")
            set_volume.assert_called_with(0.8)
            self.assertEqual(audio.get_volume("music"), 0.8)
            self.assertEqual(self.settings.read_bytes(), saved)
            audio.handle_udp_command("REFRESH_AUDIO")
            set_volume.assert_called_with(0.3)
            self.assertEqual(audio.get_volume("music"), 0.3)

    def test_volume_preview_reaches_apple_backend_and_can_be_committed(self):
        self.save(master=10, music=3, audio_mode="Apple Spatialize Stereo")
        backend = Mock()
        audio.apple_audio_backend = backend
        with patch.object(audio.sys, "platform", "darwin"):
            self.assertTrue(audio.preview_audio_settings("PREVIEW_AUDIO master 5"))
            self.assertEqual(backend.send.call_args.args[0], "settings")
            self.assertEqual(backend.send.call_args.kwargs["gains"]["music"], 0.15)
            self.assertEqual(audio.get_volume("music"), 0.15)
            self.save(master=5, music=3, audio_mode="Apple Spatialize Stereo")
            audio.refresh_audio_settings()
            self.assertEqual(audio._settings_preview, {})
            self.assertEqual(audio.get_volume("music"), 0.15)

    def test_volume_preview_rejects_bad_values_without_changing_gain(self):
        self.save(master=10, music=3)
        for command in ("PREVIEW_AUDIO music nan", "PREVIEW_AUDIO music 11",
                        "PREVIEW_AUDIO music -1", "PREVIEW_AUDIO audio_mode 5",
                        "PREVIEW_AUDIO music nope", "PREVIEW_AUDIO music"):
            self.assertFalse(audio.preview_audio_settings(command))
        self.assertEqual(audio.get_volume("music"), 0.3)

    def test_native_commands_preserve_pitch_pan_and_precache(self):
        backend = Mock()
        audio.apple_audio_backend = backend
        (self.root / "test.wav").touch()
        audio.play_sound_thread("test", pitch=1.5, volume_key="sfx", pan=-0.7)
        backend.send.assert_called_with("play", path=str(self.root / "test.wav"),
                                        name="test", pitch=1.5, category="sfx", pan=-0.7, loop=False, fade=0.0)
        audio.handle_udp_command("PRECACHE test 1.5")
        backend.send.assert_called_with("preload", path=str(self.root / "test.wav"), pitch=1.5)
        audio.handle_udp_command("STOP MUSIC")
        backend.send.assert_called_with("stop", name="MUSIC")
        audio.stop_specific_sound("test")
        backend.send.assert_called_with("stop", name="test")
        audio.stop_all_audio()
        backend.send.assert_called_with("stop")

    def test_switching_restarts_selected_music_and_preserves_settings(self):
        backend = Mock()
        audio.active_music_file = str(self.root / "music.wav")
        with patch("Scripts.apple_audio.AppleAudio", return_value=backend), \
             patch.object(audio, "MIXER_AVAILABLE", False), \
             patch.object(audio, "ensure_pygame"), \
             patch.object(audio, "_native_start_music") as standard_music, \
             patch.object(audio.threading, "Thread"), patch.object(audio.sys, "platform", "darwin"):
            self.save(audio_mode="Apple Spatialize Stereo", master=5, music=4, spatial=True)
            audio.refresh_audio_settings()
            self.assertIs(audio.apple_audio_backend, backend)
            self.assertIn(unittest.mock.call("music", path=str(self.root / "music.wav"), name="music", fade=0.0), backend.send.call_args_list)
            self.assertEqual(audio.apple_settings()["gains"]["music"], 0.2)
            self.assertTrue(audio.apple_settings()["directional"])
            self.save(audio_mode="Pygame", master=5, music=4)
            with patch.object(audio, "MIXER_AVAILABLE", True), patch.object(audio.pygame.mixer, "music"), patch.object(audio.pygame.mixer, "stop"):
                audio.refresh_audio_settings()
            self.assertIsNone(audio.apple_audio_backend)
            backend.close.assert_called_once()
            self.assertEqual(audio.active_music_file, str(self.root / "music.wav"))

    def test_unavailable_native_backend_falls_back(self):
        with patch("Scripts.apple_audio.AppleAudio", side_effect=RuntimeError("missing compiler")), \
             patch.object(audio, "MIXER_AVAILABLE", False), \
             patch.object(audio, "ensure_pygame") as fallback, patch.object(audio.sys, "platform", "darwin"):
            self.save(audio_mode="Apple Spatialize Stereo")
            audio.refresh_audio_settings()
            self.assertIsNone(audio.apple_audio_backend)
            fallback.assert_called_once()

    def test_crashed_native_backend_falls_back_on_next_effect(self):
        backend = Mock()
        backend.send.side_effect = BrokenPipeError("helper exited")
        audio.apple_audio_backend = backend
        (self.root / "test.wav").touch()
        with patch.object(audio, "MIXER_AVAILABLE", False), \
             patch.object(audio, "ensure_pygame"), patch.object(audio, "_native_play") as fallback:
            audio.play_sound_thread("test", pitch=1, volume_key="sfx", pan=0)
            self.assertIsNone(audio.apple_audio_backend)
            backend.close.assert_called_once()
            fallback.assert_called_once_with(str(self.root / "test.wav"), 1)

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

    def test_music_argument_is_fade_not_pitch(self):
        backend = Mock()
        audio.apple_audio_backend = backend
        (self.root / "Music").mkdir()
        (self.root / "Music" / "music_xyz.wav").touch()
        for argument, seconds in (("", 0.0), (" 0", 0.0), (" 1", 1.0), (" 2.5", 2.5)):
            parsed = audio.parse_play_request("music_xyz" + argument)
            audio.play_sound_thread(*parsed)
            backend.send.assert_called_with("music", path=str(self.root / "Music" / "music_xyz.wav"),
                                            name="music_xyz", fade=seconds)
        self.assertEqual(audio.parse_play_request("button 1.5")[1], 1.5)
        self.assertIsNone(audio.parse_play_request("button")[1])

    def test_ambient_prefix_loop_fade_stop_and_deduplication(self):
        backend = Mock()
        audio.apple_audio_backend = backend
        for name in ("ambient_forest", "ambience_1"):
            (self.root / (name + ".wav")).touch()
            audio.play_sound_thread(name, volume_key="sound")
            backend.send.assert_called_with("play", path=str(self.root / (name + ".wav")), name=name,
                                            pitch=1.0, category="ambient", pan=0.0, loop=True, fade=3.0)
            count = backend.send.call_count
            audio.play_sound_thread(name)
            self.assertEqual(backend.send.call_count, count)
        audio.handle_udp_command("STOP AMBIENT")
        self.assertFalse(audio.active_ambient)
        backend.send.assert_called_with("stop", name="AMBIENT")
        audio.play_sound_thread("ambience_1")
        audio.stop_specific_sound("ambience_1")
        self.assertFalse(audio.active_ambient)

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
        self.assertAlmostEqual(channel.get_volume(), 0.5, delta=0.01)
        self.save(master=5, ambient=4)
        audio.update_standard_fades(start + 1.5)
        self.assertAlmostEqual(channel.get_volume(), 0.1, delta=0.01)
        self.save(disable_audio_completely=True)
        audio.update_standard_fades(start + 2)
        self.assertEqual(channel.get_volume(), 0)
        self.save(master=5, ambient=4)
        audio.update_standard_fades(start + 4)
        self.assertAlmostEqual(channel.get_volume(), 0.2, delta=0.01)
        # File is only 100ms; channel remains busy beyond its natural end.
        import time
        time.sleep(0.15)
        self.assertTrue(channel.get_busy())
        audio.stop_ambient()
        self.assertFalse(channel.get_busy())

    def test_stopping_an_effect_retains_unrelated_music_and_fade(self):
        audio.apple_audio_backend = Mock()
        audio.active_music_file = "music_xyz.wav"
        audio.music_fade = (123.0, 2.0)
        audio.stop_specific_sound("button")
        self.assertEqual(audio.active_music_file, "music_xyz.wav")
        self.assertEqual(audio.music_fade, (123.0, 2.0))
        audio.stop_specific_sound("music_xyz")
        self.assertIsNone(audio.active_music_file)
        self.assertIsNone(audio.music_fade)

    def test_mode_switch_restarts_ambient_loops(self):
        backend = Mock()
        audio.apple_audio_backend = backend
        (self.root / "ambient_test.wav").touch()
        audio.play_sound_thread("ambient_test")
        self.save(audio_mode="Pygame")
        with patch.object(audio, "MIXER_AVAILABLE", True), patch.object(audio, "ensure_pygame"), \
             patch.object(audio.pygame.mixer, "music"), patch.object(audio, "play_sound_thread") as play:
            audio.refresh_audio_settings()
            play.assert_called_once_with("ambient_test", 1.0)
        backend.close.assert_called_once()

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
        self.assertAlmostEqual(audio.pygame.mixer.music.get_volume(), 0.5, delta=0.01)
        self.save(master=5, music=4)
        audio.refresh_audio_settings()
        self.assertLess(audio.pygame.mixer.music.get_volume(), 0.2)
        audio.update_standard_fades(start + 2)
        self.assertAlmostEqual(audio.pygame.mixer.music.get_volume(), 0.2, delta=0.01)
        audio.stop_music()
        self.assertIsNone(audio.music_fade)


@unittest.skipUnless(os.sys.platform == "darwin", "macOS-only converter")
class NativeConversionChecks(unittest.TestCase):
    def test_native_mixer_and_pcm_buffers(self):
        from Scripts.apple_audio import build_helper
        binary = build_helper(Path(__file__).resolve().parent.parent)
        result = subprocess.run([str(binary), "--check-playback"], check=True,
                                capture_output=True, text=True, timeout=15)
        self.assertIn("Playback fades and lossless panning passed", result.stdout)

    def test_native_stereo_pitch_and_rate_conversion(self):
        from Scripts.apple_audio import build_helper
        binary = build_helper(Path(__file__).resolve().parent.parent)
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            for sample_rate, channels in ((44100, 2), (48000, 1)):
                frames = np.arange(sample_rate)
                left = np.sin(frames * 2 * np.pi * 440 / sample_rate) * 12000
                right = np.sin(frames * 2 * np.pi * 880 / sample_rate) * 6000
                original = np.column_stack((left, right)).astype("<i2") if channels == 2 else left.astype("<i2")
                source = root / "tone.wav"
                with wave.open(str(source), "wb") as stream:
                    stream.setnchannels(channels)
                    stream.setsampwidth(2)
                    stream.setframerate(sample_rate)
                    stream.writeframes(original.tobytes())
                for pitch in (1, 2, 0.5):
                    with self.subTest(sample_rate=sample_rate, channels=channels, pitch=pitch):
                        output = root / "output.pcm"
                        subprocess.run([str(binary), "--decode", str(source), str(pitch), str(output)],
                                       check=True, capture_output=True, timeout=15)
                        decoded = np.fromfile(output, dtype="<f4").reshape(-1, 2)
                        self.assertLessEqual(abs(len(decoded) - round(44100 / pitch)), 2)
                        for channel in (0, 1):
                            spectrum = np.abs(np.fft.rfft(decoded[:, channel]))
                            peak_hz = spectrum.argmax() * 44100 / len(decoded)
                            expected_hz = (880 if channels == 2 and channel == 1 else 440) * pitch
                            self.assertAlmostEqual(peak_hz, expected_hz, delta=2)
                        if sample_rate == 44100 and pitch == 1:
                            np.testing.assert_array_equal(decoded, original.astype(np.float32) / 32768)
                        if channels == 1:
                            np.testing.assert_array_equal(decoded[:, 0], decoded[:, 1])


if __name__ == "__main__":
    unittest.main()
