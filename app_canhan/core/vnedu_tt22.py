"""Tiện ích đọc bảng điểm Excel (.xlsx / .csv) từ vnEdu / SMAS:
- Thống kê xếp loại theo Thông tư 22/2021/TT-BGDĐT (Tốt >= 8.0, Khá >= 6.5, Đạt >= 5.0, Chưa đạt < 5.0).
- Sinh nhận xét học bạ cá nhân hóa không trùng lặp theo từng mức điểm.
- Xuất đồng thời tệp .csv (mở thẳng bằng Excel để copy-paste lên vnEdu/SMAS) và .docx (bảng thống kê dán vào Báo cáo Sơ kết/Tổng kết).
"""

from __future__ import annotations

import csv
import re
import zipfile
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt


@dataclass
class StudentScore:
    stt: int
    ho_ten: str
    lop: str
    diem_tb: float
    muc: str
    nhan_xet: str


_REMARKS_TOT = [
    "Nắm vững kiến thức trọng tâm, tư duy nhanh nhạy, trình bày lời giải khoa học và tích cực phát biểu xây dựng bài.",
    "Học tập rất chăm chỉ, vận dụng linh hoạt kiến thức vào bài tập thực tế, bài làm cẩn thận và đạt kết quả xuất sắc.",
    "Có năng lực tự học tốt, tiếp thu bài nhanh, thường xuyên hỗ trợ bạn học trong hoạt động nhóm và hoàn thành xuất sắc nhiệm vụ.",
    "Ý thức học tập tự giác cao, lập luận chặt chẽ, tính toán chính xác và có nhiều sáng tạo trong giải quyết vấn đề.",
    "Nổi trội về tư duy logic, nắm chắc các dạng bài nâng cao, trình bày sạch đẹp và giữ vững phong độ học tập ổn định.",
    "Chủ động nghiên cứu bài trước khi đến lớp, thực hành thành thạo và đạt kết quả rất cao trong các bài kiểm tra định kỳ.",
    "Tác phong học tập nghiêm túc, khả năng phân tích bài toán tốt, xứng đáng là tấm gương tích cực của lớp.",
    "Hoàn thành xuất sắc yêu cầu cần đạt của môn học, tự tin trình bày ý kiến trước lớp và biết vận dụng kiến thức vào đời sống.",
]

_REMARKS_KHA = [
    "Nắm được kiến thức cơ bản, chăm chỉ làm bài tập; cần rèn thêm kỹ năng trình bày và cẩn thận hơn ở các câu vận dụng.",
    "Tiếp thu bài khá tốt, tích cực tham gia hoạt động nhóm; phát huy thêm tính chủ động ở các dạng bài tập nâng cao.",
    "Có ý thức học tập tốt, giải quyết khá ổn các bài tập cơ bản; cần ôn kỹ các bước biến đổi để hạn chế sai sót nhỏ.",
    "Hoàn thành tốt các nhiệm vụ học tập được giao, biết vận dụng công thức vào bài làm; cần tự tin phát biểu xây dựng bài hơn.",
    "Học tập đều tay, nắm khá vững lý thuyết; nên luyện thêm các bài toán tổng hợp để bứt phá lên mức Tốt.",
    "Thái độ học tập nghiêm túc, ghi chép đầy đủ; chú ý kiểm tra lại kết quả tính toán để đạt điểm cao hơn.",
    "Hiểu bài trên lớp khá nhanh, làm bài tập đầy đủ; cần rèn thêm khả năng lập luận chặt chẽ ở phần tự luận.",
    "Có tiến bộ trong quá trình học tập, nắm chắc nội dung cốt lõi; tiếp tục duy trì nề nếp tự học ở nhà.",
]

_REMARKS_DAT = [
    "Nắm được kiến thức ở mức cơ bản, hoàn thành yêu cầu tối thiểu; cần chăm chỉ làm thêm bài tập ở nhà để củng cố kỹ năng.",
    "Có cố gắng trong giờ học nhưng tốc độ tiếp thu còn chậm; cần tập trung nghe giảng và mạnh dạn hỏi thầy cô khi chưa hiểu.",
    "Làm được các câu nhận biết và thông hiểu đơn giản; cần ôn lại kiến thức nền tảng và rèn tính cẩn thận khi tính toán.",
    "Hoàn thành nhiệm vụ học tập ở mức đạt yêu cầu; cần tăng cường tự ôn luyện các dạng bài cơ bản để nâng cao kết quả.",
    "Ý thức học tập tương đối ổn nhưng chưa thật sự chủ động; cần ghi chép đầy đủ và chuẩn bị bài kỹ hơn trước khi đến lớp.",
    "Biết vận dụng công thức cơ bản vào bài tập quen thuộc; cần rèn thêm kỹ năng đọc đề và trình bày từng bước rõ ràng.",
    "Có tinh thần hợp tác trong nhóm, tuy nhiên kỹ năng làm bài độc lập còn hạn chế; cần rèn luyện thường xuyên hơn.",
    "Đạt yêu cầu cơ bản của môn học; nên dành thêm thời gian hệ thống lại các khái niệm trọng tâm để tiến bộ rõ rệt hơn.",
]

