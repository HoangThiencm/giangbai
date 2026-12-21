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
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.15
    if first_indent:
        pf.first_line_indent = Mm(first_indent)
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"; r.font.size = Pt(size); r.bold = bold; r.italic = italic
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
        "MA TRAN TOAN 7. CKI 26- 27.docx & MA TRẬN THI CUỐI KI.docx",
        "Bảng Đặc tả (Trang 4, CĐ 5) so với Khung Ma trận (CĐ 3)",
        "Ma trận đặt 1 (B5b) 0,5đ ở cột Vận dụng/VDC (Tổng TH = 3, VD = 5). Bảng Đặc tả lại đặt cả 1 (B5a) và 1 (B5b) vào cột Thông hiểu.",
        "Lệch mức độ nhận thức của Bài 5b giữa Ma trận và Bản đặc tả; tổng thực tế cột TH trong Đặc tả thành 4 câu, cột VD còn 4 câu (mâu thuẫn dòng Tổng 3 – 5).",
        "Chuyển 1 (B5b) sang cột Vận dụng trong Bảng Đặc tả để khớp 1-1 với Ma trận."
    ),
    (
        "MA TRAN TOAN 7. CKI 26- 27.docx",
        "Bảng Đặc tả (Trang 2–4), CĐ 2 (R4) và cột cuối cùng",
        "Ô Vận dụng CĐ 2 chỉ ghi “(B2)” (thiếu số 1); bảng có thêm 1 cột trống không có tiêu đề bên phải cột Vận dụng.",
        "Thiếu số lượng câu ở ô (B2) và lệch cấu trúc cột ở Bảng Đặc tả.",
        "Ghi đủ “1 (B2)” và bổ sung tiêu đề “Tổng” cho cột cuối (hoặc hợp nhất đúng mẫu)."
    ),
    (
        "MA TRẬN THI CUỐI KI.docx & MA TRAN TOAN 7. CKI 26- 27.docx",
        "Thứ tự chủ đề và chính tả",
        "Ma trận xếp thứ tự CĐ 3 (Tam giác) → CĐ 4 (Góc & ĐT song song) → CĐ 5 (Thống kê), ngược thứ tự Đặc tả (3. Thống kê → 4. Góc → 5. Tam giác). Lặp từ “bằng nhau bằng nhau”, “thẳng thẳng”; Mục I.1 viết “bẳng nhau”, “- nhận biết...”.",
        "Chưa đồng nhất thứ tự chủ đề giữa 2 tệp; lỗi lặp từ và chính tả.",
        "Thống nhất thứ tự 5 chủ đề giữa Ma trận và Đặc tả; sửa các lỗi lặp từ, chính tả; bổ sung tiêu đề & khung ký ở tệp Ma trận."
    )
]

LOI_DC = [
    (
        "ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI  2026-20267.doc",
        "Trang 5–6 — Phần III, Đề tham khảo 2 (Tổng điểm Tự luận)",
        "Ghi “I. TRẮC NGHIỆM (2,0 điểm)” và “II. TỰ LUẬN (8,0 điểm)”, nhưng cộng điểm các bài Tự luận: Bài 1 (2,0đ) + Bài 2 (1,5đ) + Bài 3 (1,0đ) + Bài 4 (3,0đ) = 7,5 điểm.",
        "SAI TỔNG ĐIỂM: tổng toàn đề chỉ bằng 9,5 điểm (thiếu 0,5 điểm); đồng thời lệch cơ cấu 3,0đ TN – 7,0đ TL của Ma trận.",
        "Điều chỉnh thang điểm Đề 2 đủ 10,0 điểm (hoặc đồng bộ đúng cơ cấu 3,0đ TN – 7,0đ TL theo Ma trận)."
    ),
    (
        "ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI  2026-20267.doc",
        "Trang 3 — Phần II.B (Hình học), Bài 5",
        "“Cho ΔOAB cân tại O. Tia phân giác OD của OAB cắt AB ở D.”",
        "SAI TÊN GÓC: tia phân giác xuất phát từ đỉnh O cắt AB tại D phải là tia phân giác của góc AOB (không phải góc OAB).",
        "Sửa thành “Tia phân giác OD của góc AOB cắt AB ở D.”"
    ),
    (
        "ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI  2026-20267.doc",
        "Trang 2 — Phần II.A (Đại số), Bài 7",
        "Tách 2 câu hỏi thành 4 mục a, b, c, d (“a. ... Tỉ lệ % của / b. mỗi đối tượng... / c. ... Tính số học sinh / d. xếp loại học lực Tốt...”).",
        "Lỗi auto-numbering cắt đôi câu hỏi thành 4 ý vô nghĩa.",
        "Gộp lại đúng 2 ý a. và b."
    ),
    (
        "ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI  2026-20267.doc",
        "Tên tệp & Trang 1–2 (Bài 1, 5, 6, 8)",
        "Tên tệp ghi “2026-20267”; Bài 1 đảo thứ tự ý (a..e, g, h, i, f, k, m); Bài 5, 6 ghi “Câu 5, Câu 6”; Bài 8 lặp từ “môn môn cờ vua”, “môn môn thể thao”.",
        "Lỗi năm học, lặp từ và đánh thứ tự không nhất quán.",
        "Sửa tên tệp thành 2026-2027, sắp lại thứ tự Bài 1, đổi Câu 5–6 thành Bài 5–6, xóa từ “môn” bị lặp."
    )
]

