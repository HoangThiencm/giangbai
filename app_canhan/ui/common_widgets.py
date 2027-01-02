"""Các widget dùng chung: PathPicker và Khung Chat AI chung + Thanh Phiên làm việc nổi bật ở đáy."""

from __future__ import annotations

import html
import time
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QImage, QKeySequence, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QFileDialog,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.config import RUNTIME_DIR


class _ChatLineEdit(QPlainTextEdit):
    """Ô nhập Chat đa dòng: Enter để gửi, Shift+Enter để xuống dòng, hỗ trợ Ctrl+V dán ảnh/file và kéo-thả."""

    files_pasted = Signal(list)
    submit_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setTabChangesFocus(True)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.setFixedHeight(38)
        self.textChanged.connect(self._auto_resize)

    def text(self) -> str:
        return self.toPlainText()

    def _auto_resize(self) -> None:
        doc_h = self.document().size().height()
        line_h = self.fontMetrics().lineSpacing()
        target = int(doc_h * line_h + 16)
        self.setFixedHeight(max(38, min(116, target)))

    def _consume_mime(self, mime) -> bool:
        if mime is None:
            return False
        added: list[str] = []
        if mime.hasUrls():
            for u in mime.urls():
                local = u.toLocalFile()
                if local and Path(local).exists():
                    added.append(local)
        if not added and mime.hasImage():
            img = mime.imageData()
            if isinstance(img, QImage) and not img.isNull():
                clip_dir = RUNTIME_DIR / "chat_clipboard"
                clip_dir.mkdir(parents=True, exist_ok=True)
                fname = f"anh_dan_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')[:19]}.png"
                out_p = clip_dir / fname
                if img.save(str(out_p), "PNG"):
                    added.append(str(out_p))
        if added:
            self.files_pasted.emit(added)
            return True
        return False

    def insertFromMimeData(self, source) -> None:
        if self._consume_mime(source):
            return
        super().insertFromMimeData(source)

    def keyPressEvent(self, event) -> None:
        if event.matches(QKeySequence.StandardKey.Paste):
            cb = QApplication.clipboard()
            if cb is not None and self._consume_mime(cb.mimeData()):
                event.accept()
                return
        if event.key() in (Qt.Key.Key_Return, Qt.Key.Key_Enter):
            mods = event.modifiers()
            if mods & (Qt.KeyboardModifier.ShiftModifier | Qt.KeyboardModifier.ControlModifier):
                # Shift+Enter hoặc Ctrl+Enter -> xuống dòng bình thường
                super().keyPressEvent(event)
                return
            event.accept()
            self.submit_requested.emit()
            return
        super().keyPressEvent(event)

    def dragEnterEvent(self, event) -> None:
        if event.mimeData() and (event.mimeData().hasUrls() or event.mimeData().hasImage()):
            event.acceptProposedAction()
            return
        super().dragEnterEvent(event)

    def dropEvent(self, event) -> None:
        if self._consume_mime(event.mimeData()):
            event.acceptProposedAction()
            return
        super().dropEvent(event)


