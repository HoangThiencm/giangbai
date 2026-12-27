"""Bộ nạp Phân công chuyên môn thông minh từ Excel (.xlsx), CSV và Word (.docx).

Hỗ trợ tự động nhận diện 3 mẫu bảng phổ biến ở trường phổ thông Việt Nam:
1. Ma trận Tổ chuyên môn (Phụ lục 2: TT | Họ và tên | Chức vụ | <Môn 1> | <Môn 2> | Chủ nhiệm | Giảm trừ)
2. Danh sách chi tiết từng dòng (Giáo viên | Môn | Lớp | Số tiết | Phòng BM | Phân hiệu | Buổi | Tiết nghỉ)
3. Ma trận Lớp x Môn (VNEDU/SMAS: Lớp | Toán | Ngữ văn | Tiếng Anh | ...)

Đọc .xlsx trực tiếp bằng zipfile + lxml (không cần cài openpyxl).
"""

from __future__ import annotations

import csv
from dataclasses import dataclass, field
from pathlib import Path
import re
from typing import Any
import zipfile

from docx import Document
from docx.shared import Cm, Pt
from lxml import etree
import xlsxwriter

from core.curriculum import (
    canonical_subject_name,
    color_for_subject,
    detect_grade_from_class,
    lookup_periods_for_subject,
    norm_key,
    strip_accents,
)
from core.models import (
    Assignment,
    Campus,
    ClassInfo,
    Department,
    SubjectConfig,
    Teacher,
    TkbProject,
    new_id,
    slot_key,
)

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
X_NS = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"


@dataclass
class RawTable:
    source_name: str
    title: str
    headers: list[str]
    rows: list[list[str]]
    detected_format: str = "detail_rows"  # dept_matrix | detail_rows | class_subject_matrix


@dataclass
class ImportedRow:
    teacher_name: str
    subject: str
    class_name: str
    grade: str
    periods: int
    department_name: str = ""
    role: str = "GV"
    campus_name: str = ""
    study_mode: str = ""
    room_need: str = ""
    double_periods: int = -1
    unavailable_text: str = ""
    reduction_periods: int = 0
    note: str = ""


@dataclass
class ImportPreviewResult:
    source_files: list[str] = field(default_factory=list)
    tables: list[RawTable] = field(default_factory=list)
    rows: list[ImportedRow] = field(default_factory=list)
    homeroom_map: dict[str, str] = field(default_factory=dict)  # class_name -> teacher_name
    teacher_meta: dict[str, dict[str, Any]] = field(default_factory=dict)
    warnings: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


# ---------------------------------------------------------------------------
# 1. Đọc bảng thô từ .xlsx / .csv / .docx
# ---------------------------------------------------------------------------

def _col_letters_to_index(letters: str) -> int:
    idx = 0
    for ch in letters.upper():
        if "A" <= ch <= "Z":
            idx = idx * 26 + (ord(ch) - ord("A") + 1)
    return max(0, idx - 1)


def _split_cell_ref(ref: str) -> tuple[int, int]:
    m = re.match(r"^([A-Za-z]+)(\d+)$", ref.strip())
    if not m:
        return 0, 0
    return int(m.group(2)) - 1, _col_letters_to_index(m.group(1))


def read_xlsx_tables(file_path: str | Path) -> list[RawTable]:
    p = Path(file_path)
    tables: list[RawTable] = []
    with zipfile.ZipFile(p, "r") as zf:
        names = set(zf.namelist())
        shared_strings: list[str] = []
        if "xl/sharedStrings.xml" in names:
            ss_root = etree.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in ss_root.findall(f"{{{X_NS}}}si"):
                parts = [t.text or "" for t in si.iter(f"{{{X_NS}}}t")]
                shared_strings.append("".join(parts))

        # Map rId -> target path
        rels: dict[str, str] = {}
        if "xl/_rels/workbook.xml.rels" in names:
            rel_root = etree.fromstring(zf.read("xl/_rels/workbook.xml.rels"))
            for rel in rel_root.findall(f"{{{PKG_REL_NS}}}Relationship"):
                rid = rel.get("Id", "")
                target = rel.get("Target", "")
                if target.startswith("/"):
                    target = target.lstrip("/")
                elif not target.startswith("xl/"):
                    target = "xl/" + target.lstrip("./")
                rels[rid] = target

        wb_root = etree.fromstring(zf.read("xl/workbook.xml"))
        sheets = wb_root.findall(f".//{{{X_NS}}}sheet")
        for sh in sheets:
            sh_name = sh.get("name", "Sheet")
            rid = sh.get(f"{{{R_NS}}}id", "")
            target = rels.get(rid, "")
            if not target or target not in names:
                continue
            s_root = etree.fromstring(zf.read(target))
            grid_map: dict[tuple[int, int], str] = {}
            max_r = -1
            max_c = -1
            for row_el in s_root.findall(f".//{{{X_NS}}}sheetData/{{{X_NS}}}row"):
                r_attr = row_el.get("r")
                row_idx_default = int(r_attr) - 1 if r_attr and r_attr.isdigit() else max_r + 1
                col_cursor = 0
                for c_el in row_el.findall(f"{{{X_NS}}}c"):
                    ref = c_el.get("r", "")
                    if ref:
                        r_idx, c_idx = _split_cell_ref(ref)
                    else:
                        r_idx, c_idx = row_idx_default, col_cursor
                    col_cursor = c_idx + 1
                    c_type = c_el.get("t", "")
                    val = ""
                    if c_type == "s":
                        v_el = c_el.find(f"{{{X_NS}}}v")
                        if v_el is not None and v_el.text and v_el.text.isdigit():
                            si = int(v_el.text)
                            if 0 <= si < len(shared_strings):
                                val = shared_strings[si]
                    elif c_type == "inlineStr":
                        val = "".join(t.text or "" for t in c_el.iter(f"{{{X_NS}}}t"))
                    else:
                        v_el = c_el.find(f"{{{X_NS}}}v")
                        if v_el is not None and v_el.text is not None:
                            val = v_el.text.strip()
                            if re.match(r"^-?\d+\.0+$", val):
                                val = val.split(".")[0]
                    val = val.strip()
                    if val:
                        grid_map[(r_idx, c_idx)] = val
                        max_r = max(max_r, r_idx)
                        max_c = max(max_c, c_idx)

            if max_r < 0 or max_c < 0:
                continue

            # Xử lý ô gộp ở các hàng tiêu đề (lan giá trị cho dễ nhận diện)
            for mc in s_root.findall(f".//{{{X_NS}}}mergeCells/{{{X_NS}}}mergeCell"):
                mref = mc.get("ref", "")
                if ":" not in mref:
                    continue
                a, b = mref.split(":", 1)
                r1, c1 = _split_cell_ref(a)
                r2, c2 = _split_cell_ref(b)
                base_val = grid_map.get((r1, c1), "")
                if base_val and r2 <= 5:
                    for rr in range(r1, r2 + 1):
                        for cc in range(c1, c2 + 1):
                            grid_map.setdefault((rr, cc), base_val)

            matrix = [
                [grid_map.get((r, c), "") for c in range(max_c + 1)]
                for r in range(max_r + 1)
            ]
            # Lọc dòng trống hoàn toàn
            matrix = [row for row in matrix if any(cell.strip() for cell in row)]
            if len(matrix) < 2:
                continue
            header_idx, title = _locate_header_row(matrix, default_title=sh_name)
            headers = matrix[header_idx]
            body = matrix[header_idx + 1 :]
            if not body:
                continue
            fmt = detect_table_format(headers, body)
            tables.append(
                RawTable(
                    source_name=f"{p.name} [{sh_name}]",
                    title=title,
                    headers=headers,
                    rows=body,
                    detected_format=fmt,
                )
            )
    return tables


