# -*- coding: utf-8 -*-
"""
Tao KHBD Word (.docx) dong bo 100% voi bo 14 slide PPTX:
Bai 1. Thach thuc xa hoi trong ki nguyen AI (Giao duc Tri tue nhan tao 9 - 1 tiet)
Tuan thu chuan CV 5512 & Quy chuan THCS Tran Phu (Header/Footer #5B9BD5, TNR 13pt, dau nhay cong).
"""
import os
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

OUT_DIR = r"TROLYTHIEN\1_SOAN_KHBD\Ket_qua\14.12"
os.makedirs(OUT_DIR, exist_ok=True)
OUT_DOCX = os.path.join(OUT_DIR, "AI09.01_Bai1_Thach_thuc_xa_hoi_trong_ki_nguyen_AI_KHBD_1Tiet.docx")

BLUE_HEX = "5B9BD5"
NAVY_RGB = RGBColor(0x1E, 0x3A, 0x8A)
DARK_RGB = RGBColor(0x11, 0x18, 0x27)
GRAY_HEX = "EEF2F7"
LIGHT_BLUE_HEX = "EFF6FF"


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_table_borders(table, color="94A3B8", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_hf_border(table, side="bottom", color=BLUE_HEX, sz="6"):
    tblPr = table._tbl.tblPr
    sides = ["top", "left", "bottom", "right", "insideH", "insideV"]
    parts = []
    for s in sides:
        if s == side:
            parts.append(f'<w:{s} w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>')
        else:
            parts.append(f'<w:{s} w:val="none" w:sz="0" w:space="0" w:color="auto"/>')
    tblPr.append(parse_xml(f'<w:tblBorders {nsdecls("w")}>{"".join(parts)}</w:tblBorders>'))


def add_page_number_field(paragraph, font_size=11):
    r1 = paragraph.add_run("- Trang ")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(font_size)

    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    r_num = paragraph.add_run()
    r_num.font.name = "Times New Roman"
    r_num.font.size = Pt(font_size)
    r_num._r.append(fldChar1)
    r_num._r.append(instrText)
    r_num._r.append(fldChar2)
    r_num._r.append(fldChar3)

    r2 = paragraph.add_run("-")
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(font_size)


def setup_header_footer(section):
    # Header: 2 cols, bottom border #5B9BD5 sz=6
    header = section.header
    hp = header.paragraphs[0]
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(0)
    htbl = header.add_table(rows=1, cols=2, width=Cm(17.5))
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_hf_border(htbl, side="bottom", color=BLUE_HEX, sz="6")
    c0, c1 = htbl.rows[0].cells
    c0.width = Cm(8.75)
    c1.width = Cm(8.75)
    set_cell_margins(c0, top=0, bottom=40, left=0, right=0)
    set_cell_margins(c1, top=0, bottom=40, left=0, right=0)

    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(0)
    r0 = p0.add_run("Trường THCS Trần Phú")
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(11)

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(0)
    r1 = p1.add_run("Giáo viên: Hoàng Tấn Thiên")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)

    # Remove extra empty paragraph above table in header
    hp._element.getparent().remove(hp._element)

    # Footer: 3 cols (40% / 25% / 35%), top border #5B9BD5 sz=6
    footer = section.footer
    fp = footer.paragraphs[0]
    ftbl = footer.add_table(rows=1, cols=3, width=Cm(17.5))
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_hf_border(ftbl, side="top", color=BLUE_HEX, sz="6")
    fc0, fc1, fc2 = ftbl.rows[0].cells
    fc0.width = Cm(7.0)
    fc1.width = Cm(4.375)
    fc2.width = Cm(6.125)
    for fc in (fc0, fc1, fc2):
        set_cell_margins(fc, top=40, bottom=0, left=0, right=0)

    fp0 = fc0.paragraphs[0]
    fp0.alignment = WD_ALIGN_PARAGRAPH.LEFT
    fp0.paragraph_format.space_before = Pt(0)
    fp0.paragraph_format.space_after = Pt(0)
    fr0 = fp0.add_run("Môn: Giáo dục Trí tuệ nhân tạo 9")
    fr0.font.name = "Times New Roman"
    fr0.font.size = Pt(11)

    fp1 = fc1.paragraphs[0]
    fp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fp1.paragraph_format.space_before = Pt(0)
    fp1.paragraph_format.space_after = Pt(0)
    add_page_number_field(fp1, 11)

    fp2 = fc2.paragraphs[0]
    fp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fp2.paragraph_format.space_before = Pt(0)
    fp2.paragraph_format.space_after = Pt(0)
    fr2 = fp2.add_run("Năm học: 2026-2027")
    fr2.font.name = "Times New Roman"
    fr2.font.size = Pt(11)

    fp._element.getparent().remove(fp._element)


