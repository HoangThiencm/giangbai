"""Mục 6: Chuyển ghi âm thành văn bản (.docx + .txt) với giao diện thẻ căn giữa tinh gọn."""

from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QColor
from PySide6.QtWidgets import (
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from core.config import load_settings, module_output_dir, save_settings
from core.prompt_factory import build_amthanh_prompt
from ui.common_widgets import PathPicker

AUDIO_EXTS = {".m4a", ".mp3", ".wav", ".aac", ".mp4", ".ogg"}


class GhiAmTab(QWidget):
    """Tab 6: Chuyển file ghi âm (.m4a, .mp3, .wav, .aac, .mp4, .ogg) hoặc thư mục thành văn bản."""

    request_run = Signal(str, str, str)

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        cfg = load_settings()

        outer = QHBoxLayout(self)
        outer.setContentsMargins(24, 24, 24, 18)
        outer.addStretch(1)

        container = QWidget()
        container.setMaximumWidth(860)
        container.setMinimumWidth(680)
        root = QVBoxLayout(container)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(14)

        lbl_title = QLabel("Chuyển ghi âm thành văn bản")
        lbl_title.setObjectName("pageTitle")
        lbl_sub = QLabel(
            "Bóc tách lời nói từ file ghi âm (.m4a, .mp3, .wav, .aac, .mp4, .ogg) ra Word (.docx) và văn bản (.txt) theo quy chuẩn Trợ lý Thiên."
        )
        lbl_sub.setObjectName("pageHint")
        lbl_sub.setWordWrap(True)
        root.addWidget(lbl_title)
        root.addWidget(lbl_sub)

        card = QFrame()
        card.setObjectName("card")
        shadow = QGraphicsDropShadowEffect(card)
        shadow.setBlurRadius(22)
        shadow.setOffset(0, 4)
        shadow.setColor(QColor(15, 23, 42, 18))
        card.setGraphicsEffect(shadow)

        cl = QVBoxLayout(card)
        cl.setContentsMargins(24, 22, 24, 22)
        cl.setSpacing(16)

        self.input_picker = PathPicker(
            label="Bước 1 — Chọn File ghi âm hoặc Thư mục chứa file ghi âm",
            initial="",
            allow_file=True,
            allow_folder=True,
            file_filter="Âm thanh (*.m4a *.mp3 *.wav *.aac *.mp4 *.ogg);;Tất cả (*.*)",
            placeholder="Chọn tệp .m4a / .mp3 / .wav / .mp4 hoặc thư mục...",
        )
        cl.addWidget(self.input_picker)

        self.output_picker = PathPicker(
            label="Bước 2 — Chọn Thư mục xuất kết quả (.docx & .txt)",
            initial=str(module_output_dir("06_Chuyen_Ghi_Am", cfg.get("last_output_dir", ""))),
            allow_file=False,
            allow_folder=True,
            placeholder="Chọn thư mục lưu file xuất ra...",
        )
        cl.addWidget(self.output_picker)

        lbl_ctx = QLabel("Bước 3 — Bối cảnh cuộc họp / Tên người nói / Thuật ngữ cần giữ (không bắt buộc)")
        lbl_ctx.setObjectName("fieldLabel")
        cl.addWidget(lbl_ctx)

        self.context_edit = QPlainTextEdit()
        self.context_edit.setPlaceholderText(
            "VD: Cuộc họp tổ Toán - Tin Trường THCS Trần Phú. Người nói: Thầy Hoàng Tấn Thiên (Tổ trưởng), Cô Lê Thị Bình (Thư ký)..."
        )
        self.context_edit.setFixedHeight(115)
        cl.addWidget(self.context_edit)

        action_row = QHBoxLayout()
        hint = QLabel("Xuất đồng thời file Word (.docx) và văn bản (.txt).")
        hint.setObjectName("mutedLabel")
        self.btn_run = QPushButton("Chuyển ghi âm thành văn bản")
        self.btn_run.setObjectName("primaryButton")
        self.btn_run.setMinimumHeight(40)
        self.btn_run.setMinimumWidth(240)
        self.btn_run.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_run.clicked.connect(self._on_run)

        action_row.addWidget(hint)
        action_row.addStretch(1)
        action_row.addWidget(self.btn_run)
        cl.addLayout(action_row)

        root.addWidget(card)
        root.addStretch(1)

        outer.addWidget(container, 1)
        outer.addStretch(1)

    def _on_run(self) -> None:
        inp = self.input_picker.path()
        if not inp:
            QMessageBox.warning(self, "Thiếu file ghi âm", "Vui lòng chọn một file ghi âm hoặc thư mục chứa file ghi âm.")
            return
        p = Path(inp)
        if p.is_file() and p.suffix.lower() not in AUDIO_EXTS:
            QMessageBox.warning(
                self,
                "Định dạng chưa hỗ trợ",
                "Vui lòng chọn tệp ghi âm (.m4a, .mp3, .wav, .aac, .mp4, .ogg).",
            )
            return

        out_dir = module_output_dir("06_Chuyen_Ghi_Am", self.output_picker.path())
        save_settings({"last_output_dir": str(out_dir.parent if out_dir.name == "06_Chuyen_Ghi_Am" else out_dir)})
        prompt = build_amthanh_prompt(inp, out_dir, self.context_edit.toPlainText())
        self.request_run.emit(prompt, str(out_dir), "Chuyển ghi âm thành văn bản")
