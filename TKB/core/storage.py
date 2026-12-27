"""Lưu trữ, tải dự án .tkb.json và cài đặt người dùng."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

from core.models import TkbProject

if getattr(sys, "frozen", False):
    APP_ROOT = Path(sys.executable).resolve().parent
    BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", str(APP_ROOT)))
else:
    APP_ROOT = Path(__file__).resolve().parent.parent
    BUNDLE_DIR = APP_ROOT

DATA_DIR = APP_ROOT / "data"
SETTINGS_FILE = DATA_DIR / "app_settings.json"
AUTOSAVE_FILE = DATA_DIR / "autosave_latest.tkb.json"


def ensure_data_dir() -> Path:
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    return DATA_DIR


def save_project(project: TkbProject, file_path: str | Path) -> Path:
    p = Path(file_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    payload = project.to_dict()
    p.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    return p


def load_project(file_path: str | Path) -> TkbProject:
    p = Path(file_path)
    raw = json.loads(p.read_text(encoding="utf-8"))
    return TkbProject.from_dict(raw)


def save_autosave(project: TkbProject) -> Path:
    ensure_data_dir()
    return save_project(project, AUTOSAVE_FILE)


def load_autosave() -> TkbProject | None:
    if not AUTOSAVE_FILE.is_file():
        return None
    try:
        return load_project(AUTOSAVE_FILE)
    except Exception:
        return None


def load_settings() -> dict[str, Any]:
    ensure_data_dir()
    if not SETTINGS_FILE.is_file():
        return {"theme": "light", "last_project_path": "", "recent_files": []}
    try:
        return json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except Exception:
        return {"theme": "light", "last_project_path": "", "recent_files": []}


def save_settings(settings: dict[str, Any]) -> None:
    ensure_data_dir()
    SETTINGS_FILE.write_text(json.dumps(settings, ensure_ascii=False, indent=2), encoding="utf-8")
