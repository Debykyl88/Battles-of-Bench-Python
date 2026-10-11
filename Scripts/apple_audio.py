"""Persistent macOS AVFoundation helper. No imports from the game UI."""
import json
import hashlib
import os
from pathlib import Path
import platform
import plistlib
import select
import shutil
import subprocess
import sys
import threading
import tempfile


def build_helper(root, log=None):
    root = Path(root)
    source = root / "Scripts" / "apple_audio.swift"
    app = root / "build" / "BoB Apple Audio.app"
    contents = app / "Contents"
    binary = contents / "MacOS" / "BoBAppleAudio"
    stamp = root / "build" / "apple_audio_build.json"
    expected = {"source": hashlib.sha256(source.read_bytes()).hexdigest(),
                "arch": platform.machine(), "buildRevision": 3}
    try:
        if binary.is_file() and os.access(binary, os.X_OK) and (contents / "Info.plist").is_file() and json.loads(stamp.read_text()) == expected:
            return binary
    except (OSError, ValueError):
        pass
    # Build and sign away from the Desktop: its file provider can reattach
    # Finder attributes between xattr and codesign and cause intermittent
    # signing failures. Only replace our generated bundle after success.
    with tempfile.TemporaryDirectory(prefix="bob-apple-audio-") as directory:
        staged_app = Path(directory) / app.name
        staged_contents = staged_app / "Contents"
        staged_binary = staged_contents / "MacOS" / binary.name
        staged_binary.parent.mkdir(parents=True)
        subprocess.run([
            "xcrun", "swiftc", "-swift-version", "5", "-parse-as-library", "-O",
            "-target", f"{platform.machine()}-apple-macosx12.3",
            "-framework", "AppKit", "-framework", "AVFoundation",
            str(source), "-o", str(staged_binary),
        ], check=True, timeout=120, stdout=log, stderr=log)
        with (staged_contents / "Info.plist").open("wb") as stream:
            plistlib.dump({
                "CFBundleExecutable": binary.name,
                "CFBundleIdentifier": "local.battlesofbench.apple-audio",
                "CFBundleName": "BoB Apple Audio",
                "CFBundleDisplayName": "BoB Apple Audio",
                "CFBundlePackageType": "APPL",
                "CFBundleVersion": "1",
                "LSMinimumSystemVersion": "12.3",
                "LSUIElement": True,
            }, stream)
        subprocess.run(["xattr", "-cr", str(staged_app)], check=True, stdout=log, stderr=log)
        subprocess.run(["codesign", "--force", "--sign", "-", str(staged_app)], check=True, stdout=log, stderr=log)
        if app.exists():
            shutil.rmtree(app)  # this generated app can always be rebuilt
        app.parent.mkdir(parents=True, exist_ok=True)
        # copy preserves executable mode without copying extended attributes.
        shutil.copytree(staged_app, app, copy_function=shutil.copy)
    # Store the successful build fingerprint outside the signed app. A failed
    # compile/sign must never mark a stale or partial bundle as up to date.
    stamp.write_text(json.dumps(expected))
    return binary


class AppleAudio:
    def __init__(self, root):
        if sys.platform != "darwin":
            raise RuntimeError("Apple Spatialize Stereo requires macOS")
        self._lock = threading.RLock()
        self._log = None
        self.process = None
        try:
            (Path(root) / "build").mkdir(parents=True, exist_ok=True)
            self._log = (Path(root) / "build" / "apple_audio.log").open("a")
            binary = build_helper(root, log=self._log)
            self.process = subprocess.Popen(
                [str(binary)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                stderr=self._log, text=True, bufsize=1,
            )
            ready, _, _ = select.select([self.process.stdout], [], [], 10)
            if not ready or self.process.stdout.readline().strip() != "READY":
                raise RuntimeError("Apple audio helper did not become ready; see build/apple_audio.log")
        except Exception:
            self.close()
            raise

    def send(self, op, **payload):
        with self._lock:
            if self.process is None or self.process.poll() is not None:
                raise RuntimeError("Apple audio helper stopped; see build/apple_audio.log")
            self.process.stdin.write(json.dumps({"op": op, **payload}, allow_nan=False) + "\n")
            self.process.stdin.flush()

    def close(self):
        with self._lock:
            process = self.process
            if process is not None:
                if process.poll() is None:
                    try:
                        self.send("quit")
                        process.wait(timeout=2)
                    except (OSError, RuntimeError, subprocess.TimeoutExpired):
                        process.kill()
                        process.wait(timeout=2)
                for stream in (process.stdin, process.stdout):
                    if stream:
                        stream.close()
                self.process = None
            if self._log:
                self._log.close()
                self._log = None


if __name__ == "__main__":
    print(build_helper(Path(__file__).resolve().parent.parent))
