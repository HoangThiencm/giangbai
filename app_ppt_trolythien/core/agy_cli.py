# -*- coding: utf-8 -*-
"""Kiểm tra, tự động tải/cài đặt Antigravity CLI (agy.exe) và kiểm tra đăng nhập."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from pathlib import Path

CREATE_NO_WINDOW = 0x08000000
INSTALL_PS1_CMD = "irm https://antigravity.google/cli/install.ps1 | iex"


def app_dir() -> Path:
    if getattr(sys, "frozen", False):
        meipass = getattr(sys, "_MEIPASS", None)
        if meipass:
            return Path(meipass)
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parents[1]


def repo_root() -> Path:
    """Thư mục gốc repo giangbai (chứa TROLYTHIEN/) nếu có."""
    cur = Path(__file__).resolve()
    for p in cur.parents:
        if (p / "TROLYTHIEN").is_dir():
            return p
    return app_dir()


def find_agy() -> str | None:
    """Tìm agy.exe trên PATH hoặc trong %LOCALAPPDATA%\\agy."""
    names = ("agy.exe", "agy") if sys.platform == "win32" else ("agy",)
    for name in names:
        found = shutil.which(name)
        if found and Path(found).is_file():
            return str(Path(found))
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        root = Path(local) / "agy"
        for path in (root / "bin" / "agy.exe", root / "agy.exe", root / "bin" / "agy"):
            if path.is_file():
                return str(path)
        if root.is_dir():
            for path in root.rglob("agy.exe"):
                if path.is_file():
                    return str(path)
    return None


def check_agy_installed() -> tuple[bool, str]:
    path = find_agy()
    if path:
        return True, path
    return False, "Chưa tìm thấy Antigravity CLI (agy.exe) trên máy."


def get_agy_version(agy_path: str | None = None) -> str:
    agy = agy_path or find_agy()
    if not agy:
        return ""
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        res = subprocess.run(
            [agy, "--version"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=10,
            creationflags=flags,
            check=False,
        )
        return (res.stdout or "").strip()
    except (OSError, subprocess.TimeoutExpired):
        return ""


def _parse_model_table(stdout: str) -> list[tuple[str, str]]:
    """Đọc bảng `id<TAB>tên hiển thị` từ `agy models`."""
    models: list[tuple[str, str]] = []
    for raw in (stdout or "").splitlines():
        parts = [part.strip() for part in raw.split("\t") if part.strip()]
        if not parts:
            continue
        if parts[0].lower().startswith(("fetch", "usage", "error")):
            continue
        if len(parts) >= 2:
            models.append((parts[0], parts[1]))
        elif " " not in parts[0] and "-" in parts[0]:
            models.append((parts[0], parts[0]))
    return models


def fetch_available_models(timeout: float = 45) -> list[tuple[str, str]]:
    agy = find_agy()
    if not agy:
        return []
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        res = subprocess.run(
            [agy, "models"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            cwd=str(repo_root()),
            creationflags=flags,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return []
    if res.returncode != 0:
        return []
    return _parse_model_table(res.stdout)


def check_agy_login(timeout: float = 45) -> tuple[bool, str, list[tuple[str, str]]]:
    """Kiểm tra đăng nhập thông qua `agy models`. Trả (logged_in, detail, models)."""
    installed, agy_or_reason = check_agy_installed()
    if not installed:
        return False, agy_or_reason, []
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        res = subprocess.run(
            [agy_or_reason, "models"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            cwd=str(repo_root()),
            creationflags=flags,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return False, "Lệnh kiểm tra đăng nhập (agy models) quá thời gian chờ.", []
    except OSError as exc:
        return False, str(exc), []

    models = _parse_model_table(res.stdout)
    if res.returncode == 0 and models:
        return True, models[0][1], models
    blob = f"{res.stdout}\n{res.stderr}".strip()
    return False, (blob or f"agy models thoát với mã {res.returncode}")[:400], []


def install_agy_auto(on_line=None) -> tuple[bool, str]:
    """Tự động tải và cài đặt Antigravity CLI bằng PowerShell chính thức."""
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        proc = subprocess.Popen(
            [
                "powershell.exe",
                "-NoProfile",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                INSTALL_PS1_CMD,
            ],
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            encoding="utf-8",
            errors="replace",
            creationflags=flags,
        )
    except OSError as exc:
        return False, f"Không chạy được PowerShell cài đặt: {exc}"

    lines: list[str] = []
    if proc.stdout is not None:
        for raw in proc.stdout:
            ln = raw.rstrip("\r\n")
            if ln.strip():
                lines.append(ln)
                if on_line:
                    on_line(ln)
    rc = proc.wait()
    if rc == 0 and find_agy():
        return True, f"Đã cài đặt thành công tại: {find_agy()}"
    tail = "\n".join(lines[-8:]) if lines else f"Mã thoát {rc}"
    return False, f"Cài đặt chưa hoàn tất (mã {rc}).\n{tail}"


def open_agy_login() -> tuple[bool, str]:
    """Mở cửa sổ PowerShell chạy `agy` để người dùng đăng nhập tài khoản Google."""
    agy = find_agy()
    if not agy:
        return False, "Chưa tìm thấy agy.exe để đăng nhập."
    try:
        subprocess.Popen(
            [
                "powershell.exe",
                "-NoExit",
                "-ExecutionPolicy",
                "Bypass",
                "-Command",
                f"& '{agy}'",
            ]
        )
        return True, "Đã mở cửa sổ Antigravity CLI. Hãy hoàn tất đăng nhập Google rồi bấm 'Kiểm tra lại'."
    except OSError as exc:
        return False, str(exc)
