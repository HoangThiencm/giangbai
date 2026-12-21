# -*- coding: utf-8 -*-
"""
Biên bản thẩm định đề kiểm tra cuối Học kì I môn Toán 7 (Năm học 2026–2027) – LẦN 1
Lưu tại: TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\BB Toan 7-lan 1\Bien_Ban_Tham_Dinh_De_Thi_Toan_7_CKI_Lan1.docx
Chuẩn 100% thể thức Nghị định số 30/2020/NĐ-CP.
"""
import os
import sys
import docx
from docx.shared import Cm, Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import win32com.client
import pymupdf

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from word_math_helper import add_text_with_math

OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\BB Toan 7-lan 1')
TEMP_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan7')
PNG_DIR = os.path.join(TEMP_DIR, 'png_bb_lan1')
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)

OUT_DOCX = os.path.join(OUT_DIR, 'Bien_Ban_Tham_Dinh_De_Thi_Toan_7_CKI_Lan1.docx')

doc = docx.Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0)
sec.page_height = Cm(29.7)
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


def p_nd30(prefix, text, bold_pre=True, italic_all=False, sb=1.5, sa=2.5, extra_left_cm=0.0, keep_next=False):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.18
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
        if '$' in text:
            add_text_with_math(p, text, default_size_pt=13)
        else:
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
add_r(psub, "Môn: Toán – Khối 7 – Năm học 2026 – 2027", size=13, bold=True)

# 3. THÔNG TIN CHUNG
p_nd30(
    "",
    "Hôm nay, vào lúc 17 giờ 00 phút, ngày 10 tháng 12 năm 2026, tại Phòng STEM – Trường THCS Trần Phú, "
    "Tổ Toán – Tin tiến hành họp thẩm định bộ đề kiểm tra đánh giá cuối Học kì I môn Toán lớp 7 "
    "(gồm: Ma trận – Bảng đặc tả đề thường, Ma trận – Bảng đặc tả đề hòa nhập, Đề chính thức, Đề dự phòng và Đề dành cho học sinh hòa nhập kèm Đáp án, Hướng dẫn chấm).",
    bold_pre=False,
)
p_nd30("Kỳ kiểm tra: ", "Kiểm tra đánh giá cuối Học kì I.")
p_nd30("Thời gian làm bài: ", "90 phút.")
p_nd30("Thành phần tham dự:", "")
p_nd30("– Chủ trì: ", "Thầy Hoàng Tấn Thiên – Tổ trưởng chuyên môn.")
p_nd30("– Giáo viên nhóm Toán 7 (ra đề và phản biện): ", "Thầy Hoàng Xuân Ánh, Cô Lê Thị Bình.")

# 4. NỘI DUNG THẨM ĐỊNH
p_nd30("1. Nội dung thẩm định", "", sb=5, sa=2, keep_next=True)
p_nd30(
    "",
    "Qua đối chiếu Ma trận – Bảng đặc tả (đề thường và đề hòa nhập), Đề chính thức, Đề dự phòng, Đề hòa nhập và các bản Đáp án, Hướng dẫn chấm, "
    "các thành viên thống nhất nhận xét như sau:",
    bold_pre=False,
)

p_nd30("a) Sự phù hợp của đề với ma trận, bản đặc tả (nội dung, mức độ, số câu, điểm):", "", sb=4, keep_next=True)
p_nd30(
    "– ",
    "Đề chính thức và Đề dự phòng bám sát đúng Ma trận – Bảng đặc tả Toán 7 (12 câu trắc nghiệm = 3,0 điểm; 06 bài tự luận = 7,0 điểm; tổng 10,0 điểm; tỉ lệ 40% Nhận biết – 30% Thông hiểu – 25% Vận dụng – 5% Vận dụng cao); Bài 6 Vận dụng cao là bài toán thực tế lãi suất tiết kiệm có tính phân hóa tốt.",
    bold_pre=False,
)
p_nd30(
    "– ",
    "Đề dành cho học sinh hòa nhập (12 câu trắc nghiệm = 3,0 điểm; 04 bài tự luận = 7,0 điểm, đã lược bỏ Bài 5 và Bài 6) có độ khó phù hợp đối tượng học sinh hòa nhập; tuy nhiên bảng tổng hợp ở 04 dòng cuối của tệp Ma trận hòa nhập chưa được cập nhật lại theo điểm thực tế.",
    bold_pre=False,
)

p_nd30("b) Tính chính xác, rõ ràng của câu hỏi; sự phù hợp với thời gian làm bài:", "", sb=4, keep_next=True)
p_nd30(
    "– ",
    "Nội dung câu hỏi và số liệu ở cả 03 đề rõ ràng, mạch lạc, khối lượng kiến thức phù hợp với thời gian làm bài 90 phút.",
    bold_pre=False,
)
p_nd30(
    "– ",
    "Còn một số lỗi chính tả nhỏ (Đề dự phòng Bài 6 ghi “đô dùng”, Đề hòa nhập Câu 7D ghi “Sole trong”), màu chữ đỏ ở tiêu đề Đề hòa nhập, Câu 12 bị tách đôi giữa trang 1 và trang 2, và cả 03 tệp đề đều dư 01 trang trắng ở cuối tệp.",
    bold_pre=False,
)

