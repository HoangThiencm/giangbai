"""Cấu hình đường dẫn và lưu trữ thiết lập cá nhân cho App Cá Nhân."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

APP_NAME = "Trợ lý Hoàng Thiên"
APP_VERSION = "2.5"

IS_FROZEN = bool(getattr(sys, "frozen", False))
if IS_FROZEN:
    BUNDLE_DIR = Path(getattr(sys, "_MEIPASS", Path(sys.executable).resolve().parent))
    EXE_DIR = Path(sys.executable).resolve().parent
    APP_DIR = BUNDLE_DIR
    # Tự tìm thư mục repo giangbai để luôn nạp được hợp đồng TROLYTHIEN dù chạy .exe ở bất kỳ đâu
    _repo_candidates = [
        EXE_DIR,
        EXE_DIR.parent,
        EXE_DIR.parent.parent,
        EXE_DIR.parent.parent.parent,
        Path.home() / "Documents" / "GitHub" / "giangbai",
    ]
    REPO_ROOT = next(
        (p for p in _repo_candidates if (p / "TROLYTHIEN").is_dir()),
        Path.home() / "Documents" / "GitHub" / "giangbai",
    )
    RUNTIME_DIR = Path.home() / ".troly_hoangthien"
else:
    APP_DIR = Path(__file__).resolve().parents[1]
    BUNDLE_DIR = APP_DIR
    EXE_DIR = APP_DIR
    REPO_ROOT = APP_DIR.parent
    RUNTIME_DIR = APP_DIR / ".runtime"

TROLYTHIEN_DIR = REPO_ROOT / "TROLYTHIEN"
PROMPTS_DIR = REPO_ROOT / "app_trolythien" / "troly" / "prompts"
VENDOR_DIR = REPO_ROOT / "vendor"
JS_DIR = REPO_ROOT / "js"
SETTINGS_FILE = RUNTIME_DIR / "settings.json"

DEFAULT_OUTPUT_ROOT = Path.home() / "Documents" / "TroLyCaNhan_Output"

DEFAULT_SETTINGS: dict[str, Any] = {
    "model": "",
    "model_family": "",
    "effort": "medium",
    "ui_theme": "navy_default",
    "account_label": "",
    "account_labels_history": ["Gmail chính", "Gmail phụ"],
    "last_input_path": str(TROLYTHIEN_DIR),
    "last_output_dir": str(DEFAULT_OUTPUT_ROOT),
    "last_khbd_ref_dir": str(TROLYTHIEN_DIR / "3_DUYET_GIAO_AN" / "Dau_vao"),
    "last_duyet_ref_dir": str(TROLYTHIEN_DIR / "3_DUYET_GIAO_AN" / "Dau_vao"),
    "last_duyet_prev_json": "",
    # Thông tin Mục 5 (Đầu trang 2 cột + Giáo viên/Đơn vị/Khối)
    "exam_teacher": "Hoàng Tấn Thiên",
    "exam_unit": "Trường THCS Trần Phú",
    "exam_grade": "Khối 8",
    "hdr_left_1": "UBND XÃ ...",
    "hdr_left_2": "TRƯỜNG THCS ...",
    "hdr_left_box": "ĐỀ CHÍNH THỨC",
    "hdr_right_1": "ĐỀ KIỂM TRA ...",
    "hdr_right_2": "NĂM HỌC: ...",
    "hdr_right_3": "MÔN: ...",
    "hdr_right_4": "Thời gian: ... phút (Không kể thời gian phát đề)",
    "ppt_theme": "navy_academic",
    "ppt_mode": "de_cuong_de_thi",
    "page_num_enabled": True,
    "page_num_position": "top",
    "page_num_start": 2,
    "page_num_format": "number",
}


def load_settings() -> dict[str, Any]:
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    data = dict(DEFAULT_SETTINGS)
    if SETTINGS_FILE.is_file():
        try:
            saved = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
            if isinstance(saved, dict):
                data.update(saved)
        except (OSError, json.JSONDecodeError):
            pass
    return data


def save_settings(updates: dict[str, Any]) -> dict[str, Any]:
    data = load_settings()
    data.update(updates)
    RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
    SETTINGS_FILE.write_text(
        json.dumps(data, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    return data


def module_output_dir(slug: str, custom_dir: str = "") -> Path:
    base = Path(custom_dir.strip()) if custom_dir and custom_dir.strip() else DEFAULT_OUTPUT_ROOT
    target = base / slug if custom_dir.strip() == "" else base
    target.mkdir(parents=True, exist_ok=True)
    return target


def read_contract(relative_or_prompt_name: str) -> str:
    """Đọc file quy chuẩn từ app_trolythien/troly/prompts hoặc TROLYTHIEN."""
    candidates = [
        PROMPTS_DIR / relative_or_prompt_name,
        TROLYTHIEN_DIR / relative_or_prompt_name,
        REPO_ROOT / relative_or_prompt_name,
    ]
    for path in candidates:
        if path.is_file():
            try:
                return path.read_text(encoding="utf-8")
            except OSError:
                continue
    return f"(Chưa tìm thấy tệp quy chuẩn: {relative_or_prompt_name})"
