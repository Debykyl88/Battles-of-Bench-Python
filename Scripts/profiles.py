"""Five save slots, using the game's existing files as the active working save."""
import json
from copy import deepcopy
import os
import tempfile
import time
import zipfile
from pathlib import Path, PurePosixPath

from Scripts.sort import ITEM_CATEGORIES, ITEM_FILE_PATTERN


class ProfileStore:
    def __init__(self, root):
        self.root = Path(root)
        self.directory = self.root / "Profiles"
        self.manifest = self.directory / "active.json"
        self.journal = self.directory / "switch.json"
        self._preview_cache = {}
        self._working_content_cache = {}
        self._slot_snapshots = {}
        self.active = 1
        if self.manifest.exists():
            try:
                self.active = self._slot(json.loads(self.manifest.read_text())["active"])
            except (ValueError, KeyError, TypeError):
                if self.journal.exists():
                    self.active = self._slot(json.loads(self.journal.read_text())["from"])
                else:
                    working = self._working_files()
                    for slot in range(1, 6):
                        try:
                            if self._read_slot(slot) == working:
                                self.active = slot
                                break
                        except (FileNotFoundError, ValueError, KeyError):
                            continue
                    else:
                        occupied = [i for i in range(1, 6) if (self.directory / f"slot-{i}.zip").exists()]
                        if occupied:
                            self.active = next((i for i in range(1, 6) if i not in occupied), occupied[0])
                            if self.active in occupied:
                                self.preserve_slot(self.active)
                self._write(self.manifest, json.dumps({"active": self.active}).encode())
        # Recover before PlayerData or any other loader sees a partial switch.
        if self.journal.exists():
            pending = json.loads(self.journal.read_text())
            previous, target = self._slot(pending["from"]), self._slot(pending["to"])
            if self.active != target:
                self._restore(self._read_slot(previous))
                self._write(self.manifest, json.dumps({"active": previous}).encode())
                self.active = previous
            self.journal.unlink()

        # PlayerData creates a default file on first load. Recover a missing
        # working save before that default can replace an existing character.
        if not (self.root / "Player/data.txt").exists():
            try:
                saved = self._read_slot(self.active)
            except (FileNotFoundError, ValueError, KeyError):
                pass
            else:
                self._restore(saved)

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
        try:
            if path.read_bytes() == content:
                return False
        except FileNotFoundError:
            pass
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
        files, cached = {}, {}
        (_, entries), paths = self._preview_source(self.active, None)
        for path, (name, stamp) in zip(paths, entries):
            previous = self._working_content_cache.get(name)
            content = previous[1] if previous is not None and previous[0] == stamp else path.read_bytes()
            files[name] = content
            cached[name] = (stamp, content)
        self._working_content_cache = cached
        return files

    def _save_slot(self, slot, files, *, replace=True):
        destination = self.directory / f"slot-{self._slot(slot)}.zip"
        if destination.exists():
            if not replace:
                raise ValueError("Choose an empty profile slot.")
            stamp = self._preview_stamp(destination)
            cached = self._slot_snapshots.get(slot)
            if cached is not None and cached[0] == stamp:
                if cached[1] == files:
                    return False
                existing = None
            else:
                try:
                    existing = self._read_slot(slot)
                except (OSError, ValueError, KeyError):
                    existing = None
            if existing == files:
                self._slot_snapshots[slot] = (stamp, files.copy())
                return False
        self.directory.mkdir(parents=True, exist_ok=True)
        temporary = None
        try:
            with tempfile.NamedTemporaryFile(dir=self.directory, delete=False) as stream:
                temporary = Path(stream.name)
            with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as archive:
                for name, content in files.items():
                    archive.writestr(name, content)
            if replace:
                os.replace(temporary, destination)
            else:
                os.link(temporary, destination)
            self._slot_snapshots[slot] = (self._preview_stamp(destination), files.copy())
            return True
        finally:
            if temporary is not None and temporary.exists():
                temporary.unlink()

    def _read_slot(self, slot):
        return self.read_archive(self.directory / f"slot-{self._slot(slot)}.zip")

    def read_archive(self, source, *, backup=False):
        try:
            with zipfile.ZipFile(source) as archive:
                files = {}
                for info in archive.infolist():
                    path = PurePosixPath(info.filename)
                    if backup and (info.filename == "backup.json" or path.parts[:1] == ("Settings",)):
                        continue
                    if (path.is_absolute() or ".." in path.parts or "\\" in info.filename
                            or path.suffix != ".txt"
                            or (path.parts[0] not in ("Player", "Items")
                                and info.filename != "General/playername.txt")):
                        raise ValueError("Invalid profile file.")
                    if info.filename in files or path.as_posix() != info.filename:
                        raise ValueError("Duplicate or invalid profile filename.")
                    files[info.filename] = archive.read(info)
        except zipfile.BadZipFile as error:
            raise ValueError("Unreadable profile archive.") from error
        if backup:
            files.setdefault("General/playername.txt", b"Recovered save")
        self._validate(files)
        return files

    @staticmethod
    def _validate(files):
        if not isinstance(json.loads(files["Player/data.txt"]), dict):
            raise ValueError("Invalid player data.")
        ProfileStore._name(files["General/playername.txt"].decode("utf-8"))

    def preserve_slot(self, slot):
        # Keep the displaced archive recoverable when all slots are occupied.
        source = self.directory / f"slot-{self._slot(slot)}.zip"
        deleted = self.directory / "Deleted"
        deleted.mkdir(exist_ok=True)
        os.link(source, deleted / f"slot-{slot}-{time.time_ns()}.zip")

    def initialize(self):
        # Synchronize once before publishing the initial manifest. Equal saves
        # reuse their existing archive, including on the first visit after restart.
        working = self._working_files()
        try:
            self._validate(working)
        except (ValueError, KeyError):
            try:
                saved = self._read_slot(self.active)
            except (FileNotFoundError, ValueError, KeyError):
                return
            self._restore(saved)
        else:
            self._save_slot(self.active, working)
        if not self.manifest.exists():
            self._write(self.manifest, b'{"active": 1}')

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

    def restore_to_empty_slot(self, slot, files):
        slot = self._slot(slot)
        self._validate(files)
        if slot == self.active or (self.directory / f"slot-{slot}.zip").exists():
            raise ValueError("Choose an empty profile slot.")
        self._save_slot(slot, files, replace=False)

    def restore_to_occupied_slot(self, slot, files):
        self._validate(files)
        if slot == self.active:
            raise ValueError("Choose an inactive profile.")
        self.preserve_slot(slot)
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
            if previous.get(name) != content:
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

    @staticmethod
    def _preview_stamp(path):
        stat = path.stat()
        return (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)

    def _preview_source(self, slot, archive):
        if slot != self.active:
            return ("archive", self._preview_stamp(archive)), None
        # Include the complete file list so additions/deletions invalidate item
        # counts too. Working saves remain authoritative over their archive.
        paths = []
        for folder in ("Player", "Items"):
            paths.extend(path for path in (self.root / folder).rglob("*.txt") if path.is_file())
        name = self.root / "General/playername.txt"
        if name.exists():
            paths.append(name)
        paths.sort()
        stamp = tuple((path.relative_to(self.root).as_posix(), self._preview_stamp(path))
                      for path in paths)
        return ("working", stamp), paths

    def previews(self):
        result = []
        for slot in range(1, 6):
            path = self.directory / f"slot-{slot}.zip"
            profile = {"slot": slot, "occupied": path.exists(), "name": "Empty slot",
                       "stats": {}, "equipment": {}, "items": 0, "error": ""}
            if path.exists():
                try:
                    stamp, paths = self._preview_source(slot, path)
                    cached = self._preview_cache.get(slot)
                    if cached is not None and cached[0] == stamp:
                        result.append(deepcopy(cached[1]))
                        continue
                    files = ({source.relative_to(self.root).as_posix(): source.read_bytes()
                              for source in paths} if paths is not None else self._read_slot(slot))
                    self._validate(files)
                    profile["name"] = files["General/playername.txt"].decode().strip()
                    profile["stats"] = json.loads(files["Player/data.txt"])
                    profile["items"] = sum(
                        len(path.parts) == 3 and path.parts[:1] == ("Items",)
                        and path.parts[1] in ITEM_CATEGORIES and bool(ITEM_FILE_PATTERN.fullmatch(path.name))
                        for path in map(PurePosixPath, files)
                    )
                    for attr, category in (("weapon", "Weapons"), ("body", "Bodywear"), ("head", "Helmets")):
                        equipped = files.get(f"Items/active_{attr}.txt", b"none").decode().strip()
                        parts = files.get(f"Items/{category}/item{equipped}.txt", b"").decode().split(";;")
                        profile["equipment"][attr] = parts[2] if len(parts) > 2 else "None"
                    # Cache successful summaries only; callers own their returned
                    # dictionaries, including nested stats/equipment values.
                    self._preview_cache[slot] = (stamp, deepcopy(profile))
                except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
                    profile["name"] = "Unreadable save"
                    profile["error"] = str(error)
            if not profile["occupied"] or profile["error"]:
                self._preview_cache.pop(slot, None)
            result.append(profile)
        return result