p_nd30("c) Tính chính xác của đáp án và sự hợp lý của thang điểm:", "", sb=4, keep_next=True)
p_nd30(
    "– ",
    "Đề chính thức và Đề hòa nhập: toàn bộ 12/12 đáp án trắc nghiệm và phép tính tự luận đều chính xác, thang điểm chi tiết hợp lí, tổng điểm đúng 10,0 điểm (riêng tiêu đề trang Đáp án của Đề hòa nhập ghi nhầm thành “ĐÁP ÁN ĐỀ CHÍNH THỨC”).",
    bold_pre=False,
)
p_nd30(
    "– ",
    "Đề dự phòng: phát hiện sai sót nghiêm trọng về đáp án và lời giải — sai 02 đáp án trắc nghiệm (Câu 6, Câu 9), lệch lời văn ở Đáp án Bài 3c (“không đạt” thay vì “đạt”) và sai tên đỉnh góc ở Đáp án Bài 5b (“IEP” thay vì “IKP”).",
    bold_pre=False,
)

# 5. NỘI DUNG CẦN CHỈNH SỬA
p_nd30("2. Nội dung cần chỉnh sửa (ghi rõ câu/ý và yêu cầu sửa)", "", sb=5, sa=2, keep_next=True)

p_nd30("a) Lỗi chuyên môn bắt buộc chỉnh sửa:", "", sb=3, keep_next=True)

p_nd30("– Đề dự phòng – Sai 02 đáp án Trắc nghiệm (Bảng đáp án, trang 3):", "", keep_next=True)
p_nd30(
    "+ Câu 6: ",
    r"Đề hỏi khẳng định sai; phương án A ($\sqrt{9} < -3$) là khẳng định sai, nhưng bảng đáp án đang ghi B ($\sqrt{5} < \sqrt{7}$ là đúng) → Yêu cầu sửa đáp án Câu 6 từ B thành A.",
    bold_pre=True,
    extra_left_cm=1.5,
)
p_nd30(
    "+ Câu 9: ",
    r"Cho $\Delta ABC$ và $\Delta MNP$ có $AB = MN$, $AC = MP$, $BC = NP$ nên $\Delta ABC = \Delta MNP$ (phương án C), nhưng bảng đáp án đang ghi D ($\Delta ABC = \Delta MPN$) → Yêu cầu sửa đáp án Câu 9 từ D thành C.",
    bold_pre=True,
    extra_left_cm=1.5,
)

p_nd30("– Đề dự phòng – Lỗi lời giải Tự luận (Bài 3c và Bài 5b):", "", keep_next=True)
p_nd30(
    "+ Bài 3c (trang 3): ",
    r"Đề bài hỏi tỉ lệ bạn nữ nấu ăn “đạt” ($\frac{6 \cdot 100}{18} = 33,(3)\%$ ), nhưng lời giải ghi nhầm “Số bạn nữ nấu ăn không đạt...” → Yêu cầu sửa “không đạt” thành “đạt”.",
    bold_pre=True,
    extra_left_cm=1.5,
)
p_nd30(
    "+ Bài 5b (trang 4): ",
    r"Xét $\Delta MID$ và $\Delta KIP$ nhưng lời giải ghi nhầm $\widehat{IMD} = \widehat{IEP} = 90^\circ$ (điểm $E$ không có trên hình) → Yêu cầu sửa thành $\widehat{IMD} = \widehat{IKP} = 90^\circ$.",
    bold_pre=True,
    extra_left_cm=1.5,
)

p_nd30("– Ma trận Đề hòa nhập – Sai số liệu 04 dòng tổng hợp cuối bảng:", "", keep_next=True)
p_nd30(
    "+ Hiện trạng: ",
    "Trong bảng đã bỏ Bài 5, Bài 6 và nâng Bài 1 (2,0đ), Bài 3 (3,0đ) nhưng 04 dòng cuối vẫn giữ số liệu cũ của Ma trận thường (NB 40%, TH 30%, VD 25%, VDC 5%, tổng 23 câu).",
    bold_pre=True,
    extra_left_cm=1.5,
)
p_nd30(
    "+ Yêu cầu sửa: ",
    "Cập nhật lại 04 dòng tổng cho khớp thực tế: Nhận biết 4,5 điểm (45%: 3,0đ TN + 1,5đ TL), Thông hiểu 2,5 điểm (25% TL), Vận dụng 3,0 điểm (30% TL), Vận dụng cao 0 điểm (0%), tổng 10,0 điểm.",
    bold_pre=True,
    extra_left_cm=1.5,
)

