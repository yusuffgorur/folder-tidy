# folder-tidy

Command-line tool to sort messy directories, inspect folder usage, and clean duplicate files with SHA-256 hashing.

## Features

- Sort files by extension rules (customizable via YAML) or modification date (`YYYY/MM`)
- Preview changes with `--dry-run` before moving anything
- Roll back the last sort operation with `undo`
- Detect and delete or quarantine exact duplicates
- Print category-level file counts and disk usage

## Setup

```bash
pip install -r requirements.txt
```

## Usage

Preview sorting a folder:

```bash
python -m folder_tidy sort ./Downloads --dry-run
```

Apply sorting (or sort by date / custom rules):

```bash
python -m folder_tidy sort ./Downloads
python -m folder_tidy sort ./Downloads --by-date
python -m folder_tidy sort ./Downloads --rules rules.example.yaml
```

Undo the previous sort:

```bash
python -m folder_tidy undo ./Downloads
```

Find and clean duplicate files:

```bash
python -m folder_tidy dedupe ./Downloads
python -m folder_tidy dedupe ./Downloads --quarantine ./Downloads/_duplicates
python -m folder_tidy dedupe ./Downloads --delete
```

Show folder statistics:

```bash
python -m folder_tidy stats ./Downloads
```

## Tests

```bash
python -m unittest discover -s tests -v
```
