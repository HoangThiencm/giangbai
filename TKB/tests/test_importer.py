"""Kiểm thử tự động bộ nạp Phân công chuyên môn từ Excel (.xlsx), CSV và Word (.docx)."""

from __future__ import annotations

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from core.curriculum import default_curriculum
from core.importer import (
    apply_import_to_project,
    create_sample_docx_template,
    create_sample_excel_template,
    parse_class_list_cell,
    parse_files_for_preview,
    parse_reduction_periods,
)
from core.models import TkbProject


def test_parsers() -> None:
    assert parse_class_list_cell("61, 91, 92") == [("61", None), ("91", None), ("92", None)]
    assert parse_class_list_cell("6A1-6A3") == [("6A1", None), ("6A2", None), ("6A3", None)]
    assert parse_class_list_cell("61(4), 91(5t)") == [("61", 4), ("91", 5)]
    assert parse_class_list_cell("—") == []
    assert parse_reduction_periods("TTCM: 3 tiết\nChuyển đổi số: 3 tiết") == 6


def test_import_docx_phuluc2() -> None:
    with tempfile.TemporaryDirectory() as td:
        docx_path = Path(td) / "phan_cong_to_toan_tin.docx"
        create_sample_docx_template(docx_path)

        proj = TkbProject(subjects=default_curriculum("THCS"))
        prev = parse_files_for_preview([docx_path], proj)
        assert not prev.errors, f"Lỗi đọc docx: {prev.errors}"
        assert len(prev.tables) == 1
        assert prev.tables[0].detected_format == "dept_matrix"
        # Thầy Hoàng Tấn Thiên dạy Toán (61,91,92) + Tin học (61) = 4 phân công
        thien_rows = [r for r in prev.rows if r.teacher_name == "Hoàng Tấn Thiên"]
        assert len(thien_rows) == 4, f"Expected 4 rows for Hoàng Tấn Thiên, got {len(thien_rows)}"
        assert sum(r.periods for r in thien_rows) == 4 * 3 + 1
        # GVCN lớp 97 = Trần Sáng, lớp 71 = Lê Thị Bình
        assert prev.homeroom_map.get("97") == "Trần Sáng"
        assert prev.homeroom_map.get("71") == "Lê Thị Bình"

        stats = apply_import_to_project(proj, prev, mode="replace")
        assert stats["teachers_added"] == 4
        assert stats["assignments_added"] >= 15
        cls97 = next(c for c in proj.classes if c.name == "97")
        t_sang = next(t for t in proj.teachers if t.name == "Trần Sáng")
        assert cls97.homeroom_teacher_id == t_sang.id


def test_import_excel_3_formats() -> None:
    with tempfile.TemporaryDirectory() as td:
        xlsx_path = Path(td) / "mau_3_dang.xlsx"
        create_sample_excel_template(xlsx_path)

        proj = TkbProject(subjects=default_curriculum("THCS"))
        prev = parse_files_for_preview([xlsx_path], proj)
        assert not prev.errors, f"Lỗi đọc xlsx: {prev.errors}"
        assert len(prev.tables) == 3
        fmts = [t.detected_format for t in prev.tables]
        assert fmts == ["detail_rows", "dept_matrix", "class_subject_matrix"], f"Detected formats: {fmts}"
        assert len(prev.rows) >= 20

        stats = apply_import_to_project(proj, prev, mode="replace")
        assert stats["teachers_added"] >= 5
        assert stats["classes_added"] >= 10
        assert proj.school.has_campuses is True  # Sheet 3 có cột Phân hiệu 1


def test_import_csv() -> None:
    with tempfile.TemporaryDirectory() as td:
        csv_path = Path(td) / "pc.csv"
        csv_path.write_text(
            "Giáo viên,Môn,Lớp,Số tiết/tuần,Phân hiệu,Tiết nghỉ GV\n"
            "Nguyễn Văn A,Toán,\"6A1, 6A2\",4,Điểm chính,T2S1-2\n"
            "Trần Thị B,Ngữ văn,6A1,4,Phân hiệu 1,T6C\n",
            encoding="utf-8-sig",
        )
        proj = TkbProject(subjects=default_curriculum("THCS"))
        prev = parse_files_for_preview([csv_path], proj)
        assert not prev.errors
        assert len(prev.rows) == 3
        apply_import_to_project(proj, prev, mode="replace")
        t_a = next(t for t in proj.teachers if t.name == "Nguyễn Văn A")
        assert "T2|morning|1" in t_a.unavailable_slots
        assert "T2|morning|2" in t_a.unavailable_slots


if __name__ == "__main__":
    test_parsers()
    test_import_docx_phuluc2()
    test_import_excel_3_formats()
    test_import_csv()
    print("test_importer: ALL PASS")
