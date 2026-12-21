# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls

OUT_DIR = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12"
os.makedirs(OUT_DIR, exist_ok=True)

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
          space_before=0, space_after=3, first_indent=0, color=None):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before); pf.space_after = Pt(space_after); pf.line_spacing = 1.15
    if first_indent: pf.first_line_indent = Mm(first_indent)
    if text:
        r = p.add_run(text); r.font.name = "Times New Roman"; r.font.size = Pt(size); r.bold = bold; r.italic = italic
        if color: r.font.color.rgb = RGBColor(*color)
    return p

def add_labeled_p(doc, label, text, size=13, space_after=3, first_indent=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.space_before = Pt(0); pf.space_after = Pt(space_after); pf.line_spacing = 1.15
    if first_indent: pf.first_line_indent = Mm(first_indent)
    r1 = p.add_run(label); r1.font.name = "Times New Roman"; r1.font.size = Pt(size); r1.bold = True
    r2 = p.add_run(text); r2.font.name = "Times New Roman"; r2.font.size = Pt(size)
    return p

def add_styled_table(doc, headers, rows, col_widths_mm, font_size=10.5, center_cols=()):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    hdr = tbl.rows[0]; set_row_header(hdr); set_row_cant_split(hdr)
    for i, h in enumerate(headers):
        c = hdr.cells[i]; c.width = Mm(col_widths_mm[i]); c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(c, "D9E1F2"); set_cell_margins(c)
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)
        r = p.add_run(h); r.font.name = "Times New Roman"; r.font.size = Pt(font_size); r.bold = True
    for ri, rdata in enumerate(rows, 1):
        row = tbl.rows[ri]; set_row_cant_split(row)
        for ci, val in enumerate(rdata):
            c = row.cells[ci]; c.width = Mm(col_widths_mm[ci]); c.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_margins(c)
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2); p.paragraph_format.line_spacing = 1.1
            r = p.add_run(val); r.font.name = "Times New Roman"; r.font.size = Pt(font_size)
    return tbl

LOI_MT = [
    (
        "MA_ TRẬN_ CKI_TOÁN_ 6_2026_2027.docx",
        "Bảng 2 (R7) so với Bảng 3 (R21) — Bài 2.d",
        "Ma trận đặt Bài 2.d ở Chủ đề 2 (Số nguyên, cột TH), nhưng Bản đặc tả đặt TL2d vào Chủ đề 3 (Các hình phẳng trong thực tiễn).",
        "LỆCH CHỦ ĐỀ BÀI 2.d giữa Khung Ma trận và Bản đặc tả.",
        "Chuyển TL2d về đúng Chủ đề 2 (Số nguyên, cột TH) trong Bản đặc tả (hoặc thống nhất lại cả 2 bảng)."
    ),
    (
        "MA_ TRẬN_ CKI_TOÁN_ 6_2026_2027.docx",
        "Bảng 2 (R11) so với Bảng 3 (R21, R23, R26) — Bài 2.c và Bài 3a, 3b",
        "Ma trận đặt Bài 2.c (0,5đ) ở CĐ 4 (Tính đối xứng, cột NB) và chỉ có Bài 3 (1,0đ) ở CĐ 1. Bản đặc tả không có TL2c, lại phát sinh TL3b ở CĐ 3 (R21) và ghi lặp TL3a ở cả R23 lẫn R26 (cột TH).",
        "LỆCH MÃ BÀI VÀ MỨC ĐỘ NGHIÊM TRỌNG giữa Ma trận và Bản đặc tả (cột NB mất Bài 2.c, cột TH dư 3 mã bài).",
        "Đồng bộ 1-1 mã bài và cột mức độ giữa Bảng Ma trận và Bản đặc tả (đặt TL2c về cột NB ở CĐ 4, xóa TL3a/TL3b thừa)."
    ),
    (
        "MA_ TRẬN_ CKI_TOÁN_ 6_2026_2027.docx",
        "Đầu mục, Bảng 3 (R11, R14, R24, R25) và Bảng 4",
        "Thiếu tiêu đề “I. MỤC TIÊU” trước “1. Kiến thức:”; R11 dư chữ “x” (“...các số nguyên.x”); thừa 3 dòng trống (R14, R24, R25); ô Tổ trưởng bỏ trống tên.",
        "Lỗi thể thức, thừa ký tự/dòng trống.",
        "Bổ sung “I. MỤC TIÊU”, xóa chữ “x” ở R11, xóa 3 dòng trống và điền tên Tổ trưởng chuyên môn."
    )
]