def read_csv_tables(file_path: str | Path) -> list[RawTable]:
    p = Path(file_path)
    raw_bytes = p.read_bytes()
    text = ""
    for enc in ("utf-8-sig", "utf-8", "cp1258", "latin-1"):
        try:
            text = raw_bytes.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    sample = text[:2048]
    delimiter = ";" if sample.count(";") > sample.count(",") else ("," if "," in sample else "\t")
    reader = csv.reader(text.splitlines(), delimiter=delimiter)
    matrix = [[c.strip() for c in row] for row in reader if any(c.strip() for c in row)]
    if len(matrix) < 2:
        return []
    header_idx, title = _locate_header_row(matrix, default_title=p.stem)
    headers = matrix[header_idx]
    body = matrix[header_idx + 1 :]
    if not body:
        return []
    return [
        RawTable(
            source_name=p.name,
            title=title,
            headers=headers,
            rows=body,
            detected_format=detect_table_format(headers, body),
        )
    ]


def _extract_docx_table_matrix(tbl_el: etree._Element) -> list[list[str]]:
    """Trích xuất ma trận ô từ bảng Word XML có xử lý chuẩn w:gridSpan và w:vMerge."""
    rows_out: list[list[str]] = []
    vmerge_memory: dict[int, str] = {}

    for tr in tbl_el.findall(f"{{{W_NS}}}tr"):
        row_cells: dict[int, str] = {}
        col_idx = 0
        for tc in tr.findall(f"{{{W_NS}}}tc"):
            tc_pr = tc.find(f"{{{W_NS}}}tcPr")
            span = 1
            vmerge_state = None
            if tc_pr is not None:
                gs = tc_pr.find(f"{{{W_NS}}}gridSpan")
                if gs is not None:
                    val = gs.get(f"{{{W_NS}}}val")
                    if val and val.isdigit():
                        span = max(1, int(val))
                vm = tc_pr.find(f"{{{W_NS}}}vMerge")
                if vm is not None:
                    vm_val = vm.get(f"{{{W_NS}}}val")
                    vmerge_state = "restart" if vm_val == "restart" else "continue"

            # Ghép text từng đoạn văn trong ô
            paras: list[str] = []
            for p_el in tc.findall(f"{{{W_NS}}}p"):
                p_txt = "".join(t.text or "" for t in p_el.iter(f"{{{W_NS}}}t")).strip()
                if p_txt:
                    paras.append(p_txt)
            text = "\n".join(paras).strip()

            for offset in range(span):
                c_pos = col_idx + offset
                if vmerge_state == "continue":
                    row_cells[c_pos] = vmerge_memory.get(c_pos, "")
                else:
                    row_cells[c_pos] = text
                    if vmerge_state == "restart":
                        vmerge_memory[c_pos] = text
                    else:
                        vmerge_memory.pop(c_pos, None)
            col_idx += span

        if row_cells:
            max_c = max(row_cells.keys()) + 1
            row_list = [row_cells.get(i, "") for i in range(max_c)]
            if any(x.strip() for x in row_list):
                rows_out.append(row_list)

    if not rows_out:
        return []
    width = max(len(r) for r in rows_out)
    return [r + [""] * (width - len(r)) for r in rows_out]


def read_docx_tables(file_path: str | Path) -> list[RawTable]:
    p = Path(file_path)
    doc = Document(str(p))
    body = doc.element.body
    tables: list[RawTable] = []
    recent_headings: list[str] = []
    tbl_counter = 0

    for child in body:
        tag = etree.QName(child).localname
        if tag == "p":
            txt = "".join(t.text or "" for t in child.iter(f"{{{W_NS}}}t")).strip()
            if txt:
                recent_headings.append(txt)
                if len(recent_headings) > 4:
                    recent_headings.pop(0)
        elif tag == "tbl":
            tbl_counter += 1
            matrix = _extract_docx_table_matrix(child)
            if len(matrix) < 2:
                continue
            context_title = " - ".join(recent_headings[-2:]) if recent_headings else f"Bảng {tbl_counter}"
            header_idx, title = _locate_header_row(matrix, default_title=context_title)
            headers = matrix[header_idx]
            body_rows = matrix[header_idx + 1 :]
            if not body_rows:
                continue
            fmt = detect_table_format(headers, body_rows)
            tables.append(
                RawTable(
                    source_name=f"{p.name} [Bảng {tbl_counter}]",
                    title=title,
                    headers=headers,
                    rows=body_rows,
                    detected_format=fmt,
                )
            )
    return tables


