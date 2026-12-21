# -*- coding: utf-8 -*-
import os, docx
from docx.shared import Cm, Pt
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
sec.top_margin = Cm(1.5); sec.bottom_margin = Cm(1.5)
sec.left_margin = Cm(2.2); sec.right_margin = Cm(1.6)

style = doc.styles['Normal']
style.font.name = 'Times New Roman'
style.font.size = Pt(12.5)
style.paragraph_format.line_spacing = 1.12
style.paragraph_format.space_after = Pt(2)

def set_no_borders(table):
    tblPr = table._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    ))

def add_r(p, text, size=13, bold=False, italic=False, underline=False):
    r = p.add_run(text)
    r.font.name = 'Times New Roman'
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.underline = underline
    return r

# Quốc hiệu & Tiêu ngữ (2-col borderless table chuẩn NĐ 30/2020)
hdr = doc.add_table(rows=1, cols=2)
hdr.alignment = WD_TABLE_ALIGNMENT.CENTER
set_no_borders(hdr)
hdr.columns[0].width = Cm(7.2)
hdr.columns[1].width = Cm(9.5)

pL = hdr.cell(0, 0).paragraphs[0]
pL.alignment = WD_ALIGN_PARAGRAPH.CENTER
pL.paragraph_format.space_after = Pt(2)
add_r(pL, "TRƯỜNG THCS TRẦN PHÚ\n", size=12, bold=False)
add_r(pL, "TỔ TOÁN – TIN", size=12.5, bold=True)

pR = hdr.cell(0, 1).paragraphs[0]
pR.alignment = WD_ALIGN_PARAGRAPH.CENTER
pR.paragraph_format.space_after = Pt(2)
add_r(pR, "CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\n", size=12, bold=True)
add_r(pR, "Độc lập – Tự do – Hạnh phúc", size=13, bold=True, underline=True)

# Title
pt = doc.add_paragraph()
pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
pt.paragraph_format.space_before = Pt(12)
pt.paragraph_format.space_after = Pt(3)
add_r(pt, "BIÊN BẢN THẨM ĐỊNH ĐỀ KIỂM TRA", size=14, bold=True)

psub = doc.add_paragraph()
psub.alignment = WD_ALIGN_PARAGRAPH.CENTER
psub.paragraph_format.space_after = Pt(8)
add_r(psub, "Môn: Toán     Khối: 6     Năm học: 2026 – 2027", size=13, bold=True)

def add_body(prefix, text, indent=0.0, bold_pre=True, sb=2, sa=3):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after = Pt(sa)
    if indent:
        p.paragraph_format.left_indent = Cm(indent)
    if prefix:
        add_r(p, prefix, bold=bold_pre)
    if text:
        add_r(p, text)
    return p

add_body("", "Hôm nay, lúc 17 giờ 00 phút, ngày 10 tháng 12 năm 2026, tại Phòng STEM – Trường THCS Trần Phú, Tổ Toán – Tin tiến hành thẩm định bộ đề kiểm tra (gồm: Ma trận – Bản đặc tả, Đề cương ôn tập, Đề chính thức, Đề dự phòng và Đề dành cho học sinh hòa nhập kèm Hướng dẫn chấm).", bold_pre=False)
add_body("Kỳ kiểm tra: ", "Kiểm tra đánh giá cuối Học kì I.      Thời gian làm bài: 90 phút.")
add_body("Thành phần tham dự:", "")
add_body("– Chủ trì: ", "Thầy Hoàng Tấn Thiên – Tổ trưởng chuyên môn.", indent=0.6)
add_body("– Giáo viên phản biện: ", "1. Thầy Hồ Đăng Danh;   2. Thầy Trần Sáng;   3. Cô Nguyễn Thị Thảo.", indent=0.6)
add_body("Giáo viên ra đề: ", "Cô Nguyễn Thị Thảo.")

# Section 1
add_body("1. Nội dung thẩm định", "", sb=6, sa=3)
add_body("", "Qua đối chiếu ma trận, bản đặc tả, đề cương ôn tập, đề kiểm tra (Chính thức, Dự phòng, Hòa nhập) và đáp án, hướng dẫn chấm, các thành viên thống nhất nhận xét:", bold_pre=False)