def add_para(container, runs_spec, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=4,
             first_line_indent=None, left_indent=None, line_spacing=1.18):
    """runs_spec: list of tuples (text, bold, italic, color_rgb, size_pt)"""
    p = container.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = line_spacing
    if first_line_indent is not None:
        pf.first_line_indent = Cm(first_line_indent)
    if left_indent is not None:
        pf.left_indent = Cm(left_indent)
    for item in runs_spec:
        text = item[0]
        bold = item[1] if len(item) > 1 else False
        italic = item[2] if len(item) > 2 else False
        color = item[3] if len(item) > 3 else DARK_RGB
        size = item[4] if len(item) > 4 else 13
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        if color:
            r.font.color.rgb = color
    return p


def add_section_heading(doc, text):
    return add_para(doc, [(text, True, False, NAVY_RGB, 13)], align=WD_ALIGN_PARAGRAPH.LEFT,
                    space_before=8, space_after=4, first_line_indent=0)


def add_sub_heading(doc, text):
    return add_para(doc, [(text, True, False, DARK_RGB, 13)], align=WD_ALIGN_PARAGRAPH.LEFT,
                    space_before=5, space_after=3, first_line_indent=0)


def add_bullet(doc, lead_bold, body_text, indent=0.75):
    specs = []
    if lead_bold:
        specs.append((f"- {lead_bold}", True, False, DARK_RGB, 13))
        specs.append((body_text, False, False, DARK_RGB, 13))
    else:
        specs.append((f"- {body_text}", False, False, DARK_RGB, 13))
    return add_para(doc, specs, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=0, space_after=3,
                    left_indent=indent, first_line_indent=-0.35)


def add_activity_table(doc, left_blocks, right_blocks):
    """Add 2-column CV 5512 table: Hoạt động của GV - HS | Nội dung cần đạt / Sản phẩm"""
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="94A3B8", sz="4")

    widths = [Cm(10.0), Cm(7.5)]
    headers = ["HOẠT ĐỘNG CỦA GV – HS", "NỘI DUNG CẦN ĐẠT / SẢN PHẨM"]
    for idx, text in enumerate(headers):
        cell = tbl.rows[0].cells[idx]
        cell.width = widths[idx]
        set_cell_shading(cell, GRAY_HEX)
        set_cell_margins(cell, top=80, bottom=80, left=100, right=100)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        r.bold = True
        r.font.color.rgb = NAVY_RGB

    c_left = tbl.rows[1].cells[0]
    c_right = tbl.rows[1].cells[1]
    c_left.width = widths[0]
    c_right.width = widths[1]
    set_cell_margins(c_left, top=80, bottom=80, left=100, right=100)
    set_cell_margins(c_right, top=80, bottom=80, left=100, right=100)

    # Clear default empty paragraph
    def fill_cell(cell, blocks):
        first = True
        for blk in blocks:
            if first:
                p = cell.paragraphs[0]
                first = False
            else:
                p = cell.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_before = Pt(blk.get("sb", 2))
            p.paragraph_format.space_after = Pt(blk.get("sa", 3))
            p.paragraph_format.line_spacing = 1.15
            p.paragraph_format.left_indent = Cm(blk.get("li", 0))
            for run in blk["runs"]:
                r = p.add_run(run[0])
                r.font.name = "Times New Roman"
                r.font.size = Pt(13)
                r.bold = run[1] if len(run) > 1 else False
                r.italic = run[2] if len(run) > 2 else False
                r.font.color.rgb = run[3] if len(run) > 3 else DARK_RGB

    fill_cell(c_left, left_blocks)
    fill_cell(c_right, right_blocks)
    return tbl