_REMARKS_CHUA_DAT = [
    "Chưa nắm vững kiến thức cơ bản, còn lúng túng khi làm bài tập; cần phụ đạo bổ sung kiến thức nền và tăng cường luyện tập ở nhà.",
    "Kết quả kiểm tra chưa đạt yêu cầu, kỹ năng tính toán còn nhiều sai sót; cần tập trung cao độ trong giờ học và có sự phối hợp kèm cặp từ gia đình.",
    "Tiếp thu bài còn chậm, chưa hoàn thành đều đặn bài tập được giao; cần rà soát lại các kiến thức cốt lõi và tích cực trao đổi với giáo viên.",
    "Nền tảng kiến thức còn hổng ở nhiều nội dung trọng tâm; cần kiên trì ôn luyện lại từ các bài tập mức độ nhận biết cơ bản.",
    "Chưa chủ động trong học tập, thường bỏ sót câu hỏi tự luận; cần cải thiện thái độ học tập và thực hành từng bước dưới sự hướng dẫn của GV.",
    "Còn gặp nhiều khó khăn khi vận dụng lý thuyết vào bài tập; cần tích cực tham gia các buổi ôn tập, phụ đạo để kịp thời khắc phục.",
]


def _col_letters_to_idx(col_ref: str) -> int:
    idx = 0
    for ch in col_ref:
        if ch.isalpha():
            idx = idx * 26 + (ord(ch.upper()) - ord("A") + 1)
    return max(0, idx - 1)


def _read_xlsx_rows(path: Path) -> list[list[str]]:
    """Đọc trực tiếp sheet đầu tiên của tệp .xlsx bằng zipfile + ElementTree (không cần openpyxl)."""
    with zipfile.ZipFile(path, "r") as zf:
        shared: list[str] = []
        if "xl/sharedStrings.xml" in zf.namelist():
            root_ss = ET.fromstring(zf.read("xl/sharedStrings.xml"))
            for si in root_ss:
                if si.tag.endswith("}si") or si.tag == "si":
                    parts = [t.text or "" for t in si.iter() if t.tag.endswith("}t") or t.tag == "t"]
                    shared.append("".join(parts))

        sheet_names = sorted(
            n for n in zf.namelist() if re.match(r"^xl/worksheets/sheet\d+\.xml$", n)
        )
        if not sheet_names:
            return []
        root_sh = ET.fromstring(zf.read(sheet_names[0]))
        rows: list[list[str]] = []
        for row_el in root_sh.iter():
            if not (row_el.tag.endswith("}row") or row_el.tag == "row"):
                continue
            row_map: dict[int, str] = {}
            max_col = -1
            for c_el in row_el:
                if not (c_el.tag.endswith("}c") or c_el.tag == "c"):
                    continue
                ref = c_el.attrib.get("r", "")
                m_col = re.match(r"([A-Za-z]+)", ref)
                c_idx = _col_letters_to_idx(m_col.group(1)) if m_col else (max_col + 1)
                max_col = max(max_col, c_idx)
                c_type = c_el.attrib.get("t", "")
                val = ""
                if c_type == "inlineStr":
                    val = "".join(t.text or "" for t in c_el.iter() if t.tag.endswith("}t") or t.tag == "t")
                else:
                    v_el = next((ch for ch in c_el if ch.tag.endswith("}v") or ch.tag == "v"), None)
                    raw_v = (v_el.text or "").strip() if v_el is not None else ""
                    if c_type == "s" and raw_v.isdigit():
                        s_i = int(raw_v)
                        val = shared[s_i] if 0 <= s_i < len(shared) else ""
                    else:
                        val = raw_v
                row_map[c_idx] = val.strip()
            if max_col >= 0:
                rows.append([row_map.get(i, "") for i in range(max_col + 1)])
        return rows


def _read_csv_rows(path: Path) -> list[list[str]]:
    raw = path.read_text(encoding="utf-8-sig", errors="replace")
    dialect = csv.Sniffer().sniff(raw[:2048], delimiters=",;\t") if raw.strip() else csv.excel
    return [[c.strip() for c in r] for r in csv.reader(raw.splitlines(), dialect)]


def _parse_float(s: str) -> float | None:
    t = (s or "").strip().replace(",", ".")
    if not t:
        return None
    try:
        v = float(t)
        return v if 0.0 <= v <= 10.0 else None
    except ValueError:
        return None


