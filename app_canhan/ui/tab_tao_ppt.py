"""Mục 7: Tạo PowerPoint (.pptx) từ nhiều file nguồn (Word / PDF / Ảnh / Thư mục / ChatGPT) kèm Chat chỉnh sửa."""

from __future__ import annotations

import html
from datetime import datetime
from pathlib import Path

from PySide6.QtCore import Qt, QUrl, Signal
from PySide6.QtGui import QDesktopServices, QTextCursor
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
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

from core.config import load_settings, module_output_dir, save_settings
from core.ppt_contract import (
    PPT_THEMES,
    build_chatgpt_prep_prompt,
    build_ppt_followup_prompt,
    build_ppt_from_sources_prompt,
)


class _ChatGptPromptDialog(QDialog):
    """Hộp thoại xem & copy 1 chạm Prompt mẫu đưa sang ChatGPT soạn nội dung trước khi tạo PPT."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Prompt mẫu chuẩn cho ChatGPT")
        self.resize(680, 520)
        lay = QVBoxLayout(self)
        lay.setSpacing(10)

        top = QHBoxLayout()
        top.addWidget(QLabel("Loại prompt:"))
        self.cb_kind = QComboBox()
        self.cb_kind.addItem("1. Giải chi tiết Đề thi / Đề cương (30pt)", "giai_de")
        self.cb_kind.addItem("2. Biên soạn Bài giảng 5 giai đoạn (SGK)", "bai_giang")
        self.cb_kind.currentIndexChanged.connect(self._reload)
        top.addWidget(self.cb_kind, 1)
        lay.addLayout(top)

        self.ed = QPlainTextEdit()
        self.ed.setReadOnly(True)
        lay.addWidget(self.ed, 1)

        btns = QHBoxLayout()
        btn_copy = QPushButton("📋 Copy Prompt")
        btn_copy.setObjectName("primaryButton")
        btn_copy.clicked.connect(self._copy)
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.accept)
        btns.addStretch(1)
        btns.addWidget(btn_copy)
        btns.addWidget(btn_close)
        lay.addLayout(btns)
        self._reload()

    def _reload(self) -> None:
        self.ed.setPlainText(build_chatgpt_prep_prompt(self.cb_kind.currentData()))

    def _copy(self) -> None:
        QApplication.clipboard().setText(self.ed.toPlainText())
        QMessageBox.information(self, "Đã sao chép", "Đã copy Prompt mẫu! Thầy dán vào ChatGPT rồi dán kết quả lại vào Tab 7.")


class _PasteChatGptDialog(QDialog):
    """Hộp thoại dán nội dung đã soạn từ ChatGPT -> lưu thành tệp .txt nguồn sạch."""

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Dán nội dung bài giảng / lời giải từ ChatGPT")
        self.resize(680, 500)
        lay = QVBoxLayout(self)
        lay.setSpacing(8)
        lay.addWidget(QLabel("Dán toàn bộ nội dung từ ChatGPT vào ô dưới rồi bấm Lưu làm nguồn đầu vào:"))
        self.ed = QPlainTextEdit()
        self.ed.setPlaceholderText("Ctrl+V để dán nội dung bài giảng / lời giải đề thi từ ChatGPT...")
        lay.addWidget(self.ed, 1)

        btns = QHBoxLayout()
        btn_ok = QPushButton("✓ Thêm vào danh sách nguồn")
        btn_ok.setObjectName("primaryButton")
        btn_ok.clicked.connect(self.accept)
        btn_cancel = QPushButton("Hủy")
        btn_cancel.clicked.connect(self.reject)
        btns.addStretch(1)
        btns.addWidget(btn_cancel)
        btns.addWidget(btn_ok)
        lay.addLayout(btns)

    def content_text(self) -> str:
        return self.ed.toPlainText().strip()


class TaoPptTab(QWidget):
    """Tab 7: Tạo PowerPoint chuyên sâu từ nhiều nguồn (Word/PDF/Ảnh/Thư mục/ChatGPT) + Chat tinh chỉnh."""

    # prompt, output_dir, extra_dirs(list[str]), task_label, tag
    request_run_ppt = Signal(str, str, list, str, str)
    stop_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.cfg = load_settings()
        self._last_pptx_path = ""
        self._build_ui()

    def _build_ui(self) -> None:
        root = QVBoxLayout(self)
        root.setContentsMargins(14, 10, 14, 10)
        root.setSpacing(8)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        root.addWidget(splitter, 1)

        # ==================== TRÁI: CẤU HÌNH NGUỒN & HỢP ĐỒNG ====================
        left_scroll = QScrollArea()
        left_scroll.setWidgetResizable(True)
        left_scroll.setFrameShape(QFrame.Shape.NoFrame)
        left_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)

        left_box = QWidget()
        ll = QVBoxLayout(left_box)
        ll.setContentsMargins(0, 0, 8, 0)
        ll.setSpacing(8)

        # 1. Nguồn đầu vào
        grp_src = QGroupBox("1. Nguồn tài liệu đầu vào (Word / PDF / Ảnh / LaTeX / ChatGPT)")
        sl = QVBoxLayout(grp_src)
        src_row = QHBoxLayout()
        btn_files = QPushButton("📄 Chọn File")
        btn_files.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_files.clicked.connect(self._pick_files)

        btn_folder = QPushButton("📁 Thư mục")
        btn_folder.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_folder.clicked.connect(self._pick_folder)

        btn_paste = QPushButton("📋 Dán ChatGPT")
        btn_paste.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_paste.clicked.connect(self._paste_from_chatgpt)

        btn_prompt_gpt = QPushButton("💡 Prompt mẫu")
        btn_prompt_gpt.setToolTip("Lấy Prompt mẫu chuẩn để dán sang ChatGPT soạn trước")
        btn_prompt_gpt.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_prompt_gpt.clicked.connect(self._open_chatgpt_prompt)

        btn_clear = QPushButton("Xóa")
        btn_clear.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_clear.clicked.connect(self._clear_sources)

        src_row.addWidget(btn_files, 1)
        src_row.addWidget(btn_folder, 1)
        src_row.addWidget(btn_paste, 1)
        src_row.addWidget(btn_prompt_gpt, 1)
        src_row.addWidget(btn_clear)
        sl.addLayout(src_row)

        self.list_sources = QListWidget()
        self.list_sources.setMaximumHeight(105)
        sl.addWidget(self.list_sources)
        ll.addWidget(grp_src)

        # 2. Thư mục xuất kết quả
        grp_out = QGroupBox("2. Thư mục xuất kết quả (.pptx)")
        ol = QHBoxLayout(grp_out)
        default_out = str(module_output_dir("07_Tao_PPT", self.cfg.get("ppt_tab_out_dir", "")))
        self.ed_out = QLineEdit(default_out)
        btn_out = QPushButton("Chọn nơi xuất...")
        btn_out.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_out.clicked.connect(self._pick_output_dir)
        btn_open_out = QPushButton("Mở")
        btn_open_out.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_open_out.clicked.connect(self._open_output_dir)
        ol.addWidget(self.ed_out, 1)
        ol.addWidget(btn_out)
        ol.addWidget(btn_open_out)
        ll.addWidget(grp_out)

        # 3. Chế độ, Giao diện & Hợp đồng 30pt
        grp_cfg = QGroupBox("3. Chế độ, Giao diện & Hợp đồng Tạo PPTX 30pt")
        cl = QVBoxLayout(grp_cfg)

        r_mode = QHBoxLayout()
        r_mode.addWidget(QLabel("Chế độ:"))
        self.cb_mode = QComboBox()
        self.cb_mode.addItem("Bài giải Đề thi / Đề cương (Hợp đồng 30pt)", "giai_de")
        self.cb_mode.addItem("Bài giảng SGK 5 giai đoạn (28–30pt, ✎ Ghi bài)", "bai_giang")
        r_mode.addWidget(self.cb_mode, 1)
        cl.addLayout(r_mode)

        r_theme = QHBoxLayout()
        r_theme.addWidget(QLabel("Giao diện:"))
        self.cb_theme = QComboBox()
        for tkey, tinfo in PPT_THEMES.items():
            self.cb_theme.addItem(tinfo["name"], tkey)
        self.cb_theme.addItem("🖼 Chọn ảnh nền tùy chỉnh (.png / .jpg)...", "custom")
        self.cb_theme.currentIndexChanged.connect(self._on_theme_changed)
        r_theme.addWidget(self.cb_theme, 1)
        cl.addLayout(r_theme)

        self.custom_bg_row = QWidget()
        cbg_l = QHBoxLayout(self.custom_bg_row)
        cbg_l.setContentsMargins(0, 0, 0, 0)
        self.ed_custom_bg = QLineEdit()
        self.ed_custom_bg.setPlaceholderText("Đường dẫn ảnh nền tùy chỉnh (.png / .jpg)...")
        btn_bg = QPushButton("Chọn ảnh...")
        btn_bg.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_bg.clicked.connect(self._pick_custom_bg)
        cbg_l.addWidget(self.ed_custom_bg, 1)
        cbg_l.addWidget(btn_bg)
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
        self.chk_vqa = QCheckBox("Kiểm định XML & rà soát trực quan chống đè khung (Visual QA)")
        self.chk_vqa.setChecked(True)
        for chk in (self.chk_30pt, self.chk_omml, self.chk_anim, self.chk_geom, self.chk_vqa):
            cl.addWidget(chk)

        cl.addWidget(QLabel("Ghi chú yêu cầu thêm (tùy chọn):"))
        self.ed_notes = QPlainTextEdit()
        self.ed_notes.setMaximumHeight(64)
        self.ed_notes.setPlaceholderText("VD: Xuất riêng từng đề và 1 bản gộp; thêm slide tổng kết mẹo làm bài...")
        cl.addWidget(self.ed_notes)
        ll.addWidget(grp_cfg, 1)

        act_row = QHBoxLayout()
        self.btn_run = QPushButton("🚀 TẠO BÀI GIẢNG PPTX THEO HỢP ĐỒNG")
        self.btn_run.setObjectName("primaryButton")
        self.btn_run.setMinimumHeight(44)
        self.btn_run.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_run.clicked.connect(self._start_generate)

        self.btn_stop = QPushButton("⏹ Dừng")
        self.btn_stop.setObjectName("dangerButton")
        self.btn_stop.setMinimumHeight(44)
        self.btn_stop.setEnabled(False)
        self.btn_stop.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_stop.clicked.connect(self.stop_requested.emit)

        act_row.addWidget(self.btn_run, 1)
        act_row.addWidget(self.btn_stop)
        ll.addLayout(act_row)

        left_scroll.setWidget(left_box)
        splitter.addWidget(left_scroll)

        # ==================== PHẢI: TIẾN TRÌNH & CHAT TINH CHỈNH ====================
        right_card = QFrame()
        right_card.setObjectName("card")
        rl = QVBoxLayout(right_card)
        rl.setContentsMargins(14, 12, 14, 12)
        rl.setSpacing(8)

        prog_row = QHBoxLayout()
        self.lbl_prog = QLabel("Sẵn sàng tạo PowerPoint 30pt.")
        self.lbl_prog.setStyleSheet("font-weight: 700; color: #1e293b;")
        self.prog = QProgressBar()
        self.prog.setRange(0, 100)
        self.prog.setValue(0)
        prog_row.addWidget(self.lbl_prog, 1)
        prog_row.addWidget(self.prog, 1)
        rl.addLayout(prog_row)

        self.chat_view = QTextEdit()
        self.chat_view.setReadOnly(True)
        rl.addWidget(self.chat_view, 1)

        # Thanh kết quả mở file PPTX
        self.result_bar = QFrame()
        self.result_bar.setStyleSheet(
            "QFrame { background: #ecfdf5; border: 1.5px solid #10b981; border-radius: 8px; }"
        )
        self.result_bar.setVisible(False)
        res_l = QHBoxLayout(self.result_bar)
        res_l.setContentsMargins(10, 7, 10, 7)
        self.lbl_res_file = QLabel("")
        self.lbl_res_file.setStyleSheet("font-weight: 700; color: #065f46; background: transparent; border: none;")
        self.lbl_res_file.setWordWrap(True)
        btn_open_ppt = QPushButton("📂 Mở file PPTX")
        btn_open_ppt.setObjectName("successButton")
        btn_open_ppt.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_open_ppt.clicked.connect(self._open_result_pptx)
        btn_open_dir = QPushButton("Mở thư mục")
        btn_open_dir.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_open_dir.clicked.connect(self._open_output_dir)
        res_l.addWidget(self.lbl_res_file, 1)
        res_l.addWidget(btn_open_ppt)
        res_l.addWidget(btn_open_dir)
        rl.addWidget(self.result_bar)

        # Ô chat trao đổi chỉnh sửa trực tiếp trên bài giảng PPTX vừa tạo
        rl.addWidget(QLabel("💬 Trao đổi / Yêu cầu AI chỉnh sửa bài giảng PPTX vừa tạo:"))
        chat_row = QHBoxLayout()
        self.ed_chat = QLineEdit()
        self.ed_chat.setPlaceholderText("VD: Slide 5 chữ hơi nhỏ hãy tăng 30pt, Câu 12 bổ sung hình vẽ 300 DPI...")
        self.ed_chat.returnPressed.connect(self._send_followup)
        self.btn_send_chat = QPushButton("Gửi AI sửa")
        self.btn_send_chat.setObjectName("primaryButton")
        self.btn_send_chat.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_send_chat.clicked.connect(self._send_followup)
        chat_row.addWidget(self.ed_chat, 1)
        chat_row.addWidget(self.btn_send_chat)
        rl.addLayout(chat_row)

        splitter.addWidget(right_card)
        splitter.setSizes([520, 760])

        self._append_chat(
            "Hệ thống",
            "Chọn 1 hoặc nhiều file nguồn (Word, PDF, Ảnh, .tex, .txt), thư mục hoặc dán từ ChatGPT bên trái rồi bấm "
            "<b>Tạo bài giảng PPTX theo hợp đồng</b>. Sau khi xong, Thầy có thể gõ yêu cầu chỉnh sửa ngay bên dưới.",
            "#475569",
        )

    # ------------------------------------------------------------------
    # CÁC HÀNH ĐỘNG NGUỒN & CẤU HÌNH
    # ------------------------------------------------------------------
    def _sources(self) -> list[str]:
        return [self.list_sources.item(i).text() for i in range(self.list_sources.count())]

    def _add_source_path(self, path_str: str) -> None:
        if path_str and path_str not in self._sources():
            self.list_sources.addItem(path_str)

    def _pick_files(self) -> None:
        files, _ = QFileDialog.getOpenFileNames(
            self,
            "Chọn các tệp tài liệu đầu vào",
            str(Path.home()),
            "Tài liệu (*.pdf *.docx *.tex *.txt *.md *.png *.jpg *.jpeg *.webp);;Tất cả (*.*)",
        )
        for f in files:
            self._add_source_path(f)

    def _pick_folder(self) -> None:
        d = QFileDialog.getExistingDirectory(self, "Chọn thư mục chứa tài liệu nguồn", str(Path.home()))
        if d:
            self._add_source_path(d)

    def _open_chatgpt_prompt(self) -> None:
        _ChatGptPromptDialog(self).exec()

    def _paste_from_chatgpt(self) -> None:
        dlg = _PasteChatGptDialog(self)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        txt = dlg.content_text()
        if not txt:
            return
        out_dir = Path(self.ed_out.text().strip() or str(module_output_dir("07_Tao_PPT")))
        out_dir.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now().strftime("%H%M%S")
        p = out_dir / f"noidung_chatgpt_{stamp}.txt"
        p.write_text(txt, encoding="utf-8")
        self._add_source_path(str(p))
        self._append_chat("Nguồn ChatGPT", f"Đã lưu nội dung dán vào <code>{html.escape(p.name)}</code> và thêm vào danh sách nguồn.", "#0f766e")

    def _clear_sources(self) -> None:
        self.list_sources.clear()

    def _pick_output_dir(self) -> None:
        d = QFileDialog.getExistingDirectory(self, "Chọn thư mục xuất PPTX", self.ed_out.text().strip() or str(Path.home()))
        if d:
            self.ed_out.setText(d)
            self.cfg = save_settings({"ppt_tab_out_dir": d})

    def _open_output_dir(self) -> None:
        p = Path(self.ed_out.text().strip())
        if p.exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(p)))

    def _open_result_pptx(self) -> None:
        if self._last_pptx_path and Path(self._last_pptx_path).is_file():
            QDesktopServices.openUrl(QUrl.fromLocalFile(self._last_pptx_path))

    def _on_theme_changed(self) -> None:
        self.custom_bg_row.setVisible(self.cb_theme.currentData() == "custom")

    def _pick_custom_bg(self) -> None:
        f, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn ảnh nền Slide tùy chỉnh",
            str(Path.home()),
            "Hình ảnh (*.png *.jpg *.jpeg *.webp);;Tất cả (*.*)",
        )
        if f:
            self.ed_custom_bg.setText(f)

    def _collect_extra_dirs(self) -> list[str]:
        dirs: list[str] = []
        for s in self._sources():
            p = Path(s)
            d = str(p if p.is_dir() else p.parent)
            if d not in dirs:
                dirs.append(d)
        bg = self.ed_custom_bg.text().strip()
        if bg:
            bg_dir = str(Path(bg).parent)
            if bg_dir not in dirs:
                dirs.append(bg_dir)
        return dirs

    # ------------------------------------------------------------------
    # CHẠY ACLI TẠO PPTX & CHAT TINH CHỈNH
    # ------------------------------------------------------------------
    def _start_generate(self) -> None:
        sources = self._sources()
        if not sources:
            QMessageBox.warning(self, "Chưa có nguồn tài liệu", "Vui lòng chọn ít nhất 1 file, thư mục hoặc dán nội dung từ ChatGPT.")
            return
        out_dir = self.ed_out.text().strip()
        if not out_dir:
            QMessageBox.warning(self, "Chưa chọn thư mục xuất", "Vui lòng chọn thư mục xuất kết quả `.pptx`.")
            return
        Path(out_dir).mkdir(parents=True, exist_ok=True)

        opts = {
            "font_30": self.chk_30pt.isChecked(),
            "omml": self.chk_omml.isChecked(),
            "step_anim": self.chk_anim.isChecked(),
            "geom_300dpi": self.chk_geom.isChecked(),
            "visual_qa": self.chk_vqa.isChecked(),
        }
        prompt = build_ppt_from_sources_prompt(
            sources=sources,
            output_dir=out_dir,
            mode=self.cb_mode.currentData() or "giai_de",
            extra_notes=self.ed_notes.toPlainText(),
            contract_opts=opts,
            theme_key=self.cb_theme.currentData() or "navy",
            custom_bg_path=self.ed_custom_bg.text().strip(),
        )
        self._append_chat(
            "Bạn",
            f"Tạo PPTX ({html.escape(self.cb_mode.currentText())}) từ <b>{len(sources)}</b> nguồn → <code>{html.escape(out_dir)}</code>.",
            "#1d4ed8",
        )
        self.request_run_ppt.emit(prompt, out_dir, self._collect_extra_dirs(), "Tạo bài giảng PowerPoint 30pt", "tab7_ppt")

    def _send_followup(self) -> None:
        req = self.ed_chat.text().strip()
        if not req:
            return
        if not self._last_pptx_path or not Path(self._last_pptx_path).is_file():
            QMessageBox.information(self, "Chưa có tệp PPTX", "Hãy chạy Tạo bài giảng PPTX trước, sau đó mới gửi yêu cầu chỉnh sửa.")
            return
        out_dir = str(Path(self._last_pptx_path).parent)
        prompt = build_ppt_followup_prompt(
            pptx_path=self._last_pptx_path,
            user_request=req,
            output_dir=out_dir,
            sources=self._sources(),
        )
        self.ed_chat.clear()
        self._append_chat("Bạn (Chỉnh sửa)", html.escape(req), "#1d4ed8")
        self.request_run_ppt.emit(prompt, out_dir, self._collect_extra_dirs(), "Chỉnh sửa slide PPTX theo yêu cầu", "tab7_ppt")

    # ------------------------------------------------------------------
    # CẬP NHẬT TIẾN TRÌNH & KẾT QUẢ TỪ MAIN WINDOW
    # ------------------------------------------------------------------
    def _append_chat(self, sender: str, body_html: str, color: str = "#1e293b") -> None:
        ts = datetime.now().strftime("%H:%M:%S")
        self.chat_view.append(
            f'<div style="margin-bottom:6px;"><span style="color:#94a3b8;font-size:11px;">[{ts}]</span> '
            f'<b style="color:{color};">{html.escape(sender)}:</b> {body_html}</div>'
        )
        self.chat_view.moveCursor(QTextCursor.MoveOperation.End)

    def set_live_busy(self, busy: bool, label: str = "", percent: int | None = None) -> None:
        self.btn_run.setEnabled(not busy)
        self.btn_send_chat.setEnabled(not busy)
        self.btn_stop.setEnabled(busy)
        if label:
            self.lbl_prog.setText(label)
        if percent is not None:
            self.prog.setValue(max(0, min(100, int(percent))))
        if not busy and not label:
            self.lbl_prog.setText("Sẵn sàng tạo PowerPoint 30pt.")

    def append_live_log(self, line: str) -> None:
        txt = (line or "").strip()
        if not txt:
            return
        if txt.startswith("[") or txt.startswith("✓") or txt.startswith("⚠"):
            self._append_chat("ACLI", html.escape(txt), "#0f766e")

    def handle_acli_result(self, ok: bool, result_path: str, _full_text: str) -> None:
        self.set_live_busy(False, "✓ Hoàn thành tạo PPTX!" if ok else "⚠ Đã dừng / có lỗi.", 100 if ok else 0)
        if ok and result_path and Path(result_path).is_file():
            self._last_pptx_path = result_path
            self.lbl_res_file.setText(f"✓ Đã xuất: {Path(result_path).name}")
            self.lbl_res_file.setToolTip(result_path)
            self.result_bar.setVisible(True)
            self._append_chat("Kết quả", f"Đã tạo tệp PowerPoint: <b>{html.escape(result_path)}</b>", "#065f46")
        elif not ok:
            self._append_chat("Lỗi", html.escape(result_path or "Không thể tạo tệp PPTX."), "#b91c1c")
