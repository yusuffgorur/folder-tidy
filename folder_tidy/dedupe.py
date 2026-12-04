from collections import defaultdict
from pathlib import Path
import hashlib
import shutil


def file_sha256(path: Path, chunk_size: int = 65536) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            digest.update(chunk)
    return digest.hexdigest()


def find_duplicates(target_dir: Path, recursive: bool = True) -> list[list[Path]]:
    by_size: dict[int, list[Path]] = defaultdict(list)
    iterator = target_dir.rglob("*") if recursive else target_dir.iterdir()

    for path in iterator:
        if path.is_file() and not path.name.startswith("."):
            by_size[path.stat().st_size].append(path)

    groups = []
    for paths in by_size.values():
        if len(paths) < 2:
            continue
        by_hash: dict[str, list[Path]] = defaultdict(list)
        for path in paths:
            by_hash[file_sha256(path)].append(path)
        for dup_group in by_hash.values():
            if len(dup_group) > 1:
                groups.append(sorted(dup_group, key=lambda p: (p.stat().st_mtime, str(p))))

    return groups


def clean_duplicates(
    groups: list[list[Path]],
    delete: bool = False,
    quarantine_dir: Path | None = None,
) -> tuple[int, int]:
    removed_count = 0
    reclaimed_bytes = 0

    for group in groups:
        for duplicate in group[1:]:
            size = duplicate.stat().st_size
            if delete:
                duplicate.unlink()
            elif quarantine_dir is not None:
                quarantine_dir.mkdir(parents=True, exist_ok=True)
                target = quarantine_dir / duplicate.name
                counter = 1
                while target.exists():
                    target = quarantine_dir / f"{duplicate.stem}_{counter}{duplicate.suffix}"
                    counter += 1
                shutil.move(str(duplicate), str(target))
            removed_count += 1
            reclaimed_bytes += size

    return removed_count, reclaimed_bytes
