"""Inventory file sorting shared by the game and the command-line helper."""

import argparse
import json
import re
from pathlib import Path
from uuid import uuid4


PROJECT_ROOT = Path(__file__).resolve().parent.parent
ITEM_CATEGORIES = ("Weapons", "Bodywear", "Helmets", "Fragments")
RARITY_TIERS = ("08", "02", "03", "0d", "0e", "0f")
ACTIVE_ITEM_FILES = {
    "Weapons": ("active_weapon.txt",),
    "Bodywear": ("active_body.txt",),
    "Helmets": ("active_head.txt",),
    "Fragments": (
        "active_fragment.txt",
        "active_fragment_bracelet.txt",
        "active_fragment_necklace.txt",
        "active_fragment_ring.txt",
    ),
}
ITEM_FILE_PATTERN = re.compile(r"item(\d+)\.txt$")


def _item_metadata(path, category):
    """Return name, level and rarity from either equipment file format."""
    parts = path.read_text(encoding="utf-8").splitlines()[0].split(";;")
    if category == "Fragments":
        name = parts[1] if len(parts) > 1 else ""
        level_text = parts[2] if len(parts) > 2 else ""
        rarity = ""
    else:
        rarity = parts[1] if len(parts) > 1 else ""
        name = parts[2] if len(parts) > 2 else ""
        level_text = parts[3] if len(parts) > 3 else ""
    try:
        level = float(level_text)
    except (TypeError, ValueError):
        level = float("inf")
    rarity = {"0b": "02", "07": "03", "0c": "03"}.get(rarity, rarity)
    rarity_tier = (
        RARITY_TIERS.index(rarity)
        if rarity in RARITY_TIERS
        else -1
    )
    return {
        "name": name.casefold(),
        "level": level,
        "rarity": rarity_tier,
    }


def _numbered_item_files(folder):
    files = []
    if not folder.is_dir():
        return files
    for path in folder.iterdir():
        match = ITEM_FILE_PATTERN.fullmatch(path.name)
        if match and path.is_file():
            files.append((int(match.group(1)), path))
    return sorted(files)


def _atomic_text(path, text):
    temporary = path.with_name(f".{path.name}.{uuid4().hex}.tmp")
    try:
        temporary.write_text(text, encoding="utf-8")
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)


def _finish_sort(items_root, journal, plan):
    folder = journal.parent
    if not plan["staged"]:
        for source, temporary, _ in plan["moves"]:
            if not (folder / temporary).exists():
                (folder / source).replace(folder / temporary)
        plan["staged"] = True
        _atomic_text(journal, json.dumps(plan))
    for _, temporary, destination in plan["moves"]:
        if (folder / temporary).exists():
            (folder / temporary).replace(folder / destination)
        elif not (folder / destination).is_file():
            raise OSError(f"Missing gear file during recovery: {destination}")
    for filename, value in plan["equipped"].items():
        _atomic_text(items_root / filename, value)
    journal.unlink()


def recover_inventory_sorts(items_root):
    for category in ITEM_CATEGORIES:
        journal = items_root / category / ".inventory-sort.json"
        if journal.exists():
            _finish_sort(items_root, journal, json.loads(journal.read_text(encoding="utf-8")))


def sort_item_category(items_root, category, sorting, order, before_change=None):
    """Sort and sequentially rename one item category; return old-to-new IDs."""
    if category not in ITEM_CATEGORIES:
        raise ValueError(f"Unknown item category: {category}")
    key_name = sorting.casefold()
    if key_name not in {"off", "name", "level", "rarity"}:
        raise ValueError(f"Unknown inventory sorting method: {sorting}")

    items_root = Path(items_root)
    folder = items_root / category
    journal = folder / ".inventory-sort.json"
    recovered = {}
    if journal.exists():
        plan = json.loads(journal.read_text(encoding="utf-8"))
        _finish_sort(items_root, journal, plan)
        recovered = {int(old): new for old, new in plan["id_map"].items()}
    records = []
    for old_id, path in _numbered_item_files(folder):
        metadata = None
        if key_name != "off":
            try:
                metadata = _item_metadata(path, category)
            except (OSError, IndexError, UnicodeError):
                metadata = {"name": "", "level": float("inf"), "rarity": -1}
        records.append((old_id, path, metadata))

    if key_name != "off":
        records.sort(
            key=lambda record: record[2][key_name],
            reverse=order == "Descending",
        )
    id_map = {}
    moves = []
    token = uuid4().hex
    for new_id, (old_id, path, _) in enumerate(records, start=1):
        destination = f"item{new_id}.txt"
        # Equipped references address canonical names. Leading-zero copies
        # receive their own destinations and cannot override those references.
        if path.name == f"item{old_id}.txt":
            id_map[old_id] = new_id
        if path.name != destination:
            destination_path = folder / destination
            if destination_path.exists() and not destination_path.is_file():
                raise OSError(f"Cannot sort into {destination_path.name}: the path is not a file.")
            moves.append((path.name, f".{path.name}.{token}.sorting", destination))

    equipped = {}
    for filename in ACTIVE_ITEM_FILES.get(category, ()):
        path = items_root / filename
        if not path.is_file():
            continue
        try:
            old_id = int(path.read_text(encoding="utf-8").strip())
        except ValueError:
            continue
        new_id = id_map.get(old_id, "none")
        if new_id != old_id:
            equipped[filename] = str(new_id)

    if moves or equipped:
        folder.mkdir(parents=True, exist_ok=True)
        if before_change is not None:
            before_change(records[0][1] if moves else items_root / next(iter(equipped)))
        plan = {"staged": False, "moves": moves, "equipped": equipped, "id_map": id_map}
        _atomic_text(journal, json.dumps(plan))
        _finish_sort(items_root, journal, plan)

    if recovered:
        return {old: id_map.get(intermediate, intermediate) for old, intermediate in recovered.items()}
    return id_map


def sort_inventory(items_root, sorting, order, before_change=None):
    """Apply the configured ordering to every inventory category."""
    return {
        category: sort_item_category(items_root, category, sorting, order, before_change)
        for category in ITEM_CATEGORIES
    }


def main():
    parser = argparse.ArgumentParser(description="Sort inventory item files.")
    parser.add_argument("sorting", choices=("Name", "Level", "Rarity"))
    parser.add_argument("order", choices=("Ascending", "Descending"))
    args = parser.parse_args()
    sort_inventory(PROJECT_ROOT / "Items", args.sorting, args.order)


if __name__ == "__main__":
    main()