def build():
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.5)
    sec.bottom_margin = Cm(1.5)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.5)
    sec.header_distance = Cm(0.8)
    sec.footer_distance = Cm(0.8)

    setup_header_footer(sec)

    # Title block
    add_para(doc, [("KẾ HOẠCH BÀI DẠY", True, False, NAVY_RGB, 14)],
             align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2)
    add_para(doc, [("BÀI 1. THÁCH THỨC XÃ HỘI TRONG KỈ NGUYÊN AI", True, False, NAVY_RGB, 14)],
             align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=4)
    add_para(doc, [
        ("Môn học/HĐGD: ", True, False), ("Giáo dục Trí tuệ nhân tạo   |   ", False, False),
        ("Lớp: ", True, False), ("9   |   ", False, False),
        ("Thời lượng: ", True, False), ("01 tiết (42 phút dạy + 3 phút dự phòng)", False, False)
    ], align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=8)

    # I. MUC TIEU
    add_section_heading(doc, "I. MỤC TIÊU")
    add_sub_heading(doc, "1. Về kiến thức")
    add_bullet(doc, "", "Nhận diện được 3 thách thức xã hội lớn trong kỉ nguyên AI: lộ thông tin cá nhân, gia tăng tội phạm số và xói mòn lòng tin xã hội.")
    add_bullet(doc, "", "Hiểu được sự đánh đổi giữa đổi mới công nghệ và an toàn người dùng; vai trò của trách nhiệm đạo đức, khuôn khổ pháp luật và các quyền cơ bản của người dùng với dữ liệu cá nhân.")

    add_sub_heading(doc, "2. Về năng lực")
    add_bullet(doc, "", "Trình bày được ý kiến cá nhân có lí lẽ về một thách thức xã hội trong kỉ nguyên AI (ví dụ: hi sinh an toàn người dùng để ưu tiên đổi mới và phát triển AI).")
    add_bullet(doc, "", "Phân tích được nguy cơ từ video, âm thanh giả mạo (Deepfake) và đề xuất biện pháp tự bảo vệ thông tin cá nhân trên mạng xã hội.")

    add_sub_heading(doc, "3. Về phẩm chất")
    add_bullet(doc, "Trách nhiệm và cẩn trọng: ", "Tự giác bảo vệ dữ liệu cá nhân trên môi trường số; có ý thức tuân thủ pháp luật và đạo đức khi sử dụng công nghệ AI.")

    # II. THIET BI DAY HOC
    add_section_heading(doc, "II. THIẾT BỊ DẠY HỌC VÀ HỌC LIỆU")
    add_bullet(doc, "Giáo viên: ", "Máy tính, máy chiếu; Bộ bài giảng PowerPoint 14 slide đồng bộ 1 tiết (AI09.01_Bai1_Thach_thuc_xa_hoi_trong_ki_nguyen_AI_1Tiet.pptx); SGK Giáo dục Trí tuệ nhân tạo 9 (trang 5 – 7); Phiếu học tập thảo luận nhóm (Hoạt động 2).")
    add_bullet(doc, "Học sinh: ", "SGK Giáo dục Trí tuệ nhân tạo 9, vở ghi, bút viết.")

    # III. TIEN TRINH DAY HOC (dung chuan khong ghi so tiet o tieu de Muc III)
    add_section_heading(doc, "III. TIẾN TRÌNH DẠY HỌC")

    # --- HOAT DONG 1 ---
    add_sub_heading(doc, "1. Hoạt động 1: Khởi động (5 phút — Slide 1 đến Slide 3)")
    add_bullet(doc, "a) Mục tiêu: ", "Nhận biết rủi ro trên không gian mạng khi AI phát triển và đặt ra bài toán trung tâm giữa đổi mới công nghệ với an toàn người dùng.")
    add_bullet(doc, "b) Nội dung: ", "Quan sát tranh minh họa rủi ro không gian mạng (SGK trang 5 / Slide 2) và trả lời nhanh 1 câu hỏi gợi mở.")
    add_bullet(doc, "c) Sản phẩm: ", "Câu trả lời miệng của HS (nêu được ít nhất 2 rủi ro như lộ mật khẩu, giả giọng nói lừa tiền, đánh cắp ảnh cá nhân...).")
    add_bullet(doc, "d) Tổ chức thực hiện: ", "")

    add_activity_table(
        doc,
        left_blocks=[
            {"runs": [("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 2): ", True),
                      ("GV giới thiệu ngắn: chỉ cần 1 bức ảnh hoặc vài giây ghi âm, kẻ xấu có thể dùng AI tạo video giả mạo để lừa đảo. GV chiếu Slide 2 và yêu cầu HS làm việc cá nhân trong 1 phút: ", False),
                      ("“Kể tên 2 rủi ro trên không gian mạng mà em biết hoặc từng nghe tới khi AI phát triển.”", False, True)]},
            {"runs": [("Bước 2. Thực hiện nhiệm vụ (1 phút): ", True),
                      ("HS quan sát hình minh họa (Slide 2 / SGK trang 5) và suy nghĩ cá nhân. GV quan sát, gợi ý HS nhìn vào các biểu tượng rò rỉ dữ liệu, cuộc gọi giả mạo.", False)]},
            {"runs": [("Bước 3. Báo cáo, thảo luận (2 phút): ", True),
                      ("GV gọi nhanh 2 – 3 HS nêu ý kiến. Sau đó hỏi thêm 1 câu nhanh: ", False),
                      ("“Nếu nhiều rủi ro như vậy, ta có nên dừng hẳn việc phát triển AI không?”", False, True),
                      (" (1 HS trả lời).", False)]},
            {"runs": [("Bước 4. Kết luận, dẫn vào bài (1 phút — Slide 3): ", True),
                      ("GV chốt vấn đề và chiếu Slide 3: AI mở ra cơ hội lớn nhưng đặt xã hội trước bài toán đánh đổi giữa tốc độ đổi mới và an toàn người dùng → Dẫn vào Bài 1.", False)]},
        ],
        right_blocks=[
            {"runs": [("Dự kiến câu trả lời HS:", True, False, NAVY_RGB)]},
            {"runs": [("- Lộ thông tin cá nhân, số điện thoại, mật khẩu.", False)]},
            {"runs": [("- Bị kẻ xấu giả giọng nói, ghép mặt gọi video lừa tiền người thân.", False)]},
            {"runs": [("- Tin giả, hình ảnh giả lan truyền gây hoang mang.", False)]},
            {"runs": [("Vấn đề đặt ra (Slide 3):", True, False, NAVY_RGB)], "sb": 6},
            {"runs": [("Không thể dừng hẳn AI, nhưng cũng không thể đánh đổi an toàn của con người. Vậy cần giải quyết bài toán này như thế nào?", False, True)]},
        ]
    )

    # --- HOAT DONG 2 ---
    add_sub_heading(doc, "2. Hoạt động 2: Khám phá — Tình huống Công ty X và 3 thách thức xã hội (17 phút — Slide 4 đến Slide 8)")
    add_bullet(doc, "a) Mục tiêu: ", "Phân tích tình huống Công ty X; so sánh hai lập trường “Ưu tiên đổi mới” và “Bảo vệ an toàn”; rút ra 3 thách thức xã hội và nguyên tắc cốt lõi khi phát triển AI.")
    add_bullet(doc, "b) Nội dung: ", "Đọc tóm tắt tình huống Công ty X (Slide 4 / SGK trang 6), thảo luận nhóm theo 2 dãy lập trường (Slide 5), đối chiếu và chốt kiến thức ghi bài (Slide 6 – 8).")
    add_bullet(doc, "c) Sản phẩm: ", "Phiếu học tập số 1 của các nhóm và phần ghi vở của HS.")
    add_bullet(doc, "d) Tổ chức thực hiện: ", "")

    add_activity_table(
        doc,
        left_blocks=[
            {"runs": [("Bước 1. Chuyển giao nhiệm vụ (3 phút — Slide 4, 5): ", True),
                      ("GV chiếu Slide 4 tóm tắt trực quan tình huống Công ty X (SGK trang 6): phát triển ứng dụng AI y tế giúp chẩn đoán sớm bệnh nan y (độ chính xác cao), nhưng thu thập hàng triệu ảnh/dữ liệu người dùng không xin phép và chưa mã hóa bảo vệ.", False)]},
            {"runs": [("GV chia lớp theo 2 dãy, thảo luận nhóm 4 HS trong ", False), ("4 phút", True), (" (Slide 5 — Phiếu học tập số 1):", False)]},
            {"runs": [("- Dãy 1 (Nhóm Đổi mới): Nêu 1 lí do ủng hộ phát hành sớm ứng dụng AI này.", False)], "li": 0.4},
            {"runs": [("- Dãy 2 (Nhóm An toàn): Chỉ ra hành vi vi phạm của Công ty X và 1 nguy cơ lớn nhất với người dùng.", False)], "li": 0.4},
            {"runs": [("- Cả lớp: Chọn lập trường của nhóm và nêu 1 lí do ngắn.", False)], "li": 0.4},
            {"runs": [("Bước 2. Thực hiện nhiệm vụ (4 phút): ", True),
                      ("Các nhóm thảo luận, ghi ý ngắn gọn vào Phiếu học tập số 1. GV quan sát, gợi mở nếu nhóm chỉ thấy lợi ích y tế mà quên rủi ro rò rỉ bệnh án/khuôn mặt.", False)]},
            {"runs": [("Bước 3. Báo cáo, thảo luận (5 phút — Slide 6): ", True),
                      ("GV mời đại diện 1 nhóm Dãy 1 và 1 nhóm Dãy 2 trình bày (mỗi nhóm 1,5 phút); các nhóm khác bổ sung. GV bấm hiệu ứng đối chiếu 2 lập trường trên Slide 6 và đặt câu hỏi chốt tư duy: ", False),
                      ("“Có cách nào để vừa phát triển AI y tế, vừa bảo vệ an toàn người dùng không?”", False, True)]},
            {"runs": [("Bước 4. Kết luận và Ghi bài (5 phút — Slide 7, 8): ", True),
                      ("Từ thảo luận và mục Ghi nhớ (SGK trang 7), GV lần lượt bấm hiện từng ý chốt trên Slide 7 và Slide 8, yêu cầu HS ghi phần ", False),
                      ("✎ GHI BÀI", True, False, NAVY_RGB), (" vào vở.", False)]},
        ],
        right_blocks=[
            {"runs": [("✎ GHI BÀI (Slide 7 – 8):", True, False, NAVY_RGB)]},
            {"runs": [("1. Ba thách thức xã hội trong kỉ nguyên AI:", True)]},
            {"runs": [("- Lộ thông tin cá nhân: ", True), ("Dữ liệu sinh trắc học (khuôn mặt, giọng nói) khi bị rò rỉ không thể thay đổi lại như mật khẩu.", False)], "li": 0.3},
            {"runs": [("- Gia tăng tội phạm số: ", True), ("Kẻ xấu dùng AI lừa đảo, giả mạo tinh vi, phát tán tin giả.", False)], "li": 0.3},
            {"runs": [("- Xói mòn lòng tin xã hội: ", True), ("Ranh giới giữa thông tin thật và giả bị xóa mờ.", False)], "li": 0.3},
            {"runs": [("2. Nguyên tắc cốt lõi khi phát triển AI:", True)], "sb": 5},
            {"runs": [("- Đổi mới công nghệ phải gắn với trách nhiệm đạo đức và khuôn khổ pháp luật.", False)], "li": 0.3},
            {"runs": [("- An toàn và quyền lợi con người luôn là trung tâm.", False)], "li": 0.3},
            {"runs": [("- 3 quyền cơ bản của người dùng: ", True), ("quyền được biết mục đích, quyền đồng ý/từ chối chia sẻ và quyền yêu cầu bảo vệ dữ liệu.", False)], "li": 0.3},
        ]
    )

    # --- HOAT DONG 3 ---
    add_sub_heading(doc, "3. Hoạt động 3: Luyện tập — Nhận diện nguy cơ Deepfake và Xử lí nhanh (11 phút — Slide 9 đến Slide 12)")
    add_bullet(doc, "a) Mục tiêu: ", "Phân tích được nguy cơ cụ thể khi ảnh/giọng nói bị lợi dụng làm video giả mạo (Deepfake) và xử lí nhanh các tình huống an toàn số.")
    add_bullet(doc, "b) Nội dung: ", "Thảo luận cặp đôi Bài tập 1 (SGK trang 7 / Slide 9 – 10) và trả lời nhanh 2 câu trắc nghiệm chọn lọc (Slide 11 – 12).")
    add_bullet(doc, "c) Sản phẩm: ", "Phân tích 3 nhóm nguy cơ (Tài chính – Tinh thần – Uy tín), Quy tắc 3 KHÔNG và đáp án 2 câu trắc nghiệm.")
    add_bullet(doc, "d) Tổ chức thực hiện: ", "")

    add_activity_table(
        doc,
        left_blocks=[
            {"runs": [("Bước 1. Giao nhiệm vụ Bài tập 1 (1 phút — Slide 9): ", True),
                      ("GV chiếu sơ đồ trực quan Deepfake (Slide 9 / Bài 1 Luyện tập trang 7 SGK) và giao nhiệm vụ cặp đôi (3 phút): phân tích nguy cơ về ", False),
                      ("Tài chính – Tinh thần – Uy tín", True), (" khi kẻ xấu lấy ảnh/giọng nói công khai để tạo video giả mạo, và nêu 1 việc em cần làm để tự bảo vệ.", False)]},
            {"runs": [("Bước 2. Thực hiện nhiệm vụ (3 phút): ", True),
                      ("HS trao đổi cặp đôi, liệt kê nhanh ra nháp theo 3 khía cạnh. GV đi quanh lớp hỗ trợ cặp đôi còn lúng túng.", False)]},
            {"runs": [("Bước 3. Báo cáo & Chốt Quy tắc 3 KHÔNG (4 phút — Slide 10): ", True),
                      ("GV gọi 2 cặp đôi báo cáo; bấm hiện từng ô chốt trên Slide 10 (3 nhóm nguy cơ) và chốt ", False),
                      ("Quy tắc 3 KHÔNG", True), (" dễ nhớ cho HS lớp 9.", False)]},
            {"runs": [("Bước 4. Kiểm tra nhanh 2 câu trắc nghiệm (3 phút — Slide 11, 12): ", True),
                      ("GV chiếu lần lượt Câu 1 (ranh giới an toàn – đổi mới) và Câu 2 (ứng dụng AI đòi quyền truy cập bất thường). HS giơ thẻ/giơ tay chọn đáp án A/B/C/D → GV mới bấm hiện đáp án đúng và giải thích ngắn.", False)]},
        ],
        right_blocks=[
            {"runs": [("Kết quả Bài tập 1 (Slide 10):", True, False, NAVY_RGB)]},
            {"runs": [("- Tài chính: ", True), ("Bị giả mặt/giọng nói gọi vay tiền, lừa đảo người thân.", False)], "li": 0.3},
            {"runs": [("- Tinh thần: ", True), ("Hoang mang, lo âu, mất cảm giác an toàn.", False)], "li": 0.3},
            {"runs": [("- Uy tín: ", True), ("Bị cắt ghép phát ngôn sai lệch, bôi nhọ danh dự.", False)], "li": 0.3},
            {"runs": [("Quy tắc 3 KHÔNG:", True, False, NAVY_RGB)], "sb": 5},
            {"runs": [("1. KHÔNG chia sẻ tùy tiện ảnh rõ mặt, giọng nói công khai.\n2. KHÔNG tin ngay cuộc gọi/video yêu cầu chuyển tiền khẩn.\n3. KHÔNG dùng AI giả mạo để trêu chọc, xúc phạm người khác.", False)], "li": 0.3},
            {"runs": [("Đáp án kiểm tra nhanh (Slide 11 – 12):", True, False, NAVY_RGB)], "sb": 5},
            {"runs": [("Câu 1: B   |   Câu 2: B", True)]},
        ]
    )

    # --- HOAT DONG 4 ---
    add_sub_heading(doc, "4. Hoạt động 4: Vận dụng và Thể hiện quan điểm cá nhân (9 phút — Slide 13, 14)")
    add_bullet(doc, "a) Mục tiêu: ", "Trình bày được quan điểm cá nhân có lập luận về mối quan hệ giữa đổi mới AI và bảo vệ dữ liệu cá nhân; vận dụng vào bảo vệ gia đình.")
    add_bullet(doc, "b) Nội dung: ", "Lập dàn ý nhanh 3 – 4 câu tại lớp theo khung lập luận (Slide 13), trình bày miệng và nhận nhiệm vụ hoàn thiện đoạn văn 8 – 10 câu tại nhà (Slide 14).")
    add_bullet(doc, "c) Sản phẩm: ", "Khung quan điểm (Quan điểm + 2 lí do) ghi trong vở tại lớp và đoạn văn hoàn chỉnh 8 – 10 câu làm ở nhà.")
    add_bullet(doc, "d) Tổ chức thực hiện: ", "")

    add_activity_table(
        doc,
        left_blocks=[
            {"runs": [("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 13): ", True),
                      ("GV chiếu ý kiến: ", False),
                      ("“Để công nghệ phát triển, chúng ta phải chấp nhận dữ liệu cá nhân bị công ty AI thu thập tự do không cần xin phép.”", False, True),
                      (" Yêu cầu HS làm việc cá nhân trong ", False), ("4 phút", True),
                      (": viết nhanh 3 – 4 câu vào vở theo khung (1) Em Đồng tình hay Không đồng tình? (2) Nêu ít nhất 2 lí do.", False)]},
            {"runs": [("Bước 2. Thực hiện nhiệm vụ (4 phút): ", True),
                      ("HS tự viết khung lập luận ngắn vào vở. GV quan sát, hỗ trợ HS diễn đạt rõ lí do (dựa trên quyền riêng tư và 3 thách thức đã học).", False)]},
            {"runs": [("Bước 3. Báo cáo, nhận xét (2 phút): ", True),
                      ("GV gọi 2 HS đọc nhanh quan điểm và 2 lí do của mình trước lớp; nhận xét và khen ngợi cách lập luận chặt chẽ.", False)]},
            {"runs": [("Bước 4. Tổng kết & Dặn dò (2 phút — Slide 14): ", True),
                      ("GV chốt thông điệp cốt lõi bài học và giao nhiệm vụ về nhà: (1) Viết hoàn chỉnh đoạn văn 8 – 10 câu từ khung đã lập; (2) Chia sẻ với gia đình về nguy cơ Deepfake và thống nhất 1 “mật mã gia đình” khi có cuộc gọi khẩn mượn tiền.", False)]},
        ],
        right_blocks=[
            {"runs": [("Tiêu chí chấp nhận bài viết (Slide 13):", True, False, NAVY_RGB)]},
            {"runs": [("- Nêu rõ lập trường cá nhân (thường là Không đồng tình).", False)], "li": 0.3},
            {"runs": [("- Đưa ra ít nhất 2 lí do hợp lí (ví dụ: xâm phạm quyền riêng tư theo pháp luật; nguy cơ lộ dữ liệu sinh trắc học dẫn đến lừa đảo; vẫn có thể phát triển AI minh bạch và xin phép người dùng).", False)], "li": 0.3},
            {"runs": [("Thông điệp bài học (Slide 14):", True, False, NAVY_RGB)], "sb": 6},
            {"runs": [("“Đổi mới công nghệ AI là cần thiết, nhưng sự an toàn và quyền riêng tư của con người luôn là nguyên tắc tối thượng.”", True, True)]},
        ]
    )

    add_para(doc, [("Ghi chú thời lượng: ", True, True),
                   ("Tổng thời gian giảng dạy là 42 phút (5 + 17 + 11 + 9), dự phòng 3 phút cho ổn định lớp, chuyển slide và HS hoàn thiện ghi chép — bảo đảm không cháy giáo án trong 1 tiết 45 phút.", False, True)],
             align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=6, space_after=8)

    # PHU LUC: PHIEU HOC TAP SO 1
    add_section_heading(doc, "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 2 — 4 PHÚT)")
    ptbl = doc.add_table(rows=4, cols=2)
    ptbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(ptbl, color="5B9BD5", sz="6")

    rows_data = [
        ("Nhóm: ............................   Lớp: 9....", "Dãy:   ☐ Dãy 1 (Đổi mới)     ☐ Dãy 2 (An toàn)"),
        ("1. Nhiệm vụ riêng theo dãy:\n- Dãy 1: Nêu 1 lí do ủng hộ phát hành sớm AI y tế.\n- Dãy 2: Chỉ ra hành vi vi phạm của Công ty X và 1 nguy cơ lớn nhất.", "Trả lời ngắn gọn:\n...................................................................\n..................................................................."),
        ("2. Lập trường chung của nhóm:\nNhóm em chọn hướng nào? Vì sao?", "☐ Ưu tiên đổi mới    ☐ Bảo vệ an toàn    ☐ Cân bằng\nLí do: ........................................................"),
        ("3. Đề xuất giải pháp:\nCông ty X cần làm gì để vừa phát triển AI vừa an toàn?", "...................................................................\n..................................................................."),
    ]
    for r_idx, (c_l, c_r) in enumerate(rows_data):
        row = ptbl.rows[r_idx]
        row.cells[0].width = Cm(8.75)
        row.cells[1].width = Cm(8.75)
        for ci, txt in enumerate((c_l, c_r)):
            cell = row.cells[ci]
            if r_idx == 0:
                set_cell_shading(cell, LIGHT_BLUE_HEX)
            set_cell_margins(cell, top=60, bottom=60, left=100, right=100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(txt)
            r.font.name = "Times New Roman"
            r.font.size = Pt(12.5)
            if r_idx == 0:
                r.bold = True

    doc.save(OUT_DOCX)
    print("SAVED KHBD:", OUT_DOCX)


if __name__ == "__main__":
    build()