def _locate_header_row(matrix: list[list[str]], default_title: str) -> tuple[int, str]:
    """Tìm dòng tiêu đề thực sự của bảng (bỏ qua dòng tiêu đề gộp ở trên cùng)."""
    title_lines: list[str] = []
    best_idx = 0
    best_score = -1
    header_keywords = [
        "ho va ten", "ho ten", "giao vien", "gv", "stt", "tt", "mon", "lop",
        "so tiet", "tiet", "chu nhiem", "chuc vu", "toan", "ngu van", "tin hoc",
        "tieng anh", "khtn", "hdtn",
    ]
    for r_idx, row in enumerate(matrix[: min(6, len(matrix) - 1)]):
        non_empty = [c.strip() for c in row if c.strip()]
        unique_non_empty = set(non_empty)
        if len(unique_non_empty) <= 1 and len(non_empty) >= 1:
            title_lines.append(non_empty[0])
            continue
        score = 0
        for cell in non_empty:
            nk = norm_key(cell)
            if any(kw == nk or kw in nk for kw in header_keywords):
                score += 3
        score += min(len(unique_non_empty), 10)
        if score > best_score:
            best_score = score
            best_idx = r_idx
    title = " — ".join(title_lines) if title_lines else default_title
    return best_idx, title


def _is_teacher_col(h: str) -> bool:
    nk = norm_key(h)
    return any(k in nk for k in ("ho va ten", "ho ten", "giao vien", "ten gv", "can bo", "nhom gv")) or nk in ("gv", "ten")


def _is_class_col(h: str) -> bool:
    nk = norm_key(h)
    return nk in ("lop", "ten lop", "lop hoc", "cac lop", "lop day") or nk.startswith("lop ")


def _is_subject_col(h: str) -> bool:
    nk = norm_key(h)
    return nk in ("mon", "mon hoc", "bo mon", "phan mon", "mon day")


def _is_periods_col(h: str) -> bool:
    nk = norm_key(h)
    return any(k in nk for k in ("so tiet", "tiet tuan", "tiet/tuan", "st/tuan")) or nk in ("tiet", "st")


def _is_stt_col(h: str) -> bool:
    nk = norm_key(h)
    return nk in ("tt", "stt", "so tt", "no", "#")


def _is_role_col(h: str) -> bool:
    nk = norm_key(h)
    return any(k in nk for k in ("chuc vu", "vai tro", "nhiem vu"))


def _is_homeroom_col(h: str) -> bool:
    nk = norm_key(h)
    return any(k in nk for k in ("chu nhiem", "gvcn", "lop cn"))


def _is_reduction_col(h: str) -> bool:
    nk = norm_key(h)
    return any(k in nk for k in ("giam tru", "kiem nhiem", "dinh muc", "quy doi"))


def _is_meta_non_subject_col(h: str) -> bool:
    nk = norm_key(h)
    if not nk:
        return True
    meta_tokens = (
        "tt", "stt", "ho va ten", "ho ten", "giao vien", "gv", "chuc vu", "vai tro",
        "chu nhiem", "gvcn", "giam tru", "kiem nhiem", "tong", "cong", "ghi chu",
        "dinh muc", "thua", "thieu", "so tiet", "phong", "buoi", "ca", "phan hieu",
        "co so", "to chuyen mon", "to cm", "tiet nghi", "ngay nghi", "tiet doi",
        "ky ten", "xac nhan", "chi tiet", "thong ke", "tom tat",
    )
    return any(nk == tok or tok in nk for tok in meta_tokens)


def detect_table_format(headers: list[str], rows: list[list[str]]) -> str:
    has_teacher = any(_is_teacher_col(h) for h in headers)
    has_subject = any(_is_subject_col(h) for h in headers)
    has_class = any(_is_class_col(h) for h in headers)
    has_periods = any(_is_periods_col(h) for h in headers)

    # Mẫu 2: Danh sách chi tiết có rõ cột GV + Môn + Lớp
    if has_teacher and has_subject and has_class:
        return "detail_rows"
    if has_teacher and has_periods and (has_subject or has_class):
        return "detail_rows"

    # Mẫu 3: Ma trận Lớp x Môn (cột Lớp tồn tại, không có cột Họ tên GV, có nhiều cột môn)
    subject_cols = [h for h in headers if h.strip() and not _is_meta_non_subject_col(h) and not _is_class_col(h)]
    if has_class and not has_teacher and len(subject_cols) >= 2:
        return "class_subject_matrix"

    # Mẫu 1: Ma trận Tổ chuyên môn (có cột Họ và tên + >=1 cột môn / HĐTN)
    if has_teacher and len(subject_cols) >= 1:
        return "dept_matrix"

    # Dự phòng dựa vào nội dung cột đầu tiên
    if rows:
        col0_samples = [r[0].strip() for r in rows[:5] if r and r[0].strip()]
        if col0_samples and all(re.match(r"^(10|11|12|[1-9])[/A-Za-z0-9.\-]{1,4}$", x) for x in col0_samples):
            return "class_subject_matrix"
    return "detail_rows"


# ---------------------------------------------------------------------------
# 2. Phân tích nội dung ô lớp, tiết giảm trừ, tiết nghỉ
# ---------------------------------------------------------------------------

def _expand_class_range(token: str) -> list[str]:
    """Mở rộng dải lớp như 6A1-6A4 hoặc 6/1-6/4 hoặc 61-64."""
    t = token.strip()
    m = re.match(r"^([0-9]{1,2}[/A-Za-z._]*)(\d+)\s*[-–]\s*\1(\d+)$", t)
    if m:
        prefix, start_s, end_s = m.group(1), m.group(2), m.group(3)
        a, b = int(start_s), int(end_s)
        if 0 < b - a <= 15:
            return [f"{prefix}{n}" for n in range(a, b + 1)]
    # Trường hợp 61-65 (cùng khối 6)
    m2 = re.match(r"^([1-9])(\d)\s*[-–]\s*\1(\d)$", t)
    if m2:
        g, a, b = m2.group(1), int(m2.group(2)), int(m2.group(3))
        if 0 < b - a <= 12:
            return [f"{g}{n}" for n in range(a, b + 1)]
    return [t]


