from pathlib import Path
import argparse
import sys

from tabulate import tabulate

from .dedupe import clean_duplicates, find_duplicates
from .organizer import apply_organization, collect_stats, plan_organization, undo_last


def format_bytes(size: int) -> str:
    value = float(size)
    for unit in ["B", "KB", "MB", "GB", "TB"]:
        if value < 1024 or unit == "TB":
            return f"{value:.1f} {unit}"
        value /= 1024
    return f"{size} B"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="folder-tidy")
    sub = parser.add_subparsers(dest="command", required=True)

    org = sub.add_parser("sort")
    org.add_argument("path", type=Path)
    org.add_argument("--rules", type=Path, default=None)
    org.add_argument("--by-date", action="store_true")
    org.add_argument("--dry-run", action="store_true")

    undo = sub.add_parser("undo")
    undo.add_argument("path", type=Path)

    dedupe = sub.add_parser("dedupe")
    dedupe.add_argument("path", type=Path)
    dedupe.add_argument("--no-recursive", action="store_true")
    dedupe.add_argument("--delete", action="store_true")
    dedupe.add_argument("--quarantine", type=Path, default=None)

    stats = sub.add_parser("stats")
    stats.add_argument("path", type=Path)
    stats.add_argument("--rules", type=Path, default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    target = args.path.resolve()

    if not target.exists() or not target.is_dir():
        print(f"Klasör bulunamadı: {target}", file=sys.stderr)
        return 1

    if args.command == "sort":
        actions = plan_organization(target, rules_path=args.rules, by_date=args.by_date)
        if not actions:
            print("Taşınacak dosya bulunamadı.")
            return 0
        apply_organization(target, actions, dry_run=args.dry_run)
        rows = [
            [a.source.name, str(a.destination.relative_to(target)), a.category]
            for a in actions
        ]
        print(tabulate(rows, headers=["Dosya", "Hedef", "Kategori"], tablefmt="simple"))
        if args.dry_run:
            print(f"\nÖnizleme: {len(actions)} dosya taşınacak.")
        else:
            print(f"\n{len(actions)} dosya taşındı.")
        return 0

    if args.command == "undo":
        count = undo_last(target)
        print(f"{count} dosya geri yüklendi.")
        return 0

    if args.command == "dedupe":
        groups = find_duplicates(target, recursive=not args.no_recursive)
        if not groups:
            print("Kopya dosya bulunamadı.")
            return 0
        rows = []
        for idx, group in enumerate(groups, start=1):
            size = format_bytes(group[0].stat().st_size)
            for pos, path in enumerate(group):
                status = "korunacak" if pos == 0 else "kopya"
                rows.append([idx, status, size, str(path.relative_to(target))])
        print(tabulate(rows, headers=["Grup", "Durum", "Boyut", "Yol"], tablefmt="simple"))

        if args.delete or args.quarantine:
            count, freed = clean_duplicates(groups, delete=args.delete, quarantine_dir=args.quarantine)
            action_word = "silindi" if args.delete else "karantinaya taşındı"
            print(f"\n{count} kopya dosya {action_word}, kazanılan alan: {format_bytes(freed)}.")
        return 0

    if args.command == "stats":
        summary = collect_stats(target, rules_path=args.rules)
        rows = [
            [cat, info["count"], format_bytes(info["bytes"])]
            for cat, info in summary.items()
        ]
        print(tabulate(rows, headers=["Kategori", "Dosya Sayısı", "Boyut"], tablefmt="simple"))
        return 0

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
