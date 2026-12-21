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
        "ma tran bang dac ta toan 9.docx",
        "Bảng 3 (Bản đặc tả), dòng R14 (Chủ đề 4 — Bài 5a)",
        "Chủ đề 4 ghi “Hệ thức lượng trong tam giác vuông”, nhưng ô Mức độ đánh giá cho Bài 5a lại ghi: “Tính được độ dài cung tròn, diện tích hình quạt tròn, diện tích hình vành khuyên... gắn với đường tròn.”",
        "LỆCH CHỦ ĐỀ KIẾN THỨC: YCCĐ của Chương V (Đường tròn) bị đặt nhầm vào dòng Chương IV (Hệ thức lượng trong tam giác vuông).",
        "Chuyển Bài 5a (cùng 0,5đ) sang Chủ đề 5 (Đường tròn) ở cả Ma trận và Đặc tả, hoặc thay YCCĐ Bài 5a về đúng Hệ thức lượng trong tam giác vuông."
    ),
    (
        "ma tran bang dac ta toan 9.docx",
        "Đánh số mục lớn (Mục I, II, III)",
        "Mục tiêu đánh số “I. MỤC TIÊU”, tiếp theo lặp lại “I. MA TRẬN ĐỀ KIỂM TRA CUỐI HỌC KÌ I”, sau đó nhảy sang “III. BẢN ĐẶC TẢ...”.",
        "Lặp số La Mã “I.” hai lần, thiếu mục “II.”.",
        "Sửa “I. MA TRẬN...” thành “II. MA TRẬN ĐỀ KIỂM TRA CUỐI HỌC KÌ I”."
    )
]

LOI_DC = [
    (
        "DE CUONG TOAN 9 HKI.docx",
        "Trang 4 — Đề minh họa 1, Câu 2 (Trắc nghiệm)",
        "“Cặp số (1; -2) là nghiệm của hệ phương trình nào sau đây?” — A: {x+y=-1; 2x-y=4}; B: {3x+y=1; x-2y=5}; C: {2x+y=0; x+3y=-5}; D: {x-y=-1; 3x+2y=-1}.",
        "LỖI KHOA HỌC NGHIÊM TRỌNG — CÓ 3 ĐÁP ÁN ĐÚNG: Thay (1; -2) vào cả 3 phương án A, B và C đều thỏa mãn đúng cả hai phương trình.",
        "Chỉnh lại hệ số vế phải của 2 trong 3 phương án A, B, C để câu hỏi có duy nhất 1 đáp án đúng."
    ),
    (
        "DE CUONG TOAN 9 HKI.docx",
        "Trang 5 — Đề minh họa 2, Câu 2 (Trắc nghiệm)",
        "“Cặp số (3; -1) là nghiệm của hệ phương trình nào?” — A: {x+y=2; 2x+y=5}; B: {x-2y=5; 3x+2y=7}.",
        "LỖI KHOA HỌC NGHIÊM TRỌNG — CÓ 2 ĐÁP ÁN ĐÚNG: Thay (3; -1) vào cả hai phương án A và B đều thỏa mãn đúng cả hai phương trình.",
        "Chỉnh lại hệ số của phương án B (hoặc A) để câu hỏi có duy nhất 1 đáp án đúng."
    ),
    (
        "DE CUONG TOAN 9 HKI.docx",
        "Trang 1 — Phần II.A (Đại số), Bài 4c",
        "“c) 2/(x+1) + 1/(x-2) = (3x+1)/(x-2)”",
        "VƯỢT PHẠM VI HKI & VÔ NGHIỆM: Quy đồng đưa về phương trình bậc hai 3x² + x + 4 = 0 (Δ = -47 < 0). Phương trình bậc hai học ở Chương VI (HKII), không nằm trong phạm vi HKI.",
        "Sửa mẫu vế phải thành (x+1)(x-2) để quy về phương trình bậc nhất (2(x-2) + (x+1) = 3x+1 → sửa hệ số vế phải thành 2x+1 để có nghiệm đẹp x = 4)."
    ),
    (
        "DE CUONG TOAN 9 HKI.docx",
        "Trang 4 — Đề minh họa 1, Bài 3 (Tự luận)",
        "“Kẻ hai tiếp tuyến AB, ACcủa đường tròn”",
        "Lỗi dính chữ thiếu khoảng trắng giữa “AC” và “của”.",
        "Tách thành “AB, AC của đường tròn”."
    )
]