def parse_class_list_cell(text: str) -> list[tuple[str, int | None]]:
    """Tách ô chứa danh sách lớp -> [(ten_lop, so_tiet_tuy_chon)].

    Hỗ trợ: "61, 91, 92", "6/1; 6/2", "6A1-6A3", "61(4), 91(4)", "6A: 3t", "—".
    """
    raw = str(text or "").strip()
    if not raw or raw in ("-", "—", "–", "0", "x", "X", "không", "Không"):
        return []
    # Chuẩn hóa xuống dòng và dấu phân cách
    cleaned = re.sub(r"(?i)\blớp\b", "", raw)
    parts = re.split(r"[,;\n]+", cleaned)
    results: list[tuple[str, int | None]] = []
    for part in parts:
        part = part.strip()
        if not part or part in ("-", "—", "–"):
            continue
        override_periods: int | None = None
        # Dạng "61(4)" hoặc "6A1 (3t)"
        m_paren = re.match(r"^(.+?)\s*\(\s*(\d+)\s*(?:t|tiết|tiet)?\s*\)$", part, re.IGNORECASE)
        if m_paren:
            part = m_paren.group(1).strip()
            override_periods = int(m_paren.group(2))
        else:
            # Dạng "61:4" hoặc "6A1 - 4t"
            m_colon = re.match(r"^([0-9]{1,2}[/A-Za-z0-9._]*)\s*[:=]\s*(\d+)\s*(?:t|tiết|tiet)?$", part, re.IGNORECASE)
            if m_colon:
                part = m_colon.group(1).strip()
                override_periods = int(m_colon.group(2))

        for cls_name in _expand_class_range(part):
            cls_name = cls_name.strip().strip(".")
            if not cls_name or not re.search(r"\d", cls_name):
                continue
            # Bỏ qua số quá lớn không giống tên lớp (VD tổng 19 tiết bị dính)
            if re.match(r"^\d+$", cls_name) and len(cls_name) == 1:
                continue
            results.append((cls_name, override_periods))
    return results


def parse_reduction_periods(text: str) -> int:
    raw = str(text or "").strip()
    if not raw or raw in ("-", "—", "–"):
        return 0
    # Tìm mọi số đứng trước "tiết" hoặc "t"
    matches = re.findall(r"(\d+)\s*(?:tiết|tiet|t\b)", raw, flags=re.IGNORECASE)
    if matches:
        return sum(int(x) for x in matches)
    if raw.isdigit():
        return int(raw)
    return 0


def parse_unavailable_text(text: str, project: TkbProject) -> list[str]:
    """Chuyển cú pháp văn bản 'T2, T4S, T5C, T6S1-2, T3C7-8' thành danh sách slot_key."""
    raw = strip_accents(text).lower().strip()
    if not raw:
        return []
    grid = project.school.time_grid
    cleaned = (
        raw.replace("thu ", "t")
        .replace("sang", "s")
        .replace("chieu", "c")
        .replace("tiet", "")
    )
    out: set[str] = set()
    for part in re.split(r"[,;\n]+", cleaned):
        compact = re.sub(r"\s+", "", part).upper()
        if not compact:
            continue
        m = re.match(r"^T?([2-7])([SC])?(?:(\d+)(?:-(\d+))?)?$", compact)
        if not m:
            continue
        day = f"T{m.group(1)}"
        sc = m.group(2)
        p1 = int(m.group(3)) if m.group(3) else None
        p2 = int(m.group(4)) if m.group(4) else p1
        sessions = ["morning"] if sc == "S" else (["afternoon"] if sc == "C" else ["morning", "afternoon"])
        for sess in sessions:
            valid_p = grid.session_periods(sess)
            if p1 is None:
                for p in valid_p:
                    out.add(slot_key(day, sess, p))
            else:
                a, b = min(p1, p2 or p1), max(p1, p2 or p1)
                for p in range(a, b + 1):
                    out.add(slot_key(day, sess, p))
    return sorted(out)


def _extract_department_name(title: str) -> str:
    m = re.search(r"(Tổ\s+[^\n—|]+)", str(title or ""), flags=re.IGNORECASE)
    if m:
        return re.sub(r"\s+", " ", m.group(1)).strip(" -–—:")
    return ""


# ---------------------------------------------------------------------------
# 3. Parse RawTables -> ImportPreviewResult
# ---------------------------------------------------------------------------

def parse_files_for_preview(
    file_paths: list[str | Path],
    project: TkbProject,
    format_overrides: dict[int, str] | None = None,
) -> ImportPreviewResult:
    preview = ImportPreviewResult(source_files=[str(Path(f)) for f in file_paths])
    all_tables: list[RawTable] = []

    for fp in file_paths:
        p = Path(fp)
        ext = p.suffix.lower()
        try:
            if ext == ".xlsx":
                tbls = read_xlsx_tables(p)
            elif ext == ".docx":
                tbls = read_docx_tables(p)
            elif ext == ".csv":
                tbls = read_csv_tables(p)
            else:
                preview.errors.append(f"Chưa hỗ trợ định dạng tệp: {p.name} (hỗ trợ .xlsx, .docx, .csv).")
                continue
            if not tbls:
                preview.warnings.append(f"Không tìm thấy bảng dữ liệu hợp lệ trong tệp {p.name}.")
            all_tables.extend(tbls)
        except Exception as exc:
            preview.errors.append(f"Lỗi đọc tệp {p.name}: {exc}")

    preview.tables = all_tables
    overrides = format_overrides or {}

    for t_idx, tbl in enumerate(all_tables):
        fmt = overrides.get(t_idx, tbl.detected_format)
        tbl.detected_format = fmt
        if fmt == "dept_matrix":
            _parse_dept_matrix_table(tbl, project, preview)
        elif fmt == "class_subject_matrix":
            _parse_class_subject_matrix_table(tbl, project, preview)
        else:
            _parse_detail_rows_table(tbl, project, preview)

    # Hậu kiểm phát hiện trùng phân công hoặc bất thường
    _validate_preview(preview)
    return preview


