r"""Hệ thống kiểm tra & tự động cập nhật Online qua Hosting (hoangthiencm.id.vn).

Luồng an toàn:
1. Đọc JSON phiên bản (`app_version.json`) qua HTTPS.
2. So sánh semver (`1.0` < `1.0.1` < `2.0`).
3. Tải gói `.zip` về `%TEMP%\TroLyHoangThien_update\`, kiểm tra toàn vẹn `SHA-256`.
4. Giải nén và chạy script `apply_update.bat` nền: chờ App hiện tại thoát → `robocopy` chép đè
   vào thư mục cài đặt (giữ nguyên 100% dữ liệu người dùng ở `%USERPROFILE%\.troly_hoangthien\`)
   → tự khởi động lại App bản mới.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path
from typing import Any, Callable

from core.config import APP_NAME, APP_VERSION, EXE_DIR, IS_FROZEN

DEFAULT_UPDATE_URL = "https://api.github.com/repos/HoangThiencm/giangbai/releases/latest"
HOSTING_UPDATE_URL = "https://hoangthiencm.id.vn/downloads/trolyhoangthien/app_version.json"


def parse_version(ver: str) -> tuple[int, ...]:
    nums = [int(x) for x in re.findall(r"\d+", str(ver or "0"))]
    while len(nums) < 3:
        nums.append(0)
    return tuple(nums)


def is_newer_version(remote_ver: str, current_ver: str = APP_VERSION) -> bool:
    return parse_version(remote_ver) > parse_version(current_ver)


def check_for_update(
    update_url: str = DEFAULT_UPDATE_URL,
    current_version: str = APP_VERSION,
    timeout: float = 10.0,
) -> dict[str, Any]:
    """Kiểm tra `app_version.json` trên hosting. Không raise ngoại lệ."""
    url = (update_url or DEFAULT_UPDATE_URL).strip()
    if not url:
        return {"ok": False, "has_update": False, "error": "Chưa cấu hình đường dẫn cập nhật."}
    req = urllib.request.Request(
        url,
        headers={"User-Agent": f"TroLyHoangThien/{current_version}", "Cache-Control": "no-cache"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            raw = resp.read().decode("utf-8", errors="replace")
        data = json.loads(raw)
        if not isinstance(data, dict):
            return {"ok": False, "has_update": False, "error": "Dữ liệu phản hồi không đúng định dạng JSON."}

        # Hỗ trợ tự động cả 2 định dạng:
        # (1) GitHub Releases API (/releases/latest): có trường `tag_name` & `assets`
        # (2) Hosting JSON (`app_version.json`): có trường `version` & `download_url`
        if "tag_name" in data and "assets" in data:
            latest = str(data.get("tag_name") or "").strip().lstrip("vV")
            changelog = str(data.get("body") or "").strip()
            rdate = str(data.get("published_at") or "")[:10]
            dl_url = ""
            sha_val = ""
            for asset in data.get("assets") or []:
                aname = str(asset.get("name") or "").lower()
                if aname.endswith(".zip") and ("troly" in aname or not dl_url):
                    dl_url = str(asset.get("browser_download_url") or "").strip()
            m_sha = re.search(r"sha-?256\s*[:=]\s*([0-9a-fA-F]{64})", changelog, re.IGNORECASE)
            if m_sha:
                sha_val = m_sha.group(1).lower()
            if not latest:
                return {"ok": False, "has_update": False, "error": "Bản phát hành trên GitHub chưa có tag phiên bản."}
            return {
                "ok": True,
                "has_update": is_newer_version(latest, current_version),
                "current_version": current_version,
                "latest_version": latest,
                "download_url": dl_url,
                "sha256": sha_val,
                "changelog": changelog,
                "release_date": rdate,
                "error": "",
            }

        latest = str(data.get("version") or "").strip()
        if not latest:
            return {"ok": False, "has_update": False, "error": "Thiếu trường 'version' trong app_version.json."}
        return {
            "ok": True,
            "has_update": is_newer_version(latest, current_version),
            "current_version": current_version,
            "latest_version": latest,
            "download_url": str(data.get("download_url") or "").strip(),
            "sha256": str(data.get("sha256") or "").strip().lower(),
            "changelog": str(data.get("changelog") or "").strip(),
            "release_date": str(data.get("release_date") or "").strip(),
            "error": "",
        }
    except urllib.error.HTTPError as exc:
        if exc.code == 404:
            return {
                "ok": False,
                "has_update": False,
                "error": f"Chưa có bản phát hành (Release) nào tại {url} (HTTP 404).",
            }
        return {"ok": False, "has_update": False, "error": f"Lỗi máy chủ HTTP {exc.code}: {exc.reason}"}
    except Exception as exc:
        return {"ok": False, "has_update": False, "error": f"Không kết nối được máy chủ cập nhật: {exc}"}


def download_and_extract_update(
    download_url: str,
    expected_sha256: str = "",
    progress_cb: Callable[[int, str], None] | None = None,
    timeout: float = 60.0,
) -> tuple[bool, Path | None, str]:
    """Tải gói `.zip`, kiểm tra SHA-256 và giải nén ra thư mục payload sẵn sàng chép đè."""
    if not download_url:
        return False, None, "Thiếu đường dẫn tải gói cập nhật (download_url)."

    work_dir = Path(tempfile.gettempdir()) / "TroLyHoangThien_update"
    try:
        if work_dir.exists():
            shutil.rmtree(work_dir, ignore_errors=True)
        work_dir.mkdir(parents=True, exist_ok=True)
        zip_path = work_dir / "update_pkg.zip"
        extract_dir = work_dir / "extracted"

        if progress_cb:
            progress_cb(5, "Đang kết nối máy chủ tải bản cập nhật…")

        req = urllib.request.Request(download_url, headers={"User-Agent": f"TroLyHoangThien/{APP_VERSION}"})
        hasher = hashlib.sha256()
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            total = int(resp.headers.get("Content-Length") or 0)
            downloaded = 0
            with zip_path.open("wb") as out_f:
                while True:
                    chunk = resp.read(131072)
                    if not chunk:
                        break
                    out_f.write(chunk)
                    hasher.update(chunk)
                    downloaded += len(chunk)
                    if progress_cb and total > 0:
                        pct = min(80, 5 + int((downloaded / total) * 75))
                        mb_done = downloaded / (1024 * 1024)
                        mb_tot = total / (1024 * 1024)
                        progress_cb(pct, f"Đang tải gói cập nhật: {mb_done:.1f} / {mb_tot:.1f} MB…")

        actual_sha = hasher.hexdigest().lower()
        exp = (expected_sha256 or "").strip().lower()
        if exp and actual_sha != exp:
            return False, None, (
                f"Mã kiểm tra SHA-256 không khớp (tệp tải bị lỗi hoặc chưa khớp bản phát hành).\n"
                f"Kỳ vọng: {exp[:16]}…\nThực tế: {actual_sha[:16]}…"
            )

        if progress_cb:
            progress_cb(85, "Đã kiểm tra toàn vẹn SHA-256. Đang giải nén…")

        extract_dir.mkdir(parents=True, exist_ok=True)
        with zipfile.ZipFile(zip_path, "r") as zf:
            zf.extractall(extract_dir)

        # Nếu file zip bọc trong 1 thư mục con duy nhất (VD TroLyHoangThien_v1/), lấy thẳng thư mục con đó
        entries = list(extract_dir.iterdir())
        payload_dir = entries[0] if (len(entries) == 1 and entries[0].is_dir()) else extract_dir

        if progress_cb:
            progress_cb(100, "Sẵn sàng cài đặt bản cập nhật!")
        return True, payload_dir, "Tải và giải nén bản cập nhật thành công."
    except Exception as exc:
        return False, None, f"Lỗi tải hoặc giải nén bản cập nhật: {exc}"


def launch_apply_update_script(
    payload_dir: Path,
    install_dir: Path | None = None,
    exe_name: str = "",
    current_pid: int | None = None,
) -> tuple[bool, str]:
    """Tạo và chạy script `.bat` nền để chờ App thoát → chép đè bản mới → mở lại App."""
    if not IS_FROZEN and install_dir is None:
        return (
            False,
            f"Đang chạy ở chế độ mã nguồn Python (chưa đóng gói .exe). "
            f"Gói cập nhật đã giải nén sẵn tại:\n{payload_dir}",
        )

    target_dir = Path(install_dir or EXE_DIR).resolve()
    target_exe = exe_name or Path(sys.executable).name
    pid = current_pid if current_pid is not None else os.getpid()

    # Nếu bản mới đổi tên exe (VD TroLyHoangThien.exe), tự nhận diện exe mới trong payload_dir
    if not (payload_dir / target_exe).is_file():
        exes = sorted(payload_dir.glob("*.exe"))
        if exes:
            target_exe = exes[0].name

    ps_path = payload_dir.parent / "apply_update.ps1"
    log_path = payload_dir.parent / "update.log"
    p_src = str(payload_dir).replace("'", "''")
    p_dst = str(target_dir).replace("'", "''")
    p_src_exe = str(payload_dir / target_exe).replace("'", "''")
    p_dst_exe = str(target_dir / target_exe).replace("'", "''")
    p_log = str(log_path).replace("'", "''")

    ps_script = (
        "$ErrorActionPreference = 'SilentlyContinue'\n"
        "Add-Type -AssemblyName System.Windows.Forms\n"
        "Add-Type -AssemblyName System.Drawing\n"
        "$form = New-Object System.Windows.Forms.Form\n"
        f"$form.Text = 'Cập nhật {APP_NAME}'\n"
        "$form.Size = New-Object System.Drawing.Size(440, 128)\n"
        "$form.StartPosition = 'CenterScreen'\n"
        "$form.FormBorderStyle = 'FixedDialog'\n"
        "$form.MaximizeBox = $false\n"
        "$form.MinimizeBox = $false\n"
        "$form.ControlBox = $false\n"
        "$form.TopMost = $true\n"
        "$form.BackColor = [System.Drawing.Color]::White\n"
        "$lbl = New-Object System.Windows.Forms.Label\n"
        "$lbl.Text = 'Bước 1/3: Đang đóng phiên bản cũ...'\n"
        "$lbl.Location = New-Object System.Drawing.Point(18, 18)\n"
        "$lbl.Size = New-Object System.Drawing.Size(400, 26)\n"
        "$lbl.Font = New-Object System.Drawing.Font('Segoe UI', 10, [System.Drawing.FontStyle]::Bold)\n"
        "$lbl.ForeColor = [System.Drawing.Color]::FromArgb(30, 58, 138)\n"
        "$bar = New-Object System.Windows.Forms.ProgressBar\n"
        "$bar.Location = New-Object System.Drawing.Point(18, 52)\n"
        "$bar.Size = New-Object System.Drawing.Size(392, 22)\n"
        "$bar.Style = 'Continuous'\n"
        "$bar.Minimum = 0; $bar.Maximum = 100; $bar.Value = 20\n"
        "$form.Controls.Add($lbl)\n"
        "$form.Controls.Add($bar)\n"
        "$form.Show()\n"
        "[System.Windows.Forms.Application]::DoEvents()\n"
        f"'[START] ' + (Get-Date -Format 'HH:mm:ss') + ' PID={pid}' | Out-File -FilePath '{p_log}' -Encoding utf8\n"
        f"for ($i = 0; $i -lt 10; $i++) {{\n"
        f"    if (-not (Get-Process -Id {pid} -ErrorAction SilentlyContinue)) {{ break }}\n"
        "    [System.Windows.Forms.Application]::DoEvents()\n"
        "    Start-Sleep -Milliseconds 300\n"
        "}\n"
        f"Stop-Process -Id {pid} -Force -ErrorAction SilentlyContinue\n"
        "Get-Process -Name 'QtWebEngineProcess' -ErrorAction SilentlyContinue | Stop-Process -Force -ErrorAction SilentlyContinue\n"
        "Start-Sleep -Milliseconds 400\n"
        "$lbl.Text = 'Bước 2/3: Đang cài đặt bản mới (chỉ mất vài giây)...'\n"
        "$bar.Value = 55\n"
        "[System.Windows.Forms.Application]::DoEvents()\n"
        f"Copy-Item -Path '{p_src_exe}' -Destination '{p_dst_exe}' -Force\n"
        f"robocopy '{p_src}' '{p_dst}' /E /XO /MT:8 /R:5 /W:1 /NFL /NDL /NJH /NJS | Out-Null\n"
        f"'[ROBOCOPY] exit=' + $LASTEXITCODE | Out-File -FilePath '{p_log}' -Append -Encoding utf8\n"
        "$lbl.Text = 'Bước 3/3: Hoàn tất! Đang mở lại ứng dụng bản mới...'\n"
        "$bar.Value = 100\n"
        "[System.Windows.Forms.Application]::DoEvents()\n"
        f"Start-Process -FilePath '{p_dst_exe}'\n"
        "Start-Sleep -Milliseconds 700\n"
        "$form.Close()\n"
        f"'[LAUNCHED] ' + (Get-Date -Format 'HH:mm:ss') | Out-File -FilePath '{p_log}' -Append -Encoding utf8\n"
    )
    ps_path.write_text(ps_script, encoding="utf-8-sig")

    # Chỉ dùng CREATE_NO_WINDOW để tuyệt đối không hiện cửa sổ đen cmd; hộp thoại WinForms nhỏ sẽ hiện rõ tiến trình
    creation_flags = 0x08000000 if sys.platform == "win32" else 0
    subprocess.Popen(
        [
            "powershell.exe",
            "-NoProfile",
            "-WindowStyle",
            "Hidden",
            "-ExecutionPolicy",
            "Bypass",
            "-File",
            str(ps_path),
        ],
        cwd=str(payload_dir.parent),
        creationflags=creation_flags,
        close_fds=True,
    )
    return True, f"Đang áp dụng bản cập nhật cho {APP_NAME} và tự khởi động lại…"
