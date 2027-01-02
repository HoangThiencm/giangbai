# -*- coding: utf-8 -*-
"""Worker chạy Antigravity CLI (agy.exe) bất đồng bộ trong QThread, hỗ trợ chat tiếp nối."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from core.agy_cli import find_agy, repo_root

CREATE_NO_WINDOW = 0x08000000
RESULT_LINE = re.compile(r"KET_QUA:\s*(.+)", re.IGNORECASE)
PPTX_PATH_RE = re.compile(r'([A-Za-z]:\\[^\r\n"\'<>|]+\.pptx)', re.IGNORECASE)


class AgyRunWorker(QThread):
    """Chạy agy -p ở chế độ stream-json, phát tín hiệu text/log/progress/conversation_id."""

    log_line = Signal(str)
    text_chunk = Signal(str)
    progress_changed = Signal(int, str)
    conversation_ready = Signal(str)
    finished_run = Signal(bool, str, str)  # ok, final_response, result_pptx_path

    def __init__(
        self,
        prompt_text: str,
        model: str = "",
        effort: str = "",
        conversation_id: str = "",
        workdir: str = "",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.prompt_text = prompt_text
        self.model = model.strip()
        self.effort = effort.strip()
        self.conversation_id = conversation_id.strip()
        self.workdir = workdir.strip() or str(repo_root())
        self._proc: subprocess.Popen | None = None
        self._stop_requested = False

    def stop_task(self) -> None:
        self._stop_requested = True
        if self._proc is not None and self._proc.poll() is None:
            try:
                self._proc.terminate()
            except OSError:
                pass

    def run(self) -> None:
        agy = find_agy()
        if not agy:
            self.finished_run.emit(False, "Không tìm thấy agy.exe trên máy.", "")
            return

        # Ghi prompt ra file tạm UTF-8 để tránh giới hạn độ dài dòng lệnh Windows
        prompt_file = None
        try:
            fd, tmp_path = tempfile.mkstemp(prefix="ppt_prompt_", suffix=".txt")
            os.close(fd)
            prompt_file = Path(tmp_path)
            prompt_file.write_text(self.prompt_text, encoding="utf-8")

            if self.conversation_id:
                instruction = self.prompt_text
            else:
                instruction = (
                    f"Read the UTF-8 instruction file at {prompt_file} and execute all steps strictly "
                    "without asking questions. Do not open browser."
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
            if self.conversation_id:
                cmd.extend(["--conversation", self.conversation_id])
            if self.model:
                cmd.extend(["--model", self.model])
            if self.effort:
                cmd.extend(["--effort", self.effort])

            flags = CREATE_NO_WINDOW if sys.platform == "win32" else 0
            self.progress_changed.emit(5, "Đang khởi động phiên Antigravity AI...")
            self._proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                cwd=self.workdir,
                creationflags=flags,
            )

            full_response = ""
            captured_pptx = ""
            step_cnt = 0

            if self._proc.stdout is not None:
                for raw in self._proc.stdout:
                    if self._stop_requested:
                        break
                    line = raw.strip()
                    if not line:
                        continue
                    try:
                        data = json.loads(line)
                    except json.JSONDecodeError:
                        self.log_line.emit(line)
                        m = RESULT_LINE.search(line)
                        if m:
                            captured_pptx = m.group(1).strip().strip('"')
                        continue

                    if not isinstance(data, dict):
                        continue

                    cid = data.get("conversation_id")
                    if isinstance(cid, str) and cid.strip() and not self.conversation_id:
                        self.conversation_id = cid.strip()
                        self.conversation_ready.emit(self.conversation_id)

                    ev = data.get("event")
                    if ev == "init":
                        init_obj = data.get("init") or {}
                        m_name = init_obj.get("model", self.model or "default")
                        self.log_line.emit(f"[AI] Đã kết nối model: {m_name}")
                        self.progress_changed.emit(10, f"Đang phân tích tài liệu ({m_name})...")
                    elif ev == "step_update":
                        su = data.get("step_update") or {}
                        stype = su.get("step_type", "")
                        state = su.get("state", "")
                        delta = su.get("text_delta", "")
                        if delta:
                            full_response += delta
                            self.text_chunk.emit(delta)
                            m = RESULT_LINE.search(full_response)
                            if m:
                                captured_pptx = m.group(1).strip().strip('"')
                        elif state == "ACTIVE":
                            step_cnt += 1
                            pct = min(92, 12 + step_cnt * 4)
                            self.progress_changed.emit(pct, f"Đang xử lý bước {step_cnt} ({stype})...")
                            self.log_line.emit(f"[Bước {step_cnt}] {stype}...")
                    elif ev == "result":
                        res = data.get("result") or {}
                        cid2 = res.get("conversation_id")
                        if isinstance(cid2, str) and cid2.strip():
                            self.conversation_id = cid2.strip()
                            self.conversation_ready.emit(self.conversation_id)
                        resp = res.get("response") or full_response
                        if resp:
                            full_response = resp
                        m = RESULT_LINE.search(full_response)
                        if m:
                            captured_pptx = m.group(1).strip().strip('"')
                        elif not captured_pptx:
                            pm = PPTX_PATH_RE.findall(full_response)
                            if pm:
                                captured_pptx = pm[-1]
                        dur = res.get("duration_seconds")
                        if dur:
                            self.log_line.emit(f"[Hoàn tất lượt] Thời gian: {dur:.1f}s")

            rc = self._proc.wait()
            if self._stop_requested:
                self.progress_changed.emit(0, "Đã dừng theo yêu cầu.")
                self.finished_run.emit(False, "Tác vụ đã bị dừng bởi người dùng.", "")
                return

            if rc == 0:
                self.progress_changed.emit(100, "Hoàn thành tạo bài giảng PPTX!")
                self.finished_run.emit(True, full_response.strip(), captured_pptx)
            else:
                self.progress_changed.emit(0, f"Lỗi (mã thoát {rc})")
                self.finished_run.emit(False, full_response.strip() or f"agy thoát với mã {rc}", captured_pptx)
        except Exception as exc:
            self.finished_run.emit(False, f"Lỗi thực thi: {exc}", "")
        finally:
            if prompt_file and prompt_file.exists():
                try:
                    prompt_file.unlink()
                except OSError:
                    pass
