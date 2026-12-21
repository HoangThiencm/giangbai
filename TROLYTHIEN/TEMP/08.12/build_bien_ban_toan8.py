# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Mm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls

OUT_DIR = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12"
os.makedirs(OUT_DIR, exist_ok=True)
DOCX_PATH = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_Toan_8_HKI.docx")
MD_PATH = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_Toan_8_HKI.md")

def remove_table_borders(table):
    table._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    ))

def set_table_borders(table, color="000000", sz="4"):
    table._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        '</w:tblBorders>'
    ))

def set_cell_shading(cell, fill):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))

def set_row_cant_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))

def set_row_header(row):
    row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))

def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    cell._tc.get_or_add_tcPr().append(parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        '</w:tcMar>'
    ))

def add_p(doc, text="", bold=False, italic=False, size=13, align=WD_ALIGN_PARAGRAPH.JUSTIFY,
          space_before=0, space_after=3, first_indent=0):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.15
    if first_indent:
        pf.first_line_indent = Mm(first_indent)
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
    return p

def add_labeled_p(doc, label, text, size=13, space_after=3, first_indent=12.7):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.15
    if first_indent:
        pf.first_line_indent = Mm(first_indent)
    r1 = p.add_run(label); r1.font.name = "Times New Roman"; r1.font.size = Pt(size); r1.bold = True
    r2 = p.add_run(text); r2.font.name = "Times New Roman"; r2.font.size = Pt(size)
    return p

doc = Document()
for s in doc.sections:
    s.page_width = Mm(210); s.page_height = Mm(297)
    s.top_margin = Mm(20); s.bottom_margin = Mm(20)
    s.left_margin = Mm(30); s.right_margin = Mm(15)

# ---- Quốc hiệu & Tên cơ quan (NĐ 30/2020/NĐ-CP) ----
htbl = doc.add_table(rows=1, cols=2)
htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
remove_table_borders(htbl)
set_row_cant_split(htbl.rows[0])

c_left = htbl.rows[0].cells[0]; c_left.width = Mm(68); set_cell_margins(c_left, 0, 0, 0, 0)
p1 = c_left.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1.paragraph_format.space_after = Pt(1)
r = p1.add_run("TRƯỜNG THCS TRẦN PHÚ"); r.font.name = "Times New Roman"; r.font.size = Pt(12)
p2 = c_left.add_paragraph(); p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(2)
r = p2.add_run("TỔ TOÁN – TIN"); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
p2l = c_left.add_paragraph(); p2l.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2l.paragraph_format.space_after = Pt(0)
rl = p2l.add_run("──────────"); rl.font.name = "Times New Roman"; rl.font.size = Pt(10)

c_right = htbl.rows[0].cells[1]; c_right.width = Mm(97); set_cell_margins(c_right, 0, 0, 0, 0)
p3 = c_right.paragraphs[0]; p3.alignment = WD_ALIGN_PARAGRAPH.CENTER; p3.paragraph_format.space_after = Pt(1)
r = p3.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM"); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
p4 = c_right.add_paragraph(); p4.alignment = WD_ALIGN_PARAGRAPH.CENTER; p4.paragraph_format.space_after = Pt(2)
r = p4.add_run("Độc lập – Tự do – Hạnh phúc"); r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True
p4l = c_right.add_paragraph(); p4l.alignment = WD_ALIGN_PARAGRAPH.CENTER; p4l.paragraph_format.space_after = Pt(0)
rl2 = p4l.add_run("────────────────────"); rl2.font.name = "Times New Roman"; rl2.font.size = Pt(10)

add_p(doc, "Xuân Đông, ngày 08 tháng 12 năm 2026", italic=True, size=13, align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=6, space_after=8)

