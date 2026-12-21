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
DOCX_PATH = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_TinHoc_6_7_8_9_HKI.docx")
MD_PATH = os.path.join(OUT_DIR, "Bien_Ban_Tham_Dinh_MaTran_DeCuong_TinHoc_6_7_8_9_HKI.md")

def remove_table_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)

def set_table_borders(table, color="000000", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)

def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))

def set_row_cant_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))

def set_row_header(row):
    row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))

def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(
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
    r1 = p.add_run(label)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(size)
    r1.bold = True
    r2 = p.add_run(text)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(size)
    return p

def add_styled_table(doc, headers, rows, col_widths_mm, font_size=11.5):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        cell.width = Mm(col_widths_mm[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "E9EDF4")
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.bold = True
    for ri, rdata in enumerate(rows):
        row = tbl.rows[ri + 1]
        set_row_cant_split(row)
        for ci, val in enumerate(rdata):
            cell = row.cells[ci]
            cell.width = Mm(col_widths_mm[ci])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_margins(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci in (0, 1, 2) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
            if ci == 0:
                r.bold = True
    return tbl

doc = Document()
for s in doc.sections:
    s.page_width = Mm(210)
    s.page_height = Mm(297)
    s.top_margin = Mm(20)
    s.bottom_margin = Mm(20)
    s.left_margin = Mm(30)
    s.right_margin = Mm(15)

# ---- Quốc hiệu & Tên cơ quan (NĐ 30/2020/NĐ-CP) ----
htbl = doc.add_table(rows=1, cols=2)
htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
remove_table_borders(htbl)
set_row_cant_split(htbl.rows[0])

c_left = htbl.rows[0].cells[0]
c_left.width = Mm(68)
set_cell_margins(c_left, 0, 0, 0, 0)
p1 = c_left.paragraphs[0]
p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
p1.paragraph_format.space_after = Pt(1)
r = p1.add_run("TRƯỜNG THCS TRẦN PHÚ")
r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = False
p2 = c_left.add_paragraph()
p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2.paragraph_format.space_after = Pt(2)
r = p2.add_run("TỔ TOÁN – TIN")
r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
p2_line = c_left.add_paragraph()
p2_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
p2_line.paragraph_format.space_before = Pt(0); p2_line.paragraph_format.space_after = Pt(0)
rl = p2_line.add_run("──────────")
rl.font.name = "Times New Roman"; rl.font.size = Pt(10)

c_right = htbl.rows[0].cells[1]
c_right.width = Mm(97)
set_cell_margins(c_right, 0, 0, 0, 0)
p3 = c_right.paragraphs[0]
p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
p3.paragraph_format.space_after = Pt(1)
r = p3.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM")
r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True
p4 = c_right.add_paragraph()
p4.alignment = WD_ALIGN_PARAGRAPH.CENTER
p4.paragraph_format.space_after = Pt(2)
r = p4.add_run("Độc lập – Tự do – Hạnh phúc")
r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True
p4_line = c_right.add_paragraph()
p4_line.alignment = WD_ALIGN_PARAGRAPH.CENTER
p4_line.paragraph_format.space_before = Pt(0); p4_line.paragraph_format.space_after = Pt(0)
rl2 = p4_line.add_run("────────────────────")
rl2.font.name = "Times New Roman"; rl2.font.size = Pt(10)

add_p(doc, "Xuân Đông, ngày 08 tháng 12 năm 2026", italic=True, size=13, align=WD_ALIGN_PARAGRAPH.RIGHT, space_before=6, space_after=8)

# ---- Tiêu đề ----
add_p(doc, "BIÊN BẢN", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=2, space_after=2)
add_p(doc, "Thẩm định ma trận, bản đặc tả và đề cương ôn tập kiểm tra cuối học kì I", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(doc, "Môn: Tin học (Khối 6, 7, 8, 9) — Năm học 2026–2027", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

# ---- I. THÔNG TIN THẨM ĐỊNH ----
add_p(doc, "I. THÔNG TIN THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=4, space_after=4)
add_labeled_p(doc, "Đơn vị thẩm định: ", "Tổ Toán – Tin, Trường THCS Trần Phú.")
add_labeled_p(doc, "Người chủ trì: ", "Thầy Hoàng Tấn Thiên, Tổ trưởng chuyên môn.")
add_labeled_p(doc, "Giáo viên biên soạn: ", "Thầy Dương Quang Tùng.")
add_labeled_p(doc, "Hồ sơ thẩm định: ", "04 tệp Ma trận và Bản đặc tả (MT - Tin 6/7/8/9 Thi HKI.docx), 04 tệp Đề cương ôn tập cuối học kì I (DE CUONG TIN 6/7/8/9 - HKI - 2026-2027.docx), đối chiếu với 04 tệp Phân phối chương trình (Phụ lục III – Kế hoạch giáo dục của giáo viên môn Tin học khối 6, 7, 8, 9, năm học 2026–2027).")
add_labeled_p(doc, "Hình thức và thời lượng theo ma trận: ", "Trắc nghiệm kết hợp Tự luận; thời gian làm bài 45 phút; thang điểm 10,0 điểm.")
add_labeled_p(doc, "Phạm vi thẩm định: ", "Thẩm định Ma trận – Bản đặc tả và Đề cương ôn tập trước khi phát hành cho học sinh và tổ chức ra đề kiểm tra cuối học kì I (chưa bao gồm đề thi chính thức và hướng dẫn chấm).")

# ---- II. KẾT QUẢ THẨM ĐỊNH ----
add_p(doc, "II. KẾT QUẢ THẨM ĐỊNH", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(doc, "1. Tổng hợp đối chiếu ma trận, bản đặc tả và đề cương ôn tập", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_after=4, first_indent=12.7)

sum_rows = [
    ("Tin 6", "Bài 1–8\n(khớp PL3)", "45 phút\n24 TN + 2 TL", "Lệch tổng cột VD (ghi 6, cộng ra 7); lệch tỉ lệ % NB–TH (thực tế 30%–25%, bảng ghi 40%–30%); lệch vị trí 1TL (Bài Thư điện tử) giữa Ma trận và Đặc tả.", "Cần chỉnh sửa"),
    ("Tin 7", "Bài 1–8\n(khớp PL3)", "45 phút\n24 TN + 2 TL", "Sai tỉ lệ TN–TL (ghi 60%–40%, thực tế 70%–30%); sai % CĐ 1 (ghi 22,5%, thực tế 30%) và CĐ 2 (ghi 17,5%, thực tế 10%); tệp Ma trận dính trọn đề thi năm học cũ 2025–2026.", "Cần chỉnh sửa"),
    ("Tin 8", "Bài 1–9a\n(thiếu 10a*)", "45 phút\n24 TN + 3 TL", "Số học Ma trận chính xác (40–30–20–10; 70%–30%); nhưng Bản đặc tả đảo ngược vị trí câu TL VD/VDC giữa Bảng tính và Soạn thảo văn bản.", "Cần chỉnh sửa"),
    ("Tin 9", "Bài 1, 2, 4,\n9a, 10a*", "45 phút\n28 TN + 2 TL", "Ô Tổng cột VDC ghi 2 (thực tế có 1TL); Ma trận ghi VD 10% – VDC 20%, Bản đặc tả ghi ngược VD 20% – VDC 10%.", "Cần chỉnh sửa")
]
add_styled_table(
    doc,
    ["Khối", "Phạm vi", "Cấu trúc", "Sai lệch chính ở Ma trận & Bản đặc tả", "Kết luận"],
    sum_rows,
    [16, 25, 25, 76, 23],
    font_size=11
)
add_p(doc, "Ghi chú (*): Các bài có trong Phụ lục III học kì I nhưng không đưa vào ma trận (Bài 10a ở Tin 8; Bài 5–6, Bài 7–8 ở Tin 9) cần tổ chuyên môn xác nhận phạm vi kiểm tra.", italic=True, size=11.5, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=4)

add_p(doc, "2. Nội dung bắt buộc chỉnh sửa theo từng khối (có bằng chứng truy vết)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=4, space_after=3, first_indent=12.7)

# a) Khối 6
add_p(doc, "a) Khối 6 (MT - Tin 6 Thi HKI.docx và DE CUONG TIN 6 - HKI - 2026-2027.docx)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=2, first_indent=12.7)
for line in [
    "- Ma trận và Bản đặc tả: Sửa ô Tổng cột Vận dụng (Bảng 1, dòng Tổng ghi 6 nhưng cộng thực tế là 7 câu: 6 TN + 1 TL); điều chỉnh lại phân bổ câu hỏi hoặc tỉ lệ % để khắc phục sai lệch (tính theo 1 TN = 0,25đ, 1 TNĐS = 0,5đ thì NB = 3,0đ = 30%, TH = 2,5đ = 25%, tổng NB+TH = 55%, không khớp mức 40%–30% và 70% ghi trong bảng); thống nhất vị trí 1TL Bài Thư điện tử (Ma trận đặt ở VDC, Đặc tả đặt ở VD); bổ sung đủ YCCĐ tương ứng với các mức độ có câu hỏi trong Bản đặc tả (các dòng R3–R9).",
    "- Đề cương ôn tập: Thay ảnh Câu 7 Phần I (hiện là ảnh chụp toàn màn hình trang app.onluyen.vn có lộ sẵn nhãn “ĐÁP ÁN ĐÚNG” ở phương án B); bỏ gạch chân đáp án sai ở Phần II Câu 4 ý d (đoạn ngữ liệu khuyên hỏi ý kiến bố mẹ để được bảo vệ, ý d là phát biểu Sai); bổ sung từ bị thiếu ở Phần II Câu 3 ý c (“...điều hành và quản lí Internet.”); sửa lỗi chính tả ở Phần III Câu 2 (“virut” → “vi-rút” hoặc “virus”) và Câu 4 (“có thế” → “có thể”, bỏ viết hoa sau dấu phẩy)."
]:
    add_p(doc, line, size=13, space_after=3, first_indent=12.7)

# b) Khối 7
add_p(doc, "b) Khối 7 (MT - Tin 7 Thi HKI.docx và DE CUONG TIN 7 - HKI - 2026-2027.docx)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=2, first_indent=12.7)
for line in [
    "- Ma trận và Bản đặc tả: Sửa tỉ lệ TN–TL ở dòng Tỉ lệ (%) từ 60%–40% thành 70%–30% cho khớp số câu (20 TN × 0,25đ + 4 TNĐS × 0,5đ = 7,0đ; 2 TL = 3,0đ); sửa cột % Tổng điểm của Chủ đề 1 từ 22,5% thành 30% và Chủ đề 2 từ 17,5% thành 10%; tách và xóa phần đề thi năm học cũ 2025–2026 đang dính ở nửa sau tệp Ma trận; sửa lỗi chính tả “hổ trợ” thành “hỗ trợ”, xóa dòng R10 thừa và bổ sung YCCĐ VD (Bài 3), VDC (Bài 8) trong Bản đặc tả.",
    "- Đề cương ôn tập: Sửa tiêu đề dòng 1 từ “ĐỀ CƯƠNG TIN 6” thành “ĐỀ CƯƠNG TIN 7”; cắt bỏ khung chú thích màu hồng lộ sẵn đáp án “B4:E11” trên ảnh Câu 12 Phần I; bổ sung phương án D bị thiếu ở Câu 13 Phần I; đánh lại số thứ tự Phần II (hiện ghi Câu 4 → Câu 2 → Câu 3 → Câu 4); bổ sung dấu “=” ở ví dụ hàm SUM Câu 2 Phần III (“=SUM(A1:A7)”); sửa lời giải Câu 3 Phần III ý 3 (đề hỏi ô G7 phải là “=SUM(D7:F7)”, không phải “G9 = SUM(D9:F9)”) và cập nhật lại ảnh chụp Excel cho khớp 3 ô đích E6, F6, G7 (ảnh hiện tô màu E8, F9, G10); chỉnh diễn đạt Câu 22C và xóa dấu chấm thừa ở Câu 25A."
]:
    add_p(doc, line, size=13, space_after=3, first_indent=12.7)

# c) Khối 8
add_p(doc, "c) Khối 8 (MT - Tin 8 Thi HKI.docx và DE CUONG TIN 8 - HKI - 2026-2027.docx)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=2, first_indent=12.7)
for line in [
    "- Ma trận và Bản đặc tả: Thống nhất phân bố 3 câu Tự luận giữa Ma trận (Bảng tính 2 TL VD, Soạn thảo 1 TL VDC) và Bản đặc tả (Bảng tính 1 TL VD + 1 TL VDC, Soạn thảo 1 TL VD); sửa lỗi chính tả “Biét được” thành “Biết được”, xóa dòng trống R16, điền tên nội dung R15 và tách rõ “4TN, 1TNĐS” ở R17 trong Bản đặc tả.",
    "- Đề cương ôn tập: Sửa đáp án gạch chân Câu 16 Phần I từ A sang D (chức năng “Then by Họ đệm” là tiêu chí sắp xếp phụ); bổ sung gạch chân đáp án Đúng cho ý d Câu 8 Phần II (hiện chỉ gạch chân ý b); sửa số thứ tự Phần II từ Câu 8 thành Câu 7 (nhảy từ Câu 6 sang Câu 8); chuyển ảnh bảng khảo sát lớp 8A từ cuối Câu 20 xuống dưới lời dẫn Câu 21; sửa tên lệnh Excel bị sai chính tả 3 lần ở Câu 1 Phần III (“Shoft & Filter”, “Soft”, “Soft by” → “Sort & Filter”, “Sort”, “Sort by”); bổ sung mũi tên thao tác ở Câu 2 Phần III và Câu 25 Phần I, sửa “Imager” thành “Images”, xếp lại thứ tự A–B/C–D ở Câu 26 và sửa “cột ý nghĩa” thành “một ý nghĩa” ở Câu 8 Phần II."
]:
    add_p(doc, line, size=13, space_after=3, first_indent=12.7)

# d) Khối 9
add_p(doc, "d) Khối 9 (MT - Tin 9 Thi HKI.docx và DE CUONG TIN 9 - HKI - 2026-2027.docx)", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=3, space_after=2, first_indent=12.7)
for line in [
    "- Ma trận và Bản đặc tả: Sửa ô Tổng cột VDC ở Bảng 1 từ “2” thành “1”; thống nhất tỉ lệ % VD–VDC giữa Ma trận (10%–20%) và Bản đặc tả (20%–10%); sửa toàn bộ lỗi chính tả “sữ dụng” thành “sử dụng”, bỏ dấu chấm thừa ở R3 và bổ sung YCCĐ mức VDC cho Bài 10a trong Bản đặc tả.",
    "- Đề cương ôn tập: Sửa đáp án gạch chân Câu 24 Phần I từ B sang A (hành vi thiếu văn hóa là dùng từ ngữ phản cảm; dùng phần mềm không bản quyền là vi phạm pháp luật); xử lí Câu 25 Phần I (thuộc Bài 7–8, không có trong Ma trận Tin 9); đổi dấu ngoặc kép cong thành dấu ngoặc kép thẳng chuẩn công thức Excel ở Câu 30 Phần II (=COUNTIF(A2:A7,\">1000\")); sửa diễn đạt lời giải Câu 31 Phần II (“có giá trị bằng giá trị tại ô C3”, không chỉ riêng giá trị số); xóa từ lặp “năng” ở Câu 27, sửa “xlsx.” thành “.xlsx” ở Câu 28D và sắp xếp lại thứ tự nhãn phương án A–B/C–D ở các câu 5, 6, 12, 13, 21, 23."
]:
    add_p(doc, line, size=13, space_after=3, first_indent=12.7)

# 3. Nội dung cần thống nhất
add_p(doc, "3. Nội dung đề nghị tổ chuyên môn thống nhất và xác minh", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=4, space_after=3, first_indent=12.7)
for line in [
    "- Phạm vi kiểm tra so với Phụ lục III: Xác nhận việc không đưa Bài 10a (Tin 8), Bài 5–6 và Bài 7–8 (Tin 9) vào ma trận kiểm tra cuối học kì I; đồng thời thống nhất tên Bài 7 Tin 8 theo Phụ lục III (“Trình bày dữ liệu bằng biểu đồ”).",
    "- Cơ cấu tỉ lệ mức độ nhận thức: Xác nhận cơ cấu 30%–35%–20%–15% ở Tin 7 và thống nhất cơ cấu VD–VDC (20%–10% hay 10%–20%) ở Tin 9.",
    "- Hình thức phát đề cương cho học sinh: Cả 4 tệp đề cương hiện đang gạch chân sẵn đáp án; thống nhất bỏ gạch chân nếu phát bản tự luyện cho học sinh hoặc ghi chú rõ nếu phát bản kèm đáp án ôn tập."
]:
    add_p(doc, line, size=13, space_after=3, first_indent=12.7)

# ---- III. KẾT LUẬN VÀ KIẾN NGHỊ ----
add_p(doc, "III. KẾT LUẬN VÀ KIẾN NGHỊ", bold=True, size=13, align=WD_ALIGN_PARAGRAPH.LEFT, space_before=6, space_after=4)
add_p(doc, "1. Kết luận thẩm định: Cả 04 bộ hồ sơ Ma trận, Bản đặc tả và Đề cương ôn tập kiểm tra cuối học kì I môn Tin học (Khối 6, 7, 8, 9) xếp mức CẦN CHỈNH SỬA trước khi phát đề cương cho học sinh ôn tập và triển khai biên soạn đề kiểm tra chính thức.", size=13, space_after=3, first_indent=12.7)
add_p(doc, "2. Kiến nghị: Giáo viên biên soạn (thầy Dương Quang Tùng) thực hiện chỉnh sửa đầy đủ các nội dung nêu tại mục II.2 và thống nhất các nội dung tại mục II.3. Tổ trưởng chuyên môn kiểm tra lại bản điều chỉnh (ma trận, bản đặc tả, đề cương) trước khi trình Ban Giám hiệu phê duyệt.", size=13, space_after=10, first_indent=12.7)

# ---- Khung ký duyệt 3 bên ----
stbl = doc.add_table(rows=2, cols=3)
stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
remove_table_borders(stbl)
set_row_cant_split(stbl.rows[0])
set_row_cant_split(stbl.rows[1])

sig_headers = ["GIÁO VIÊN BIÊN SOẠN", "TỔ TRƯỞNG\nCHUYÊN MÔN", "BAN GIÁM HIỆU DUYỆT"]
sig_names = ["Dương Quang Tùng", "Hoàng Tấn Thiên", ""]
widths = [55, 55, 55]

for i in range(3):
    c0 = stbl.rows[0].cells[i]
    c0.width = Mm(widths[i])
    set_cell_margins(c0, 40, 40, 20, 20)
    p = c0.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(42)
    r = p.add_run(sig_headers[i])
    r.font.name = "Times New Roman"; r.font.size = Pt(12); r.bold = True

    c1 = stbl.rows[1].cells[i]
    c1.width = Mm(widths[i])
    set_cell_margins(c1, 20, 20, 20, 20)
    p = c1.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(sig_names[i])
    r.font.name = "Times New Roman"; r.font.size = Pt(13); r.bold = True

doc.save(DOCX_PATH)

# ---- Build Markdown mirror ----
md = """# BIÊN BẢN THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP KIỂM TRA CUỐI HỌC KÌ I
**Môn: Tin học (Khối 6, 7, 8, 9) — Năm học 2026–2027**  
*Trường THCS Trần Phú — Tổ Toán – Tin | Xuân Đông, ngày 08 tháng 12 năm 2026*

## I. THÔNG TIN THẨM ĐỊNH
- **Đơn vị thẩm định:** Tổ Toán – Tin, Trường THCS Trần Phú.
- **Người chủ trì:** Thầy Hoàng Tấn Thiên, Tổ trưởng chuyên môn.
- **Giáo viên biên soạn:** Thầy Dương Quang Tùng.
- **Hồ sơ thẩm định:** 04 tệp Ma trận và Bản đặc tả (`MT - Tin 6/7/8/9 Thi HKI.docx`), 04 tệp Đề cương ôn tập (`DE CUONG TIN 6/7/8/9 - HKI - 2026-2027.docx`), đối chiếu với 04 tệp Phụ lục III môn Tin học khối 6, 7, 8, 9 năm học 2026–2027.
- **Hình thức & thời lượng theo ma trận:** Trắc nghiệm kết hợp Tự luận; 45 phút; thang điểm 10,0.

## II. KẾT QUẢ THẨM ĐỊNH
### 1. Tổng hợp đối chiếu 4 khối
| Khối | Phạm vi | Cấu trúc | Sai lệch chính ở Ma trận & Bản đặc tả | Kết luận |
|---|---|---|---|---|
| **Tin 6** | Bài 1–8 (khớp PL3) | 45p; 24 TN + 2 TL | Lệch tổng VD (ghi 6, cộng ra 7); lệch % NB–TH (30%–25% ≠ 40%–30%); lệch vị trí 1TL Bài Thư điện tử giữa Ma trận và Đặc tả. | Cần chỉnh sửa |
| **Tin 7** | Bài 1–8 (khớp PL3) | 45p; 24 TN + 2 TL | Sai tỉ lệ TN–TL (ghi 60%–40%, thực tế 70%–30%); sai % CĐ 1 (30% ≠ 22,5%) và CĐ 2 (10% ≠ 17,5%); dính trọn đề năm học cũ 2025–2026. | Cần chỉnh sửa |
| **Tin 8** | Bài 1–9a (thiếu 10a*) | 45p; 24 TN + 3 TL | Số học Ma trận đúng (40–30–20–10); Bản đặc tả đảo vị trí TL VD/VDC giữa Bảng tính và Soạn thảo. | Cần chỉnh sửa |
| **Tin 9** | Bài 1, 2, 4, 9a, 10a* | 45p; 28 TN + 2 TL | Ô Tổng cột VDC ghi 2 (thực tế 1TL); Ma trận ghi VD 10% – VDC 20%, Đặc tả ghi ngược VD 20% – VDC 10%. | Cần chỉnh sửa |

### 2. Nội dung bắt buộc chỉnh sửa theo từng khối
- **Khối 6:** Sửa tổng cột VD, điều chỉnh tỉ lệ % NB–TH và đồng bộ 1TL Bài Thư điện tử, bổ sung YCCĐ Đặc tả; thay ảnh lộ đáp án Câu 7, sửa đáp án sai Phần II Câu 4d, bổ sung từ thiếu Câu 3c, sửa chính tả Phần III Câu 2 & 4.
- **Khối 7:** Sửa tỉ lệ TN–TL (70%–30%), % CĐ 1 (30%) & CĐ 2 (10%), xóa đề năm cũ 2025–2026, sửa lỗi Đặc tả; sửa tiêu đề nhầm “TIN 6” → “TIN 7”, cắt khung lộ đáp án ảnh Câu 12, thêm phương án D Câu 13, sửa số thứ tự Phần II, thêm dấu `=` Câu 2 TL, sửa đáp án ô `G7` (`=SUM(D7:F7)`) và ảnh Câu 3 TL.
- **Khối 8:** Đồng bộ vị trí 3 câu TL VD/VDC giữa Ma trận và Đặc tả, sửa lỗi Đặc tả; sửa đáp án Câu 16 (A → D), bổ sung đáp án Đúng ý d Câu 8 Phần II, sửa nhảy số Câu 6 → 8, chuyển ảnh Câu 21 đúng vị trí, sửa lệnh `Shoft/Soft` → `Sort` Câu 1 TL, sửa mũi tên và chính tả Câu 2 TL, Câu 25, 26, Câu 8 Phần II.
- **Khối 9:** Sửa ô Tổng VDC (2 → 1), thống nhất tỉ lệ VD–VDC giữa Ma trận và Đặc tả, sửa chính tả `"sữ dụng"` và bổ sung YCCĐ VDC; sửa đáp án Câu 24 (B → A), xử lí Câu 25 lệch Ma trận, đổi dấu nháy kép thẳng ở công thức `=COUNTIF(A2:A7,">1000")` Câu 30, chuẩn hóa diễn đạt Câu 31, sửa lỗi chính tả Câu 27, 28D và thứ tự A–B/C–D.

### 3. Nội dung đề nghị tổ chuyên môn thống nhất
- Xác nhận phạm vi không đưa Bài 10a (Tin 8), Bài 5–6 và Bài 7–8 (Tin 9) vào ma trận HKI; thống nhất tên Bài 7 Tin 8 theo Phụ lục III.
- Xác nhận cơ cấu 30–35–20–15 (Tin 7) và thống nhất tỉ lệ VD–VDC (Tin 9).
- Thống nhất việc bỏ hay giữ gạch chân đáp án khi phát đề cương cho học sinh.

## III. KẾT LUẬN VÀ KIẾN NGHỊ
- **Kết luận:** Cả 04 bộ hồ sơ Ma trận, Bản đặc tả và Đề cương ôn tập môn Tin học (Khối 6, 7, 8, 9) xếp mức **CẦN CHỈNH SỬA** trước khi phát cho học sinh và tổ chức ra đề chính thức.
- **Kiến nghị:** Giáo viên biên soạn (Dương Quang Tùng) chỉnh sửa theo mục II.2–II.3; Tổ trưởng chuyên môn (Hoàng Tấn Thiên) kiểm tra lại trước khi trình Ban Giám hiệu phê duyệt.

| GIÁO VIÊN BIÊN SOẠN | TỔ TRƯỞNG CHUYÊN MÔN | BAN GIÁM HIỆU DUYỆT |
| :---: | :---: | :---: |
| *Dương Quang Tùng* | *Hoàng Tấn Thiên* | *(Chờ duyệt)* |
"""

with open(MD_PATH, "w", encoding="utf-8") as f:
    f.write(md)

print("SAVED:", DOCX_PATH)
print("SAVED:", MD_PATH)
