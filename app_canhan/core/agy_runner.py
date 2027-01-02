"""Cầu nối chạy ngầm Antigravity CLI (agy.exe) trong QThread, không khóa UI."""

from __future__ import annotations

import json
import os
import queue
import re
import shutil
import subprocess
import sys
import threading
import time
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from core.config import REPO_ROOT, RUNTIME_DIR
from core.verifier import build_fix_prompt, verify_output

CREATE_NO_WINDOW = 0x08000000
PERCENT_RE = re.compile(r"(?<!\d)(100|[1-9]?\d)\s*%")
RESULT_LINE_RE = re.compile(r"KET_QUA:\s*(.+)", re.IGNORECASE)
HEARTBEAT_SECONDS = 3.0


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


def _parse_model_table(stdout: str) -> list[tuple[str, str]]:
    models: list[tuple[str, str]] = []
    for raw in (stdout or "").splitlines():
        parts = [part.strip() for part in raw.split("\t") if part.strip()]
        if not parts or parts[0].lower().startswith(("fetch", "usage")):
            continue
        if len(parts) >= 2:
            models.append((parts[0], parts[1]))
        elif " " not in parts[0]:
            models.append((parts[0], parts[0]))
    return models


_EMAIL_RE = re.compile(r"[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}")


def fetch_agy_account_email(timeout: float = 15.0) -> str:
    """Lấy email tài khoản đang đăng nhập qua lệnh chính thức `agy login --status`."""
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
            cwd=str(REPO_ROOT),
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


def check_agy_status(timeout: float = 35.0) -> tuple[bool, bool, str, list[tuple[str, str]]]:
    """Trả về (installed, logged_in, info_or_email, models)."""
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
            cwd=str(REPO_ROOT),
            creationflags=flags,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return True, False, str(exc), []
    models = _parse_model_table(res.stdout)
    if res.returncode == 0 and models:
        email = fetch_agy_account_email(timeout=10.0)
        return True, True, (email or models[0][0]), models
    detail = (res.stdout + "\n" + res.stderr).strip()[:300]
    return True, False, detail or "Chưa đăng nhập ACLI", []