def _classify_tt22(score: float) -> str:
    if score >= 8.0:
        return "Tốt"
    if score >= 6.5:
        return "Khá"
    if score >= 5.0:
        return "Đạt"
    return "Chưa đạt"


def analyze_vnedu_excel(
    input_path: Path,
    output_dir: Path,
    mon_hoc: str = "Toán",
    lop_default: str = "",
) -> tuple[bool, str, dict]:
    """Đọc bảng điểm vnEdu/SMAS (.xlsx/.csv), thống kê TT 22/2021 và xuất 2 tệp: .csv & .docx."""
    if not input_path.is_file():
        return False, f"Không tìm thấy tệp: {input_path}", {}
    ext = input_path.suffix.lower()
    try:
        if ext == ".xlsx":
            rows = _read_xlsx_rows(input_path)
        elif ext in {".csv", ".tsv", ".txt"}:
            rows = _read_csv_rows(input_path)
        else:
            return False, "Chỉ hỗ trợ tệp Excel `.xlsx` hoặc `.csv` xuất từ vnEdu / SMAS.", {}
    except Exception as exc:
        return False, f"Không đọc được bảng điểm: {exc}", {}

    if len(rows) < 2:
        return False, "Tệp bảng điểm trống hoặc không đủ dữ liệu.", {}

    # Tự nhận diện dòng tiêu đề & cột Họ tên, Lớp, Điểm TB (TBM / ĐTB / Tổng kết / Điểm)
    hdr_idx = -1
    col_name = -1
    col_class = -1
    col_score = -1

    for r_i, row in enumerate(rows[:15]):
        norm = [c.lower().strip() for c in row]
        for c_i, cell in enumerate(norm):
            if any(k in cell for k in ("họ và tên", "họ tên", "ho ten", "học sinh")):
                col_name = c_i
            if cell in {"lớp", "lop"} or "tên lớp" in cell:
                col_class = c_i
            if any(k in cell for k in ("tbm", "đtb", "dtb", "trung bình", "tổng kết", "điểm tb", "diem tb", "tb hk", "tb cn")):
                col_score = c_i
        if col_name >= 0 and col_score >= 0:
            hdr_idx = r_i
            break

    # Fallback: nếu chỉ thấy cột Họ tên, chọn cột số điểm cuối cùng có giá trị [0..10]
    if hdr_idx < 0:
        for r_i, row in enumerate(rows[:15]):
            norm = [c.lower().strip() for c in row]
            for c_i, cell in enumerate(norm):
                if any(k in cell for k in ("họ và tên", "họ tên", "học sinh")):
                    col_name = c_i
                    hdr_idx = r_i
                    break
            if hdr_idx >= 0:
                break
        if hdr_idx >= 0 and col_score < 0:
            sample = rows[hdr_idx + 1 : hdr_idx + 12]
            best_c, best_hits = -1, 0
            max_c = max((len(r) for r in sample), default=0)
            for c_i in range(max_c):
                if c_i == col_name or c_i == col_class:
                    continue
                hits = sum(1 for r in sample if c_i < len(r) and _parse_float(r[c_i]) is not None)
                if hits >= best_hits and hits > 0:
                    best_hits = hits
                    best_c = c_i
            col_score = best_c

    if hdr_idx < 0 or col_name < 0 or col_score < 0:
        return (
            False,
            "Không nhận diện được cột 'Họ và tên' và cột 'ĐTB / TBM' trong bảng điểm. Hãy kiểm tra lại dòng tiêu đề tệp Excel.",
            {},
        )

    students: list[StudentScore] = []
    pool_idx = {"Tốt": 0, "Khá": 0, "Đạt": 0, "Chưa đạt": 0}
    pools = {
        "Tốt": _REMARKS_TOT,
        "Khá": _REMARKS_KHA,
        "Đạt": _REMARKS_DAT,
        "Chưa đạt": _REMARKS_CHUA_DAT,
    }

    for row in rows[hdr_idx + 1 :]:
        if col_name >= len(row) or col_score >= len(row):
            continue
        name = row[col_name].strip()
        if not name or len(name) < 2 or name.lower().startswith(("tổng", "cộng", "trung bình", "ghi chú")):
            continue
        val = _parse_float(row[col_score])
        if val is None:
            continue
        lop = row[col_class].strip() if (0 <= col_class < len(row) and row[col_class].strip()) else lop_default
        muc = _classify_tt22(val)
        pool = pools[muc]
        nx = pool[pool_idx[muc] % len(pool)]
        pool_idx[muc] += 1
        students.append(StudentScore(len(students) + 1, name, lop, round(val, 1), muc, nx))

    if not students:
        return False, "Không đọc được dòng học sinh hợp lệ nào có điểm từ 0 đến 10.", {}

    total = len(students)
    counts = {k: sum(1 for s in students if s.muc == k) for k in ("Tốt", "Khá", "Đạt", "Chưa đạt")}
    pcts = {k: round(counts[k] * 100.0 / total, 1) for k in counts}
    avg_all = round(sum(s.diem_tb for s in students) / total, 2)

    output_dir.mkdir(parents=True, exist_ok=True)
    stem = input_path.stem
    csv_out = output_dir / f"{stem}_NhanXet_TT22.csv"
    docx_out = output_dir / f"{stem}_ThongKe_TT22.docx"

    # 1. Xuất CSV UTF-8-SIG (mở bằng Excel không lỗi font tiếng Việt, copy-paste thẳng lên vnEdu/SMAS)
    with csv_out.open("w", encoding="utf-8-sig", newline="") as f:
        w = csv.writer(f)
        w.writerow(["STT", "Họ và tên", "Lớp", f"ĐTB {mon_hoc}", "Mức đánh giá (TT 22)", "Nhận xét học bạ gợi ý"])
        for s in students:
            w.writerow([s.stt, s.ho_ten, s.lop, s.diem_tb, s.muc, s.nhan_xet])

    # 2. Xuất Word (.docx) bảng thống kê chuẩn NĐ 30 dán thẳng vào Báo cáo Sơ kết / Tổng kết
    doc = Document()
    for sec in doc.sections:
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(3.0)
        sec.right_margin = Cm(1.5)
    doc.styles["Normal"].font.name = "Times New Roman"
    doc.styles["Normal"].font.size = Pt(13)

    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_t = p_title.add_run(f"BẢNG THỐNG KÊ CHẤT LƯỢNG MÔN {mon_hoc.upper()} (THEO THÔNG TƯ 22/2021/TT-BGDĐT)")
    r_t.bold = True
    r_t.font.size = Pt(13)

    p_sub = doc.add_paragraph(
        f"Nguồn dữ liệu: {input_path.name} — Tổng số học sinh: {total} — Điểm trung bình chung: {avg_all}"
    )
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER

    tbl = doc.add_table(rows=2, cols=10)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.style = "Table Grid"
    headers = ["Sĩ số", "Tốt (SL)", "Tốt (%)", "Khá (SL)", "Khá (%)", "Đạt (SL)", "Đạt (%)", "Chưa đạt (SL)", "Chưa đạt (%)", "ĐTB chung"]
    vals = [
        str(total),
        str(counts["Tốt"]), f"{pcts['Tốt']}%",
        str(counts["Khá"]), f"{pcts['Khá']}%",
        str(counts["Đạt"]), f"{pcts['Đạt']}%",
        str(counts["Chưa đạt"]), f"{pcts['Chưa đạt']}%",
        str(avg_all),
    ]
    for i, h in enumerate(headers):
        cell = tbl.rows[0].cells[i]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h)
        r.bold = True
        r.font.size = Pt(10.5)
    for i, v in enumerate(vals):
        cell = tbl.rows[1].cells[i]
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(v)
        r.font.size = Pt(10.5)

    doc.add_paragraph("")
    p_h2 = doc.add_paragraph()
    r_h2 = p_h2.add_run("DANH SÁCH GỢI Ý NHẬN XÉT HỌC BẠ (COPY-PASTE LÊN vnEdu / SMAS):")
    r_h2.bold = True

    t2 = doc.add_table(rows=len(students) + 1, cols=5)
    t2.style = "Table Grid"
    for i, h in enumerate(["STT", "Họ và tên", "ĐTB", "Mức", "Nhận xét học bạ gợi ý"]):
        r = t2.rows[0].cells[i].paragraphs[0].add_run(h)
        r.bold = True
        r.font.size = Pt(11)
    for idx, s in enumerate(students, start=1):
        row_cells = t2.rows[idx].cells
        for j, val in enumerate([str(s.stt), s.ho_ten, str(s.diem_tb), s.muc, s.nhan_xet]):
            r = row_cells[j].paragraphs[0].add_run(val)
            r.font.size = Pt(11)

    doc.save(str(docx_out))

    stats = {
        "total": total,
        "counts": counts,
        "pcts": pcts,
        "avg": avg_all,
        "csv_path": str(csv_out),
        "docx_path": str(docx_out),
    }
    msg = (
        f"Đã phân tích {total} HS (ĐTB: {avg_all}): "
        f"Tốt {counts['Tốt']} ({pcts['Tốt']}%) | Khá {counts['Khá']} ({pcts['Khá']}%) | "
        f"Đạt {counts['Đạt']} ({pcts['Đạt']}%) | Chưa đạt {counts['Chưa đạt']} ({pcts['Chưa đạt']}%)."
    )
    return True, msg, stats
