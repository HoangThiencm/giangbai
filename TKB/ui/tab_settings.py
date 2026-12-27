"""Trang Cài đặt (Setting) tập trung: Đơn vị/Năm học/Học kỳ · 5 Mẫu Giao diện · Tài khoản ACLI · Sao lưu."""

from __future__ import annotations

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtWidgets import (
    QApplication,
    QCheckBox,
    QComboBox,
    QFormLayout,
    QFrame,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QTabWidget,
    QTextEdit,
    QVBoxLayout,
    QWidget,
)

from core.ai_runner import (
    check_agy_status,
    fetch_agy_usage,
    find_agy,
    logout_agy,
    open_agy_install,
    open_agy_login,
    switch_agy_account,
)
from core.database import DB_PATH, ensure_year
from core.license import current_license, get_machine_id, is_licensed
from core.models import TkbProject
from core.storage import load_settings, save_settings
from core.updater import (
    APP_NAME,
    APP_VERSION,
    DEFAULT_UPDATE_URL,
    GITHUB_RELEASE_URL,
    check_for_update,
    download_and_extract_update,
    launch_apply_update_script,
)
from ui.theme import THEME_CHOICES, normalize_theme_name

_DETACHED_THREADS: list[QThread] = []


class _UpdateCheckWorker(QThread):
    finished_info = Signal(dict)

    def __init__(self, url: str, parent=None) -> None:
        super().__init__(parent)
        self.url = url

    def run(self) -> None:
        info = check_for_update(self.url, current_version=APP_VERSION, timeout=10.0)
        self.finished_info.emit(info)


class _UpdateDownloadWorker(QThread):
    progress = Signal(int, str)
    finished_dl = Signal(bool, str, str)  # ok, payload_dir_str, msg

    def __init__(self, url: str, sha256: str = "", parent=None) -> None:
        super().__init__(parent)
        self.url = url
        self.sha256 = sha256

    def run(self) -> None:
        ok, payload_dir, msg = download_and_extract_update(
            self.url,
            expected_sha256=self.sha256,
            progress_cb=lambda pct, txt: self.progress.emit(pct, txt),
        )
        self.finished_dl.emit(ok, str(payload_dir) if payload_dir else "", msg)


class _SettingsAcliWorker(QThread):
    loaded = Signal(bool, bool, str, list, bool, list, str)

    def run(self) -> None:
        installed, logged_in, email_or_detail, models = check_agy_status(timeout=30.0)
        if installed and logged_in:
            u_ok, u_rows, u_err = fetch_agy_usage(timeout=20.0)
        else:
            u_ok, u_rows, u_err = False, [], ""
        self.loaded.emit(installed, logged_in, email_or_detail, models, u_ok, u_rows, u_err)


