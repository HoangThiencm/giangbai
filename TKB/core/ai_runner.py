"""Cầu nối 'Dùng AI xếp TKB' qua Antigravity CLI (agy.exe) chạy ngầm trên QThread.

Nguyên tắc an toàn & trung thực:
- Xuất trọn bộ bài toán (project JSON) vào TKB/data/ai_workspace/ai_input.tkb.json.
- Gọi agy.exe với prompt rõ ràng yêu cầu AI viết/chạy chiến lược giải & tối ưu trực tiếp,
  tự kiểm chứng bằng core.beautifier.audit_schedule và ghi kết quả ra ai_output.tkb.json.
- Khi agy.exe hoàn tất, App LUÔN tự kiểm định độc lập lại ai_output.tkb.json bằng
  audit_schedule (đếm đủ tiết, kiểm tra lỗi cứng, lủng lớp, lủng GV) trước khi nạp vào UI.
"""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time

from PySide6.QtCore import QThread, Signal

from core.beautifier import audit_schedule
from core.models import ScheduleResult, TkbProject
from core.storage import APP_ROOT, DATA_DIR, load_project, save_project

CREATE_NO_WINDOW = 0x08000000
AI_WORKSPACE = DATA_DIR / "ai_workspace"
_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


def find_agy() -> str | None:
    names = ("agy.exe", "agy") if sys.platform == "win32" else ("agy",)
    for name in names:
        found = shutil.which(name)
        if found and Path(found).is_file():
            return str(Path(found))
    local = os.environ.get("LOCALAPPDATA", "")
    if local:
        root = Path(local) / "agy"
        for rel in ("bin/agy.exe", "agy.exe", "bin/agy"):
            p = root / rel
            if p.is_file():
                return str(p)
        if root.is_dir():
            for p in root.rglob("agy.exe"):
                if p.is_file():
                    return str(p)
    return None