add_body("a) Sự phù hợp của đề với ma trận, bản đặc tả (nội dung, mức độ, số câu, điểm):", "", sb=4)
add_body("– ", "Ma trận và Bản đặc tả Toán 6 khớp 1–1 về nội dung, số câu, mức độ nhận thức và thang điểm (12 câu TN = 3,0 điểm; 5 bài TL = 7,0 điểm; tổng 10,0 điểm; tỉ lệ 40% NB – 30% TH – 20% VD – 10% VDC), bám sát PPCT Phụ lục 3 học kì I.", indent=0.5, bold_pre=False)
add_body("– ", "Đề chính thức và Đề dự phòng bám sát đúng khung Ma trận – Bản đặc tả từng câu/ý; số liệu và ngữ cảnh bài toán được xây dựng mới, không sao chép nguyên mẫu từ Đề cương ôn tập; câu Vận dụng cao (Bài 5) là bài toán thực tế số nguyên có độ phân hóa tốt.", indent=0.5, bold_pre=False)
add_body("– ", "Đề dành cho học sinh hòa nhập (6 câu TN × 0,5đ = 3,0 điểm; 3 bài TL = 7,0 điểm) nhẹ nhàng, vừa sức và đúng trọng tâm chương trình.", indent=0.5, bold_pre=False)

add_body("b) Tính chính xác, rõ ràng của câu hỏi; sự phù hợp với thời gian làm bài:", "", sb=4)
add_body("– ", "Phần lớn câu hỏi diễn đạt rõ nghĩa, công thức toán học soạn bằng Word Equation chuẩn xác, hình vẽ hình học (Bài 4) đúng tỉ lệ thực tế, khối lượng bài phù hợp với thời gian làm bài 90 phút.", indent=0.5, bold_pre=False)
add_body("– ", "Tuy nhiên, phát hiện 01 lỗi sai phương án nghiêm trọng ở Câu 2 Trắc nghiệm Đề dự phòng (phương án A ghi trùng lặp “-23” hai lần dẫn đến không có đáp án đúng) và một số lỗi trình bày/phân trang cần chỉnh sửa trước khi in.", indent=0.5, bold_pre=False)

add_body("c) Tính chính xác của đáp án và sự hợp lý của thang điểm:", "", sb=4)
add_body("– ", "Các phép tính tự luận và thang điểm chi tiết từng bước (0,25 điểm/ý) ở cả 3 đề nhìn chung hợp lí, tổng điểm đúng 10,0 điểm, có ghi chú chấp nhận cách giải khác đúng của học sinh.", indent=0.5, bold_pre=False)
add_body("– ", "Tuy nhiên, phát hiện 01 lỗi lệch đáp án nghiêm trọng ở Hướng dẫn chấm Bài 2c của Đề chính thức: Đề bài đã thay bằng 4 hình mới (Hình 1, Hình 2, Hình 3, Hình 4) nhưng Hướng dẫn chấm vẫn giữ đáp án cũ theo nhãn “Hình A, Hình B, Hình C, Hình D”.", indent=0.5, bold_pre=False)

# Section 2
add_body("2. Nội dung cần chỉnh sửa (ghi rõ câu/ý và yêu cầu sửa)", "", sb=6, sa=3)

add_body("a) Lỗi chuyên môn bắt buộc chỉnh sửa:", "", indent=0.3, sb=2)
add_body("– Đề chính thức – Bài 2c (trang 2) và HDC Bài 2c (trang 4): ",
         "Đề bài sử dụng 4 hình: Hình 1 (Ngôi sao 5 cánh), Hình 2 (Chong chóng 4 cánh), Hình 3 (Trái tim), Hình 4 (Bông hoa 6 cánh đều), nhưng HDC lại ghi “Hình A, Hình C, Hình D” và “Hình A, Hình B, Hình D”. Yêu cầu sửa lại HDC Bài 2c thành: Các hình có trục đối xứng là Hình 1, Hình 3, Hình 4 (0,25 điểm); Các hình có tâm đối xứng là Hình 2, Hình 4 (0,25 điểm).", indent=0.6)
add_body("– Đề dự phòng – Câu 2 Trắc nghiệm (trang 1): ",
         "Đề hỏi “Tập hợp các ước nguyên của 23 là”, bảng đáp án chọn A nhưng phương án A lại ghi “{-23;-1;1;-23}.” (lặp -23 hai lần, thiếu ước dương 23). Yêu cầu sửa phương án A thành “{-23; -1; 1; 23}.”.", indent=0.6)