def _parse_dept_matrix_table(tbl: RawTable, project: TkbProject, preview: ImportPreviewResult) -> None:
    headers = tbl.headers
    dept_name = _extract_department_name(tbl.title)

    teacher_col = next((i for i, h in enumerate(headers) if _is_teacher_col(h)), -1)
    if teacher_col < 0:
        teacher_col = 1 if len(headers) > 1 and _is_stt_col(headers[0]) else 0
    role_col = next((i for i, h in enumerate(headers) if _is_role_col(h)), -1)
    homeroom_col = next((i for i, h in enumerate(headers) if _is_homeroom_col(h)), -1)
    reduction_col = next((i for i, h in enumerate(headers) if _is_reduction_col(h)), -1)
    campus_col = next((i for i, h in enumerate(headers) if "phan hieu" in norm_key(h) or "co so" in norm_key(h)), -1)

    subject_cols: list[tuple[int, str]] = []
    for i, h in enumerate(headers):
        if i in (teacher_col, role_col, homeroom_col, reduction_col, campus_col):
            continue
        if _is_stt_col(h) or _is_meta_non_subject_col(h):
            continue
        sub_name = canonical_subject_name(h)
        if sub_name:
            subject_cols.append((i, sub_name))

    if not subject_cols:
        preview.warnings.append(f"{tbl.source_name}: Không nhận diện được cột môn học nào ở mẫu Ma trận Tổ CM.")
        return

    for row in tbl.rows:
        if teacher_col >= len(row):
            continue
        t_name = re.sub(r"\s+", " ", row[teacher_col]).strip()
        if not t_name or norm_key(t_name).startswith(("tong", "cong", "nguoi lap", "hieu truong", "to truong")):
            continue
        role = row[role_col].strip().strip(",") if 0 <= role_col < len(row) and row[role_col].strip() else "GV"
        red_text = row[reduction_col].strip() if 0 <= reduction_col < len(row) else ""
        reduction = parse_reduction_periods(red_text)
        campus_name = row[campus_col].strip() if 0 <= campus_col < len(row) else ""

        meta = preview.teacher_meta.setdefault(
            t_name,
            {"role": role, "department": dept_name, "reduction": reduction, "note": red_text, "campus": campus_name},
        )
        if dept_name and not meta.get("department"):
            meta["department"] = dept_name
        if reduction > meta.get("reduction", 0):
            meta["reduction"] = reduction
        if red_text and not meta.get("note"):
            meta["note"] = red_text

        # Cột Chủ nhiệm
        if 0 <= homeroom_col < len(row):
            cn_classes = parse_class_list_cell(row[homeroom_col])
            for cls_name, _ in cn_classes:
                preview.homeroom_map[cls_name] = t_name

        # Các cột Môn
        for c_idx, sub_name in subject_cols:
            if c_idx >= len(row):
                continue
            pairs = parse_class_list_cell(row[c_idx])
            for cls_name, ov_periods in pairs:
                grade = detect_grade_from_class(cls_name)
                periods = (
                    ov_periods
                    if ov_periods is not None
                    else lookup_periods_for_subject(project.subjects, sub_name, grade, project.school.education_level)
                )
                sub_cfg = project.get_subject_config(sub_name)
                preview.rows.append(
                    ImportedRow(
                        teacher_name=t_name,
                        subject=sub_name,
                        class_name=cls_name,
                        grade=grade,
                        periods=max(1, periods),
                        department_name=dept_name,
                        role=role,
                        campus_name=campus_name,
                        room_need=sub_cfg.room_type if sub_cfg else "",
                        reduction_periods=reduction,
                        note=red_text if red_text not in ("-", "—", "–") else "",
                    )
                )


def _parse_detail_rows_table(tbl: RawTable, project: TkbProject, preview: ImportPreviewResult) -> None:
    headers = tbl.headers
    t_col = next((i for i, h in enumerate(headers) if _is_teacher_col(h)), -1)
    s_col = next((i for i, h in enumerate(headers) if _is_subject_col(h)), -1)
    c_col = next((i for i, h in enumerate(headers) if _is_class_col(h)), -1)
    p_col = next((i for i, h in enumerate(headers) if _is_periods_col(h)), -1)
    rm_col = next((i for i, h in enumerate(headers) if "phong" in norm_key(h)), -1)
    cp_col = next((i for i, h in enumerate(headers) if "phan hieu" in norm_key(h) or "co so" in norm_key(h)), -1)
    sh_col = next((i for i, h in enumerate(headers) if "buoi" in norm_key(h) or norm_key(h) == "ca"), -1)
    un_col = next((i for i, h in enumerate(headers) if "nghi" in norm_key(h) or "ban" in norm_key(h)), -1)
    dp_col = next((i for i, h in enumerate(headers) if "to" in norm_key(h) and "tong" not in norm_key(h)), -1)
    dbl_col = next((i for i, h in enumerate(headers) if "tiet doi" in norm_key(h) or "kep" in norm_key(h)), -1)
    cn_col = next((i for i, h in enumerate(headers) if _is_homeroom_col(h)), -1)
    nt_col = next((i for i, h in enumerate(headers) if "ghi chu" in norm_key(h)), -1)

    if t_col < 0 or s_col < 0 or c_col < 0:
        preview.warnings.append(
            f"{tbl.source_name}: Thiếu cột bắt buộc (Giáo viên / Môn / Lớp) ở mẫu Danh sách chi tiết."
        )
        return

    for row in tbl.rows:
        def _get(idx: int) -> str:
            return row[idx].strip() if 0 <= idx < len(row) else ""

        t_name = re.sub(r"\s+", " ", _get(t_col)).strip()
        sub_raw = _get(s_col)
        cls_raw = _get(c_col)
        if not t_name or not sub_raw or not cls_raw:
            continue
        if norm_key(t_name) in ("tong", "tong cong", "tong so"):
            continue

        sub_name = canonical_subject_name(sub_raw)
        dept_name = _get(dp_col) or _extract_department_name(tbl.title)
        campus_name = _get(cp_col)
        shift_raw = norm_key(_get(sh_col))
        study_mode = ""
        if "2 buoi" in shift_raw or "ca ngay" in shift_raw or shift_raw == "both":
            study_mode = "both"
        elif "chieu" in shift_raw:
            study_mode = "afternoon"
        elif "sang" in shift_raw:
            study_mode = "morning"

        room_need = _get(rm_col)
        unavail = _get(un_col)
        note = _get(nt_col)
        dbl_str = _get(dbl_col)
        dbl_val = int(dbl_str) if dbl_str.isdigit() else -1
        p_str = _get(p_col)
        p_override_row = int(re.search(r"\d+", p_str).group(0)) if re.search(r"\d+", p_str) else None

        if cn_col >= 0:
            for cn_cls, _ in parse_class_list_cell(_get(cn_col)):
                preview.homeroom_map[cn_cls] = t_name

        # Cho phép 1 dòng liệt kê nhiều lớp (VD "6A1, 6A2")
        cls_items = parse_class_list_cell(cls_raw)
        if not cls_items:
            cls_items = [(cls_raw.strip(), p_override_row)]

        for cls_name, cls_p in cls_items:
            grade = detect_grade_from_class(cls_name)
            periods = (
                cls_p
                if cls_p is not None
                else (
                    p_override_row
                    if p_override_row is not None
                    else lookup_periods_for_subject(project.subjects, sub_name, grade, project.school.education_level)
                )
            )
            sub_cfg = project.get_subject_config(sub_name)
            preview.rows.append(
                ImportedRow(
                    teacher_name=t_name,
                    subject=sub_name,
                    class_name=cls_name,
                    grade=grade,
                    periods=max(1, periods),
                    department_name=dept_name,
                    campus_name=campus_name,
                    study_mode=study_mode,
                    room_need=room_need or (sub_cfg.room_type if sub_cfg else ""),
                    double_periods=dbl_val,
                    unavailable_text=unavail,
                    note=note,
                )
            )


