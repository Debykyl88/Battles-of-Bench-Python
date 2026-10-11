"""Five save slots, using the game's existing files as the active working save."""
import json
import os
import tempfile
import time
import zipfile
from pathlib import Path, PurePosixPath


class ProfileStore:
    def __init__(self, root):
        self.root = Path(root)
        self.directory = self.root / "Profiles"
        self.manifest = self.directory / "active.json"
        self.journal = self.directory / "switch.json"
        self.active = 1
        if self.manifest.exists():
            self.active = self._slot(json.loads(self.manifest.read_text())["active"])
        # Recover before PlayerData or any other loader sees a partial switch.
        if self.journal.exists():
            pending = json.loads(self.journal.read_text())
            previous, target = self._slot(pending["from"]), self._slot(pending["to"])
            if self.active != target:
                self._restore(self._read_slot(previous))
                self._write(self.manifest, json.dumps({"active": previous}).encode())
                self.active = previous
            self.journal.unlink()

    @staticmethod
    def _slot(slot):
        if isinstance(slot, bool) or not isinstance(slot, int) or not 1 <= slot <= 5:
            raise ValueError("Choose a profile from 1 to 5.")
        return slot

    @staticmethod
    def _name(name):
        name = str(name).strip()
        if not 2 <= len(name) <= 15 or any(not char.isprintable() for char in name):
            raise ValueError("Use 2–15 characters.")
        return name

    @staticmethod
    def _write(path, content):
        path.parent.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(content)
            os.replace(temporary, path)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()

    def _working_files(self):
        files = {}
        for folder in ("Player", "Items"):
            for path in (self.root / folder).rglob("*.txt"):
                if path.is_file():
                    files[path.relative_to(self.root).as_posix()] = path.read_bytes()
        name = self.root / "General/playername.txt"
        if name.exists():
            files["General/playername.txt"] = name.read_bytes()
        return files

    def _save_slot(self, slot, files):
        destination = self.directory / f"slot-{self._slot(slot)}.zip"
        self.directory.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.directory, delete=False) as stream:
                temporary = Path(stream.name)
            with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as archive:
                for name, content in files.items():
                    archive.writestr(name, content)
            os.replace(temporary, destination)
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()

    def _read_slot(self, slot):
        try:
            with zipfile.ZipFile(self.directory / f"slot-{self._slot(slot)}.zip") as archive:
                files = {}
                for info in archive.infolist():
                    path = PurePosixPath(info.filename)
                    if (path.is_absolute() or ".." in path.parts or "\\" in info.filename
                            or path.suffix != ".txt"
                            or (path.parts[0] not in ("Player", "Items")
                                and info.filename != "General/playername.txt")):
                        raise ValueError("Invalid profile file.")
                    files[info.filename] = archive.read(info)
        except zipfile.BadZipFile as error:
            raise ValueError("Unreadable profile archive.") from error
        self._validate(files)
        return files

    @staticmethod
    def _validate(files):
        if not isinstance(json.loads(files["Player/data.txt"]), dict):
            raise ValueError("Invalid player data.")
        ProfileStore._name(files["General/playername.txt"].decode("utf-8"))

    def initialize(self):
        if not self.manifest.exists():
            self._save_slot(1, self._working_files())
            self._write(self.manifest, b'{"active": 1}')
        # The working files are authoritative, including saves from the last run.
        self._save_slot(self.active, self._working_files())

    def create(self, slot, name, defaults):
        slot, name = self._slot(slot), self._name(name)
        if (self.directory / f"slot-{slot}.zip").exists():
            raise ValueError("That slot is occupied.")
        files = {"Player/data.txt": json.dumps(defaults, indent=4).encode(),
                 "Player/xp.txt": b"0", "General/playername.txt": name.encode(),
                 "Items/xpmats.txt": b"0, 0, 0, 0, 0", "Items/Fragments/tuners.txt": b"0"}
        for equipment in ("weapon", "body", "head", "fragment", "fragment_bracelet",
                          "fragment_necklace", "fragment_ring"):
            files[f"Items/active_{equipment}.txt"] = b"none"
        self._save_slot(slot, files)

    def rename(self, slot, name):
        slot, name = self._slot(slot), self._name(name)
        files = self._working_files() if slot == self.active else self._read_slot(slot)
        files["General/playername.txt"] = name.encode()
        self._save_slot(slot, files)
        if slot == self.active:
            self._write(self.root / "General/playername.txt", name.encode())

    def delete(self, slot):
        slot = self._slot(slot)
        if slot == self.active:
            raise ValueError("Switch profiles first.")
        # Retain deleted saves so a profile can be recovered from disk.
        deleted = self.directory / "Deleted"
        deleted.mkdir(parents=True, exist_ok=True)
        os.replace(self.directory / f"slot-{slot}.zip", deleted / f"slot-{slot}-{time.time_ns()}.zip")

    def _restore(self, files):
        self._validate(files)
        previous = self._working_files()
        for category in ("Weapons", "Bodywear", "Helmets", "Fragments"):
            (self.root / "Items" / category).mkdir(parents=True, exist_ok=True)
        for name, content in files.items():
            self._write(self.root / name, content)
        for name in previous.keys() - files.keys():
            (self.root / name).unlink()

    def activate(self, slot):
        slot = self._slot(slot)
        if slot == self.active:
            self._save_slot(slot, self._working_files())
            return
        target = self._read_slot(slot)  # Validate before touching the working save.
        previous = self.active
        self._save_slot(previous, self._working_files())
        self._write(self.journal, json.dumps({"from": previous, "to": slot}).encode())
        try:
            self._restore(target)
            self._write(self.manifest, json.dumps({"active": slot}).encode())
        except Exception:
            self._restore(self._read_slot(previous))
            self.journal.unlink()
            raise
        self.active = slot
        self.journal.unlink()

    def previews(self):
        result = []
        for slot in range(1, 6):
            path = self.directory / f"slot-{slot}.zip"
            profile = {"slot": slot, "occupied": path.exists(), "name": "Empty slot",
                       "stats": {}, "equipment": {}, "items": 0, "error": ""}
            if path.exists():
                try:
                    files = self._working_files() if slot == self.active else self._read_slot(slot)
                    self._validate(files)
                    profile["name"] = files["General/playername.txt"].decode().strip()
                    profile["stats"] = json.loads(files["Player/data.txt"])
                    profile["items"] = sum(Path(name).name.startswith("item") for name in files if name.startswith("Items/"))
                    for attr, category in (("weapon", "Weapons"), ("body", "Bodywear"), ("head", "Helmets")):
                        equipped = files.get(f"Items/active_{attr}.txt", b"none").decode().strip()
                        parts = files.get(f"Items/{category}/item{equipped}.txt", b"").decode().split(";;")
                        profile["equipment"][attr] = parts[2] if len(parts) > 2 else "None"
                except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
                    profile["name"] = "Unreadable save"
                    profile["error"] = str(error)
            result.append(profile)
        return result
