"""Cửa sổ chính Ứng dụng Xếp Thời khóa biểu Nhà trường — Kiểu Left Sidebar Navigation (Navi) gọn gàng."""

from __future__ import annotations

import os
from pathlib import Path

from PySide6.QtCore import QSize, Qt, QTimer, Signal
from PySide6.QtGui import QIcon, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QFileDialog,
    QFrame,
    QGraphicsOpacityEffect,
    QGridLayout,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QScrollArea,
    QSizePolicy,
    QStackedWidget,
    QTableWidget,
    QTabWidget,
    QVBoxLayout,
    QWidget,
)

from core.database import init_db, is_batch_locked_by_key, load_active_or_latest_batch, save_batch
from core.license import is_licensed
from core.models import TkbProject
from core.updater import APP_NAME, APP_VERSION, DEFAULT_UPDATE_URL
from core.sample_data import (
    build_demo_large_30,
    build_demo_two_sessions_branch_12,
    build_demo_two_shifts_16,
)
from core.storage import (
    APP_ROOT,
    BUNDLE_DIR,
    DATA_DIR,
    load_autosave,
    load_project,
    load_settings,
    save_autosave,
    save_project,
    save_settings,
)
from ui.tab_data import TabData
from ui.tab_export import TabExport
from ui.tab_rules import TabRules
from ui.tab_schedule import TabSchedule
from ui.tab_school import TabSchool
from ui.tab_settings import TabSettings, _UpdateCheckWorker
from ui.theme import get_stylesheet, normalize_theme_name
from ui.widgets.batch_manager_dialog import BatchManagerDialog
from ui.widgets.license_dialog import LicenseDialog


class _FlexibleStackedWidget(QStackedWidget):
    """QStackedWidget không bị các trang ẩn đẩy phình minimumWidth vượt màn hình."""

    def minimumSizeHint(self) -> QSize:  # noqa: N802
        return QSize(480, 360)


