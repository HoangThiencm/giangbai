# -*- coding: utf-8 -*-
"""
Biên bản thẩm định đề kiểm tra cuối Học kì I môn Toán 8 (Năm học 2026–2027) – LẦN 1
Lưu tại: TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\BB Toan 8-Lan 1\Bien_Ban_Tham_Dinh_De_Thi_Toan_8_CKI_Lan1.docx
Chuẩn 100% thể thức Nghị định số 30/2020/NĐ-CP.
"""
import os
import docx
from docx.shared import Cm, Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import win32com.client
import pymupdf

OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\BB Toan 8-Lan 1')
TEMP_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan8')
PNG_DIR = os.path.join(TEMP_DIR, 'png_bb_lan1')
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)

OUT_DOCX = os.path.join(OUT_DIR, 'Bien_Ban_Tham_Dinh_De_Thi_Toan_8_CKI_Lan1.docx')

doc = docx.Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
# Lề chuẩn NĐ 30/2020/NĐ-CP: Trên 20mm, Dưới 20mm, Trái 30mm, Phải 15mm
sec.top_margin = Cm(2.0)
sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(3.0)
sec.right_margin = Cm(1.5)

style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(13)
style.paragraph_format.line_spacing = 1.2
style.paragraph_format.space_before = Pt(2)
style.paragraph_format.space_after = Pt(3)


def set_no_borders(table):
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))


def prevent_row_split(row):
    row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))


def add_r(p, text, size=13, bold=False, italic=False):
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    return r


