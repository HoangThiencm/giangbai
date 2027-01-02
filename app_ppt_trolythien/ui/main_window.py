# -*- coding: utf-8 -*-
"""Cửa sổ chính Ứng dụng Tạo PowerPoint Trợ lý Hoàng Thiên (PySide6 + Antigravity CLI)."""

from __future__ import annotations

import html
import os
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import QThread, QUrl, Qt, Signal
from PySide6.QtGui import QDesktopServices, QTextCursor
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QFileDialog,
    QFrame,
    QGraphicsOpacityEffect,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QSplitter,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.agy_cli import (
    check_agy_installed,
    check_agy_login,
    get_agy_version,
    repo_root,
)
from core.license import is_licensed
from core.prompt_contract import PPT_THEMES, build_ppt_prompt
from core.worker import AgyRunWorker
from ui.about_coffee_dialog import AboutDialog, CoffeeDialog
from ui.chatgpt_prompt_dialog import ChatGptPromptDialog, PasteChatGptResultDialog
from ui.license_dialog import LicenseDialog
from ui.setup_dialog import SetupDialog


EFFORT_CHOICES = [
    ("low", "Slow / Low (Nhanh, tiết kiệm)"),
    ("medium", "Medium (Cân bằng — Khuyên dùng)"),
    ("high", "High (Sâu, chất lượng cao)"),
    ("xhigh", "XHigh (Rất sâu)"),
    ("max", "Max (Tối đa)"),
]


