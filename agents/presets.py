"""Validated local broadcast layout presets; never store editorial approval."""
import json
from pathlib import Path
from tempfile import NamedTemporaryFile
from agents.director import STATUSES
from agents.identity import STUDIOS

FIELDS = {"studio", "headline", "byline", "status", "ticker", "show_logo"}
MAX_PRESETS = 100


def presets_path():
    return Path.home() / ".spectra" / "brand-assets" / "broadcast-presets.json"


def validate_preset(data):
    if not isinstance(data, dict) or set(data) != FIELDS:
        raise ValueError("Invalid preset fields.")
    if (not isinstance(data["studio"], str) or data["studio"] not in STUDIOS
            or not isinstance(data["status"], str) or data["status"] not in STATUSES):
        raise ValueError("Unknown studio or indicator.")
    for field, limit in (("headline", 140), ("byline", 100), ("ticker", 180)):
        if not isinstance(data[field], str) or len(data[field]) > limit:
            raise ValueError(f"Invalid {field}.")
    if type(data["show_logo"]) is not bool:
        raise ValueError("Invalid logo setting.")
    return dict(data)


def _name(name):
    if not isinstance(name, str) or not name.strip() or len(name.strip()) > 60 or any(ord(c)<32 for c in name):
        raise ValueError("Enter a preset name of 1–60 characters.")
    return name.strip()


def read_presets(path):
    path = Path(path)
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict) or len(data) > MAX_PRESETS:
        raise ValueError("Invalid preset library.")
    return {_name(name): validate_preset(value) for name, value in data.items()}


def save_preset(path, name, data, overwrite=False):
    name, data = _name(name), validate_preset(data)
    path = Path(path)
    presets = read_presets(path)
    if name in presets and not overwrite:
        raise ValueError("A preset with that name exists. Select overwrite to replace it.")
    if name not in presets and len(presets) >= MAX_PRESETS:
        raise ValueError("Preset library is full.")
    presets[name] = data
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = None
    try:
        with NamedTemporaryFile(mode="w", encoding="utf-8", dir=path.parent, delete=False) as file:
            temporary = Path(file.name)
            json.dump(presets, file, ensure_ascii=False, indent=2)
        temporary.replace(path)
    finally:
        if temporary is not None:
            temporary.unlink(missing_ok=True)