LOI_DC = [
    (
        "ĐỀ_CƯƠNG_CKI_TOÁN_6_ 2026-2027.doc",
        "Trang 2 — Phần II.A (Số học), Bài 11",
        "“Nhiệt độ đầu tuần tại một trạm nghiên cứu ở Nam Cực là -25°C. Sau 7 ngày nhiệt độ tại đây là -29°C. Hỏi trung bình mỗi ngày nhiệt độ thay đổi bao nhiêu độ C?”",
        "LỖI KHOA HỌC / VƯỢT PHẠM VI HKI: (-29 - (-25)) : 7 = -4/7 (°C) — KHÔNG CHIA HẾT trong tập hợp số nguyên (Phân số học ở Chương VI – HKII theo Phụ lục III).",
        "Đổi số liệu “-29°C” thành “-39°C” (hoặc “-18°C”) để phép chia hết ra số nguyên (-2°C hoặc +1°C)."
    ),
    (
        "ĐỀ_CƯƠNG_CKI_TOÁN_6_ 2026-2027.doc",
        "Trang 5 — Đề số 2, Câu 12 (Trắc nghiệm)",
        "“A. -6°C.   B. 2°C .   C. 2°C.   D. 6°C.”",
        "TRÙNG PHƯƠNG ÁN NHIỄU: phương án B và phương án C giống hệt nhau (đều là 2°C).",
        "Sửa phương án B (hoặc C) thành “-2°C.”."
    ),
    (
        "ĐỀ_CƯƠNG_CKI_TOÁN_6_ 2026-2027.doc",
        "Trang 4 — Đề số 2, Câu 3 (Trắc nghiệm)",
        "Đề: “Trong các số sau: 218; 532; 614; 921. Số chia hết cho 3 là:” — Phương án C ghi “C. 514”.",
        "Lệch số liệu giữa đề bài (614) và phương án C (514).",
        "Sửa phương án C thành “C. 614” cho khớp đề bài."
    ),
    (
        "ĐỀ_CƯƠNG_CKI_TOÁN_6_ 2026-2027.doc",
        "Trang 3–4 (Đề số 1, Bài 1a và Bài 4) & Trang 6",
        "Bài 1a viết “A = {x ∈ N / 5 ≤ x < 12}” (chữ N thường và dấu /); Bài 4 thiếu khoảng trắng “ngăn.Tính số sách”; cuối Đề cương thiếu khung ký duyệt.",
        "Ký hiệu tập hợp chưa chuẩn GDPT 2018 và lỗi trình bày nhỏ.",
        "Sửa thành “{x ∈ ℕ | 5 ≤ x < 12}”, thêm khoảng trắng “ngăn. Tính số sách”, bổ sung khung chữ ký."
    )
]

# ---- 1. PHIẾU NHẬN XÉT ----
p_docx = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_Toan_6_HKI.docx")
p_md = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_Toan_6_HKI.md")

doc = Document()
for s in doc.sections:
    s.page_width = Mm(210); s.page_height = Mm(297)
    s.top_margin = Mm(20); s.bottom_margin = Mm(20); s.left_margin = Mm(25); s.right_margin = Mm(15)

