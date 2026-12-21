# -*- coding: utf-8 -*-
"""
Biên bản thẩm định đề kiểm tra Toán 6 (Cuối HKI 2026-2027)
Chuẩn 100% thể thức Nghị định số 30/2020/NĐ-CP:
- Times New Roman, 13pt đồng nhất toàn văn bản
- Lề A4: Trên 20mm, Dưới 20mm, Trái 30mm, Phải 15mm
- Thụt đầu dòng 1,27 cm (0.5 inch) cho mọi đoạn/mục
- Dãn dòng 1.2, căn đều hai bên (JUSTIFY)
- Tách ý xuống dòng mạch lạc, KHÔNG viết dồn tràn lan
"""
import os, docx
from docx.shared import Cm, Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import win32com.client, pymupdf

OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_DOCX = os.path.join(OUT_DIR, 'Bien_Ban_Tham_Dinh_De_Thi_Toan_6_CKI_2026_2027.docx')

doc = docx.Document()
sec = doc.sections[0]
sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
# Lề chuẩn NĐ 30/2020/NĐ-CP: Trên 20mm, Dưới 20mm, Trái 30mm, Phải 15mm
sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(2.0)
sec.left_margin = Cm(3.0); sec.right_margin = Cm(1.5)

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

# 1. QUỐC HIỆU & TIÊU NGỮ CHUẨN NĐ 30/2020/NĐ-CP (Bảng 2 cột không viền, tổng ngang = 16,5 cm)
hdr = doc.add_table(rows=1, cols=2)
hdr.alignment = WD_TABLE_ALIGNMENT.CENTER
set_no_borders(hdr)
prevent_row_split(hdr.rows[0])
hdr.columns[0].width = Cm(5.9)
hdr.columns[1].width = Cm(10.6)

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
add_r(pt, "BIÊN BẢN THẨM ĐỊNH ĐỀ KIỂM TRA", size=14, bold=True)

psub = doc.add_paragraph()
psub.alignment = WD_ALIGN_PARAGRAPH.CENTER
psub.paragraph_format.space_after = Pt(8)
add_r(psub, "Môn: Toán – Khối 6 – Năm học 2026 – 2027", size=13, bold=True)