class TabSettings(QWidget):
    """Trang Setting tập trung theo yêu cầu: Đơn vị · Năm học · Học kỳ · 5 Giao diện · ACLI · Sao lưu."""

    project_changed = Signal()
    theme_selected = Signal(str)
    request_open_file = Signal()
    request_save_file = Signal()
    request_load_demo = Signal(str)
    request_open_batches = Signal()
    request_open_license = Signal()

    def __init__(self, project: TkbProject, current_theme: str = "navy_default", parent=None) -> None:
        super().__init__(parent)
        self.project = project
        self._current_theme = normalize_theme_name(current_theme)
        self._loading = False
        self._acli_worker: _SettingsAcliWorker | None = None
        self._acli_loaded_once = False
        self._upd_check_worker: _UpdateCheckWorker | None = None
        self._upd_dl_worker: _UpdateDownloadWorker | None = None
        self._last_update_info: dict = {}
        self._build_ui()
        self.load_from_project(project)

    def _build_ui(self) -> None:
        outer = QVBoxLayout(self)
        outer.setContentsMargins(16, 12, 16, 12)
        outer.setSpacing(10)

        self.tabs = QTabWidget()
        self.tabs.addTab(self._build_unit_tab(), "🏫 Đơn vị · Năm học · Học kỳ")
        self.tabs.addTab(self._build_theme_tab(), "🎨 5 Mẫu Giao diện")
        self.tabs.addTab(self._build_acli_tab(), "🔑 Tài khoản & Hạn mức ACLI")
        self.tabs.addTab(self._build_backup_tab(), "📂 CSDL · Sao lưu · Dữ liệu mẫu")
        self.tabs.addTab(self._build_update_tab(), f"🔐 Bản quyền · Cập nhật (v{APP_VERSION})")
        self.tabs.currentChanged.connect(self._on_tab_changed)
        outer.addWidget(self.tabs, 1)

    # ------------------------------------------------------------------
    # 1. Đơn vị, Năm học, Học kỳ
    # ------------------------------------------------------------------
    def _build_unit_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(14)

        box = QGroupBox("Khai báo Đơn vị, Năm học, Học kỳ & Đợt hiện tại")
        fl = QFormLayout(box)
        fl.setSpacing(10)
        fl.setContentsMargins(18, 22, 18, 18)

        self.ed_gov = QLineEdit()
        self.ed_gov.setPlaceholderText("VD: UBND XÃ / PHÒNG GIÁO DỤC VÀ ĐÀO TẠO...")
        self.ed_school = QLineEdit()
        self.ed_school.setPlaceholderText("VD: Trường THCS Trần Phú")
        self.ed_principal = QLineEdit()
        self.ed_principal.setPlaceholderText("Họ tên Hiệu trưởng (in trên bản Word / Excel)")
        self.cb_level = QComboBox()
        self.cb_level.addItems(["THCS", "THPT", "TieuHoc"])

        self.ed_year = QLineEdit()
        self.ed_year.setPlaceholderText("VD: 2026 - 2027")
        self.cb_semester = QComboBox()
        self.cb_semester.addItems(["Học kỳ I", "Học kỳ II", "Cả năm", "Hè / Bồi dưỡng"])
        self.ed_batch = QLineEdit()
        self.ed_batch.setPlaceholderText("VD: Học kỳ I - Số 16 (2 Điểm trường)")
        self.ed_eff = QLineEdit()
        self.ed_eff.setPlaceholderText("VD: 21/12/2026")

        fl.addRow("Đơn vị chủ quản (Phòng/Sở GD):", self.ed_gov)
        fl.addRow("Tên Trường / Đơn vị:", self.ed_school)
        fl.addRow("Hiệu trưởng:", self.ed_principal)
        fl.addRow("Cấp học:", self.cb_level)
        fl.addRow("Năm học:", self.ed_year)
        fl.addRow("Học kỳ:", self.cb_semester)
        fl.addRow("Tên Đợt xếp hiện tại:", self.ed_batch)
        fl.addRow("Áp dụng từ ngày:", self.ed_eff)
        lay.addWidget(box)

        row = QHBoxLayout()
        btn_save = QPushButton("💾 Lưu thông tin Đơn vị & Năm học")
        btn_save.setProperty("class", "primary")
        btn_save.setFixedHeight(36)
        btn_save.clicked.connect(self._save_unit_fields)
        row.addWidget(btn_save)

        btn_batches = QPushButton("🗂 Mở Quản lý Đợt xếp (Thêm · Sửa · Khóa · Xóa)")
        btn_batches.setFixedHeight(36)
        btn_batches.clicked.connect(self.request_open_batches.emit)
        row.addWidget(btn_batches)
        row.addStretch(1)
        lay.addLayout(row)
        lay.addStretch(1)
        return w

    # ------------------------------------------------------------------
    # 2. 5 Mẫu Giao diện (đồng bộ với Trợ lý Hoàng Thiên)
    # ------------------------------------------------------------------
    def _build_theme_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(14)

        lbl = QLabel("Chọn 1 trong 5 mẫu giao diện chuẩn (áp dụng tức thì toàn ứng dụng, tự lưu cho lần mở sau):")
        lbl.setStyleSheet("font-weight: 700; font-size: 13.5px;")
        lay.addWidget(lbl)

        grid = QGridLayout()
        grid.setSpacing(14)

        theme_meta = [
            ("navy_default", "🌊", "Navy Studio (Mặc định)", "Thanh Navi xanh Navy đậm, nền sáng sạch, nút xanh dương hiện đại.", "#0F172A", "#2563EB"),
            ("aurora_glass", "✨", "Aurora Glass (Pha lê)", "Tông tím chàm dịu kết hợp nền pha lê sáng tinh tế, hiện đại.", "#1E1B4B", "#6366F1"),
            ("emerald_academic", "🌿", "Ngọc Bích Sư phạm", "Xanh ngọc bích học đường dịu mắt, tương phản rõ khi xem bảng TKB.", "#063730", "#0F766E"),
            ("warm_paper", "📜", "Giấy Kem Cổ điển", "Nền giấy kem ấm áp chống chói, ngồi xếp lịch lâu không mỏi mắt.", "#292524", "#B45309"),
            ("midnight_pro", "🌙", "Midnight Dark (Tối)", "Giao diện tối toàn phần sang trọng, dịu mắt khi làm việc buổi tối.", "#020617", "#14B8A6"),
        ]
        self._theme_buttons: dict[str, QPushButton] = {}
        for idx, (key, ico, title, desc, c1, c2) in enumerate(theme_meta):
            card = QFrame()
            card.setProperty("class", "flashCard")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(16, 14, 16, 14)
            cl.setSpacing(8)

            top = QHBoxLayout()
            sw = QLabel(f"  {ico}  ")
            sw.setStyleSheet(
                f"background: qlineargradient(x1:0,y1:0,x2:1,y2:0, stop:0 {c1}, stop:1 {c2});"
                "color: #FFFFFF; border-radius: 8px; padding: 6px; font-size: 16px;"
            )
            top.addWidget(sw)
            lbl_t = QLabel(title)
            lbl_t.setProperty("class", "cardTitle")
            top.addWidget(lbl_t, 1)
            cl.addLayout(top)

            lbl_d = QLabel(desc)
            lbl_d.setProperty("class", "cardDesc")
            lbl_d.setWordWrap(True)
            cl.addWidget(lbl_d, 1)

            btn = QPushButton("Áp dụng giao diện này")
            btn.clicked.connect(lambda _c=False, k=key: self._pick_theme(k))
            self._theme_buttons[key] = btn
            cl.addWidget(btn)

            grid.addWidget(card, idx // 3, idx % 3)

        lay.addLayout(grid)
        lay.addStretch(1)
        self.set_current_theme(self._current_theme)
        return w

    def set_current_theme(self, theme_name: str) -> None:
        self._current_theme = normalize_theme_name(theme_name)
        for k, btn in self._theme_buttons.items():
            if k == self._current_theme:
                btn.setText("✅ Đang sử dụng")
                btn.setProperty("class", "primary")
            else:
                btn.setText("Áp dụng giao diện này")
                btn.setProperty("class", "")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _pick_theme(self, key: str) -> None:
        self.set_current_theme(key)
        self.theme_selected.emit(key)

    # ------------------------------------------------------------------
    # 3. Tài khoản & Hạn mức ACLI (đưa từ ngoài vào Setting)
    # ------------------------------------------------------------------
    def _build_acli_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(16, 14, 16, 14)
        lay.setSpacing(10)

        card_acc = QFrame()
        card_acc.setProperty("class", "card")
        al = QVBoxLayout(card_acc)
        al.setContentsMargins(14, 12, 14, 12)
        al.setSpacing(8)

        row1 = QHBoxLayout()
        self.lbl_acli_status = QLabel("Bấm 'Làm mới' để kiểm tra Email, Model & Hạn mức ACLI.")
        self.lbl_acli_status.setStyleSheet("font-size: 14px; font-weight: 700;")
        row1.addWidget(self.lbl_acli_status, 1)

        self.btn_acli_refresh = QPushButton("🔄 Làm mới trạng thái & Quota")
        self.btn_acli_refresh.setProperty("class", "primary")
        self.btn_acli_refresh.clicked.connect(self.refresh_acli)
        row1.addWidget(self.btn_acli_refresh)
        al.addLayout(row1)

        self.lbl_acli_path = QLabel(f"Đường dẫn agy.exe: {find_agy() or 'Chưa tìm thấy'}")
        self.lbl_acli_path.setProperty("class", "muted")
        al.addWidget(self.lbl_acli_path)

        btn_row = QHBoxLayout()
        b_login = QPushButton("🔐 Đăng nhập (agy login)")
        b_login.clicked.connect(self._do_acli_login)
        b_switch = QPushButton("🔄 Đổi tài khoản")
        b_switch.clicked.connect(self._do_acli_switch)
        b_logout = QPushButton("🚪 Đăng xuất")
        b_logout.setProperty("class", "danger")
        b_logout.clicked.connect(self._do_acli_logout)
        b_inst = QPushButton("⬇ Cài đặt agy.exe")
        b_inst.clicked.connect(self._do_acli_install)
        for b in (b_login, b_switch, b_logout, b_inst):
            btn_row.addWidget(b)
        btn_row.addStretch(1)
        al.addLayout(btn_row)
        lay.addWidget(card_acc)

        lbl_q = QLabel("📊 Hạn mức sử dụng (Quota 5 giờ & Tuần — giờ Việt Nam UTC+7)")
        lbl_q.setStyleSheet("font-weight: 700;")
        lay.addWidget(lbl_q)

        self.tbl_usage = QTableWidget(0, 4)
        self.tbl_usage.setHorizontalHeaderLabels(["Nhóm Model", "Loại hạn mức", "Còn lại", "Thời điểm hồi lại (VN)"])
        self.tbl_usage.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tbl_usage.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_usage.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeMode.Fixed)
        self.tbl_usage.setColumnWidth(2, 180)
        self.tbl_usage.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeMode.ResizeToContents)
        self.tbl_usage.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tbl_usage.setMaximumHeight(180)
        lay.addWidget(self.tbl_usage)

        lbl_m = QLabel("🤖 Danh sách Model khả dụng")
        lbl_m.setStyleSheet("font-weight: 700;")
        lay.addWidget(lbl_m)

        self.tbl_models = QTableWidget(0, 2)
        self.tbl_models.setHorizontalHeaderLabels(["Mã Model (ID)", "Tên hiển thị"])
        self.tbl_models.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.tbl_models.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        self.tbl_models.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        lay.addWidget(self.tbl_models, 1)
        return w

    def _on_tab_changed(self, idx: int) -> None:
        if idx == 2 and not self._acli_loaded_once:
            self._acli_loaded_once = True
            self.refresh_acli()

    def refresh_acli(self) -> None:
        if self._acli_worker and self._acli_worker.isRunning():
            return
        self.btn_acli_refresh.setEnabled(False)
        self.lbl_acli_status.setText("⏳ Đang tải thông tin Email, Model & Hạn mức ACLI...")
        self.lbl_acli_path.setText(f"Đường dẫn agy.exe: {find_agy() or 'Chưa tìm thấy'}")
        self._acli_worker = _SettingsAcliWorker(self)
        self._acli_worker.loaded.connect(self._on_acli_loaded)
        self._acli_worker.start()

    def _on_acli_loaded(self, installed, logged_in, email_or_detail, models, u_ok, u_rows, u_err) -> None:
        self.btn_acli_refresh.setEnabled(True)
        if not installed:
            self.lbl_acli_status.setText("❌ Chưa cài đặt Antigravity CLI (agy.exe)")
            self.tbl_usage.setRowCount(0)
            self.tbl_models.setRowCount(0)
            return
        if not logged_in:
            self.lbl_acli_status.setText(f"⚠️ Chưa đăng nhập ACLI ({email_or_detail[:80]})")
            self.tbl_usage.setRowCount(0)
            self.tbl_models.setRowCount(0)
            return
        self.lbl_acli_status.setText(f"✅ Đang đăng nhập: {email_or_detail}  ·  {len(models)} model khả dụng")
        self.tbl_usage.setRowCount(len(u_rows))
        for r, row in enumerate(u_rows):
            self.tbl_usage.setRowHeight(r, 32)
            self.tbl_usage.setItem(r, 0, QTableWidgetItem(str(row.get("group", ""))))
            it1 = QTableWidgetItem(str(row.get("limit_type", "")))
            it1.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_usage.setItem(r, 1, it1)
            rem = int(row.get("remaining", 0))
            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(rem)
            bar.setFormat(f"{rem}% còn lại")
            chunk_color = "#10B981" if rem >= 50 else ("#F59E0B" if rem >= 20 else "#EF4444")
            bar.setStyleSheet(
                f"QProgressBar {{ border: 1px solid #CBD5E1; border-radius: 6px; text-align: center; height: 22px; }}"
                f"QProgressBar::chunk {{ background: {chunk_color}; border-radius: 5px; }}"
            )
            self.tbl_usage.setCellWidget(r, 2, bar)
            it3 = QTableWidgetItem(str(row.get("reset_vn", "") or row.get("reset_iso", "")))
            it3.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tbl_usage.setItem(r, 3, it3)

        self.tbl_models.setRowCount(len(models))
        for r, (mid, dname) in enumerate(models):
            self.tbl_models.setItem(r, 0, QTableWidgetItem(str(mid)))
            self.tbl_models.setItem(r, 1, QTableWidgetItem(str(dname)))

    def _do_acli_login(self) -> None:
        ok, msg = open_agy_login()
        QMessageBox.information(self, "Đăng nhập ACLI", msg) if ok else QMessageBox.warning(self, "Đăng nhập ACLI", msg)

    def _do_acli_switch(self) -> None:
        ok, msg = switch_agy_account()
        QMessageBox.information(self, "Đổi tài khoản ACLI", msg) if ok else QMessageBox.warning(self, "Đổi tài khoản ACLI", msg)

    def _do_acli_logout(self) -> None:
        ok, msg = logout_agy()
        QMessageBox.information(self, "Đăng xuất ACLI", msg or "Đã đăng xuất.") if ok else QMessageBox.warning(self, "Đăng xuất ACLI", msg)
        self.refresh_acli()

    def _do_acli_install(self) -> None:
        open_agy_install()
        QMessageBox.information(self, "Cài đặt ACLI", "Đã mở PowerShell cài đặt agy.exe.")

    # ------------------------------------------------------------------
    # 4. CSDL, Sao lưu & Dữ liệu mẫu
    # ------------------------------------------------------------------
    def _build_backup_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(14)

        b1 = QGroupBox("Tệp dự án & CSDL SQLite")
        l1 = QVBoxLayout(b1)
        l1.addWidget(QLabel(f"Đường dẫn CSDL SQLite nội bộ: {DB_PATH}"))
        r1 = QHBoxLayout()
        btn_open = QPushButton("📂 Mở tệp dự án (.tkb.json)")
        btn_open.clicked.connect(self.request_open_file.emit)
        btn_save = QPushButton("💾 Xuất sao lưu tệp (.tkb.json)")
        btn_save.clicked.connect(self.request_save_file.emit)
        btn_db = QPushButton("🗂 Quản lý Đợt & Năm học (CSDL)")
        btn_db.setProperty("class", "primary")
        btn_db.clicked.connect(self.request_open_batches.emit)
        r1.addWidget(btn_open)
        r1.addWidget(btn_save)
        r1.addWidget(btn_db)
        r1.addStretch(1)
        l1.addLayout(r1)
        lay.addWidget(b1)

        b2 = QGroupBox("Nạp dữ liệu mẫu / Tạo dự án mới")
        l2 = QGridLayout(b2)
        l2.setSpacing(8)
        demos = [
            ("🏫 Bộ thật THCS Trần Phú (25 lớp · 2 điểm)", "tranphu"),
            ("📍 Demo 2 buổi · 2 phân hiệu (12 lớp)", "two_sessions_branch_12"),
            ("🏫 Demo 2 ca · 1 cơ sở (16 lớp)", "two_shifts_16"),
            ("🏫 Demo 30 lớp CT2018", "large_30"),
            ("✨ Dự án trắng mới", "blank"),
        ]
        for idx_d, (lbl, key) in enumerate(demos):
            btn = QPushButton(lbl)
            btn.clicked.connect(lambda _c=False, k=key: self.request_load_demo.emit(k))
            l2.addWidget(btn, idx_d // 3, idx_d % 3)
        lay.addWidget(b2)
        lay.addStretch(1)
        return w

    # ------------------------------------------------------------------
    # 5. Tự động Cập nhật Online (Auto Update — Version 1.0)
    # ------------------------------------------------------------------
    def _build_update_tab(self) -> QWidget:
        w = QWidget()
        lay = QVBoxLayout(w)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(12)

        # Khối Bản quyền (Online hoangthiencm.id.vn + Offline Ed25519)
        lic_box = QGroupBox("🔐 Kích hoạt Bản quyền (Online hoangthiencm.id.vn · Offline dự phòng Ed25519)")
        lic_l = QHBoxLayout(lic_box)
        self.lbl_lic_info = QLabel("")
        self.lbl_lic_info.setWordWrap(True)
        self.lbl_lic_info.setStyleSheet("font-weight: 700;")
        lic_l.addWidget(self.lbl_lic_info, 1)
        btn_lic = QPushButton("🔐 Mở hộp thoại Kích hoạt / Xem bản quyền")
        btn_lic.setProperty("class", "primary")
        btn_lic.setFixedHeight(36)
        btn_lic.clicked.connect(self.request_open_license.emit)
        lic_l.addWidget(btn_lic)
        lay.addWidget(lic_box)
        self.refresh_license_info()

        st = load_settings()
        box = QGroupBox(f"Phiên bản & Tự động cập nhật — {APP_NAME} v{APP_VERSION}")
        bl = QVBoxLayout(box)
        bl.setSpacing(10)

        self.lbl_upd_ver = QLabel(f"📌 Phiên bản đang cài đặt: v{APP_VERSION}  (dữ liệu CSDL tkb_database.db được bảo vệ 100% khi nâng cấp)")
        self.lbl_upd_ver.setStyleSheet("font-size: 14px; font-weight: 700;")
        bl.addWidget(self.lbl_upd_ver)

        self.chk_auto_update = QCheckBox("Tự động kiểm tra bản cập nhật mới mỗi khi mở ứng dụng")
        self.chk_auto_update.setChecked(bool(st.get("auto_check_update", True)))
        self.chk_auto_update.toggled.connect(self._save_update_settings)
        bl.addWidget(self.chk_auto_update)

        url_row = QHBoxLayout()
        url_row.addWidget(QLabel("Nguồn cập nhật:"))
        self.ed_update_url = QLineEdit(str(st.get("update_url") or DEFAULT_UPDATE_URL))
        self.ed_update_url.textChanged.connect(self._save_update_settings)
        url_row.addWidget(self.ed_update_url, 1)
        b_host = QPushButton("🌐 Hosting")
        b_host.clicked.connect(lambda: self.ed_update_url.setText(DEFAULT_UPDATE_URL))
        b_gh = QPushButton("🐙 GitHub")
        b_gh.clicked.connect(lambda: self.ed_update_url.setText(GITHUB_RELEASE_URL))
        url_row.addWidget(b_host)
        url_row.addWidget(b_gh)
        bl.addLayout(url_row)

        act_row = QHBoxLayout()
        self.btn_check_upd = QPushButton("🔍 Kiểm tra cập nhật ngay")
        self.btn_check_upd.setProperty("class", "primary")
        self.btn_check_upd.setFixedHeight(36)
        self.btn_check_upd.clicked.connect(self.check_update_now)
        act_row.addWidget(self.btn_check_upd)

        self.btn_install_upd = QPushButton("⬇ Tải & Cài đặt bản mới")
        self.btn_install_upd.setProperty("class", "accent")
        self.btn_install_upd.setFixedHeight(36)
        self.btn_install_upd.setEnabled(False)
        self.btn_install_upd.clicked.connect(self._download_and_apply_update)
        act_row.addWidget(self.btn_install_upd)
        act_row.addStretch(1)
        bl.addLayout(act_row)

        self.lbl_upd_status = QLabel("Bấm 'Kiểm tra cập nhật ngay' để kiểm tra phiên bản mới từ máy chủ.")
        self.lbl_upd_status.setWordWrap(True)
        bl.addWidget(self.lbl_upd_status)

        self.pb_update = QProgressBar()
        self.pb_update.setRange(0, 100)
        self.pb_update.setValue(0)
        self.pb_update.setVisible(False)
        bl.addWidget(self.pb_update)

        self.txt_changelog = QTextEdit()
        self.txt_changelog.setReadOnly(True)
        self.txt_changelog.setPlaceholderText("Nội dung thay đổi của bản cập nhật mới sẽ hiển thị tại đây...")
        bl.addWidget(self.txt_changelog, 1)

        lay.addWidget(box, 1)
        return w

    def refresh_license_info(self) -> None:
        if not hasattr(self, "lbl_lic_info"):
            return
        licensed, email = is_licensed()
        mid = get_machine_id()
        cur = current_license() or {}
        mode_lbl = "Offline" if cur.get("mode") == "offline" else "Online"
        if licensed:
            self.lbl_lic_info.setText(f"✅ Đã kích hoạt ({mode_lbl}) · Email: {email} · Mã máy: {mid}")
            self.lbl_lic_info.setStyleSheet("font-weight: 700; color: #15803d;")
        else:
            self.lbl_lic_info.setText(f"🔒 Chưa kích hoạt · Mã máy: {mid} · Liên hệ thầy Hoàng Tấn Thiên (Zalo: 0984410912)")
            self.lbl_lic_info.setStyleSheet("font-weight: 700; color: #b45309;")

    def _save_update_settings(self) -> None:
        st = load_settings()
        st["auto_check_update"] = self.chk_auto_update.isChecked()
        st["update_url"] = self.ed_update_url.text().strip() or DEFAULT_UPDATE_URL
        save_settings(st)

    def check_update_now(self) -> None:
        if self._upd_check_worker and self._upd_check_worker.isRunning():
            return
        self.btn_check_upd.setEnabled(False)
        self.btn_install_upd.setEnabled(False)
        self.lbl_upd_status.setText("⏳ Đang kết nối máy chủ kiểm tra phiên bản mới...")
        self._upd_check_worker = _UpdateCheckWorker(self.ed_update_url.text().strip() or DEFAULT_UPDATE_URL, self)
        self._upd_check_worker.finished_info.connect(self._on_update_checked)
        self._upd_check_worker.start()

    def _on_update_checked(self, info: dict) -> None:
        self.btn_check_upd.setEnabled(True)
        self._last_update_info = dict(info)
        if not info.get("ok"):
            self.lbl_upd_status.setText(f"⚠️ {info.get('error', 'Không kiểm tra được cập nhật.')}")
            return
        latest = info.get("latest_version", "")
        if info.get("has_update"):
            self.lbl_upd_status.setText(f"🎉 Đã có bản mới v{latest} (hiện tại v{APP_VERSION}) — ngày {info.get('release_date', '')}!")
            self.txt_changelog.setPlainText(str(info.get("changelog") or "(Không có mô tả chi tiết)"))
            self.btn_install_upd.setEnabled(bool(info.get("download_url")))
        else:
            self.lbl_upd_status.setText(f"✅ Bạn đang dùng phiên bản mới nhất (v{APP_VERSION}).")
            if info.get("changelog"):
                self.txt_changelog.setPlainText(str(info.get("changelog")))

    def _download_and_apply_update(self) -> None:
        dl_url = str(self._last_update_info.get("download_url") or "")
        sha = str(self._last_update_info.get("sha256") or "")
        if not dl_url or (self._upd_dl_worker and self._upd_dl_worker.isRunning()):
            return
        self.btn_install_upd.setEnabled(False)
        self.btn_check_upd.setEnabled(False)
        self.pb_update.setVisible(True)
        self.pb_update.setValue(5)
        self._upd_dl_worker = _UpdateDownloadWorker(dl_url, sha, self)
        self._upd_dl_worker.progress.connect(self._on_update_dl_progress)
        self._upd_dl_worker.finished_dl.connect(self._on_update_dl_done)
        self._upd_dl_worker.start()

    def _on_update_dl_progress(self, pct: int, text: str) -> None:
        self.pb_update.setValue(pct)
        self.lbl_upd_status.setText(text)

    def _on_update_dl_done(self, ok: bool, payload_dir_str: str, msg: str) -> None:
        self.btn_check_upd.setEnabled(True)
        if not ok or not payload_dir_str:
            self.btn_install_upd.setEnabled(True)
            self.lbl_upd_status.setText(f"❌ {msg}")
            QMessageBox.warning(self, "Lỗi tải bản cập nhật", msg)
            return
        from pathlib import Path
        ans = QMessageBox.question(
            self,
            "Sẵn sàng cài đặt bản mới",
            f"Đã tải và kiểm tra toàn vẹn bản v{self._last_update_info.get('latest_version', '')}.\n"
            "Ứng dụng sẽ đóng tạm vài giây để chép bản mới (giữ nguyên 100% CSDL của bạn) rồi tự mở lại.\n\n"
            "Tiến hành cài đặt ngay?",
        )
        if ans == QMessageBox.StandardButton.Yes:
            ok_run, run_msg = launch_apply_update_script(Path(payload_dir_str))
            if ok_run:
                QApplication.quit()
            else:
                QMessageBox.information(self, "Thông báo", run_msg)

    def load_from_project(self, project: TkbProject) -> None:
        self.project = project
        self._loading = True
        sc = project.school
        self.ed_gov.setText(getattr(sc, "governing_body", ""))
        self.ed_school.setText(sc.school_name)
        self.ed_principal.setText(sc.principal_name)
        idx_l = self.cb_level.findText(sc.education_level)
        self.cb_level.setCurrentIndex(max(0, idx_l))
        self.ed_year.setText(sc.school_year)
        idx_s = self.cb_semester.findText(getattr(sc, "semester", "Học kỳ I"))
        self.cb_semester.setCurrentIndex(max(0, idx_s))
        self.ed_batch.setText(sc.batch_name)
        self.ed_eff.setText(sc.effective_date)
        self._loading = False

    def _save_unit_fields(self) -> None:
        if self._loading:
            return
        sc = self.project.school
        sc.governing_body = self.ed_gov.text().strip()
        sc.school_name = self.ed_school.text().strip() or "Trường THCS"
        sc.principal_name = self.ed_principal.text().strip()
        sc.education_level = self.cb_level.currentText()
        sc.school_year = self.ed_year.text().strip() or "2026 - 2027"
        sc.semester = self.cb_semester.currentText()
        sc.batch_name = self.ed_batch.text().strip() or "Học kỳ I - Đợt 1"
        sc.effective_date = self.ed_eff.text().strip()
        ensure_year(sc.school_year)
        self.project_changed.emit()
        QMessageBox.information(self, "Đã lưu cài đặt", f"Đã lưu thông tin đơn vị «{sc.school_name}» ({sc.school_year} · {sc.semester}).")

    def detach_workers(self) -> None:
        for attr in ("_acli_worker", "_upd_check_worker", "_upd_dl_worker"):
            w = getattr(self, attr, None)
            if w and w.isRunning():
                try:
                    w.disconnect()
                except Exception:
                    pass
                w.setParent(None)
                _DETACHED_THREADS.append(w)
                w.finished.connect(lambda _w=w: _DETACHED_THREADS.remove(_w) if _w in _DETACHED_THREADS else None)
                setattr(self, attr, None)
