from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import json
import shutil

from .rules import build_extension_map, load_rules

LOG_FILENAME = ".folder_tidy_log.json"


@dataclass
class MoveAction:
    source: Path
    destination: Path
    category: str


def _resolve_collision(dest: Path) -> Path:
    if not dest.exists():
        return dest
    stem = dest.stem
    suffix = dest.suffix
    parent = dest.parent
    counter = 1
    while True:
        candidate = parent / f"{stem}_{counter}{suffix}"
        if not candidate.exists():
            return candidate
        counter += 1


def plan_organization(
    target_dir: Path,
    rules_path: Path | None = None,
    by_date: bool = False,
    fallback_category: str = "other",
) -> list[MoveAction]:
    rules = load_rules(rules_path)
    ext_map = build_extension_map(rules)
    actions = []

    for item in sorted(target_dir.iterdir()):
        if not item.is_file() or item.name == LOG_FILENAME or item.name.startswith("."):
            continue
        if by_date:
            mtime = datetime.fromtimestamp(item.stat().st_mtime)
            category = f"{mtime.year}/{mtime.month:02d}"
            dest_dir = target_dir / str(mtime.year) / f"{mtime.month:02d}"
        else:
            category = ext_map.get(item.suffix.lower(), fallback_category)
            dest_dir = target_dir / category

        dest_path = _resolve_collision(dest_dir / item.name)
        actions.append(MoveAction(source=item, destination=dest_path, category=category))

    return actions


def apply_organization(
    target_dir: Path,
    actions: list[MoveAction],
    dry_run: bool = False,
) -> list[MoveAction]:
    if dry_run or not actions:
        return actions

    history = []
    for action in actions:
        action.destination.parent.mkdir(parents=True, exist_ok=True)
        final_dest = _resolve_collision(action.destination)
        shutil.move(str(action.source), str(final_dest))
        history.append({"src": str(action.source), "dst": str(final_dest)})

    log_path = target_dir / LOG_FILENAME
    existing = []
    if log_path.exists():
        existing = json.loads(log_path.read_text(encoding="utf-8"))
    existing.append({"timestamp": datetime.now().isoformat(timespec="seconds"), "moves": history})
    log_path.write_text(json.dumps(existing, indent=2), encoding="utf-8")
    return actions


def undo_last(target_dir: Path) -> int:
    log_path = target_dir / LOG_FILENAME
    if not log_path.exists():
        return 0

    batches = json.loads(log_path.read_text(encoding="utf-8"))
    if not batches:
        return 0

    last_batch = batches.pop()
    restored = 0
    touched_dirs = set()

    for entry in reversed(last_batch.get("moves", [])):
        src = Path(entry["src"])
        dst = Path(entry["dst"])
        if dst.exists():
            src.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dst), str(src))
            touched_dirs.add(dst.parent)
            restored += 1

    for folder in sorted(touched_dirs, key=lambda p: len(p.parts), reverse=True):
        current = folder
        while current != target_dir and current.exists():
            try:
                current.rmdir()
            except OSError:
                break
            current = current.parent

    if batches:
        log_path.write_text(json.dumps(batches, indent=2), encoding="utf-8")
    else:
        log_path.unlink(missing_ok=True)

    return restored


def collect_stats(target_dir: Path, rules_path: Path | None = None) -> dict[str, dict[str, int]]:
    rules = load_rules(rules_path)
    ext_map = build_extension_map(rules)
    stats: dict[str, dict[str, int]] = {}

    for item in target_dir.rglob("*"):
        if not item.is_file() or item.name == LOG_FILENAME:
            continue
        category = ext_map.get(item.suffix.lower(), "other")
        bucket = stats.setdefault(category, {"count": 0, "bytes": 0})
        bucket["count"] += 1
        bucket["bytes"] += item.stat().st_size

    return dict(sorted(stats.items(), key=lambda kv: kv[1]["bytes"], reverse=True))