# ---- Tiêu đề ----
add_p(doc, "BIÊN BẢN", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=2)
add_p(doc, "Thẩm định ma trận, bản đặc tả và đề cương ôn tập cuối học kì I môn Toán 8", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(doc, "Năm học 2026–2027", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

# ---- I. THÔNG TIN THẨM ĐỊNH ----
add_p(doc, "I. THÔNG TIN THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=4, space_after=4)
add_labeled_p(doc, "Đơn vị thẩm định: ", "Tổ Toán – Tin, Trường THCS Trần Phú.")
add_labeled_p(doc, "Người chủ trì: ", "Thầy Hoàng Tấn Thiên, Tổ trưởng chuyên môn.")
add_labeled_p(doc, "Giáo viên biên soạn: ", "Cô Lê Thị Bình và thầy Trần Long Hải.")
add_labeled_p(doc, "Hồ sơ thẩm định (bản nộp trước khi chỉnh sửa): ", "Ma trận và Bản đặc tả đề kiểm tra cuối học kì I (Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx), Đề cương ôn tập cuối học kì I (Đề cương Toán 8 cuối HKI NH 2026-2027.docx), đối chiếu với Phân phối chương trình (Phụ lục III – Kế hoạch giáo dục của giáo viên môn Toán 8, năm học 2026–2027).")
add_labeled_p(doc, "Hình thức kiểm tra theo ma trận: ", "Trắc nghiệm (3,0 điểm — 12 câu) kết hợp Tự luận (7,0 điểm — 5 bài); thời gian làm bài: 90 phút; thang điểm: 10.")

# ---- II. KẾT QUẢ THẨM ĐỊNH ----
add_p(doc, "II. KẾT QUẢ THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(doc, "1. Ma trận và cơ cấu điểm", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4, first_indent=12.7)
add_p(doc, "Phạm vi kiến thức bao phủ đầy đủ 5 chương học kì I (Chương I: Đa thức; Chương II: Hằng đẳng thức đáng nhớ và ứng dụng; Chương III: Tứ giác; Chương IV: Định lí Thalès; Chương V: Dữ liệu và biểu đồ), khớp với Phụ lục III môn Toán 8. Tổng điểm toàn bài là 10,0 điểm: Đại số 4,75 điểm (47,5%), Hình học 3,5 điểm (35%), Thống kê 1,75 điểm (17,5%). Phân bố điểm theo mức độ nhận thức như sau:", size=13, space_after=4, first_indent=12.7)

tbl = doc.add_table(rows=6, cols=4)
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
set_table_borders(tbl)
headers = ["Mức độ nhận thức", "Trắc nghiệm", "Tự luận", "Tổng điểm / Tỉ lệ"]
rows_data = [
    ("Nhận biết", "2,5 (10 câu)", "1,5 (3 ý)", "4,0 điểm (40%)"),
    ("Thông hiểu", "0,5 (2 câu)", "2,5 (4 ý)", "3,0 điểm (30%)"),
    ("Vận dụng", "0", "2,5 (4 ý)", "2,5 điểm (25%)"),
    ("Vận dụng cao", "0", "0,5 (1 bài)", "0,5 điểm (5%)"),
    ("Tổng cộng", "3,0 (30%)", "7,0 (70%)", "10,0 điểm (100%)")
]
widths = [48, 36, 36, 45]
set_row_header(tbl.rows[0]); set_row_cant_split(tbl.rows[0])
for i, h in enumerate(headers):
    c = tbl.rows[0].cells[i]; c.width = Mm(widths[i]); set_cell_shading(c, "E9EDF4"); set_cell_margins(c)
    p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(h); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
for ri, rdata in enumerate(rows_data, 1):
    set_row_cant_split(tbl.rows[ri])
    for ci, val in enumerate(rdata):
        c = tbl.rows[ri].cells[ci]; c.width = Mm(widths[ci]); set_cell_margins(c)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.LEFT if ci == 0 else WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(val); r.font.name = "Times New Roman"; r.font.size = Pt(12)
        if ri == 5: r.bold = True

add_p(doc, "2. Nội dung cần chỉnh sửa (tại hồ sơ nộp ban đầu)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=3, first_indent=12.7)

add_p(doc, "a) Đối chiếu Ma trận và Bản đặc tả (Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=2, space_after=2, first_indent=12.7)
for line in [
    "- Đảo ngược vị trí Bài 1a và Bài 1b: Tại Khung Ma trận (trang 2), Bài 1a thuộc Chủ đề 1 (Đa thức) và Bài 1b thuộc Chủ đề 2 (Hằng đẳng thức đáng nhớ); nhưng tại Bản mô tả mức độ đánh giá (trang 5) lại ghi ngược Bài 1b ở Chủ đề 1 và Bài 1a ở Chủ đề 2.",
    "- Đặt sai hàng mức độ nhận thức trong Bản mô tả (trang 5): Cả Bài 1b (Chủ đề 1) và Bài 1a (Chủ đề 2) đều ghi ở cột Nhận biết (NB) nhưng lại nằm trên dòng Thông hiểu. Đề nghị chuyển Bài 1a, Bài 1b về đúng dòng Nhận biết khớp với Khung Ma trận.",
    "- Thể thức và chính tả: Lặp số mục lớn “I.” (trang 1: I. MỤC TIÊU; trang 2: I. KHUNG MA TRẬN; trang 4: II. BẢN MÔ TẢ...) và dư 1 trang trắng cuối tệp (trang 12); Mục I.1 lặp cụm từ “phân tích đa thức thành nhân tử phân tích đa thức thành nhân tử” và thiếu chữ “biết” (“Nhận dấu hiệu...”); Bảng 2 dòng 5 thiếu ngoặc mở (“27,5%)”); Bảng 3 dòng 11 dính chữ “vàdấu hiệu” và thiếu chữ “hình” (“của chữ nhật”)."
]:
    add_p(doc, line, size=13, space_after=3, first_indent=12.7)

add_p(doc, "b) Đề cương ôn tập (Đề cương Toán 8 cuối HKI NH 2026-2027.docx)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=2, first_indent=12.7)
for line in [
    "- Phần II.B (Hình học), Bài 3 (trang 3): Đầu bài cho tam giác ABC có điều kiện “AB < AC”, nhưng ý b) hỏi điều kiện của tam giác ABC để tứ giác ADCK là hình chữ nhật (khi đó AD ⊥ BC, tức tam giác ABC cân tại A, suy ra AB = AC — mâu thuẫn với điều kiện AB < AC). Đề nghị bỏ điều kiện “(AB < AC)” ở giả thiết ban đầu.",
    "- Các điểm rà soát bổ sung: Phần I Trắc nghiệm giáo viên đưa trên OLM nên chưa thẩm định ngân hàng câu hỏi trên OLM (24 câu trắc nghiệm và 10 bài tự luận trong 2 Đề tham khảo đã tự giải kiểm chứng đều đúng khoa học). Đề nghị bỏ giả thiết thừa không dùng tới (điểm N ở Đề 2 Bài 4, đường cao AH ở Đề 1 Bài 4), sửa lỗi viết hoa “? tìm bậc” (Bài 1 trang 1), thêm khoảng trắng “a) Thực hiện” (Đề 2 Bài 2a trang 6) và kiểm tra bản in thử công thức MathType (Bài 4b, Bài 6c) cùng ký hiệu vòng cung phân giác ở Đề 2 Câu 9 khi in đen trắng."
]:
    add_p(doc, line, size=13, space_after=3, first_indent=12.7)

# ---- III. KẾT LUẬN VÀ KIẾN NGHỊ ----
add_p(doc, "III. KẾT LUẬN VÀ KIẾN NGHỊ", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(doc, "1. Kết luận thẩm định: Hồ sơ Ma trận – Bản đặc tả và Đề cương ôn tập cuối học kì I môn Toán 8 (bản nộp ban đầu) xếp mức CẦN CHỈNH SỬA các nội dung nêu tại mục II.2 trước khi phát đề cương cho học sinh ôn tập và triển khai biên soạn đề kiểm tra chính thức.", size=13, space_after=3, first_indent=12.7)
add_p(doc, "2. Kiến nghị: Giáo viên biên soạn (cô Lê Thị Bình và thầy Trần Long Hải) thực hiện chỉnh sửa; Tổ trưởng chuyên môn kiểm tra lại bản hoàn chỉnh (ma trận, bản đặc tả, đề cương) trước khi trình Ban Giám hiệu phê duyệt.", size=13, space_after=10, first_indent=12.7)

# ---- Khung ký duyệt 3 bên ----
stbl = doc.add_table(rows=2, cols=3)
stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
remove_table_borders(stbl)
set_row_cant_split(stbl.rows[0]); set_row_cant_split(stbl.rows[1])
sig_headers = ["GIÁO VIÊN BIÊN SOẠN", "TỔ TRƯỞNG\nCHUYÊN MÔN", "BAN GIÁM HIỆU DUYỆT"]
sig_names = ["Lê Thị Bình\nTrần Long Hải", "Hoàng Tấn Thiên", ""]
for i in range(3):
    c0 = stbl.rows[0].cells[i]; c0.width = Mm(55); set_cell_margins(c0, 40, 40, 20, 20)
    p = c0.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(42)
    r = p.add_run(sig_headers[i]); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
    c1 = stbl.rows[1].cells[i]; c1.width = Mm(55); set_cell_margins(c1, 20, 20, 20, 20)
    p = c1.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(sig_names[i]); r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True

doc.save(DOCX_PATH)

md = """# BIÊN BẢN THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP CUỐI HỌC KÌ I MÔN TOÁN 8
**Năm học 2026–2027**  
*Trường THCS Trần Phú — Tổ Toán – Tin | Xuân Đông, ngày 08 tháng 12 năm 2026*

## I. THÔNG TIN THẨM ĐỊNH
- **Đơn vị thẩm định:** Tổ Toán – Tin, Trường THCS Trần Phú.
- **Người chủ trì:** Thầy Hoàng Tấn Thiên, Tổ trưởng chuyên môn.
- **Giáo viên biên soạn:** Cô Lê Thị Bình và thầy Trần Long Hải.
- **Hồ sơ thẩm định (trước khi chỉnh sửa):** `Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx`, `Đề cương Toán 8 cuối HKI NH 2026-2027.docx`, đối chiếu với `Phu-luc-3-Toan 8.docx`.
- **Hình thức kiểm tra theo ma trận:** Trắc nghiệm (3,0đ – 12 câu) kết hợp Tự luận (7,0đ – 5 bài); 90 phút; thang điểm 10.

## II. KẾT QUẢ THẨM ĐỊNH
### 1. Ma trận và cơ cấu điểm
Phạm vi đủ 5 chương HKI khớp Phụ lục III. Tổng điểm 10,0 điểm: NB 4,0đ (40%) – TH 3,0đ (30%) – VD 2,5đ (25%) – VDC 0,5đ (5%).

### 2. Nội dung cần chỉnh sửa (tại hồ sơ nộp ban đầu)
- **Ma trận & Bản đặc tả:**
  + Đảo ngược vị trí Bài 1a và Bài 1b giữa Khung Ma trận (trang 2) và Bản mô tả (trang 5).
  + Đặt sai hàng mức độ nhận thức trong Bản mô tả (trang 5): Bài 1b (CĐ 1) và Bài 1a (CĐ 2) ghi ở cột NB nhưng nằm trên dòng Thông hiểu.
  + Lặp số mục lớn `I.` hai lần, dư 1 trang trắng cuối tệp (trang 12); lỗi lặp cụm từ *"phân tích đa thức thành nhân tử"*, thiếu chữ *"biết"*, thiếu ngoặc `(27,5%)`, dính chữ *"vàdấu hiệu"*, thiếu *"hình"* (*"của chữ nhật"*).
- **Đề cương ôn tập:**
  + Trang 3, Phần II.B Hình học, Bài 3: Giả thiết `AB < AC` mâu thuẫn với yêu cầu ý b) (để `ADCK` là hình chữ nhật thì $AB = AC$). Đề nghị bỏ `(AB < AC)`.
  + Lưu ý kiểm tra bản in thử công thức MathType (Bài 4b, 6c) và vòng cung phân giác Đề 2 Câu 9 khi in đen trắng; bỏ giả thiết thừa (điểm `N` ở Đề 2 Bài 4, đường cao `AH` ở Đề 1 Bài 4); sửa lỗi viết hoa *"? tìm bậc"* và khoảng trắng *"a)Thực hiện"*.

## III. KẾT LUẬN VÀ KIẾN NGHỊ
- **Kết luận:** Hồ sơ xếp mức **CẦN CHỈNH SỬA** trước khi phát cho học sinh và biên soạn đề kiểm tra chính thức.
- **Kiến nghị:** Giáo viên biên soạn (Lê Thị Bình, Trần Long Hải) chỉnh sửa; Tổ trưởng chuyên môn (Hoàng Tấn Thiên) kiểm tra lại trước khi trình Ban Giám hiệu phê duyệt.

| GIÁO VIÊN BIÊN SOẠN | TỔ TRƯỞNG CHUYÊN MÔN | BAN GIÁM HIỆU DUYỆT |
| :---: | :---: | :---: |
| *Lê Thị Bình / Trần Long Hải* | *Hoàng Tấn Thiên* | *(Chờ duyệt)* |
"""
with open(MD_PATH, "w", encoding="utf-8") as f:
    f.write(md)

print("SAVED:", DOCX_PATH)
print("SAVED:", MD_PATH)