def _parse_class_subject_matrix_table(tbl: RawTable, project: TkbProject, preview: ImportPreviewResult) -> None:
    headers = tbl.headers
    c_col = next((i for i, h in enumerate(headers) if _is_class_col(h)), 0)
    cn_col = next((i for i, h in enumerate(headers) if _is_homeroom_col(h)), -1)
    cp_col = next((i for i, h in enumerate(headers) if "phan hieu" in norm_key(h) or "co so" in norm_key(h)), -1)
    sh_col = next((i for i, h in enumerate(headers) if "buoi" in norm_key(h) or norm_key(h) == "ca"), -1)

    sub_cols: list[tuple[int, str]] = []
    for i, h in enumerate(headers):
        if i in (c_col, cn_col, cp_col, sh_col) or _is_stt_col(h) or _is_meta_non_subject_col(h):
            continue
        sub = canonical_subject_name(h)
        if sub:
            sub_cols.append((i, sub))

    for row in tbl.rows:
        if c_col >= len(row):
            continue
        cls_name = row[c_col].strip()
        if not cls_name or norm_key(cls_name).startswith(("tong", "cong")):
            continue
        grade = detect_grade_from_class(cls_name)
        campus_name = row[cp_col].strip() if 0 <= cp_col < len(row) else ""
        shift_raw = norm_key(row[sh_col]) if 0 <= sh_col < len(row) else ""
        study_mode = "both" if ("2" in shift_raw or "both" in shift_raw) else ("afternoon" if "chieu" in shift_raw else ("morning" if "sang" in shift_raw else ""))
        if 0 <= cn_col < len(row) and row[cn_col].strip() not in ("", "-", "—"):
            preview.homeroom_map[cls_name] = re.sub(r"\s+", " ", row[cn_col]).strip()

        for idx, sub_name in sub_cols:
            if idx >= len(row):
                continue
            cell = row[idx].strip()
            if not cell or cell in ("-", "—", "–"):
                continue
            # Tách tên GV + số tiết tùy chọn: "Nguyễn Văn A (4)" hoặc "Nguyễn Văn A - 4t"
            ov_p: int | None = None
            m = re.match(r"^(.+?)\s*(?:\(\s*(\d+)\s*t?\s*\)|-\s*(\d+)\s*t?)$", cell, re.IGNORECASE)
            if m:
                t_name = re.sub(r"\s+", " ", m.group(1)).strip()
                ov_p = int(m.group(2) or m.group(3))
            else:
                t_name = re.sub(r"\s+", " ", cell).strip()
            periods = ov_p if ov_p is not None else lookup_periods_for_subject(project.subjects, sub_name, grade, project.school.education_level)
            sub_cfg = project.get_subject_config(sub_name)
            preview.rows.append(
                ImportedRow(
                    teacher_name=t_name,
                    subject=sub_name,
                    class_name=cls_name,
                    grade=grade,
                    periods=max(1, periods),
                    campus_name=campus_name,
                    study_mode=study_mode,
                    room_need=sub_cfg.room_type if sub_cfg else "",
                )
            )


def _validate_preview(preview: ImportPreviewResult) -> None:
    seen_cls_sub: dict[tuple[str, str], list[str]] = {}
    teacher_load: dict[str, int] = {}
    for r in preview.rows:
        key = (r.class_name, r.subject)
        seen_cls_sub.setdefault(key, []).append(r.teacher_name)
        teacher_load[r.teacher_name] = teacher_load.get(r.teacher_name, 0) + r.periods

    for (cls, sub), tlist in seen_cls_sub.items():
        if len(tlist) > 1:
            preview.warnings.append(
                f"Lớp {cls} môn {sub} đang có {len(tlist)} dòng phân công ({', '.join(tlist)}). Kiểm tra xem có phải dạy tách phân môn hay bị lặp."
            )
    for t_name, load in teacher_load.items():
        if load > 28:
            preview.warnings.append(f"GV {t_name} có tổng {load} tiết/tuần — vượt ngưỡng thường gặp, cần kiểm tra lại.")


# ---------------------------------------------------------------------------
# 4. Áp dụng dữ liệu đã duyệt vào TkbProject (Merge hoặc Replace)
# ---------------------------------------------------------------------------

