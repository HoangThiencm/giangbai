"""Cửa sổ chính App Cá Nhân: Header & Thanh 6 Tab ngang nổi 3D rực rỡ, chọn Model AI + Mức độ."""

from __future__ import annotations

from datetime import datetime, timezone, timedelta
from pathlib import Path
import shutil

from PySide6.QtCore import QThread, QTimer, Qt, QUrl, Signal
from PySide6.QtGui import QAction, QColor, QDesktopServices, QPixmap
from PySide6.QtWidgets import (
    QApplication,
    QButtonGroup,
    QComboBox,
    QDialog,
    QFileDialog,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMenu,
    QMessageBox,
    QProgressBar,
    QPushButton,
    QScrollArea,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from core.agy_runner import (
    AcliWorker,
    check_agy_status,
    fetch_agy_account_email,
    fetch_agy_usage,
    group_models_by_family,
    logout_agy,
    resolve_model_id,
    switch_agy_account,
)
from core.config import APP_DIR, APP_NAME, APP_VERSION, RUNTIME_DIR, TROLYTHIEN_DIR, load_settings, save_settings
from core.docx_to_tex import convert_docx_to_nd30_tex
from core.nd30_normalizer import normalize_tex_nd30
from core.school_profile import (
    export_school_profile_template,
    import_school_profile_json,
    load_school_profile,
)
from core.updater import (
    DEFAULT_UPDATE_URL,
    check_for_update,
    download_and_extract_update,
    launch_apply_update_script,
)
from core.vnedu_tt22 import analyze_vnedu_excel
from core.prompt_factory import (
    build_baocao_chung_prompt,
    build_bien_ban_prompt,
    build_duyet_de_prompt,
    build_duyet_khbd_prompt,
    build_khbd_prompt,
    build_ktnb_prompt,
    build_phieu_du_gio_prompt,
    build_phu_luc_123_prompt,
)
from ui.common_widgets import LogPanel
from ui.setup_dialog import AcliSetupDialog
from ui.tab_dethi_latex import DeThiLatexTab
from ui.tab_ghiam import GhiAmTab
from ui.tab_simple_module import SimpleModuleTab
from ui.themes import THEME_CHOICES, get_theme_qss
from ui.tools_dialogs import (
    DuyetDeDialog,
    LichBaoGiangDialog,
    PhanCongWebDialog,
    PhieuDuGioDialog,
    PhuLuc123Dialog,
    SoiLoiDocxDialog,
)
from ui.task_dialogs import (
    BaoCaoChungInfoDialog,
    BienBanInfoDialog,
    DuyetKhbdInfoDialog,
    KhbdInfoDialog,
    KtnbInfoDialog,
)


_ORPHAN_THREADS: set[QThread] = set()


def _detach_thread(t: QThread | None) -> None:
    """Tách an toàn QThread đang chạy khỏi dialog/cửa sổ sắp đóng để tuyệt đối không bao giờ crash Qt."""
    if t is None:
        return
    try:
        t.disconnect()
    except Exception:
        pass
    if t.isRunning():
        t.setParent(None)
        _ORPHAN_THREADS.add(t)
        t.finished.connect(lambda th=t: _ORPHAN_THREADS.discard(th))


class _AcliCheckThread(QThread):
    done = Signal(bool, bool, str, object)

    def run(self) -> None:
        installed, logged_in, info, models = check_agy_status()
        self.done.emit(installed, logged_in, info, models)


class _QuotaFetchThread(QThread):
    done = Signal(bool, object, str)

    def run(self) -> None:
        ok, rows, err = fetch_agy_usage()
        self.done.emit(ok, rows, err)


class _UpdateCheckThread(QThread):
    done = Signal(dict)

    def __init__(self, update_url: str, parent=None) -> None:
        super().__init__(parent)
        self._url = update_url

    def run(self) -> None:
        res = check_for_update(self._url, APP_VERSION)
        self.done.emit(res)


class _UpdateDownloadThread(QThread):
    progress = Signal(int, str)
    done = Signal(bool, str, str)

    def __init__(self, download_url: str, expected_sha256: str, parent=None) -> None:
        super().__init__(parent)
        self._url = download_url
        self._sha = expected_sha256

    def run(self) -> None:
        ok, payload_dir, msg = download_and_extract_update(
            self._url,
            self._sha,
            progress_cb=lambda pct, txt: self.progress.emit(pct, txt),
        )
        self.done.emit(ok, str(payload_dir) if payload_dir else "", msg)


class _UpdateProgressDialog(QDialog):
    """Hộp thoại tải gói cập nhật & tự áp dụng khởi động lại App."""

    def __init__(self, latest_ver: str, download_url: str, expected_sha256: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Cập nhật {APP_NAME} lên v{latest_ver}")
        self.setMinimumWidth(460)
        self.applied = False
        self._dl_thread: _UpdateDownloadThread | None = None

        lay = QVBoxLayout(self)
        lay.setSpacing(10)
        self.lbl_msg = QLabel(f"Đang tải bản cập nhật v{latest_ver} từ Hosting…")
        self.lbl_msg.setWordWrap(True)
        lay.addWidget(self.lbl_msg)

        self.bar = QProgressBar()
        self.bar.setRange(0, 100)
        self.bar.setValue(5)
        lay.addWidget(self.bar)

        self._dl_thread = _UpdateDownloadThread(download_url, expected_sha256, self)
        self._dl_thread.progress.connect(self._on_prog)
        self._dl_thread.done.connect(self._on_done)
        self._dl_thread.start()

    def _on_prog(self, pct: int, txt: str) -> None:
        self.bar.setValue(pct)
        self.lbl_msg.setText(txt)

    def _on_done(self, ok: bool, payload_dir: str, msg: str) -> None:
        if not ok or not payload_dir:
            QMessageBox.warning(self, "Lỗi tải bản cập nhật", msg)
            self.reject()
            return
        self.lbl_msg.setText("Đã tải & kiểm tra SHA-256 xong. Chuẩn bị đóng App để cài đặt bản mới…")
        QMessageBox.information(
            self,
            "Sẵn sàng cài bản mới",
            "Đã tải và kiểm tra toàn vẹn gói cập nhật thành công!\n\n"
            "Bấm OK để đóng ứng dụng, tự động chép đè bản mới và mở lại ngay (giữ nguyên toàn bộ dữ liệu cá nhân).",
        )
        ok_apply, apply_msg = launch_apply_update_script(Path(payload_dir))
        if ok_apply:
            self.applied = True
            self.accept()
        else:
            QMessageBox.information(self, "Thông báo cập nhật", apply_msg)
            self.reject()

    def closeEvent(self, event) -> None:
        _detach_thread(self._dl_thread)
        self._dl_thread = None
        super().closeEvent(event)


def _format_reset_vn(iso_str: str) -> str:
    s = (iso_str or "").strip()
    if not s:
        return ""
    try:
        dt = datetime.fromisoformat(s.replace("Z", "+00:00"))
        vn = dt.astimezone(timezone(timedelta(hours=7)))
        return vn.strftime("%H:%M ngày %d/%m/%Y")
    except ValueError:
        return s


class _SettingsDialog(QDialog):
    """Hộp thoại Cài đặt tổng hợp: Tài khoản ACLI (Đăng xuất / Đổi tài khoản), Model AI + Mức độ, và Hạn mức."""

    account_changed = Signal()
    ai_config_changed = Signal(str, str)
    account_label_changed = Signal(str)
    theme_changed = Signal(str)
    update_url_changed = Signal(str)
    check_update_requested = Signal(str)

    def __init__(
        self,
        installed: bool,
        logged_in: bool,
        detail: str,
        grouped_models: dict[str, dict[str, str]],
        cur_family: str,
        cur_effort: str,
        quota_rows: list[dict],
        cur_account_label: str = "",
        account_labels_history: list[str] | None = None,
        cur_theme: str = "navy_default",
        cur_update_url: str = DEFAULT_UPDATE_URL,
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.setWindowTitle(f"Cài đặt — {APP_NAME} v{APP_VERSION}")
        self.setMinimumSize(860, 480)
        self.resize(980, 560)
        self._thread: _QuotaFetchThread | None = None

        outer_lay = QVBoxLayout(self)
        outer_lay.setContentsMargins(16, 14, 16, 14)
        outer_lay.setSpacing(10)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll_body = QWidget()
        cols = QHBoxLayout(scroll_body)
        cols.setContentsMargins(0, 0, 4, 0)
        cols.setSpacing(14)

        left_col = QVBoxLayout()
        left_col.setSpacing(10)
        right_col = QVBoxLayout()
        right_col.setSpacing(10)
        cols.addLayout(left_col, 11)
        cols.addLayout(right_col, 9)
        scroll.setWidget(scroll_body)
        outer_lay.addWidget(scroll, 1)

        # 1. Tài khoản & Kết nối ACLI
        acc_card = QFrame()
        acc_card.setObjectName("card")
        al = QVBoxLayout(acc_card)
        al.setContentsMargins(14, 10, 14, 10)
        al.setSpacing(8)
        lbl_acc_title = QLabel("1. Tài khoản & Kết nối ACLI")
        lbl_acc_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #0f172a; background: transparent;")
        al.addWidget(lbl_acc_title)

        st_txt = (
            "● ACLI sẵn sàng (đã đăng nhập)"
            if (installed and logged_in)
            else ("● Chưa cài đặt ACLI" if not installed else "● Chưa đăng nhập ACLI")
        )
        st_col = "#047857" if (installed and logged_in) else "#b91c1c"
        self.lbl_acc_state = QLabel(f"{st_txt}  —  {detail}" if detail else st_txt)
        self.lbl_acc_state.setWordWrap(True)
        self.lbl_acc_state.setStyleSheet(f"font-size: 12.5px; font-weight: 600; color: {st_col}; background: transparent;")
        al.addWidget(self.lbl_acc_state)

        lbl_sep_note = QLabel(
            "ℹ Lưu ý: Phiên đăng nhập ACLI của App dùng chung với Antigravity trên cùng tài khoản Windows "
            "(đổi tài khoản ở đây sẽ chuyển đồng thời trên cả App và Antigravity Windows)."
        )
        lbl_sep_note.setWordWrap(True)
        lbl_sep_note.setStyleSheet(
            "font-size: 11.5px; color: #1e40af; background: #eff6ff; "
            "border: 1px solid #bfdbfe; border-radius: 6px; padding: 6px 8px;"
        )
        al.addWidget(lbl_sep_note)

        row_lbl = QHBoxLayout()
        row_lbl.addWidget(QLabel("Nhãn tài khoản đang dùng:"))
        self.cb_acc_label = QComboBox()
        self.cb_acc_label.setEditable(True)
        self.cb_acc_label.setPlaceholderText("VD: Gmail chính, thien1@gmail.com...")
        hist = list(account_labels_history or ["Gmail chính", "Gmail phụ"])
        if cur_account_label and cur_account_label not in hist:
            hist.insert(0, cur_account_label)
        for item in hist:
            if item:
                self.cb_acc_label.addItem(item)
        self.cb_acc_label.setCurrentText(cur_account_label or "")
        self.cb_acc_label.currentTextChanged.connect(lambda txt: self.account_label_changed.emit(txt.strip()))
        row_lbl.addWidget(self.cb_acc_label, 1)
        al.addLayout(row_lbl)

        acc_btns = QHBoxLayout()
        btn_switch = QPushButton("🔄 Đổi tài khoản khác (Đăng xuất && Đăng nhập)")
        btn_switch.setObjectName("primaryButton")
        btn_switch.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_switch.clicked.connect(self._on_switch_account)

        btn_logout = QPushButton("Đăng xuất")
        btn_logout.setObjectName("dangerButton")
        btn_logout.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_logout.clicked.connect(self._on_logout)

        btn_recheck = QPushButton("Kiểm tra lại")
        btn_recheck.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_recheck.clicked.connect(self._on_recheck)

        acc_btns.addWidget(btn_switch, 1)
        acc_btns.addWidget(btn_logout)
        acc_btns.addWidget(btn_recheck)
        al.addLayout(acc_btns)
        left_col.addWidget(acc_card)

        # 2. Cấu hình Model AI & Mức độ
        ai_card = QFrame()
        ai_card.setObjectName("card")
        ml = QVBoxLayout(ai_card)
        ml.setContentsMargins(14, 10, 14, 10)
        ml.setSpacing(8)
        lbl_ai_title = QLabel("2. Cấu hình Model AI & Mức độ suy luận")
        lbl_ai_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #0f172a; background: transparent;")
        ml.addWidget(lbl_ai_title)

        row_ai = QHBoxLayout()
        row_ai.addWidget(QLabel("Model AI:"))
        self.cb_model = QComboBox()
        self.cb_model.addItem("Mặc định ACLI", "")
        for fam in grouped_models:
            self.cb_model.addItem(fam, fam)
        idx_m = self.cb_model.findData(cur_family)
        if idx_m >= 0:
            self.cb_model.setCurrentIndex(idx_m)
        self.cb_model.currentIndexChanged.connect(self._emit_ai_change)
        row_ai.addWidget(self.cb_model, 1)

        row_ai.addSpacing(10)
        row_ai.addWidget(QLabel("Mức độ:"))
        self.cb_effort = QComboBox()
        self.cb_effort.addItem("High", "high")
        self.cb_effort.addItem("Medium", "medium")
        self.cb_effort.addItem("Low", "low")
        idx_e = self.cb_effort.findData(cur_effort)
        self.cb_effort.setCurrentIndex(idx_e if idx_e >= 0 else 1)
        self.cb_effort.currentIndexChanged.connect(self._emit_ai_change)
        row_ai.addWidget(self.cb_effort)
        ml.addLayout(row_ai)

        row_theme = QHBoxLayout()
        row_theme.addWidget(QLabel("Giao diện ứng dụng:"))
        self.cb_theme = QComboBox()
        for tid, tlabel in THEME_CHOICES:
            self.cb_theme.addItem(tlabel, tid)
        idx_t = self.cb_theme.findData(cur_theme or "navy_default")
        self.cb_theme.setCurrentIndex(idx_t if idx_t >= 0 else 0)
        self.cb_theme.currentIndexChanged.connect(lambda: self.theme_changed.emit(self.cb_theme.currentData() or "navy_default"))
        row_theme.addWidget(self.cb_theme, 1)
        ml.addLayout(row_theme)
        left_col.addWidget(ai_card)

        # 3. Hồ sơ Tổ chuyên môn & Năm học (Nạp / Xuất JSON dùng chung cho tất cả các tab)
        prof_card = QFrame()
        prof_card.setObjectName("card")
        pl = QVBoxLayout(prof_card)
        pl.setContentsMargins(14, 10, 14, 10)
        pl.setSpacing(6)
        lbl_prof_title = QLabel("3. Hồ sơ Tổ chuyên môn & Năm học (JSON dùng chung toàn app)")
        lbl_prof_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #0f172a; background: transparent;")
        pl.addWidget(lbl_prof_title)

        self.lbl_prof_info = QLabel()
        self.lbl_prof_info.setWordWrap(True)
        self.lbl_prof_info.setStyleSheet("font-size: 12.5px; color: #334155; background: transparent;")
        pl.addWidget(self.lbl_prof_info)
        self._refresh_profile_summary()

        prof_btns = QHBoxLayout()
        btn_imp_prof = QPushButton("📥 Nạp hồ sơ (.json)")
        btn_imp_prof.setObjectName("primaryButton")
        btn_imp_prof.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_imp_prof.clicked.connect(self._on_import_profile)
        btn_exp_prof = QPushButton("📤 Xuất file mẫu (.json)")
        btn_exp_prof.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_exp_prof.clicked.connect(self._on_export_profile)
        prof_btns.addWidget(btn_imp_prof, 1)
        prof_btns.addWidget(btn_exp_prof, 1)
        pl.addLayout(prof_btns)
        left_col.addWidget(prof_card)
        left_col.addStretch(1)

        # 4. Hạn mức sử dụng ACLI (Cột phải gọn gàng, không đẩy nút xuống đáy màn hình)
        lbl_q_title = QLabel("4. Hạn mức sử dụng ACLI theo nhóm Model")
        lbl_q_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #0f172a; background: transparent;")
        right_col.addWidget(lbl_q_title)

        self.cards_wrap = QVBoxLayout()
        self.cards_wrap.setSpacing(8)
        right_col.addLayout(self.cards_wrap)

        self.lbl_err = QLabel("")
        self.lbl_err.setWordWrap(True)
        self.lbl_err.setStyleSheet("color: #b91c1c; font-size: 12px; background: transparent;")
        right_col.addWidget(self.lbl_err)

        # 5. Cập nhật Online qua Hosting (hoangthiencm.id.vn)
        upd_card = QFrame()
        upd_card.setObjectName("card")
        ul = QVBoxLayout(upd_card)
        ul.setContentsMargins(14, 10, 14, 10)
        ul.setSpacing(6)
        lbl_upd_title = QLabel(f"5. Cập nhật Online (Đang dùng v{APP_VERSION})")
        lbl_upd_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #0f172a; background: transparent;")
        ul.addWidget(lbl_upd_title)

        self.ed_update_url = QLineEdit((cur_update_url or DEFAULT_UPDATE_URL).strip())
        self.ed_update_url.setPlaceholderText(DEFAULT_UPDATE_URL)
        self.ed_update_url.textChanged.connect(lambda t: self.update_url_changed.emit(t.strip()))
        ul.addWidget(self.ed_update_url)

        btn_chk_upd = QPushButton("🔄 Kiểm tra bản cập nhật Online ngay")
        btn_chk_upd.setObjectName("successButton")
        btn_chk_upd.setCursor(Qt.CursorShape.PointingHandCursor)
        btn_chk_upd.clicked.connect(
            lambda: self.check_update_requested.emit(self.ed_update_url.text().strip() or DEFAULT_UPDATE_URL)
        )
        ul.addWidget(btn_chk_upd)
        right_col.addWidget(upd_card)
        right_col.addStretch(1)

        # Thanh nút cố định luôn hiện rõ ở đáy hộp thoại
        btns = QHBoxLayout()
        self.btn_refresh = QPushButton("Làm mới hạn mức")
        self.btn_refresh.setObjectName("softButton")
        self.btn_refresh.setMinimumHeight(38)
        self.btn_refresh.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_refresh.clicked.connect(self.refresh)
        btn_close = QPushButton("Đóng")
        btn_close.setObjectName("primaryButton")
        btn_close.setMinimumHeight(38)
        btn_close.setMinimumWidth(110)
        btn_close.clicked.connect(self.accept)
        btns.addWidget(self.btn_refresh)
        lbl_ver = QLabel(f"Phiên bản {APP_NAME} v{APP_VERSION}")
        lbl_ver.setStyleSheet("color: #64748b; font-size: 12px; font-weight: 600; background: transparent;")
        btns.addStretch(1)
        btns.addWidget(lbl_ver)
        btns.addSpacing(8)
        btns.addWidget(btn_close)
        outer_lay.addLayout(btns)

        self.render_rows(quota_rows)

    def _emit_ai_change(self) -> None:
        self.ai_config_changed.emit(self.cb_model.currentData() or "", self.cb_effort.currentData() or "medium")

    def _on_logout(self) -> None:
        ok, msg = logout_agy()
        if ok:
            self.lbl_acc_state.setText("● Đã đăng xuất ACLI — bấm 'Đổi tài khoản khác' để đăng nhập lại.")
            self.lbl_acc_state.setStyleSheet("font-size: 12.5px; font-weight: 600; color: #b91c1c; background: transparent;")
            self.account_changed.emit()
            QMessageBox.information(self, "Đã đăng xuất", msg)
        else:
            QMessageBox.warning(self, "Lỗi đăng xuất", msg)

    def _on_switch_account(self) -> None:
        ok, msg = switch_agy_account()
        if ok:
            self.lbl_acc_state.setText("● Đang chờ đăng nhập tài khoản mới trên trình duyệt…")
            self.lbl_acc_state.setStyleSheet("font-size: 12.5px; font-weight: 600; color: #b45309; background: transparent;")
            QMessageBox.information(
                self,
                "Đổi tài khoản ACLI",
                f"{msg}\n\n"
                "Lưu ý: Phiên đăng nhập này dùng chung với Antigravity Windows trên cùng tài khoản máy tính.\n"
                "Sau khi đăng nhập xong trên trình duyệt, bấm «Kiểm tra lại» để App tự nhận email và cập nhật hạn mức mới.",
            )
        else:
            QMessageBox.warning(self, "Không mở được đăng nhập", msg)

    def _on_recheck(self) -> None:
        email = fetch_agy_account_email(timeout=10.0)
        if email:
            self.lbl_acc_state.setText(f"● ACLI sẵn sàng — Email: {email}")
            self.lbl_acc_state.setStyleSheet("font-size: 12.5px; font-weight: 600; color: #047857; background: transparent;")
            self.cb_acc_label.setCurrentText(email)
            self.account_label_changed.emit(email)
        else:
            self.lbl_acc_state.setText("● Chưa đăng nhập ACLI — bấm 'Đổi tài khoản khác' để đăng nhập.")
            self.lbl_acc_state.setStyleSheet("font-size: 12.5px; font-weight: 600; color: #b91c1c; background: transparent;")
        self.account_changed.emit()
        self.refresh()

    def _refresh_profile_summary(self) -> None:
        p = load_school_profile()
        n_gv = len(p.get("danh_sach_giao_vien") or [])
        self.lbl_prof_info.setText(
            f"Trường: {p.get('ten_truong', '')} | {p.get('ten_to_chuyen_mon', '')} | "
            f"Năm học: {p.get('nam_hoc', '')} | Đã nạp: {n_gv} giáo viên."
        )

    def _on_import_profile(self) -> None:
        chosen, _ = QFileDialog.getOpenFileName(
            self,
            "Chọn tệp JSON Hồ sơ Tổ chuyên môn & Năm học",
            str(Path.home() / "Desktop"),
            "JSON (*.json);;Tất cả (*.*)",
        )
        if not chosen:
            return
        ok, msg, _saved = import_school_profile_json(Path(chosen))
        if ok:
            self._refresh_profile_summary()
            QMessageBox.information(self, "Nạp hồ sơ thành công", msg)
        else:
            QMessageBox.warning(self, "Lỗi nạp JSON", msg)

    def _on_export_profile(self) -> None:
        default_p = str(Path.home() / "Desktop" / "ho_so_to_nam_hoc.json")
        chosen, _ = QFileDialog.getSaveFileName(
            self,
            "Lưu file mẫu JSON Hồ sơ Tổ & Năm học",
            default_p,
            "JSON (*.json);;Tất cả (*.*)",
        )
        if not chosen:
            return
        out = Path(chosen)
        if out.suffix.lower() != ".json":
            out = out.with_suffix(".json")
        export_school_profile_template(out)
        QMessageBox.information(
            self,
            "Đã xuất file JSON mẫu",
            f"Đã xuất tệp mẫu tại:\n{out}\n\nThầy điền đủ thông tin trường/tổ/danh sách GV rồi bấm «📥 Nạp hồ sơ (.json)» để dùng chung cho toàn bộ ứng dụng.",
        )

    def _clear_cards(self) -> None:
        while self.cards_wrap.count():
            item = self.cards_wrap.takeAt(0)
            w = item.widget()
            if w is not None:
                w.deleteLater()

    def render_rows(self, rows: list[dict]) -> None:
        self._clear_cards()
        if not rows:
            self.lbl_err.setText("Chưa có dữ liệu hạn mức. Bấm 'Làm mới hạn mức' để tải từ ACLI.")
            return
        self.lbl_err.setText("")

        grouped: dict[str, list[dict]] = {}
        for r in rows:
            grouped.setdefault(r["group"], []).append(r)

        for grp, items in grouped.items():
            card = QFrame()
            card.setObjectName("card")
            cl = QVBoxLayout(card)
            cl.setContentsMargins(12, 8, 12, 8)
            cl.setSpacing(6)
            lbl_g = QLabel(grp)
            lbl_g.setStyleSheet("font-size: 13.5px; font-weight: 700; color: #0f172a; background: transparent;")
            cl.addWidget(lbl_g)

            for it in items:
                ltype = it["limit_type"].replace("Weekly Limit Remaining", "Hạn mức tuần").replace(
                    "Five Hour Limit Remaining", "Hạn mức 5 giờ"
                )
                rem = it["remaining"]
                used = it["used"]
                rst = _format_reset_vn(it.get("reset_iso", ""))
                rst_txt = f"  •  Hồi lại lúc {rst}" if rst else ""

                row_lbl = QLabel(f"{ltype}:  Đã dùng {used}%  |  Còn lại {rem}%{rst_txt}")
                row_lbl.setStyleSheet("font-size: 12px; color: #334155; background: transparent;")
                bar = QProgressBar()
                bar.setRange(0, 100)
                bar.setValue(rem)
                bar.setFormat(f"Còn lại {rem}%")
                color = "#10b981" if rem >= 50 else ("#f59e0b" if rem >= 20 else "#ef4444")
                bar.setStyleSheet(f"QProgressBar::chunk {{ background: {color}; border-radius: 5px; }}")
                cl.addWidget(row_lbl)
                cl.addWidget(bar)
            self.cards_wrap.addWidget(card)

    def refresh(self) -> None:
        if self._thread is not None and self._thread.isRunning():
            return
        self.btn_refresh.setEnabled(False)
        self.btn_refresh.setText("Đang tải...")
        self._thread = _QuotaFetchThread(self)
        self._thread.done.connect(self._on_loaded)
        self._thread.start()

    def done(self, r: int) -> None:
        _detach_thread(self._thread)
        self._thread = None
        super().done(r)

    def closeEvent(self, event) -> None:
        _detach_thread(self._thread)
        self._thread = None
        super().closeEvent(event)

    def _on_loaded(self, ok: bool, rows: list, err: str) -> None:
        self.btn_refresh.setEnabled(True)
        self.btn_refresh.setText("Làm mới hạn mức")
        if ok:
            self.render_rows(rows)
        else:
            self.lbl_err.setText(f"Không lấy được hạn mức: {err}")


class _VneduTt22Dialog(QDialog):
    """Tiện ích đọc Excel điểm vnEdu / SMAS -> Thống kê TT 22/2021 + Nhận xét học bạ không trùng lặp (0 quota AI)."""

    def __init__(self, default_out_dir: str, parent=None) -> None:
        super().__init__(parent)
        self.setWindowTitle("Tiện ích Điểm vnEdu / SMAS — Thống kê & Nhận xét TT 22/2021")
        self.setMinimumWidth(620)
        self._last_csv = ""
        self._last_docx = ""

        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(10)

        hint = QLabel(
            "Chọn tệp bảng điểm Excel (.xlsx) hoặc (.csv) xuất từ vnEdu / SMAS. "
            "Công cụ chạy cục bộ tức thì (không tốn quota AI): tự thống kê tỉ lệ Tốt – Khá – Đạt – Chưa đạt theo Thông tư 22/2021 "
            "và tạo sẵn nhận xét học bạ cá nhân hóa không trùng lặp."
        )
        hint.setWordWrap(True)
        hint.setStyleSheet("color: #475569; font-size: 13px;")
        lay.addWidget(hint)

        r1 = QHBoxLayout()
        r1.addWidget(QLabel("File bảng điểm:"))
        self.ed_in = QLineEdit()
        self.ed_in.setPlaceholderText("Chọn file .xlsx hoặc .csv xuất từ vnEdu / SMAS...")
        btn_in = QPushButton("Chọn file...")
        btn_in.clicked.connect(self._pick_in)
        r1.addWidget(self.ed_in, 1)
        r1.addWidget(btn_in)
        lay.addLayout(r1)

        r2 = QHBoxLayout()
        r2.addWidget(QLabel("Môn học:"))
        self.cb_mon = QComboBox()
        self.cb_mon.setEditable(True)
        self.cb_mon.addItems(["Toán", "Tin học", "Khoa học tự nhiên", "Ngữ văn", "Tiếng Anh", "HĐTN"])
        r2.addWidget(self.cb_mon, 1)
        r2.addSpacing(10)
        r2.addWidget(QLabel("Lớp (nếu file chưa có):"))
        self.ed_lop = QLineEdit()
        self.ed_lop.setPlaceholderText("VD: 8A1")
        r2.addWidget(self.ed_lop, 1)
        lay.addLayout(r2)

        r3 = QHBoxLayout()
        r3.addWidget(QLabel("Thư mục lưu:"))
        self.ed_out = QLineEdit(default_out_dir)
        btn_out = QPushButton("Thư mục...")
        btn_out.clicked.connect(self._pick_out)
        r3.addWidget(self.ed_out, 1)
        r3.addWidget(btn_out)
        lay.addLayout(r3)

        self.lbl_res = QLabel("")
        self.lbl_res.setWordWrap(True)
        self.lbl_res.setStyleSheet("font-size: 13px; font-weight: 600; color: #0f766e; padding: 6px 0;")
        lay.addWidget(self.lbl_res)

        btns = QHBoxLayout()
        self.btn_run = QPushButton("📊 Phân tích && Xuất (.csv + .docx)")
        self.btn_run.setObjectName("primaryButton")
        self.btn_run.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_run.clicked.connect(self._run)
        self.btn_open_csv = QPushButton("Mở Excel (.csv)")
        self.btn_open_csv.setEnabled(False)
        self.btn_open_csv.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(self._last_csv)))
        self.btn_open_docx = QPushButton("Mở Word (.docx)")
        self.btn_open_docx.setEnabled(False)
        self.btn_open_docx.clicked.connect(lambda: QDesktopServices.openUrl(QUrl.fromLocalFile(self._last_docx)))
        btn_close = QPushButton("Đóng")
        btn_close.clicked.connect(self.accept)

        btns.addWidget(self.btn_run)
        btns.addWidget(self.btn_open_csv)
        btns.addWidget(self.btn_open_docx)
        btns.addStretch(1)
        btns.addWidget(btn_close)
        lay.addLayout(btns)

    def _pick_in(self) -> None:
        p, _ = QFileDialog.getOpenFileName(
            self, "Chọn bảng điểm vnEdu / SMAS", "", "Bảng điểm (*.xlsx *.csv);;Tất cả (*.*)"
        )
        if p:
            self.ed_in.setText(p)

    def _pick_out(self) -> None:
        d = QFileDialog.getExistingDirectory(self, "Chọn thư mục lưu kết quả", self.ed_out.text().strip() or str(Path.home()))
        if d:
            self.ed_out.setText(d)

    def _run(self) -> None:
        in_p = Path(self.ed_in.text().strip())
        out_d = Path(self.ed_out.text().strip() or str(Path.home() / "Documents" / "TroLyCaNhan_Output"))
        ok, msg, stats = analyze_vnedu_excel(in_p, out_d, self.cb_mon.currentText().strip(), self.ed_lop.text().strip())
        if not ok:
            self.lbl_res.setStyleSheet("font-size: 13px; font-weight: 600; color: #b91c1c;")
            self.lbl_res.setText(f"❌ {msg}")
            return
        self._last_csv = stats.get("csv_path", "")
        self._last_docx = stats.get("docx_path", "")
        self.btn_open_csv.setEnabled(bool(self._last_csv))
        self.btn_open_docx.setEnabled(bool(self._last_docx))
        self.lbl_res.setStyleSheet("font-size: 13px; font-weight: 600; color: #047857;")
        self.lbl_res.setText(f"✓ {msg}\n• Excel/CSV: {Path(self._last_csv).name}\n• Word báo cáo: {Path(self._last_docx).name}")


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle(f"{APP_NAME} — v{APP_VERSION}")
        self.resize(1380, 860)
        self.setMinimumSize(1040, 680)

        self.cfg = load_settings()
        self.worker: AcliWorker | None = None
        self._grouped_models: dict[str, dict[str, str]] = {}
        self._acli_installed = False
        self._acli_logged_in = False
        self._acli_detail = ""
        self._quota_rows: list[dict] = []
        self._quota_thread: _QuotaFetchThread | None = None
        self._active_tag = ""
        self._active_verify_kind = ""
        self._session_verify_kind = ""
        self._session_label = ""
        self._last_session_id = ""
        self._file_backups: list[tuple[str, str]] = []  # (orig_path, backup_path)
        self._chat_history: list[tuple[str, str]] = []
        self._output_dir = ""
        self._result_path = ""

        central = QWidget()
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # 1. Header đậm sang trọng
        root.addWidget(self._build_header())

        # 2. Thanh 6 Tab nằm ngang nổi 3D (có đổ bóng & gradient rực rỡ khi chọn)
        self.stack = QStackedWidget()

        self.tab_khbd = SimpleModuleTab(
            slug="01_KHBD",
            title="Tạo Kế hoạch bài dạy (KHBD)",
            subtitle="Soạn KHBD chuẩn Công văn 5512, đối chiếu Phụ lục 3 / PPCT: Khung Năng lực số (NLS) bắt buộc 100% phải soạn in đậm nghiêng; nếu Phụ lục có Khung năng lực AI thì soạn lồng ghép bình thường.",
            button_label="Tạo KHBD",
            dialog_cls=KhbdInfoDialog,
            prompt_builder=build_khbd_prompt,
            input_label="Bước 1 — Chọn File PDF bài học hoặc Thư mục chứa PDF",
            extra_ref_label="Bước 2 — Phụ lục 3 / PPCT (đối chiếu số tiết & mã NLS)",
            extra_ref_setting_key="last_khbd_ref_dir",
            extra_ref_default=str(TROLYTHIEN_DIR / "3_DUYET_GIAO_AN" / "Dau_vao"),
            allow_attachments=True,
            attachments_label="Đính kèm tài liệu mở rộng (đề thi, đề cương, ma trận, phiếu bài tập...)",
            merge_checkbox_label="Ghép thành 1 file hoàn chỉnh + Biểu mẫu ký duyệt cuối file",
            inclusive_checkbox_label="Có học sinh hòa nhập (lồng ghép Mục tiêu & Tiến trình dạy học)",
        )
        self.tab_ktnb = SimpleModuleTab(
            slug="02_BaoCao_KTNB",
            title="Báo cáo Kiểm tra nội bộ",
            subtitle="Soạn Báo cáo / Biên bản kiểm tra nội bộ chuẩn Nghị định 30/2020 theo hợp đồng trợ lý (tự in chữ đỏ các số liệu cần rà soát).",
            button_label="Tạo Báo cáo KTNB",
            dialog_cls=KtnbInfoDialog,
            prompt_builder=build_ktnb_prompt,
        )
        self.tab_bienban = SimpleModuleTab(
            slug="03_BienBan_HopTo",
            title="Biên bản họp tổ theo năm học",
            subtitle="Soạn Biên bản họp Tổ chuyên môn chuẩn 3 phần bắt buộc & Kế hoạch gối đầu theo hợp đồng; tự động xuất kèm file JSON gối đầu nội dung để kỳ họp sau đối chiếu đánh giá chính xác.",
            button_label="Tạo Biên bản",
            dialog_cls=BienBanInfoDialog,
            prompt_builder=build_bien_ban_prompt,
            input_label="Bước 1 — Chọn File hoặc Thư mục dữ liệu cuộc họp (báo cáo, kết quả duyệt KHBD, ghi chú...)",
            extra_prev_label="Bước 2 — File JSON Biên bản kỳ trước (tùy chọn — đối chiếu đánh giá kế hoạch gối đầu)",
            extra_prev_setting_key="last_bienban_prev_json",
            extra_prev_placeholder="Để trống nếu là cuộc họp đầu năm; chọn file ket_qua_bien_ban_hop_to_*.json kỳ trước...",
        )
        self.tab_baocao = SimpleModuleTab(
            slug="04_Tao_BaoCao",
            title="Tạo Báo cáo (theo hợp đồng Trợ lý Thiên)",
            subtitle="Soạn Báo cáo chuyên môn, Kế hoạch & Báo cáo tháng tổ Toán – Tin, Sơ kết/Tổng kết, Tờ trình chuẩn Nghị định 30/2020 (xuất đồng thời đúng 2 tệp: .docx và .tex). Hỗ trợ điền trực tiếp vào file Word mẫu nếu chọn ở Bước 2.",
            button_label="Tạo Báo cáo",
            dialog_cls=BaoCaoChungInfoDialog,
            prompt_builder=build_baocao_chung_prompt,
            input_label="Bước 1 — Chọn File hoặc Thư mục dữ liệu đầu vào",
            extra_ref_label="Bước 2 — File Word mẫu cần giữ nguyên khung (.docx — tùy chọn, để trống nếu soạn mới)",
            extra_ref_setting_key="last_baocao_template",
            extra_ref_default="",
        )
        self.tab_dethi = DeThiLatexTab()
        self.tab_ghiam = GhiAmTab()
        self.tab_duyet_khbd = SimpleModuleTab(
            slug="07_Duyet_KHBD",
            title="Duyệt Kế hoạch bài dạy (KHBD) theo hợp đồng",
            subtitle="Thẩm định KHBD theo CV 5512, đối chiếu PPCT & các Phụ lục (PL1, PL2, PL3, PL4...); Khung Năng lực số (NLS) bắt buộc in đậm nghiêng, AI dạy riêng không bắt buộc vào KHBD; xuất 3 nhóm tệp Word + file JSON theo dõi tiến độ/gối đầu cho tháng sau.",
            button_label="Duyệt KHBD",
            dialog_cls=DuyetKhbdInfoDialog,
            prompt_builder=build_duyet_khbd_prompt,
            input_label="Bước 1 — Chọn File hoặc Thư mục KHBD cần duyệt",
            extra_ref_label="Bước 2 — Thư mục PPCT, Phụ lục (PL1, PL2, PL3, PL4...) & tài liệu đối chiếu",
            extra_ref_setting_key="last_duyet_ref_dir",
            extra_ref_default=str(TROLYTHIEN_DIR / "3_DUYET_GIAO_AN" / "Dau_vao"),
            extra_prev_label="Bước 3 — File JSON kết quả duyệt tháng trước (tùy chọn — đối chiếu tiến độ & gối đầu)",
            extra_prev_setting_key="last_duyet_prev_json",
        )

        tab_defs = [
            ("1. Tạo KHBD", self.tab_khbd, "khbd"),
            ("2. Báo cáo KTNB", self.tab_ktnb, "ktnb"),
            ("3. Biên bản họp tổ", self.tab_bienban, "bienban"),
            ("4. Tạo Báo cáo", self.tab_baocao, "ktnb"),
            ("5. Đề thi LaTeX && PPT", self.tab_dethi, ""),
            ("6. Chuyển ghi âm", self.tab_ghiam, ""),
            ("7. Duyệt KHBD", self.tab_duyet_khbd, "ktnb"),
        ]

        nav_bar = QFrame()
        nav_bar.setObjectName("navRibbon")
        nav_shadow = QGraphicsDropShadowEffect(nav_bar)
        nav_shadow.setBlurRadius(16)
        nav_shadow.setOffset(0, 3)
        nav_shadow.setColor(QColor(15, 23, 42, 45))
        nav_bar.setGraphicsEffect(nav_shadow)

        nav_layout = QHBoxLayout(nav_bar)
        nav_layout.setContentsMargins(16, 8, 16, 10)
        nav_layout.setSpacing(8)

        self.nav_group = QButtonGroup(self)
        self.nav_group.setExclusive(True)
        self.nav_buttons: list[QPushButton] = []

        for idx, (label, widget, vkind) in enumerate(tab_defs):
            self.stack.addWidget(widget)
            btn = QPushButton(label)
            btn.setObjectName("ribbonTab")
            btn.setCheckable(True)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setMinimumHeight(38)
            self.nav_group.addButton(btn, idx)
            self.nav_buttons.append(btn)
            nav_layout.addWidget(btn, 1)
            if isinstance(widget, SimpleModuleTab):
                widget.request_run_dirs.connect(
                    lambda p, o, lbl, dirs, vk=vkind: self.start_acli(p, o, lbl, "simple", vk, extra_dir_list=dirs)
                )
            elif isinstance(widget, GhiAmTab):
                widget.request_run.connect(
                    lambda p, o, lbl, vk=vkind: self.start_acli(p, o, lbl, "simple", vk)
                )

        self.nav_group.idClicked.connect(self._on_tab_switched)
        self.nav_buttons[4].setChecked(True)
        self.stack.setCurrentIndex(4)

        self.tab_dethi.request_run_tagged.connect(self.start_acli)
        self.tab_dethi.request_open_duyet_de.connect(self._open_duyet_de_dialog)
        self.tab_dethi.notify_status.connect(self._on_local_notify)
        self.tab_dethi.stop_requested.connect(self.stop_acli)

        # 3. Khu vực Phiên làm việc & Khung Chat AI chung nổi bật ở đáy + Thanh tiến trình nổi phía trên
        self.log_panel = LogPanel()
        self.log_panel.stop_clicked.connect(self.stop_acli)
        self.log_panel.open_folder_clicked.connect(self.open_output_folder)
        self.log_panel.open_result_clicked.connect(self.open_result_file)
        self.log_panel.undo_file_clicked.connect(self._on_undo_active_file)
        self.log_panel.chat_submitted.connect(self._on_global_chat_submitted)
        self.log_panel.new_session_clicked.connect(self._on_new_chat_session)
        # Tab 5 khởi đầu là khung A4 rộng nên thu gọn chat mặc định; sang Tab 1..4 & 6 tự mở rộng nổi bật
        self.log_panel.set_chat_expanded(False)

        root.addWidget(nav_bar)
        root.addWidget(self.log_panel.top_banner)
        root.addWidget(self.stack, 1)
        root.addWidget(self.log_panel)

        self.setCentralWidget(central)

        self._check_thread = _AcliCheckThread(self)
        self._check_thread.done.connect(self._on_acli_checked)
        self._check_thread.start()

        self._upd_thread: _UpdateCheckThread | None = None
        self._upd_silent = True
        QTimer.singleShot(2500, lambda: self._check_update_online(silent=True))

    @property
    def tabs(self) -> QStackedWidget:
        """Tương thích kiểm thử count()."""
        return self.stack

    def _build_header(self) -> QFrame:
        bar = QFrame()
        bar.setObjectName("topHeader")
        hl = QHBoxLayout(bar)
        hl.setContentsMargins(18, 10, 18, 8)
        hl.setSpacing(10)

        logo = QLabel()
        logo.setObjectName("brandLogo")
        icon_png = APP_DIR / "assets" / "app_icon.png"
        if icon_png.is_file():
            logo.setPixmap(
                QPixmap(str(icon_png)).scaled(
                    30,
                    30,
                    Qt.AspectRatioMode.KeepAspectRatio,
                    Qt.TransformationMode.SmoothTransformation,
                )
            )
            hl.addWidget(logo)

        brand = QLabel("TRỢ LÝ HOÀNG THIÊN")
        brand.setObjectName("brand")

        ver_badge = QLabel(f"v{APP_VERSION}")
        ver_badge.setObjectName("brandBadge")
        ver_badge.setToolTip(f"{APP_NAME} phiên bản {APP_VERSION}")

        self._cur_model_family: str = self.cfg.get("model_family", "")
        self._cur_effort: str = (self.cfg.get("effort") or "medium").lower()
        self._cur_account_label: str = (self.cfg.get("account_label") or "").strip()
        self._cur_account_email: str = ""
        self._cur_quota_short: str = ""

        self.btn_tt22 = QPushButton("🧰 Tiện ích GV && Tổ CM")
        self.btn_tt22.setObjectName("statusPillWait")
        self.btn_tt22.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_tt22.setToolTip(
            "Kho tiện ích GV THCS & Tổ trưởng CM: Điểm TT 22, Soi lỗi Word cục bộ, Duyệt Đề cương/Ma trận/Đề thi, Phiếu dự giờ 5512, Xây dựng Phụ lục 1-2-3"
        )
        tools_menu = QMenu(self.btn_tt22)
        act_web_pc = QAction("🌐 Phân công CM && Lịch báo giảng (Đồng bộ Web 2 chiều)", self)
        act_web_pc.triggered.connect(self._open_phancong_web_dialog)
        act_lbg = QAction("📅 Lịch báo giảng && Gửi Email (Chế độ Offline)", self)
        act_lbg.triggered.connect(self._open_lich_bao_giang_dialog)
        act_tt22 = QAction("📊 Thống kê Điểm && Nhận xét học bạ (vnEdu/SMAS — TT 22)", self)
        act_tt22.triggered.connect(self._open_tt22_dialog)
        act_soi = QAction("🔍 Soi lỗi nhanh tệp Word (.docx) cục bộ (0 quota AI)", self)
        act_soi.triggered.connect(self._open_soi_loi_dialog)
        act_duyet_de = QAction("✅ Duyệt Đề cương • Ma trận && Đặc tả • Bộ Đề thi (GK/CK)", self)
        act_duyet_de.triggered.connect(self._open_duyet_de_dialog)
        act_du_gio = QAction("📝 Lập Phiếu dự giờ && Đánh giá tiết dạy (12 tiêu chí CV 5512)", self)
        act_du_gio.triggered.connect(self._open_phieu_du_gio_dialog)
        act_phu_luc = QAction("📋 Xây dựng Phụ lục 1, 2, 3 đầu năm học (NLS / AI)", self)
        act_phu_luc.triggered.connect(self._open_phu_luc_dialog)
        tools_menu.addAction(act_web_pc)
        tools_menu.addAction(act_lbg)
        tools_menu.addAction(act_tt22)
        tools_menu.addAction(act_soi)
        tools_menu.addSeparator()
        tools_menu.addAction(act_duyet_de)
        tools_menu.addAction(act_du_gio)
        tools_menu.addAction(act_phu_luc)
        self.btn_tt22.setMenu(tools_menu)

        self.btn_settings = QPushButton("⚙ Cài đặt • Đang kiểm tra ACLI...")
        self.btn_settings.setObjectName("statusPillWait")
        self.btn_settings.setCursor(Qt.CursorShape.PointingHandCursor)
        self.btn_settings.setToolTip("Bấm mở Cài đặt: Đổi tài khoản ACLI, Nạp Hồ sơ Tổ (.json), chọn Model AI, Mức độ và xem Hạn mức")
        self.btn_settings.clicked.connect(self._open_settings_dialog)

        hl.addWidget(brand)
        hl.addWidget(ver_badge)
        hl.addStretch(1)
        hl.addWidget(self.btn_tt22)
        hl.addWidget(self.btn_settings)
        return bar

    def _refresh_settings_btn_label(self) -> None:
        if not self._acli_installed:
            self.btn_settings.setText("⚙ Cài đặt • Chưa cài ACLI")
            self.btn_settings.setObjectName("statusPillBad")
        elif not self._acli_logged_in:
            self.btn_settings.setText("⚙ Cài đặt • Chưa đăng nhập ACLI")
            self.btn_settings.setObjectName("statusPillBad")
        else:
            mod_lbl = self._cur_model_family or "Mặc định"
            eff_lbl = self._cur_effort.capitalize()
            acc_display = self._cur_account_email or self._cur_account_label
            acc_part = f"{acc_display} • " if acc_display else ""
            q_part = f" • {self._cur_quota_short}" if self._cur_quota_short else ""
            self.btn_settings.setText(f"⚙ {acc_part}{mod_lbl} ({eff_lbl}){q_part}")
            self.btn_settings.setObjectName("statusPillOk")
        self.btn_settings.style().unpolish(self.btn_settings)
        self.btn_settings.style().polish(self.btn_settings)

    def _on_acli_checked(self, installed: bool, logged_in: bool, info: str, models: list) -> None:
        self._acli_installed = installed
        self._acli_logged_in = logged_in
        self._acli_detail = info
        self._cur_account_email = info.strip() if (logged_in and "@" in (info or "")) else ""
        if self._cur_account_email:
            hist = list(self.cfg.get("account_labels_history") or [])
            if self._cur_account_email not in hist:
                hist.insert(0, self._cur_account_email)
                self.cfg = save_settings({"account_labels_history": hist[:10]})
        self._grouped_models = group_models_by_family(models or [])
        if self._cur_model_family and self._cur_model_family not in self._grouped_models:
            self._cur_model_family = ""
        self._refresh_settings_btn_label()

        if not installed or not logged_in:
            self._open_setup_dialog()
        else:
            self._fetch_quota_background()

    def _fetch_quota_background(self) -> None:
        if self._quota_thread is not None and self._quota_thread.isRunning():
            return
        self._quota_thread = _QuotaFetchThread(self)
        self._quota_thread.done.connect(self._on_quota_fetched)
        self._quota_thread.start()

    def _on_quota_fetched(self, ok: bool, rows: list, _err: str) -> None:
        if not ok or not rows:
            return
        self._quota_rows = rows
        summary_lines = [
            f"{r['group']} — {r['limit_type'].replace(' Limit Remaining', '')}: Đã dùng {r['used']}% | Còn {r['remaining']}%"
            for r in rows
        ]
        self.btn_settings.setToolTip("Bấm mở Cài đặt / Đổi tài khoản:\n" + "\n".join(summary_lines))
        gem_5h = next((r for r in rows if "gemini" in r["group"].lower() and "five" in r["limit_type"].lower()), None)
        if gem_5h:
            self._cur_quota_short = f"Còn {gem_5h['remaining']}%"
            self._refresh_settings_btn_label()

    def _open_tt22_dialog(self) -> None:
        out_d = self._output_dir or self.cfg.get("last_output_dir") or str(Path.home() / "Documents" / "TroLyCaNhan_Output")
        dlg = _VneduTt22Dialog(out_d, self)
        dlg.exec()

    def _open_soi_loi_dialog(self) -> None:
        dlg = SoiLoiDocxDialog(self)
        dlg.exec()

    def _open_phancong_web_dialog(self) -> None:
        out_d = self._output_dir or self.cfg.get("last_output_dir") or str(Path.home() / "Downloads")
        dlg = PhanCongWebDialog(out_d, parent=self)
        dlg.showMaximized()
        dlg.exec()

    def _open_lich_bao_giang_dialog(self) -> None:
        out_d = self._output_dir or self.cfg.get("last_output_dir") or str(Path.home() / "Documents" / "TroLyCaNhan_Output")
        dlg = LichBaoGiangDialog(out_d, parent=self)
        dlg.exec()

    def _open_duyet_de_dialog(self) -> None:
        out_d = self._output_dir or self.cfg.get("last_output_dir") or str(Path.home() / "Documents" / "TroLyCaNhan_Output")
        ppct = self.cfg.get("last_duyet_ref_dir", "")
        dlg = DuyetDeDialog(out_d, default_ppct=ppct, parent=self)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        v = dlg.values()
        out_p = Path(v["output_dir"] or out_d)
        prompt = build_duyet_de_prompt(
            input_path=v["input_path"],
            output_dir=out_p,
            ky_kiem_tra=v["ky_kiem_tra"],
            pham_vi_duyet=v["pham_vi_duyet"],
            mon_khoi=v["mon_khoi"],
            ppct_dir=v["ppct_dir"],
            notes=v["notes"],
        )
        dirs: list[str] = []
        for raw_p in (v["input_path"], v["ppct_dir"]):
            if raw_p and Path(raw_p).exists():
                pp = Path(raw_p)
                dirs.append(str(pp.resolve() if pp.is_dir() else pp.resolve().parent))
        self.start_acli(prompt, str(out_p), f"Duyệt hồ sơ kiểm tra ({v['mon_khoi']})", "simple", "ktnb", extra_dir_list=dirs)

    def _open_phieu_du_gio_dialog(self) -> None:
        out_d = self._output_dir or self.cfg.get("last_output_dir") or str(Path.home() / "Documents" / "TroLyCaNhan_Output")
        dlg = PhieuDuGioDialog(out_d, parent=self)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        v = dlg.values()
        out_p = Path(v["output_dir"] or out_d)
        prompt = build_phieu_du_gio_prompt(
            input_path=v["input_path"],
            output_dir=out_p,
            giao_vien_day=v["giao_vien_day"],
            mon_lop=v["mon_lop"],
            ten_bai=v["ten_bai"],
            ngay_du=v["ngay_du"],
            notes=v["notes"],
        )
        dirs: list[str] = []
        if v["input_path"] and Path(v["input_path"]).exists():
            pp = Path(v["input_path"])
            dirs.append(str(pp.resolve() if pp.is_dir() else pp.resolve().parent))
        self.start_acli(prompt, str(out_p), f"Phiếu dự giờ CV 5512 ({v['mon_lop']})", "simple", "ktnb", extra_dir_list=dirs)

    def _open_phu_luc_dialog(self) -> None:
        out_d = self._output_dir or self.cfg.get("last_output_dir") or str(Path.home() / "Documents" / "TroLyCaNhan_Output")
        dlg = PhuLuc123Dialog(out_d, parent=self)
        if dlg.exec() != dlg.DialogCode.Accepted:
            return
        v = dlg.values()
        out_p = Path(v["output_dir"] or out_d)
        prompt = build_phu_luc_123_prompt(
            input_path=v["input_path"],
            output_dir=out_p,
            loai_phu_luc=v["loai_phu_luc"],
            mon_lop=v["mon_lop"],
            nam_hoc=v["nam_hoc"],
            nls_enabled=v["nls_enabled"],
            nls_mode=v["nls_mode"],
            nls_value=v["nls_value"],
            ai_enabled=v["ai_enabled"],
            ai_mode=v["ai_mode"],
            ai_value=v["ai_value"],
            inclusive=v["inclusive"],
            clil=v["clil"],
            notes=v["notes"],
        )
        dirs: list[str] = []
        if v["input_path"] and Path(v["input_path"]).exists():
            pp = Path(v["input_path"])
            dirs.append(str(pp.resolve() if pp.is_dir() else pp.resolve().parent))
        self.start_acli(prompt, str(out_p), f"Xây dựng Phụ lục ({v['mon_lop']})", "simple", "ktnb", extra_dir_list=dirs)

    def _backup_file_before_edit(self, target: Path) -> None:
        if not target.is_file():
            return
        try:
            bdir = RUNTIME_DIR / "file_backups"
            bdir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")[:19]
            bpath = bdir / f"{target.stem}__{stamp}{target.suffix}"
            shutil.copy2(target, bpath)
            self._file_backups.append((str(target.resolve()), str(bpath.resolve())))
            # Giới hạn tối đa 20 bản sao lưu gần nhất để không tốn ổ đĩa
            all_b = sorted(bdir.glob("*"), key=lambda x: x.stat().st_mtime, reverse=True)
            for old_f in all_b[20:]:
                old_f.unlink(missing_ok=True)
            self.log_panel.set_undo_available(len(self._file_backups))
        except OSError:
            pass

    def _on_undo_active_file(self) -> None:
        if not self._file_backups:
            return
        orig_str, bak_str = self._file_backups.pop()
        orig_p, bak_p = Path(orig_str), Path(bak_str)
        if not bak_p.is_file():
            self.log_panel.set_undo_available(len(self._file_backups))
            QMessageBox.warning(self, "Không tìm thấy bản sao lưu", f"Tệp dự phòng không còn tồn tại:\n{bak_p}")
            return
        try:
            shutil.copy2(bak_p, orig_p)
            self.log_panel.set_undo_available(len(self._file_backups))
            self.log_panel.append_chat(
                "Hệ thống",
                f"↩ Đã khôi phục nguyên trạng <b>{orig_p.name}</b> về phiên bản trước khi chỉnh sửa.",
                role="system",
            )
            if orig_p.suffix.lower() == ".tex" and self.tab_dethi.current_tex_path == orig_p:
                self.tab_dethi.load_tex_file(orig_p)
        except OSError as exc:
            QMessageBox.warning(self, "Lỗi khôi phục", f"Không khôi phục được tệp (hãy đóng Word nếu đang mở tệp):\n{exc}")

    def _open_settings_dialog(self) -> None:
        dlg = _SettingsDialog(
            installed=self._acli_installed,
            logged_in=self._acli_logged_in,
            detail=self._acli_detail,
            grouped_models=self._grouped_models,
            cur_family=self._cur_model_family,
            cur_effort=self._cur_effort,
            quota_rows=self._quota_rows,
            cur_account_label=self._cur_account_email or self._cur_account_label,
            account_labels_history=self.cfg.get("account_labels_history", ["Gmail chính", "Gmail phụ"]),
            cur_theme=self.cfg.get("ui_theme", "navy_default"),
            cur_update_url=self.cfg.get("update_url", DEFAULT_UPDATE_URL),
            parent=self,
        )
        dlg.ai_config_changed.connect(self._on_ai_config_changed)
        dlg.account_changed.connect(self._recheck_acli_background)
        dlg.account_label_changed.connect(self._on_account_label_changed)
        dlg.theme_changed.connect(self._on_theme_changed)
        dlg.update_url_changed.connect(lambda u: setattr(self, "cfg", save_settings({"update_url": u or DEFAULT_UPDATE_URL})))
        dlg.check_update_requested.connect(lambda u: self._check_update_online(silent=False, override_url=u))
        if not self._quota_rows and self._acli_logged_in:
            dlg.refresh()
        dlg.exec()
        self._fetch_quota_background()

    def _check_update_online(self, silent: bool = False, override_url: str = "") -> None:
        if self._upd_thread is not None and self._upd_thread.isRunning():
            return
        self._upd_silent = silent
        url = (override_url or self.cfg.get("update_url") or DEFAULT_UPDATE_URL).strip()
        self._upd_thread = _UpdateCheckThread(url, self)
        self._upd_thread.done.connect(self._on_update_checked)
        self._upd_thread.start()

    def _on_update_checked(self, info: dict) -> None:
        if not info.get("ok"):
            if not self._upd_silent:
                QMessageBox.information(self, "Kiểm tra cập nhật Online", info.get("error", "Không kiểm tra được."))
            return
        if not info.get("has_update"):
            if not self._upd_silent:
                QMessageBox.information(
                    self,
                    "Đã là phiên bản mới nhất",
                    f"{APP_NAME} đang ở phiên bản mới nhất (v{APP_VERSION}).",
                )
            return
        latest = info.get("latest_version", "")
        changelog = info.get("changelog") or "(Không có ghi chú thay đổi)"
        rdate = f" ({info.get('release_date')})" if info.get("release_date") else ""
        ans = QMessageBox.question(
            self,
            f"Có bản cập nhật mới v{latest}!",
            f"{APP_NAME} có phiên bản mới: v{latest}{rdate}\n"
            f"(Phiên bản hiện tại: v{APP_VERSION})\n\n"
            f"Nội dung cập nhật:\n{changelog}\n\n"
            "Thầy có muốn tải về và tự động cập nhật ngay bây giờ không?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
        )
        if ans != QMessageBox.StandardButton.Yes:
            return
        dl_dlg = _UpdateProgressDialog(
            latest_ver=latest,
            download_url=info.get("download_url", ""),
            expected_sha256=info.get("sha256", ""),
            parent=self,
        )
        dl_dlg.exec()
        if dl_dlg.applied:
            QApplication.quit()

    def _on_theme_changed(self, theme_id: str) -> None:
        tid = (theme_id or "navy_default").strip()
        self.cfg = save_settings({"ui_theme": tid})
        app = QApplication.instance()
        if app is not None:
            app.setStyleSheet(get_theme_qss(tid))

    def _on_account_label_changed(self, label: str) -> None:
        self._cur_account_label = (label or "").strip()
        hist = list(self.cfg.get("account_labels_history") or ["Gmail chính", "Gmail phụ"])
        if self._cur_account_label and self._cur_account_label not in hist:
            hist.insert(0, self._cur_account_label)
            hist = hist[:10]
        self.cfg = save_settings({
            "account_label": self._cur_account_label,
            "account_labels_history": hist,
        })
        self._refresh_settings_btn_label()

    def _recheck_acli_background(self) -> None:
        if getattr(self, "_check_thread", None) is not None and self._check_thread.isRunning():
            return
        self._check_thread = _AcliCheckThread(self)
        self._check_thread.done.connect(self._on_acli_checked)
        self._check_thread.start()

        self._upd_thread: _UpdateCheckThread | None = None
        self._upd_silent = True
        QTimer.singleShot(2500, lambda: self._check_update_online(silent=True))

    def closeEvent(self, event) -> None:
        if self.worker is not None and self.worker.isRunning():
            self.worker.stop()
            _detach_thread(self.worker)
        _detach_thread(getattr(self, "_check_thread", None))
        _detach_thread(getattr(self, "_quota_thread", None))
        super().closeEvent(event)

    def _open_setup_dialog(self) -> None:
        dlg = AcliSetupDialog(self._acli_installed, self._acli_logged_in, self._acli_detail, self)
        dlg.setup_completed.connect(self._on_acli_checked)
        dlg.exec()

    def _selected_model_and_effort(self) -> tuple[str, str]:
        family = self._cur_model_family or ""
        effort = self._cur_effort or "medium"
        model_id = resolve_model_id(self._grouped_models, family, effort)
        return model_id, effort

    def _on_ai_config_changed(self, family: str = "", effort: str = "medium") -> None:
        self._cur_model_family = family
        self._cur_effort = (effort or "medium").lower()
        model_id = resolve_model_id(self._grouped_models, self._cur_model_family, self._cur_effort)
        save_settings({
            "model_family": self._cur_model_family,
            "effort": self._cur_effort,
            "model": model_id,
        })
        self._refresh_settings_btn_label()

    def _on_local_notify(self, message: str, result_path: str) -> None:
        self._result_path = result_path
        if result_path:
            self._output_dir = str(Path(result_path).parent)
        self.log_panel.append_log(message)
        self.log_panel.finish(True, message, bool(result_path and Path(result_path).exists()))

    def _on_tab_switched(self, idx: int) -> None:
        self.stack.setCurrentIndex(idx)
        # Trên các tab 1, 2, 3, 4, 6, 8 tự mở rộng khung Chat AI chung ở dưới cho nổi bật;
        # trên Tab 5 (soạn A4) & Tab 7 (đã có chat PPT riêng) thu gọn gọn gàng (vẫn mở được 1 bấm).
        self.log_panel.set_chat_expanded(idx in {0, 1, 2, 3, 5, 7})

    def _on_new_chat_session(self) -> None:
        if self.worker is not None and self.worker.isRunning():
            QMessageBox.information(self, "Đang xử lý", "Hãy đợi AI chạy xong hoặc bấm Dừng trước khi mở phiên mới.")
            return
        self._result_path = ""
        self._session_label = ""
        self._session_verify_kind = ""
        self._last_session_id = ""
        self._chat_history.clear()
        self.log_panel.clear_chat()

    def _on_global_chat_submitted(self, user_msg: str, attached_paths: list[str] | None = None) -> None:
        if self.worker is not None and self.worker.isRunning():
            QMessageBox.information(self, "Đang xử lý", "ACLI đang chạy tác vụ khác. Vui lòng đợi xong hoặc bấm Dừng.")
            return
        attached = [p for p in (attached_paths or []) if p and Path(p).exists()]
        attach_display = ""
        if attached:
            names = ", ".join(Path(p).name for p in attached)
            attach_display = f"\n📎 Đính kèm: {names}"
        self._chat_history.append(("Giáo viên", user_msg + attach_display))
        self.log_panel.append_chat("Bạn", user_msg + attach_display, role="user")

        out_dir = self._output_dir or self.cfg.get("last_output_dir") or str(Path.home() / "Documents" / "TroLyCaNhan_Output")
        hist_lines = [f"- {who}: {txt}" for who, txt in self._chat_history[-6:]]
        hist_block = "\n".join(hist_lines)

        extra_dirs: list[str] = []
        # Tự động nhận diện File/Thư mục Bước 1 & Bước 2 của Tab đang mở để AI biết ngay kể cả khi chưa bấm đính kèm lại!
        tab_ctx_block = ""
        cur_w = self.stack.currentWidget()
        if isinstance(cur_w, SimpleModuleTab):
            t_in = cur_w.input_picker.path()
            t_ref = cur_w.ref_picker.path() if getattr(cur_w, "ref_picker", None) is not None else ""
            t_out = cur_w.output_picker.path()
            if t_out:
                out_dir = t_out
            ctx_lines: list[str] = []
            if t_in and Path(t_in).exists():
                p_in = Path(t_in)
                d_in = str(p_in.resolve() if p_in.is_dir() else p_in.resolve().parent)
                if d_in not in extra_dirs:
                    extra_dirs.append(d_in)
                ctx_lines.append(f"- Nguồn đầu vào Bước 1: `{p_in.resolve()}`")
            if t_ref and Path(t_ref).exists():
                p_ref = Path(t_ref)
                d_ref = str(p_ref.resolve() if p_ref.is_dir() else p_ref.resolve().parent)
                if d_ref not in extra_dirs:
                    extra_dirs.append(d_ref)
                ctx_lines.append(f"- Thư mục PPCT / Phụ lục đối chiếu (Bước 2): `{p_ref.resolve()}`")
            t_prev = cur_w.prev_picker.path() if getattr(cur_w, "prev_picker", None) is not None else ""
            if t_prev and Path(t_prev).exists():
                p_prev = Path(t_prev)
                d_prev = str(p_prev.resolve() if p_prev.is_dir() else p_prev.resolve().parent)
                if d_prev not in extra_dirs:
                    extra_dirs.append(d_prev)
                ctx_lines.append(f"- File JSON kết quả duyệt tháng trước (Bước 3): `{p_prev.resolve()}`")
            t_atts = [p for p in getattr(cur_w, "attached_paths", []) if p and Path(p).exists()]
            if t_atts:
                for ap in t_atts:
                    pa = Path(ap)
                    da = str(pa.resolve() if pa.is_dir() else pa.resolve().parent)
                    if da not in extra_dirs:
                        extra_dirs.append(da)
                ctx_lines.append("- Tài liệu đính kèm mở rộng: " + ", ".join(f"`{Path(p).resolve()}`" for p in t_atts))
            if ctx_lines:
                ctx_lines.append(f"- Thư mục xuất kết quả: `{Path(out_dir).resolve()}`")
                tab_ctx_block = f"\nNGỮ CẢNH TAB ĐANG MỞ ({cur_w.title}):\n" + "\n".join(ctx_lines) + "\n"
        attach_block = tab_ctx_block
        if attached:
            attach_lines: list[str] = []
            for p_str in attached:
                p = Path(p_str)
                kind_lbl = "Thư mục" if p.is_dir() else "Tệp"
                attach_lines.append(f"- [{kind_lbl}] `{p.resolve()}`")
                d_str = str(p.resolve() if p.is_dir() else p.resolve().parent)
                if d_str not in extra_dirs:
                    extra_dirs.append(d_str)
            attach_block = "\nTỆP / THƯ MỤC ĐÍNH KÈM TRONG TIN NHẮN NÀY (hãy đọc kỹ):\n" + "\n".join(attach_lines) + "\n"

        active_file = Path(self._result_path) if (self._result_path and Path(self._result_path).is_file()) else None
        if active_file is not None:
            self._backup_file_before_edit(active_file)
            prompt = (
                "Bạn là Trợ lý Sư phạm Hoàng Thiên. Giáo viên đang **trao đổi trực tiếp / phản biện / hoặc yêu cầu chỉnh sửa** "
                "dựa trên kết quả phiên làm việc hiện tại.\n\n"
                f"TỆP THÀNH PHẨM HIỆN TẠI: `{active_file.resolve()}`\n"
                f"THƯ MỤC KẾT QUẢ: `{active_file.parent.resolve()}`\n"
                f"{attach_block}\n"
                f"LỊCH SỬ TRAO ĐỔI TRONG PHIÊN:\n{hist_block}\n\n"
                f"TIN NHẮN MỚI NHẤT CỦA GIÁO VIÊN:\n{user_msg}\n\n"
                "QUY TẮC PHÂN LOẠI & XỬ LÝ BẮT BUỘC:\n"
                "1. **NẾU GIÁO VIÊN ĐANG HỎI, CHẤT VẤN, TRAO ĐỔI HOẶC PHẢN BIỆN** (chưa ra lệnh sửa tệp): "
                "Hãy đọc kỹ tệp hiện tại & nguồn đầu vào, **trả lời thẳng thắn, cụ thể, đầy đủ dẫn chứng** (tên tệp, số trang, lý do rõ ràng) bằng tiếng Việt; KHÔNG cần ghi đè lại tệp nếu không có yêu cầu sửa.\n"
                "2. **NẾU GIÁO VIÊN YÊU CẦU CHỈNH SỬA, BỔ SUNG, ĐỔI XẾP LOẠI HOẶC CẬP NHẬT LẠI KẾT QUẢ:** "
                f"BẮT BUỘC mở và cập nhật thực sự bằng Python vào `{active_file.resolve()}` (và đồng bộ các tệp liên quan trong `{active_file.parent.resolve()}` như Biên bản, Bản copy hệ thống, Phiếu cá nhân, JSON tháng nếu là đợt duyệt KHBD), "
                "giữ nguyên phần đã tốt, và liệt kê ngắn gọn chính xác những gì vừa sửa trong câu trả lời.\n"
                f"3. Nếu có sửa tệp thì dòng cuối cùng in: `KET_QUA: {active_file.resolve()}`.\n"
            )
            self.start_acli(
                prompt=prompt,
                output_dir=str(active_file.parent),
                task_label=f"Trao đổi / Chỉnh sửa ({active_file.name})",
                tag="global_chat",
                verify_kind="",
                extra_dir_list=extra_dirs,
            )
        else:
            prompt = (
                "Bạn là Trợ lý Sư phạm Hoàng Thiên. Giáo viên đang trao đổi trực tiếp với bạn trong phiên làm việc.\n"
                f"{attach_block}\n"
                f"LỊCH SỬ TRAO ĐỔI:\n{hist_block}\n\n"
                f"CÂU HỎI / YÊU CẦU MỚI NHẤT:\n{user_msg}\n\n"
                "Hãy đọc kỹ các tệp/thư mục đính kèm (nếu có) và trả lời rõ ràng, ngắn gọn, thiết thực bằng tiếng Việt. "
                f"Nếu giáo viên yêu cầu tạo tệp mới, lưu vào `{Path(out_dir).resolve()}` và kết thúc bằng dòng `KET_QUA: <đường dẫn tệp>`."
            )
            self.start_acli(
                prompt=prompt,
                output_dir=out_dir,
                task_label="Trao đổi trực tiếp với AI",
                tag="global_chat",
                verify_kind="",
                extra_dir_list=extra_dirs,
            )

    def start_acli(
        self,
        prompt: str,
        output_dir: str,
        task_label: str,
        tag: str = "simple",
        verify_kind: str = "",
        extra_dir_list: list[str] | None = None,
    ) -> None:
        if self.worker is not None and self.worker.isRunning():
            QMessageBox.information(self, "Đang xử lý", "ACLI đang chạy một tác vụ. Hãy đợi xong hoặc bấm Dừng.")
            return
        if not verify_kind:
            if tag == "convert_tex":
                verify_kind = "tex"
            elif tag == "regen_pptx":
                verify_kind = "pptx"
        self._output_dir = output_dir
        resume_sid = ""
        if tag != "global_chat":
            self._result_path = ""
            self._session_label = task_label
            self._session_verify_kind = verify_kind
            self._last_session_id = ""
            self.log_panel.append_chat(
                "Phiên làm việc",
                f"Bắt đầu tác vụ: <b>{task_label}</b>",
                role="system",
            )
        else:
            resume_sid = self._last_session_id
        self._active_tag = tag
        self._active_verify_kind = verify_kind
        self.log_panel.reset_for_run(f"Đang chạy: {task_label}")

        model_id, effort = self._selected_model_and_effort()
        # Tối ưu tốc độ: vẽ 1 hình lẻ / giải 1 câu lẻ tự ưu tiên mức độ 'low' để phản hồi nhanh gấp 2-3 lần
        if tag in {"draw_geometry", "solve_question"}:
            effort = "low"
            family = self._cur_model_family or ""
            if family:
                model_id = resolve_model_id(self._grouped_models, family, "low") or model_id
        # Tự động cấp quyền --add-dir cho thư mục xuất & mọi thư mục nguồn/ảnh nền (kể cả ổ D:\ / Desktop)
        extra_dirs: list[Path] = []
        out_p = Path(output_dir)
        out_p.mkdir(parents=True, exist_ok=True)
        extra_dirs.append(out_p)
        for d_str in (extra_dir_list or []):
            dp = Path(d_str)
            if dp.is_dir() and dp not in extra_dirs:
                extra_dirs.append(dp)
        last_in = (load_settings().get("last_input_path") or "").strip()
        if last_in:
            in_p = Path(last_in)
            in_dir = in_p if in_p.is_dir() else in_p.parent
            if in_dir.is_dir() and in_dir not in extra_dirs:
                extra_dirs.append(in_dir)

        self.worker = AcliWorker(
            prompt=prompt,
            output_dir=output_dir,
            model=model_id,
            effort=effort,
            verify_kind=verify_kind,
            max_rounds=2,
            extra_dirs=extra_dirs,
            task_tag=tag,
            resume_session_id=resume_sid,
            parent=self,
        )
        self.worker.signal_session_id.connect(self._on_session_id_captured)
        self.worker.signal_log.connect(self.log_panel.append_log)
        self.worker.signal_progress.connect(self.log_panel.set_progress)
        self.worker.signal_stage.connect(self.log_panel.set_stage)
        if tag in {"convert_tex", "nd30_ai", "solve_question", "draw_geometry", "regen_pptx"}:
            self.tab_dethi.set_live_busy(True, f"⏳ Đang chạy: {task_label}…", 5)
            self.worker.signal_progress.connect(lambda p: self.tab_dethi.set_live_busy(True, "", p))
            self.worker.signal_stage.connect(
                lambda st, lbl=task_label: self.tab_dethi.set_live_busy(True, f"⏳ {lbl} • {st}", None)
            )
        self.worker.signal_finished.connect(self._on_acli_finished)
        self.worker.start()

    def _on_session_id_captured(self, sid: str) -> None:
        if sid and sid.strip():
            self._last_session_id = sid.strip()

    def stop_acli(self) -> None:
        if self.worker is not None and self.worker.isRunning():
            self.worker.stop()

    def _on_acli_finished(self, ok: bool, result_or_err: str, full_text: str) -> None:
        has_file = bool(result_or_err and Path(result_or_err).exists())
        companion_tex: Path | None = None
        if has_file:
            self._result_path = result_or_err
            res_p = Path(result_or_err)
            # Với các tab Báo cáo / KTNB / Biên bản: luôn bảo đảm xuất đủ 2 tệp đồng bộ 100%: .docx và .tex
            if ok and res_p.suffix.lower() == ".docx" and getattr(self, "_active_verify_kind", "") in {"ktnb", "bienban"}:
                try:
                    tex_p = res_p.with_suffix(".tex")
                    convert_docx_to_nd30_tex(res_p, tex_p)
                    clean_tex, _rep = normalize_tex_nd30(tex_p.read_text(encoding="utf-8"))
                    tex_p.write_text(clean_tex, encoding="utf-8")
                    companion_tex = tex_p
                    self.log_panel.append_log(f"✓ Đã xuất đồng bộ 2 tệp: {res_p.name} và {tex_p.name}")
                except Exception as exc:
                    self.log_panel.append_log(f"⚠ Không thể tự đồng bộ .tex từ .docx: {exc}")

        if ok and has_file and companion_tex is not None:
            msg = f"✓ Hoàn thành (2 tệp): {Path(result_or_err).name} & {companion_tex.name}"
        elif ok and has_file:
            msg = f"✓ Hoàn thành: {Path(result_or_err).name}"
        else:
            msg = "✓ Hoàn thành tác vụ ACLI." if ok else f"Lỗi / Dừng: {result_or_err}"

        self.log_panel.finish(ok, msg, has_file)
        if ok and has_file:
            fname = Path(result_or_err).name
            sess_txt = f"{self._session_label or 'Đang mở'} • {fname}"
            self.log_panel.set_session_info(sess_txt, "active")
            if self._active_tag == "global_chat":
                reply_clean = "\n".join(
                    ln for ln in (full_text or "").splitlines() if not ln.strip().startswith("KET_QUA:")
                ).strip()
                if reply_clean:
                    self._chat_history.append(("AI", reply_clean[:1000]))
                    self.log_panel.append_chat("Trợ lý AI", reply_clean[:3500], role="ai")
                else:
                    self.log_panel.append_chat("Trợ lý AI", f"Đã cập nhật xong tệp {fname}.", role="ai")
            elif companion_tex is not None:
                self.log_panel.append_chat(
                    "Trợ lý AI",
                    f"Đã hoàn thành và xuất đồng bộ 2 tệp: {fname} và {companion_tex.name}.\n"
                    "Nếu Thầy chưa vừa ý điểm nào, hãy gõ yêu cầu sửa/bổ sung ngay bên dưới!",
                    role="ai",
                )
            else:
                self.log_panel.append_chat(
                    "Trợ lý AI",
                    f"Đã hoàn thành tệp: {fname}. Thầy có thể gõ yêu cầu chỉnh sửa hoặc bổ sung ngay tại khung chat này.",
                    role="ai",
                )
        elif ok:
            self.log_panel.set_session_info(self._session_label or "Phiên trao đổi AI", "active")
            reply_clean = "\n".join(
                ln for ln in (full_text or "").splitlines() if not ln.strip().startswith("KET_QUA:")
            ).strip()
            if reply_clean:
                self._chat_history.append(("AI", reply_clean[:600]))
                self.log_panel.append_chat("Trợ lý AI", reply_clean[:1500], role="ai")
        else:
            self.log_panel.set_session_info("Lỗi / Đã dừng", "error")
            self.log_panel.append_chat("Lỗi", result_or_err or "Tác vụ chưa hoàn tất.", role="error")

        if self._active_tag in {"convert_tex", "nd30_ai", "solve_question", "draw_geometry", "regen_pptx"}:
            self.tab_dethi.set_live_busy(False)
            self.tab_dethi.handle_acli_result(self._active_tag, ok, result_or_err, full_text)
        elif companion_tex is not None and self._active_tag != "global_chat":
            box = QMessageBox(self)
            box.setWindowTitle("Tạo Báo cáo hoàn tất (2 tệp .docx & .tex)")
            box.setText(
                f"Đã xuất đồng bộ đủ 2 tệp:\n• Word: {result_or_err}\n• LaTeX: {companion_tex}\n\n"
                "Thầy có muốn mở tệp .tex sang Tab 5 để xem trước từng trang A4 / xuất PDF ngay không?"
            )
            btn_open_t5 = box.addButton("Mở .tex sang Tab 5 ngay", QMessageBox.ButtonRole.AcceptRole)
            box.addButton("Để sau", QMessageBox.ButtonRole.RejectRole)
            box.exec()
            if box.clickedButton() == btn_open_t5:
                self.nav_buttons[4].setChecked(True)
                self.stack.setCurrentIndex(4)
                self.tab_dethi.load_tex_file(companion_tex)
        self._fetch_quota_background()

    def open_output_folder(self) -> None:
        if self._output_dir and Path(self._output_dir).is_dir():
            QDesktopServices.openUrl(QUrl.fromLocalFile(self._output_dir))

    def open_result_file(self) -> None:
        if self._result_path and Path(self._result_path).exists():
            QDesktopServices.openUrl(QUrl.fromLocalFile(self._result_path))

    def closeEvent(self, event) -> None:
        _detach_thread(getattr(self, "_check_thread", None))
        _detach_thread(getattr(self, "_quota_thread", None))
        _detach_thread(getattr(self, "_upd_thread", None))
        super().closeEvent(event)