p_nd30("– Đề hòa nhập – Sai tiêu đề trang Đáp án (trang 3):", "", keep_next=True)
p_nd30(
    "+ Yêu cầu sửa: ",
    "Sửa dòng tiêu đề “ĐÁP ÁN ĐỀ CHÍNH THỨC TOÁN 7 CUỐI KỲ I” thành “ĐÁP ÁN ĐỀ HÒA NHẬP TOÁN 7 CUỐI KÌ I”.",
    bold_pre=True,
    extra_left_cm=1.5,
)

p_nd30("b) Lỗi chính tả, thể thức và phân trang cần hoàn thiện:", "", sb=4, keep_next=True)
p_nd30("– Đối với cả 03 tệp đề (Chính thức, Dự phòng, Hòa nhập):", "", keep_next=True)
p_nd30(
    "+ ",
    r"Đề chính thức – Bài 5a (trang 4): sửa “vì $BE$ là tia phân giác $\widehat{ABK}$” thành “vì $BE$ là tia phân giác $\widehat{ABC}$” cho khớp giả thiết đề bài;",
    bold_pre=False,
    extra_left_cm=1.5,
)
p_nd30(
    "+ ",
    "Đề dự phòng – Bài 6 (trang 2): sửa lỗi chính tả “đô dùng” thành “đồ dùng”; Đề hòa nhập – Câu 7D (trang 1): sửa “Sole trong.” thành “So le trong.” và đổi tiêu đề “ĐỀ HS HÒA NHẬP” từ màu đỏ sang màu đen;",
    bold_pre=False,
    extra_left_cm=1.5,
)
p_nd30(
    "+ ",
    "Xóa trang trắng thừa ở cuối cả 03 tệp đề, xóa dòng bảng trống thừa dưới Bài 4 và tiêu đề “Lời giải” lặp ở đầu Bài 6; điều chỉnh không để Câu 12 bị tách đôi giữa trang 1 và trang 2; bổ sung khối chữ ký Tổ chuyên môn và Giáo viên ra đề ở cuối các bản Đáp án;",
    bold_pre=False,
    extra_left_cm=1.5,
)
p_nd30(
    "+ ",
    "Ma trận Toán 7: sửa lỗi lặp từ “bằng nhau bằng nhau” ở Chủ đề 3, bổ sung tên Tổ trưởng chuyên môn (Hoàng Tấn Thiên) tại khối chữ ký; chuyển đổi định dạng 03 tệp đề từ “.doc” sang chuẩn “.docx”.",
    bold_pre=False,
    extra_left_cm=1.5,
)

# 6. KẾT LUẬN
p_nd30("3. Kết luận", "", sb=5, sa=2, keep_next=True)
p_nd30("☐ ", "Đề đủ điều kiện sử dụng.", bold_pre=False)
p_nd30("☑ ", "Đề cần chỉnh sửa các nội dung trên và kiểm tra lại trước khi sử dụng.", bold_pre=True)
p_nd30(
    "",
    "Biên bản kết thúc vào lúc ...... giờ ...... phút cùng ngày, đã được đọc lại cho các thành viên dự họp "
    "cùng nghe và thống nhất thông qua./.",
    bold_pre=False,
    sb=4,
    sa=8,
)

# 7. KHỐI CHỮ KÝ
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
add_r(s0, "(Ký, ghi rõ họ tên)\n\n\n\n", size=12, italic=True)
add_r(s0, "Hoàng Tấn Thiên", size=13, bold=True)

s1 = sig.cell(0, 1).paragraphs[0]
s1.alignment = WD_ALIGN_PARAGRAPH.CENTER
s1.paragraph_format.line_spacing = 1.15
add_r(s1, "GV THAM GIA\n", size=13, bold=True)
add_r(s1, "(Ký, ghi rõ họ tên)\n\n\n\n", size=12, italic=True)
add_r(s1, "Hoàng Xuân Ánh", size=13, bold=True)

s2 = sig.cell(0, 2).paragraphs[0]
s2.alignment = WD_ALIGN_PARAGRAPH.CENTER
s2.paragraph_format.line_spacing = 1.15
add_r(s2, "GV THAM GIA\n", size=13, bold=True)
add_r(s2, "(Ký, ghi rõ họ tên)\n\n\n\n", size=12, italic=True)
add_r(s2, "Lê Thị Bình", size=13, bold=True)

try:
    doc.save(OUT_DOCX)
except PermissionError:
    OUT_DOCX = os.path.join(OUT_DIR, 'Bien_Ban_Tham_Dinh_De_Thi_Toan_7_CKI_Lan1_OMML.docx')
    doc.save(OUT_DOCX)
print(f"[OK] Saved Toán 7 BB Lần 1: {OUT_DOCX}")

pdf_p = os.path.join(TEMP_DIR, 'BB_Toan7_Lan1.pdf')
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
print(f"Toán 7 BB Lần 1 total pages = {len(pdf)}")
for pi in range(len(pdf)):
    pdf[pi].get_pixmap(dpi=125).save(os.path.join(PNG_DIR, f'Toan7_Lan1_p{pi+1:02d}.png'))
pdf.close()
