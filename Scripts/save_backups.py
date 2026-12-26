"""Keep complete, portable snapshots of the game's persistent data."""
from pathlib import Path
from contextlib import contextmanager
from contextvars import ContextVar
from collections import OrderedDict
import threading
import os
import tempfile
import time
import zipfile
import json
from datetime import datetime, timezone

_transactions = ContextVar('save_backup_transactions', default=None)


# Cache source bytes, not snapshots: every archive remains a complete ZIP.
# File identity and ctime detect replacements and edits with preserved mtimes.
_backup_content_cache = OrderedDict()
_backup_cache_bytes = 0
_BACKUP_CACHE_BUDGET = 32 * 1024 * 1024
_backup_cache_lock = threading.RLock()


def _backup_content(path):
    global _backup_cache_bytes
    stat = path.stat()
    stamp = (stat.st_dev, stat.st_ino, stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns)
    with _backup_cache_lock:
        cached = _backup_content_cache.get(path)
        if cached is not None and cached[0] == stamp:
            _backup_content_cache.move_to_end(path)
            return cached[1]
        if cached is not None:
            _backup_cache_bytes -= len(_backup_content_cache.pop(path)[1])
        content = path.read_bytes()
        if len(content) <= _BACKUP_CACHE_BUDGET:
            while _backup_content_cache and _backup_cache_bytes + len(content) > _BACKUP_CACHE_BUDGET:
                _, old = _backup_content_cache.popitem(last=False)
                _backup_cache_bytes -= len(old[1])
            _backup_content_cache[path] = (stamp, content)
            _backup_cache_bytes += len(content)
        return content


@contextmanager
def backup_transaction(root):
    """Keep one pre-operation snapshot for a group of related file changes."""
    key = str(Path(root).resolve())
    current = _transactions.get() or {}
    if key in current:
        yield
        return
    token = _transactions.set({**current, key: {'captured': False}})
    try:
        yield
    finally:
        _transactions.reset(token)


def trim_backups(root, count):
    directory = Path(root) / 'Settings' / 'Backups'
    archives = sorted(directory.glob('save-*.zip'), key=lambda archive: archive.stat().st_mtime_ns, reverse=True)
    for archive in archives[max(0, int(count)):]:
        archive.unlink()


def backup_before_write(root, path, value, count, *, check_unchanged=True):
    """Archive the previous state before changing a save file."""
    root, path = Path(root).resolve(), Path(path).resolve()
    try:
        relative = path.relative_to(root)
    except ValueError:
        return
    if not relative.parts or relative.parts[0] not in {'Player', 'Items', 'Settings'}:
        return
    if 'Backups' in relative.parts or path.suffix != '.txt':
        return
    if check_unchanged and path.exists() and path.read_bytes() == str(value).encode('utf-8'):
        return
    if not path.exists() and not all(
        (root / file).exists() for file in ('Player/data.txt', 'Settings/settings.txt')
    ):
        return
    count = max(0, int(count))
    if not count:
        return
    transaction = (_transactions.get() or {}).get(str(root))
    if transaction is not None and transaction['captured']:
        return
    create_backup(root)
    if transaction is not None:
        transaction['captured'] = True
    trim_backups(root, count)


def create_backup(root, name="", manual=False):
    root = Path(root).resolve()
    directory = root / 'Settings' / 'Backups'
    directory.mkdir(parents=True, exist_ok=True)
    created = datetime.now(timezone.utc)
    kind = 'manual' if manual else 'save'
    # the chosen name stays inside the zip, filenames always use the timestamp
    stamp = created.strftime('%Y-%m-%d_%H-%M-%S')
    destination = directory / f'{kind}-{stamp}-{time.time_ns()}.zip'
    metadata = {
        'name': str(name).strip(),
        'kind': 'manual' if manual else 'automatic',
        'created_at': created.isoformat(),
        'created_at_local': created.astimezone().isoformat(),
        'format_version': 1,
    }
    temporary = None
    try:
        with tempfile.NamedTemporaryFile(dir=directory, suffix='.tmp', delete=False) as stream:
            temporary = Path(stream.name)
        with zipfile.ZipFile(temporary, 'w', compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr('backup.json', json.dumps(metadata, indent=4, ensure_ascii=False))
            player_name = root / "General" / "playername.txt"
            if player_name.is_file():
                archive.writestr("General/playername.txt", _backup_content(player_name))
            for folder in ('Player', 'Items', 'Settings'):
                for directory_path, folders, filenames in os.walk(root / folder):
                    # Do not traverse growing backup trees merely to exclude them.
                    folders[:] = sorted(name for name in folders if name != 'Backups')
                    for filename in sorted(filenames):
                        source = Path(directory_path) / filename
                        if source.suffix == '.txt' and source.is_file():
                            content = _backup_content(source)
                            info = zipfile.ZipInfo.from_file(source, source.relative_to(root))
                            archive.writestr(info, content, compress_type=zipfile.ZIP_DEFLATED,
                                             compresslevel=None if manual else 1)
        temporary.replace(destination)
        return destination
    finally:
        if temporary is not None and temporary.exists():
            temporary.unlink()