class _FlashCard(QFrame):
    """Thẻ tóm tắt trong trang Tổng quan, click vào nhảy thẳng tới khu vực tương ứng."""

    clicked = Signal()

    def __init__(self, icon: str, title: str, desc: str, badge: str = "", parent=None) -> None:
        super().__init__(parent)
        self.setProperty("class", "flashCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumHeight(150)

        lay = QVBoxLayout(self)
        lay.setContentsMargins(20, 16, 20, 16)
        lay.setSpacing(8)

        top = QHBoxLayout()
        lbl_ico = QLabel(icon)
        lbl_ico.setProperty("class", "cardIcon")
        top.addWidget(lbl_ico)
        top.addStretch(1)
        self.lbl_badge = QLabel(badge)
        self.lbl_badge.setProperty("class", "cardBadge")
        top.addWidget(self.lbl_badge)
        lay.addLayout(top)

        self.lbl_title = QLabel(title)
        self.lbl_title.setProperty("class", "cardTitle")
        self.lbl_title.setWordWrap(True)
        lay.addWidget(self.lbl_title)

        self.lbl_desc = QLabel(desc)
        self.lbl_desc.setProperty("class", "cardDesc")
        self.lbl_desc.setWordWrap(True)
        lay.addWidget(self.lbl_desc, 1)

    def set_badge(self, text: str) -> None:
        self.lbl_badge.setText(text)
        self.lbl_badge.setVisible(bool(text))

    def mousePressEvent(self, event) -> None:
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit()
        super().mousePressEvent(event)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.settings = load_settings()
        self.current_file: Path | None = None
        init_db()
        tranphu_path = DATA_DIR / "THCS_TranPhu_HK1_2026_2027.tkb.json"
        db_loaded = load_active_or_latest_batch()
        if db_loaded is not None:
            self.project = db_loaded[1]
        elif load_autosave() is not None:
            self.project = load_autosave()  # type: ignore[assignment]
            save_batch(self.project, status="active")
        elif tranphu_path.is_file():
            self.project = load_project(tranphu_path)
            self.current_file = tranphu_path
            save_batch(self.project, status="active")
        else:
            self.project = build_demo_two_sessions_branch_12()
            save_batch(self.project, status="active")

        self.setWindowTitle(f"{APP_NAME} v{APP_VERSION}")
        for _base in (BUNDLE_DIR, APP_ROOT):
            _ico_p = _base / "assets" / "app_icon.ico"
            if not _ico_p.is_file():
                _ico_p = _base / "assets" / "app_icon.png"
            if _ico_p.is_file():
                _ic = QIcon(str(_ico_p))
                if not _ic.isNull():
                    self.setWindowIcon(_ic)
                    break
        self.setMinimumSize(960, 620)
        self.resize(1320, 820)
        self._startup_upd_worker: _UpdateCheckWorker | None = None
        self._build_ui()
        self._apply_theme(normalize_theme_name(str(self.settings.get("theme", "navy_default"))))
        self._refresh_header_summary()
        # Tự động kiểm tra cập nhật ngầm sau khi mở app 2.5 giây (bỏ qua khi chạy test offscreen)
        if self.settings.get("auto_check_update", True) and os.environ.get("QT_QPA_PLATFORM") != "offscreen":
            QTimer.singleShot(2500, self._silent_check_update)

    def _build_ui(self) -> None:
        central = QWidget()
        self.setCentralWidget(central)
        root = QHBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ==================================================================
        # 1. THANH ĐIỀU HƯỚNG BÊN TRÁI (LEFT SIDEBAR NAVI — RỘNG 228px)
        # ==================================================================
        nav = QFrame()
        nav.setObjectName("navRail")
        nav.setFixedWidth(228)
        nl = QVBoxLayout(nav)
        nl.setContentsMargins(12, 16, 12, 14)
        nl.setSpacing(5)

        brand_row = QHBoxLayout()
        brand_row.setContentsMargins(0, 0, 0, 0)
        brand_row.setSpacing(8)
        for _base in (BUNDLE_DIR, APP_ROOT):
            _png_p = _base / "assets" / "app_icon.png"
            if _png_p.is_file():
                lbl_bico = QLabel()
                lbl_bico.setPixmap(QPixmap(str(_png_p)).scaled(28, 28, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
                lbl_bico.setFixedSize(28, 28)
                lbl_bico.setStyleSheet("background: transparent;")
                brand_row.addWidget(lbl_bico)
                break
        lbl_brand = QLabel(f"{APP_NAME}  v{APP_VERSION}")
        lbl_brand.setObjectName("navBrand")
        brand_row.addWidget(lbl_brand, 1)
        nl.addLayout(brand_row)

        self.lbl_nav_batch = QLabel("")
        self.lbl_nav_batch.setObjectName("navBatchPill")
        self.lbl_nav_batch.setWordWrap(True)
        nl.addWidget(self.lbl_nav_batch)

        nl.addSpacing(8)
        lbl_sec1 = QLabel("ĐIỀU HƯỚNG CHÍNH")
        lbl_sec1.setProperty("class", "navSection")
        nl.addWidget(lbl_sec1)

        self.nav_buttons: list[QPushButton] = []
        nav_items = [
            ("🏠  Tổng quan", 0),
            ("🗓  Thời khóa biểu", 1),
            ("📋  Dữ liệu · PCCM", 2),
            ("🏫  Điểm trường · Khung tiết", 3),
            ("⚖  Ràng buộc · Khóa tiết", 4),
            ("📤  Xuất Excel / Word", 5),
        ]
        for text, idx in nav_items:
            btn = QPushButton(text)
            btn.setProperty("class", "navItem")
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.clicked.connect(lambda _c=False, i=idx: self.switch_step(i))
            self.nav_buttons.append(btn)
            nl.addWidget(btn)

        nl.addStretch(1)

        lbl_sec2 = QLabel("HỆ THỐNG")
        lbl_sec2.setProperty("class", "navSection")
        nl.addWidget(lbl_sec2)

        self.btn_batches = QPushButton("🗂  Quản lý Đợt TKB")
        self.btn_batches.setProperty("class", "navAction")
        self.btn_batches.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_batches.setToolTip("Thêm đợt, Sửa đợt, Khóa/Mở khóa đợt, Xóa đợt trong CSDL SQLite")
        self.btn_batches.clicked.connect(self._open_batch_manager)
        nl.addWidget(self.btn_batches)

        self.btn_settings = QPushButton("⚙  Cài đặt (Setting)")
        self.btn_settings.setProperty("class", "navItem")
        self.btn_settings.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_settings.setToolTip("Đơn vị, Năm học, Học kỳ, 5 Mẫu giao diện, Tài khoản ACLI & Sao lưu")
        self.btn_settings.clicked.connect(lambda: self.switch_step(6))
        self.nav_buttons.append(self.btn_settings)
        nl.addWidget(self.btn_settings)

        self.btn_license_nav = QPushButton("🔐  Kích hoạt bản quyền")
        self.btn_license_nav.setProperty("class", "navAction")
        self.btn_license_nav.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_license_nav.clicked.connect(self._open_license_dialog)
        nl.addWidget(self.btn_license_nav)

        root.addWidget(nav)

        # ==================================================================
        # 2. VÙNG LÀM VIỆC CHÍNH BÊN PHẢI (HEADER MẢNH 48px + NỘI DUNG RỘNG)
        # ==================================================================
        right_wrap = QWidget()
        right_wrap.setMinimumWidth(0)
        rl = QVBoxLayout(right_wrap)
        rl.setContentsMargins(0, 0, 0, 0)
        rl.setSpacing(0)

        hdr = QFrame()
        hdr.setObjectName("contentHeader")
        hdr.setFixedHeight(48)
        hl = QHBoxLayout(hdr)
        hl.setContentsMargins(18, 6, 18, 6)
        hl.setSpacing(12)

        self.lbl_page_title = QLabel("Thời khóa biểu")
        self.lbl_page_title.setObjectName("brandTitle")
        hl.addWidget(self.lbl_page_title)

        self.lbl_sub = QLabel("")
        self.lbl_sub.setObjectName("brandSub")
        self.lbl_sub.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        hl.addWidget(self.lbl_sub, 1)

        self.lbl_lock_badge = QLabel("")
        self.lbl_lock_badge.setStyleSheet(
            "background: #FEE2E2; color: #991B1B; border: 1px solid #FECACA; "
            "border-radius: 8px; padding: 3px 10px; font-weight: 700; font-size: 12px;"
        )
        self.lbl_lock_badge.setVisible(False)
        hl.addWidget(self.lbl_lock_badge)

        self.btn_quick_solve = QPushButton("⚡ Xếp TKB ngay")
        self.btn_quick_solve.setProperty("class", "primary")
        self.btn_quick_solve.setFixedHeight(32)
        self.btn_quick_solve.clicked.connect(self._jump_and_solve)
        hl.addWidget(self.btn_quick_solve)
        rl.addWidget(hdr)

        # Banner khóa bản quyền (chỉ hiện khi máy chưa kích hoạt trên hoangthiencm.id.vn)
        self.lock_banner = QFrame()
        self.lock_banner.setStyleSheet(
            "QFrame { background: #FEF3C7; border-bottom: 1px solid #F59E0B; }"
            "QLabel { background: transparent; color: #92400E; font-weight: 700; }"
        )
        lb_lay = QHBoxLayout(self.lock_banner)
        lb_lay.setContentsMargins(18, 8, 18, 8)
        lbl_lock_msg = QLabel("🔒 Ứng dụng chưa được kích hoạt bản quyền — liên hệ thầy Hoàng Tấn Thiên (Zalo 0984410912) để mở khóa.")
        lbl_lock_msg.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        lb_lay.addWidget(lbl_lock_msg, 1)
        btn_unlock_now = QPushButton("🔐 Kích hoạt ngay")
        btn_unlock_now.setProperty("class", "primary")
        btn_unlock_now.clicked.connect(self._open_license_dialog)
        lb_lay.addWidget(btn_unlock_now)
        self.lock_banner.setVisible(False)
        rl.addWidget(self.lock_banner)

        self.stack = _FlexibleStackedWidget()
        self.stack.setMinimumWidth(0)
        self._lock_opacity = QGraphicsOpacityEffect(self.stack)
        self._lock_opacity.setOpacity(1.0)
        self.stack.setGraphicsEffect(self._lock_opacity)
        self.page_home = self._build_home_dashboard()
        self.tab_schedule = TabSchedule(self.project)
        self.tab_data = TabData(self.project)
        self.tab_school = TabSchool(self.project)
        self.tab_rules = TabRules(self.project)
        self.tab_export = TabExport(self.project)
        self.tab_settings = TabSettings(self.project, str(self.settings.get("theme", "navy_default")))

        for pg in (
            self.page_home,
            self.tab_schedule,
            self.tab_data,
            self.tab_school,
            self.tab_rules,
            self.tab_export,
            self.tab_settings,
        ):
            pg.setMinimumWidth(0)
            self.stack.addWidget(pg)
        rl.addWidget(self.stack, 1)
        root.addWidget(right_wrap, 1)

        # Đảm bảo toàn bộ widget con trong vùng phải co giãn linh hoạt, không đẩy tràn mép màn hình
        self._enforce_responsive_layout(right_wrap)

        # Đồng bộ dữ liệu
        self.tab_school.project_changed.connect(self._on_project_mutated)
        self.tab_school.request_open_lock_grid.connect(self._jump_to_lock_grid)
        self.tab_data.project_changed.connect(self._on_project_mutated)
        self.tab_rules.project_changed.connect(self._on_project_mutated)
        self.tab_schedule.project_changed.connect(self._on_project_mutated)
        self.tab_settings.project_changed.connect(self._on_project_mutated)
        self.tab_settings.theme_selected.connect(self._apply_theme)
        self.tab_settings.request_open_file.connect(self._open_project)
        self.tab_settings.request_save_file.connect(self._save_project)
        self.tab_settings.request_load_demo.connect(self._load_demo)
        self.tab_settings.request_open_batches.connect(self._open_batch_manager)
        self.tab_settings.request_open_license.connect(self._open_license_dialog)
        self.tab_rules.request_solve.connect(self._jump_and_solve)

        # Kiểm tra bản quyền cục bộ (dùng chung %LOCALAPPDATA%\TroLyHoangThien\license.dat)
        self._refresh_license_status()

        # Mở thẳng trang Thời khóa biểu
        self.switch_step(1)

    @staticmethod
    def _enforce_responsive_layout(container: QWidget) -> None:
        """Ngăn các QLabel dài hoặc QTabWidget đẩy chiều rộng tối thiểu của cửa sổ vượt khỏi màn hình."""
        for tw in container.findChildren(QTabWidget):
            tw.setMinimumWidth(0)
            tw.setUsesScrollButtons(True)
        for box in container.findChildren(QGroupBox):
            box.setMinimumWidth(0)
        for tbl in container.findChildren(QTableWidget):
            tbl.setMinimumWidth(0)
        for sa in container.findChildren(QScrollArea):
            sa.setMinimumWidth(0)
        for lbl in container.findChildren(QLabel):
            if lbl.minimumSizeHint().width() > 300:
                sp = lbl.sizePolicy()
                lbl.setSizePolicy(QSizePolicy.Policy.Ignored, sp.verticalPolicy())
                lbl.setMinimumWidth(0)

    def _build_home_dashboard(self) -> QWidget:
        page = QWidget()
        outer = QVBoxLayout(page)
        outer.setContentsMargins(28, 22, 28, 24)
        outer.setSpacing(18)

        hero = QFrame()
        hero.setProperty("class", "heroCard")
        hl = QHBoxLayout(hero)
        hl.setContentsMargins(24, 18, 24, 18)
        h_left = QVBoxLayout()
        h_left.setSpacing(4)
        self.lbl_hero_title = QLabel("Trường THCS Trần Phú")
        self.lbl_hero_title.setStyleSheet("font-size: 20px; font-weight: 800; background: transparent;")
        self.lbl_hero_title.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.lbl_hero_sub = QLabel("")
        self.lbl_hero_sub.setProperty("class", "cardDesc")
        self.lbl_hero_sub.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        h_left.addWidget(self.lbl_hero_title)
        h_left.addWidget(self.lbl_hero_sub)
        hl.addLayout(h_left, 1)
        outer.addWidget(hero)

        grid = QGridLayout()
        grid.setSpacing(16)

        self.card_schedule = _FlashCard("🗓", "Thời khóa biểu & Chỉnh tay", "Xem tổng thể 25 lớp, lọc Điểm chính/Điểm phụ, kéo-thả & nháy phải khóa nhanh trên lưới GV.")
        self.card_schedule.clicked.connect(lambda: self.switch_step(1))

        self.card_data = _FlashCard("📋", "Dữ liệu & Phân công", "Quản lý Lớp, Giáo viên, GVCN, Phòng bộ môn, Ma trận 2 chiều & nhập Excel/Word.")
        self.card_data.clicked.connect(lambda: self.switch_step(2))

        self.card_school = _FlashCard("🏫", "Điểm trường & Khung tiết", "Khai báo 1 hay nhiều Điểm trường / Phân hiệu, ngày học T2–T6 & tiết cố định SHL.")
        self.card_school.clicked.connect(lambda: self.switch_step(3))

        self.card_rules = _FlashCard("⚖", "Ràng buộc & Khóa tiết nhanh", "Ưu tiên nghỉ GV, khóa tiết/buổi nhanh cho Khối/Lớp/Toàn trường & Tiền kiểm.")
        self.card_rules.clicked.connect(lambda: self.switch_step(4))

        self.card_export = _FlashCard("📤", "Xuất Excel / Word", "Xuất Excel 4 sheet, VNEDU/SMAS & bản in Word chuẩn theo Lớp/GV.", "Excel · Word")
        self.card_export.clicked.connect(lambda: self.switch_step(5))

        self.card_settings = _FlashCard("⚙", "Cài đặt · 5 Giao diện · ACLI", "Đơn vị, Năm học, Học kỳ, chọn 5 mẫu giao diện, tài khoản & hạn mức AI.", "Setting")
        self.card_settings.clicked.connect(lambda: self.switch_step(6))

        for card, r, c in (
            (self.card_schedule, 0, 0), (self.card_data, 0, 1), (self.card_school, 0, 2),
            (self.card_rules, 1, 0), (self.card_export, 1, 1), (self.card_settings, 1, 2),
        ):
            grid.addWidget(card, r, c)

        outer.addLayout(grid, 1)
        return page

    def switch_step(self, index: int) -> None:
        titles = {
            0: "Tổng quan hệ thống",
            1: "Bảng Thời khóa biểu & Chỉnh tay",
            2: "Dữ liệu & Phân công Chuyên môn",
            3: "Điểm trường & Khung giờ học",
            4: "Ràng buộc, Ưu tiên nghỉ & Khóa tiết nhanh",
            5: "Xuất Excel / Word & In ấn",
            6: "Cài đặt (Đơn vị · Năm học · 5 Giao diện · ACLI)",
        }
        idx = max(0, min(6, index))
        self.stack.setCurrentIndex(idx)
        self.lbl_page_title.setText(titles.get(idx, "Thời khóa biểu"))
        for i, btn in enumerate(self.nav_buttons):
            btn.setProperty("active", "true" if i == idx else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)
        if idx == 0:
            self._refresh_header_summary()
        elif idx == 1:
            self.tab_schedule.load_from_project(self.project)
        elif idx == 2:
            self.tab_data.load_from_project(self.project)
        elif idx == 3:
            self.tab_school.load_from_project(self.project)
        elif idx == 4:
            self.tab_rules.load_from_project(self.project)
        elif idx == 5:
            self.tab_export.load_from_project(self.project)
        elif idx == 6:
            self.tab_settings.load_from_project(self.project)

    def _refresh_license_status(self) -> None:
        licensed, email = is_licensed()
        self._licensed = licensed
        self._license_email = email
        self.lock_banner.setVisible(not licensed)
        self.stack.setEnabled(licensed)
        self.btn_quick_solve.setEnabled(licensed)
        self._lock_opacity.setOpacity(1.0 if licensed else 0.30)
        if licensed:
            self.btn_license_nav.setText("✅  Bản quyền hợp lệ")
            self.btn_license_nav.setToolTip(f"Đã kích hoạt bản quyền cho tài khoản: {email}")
        else:
            self.btn_license_nav.setText("🔐  Kích hoạt bản quyền")
            self.btn_license_nav.setToolTip("Mở cửa sổ kích hoạt bản quyền Online / Offline")
        self.tab_settings.refresh_license_info()

    def _open_license_dialog(self) -> None:
        dlg = LicenseDialog(self)
        if dlg.exec():
            self._refresh_license_status()
        else:
            self._refresh_license_status()

    def _jump_to_lock_grid(self) -> None:
        self.switch_step(4)
        self.tab_rules.sub_tabs.setCurrentIndex(1)

    def _silent_check_update(self) -> None:
        url = str(self.settings.get("update_url") or DEFAULT_UPDATE_URL)
        self._startup_upd_worker = _UpdateCheckWorker(url, self)
        self._startup_upd_worker.finished_info.connect(self._on_silent_update_found)
        self._startup_upd_worker.start()

    def _on_silent_update_found(self, info: dict) -> None:
        if info.get("ok") and info.get("has_update"):
            latest = info.get("latest_version", "")
            self.tab_settings._on_update_checked(info)
            ans = QMessageBox.question(
                self,
                f"Có phiên bản mới v{latest}",
                f"Đã phát hiện phiên bản mới v{latest} (hiện tại v{APP_VERSION}).\n"
                "Bạn có muốn mở trang Cài đặt → Cập nhật để xem chi tiết và tải bản mới ngay không?",
            )
            if ans == QMessageBox.StandardButton.Yes:
                self.switch_step(6)
                self.tab_settings.tabs.setCurrentIndex(4)

    def _jump_and_solve(self) -> None:
        sc = self.project.school
        if is_batch_locked_by_key(sc.school_year, sc.batch_name):
            QMessageBox.warning(
                self,
                "Đợt đang bị khóa",
                f"Đợt «{sc.batch_name}» đang bị KHÓA để bảo vệ lịch chính thức.\n"
                "Hãy vào 'Quản lý Đợt TKB' để Mở khóa hoặc Thêm đợt mới (VD: Số 17) trước khi xếp lại.",
            )
            return
        self.switch_step(1)
        self.tab_schedule.start_solve()

    def _on_project_mutated(self) -> None:
        self._refresh_header_summary()
        try:
            save_autosave(self.project)
            save_batch(self.project)
        except Exception:
            pass

    def _open_batch_manager(self) -> None:
        dlg = BatchManagerDialog(self.project, self)
        if dlg.exec() == BatchManagerDialog.DialogCode.Accepted and dlg.selected_project is not None:
            self.project = dlg.selected_project
            self.current_file = None
            self._reload_all_tabs()
            self._refresh_header_summary()
            save_autosave(self.project)
            self.statusBar().showMessage(
                f"Đã mở đợt «{self.project.school.batch_name}» ({self.project.school.school_year}) từ CSDL.",
                4000,
            )
        else:
            # Cập nhật lại trạng thái khóa nếu user vừa bấm Khóa/Mở khóa trong dialog
            self._refresh_header_summary()

    def _refresh_header_summary(self) -> None:
        sc = self.project.school
        g = sc.time_grid
        sem = getattr(sc, "semester", "Học kỳ I")
        cp_info = f"{len(sc.campuses)} điểm trường" if sc.has_campuses else "1 cơ sở"
        locked = is_batch_locked_by_key(sc.school_year, sc.batch_name)
        self.lbl_lock_badge.setText("🔒 Đợt đã khóa")
        self.lbl_lock_badge.setVisible(locked)
        self.lbl_nav_batch.setText(f"{sc.school_name}\n{sc.school_year} · {sem}\n{sc.batch_name}")

        res = self.project.result
        if res and res.lessons:
            stat_txt = f"{res.placed_periods}/{res.total_required_periods} tiết · {res.audit.score:.1f}đ · {res.audit.hard_violations} lỗi"
            sch_badge = f"✅ {res.placed_periods}/{res.total_required_periods}t · {res.audit.score:.0f}đ"
        else:
            stat_txt = "Chưa xếp lịch"
            sch_badge = "Chưa xếp"

        self.lbl_sub.setText(f"{len(self.project.classes)} lớp ({cp_info}) · {len(self.project.teachers)} GV · {stat_txt}")
        self.lbl_hero_title.setText(f"{sc.school_name} — {sc.batch_name}")
        self.lbl_hero_sub.setText(f"Năm học {sc.school_year} ({sem}) · {len(self.project.classes)} lớp ({cp_info}) · {len(self.project.teachers)} GV · {stat_txt}")

        self.card_schedule.set_badge(sch_badge)
        self.card_data.set_badge(f"{len(self.project.classes)} lớp · {len(self.project.teachers)} GV")
        self.card_school.set_badge(f"{cp_info} · {'–'.join([g.days[0], g.days[-1]]) if g.days else ''}")
        blk_cls = sum(1 for c in self.project.classes if c.blocked_slots)
        lv_gv = sum(1 for t in self.project.teachers if t.leave_priority > 0 or t.unavailable_slots)
        self.card_rules.set_badge(f"{lv_gv} GV khóa · {blk_cls} lớp khóa")

    def _load_demo(self, kind: str) -> None:
        if kind == "tranphu":
            tp = DATA_DIR / "THCS_TranPhu_HK1_2026_2027.tkb.json"
            if tp.is_file():
                self.project = load_project(tp)
            else:
                self.project = build_demo_two_sessions_branch_12()
        elif kind == "two_shifts_16":
            self.project = build_demo_two_shifts_16()
        elif kind == "two_sessions_branch_12":
            self.project = build_demo_two_sessions_branch_12()
        elif kind == "large_30":
            self.project = build_demo_large_30()
        else:
            self.project = TkbProject()
        self.current_file = None
        self._reload_all_tabs()
        self._on_project_mutated()
        self.statusBar().showMessage("Đã nạp dữ liệu mới.", 3000)

    def _reload_all_tabs(self) -> None:
        idx = self.stack.currentIndex()
        tabs = (None, self.tab_schedule, self.tab_data, self.tab_school, self.tab_rules, self.tab_export, self.tab_settings)
        for i, tab in enumerate(tabs):
            if tab is None:
                continue
            tab.project = self.project
            if i == idx:
                tab.load_from_project(self.project)

    def _open_project(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Mở dự án TKB", "", "Dự án TKB (*.tkb.json *.json)")
        if not path:
            return
        try:
            self.project = load_project(path)
            self.current_file = Path(path)
            self._reload_all_tabs()
            self._refresh_header_summary()
            self.statusBar().showMessage(f"Đã mở dự án: {path}", 4000)
        except Exception as exc:
            QMessageBox.critical(self, "Lỗi mở tệp", str(exc))

    def _save_project(self) -> None:
        default = str(self.current_file) if self.current_file else "DuAn_TKB.tkb.json"
        path, _ = QFileDialog.getSaveFileName(self, "Lưu dự án TKB", default, "Dự án TKB (*.tkb.json)")
        if not path:
            return
        try:
            out = save_project(self.project, path)
            self.current_file = out
            save_batch(self.project)
            self.statusBar().showMessage(f"Đã lưu dự án & đồng bộ CSDL: {out}", 4000)
        except Exception as exc:
            QMessageBox.critical(self, "Lỗi lưu tệp", str(exc))

    def _apply_theme(self, theme_name: str) -> None:
        key = normalize_theme_name(theme_name)
        app = QApplication.instance()
        if app:
            app.setStyleSheet(get_stylesheet(key))
        self.settings["theme"] = key
        self.tab_settings.set_current_theme(key)
        save_settings(self.settings)

    def _toggle_theme(self) -> None:
        cur = normalize_theme_name(str(self.settings.get("theme", "navy_default")))
        self._apply_theme("midnight_pro" if cur != "midnight_pro" else "navy_default")

    def closeEvent(self, event) -> None:
        self.tab_settings.detach_workers()
        if self._startup_upd_worker and self._startup_upd_worker.isRunning():
            try:
                self._startup_upd_worker.finished_info.disconnect()
            except Exception:
                pass
            self._startup_upd_worker.setParent(None)
        super().closeEvent(event)
