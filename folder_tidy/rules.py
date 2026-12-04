from pathlib import Path
import yaml

DEFAULT_RULES = {
    "images": [".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico"],
    "documents": [".pdf", ".doc", ".docx", ".txt", ".md", ".rtf", ".odt", ".pptx", ".xlsx", ".csv"],
    "audio": [".mp3", ".wav", ".flac", ".aac", ".ogg", ".m4a"],
    "video": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".webm"],
    "archives": [".zip", ".rar", ".7z", ".tar", ".gz", ".bz2"],
    "code": [".py", ".js", ".ts", ".html", ".css", ".json", ".yaml", ".yml", ".sql", ".sh", ".c", ".cpp", ".java"],
    "installers": [".exe", ".msi", ".dmg", ".deb", ".rpm", ".apk"],
}


def load_rules(config_path: Path | None = None) -> dict[str, list[str]]:
    if config_path is None:
        return {k: list(v) for k, v in DEFAULT_RULES.items()}
    with config_path.open("r", encoding="utf-8") as f:
        data = yaml.safe_load(f) or {}
    normalized = {}
    for category, exts in data.items():
        normalized[str(category)] = [
            e.lower() if e.startswith(".") else f".{e.lower()}"
            for e in exts
        ]
    return normalized


def build_extension_map(rules: dict[str, list[str]]) -> dict[str, str]:
    ext_map = {}
    for category, extensions in rules.items():
        for ext in extensions:
            ext_map[ext.lower()] = category
    return ext_map