class PathPicker(QWidget):
    """Chọn tệp hoặc thư mục gọn gàng, hỗ trợ cả nút File và Thư mục."""

    path_changed = Signal(str)

    def __init__(
        self,
        label: str,
        initial: str = "",
        allow_file: bool = True,
        allow_folder: bool = True,
        file_filter: str = "Tài liệu (*.docx *.pdf *.png *.jpg *.jpeg *.txt *.md);;Tất cả (*.*)",
        placeholder: str = "Chọn tệp hoặc thư mục...",
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.file_filter = file_filter
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(4)

        if label:
            lbl = QLabel(label)
            lbl.setObjectName("fieldLabel")
            lbl.setWordWrap(True)
            layout.addWidget(lbl)

        row = QHBoxLayout()
        row.setSpacing(6)
        self.edit = QLineEdit(initial)
        self.edit.setFixedHeight(36)
        self.edit.setPlaceholderText(placeholder)
        self.edit.textChanged.connect(self.path_changed.emit)
        row.addWidget(self.edit, 1)

        if allow_file:
            btn_file = QPushButton("File")
            btn_file.setFixedHeight(36)
            btn_file.setToolTip("Chọn tệp đầu vào")
            btn_file.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_file.clicked.connect(self._pick_file)
            row.addWidget(btn_file)

        if allow_folder:
            btn_dir = QPushButton("Thư mục")
            btn_dir.setFixedHeight(36)
            btn_dir.setToolTip("Chọn thư mục")
            btn_dir.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_dir.clicked.connect(self._pick_folder)
            row.addWidget(btn_dir)

        layout.addLayout(row)

    def path(self) -> str:
        return self.edit.text().strip()

    def set_path(self, value: str) -> None:
        self.edit.setText(value or "")

    def _start_dir(self) -> str:
        cur = self.path()
        if cur:
            p = Path(cur)
            if p.is_dir():
                return str(p)
            if p.parent.is_dir():
                return str(p.parent)
        return str(Path.home())

    def _pick_file(self) -> None:
        chosen, _ = QFileDialog.getOpenFileName(self, "Chọn tệp đầu vào", self._start_dir(), self.file_filter)
        if chosen:
            self.edit.setText(chosen)

    def _pick_folder(self) -> None:
        chosen = QFileDialog.getExistingDirectory(self, "Chọn thư mục", self._start_dir())
        if chosen:
            self.edit.setText(chosen)


class _LogPopupDialog(QDialog):
    """Cửa sổ nhật ký chi tiết (chỉ mở khi người dùng muốn xem, không chiếm diện tích màn hình chính)."""

    def __init__(self, view: QPlainTextEdit, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Nhật ký chi tiết ACLI")
        self.resize(900, 520)
        view.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(14, 14, 14, 14)
        layout.addWidget(view, 1)
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.hide)
        row = QHBoxLayout()
        row.addStretch(1)
        row.addWidget(btn_close)
        layout.addLayout(row)


class LogPanel(QFrame):
    """Khu vực Phiên làm việc & Chat AI chung nổi bật ở đáy ứng dụng (thu gọn / mở rộng linh hoạt)."""

    stop_clicked = Signal()
    open_folder_clicked = Signal()
    open_result_clicked = Signal()
    undo_file_clicked = Signal()
    chat_submitted = Signal(str, list)  # message, attached_paths
    new_session_clicked = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setObjectName("logPanel")

        self._lines: list[str] = []
        self._attached_paths: list[str] = []
        self._base_task = ""
        self._stage_text = ""
        self._started_at: float | None = None
        self._expanded = True
        self._busy = False
        self._clock = QTimer(self)
        self._clock.setInterval(1000)
        self._clock.timeout.connect(self._tick_clock)

        # Khung log đầy đủ nằm trong popup
        self.view = QPlainTextEdit()
        self.view.setObjectName("logView")
        self.view.setReadOnly(True)
        self.view.setLineWrapMode(QPlainTextEdit.LineWrapMode.WidgetWidth)
        self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.view.setMaximumBlockCount(800)
        self._popup: _LogPopupDialog | None = None

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)

        # 0. THANH TIẾN TRÌNH NỔI BẬT PHÍA TRÊN (được MainWindow gắn ngay dưới thanh 7 Tab)
        self.top_banner = QFrame()
        self.top_banner.setObjectName("topProgressBanner")
        self.top_banner.setProperty("state", "run")
        self.top_banner.setVisible(False)
        trow = QHBoxLayout(self.top_banner)
        trow.setContentsMargins(18, 7, 18, 7)
        trow.setSpacing(10)

        self.top_status_lbl = QLabel("⏳ Đang xử lý...")
        self.top_status_lbl.setObjectName("topProgTitle")
        self.top_status_lbl.setWordWrap(True)

        self.top_progress = QProgressBar()
        self.top_progress.setObjectName("topProgBar")
        self.top_progress.setRange(0, 100)
        self.top_progress.setValue(0)
        self.top_progress.setFixedWidth(210)

        self.top_btn_log = QPushButton("Nhật ký")
        self.top_btn_log.setObjectName("topProgBtn")
        self.top_btn_log.setCursor(Qt.CursorShape.PointingHandCursor)
        self.top_btn_log.clicked.connect(self._show_popup)

        self.top_btn_open_res = QPushButton("📂 Mở kết quả")
        self.top_btn_open_res.setObjectName("topProgBtn")
        self.top_btn_open_res.setCursor(Qt.CursorShape.PointingHandCursor)
        self.top_btn_open_res.setVisible(False)
        self.top_btn_open_res.clicked.connect(self.open_result_clicked.emit)

        self.top_btn_open_dir = QPushButton("Thư mục")
        self.top_btn_open_dir.setObjectName("topProgBtn")
        self.top_btn_open_dir.setCursor(Qt.CursorShape.PointingHandCursor)
        self.top_btn_open_dir.clicked.connect(self.open_folder_clicked.emit)

        self.top_btn_stop = QPushButton("⏹ Dừng")
        self.top_btn_stop.setObjectName("stopButton")
        self.top_btn_stop.setCursor(Qt.CursorShape.PointingHandCursor)
        self.top_btn_stop.clicked.connect(self.stop_clicked.emit)

        self.top_btn_hide = QPushButton("✕")
        self.top_btn_hide.setObjectName("topProgBtn")
        self.top_btn_hide.setToolTip("Ẩn thanh thông báo này")
        self.top_btn_hide.setFixedWidth(30)
        self.top_btn_hide.setVisible(False)
        self.top_btn_hide.setCursor(Qt.CursorShape.PointingHandCursor)
        self.top_btn_hide.clicked.connect(lambda: self.top_banner.setVisible(False))

        trow.addWidget(self.top_status_lbl, 1)
        trow.addWidget(self.top_progress)
        trow.addWidget(self.top_btn_log)
        trow.addWidget(self.top_btn_open_res)
        trow.addWidget(self.top_btn_open_dir)
        trow.addWidget(self.top_btn_stop)
        trow.addWidget(self.top_btn_hide)

        # 1. THANH PHIÊN LÀM VIỆC & CHAT (gọn gàng, KHÔNG trùng lặp thanh tiến trình phía trên!)
        self.session_bar = QFrame()
        self.session_bar.setObjectName("sessionHeader")
        srow = QHBoxLayout(self.session_bar)
        srow.setContentsMargins(14, 6, 14, 6)
        srow.setSpacing(8)

        self.session_badge = QLabel("● PHIÊN LÀM VIỆC: Sẵn sàng")
        self.session_badge.setObjectName("sessionBadgeIdle")
        self.session_badge.setToolTip("Hiển thị phiên làm việc & tệp đang trao đổi với AI")

        self.status_lbl = QLabel("Khung Chat AI chung — trao đổi trực tiếp hoặc yêu cầu sửa văn bản vừa tạo")
        self.status_lbl.setObjectName("logStatus")
        self.status_lbl.setToolTip("Di chuột vào đây để xem nhanh nhật ký chạy ACLI.")

        # Giữ thuộc tính ẩn tương thích ngược nếu code khác tham chiếu
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setVisible(False)
        self.btn_log = self.top_btn_log
        self.btn_stop = self.top_btn_stop
        self.btn_open_folder = self.top_btn_open_dir

        self.btn_open_result = QPushButton("📂 Mở kết quả")
        self.btn_open_result.setObjectName("sessionMiniBtn")
        self.btn_open_result.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_open_result.setEnabled(False)
        self.btn_open_result.clicked.connect(self.open_result_clicked.emit)

        self.btn_undo_file = QPushButton("↩ Hoàn tác file")
        self.btn_undo_file.setObjectName("sessionMiniBtn")
        self.btn_undo_file.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_undo_file.setToolTip("Khôi phục phiên bản tệp trước khi Chat AI chỉnh sửa đè lên")
        self.btn_undo_file.setVisible(False)
        self.btn_undo_file.clicked.connect(self.undo_file_clicked.emit)

        self.btn_new_session = QPushButton("Phiên mới")
        self.btn_new_session.setObjectName("sessionMiniBtn")
        self.btn_new_session.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_new_session.setToolTip("Bắt đầu phiên trao đổi mới với AI (xóa lịch sử khung chat)")
        self.btn_new_session.clicked.connect(self.new_session_clicked.emit)

        self.btn_toggle_chat = QPushButton("Thu gọn Chat ▾")
        self.btn_toggle_chat.setObjectName("chatToggleBtn")
        self.btn_toggle_chat.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle_chat.clicked.connect(self._toggle_chat_body)

        srow.addWidget(self.session_badge)
        srow.addWidget(self.status_lbl, 1)
        srow.addWidget(self.btn_undo_file)
        srow.addWidget(self.btn_open_result)
        srow.addWidget(self.btn_new_session)
        srow.addWidget(self.btn_toggle_chat)
        outer.addWidget(self.session_bar)

        # 2. KHU VỰC CHAT CHUNG NỔI BẬT (LỊCH SỬ + Ô NHẬP GỬI AI)
        self.chat_body = QFrame()
        self.chat_body.setObjectName("chatBody")
        cbl = QVBoxLayout(self.chat_body)
        cbl.setContentsMargins(14, 8, 14, 10)
        cbl.setSpacing(7)

        self.chat_view = QTextEdit()
        self.chat_view.setObjectName("chatHistory")
        self.chat_view.setReadOnly(True)
        self.chat_view.setFixedHeight(96)
        cbl.addWidget(self.chat_view)

        # Dải hiển thị các file / thư mục đang đính kèm vào tin nhắn chat
        self.attach_bar = QFrame()
        self.attach_bar.setObjectName("chatAttachBar")
        self.attach_bar.setVisible(False)
        self.attach_layout = QHBoxLayout(self.attach_bar)
        self.attach_layout.setContentsMargins(6, 4, 6, 4)
        self.attach_layout.setSpacing(6)
        cbl.addWidget(self.attach_bar)

        input_row = QHBoxLayout()
        input_row.setSpacing(6)

        self.btn_attach_file = QPushButton("📎 File")
        self.btn_attach_file.setObjectName("chatAttachBtn")
        self.btn_attach_file.setMinimumHeight(36)
        self.btn_attach_file.setToolTip("Đính kèm 1 hoặc nhiều tệp (Word, PDF, Ảnh, Excel, LaTeX...) để trao đổi với AI")
        self.btn_attach_file.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_attach_file.clicked.connect(self._pick_chat_files)

        self.btn_attach_dir = QPushButton("📁 Thư mục")
        self.btn_attach_dir.setObjectName("chatAttachBtn")
        self.btn_attach_dir.setMinimumHeight(36)
        self.btn_attach_dir.setToolTip("Đính kèm cả thư mục tài liệu để trao đổi với AI")
        self.btn_attach_dir.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_attach_dir.clicked.connect(self._pick_chat_folder)

        self.chat_input = _ChatLineEdit()
        self.chat_input.setObjectName("chatInput")
        self.chat_input.setPlaceholderText(
            "💬 Trao đổi trực tiếp với AI (Enter để gửi • Shift+Enter xuống dòng • Ctrl+V dán ảnh / file...)"
        )
        self.chat_input.files_pasted.connect(self._on_chat_files_pasted)
        self.chat_input.submit_requested.connect(self._emit_chat)

        self.btn_send = QPushButton("Gửi AI ↵")
        self.btn_send.setObjectName("chatSendBtn")
        self.btn_send.setMinimumHeight(36)
        self.btn_send.setMinimumWidth(98)
        self.btn_send.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_send.clicked.connect(self._emit_chat)

        input_row.addWidget(self.btn_attach_file, 0, Qt.AlignmentFlag.AlignBottom)
        input_row.addWidget(self.btn_attach_dir, 0, Qt.AlignmentFlag.AlignBottom)
        input_row.addWidget(self.chat_input, 1)
        input_row.addWidget(self.btn_send, 0, Qt.AlignmentFlag.AlignBottom)
        cbl.addLayout(input_row)
        outer.addWidget(self.chat_body)

        self.append_chat(
            "Trợ lý Hoàng Thiên",
            "Khung <b>Chat AI chung</b> đã sẵn sàng. Sau khi tạo xong KHBD, Báo cáo, Biên bản, Đề thi hay PPTX — "
            "Thầy cứ gõ thẳng yêu cầu sửa đổi hoặc bổ sung tại đây để AI cập nhật trực tiếp vào tệp vừa tạo.",
            role="system",
        )

    def _toggle_chat_body(self) -> None:
        self.set_chat_expanded(not self._expanded)

    def set_chat_expanded(self, expanded: bool) -> None:
        self._expanded = bool(expanded)
        self.chat_body.setVisible(self._expanded)
        self.btn_toggle_chat.setText("Thu gọn Chat ▾" if self._expanded else "💬 Mở Chat AI ▴")

    def _pick_chat_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Chọn tệp đính kèm trao đổi với AI",
            str(Path.home()),
            "Tài liệu (*.docx *.pdf *.xlsx *.tex *.txt *.md *.png *.jpg *.jpeg *.webp);;Tất cả (*.*)",
        )
        for f in files:
            if f and f not in self._attached_paths:
                self._attached_paths.append(f)
        self._refresh_attach_bar()

    def _pick_chat_folder(self) -> None:
        d = QFileDialog.getExistingDirectory(self, "Chọn thư mục đính kèm trao đổi với AI", str(Path.home()))
        if d and d not in self._attached_paths:
            self._attached_paths.append(d)
        self._refresh_attach_bar()

    def _on_chat_files_pasted(self, paths: list) -> None:
        for p in paths:
            if p and p not in self._attached_paths:
                self._attached_paths.append(p)
        self._refresh_attach_bar()

    def _remove_attachment(self, path_str: str) -> None:
        if path_str in self._attached_paths:
            self._attached_paths.remove(path_str)
        self._refresh_attach_bar()

    def _clear_attachments(self) -> None:
        self._attached_paths.clear()
        self._refresh_attach_bar()

    def _refresh_attach_bar(self) -> None:
        while self.attach_layout.count():
            item = self.attach_layout.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()
        if not self._attached_paths:
            self.attach_bar.setVisible(False)
            return
        for p_str in self._attached_paths:
            p = Path(p_str)
            icon = "📁" if p.is_dir() else "📎"
            chip = QPushButton(f"{icon} {p.name} ✕")
            chip.setObjectName("chatAttachChip")
            chip.setToolTip(f"{p_str}\n(Bấm để gỡ đính kèm)")
            chip.setCursor(Qt.CursorShape.PointingHandCursor)
            chip.clicked.connect(lambda _c=False, target=p_str: self._remove_attachment(target))
            self.attach_layout.addWidget(chip)
        self.attach_layout.addStretch(1)
        if len(self._attached_paths) > 1:
            btn_clr = QPushButton("Gỡ hết")
            btn_clr.setObjectName("chatAttachChip")
            btn_clr.setCursor(Qt.CursorShape.PointingHandCursor)
            btn_clr.clicked.connect(self._clear_attachments)
            self.attach_layout.addWidget(btn_clr)
        self.attach_bar.setVisible(True)

    def _emit_chat(self) -> None:
        if self._busy:
            return
        msg = self.chat_input.text().strip()
        attached = list(self._attached_paths)
        if not msg and not attached:
            return
        if not msg and attached:
            msg = "Hãy đọc và phân tích nội dung các tệp/thư mục đính kèm này."
        self.chat_input.clear()
        self._clear_attachments()
        self.chat_submitted.emit(msg, attached)

    def set_undo_available(self, count: int) -> None:
        self.btn_undo_file.setVisible(count > 0)
        self.btn_undo_file.setText(f"↩ Hoàn tác file ({count})" if count > 1 else "↩ Hoàn tác file")

    def set_session_info(self, label: str, state: str = "idle") -> None:
        """Cập nhật nhãn Phiên làm việc nổi bật: idle | run | active | error."""
        self.session_badge.setText(f"● PHIÊN LÀM VIỆC: {label}")
        obj_map = {
            "idle": "sessionBadgeIdle",
            "run": "sessionBadgeRun",
            "active": "sessionBadgeActive",
            "error": "sessionBadgeErr",
        }
        self.session_badge.setObjectName(obj_map.get(state, "sessionBadgeIdle"))
        self.session_badge.style().unpolish(self.session_badge)
        self.session_badge.style().polish(self.session_badge)

    def append_chat(self, sender: str, body: str, role: str = "ai") -> None:
        """Thêm bong bóng tin nhắn nổi bật vào khung chat chung."""
        ts = datetime.now().strftime("%H:%M:%S")
        if role == "user":
            bg, border, title_col = "#eff6ff", "#bfdbfe", "#1d4ed8"
            body_html = html.escape(body).replace("\n", "<br>")
        elif role == "system":
            bg, border, title_col = "#f8fafc", "#cbd5e1", "#334155"
            body_html = body
        elif role == "error":
            bg, border, title_col = "#fef2f2", "#fecaca", "#b91c1c"
            body_html = html.escape(body).replace("\n", "<br>")
        else:
            bg, border, title_col = "#ecfdf5", "#a7f3d0", "#047857"
            body_html = html.escape(body).replace("\n", "<br>")

        card = (
            f'<div style="background:{bg}; border:1px solid {border}; border-radius:7px; '
            f'padding:6px 10px; margin:0 0 5px 0; font-size:14px; color:#0f172a;">'
            f'<span style="color:#64748b; font-size:11.5px;">[{ts}]</span> '
            f'<b style="color:{title_col};">{html.escape(sender)}:</b> {body_html}'
            f"</div>"
        )
        self.chat_view.append(card)
        self.chat_view.moveCursor(QTextCursor.MoveOperation.End)

    def clear_chat(self) -> None:
        self._clear_attachments()
        self.chat_view.clear()
        self.set_session_info("Phiên mới — Sẵn sàng", "idle")
        self.append_chat(
            "Hệ thống",
            "Đã bắt đầu <b>Phiên làm việc mới</b>. Thầy có thể chọn chức năng ở trên hoặc đặt câu hỏi trực tiếp cho AI.",
            role="system",
        )

    def _show_popup(self) -> None:
        if self._popup is None:
            self._popup = _LogPopupDialog(self.view, self.window())
        self._popup.show()
        self._popup.raise_()

    def _format_elapsed(self) -> str:
        if self._started_at is None:
            return "00:00"
        sec = max(0, int(time.monotonic() - self._started_at))
        return f"{sec // 60:02d}:{sec % 60:02d}"

    def _set_top_banner_state(self, state: str) -> None:
        self.top_banner.setProperty("state", state)
        self.top_banner.style().unpolish(self.top_banner)
        self.top_banner.style().polish(self.top_banner)

    def _refresh_status_label(self) -> None:
        parts = [p for p in (self._base_task, self._stage_text) if p]
        txt = " • ".join(parts) + f"  [{self._format_elapsed()}]"
        self.top_status_lbl.setText("⏳ " + txt)

    def _tick_clock(self) -> None:
        self._refresh_status_label()

    def set_stage(self, stage_text: str) -> None:
        self._stage_text = (stage_text or "").strip()
        if self._started_at is not None:
            self._refresh_status_label()

    def reset_for_run(self, status_text: str) -> None:
        self._busy = True
        self._lines.clear()
        self.view.clear()
        self.progress.setValue(3)
        self.top_progress.setValue(3)
        self._base_task = status_text
        self._stage_text = "Khởi động"
        self._started_at = time.monotonic()
        self._clock.start()
        self._refresh_status_label()
        self.status_lbl.setToolTip("Đang khởi chạy ACLI...")
        self.set_session_info(status_text.replace("Đang chạy: ", ""), "run")
        self._set_top_banner_state("run")
        self.top_btn_stop.setVisible(True)
        self.top_btn_open_res.setVisible(False)
        self.top_btn_hide.setVisible(False)
        self.top_banner.setVisible(True)
        self.btn_stop.setEnabled(True)
        self.btn_send.setEnabled(False)
        self.btn_attach_file.setEnabled(False)
        self.btn_attach_dir.setEnabled(False)
        self.chat_input.setEnabled(False)
        self.btn_open_result.setEnabled(False)
        self.btn_open_folder.setEnabled(True)

    def append_log(self, text: str) -> None:
        if not text:
            return
        for line in str(text).splitlines():
            clean = line.rstrip()
            if clean:
                self._lines.append(clean)
                self.view.appendPlainText(clean)
        tip = "\n".join(self._lines[-14:])
        self.status_lbl.setToolTip(tip)
        self.top_status_lbl.setToolTip(tip)
        self.btn_log.setToolTip(tip)
        sb = self.view.verticalScrollBar()
        if sb is not None:
            sb.setValue(sb.maximum())

    def set_progress(self, value: int) -> None:
        v = max(0, min(100, int(value)))
        self.progress.setValue(v)
        self.top_progress.setValue(v)

    def finish(self, ok: bool, message: str, has_result: bool) -> None:
        self._busy = False
        self._clock.stop()
        elapsed = self._format_elapsed() if self._started_at is not None else ""
        self._started_at = None
        self.btn_stop.setEnabled(False)
        self.btn_send.setEnabled(True)
        self.btn_attach_file.setEnabled(True)
        self.btn_attach_dir.setEnabled(True)
        self.chat_input.setEnabled(True)
        self.btn_open_result.setEnabled(has_result)
        self.btn_open_folder.setEnabled(True)
        full_msg = f"{message}  [{elapsed}]" if elapsed else message
        self.status_lbl.setText("Khung Chat AI chung — gõ yêu cầu sửa đổi hoặc bổ sung tiếp vào phiên này")
        self.top_status_lbl.setText(full_msg)
        self._set_top_banner_state("done" if ok else "error")
        self.top_btn_stop.setVisible(False)
        self.top_btn_open_res.setVisible(has_result)
        self.top_btn_hide.setVisible(True)
        if self.top_banner.isVisible() or elapsed:
            self.top_banner.setVisible(True)
        if ok:
            self.progress.setValue(100)
            self.top_progress.setValue(100)