def apply_import_to_project(
    project: TkbProject,
    preview: ImportPreviewResult,
    mode: str = "merge",  # merge | replace
    default_study_mode: str = "",
) -> dict[str, int]:
    """Đưa kết quả preview vào project. Trả về thống kê số bản ghi thêm mới."""
    if mode == "replace":
        project.teachers = []
        project.classes = []
        project.assignments = []
        project.pinned_lessons = []
        project.result = None

    stats = {"teachers_added": 0, "classes_added": 0, "assignments_added": 0, "departments_added": 0}
    default_campus = project.school.default_campus_id()

    def _teacher_key(name: str) -> str:
        # Giữ nguyên dấu tiếng Việt để không bao giờ gộp nhầm Huế/Huệ, Hòa/Hoa, Thiên/Thiện!
        return re.sub(r"\s+", " ", str(name or "").strip()).lower()

    # Map lookup theo khóa chuẩn hóa
    campus_by_key = {norm_key(c.name): c for c in project.school.campuses}
    dept_by_key = {norm_key(d.name): d for d in project.departments}
    sub_by_key = {norm_key(s.name): s for s in project.subjects}
    cls_by_key = {norm_key(c.name): c for c in project.classes}
    teacher_by_key = {_teacher_key(t.name): t for t in project.teachers}

    def ensure_campus(name: str) -> str:
        if not name.strip():
            return default_campus
        k = norm_key(name)
        if k in campus_by_key:
            return campus_by_key[k].id
        project.school.has_campuses = True
        short = "".join(w[0].upper() for w in name.split() if w)[:4] or "PH"
        cp = Campus(id=new_id("cp"), name=name.strip(), short_name=short, is_main=False)
        project.school.campuses.append(cp)
        campus_by_key[k] = cp
        return cp.id

    def ensure_dept(name: str) -> str:
        if not name.strip():
            return ""
        k = norm_key(name)
        if k in dept_by_key:
            return dept_by_key[k].id
        d = Department(id=new_id("dept"), name=name.strip())
        project.departments.append(d)
        dept_by_key[k] = d
        stats["departments_added"] += 1
        return d.id

    def ensure_subject(name: str, grade: str, periods: int) -> None:
        k = norm_key(name)
        if k not in sub_by_key:
            sc = SubjectConfig(
                name=name,
                short_name=name[:8],
                periods_by_grade={grade: periods},
                color=color_for_subject(name),
            )
            project.subjects.append(sc)
            sub_by_key[k] = sc

    def ensure_teacher(name: str, dept_id: str, sub: str, campus_id: str, role: str, reduction: int, unavail_txt: str, note: str) -> Teacher:
        k = _teacher_key(name)
        if k in teacher_by_key:
            t = teacher_by_key[k]
            if sub and sub not in t.subjects:
                t.subjects.append(sub)
            if dept_id and not t.department_id:
                t.department_id = dept_id
            if unavail_txt:
                for sk in parse_unavailable_text(unavail_txt, project):
                    if sk not in t.unavailable_slots:
                        t.unavailable_slots.append(sk)
            return t
        meta = preview.teacher_meta.get(name, {})
        red = max(reduction, int(meta.get("reduction", 0)))
        t = Teacher(
            id=new_id("gv"),
            name=name.strip(),
            department_id=dept_id,
            subjects=[sub] if sub else [],
            primary_campus_id=campus_id or default_campus,
            max_periods_week=max(19, 24 - min(red, 5)),
            reduction_periods=red,
            role=role or str(meta.get("role") or "GV"),
            unavailable_slots=parse_unavailable_text(unavail_txt, project),
            note=note or str(meta.get("note") or ""),
        )
        project.teachers.append(t)
        teacher_by_key[k] = t
        stats["teachers_added"] += 1
        return t

    def ensure_class(name: str, grade: str, campus_id: str, study_mode: str) -> ClassInfo:
        k = norm_key(name)
        if k in cls_by_key:
            c = cls_by_key[k]
            if study_mode:
                c.study_mode = study_mode
            if campus_id and campus_id != default_campus:
                c.campus_id = campus_id
            return c
        fallback_mode = default_study_mode or ("both" if project.school.operating_mode == "two_sessions" else "morning")
        c = ClassInfo(
            id=new_id("cls"),
            name=name.strip(),
            grade=grade or detect_grade_from_class(name),
            campus_id=campus_id or default_campus,
            home_room=f"P.{name.strip()}",
            study_mode=study_mode or fallback_mode,
        )
        project.classes.append(c)
        cls_by_key[k] = c
        stats["classes_added"] += 1
        return c

    existing_keys = {(a.class_id, a.teacher_id, norm_key(a.subject)) for a in project.assignments}

    for row in preview.rows:
        cid_campus = ensure_campus(row.campus_name)
        dept_id = ensure_dept(row.department_name)
        ensure_subject(row.subject, row.grade, row.periods)
        t = ensure_teacher(
            row.teacher_name, dept_id, row.subject, cid_campus,
            row.role, row.reduction_periods, row.unavailable_text, row.note,
        )
        c = ensure_class(row.class_name, row.grade, cid_campus, row.study_mode)
        akey = (c.id, t.id, norm_key(row.subject))
        if akey in existing_keys:
            # Cập nhật số tiết nếu nạp lại cùng bộ ba
            for existing in project.assignments:
                if (existing.class_id, existing.teacher_id, norm_key(existing.subject)) == akey:
                    existing.periods = row.periods
                    if row.room_need:
                        existing.room_need = row.room_need
                    break
            continue
        project.assignments.append(
            Assignment(
                id=new_id("pc"),
                class_id=c.id,
                teacher_id=t.id,
                subject=row.subject,
                periods=row.periods,
                double_periods=row.double_periods,
                room_need=row.room_need,
                note=row.note,
            )
        )
        existing_keys.add(akey)
        stats["assignments_added"] += 1

    # Gán GVCN từ cột Chủ nhiệm
    for cls_name, t_name in preview.homeroom_map.items():
        c = cls_by_key.get(norm_key(cls_name))
        if not c:
            c = ensure_class(cls_name, detect_grade_from_class(cls_name), default_campus, "")
        t = teacher_by_key.get(_teacher_key(t_name))
        if not t:
            t = ensure_teacher(t_name, "", "", default_campus, "GV", 0, "", "")
        c.homeroom_teacher_id = t.id

    # Tự điều chỉnh max_periods_week nếu GV được phân công nhiều hơn mức mặc định khởi tạo
    load_by_t: dict[str, int] = {}
    for a in project.assignments:
        load_by_t[a.teacher_id] = load_by_t.get(a.teacher_id, 0) + a.periods
    for t in project.teachers:
        if load_by_t.get(t.id, 0) > t.max_periods_week:
            t.max_periods_week = load_by_t[t.id]

    return stats


# ---------------------------------------------------------------------------
# 5. Tạo file mẫu Excel (.xlsx) và Word (.docx) chuẩn để người dùng tải dùng
# ---------------------------------------------------------------------------

