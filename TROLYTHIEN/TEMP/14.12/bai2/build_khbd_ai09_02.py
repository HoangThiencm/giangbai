# -*- coding: utf-8 -*-
"""
Tao KHBD Word (.docx) dong bo 100% voi bo 14 slide PPTX:
Bai 2. AI tac dong den xa hoi (Giao duc Tri tue nhan tao 9 - 1 tiet)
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
OUT_DOCX = os.path.join(OUT_DIR, "AI09.02_Bai2_AI_tac_dong_den_xa_hoi_KHBD_1Tiet.docx")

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
    header = section.header
    hp = header.paragraphs[0]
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
    hp._element.getparent().remove(hp._element)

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

    c_left, c_right = tbl.rows[1].cells[0], tbl.rows[1].cells[1]
    c_left.width, c_right.width = widths[0], widths[1]
    set_cell_margins(c_left, top=80, bottom=80, left=100, right=100)
    set_cell_margins(c_right, top=80, bottom=80, left=100, right=100)

    def fill_cell(cell, blocks):
        first = True
        for blk in blocks:
            p = cell.paragraphs[0] if first else cell.add_paragraph()
            first = False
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

    add_para(doc, [("KẾ HOẠCH BÀI DẠY", True, False, NAVY_RGB, 14)],
             align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=2)
    add_para(doc, [("BÀI 2. AI TÁC ĐỘNG ĐẾN XÃ HỘI", True, False, NAVY_RGB, 14)],
             align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=4)
    add_para(doc, [
        ("Môn học/HĐGD: ", True, False), ("Giáo dục Trí tuệ nhân tạo   |   ", False, False),
        ("Lớp: ", True, False), ("9   |   ", False, False),
        ("Thời lượng: ", True, False), ("01 tiết (42 phút dạy + 3 phút dự phòng)", False, False)
    ], align=WD_ALIGN_PARAGRAPH.CENTER, space_before=0, space_after=8)

    # I. MUC TIEU
    add_section_heading(doc, "I. MỤC TIÊU")
    add_sub_heading(doc, "1. Về kiến thức")
    add_bullet(doc, "", "Nêu được dẫn chứng cụ thể về ứng dụng và lợi ích của AI trong các lĩnh vực: Y tế, Nông nghiệp và Giao thông đô thị.")
    add_bullet(doc, "", "Hiểu được sự chuyển dịch thị trường lao động do AI (thu hẹp công việc lặp lại, mở ra ngành nghề kỹ năng số mới) và 2 lí do cốt lõi khiến AI có tác động lớn đến xã hội.")

    add_sub_heading(doc, "2. Về năng lực")
    add_bullet(doc, "", "Giải thích được vì sao AI có tác động lớn đến đời sống, sản xuất và giải quyết các bài toán toàn cầu (bảo vệ tài nguyên thiên nhiên, môi trường).")
    add_bullet(doc, "", "Đề xuất được các năng lực đặc thù của con người cần rèn luyện để thích ứng với thị trường lao động kỉ nguyên AI.")

    add_sub_heading(doc, "3. Về phẩm chất")
    add_bullet(doc, "Chăm chỉ và có trách nhiệm: ", "Tự giác rèn luyện tư duy số, chủ động thích ứng nghề nghiệp tương lai và có ý thức bảo vệ môi trường.")

    # II. THIET BI DAY HOC
    add_section_heading(doc, "II. THIẾT BỊ DẠY HỌC VÀ HỌC LIỆU")
    add_bullet(doc, "Giáo viên: ", "Máy tính, máy chiếu; Bộ bài giảng PowerPoint 14 slide đồng bộ 1 tiết (AI09.02_Bai2_AI_tac_dong_den_xa_hoi_1Tiet.pptx); SGK Giáo dục Trí tuệ nhân tạo 9 (trang 9 – 10); Phiếu học tập số 1 (Hoạt động 3).")
    add_bullet(doc, "Học sinh: ", "SGK Giáo dục Trí tuệ nhân tạo 9, vở ghi, bút viết.")

    # III. TIEN TRINH DAY HOC
    add_section_heading(doc, "III. TIẾN TRÌNH DẠY HỌC")

    # --- HOAT DONG 1 ---
    add_sub_heading(doc, "1. Hoạt động 1: Khởi động (4 phút — Slide 1, 2)")
    add_bullet(doc, "a) Mục tiêu: ", "Kết nối trải nghiệm hằng ngày của HS với ứng dụng AI, tạo hứng thú bước vào bài học.")
    add_bullet(doc, "b) Nội dung: ", "Quan sát hình minh họa các ứng dụng AI quen thuộc (Slide 2) và trả lời nhanh 1 câu hỏi gợi mở.")
    add_bullet(doc, "c) Sản phẩm: ", "Câu trả lời miệng của HS về ít nhất 1 ứng dụng AI quen thuộc và lợi ích của nó.")
    add_bullet(doc, "d) Tổ chức thực hiện: ", "")

    add_activity_table(
        doc,
        left_blocks=[
            {"runs": [("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 1, 2): ", True),
                      ("GV giới thiệu mục tiêu bài học (Slide 1), chiếu hình ảnh FaceID, gợi ý mạng xã hội, bản đồ số (Slide 2) và hỏi: ", False),
                      ("“Kể tên 1 ứng dụng AI mà em hoặc gia đình đang dùng hằng ngày và cho biết nó giúp ích điều gì?”", False, True)]},
            {"runs": [("Bước 2. Thực hiện nhiệm vụ (1 phút): ", True),
                      ("HS suy nghĩ cá nhân và liên hệ thực tế cuộc sống hằng ngày.", False)]},
            {"runs": [("Bước 3. Báo cáo, thảo luận (1 phút): ", True),
                      ("GV gọi nhanh 2 HS chia sẻ (ví dụ: mở khóa khuôn mặt nhanh hơn, Google Maps chỉ đường tránh kẹt xe, dịch ngoại ngữ...).", False)]},
            {"runs": [("Bước 4. Kết luận, dẫn vào bài (1 phút): ", True),
                      ("GV nhận xét và dẫn dắt: AI không chỉ hiện diện trong điện thoại mà đang làm thay đổi sâu rộng Y tế, Nông nghiệp, Giao thông và thị trường việc làm → Vào Bài 2.", False)]},
        ],
        right_blocks=[
            {"runs": [("Dự kiến câu trả lời HS:", True, False, NAVY_RGB)]},
            {"runs": [("- FaceID mở khóa điện thoại nhanh chóng.", False)]},
            {"runs": [("- Bản đồ số tìm đường đi ngắn nhất, tránh ùn tắc.", False)]},
            {"runs": [("- Ứng dụng dịch ngôn ngữ, trợ lí học tập.", False)]},
        ]
    )

    # --- HOAT DONG 2 ---
    add_sub_heading(doc, "2. Hoạt động 2: Khám phá 1 — Ứng dụng AI trong 3 lĩnh vực đời sống (10 phút — Slide 3 đến Slide 5)")
    add_bullet(doc, "a) Mục tiêu: ", "Nêu được dẫn chứng cụ thể và lợi ích nổi bật của AI trong Y tế, Nông nghiệp và Giao thông đô thị.")
    add_bullet(doc, "b) Nội dung: ", "Thảo luận cặp đôi đọc mục Khám phá (SGK trang 9 / Slide 3), báo cáo, rút ra điểm chung và ghi bài (Slide 4, 5).")
    add_bullet(doc, "c) Sản phẩm: ", "Bảng/ý trả lời cặp đôi và phần ghi vở Mục 1 của HS.")
    add_bullet(doc, "d) Tổ chức thực hiện: ", "")

    add_activity_table(
        doc,
        left_blocks=[
            {"runs": [("Bước 1. Chuyển giao nhiệm vụ (1 phút — Slide 3): ", True),
                      ("GV chiếu minh họa 3 lĩnh vực trên Slide 3 và giao nhiệm vụ cặp đôi (3 phút, dựa vào SGK trang 9): Chỉ ra 1 ứng dụng cụ thể của AI và 1 lợi ích nổi bật trong mỗi lĩnh vực: Y tế, Nông nghiệp, Giao thông đô thị.", False)]},
            {"runs": [("Bước 2. Thực hiện nhiệm vụ (3 phút): ", True),
                      ("HS đọc nhanh kênh chữ SGK trang 9, trao đổi cặp đôi theo các từ khóa (quét phim X-quang, Drone camera AI, camera giao thông).", False)]},
            {"runs": [("Bước 3. Báo cáo, thảo luận (3 phút — Slide 4): ", True),
                      ("GV gọi 2 – 3 cặp đôi trình bày lần lượt 3 lĩnh vực; bấm hiệu ứng chốt từng cột trên Slide 4 và hỏi thêm 1 câu mở rộng: ", False),
                      ("“Điểm chung nào giúp AI làm việc hiệu quả vượt trội ở cả 3 lĩnh vực?”", False, True),
                      (" (Xử lí dữ liệu lớn cực nhanh, làm việc liên tục, độ chính xác cao).", False)]},
            {"runs": [("Bước 4. Kết luận và Ghi bài (3 phút — Slide 5): ", True),
                      ("GV bấm hiện lần lượt 3 ý ", False), ("✎ GHI BÀI", True, False, NAVY_RGB),
                      (" trên Slide 5, yêu cầu HS ghi tóm tắt vào vở.", False)]},
        ],
        right_blocks=[
            {"runs": [("✎ GHI BÀI — 1. Ứng dụng AI trong đời sống (Slide 5):", True, False, NAVY_RGB)]},
            {"runs": [("- Y tế: ", True), ("Quét phim X-quang, phát hiện sớm nốt mờ ung thư nhanh và chính xác, hỗ trợ bác sĩ chẩn đoán.", False)], "li": 0.3},
            {"runs": [("- Nông nghiệp: ", True), ("Drone gắn camera AI phát hiện sâu bệnh, phun thuốc đúng vị trí, giảm lượng hóa chất.", False)], "li": 0.3},
            {"runs": [("- Giao thông đô thị: ", True), ("Camera AI điều khiển đèn giao thông theo thời gian thực; hỗ trợ phanh khẩn cấp, lái xe an toàn.", False)], "li": 0.3},
        ]
    )

    # --- HOAT DONG 3 ---
    add_sub_heading(doc, "3. Hoạt động 3: Khám phá 2 — Chuyển dịch thị trường lao động do AI (11 phút — Slide 6 đến Slide 8)")
    add_bullet(doc, "a) Mục tiêu: ", "Phân biệt được công việc lặp lại bị thay thế với các ngành nghề kỹ năng số mới; rút ra 2 lí do cốt lõi giải thích vì sao AI tác động lớn đến xã hội.")
    add_bullet(doc, "b) Nội dung: ", "Thảo luận nhóm theo 2 dãy (SGK trang 10 / Slide 6 — Phiếu học tập số 1), đối chiếu (Slide 7) và chốt ghi bài (Slide 8).")
    add_bullet(doc, "c) Sản phẩm: ", "Phiếu học tập số 1 của 2 dãy và phần ghi vở Mục 2 của HS.")
    add_bullet(doc, "d) Tổ chức thực hiện: ", "")

    add_activity_table(
        doc,
        left_blocks=[
            {"runs": [("Bước 1. Chuyển giao nhiệm vụ (2 phút — Slide 6): ", True),
                      ("GV chiếu sơ đồ chuyển dịch nghề nghiệp (Slide 6) và chia lớp theo 2 dãy, làm việc nhóm 4 HS trong ", False), ("3 phút", True), (" (đọc mục Thị trường lao động, SGK trang 10):", False)]},
            {"runs": [("- Dãy 1: Nêu các công việc lặp lại, thủ công có nguy cơ bị AI thay thế/thu hẹp.", False)], "li": 0.4},
            {"runs": [("- Dãy 2: Liệt kê các ngành nghề kỹ năng số mới đang phát triển mạnh nhờ AI.", False)], "li": 0.4},
            {"runs": [("Bước 2. Thực hiện nhiệm vụ (3 phút): ", True),
                      ("HS đọc SGK trang 10, điền nhanh vào Phiếu học tập số 1. GV lưu ý HS phân biệt rõ giữa “lập trình AI” và “quản trị hệ thống thông minh”.", False)]},
            {"runs": [("Bước 3. Báo cáo, thảo luận (3 phút — Slide 7): ", True),
                      ("Đại diện 1 nhóm Dãy 1 và 1 nhóm Dãy 2 báo cáo; GV bấm hiện bảng đối chiếu trên Slide 7 và hỏi chốt tư duy: ", False),
                      ("“Vì sao AI dễ thay thế việc nhập liệu, dịch thô nhưng khó thay thế quản trị hệ thống hay thiết kế sáng tạo?”", False, True)]},
            {"runs": [("Bước 4. Kết luận và Ghi bài (3 phút — Slide 8): ", True),
                      ("GV bấm hiện phần ", False), ("✎ GHI BÀI", True, False, NAVY_RGB),
                      (" trên Slide 8 gồm sự chuyển dịch lao động và 2 trụ cột lí giải tác động lớn của AI đến xã hội.", False)]},
        ],
        right_blocks=[
            {"runs": [("✎ GHI BÀI — 2. Chuyển dịch lao động & Tác động xã hội (Slide 8):", True, False, NAVY_RGB)]},
            {"runs": [("- Việc làm thu hẹp/thay thế: ", True), ("Công việc thủ công, lặp lại, xử lí giấy tờ, dịch thuật thô, bán hàng đơn giản.", False)], "li": 0.3},
            {"runs": [("- Ngành nghề mới mở ra: ", True), ("Huấn luyện dữ liệu AI, Lập trình AI, Phân tích dữ liệu, Thiết kế nội dung số, Quản trị hệ thống thông minh.", False)], "li": 0.3},
            {"runs": [("- 2 lí do AI tác động lớn đến xã hội: ", True), ("(1) Thay đổi mạnh phương thức lao động, sản xuất; (2) Hỗ trợ giải quyết các bài toán toàn cầu (y tế, môi trường, đô thị).", False)], "li": 0.3},
        ]
    )

    # --- HOAT DONG 4 ---
    add_sub_heading(doc, "4. Hoạt động 4: Luyện tập — Bảo vệ môi trường và Kiểm tra nhanh (10 phút — Slide 9 đến Slide 12)")
    add_bullet(doc, "a) Mục tiêu: ", "Nêu được dẫn chứng AI bảo vệ môi trường (Luyện tập 1, SGK trang 10) và củng cố kiến thức qua 2 câu trắc nghiệm chọn lọc.")
    add_bullet(doc, "b) Nội dung: ", "Làm cá nhân Luyện tập 1 (Slide 9 – 10) và trả lời nhanh 2 câu trắc nghiệm (Slide 11 – 12).")
    add_bullet(doc, "c) Sản phẩm: ", "2 dẫn chứng cụ thể trong vở và câu trả lời trắc nghiệm của HS.")
    add_bullet(doc, "d) Tổ chức thực hiện: ", "")

    add_activity_table(
        doc,
        left_blocks=[
            {"runs": [("Bước 1. Giao nhiệm vụ Luyện tập 1 (1 phút — Slide 9): ", True),
                      ("GV chiếu yêu cầu Luyện tập 1 (SGK trang 10): ", False),
                      ("“Nêu 2 dẫn chứng cụ thể chứng minh AI giúp con người bảo vệ tài nguyên thiên nhiên và môi trường sống.”", False, True)]},
            {"runs": [("Bước 2. Thực hiện nhiệm vụ (3 phút): ", True),
                      ("HS làm việc cá nhân, kết hợp kiến thức vừa học ở Hoạt động 2 để viết 2 dẫn chứng ngắn gọn vào vở.", False)]},
            {"runs": [("Bước 3. Báo cáo & Chốt Luyện tập 1 (3 phút — Slide 10): ", True),
                      ("GV gọi 2 – 3 HS nêu các dẫn chứng khác nhau → Bấm lần lượt hiện 3 thẻ chốt trên Slide 10.", False)]},
            {"runs": [("Bước 4. Kiểm tra nhanh 2 câu trắc nghiệm (3 phút — Slide 11, 12): ", True),
                      ("GV chiếu Câu 1 (AI trong Y tế) và Câu 2 (Nhóm việc làm dễ bị thay thế). HS giơ tay chọn A/B/C/D → GV mới bấm hiện đáp án đúng và giải thích ngắn.", False)]},
        ],
        right_blocks=[
            {"runs": [("Đáp án Luyện tập 1 (Slide 10):", True, False, NAVY_RGB)]},
            {"runs": [("- Drone AI phun thuốc đúng điểm sâu bệnh → giảm hóa chất ngấm đất, nước.", False)], "li": 0.3},
            {"runs": [("- Camera AI điều phối giao thông → giảm ùn tắc, giảm khí thải độc hại.", False)], "li": 0.3},
            {"runs": [("- AI quản lí năng lượng đô thị xanh → tiết kiệm điện, nước.", False)], "li": 0.3},
            {"runs": [("Đáp án kiểm tra nhanh (Slide 11 – 12):", True, False, NAVY_RGB)], "sb": 5},
            {"runs": [("Câu 1: C   |   Câu 2: B", True)]},
        ]
    )

    # --- HOAT DONG 5 ---
    add_sub_heading(doc, "5. Hoạt động 5: Vận dụng — Rèn luyện năng lực bản thân và Dặn dò (7 phút — Slide 13, 14)")
    add_bullet(doc, "a) Mục tiêu: ", "Đề xuất được các năng lực đặc thù của con người mà AI không thay thế hoàn toàn và hành động cụ thể cho bản thân.")
    add_bullet(doc, "b) Nội dung: ", "Thực hiện bài tập Vận dụng (Luyện tập 2, SGK trang 10 — Slide 13) và nhận nhiệm vụ về nhà (Slide 14).")
    add_bullet(doc, "c) Sản phẩm: ", "3 năng lực đặc thù + 1 hành động cụ thể HS ghi trong vở.")
    add_bullet(doc, "d) Tổ chức thực hiện: ", "")

    add_activity_table(
        doc,
        left_blocks=[
            {"runs": [("Bước 1. Giao nhiệm vụ Vận dụng (1 phút — Slide 13): ", True),
                      ("GV nêu câu hỏi (Luyện tập 2, SGK trang 10): ", False),
                      ("“Em cần rèn luyện ít nhất 3 năng lực đặc thù nào của con người mà AI không thể thay thế hoàn toàn? Nêu 1 việc cụ thể em làm ngay từ hôm nay.”", False, True)]},
            {"runs": [("Bước 2. Thực hiện nhiệm vụ (2 phút): ", True),
                      ("HS viết nhanh 3 gạch đầu dòng và 1 hành động cụ thể vào vở.", False)]},
            {"runs": [("Bước 3. Báo cáo, thảo luận (2 phút — Slide 13): ", True),
                      ("GV gọi 2 HS chia sẻ; gợi mở nhanh sự khác biệt giữa tranh/nhạc do AI tạo và do con người sáng tạo (cảm xúc, chiều sâu trải nghiệm) → Bấm hiện khung chốt 3 nhóm năng lực.", False)]},
            {"runs": [("Bước 4. Tổng kết & Dặn dò (2 phút — Slide 14): ", True),
                      ("GV chốt thông điệp bài học và giao nhiệm vụ về nhà: tìm hiểu 1 ví dụ thực tế ứng dụng AI tại địa phương hoặc Việt Nam ghi vào vở; đọc trước Bài 3.", False)]},
        ],
        right_blocks=[
            {"runs": [("Năng lực con người cần rèn luyện (Slide 13):", True, False, NAVY_RGB)]},
            {"runs": [("- Tư duy sáng tạo & Tư duy phản biện.", False)], "li": 0.3},
            {"runs": [("- Cảm xúc xã hội, sự thấu cảm và giao tiếp.", False)], "li": 0.3},
            {"runs": [("- Giải quyết vấn đề phức tạp & Ý thức đạo đức.", False)], "li": 0.3},
            {"runs": [("Thông điệp bài học (Slide 14):", True, False, NAVY_RGB)], "sb": 5},
            {"runs": [("“Dùng AI thông minh để hỗ trợ tư duy — không để AI suy nghĩ thay chính mình!”", True, True)]},
        ]
    )

    add_para(doc, [("Ghi chú thời lượng: ", True, True),
                   ("Tổng thời gian giảng dạy là 42 phút (4 + 10 + 11 + 10 + 7), dự phòng 3 phút cho ổn định lớp, chuyển slide và HS hoàn thiện ghi chép — bảo đảm không cháy giáo án trong 1 tiết 45 phút.", False, True)],
             align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=6, space_after=8)

    # PHU LUC: PHIEU HOC TAP SO 1
    add_section_heading(doc, "PHỤ LỤC: PHIẾU HỌC TẬP SỐ 1 (DÙNG CHO HOẠT ĐỘNG 3 — 3 PHÚT)")
    ptbl = doc.add_table(rows=3, cols=2)
    ptbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(ptbl, color="5B9BD5", sz="6")

    rows_data = [
        ("Nhóm: ............................   Lớp: 9....", "Dãy:   ☐ Dãy 1 (Việc làm thu hẹp)     ☐ Dãy 2 (Ngành nghề mới)"),
        ("1. Nhiệm vụ theo dãy (đọc SGK trang 10):\n- Dãy 1: Liệt kê 3 công việc lặp lại có nguy cơ bị AI thay thế.\n- Dãy 2: Liệt kê 3 ngành nghề kỹ năng số mới mở ra nhờ AI.", "Trả lời ngắn gọn:\n1. ..................................................................\n2. ..................................................................\n3. .................................................................."),
        ("2. Câu hỏi tư duy chung:\nVì sao AI dễ thay thế công việc lặp lại nhưng khó thay thế công việc sáng tạo?", ".....................................................................\n....................................................................."),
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
    print("SAVED KHBD BAI 2:", OUT_DOCX)


if __name__ == "__main__":
    build()
