"""Kiểm thử xuất Excel (.xlsx), Word (.docx) và smoke test giao diện PySide6 offscreen."""

from __future__ import annotations

import os
import sys
import tempfile
import zipfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from docx import Document
from PySide6.QtWidgets import QApplication

from core.exporter import export_excel, export_vnedu_smas_excel, export_word
from core.sample_data import build_demo_two_sessions_branch_12
from core.solver import solve_schedule
from core.storage import load_project, save_project
from ui.main_window import MainWindow


def test_exporter_and_storage() -> None:
    proj = build_demo_two_sessions_branch_12()
    proj.rules.random_seed = 808
    proj.rules.beautify_seconds = 1
    proj.result = solve_schedule(proj)
    assert proj.result.is_complete

    with tempfile.TemporaryDirectory() as td:
        # 1. Lưu & mở lại dự án .tkb.json
        jpath = Path(td) / "test.tkb.json"
        save_project(proj, jpath)
        reloaded = load_project(jpath)
        assert len(reloaded.classes) == len(proj.classes)
        assert reloaded.result is not None and reloaded.result.placed_periods == proj.result.placed_periods

        # 2. Xuất Excel 5 sheet chuẩn mẫu (Sáng + Chiều + Lớp + GV + Báo cáo)
        xpath = Path(td) / "tkb_out.xlsx"
        export_excel(proj, xpath)
        assert xpath.is_file() and xpath.stat().st_size > 5000
        with zipfile.ZipFile(xpath, "r") as zf:
            wb_xml = zf.read("xl/workbook.xml").decode("utf-8")
            for sheet_name in ("TKB_ToanTruong_Sang", "TKB_ToanTruong_Chieu", "TKB_TheoLop", "TKB_TheoGiaoVien", "BaoCao_ChatLuong"):
                assert sheet_name in wb_xml, f"Thiếu sheet {sheet_name}"

        # 3. Xuất Excel phẳng VNEDU / SMAS
        vpath = Path(td) / "tkb_vnedu.xlsx"
        export_vnedu_smas_excel(proj, vpath)
        assert vpath.is_file() and vpath.stat().st_size > 4000

        # 4. Xuất Word các chế độ (gồm cả mẫu teachers_tranphu chuẩn in 1 GV/trang ngang)
        for mode in ("master", "classes", "teachers", "teachers_tranphu", "all"):
            wpath = Path(td) / f"tkb_{mode}.docx"
            export_word(proj, wpath, mode=mode)
            assert wpath.is_file() and wpath.stat().st_size > 5000
            doc = Document(str(wpath))
            assert len(doc.tables) >= 2, f"File Word {mode} có quá ít bảng"
    print("[PASS] Exporter (.xlsx 4 sheet + VNEDU/SMAS, .docx 5 chế độ) & Storage (.tkb.json)")


def test_ui_smoke() -> None:
    app = QApplication.instance() or QApplication([])
    win = MainWindow()
    for demo in ("two_shifts_16", "two_sessions_branch_12", "large_30"):
        win._load_demo(demo)
        for step_idx in range(5):
            win.switch_step(step_idx)
            app.processEvents()
    # Chuyển thử sang Dark mode rồi về Light mode
    win._toggle_theme()
    win._toggle_theme()
    win.close()
    print("[PASS] PySide6 MainWindow smoke test (3 demo x 5 bước + Light/Dark theme)")


if __name__ == "__main__":
    test_exporter_and_storage()
    test_ui_smoke()
    print("test_exporter_ui: ALL PASS")
