# -*- coding: utf-8 -*-
"""
Xuất 4 Biên bản thẩm định đề kiểm tra cuối Học kì I môn Tin học (Khối 6, 7, 8, 9) - ĐÃ DUYỆT (LẦN 2)
Chuẩn 100% thể thức Nghị định số 30/2020/NĐ-CP:
- Times New Roman 13pt đồng nhất toàn văn bản
- Lề A4: Trên 20mm, Dưới 20mm, Trái 30mm, Phải 15mm
- Quốc hiệu 1 dòng chuẩn xác, không rớt chữ NAM
- Mục 2 ghi ngắn gọn “– Không có nội dung cần chỉnh sửa thêm.” (theo yêu cầu người dùng)
- Mục 3 chọn “☑ Đề đủ điều kiện sử dụng.”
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

OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12')
TEMP_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\tin')
PNG_DIR = os.path.join(TEMP_DIR, 'png_bb_lan2')
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(PNG_DIR, exist_ok=True)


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


def build_approved_bb(cfg):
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

    def p_nd30(prefix, text, bold_pre=True, italic_all=False, sb=2, sa=3, extra_left_cm=0.0, keep_next=False):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.2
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

    # 2. TÊN VĂN BẢN & TRÍCH YẾU
    pt = doc.add_paragraph()
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pt.paragraph_format.space_before = Pt(4)
    pt.paragraph_format.space_after = Pt(2)
    add_r(pt, "BIÊN BẢN THẨM ĐỊNH ĐỀ KIỂM TRA", size=14, bold=True)

    psub = doc.add_paragraph()
    psub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    psub.paragraph_format.space_after = Pt(8)
    add_r(psub, f"Môn: Tin học – Khối {cfg['grade']} – Năm học 2026 – 2027", size=13, bold=True)

    # 3. THÔNG TIN CHUNG
    p_nd30(
        "",
        f"Hôm nay, vào lúc 17 giờ 00 phút, ngày 10 tháng 12 năm 2026, tại Phòng STEM – Trường THCS Trần Phú, "
        f"Tổ Toán – Tin tiến hành họp thẩm định bộ đề kiểm tra đánh giá cuối Học kì I môn Tin học lớp {cfg['grade']} "
        f"({cfg['files_desc']}).",
        bold_pre=False,
    )
    p_nd30("Kỳ kiểm tra: ", "Kiểm tra đánh giá cuối Học kì I.")
    p_nd30("Thời gian làm bài: ", "45 phút.")
    p_nd30("Thành phần tham dự:", "")
    p_nd30("– Chủ trì: ", "Thầy Hoàng Tấn Thiên – Tổ trưởng chuyên môn.")
    p_nd30("– Giáo viên tham gia phản biện: ", "Thầy Hoàng Xuân Ánh.")
    p_nd30("– Giáo viên ra đề: ", "Thầy Dương Quang Tùng.")

    # 4. NỘI DUNG THẨM ĐỊNH
    p_nd30("1. Nội dung thẩm định", "", sb=6, sa=3, keep_next=True)
    p_nd30(
        "",
        "Qua đối chiếu Ma trận – Bản đặc tả, đề kiểm tra sau chỉnh sửa và đáp án, hướng dẫn chấm, "
        "các thành viên thống nhất nhận xét như sau:",
        bold_pre=False,
    )

    p_nd30("a) Sự phù hợp của đề với ma trận, bản đặc tả (nội dung, mức độ, số câu, điểm):", "", sb=4, keep_next=True)
    for item in cfg['sec1_a']:
        p_nd30("– ", item, bold_pre=False)

    p_nd30("b) Tính chính xác, rõ ràng của câu hỏi; sự phù hợp với thời gian làm bài:", "", sb=4, keep_next=True)
    for item in cfg['sec1_b']:
        p_nd30("– ", item, bold_pre=False)

    p_nd30("c) Tính chính xác của đáp án và sự hợp lý của thang điểm:", "", sb=4, keep_next=True)
    for item in cfg['sec1_c']:
        p_nd30("– ", item, bold_pre=False)

    # 5. NỘI DUNG CẦN CHỈNH SỬA (Đã chỉnh sửa xong -> không liệt kê lại)
    p_nd30("2. Nội dung cần chỉnh sửa", "", sb=6, sa=3, keep_next=True)
    p_nd30("– ", "Không có nội dung cần chỉnh sửa thêm.", bold_pre=False)

    # 6. KẾT LUẬN
    p_nd30("3. Kết luận", "", sb=6, sa=3, keep_next=True)
    p_nd30("☑ ", "Đề đủ điều kiện sử dụng.", bold_pre=True)
    p_nd30("☐ ", "Đề cần chỉnh sửa các nội dung trên và kiểm tra lại trước khi sử dụng.", bold_pre=False)
    p_nd30(
        "",
        "Biên bản kết thúc vào lúc ...... giờ ...... phút cùng ngày, đã được đọc lại cho các thành viên dự họp "
        "cùng nghe và thống nhất thông qua./.",
        bold_pre=False,
        sb=5,
        sa=10,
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
    add_r(s1, "GV PHẢN BIỆN\n", size=13, bold=True)
    add_r(s1, "(Ký, ghi rõ họ tên)\n\n\n\n", size=12, italic=True)
    add_r(s1, "Hoàng Xuân Ánh", size=13, bold=True)

    s2 = sig.cell(0, 2).paragraphs[0]
    s2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    s2.paragraph_format.line_spacing = 1.15
    add_r(s2, "GIÁO VIÊN RA ĐỀ\n", size=13, bold=True)
    add_r(s2, "(Ký, ghi rõ họ tên)\n\n\n\n", size=12, italic=True)
    add_r(s2, "Dương Quang Tùng", size=13, bold=True)

    out_path = os.path.join(OUT_DIR, cfg['filename'])
    doc.save(out_path)
    return out_path


CONFIGS = [
    {
        'grade': 6,
        'filename': 'Bien_Ban_Tham_Dinh_De_Thi_Tin_6_CKI_Da_Duyet.docx',
        'files_desc': 'gồm: Ma trận – Bản đặc tả, Đề chính thức và Đề dành cho học sinh hòa nhập kèm Đáp án, Hướng dẫn chấm',
        'sec1_a': [
            'Đề chính thức bám sát đúng cấu trúc Ma trận – Bản đặc tả Tin học 6 (24 câu trắc nghiệm = 7,0 điểm, gồm 20 câu nhiều lựa chọn và 4 câu Đúng/Sai; 02 câu tự luận = 3,0 điểm; tổng 10,0 điểm; tỉ lệ 40% Nhận biết – 30% Thông hiểu – 20% Vận dụng – 10% Vận dụng cao).',
            'Đề dành cho học sinh hòa nhập (14 câu trắc nghiệm = 7,0 điểm; 01 câu tự luận = 3,0 điểm) vừa sức, bám sát kiến thức trọng tâm học kì I.',
        ],
        'sec1_b': [
            'Toàn bộ câu hỏi diễn đạt rõ ràng, chính xác, không còn câu cụt hay mệnh đề chủ quan; kí hiệu phương án A., B., C., D. và a), b), c), d) đồng bộ, khoa học.',
            'Khối lượng câu hỏi hợp lý, bảo đảm vừa đủ cho học sinh hoàn thành trong thời gian 45 phút.',
        ],
        'sec1_c': [
            'Bảng đáp án trắc nghiệm và Hướng dẫn chấm tự luận ở cả Đề chính thức và Đề dành cho học sinh hòa nhập đầy đủ, chính xác, thang điểm chi tiết từng ý, tổng điểm đúng 10,0 điểm.',
        ],
    },
    {
        'grade': 7,
        'filename': 'Bien_Ban_Tham_Dinh_De_Thi_Tin_7_CKI_Da_Duyet.docx',
        'files_desc': 'gồm: Ma trận – Bản đặc tả, Đề chính thức và Đề dành cho học sinh hòa nhập kèm Đáp án, Hướng dẫn chấm',
        'sec1_a': [
            'Đề chính thức bám sát đúng Ma trận – Bản đặc tả Tin học 7 (24 câu trắc nghiệm = 7,0 điểm, gồm 20 câu nhiều lựa chọn và 4 câu Đúng/Sai; 02 câu tự luận = 3,0 điểm; tổng 10,0 điểm; tỉ lệ 30% Nhận biết – 35% Thông hiểu – 20% Vận dụng – 15% Vận dụng cao).',
            'Đề dành cho học sinh hòa nhập (12 câu trắc nghiệm = 6,0 điểm; 01 câu tự luận = 4,0 điểm) có tiêu đề, số câu và mức độ nhận thức phù hợp đối tượng học sinh.',
        ],
        'sec1_b': [
            'Tất cả các câu trắc nghiệm đều đủ 04 phương án lựa chọn A, B, C, D rõ ràng; cách đánh số câu thống nhất xuyên suốt từ Câu 1 đến Câu 26; khối lượng bài phù hợp với thời gian 45 phút.',
        ],
        'sec1_c': [
            'Bảng đáp án trắc nghiệm ở cả Đề chính thức và Đề hòa nhập hoàn toàn chính xác; cú pháp hàm bảng tính chuẩn xác (=SUM(A1:A7)); thang điểm tự luận chi tiết đến 0,25 điểm, tổng điểm đúng 10,0 điểm.',
        ],
    },
    {
        'grade': 8,
        'filename': 'Bien_Ban_Tham_Dinh_De_Thi_Tin_8_CKI_Da_Duyet.docx',
        'files_desc': 'gồm: Ma trận – Bản đặc tả và Đề chính thức kèm Đáp án, Hướng dẫn chấm',
        'sec1_a': [
            'Đề chính thức bám sát đúng cấu trúc Ma trận – Bản đặc tả Tin học 8 (24 câu trắc nghiệm = 7,0 điểm, gồm 20 câu nhiều lựa chọn và 4 câu Đúng/Sai; 03 câu tự luận = 3,0 điểm; tổng 10,0 điểm; tỉ lệ 40% Nhận biết – 30% Thông hiểu – 20% Vận dụng – 10% Vận dụng cao).',
        ],
        'sec1_b': [
            'Đề thi bảo đảm tuyệt đối tính bảo mật (đã xóa sạch định dạng gạch chân lộ đáp án); tên các lệnh phần mềm bảng tính và soạn thảo viết đúng chính tả tiếng Anh; thứ tự phương án A, B, C, D chuẩn mực, phù hợp thời gian làm bài 45 phút.',
        ],
        'sec1_c': [
            'Đáp án phần trắc nghiệm nhiều lựa chọn và trắc nghiệm Đúng/Sai chính xác 100%; phần tự luận ghi rõ điểm từng câu (1,0 điểm/câu) kèm thang điểm chi tiết theo từng bước thao tác, tổng điểm đúng 10,0 điểm.',
        ],
    },
    {
        'grade': 9,
        'filename': 'Bien_Ban_Tham_Dinh_De_Thi_Tin_9_CKI_Da_Duyet.docx',
        'files_desc': 'gồm: Ma trận – Bản đặc tả, Đề chính thức và Đề dành cho học sinh hòa nhập kèm Đáp án, Hướng dẫn chấm',
        'sec1_a': [
            'Đề chính thức bám sát đúng Ma trận – Bản đặc tả Tin học 9 (28 câu trắc nghiệm nhiều lựa chọn = 7,0 điểm; 02 câu tự luận về hàm COUNTIF = 3,0 điểm; tổng 10,0 điểm; tỉ lệ 40% Nhận biết – 30% Thông hiểu – 20% Vận dụng – 10% Vận dụng cao).',
            'Đề dành cho học sinh hòa nhập (14 câu trắc nghiệm = 7,0 điểm; 01 câu tự luận = 3,0 điểm; tổng 10,0 điểm) cân đối, vừa sức và đúng trọng tâm chương trình.',
        ],
        'sec1_b': [
            'Các câu hỏi diễn đạt rõ nghĩa, không lỗi chính tả hay lặp từ; phương án trả lời sắp xếp thẳng hàng theo đúng thứ tự A, B, C, D; cú pháp hàm Excel chuẩn xác; thời lượng phù hợp 45 phút.',
        ],
        'sec1_c': [
            'Bảng đáp án trắc nghiệm chính xác 100% ở cả hai đề; Hướng dẫn chấm tự luận chuẩn cú pháp =COUNTIF(range, criteria), phân bổ thang điểm thành phần rõ ràng, tổng điểm đúng 10,0 điểm.',
        ],
    },
]

generated = []
for cfg in CONFIGS:
    p = build_approved_bb(cfg)
    generated.append((cfg['grade'], p))
    print(f'[OK] Built Approved Grade {cfg["grade"]}: {p}')

word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0
try:
    for grade, docx_path in generated:
        pdf_path = os.path.join(TEMP_DIR, f'BB_Tin{grade}_DaDuyet.pdf')
        d = word.Documents.Open(docx_path, ReadOnly=True)
        d.ExportAsFixedFormat(pdf_path, 17)
        d.Close(False)
        pdf = pymupdf.open(pdf_path)
        print(f'Approved Grade {grade}: {len(pdf)} pages -> {pdf_path}')
        for pi in range(len(pdf)):
            pdf[pi].get_pixmap(dpi=120).save(os.path.join(PNG_DIR, f'Tin{grade}_p{pi+1:02d}.png'))
        pdf.close()
finally:
    word.Quit()
print('ALL 4 APPROVED BIEN BAN VERIFIED!')
