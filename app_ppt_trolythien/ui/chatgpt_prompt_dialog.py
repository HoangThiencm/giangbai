# -*- coding: utf-8 -*-
"""Hộp thoại cung cấp Prompt chuẩn để người dùng dùng trên ChatGPT trước khi đưa vào app tạo PPTX."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

from PySide6.QtWidgets import (
    QApplication,
    QComboBox,
    QDialog,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
)

from core.agy_cli import repo_root
from core.prompt_contract import build_chatgpt_prep_prompt


class PasteChatGptResultDialog(QDialog):
    """Hộp thoại dán trực tiếp nội dung kết quả từ ChatGPT và đưa vào nguồn tạo PPTX."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Dán kết quả từ ChatGPT vào nguồn tạo PPTX")
        self.setMinimumSize(680, 500)
        self.saved_path = ""

        root = QVBoxLayout(self)
        root.setSpacing(10)
        root.setContentsMargins(18, 16, 18, 16)

        guide = QLabel(
            "Dán toàn bộ câu trả lời mà ChatGPT vừa tạo vào khung bên dưới, rồi bấm <b>Đưa vào nguồn tạo PPTX</b>. "
            "Ứng dụng sẽ tự lưu thành tệp <code>.md</code> và nạp sẵn để tạo PowerPoint chuẩn 30pt."
        )
        guide.setWordWrap(True)
        guide.setStyleSheet("color: #1e293b; background: #f0fdf4; border: 1px solid #bbf7d0; border-radius: 8px; padding: 10px;")
        root.addWidget(guide)

        self.txt_content = QPlainTextEdit()
        self.txt_content.setPlaceholderText("Dán nội dung từ ChatGPT vào đây (Ctrl+V hoặc bấm nút Dán từ Clipboard)...")
        root.addWidget(self.txt_content, 1)

        btn_row = QHBoxLayout()
        btn_paste = QPushButton("📋 Dán từ Clipboard")
        btn_paste.clicked.connect(self._paste_clipboard)
        btn_ok = QPushButton("✅ Đưa vào nguồn tạo PPTX")
        btn_ok.setObjectName("successButton")
        btn_ok.clicked.connect(self._save_and_accept)
        btn_cancel = QPushButton("Hủy")
        btn_cancel.clicked.connect(self.reject)
        btn_row.addWidget(btn_paste)
        btn_row.addStretch(1)
        btn_row.addWidget(btn_ok)
        btn_row.addWidget(btn_cancel)
        root.addLayout(btn_row)

    def _paste_clipboard(self) -> None:
        text = QApplication.clipboard().text()
        if text:
            self.txt_content.setPlainText(text)

    def _save_and_accept(self) -> None:
        content = self.txt_content.toPlainText().strip()
        if not content:
            QMessageBox.warning(self, "Trống nội dung", "Vui lòng dán nội dung từ ChatGPT trước khi xác nhận.")
            return
        stamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        temp_dir = repo_root() / "TROLYTHIEN" / "TEMP" / datetime.now().strftime("%d.%m")
        temp_dir.mkdir(parents=True, exist_ok=True)
        out_file = temp_dir / f"ChatGPT_Noi_Dung_{stamp}.md"
        out_file.write_text(content, encoding="utf-8")
        self.saved_path = str(out_file)
        self.accept()


class ChatGptPromptDialog(QDialog):
    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Prompt chuẩn cho ChatGPT — Soạn nội dung trước khi tạo PPTX")
        self.setMinimumSize(700, 540)

        root = QVBoxLayout(self)
        root.setSpacing(10)
        root.setContentsMargins(18, 16, 18, 16)

        guide = QLabel(
            "<b>Hướng dẫn 3 bước:</b> (1) Copy Prompt bên dưới dán vào ChatGPT (kèm đề thi/SGK của Thầy/Cô) → "
            "(2) Nhận kết quả từ ChatGPT và lưu thành file <b>.docx / .txt / .md</b> → "
            "(3) Chọn file đó vào app <b>Tạo bài giảng bằng AI</b> để xuất PPTX chuẩn 30pt, Equation gốc & hiệu ứng từng bước."
        )
        guide.setWordWrap(True)
        guide.setStyleSheet("color: #1e293b; background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 8px; padding: 10px;")
        root.addWidget(guide)

        top_row = QHBoxLayout()
        top_row.addWidget(QLabel("Loại tài liệu muốn nhờ ChatGPT soạn:"))
        self.combo_kind = QComboBox()
        self.combo_kind.addItem("Giải Đề thi / Đề cương ôn tập", "giai_de")
        self.combo_kind.addItem("Soạn Bài giảng SGK 5 giai đoạn", "bai_giang")
        self.combo_kind.currentIndexChanged.connect(self._refresh_prompt)
        top_row.addWidget(self.combo_kind, 1)
        root.addLayout(top_row)

        self.txt_prompt = QPlainTextEdit()
        self.txt_prompt.setReadOnly(True)
        root.addWidget(self.txt_prompt, 1)

        self.lbl_copied = QLabel("")
        self.lbl_copied.setStyleSheet("font-weight: 700; color: #15803d; background: transparent;")
        root.addWidget(self.lbl_copied)

        btn_row = QHBoxLayout()
        btn_copy = QPushButton("📋 Copy toàn bộ Prompt")
        btn_copy.setObjectName("primaryButton")
        btn_copy.clicked.connect(self._copy)
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.accept)
        btn_row.addWidget(btn_copy, 1)
        btn_row.addWidget(btn_close)
        root.addLayout(btn_row)

        self._refresh_prompt()

    def _refresh_prompt(self) -> None:
        kind = str(self.combo_kind.currentData() or "giai_de")
        self.txt_prompt.setPlainText(build_chatgpt_prep_prompt(kind))
        self.lbl_copied.setText("")

    def _copy(self) -> None:
        QApplication.clipboard().setText(self.txt_prompt.toPlainText())
        self.lbl_copied.setText("✅ Đã copy Prompt! Thầy/Cô mở ChatGPT, dán vào và gửi kèm đề/tài liệu nhé.")