class StartupCheckThread(QThread):
    done = Signal(bool, bool, str, object)  # installed, logged_in, detail, models

    def run(self) -> None:
        installed, info = check_agy_installed()
        if not installed:
            self.done.emit(False, False, info, [])
            return
        logged_in, detail, models = check_agy_login()
        self.done.emit(True, logged_in, detail, models)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Tạo bài giảng bằng AI")
        self.resize(1360, 860)
        self.setMinimumSize(1060, 700)

        self._models: list[tuple[str, str]] = []
        self._agy_installed = False
        self._agy_logged_in = False
        self._licensed = False
        self._license_email = ""
        self._conversation_id = ""
        self._last_pptx_path = ""
        self._worker: AgyRunWorker | None = None
        self._startup_thread: StartupCheckThread | None = None
        self._stream_buffer = ""

        self._build_ui()
        self._refresh_license_status()
        self._run_startup_check(auto_open_setup=True)

    # ------------------------------------------------------------------
    # UI BUILD
    # ------------------------------------------------------------------
    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(12, 10, 12, 12)
        root.setSpacing(10)

        # Header Status Bar (Navy Gradient)
        header = QFrame()
        header.setObjectName("statusHeader")
        hl = QHBoxLayout(header)
        hl.setContentsMargins(18, 12, 18, 12)
        hl.setSpacing(10)

        brand_box = QVBoxLayout()
        brand_box.setSpacing(2)
        brand = QLabel("⚡ Tạo bài giảng bằng AI")
        brand.setStyleSheet("font-size: 18px; font-weight: 800; color: #ffffff; background: transparent;")
        brand_sub = QLabel("Chuẩn PowerPoint 30pt • Equation OMML • Tác giả: Hoàng Tấn Thiên")
        brand_sub.setStyleSheet("font-size: 11px; color: #cbd5e1; background: transparent;")
        brand_box.addWidget(brand)
        brand_box.addWidget(brand_sub)
        hl.addLayout(brand_box)
        hl.addStretch(1)

        self.lbl_agy_status = QLabel("CLI: Đang kiểm tra...")
        self.lbl_agy_status.setObjectName("badgeWarn")
        hl.addWidget(self.lbl_agy_status)

        self.btn_setup = QPushButton("Cài / Kiểm tra CLI")
        self.btn_setup.setObjectName("headerBtn")
        self.btn_setup.clicked.connect(self._open_setup_dialog)
        hl.addWidget(self.btn_setup)

        self.lbl_license_status = QLabel("Chưa kích hoạt")
        self.lbl_license_status.setObjectName("badgeBad")
        hl.addWidget(self.lbl_license_status)

        self.btn_license = QPushButton("🔑 Kích hoạt")
        self.btn_license.setObjectName("goldButton")
        self.btn_license.clicked.connect(self._open_license_dialog)
        hl.addWidget(self.btn_license)

        self.btn_coffee = QPushButton("☕ Mời ly cà phê")
        self.btn_coffee.setObjectName("coffeeButton")
        self.btn_coffee.clicked.connect(self._open_coffee_dialog)
        hl.addWidget(self.btn_coffee)

        self.btn_about = QPushButton("ℹ️ About")
        self.btn_about.setObjectName("headerBtn")
        self.btn_about.clicked.connect(self._open_about_dialog)
        hl.addWidget(self.btn_about)

        self.btn_gpt_prompt = QPushButton("📋 Prompt ChatGPT")
        self.btn_gpt_prompt.setObjectName("headerBtn")
        self.btn_gpt_prompt.clicked.connect(self._open_chatgpt_prompt_dialog)
        hl.insertWidget(hl.indexOf(self.btn_about), self.btn_gpt_prompt)

        root.addWidget(header)

        # License Lock Banner (chỉ hiện khi chưa kích hoạt)
        self.lock_banner = QFrame()
        self.lock_banner.setObjectName("lockBanner")
        lbl_row = QHBoxLayout(self.lock_banner)
        lbl_row.setContentsMargins(14, 10, 14, 10)
        self.lbl_lock_msg = QLabel(
            "🔒 Ứng dụng chưa đăng ký. Liên hệ tác giả để kích hoạt."
        )
        self.lbl_lock_msg.setStyleSheet("font-weight: 700; color: #991b1b; background: transparent;")
        self.lbl_lock_msg.setWordWrap(True)
        btn_unlock_now = QPushButton("🔑 Kích hoạt ngay")
        btn_unlock_now.setObjectName("goldButton")
        btn_unlock_now.clicked.connect(self._open_license_dialog)
        lbl_row.addWidget(self.lbl_lock_msg, 1)
        lbl_row.addWidget(btn_unlock_now)
        root.addWidget(self.lock_banner)

        # Main Splitter (Left Config | Right Chat & Progress)
        self.main_splitter = QSplitter(Qt.Orientation.Horizontal)
        self._lock_opacity = QGraphicsOpacityEffect(self.main_splitter)
        self._lock_opacity.setOpacity(1.0)
        self.main_splitter.setGraphicsEffect(self._lock_opacity)
        splitter = self.main_splitter
        root.addWidget(splitter, 1)

        # ==================== LEFT PANEL (SCROLLABLE) ====================
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        left_widget = QWidget()
        left_widget.setObjectName("leftPane")
        left_layout = QVBoxLayout(left_widget)
        left_layout.setContentsMargins(0, 0, 8, 0)
        left_layout.setSpacing(8)

        # 1. Nguồn đầu vào
        grp_src = QGroupBox("1. Nguồn tài liệu đầu vào (PDF / Word / Ảnh / Nội dung ChatGPT)")
        sl = QVBoxLayout(grp_src)
        src_btn_row = QHBoxLayout()
        btn_add_files = QPushButton("📄 Chọn File")
        btn_add_files.clicked.connect(self._pick_files)
        btn_add_folder = QPushButton("📁 Thư mục")
        btn_add_folder.clicked.connect(self._pick_folder)
        btn_paste_gpt = QPushButton("📋 Dán từ ChatGPT")
        btn_paste_gpt.clicked.connect(self._paste_from_chatgpt)
        btn_clear_src = QPushButton("Xóa")
        btn_clear_src.clicked.connect(self._clear_sources)
        src_btn_row.addWidget(btn_add_files, 1)
        src_btn_row.addWidget(btn_add_folder, 1)
        src_btn_row.addWidget(btn_paste_gpt, 1)
        src_btn_row.addWidget(btn_clear_src)
        sl.addLayout(src_btn_row)

        self.list_sources = QListWidget()
        self.list_sources.setMaximumHeight(110)
        sl.addWidget(self.list_sources)
        left_layout.addWidget(grp_src)

        # 2. Nơi xuất kết quả
        grp_out = QGroupBox("2. Thư mục xuất kết quả (.pptx)")
        ol = QHBoxLayout(grp_out)
        today_folder = datetime.now().strftime("%d.%m")
        default_out = repo_root() / "TROLYTHIEN" / "1_SOAN_KHBD" / "Ket_qua" / today_folder
        self.edit_output = QLineEdit(str(default_out))
        btn_pick_out = QPushButton("Chọn nơi xuất...")
        btn_pick_out.clicked.connect(self._pick_output_dir)
        btn_open_out = QPushButton("Mở")
        btn_open_out.clicked.connect(self._open_output_dir)
        ol.addWidget(self.edit_output, 1)
        ol.addWidget(btn_pick_out)
        ol.addWidget(btn_open_out)
        left_layout.addWidget(grp_out)

        # 3. Module AI & Mức độ
        grp_ai = QGroupBox("3. Cấu hình Module AI và Mức độ suy luận")
        al = QVBoxLayout(grp_ai)

        row_mod = QHBoxLayout()
        row_mod.addWidget(QLabel("Module AI:"))
        self.combo_model = QComboBox()
        self.combo_model.setMinimumWidth(180)
        row_mod.addWidget(self.combo_model, 1)
        al.addLayout(row_mod)

        row_eff = QHBoxLayout()
        row_eff.addWidget(QLabel("Mức độ chạy:"))
        self.combo_effort = QComboBox()
        for val, label in EFFORT_CHOICES:
            self.combo_effort.addItem(label, val)
        self.combo_effort.setCurrentIndex(1)  # Medium mặc định
        row_eff.addWidget(self.combo_effort, 1)
        al.addLayout(row_eff)
        left_layout.addWidget(grp_ai)

        # 4. Chế độ & Hợp đồng PPTX
        grp_cfg = QGroupBox("4. Chế độ và Hợp đồng Tạo PPTX chuẩn Thầy Thiên")
        cl = QVBoxLayout(grp_cfg)

        row_mode = QHBoxLayout()
        row_mode.addWidget(QLabel("Chế độ:"))
        self.combo_mode = QComboBox()
        self.combo_mode.addItem("Bài giải Đề thi / Đề cương (Hợp đồng 30pt)", "giai_de")
        self.combo_mode.addItem("Bài giảng SGK 5 giai đoạn (28–30pt, ✎ Ghi bài)", "bai_giang")
        row_mode.addWidget(self.combo_mode, 1)
        cl.addLayout(row_mode)

        row_theme = QHBoxLayout()
        row_theme.addWidget(QLabel("Giao diện PPT:"))
        self.combo_theme = QComboBox()
        for tkey, tinfo in PPT_THEMES.items():
            self.combo_theme.addItem(tinfo["name"], tkey)
        self.combo_theme.addItem("🖼 Chọn ảnh nền tùy chỉnh (.png / .jpg)...", "custom")
        self.combo_theme.currentIndexChanged.connect(self._on_theme_changed)
        row_theme.addWidget(self.combo_theme, 1)
        cl.addLayout(row_theme)

        self.custom_bg_row = QWidget()
        cbg_l = QHBoxLayout(self.custom_bg_row)
        cbg_l.setContentsMargins(0, 0, 0, 0)
        self.edit_custom_bg = QLineEdit()
        self.edit_custom_bg.setPlaceholderText("Đường dẫn ảnh nền tùy chỉnh...")
        btn_pick_bg = QPushButton("Chọn ảnh...")
        btn_pick_bg.clicked.connect(self._pick_custom_bg)
        cbg_l.addWidget(self.edit_custom_bg, 1)
        cbg_l.addWidget(btn_pick_bg)
        self.custom_bg_row.setVisible(False)
        cl.addWidget(self.custom_bg_row)

        self.chk_30pt = QCheckBox("Cỡ chữ chuẩn 30 pt + chống đè/tràn khung (lưới 2×2 hệ PT)")
        self.chk_30pt.setChecked(True)
        self.chk_omml = QCheckBox("100% công thức dùng Equation gốc (OMML)")
        self.chk_omml.setChecked(True)
        self.chk_anim = QCheckBox("Hiệu ứng từng bước (TN: Đáp án ✓ → Lý giải; TL: Từng bước)")
        self.chk_anim.setChecked(True)
        self.chk_geom = QCheckBox("Tự động vẽ hình Hình học 300 DPI đi kèm (TN và TL)")
        self.chk_geom.setChecked(True)
        self.chk_vqa = QCheckBox("Kiểm định XML và xuất ảnh kiểm tra trực quan (Visual QA)")
        self.chk_vqa.setChecked(True)

        for chk in (self.chk_30pt, self.chk_omml, self.chk_anim, self.chk_geom, self.chk_vqa):
            cl.addWidget(chk)

        cl.addWidget(QLabel("Ghi chú yêu cầu thêm (tùy chọn):"))
        self.edit_notes = QPlainTextEdit()
        self.edit_notes.setMaximumHeight(68)
        self.edit_notes.setPlaceholderText("Ví dụ: Xuất riêng từng đề và 1 bản gộp; nhấn mạnh lưu ý bẫy trắc nghiệm...")
        cl.addWidget(self.edit_notes)
        left_layout.addWidget(grp_cfg, 1)

        # Action Buttons
        act_row = QHBoxLayout()
        self.btn_run = QPushButton("🚀 TẠO BÀI GIẢNG PPTX THEO HỢP ĐỒNG")
        self.btn_run.setObjectName("primaryButton")
        self.btn_run.setMinimumHeight(46)
        self.btn_run.clicked.connect(self._start_generate)

        self.btn_stop = QPushButton("⏹ Dừng")
        self.btn_stop.setMinimumHeight(46)
        self.btn_stop.setEnabled(False)
        self.btn_stop.clicked.connect(self._stop_worker)

        act_row.addWidget(self.btn_run, 1)
        act_row.addWidget(self.btn_stop)
        left_layout.addLayout(act_row)

        left_scroll.setWidget(left_widget)
        splitter.addWidget(left_scroll)

        # ==================== RIGHT PANEL (CHAT & LOG) ====================
        right_widget = QFrame()
        right_widget.setObjectName("rightCard")
        right_layout = QVBoxLayout(right_widget)
        right_layout.setContentsMargins(14, 14, 14, 14)
        right_layout.setSpacing(10)

        prog_row = QHBoxLayout()
        self.lbl_prog = QLabel("Sẵn sàng.")
        self.lbl_prog.setStyleSheet("font-weight: 600; color: #1e293b;")
        self.progress = QProgressBar()
        self.progress.setRange(0, 100)
        self.progress.setValue(0)
        prog_row.addWidget(self.lbl_prog, 1)
        prog_row.addWidget(self.progress, 1)
        right_layout.addLayout(prog_row)

        self.chat_view = QTextEdit()
        self.chat_view.setReadOnly(True)
        self.chat_view.setObjectName("chatView")
        right_layout.addWidget(self.chat_view, 1)

        # Result Banner
        self.result_bar = QFrame()
        self.result_bar.setObjectName("resultBar")
        self.result_bar.setVisible(False)
        rl = QHBoxLayout(self.result_bar)
        rl.setContentsMargins(10, 8, 10, 8)
        self.lbl_result_file = QLabel("")
        self.lbl_result_file.setStyleSheet("font-weight: 700; color: #14532d; background: transparent;")
        self.lbl_result_file.setWordWrap(True)
        btn_open_pptx = QPushButton("📂 Mở file PPTX")
        btn_open_pptx.setObjectName("successButton")
        btn_open_pptx.clicked.connect(self._open_result_pptx)
        btn_open_res_dir = QPushButton("Mở thư mục")
        btn_open_res_dir.clicked.connect(self._open_output_dir)
        rl.addWidget(self.lbl_result_file, 1)
        rl.addWidget(btn_open_pptx)
        rl.addWidget(btn_open_res_dir)
        right_layout.addWidget(self.result_bar)

        # Interactive Chat Input
        chat_lbl = QLabel("💬 Trao đổi / Điều chỉnh bài giảng với AI (gõ yêu cầu chỉnh sửa nếu bài giảng chưa ưng ý):")
        chat_lbl.setStyleSheet("font-weight: 600; color: #334155;")
        right_layout.addWidget(chat_lbl)

        chat_row = QHBoxLayout()
        self.edit_chat = QLineEdit()
        self.edit_chat.setPlaceholderText("Ví dụ: Slide 5 chữ hơi nhỏ hãy tăng lên 30pt, hoặc Câu 17 bổ sung hình vẽ...")
        self.edit_chat.returnPressed.connect(self._send_chat)
        self.btn_send_chat = QPushButton("Gửi AI")
        self.btn_send_chat.setObjectName("primaryButton")
        self.btn_send_chat.clicked.connect(self._send_chat)
        self.btn_new_session = QPushButton("Phiên mới")
        self.btn_new_session.clicked.connect(self._reset_session)
        chat_row.addWidget(self.edit_chat, 1)
        chat_row.addWidget(self.btn_send_chat)
        chat_row.addWidget(self.btn_new_session)
        right_layout.addLayout(chat_row)

        splitter.addWidget(right_widget)
        splitter.setSizes([520, 800])

        self._append_chat(
            "Hệ thống",
            "Chào Thầy/Cô! Chọn file hoặc thư mục nguồn bên trái, chọn Module AI & mức độ, sau đó bấm <b>Tạo bài giảng PPTX</b>. "
            "Sau khi chạy xong, Thầy/Cô có thể chat trực tiếp ở ô bên dưới để AI chỉnh sửa ngay trên bài giảng vừa tạo.",
            "#475569",
        )

    # ------------------------------------------------------------------
    # STARTUP, CLI & LICENSE
    # ------------------------------------------------------------------
    def _refresh_license_status(self) -> None:
        licensed, email = is_licensed()
        self._licensed = licensed
        self._license_email = email
        if licensed:
            self.lbl_license_status.setText(f"Đã kích hoạt ({email})")
            self.lbl_license_status.setObjectName("badgeOk")
            self.btn_license.setText("Bản quyền")
        else:
            self.lbl_license_status.setText("Chưa kích hoạt")
            self.lbl_license_status.setObjectName("badgeBad")
            self.btn_license.setText("Kích hoạt")
        self.lbl_license_status.style().unpolish(self.lbl_license_status)
        self.lbl_license_status.style().polish(self.lbl_license_status)
        self._apply_license_lock()

    def _apply_license_lock(self) -> None:
        """Khóa và làm mờ toàn bộ khu vực làm việc nếu chưa đăng ký bản quyền."""
        unlocked = self._licensed
        self.lock_banner.setVisible(not unlocked)
        self.main_splitter.setEnabled(unlocked)
        self._lock_opacity.setOpacity(1.0 if unlocked else 0.28)
        idle = self._worker is None or not self._worker.isRunning()
        self.btn_run.setEnabled(unlocked and idle)
        self.btn_send_chat.setEnabled(unlocked and idle)
        self.edit_chat.setEnabled(unlocked)

    def _run_startup_check(self, auto_open_setup: bool = False) -> None:
        self.lbl_agy_status.setText("Antigravity CLI: Đang kiểm tra...")
        self._startup_thread = StartupCheckThread(self)
        self._startup_thread.done.connect(lambda inst, log, det, mods: self._on_startup_done(inst, log, det, mods, auto_open_setup))
        self._startup_thread.start()

    def _on_startup_done(self, installed: bool, logged_in: bool, detail: str, models: list, auto_open: bool) -> None:
        self._agy_installed = installed
        self._agy_logged_in = logged_in
        self._models = models or []

        if installed and logged_in:
            ver = get_agy_version()
            self.lbl_agy_status.setText(f"CLI {ver}: Sẵn sàng ({len(self._models)})")
            self.lbl_agy_status.setObjectName("badgeOk")
            self.lbl_agy_status.style().unpolish(self.lbl_agy_status)
            self.lbl_agy_status.style().polish(self.lbl_agy_status)
            self._populate_models()
        else:
            msg = "Chưa cài CLI" if not installed else "Chưa đăng nhập Google"
            self.lbl_agy_status.setText(f"Antigravity CLI: {msg}")
            self.lbl_agy_status.setObjectName("badgeBad")
            self.lbl_agy_status.style().unpolish(self.lbl_agy_status)
            self.lbl_agy_status.style().polish(self.lbl_agy_status)
            if auto_open:
                self._open_setup_dialog()

    def _populate_models(self) -> None:
        self.combo_model.clear()
        self.combo_model.addItem("Mặc định hệ thống (Tự động)", "")
        # Nhóm module theo family + liệt kê đầy đủ model từ agy models
        for mid, label in self._models:
            self.combo_model.addItem(f"{label}  [{mid}]", mid)

    def _open_setup_dialog(self) -> None:
        dlg = SetupDialog(self, auto_install=True)
        dlg.setup_completed.connect(lambda inst, log, det, mods: self._on_startup_done(inst, log, det, mods, False))
        dlg.exec()

    def _open_license_dialog(self) -> None:
        dlg = LicenseDialog(self)
        if dlg.exec():
            self._refresh_license_status()

    def _open_about_dialog(self) -> None:
        dlg = AboutDialog(self)
        dlg.exec()

    def _open_coffee_dialog(self) -> None:
        dlg = CoffeeDialog(self)
        dlg.exec()

    def _open_chatgpt_prompt_dialog(self) -> None:
        dlg = ChatGptPromptDialog(self)
        dlg.exec()

    def _on_theme_changed(self) -> None:
        is_custom = str(self.combo_theme.currentData() or "") == "custom"
        self.custom_bg_row.setVisible(is_custom)

    def _pick_custom_bg(self) -> None:
        path, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn ảnh nền cho PowerPoint",
            str(repo_root()),
            "Ảnh (*.png *.jpg *.jpeg *.webp);;Tất cả (*.*)",
        )
        if path:
            self.edit_custom_bg.setText(path)

    # ------------------------------------------------------------------
    # FILE & FOLDER PICKERS
    # ------------------------------------------------------------------
    def _pick_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Chọn file nguồn (PDF / Word / Ảnh / TXT / MD)",
            str(repo_root() / "TROLYTHIEN" / "1_SOAN_KHBD" / "Dau_vao"),
            "Tài liệu hỗ trợ (*.pdf *.docx *.doc *.txt *.md *.png *.jpg *.jpeg *.webp);;Tất cả (*.*)",
        )
        for f in files:
            if not self._has_source(f):
                self.list_sources.addItem(f)

    def _pick_folder(self) -> None:
        folder = QFileDialog.getExistingDirectory(
            self,
            "Chọn thư mục chứa file nguồn",
            str(repo_root() / "TROLYTHIEN" / "1_SOAN_KHBD" / "Dau_vao"),
        )
        if folder and not self._has_source(folder):
            self.list_sources.addItem(folder)

    def _paste_from_chatgpt(self) -> None:
        dlg = PasteChatGptResultDialog(self)
        if dlg.exec() and dlg.saved_path:
            if not self._has_source(dlg.saved_path):
                self.list_sources.addItem(dlg.saved_path)

    def _has_source(self, path: str) -> bool:
        for i in range(self.list_sources.count()):
            if self.list_sources.item(i).text() == path:
                return True
        return False

    def _clear_sources(self) -> None:
        self.list_sources.clear()

    def _pick_output_dir(self) -> None:
        folder = QFileDialog.getExistingDirectory(self, "Chọn thư mục xuất file PPTX", self.edit_output.text())
        if folder:
            self.edit_output.setText(folder)

    def _open_output_dir(self) -> None:
        out_dir = Path(self.edit_output.text().strip())
        out_dir.mkdir(parents=True, exist_ok=True)
        QDesktopServices.openUrl(QUrl.fromLocalFile(str(out_dir)))

    def _open_result_pptx(self) -> None:
        if self._last_pptx_path and Path(self._last_pptx_path).exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(self._last_pptx_path))
        else:
            self._open_output_dir()

    # ------------------------------------------------------------------
    # RUN & CHAT WITH AGY
    # ------------------------------------------------------------------
    def _ensure_ready(self) -> bool:
        if not self._licensed:
            res = QMessageBox.warning(
                self,
                "Ứng dụng chưa đăng ký",
                "Ứng dụng chưa đăng ký. Liên hệ tác giả để kích hoạt.\nBạn có muốn mở hộp thoại kích hoạt ngay không?",
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            )
            if res == QMessageBox.StandardButton.Yes:
                self._open_license_dialog()
            return self._licensed

        if not (self._agy_installed and self._agy_logged_in):
            QMessageBox.warning(
                self,
                "Antigravity CLI chưa sẵn sàng",
                "Vui lòng cài đặt Antigravity CLI và đăng nhập tài khoản Google trước khi chạy.",
            )
            self._open_setup_dialog()
            return self._agy_installed and self._agy_logged_in

        if self._worker is not None and self._worker.isRunning():
            QMessageBox.information(self, "Đang chạy", "AI đang xử lý tác vụ hiện tại. Vui lòng đợi hoặc bấm Dừng.")
            return False
        return True

    def _selected_model_and_effort(self) -> tuple[str, str]:
        model_id = str(self.combo_model.currentData() or "").strip()
        effort = str(self.combo_effort.currentData() or "medium").strip()
        # Nếu user chọn model có hậu tố -low/-medium/-high/-xhigh mà chọn effort khác,
        # ưu tiên map sang model tương ứng nếu tồn tại trong danh sách models
        if model_id and effort:
            base = model_id
            for suf in ("-low", "-medium", "-high", "-xhigh"):
                if base.endswith(suf):
                    base = base[: -len(suf)]
                    break
            candidate = f"{base}-{effort}"
            available_ids = {m[0] for m in self._models}
            if candidate in available_ids:
                model_id = candidate
        return model_id, effort

    def _start_generate(self) -> None:
        if not self._ensure_ready():
            return
        sources = [self.list_sources.item(i).text() for i in range(self.list_sources.count())]
        if not sources:
            QMessageBox.warning(self, "Thiếu nguồn đầu vào", "Vui lòng chọn ít nhất 1 file hoặc thư mục chứa đề/bài học.")
            return

        out_dir = self.edit_output.text().strip()
        if not out_dir:
            QMessageBox.warning(self, "Thiếu nơi xuất", "Vui lòng chọn thư mục xuất kết quả.")
            return
        Path(out_dir).mkdir(parents=True, exist_ok=True)

        contract_opts = {
            "font_30": self.chk_30pt.isChecked(),
            "omml": self.chk_omml.isChecked(),
            "step_anim": self.chk_anim.isChecked(),
            "geom_300dpi": self.chk_geom.isChecked(),
            "visual_qa": self.chk_vqa.isChecked(),
        }
        mode = str(self.combo_mode.currentData() or "giai_de")
        theme_key = str(self.combo_theme.currentData() or "navy")
        custom_bg = self.edit_custom_bg.text().strip()
        prompt = build_ppt_prompt(
            sources=sources,
            output_dir=out_dir,
            mode=mode,
            extra_notes=self.edit_notes.toPlainText(),
            contract_opts=contract_opts,
            theme_key=theme_key,
            custom_bg_path=custom_bg,
        )

        # Bắt đầu phiên mới cho tác vụ tạo PPTX mới
        self._conversation_id = ""
        self.result_bar.setVisible(False)
        self._append_chat("Bạn", f"Tạo PPTX từ {len(sources)} nguồn → xuất vào <code>{html.escape(out_dir)}</code>", "#1d4ed8")
        self._launch_worker(prompt)

    def _send_chat(self) -> None:
        msg = self.edit_chat.text().strip()
        if not msg:
            return
        if not self._ensure_ready():
            return
        self.edit_chat.clear()
        self._append_chat("Bạn", html.escape(msg), "#1d4ed8")
        self._launch_worker(msg, conversation_id=self._conversation_id)

    def _reset_session(self) -> None:
        self._conversation_id = ""
        self.result_bar.setVisible(False)
        self._append_chat("Hệ thống", "Đã bắt đầu phiên hội thoại mới.", "#475569")

    def _launch_worker(self, prompt_text: str, conversation_id: str = "") -> None:
        model_id, effort = self._selected_model_and_effort()
        self._stream_buffer = ""
        self.btn_run.setEnabled(False)
        self.btn_send_chat.setEnabled(False)
        self.btn_stop.setEnabled(True)
        self.progress.setValue(3)

        self._worker = AgyRunWorker(
            prompt_text=prompt_text,
            model=model_id,
            effort=effort,
            conversation_id=conversation_id,
            workdir=str(repo_root()),
            parent=self,
        )
        self._worker.log_line.connect(self._on_log_line)
        self._worker.text_chunk.connect(self._on_text_chunk)
        self._worker.progress_changed.connect(self._on_progress)
        self._worker.conversation_ready.connect(self._on_conv_ready)
        self._worker.finished_run.connect(self._on_finished)
        self._worker.start()

    def _stop_worker(self) -> None:
        if self._worker is not None and self._worker.isRunning():
            self._worker.stop_task()
            self.lbl_prog.setText("Đang dừng...")

    def _on_conv_ready(self, cid: str) -> None:
        self._conversation_id = cid

    def _on_log_line(self, line: str) -> None:
        self._append_chat("Tiến trình", html.escape(line), "#64748b")

    def _on_text_chunk(self, delta: str) -> None:
        self._stream_buffer += delta

    def _on_progress(self, pct: int, text: str) -> None:
        self.progress.setValue(pct)
        self.lbl_prog.setText(text)

    def _on_finished(self, ok: bool, response: str, pptx_path: str) -> None:
        self.btn_run.setEnabled(True)
        self.btn_send_chat.setEnabled(True)
        self.btn_stop.setEnabled(False)

        if response:
            safe = html.escape(response).replace("\n", "<br>")
            self._append_chat("Trợ lý AI", safe, "#0f766e" if ok else "#b91c1c")

        if pptx_path and Path(pptx_path).exists():
            self._last_pptx_path = pptx_path
            self.lbl_result_file.setText(f"✅ Tệp kết quả: {pptx_path}")
            self.result_bar.setVisible(True)
        elif ok:
            # Nếu AI không in KET_QUA nhưng đã tạo file .pptx mới nhất trong thư mục xuất
            out_dir = Path(self.edit_output.text().strip())
            if out_dir.is_dir():
                pptx_files = sorted(out_dir.glob("*.pptx"), key=lambda p: p.stat().st_mtime, reverse=True)
                if pptx_files:
                    self._last_pptx_path = str(pptx_files[0])
                    self.lbl_result_file.setText(f"✅ Tệp kết quả: {self._last_pptx_path}")
                    self.result_bar.setVisible(True)

    def _append_chat(self, sender: str, body_html: str, color_hex: str) -> None:
        block = (
            f'<p style="margin:6px 0; padding:6px 10px; background-color:#ffffff;">'
            f'<b style="color:{color_hex};">{html.escape(sender)}:</b> '
            f'<span style="color:#0f172a;">{body_html}</span></p>'
        )
        self.chat_view.append(block)
        sb = self.chat_view.verticalScrollBar()
        sb.setValue(sb.maximum())