# Helper đoạn văn chuẩn NĐ 30: Times New Roman 13pt, thụt đầu dòng 1,27 cm, dãn dòng 1.2, căn đều 2 bên
def p_nd30(prefix, text, bold_pre=True, italic_all=False, sb=2, sa=3, extra_left_cm=0.0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after = Pt(sa)
    if extra_left_cm > 0:
        p.paragraph_format.left_indent = Cm(extra_left_cm)
        p.paragraph_format.first_line_indent = Cm(0)
    else:
        p.paragraph_format.first_line_indent = Inches(0.5)  # 1,27 cm chuẩn NĐ 30
    if prefix:
        add_r(p, prefix, size=13, bold=bold_pre, italic=italic_all)
    if text:
        add_r(p, text, size=13, bold=False, italic=italic_all)
    return p

# 3. PHẦN THÔNG TIN CHUNG (xuống dòng rõ ràng từng mục!)
p_nd30("", "Hôm nay, vào lúc 17 giờ 00 phút, ngày 10 tháng 12 năm 2026, tại Phòng STEM – Trường THCS Trần Phú, Tổ Toán – Tin tiến hành họp thẩm định bộ đề kiểm tra đánh giá cuối Học kì I môn Toán lớp 6 (gồm: Ma trận – Bản đặc tả, Đề cương ôn tập, Đề chính thức, Đề dự phòng và Đề dành cho học sinh hòa nhập kèm Hướng dẫn chấm).", bold_pre=False)
p_nd30("Kỳ kiểm tra: ", "Kiểm tra đánh giá cuối Học kì I.")
p_nd30("Thời gian làm bài: ", "90 phút.")
p_nd30("Thành phần tham dự:", "")
p_nd30("– Chủ trì: ", "Thầy Hoàng Tấn Thiên – Tổ trưởng chuyên môn.")
p_nd30("– Giáo viên phản biện:", "")
p_nd30("+ ", "Thầy Hồ Đăng Danh;", bold_pre=False, extra_left_cm=1.8)
p_nd30("+ ", "Thầy Trần Sáng;", bold_pre=False, extra_left_cm=1.8)
p_nd30("+ ", "Cô Nguyễn Thị Thảo.", bold_pre=False, extra_left_cm=1.8)
p_nd30("Giáo viên ra đề: ", "Cô Nguyễn Thị Thảo.")

# 4. NỘI DUNG THẨM ĐỊNH
p_nd30("1. Nội dung thẩm định", "", sb=6, sa=3)
p_nd30("", "Qua đối chiếu ma trận, bản đặc tả, đề cương ôn tập, đề kiểm tra (Chính thức, Dự phòng, Hòa nhập) và đáp án, hướng dẫn chấm, các thành viên thống nhất nhận xét như sau:", bold_pre=False)

p_nd30("a) Sự phù hợp của đề với ma trận, bản đặc tả (nội dung, mức độ, số câu, điểm):", "", sb=4)
p_nd30("– ", "Ma trận và Bản đặc tả Toán 6 khớp 1–1 về nội dung, số câu, mức độ nhận thức và thang điểm (12 câu trắc nghiệm = 3,0 điểm; 5 bài tự luận = 7,0 điểm; tổng 10,0 điểm; tỉ lệ 40% Nhận biết – 30% Thông hiểu – 20% Vận dụng – 10% Vận dụng cao), bám sát Phụ lục 3 học kì I.", bold_pre=False)
p_nd30("– ", "Đề chính thức và Đề dự phòng bám sát đúng khung Ma trận – Bản đặc tả từng câu/ý; số liệu và ngữ cảnh bài toán được xây dựng mới, không sao chép nguyên mẫu từ Đề cương ôn tập; câu Vận dụng cao (Bài 5) là bài toán thực tế số nguyên có độ phân hóa tốt.", bold_pre=False)
p_nd30("– ", "Đề dành cho học sinh hòa nhập (6 câu trắc nghiệm = 3,0 điểm; 3 bài tự luận = 7,0 điểm) nhẹ nhàng, vừa sức và đúng trọng tâm chương trình.", bold_pre=False)

p_nd30("b) Tính chính xác, rõ ràng của câu hỏi; sự phù hợp với thời gian làm bài:", "", sb=4)
p_nd30("– ", "Phần lớn câu hỏi diễn đạt rõ nghĩa, công thức soạn bằng Word Equation chuẩn xác, hình vẽ hình học (Bài 4) đúng tỉ lệ thực tế, khối lượng bài phù hợp với thời gian làm bài 90 phút.", bold_pre=False)
p_nd30("– ", "Phát hiện 01 lỗi chuyên môn nghiêm trọng tại Câu 2 Trắc nghiệm Đề dự phòng (phương án A ghi trùng lặp “-23” hai lần dẫn đến không có đáp án đúng) và một số lỗi trình bày, phân trang cần hoàn thiện trước khi in.", bold_pre=False)

p_nd30("c) Tính chính xác của đáp án và sự hợp lý của thang điểm:", "", sb=4)
p_nd30("– ", "Các phép tính tự luận và thang điểm chi tiết từng bước (0,25 điểm/ý) ở cả 3 đề hợp lí, tổng điểm đúng 10,0 điểm, có ghi chú chấp nhận cách giải khác đúng của học sinh.", bold_pre=False)
p_nd30("– ", "Phát hiện 01 lỗi lệch đáp án nghiêm trọng tại Hướng dẫn chấm Bài 2c của Đề chính thức: Đề bài đã thay bằng 4 hình mới (Hình 1, Hình 2, Hình 3, Hình 4) nhưng Hướng dẫn chấm vẫn giữ đáp án cũ theo nhãn “Hình A, Hình B, Hình C, Hình D”.", bold_pre=False)

# 5. NỘI DUNG CẦN CHỈNH SỬA (Tách từng dòng mạch lạc, tuyệt đối không viết tràn lan!)
p_nd30("2. Nội dung cần chỉnh sửa (ghi rõ câu/ý và yêu cầu sửa)", "", sb=6, sa=3)

p_nd30("a) Lỗi chuyên môn bắt buộc chỉnh sửa:", "", sb=3)
p_nd30("– Đề chính thức – Bài 2c (trang 2) và Hướng dẫn chấm Bài 2c (trang 4):", "")
p_nd30("+ Hiện trạng: ", "Đề bài sử dụng 4 hình gồm Hình 1 (Ngôi sao 5 cánh), Hình 2 (Chong chóng 4 cánh), Hình 3 (Trái tim), Hình 4 (Bông hoa 6 cánh đều), nhưng Hướng dẫn chấm lại ghi “Hình A, Hình C, Hình D” và “Hình A, Hình B, Hình D”.", bold_pre=True, extra_left_cm=1.5)
p_nd30("+ Yêu cầu sửa: ", "Cập nhật Hướng dẫn chấm Bài 2c thành: Các hình có trục đối xứng là Hình 1, Hình 3, Hình 4 (0,25 điểm); các hình có tâm đối xứng là Hình 2, Hình 4 (0,25 điểm).", bold_pre=True, extra_left_cm=1.5)

p_nd30("– Đề dự phòng – Câu 2 Trắc nghiệm (trang 1):", "")
p_nd30("+ Hiện trạng: ", "Đề hỏi “Tập hợp các ước nguyên của 23 là”, bảng đáp án chọn A nhưng phương án A lại ghi “{-23;-1;1;-23}.” (lặp số -23 hai lần, thiếu ước dương 23).", bold_pre=True, extra_left_cm=1.5)
p_nd30("+ Yêu cầu sửa: ", "Sửa phương án A thành “{-23; -1; 1; 23}.”.", bold_pre=True, extra_left_cm=1.5)

p_nd30("b) Lỗi thể thức, trình bày và phân trang cần hoàn thiện:", "", sb=4)
p_nd30("– Đối với Đề chính thức:", "")
p_nd30("+ ", "Câu 2 (trang 1): bổ sung khoảng trắng sau chữ cái phương án B., C., D.;", bold_pre=False, extra_left_cm=1.5)
p_nd30("+ ", "Phân trang (trang 2–3): co nhẹ khoảng cách để gói gọn phần đề trong đúng 2 trang A4 (tránh rớt 4 dòng cuối của Bài 5 sang trang 3);", bold_pre=False, extra_left_cm=1.5)
p_nd30("+ ", "Khối chữ ký (trang 5): bổ sung họ tên giáo viên ra đề dưới mục “GIÁO VIÊN”.", bold_pre=False, extra_left_cm=1.5)

p_nd30("– Đối với Đề dự phòng:", "")
p_nd30("+ ", "Câu 2 (trang 1): bổ sung khoảng trắng sau “Câu 2.” và sau B., C., D.;", bold_pre=False, extra_left_cm=1.5)
p_nd30("+ ", "Phân trang: co gọn phần đề vào đúng 2 trang A4 và xóa trang trắng thừa ở cuối văn bản (trang 6);", bold_pre=False, extra_left_cm=1.5)
p_nd30("+ ", "Khối chữ ký (trang 5): bổ sung họ tên giáo viên ra đề dưới mục “GIÁO VIÊN”.", bold_pre=False, extra_left_cm=1.5)

p_nd30("– Đối với Đề dành cho học sinh hòa nhập:", "")
p_nd30("+ ", "Kéo dòng “————— HẾT —————” về cuối trang 1 (tránh bị đẩy lên đầu trang 2 phía trên tiêu đề Hướng dẫn chấm);", bold_pre=False, extra_left_cm=1.5)
p_nd30("+ ", "Bỏ đường viền đen bao quanh bảng Bài 3 (trang 1) cho đồng bộ thẩm mĩ;", bold_pre=False, extra_left_cm=1.5)
p_nd30("+ ", "Xóa trang trắng thừa ở cuối văn bản (trang 3) và bổ sung họ tên giáo viên ra đề.", bold_pre=False, extra_left_cm=1.5)

# 6. KẾT LUẬN
p_nd30("3. Kết luận", "", sb=6, sa=3)
p_nd30("☐ ", "Đề đủ điều kiện sử dụng.", bold_pre=False)
p_nd30("☑ ", "Đề cần chỉnh sửa các nội dung trên và kiểm tra lại trước khi sử dụng.", bold_pre=True)
p_nd30("", "Biên bản kết thúc vào lúc ...... giờ ...... phút cùng ngày, đã được đọc lại cho các thành viên dự họp cùng nghe và thống nhất thông qua./.", bold_pre=False, sb=5, sa=10)

# 7. KHỐI CHỮ KÝ (Không viền, chống xé dòng cantSplit)
sig = doc.add_table(rows=1, cols=3)
sig.alignment = WD_TABLE_ALIGNMENT.CENTER
set_no_borders(sig)
prevent_row_split(sig.rows[0])
sig.columns[0].width = Cm(5.5)
sig.columns[1].width = Cm(5.5)
sig.columns[2].width = Cm(5.5)

s0 = sig.cell(0, 0).paragraphs[0]; s0.alignment = WD_ALIGN_PARAGRAPH.CENTER; s0.paragraph_format.line_spacing = 1.15
add_r(s0, "CHỦ TRÌ\n", size=13, bold=True)
add_r(s0, "(Ký, ghi rõ họ tên)\n\n\n\n", size=12, italic=True)
add_r(s0, "Hoàng Tấn Thiên", size=13, bold=True)

s1 = sig.cell(0, 1).paragraphs[0]; s1.alignment = WD_ALIGN_PARAGRAPH.CENTER; s1.paragraph_format.line_spacing = 1.15
add_r(s1, "THƯ KÝ\n", size=13, bold=True)
add_r(s1, "(Ký, ghi rõ họ tên)\n\n\n\n", size=12, italic=True)
add_r(s1, "................................", size=13, italic=True)

s2 = sig.cell(0, 2).paragraphs[0]; s2.alignment = WD_ALIGN_PARAGRAPH.CENTER; s2.paragraph_format.line_spacing = 1.15
add_r(s2, "GIÁO VIÊN RA ĐỀ\n", size=13, bold=True)
add_r(s2, "(Ký, ghi rõ họ tên)\n\n\n\n", size=12, italic=True)
add_r(s2, "Nguyễn Thị Thảo", size=13, bold=True)

doc.save(OUT_DOCX)
print("Saved NĐ 30 Biên bản:", OUT_DOCX)

# Export PDF -> PNG to verify NĐ 30 layout visually!
pdf_p = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\Bien_Ban_ND30.pdf')
png_dir = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\png_fixed')
os.makedirs(png_dir, exist_ok=True)
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False; word.DisplayAlerts = 0
try:
    d = word.Documents.Open(OUT_DOCX, ReadOnly=True)
    d.ExportAsFixedFormat(pdf_p, 17)
    d.Close(False)
finally:
    word.Quit()

pdf = pymupdf.open(pdf_p)
print(f"Biên bản NĐ 30 total pages = {len(pdf)}")
for pi in range(len(pdf)):
    pdf[pi].get_pixmap(dpi=125).save(os.path.join(png_dir, f"BB_ND30_p{pi+1:02d}.png"))
pdf.close()