add_body("b) Lỗi thể thức, trình bày và phân trang cần hoàn thiện trước khi in:", "", indent=0.3, sb=3)
add_body("– Đề chính thức: ",
         "(1) Câu 2 (trang 1): thêm dấu cách sau B., C., D. và định dạng Equation đồng bộ; (2) Co nhẹ khoảng cách để gói gọn phần đề trong đúng 2 trang A4 (hiện bị rớt 4 dòng cuối của Bài 5 sang trang 3); (3) Bổ sung họ tên giáo viên ra đề tại khối chữ ký trang 5 và căn đều hàng ký duyệt.", indent=0.6)
add_body("– Đề dự phòng: ",
         "(1) Câu 2 (trang 1): thêm dấu cách sau “Câu 2.” và sau B., C., D.; (2) Co gọn phần đề vào 2 trang A4 và xóa trang trắng thừa ở cuối file (trang 6); (3) Bổ sung họ tên giáo viên ra đề tại khối chữ ký trang 5.", indent=0.6)
add_body("– Đề dành cho học sinh hòa nhập: ",
         "(1) Kéo dòng “————— HẾT —————” về cuối trang 1 (hiện bị đẩy lên đầu trang 2 phía trên tiêu đề Hướng dẫn chấm); (2) Bỏ đường viền đen của bảng chứa Bài 3 (trang 1) cho đồng bộ thẩm mĩ; (3) Xóa trang trắng thừa ở cuối file (trang 3) và bổ sung họ tên giáo viên ra đề.", indent=0.6)

# Section 3
add_body("3. Kết luận", "", sb=6, sa=3)
add_body("☐ ", "Đề đủ điều kiện sử dụng.", indent=0.5, bold_pre=False)
add_body("☑ ", "Đề cần chỉnh sửa các nội dung trên và kiểm tra lại trước khi sử dụng.", indent=0.5, bold_pre=True)

add_body("", "Biên bản kết thúc lúc ...... giờ ...... phút cùng ngày, được các thành viên dự họp thống nhất thông qua.", bold_pre=False, sb=6, sa=10)

# Signature Table (exact 3 columns matching template!)
sig = doc.add_table(rows=1, cols=3)
sig.alignment = WD_TABLE_ALIGNMENT.CENTER
set_no_borders(sig)
sig.columns[0].width = Cm(5.6)
sig.columns[1].width = Cm(5.5)
sig.columns[2].width = Cm(5.6)

s0 = sig.cell(0, 0).paragraphs[0]; s0.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_r(s0, "CHỦ TRÌ\n", bold=True)
add_r(s0, "(Ký, ghi rõ họ tên)\n\n\n\n", size=11.5, italic=True)
add_r(s0, "Hoàng Tấn Thiên", bold=True)

s1 = sig.cell(0, 1).paragraphs[0]; s1.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_r(s1, "THƯ KÝ\n", bold=True)
add_r(s1, "(Ký, ghi rõ họ tên)\n\n\n\n", size=11.5, italic=True)
add_r(s1, "....................................", italic=True)

s2 = sig.cell(0, 2).paragraphs[0]; s2.alignment = WD_ALIGN_PARAGRAPH.CENTER
add_r(s2, "GIÁO VIÊN RA ĐỀ\n", bold=True)
add_r(s2, "(Ký, ghi rõ họ tên)\n\n\n\n", size=11.5, italic=True)
add_r(s2, "Nguyễn Thị Thảo", bold=True)

doc.save(OUT_DOCX)
print("Saved Biên bản:", OUT_DOCX)

# Render to PNG for quick visual verification
pdf_p = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\Bien_Ban_Toan6.pdf')
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False; word.DisplayAlerts = 0
try:
    d = word.Documents.Open(OUT_DOCX, ReadOnly=True)
    d.ExportAsFixedFormat(pdf_p, 17)
    d.Close(False)
finally:
    word.Quit()

pdf = pymupdf.open(pdf_p)
print(f"Biên bản total pages = {len(pdf)}")
for pi in range(len(pdf)):
    out_png = os.path.abspath(rf'TROLYTHIEN\TEMP\09.12\png\BB_p{pi+1:02d}.png')
    pdf[pi].get_pixmap(dpi=130).save(out_png)
pdf.close()