def create_sample_excel_template(file_path: str | Path) -> Path:
    p = Path(file_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    wb = xlsxwriter.Workbook(str(p))
    hdr = wb.add_format({"bold": True, "bg_color": "#0F6B5C", "font_color": "#FFFFFF", "border": 1, "align": "center", "valign": "vcenter"})
    cell = wb.add_format({"border": 1, "valign": "vcenter"})

    # Sheet 1: Mẫu Danh sách chi tiết
    ws1 = wb.add_worksheet("1_DanhSachChiTiet")
    h1 = ["Giáo viên", "Tổ CM", "Môn", "Lớp", "Số tiết/tuần", "Tiết đôi", "Phòng BM", "Phân hiệu", "Buổi học", "Tiết nghỉ GV", "Ghi chú"]
    for c, text in enumerate(h1):
        ws1.write(0, c, text, hdr)
        ws1.set_column(c, c, 16)
    rows1 = [
        ["Hoàng Tấn Thiên", "Tổ Toán - Tin", "Toán", "61, 91, 92", 4, 1, "", "Điểm chính", "2 buổi", "T4C", "TTCM"],
        ["Hoàng Tấn Thiên", "Tổ Toán - Tin", "Tin học", "61", 1, 0, "Tin học", "Điểm chính", "2 buổi", "", ""],
        ["Trần Sáng", "Tổ Toán - Tin", "Toán", "66, 95, 96, 97", 4, 1, "", "Điểm chính", "2 buổi", "", "GVCN 97"],
        ["Dương Quang Tùng", "Tổ Toán - Tin", "Tin học", "62, 63, 64, 65, 66", 1, 0, "Tin học", "Điểm chính", "2 buổi", "", "QL phòng máy"],
    ]
    for r_idx, row in enumerate(rows1, start=1):
        for c_idx, v in enumerate(row):
            ws1.write(r_idx, c_idx, v, cell)

    # Sheet 2: Mẫu Ma trận Tổ chuyên môn (Phụ lục 2)
    ws2 = wb.add_worksheet("2_MaTranToCM")
    h2 = ["TT", "Họ và tên", "Chức vụ", "Toán", "Tin học", "Chủ nhiệm", "HĐTN", "Giảm trừ / kiêm nhiệm"]
    for c, text in enumerate(h2):
        ws2.write(0, c, text, hdr)
        ws2.set_column(c, c, 18)
    rows2 = [
        [1, "Hoàng Tấn Thiên", "TTCM", "61, 91, 92", "61", "—", "—", "TTCM: 3 tiết; Chuyển đổi số: 3 tiết"],
        [2, "Trần Sáng", "TPCM", "66, 95, 96, 97", "", "97", "—", "TPCM: 1 tiết"],
        [3, "Lê Thị Bình", "GV", "71, 81, 82", "", "71", "71", "—"],
        [4, "Dương Quang Tùng", "GV", "—", "62, 63, 64, 65, 66", "—", "—", "Quản lý phòng máy: 3 tiết"],
    ]
    for r_idx, row in enumerate(rows2, start=1):
        for c_idx, v in enumerate(row):
            ws2.write(r_idx, c_idx, v, cell)

    # Sheet 3: Mẫu Ma trận Lớp x Môn (VNEDU/SMAS)
    ws3 = wb.add_worksheet("3_MaTranLopMon")
    h3 = ["Lớp", "Phân hiệu", "Buổi", "Chủ nhiệm", "Toán", "Ngữ văn", "Tiếng Anh", "Tin học"]
    for c, text in enumerate(h3):
        ws3.write(0, c, text, hdr)
        ws3.set_column(c, c, 18)
    rows3 = [
        ["6/1", "Điểm chính", "2 buổi", "Nguyễn Thị Thảo", "Hoàng Tấn Thiên", "Phạm Thu Dung", "Đỗ Quốc Hải", "Hoàng Tấn Thiên"],
        ["6/2", "Phân hiệu 1", "2 buổi", "Lê Thị Bình", "Nguyễn Thị Thảo", "Phạm Thu Dung", "Đỗ Quốc Hải", "Dương Quang Tùng"],
    ]
    for r_idx, row in enumerate(rows3, start=1):
        for c_idx, v in enumerate(row):
            ws3.write(r_idx, c_idx, v, cell)

    wb.close()
    return p


def create_sample_docx_template(file_path: str | Path) -> Path:
    p = Path(file_path)
    p.parent.mkdir(parents=True, exist_ok=True)
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(2)
        sec.bottom_margin = Cm(2)
        sec.left_margin = Cm(2)
        sec.right_margin = Cm(1.5)
    p1 = doc.add_paragraph("PHỤ LỤC 2")
    p1.runs[0].bold = True
    p1.runs[0].font.name = "Times New Roman"
    p1.runs[0].font.size = Pt(13)
    p2 = doc.add_paragraph("PHÂN CÔNG CHUYÊN MÔN TỔ TOÁN - TIN HỌC")
    p2.runs[0].bold = True
    p2.runs[0].font.name = "Times New Roman"
    p2.runs[0].font.size = Pt(13)

    headers = ["TT", "Họ và tên", "Chức vụ", "Toán", "Tin học", "Chủ nhiệm", "HĐTN", "Giảm trừ / kiêm nhiệm"]
    data = [
        ["1", "Hoàng Tấn Thiên", "TTCM", "61, 91, 92", "61", "—", "—", "TTCM: 3 tiết\nChuyển đổi số: 3 tiết"],
        ["2", "Trần Sáng", "TPCM", "66, 95, 96, 97", "", "97", "—", "TPCM: 1 tiết"],
        ["3", "Lê Thị Bình", "GV", "71, 81, 82", "", "71", "71", "—"],
        ["4", "Dương Quang Tùng", "GV", "—", "62, 63, 64, 65, 66", "—", "—", "Quản lý phòng máy: 3 tiết"],
    ]
    tbl = doc.add_table(rows=1 + len(data), cols=len(headers))
    tbl.style = "Table Grid"
    for c_idx, text in enumerate(headers):
        cell = tbl.rows[0].cells[c_idx]
        cell.text = text
        for run in cell.paragraphs[0].runs:
            run.bold = True
            run.font.name = "Times New Roman"
            run.font.size = Pt(12)
    for r_idx, row in enumerate(data, start=1):
        for c_idx, text in enumerate(row):
            cell = tbl.rows[r_idx].cells[c_idx]
            cell.text = text
            for run in cell.paragraphs[0].runs:
                run.font.name = "Times New Roman"
                run.font.size = Pt(12)
    doc.save(str(p))
    return p