# =====================================================================
# 1. PHIẾU NHẬN XÉT, GÓP Ý
# =====================================================================
p_docx = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_Toan_7_HKI.docx")
p_md = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_Toan_7_HKI.md")

doc = Document()
for s in doc.sections:
    s.page_width = Mm(210); s.page_height = Mm(297)
    s.top_margin = Mm(20); s.bottom_margin = Mm(20); s.left_margin = Mm(25); s.right_margin = Mm(15)

add_p(doc, "TRƯỜNG THCS TRẦN PHÚ — TỔ TOÁN – TIN", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(doc, "PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2)
add_p(doc, "Môn: Toán 7 — Kiểm tra cuối Học kì I, Năm học 2026–2027", italic=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

add_p(doc, "A. BỐI CẢNH HỒ SƠ THẨM ĐỊNH", bold=True, size=13, space_before=4, space_after=3)
add_labeled_p(doc, "1. Môn học & Khối lớp: ", "Toán 7 (Giáo viên bộ môn theo hồ sơ: Hoàng Xuân Ánh).")
add_labeled_p(doc, "2. Kỳ kiểm tra & Thời lượng: ", "Kiểm tra đánh giá cuối Học kì I, năm học 2026–2027; thời lượng 90 phút; thang điểm 10,0.")
add_labeled_p(doc, "3. Hình thức kiểm tra theo ma trận: ", "Trắc nghiệm (3,0 điểm — 12 câu) kết hợp Tự luận (7,0 điểm — 9 ý/câu).")
add_labeled_p(doc, "4. Hồ sơ đầu vào đã đọc & render trực quan: ", "MA TRẬN THI CUỐI KI.docx (1 trang); MA TRAN TOAN 7. CKI 26- 27.docx (4 trang: Mục tiêu + Bảng Đặc tả); ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI  2026-20267.doc (6 trang); đối chiếu với Phu-luc-3-Toan 7.docx.")

add_p(doc, "B. CHỨC NĂNG 1 — THẨM ĐỊNH MA TRẬN & BẢN ĐẶC TẢ", bold=True, size=13, space_before=6, space_after=3, color=(0, 51, 128))
add_labeled_p(doc, "• Kiểm chứng số học Khung Ma trận: ", "Hàng ngang: Số hữu tỉ (2,0đ) + Số thực (2,0đ) + Tam giác bằng nhau (2,0đ) + Góc & ĐT song song (1,5đ) + Thống kê (2,5đ) = 10,0 điểm (100%, 21 câu). Hàng dọc: NB = 13 câu (4,0đ = 40%), TH = 3 câu (3,0đ = 30%), VD/VDC = 5 câu (3,0đ = 30%). Phạm vi đủ 5 chương HKI khớp Phụ lục III.", size=12)
add_p(doc, "Lỗi xác định được (bắt buộc chỉnh sửa):", bold=True, size=12, space_before=3, space_after=3)
add_styled_table(doc, ["Tên tệp", "Câu / Mục", "Nội dung gốc", "Kết quả kiểm tra", "Đề nghị xử lý"], LOI_MT, [30, 26, 38, 39, 37], font_size=10.5)

add_p(doc, "C. CHỨC NĂNG 2 — THẨM ĐỊNH ĐỀ CƯƠNG ÔN TẬP", bold=True, size=13, space_before=8, space_after=3, color=(0, 51, 128))
add_p(doc, "1. Những điểm đạt: Phần II.A Đại số (Bài 1–6, Bài 8) và Phần II.B Hình học (Bài 1–4, 6–7) bám sát 5 chương HKI; các bài toán thực tế (Bài 3: lãi 1.200.000đ; Bài 4: giá gốc món 3 là 205.000đ) và Đề 2 (Bài 1–4) có số liệu đẹp, hợp lí.", size=12, space_after=3)
add_p(doc, "2. Lỗi xác định được (bắt buộc chỉnh sửa):", bold=True, size=12, space_before=2, space_after=3)
add_styled_table(doc, ["Tên tệp", "Câu / Mục", "Nội dung gốc", "Kết quả kiểm tra", "Đề nghị xử lý"], LOI_DC, [30, 26, 38, 39, 37], font_size=10.5)

add_p(doc, "3. Điểm cần xác minh trực tiếp trên Word & Gợi ý: (1) Tệp .doc gốc chứa 94 đối tượng MathType OLE (có đầy đủ ký hiệu mũ góc khi mở bằng Word có cài MathType), nhưng các đối tượng OLE ở Đề 1 (Câu 1, 2, 3C, 4, 5, 10, TL Bài 1) và biểu đồ Bài 3 hiển thị nhỏ/mờ khi xuất PDF — đề nghị kiểm tra bản in thử trực tiếp trên máy có MathType trước khi nhân bản; (2) Phần I Trắc nghiệm đưa trên OLM nên chưa kiểm tra ngân hàng OLM; (3) Đề 2 Bài 3 dùng tên trường “THCS Nam Hồng” (gợi ý đổi thành THCS Trần Phú nếu muốn đồng bộ).", size=12, space_before=4, space_after=4)
add_p(doc, "D. KẾT LUẬN: Ma trận & Bản đặc tả: CẦN CHỈNH SỬA | Đề cương ôn tập: CẦN CHỈNH SỬA (sai tổng điểm Đề 2, sai tên góc Bài 5 Hình học, tách nhầm ý Bài 7 và lỗi chính tả/năm học).", bold=True, size=12.5, space_before=4)
doc.save(p_docx)

# =====================================================================
# 2. BIÊN BẢN THẨM ĐỊNH HÀNH CHÍNH (TRƯỚC KHI CHỈNH SỬA — NĐ 30)
# =====================================================================
bb_docx = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_Toan_7_HKI_v2.docx")
bb_md = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_Toan_7_HKI.md")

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
add_p(bb, "Thẩm định ma trận, bản đặc tả và đề cương ôn tập cuối học kì I môn Toán 7", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(bb, "Năm học 2026–2027", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

add_p(bb, "I. THÔNG TIN THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=4, space_after=4)
add_labeled_p(bb, "Đơn vị thẩm định: ", "Tổ Toán – Tin, Trường THCS Trần Phú.", first_indent=12.7)
add_labeled_p(bb, "Người chủ trì: ", "Thầy Hoàng Tấn Thiên, Tổ trưởng chuyên môn.", first_indent=12.7)
add_labeled_p(bb, "Giáo viên biên soạn: ", "Thầy/Cô Hoàng Xuân Ánh.", first_indent=12.7)
add_labeled_p(bb, "Hồ sơ thẩm định (bản nộp trước khi chỉnh sửa): ", "Khung Ma trận (MA TRẬN THI CUỐI KI.docx), Mục tiêu & Bảng Đặc tả (MA TRAN TOAN 7. CKI 26- 27.docx), Đề cương ôn tập (ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI  2026-20267.doc), đối chiếu với Phụ lục III môn Toán 7 năm học 2026–2027.", first_indent=12.7)
add_labeled_p(bb, "Hình thức kiểm tra theo ma trận: ", "Trắc nghiệm (3,0 điểm — 12 câu) kết hợp Tự luận (7,0 điểm — 9 ý); thời gian 90 phút; thang điểm 10.", first_indent=12.7)

add_p(bb, "II. KẾT QUẢ THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(bb, "1. Ma trận và cơ cấu điểm", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4, first_indent=12.7)
add_p(bb, "Phạm vi kiến thức bao phủ đủ 5 chương học kì I (Số hữu tỉ, Số thực, Góc và đường thẳng song song, Tam giác bằng nhau, Thu thập và phân loại dữ liệu), khớp Phụ lục III môn Toán 7. Tổng điểm Khung Ma trận đúng 10,0 điểm (Số và Đại số 4,0đ; Hình học 3,5đ; Thống kê 2,5đ). Phân bố theo mức độ nhận thức:", size=13, space_after=4, first_indent=12.7)
add_styled_table(bb, ["Mức độ nhận thức", "Số câu", "Số điểm", "Tỉ lệ %"], [
    ("Nhận biết (12 TN + 1 TL)", "13", "4,0", "40%"),
    ("Thông hiểu (3 TL)", "3", "3,0", "30%"),
    ("Vận dụng / Vận dụng cao (5 TL)", "5", "3,0", "30%"),
    ("Tổng cộng", "21", "10,0", "100%")
], [70, 28, 32, 35], font_size=12, center_cols=(1, 2, 3))

add_p(bb, "2. Nội dung cần chỉnh sửa (tại hồ sơ nộp ban đầu)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=3, first_indent=12.7)
add_p(bb, "a) Ma trận và Bản đặc tả", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=2, first_indent=12.7)
for line in [
    "- Lệch cột mức độ Bài 5b giữa Ma trận và Bản đặc tả: Ma trận đặt 1 (B5b) 0,5đ ở cột Vận dụng/VDC, nhưng Bảng Đặc tả (trang 4) đặt nhầm vào cột Thông hiểu, làm tổng thực tế cột TH thành 4 câu và cột VD còn 4 câu (mâu thuẫn dòng Tổng 3 – 5).",
    "- Bảng Đặc tả thiếu số lượng “1” ở ô (B2) Chủ đề 2 và dư 1 cột trống không tiêu đề bên phải cột Vận dụng; thứ tự chủ đề 3–5 bị đảo ngược giữa 2 tệp; tệp Ma trận thiếu tiêu đề đầu trang và khung ký.",
    "- Lỗi lặp từ và chính tả: “bằng nhau bằng nhau”, “thẳng thẳng” (Ma trận); “bẳng nhau”, không viết hoa đầu dòng “- nhận biết...” (Mục tiêu)."
]:
    add_p(bb, line, size=13, space_after=3, first_indent=12.7)

add_p(bb, "b) Đề cương ôn tập (ĐỀ CƯƠNG TOÁN 7 - CUỐI HKI  2026-20267.doc)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=2, first_indent=12.7)
for line in [
    "- Sai tổng điểm Đề tham khảo 2 (trang 5–6): Ghi TN 2,0đ + TL 8,0đ, nhưng tổng điểm các bài Tự luận chỉ bằng 7,5 điểm (2,0 + 1,5 + 1,0 + 3,0), thiếu 0,5 điểm (tổng đề 9,5đ) và lệch cơ cấu 3,0đ TN – 7,0đ TL của Ma trận.",
    "- Sai tên góc ở Phần II.B Hình học, Bài 5 (trang 3): Viết “Tia phân giác OD của OAB cắt AB ở D” (đúng phải là góc AOB vì ΔOAB cân tại O).",
    "- Lỗi cắt đôi câu hỏi ở Phần II.A Đại số, Bài 7 (trang 2): Hai câu hỏi bị ngắt dòng đánh thành 4 ý a, b, c, d vô nghĩa.",
    "- Tên tệp và chính tả: Sai năm học ở tên tệp (“2026-20267”), lặp từ “môn môn” (Bài 8a, 8b), đảo thứ tự ý f ở Bài 1, đánh nhãn “Câu 5, Câu 6” lẫn với “Bài”.",
    "- Điểm cần xác minh khi in: Kiểm tra trực tiếp trên Word (máy cài MathType) đối với các đối tượng OLE ở Đề tham khảo 1 (Câu 1, 2, 3C, 4, 5, 10, TL Bài 1) và kích thước biểu đồ Bài 3 (quy tắc 50/20/30) trước khi in phát học sinh."
]:
    add_p(bb, line, size=13, space_after=3, first_indent=12.7)

add_p(bb, "III. KẾT LUẬN VÀ KIẾN NGHỊ", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(bb, "1. Kết luận thẩm định: Hồ sơ Ma trận – Bản đặc tả và Đề cương ôn tập cuối học kì I môn Toán 7 (bản nộp ban đầu) xếp mức CẦN CHỈNH SỬA các nội dung nêu tại mục II.2 trước khi phát đề cương cho học sinh ôn tập và biên soạn đề kiểm tra chính thức.", size=13, space_after=3, first_indent=12.7)
add_p(bb, "2. Kiến nghị: Giáo viên biên soạn (Hoàng Xuân Ánh) chỉnh sửa đầy đủ các lỗi nêu trên và kiểm tra bản in thử Đề tham khảo 1 trên máy có MathType; Tổ trưởng chuyên môn kiểm tra lại bản hoàn chỉnh trước khi trình Ban Giám hiệu phê duyệt.", size=13, space_after=10, first_indent=12.7)

stbl = bb.add_table(rows=2, cols=3); stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
remove_table_borders(stbl); set_row_cant_split(stbl.rows[0]); set_row_cant_split(stbl.rows[1])
for i, (h, n) in enumerate([("GIÁO VIÊN BIÊN SOẠN", "Hoàng Xuân Ánh"), ("TỔ TRƯỞNG\nCHUYÊN MÔN", "Hoàng Tấn Thiên"), ("BAN GIÁM HIỆU DUYỆT", "")]):
    c0 = stbl.rows[0].cells[i]; c0.width = Mm(55); set_cell_margins(c0, 40, 40, 20, 20)
    p = c0.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(42)
    r = p.add_run(h); r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
    c1 = stbl.rows[1].cells[i]; c1.width = Mm(55); set_cell_margins(c1, 20, 20, 20, 20)
    p = c1.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(n); r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True

bb.save(bb_docx)

# Markdown mirrors
with open(p_md, "w", encoding="utf-8") as f:
    f.write("# PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG — TOÁN 7 (CUỐI HKI 2026–2027)\n\n")
    f.write("## Ma trận & Bản đặc tả (CẦN CHỈNH SỬA)\n| Tên tệp | Câu/Mục | Nội dung gốc | Kết quả kiểm tra | Đề nghị xử lý |\n|---|---|---|---|---|\n")
    for r in LOI_MT: f.write("| " + " | ".join(r) + " |\n")
    f.write("\n## Đề cương ôn tập (CẦN CHỈNH SỬA)\n| Tên tệp | Câu/Mục | Nội dung gốc | Kết quả kiểm tra | Đề nghị xử lý |\n|---|---|---|---|---|\n")
    for r in LOI_DC: f.write("| " + " | ".join(r) + " |\n")

with open(bb_md, "w", encoding="utf-8") as f:
    f.write("# BIÊN BẢN THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP CUỐI HỌC KÌ I MÔN TOÁN 7\n")
    f.write("*Trường THCS Trần Phú — Tổ Toán – Tin | Xuân Đông, ngày 08/12/2026 | GV biên soạn: Hoàng Xuân Ánh*\n\n")
    f.write("- **Kết luận:** **CẦN CHỈNH SỬA** (lệch cột Bài 5b Ma trận vs Đặc tả; hỏng công thức & biểu đồ Đề 1; thiếu 0,5đ tổng điểm Đề 2; sai tên góc `OAB → AOB` Hình học Bài 5; tách nhầm ý Bài 7; thiếu mũ góc hàng loạt).\n")

print("SAVED:", p_docx)
print("SAVED:", bb_docx)