# ---- 1. PHIẾU NHẬN XÉT ----
p_docx = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_Toan_9_HKI.docx")
p_md = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_Toan_9_HKI.md")

doc = Document()
for s in doc.sections:
    s.page_width = Mm(210); s.page_height = Mm(297)
    s.top_margin = Mm(20); s.bottom_margin = Mm(20); s.left_margin = Mm(25); s.right_margin = Mm(15)

add_p(doc, "TRƯỜNG THCS TRẦN PHÚ — TỔ TOÁN – TIN", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(doc, "PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2)
add_p(doc, "Môn: Toán 9 — Kiểm tra cuối Học kì I, Năm học 2026–2027", italic=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

add_p(doc, "A. BỐI CẢNH HỒ SƠ THẨM ĐỊNH", bold=True, size=13, space_before=4, space_after=3)
add_labeled_p(doc, "1. Môn học & Khối lớp: ", "Toán 9 (GV ra ma trận: Trần Sáng; GV ra đề cương: Hồ Đăng Danh, Trần Sáng).")
add_labeled_p(doc, "2. Kỳ kiểm tra & Thời lượng: ", "Kiểm tra đánh giá cuối Học kì I, năm học 2026–2027; thời lượng 90 phút; thang điểm 10,0.")
add_labeled_p(doc, "3. Hình thức kiểm tra: ", "Trắc nghiệm (3,0 điểm — 12 câu) kết hợp Tự luận (7,0 điểm — 5 bài / 13 ý).")
add_labeled_p(doc, "4. Hồ sơ đã đọc & render trực quan: ", "ma tran bang dac ta toan 9.docx (6 trang, 6 Word Equation); DE CUONG TOAN 9 HKI.docx (6 trang, 500 Word Equation OMML chuẩn, 0 MathType OLE, 9 hình vẽ sắc nét); đối chiếu với Phu-luc-3-Toan 9.docx.")

add_p(doc, "B. CHỨC NĂNG 1 — THẨM ĐỊNH MA TRẬN & BẢN ĐẶC TẢ", bold=True, size=13, space_before=6, space_after=3, color=(0, 51, 128))
add_labeled_p(doc, "• Kiểm chứng số học (Bảng 2): ", "Hàng ngang: 0,75 + 2,0 + 1,0 + 2,25 + 1,5 + 2,25 + 0,25 = 10,0 điểm (100%). Hàng dọc: NB = 12 TN (3,0đ) + 2 TL (1,0đ) = 4,0đ (40%); TH = 5 TL (3,0đ = 30%); VD = 4 TL (2,0đ = 20%); VDC = 2 TL (1,0đ = 10%). Tổng 25 câu/ý = 10,0 điểm. Khớp 1-1 số câu và mã bài giữa Ma trận và Bản đặc tả; bao phủ đủ 5 chương HKI theo Phụ lục III.", size=12)
add_p(doc, "Lỗi xác định được (bắt buộc chỉnh sửa):", bold=True, size=12, space_before=3, space_after=3)
add_styled_table(doc, ["Tên tệp", "Câu / Mục", "Nội dung gốc", "Kết quả kiểm tra", "Đề nghị xử lý"], LOI_MT, [30, 26, 38, 39, 37], font_size=10.5)

add_p(doc, "C. CHỨC NĂNG 2 — THẨM ĐỊNH ĐỀ CƯƠNG ÔN TẬP", bold=True, size=13, space_before=8, space_after=3, color=(0, 51, 128))
add_p(doc, "1. Những điểm đạt: Trình bày đẹp, 100% công thức dùng Word Equation (OMML) rõ nét, hình vẽ thực tế vector sắc nét; toàn bộ Bài 1–3, Bài 4 (trừ 4c), 10 bài toán thực tế Bài 5a–j, Bài 1–14 Hình học và các câu còn lại của Đề 1–2 giải ra nghiệm đẹp, chính xác.", size=12, space_after=3)
add_p(doc, "2. Lỗi xác định được (bắt buộc chỉnh sửa):", bold=True, size=12, space_before=2, space_after=3)
add_styled_table(doc, ["Tên tệp", "Câu / Mục", "Nội dung gốc", "Kết quả kiểm tra", "Đề nghị xử lý"], LOI_DC, [30, 26, 38, 39, 37], font_size=10.5)

add_p(doc, "3. Điểm cần xác minh & Gợi ý (không bắt buộc):", bold=True, size=12, space_before=4, space_after=2)
for g in [
    "Đề minh họa 2, Tự luận Bài 2a (trang 6): giải ra chiều dài = 17 m và chiều rộng = 17 m (hình vuông — trường hợp đặc biệt của hình chữ nhật); gợi ý chỉnh nhẹ số liệu để chiều dài > chiều rộng, tránh học sinh phân vân.",
    "Hình học Bài 15 (trang 3): dùng cụm từ “ΔABC nhọn nội tiếp đường tròn (O; R)” (khái niệm đường tròn ngoại tiếp/nội tiếp nằm ở Chương IX HKII theo Phụ lục III); dù ý c vẫn chứng minh được bằng tính chất trung tuyến trong tam giác vuông, gợi ý diễn đạt lại là “Cho đường tròn (O; R) và ΔABC nhọn có ba đỉnh nằm trên (O)”.",
    "Phần I Trắc nghiệm đưa trên OLM nên chưa kiểm tra ngân hàng OLM; tên giáo viên ở khung ký Ma trận chỉ ghi 1 người (Trần Sáng) trong khi Đề cương ghi 2 người (Hồ Đăng Danh, Trần Sáng)."
]:
    add_p(doc, f"- {g}", size=12, space_after=2)

add_p(doc, "D. KẾT LUẬN: Ma trận & Bản đặc tả: CẦN CHỈNH SỬA | Đề cương ôn tập: CẦN CHỈNH SỬA (khắc phục 2 câu trắc nghiệm có nhiều đáp án đúng ở Đề 1 Câu 2 & Đề 2 Câu 2, và phương trình bậc hai Bài 4c).", bold=True, size=12.5, space_before=4)
doc.save(p_docx)

# ---- 2. BIÊN BẢN THẨM ĐỊNH HÀNH CHÍNH (NĐ 30) ----
bb_docx = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_Toan_9_HKI.docx")
bb_md = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_Toan_9_HKI.md")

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
add_p(bb, "Thẩm định ma trận, bản đặc tả và đề cương ôn tập cuối học kì I môn Toán 9", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(bb, "Năm học 2026–2027", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

add_p(bb, "I. THÔNG TIN THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=4, space_after=4)
add_labeled_p(bb, "Đơn vị thẩm định: ", "Tổ Toán – Tin, Trường THCS Trần Phú.", first_indent=12.7)
add_labeled_p(bb, "Người chủ trì: ", "Thầy Hoàng Tấn Thiên, Tổ trưởng chuyên môn.", first_indent=12.7)
add_labeled_p(bb, "Giáo viên biên soạn: ", "Thầy Hồ Đăng Danh và thầy Trần Sáng.", first_indent=12.7)
add_labeled_p(bb, "Hồ sơ thẩm định (bản nộp trước khi chỉnh sửa): ", "Ma trận và Bản đặc tả (ma tran bang dac ta toan 9.docx), Đề cương ôn tập cuối học kì I (DE CUONG TOAN 9 HKI.docx), đối chiếu với Phụ lục III môn Toán 9 năm học 2026–2027.", first_indent=12.7)
add_labeled_p(bb, "Hình thức kiểm tra theo ma trận: ", "Trắc nghiệm (3,0 điểm — 12 câu) kết hợp Tự luận (7,0 điểm — 5 bài / 13 ý); thời gian 90 phút; thang điểm 10.", first_indent=12.7)

add_p(bb, "II. KẾT QUẢ THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(bb, "1. Ma trận và cơ cấu điểm", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4, first_indent=12.7)
add_p(bb, "Phạm vi bao phủ đầy đủ 5 chương học kì I khớp Phụ lục III. Tổng điểm Khung Ma trận đúng 10,0 điểm (Đại số 6,0đ; Hình học 4,0đ), khớp 1-1 mã câu hỏi với Bản đặc tả:", size=13, space_after=4, first_indent=12.7)
add_styled_table(bb, ["Mức độ nhận thức", "Trắc nghiệm", "Tự luận", "Tổng điểm / Tỉ lệ"], [
    ("Nhận biết", "3,0 (12 câu)", "1,0 (2 ý)", "4,0 điểm (40%)"),
    ("Thông hiểu", "0", "3,0 (5 ý)", "3,0 điểm (30%)"),
    ("Vận dụng", "0", "2,0 (4 ý)", "2,0 điểm (20%)"),
    ("Vận dụng cao", "0", "1,0 (2 ý)", "1,0 điểm (10%)"),
    ("Tổng cộng", "3,0 (30%)", "7,0 (70%)", "10,0 điểm (100%)")
], [48, 36, 36, 45], font_size=12, center_cols=(1, 2, 3))

add_p(bb, "2. Nội dung cần chỉnh sửa (tại hồ sơ nộp ban đầu)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=3, first_indent=12.7)
add_p(bb, "a) Ma trận và Bản đặc tả (ma tran bang dac ta toan 9.docx)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2, first_indent=12.7)
for line in [
    "- Lệch chủ đề kiến thức của Bài 5a (Bảng 3, dòng R14): Bài 5a được xếp ở Chủ đề 4 (Hệ thức lượng trong tam giác vuông) nhưng ô Mức độ đánh giá lại ghi YCCĐ của Chủ đề 5 (Đường tròn: độ dài cung tròn, diện tích hình quạt tròn, hình vành khuyên). Đề nghị chuyển Bài 5a sang Chủ đề 5 hoặc chỉnh YCCĐ về đúng Chủ đề 4.",
    "- Đánh số mục lớn bị lặp “I.” hai lần (I. MỤC TIÊU → I. MA TRẬN... → III. BẢN ĐẶC TẢ...). Đề nghị sửa thành “II. MA TRẬN ĐỀ KIỂM TRA CUỐI HỌC KÌ I”."
]:
    add_p(bb, line, size=13, space_after=3, first_indent=12.7)

add_p(bb, "b) Đề cương ôn tập (DE CUONG TOAN 9 HKI.docx)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=2, first_indent=12.7)
for line in [
    "- Đề minh họa 1, Câu 2 (trang 4): Cả 3 phương án A, B và C đều có nghiệm (1; -2) — câu hỏi trắc nghiệm 1 lựa chọn có 3 đáp án đúng. Đề nghị chỉnh lại 2 phương án để có duy nhất 1 đáp án đúng.",
    "- Đề minh họa 2, Câu 2 (trang 5): Cả 2 phương án A và B đều có nghiệm (3; -1) — câu hỏi trắc nghiệm có 2 đáp án đúng. Đề nghị chỉnh lại để có duy nhất 1 đáp án đúng.",
    "- Phần II.A (Đại số), Bài 4c (trang 1): Phương trình 2/(x+1) + 1/(x-2) = (3x+1)/(x-2) quy đồng đưa về phương trình bậc hai 3x² + x + 4 = 0 (vô nghiệm, vượt phạm vi học kì I vì phương trình bậc hai học ở học kì II). Đề nghị sửa mẫu vế phải để quy về phương trình bậc nhất một ẩn.",
    "- Lỗi trình bày và gợi ý: Sửa dính chữ “ACcủa” ở Đề 1 Bài 3; cân nhắc chỉnh nhẹ số liệu Đề 2 Bài 2a (hiện giải ra chiều dài = chiều rộng = 17 m) và diễn đạt lại cụm “nội tiếp đường tròn” ở Hình học Bài 15."
]:
    add_p(bb, line, size=13, space_after=3, first_indent=12.7)

add_p(bb, "III. KẾT LUẬN VÀ KIẾN NGHỊ", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(bb, "1. Kết luận thẩm định: Hồ sơ Ma trận – Bản đặc tả và Đề cương ôn tập cuối học kì I môn Toán 9 xếp mức CẦN CHỈNH SỬA các lỗi khoa học và bố cục nêu tại mục II.2 trước khi phát cho học sinh và biên soạn đề kiểm tra chính thức.", size=13, space_after=3, first_indent=12.7)
add_p(bb, "2. Kiến nghị: Giáo viên biên soạn (thầy Hồ Đăng Danh và thầy Trần Sáng) chỉnh sửa các nội dung nêu trên; Tổ trưởng chuyên môn kiểm tra lại bản hoàn chỉnh trước khi trình Ban Giám hiệu phê duyệt.", size=13, space_after=10, first_indent=12.7)

stbl = bb.add_table(rows=2, cols=3); stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
remove_table_borders(stbl); set_row_cant_split(stbl.rows[0]); set_row_cant_split(stbl.rows[1])
for i, (h, n) in enumerate([("GIÁO VIÊN BIÊN SOẠN", "Hồ Đăng Danh\nTrần Sáng"), ("TỔ TRƯỞNG\nCHUYÊN MÔN", "Hoàng Tấn Thiên"), ("BAN GIÁM HIỆU DUYỆT", "")]):
    c0 = stbl.rows[0].cells[i]; c0.width = Mm(55); set_cell_margins(c0, 40, 40, 20, 20)
    p = c0.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(42)
    r = p.add_run(h); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
    c1 = stbl.rows[1].cells[i]; c1.width = Mm(55); set_cell_margins(c1, 20, 20, 20, 20)
    p = c1.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(n); r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True

bb.save(bb_docx)

with open(p_md, "w", encoding="utf-8") as f:
    f.write("# PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG — TOÁN 9 (CUỐI HKI 2026–2027)\n\n")
    f.write("## Ma trận & Bản đặc tả (CẦN CHỈNH SỬA)\n| Tên tệp | Câu/Mục | Nội dung gốc | Kết quả kiểm tra | Đề nghị xử lý |\n|---|---|---|---|---|\n")
    for r in LOI_MT: f.write("| " + " | ".join(r) + " |\n")
    f.write("\n## Đề cương ôn tập (CẦN CHỈNH SỬA)\n| Tên tệp | Câu/Mục | Nội dung gốc | Kết quả kiểm tra | Đề nghị xử lý |\n|---|---|---|---|---|\n")
    for r in LOI_DC: f.write("| " + " | ".join(r) + " |\n")

with open(bb_md, "w", encoding="utf-8") as f:
    f.write("# BIÊN BẢN THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP CUỐI HỌC KÌ I MÔN TOÁN 9\n")
    f.write("*Trường THCS Trần Phú — Tổ Toán – Tin | Xuân Đông, ngày 08/12/2026 | GV biên soạn: Hồ Đăng Danh, Trần Sáng*\n\n")
    f.write("- **Kết luận:** **CẦN CHỈNH SỬA** (lệch chủ đề Bài 5a trong Đặc tả, lặp mục I.; Đề 1 Câu 2 có 3 đáp án đúng A/B/C, Đề 2 Câu 2 có 2 đáp án đúng A/B, Bài 4c quy về bậc hai vô nghiệm vượt phạm vi HKI).\n")

print("SAVED:", p_docx)
print("SAVED:", bb_docx)
