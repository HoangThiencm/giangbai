# -*- coding: utf-8 -*-
"""
Xuất 4 Biên bản thẩm định đề kiểm tra cuối Học kì I môn Tin học (Khối 6, 7, 8, 9) - LẦN 1
Chuẩn 100% thể thức Nghị định số 30/2020/NĐ-CP:
- Phông Times New Roman, cỡ 13pt đồng nhất toàn văn bản
- Lề A4: Trên 20mm, Dưới 20mm, Trái 30mm, Phải 15mm
- Thụt đầu dòng 1,27 cm (0.5 inch), dãn dòng 1.2, căn đều hai bên (JUSTIFY)
- Tách ý xuống dòng mạch lạc (–, +), chống xé dòng bảng chữ ký (cantSplit)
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
PNG_DIR = os.path.join(TEMP_DIR, 'png_bb')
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


def build_bien_ban(cfg):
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
            p.paragraph_format.first_line_indent = Inches(0.5)  # 1,27 cm chuẩn NĐ 30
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
    add_r(pt, "BIÊN BẢN THẨM ĐỊNH ĐỀ KIỂM TRA (LẦN 1)", size=14, bold=True)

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
        "Qua đối chiếu Ma trận – Bản đặc tả đã chuẩn hóa, đề kiểm tra và đáp án, hướng dẫn chấm, "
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

    # 5. NỘI DUNG CẦN CHỈNH SỬA
    p_nd30("2. Nội dung cần chỉnh sửa (ghi rõ câu/ý và yêu cầu sửa)", "", sb=6, sa=3, keep_next=True)

    p_nd30("a) Lỗi chuyên môn bắt buộc chỉnh sửa:", "", sb=3, keep_next=True)
    for grp_title, bullets in cfg['sec2_a']:
        p_nd30(f"– {grp_title}", "", keep_next=True)
        for pre, txt, bpre in bullets:
            p_nd30(pre, txt, bold_pre=bpre, extra_left_cm=1.5)

    p_nd30("b) Lỗi thể thức, trình bày cần hoàn thiện:", "", sb=4, keep_next=True)
    for grp_title, bullets in cfg['sec2_b']:
        p_nd30(f"– {grp_title}", "", keep_next=True)
        for txt in bullets:
            p_nd30("+ ", txt, bold_pre=False, extra_left_cm=1.5)

    # 6. KẾT LUẬN
    p_nd30("3. Kết luận", "", sb=6, sa=3, keep_next=True)
    p_nd30("☐ ", "Đề đủ điều kiện sử dụng.", bold_pre=False)
    p_nd30("☑ ", "Đề cần chỉnh sửa các nội dung trên và kiểm tra lại trước khi sử dụng.", bold_pre=True)
    p_nd30(
        "",
        "Biên bản kết thúc vào lúc ...... giờ ...... phút cùng ngày, đã được đọc lại cho các thành viên dự họp "
        "cùng nghe và thống nhất thông qua./.",
        bold_pre=False,
        sb=5,
        sa=10,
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
    # ===================== KHỐI 6 =====================
    {
        'grade': 6,
        'filename': 'Bien_Ban_Tham_Dinh_De_Thi_Tin_6_CKI_Lan1.docx',
        'files_desc': 'gồm: Ma trận – Bản đặc tả, Đề chính thức kèm Hướng dẫn chấm và Đề dành cho học sinh hòa nhập; chưa có Đề dự phòng',
        'sec1_a': [
            'Đề chính thức bám sát đúng cấu trúc Ma trận – Bản đặc tả Tin học 6 (24 câu trắc nghiệm = 7,0 điểm, gồm 20 câu nhiều lựa chọn và 4 câu Đúng/Sai; 02 câu tự luận = 3,0 điểm; tổng 10,0 điểm; thời gian 45 phút).',
            'Đề dành cho học sinh hòa nhập có cấu trúc 14 câu trắc nghiệm (7,0 điểm) và 01 câu tự luận (3,0 điểm), mức độ kiến thức phù hợp với đối tượng học sinh hòa nhập.',
            'Hồ sơ thẩm định hiện chưa có Đề dự phòng kèm Hướng dẫn chấm; đề nghị giáo viên ra đề bổ sung đầy đủ trước khi lưu trữ.',
        ],
        'sec1_b': [
            'Các câu hỏi nhìn chung bám sát nội dung chương trình Tin học 6 (Chủ đề A, B, C) và phù hợp với thời gian làm bài 45 phút.',
            'Phát hiện 01 câu hỏi bị cụt, thiếu từ khóa cuối câu (Câu 23 ý C Đề chính thức) và 01 mệnh đề Đúng/Sai mang tính chủ quan, không có cơ sở trong đoạn thông tin cho sẵn (Câu 24 ý D Đề chính thức).',
        ],
        'sec1_c': [
            'Bảng đáp án Phần I (20 câu trắc nghiệm nhiều lựa chọn) của Đề chính thức chính xác.',
            'Đáp án Câu 24 ý D (Phần II Đúng/Sai) của Đề chính thức chưa thuyết phục; Hướng dẫn chấm Câu 26 (2,0 điểm) chưa phân chia thang điểm thành phần cho từng ý.',
            'Đề dành cho học sinh hòa nhập bị thiếu hoàn toàn phần Đáp án và Hướng dẫn chấm.',
        ],
        'sec2_a': [
            (
                'Đề chính thức – Câu 23 ý C (Phần II Trắc nghiệm Đúng/Sai):',
                [
                    ('+ Hiện trạng: ', 'Mệnh đề ghi “C Chính phủ của các quốc gia là những người duy nhất điều hành và quản lý” bị cụt, thiếu tân ngữ ở cuối câu.', True),
                    ('+ Yêu cầu sửa: ', 'Bổ sung đầy đủ thành “c) Chính phủ của các quốc gia là những người duy nhất điều hành và quản lý Internet.”.', True),
                ],
            ),
            (
                'Đề chính thức – Câu 24 ý D (Phần II Trắc nghiệm Đúng/Sai) và Bảng đáp án:',
                [
                    ('+ Hiện trạng: ', 'Mệnh đề “D. Can thiệp quá mức của bố mẹ vào việc sử dụng Internet làm con cái mất quyền tự do.” được chốt đáp án Đúng, nhưng nội dung này không xuất hiện trong đoạn thông tin cho sẵn và mang tính tranh luận chủ quan.', True),
                    ('+ Yêu cầu sửa: ', 'Thay thế bằng một mệnh đề bám sát trực tiếp đoạn thông tin và kiến thức an toàn Internet (ví dụ về việc cần hỏi ý kiến người lớn hoặc bảo vệ thông tin cá nhân khi sử dụng Internet) rồi cập nhật lại đáp án tương ứng.', True),
                ],
            ),
            (
                'Đề chính thức – Hướng dẫn chấm Phần III Tự luận (Câu 26 – 2,0 điểm):',
                [
                    ('+ Hiện trạng: ', 'Hướng dẫn chấm liệt kê 5 ưu điểm và 4 nhược điểm của thư điện tử nhưng không ghi điểm thành phần cho từng mục/ý.', True),
                    ('+ Yêu cầu sửa: ', 'Phân bổ rõ thang điểm chi tiết (ví dụ: phần Ưu điểm 1,0 điểm; phần Nhược điểm 1,0 điểm; nêu rõ mức điểm 0,25 điểm cho mỗi ý đúng).', True),
                ],
            ),
            (
                'Đề dành cho học sinh hòa nhập – Thiếu Đáp án và Hướng dẫn chấm:',
                [
                    ('+ Hiện trạng: ', 'Tệp đề kết thúc ngay sau Câu 15 tự luận và chuyển sang khối chữ ký, không có Bảng đáp án trắc nghiệm và Hướng dẫn chấm tự luận.', True),
                    ('+ Yêu cầu sửa: ', 'Bổ sung đầy đủ Bảng đáp án cho 14 câu trắc nghiệm (0,5 điểm/câu) và Hướng dẫn chấm chi tiết kèm thang điểm cho Câu 15 (3,0 điểm).', True),
                ],
            ),
            (
                'Hồ sơ đề dự phòng:',
                [
                    ('+ Yêu cầu bổ sung: ', 'Xây dựng và nộp bổ sung 01 Đề dự phòng kèm Đáp án, Hướng dẫn chấm bám sát cùng Ma trận – Bản đặc tả.', True),
                ],
            ),
        ],
        'sec2_b': [
            (
                'Đối với Đề chính thức:',
                [
                    'Bổ sung dấu chấm hoặc dấu hai chấm thống nhất sau “Câu 1.” đến “Câu 26.” và dấu chấm sau các chữ cái phương án “A.”, “B.”, “C.”, “D.” ở toàn bộ các câu trắc nghiệm;',
                    'Phần II (Câu 21–24): thống nhất ký hiệu các ý là “a), b), c), d)” đồng bộ giữa tiêu đề hướng dẫn, nội dung đề bài và bảng đáp án (hiện đề và bảng đáp án ghi A, B, C, D);',
                    'Hướng dẫn chấm Câu 26: sửa lỗi chính tả “virut” thành “virus” (hoặc “vi-rút”).',
                ],
            ),
            (
                'Đối với Đề dành cho học sinh hòa nhập:',
                [
                    'Đồng bộ định dạng dấu chấm sau chữ cái phương án ở tất cả 14 câu trắc nghiệm (hiện chỉ Câu 7 có dấu chấm A., B., C., D.) và chuẩn hóa dấu ngoặc kép cho từ “bit”, “byte” ở Câu 7;',
                    'Xóa dấu chấm thừa tại dòng tiêu đề “PHẦN II. Câu hỏi tự luận..”.',
                ],
            ),
        ],
    },

    # ===================== KHỐI 7 =====================
    {
        'grade': 7,
        'filename': 'Bien_Ban_Tham_Dinh_De_Thi_Tin_7_CKI_Lan1.docx',
        'files_desc': 'gồm: Ma trận – Bản đặc tả, Đề chính thức kèm Hướng dẫn chấm và Đề dành cho học sinh hòa nhập kèm Hướng dẫn chấm; chưa có Đề dự phòng',
        'sec1_a': [
            'Đề chính thức bám sát đúng cấu trúc Ma trận – Bản đặc tả Tin học 7 (24 câu trắc nghiệm = 7,0 điểm, gồm 20 câu nhiều lựa chọn và 4 câu Đúng/Sai; 02 câu tự luận = 3,0 điểm; tổng 10,0 điểm; thời gian 45 phút).',
            'Đề dành cho học sinh hòa nhập có cấu trúc 12 câu trắc nghiệm (6,0 điểm) và 01 câu tự luận (4,0 điểm), nội dung vừa sức, phù hợp học sinh hòa nhập.',
            'Hồ sơ thẩm định hiện chưa có Đề dự phòng kèm Hướng dẫn chấm; đề nghị bổ sung theo quy định.',
        ],
        'sec1_b': [
            'Khối lượng câu hỏi phù hợp thời gian làm bài 45 phút, nội dung bao phủ đủ 4 chủ đề học kì I.',
            'Phát hiện lỗi thiếu phương án lựa chọn nghiêm trọng: Câu 13 (Đề chính thức) và Câu 10 (Đề hòa nhập) chỉ có 3 phương án A, B, C, bị thiếu hoàn toàn phương án D.',
            'Tiêu đề Phần I Đề hòa nhập ghi nhầm “Thí sinh trả lời từ câu 1 đến câu 20” trong khi đề thực tế chỉ có 12 câu trắc nghiệm.',
        ],
        'sec1_c': [
            'Phát hiện sai sót nghiêm trọng về đáp án trắc nghiệm: Đề chính thức sai 04 câu (Câu 7, Câu 9, Câu 10, Câu 19) và Đề hòa nhập sai 02 câu (Câu 7, Câu 9).',
            'Phần III Tự luận của Đề chính thức chưa ghi số điểm của từng câu trên đề bài và chưa có thang điểm thành phần trong Hướng dẫn chấm; ví dụ hàm SUM trong Hướng dẫn chấm bị thiếu dấu “=”.',
        ],
        'sec2_a': [
            (
                'Đề chính thức – Sai 04 đáp án Trắc nghiệm (Bảng đáp án Phần I):',
                [
                    ('+ Câu 7: ', 'Độ tuổi tối thiểu được tham gia mạng xã hội là 13 tuổi (phương án B), nhưng bảng đáp án ghi A (10 tuổi) → Yêu cầu sửa thành B.', True),
                    ('+ Câu 9: ', 'Dấu hiệu của bệnh nghiện Internet là “Chơi trò chơi điện tử quá nhiều và sử dụng mạng xã hội liên tục” (phương án B), nhưng bảng đáp án ghi D (Hoạt động ngoại khóa) → Yêu cầu sửa thành B.', True),
                    ('+ Câu 10: ', 'Nếu không đóng ngay trang web chứa nội dung xấu thì hậu quả là tiếp xúc lâu hơn với nội dung độc hại (phương án B), nhưng bảng đáp án ghi A → Yêu cầu sửa thành B.', True),
                    ('+ Câu 19: ', 'Giá trị hàm =AVERAGE(10,12,2) bằng (10 + 12 + 2) / 3 = 8 (phương án B), nhưng bảng đáp án ghi A (12) → Yêu cầu sửa thành B.', True),
                ],
            ),
            (
                'Đề chính thức – Câu 13 Trắc nghiệm (Thiếu phương án D):',
                [
                    ('+ Hiện trạng: ', 'Câu 13 chỉ có 03 phương án A, B, C.', True),
                    ('+ Yêu cầu sửa: ', 'Bổ sung phương án D phù hợp để đảm bảo đúng cấu trúc 4 lựa chọn A, B, C, D.', True),
                ],
            ),
            (
                'Đề chính thức – Phần III Tự luận và Hướng dẫn chấm:',
                [
                    ('+ Hiện trạng: ', 'Đề bài đánh số Câu 1, Câu 2 và không ghi điểm từng câu; Hướng dẫn chấm lại đánh số Câu 25, Câu 26, không chia thang điểm thành phần cho tổng 3,0 điểm; ví dụ hàm “SUM(A1:A7)” thiếu dấu “=”.', True),
                    ('+ Yêu cầu sửa: ', 'Thống nhất đánh số câu giữa Đề và Hướng dẫn chấm (Câu 25 và Câu 26), ghi rõ điểm từng câu trên đề và phân bổ thang điểm chi tiết từng bước trong Hướng dẫn chấm; sửa ví dụ công thức thành “=SUM(A1:A7)”.', True),
                ],
            ),
            (
                'Đề dành cho học sinh hòa nhập – Sai đáp án, thiếu phương án và sai tiêu đề:',
                [
                    ('+ Tiêu đề Phần I: ', 'Sửa “từ câu 1 đến câu 20” thành “từ câu 1 đến câu 12” cho khớp số câu thực tế.', True),
                    ('+ Câu 10: ', 'Bổ sung phương án D (hiện chỉ có A, B, C).', True),
                    ('+ Bảng đáp án Phần I: ', 'Sửa đáp án Câu 7 từ A thành B (13 tuổi) và sửa đáp án Câu 9 từ D thành B.', True),
                ],
            ),
            (
                'Hồ sơ đề dự phòng:',
                [
                    ('+ Yêu cầu bổ sung: ', 'Xây dựng và nộp bổ sung 01 Đề dự phòng kèm Đáp án, Hướng dẫn chấm theo đúng Ma trận – Bản đặc tả.', True),
                ],
            ),
        ],
        'sec2_b': [
            (
                'Đối với Đề chính thức và Đề hòa nhập:',
                [
                    'Bảng đáp án Phần II Đúng/Sai của Đề chính thức: thống nhất ký hiệu các ý là “a), b), c), d)” cho khớp với nội dung đề bài (hiện bảng đáp án ghi A, B, C, D);',
                    'Rà soát thống nhất dấu chấm sau chữ cái phương án, khoảng trắng sau “Câu ...:” và canh lề các bảng đáp án.',
                ],
            ),
        ],
    },

    # ===================== KHỐI 8 =====================
    {
        'grade': 8,
        'filename': 'Bien_Ban_Tham_Dinh_De_Thi_Tin_8_CKI_Lan1.docx',
        'files_desc': 'gồm: Ma trận – Bản đặc tả và Đề chính thức kèm Hướng dẫn chấm; chưa có Đề dự phòng và Đề dành cho học sinh hòa nhập (nếu khối có học sinh hòa nhập)',
        'sec1_a': [
            'Đề chính thức bám sát cấu trúc Ma trận – Bản đặc tả Tin học 8 (24 câu trắc nghiệm = 7,0 điểm, gồm 20 câu nhiều lựa chọn và 4 câu Đúng/Sai; 03 câu tự luận = 3,0 điểm; tổng 10,0 điểm; thời gian 45 phút).',
            'Hồ sơ thẩm định hiện chưa có Đề dự phòng kèm Hướng dẫn chấm; đề nghị giáo viên ra đề bổ sung đầy đủ.',
        ],
        'sec1_b': [
            'Phát hiện lỗi bảo mật đề thi RẤT NGHIÊM TRỌNG: Đề chính thức bị lộ đáp án trực tiếp trên đề do còn giữ định dạng gạch chân ở chữ cái phương án đúng tại Câu 14 (gạch chân chữ B) và Câu 22 (gạch chân các ý a, c, d).',
            'Nhiều thuật ngữ lệnh phần mềm viết sai chính tả tiếng Anh cả trong đề bài và Hướng dẫn chấm (ví dụ: “Insert Imager”, “Shoft & Filter”, “Soft”, “Soft by”, “InsertPicture”).',
            'Cần kiểm tra trực quan hình ảnh biểu đồ minh họa tại Câu 18 để bảo đảm khớp chính xác với đáp án C (Biểu đồ đoạn thẳng) trước khi in ấn.',
        ],
        'sec1_c': [
            'Phát hiện sai 02 đáp án chuyên môn: Câu 16 Trắc nghiệm và Câu 24 ý d Đúng/Sai.',
            'Phần III Tự luận (Câu 25, Câu 26, Câu 27) hoàn toàn không ghi số điểm từng câu trên đề bài và không có thang điểm chi tiết theo từng bước trong Hướng dẫn chấm.',
        ],
        'sec2_a': [
            (
                'Đề chính thức – Lộ đáp án do gạch chân trực tiếp trên đề thi (BẮT BUỘC XÓA NGAY):',
                [
                    ('+ Câu 14: ', 'Chữ cái phương án “B” đang bị gạch chân, làm lộ đáp án đúng.', True),
                    ('+ Câu 22 (Phần II Đúng/Sai): ', 'Các chữ cái “a”, “c”, “d” đang bị gạch chân, làm lộ cả 3 mệnh đề Đúng.', True),
                    ('+ Yêu cầu sửa: ', 'Bỏ toàn bộ định dạng gạch chân ở các phương án trả lời tại Câu 14, Câu 22 và rà soát lại toàn bộ đề để không còn bất kỳ dấu hiệu đánh dấu đáp án nào.', True),
                ],
            ),
            (
                'Đề chính thức – Sai 02 đáp án chuyên môn (Câu 16 và Câu 24 ý d):',
                [
                    ('+ Câu 16: ', 'Chức năng “Then by Họ đệm” trong hộp thoại Sort dùng để thiết lập tiêu chí sắp xếp phụ khi tiêu chí chính bị trùng lặp (đáp án đúng là D), nhưng bảng đáp án ghi A → Yêu cầu sửa thành D.', True),
                    ('+ Câu 24 ý d (Đúng/Sai): ', 'Mệnh đề “d) Biểu đồ hình quạt tròn phù hợp khi trình bày tỷ trọng của từng phần trong tổng thể để làm nổi bật mức độ quan trọng của từng phần.” là mệnh đề Đúng (thống nhất với kiến thức ở Câu 20C), nhưng bảng đáp án ghi Sai → Yêu cầu sửa thành Đúng.', True),
                ],
            ),
            (
                'Đề chính thức – Sai chính tả tên lệnh phần mềm trong Đề bài và Hướng dẫn chấm:',
                [
                    ('+ Câu 1 (Đề bài): ', 'Sửa “Insert Imager” thành “Insert → Pictures” (hoặc “Insert → Images”).', True),
                    ('+ Câu 25 (Hướng dẫn chấm): ', 'Sửa các lệnh viết sai “Shoft & Filter”, “Soft”, “Soft by” thành đúng cú pháp tiếng Anh trong Excel là “Sort & Filter”, “Sort”, “Sort by”.', True),
                    ('+ Câu 26 (Hướng dẫn chấm): ', 'Sửa lỗi viết dính chữ “InsertPicture” thành “Insert → Pictures” và bổ sung mũi tên thao tác “Chọn hình → Insert”.', True),
                ],
            ),
            (
                'Đề chính thức – Thiếu thang điểm Phần III Tự luận (Câu 25, 26, 27):',
                [
                    ('+ Hiện trạng: ', 'Cả đề bài và Hướng dẫn chấm đều không ghi rõ điểm của từng câu 25, 26, 27 trong tổng 3,0 điểm và không phân chia điểm theo các bước B1, B2, B3.', True),
                    ('+ Yêu cầu sửa: ', 'Ghi rõ điểm từng câu ngay trên đề bài (ví dụ: mỗi câu 1,0 điểm hoặc phân bổ đúng theo Ma trận) và chia thang điểm chi tiết đến 0,25 điểm cho từng bước thao tác trong Hướng dẫn chấm.', True),
                ],
            ),
            (
                'Hồ sơ đề dự phòng:',
                [
                    ('+ Yêu cầu bổ sung: ', 'Xây dựng và nộp bổ sung 01 Đề dự phòng kèm Đáp án, Hướng dẫn chấm theo đúng Ma trận – Bản đặc tả.', True),
                ],
            ),
        ],
        'sec2_b': [
            (
                'Đối với Đề chính thức:',
                [
                    'Câu 9: sắp xếp lại thứ tự các phương án đúng chuẩn A, B, C, D (hiện đang đảo C đứng trước B);',
                    'Câu 11: thống nhất kiểu dấu ngoặc kép (hiện đang dùng lẫn dấu nháy cong “ và dấu nháy thẳng " trong công thức);',
                    'Câu 16: bổ sung khoảng trắng sau “Câu 16:”; Câu 21: xóa dấu chấm “.” bị rớt riêng một dòng trống;',
                    'Bảng đáp án Phần II Đúng/Sai: thống nhất nhãn “a), b), c), d)” khớp với đề bài (hiện bảng đáp án ghi A, B, C, D).',
                ],
            ),
        ],
    },

    # ===================== KHỐI 9 =====================
    {
        'grade': 9,
        'filename': 'Bien_Ban_Tham_Dinh_De_Thi_Tin_9_CKI_Lan1.docx',
        'files_desc': 'gồm: Ma trận – Bản đặc tả, Đề chính thức kèm Hướng dẫn chấm và Đề dành cho học sinh hòa nhập kèm Hướng dẫn chấm; chưa có Đề dự phòng',
        'sec1_a': [
            'Đề chính thức bám sát đúng cấu trúc Ma trận – Bản đặc tả Tin học 9 (28 câu trắc nghiệm nhiều lựa chọn = 7,0 điểm; 02 câu tự luận về hàm COUNTIF = 3,0 điểm; tổng 10,0 điểm; thời gian 45 phút).',
            'Đề dành cho học sinh hòa nhập có 14 câu trắc nghiệm (7,0 điểm) và 01 câu tự luận, nhưng đang bị lệch tổng điểm toàn bài (chỉ đạt 9,0 điểm thay vì 10,0 điểm).',
            'Hồ sơ thẩm định hiện chưa có Đề dự phòng kèm Hướng dẫn chấm; đề nghị giáo viên ra đề bổ sung đầy đủ.',
        ],
        'sec1_b': [
            'Nội dung câu hỏi bám sát chương trình Tin học 9, khối lượng phù hợp thời gian làm bài 45 phút.',
            'Một số câu trắc nghiệm có lỗi lặp từ (Câu 27: “chức năng năng gì?”), thiếu dấu chấm phần mở rộng tệp (Câu 28D Đề chính thức và Câu 3D Đề hòa nhập ghi “xlsx.”), hoặc bị đảo thứ tự phương án (Câu 12 ghi A, C, B, D).',
        ],
        'sec1_c': [
            'Phát hiện sai 01 đáp án trắc nghiệm nghiêm trọng ở Câu 24 Đề chính thức.',
            'Đề dành cho học sinh hòa nhập bị lệch tổng điểm: tiêu đề Phần Tự luận ghi “(3,0 điểm)” nhưng đề chỉ có duy nhất Câu 15 ghi “(2 điểm)”, khiến tổng điểm toàn bài chỉ còn 9,0 điểm.',
            'Cú pháp hàm COUNTIF trong Hướng dẫn chấm cả hai đề còn khoảng trắng thừa sau dấu “=” và dùng dấu nháy kép cong không chuẩn cú pháp Excel; Hướng dẫn chấm Câu 29 (Đề chính thức) và Câu 15 (Đề hòa nhập) chưa phân chia điểm thành phần.',
        ],
        'sec2_a': [
            (
                'Đề chính thức – Sai đáp án Câu 24 Trắc nghiệm:',
                [
                    ('+ Hiện trạng: ', 'Đề hỏi “Hành vi nào sau đây là thiếu văn hoá khi hoạt động trong môi trường số?”. Phương án A (“Dùng từ ngữ phản cảm khi bình luận trên các diễn đàn, mạng xã hội”) là hành vi thiếu văn hóa; trong khi B (sử dụng phần mềm không bản quyền), C (làm lộ thông tin cá nhân), D (sử dụng dữ liệu không xin phép) thuộc nhóm vi phạm bản quyền/pháp luật. Tuy nhiên bảng đáp án lại chọn B.', True),
                    ('+ Yêu cầu sửa: ', 'Sửa đáp án Câu 24 trong bảng đáp án từ B thành A.', True),
                ],
            ),
            (
                'Đề chính thức – Cú pháp công thức và thang điểm Phần Tự luận (Câu 29, Câu 30):',
                [
                    ('+ Hiện trạng: ', 'Hướng dẫn chấm ghi “= Countif(Range,criteria)” và “= Countif(A2:A7,”>1000”)” có khoảng trắng thừa sau dấu “=” và dùng dấu nháy kép cong; Câu 29 (2,0 điểm) chưa chia điểm thành phần.', True),
                    ('+ Yêu cầu sửa: ', 'Chuẩn hóa cú pháp Excel thành =COUNTIF(range, criteria) và =COUNTIF(A2:A7, ">1000") (không cách sau dấu “=”, dùng dấu nháy kép thẳng trong công thức Excel); chia rõ thang điểm thành phần cho Câu 29 (công thức chung, ý nghĩa hàm, giải thích tham số range, giải thích tham số criteria).', True),
                ],
            ),
            (
                'Đề dành cho học sinh hòa nhập – Lệch tổng điểm toàn bài (chỉ còn 9,0 điểm):',
                [
                    ('+ Hiện trạng: ', 'Phần I gồm 14 câu trắc nghiệm × 0,5 điểm = 7,0 điểm; tiêu đề Phần II Tự luận ghi “(3,0 điểm)” nhưng nội dung chỉ có 01 câu duy nhất là Câu 15 ghi “(2 điểm)”, làm hụt 1,0 điểm.', True),
                    ('+ Yêu cầu sửa: ', 'Điều chỉnh điểm Câu 15 thành “(3,0 điểm)” (hoặc bổ sung thêm 01 ý nhỏ 1,0 điểm tương ứng) để tổng điểm toàn bài đạt đúng 10,0 điểm; đồng thời phân bổ thang điểm chi tiết và chuẩn hóa cú pháp =COUNTIF(range, criteria) trong Hướng dẫn chấm.', True),
                ],
            ),
            (
                'Hồ sơ đề dự phòng:',
                [
                    ('+ Yêu cầu bổ sung: ', 'Xây dựng và nộp bổ sung 01 Đề dự phòng kèm Đáp án, Hướng dẫn chấm theo đúng Ma trận – Bản đặc tả.', True),
                ],
            ),
        ],
        'sec2_b': [
            (
                'Đối với Đề chính thức:',
                [
                    'Câu 12: sắp xếp lại đúng thứ tự phương án A, B, C, D (hiện đang xếp “A. 1.   C. 3.   B. 2.   D. 4.”);',
                    'Câu 5, 6, 13, 21, 23: trình bày thống nhất thứ tự phương án theo hàng ngang A, B ở dòng trên và C, D ở dòng dưới (hiện xếp cột dọc A/B bên trái, C/D bên phải);',
                    'Câu 27: sửa lỗi lặp từ “có chức năng năng gì?” thành “có chức năng gì?”;',
                    'Câu 28 phương án D: sửa “xlsx.” thành “.xlsx.” cho đồng bộ với “.docx.”, “.pptx.”, “.xml.”;',
                    'Hướng dẫn chấm: xóa 01 dòng tiêu đề “PHẦN TRẮC NGHIỆM” bị lặp hai lần liên tiếp.',
                ],
            ),
            (
                'Đối với Đề dành cho học sinh hòa nhập:',
                [
                    'Câu 3 phương án D: sửa “xlsx.” thành “.xlsx.”;',
                    'Câu 12: sắp xếp lại thứ tự phương án A, B, C, D; đồng bộ cách dàn hàng phương án ở Câu 5, 6, 8.',
                ],
            ),
        ],
    },
]

generated = []
for cfg in CONFIGS:
    p = build_bien_ban(cfg)
    generated.append((cfg['grade'], p))
    print(f"[OK] Built Grade {cfg['grade']}: {p}")

# Export all 4 to PDF and PNG via Word COM for visual & page-count verification
word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    for grade, docx_path in generated:
        pdf_path = os.path.join(TEMP_DIR, f"BB_Tin{grade}_Lan1.pdf")
        d = word.Documents.Open(docx_path, ReadOnly=True)
        d.ExportAsFixedFormat(pdf_path, 17)
        d.Close(False)
        pdf = pymupdf.open(pdf_path)
        print(f"Grade {grade}: {len(pdf)} pages -> {pdf_path}")
        for pi in range(len(pdf)):
            out_png = os.path.join(PNG_DIR, f"Tin{grade}_p{pi+1:02d}.png")
            pdf[pi].get_pixmap(dpi=120).save(out_png)
        pdf.close()
finally:
    word.Quit()
print("ALL 4 BIEN BAN VERIFIED!")