def fetch_agy_usage(timeout: float = 25.0) -> tuple[bool, list[dict], str]:
    """Gọi `agy usage` trả về (ok, rows, raw_error). Mỗi row: group, limit_type, remaining_pct, used_pct, reset_iso."""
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
            cwd=str(REPO_ROOT),
            creationflags=flags,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, [], str(exc)
    if res.returncode != 0:
        return False, [], (res.stdout + "\n" + res.stderr).strip()[:300]

    rows: list[dict] = []
    for raw in (res.stdout or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        parts = [p.strip() for p in line.split("\t")]
        if len(parts) < 3:
            continue
        m_pct = re.search(r"(\d+)\s*%", parts[2])
        if not m_pct:
            continue
        rem = max(0, min(100, int(m_pct.group(1))))
        rows.append({
            "group": parts[0],
            "limit_type": parts[1],
            "remaining": rem,
            "used": 100 - rem,
            "reset_iso": parts[3] if len(parts) >= 4 else "",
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
        return False, "Chưa tìm thấy agy.exe. Vui lòng cài đặt ACLI trước."
    subprocess.Popen(["powershell.exe", "-NoExit", "-Command", f"& '{agy}' login"])
    return True, "Đã mở cửa sổ đăng nhập ACLI."


def logout_agy() -> tuple[bool, str]:
    """Đăng xuất tài khoản ACLI hiện tại (`agy logout`)."""
    agy = find_agy()
    if not agy:
        return False, "Chưa tìm thấy agy.exe."
    try:
        proc = subprocess.run(
            [agy, "logout"],
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=15,
            creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
        )
        if proc.returncode == 0:
            return True, "Đã đăng xuất tài khoản ACLI hiện tại."
        err = (proc.stderr or proc.stdout or "").strip()
        return False, err or f"Mã lỗi {proc.returncode}"
    except Exception as exc:
        return False, str(exc)


def switch_agy_account() -> tuple[bool, str]:
    """Đăng xuất tài khoản ACLI cũ và mở ngay cửa sổ đăng nhập tài khoản khác."""
    ok_out, msg_out = logout_agy()
    ok_in, msg_in = open_agy_login()
    if ok_in:
        prefix = "Đã đăng xuất tài khoản cũ. " if ok_out else f"({msg_out}) "
        return True, prefix + "Đã mở cửa sổ đăng nhập tài khoản mới — hoàn tất trên trình duyệt rồi bấm 'Kiểm tra lại'."
    return False, msg_in


def build_agy_command(
    agy: str,
    prompt_path: Path,
    model: str = "",
    effort: str = "",
    extra_dirs: list[Path] | None = None,
    resume_session_id: str = "",
) -> list[str]:
    instruction = (
        "Read the following UTF-8 file and follow all instructions strictly without asking questions. "
        "Do not open any browser. File: "
        f"{prompt_path}"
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
    res_id = (resume_session_id or "").strip()
    if res_id:
        cmd.extend(["--resume", res_id])
    chosen = (model or "").strip()
    if chosen:
        cmd.extend(["--model", chosen])
    eff = (effort or "").strip().lower()
    if eff in {"low", "medium", "high"}:
        cmd.extend(["--effort", eff])
    for d in extra_dirs or []:
        if d and d.is_dir():
            cmd.extend(["--add-dir", str(d)])
    return cmd


_EFFORT_SUFFIX_RE = re.compile(r"\s*\((low|medium|high|xhigh)\)\s*$", re.IGNORECASE)


def group_models_by_family(models: list[tuple[str, str]]) -> dict[str, dict[str, str]]:
    """Nhóm bảng `agy models` theo dòng model -> { 'high': id, 'medium': id, 'low': id, 'default': id }."""
    grouped: dict[str, dict[str, str]] = {}
    for model_id, label in models or []:
        m = _EFFORT_SUFFIX_RE.search(label)
        if m:
            level = m.group(1).lower()
            family = _EFFORT_SUFFIX_RE.sub("", label).strip()
        else:
            level = "default"
            family = label.strip()
        bucket = grouped.setdefault(family, {})
        bucket[level] = model_id
        if "default" not in bucket:
            bucket["default"] = model_id
    return grouped


def resolve_model_id(grouped: dict[str, dict[str, str]], family: str, effort: str) -> str:
    """Trả về model_id khớp nhất cho (family, effort) trong ACLI."""
    if not family or family not in grouped:
        return ""
    bucket = grouped[family]
    eff = (effort or "medium").strip().lower()
    if eff in bucket:
        return bucket[eff]
    for fallback in ("medium", "high", "low", "default"):
        if fallback in bucket:
            return bucket[fallback]
    return ""


class StreamState:
    def __init__(self) -> None:
        self.step_counter = 0
        self.last_index = None
        self.last_logged_stage = ""
        self.captured_result = ""
        self.final_response = ""
        self.progress = 5
        self.raw_lines = 0


def _event_name(data: dict) -> str:
    ev = data.get("event")
    if isinstance(ev, str) and ev.strip():
        return ev.strip()
    if isinstance(ev, dict):
        for k in ("step_update", "text_delta", "thinking_delta", "result", "init"):
            if k in ev:
                return k
    for k in ("type", "kind"):
        v = data.get(k)
        if isinstance(v, str) and v.strip():
            return v.strip()
    for k in ("step_update", "text_delta", "thinking_delta", "result", "init"):
        if k in data:
            return k
    return ""


def _payload(data: dict, event: str) -> dict:
    ev = data.get("event")
    if isinstance(ev, dict) and isinstance(ev.get(event), dict):
        return ev[event]
    if isinstance(data.get(event), dict):
        return data[event]
    return data


def _extract_delta(update: dict, data: dict, event: str) -> str:
    for src in (update, data):
        for k in ("text_delta", "textDelta", "thinking_delta", "thinkingDelta", "text", "delta"):
            v = src.get(k)
            if isinstance(v, str) and v:
                return v
    direct = data.get(event)
    return direct if isinstance(direct, str) else ""


def _capture_result(text: str, state: StreamState) -> None:
    m = RESULT_LINE_RE.search(text or "")
    if m:
        state.captured_result = m.group(1).strip().strip('"').strip("'")


def _newest_file(directory: Path, since: float) -> Path | None:
    if not directory.is_dir():
        return None
    found: list[Path] = []
    for p in directory.rglob("*"):
        if not p.is_file() or p.suffix.lower() in {".tmp", ".partial", ".aux", ".log", ".out"}:
            continue
        try:
            if p.stat().st_mtime >= since - 1.5:
                found.append(p)
        except OSError:
            continue
    return max(found, key=lambda item: item.stat().st_mtime) if found else None


class AcliWorker(QThread):
    """Chạy agy.exe -p kèm tiến trình thời gian thực & vòng kiểm định Hard Gate tự sửa tối đa 2 vòng."""

    signal_log = Signal(str)
    signal_progress = Signal(int)
    signal_stage = Signal(str)
    signal_session_id = Signal(str)
    signal_finished = Signal(bool, str, str)  # ok, result_path_or_error, full_response

    def __init__(
        self,
        prompt: str,
        output_dir: str | Path,
        model: str = "",
        effort: str = "medium",
        verify_kind: str = "",
        max_rounds: int = 2,
        extra_dirs: list[Path] | None = None,
        task_tag: str = "task",
        resume_session_id: str = "",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.prompt = prompt
        self.output_dir = Path(output_dir)
        self.model = model or ""
        self.effort = (effort or "medium").strip().lower()
        self.verify_kind = verify_kind or ""
        self.max_rounds = max(1, min(2, int(max_rounds)))
        self.extra_dirs = extra_dirs or []
        self.task_tag = task_tag
        self.resume_session_id = (resume_session_id or "").strip()
        self._captured_session_id = ""
        self._process: subprocess.Popen | None = None
        self._stopped = False

    def stop(self) -> None:
        self._stopped = True
        proc = self._process
        if proc is None or proc.poll() is not None:
            return
        if sys.platform == "win32":
            subprocess.run(
                ["taskkill", "/F", "/T", "/PID", str(proc.pid)],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=CREATE_NO_WINDOW,
                check=False,
            )
        else:
            proc.kill()

    def _run_single_turn(
        self,
        agy: str,
        prompt_text: str,
        round_num: int,
        total_rounds: int,
        resume_id: str = "",
    ) -> tuple[int, str, str]:
        self.output_dir.mkdir(parents=True, exist_ok=True)
        RUNTIME_DIR.mkdir(parents=True, exist_ok=True)
        prompt_path = RUNTIME_DIR / f"prompt_{self.task_tag}_r{round_num}.md"
        prompt_path.write_text(prompt_text, encoding="utf-8")
        started = time.time()

        cmd = build_agy_command(agy, prompt_path, self.model, self.effort, self.extra_dirs, resume_session_id=resume_id)
        flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
        eff_label = self.effort.upper() if self.effort else "MEDIUM"
        prefix = f"Vòng {round_num}/{total_rounds}"
        mode_note = " • Nối phiên (tiết kiệm quota)" if resume_id else ""
        self.signal_stage.emit(f"{prefix} • Khởi chạy ACLI ({eff_label}{mode_note})")
        self.signal_log.emit(f"▶ [{prefix}] Khởi chạy ACLI ({self.model or 'model mặc định'} • Mức độ: {eff_label}{mode_note})…")
        base_pct = 5 if round_num == 1 else 62
        cap_pct = 86 if (self.verify_kind and round_num == 1) else 95
        self.signal_progress.emit(base_pct)

        try:
            proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=str(REPO_ROOT),
                creationflags=flags,
            )
            self._process = proc
        except OSError as exc:
            self.signal_log.emit(f"❌ Không khởi chạy được agy.exe: {exc}")
            return -1, str(exc), ""

        line_q: queue.Queue[str | None] = queue.Queue()

        def _reader() -> None:
            assert proc.stdout is not None
            for raw in proc.stdout:
                line_q.put(raw)
            line_q.put(None)

        threading.Thread(target=_reader, daemon=True).start()

        state = StreamState()
        state.progress = base_pct
        last_beat = time.monotonic()
        chunks: list[str] = []
        delta_buf = ""

        def _flush_delta_buf(force: bool = False) -> None:
            nonlocal delta_buf
            if not delta_buf:
                return
            if "\n" in delta_buf:
                parts = delta_buf.split("\n")
                for ln in parts[:-1]:
                    if ln.strip():
                        self.signal_log.emit(ln.rstrip())
                delta_buf = parts[-1]
            if force and delta_buf.strip():
                self.signal_log.emit(delta_buf.rstrip())
                delta_buf = ""

        while True:
            if self._stopped:
                break
            try:
                item = line_q.get(timeout=0.5)
            except queue.Empty:
                if proc.poll() is not None:
                    break
                if time.monotonic() - last_beat >= HEARTBEAT_SECONDS:
                    last_beat = time.monotonic()
                    state.progress = min(cap_pct, state.progress + 1)
                    self.signal_progress.emit(state.progress)
                continue

            if item is None:
                break
            last_beat = time.monotonic()
            line = item.strip()
            if not line:
                continue

            try:
                data = json.loads(line)
            except json.JSONDecodeError:
                state.raw_lines += 1
                self.signal_log.emit(line)
                chunks.append(line)
                _capture_result(line, state)
                m = PERCENT_RE.findall(line)
                pct = int(m[-1]) if m else min(cap_pct, base_pct + state.raw_lines)
                if pct > state.progress:
                    state.progress = min(cap_pct, pct)
                    self.signal_progress.emit(state.progress)
                continue

            if not isinstance(data, dict):
                self.signal_log.emit(line)
                continue

            # Ghi nhận conversation_id để nối phiên (--resume) cho khung Chat AI chung
            cid = data.get("conversation_id") or data.get("session_id") or ""
            if not cid and isinstance(data.get("event"), dict):
                for _ek in ("init", "result"):
                    _sub = data["event"].get(_ek)
                    if isinstance(_sub, dict) and (_sub.get("conversation_id") or _sub.get("session_id")):
                        cid = _sub.get("conversation_id") or _sub.get("session_id")
                        break
            if isinstance(cid, str) and cid.strip() and cid.strip() != self._captured_session_id:
                self._captured_session_id = cid.strip()
                self.signal_session_id.emit(self._captured_session_id)

            ev = _event_name(data)
            if ev == "init":
                self.signal_stage.emit(f"{prefix} • Đã kết nối phiên AI")
                self.signal_log.emit("✓ Đã kết nối phiên ACLI.")
                state.progress = max(state.progress, base_pct + 5)
                self.signal_progress.emit(state.progress)
            elif ev == "step_update":
                upd = _payload(data, "step_update")
                idx = upd.get("step_index", upd.get("stepIndex"))
                is_new_step = idx is None or idx != state.last_index
                if is_new_step:
                    state.step_counter += 1
                    state.last_index = idx
                stype = str(upd.get("step_type", upd.get("stepType", "")) or "")
                tool_name = str(
                    upd.get("tool_name")
                    or upd.get("toolName")
                    or upd.get("name")
                    or ""
                ).strip()
                detail_tag = tool_name or stype
                stage_txt = f"{prefix} • Bước {state.step_counter}" + (f" ({detail_tag})" if detail_tag else "")
                self.signal_stage.emit(stage_txt)
                delta = _extract_delta(upd, data, ev)
                state.progress = max(state.progress, min(cap_pct, base_pct + 6 + state.step_counter * 4))
                self.signal_progress.emit(state.progress)
                if delta:
                    chunks.append(delta)
                    _capture_result(delta, state)
                    delta_buf += delta
                    _flush_delta_buf(False)
                elif is_new_step and stage_txt != state.last_logged_stage:
                    _flush_delta_buf(True)
                    state.last_logged_stage = stage_txt
                    self.signal_log.emit(f"• {stage_txt}")
            elif ev in {"text_delta", "thinking_delta"}:
                upd = _payload(data, ev)
                delta = _extract_delta(upd, data, ev)
                if delta:
                    if ev == "text_delta":
                        chunks.append(delta)
                    _capture_result(delta, state)
                    delta_buf += delta
                    _flush_delta_buf(False)
            elif ev == "result":
                _flush_delta_buf(True)
                res = _payload(data, "result")
                resp = res.get("response", res.get("text", ""))
                if not isinstance(resp, str):
                    resp = json.dumps(resp, ensure_ascii=False) if resp else ""
                state.final_response = resp
                _capture_result(resp, state)
                self.signal_log.emit(f"✓ [{prefix}] ACLI đã hoàn thành phản hồi.")
            else:
                txt = data.get("text") or data.get("message") or ""
                if isinstance(txt, str) and txt.strip():
                    _flush_delta_buf(True)
                    self.signal_log.emit(txt.rstrip())
                    chunks.append(txt)
                    _capture_result(txt, state)

        _flush_delta_buf(True)
        ret = proc.wait()
        self._process = None
        full_text = state.final_response or "\n".join(chunks)
        result_path = state.captured_result
        if not result_path or not Path(result_path).exists():
            newest = _newest_file(self.output_dir, started)
            if newest:
                result_path = str(newest)
        return ret, result_path, full_text

    def run(self) -> None:
        agy = find_agy()
        if not agy:
            self.signal_log.emit("❌ Không tìm thấy agy.exe trên máy.")
            self.signal_finished.emit(False, "Không tìm thấy agy.exe", "")
            return

        total_rounds = self.max_rounds if self.verify_kind else 1
        current_prompt = self.prompt
        last_result = ""
        last_text = ""

        for round_num in range(1, total_rounds + 1):
            use_resume = self.resume_session_id if round_num == 1 else self._captured_session_id
            ret, result_path, full_text = self._run_single_turn(
                agy, current_prompt, round_num, total_rounds, resume_id=use_resume
            )
            # Nếu nối phiên cũ thất bại (phiên cũ đã hết hạn/xóa) -> tự động chạy lại phiên mới để không lỗi
            if use_resume and not self._stopped and ret != 0 and not full_text.strip():
                self.signal_log.emit("↻ Phiên cũ không còn hiệu lực — tự động mở phiên mới…")
                self.resume_session_id = ""
                ret, result_path, full_text = self._run_single_turn(
                    agy, current_prompt, round_num, total_rounds, resume_id=""
                )
            if self._stopped:
                self.signal_log.emit("⏹ Đã dừng theo yêu cầu người dùng.")
                self.signal_finished.emit(False, "Đã dừng", "")
                return

            if result_path:
                last_result = result_path
            if full_text:
                last_text = full_text

            ok_turn = ret == 0 or (result_path and Path(result_path).exists()) or bool(full_text.strip())
            if not ok_turn:
                self.signal_finished.emit(False, f"ACLI thoát với mã {ret}", last_text)
                return

            if self.verify_kind and last_result and Path(last_result).is_file():
                self.signal_stage.emit(f"Kiểm định Hard Gate (Vòng {round_num}/{total_rounds})…")
                self.signal_progress.emit(90 if round_num == 1 else 97)
                report = verify_output(last_result, self.verify_kind)
                self.signal_log.emit(f"🔍 [{report.summary}] {Path(last_result).name}")
                for w in report.warnings:
                    self.signal_log.emit(f"   ⚠ Lưu ý: {w}")
                for e in report.errors:
                    self.signal_log.emit(f"   ✗ Lỗi: {e}")

                if report.passed:
                    self.signal_progress.emit(100)
                    self.signal_finished.emit(True, last_result, last_text)
                    return

                if round_num < total_rounds:
                    self.signal_log.emit(f"↻ Đang gửi lỗi cho ACLI tự sửa (Vòng {round_num + 1}/{total_rounds})…")
                    current_prompt = build_fix_prompt(Path(last_result), report, round_num + 1)
                    continue
                else:
                    self.signal_log.emit("⚠ Đã hết 2 vòng tự sửa; bàn giao file kèm danh sách lỗi để bạn kiểm tra.")
                    self.signal_progress.emit(100)
                    self.signal_finished.emit(True, last_result, last_text)
                    return

            self.signal_progress.emit(100)
            self.signal_finished.emit(True, last_result, last_text)
            return