def p_nd30(prefix, text, bold_pre=True, italic_all=False, sb=0.5, sa=1.5, extra_left_cm=0.0, keep_next=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.15
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after = Pt(sa)
    p.paragraph_format.keep_with_next = keep_next
    if extra_left_cm > 0:
        p.paragraph_format.left_indent = Cm(extra_left_cm)
        p.paragraph_format.first_line_indent = Cm(0)
    else:
        p.paragraph_format.first_line_indent = Inches(0.5)
    if prefix:
        add_r(p, prefix, size=13, bold=bold_pre, italic=italic_all)
    if text:
        add_r(p, text, size=13, bold=False, italic=italic_all)
    return p


# 1. QUỐC HIỆU & TIÊU NGỮ (1 dòng tuyệt đối không rớt chữ NAM)
hdr = doc.add_table(rows=1, cols=2)
hdr.alignment = WD_TABLE_ALIGNMENT.CENTER
hdr.autofit = False
set_no_borders(hdr)
prevent_row_split(hdr.rows[0])
hdr.columns[0].width = Cm(5.6)
hdr.columns[1].width = Cm(10.9)
hdr.cell(0, 0).width = Cm(5.6)
hdr.cell(0, 1).width = Cm(10.9)
for ci, w_dxa in [(0, 3175), (1, 6180)]:
    tcPr = hdr.cell(0, ci)._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{w_dxa}" w:type="dxa"/>'))
    tcPr.append(parse_xml(
        f'<w:tcMar {nsdecls("w")}><w:left w:w="0" w:type="dxa"/><w:right w:w="0" w:type="dxa"/></w:tcMar>'
    ))

pL = hdr.cell(0, 0).paragraphs[0]
pL.alignment = WD_ALIGN_PARAGRAPH.CENTER
pL.paragraph_format.line_spacing = 1.15
pL.paragraph_format.space_after = Pt(0)
add_r(pL, "TRƯỜNG THCS TRẦN PHÚ\n", size=12, bold=False)
add_r(pL, "TỔ TOÁN – TIN\n", size=12, bold=True)
add_r(pL, "───────────", size=11, bold=False)

pR = hdr.cell(0, 1).paragraphs[0]
pR.alignment = WD_ALIGN_PARAGRAPH.CENTER
pR.paragraph_format.line_spacing = 1.15
pR.paragraph_format.space_after = Pt(0)
add_r(pR, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\n", size=12, bold=True)
add_r(pR, "Độc lập – Tự do – Hạnh phúc\n", size=13, bold=True)
add_r(pR, "────────────────────────", size=11, bold=True)

pDate = doc.add_paragraph()
pDate.alignment = WD_ALIGN_PARAGRAPH.RIGHT
pDate.paragraph_format.space_before = Pt(4)
pDate.paragraph_format.space_after = Pt(6)
add_r(pDate, "Xuân Đông, ngày 10 tháng 12 năm 2026", size=13, italic=True)

# 2. TÊN LOẠI VĂN BẢN & TRÍCH YẾU
pt = doc.add_paragraph()
pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
pt.paragraph_format.space_before = Pt(4)
pt.paragraph_format.space_after = Pt(2)
add_r(pt, "BIÊN BẢN THẨM ĐỊNH ĐỀ KIỂM TRA (LẦN 1)", size=14, bold=True)

psub = doc.add_paragraph()
psub.alignment = WD_ALIGN_PARAGRAPH.CENTER
psub.paragraph_format.space_after = Pt(8)
add_r(psub, "Môn: Toán – Khối 8 – Năm học 2026 – 2027", size=13, bold=True)

# 3. THÔNG TIN CHUNG
p_nd30(
    "",
    "Hôm nay, vào lúc 17 giờ 00 phút, ngày 10 tháng 12 năm 2026, tại Phòng STEM – Trường THCS Trần Phú, "
    "Tổ Toán – Tin tiến hành họp thẩm định bộ đề kiểm tra đánh giá cuối Học kì I môn Toán lớp 8 "
    "(gồm: Ma trận – Bản mô tả mức độ đánh giá, Đề chính thức kèm Hướng dẫn chấm và Đề dự phòng kèm Hướng dẫn chấm).",
    bold_pre=False,
)
p_nd30("Kỳ kiểm tra: ", "Kiểm tra đánh giá cuối Học kì I.")
p_nd30("Thời gian làm bài: ", "90 phút.")
p_nd30("Thành phần tham dự:", "")
p_nd30("– Chủ trì: ", "Thầy Hoàng Tấn Thiên – Tổ trưởng chuyên môn.")
p_nd30("– Giáo viên tham gia phản biện: ", "Thầy Trần Long Hải.")
p_nd30("– Giáo viên ra đề: ", "Cô Lê Thị Bình.")

# 4. NỘI DUNG THẨM ĐỊNH
p_nd30("1. Nội dung thẩm định", "", sb=6, sa=3, keep_next=True)
p_nd30(
    "",
    "Qua đối chiếu Ma trận – Bản mô tả mức độ đánh giá, Đề chính thức, Đề dự phòng và hai bản Hướng dẫn chấm, "
    "các thành viên thống nhất nhận xét như sau:",
    bold_pre=False,
)

p_nd30("a) Sự phù hợp của đề với ma trận, bản đặc tả (nội dung, mức độ, số câu, điểm):", "", sb=4, keep_next=True)
p_nd30(
    "– ",
    "Ma trận và Bản mô tả mức độ đánh giá khớp 1–1 về chủ đề, đơn vị kiến thức, số câu và phân bổ điểm "
    "(12 câu trắc nghiệm = 3,0 điểm; 05 bài tự luận = 7,0 điểm; tổng 10,0 điểm; tỉ lệ 40% Nhận biết – 30% Thông hiểu – 25% Vận dụng – 5% Vận dụng cao).",
    bold_pre=False,
)
p_nd30(
    "– ",
    "Đề chính thức và Đề dự phòng đều bám sát đúng từng câu, từng ý của Ma trận; câu Vận dụng cao (Bài 5) ở cả hai đề đều là bài toán thực tế vận dụng tính chất đường phân giác trong tam giác, số liệu đẹp, đảm bảo bất đẳng thức tam giác và có độ phân hóa tốt.",
    bold_pre=False,
)
p_nd30(
    "– ",
    "Lưu ý bổ sung Đề dành cho học sinh hòa nhập (kèm Hướng dẫn chấm) nếu khối 8 có học sinh thuộc diện đánh giá hòa nhập trong năm học 2026 – 2027.",
    bold_pre=False,
)

p_nd30("b) Tính chính xác, rõ ràng của câu hỏi; sự phù hợp với thời gian làm bài:", "", sb=4, keep_next=True)
p_nd30(
    "– ",
    "Toàn bộ câu hỏi, công thức toán học và số liệu ở cả Đề chính thức và Đề dự phòng đều chính xác, rõ ràng, không có sai sót về chuyên môn; khối lượng bài phù hợp với thời gian làm bài 90 phút.",
    bold_pre=False,
)
p_nd30(
    "– ",
    "Còn một số chi tiết nhỏ về hình vẽ minh họa (ký tự ô vuông thừa trong hình Câu 7 Đề dự phòng), lỗi khoảng trắng, ký hiệu mũ góc và phân trang cần hoàn thiện để bản in sạch đẹp, đồng bộ.",
    bold_pre=False,
)

p_nd30("c) Tính chính xác của đáp án và sự hợp lý của thang điểm:", "", sb=4, keep_next=True)
p_nd30(
    "– ",
    "Toàn bộ 12/12 đáp án trắc nghiệm và lời giải chi tiết 05 bài tự luận của cả Đề chính thức và Đề dự phòng đều chính xác tuyệt đối, phép tính và chứng minh hình học chặt chẽ, thang điểm chi tiết đến 0,25 điểm, tổng điểm đúng 10,0 điểm và có ghi chú chấp nhận cách giải khác đúng của học sinh.",
    bold_pre=False,
)

# 5. NỘI DUNG CẦN CHỈNH SỬA
p_nd30("2. Nội dung cần chỉnh sửa (ghi rõ câu/ý và yêu cầu sửa)", "", sb=6, sa=3, keep_next=True)

p_nd30("a) Về nội dung chuyên môn và đáp án:", "", sb=3, keep_next=True)
p_nd30(
    "– ",
    "Không có lỗi sai chuyên môn về đề bài, công thức hay đáp án, thang điểm ở cả Đề chính thức và Đề dự phòng.",
    bold_pre=False,
)

p_nd30("b) Lỗi hình ảnh, thể thức, trình bày và phân trang cần hoàn thiện:", "", sb=4, keep_next=True)
p_nd30("– Đối với Đề dự phòng và Hướng dẫn chấm Đề dự phòng:", "", keep_next=True)
p_nd30(
    "+ ",
    "Hình vẽ Câu 7 (trang 1): xóa ký tự ô vuông lỗi (□) nằm bên trong tam giác ABC phía dưới đoạn thẳng MN;",
    bold_pre=False,
    extra_left_cm=1.5,
)
p_nd30(
    "+ ",
    "Phân trang Câu 11 (trang 1–2): điều chỉnh khoảng cách dòng để không bị ngắt rớt riêng phương án D sang đầu trang 2 (hiện A, B, C ở cuối trang 1, còn D rớt sang đầu trang 2);",
    bold_pre=False,
    extra_left_cm=1.5,
)
p_nd30(
    "+ ",
    "Đóng khung bảng tiêu đề đầu trang 1 Đề dự phòng cho đồng bộ với Đề chính thức và xóa các đường kẻ ngang mờ thừa dưới Câu 7, Bài 3.",
    bold_pre=False,
    extra_left_cm=1.5,
)

p_nd30("– Đối với Đề chính thức và Hướng dẫn chấm Đề chính thức:", "", keep_next=True)
p_nd30(
    "+ ",
    "Đề chính thức (trang 2): bổ sung khoảng trắng tại “Bài 1 (2,25 điểm).”, “Bài 2 (1,25 điểm).”, thống nhất ghi “Bài 3 (1,0 điểm).” và bổ sung ký hiệu mũ góc cho “góc BAC” tại Bài 5 cho đồng bộ với Hướng dẫn chấm;",
    bold_pre=False,
    extra_left_cm=1.5,
)
p_nd30(
    "+ ",
    "Hướng dẫn chấm Đề chính thức (trang 2–3): co nhẹ khoảng cách bảng để kéo khối chữ ký về cuối trang 2, tránh để riêng khung chữ ký bị rớt sang trang 3 trống;",
    bold_pre=False,
    extra_left_cm=1.5,
)
p_nd30(
    "+ ",
    "Khối chữ ký ở hai bản Hướng dẫn chấm: rà soát thống nhất ghi rõ tên giáo viên ra đề (Cô Lê Thị Bình) tại mục “Giáo viên ra đề” cho khớp vai trò phản biện – ra đề của tổ.",
    bold_pre=False,
    extra_left_cm=1.5,
)

# 6. KẾT LUẬN
p_nd30("3. Kết luận", "", sb=6, sa=3, keep_next=True)
p_nd30("☐ ", "Đề đủ điều kiện sử dụng.", bold_pre=False)
p_nd30("☑ ", "Đề cần chỉnh sửa các nội dung trên và kiểm tra lại trước khi sử dụng.", bold_pre=True)
p_nd30(
    "",
    "Biên bản kết thúc vào lúc ...... giờ ...... phút cùng ngày, đã được đọc lại cho các thành viên dự họp "
    "cùng nghe và thống nhất thông qua./.",
    bold_pre=False,
    sb=3,
    sa=6,
)

# 7. KHỐI CHỮ KÝ (3 cột không viền, chống xé dòng cantSplit)
sig = doc.add_table(rows=1, cols=3)
sig.alignment = WD_TABLE_ALIGNMENT.CENTER
set_no_borders(sig)
prevent_row_split(sig.rows[0])
sig.columns[0].width = Cm(5.5)
sig.columns[1].width = Cm(5.5)
sig.columns[2].width = Cm(5.5)

s0 = sig.cell(0, 0).paragraphs[0]
s0.alignment = WD_ALIGN_PARAGRAPH.CENTER
s0.paragraph_format.line_spacing = 1.15
add_r(s0, "CHỦ TRÌ\n", size=13, bold=True)
add_r(s0, "(Ký, ghi rõ họ tên)\n\n\n", size=12, italic=True)
add_r(s0, "Hoàng Tấn Thiên", size=13, bold=True)

s1 = sig.cell(0, 1).paragraphs[0]
s1.alignment = WD_ALIGN_PARAGRAPH.CENTER
s1.paragraph_format.line_spacing = 1.15
add_r(s1, "GV PHẢN BIỆN\n", size=13, bold=True)
add_r(s1, "(Ký, ghi rõ họ tên)\n\n\n", size=12, italic=True)
add_r(s1, "Trần Long Hải", size=13, bold=True)

s2 = sig.cell(0, 2).paragraphs[0]
s2.alignment = WD_ALIGN_PARAGRAPH.CENTER
s2.paragraph_format.line_spacing = 1.15
add_r(s2, "GIÁO VIÊN RA ĐỀ\n", size=13, bold=True)
add_r(s2, "(Ký, ghi rõ họ tên)\n\n\n", size=12, italic=True)
add_r(s2, "Lê Thị Bình", size=13, bold=True)

doc.save(OUT_DOCX)
print(f"[OK] Saved: {OUT_DOCX}")

# Export PDF -> PNG to visually verify layout!
pdf_p = os.path.join(TEMP_DIR, 'BB_Toan8_Lan1.pdf')
word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
try:
    d = word.Documents.Open(OUT_DOCX, ReadOnly=True)
    d.ExportAsFixedFormat(pdf_p, 17)
    d.Close(False)
finally:
    word.Quit()

pdf = pymupdf.open(pdf_p)
print(f"Biên bản Toán 8 Lần 1 total pages = {len(pdf)}")
for pi in range(len(pdf)):
    pdf[pi].get_pixmap(dpi=125).save(os.path.join(PNG_DIR, f'Toan8_Lan1_p{pi+1:02d}.png'))
pdf.close()
