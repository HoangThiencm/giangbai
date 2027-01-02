"""Mục 5: Không gian soạn đề LaTeX (ex_test) rộng rãi, sửa 2 chiều trên Preview A4, đầu trang 2 cột, PDF & PPTX."""

from __future__ import annotations

import base64
import hashlib
import json
import re
import shutil
from pathlib import Path

from PySide6.QtCore import QMarginsF, QObject, Qt, QTimer, QUrl, Signal, Slot
from PySide6.QtGui import QAction, QDesktopServices, QPageLayout, QPageSize
from PySide6.QtWebChannel import QWebChannel
from PySide6.QtWebEngineCore import QWebEnginePage, QWebEngineSettings
from PySide6.QtWebEngineWidgets import QWebEngineView
from PySide6.QtWidgets import (
    QCheckBox,
    QComboBox,
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QFormLayout,
    QFrame,
    QHBoxLayout,
    QInputDialog,
    QLabel,
    QLineEdit,
    QMenu,
    QMessageBox,
    QPlainTextEdit,
    QProgressBar,
    QPushButton,
    QSpinBox,
    QSplitter,
    QVBoxLayout,
    QWidget,
)

from core.config import APP_DIR, VENDOR_DIR, load_settings, module_output_dir, save_settings
from core.docx_to_tex import convert_docx_to_nd30_tex
from core.nd30_normalizer import normalize_tex_nd30
from core.pdf_to_tex import convert_pdf_to_nd30_tex
from core.tex_to_docx import convert_tex_to_docx
from core.latex_utils import (
    QUESTION_ENV_RE,
    compile_tex_local,
    find_latex_compiler,
    insert_figure_into_question,
    insert_figure_into_solution,
    parse_questions,
    starter_tex_template,
    upsert_solution_at_bottom,
)
from core.pdf_utils import stamp_pdf_page_numbers
from core.pptx_engine import PPT_MODES, THEMES, generate_pptx_from_tex
from core.prompt_factory import (
    build_ai_pptx_prompt,
    build_chuan_hoa_nd30_tex_prompt,
    build_convert_to_doc_tex_prompt,
    build_convert_to_extest_prompt,
    build_de_tu_ma_tran_prompt,
    build_de_tuong_tu_prompt,
    build_draw_geometry_prompt,
    build_phieu_bai_tap_extest_prompt,
    build_solve_question_prompt,
    build_tao_dap_an_toan_de_prompt,
)


class _QuietWebPage(QWebEnginePage):
    """Lọc bỏ cảnh báo rác 'No character metrics' của KaTeX cho tiếng Việt có dấu trên console."""

    def javaScriptConsoleMessage(self, level, message, lineNumber, sourceID) -> None:
        if "No character metrics" in (message or ""):
            return
        super().javaScriptConsoleMessage(level, message, lineNumber, sourceID)


class PreviewBridge(QObject):
    """Cầu nối JS <-> Python: Tooltip Bài giải/Vẽ hình + Đồng bộ ngược Preview -> .tex."""

    solve_requested = Signal(int)
    draw_requested = Signal(int)
    header_synced = Signal(str)
    questions_synced = Signal(str)
    solutions_synced = Signal(str)
    document_synced = Signal(str)
    page_num_requested = Signal()
    insert_image_requested = Signal()
    margins_synced = Signal(int, int, int, int)

    @Slot(int)
    def requestSolution(self, q_index: int) -> None:
        self.solve_requested.emit(int(q_index))

    @Slot(int)
    def requestDrawFigure(self, q_index: int) -> None:
        self.draw_requested.emit(int(q_index))

    @Slot(str)
    def syncHeaderFromPreview(self, header_json: str) -> None:
        self.header_synced.emit(header_json)

    @Slot(str)
    def syncQuestionsFromPreview(self, edits_json: str) -> None:
        self.questions_synced.emit(edits_json)

    @Slot(str)
    def syncSolutionsFromPreview(self, sols_json: str) -> None:
        self.solutions_synced.emit(sols_json)

    @Slot(str)
    def syncDocumentFromPreview(self, doc_body_latex: str) -> None:
        self.document_synced.emit(doc_body_latex)

    @Slot()
    def openPageNumberDialog(self) -> None:
        self.page_num_requested.emit()

    @Slot()
    def pickImageToInsert(self) -> None:
        self.insert_image_requested.emit()

    @Slot(int, int, int, int)
    def syncMarginsFromPreview(self, top_mm: int, bot_mm: int, left_mm: int, right_mm: int) -> None:
        self.margins_synced.emit(int(top_mm), int(bot_mm), int(left_mm), int(right_mm))


