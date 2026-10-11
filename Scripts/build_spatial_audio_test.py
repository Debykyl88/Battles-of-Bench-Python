"""Build the standalone test app; uses only Python's standard library and Xcode."""
from pathlib import Path
import platform
import plistlib
import subprocess

root = Path(__file__).resolve().parent.parent
app = root / "build" / "BoB Spatial Audio Test.app"
contents = app / "Contents"
executable = contents / "MacOS" / "BoBSpatialAudioTest"
executable.parent.mkdir(parents=True, exist_ok=True)
subprocess.run([
    "xcrun", "swiftc", "-swift-version", "5", "-parse-as-library", "-target",
    f"{platform.machine()}-apple-macosx12.3", "-framework", "AppKit",
    "-framework", "AVFoundation", str(root / "Scripts" / "spatial_audio_test.swift"),
    "-o", str(executable),
], check=True)
with (contents / "Info.plist").open("wb") as stream:
    plistlib.dump({
        "CFBundleExecutable": executable.name,
        "CFBundleIdentifier": "local.battlesofbench.spatial-audio-test",
        "CFBundleName": "BoB Spatial Audio Test",
        "CFBundleDisplayName": "BoB Spatial Audio Test",
        "CFBundlePackageType": "APPL",
        "CFBundleVersion": "1",
        "CFBundleShortVersionString": "0.1",
        "LSMinimumSystemVersion": "12.3",
        "NSHighResolutionCapable": True,
        "BoBTestTrack": str(root / "Sounds" / "Music" / "main_menu.mp3"),
    }, stream)
# Finder/iCloud may attach metadata to generated bundles on the Desktop.
# Clear extended attributes only inside this generated test app.
subprocess.run(["xattr", "-cr", str(app)], check=True)
subprocess.run(["codesign", "--force", "--sign", "-", str(app)], check=True)
print(app)