def fetch_agy_account_email(timeout: float = 12.0) -> str:
    """Lấy email tài khoản ACLI đang đăng nhập qua `agy login --status`."""
    agy = find_agy()
    if not agy:
        return ""
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        res = subprocess.run(
            [agy, "login", "--status"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            cwd=str(APP_ROOT),
            creationflags=flags,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired):
        return ""
    out = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()
    if res.returncode == 0:
        m = _EMAIL_RE.search(out)
        if m:
            return m.group(0)
    return ""


def format_reset_vn(iso_str: str) -> str:
    """Chuyển thời điểm hồi hạn mức ISO UTC sang giờ Việt Nam (UTC+7)."""
    s = (iso_str or "").strip()
    if not s:
        return ""
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        vn = dt.astimezone(timezone(timedelta(hours=7)))
        return vn.strftime("%H:%M ngày %d/%m/%Y")
    except ValueError:
        return s


def check_agy_status(timeout: float = 35.0) -> tuple[bool, bool, str, list[tuple[str, str]]]:
    """Kiểm tra cài đặt + trạng thái đăng nhập + danh sách Model.
    Trả về (installed, logged_in, email_or_detail, models).
    """
    agy = find_agy()
    if not agy:
        return False, False, "Không tìm thấy agy.exe", []
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        res = subprocess.run(
            [agy, "models"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            cwd=str(APP_ROOT),
            creationflags=flags,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return True, False, str(exc), []

    models: list[tuple[str, str]] = []
    for raw in (res.stdout or "").splitlines():
        parts = [p.strip() for p in raw.split("\t") if p.strip()]
        if not parts or parts[0].lower().startswith(("fetch", "usage")):
            continue
        models.append((parts[0], parts[1] if len(parts) >= 2 else parts[0]))

    if res.returncode == 0 and models:
        email = fetch_agy_account_email(timeout=10.0)
        return True, True, (email or models[0][0]), models

    detail = ((res.stdout or "") + "\n" + (res.stderr or "")).strip()[:300]
    return True, False, detail or "Chưa đăng nhập ACLI", []


def fetch_agy_usage(timeout: float = 25.0) -> tuple[bool, list[dict], str]:
    """Lấy Hạn mức sử dụng (Quota 5 giờ & Tuần) theo từng nhóm Model qua `agy usage`.
    Trả về (ok, rows, error).
    """
    agy = find_agy()
    if not agy:
        return False, [], "Không tìm thấy agy.exe"
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        res = subprocess.run(
            [agy, "usage"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=timeout,
            cwd=str(APP_ROOT),
            creationflags=flags,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, [], str(exc)
    if res.returncode != 0:
        return False, [], ((res.stdout or "") + "\n" + (res.stderr or "")).strip()[:300]

    rows: list[dict] = []
    for raw in (res.stdout or "").splitlines():
        parts = [p.strip() for p in raw.strip().split("\t")]
        if len(parts) < 3:
            continue
        m_pct = re.search(r"(\d+)\s*%", parts[2])
        if not m_pct:
            continue
        rem = max(0, min(100, int(m_pct.group(1))))
        reset_iso = parts[3] if len(parts) >= 4 else ""
        rows.append({
            "group": parts[0],
            "limit_type": parts[1],
            "remaining": rem,
            "used": 100 - rem,
            "reset_iso": reset_iso,
            "reset_vn": format_reset_vn(reset_iso),
        })
    return True, rows, ""


def open_agy_install() -> None:
    """Mở PowerShell chạy script cài đặt Antigravity CLI chính thức."""
    cmd = "irm https://antigravity.google/cli/install.ps1 | iex"
    subprocess.Popen(["powershell.exe", "-NoExit", "-ExecutionPolicy", "Bypass", "-Command", cmd])


def open_agy_login() -> tuple[bool, str]:
    """Mở PowerShell chạy `agy login` để đăng nhập tài khoản ACLI."""
    agy = find_agy()
    if not agy:
        return False, "Chưa tìm thấy agy.exe trên máy. Hãy chọn 'Cài đặt ACLI' trước."
    subprocess.Popen(["powershell.exe", "-NoExit", "-Command", f"& '{agy}' login"])
    return True, "Đã mở cửa sổ đăng nhập ACLI. Hoàn tất trên trình duyệt rồi bấm 'Kiểm tra lại trạng thái'."


def logout_agy() -> tuple[bool, str]:
    """Đăng xuất tài khoản ACLI hiện tại (`agy logout`)."""
    agy = find_agy()
    if not agy:
        return False, "Chưa tìm thấy agy.exe."
    flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
    try:
        proc = subprocess.run(
            [agy, "logout"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            creationflags=flags,
            check=False,
        )
        if proc.returncode == 0:
            return True, "Đã đăng xuất tài khoản ACLI."
        return False, (proc.stderr or proc.stdout or "").strip() or f"Mã lỗi {proc.returncode}"
    except Exception as exc:
        return False, str(exc)


def switch_agy_account() -> tuple[bool, str]:
    """Đăng xuất tài khoản cũ và mở ngay cửa sổ đăng nhập tài khoản ACLI mới."""
    ok_out, msg_out = logout_agy()
    ok_in, msg_in = open_agy_login()
    if ok_in:
        prefix = "Đã đăng xuất tài khoản cũ. " if ok_out else f"({msg_out}) "
        return True, prefix + msg_in
    return False, msg_in


def build_ai_tkb_prompt(input_json: Path, output_json: Path, extra_notes: str = "") -> str:
    extra = f"\nYêu cầu bổ sung từ người dùng:\n{extra_notes.strip()}\n" if extra_notes.strip() else ""
    return f"""Bạn là chuyên gia tối ưu hóa bài toán Xếp Thời khóa biểu (Timetabling).
Hãy xếp và tối ưu Thời khóa biểu từ tệp dự án đầu vào sau đây và ghi kết quả hoàn chỉnh ra tệp đầu ra.

- Thư mục mã nguồn ứng dụng TKB: `{APP_ROOT}`
- Tệp dự án đầu vào (JSON): `{input_json}`
- Tệp dự án đầu ra BẮT BUỘC phải ghi (JSON): `{output_json}`
{extra}
Yêu cầu bắt buộc:
1. Dùng Python trong thư mục `{APP_ROOT}` (`sys.path.insert(0, r"{APP_ROOT}")`), đọc dự án bằng `core.storage.load_project(r"{input_json}")`.
2. Phân tích dữ liệu thực tế (số lớp, số GV, phân hiệu nếu có, khung tiết Sáng/Chiều, tiết cố định, tiết đã ghim, ràng buộc cứng `unavailable_slots`, nguyện vọng nghỉ ưu tiên `leave_priority` / `preferred_off_days`, nhóm môn CT2018, nhóm tiết liên kết).
3. Viết và chạy script Python tạm (trong `{AI_WORKSPACE}`) để xếp và tối ưu Thời khóa biểu đạt chất lượng tốt nhất có thể:
   - Xếp đủ **100% số tiết phân công** (không bỏ sót tiết nào).
   - **0 vi phạm ràng buộc cứng** (`hard_violations == 0`: không trùng lớp, không trùng GV, không trùng phòng quá sức chứa, tuân thủ 100% ô khóa cứng `unavailable_slots`, tuân thủ 100% quy tắc phân hiệu & tiết cố định/ghim).
   - **0 lủng tiết lớp & 0 trống tiết đầu buổi** (`class_holes == 0`, `class_start_late == 0`).
   - Giảm tối đa lỗ trống GV (`teacher_gaps`), buổi mồ côi 1 tiết GV (`teacher_orphans`), số lần đổi phân hiệu trong ngày, và tối đa hóa tỷ lệ đạt nguyện vọng nghỉ 1 ngày của các GV có `leave_priority in (1, 2)`.
   - Có thể kết hợp `core.solver.solve_portfolio`, `core.beautifier.beautify_schedule` và thuật toán tối ưu cục bộ/Kempe/LNS chuyên biệt viết thêm cho các nút thắt của trường này.
4. Trước khi lưu, BẮT BUỘC kiểm chứng độc lập bằng `core.beautifier.audit_schedule(project, result.lessons)` và gán `project.result = result`, sau đó lưu ra `{output_json}` bằng `core.storage.save_project(project, r"{output_json}")`.
5. Không chỉnh sửa bất kỳ tệp mã nguồn nào trong `{APP_ROOT}/core/` hay `{APP_ROOT}/ui/`. Chỉ ghi tệp tạm trong `{AI_WORKSPACE}` và tệp kết quả `{output_json}`.
6. Kết thúc bằng 1 dòng tóm tắt ngắn: `KET_QUA: placed/total | score=XX.X | hard=0 | cls_holes=0 | t_gaps=X | t_orph=X`.
"""


def validate_ai_output(original_project: TkbProject, output_path: Path) -> tuple[bool, ScheduleResult | None, str]:
    """Kiểm định độc lập tệp kết quả do AI xuất ra — chặn tuyệt đối nếu sai cấu trúc hoặc gian lận dữ liệu."""
    if not output_path.is_file():
        return False, None, "AI chưa tạo tệp kết quả ai_output.tkb.json."
    try:
        out_proj = load_project(output_path)
    except Exception as exc:
        return False, None, f"Tệp kết quả AI không hợp lệ: {exc}"

    if not out_proj.result or not out_proj.result.lessons:
        return False, None, "Kết quả AI không chứa danh sách tiết học nào."

    res = out_proj.result
    # Kiểm định độc lập trên CHÍNH ràng buộc của original_project (tránh trường hợp sửa mất ràng buộc gốc)
    res.audit = audit_schedule(original_project, res.lessons)
    req = original_project.total_assigned_periods()
    placed_reg = sum(1 for x in res.lessons if not x.is_fixed)
    res.total_required_periods = req
    res.placed_periods = placed_reg
    if placed_reg == req and not res.unplaced:
        res.status = "complete"
    elif placed_reg > 0:
        res.status = "partial"
    else:
        res.status = "infeasible"

    if res.audit.hard_violations > 0:
        return (
            False,
            res,
            f"Kết quả AI còn {res.audit.hard_violations} vi phạm ràng buộc cứng (không tự động áp dụng để đảm bảo an toàn).",
        )
    return True, res, f"AI xếp {placed_reg}/{req} tiết · Điểm đẹp {res.audit.score}/100 · Lỗ GV: {res.audit.teacher_gaps} · Mồ côi: {res.audit.teacher_orphans}."


class AiScheduleWorker(QThread):
    """Chạy `agy.exe` trong nền để xếp TKB, phát log tiến độ và hỗ trợ nút Dừng."""

    progress = Signal(int, str)
    finished_ai = Signal(bool, object, str)  # ok, ScheduleResult | None, message

    def __init__(self, project: TkbProject, extra_notes: str = "", model: str = "") -> None:
        super().__init__()
        self._project = deepcopy(project)
        self._extra_notes = extra_notes
        self._model = model
        self._proc: subprocess.Popen | None = None
        self._cancel = False

    def request_cancel(self) -> None:
        self._cancel = True
        if self._proc and self._proc.poll() is None:
            try:
                self._proc.terminate()
            except Exception:
                pass

    def run(self) -> None:
        t0 = time.perf_counter()
        agy = find_agy()
        if not agy:
            self.finished_ai.emit(
                False,
                None,
                "Không tìm thấy Antigravity CLI (agy.exe) trên máy. Hãy cài đặt và đăng nhập ACLI trước khi dùng tính năng 'Dùng AI xếp TKB'.",
            )
            return

        AI_WORKSPACE.mkdir(parents=True, exist_ok=True)
        in_path = AI_WORKSPACE / "ai_input.tkb.json"
        out_path = AI_WORKSPACE / "ai_output.tkb.json"
        prompt_path = AI_WORKSPACE / "ai_prompt.md"
        if out_path.exists():
            try:
                out_path.unlink()
            except OSError:
                pass

        self.progress.emit(5, "Đang xuất dữ liệu & ràng buộc cho AI (ACLI)...")
        save_project(self._project, in_path)
        prompt_path.write_text(build_ai_tkb_prompt(in_path, out_path, self._extra_notes), encoding="utf-8")

        instruction = (
            "Read the following UTF-8 file and follow all instructions strictly without asking questions. "
            f"Do not open any browser. File: {prompt_path}"
        )
        cmd = [
            agy,
            "-p",
            instruction,
            "--disable-slash-commands",
            "--dangerously-skip-permissions",
            "--output-format",
            "stream-json",
        ]
        if self._model.strip():
            cmd.extend(["--model", self._model.strip()])

        self.progress.emit(12, "Đang gọi Antigravity CLI (ACLI) phân tích và xếp Thời khóa biểu...")
        flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
        try:
            self._proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(APP_ROOT),
                creationflags=flags,
            )
        except OSError as exc:
            self.finished_ai.emit(False, None, f"Không khởi chạy được agy.exe: {exc}")
            return

        pct = 15
        last_line = ""
        assert self._proc.stdout is not None
        for raw_line in self._proc.stdout:
            if self._cancel:
                break
            line = raw_line.strip()
            if not line:
                continue
            # Rút trích nội dung ngắn gọn nếu là stream-json
            display = line
            if line.startswith("{"):
                try:
                    obj = json.loads(line)
                    txt = obj.get("text") or obj.get("message") or obj.get("delta") or ""
                    if isinstance(txt, str) and txt.strip():
                        display = txt.strip()
                    else:
                        continue
                except Exception:
                    continue
            last_line = display[:140]
            pct = min(92, pct + 1)
            self.progress.emit(pct, f"AI (ACLI): {last_line}")

        rc = self._proc.wait()
        if self._cancel:
            self.finished_ai.emit(False, None, "Đã dừng tác vụ Dùng AI xếp TKB theo yêu cầu.")
            return

        self.progress.emit(95, "Đang kiểm định độc lập kết quả AI trên toàn bộ ràng buộc gốc...")
        ok, res, msg = validate_ai_output(self._project, out_path)
        if res is not None:
            res.elapsed_ms = int((time.perf_counter() - t0) * 1000)
            res.generated_at = datetime.now().isoformat(timespec="seconds")
        if not ok and rc != 0:
            msg = f"{msg} (ACLI exit={rc}: {last_line})"
        self.finished_ai.emit(ok, res, msg)