class _HeaderDialog(QDialog):
    """Hộp thoại chỉnh nhanh đầu trang 2 cột & thông tin Giáo viên / Đơn vị / Khối."""

    def __init__(self, cfg: dict, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Thông tin đầu trang đề thi (2 cột)")
        self.setMinimumWidth(640)

        root = QVBoxLayout(self)
        root.setSpacing(12)

        self.chk_show_hdr = QCheckBox("Hiển thị khung đầu trang đề thi 2 cột trên trang A4 (bỏ tích để ẩn)")
        self.chk_show_hdr.setChecked(bool(cfg.get("hdr_visible", True)))
        root.addWidget(self.chk_show_hdr)

        hint = QLabel("Bạn có thể điền tại đây hoặc bấm sửa trực tiếp ngay trên khung 2 cột của trang A4.")
        hint.setObjectName("pageHint")
        root.addWidget(hint)

        self._cols_wrap = QWidget()
        cols = QHBoxLayout(self._cols_wrap)
        cols.setContentsMargins(0, 0, 0, 0)
        cols.setSpacing(16)

        left_form = QFormLayout()
        self.l1 = QLineEdit(cfg.get("hdr_left_1", "UBND XÃ ..."))
        self.l2 = QLineEdit(cfg.get("hdr_left_2", "TRƯỜNG THCS ..."))
        self.lbox = QLineEdit(cfg.get("hdr_left_box", "ĐỀ CHÍNH THỨC"))
        left_form.addRow("Cột trái — Dòng 1:", self.l1)
        left_form.addRow("Cột trái — Trường:", self.l2)
        left_form.addRow("Cột trái — Khung đóng:", self.lbox)

        right_form = QFormLayout()
        self.r1 = QLineEdit(cfg.get("hdr_right_1", "ĐỀ KIỂM TRA ..."))
        self.r2 = QLineEdit(cfg.get("hdr_right_2", "NĂM HỌC: ..."))
        self.r3 = QLineEdit(cfg.get("hdr_right_3", "MÔN: ..."))
        self.r4 = QLineEdit(cfg.get("hdr_right_4", "Thời gian: ... phút (Không kể thời gian phát đề)"))
        right_form.addRow("Cột phải — Tiêu đề:", self.r1)
        right_form.addRow("Cột phải — Năm học:", self.r2)
        right_form.addRow("Cột phải — Môn:", self.r3)
        right_form.addRow("Cột phải — Thời gian:", self.r4)

        cols.addLayout(left_form, 1)
        cols.addLayout(right_form, 1)
        self._cols_wrap.setEnabled(self.chk_show_hdr.isChecked())
        self.chk_show_hdr.toggled.connect(self._cols_wrap.setEnabled)
        root.addWidget(self._cols_wrap)

        meta_form = QFormLayout()
        self.teacher = QLineEdit(cfg.get("exam_teacher", "Hoàng Tấn Thiên"))
        self.unit = QLineEdit(cfg.get("exam_unit", "Trường THCS Trần Phú"))
        self.grade = QLineEdit(cfg.get("exam_grade", "Khối 8"))
        meta_form.addRow("Giáo viên (dùng khi xuất PPT):", self.teacher)
        meta_form.addRow("Đơn vị (dùng khi xuất PPT):", self.unit)
        meta_form.addRow("Khối (dùng khi xuất PPT):", self.grade)
        root.addLayout(meta_form)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("Lưu && Cập nhật A4")
        btns.button(QDialogButtonBox.StandardButton.Cancel).setText("Hủy")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        root.addWidget(btns)

    def values(self) -> dict:
        return {
            "hdr_visible": self.chk_show_hdr.isChecked(),
            "hdr_left_1": self.l1.text().strip(),
            "hdr_left_2": self.l2.text().strip(),
            "hdr_left_box": self.lbox.text().strip(),
            "hdr_right_1": self.r1.text().strip(),
            "hdr_right_2": self.r2.text().strip(),
            "hdr_right_3": self.r3.text().strip(),
            "hdr_right_4": self.r4.text().strip(),
            "exam_teacher": self.teacher.text().strip(),
            "exam_unit": self.unit.text().strip(),
            "exam_grade": self.grade.text().strip(),
        }


class _PageNumberDialog(QDialog):
    """Hộp thoại thiết lập đánh số trang: chèn trên/dưới, đánh từ trang số mấy."""

    def __init__(self, cfg: dict, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Thiết lập đánh số trang khi xuất PDF")
        self.setMinimumWidth(440)

        root = QVBoxLayout(self)
        root.setSpacing(12)

        self.chk_enable = QCheckBox("Bật đánh số trang khi xuất PDF")
        self.chk_enable.setChecked(bool(cfg.get("page_num_enabled", True)))
        root.addWidget(self.chk_enable)

        form = QFormLayout()
        self.cb_pos = QComboBox()
        self.cb_pos.addItem("Trên (chính giữa đầu trang — chuẩn NĐ 30)", "top")
        self.cb_pos.addItem("Dưới (chính giữa chân trang — chuẩn Đề thi)", "bottom")
        ip = self.cb_pos.findData(cfg.get("page_num_position", "top"))
        if ip >= 0:
            self.cb_pos.setCurrentIndex(ip)

        self.sp_start = QSpinBox()
        self.sp_start.setRange(1, 99)
        self.sp_start.setValue(int(cfg.get("page_num_start", 2)))
        self.sp_start.setToolTip("Nếu chọn 2 thì trang 1 không đánh số, bắt đầu đánh từ trang 2.")

        self.cb_fmt = QComboBox()
        self.cb_fmt.addItem("Chỉ số trang (2, 3, 4...)", "number")
        self.cb_fmt.addItem("Trang 2, Trang 3...", "trang")
        self.cb_fmt.addItem("Trang 2 / Tổng số trang", "trang_total")
        ifmt = self.cb_fmt.findData(cfg.get("page_num_format", "number"))
        if ifmt >= 0:
            self.cb_fmt.setCurrentIndex(ifmt)

        form.addRow("Vị trí chèn:", self.cb_pos)
        form.addRow("Đánh từ trang số:", self.sp_start)
        form.addRow("Kiểu hiển thị:", self.cb_fmt)
        root.addLayout(form)

        note = QLabel("Mẹo: Chọn 'Đánh từ trang số: 2' để trang 1 không hiện số trang (đúng chuẩn NĐ 30).")
        note.setObjectName("mutedLabel")
        note.setWordWrap(True)
        root.addWidget(note)

        btns = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        btns.button(QDialogButtonBox.StandardButton.Ok).setText("Lưu thiết lập")
        btns.button(QDialogButtonBox.StandardButton.Cancel).setText("Hủy")
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        root.addWidget(btns)

    def values(self) -> dict:
        return {
            "page_num_enabled": self.chk_enable.isChecked(),
            "page_num_position": self.cb_pos.currentData(),
            "page_num_start": self.sp_start.value(),
            "page_num_format": self.cb_fmt.currentData(),
        }


class _PptExportDialog(QDialog):
    """Hộp thoại xuất PowerPoint gọn gàng (2 hướng, 5 giao diện, 30pt, yêu cầu bổ sung tạo lại)."""

    def __init__(self, cfg: dict, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Xuất PowerPoint (30pt • Hiệu ứng từng bước & hình vẽ)")
        self.setMinimumWidth(560)
        self.action = ""  # "local" or "acli"

        root = QVBoxLayout(self)
        root.setSpacing(12)

        form = QFormLayout()
        self.cb_mode = QComboBox()
        for k, label in PPT_MODES.items():
            self.cb_mode.addItem(label, k)
        im = self.cb_mode.findData(cfg.get("ppt_mode", "de_cuong_de_thi"))
        if im >= 0:
            self.cb_mode.setCurrentIndex(im)

        self.cb_theme = QComboBox()
        for k, th in THEMES.items():
            self.cb_theme.addItem(th.name, k)
        it = self.cb_theme.findData(cfg.get("ppt_theme", "navy_academic"))
        if it >= 0:
            self.cb_theme.setCurrentIndex(it)

        self.ed_extra = QLineEdit()
        self.ed_extra.setPlaceholderText("VD: thêm slide khởi động, đổi màu nhấn, tách câu hình học thành 2 bước...")

        form.addRow("Hướng xuất PPT:", self.cb_mode)
        form.addRow("Giao diện (5 mẫu):", self.cb_theme)
        form.addRow("Yêu cầu bổ sung (ACLI):", self.ed_extra)
        root.addLayout(form)

        row = QHBoxLayout()
        btn_fast = QPushButton("Xuất PPTX ngay (30pt)")
        btn_fast.setObjectName("successButton")
        btn_fast.clicked.connect(self._choose_local)

        btn_ai = QPushButton("Tạo lại PPT theo yêu cầu (ACLI)")
        btn_ai.setObjectName("primaryButton")
        btn_ai.clicked.connect(self._choose_acli)

        btn_cancel = QPushButton("Đóng")
        btn_cancel.clicked.connect(self.reject)

        row.addStretch(1)
        row.addWidget(btn_cancel)
        row.addWidget(btn_ai)
        row.addWidget(btn_fast)
        root.addLayout(row)

    def _choose_local(self) -> None:
        self.action = "local"
        self.accept()

    def _choose_acli(self) -> None:
        self.action = "acli"
        self.accept()


class DeThiLatexTab(QWidget):
    """Mục 5 tinh gọn: 1 thanh công cụ mảnh duy nhất trên cùng -> toàn bộ không gian cho Editor & Xem trước A4."""

    request_run_tagged = Signal(str, str, str, str)
    request_open_duyet_de = Signal()
    notify_status = Signal(str, str)
    stop_requested = Signal()

    def __init__(self, parent=None) -> None:
        super().__init__(parent)
        self.cfg = load_settings()
        self.current_tex_path: Path | None = None
        self.input_path: str = self.cfg.get("last_input_path", "")
        self.output_dir_str: str = str(module_output_dir("05_DeThi_LaTeX", self.cfg.get("last_output_dir", "")))
        self._pending_q_index: int = 0
        self._pending_draw_target: str = "question"  # "question" | "solution"
        self._web_ready = False
        self._syncing_from_preview = False

        root = QVBoxLayout(self)
        root.setContentsMargins(12, 10, 12, 8)
        root.setSpacing(8)

        # 1. THANH CÔNG CỤ 1 DÒNG DUY NHẤT (nhường toàn bộ chiều cao cho soạn & xem A4!)
        bar = QFrame()
        bar.setObjectName("card")
        bl = QHBoxLayout(bar)
        bl.setContentsMargins(10, 6, 10, 6)
        bl.setSpacing(5)

        self.btn_pick_in = QPushButton("Chọn file")
        self.btn_pick_in.setToolTip("Chọn tệp Word / Excel / PDF / Ảnh đầu vào")
        self.btn_pick_in.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_pick_in.clicked.connect(self._pick_input_file)

        self.lbl_in_name = QLabel(Path(self.input_path).name if self.input_path else "Chưa chọn")
        self.lbl_in_name.setObjectName("mutedLabel")
        self.lbl_in_name.setMaximumWidth(115)
        self.lbl_in_name.setToolTip(self.input_path)

        btn_convert = QPushButton("Chuyển LaTeX")
        btn_convert.setObjectName("primaryButton")
        btn_convert.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_convert.clicked.connect(self._on_convert_to_latex)

        # Menu 5 chức năng AI nâng cao cho Đề thi & Văn bản LaTeX (gọn trên 1 nút nổi 3D)
        btn_ai_tools = QPushButton("Tạo bằng AI ▾")
        btn_ai_tools.setObjectName("softButton")
        btn_ai_tools.setCursor(Qt.CursorShape.PointingHandCursor)
        ai_menu = QMenu(btn_ai_tools)
        act_matran = QAction("1. Tạo đề thi từ Ma trận / Bảng đặc tả", self)
        act_matran.triggered.connect(self._on_de_tu_ma_tran)
        act_tuongtu = QAction("2. Tạo đề tương tự (đổi số liệu, giữ cách giải)", self)
        act_tuongtu.triggered.connect(self._on_de_tuong_tu)
        act_phieu = QAction("3. Tạo Phiếu bài tập (từ Word / PDF / Ảnh)", self)
        act_phieu.triggered.connect(self._on_phieu_bai_tap)
        act_dapan = QAction("4. Tạo Đáp án & Lời giải toàn đề (đẩy xuống cuối file)", self)
        act_dapan.triggered.connect(self._on_tao_dap_an_toan_de)
        act_nd30 = QAction("5. Chuẩn hóa văn bản .tex theo Nghị định 30/2020", self)
        act_nd30.triggered.connect(self._on_chuan_hoa_nd30)
        act_duyetde = QAction("6. Duyệt Đề cương • Ma trận & Đặc tả • Bộ Đề thi (GK/CK)", self)
        act_duyetde.triggered.connect(self.request_open_duyet_de.emit)
        ai_menu.addAction(act_matran)
        ai_menu.addAction(act_tuongtu)
        ai_menu.addAction(act_phieu)
        ai_menu.addSeparator()
        ai_menu.addAction(act_dapan)
        ai_menu.addAction(act_nd30)
        ai_menu.addSeparator()
        ai_menu.addAction(act_duyetde)
        btn_ai_tools.setMenu(ai_menu)

        btn_out_dir = QPushButton("Thư mục")
        btn_out_dir.setToolTip(f"Thư mục xuất: {self.output_dir_str}")
        btn_out_dir.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_out_dir.clicked.connect(self._pick_output_dir)

        btn_header = QPushButton("Đầu trang")
        btn_header.setToolTip("Chỉnh thông tin đầu trang đề thi 2 cột")
        btn_header.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_header.clicked.connect(self._open_header_dialog)

        self.btn_toggle_tex = QPushButton("Ẩn .tex")
        self.btn_toggle_tex.setCheckable(True)
        self.btn_toggle_tex.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_toggle_tex.toggled.connect(self._toggle_tex_pane)

        btn_open_tex = QPushButton("Mở .tex")
        btn_open_tex.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_open_tex.clicked.connect(self._open_tex_file)

        btn_save_tex = QPushButton("Lưu .tex")
        btn_save_tex.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_save_tex.clicked.connect(self._on_save_tex_clicked)

        btn_word = QPushButton("Xuất Word")
        btn_word.setObjectName("primaryButton")
        btn_word.setToolTip("Xuất trực tiếp tệp Microsoft Word (.docx) từ văn bản / đề thi hiện tại")
        btn_word.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_word.clicked.connect(self._export_docx)

        btn_pdf = QPushButton("Xuất PDF")
        btn_pdf.setObjectName("dangerButton")
        btn_pdf.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_pdf.clicked.connect(self._export_pdf)

        btn_ppt = QPushButton("Xuất PPTX")
        btn_ppt.setObjectName("successButton")
        btn_ppt.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_ppt.clicked.connect(self._open_ppt_dialog)

        bl.addWidget(self.btn_pick_in)
        bl.addWidget(self.lbl_in_name)
        bl.addWidget(btn_convert)
        bl.addWidget(btn_ai_tools)
        bl.addWidget(btn_out_dir)
        bl.addStretch(1)
        bl.addWidget(btn_header)
        bl.addWidget(self.btn_toggle_tex)
        bl.addWidget(btn_open_tex)
        bl.addWidget(btn_save_tex)
        bl.addWidget(btn_word)
        bl.addWidget(btn_pdf)
        bl.addWidget(btn_ppt)
        root.addWidget(bar)

        # 1B. THANH TIẾN TRÌNH NỔI NGAY TRONG MỤC 5 (chỉ hiện khi ACLI đang chạy -> luôn thấy rõ ràng!)
        self.live_banner = QFrame()
        self.live_banner.setObjectName("liveRunBanner")
        self.live_banner.setVisible(False)
        lb_row = QHBoxLayout(self.live_banner)
        lb_row.setContentsMargins(12, 6, 12, 6)
        lb_row.setSpacing(10)
        self.lbl_live = QLabel("Đang xử lý...")
        self.lbl_live.setObjectName("liveRunText")
        self.live_progress = QProgressBar()
        self.live_progress.setRange(0, 100)
        self.live_progress.setFixedWidth(180)
        btn_live_stop = QPushButton("Dừng")
        btn_live_stop.setObjectName("stopButton")
        btn_live_stop.clicked.connect(self.stop_requested.emit)
        lb_row.addWidget(self.lbl_live, 1)
        lb_row.addWidget(self.live_progress)
        lb_row.addWidget(btn_live_stop)
        root.addWidget(self.live_banner)

        # 2. VÙNG LÀM VIỆC CHÍNH RỘNG RÃI (Trái = MÃ NGUỒN .TEX | Phải = XEM TRƯỚC A4)
        self.splitter = QSplitter(Qt.Orientation.Horizontal)

        self.left_box = QFrame()
        self.left_box.setObjectName("card")
        ll = QVBoxLayout(self.left_box)
        ll.setContentsMargins(0, 0, 0, 0)
        ll.setSpacing(0)
        lbl_tex_hdr = QLabel("MÃ NGUỒN LATEX (.TEX — GÓI EX_TEST)")
        lbl_tex_hdr.setObjectName("paneHeaderTex")
        ll.addWidget(lbl_tex_hdr)
        self.editor = QPlainTextEdit()
        self.editor.setStyleSheet(
            "font-family: 'Cascadia Code', Consolas, monospace; font-size: 13px; background: #fbfcfe; border: none; padding: 8px;"
        )
        self.editor.setPlainText(
            starter_tex_template(
                self.cfg.get("exam_teacher", "Hoàng Tấn Thiên"),
                self.cfg.get("exam_unit", "Trường THCS Trần Phú"),
                self.cfg.get("exam_grade", "Khối 8"),
            )
        )
        ll.addWidget(self.editor, 1)
        self.splitter.addWidget(self.left_box)

        right_box = QFrame()
        right_box.setObjectName("card")
        rl = QVBoxLayout(right_box)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)
        lbl_pv_hdr = QLabel("XEM TRƯỚC A4 (PREVIEW — SỬA TRỰC TIẾP 2 CHIỀU)")
        lbl_pv_hdr.setObjectName("paneHeaderPreview")
        rl.addWidget(lbl_pv_hdr)

        self.webview = QWebEngineView()
        self.webview.setPage(_QuietWebPage(self.webview))
        ws = self.webview.settings()
        ws.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessRemoteUrls, True)
        ws.setAttribute(QWebEngineSettings.WebAttribute.LocalContentCanAccessFileUrls, True)
        self.bridge = PreviewBridge(self)
        self.bridge.solve_requested.connect(self._on_tooltip_solve)
        self.bridge.draw_requested.connect(self._on_tooltip_draw)
        self.bridge.header_synced.connect(self._on_header_synced)
        self.bridge.questions_synced.connect(self._on_questions_synced)
        self.bridge.solutions_synced.connect(self._on_solutions_synced)
        self.bridge.document_synced.connect(self._on_document_synced)
        self.bridge.page_num_requested.connect(self._open_page_num_dialog)
        self.bridge.insert_image_requested.connect(self._on_insert_image_clicked)
        self.bridge.margins_synced.connect(self._on_margins_synced)

        self.channel = QWebChannel(self.webview.page())
        self.channel.registerObject("pyBridge", self.bridge)
        self.webview.page().setWebChannel(self.channel)
        self.webview.page().pdfPrintingFinished.connect(self._on_pdf_printed)
        self.webview.loadFinished.connect(self._on_web_loaded)
        rl.addWidget(self.webview, 1)
        self.splitter.addWidget(right_box)

        self.splitter.setSizes([460, 880])
        root.addWidget(self.splitter, 1)

        self._render_timer = QTimer(self)
        self._render_timer.setSingleShot(True)
        self._render_timer.setInterval(260)
        self._render_timer.timeout.connect(self.refresh_preview)
        self.editor.textChanged.connect(self._on_editor_text_changed)

        # Mặc định ẩn khung mã nguồn .tex để khung Xem trước A4 chiếm 100% chiều rộng (bấm "Hiện .tex" khi cần xem)
        self.btn_toggle_tex.setChecked(True)
        self._load_preview_shell()

    def _on_editor_text_changed(self) -> None:
        if not self._syncing_from_preview:
            self._render_timer.start()

    def _toggle_tex_pane(self, hidden: bool) -> None:
        self.left_box.setVisible(not hidden)
        self.btn_toggle_tex.setText("Hiện .tex" if hidden else "Ẩn .tex")

    def _pick_input_file(self) -> None:
        chosen, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn đề thi / Ma trận đầu vào (Word / Excel / PDF / Ảnh)",
            str(Path(self.input_path).parent) if self.input_path else str(Path.home()),
            "Đề thi & Ma trận (*.docx *.xlsx *.pdf *.png *.jpg *.jpeg *.webp);;Tất cả (*.*)",
        )
        if chosen:
            self.input_path = chosen
            self.lbl_in_name.setText(Path(chosen).name)
            self.lbl_in_name.setToolTip(chosen)
            save_settings({"last_input_path": chosen})

    def _pick_output_dir(self) -> None:
        chosen = QFileDialog.getExistingDirectory(self, "Chọn thư mục xuất kết quả", self.output_dir_str)
        if chosen:
            self.output_dir_str = chosen
            save_settings({"last_output_dir": chosen})

    def _open_header_dialog(self) -> None:
        dlg = _HeaderDialog(self.cfg, self)
        if dlg.exec() == dlg.DialogCode.Accepted:
            self.cfg = save_settings(dlg.values())
            self.refresh_preview()

    def _open_page_num_dialog(self) -> None:
        dlg = _PageNumberDialog(self.cfg, self)
        if dlg.exec() == dlg.DialogCode.Accepted:
            self.cfg = save_settings(dlg.values())
            pos_txt = "Đầu trang" if self.cfg["page_num_position"] == "top" else "Chân trang"
            st = (
                f"✓ Số trang: {pos_txt}, từ trang {self.cfg['page_num_start']}"
                if self.cfg["page_num_enabled"]
                else "✓ Đã tắt đánh số trang"
            )
            self.notify_status.emit(st, "")

    def _on_insert_image_clicked(self) -> None:
        chosen, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn hình ảnh cần chèn vào trang A4",
            str(self._active_work_dir()),
            "Hình ảnh (*.png *.jpg *.jpeg *.webp *.bmp);;Tất cả (*.*)",
        )
        if not chosen:
            return
        src_p = Path(chosen)
        work_dir = self._active_work_dir()
        img_dir = work_dir / "images"
        img_dir.mkdir(parents=True, exist_ok=True)
        dest_p = img_dir / src_p.name
        if src_p.resolve() != dest_p.resolve():
            shutil.copy2(src_p, dest_p)
        ext = dest_p.suffix.lower().lstrip(".")
        mime = "jpeg" if ext in {"jpg", "jpeg"} else (ext or "png")
        b64 = base64.b64encode(dest_p.read_bytes()).decode("ascii")
        data_url = f"data:image/{mime};base64,{b64}"
        rel_path = f"images/{dest_p.name}"
        if self._web_ready:
            self.webview.page().runJavaScript(
                f"window.insertLocalImage({json.dumps(rel_path)}, {json.dumps(data_url)});"
            )
        self.notify_status.emit(f"✓ Đã chèn ảnh {dest_p.name} (bấm vào ảnh để kéo thả / đổi bố cục)", str(dest_p))

    def _open_ppt_dialog(self) -> None:
        dlg = _PptExportDialog(self.cfg, self)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        mode = dlg.cb_mode.currentData()
        theme = dlg.cb_theme.currentData()
        extra = dlg.ed_extra.text().strip()
        self.cfg = save_settings({"ppt_mode": mode, "ppt_theme": theme})
        if dlg.action == "local":
            self._export_pptx_local(mode, theme)
        elif dlg.action == "acli":
            self._regenerate_pptx_ai(mode, theme, extra)

    def _load_preview_shell(self) -> None:
        html_path = Path(__file__).resolve().parent / "preview_bridge.html"
        if not html_path.is_file():
            html_path = APP_DIR / "ui" / "preview_bridge.html"
        html = html_path.read_text(encoding="utf-8")
        html = (
            html.replace("%%KATEX_CSS%%", (VENDOR_DIR / "katex.min.css").as_uri())
            .replace("%%KATEX_JS%%", (VENDOR_DIR / "katex.min.js").as_uri())
        )
        self.webview.setHtml(html, QUrl.fromLocalFile(str(html_path)))

    def _on_web_loaded(self, ok: bool) -> None:
        self._web_ready = ok
        if ok:
            self.refresh_preview()

    def _output_dir(self) -> Path:
        p = Path(self.output_dir_str)
        p.mkdir(parents=True, exist_ok=True)
        return p

    def _active_work_dir(self) -> Path:
        """Thư mục chứa file .tex đang mở (để ảnh vẽ mới lưu đúng cạnh file .tex và hiện ngay lập tức!)."""
        if self.current_tex_path is not None:
            self.current_tex_path.parent.mkdir(parents=True, exist_ok=True)
            return self.current_tex_path.parent
        return self._output_dir()

    def set_live_busy(self, busy: bool, text: str = "", progress: int | None = None) -> None:
        self.live_banner.setVisible(busy)
        if text:
            self.lbl_live.setText(text)
        if progress is not None:
            self.live_progress.setValue(max(0, min(100, int(progress))))

    def _collect_image_map(self, base_dir: Path) -> dict:
        img_map: dict = {}
        for folder in (base_dir, base_dir / "images"):
            if not folder.is_dir():
                continue
            for p in folder.iterdir():
                if not p.is_file() or p.suffix.lower() not in {".png", ".jpg", ".jpeg", ".webp", ".gif"}:
                    continue
                try:
                    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
                except OSError:
                    continue
                mime = "image/jpeg" if p.suffix.lower() in {".jpg", ".jpeg"} else f"image/{p.suffix.lower().lstrip('.')}"
                entry = {"name": p.name, "path": f"images/{p.name}", "dataUrl": f"data:{mime};base64,{b64}"}
                img_map[p.name] = entry
                img_map[f"images/{p.name}"] = entry
        return img_map

    def refresh_preview(self) -> None:
        if not self._web_ready:
            return
        tex = self.editor.toPlainText()
        questions = parse_questions(tex)
        geom_flags = {str(q.index): q.is_geometry for q in questions}
        base_dir = self.current_tex_path.parent if self.current_tex_path else self._output_dir()
        l_mm, t_mm, r_mm, b_mm = self._parse_geometry_margins_mm(tex)
        payload = {
            "tex": tex,
            "margins": {
                "left": l_mm,
                "top": t_mm,
                "right": r_mm,
                "bottom": b_mm,
            },
            "header": {
                "hdr_visible": bool(self.cfg.get("hdr_visible", True)),
                "hdr_left_1": self.cfg.get("hdr_left_1", "UBND XÃ ..."),
                "hdr_left_2": self.cfg.get("hdr_left_2", "TRƯỜNG THCS ..."),
                "hdr_left_box": self.cfg.get("hdr_left_box", "ĐỀ CHÍNH THỨC"),
                "hdr_right_1": self.cfg.get("hdr_right_1", "ĐỀ KIỂM TRA ..."),
                "hdr_right_2": self.cfg.get("hdr_right_2", "NĂM HỌC: ..."),
                "hdr_right_3": self.cfg.get("hdr_right_3", "MÔN: ..."),
                "hdr_right_4": self.cfg.get("hdr_right_4", "Thời gian: ... phút (Không kể thời gian phát đề)"),
            },
            "geomFlags": geom_flags,
            "imageMap": self._collect_image_map(base_dir),
        }
        self.webview.page().runJavaScript(f"window.renderExamPreview({json.dumps(payload, ensure_ascii=False)});")

    # ------------------------------------------------------------------
    # ĐỒNG BỘ NGƯỢC TỪ PREVIEW -> MÃ .TEX
    # ------------------------------------------------------------------
    def _on_header_synced(self, header_json: str) -> None:
        try:
            hdr = json.loads(header_json)
            if isinstance(hdr, dict):
                self.cfg = save_settings(hdr)
        except json.JSONDecodeError:
            pass

    def _on_questions_synced(self, edits_json: str) -> None:
        try:
            edits = json.loads(edits_json)
        except json.JSONDecodeError:
            return
        if not isinstance(edits, list) or not edits:
            return

        tex = self.editor.toPlainText()
        edit_map = {int(e["index"]): e for e in edits if "index" in e}

        counter = 0

        def _repl(match: re.Match) -> str:
            nonlocal counter
            counter += 1
            env = match.group(1)
            item = edit_map.get(counter)
            if not item:
                return match.group(0)
            stem = (item.get("stem") or "").strip()
            choices = item.get("choices") or []
            if choices:
                ch_lines = []
                for ch in choices:
                    prefix = "\\True " if ch.get("isTrue") else ""
                    ch_lines.append("{" + prefix + (ch.get("latex") or "").strip() + "}")
                body = f"\n{stem}\n\\choice\n" + "\n".join(ch_lines) + "\n"
            else:
                body = f"\n{stem}\n"
            return f"\\begin{{{env}}}{body}\\end{{{env}}}"

        new_tex = QUESTION_ENV_RE.sub(_repl, tex)
        if new_tex != tex:
            self._syncing_from_preview = True
            self.editor.setPlainText(new_tex)
            self._syncing_from_preview = False
            self.notify_status.emit("✓ Đã đồng bộ chỉnh sửa đề từ Preview sang mã .tex", "")

    def _on_solutions_synced(self, sols_json: str) -> None:
        try:
            sols = json.loads(sols_json)
        except json.JSONDecodeError:
            return
        if not isinstance(sols, list) or not sols:
            return
        tex = self.editor.toPlainText()
        updated = tex
        for item in sols:
            idx = int(item.get("index", -1))
            latex_txt = (item.get("latex") or "").strip()
            if idx >= 0 and latex_txt:
                updated = upsert_solution_at_bottom(updated, idx, latex_txt)
        if updated != tex:
            self._syncing_from_preview = True
            self.editor.setPlainText(updated)
            self._syncing_from_preview = False
            self.notify_status.emit("✓ Đã đồng bộ chỉnh sửa đáp án từ Preview sang mã .tex", "")

    def _on_document_synced(self, doc_body_latex: str) -> None:
        body = (doc_body_latex or "").strip()
        if not body:
            return
        cur = self.editor.toPlainText()
        if "\\begin{document}" in cur and "\\end{document}" in cur and "ex_test" not in cur:
            head = cur[:cur.index("\\begin{document}") + len("\\begin{document}")]
            new_tex = f"{head}\n\n{body}\n\n\\end{{document}}\n"
        else:
            new_tex = (
                "\\documentclass[13pt,a4paper]{article}\n"
                "\\usepackage[utf8]{inputenc}\n"
                "\\usepackage[vietnamese]{babel}\n"
                "\\usepackage{amsmath,amssymb,array,longtable,xcolor,graphicx}\n"
                "\\usepackage[top=2cm,bottom=2cm,left=3cm,right=1.5cm]{geometry}\n\n"
                "\\begin{document}\n\n"
                f"{body}\n\n"
                "\\end{document}\n"
            )
        if new_tex != cur:
            self._syncing_from_preview = True
            self.editor.setPlainText(new_tex)
            self._syncing_from_preview = False
            self.notify_status.emit("✓ Đã biên dịch ngược văn bản & bảng từ Preview sang mã .tex", "")

    # ------------------------------------------------------------------
    # CÁC HÀNH ĐỘNG CHÍNH
    # ------------------------------------------------------------------
    def _tex_hash(self, text: str) -> str:
        return hashlib.sha256((text or "").encode("utf-8")).hexdigest()[:16]

    def _snapshot_path(self, tex_path: Path) -> Path:
        return tex_path.with_suffix(".preview.json")

    def load_tex_file(self, tex_path: Path) -> None:
        """Mở trực tiếp một tệp .tex bất kỳ (VD từ Tab Báo cáo) và dựng ngay lên khung A4."""
        if not tex_path.is_file():
            return
        self.current_tex_path = tex_path
        tex_text = tex_path.read_text(encoding="utf-8", errors="replace")
        self.editor.setPlainText(tex_text)
        self.refresh_preview()
        self.notify_status.emit(f"✓ Đã mở tệp LaTeX: {tex_path.name}", str(tex_path))

    def _open_tex_file(self) -> None:
        chosen, _ = QFileDialog.getOpenFileName(
            self, "Mở tệp LaTeX", str(self._output_dir()), "LaTeX (*.tex);;Tất cả (*.*)"
        )
        if not chosen:
            return
        p = Path(chosen)
        self.current_tex_path = p
        tex_text = p.read_text(encoding="utf-8", errors="replace")

        snap_p = self._snapshot_path(p)
        restored = False
        if snap_p.is_file() and self._web_ready:
            try:
                snap = json.loads(snap_p.read_text(encoding="utf-8"))
                if snap.get("texHash") == self._tex_hash(tex_text) and snap.get("html"):
                    self._syncing_from_preview = True
                    self.editor.setPlainText(tex_text)
                    self._syncing_from_preview = False
                    self.webview.page().runJavaScript(
                        f"window.restorePreviewSnapshot({json.dumps(snap, ensure_ascii=False)});"
                    )
                    restored = True
                    self.notify_status.emit(f"✓ Đã mở {p.name} kèm toàn bộ định dạng đã lưu", str(p))
            except (OSError, json.JSONDecodeError):
                restored = False

        if not restored:
            self.editor.setPlainText(tex_text)
            self.refresh_preview()

    def _on_save_tex_clicked(self) -> None:
        """Luôn hỏi nơi lưu & tên file, đồng thời lưu kèm snapshot định dạng Preview để mở lại không mất định dạng."""
        default_target = self.current_tex_path or (self._output_dir() / "de_thi_extest.tex")
        chosen, _ = QFileDialog.getSaveFileName(
            self,
            "Chọn nơi lưu tệp LaTeX (.tex)",
            str(default_target),
            "LaTeX (*.tex);;Tất cả (*.*)",
        )
        if not chosen:
            return
        target = Path(chosen)
        if target.suffix.lower() != ".tex":
            target = target.with_suffix(".tex")
        self.current_tex_path = target

        def _finish_save(snap_json: str) -> None:
            tex_text = self.editor.toPlainText()
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(tex_text, encoding="utf-8")
            if snap_json:
                try:
                    snap = json.loads(snap_json)
                    if isinstance(snap, dict):
                        snap["texHash"] = self._tex_hash(tex_text)
                        self._snapshot_path(target).write_text(
                            json.dumps(snap, ensure_ascii=False),
                            encoding="utf-8",
                        )
                except (OSError, json.JSONDecodeError):
                    pass
            self.notify_status.emit(f"✓ Đã lưu .tex & giữ toàn bộ định dạng: {target.name}", str(target))
            QMessageBox.information(
                self,
                "Đã lưu thành công",
                f"Đã lưu tệp LaTeX (kèm dữ liệu định dạng trang A4) tại:\n{target}",
            )

        if self._web_ready:
            self.webview.page().runJavaScript(
                "if (typeof syncAllToPython === 'function') syncAllToPython(); window.capturePreviewSnapshot();",
                _finish_save,
            )
        else:
            _finish_save("")

    def _save_tex_file(self) -> Path:
        """Lưu nhanh nội bộ trước khi chạy ACLI / xuất PDF / xuất PPTX."""
        out_dir = self._output_dir()
        target = self.current_tex_path or (out_dir / "de_thi_extest.tex")
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(self.editor.toPlainText(), encoding="utf-8")
        self.current_tex_path = target
        return target

    def _on_convert_to_latex(self) -> None:
        if not self.input_path:
            self._pick_input_file()
        if not self.input_path:
            return
        box = QMessageBox(self)
        box.setWindowTitle("Chọn loại tài liệu chuyển sang LaTeX")
        box.setText("Tệp đầu vào của bạn thuộc loại nào?")
        btn_exam = box.addButton("1. Đề thi / Đề cương Toán (gói ex_test)", QMessageBox.ButtonRole.AcceptRole)
        btn_doc = box.addButton("2. Văn bản / Kế hoạch / Báo cáo (giữ nguyên bố cục & bảng)", QMessageBox.ButtonRole.ActionRole)
        btn_cancel = box.addButton("Hủy", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(btn_exam)
        box.exec()
        clicked = box.clickedButton()
        if clicked == btn_cancel or clicked is None:
            return

        out_dir = self._output_dir()
        if clicked == btn_doc:
            in_p = Path(self.input_path)
            if in_p.is_file() and in_p.suffix.lower() == ".docx":
                # Chuyển trực tiếp .docx -> .tex cục bộ (< 0.5 giây, giữ đúng lề, độ rộng cột, ảnh, OMML, chữ đỏ!)
                out_tex = out_dir / f"{in_p.stem}.tex"
                try:
                    convert_docx_to_nd30_tex(in_p, out_tex)
                    self.current_tex_path = out_tex
                    self.editor.setPlainText(out_tex.read_text(encoding="utf-8"))
                    self.refresh_preview()
                    self.notify_status.emit(f"✓ Đã chuyển Word → LaTeX giữ sát bản gốc: {out_tex.name}", str(out_tex))
                    return
                except Exception as exc:
                    QMessageBox.warning(self, "Chuyển cục bộ gặp lỗi", f"Đang chuyển sang ACLI xử lý ({exc}).")
            elif in_p.is_file() and in_p.suffix.lower() == ".pdf":
                # Chuyển trực tiếp PDF văn bản -> .tex cục bộ (giữ bảng, độ rộng cột, đậm/nghiêng, ảnh); PDF scan tự chuyển ACLI
                out_tex = out_dir / f"{in_p.stem}.tex"
                try:
                    ok_pdf, msg_pdf = convert_pdf_to_nd30_tex(in_p, out_tex)
                    if ok_pdf:
                        self.current_tex_path = out_tex
                        self.editor.setPlainText(out_tex.read_text(encoding="utf-8"))
                        self.refresh_preview()
                        self.notify_status.emit(f"✓ {msg_pdf} → {out_tex.name}", str(out_tex))
                        return
                except Exception:
                    pass
            prompt = build_convert_to_doc_tex_prompt(input_path=self.input_path, output_dir=out_dir)
            self.request_run_tagged.emit(prompt, str(out_dir), "Chuyển văn bản sang LaTeX (giữ bố cục & bảng)", "convert_tex")
        else:
            prompt = build_convert_to_extest_prompt(
                input_path=self.input_path,
                output_dir=out_dir,
                teacher=self.cfg.get("exam_teacher", "Hoàng Tấn Thiên"),
                unit=self.cfg.get("exam_unit", "Trường THCS Trần Phú"),
                grade=self.cfg.get("exam_grade", "Khối 8"),
            )
            self.request_run_tagged.emit(prompt, str(out_dir), "Chuyển đề sang LaTeX (ex_test)", "convert_tex")

    def _on_de_tu_ma_tran(self) -> None:
        if not self.input_path:
            self._pick_input_file()
        if not self.input_path:
            return
        note, ok = QInputDialog.getText(
            self,
            "Tạo đề thi từ Ma trận / Bảng đặc tả",
            "Ghi chú thêm (VD: Toán 9 Cuối HK1, bỏ trống nếu làm đúng theo file ma trận):",
        )
        if not ok:
            return
        out_dir = self._output_dir()
        prompt = build_de_tu_ma_tran_prompt(
            input_path=self.input_path,
            output_dir=out_dir,
            teacher=self.cfg.get("exam_teacher", "Hoàng Tấn Thiên"),
            unit=self.cfg.get("exam_unit", "Trường THCS Trần Phú"),
            grade=self.cfg.get("exam_grade", "Khối 8"),
            extra_notes=note,
        )
        self.request_run_tagged.emit(prompt, str(out_dir), "Tạo đề từ Ma trận & Đặc tả", "convert_tex")

    def _on_de_tuong_tu(self) -> None:
        tex_path = self._save_tex_file()
        note, ok = QInputDialog.getText(
            self,
            "Tạo đề tương tự (Song sinh)",
            "Yêu cầu bổ sung (VD: đổi sang ngữ cảnh mua sách/quãng đường, giữ nguyên tính chia hết):",
        )
        if not ok:
            return
        out_dir = self._active_work_dir()
        prompt = build_de_tuong_tu_prompt(
            source_tex_path=tex_path,
            output_dir=out_dir,
            grade=self.cfg.get("exam_grade", "Khối 8"),
            extra_notes=note,
        )
        self.request_run_tagged.emit(prompt, str(out_dir), "Tạo đề tương tự (đổi số liệu, giữ cách giải)", "convert_tex")

    def _on_phieu_bai_tap(self) -> None:
        if not self.input_path:
            self._pick_input_file()
        if not self.input_path:
            return
        note, ok = QInputDialog.getText(
            self,
            "Tạo Phiếu bài tập (theo hợp đồng)",
            "Ghi chú thêm (VD: 4 bài tại lớp + 4 bài song sinh, lớp 8):",
        )
        if not ok:
            return
        out_dir = self._output_dir()
        prompt = build_phieu_bai_tap_extest_prompt(
            input_path=self.input_path,
            output_dir=out_dir,
            teacher=self.cfg.get("exam_teacher", "Hoàng Tấn Thiên"),
            unit=self.cfg.get("exam_unit", "Trường THCS Trần Phú"),
            grade=self.cfg.get("exam_grade", "Khối 8"),
            extra_notes=note,
        )
        self.request_run_tagged.emit(prompt, str(out_dir), "Tạo Phiếu bài tập (ex_test)", "convert_tex")

    def _on_tao_dap_an_toan_de(self) -> None:
        tex_path = self._save_tex_file()
        qs = parse_questions(self.editor.toPlainText())
        if not qs:
            QMessageBox.warning(self, "Chưa có đề thi", "Vui lòng mở hoặc chuyển một đề thi LaTeX trước.")
            return
        mc_count = sum(1 for q in qs if q.env == "ex")
        mc_mode = "detailed"
        if mc_count > 0:
            box = QMessageBox(self)
            box.setWindowTitle("Chọn dạng xuất đáp án Trắc nghiệm")
            box.setText(
                f"Đề thi có {mc_count} câu Trắc nghiệm. Bạn muốn xuất đáp án phần Trắc nghiệm theo dạng nào?"
            )
            btn_tbl = box.addButton("1. Xuất Bảng đáp án gọn (A/B/C/D)", QMessageBox.ButtonRole.AcceptRole)
            btn_det = box.addButton("2. Giải chi tiết từng câu Trắc nghiệm", QMessageBox.ButtonRole.ActionRole)
            btn_cancel = box.addButton("Hủy", QMessageBox.ButtonRole.RejectRole)
            box.setDefaultButton(btn_tbl)
            box.exec()
            clicked = box.clickedButton()
            if clicked == btn_cancel or clicked is None:
                return
            mc_mode = "table" if clicked == btn_tbl else "detailed"

        prompt = build_tao_dap_an_toan_de_prompt(
            source_tex_path=tex_path,
            grade=self.cfg.get("exam_grade", "Khối 8"),
            mc_mode=mc_mode,
        )
        mode_lbl = "bảng đáp án TN + giải TL" if mc_mode == "table" else "giải chi tiết toàn đề"
        self.request_run_tagged.emit(prompt, str(tex_path.parent), f"Tạo đáp án ({mode_lbl})", "convert_tex")

    def _on_chuan_hoa_nd30(self) -> None:
        raw_tex = self.editor.toPlainText()
        if not raw_tex.strip():
            QMessageBox.warning(self, "Chưa có nội dung", "Vui lòng mở hoặc chuyển một tệp văn bản sang LaTeX trước.")
            return

        box = QMessageBox(self)
        box.setWindowTitle("Chọn cách chuẩn hóa theo Nghị định 30/2020")
        box.setText("Thầy muốn chuẩn hóa văn bản này theo cách nào?")
        btn_ai = box.addButton("1. Chuẩn hóa & Rà soát bằng AI (ACLI + lọc sạch tự động)", QMessageBox.ButtonRole.AcceptRole)
        btn_fast = box.addButton("2. Chuẩn hóa nhanh tức thì (cục bộ, giữ 100% chữ)", QMessageBox.ButtonRole.ActionRole)
        btn_cancel = box.addButton("Hủy", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(btn_ai)
        box.exec()
        clicked = box.clickedButton()
        if clicked == btn_cancel or clicked is None:
            return

        if clicked == btn_ai:
            tex_path = self._save_tex_file()
            prompt = build_chuan_hoa_nd30_tex_prompt(tex_path)
            self.request_run_tagged.emit(
                prompt,
                str(tex_path.parent),
                "Chuẩn hóa & rà soát văn bản theo NĐ 30/2020 (ACLI)",
                "nd30_ai",
            )
            return

        new_tex, report = normalize_tex_nd30(raw_tex)
        if new_tex != raw_tex:
            self.editor.setPlainText(new_tex)
            self._save_tex_file()
            self.refresh_preview()
        lines = ["Đã chuẩn hóa nhanh theo Nghị định 30/2020/NĐ-CP (giữ 100% nội dung gốc):\n"]
        for c in report.changes:
            lines.append(f"• {c}")
        if report.warnings:
            lines.append("\nLưu ý cần kiểm tra:")
            for w in report.warnings:
                lines.append(f"⚠ {w}")
        self.notify_status.emit("✓ Đã chuẩn hóa nhanh theo Nghị định 30/2020", "")
        QMessageBox.information(self, "Chuẩn hóa Nghị định 30/2020", "\n".join(lines))

    def _on_tooltip_solve(self, q_index: int) -> None:
        questions = parse_questions(self.editor.toPlainText())
        target = next((q for q in questions if q.index == q_index), None)
        if not target:
            return
        self._pending_q_index = q_index
        work_dir = self._active_work_dir()
        prompt = build_solve_question_prompt(
            question_index=q_index,
            question_latex=target.body,
            grade=self.cfg.get("exam_grade", "Khối 8"),
            output_dir=work_dir,
        )
        self.request_run_tagged.emit(prompt, str(work_dir), f"Giải chi tiết Câu {q_index}", "solve_question")

    def _on_tooltip_draw(self, q_index: int) -> None:
        questions = parse_questions(self.editor.toPlainText())
        target = next((q for q in questions if q.index == q_index), None)
        if not target:
            return

        # Hỏi rõ người dùng muốn chèn hình ở đâu trước khi gọi ACLI vẽ hình
        box = QMessageBox(self)
        box.setWindowTitle(f"Chọn vị trí chèn hình — Câu {q_index}")
        box.setText(f"Bạn muốn chèn hình vẽ cho Câu {q_index} vào vị trí nào?")
        btn_here = box.addButton("1. Tại vị trí đang vẽ (trong đề bài)", QMessageBox.ButtonRole.AcceptRole)
        btn_ans = box.addButton("2. Đưa vào đáp án (cuối file)", QMessageBox.ButtonRole.ActionRole)
        btn_cancel = box.addButton("Hủy", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(btn_here)
        box.exec()

        clicked = box.clickedButton()
        if clicked == btn_cancel or clicked is None:
            return
        self._pending_draw_target = "solution" if clicked == btn_ans else "question"

        self._pending_q_index = q_index
        work_dir = self._active_work_dir()
        prompt = build_draw_geometry_prompt(
            question_index=q_index,
            question_latex=target.body,
            grade=self.cfg.get("exam_grade", "Khối 8"),
            output_dir=work_dir,
        )
        dest_txt = "đáp án cuối file" if self._pending_draw_target == "solution" else "đề bài"
        self.request_run_tagged.emit(prompt, str(work_dir), f"Vẽ hình Câu {q_index} ({dest_txt})", "draw_geometry")

    def handle_acli_result(self, tag: str, ok: bool, result_path: str, full_text: str) -> None:
        if tag == "regen_pptx":
            if ok and result_path and Path(result_path).is_file():
                box = QMessageBox(self)
                box.setWindowTitle("Xuất PowerPoint (ACLI) thành công")
                box.setText(f"AI đã tạo lại tệp PowerPoint theo yêu cầu bổ sung:\n{result_path}")
                btn_open = box.addButton("Mở PowerPoint ngay", QMessageBox.ButtonRole.AcceptRole)
                box.addButton("Đóng", QMessageBox.ButtonRole.RejectRole)
                box.exec()
                if box.clickedButton() == btn_open:
                    QDesktopServices.openUrl(QUrl.fromLocalFile(result_path))
            else:
                QMessageBox.warning(
                    self,
                    "Tạo lại PowerPoint chưa hoàn tất",
                    f"ACLI chưa tạo được file PPTX mới ({result_path or 'kiểm tra Nhật ký để xem chi tiết'}).",
                )
            return
        if not ok:
            return
        if tag in {"convert_tex", "nd30_ai"}:
            cand = Path(result_path) if result_path else (self.current_tex_path or (self._output_dir() / "de_thi_extest.tex"))
            if cand.is_file() and cand.suffix.lower() == ".tex":
                self.current_tex_path = cand
                txt = cand.read_text(encoding="utf-8", errors="replace")
                if tag == "nd30_ai":
                    txt, _rep = normalize_tex_nd30(txt)
                    cand.write_text(txt, encoding="utf-8")
                self.editor.setPlainText(txt)
                self.refresh_preview()
        elif tag == "solve_question":
            sol_text = ""
            if result_path and Path(result_path).is_file():
                sol_text = Path(result_path).read_text(encoding="utf-8", errors="replace").strip()
            if not sol_text:
                sol_text = full_text.strip()
            if sol_text and self._pending_q_index > 0:
                updated = upsert_solution_at_bottom(self.editor.toPlainText(), self._pending_q_index, sol_text)
                self.editor.setPlainText(updated)
                self._save_tex_file()
                self.refresh_preview()
        elif tag == "draw_geometry":
            work_dir = self._active_work_dir()
            expected = work_dir / "images" / f"hinh_cau_{self._pending_q_index}.png"
            cand = Path(result_path) if result_path else expected
            if not cand.is_file() and expected.is_file():
                cand = expected
            if cand.is_file() and self._pending_q_index > 0:
                # Đảm bảo file ảnh nằm đúng trong work_dir/images để Preview hiển thị ngay lập tức
                expected.parent.mkdir(parents=True, exist_ok=True)
                if cand.resolve() != expected.resolve():
                    shutil.copy2(cand, expected)
                rel = f"images/{expected.name}"
                if self._pending_draw_target == "solution":
                    updated = insert_figure_into_solution(self.editor.toPlainText(), self._pending_q_index, rel)
                else:
                    updated = insert_figure_into_question(self.editor.toPlainText(), self._pending_q_index, rel)
                self.editor.setPlainText(updated)
                self._save_tex_file()
                self.refresh_preview()
                QMessageBox.information(
                    self,
                    "Vẽ hình hoàn tất",
                    f"Đã vẽ và tự động chèn hình cho Câu {self._pending_q_index} vào "
                    f"{'đáp án cuối file' if self._pending_draw_target == 'solution' else 'đề bài'}!",
                )
            else:
                QMessageBox.warning(
                    self,
                    "Chưa thấy file hình vẽ",
                    f"ACLI chạy xong nhưng chưa thấy file hình tại:\n{expected}",
                )

    def _parse_geometry_margins_mm(self, tex: str) -> tuple[float, float, float, float]:
        """Đọc đúng lề (left, top, right, bottom) theo mm từ \\usepackage[...]{geometry}; mặc định NĐ 30 cho văn bản."""
        is_exam = "ex_test" in (tex or "") or "\\begin{ex}" in (tex or "")
        left, top, right, bottom = (15.0, 14.0, 15.0, 14.0) if is_exam else (30.0, 20.0, 15.0, 20.0)
        m = re.search(r"\\usepackage\s*\[([^\]]+)\]\s*\{geometry\}", tex or "")
        if m:
            opts = m.group(1)
            def _get_mm(key: str, default: float) -> float:
                km = re.search(rf"\b{key}\s*=\s*([0-9.]+)\s*(mm|cm)\b", opts, flags=re.IGNORECASE)
                if not km:
                    return default
                val = float(km.group(1))
                return val * 10.0 if km.group(2).lower() == "cm" else val
            left = _get_mm("left", left)
            top = _get_mm("top", top)
            right = _get_mm("right", right)
            bottom = _get_mm("bottom", bottom)
        return left, top, right, bottom

    def _on_margins_synced(self, top_mm: int, bot_mm: int, left_mm: int, right_mm: int) -> None:
        tex = self.editor.toPlainText()
        geom_line = f"\\usepackage[a4paper,top={top_mm}mm,bottom={bot_mm}mm,left={left_mm}mm,right={right_mm}mm]{{geometry}}"
        if re.search(r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{geometry\}", tex):
            new_tex = re.sub(
                r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{geometry\}",
                lambda _m: geom_line,
                tex,
                count=1,
            )
        elif "\\begin{document}" in tex:
            new_tex = tex.replace("\\begin{document}", geom_line + "\n\\begin{document}", 1)
        else:
            return
        if new_tex != tex:
            self._syncing_from_preview = True
            self.editor.setPlainText(new_tex)
            self._syncing_from_preview = False
            self.notify_status.emit(
                f"✓ Đã cập nhật lề geometry: Trên {top_mm}mm, Dưới {bot_mm}mm, Trái {left_mm}mm, Phải {right_mm}mm",
                "",
            )

    def _export_docx(self) -> None:
        tex_path = self._save_tex_file()
        default_docx = tex_path.with_suffix(".docx")
        chosen, _ = QFileDialog.getSaveFileName(
            self,
            "Chọn nơi lưu tệp Microsoft Word (.docx)",
            str(default_docx),
            "Microsoft Word (*.docx);;Tất cả (*.*)",
        )
        if not chosen:
            return
        out_docx = Path(chosen)
        if out_docx.suffix.lower() != ".docx":
            out_docx = out_docx.with_suffix(".docx")
        try:
            convert_tex_to_docx(self.editor.toPlainText(), out_docx, base_dir=tex_path.parent)
        except Exception as exc:
            QMessageBox.critical(self, "Lỗi xuất Word", str(exc))
            return
        self.notify_status.emit(f"✓ Đã xuất Word (.docx): {out_docx.name}", str(out_docx))
        box = QMessageBox(self)
        box.setWindowTitle("Xuất Word thành công")
        box.setText(f"Đã xuất tệp Microsoft Word tại:\n{out_docx}")
        btn_open = box.addButton("Mở file Word ngay", QMessageBox.ButtonRole.AcceptRole)
        box.addButton("Đóng", QMessageBox.ButtonRole.RejectRole)
        box.exec()
        if box.clickedButton() == btn_open:
            QDesktopServices.openUrl(QUrl.fromLocalFile(str(out_docx)))

    def _export_pdf(self) -> None:
        tex_path = self._save_tex_file()
        pdf_path = tex_path.with_suffix(".pdf")
        if find_latex_compiler():
            ok, _info = compile_tex_local(tex_path)
            if ok:
                self.notify_status.emit(f"✓ Đã biên dịch PDF bằng LaTeX: {pdf_path.name}", str(pdf_path))
                QMessageBox.information(self, "Xuất PDF thành công", f"Đã xuất PDF chuẩn LaTeX tại:\n{pdf_path}")
                return
        l_mm, t_mm, r_mm, b_mm = self._parse_geometry_margins_mm(self.editor.toPlainText())
        layout = QPageLayout(
            QPageSize(QPageSize.PageSizeId.A4),
            QPageLayout.Orientation.Portrait,
            QMarginsF(l_mm, t_mm, r_mm, b_mm),
            QPageLayout.Unit.Millimeter,
        )
        if self._web_ready:
            self.webview.page().runJavaScript(
                "window.prepareForPrint && window.prepareForPrint();",
                lambda _res: self.webview.page().printToPdf(str(pdf_path), layout),
            )
        else:
            self.webview.page().printToPdf(str(pdf_path), layout)

    def _on_pdf_printed(self, file_path: str, success: bool) -> None:
        if not success or not file_path:
            QMessageBox.warning(self, "Lỗi xuất PDF", "Không thể xuất tệp PDF. Vui lòng thử lại.")
            return
        pdf_p = Path(file_path)
        if self.cfg.get("page_num_enabled", True):
            try:
                stamp_pdf_page_numbers(
                    pdf_p,
                    enabled=True,
                    position=self.cfg.get("page_num_position", "top"),
                    start_page=int(self.cfg.get("page_num_start", 2)),
                    fmt=self.cfg.get("page_num_format", "number"),
                )
            except Exception as exc:
                self.notify_status.emit(f"⚠ Xuất PDF xong nhưng lỗi đóng số trang: {exc}", str(pdf_p))
        self.notify_status.emit(f"✓ Đã xuất PDF A4: {pdf_p.name}", str(pdf_p))
        QMessageBox.information(self, "Xuất PDF thành công", f"Đã xuất file PDF A4 tại:\n{pdf_p}")

    def _export_pptx_local(self, mode: str, theme: str) -> None:
        tex_path = self._save_tex_file()
        out_pptx = tex_path.with_name(f"{tex_path.stem}_{mode}_{theme}.pptx")
        try:
            generate_pptx_from_tex(
                tex_content=self.editor.toPlainText(),
                base_dir=tex_path.parent,
                output_pptx=out_pptx,
                teacher=self.cfg.get("exam_teacher", "Hoàng Tấn Thiên"),
                unit=self.cfg.get("exam_unit", "Trường THCS Trần Phú"),
                grade=self.cfg.get("exam_grade", "Khối 8"),
                mode=mode,
                theme_key=theme,
            )
        except Exception as exc:
            QMessageBox.critical(self, "Lỗi xuất PPTX", str(exc))
            return
        self.notify_status.emit(f"✓ Đã xuất PPTX ({THEMES[theme].name}): {out_pptx.name}", str(out_pptx))
        QMessageBox.information(self, "Xuất PowerPoint thành công", f"Đã tạo file PowerPoint tại:\n{out_pptx}")

    def _regenerate_pptx_ai(self, mode: str, theme: str, extra: str) -> None:
        tex_path = self._save_tex_file()
        out_pptx = tex_path.with_name(f"{tex_path.stem}_{mode}_ACLI.pptx")
        prompt = build_ai_pptx_prompt(
            tex_path=tex_path,
            output_pptx=out_pptx,
            teacher=self.cfg.get("exam_teacher", "Hoàng Tấn Thiên"),
            unit=self.cfg.get("exam_unit", "Trường THCS Trần Phú"),
            grade=self.cfg.get("exam_grade", "Khối 8"),
            mode_label=PPT_MODES.get(mode, mode),
            theme_name=THEMES[theme].name,
            extra_request=extra,
        )
        self.request_run_tagged.emit(prompt, str(out_pptx.parent), "Tạo lại PPTX theo yêu cầu (ACLI)", "regen_pptx")