add_p(doc, "TRƯỜNG THCS TRẦN PHÚ — TỔ TOÁN – TIN", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(doc, "PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2)
add_p(doc, "Môn: Toán 6 — Kiểm tra cuối Học kì I, Năm học 2026–2027", italic=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

add_p(doc, "A. BỐI CẢNH HỒ SƠ THẨM ĐỊNH", bold=True, size=13, space_before=4, space_after=3)
add_labeled_p(doc, "1. Môn học & Khối lớp: ", "Toán 6 (Giáo viên biên soạn theo hồ sơ: Nguyễn Thị Thảo).")
add_labeled_p(doc, "2. Kỳ kiểm tra & Thời lượng: ", "Kiểm tra đánh giá cuối Học kì I, năm học 2026–2027; thời lượng 90 phút; thang điểm 10,0.")
add_labeled_p(doc, "3. Hình thức kiểm tra: ", "Trắc nghiệm (3,0 điểm — 12 câu) kết hợp Tự luận (7,0 điểm — 5 bài / 12 ý).")
add_labeled_p(doc, "4. Hồ sơ đã đọc & render trực quan: ", "MA_ TRẬN_ CKI_TOÁN_ 6_2026_2027.docx (9 trang); ĐỀ_CƯƠNG_CKI_TOÁN_6_ 2026-2027.doc (6 trang); đối chiếu với Phu-luc-3-Toan 6.docx.")

add_p(doc, "B. CHỨC NĂNG 1 — THẨM ĐỊNH MA TRẬN & BẢN ĐẶC TẢ", bold=True, size=13, space_before=6, space_after=3, color=(0, 51, 128))
add_labeled_p(doc, "• Kiểm chứng số học Khung Ma trận (Bảng 2): ", "Hàng ngang: Số tự nhiên (2,75đ = 27,5%) + Số nguyên (4,25đ = 42,5%) + Hình học trực quan (2,0đ = 20%) + Tính đối xứng (1,0đ = 10%) = 10,0 điểm (100%). Hàng dọc: NB = 10 TN (2,5đ) + 3 TL (1,5đ) = 4,0đ (40%); TH = 2 TN (0,5đ) + 4 TL (2,5đ) = 3,0đ (30%); VD = 4 TL (2,0đ = 20%); VDC = 1 TL (1,0đ = 10%). Tổng 24 câu/ý = 10,0 điểm. Phạm vi bao phủ đủ 5 chương HKI theo Phụ lục III.", size=12)
add_p(doc, "Lỗi xác định được (bắt buộc chỉnh sửa):", bold=True, size=12, space_before=3, space_after=3)
add_styled_table(doc, ["Tên tệp", "Câu / Mục", "Nội dung gốc", "Kết quả kiểm tra", "Đề nghị xử lý"], LOI_MT, [30, 26, 38, 39, 37], font_size=10.5)

add_p(doc, "C. CHỨC NĂNG 2 — THẨM ĐỊNH ĐỀ CƯƠNG ÔN TẬP", bold=True, size=13, space_before=8, space_after=3, color=(0, 51, 128))
add_p(doc, "1. Những điểm đạt: Phạm vi 14 bài tập ôn luyện và 2 Đề tham khảo bám sát đủ 5 chương HKI; tất cả các bài ƯCLN/BCNN (Bài 6: 240; Bài 7: 16; Bài 8: 8; Đề 1 Bài 4: 540; Đề 2 Bài 5a: 9), phép tính số nguyên (Bài 4, 5) và Hình học (Bài 12–14, Đề 2 Bài 6: hình thoi cạnh 25 m, diện tích 600 m²) đều có số liệu chuẩn, nghiệm nguyên đẹp.", size=12, space_after=3)
add_p(doc, "2. Lỗi xác định được (bắt buộc chỉnh sửa):", bold=True, size=12, space_before=2, space_after=3)
add_styled_table(doc, ["Tên tệp", "Câu / Mục", "Nội dung gốc", "Kết quả kiểm tra", "Đề nghị xử lý"], LOI_DC, [30, 26, 38, 39, 37], font_size=10.5)

add_p(doc, "3. Điểm cần xác minh & Gợi ý: Phần I Trắc nghiệm đưa trên OLM nên chưa kiểm tra ngân hàng OLM; Bài 13 trang 2 và Đề 1 Bài 6b dùng số thập phân 0,25 m² / 0,5 m (học sinh đã học ở Tiểu học, nhưng nếu đổi đơn vị sang cm/dm sẽ thuần số tự nhiên hơn).", size=12, space_before=4, space_after=4)
add_p(doc, "D. KẾT LUẬN: Ma trận & Bản đặc tả: CẦN CHỈNH SỬA | Đề cương ôn tập: CẦN CHỈNH SỬA (khắc phục lỗi chia không hết ở Bài 11, trùng phương án Đề 2 Câu 12, lệch số liệu Đề 2 Câu 3).", bold=True, size=12.5, space_before=4)
doc.save(p_docx)

# ---- 2. BIÊN BẢN THẨM ĐỊNH HÀNH CHÍNH (NĐ 30) ----
bb_docx = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_Toan_6_HKI.docx")
bb_md = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_Toan_6_HKI.md")

bb = Document()
for s in bb.sections:
    s.page_width = Mm(210); s.page_height = Mm(297)
    s.top_margin = Mm(20); s.bottom_margin = Mm(20); s.left_margin = Mm(30); s.right_margin = Mm(15)

htbl = bb.add_table(rows=1, cols=2); htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
remove_table_borders(htbl); set_row_cant_split(htbl.rows[0])
cL = htbl.rows[0].cells[0]; cL.width = Mm(68); set_cell_margins(cL, 0, 0, 0, 0)
p = cL.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(1)
r = p.add_run("TRƯỜNG THCS TRẦN PHÚ"); r.font.name = "Times New Roman"; r.font.size = Pt(12)
p = cL.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2)
r = p.add_run("TỔ TOÁN – TIN"); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
p = cL.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
r = p.add_run("──────────"); r.font.name = "Times New Roman"; r.font.size = Pt(10)

cR = htbl.rows[0].cells[1]; cR.width = Mm(97); set_cell_margins(cR, 0, 0, 0, 0)
p = cR.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(1)
r = p.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM"); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
p = cR.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(2)
r = p.add_run("Độc lập – Tự do – Hạnh phúc"); r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True
p = cR.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
r = p.add_run("────────────────────"); r.font.name = "Times New Roman"; r.font.size = Pt(10)

add_p(bb, "Xuân Đông, ngày 08 tháng 12 năm 2026", italic=True, size=13, align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=6, space_after=8)
add_p(bb, "BIÊN BẢN", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=2)
add_p(bb, "Thẩm định ma trận, bản đặc tả và đề cương ôn tập cuối học kì I môn Toán 6", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(bb, "Năm học 2026–2027", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

add_p(bb, "I. THÔNG TIN THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=4, space_after=4)
add_labeled_p(bb, "Đơn vị thẩm định: ", "Tổ Toán – Tin, Trường THCS Trần Phú.", first_indent=12.7)
add_labeled_p(bb, "Người chủ trì: ", "Thầy Hoàng Tấn Thiên, Tổ trưởng chuyên môn.", first_indent=12.7)
add_labeled_p(bb, "Giáo viên biên soạn: ", "Cô Nguyễn Thị Thảo.", first_indent=12.7)
add_labeled_p(bb, "Hồ sơ thẩm định (bản nộp trước khi chỉnh sửa): ", "Ma trận và Bản đặc tả (MA_ TRẬN_ CKI_TOÁN_ 6_2026_2027.docx), Đề cương ôn tập cuối học kì I (ĐỀ_CƯƠNG_CKI_TOÁN_6_ 2026-2027.doc), đối chiếu với Phụ lục III môn Toán 6 năm học 2026–2027.", first_indent=12.7)
add_labeled_p(bb, "Hình thức kiểm tra theo ma trận: ", "Trắc nghiệm (3,0 điểm — 12 câu) kết hợp Tự luận (7,0 điểm — 5 bài / 12 ý); thời gian 90 phút; thang điểm 10.", first_indent=12.7)

add_p(bb, "II. KẾT QUẢ THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(bb, "1. Ma trận và cơ cấu điểm", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4, first_indent=12.7)
add_p(bb, "Phạm vi bao phủ đầy đủ 5 chương học kì I khớp Phụ lục III. Tổng điểm Khung Ma trận đúng 10,0 điểm (Số học 7,0đ; Hình học 3,0đ):", size=13, space_after=4, first_indent=12.7)
add_styled_table(bb, ["Mức độ nhận thức", "Trắc nghiệm", "Tự luận", "Tổng điểm / Tỉ lệ"], [
    ("Nhận biết", "2,5 (10 câu)", "1,5 (3 ý)", "4,0 điểm (40%)"),
    ("Thông hiểu", "0,5 (2 câu)", "2,5 (4 ý)", "3,0 điểm (30%)"),
    ("Vận dụng", "0", "2,0 (4 ý)", "2,0 điểm (20%)"),
    ("Vận dụng cao", "0", "1,0 (1 bài)", "1,0 điểm (10%)"),
    ("Tổng cộng", "3,0 (30%)", "7,0 (70%)", "10,0 điểm (100%)")
], [48, 36, 36, 45], font_size=12, center_cols=(1, 2, 3))

add_p(bb, "2. Nội dung cần chỉnh sửa (tại hồ sơ nộp ban đầu)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=3, first_indent=12.7)
add_p(bb, "a) Ma trận và Bản đặc tả (MA_ TRẬN_ CKI_TOÁN_ 6_2026_2027.docx)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2, first_indent=12.7)
for line in [
    "- Lệch đối soát mã bài giữa Ma trận và Bản đặc tả: Ma trận đặt Bài 2.d ở Chủ đề 2 (Số nguyên, TH) và Bài 2.c ở Chủ đề 4 (Tính đối xứng, NB); nhưng Bản đặc tả lại đặt TL2d vào Chủ đề 3 (Các hình phẳng), thiếu hoàn toàn TL2c, đồng thời phát sinh TL3b ở Chủ đề 3 (R21) và lặp TL3a ở cả R23 lẫn R26 (cột TH).",
    "- Thể thức và chính tả: Thiếu tiêu đề “I. MỤC TIÊU” trước “1. Kiến thức:”; R11 dư chữ “x” (“...các số nguyên.x”); thừa 3 dòng trống (R14, R24, R25); ô Tổ trưởng chuyên môn bỏ trống tên."
]:
    add_p(bb, line, size=13, space_after=3, first_indent=12.7)

add_p(bb, "b) Đề cương ôn tập (ĐỀ_CƯƠNG_CKI_TOÁN_6_ 2026-2027.doc)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=2, first_indent=12.7)
for line in [
    "- Phần II.A (Số học), Bài 11 (trang 2): Nhiệt độ thay đổi từ -25°C xuống -29°C trong 7 ngày cho kết quả trung bình (-29 - (-25)) : 7 = -4/7 (°C) — không chia hết trong tập hợp số nguyên (vượt phạm vi học kì I vì Phân số học ở học kì II). Đề nghị đổi “-29°C” thành “-39°C” (ra -2°C).",
    "- Đề số 2, Câu 12 (trang 5): Phương án B (“2°C .”) và phương án C (“2°C.”) bị trùng nhau. Đề nghị sửa 1 phương án thành “-2°C.”.",
    "- Đề số 2, Câu 3 (trang 4): Đề bài ghi số “614” nhưng phương án C ghi “514”. Đề nghị sửa thành “614”.",
    "- Thể thức: Đề số 1 Bài 1a chuẩn hóa ký hiệu “{x ∈ ℕ | 5 ≤ x < 12}”; thêm khoảng trắng “ngăn. Tính số sách” (Đề 1 Bài 4); bổ sung khung chữ ký ở cuối đề cương."
]:
    add_p(bb, line, size=13, space_after=3, first_indent=12.7)

add_p(bb, "III. KẾT LUẬN VÀ KIẾN NGHỊ", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(bb, "1. Kết luận thẩm định: Hồ sơ Ma trận – Bản đặc tả và Đề cương ôn tập cuối học kì I môn Toán 6 xếp mức CẦN CHỈNH SỬA các nội dung nêu tại mục II.2 trước khi phát cho học sinh và biên soạn đề kiểm tra chính thức.", size=13, space_after=3, first_indent=12.7)
add_p(bb, "2. Kiến nghị: Giáo viên biên soạn (cô Nguyễn Thị Thảo) thực hiện chỉnh sửa; Tổ trưởng chuyên môn kiểm tra lại bản hoàn chỉnh trước khi trình Ban Giám hiệu phê duyệt.", size=13, space_after=10, first_indent=12.7)

stbl = bb.add_table(rows=2, cols=3); stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
remove_table_borders(stbl); set_row_cant_split(stbl.rows[0]); set_row_cant_split(stbl.rows[1])
for i, (h, n) in enumerate([("GIÁO VIÊN BIÊN SOẠN", "Nguyễn Thị Thảo"), ("TỔ TRƯỞNG\nCHUYÊN MÔN", "Hoàng Tấn Thiên"), ("BAN GIÁM HIỆU DUYỆT", "")]):
    c0 = stbl.rows[0].cells[i]; c0.width = Mm(55); set_cell_margins(c0, 40, 40, 20, 20)
    p = c0.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(42)
    r = p.add_run(h); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
    c1 = stbl.rows[1].cells[i]; c1.width = Mm(55); set_cell_margins(c1, 20, 20, 20, 20)
    p = c1.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(n); r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True

bb.save(bb_docx)

with open(p_md, "w", encoding="utf-8") as f:
    f.write("# PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG — TOÁN 6 (CUỐI HKI 2026–2027)\n\n")
    f.write("## Ma trận & Bản đặc tả (CẦN CHỈNH SỬA)\n| Tên tệp | Câu/Mục | Nội dung gốc | Kết quả kiểm tra | Đề nghị xử lý |\n|---|---|---|---|---|\n")
    for r in LOI_MT: f.write("| " + " | ".join(r) + " |\n")
    f.write("\n## Đề cương ôn tập (CẦN CHỈNH SỬA)\n| Tên tệp | Câu/Mục | Nội dung gốc | Kết quả kiểm tra | Đề nghị xử lý |\n|---|---|---|---|---|\n")
    for r in LOI_DC: f.write("| " + " | ".join(r) + " |\n")

with open(bb_md, "w", encoding="utf-8") as f:
    f.write("# BIÊN BẢN THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP CUỐI HỌC KÌ I MÔN TOÁN 6\n")
    f.write("*Trường THCS Trần Phú — Tổ Toán – Tin | Xuân Đông, ngày 08/12/2026 | GV biên soạn: Nguyễn Thị Thảo*\n\n")
    f.write("- **Kết luận:** **CẦN CHỈNH SỬA** (lệch mã bài TL2d, TL2c, TL3a/3b giữa Ma trận và Đặc tả; Bài 11 chia không hết ra phân số -4/7 vượt phạm vi HKI; trùng phương án B/C ở Đề 2 Câu 12; lệch số 614/514 ở Đề 2 Câu 3).\n")

print("SAVED:", p_docx)
print("SAVED:", bb_docx)
