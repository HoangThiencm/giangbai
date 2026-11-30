# -*- coding: utf-8 -*-
"""
Xây dựng Báo cáo Chuyên đề / Biện pháp nâng cao chất lượng giảng dạy chuẩn SKKN (4 phần, QĐ 6792/QĐ-SGDĐT)
theo VĂN PHONG SƯ PHẠM THỰC CHẤT (giáo viên tổ chức dạy học, xử lý xung đột nhận thức, kịch bản GV–HS,
phiếu học tập, rubric đánh giá STEM), KHÔNG viết kiểu giới thiệu phần mềm.
Chuẩn thể thức Nghị định 30/2020/NĐ-CP & Header/Footer xanh dương #5B9BD5.
"""
import os
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

BASE_DIR = r"c:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\ChuyenDe_Toan6_CoBinh_HoanThien"
ORIG_DIR = r"c:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\build_binh_imgs\orig"
SHOT_DIR = r"c:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\build_binh_imgs\shot"
QR_DIR = r"c:\Users\HoangThien\Documents\GitHub\giangbai\TROLYTHIEN\TEMP\build_binh_imgs\qr"
OUT_DOCX = os.path.join(BASE_DIR, "Chuyen_De_Toan6_Nam_Hoc_2026_2027.docx")
WEB_BASE = "https://www.hoangthiencm.id.vn/doixung6/"

BLUE_BORDER = "5B9BD5"
GRAY_HEADER = "F2F2F2"
BOX_BG = "F4F8FC"
DIALOG_BG = "F8FAFC"


def set_cell_borders(cell, **kwargs):
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in ('top', 'left', 'bottom', 'right'):
        edge_data = kwargs.get(edge)
        if edge_data is not None:
            tag = 'w:{}'.format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key, val in edge_data.items():
                element.set(qn('w:{}'.format(key)), str(val))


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
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def set_no_borders(table):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>'
    )
    tblPr.append(borders)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:cantSplit'))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:tblHeader'))


def add_page_number_field(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


def format_run(run, size=13, bold=False, italic=False, color=None):
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color:
        run.font.color.rgb = RGBColor(*color)


def add_body_p(doc, text, bold=False, italic=False, indent=True, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=2, space_after=3):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = 1.2
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Inches(0.5)
    format_run(p.add_run(text), 13, bold, italic)
    return p


def add_lead_p(doc, lead, body, indent=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.2
    pf.space_before = Pt(2)
    pf.space_after = Pt(3)
    if indent:
        pf.first_line_indent = Inches(0.5)
    format_run(p.add_run(lead), 13, bold=True)
    format_run(p.add_run(body), 13, bold=False)
    return p


def add_heading_p(doc, text, level=1):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing = 1.2
    pf.keep_with_next = True
    if level == 1:
        pf.space_before = Pt(10)
        pf.space_after = Pt(4)
        pf.first_line_indent = Inches(0)
        format_run(p.add_run(text), 13, bold=True, color=(15, 45, 95))
    elif level == 2:
        pf.space_before = Pt(8)
        pf.space_after = Pt(3)
        pf.first_line_indent = Inches(0.5)
        format_run(p.add_run(text), 13, bold=True)
    else:
        pf.space_before = Pt(5)
        pf.space_after = Pt(2)
        pf.first_line_indent = Inches(0.5)
        format_run(p.add_run(text), 13, bold=True, italic=True)
    return p


def add_callout_box(doc, title, lines, bg=BOX_BG, accent="2563EB"):
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_no_borders(tbl)
    row = tbl.rows[0]
    set_row_cant_split(row)
    cell = row.cells[0]
    cell.width = Cm(16.2)
    set_cell_shading(cell, bg)
    set_cell_borders(
        cell,
        top={"val": "single", "sz": "4", "space": "0", "color": "CBD5E1"},
        bottom={"val": "single", "sz": "4", "space": "0", "color": "CBD5E1"},
        right={"val": "single", "sz": "4", "space": "0", "color": "CBD5E1"},
        left={"val": "single", "sz": "16", "space": "0", "color": accent},
    )
    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(3)
    p0.paragraph_format.space_after = Pt(2)
    format_run(p0.add_run(title), size=11.5, bold=True, color=(30, 58, 138))
    for lead, txt in lines:
        p = cell.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.space_before = Pt(1)
        p.paragraph_format.space_after = Pt(2)
        if lead:
            format_run(p.add_run(lead), size=11, bold=True)
        format_run(p.add_run(txt), size=11, italic=(not lead))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2)


def add_figure(doc, folder, filename, caption, width_in=5.3):
    path = os.path.join(folder, filename)
    if not os.path.exists(path):
        raise FileNotFoundError(f"Thiếu ảnh minh họa: {path}")
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(4)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(path, width=Inches(width_in))
    if caption:
        p_cap = doc.add_paragraph()
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(5)
        format_run(p_cap.add_run(caption), size=11.5, italic=True)


def add_link_qr_table(doc, title, link_text, qr_filename=None, qr_dir=ORIG_DIR):
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color="94A3B8", sz="4")
    row = tbl.rows[0]
    set_row_cant_split(row)
    c0, c1 = row.cells
    c0.width, c1.width = Cm(11.6), Cm(4.6)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p0 = c0.paragraphs[0]
    p0.paragraph_format.space_before = Pt(3)
    p0.paragraph_format.space_after = Pt(3)
    p0.paragraph_format.line_spacing = 1.15
    format_run(p0.add_run(title + "\n"), size=11, bold=True)
    format_run(p0.add_run(link_text), size=10.5, color=(29, 78, 216))

    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(3)
    p1.paragraph_format.space_after = Pt(2)
    if qr_filename and os.path.exists(os.path.join(qr_dir, qr_filename)):
        p1.add_run().add_picture(os.path.join(qr_dir, qr_filename), width=Inches(1.2))
        p_sub = c1.add_paragraph()
        p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_sub.paragraph_format.space_before = Pt(0)
        p_sub.paragraph_format.space_after = Pt(2)
        format_run(p_sub.add_run("Mã QR truy cập"), size=10, italic=True)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2)


def add_styled_table(doc, headers, rows, col_widths_cm, center_cols=None):
    center_cols = set(center_cols or [])
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table, color="000000", sz="4")
    hdr = table.rows[0]
    set_row_cant_split(hdr)
    set_row_header(hdr)
    for i, h in enumerate(headers):
        cell = hdr.cells[i]
        cell.width = Cm(col_widths_cm[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, GRAY_HEADER)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        format_run(p.add_run(h), size=11, bold=True)

    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        set_row_cant_split(row)
        is_total = (r_idx == len(rows) - 1 and any(k in row_data[0] for k in ("Tổng", "Khối 6")))
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            cell.width = Cm(col_widths_cm[c_idx])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if is_total:
                set_cell_shading(cell, "F8FAFC")
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15
            format_run(p.add_run(val), size=11, bold=is_total)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(3)
    return table


def setup_page_and_hf(doc):
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(3.0)
    sec.right_margin = Cm(1.5)
    sec.different_first_page_header_footer = True

    header = sec.header
    header.paragraphs[0].paragraph_format.space_after = Pt(0)
    htbl = header.add_table(rows=1, cols=2, width=Cm(16.5))
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_no_borders(htbl)
    c0, c1 = htbl.rows[0].cells
    c0.width, c1.width = Cm(8.25), Cm(8.25)
    for c in (c0, c1):
        set_cell_borders(c, bottom={"val": "single", "sz": "6", "space": "0", "color": BLUE_BORDER})
    c0.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
    format_run(c0.paragraphs[0].add_run("Trường THCS Trần Phú"), size=11)
    c1.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    format_run(c1.paragraphs[0].add_run("Nhóm tác giả: H.T. Thiên – T. Sáng – L.T. Bình"), size=10.5)

    footer = sec.footer
    footer.paragraphs[0].paragraph_format.space_after = Pt(0)
    ftbl = footer.add_table(rows=1, cols=3, width=Cm(16.5))
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_no_borders(ftbl)
    f0, f1, f2 = ftbl.rows[0].cells
    f0.width, f1.width, f2.width = Cm(6.6), Cm(4.1), Cm(5.8)
    for c in (f0, f1, f2):
        set_cell_borders(c, top={"val": "single", "sz": "6", "space": "0", "color": BLUE_BORDER})
    f0.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.LEFT
    format_run(f0.paragraphs[0].add_run("Môn: Toán – Hình học 6"), size=11)
    p1 = f1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    format_run(p1.add_run("- Trang "), size=11)
    r_pg = p1.add_run()
    format_run(r_pg, size=11)
    add_page_number_field(r_pg)
    format_run(p1.add_run("-"), size=11)
    f2.paragraphs[0].alignment = WD_ALIGN_PARAGRAPH.RIGHT
    format_run(f2.paragraphs[0].add_run("Năm học: 2026-2027"), size=11)


def build():
    doc = Document()
    setup_page_and_hf(doc)

    # ================= TRANG BÌA =================
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_no_borders(tbl)
    c0, c1 = tbl.rows[0].cells
    c0.width, c1.width = Cm(8.5), Cm(8.0)
    p0 = c0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    format_run(p0.add_run("UBND XÃ XUÂN ĐÔNG\n"), size=13)
    format_run(p0.add_run("TRƯỜNG THCS TRẦN PHÚ"), size=13, bold=True)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    format_run(p1.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\n"), size=12, bold=True)
    format_run(p1.add_run("Độc lập – Tự do – Hạnh phúc"), size=12, bold=True)

    for _ in range(3):
        doc.add_paragraph()

    pt = doc.add_paragraph()
    pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
    format_run(pt.add_run("BÁO CÁO CHUYÊN ĐỀ – BIỆN PHÁP NÂNG CAO CHẤT LƯỢNG GIẢNG DẠY"), size=15, bold=True, color=(15, 45, 95))

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_sub.paragraph_format.space_before = Pt(14)
    p_sub.paragraph_format.space_after = Pt(14)
    p_sub.paragraph_format.line_spacing = 1.35
    format_run(
        p_sub.add_run(
            "ỨNG DỤNG TRÍ TUỆ NHÂN TẠO (AI) VÀ HỌC LIỆU MÔ PHỎNG TƯƠNG TÁC "
            "TRONG DẠY HỌC NỘI DUNG “TÍNH ĐỐI XỨNG CỦA HÌNH PHẲNG” "
            "NHẰM TĂNG CƯỜNG TÍNH TRỰC QUAN VÀ HỨNG THÚ HỌC TẬP CHO HỌC SINH LỚP 6"
        ),
        size=14, bold=True
    )

    for _ in range(2):
        doc.add_paragraph()

    info = doc.add_table(rows=5, cols=2)
    info.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_no_borders(info)
    meta_rows = [
        ("Nhóm tác giả:", "1. Hoàng Tấn Thiên\n2. Trần Sáng\n3. Lê Thị Bình"),
        ("Tổ chuyên môn:", "Tổ Toán – Tin"),
        ("Đơn vị công tác:", "Trường THCS Trần Phú, xã Xuân Đông, thành phố Đồng Nai"),
        ("Đối tượng áp dụng:", "Học sinh khối 6 (SGK Toán 6 – Kết nối tri thức với cuộc sống)"),
        ("Năm học thực hiện:", "Năm học 2026 – 2027"),
    ]
    for idx, (k, v) in enumerate(meta_rows):
        row = info.rows[idx]
        row.cells[0].width, row.cells[1].width = Cm(5.6), Cm(10.6)
        pk = row.cells[0].paragraphs[0]
        pk.paragraph_format.space_before = Pt(3)
        pk.paragraph_format.space_after = Pt(3)
        format_run(pk.add_run(k), size=13, bold=True)
        pv = row.cells[1].paragraphs[0]
        pv.paragraph_format.space_before = Pt(3)
        pv.paragraph_format.space_after = Pt(3)
        pv.paragraph_format.line_spacing = 1.25
        format_run(pv.add_run(v), size=13)

    for _ in range(3):
        doc.add_paragraph()
    p_ft = doc.add_paragraph()
    p_ft.alignment = WD_ALIGN_PARAGRAPH.CENTER
    format_run(p_ft.add_run("Xuân Đông, năm học 2026 – 2027"), size=13, italic=True)
    doc.add_page_break()

    # ================= PHẦN 1: ĐẶT VẤN ĐỀ =================
    add_heading_p(doc, "PHẦN 1: ĐẶT VẤN ĐỀ", level=1)

    add_heading_p(doc, "1.1. Lý do chọn biện pháp", level=2)
    add_body_p(
        doc,
        "Trong Chương trình Giáo dục phổ thông 2018 môn Toán lớp 6 (bộ sách Kết nối tri thức với cuộc sống), "
        "Chương V “Tính đối xứng của hình phẳng trong tự nhiên” gồm Bài 21 (Hình có trục đối xứng), Bài 22 "
        "(Hình có tâm đối xứng) và bài Luyện tập chung thuộc mạch Hình học trực quan. Chương học này không yêu cầu "
        "học sinh chứng minh suy diễn chặt chẽ, mà chú trọng rèn khả năng quan sát, dự đoán, thực hành gấp hình, "
        "quay hình 180° để nhận biết trục đối xứng, tâm đối xứng và vận dụng vào thực tiễn."
    )
    add_body_p(
        doc,
        "Tuy nhiên, qua nhiều năm trực tiếp giảng dạy Toán 6 tại Trường THCS Trần Phú, nhóm tác giả nhận thấy rào cản lớn nhất "
        "của học sinh lớp 6 không nằm ở việc ghi nhớ định nghĩa, mà nằm ở thao tác tưởng tượng trong không gian. "
        "Khi chỉ quan sát hình tĩnh trên bảng hoặc sách giáo khoa, các em rất dễ mắc ba sai lầm dai dẳng: (1) thấy đường chéo "
        "chia hình chữ nhật thành hai tam giác bằng nhau nên kết luận nhầm đường chéo là trục đối xứng; (2) nhầm hình bình hành "
        "có trục đối xứng; (3) lúng túng khi dựng nửa hình còn thiếu trên giấy kẻ ô vuông (như Bài 5.9, 5.13, 5.14 SGK), nhất là "
        "khi trục đối xứng nằm ngang hoặc phải lấy đối xứng qua tâm O."
    )
    add_body_p(
        doc,
        "Trước yêu cầu đổi mới phương pháp dạy học và chuyển đổi số giáo dục, Trí tuệ nhân tạo (AI) giúp giáo viên không chỉ "
        "tạo học liệu trực quan phong phú mà còn tự xây dựng được các mô phỏng tương tác chuẩn xác về mặt toán học để học sinh "
        "trực tiếp thao tác, kiểm chứng dự đoán và tự phát hiện lỗi sai ngay trong tiết học. Vì vậy, nhóm tác giả lựa chọn nghiên cứu và "
        "áp dụng biện pháp: “Ứng dụng Trí tuệ nhân tạo (AI) và học liệu mô phỏng tương tác trong dạy học nội dung ‘Tính đối xứng "
        "của hình phẳng’ nhằm tăng cường tính trực quan và hứng thú học tập cho học sinh lớp 6”."
    )

    add_heading_p(doc, "1.2. Thực trạng trước khi áp dụng biện pháp", level=2)
    add_lead_p(
        doc, "Thuận lợi: ",
        "Phòng học của Trường THCS Trần Phú được trang bị tivi/máy chiếu đầy đủ; Tổ chuyên môn Toán – Tin thường xuyên sinh hoạt "
        "chuyên đề đổi mới phương pháp và ứng dụng công nghệ thông tin. Học sinh lớp 6 có tinh thần tò mò, thích quan sát các hình "
        "ảnh gần gũi trong tự nhiên (con bướm, lá phong, bông tuyết, chong chóng) và hào hứng khi được trực tiếp lên bảng thực hành."
    )
    add_lead_p(
        doc, "Khó khăn và tồn tại trước khi áp dụng: ",
        "Trước khi đổi mới, chúng tôi chủ yếu dùng tranh ảnh trong sách giáo khoa, bài trình chiếu PowerPoint kết hợp cắt gấp giấy thủ công. "
        "Cách dạy này bộc lộ ba tồn tại rõ rệt:"
    )
    add_body_p(
        doc,
        "- Một là, hình vẽ tĩnh khó hóa giải ngộ nhận của học sinh: Khi một học sinh khẳng định đường chéo hình chữ nhật là trục "
        "đối xứng, việc giải thích bằng lời rất khó thuyết phục cả lớp, còn cắt gấp giấy thủ công tại chỗ lại tốn thời gian và "
        "học sinh ngồi bàn cuối khó quan sát rõ."
    )
    add_body_p(
        doc,
        "- Hai là, khó cá thể hóa phản hồi khi học sinh thực hành vẽ hình: Với sĩ số 36–39 em/lớp, trong một tiết luyện tập 45 phút, "
        "giáo viên không thể đi chấm và chỉ ra từng ô vuông vẽ lệch cho mọi học sinh ở các bài tập dựng hình đối xứng."
    )
    add_body_p(
        doc,
        "- Ba là, các hoạt động củng cố và vận dụng còn thiên về làm bài tập giấy đơn điệu, chưa tạo được không khí thi đua học tập "
        "và chưa kết nối được kiến thức đối xứng với trải nghiệm sáng tạo mỹ thuật – STEM."
    )
    add_body_p(
        doc,
        "Khảo sát đầu vào qua Google Form và thống kê điểm kiểm tra đánh giá giữa học kì II năm học 2025 – 2026 trên 112 học sinh (làm cơ sở thực tiễn xây dựng và nâng cấp chuyên đề năm học 2026 – 2027) "
        "ba lớp 6/1 (36 HS), 6/2 (37 HS) và 6/3 (39 HS) cho thấy thực trạng cụ thể như sau:"
    )
    add_figure(
        doc, ORIG_DIR, "image1.png",
        "Hình 1. Kết quả khảo sát Google Form mức độ hứng thú của 112 học sinh trước khi áp dụng biện pháp",
        width_in=5.2
    )
    add_styled_table(
        doc,
        ["Lớp", "Sĩ số", "Chưa đạt\n(0 ≤ Đ < 5)", "Đạt\n(5 ≤ Đ < 6,5)", "Khá\n(6,5 ≤ Đ < 8)", "Tốt\n(8 ≤ Đ ≤ 10)", "Đạt trở lên\n(Đ ≥ 5)"],
        [
            ["6/1", "36", "4 (11,11%)", "9 (25,00%)", "7 (19,44%)", "16 (44,44%)", "32 (88,89%)"],
            ["6/2", "37", "7 (18,92%)", "8 (21,62%)", "8 (21,62%)", "14 (37,84%)", "30 (81,08%)"],
            ["6/3", "39", "5 (12,82%)", "5 (12,82%)", "11 (28,21%)", "18 (46,15%)", "34 (87,18%)"],
            ["Khối 6 (Tổng)", "112", "16 (14,29%)", "22 (19,64%)", "26 (23,21%)", "48 (42,86%)", "96 (85,71%)"],
        ],
        [2.4, 1.3, 2.5, 2.5, 2.5, 2.5, 2.5],
        center_cols=[0, 1, 2, 3, 4, 5, 6]
    )
    add_body_p(
        doc,
        "Thực trạng cho thấy chỉ có 32,1% học sinh đạt mức “Rất hứng thú”, tỷ lệ Chưa đạt còn 14,29% (16 em) và mức Tốt mới đạt 42,86%. "
        "Mục tiêu đặt ra của biện pháp là nâng tỷ lệ học sinh rất hứng thú lên trên 60%, giảm tỷ lệ chưa đạt xuống dưới 10% và tăng rõ rệt "
        "năng lực nhận diện, dựng hình đối xứng chính xác của học sinh."
    )

    # ================= PHẦN 2: NỘI DUNG BIỆN PHÁP =================
    add_heading_p(doc, "PHẦN 2: NỘI DUNG BIỆN PHÁP (GIẢI PHÁP THỰC HIỆN)", level=1)

    add_heading_p(doc, "2.0. Mục đích và định hướng tổ chức hệ thống 4 giải pháp sư phạm", level=2)
    add_body_p(
        doc,
        "Thay vì trình chiếu rời rạc nhiều ảnh và video AI trùng lặp về mục đích, nhóm tác giả thiết kế một mạch sư phạm gồm 04 giải pháp "
        "liên hoàn bám sát 04 hoạt động dạy học theo Công văn 5512 (Khởi động – Hình thành kiến thức – Luyện tập – Vận dụng). "
        "Trong đó, nguyên tắc xuyên suốt là: công nghệ và các ứng dụng web mô phỏng không làm thay tư duy của học sinh, mà đóng "
        "vai trò môi trường thí nghiệm để giáo viên tạo tình huống có vấn đề, giúp học sinh tự dự đoán, tự thao tác kiểm chứng và tự sửa lỗi sai."
    )
    add_styled_table(
        doc,
        ["TT", "Trọng tâm sư phạm của giải pháp", "Vấn đề thực trạng được giải quyết", "Học liệu hỗ trợ trực tiếp"],
        [
            ["1", "Khai thác học liệu đa phương tiện AI theo kỹ thuật “Dự đoán trước – Kiểm chứng sau”",
             "Khắc phục sự đơn điệu ở khâu khởi động; tránh lặp quy trình tạo ảnh/video rời rạc.",
             "Ảnh mẫu Gemini + 03 video ngắn (Sóc Bi, Gấp bướm, Quay chong chóng) kèm QR."],
            ["2", "Tổ chức phát hiện và giải quyết “xung đột nhận thức” về trục ĐX và tâm ĐX (Bài 21–22)",
             "Hóa giải tận gốc lỗi nhầm đường chéo hình chữ nhật, hình bình hành và lẫn lộn gấp – quay 180°.",
             "Phòng thí nghiệm Gấp 3D & Quay 180° + Phiếu học tập số 1."],
            ["3", "Tổ chức luyện tập phân hóa 3 mức và rèn kỹ năng tự sửa lỗi dựng hình trên lưới ô vuông",
             "Giải quyết bài toán lớp đông không kịp chấm vẽ tay; xử lý lỗi vẽ lệch/thừa ô ở Bài 5.9, 5.13, 5.14.",
             "Trò chơi Bóc túi mù, Thợ săn ĐX + Đấu trường 2 chế độ + Phục dựng 20 bài."],
            ["4", "Tổ chức vận dụng sáng tạo họa tiết STEM có Rubric đánh giá và đồng bộ bài giảng 45 phút",
             "Gắn toán học với mỹ thuật – thực tiễn; chống gián đoạn tiết dạy do chuyển cửa sổ hay mất mạng.",
             "Bàn vẽ Gương STEM + Bài giảng All-in-One 5 tab + Hệ thống mã QR nội bộ."],
        ],
        [0.9, 5.4, 5.3, 4.6],
        center_cols=[0]
    )
    add_figure(
        doc, SHOT_DIR, "sim_01_index.png",
        "Hình 2. Sơ đồ hệ thống 04 học liệu mô phỏng tương tác phục vụ tiến trình dạy học Chương V Toán 6",
        width_in=5.3
    )
    add_link_qr_table(
        doc,
        "Cổng truy cập trực tuyến trọn bộ 04 Web App mô phỏng:",
        WEB_BASE,
        qr_filename="qr_index.png", qr_dir=QR_DIR
    )

    # --- GIẢI PHÁP 1 ---
    add_heading_p(
        doc,
        "2.1. Giải pháp 1: Xây dựng và khai thác kho học liệu trực quan đa phương tiện (ảnh mẫu, video tình huống ngắn) gắn kỹ thuật “Dự đoán trước – Kiểm chứng sau”",
        level=2
    )
    add_lead_p(
        doc, "Mục tiêu sư phạm: ",
        "Tạo tâm thế hứng thú ngay 5 phút đầu tiết học, giúp học sinh kết nối trực tiếp vẻ đẹp đối xứng trong tự nhiên và kiến trúc "
        "với câu hỏi toán học trung tâm: “Làm sao kiểm tra chắc chắn một đường thẳng là trục đối xứng hay một điểm là tâm đối xứng?”."
    )
    add_lead_p(doc, "Cách thức tiến hành trên lớp:", "")
    add_body_p(
        doc,
        "- Bước 1 (Chuẩn bị kho học liệu gọn, đã kiểm định toán học): Thay vì tách rời khâu tạo ảnh, khâu tạo video mô phỏng và khâu "
        "tạo hoạt hình thành nhiều biện pháp trùng lặp, chúng tôi thống nhất dùng một quy trình chuẩn (viết câu lệnh mô tả rõ đặc điểm đối xứng "
        "trên Gemini/ChatGPT → kiểm tra kỹ vị trí trục gấp, tâm quay O và sự chồng khít → lưu bản ngoại tuyến) để xây dựng bộ học liệu "
        "khởi động gồm: ảnh bông tuyết 6 trục (Bài 21), ảnh hoa văn mandala có tâm O (Bài 22), ảnh kiến trúc – trống đồng Đông Sơn và "
        "03 video ngắn (video hoạt hình dẫn nhập “Sóc Bi khám phá tính đối xứng”, video gấp cánh bướm 25 giây, video quay chong chóng "
        "hai cánh quanh tâm O 25 giây)."
    )
    add_callout_box(
        doc,
        "Ví dụ tổ chức dạy học 5 phút khởi động Bài 21 (Kỹ thuật “Dự đoán trước – Kiểm chứng sau”):",
        [
            ("• Bước giao nhiệm vụ: ", "Giáo viên chiếu ảnh bông tuyết (Hình 3) và đoạn đầu video Sóc Bi dừng lại đúng câu hỏi của Bác Rùa trước khi gấp cánh bướm."),
            ("• Hệ thống câu hỏi phân bậc: ", "(1) Quan sát hai bên cánh bướm và các nhánh bông tuyết, em thấy chúng có đặc điểm gì? (2) Theo em, bông tuyết có mấy trục đối xứng? Hãy chỉ vị trí bằng tay. (3) Chỉ nhìn bằng mắt thấy “giống nhau” đã đủ khẳng định chưa, hay cần thao tác kiểm tra nào?"),
            ("• Kiểm chứng & chốt vấn đề: ", "Sau khi 2–3 nhóm nêu dự đoán khác nhau (có nhóm đoán bông tuyết có 3 trục, có nhóm đoán 6 trục), giáo viên mới cho chạy tiếp đoạn gấp cánh bướm và vẽ dần 6 trục của bông tuyết để cả lớp tự đối chiếu. Từ đó dẫn vào trọng tâm bài học.")
        ]
    )
    add_figure(doc, ORIG_DIR, "image2.png", "Hình 3. Ảnh bông tuyết 6 trục đối xứng dùng đặt câu hỏi dự đoán mở đầu Bài 21", width_in=2.7)
    add_figure(doc, ORIG_DIR, "image3.png", "Hình 4. Ảnh hoa văn mandala dùng đặt câu hỏi dự đoán phép quay 180° mở đầu Bài 22", width_in=2.8)
    add_figure(doc, ORIG_DIR, "image4.jpeg", "", width_in=4.6)
    add_figure(doc, ORIG_DIR, "image5.jpeg", "Hình 5. Ảnh kiến trúc và hoa văn trống đồng dùng liên hệ thực tiễn cuối hoạt động khởi động", width_in=4.6)
    add_figure(doc, ORIG_DIR, "image6_clean.png", "Hình 6. Thiết kế kịch bản video gấp cánh bướm có hiệu ứng nhấn mạnh thời điểm chồng khít", width_in=4.9)
    add_link_qr_table(doc, "Học liệu 1A – Video gấp cánh bướm (kiểm chứng trục đối xứng):", "https://drive.google.com/file/d/1sroFgfUjVz0moieeC7li_RAreFSlZ9e5/view?usp=sharing", qr_filename="image7.png")
    add_figure(doc, ORIG_DIR, "image8_clean.png", "Hình 7. Thiết kế kịch bản video quay chong chóng hai cánh 180° quanh tâm O giữ đường viền mốc", width_in=4.9)
    add_link_qr_table(doc, "Học liệu 1B – Video quay chong chóng (kiểm chứng tâm đối xứng):", "https://drive.google.com/file/d/1eyqbMdvODpcmQhukxjtwddQA5C7jrwG5/view?usp=sharing", qr_filename="image9.png")
    add_figure(doc, ORIG_DIR, "image10_clean.png", "Hình 8. Kịch bản tình huống hoạt hình “Sóc Bi khám phá tính đối xứng”", width_in=4.9)
    add_link_qr_table(doc, "Học liệu 1C – Video hoạt hình dẫn nhập “Sóc Bi khám phá tính đối xứng”:", "https://drive.google.com/file/d/1HRG4ediZu8BcGVjy89HPOawJK0_Tzfj2/view?usp=sharing", qr_filename="image11.png")
    add_lead_p(
        doc, "Điều kiện thực hiện: ",
        "Giáo viên kiểm duyệt chặt tính chính xác của ảnh/video do AI tạo ra; luôn lưu sẵn tệp video trong máy tính để không lệ thuộc mạng Internet."
    )

    # --- GIẢI PHÁP 2 ---
    add_heading_p(
        doc,
        "2.2. Giải pháp 2: Tổ chức hoạt động phát hiện và giải quyết “xung đột nhận thức” về trục đối xứng, tâm đối xứng thông qua mô phỏng thực nghiệm trực tiếp",
        level=2
    )
    add_lead_p(
        doc, "Xuất phát từ lỗi sai thực tế của học sinh: ",
        "Khi dạy Bài 21 và Bài 22 (SGK Toán 6 KNTT, trang 98–107), có ba ngộ nhận xuất hiện ở hầu hết các lớp: (1) Học sinh tin rằng "
        "đường chéo hình chữ nhật là trục đối xứng vì chia hình thành hai tam giác bằng nhau; (2) Học sinh cho rằng hình bình hành có "
        "2 trục đối xứng giống hình chữ nhật; (3) Khi chuyển sang Bài 22, học sinh vẫn nghĩ “quay 180° cũng giống như gấp đôi”. "
        "Nếu giáo viên chỉ giảng giải xuôi chiều, học sinh nghe hiểu lúc đó nhưng làm bài kiểm tra vẫn mắc lại lỗi cũ."
    )
    add_lead_p(
        doc, "Mục tiêu sư phạm: ",
        "Chủ động đặt học sinh vào tình huống “xung đột nhận thức” (dự đoán bằng cảm tính trái ngược với kết quả thí nghiệm), "
        "cho học sinh trực tiếp thao tác xoay đường gấp d và quay hình 180° quanh tâm O trên Phòng thí nghiệm ảo "
        "để tự bác bỏ ngộ nhận và khắc sâu bản chất kiến thức."
    )
    add_lead_p(doc, "Cách thức tiến hành trên lớp (Trích đoạn kịch bản sư phạm Bài 21 & Bài 22):", "")
    add_callout_box(
        doc,
        "Kịch bản dạy học thực tế – Hóa giải ngộ nhận “Đường chéo hình chữ nhật là trục đối xứng” (7 phút):",
        [
            ("• Bước 1 – Tạo tình huống có vấn đề: ", "Giáo viên mở Phòng thí nghiệm ảo ở chế độ “HS tự khám phá” (trục gấp d cố tình đặt trùng đường chéo Hình chữ nhật như Hình 9), hỏi cả lớp: “Đường thẳng màu cam chia hình chữ nhật thành hai tam giác bằng nhau. Bạn nào đồng ý đường chéo này là trục đối xứng giơ tay?” (thực tế có khoảng 40–50% HS giơ tay đồng ý)."),
            ("• Bước 2 – Học sinh thao tác kiểm chứng: ", "Thay vì khẳng định đúng hay sai ngay, giáo viên mời một em đại diện nhóm đồng ý lên bảng bấm “Gấp tự động 180°”. Khi hình gấp đến 180°, cả lớp ồ lên thấy rõ hai nửa tam giác màu xanh – cam tuy bằng nhau nhưng bị lệch góc, không chồng khít lên nhau."),
            ("• Bước 3 – Học sinh tự tìm lại trục đúng: ", "Giáo viên đặt câu hỏi: “Vậy phải xoay đường gấp d đi qua đâu để hai nửa chồng khít hoàn toàn?”. Một học sinh khác lên cầm nút cam xoay đường d về đường đi qua trung điểm hai cạnh đối diện, bấm gấp lại và thấy hai nửa chồng khít 100%, hệ thống lưu nhận 2 trục đối xứng."),
            ("• Bước 4 – Mở rộng sang hình bình hành & Bài 22 (Tâm đối xứng): ", "Tương tự, với Hình bình hành, HS thử xoay đủ mọi hướng gấp đều không chồng khít (kết luận: không có trục ĐX). Ngay sau đó ở Bài 22, giáo viên giữ nguyên Hình bình hành đó nhưng chuyển sang thao tác quay 180° quanh giao điểm O của hai đường chéo: HS thấy rõ hình chồng khít lên viền cũ và đoạn nối M – O – M’ luôn thỏa mãn OM = OM’. Từ đó, học sinh tự phân biệt rạch ròi bản chất của phép gấp (Trục ĐX) và phép quay nửa vòng (Tâm ĐX).")
        ],
        bg=DIALOG_BG, accent="0F766E"
    )
    add_figure(
        doc, SHOT_DIR, "sim_02_lab.png",
        "Hình 9. Sử dụng Phòng thí nghiệm ảo đặt đường gấp d trùng đường chéo Hình chữ nhật để tạo xung đột nhận thức cho học sinh",
        width_in=5.3
    )
    add_link_qr_table(
        doc,
        "Học liệu Giải pháp 2 – Phòng Thí Nghiệm Gấp 3D & Quay 180° (chạy trực tiếp trên web):",
        WEB_BASE + "1_phong_thi_nghiem_doi_xung.html",
        qr_filename="qr_lab.png", qr_dir=QR_DIR
    )
    add_body_p(
        doc,
        "- Củng cố ngay bằng Phiếu học tập số 1 (làm việc nhóm đôi trong 4 phút): Sau khi thực nghiệm trên cả nhóm hình học phẳng "
        "và 05 ảnh thực tế tách nền (Con bướm, Lá phong, Bông tuyết, Chong chóng, Hoa văn Mandala), học sinh hoàn thành bảng tổng hợp "
        "để hệ thống hóa toàn bộ kiến thức Bài 21 và Bài 22:"
    )
    add_styled_table(
        doc,
        ["Tên hình phẳng (SGK Toán 6 KNTT)", "Số trục đối xứng", "Có tâm đối xứng không?", "Vị trí tâm đối xứng O (nếu có)"],
        [
            ["Hình chữ nhật", "2 (đi qua trung điểm cạnh đối, KHÔNG phải đường chéo)", "Có", "Giao điểm 2 đường chéo"],
            ["Hình vuông", "4 (2 đường qua trung điểm cạnh + 2 đường chéo)", "Có", "Giao điểm 2 đường chéo"],
            ["Hình thoi", "2 (chính là 2 đường chéo)", "Có", "Giao điểm 2 đường chéo"],
            ["Hình bình hành (nhóm dễ nhầm)", "0 (không có trục đối xứng)", "Có", "Giao điểm 2 đường chéo"],
            ["Hình thang cân (nhóm dễ nhầm)", "1 (đi qua trung điểm 2 đáy)", "Không", "Không có"],
            ["Tam giác đều", "3", "Không", "Không có"],
            ["Lục giác đều", "6", "Có", "Giao điểm 3 đường chéo chính"],
        ],
        [4.8, 5.2, 2.5, 3.7],
        center_cols=[2]
    )
    add_lead_p(
        doc, "Điều kiện thực hiện: ",
        "Mô phỏng chạy ngoại tuyến trực tiếp trên trình duyệt; giáo viên chuẩn bị thêm 01 tờ giấy hình chữ nhật cắt sẵn để một học sinh "
        "thực hiện song song thao tác gấp thật đối chiếu với màn hình, tăng độ tin cậy trực quan."
    )

    # --- GIẢI PHÁP 3 ---
    add_heading_p(
        doc,
        "2.3. Giải pháp 3: Tổ chức luyện tập phân hóa theo 3 mức độ nhận thức và rèn kỹ năng tự sửa lỗi khi dựng hình đối xứng trên lưới ô vuông",
        level=2
    )
    add_lead_p(
        doc, "Xuất phát từ khó khăn trong giờ luyện tập: ",
        "Trong tiết Luyện tập chung (SGK Toán 6 KNTT, trang 108–109), các bài tập dựng nốt nửa hình đối xứng (Bài 5.9, 5.13, 5.14) "
        "luôn gây lúng túng cho học sinh trung bình – yếu vì các em vẽ theo cảm tính mà không đếm khoảng cách từng đỉnh theo ô vuông. "
        "Do sĩ số lớp đông, giáo viên rất khó kiểm tra và sửa lỗi chi tiết cho từng em trong 18 phút luyện tập."
    )
    add_lead_p(
        doc, "Mục tiêu sư phạm: ",
        "Phân hóa hệ thống bài luyện tập thành 03 mức độ tăng dần (Nhận biết → Thông hiểu → Vận dụng thực hành vẽ hình) để mọi đối tượng "
        "học sinh đều có việc làm vừa sức, nhận phản hồi đúng/sai ngay lập tức và hình thành thói quen tự đối chiếu, tự sửa lỗi."
    )
    add_lead_p(doc, "Cách thức tổ chức 3 mức độ luyện tập trên lớp:", "")

    add_heading_p(doc, "a) Mức độ 1 – Nhận biết nhanh gắn trách nhiệm giải thích (5 phút)", level=3)
    add_body_p(
        doc,
        "Nhóm tác giả sử dụng 02 trò chơi tương tác (“Bóc túi mù thần kì” trên Gemini Canvas và “Thợ săn đối xứng” chạy trên trình duyệt) "
        "để tạo nhịp độ sôi nổi. Tuy nhiên, để tránh tình trạng học sinh chỉ chơi cho vui mà không đọng kiến thức, giáo viên áp dụng luật "
        "“1 em thao tác – cả nhóm ghi lỗi”: trong mỗi lượt 60 giây, các thành viên ngồi dưới bắt buộc ghi lại ít nhất một hình bị "
        "chọn sai (ví dụ hứng nhầm hình bình hành hoặc chữ Z) để đứng lên giải thích lý do sai trước lớp ngay sau lượt chơi."
    )
    add_figure(doc, ORIG_DIR, "image12.png", "Hình 10. Tổ chức trò chơi nhận biết nhanh “Bóc túi mù thần kì” gắn yêu cầu dự đoán trước khi bấm Kiểm tra", width_in=4.5)
    add_link_qr_table(doc, "Học liệu 3A – Trò chơi “Bóc túi mù thần kì” (Gemini Canvas):", "https://share.gemini.google/PRfodDrdLKCV", qr_filename="image13.png")
    add_link_qr_table(doc, "Học liệu 3B – Trò chơi “Thợ săn đối xứng” (luyện phản xạ nhận diện):", "https://game-toan6-thosandoixung.netlify.app/", qr_filename="image14.png")

    add_heading_p(doc, "b) Mức độ 2 – Thông hiểu: Tự dựng trục bằng điểm neo và tô lưới ô vuông 10×8 (6 phút)", level=3)
    add_body_p(
        doc,
        "Ở mức độ này, giáo viên giao nhiệm vụ cho học sinh sử dụng Đấu trường thao tác gồm hai dạng bài: "
        "thứ nhất, bấm chọn hai điểm neo trên viền hình để tự dựng trục đối xứng rồi quan sát máy gấp 3D kiểm tra ngay (học sinh buộc "
        "phải nhận ra hình bình hành không có trục để bấm nút xác nhận riêng); thứ hai, tô từng ô vuông trên lưới 10×8 để hoàn thiện "
        "nửa hình đối xứng. Khi có ô tô lệch, màu đỏ bật sáng ngay tại vị trí sai giúp học sinh tự đếm lại khoảng cách tới trục d để sửa."
    )
    add_figure(
        doc, SHOT_DIR, "sim_03_dautruong.png",
        "Hình 11. Học sinh thực hành mức độ Thông hiểu: nối hai chấm neo dựng trục đối xứng và kiểm chứng ngay bằng gấp 3D",
        width_in=5.3
    )
    add_link_qr_table(
        doc,
        "Học liệu Giải pháp 3 (Mức 2) – Đấu Trường Thao Tác Đối Xứng (2 chế độ):",
        WEB_BASE + "2_tro_choi_phan_hoa_doi_xung.html",
        qr_filename="qr_dautruong.png", qr_dir=QR_DIR
    )

    add_heading_p(doc, "c) Mức độ 3 – Vận dụng thực hành: Rèn chiến lược đếm ô và tự sửa lỗi qua 20 bài phục dựng (7–10 phút)", level=3)
    add_body_p(
        doc,
        "Đây là bước chuyển trực tiếp vào các bài tập vẽ hình trọng tâm của SGK (Bài 5.9a, 5.9b, 5.13a, 5.13b, 5.14) kết hợp mở rộng "
        "thành hệ thống 20 bài tập lưới ô nguyên phân bậc từ ★ đến ★★★ (10 bài Trục đối xứng và 10 bài Tâm đối xứng O) trong công cụ "
        "Phục dựng Bản vẽ Đối xứng (kèm phiên bản chạy trực tiếp trên Gemini Canvas không cần khóa API)."
    )
    add_callout_box(
        doc,
        "Quy trình sư phạm 4 bước hướng dẫn học sinh tự vẽ và tự sửa lỗi trên lưới ô vuông:",
        [
            ("• Bước 1 – Hướng dẫn chiến lược đếm ô (không vẽ áng chừng): ", "Giáo viên làm mẫu trên Bài 5.13a (Cây thông – trục dọc) và Bài 5.13b (Vương miện – trục ngang): hướng dẫn HS xác định từng chấm đỉnh đen của nửa mẫu, đếm số ô vuông góc tới trục d (ví dụ đỉnh tán lá cách trục d 3 ô về bên trái → chấm điểm đối xứng cách trục d đúng 3 ô về bên phải). Với nhóm 10 bài Tâm đối xứng O (như Bài 5.9a chữ L, Bài 5.14 vòng tròn nan chéo), hướng dẫn HS quy tắc “đổi cả hai chiều” (lên 4 ô – sang trái 2 ô thì ảnh đối xứng là xuống 4 ô – sang phải 2 ô)."),
            ("• Bước 2 – Học sinh phác thảo và tự kiểm định độ chính xác: ", "HS dùng chuột/tay kéo nét phác thảo (nét đứt mờ bám tay khi kéo, dứt tay mới chốt nét) rồi bấm “Phục dựng & Chấm độ đối xứng”."),
            ("• Bước 3 – Xử lý tình huống sư phạm khi HS vẽ sai hoặc vẽ thừa: ", "Nếu bài vẽ đạt dưới 70% hoặc có đoạn kéo vọt ra ngoài quá 1,2 ô, hệ thống giữ nguyên khuôn bị lệch và chấm đỏ các điểm sai. Lúc này, giáo viên KHÔNG vội vẽ hộ mà yêu cầu HS bấm “Gấp 3D kiểm chứng” (hoặc “Quay nửa vòng 180° quanh O”) để tự nhìn thấy hai nửa không chồng khít ở đúng chỗ chấm đỏ, từ đó tự xóa và đếm lại ô."),
            ("• Bước 4 – Khích lệ bằng phần thưởng công nghệ AI: ", "Khi HS sửa đúng đạt từ 70% trở lên và không vẽ thừa, hệ thống phục dựng hoàn chỉnh 100% hình gốc đối xứng; trên môi trường Gemini Canvas, HS được bấm “Biến thành Ảnh Thật” để AI chuyển hóa chính bản vẽ đúng của mình thành bức ảnh 3D sống động. Cơ chế này tạo động lực rõ rệt khiến các em kiên trì đếm từng ô vuông thật chuẩn xác.")
        ],
        bg=DIALOG_BG, accent="D97706"
    )
    add_figure(
        doc, SHOT_DIR, "sim_04_phucdung.png",
        "Hình 12. Học sinh thực hành mức độ Vận dụng trên lưới ô vuông có đánh số tọa độ (20 bài Trục ĐX & Tâm ĐX)",
        width_in=5.3
    )
    add_link_qr_table(
        doc,
        "Học liệu Giải pháp 3 (Mức 3) – Phục Dựng Bản Vẽ Đối Xứng (20 bài trục & tâm ĐX):",
        WEB_BASE + "4_phuc_dung_ban_ve_ai.html",
        qr_filename="qr_phucdung.png", qr_dir=QR_DIR
    )
    add_lead_p(
        doc, "Điều kiện thực hiện: ",
        "Trên lớp chỉ cần 01 máy tính kết nối màn hình lớn để gọi lần lượt đại diện các nhóm thực hành ở 3 mức (HS trung bình làm mức ★, "
        "HS khá làm mức ★★, HS giỏi thử sức mức ★★★ như Lâu đài, Cánh bướm, Hoa văn móc khóa, Bài 5.14); các em còn lại vẽ đồng thời vào vở ô ly."
    )

    # --- GIẢI PHÁP 4 ---
    add_heading_p(
        doc,
        "2.4. Giải pháp 4: Tổ chức hoạt động vận dụng sáng tạo họa tiết STEM có tiêu chí đánh giá và đồng bộ hóa tiến trình 45 phút chuẩn Công văn 5512",
        level=2
    )
    add_lead_p(
        doc, "Mục tiêu sư phạm: ",
        "Giúp học sinh vận dụng kiến thức tính đối xứng để sáng tạo sản phẩm gắn với thực tiễn (gạch bông, bông tuyết, hoa văn trang trí, "
        "logo lớp), biết tự đánh giá sản phẩm theo tiêu chí toán học; đồng thời bảo đảm tiết dạy 45 phút diễn ra liền mạch, không mất thời gian "
        "mở rời rạc nhiều tệp hay lo ngại sự cố mất mạng."
    )
    add_lead_p(doc, "Cách thức tiến hành:", "")
    add_body_p(
        doc,
        "- Bước 1 (Giao nhiệm vụ sáng tạo STEM “Nhà thiết kế họa tiết nhí” trong 10 phút cuối tiết): Giáo viên chia lớp thành 4 nhóm, "
        "mỗi nhóm nhận một yêu cầu đặt hàng cụ thể trên Bàn vẽ Gương Đối xứng STEM: Nhóm 1 thiết kế "
        "mẫu gạch bông có 4 trục đối xứng; Nhóm 2 thiết kế bông tuyết 6 trục đối xứng; Nhóm 3 thiết kế hoa văn Mandala 8 trục đối xứng; "
        "Nhóm 4 thiết kế biểu tượng lớp có tâm đối xứng O (quay 180°). Các em vẽ nét sáng tạo, ẩn đường trục để trưng bày sản phẩm "
        "(tải ảnh PNG) rồi bật lại đường trục/tâm để thuyết trình 1 phút trước lớp."
    )
    add_figure(
        doc, SHOT_DIR, "sim_05_guongstem.png",
        "Hình 13. Tổ chức hoạt động vận dụng STEM: học sinh sáng tạo họa tiết theo yêu cầu số trục/tâm đối xứng",
        width_in=5.3
    )
    add_link_qr_table(
        doc,
        "Học liệu Giải pháp 4A – Bàn Vẽ Gương Đối Xứng STEM (6 chế độ trục & tâm):",
        WEB_BASE + "3_ban_ve_guong_stem.html",
        qr_filename="qr_guongstem.png", qr_dir=QR_DIR
    )
    add_body_p(
        doc,
        "- Bước 2 (Đánh giá chéo sản phẩm STEM theo Rubric 3 mức): Thay vì nhận xét chung chung “đẹp hay chưa đẹp”, giáo viên phát "
        "Phiếu tiêu chí đánh giá nhanh để các nhóm chấm chéo nhau ngay trên lớp:"
    )
    add_styled_table(
        doc,
        ["Tiêu chí đánh giá", "Mức Chưa đạt (1 điểm)", "Mức Đạt (2 điểm)", "Mức Tốt (3 điểm)"],
        [
            ["1. Tính chính xác toán học", "Chọn sai chế độ trục/tâm so với yêu cầu nhóm.", "Chọn đúng chế độ trục/tâm nhưng thuyết trình còn lúng túng.", "Chọn đúng chế độ, chỉ và giải thích rành mạch toàn bộ trục/tâm ĐX."],
            ["2. Tính thẩm mỹ & bố cục", "Nét vẽ rời rạc, chưa tạo thành họa tiết rõ ràng.", "Họa tiết cân đối, màu sắc hài hòa.", "Họa tiết sáng tạo, sắc nét, có ý nghĩa ứng dụng thực tế (gạch bông/logo)."],
            ["3. Hợp tác & trình bày", "Chỉ 1 em làm, chưa phân công nhóm.", "Có phân công vẽ và trình bày.", "Phối hợp nhịp nhàng, trả lời tốt câu hỏi phản biện của nhóm bạn."],
        ],
        [3.6, 4.0, 4.1, 4.5]
    )
    add_body_p(
        doc,
        "- Bước 3 (Đồng bộ hóa tiến trình 45 phút và giao nhiệm vụ về nhà qua mã QR nội bộ): Để tránh tình trạng “chết giờ” khi "
        "chuyển đổi giữa PowerPoint, trình duyệt và video, nhóm tác giả tích hợp trọn bộ 05 bước lên lớp vào một bài giảng tương tác duy nhất "
        "chạy ngoại tuyến 100%. Cuối tiết, giáo viên rút gọn đường dẫn và tạo mã QR "
        "bằng công cụ nội bộ của nhà trường gửi nhóm lớp để học sinh tự luyện thêm các bài mức ★★, ★★★ tại nhà."
    )
    add_figure(
        doc, SHOT_DIR, "sim_06_baigiang_allinone.png",
        "Hình 14. Tích hợp liền mạch 05 chặng dạy học vào một Bài giảng tương tác duy nhất",
        width_in=5.3
    )
    add_link_qr_table(
        doc,
        "Học liệu Giải pháp 4B – Bài giảng tương tác All-in-One 5 tab (tiến trình 45 phút CV 5512):",
        WEB_BASE + "Bai_Giang_Tuong_Tac_Tinh_Doi_Xung_Toan6.html",
        qr_filename="qr_baigiang.png", qr_dir=QR_DIR
    )
    add_styled_table(
        doc,
        ["Hoạt động (CV 5512)", "Thời lượng", "Tổ chức hoạt động của GV & HS", "Phương tiện tích hợp"],
        [
            ["1. Khởi động", "5 phút", "GV chiếu ảnh/video dừng ở câu hỏi mở; HS thảo luận đôi nêu dự đoán trước khi xem kết quả.", "Tab 1: Ảnh mẫu AI & 3 video ngắn."],
            ["2. Hình thành kiến thức", "12 phút", "GV tạo xung đột nhận thức (đường chéo HCN, hình bình hành); HS lên xoay trục, gấp 3D, quay 180° và điền Phiếu học tập số 1.", "Tab 2: Phòng thí nghiệm Gấp 3D & Quay 180°."],
            ["3. Luyện tập phân hóa", "18 phút", "Mức 1 thi đua nhóm ghi lỗi sai; Mức 2 nối điểm neo & tô lưới 10×8; Mức 3 thực hành đếm ô vẽ Bài 5.9, 5.13, 5.14 và tự sửa chấm đỏ.", "Tab 3 (Trò chơi & Đấu trường) + Tab 4 (Phục dựng 20 bài)."],
            ["4. Vận dụng STEM", "10 phút", "4 nhóm thiết kế họa tiết theo đặt hàng, xuất ảnh PNG, chấm chéo theo Rubric 3 mức; nhận mã QR tự luyện tại nhà.", "Tab 5: Bàn vẽ Gương STEM + Mã QR tự luyện."],
        ],
        [3.0, 1.8, 7.2, 4.2],
        center_cols=[1]
    )

    # ================= PHẦN 3: HIỆU QUẢ ÁP DỤNG BIỆN PHÁP =================
    add_heading_p(doc, "PHẦN 3: HIỆU QUẢ ÁP DỤNG BIỆN PHÁP", level=1)

    add_heading_p(doc, "3.1. Hiệu quả định lượng (Đối chứng Trước – Sau áp dụng trên 112 học sinh)", level=2)
    add_body_p(
        doc,
        "Trên cơ sở dữ liệu thực nghiệm đối chứng năm học 2025 – 2026 làm nền tảng và tiếp tục hoàn thiện, mở rộng áp dụng đồng bộ 04 giải pháp trong năm học 2026 – 2027 trên 112 học sinh ba lớp 6/1, 6/2 và 6/3 "
        "Trường THCS Trần Phú, kết quả khảo sát Google Form lần 2 và bảng thống kê điểm kiểm tra cuối học kì II ghi nhận "
        "sự tiến bộ rõ rệt cả về hứng thú học tập lẫn chất lượng bộ môn:"
    )
    add_styled_table(
        doc,
        ["Mức độ hứng thú của học sinh", "Trước khi áp dụng\n(n = 112 HS)", "Sau khi áp dụng\n(n = 112 HS)", "Chênh lệch"],
        [
            ["Rất hứng thú", "36 HS (32,1%)", "71 HS (63,4%)", "+35 HS (+31,3%)"],
            ["Hứng thú / Bình thường / Chưa hứng thú", "76 HS (67,9%)", "41 HS (36,6%)", "-35 HS (-31,3%)"],
            ["Tổng số học sinh khảo sát", "112 HS (100%)", "112 HS (100%)", "Vượt mục tiêu > 60%"],
        ],
        [5.8, 3.6, 3.6, 3.2],
        center_cols=[1, 2, 3]
    )
    add_figure(
        doc, ORIG_DIR, "image15.png",
        "Hình 15. Minh chứng kết quả khảo sát Google Form lần 2 sau khi áp dụng biện pháp (mức Rất hứng thú đạt 63,4%)",
        width_in=5.2
    )
    add_body_p(
        doc,
        "Bảng đối chứng kết quả kiểm tra đánh giá môn Toán 6 giữa học kì II (trước áp dụng) và cuối học kì II (sau áp dụng) "
        "trên cùng 112 học sinh ba lớp 6/1, 6/2, 6/3:"
    )
    add_styled_table(
        doc,
        ["Mức đánh giá", "Trước áp dụng (Giữa HK2)\nSL / Tỷ lệ", "Sau áp dụng (Cuối HK2)\nSL / Tỷ lệ", "Biến động\n(Tăng / Giảm)"],
        [
            ["Tốt (8 ≤ Điểm ≤ 10)", "48 HS (42,86%)", "75 HS (66,96%)", "+27 HS (+24,10%)"],
            ["Khá (6,5 ≤ Điểm < 8)", "26 HS (23,21%)", "19 HS (16,96%)", "-7 HS (-6,25%)"],
            ["Đạt (5 ≤ Điểm < 6,5)", "22 HS (19,64%)", "9 HS (8,04%)", "-13 HS (-11,60%)"],
            ["Chưa đạt (0 ≤ Điểm < 5)", "16 HS (14,29%)", "9 HS (8,04%)", "-7 HS (-6,25%)"],
            ["Tổng Đạt trở lên (Điểm ≥ 5)", "96 HS (85,71%)", "103 HS (91,96%)", "+7 HS (+6,25%)"],
        ],
        [4.8, 4.0, 4.0, 3.4],
        center_cols=[1, 2, 3]
    )
    add_figure(doc, ORIG_DIR, "image16.png", "Hình 16. Thống kê điểm kiểm tra giữa HK2 (trước áp dụng – trích sổ điểm nhà trường)", width_in=5.4)
    add_figure(doc, ORIG_DIR, "image17.png", "Hình 17. Thống kê điểm kiểm tra cuối HK2 (sau áp dụng – tỷ lệ Tốt đạt 66,96%, Đạt trở lên 91,96%)", width_in=5.4)

    add_heading_p(doc, "3.2. Hiệu quả định tính", level=2)
    add_body_p(
        doc,
        "- Về phía học sinh: Học sinh lớp 6 không còn e ngại khi gặp các bài toán hình học trực quan; tình trạng nhầm đường chéo "
        "hình chữ nhật là trục đối xứng hay nhầm lẫn giữa trục đối xứng và tâm đối xứng giảm rõ rệt nhờ chính các em được tự thao tác "
        "kiểm chứng. Ở các bài vẽ hình trên lưới ô vuông, học sinh đã hình thành thói quen đếm tọa độ từng đỉnh thay vì vẽ áng chừng, "
        "tích cực tranh luận và tự tin thuyết trình sản phẩm họa tiết STEM trước lớp."
    )
    add_body_p(
        doc,
        "- Về phía giáo viên và Tổ chuyên môn: Tiết dạy 45 phút diễn ra mạch lạc, giảm áp lực chuẩn bị đồ dùng cắt dán thủ công nhưng "
        "vẫn bảo đảm độ trực quan cao. Qua sinh hoạt chuyên môn tổ Toán – Tin, các đồng nghiệp đánh giá giải pháp có tính sư phạm rõ nét, "
        "dễ thao tác trên lớp học thực tế và có thể áp dụng ngay mà không đòi hỏi thiết bị đắt tiền."
    )

    add_heading_p(doc, "3.3. Phạm vi ảnh hưởng và khả năng nhân rộng", level=2)
    add_body_p(
        doc,
        "Biện pháp đã áp dụng thành công tại 03 lớp 6/1, 6/2, 6/3 Trường THCS Trần Phú và có khả năng nhân rộng thuận lợi sang các "
        "trường bạn trong cụm chuyên môn vì: (1) Toàn bộ bài giảng tương tác và 04 mô phỏng chạy ngoại tuyến 100% trên mọi máy tính, "
        "không phát sinh chi phí bản quyền hay khóa API; (2) Kịch bản tổ chức “tạo xung đột nhận thức → thực nghiệm kiểm chứng → "
        "luyện tập phân hóa 3 mức → vận dụng STEM có Rubric” có thể vận dụng linh hoạt cho nhiều chủ đề Hình học trực quan khác ở "
        "cấp THCS như các hình phẳng cơ bản, hình lăng trụ đứng, hình chóp đều."
    )

    # ================= PHẦN 4: KẾT LUẬN VÀ KIẾN NGHỊ =================
    add_heading_p(doc, "PHẦN 4: KẾT LUẬN VÀ KIẾN NGHỊ", level=1)

    add_heading_p(doc, "4.1. Bài học kinh nghiệm", level=2)
    add_body_p(
        doc,
        "- Thứ nhất, lấy ý đồ sư phạm làm gốc, công nghệ làm phương tiện: Hiệu quả của tiết học không nằm ở việc phô diễn nhiều "
        "ứng dụng AI, mà nằm ở cách giáo viên đặt câu hỏi gợi mở, chủ động tạo xung đột nhận thức và dành thời gian để học sinh tự "
        "thao tác kiểm chứng, tự phát hiện lỗi sai."
    )
    add_body_p(
        doc,
        "- Thứ hai, tuyệt đối không dùng nguyên xi sản phẩm AI chưa qua kiểm định: Mọi hình ảnh, video và bài tập mô phỏng đều phải "
        "được giáo viên đối chiếu kỹ với SGK Toán 6 (vị trí đường gấp, tâm quay, lưới ô nguyên) trước khi đưa lên lớp."
    )
    add_body_p(
        doc,
        "- Thứ ba, luôn chuẩn bị kịch bản gọn nhẹ, hoạt động được khi không có Internet: Việc gom toàn bộ tiến trình vào một tệp "
        "bài giảng chạy ngoại tuyến kết hợp vài mẫu giấy gấp cầm tay giúp giáo viên hoàn toàn chủ động xử lý mọi tình huống kỹ thuật."
    )

    add_heading_p(doc, "4.2. Kiến nghị, đề xuất", level=2)
    add_body_p(
        doc,
        "- Đối với Tổ chuyên môn Toán – Tin: Duy trì sinh hoạt chuyên môn theo nghiên cứu bài học để cùng hoàn thiện kho phiếu học tập, "
        "Rubric đánh giá và hệ thống bài giảng mô phỏng tương tác dùng chung cho cả bốn khối 6, 7, 8, 9."
    )
    add_body_p(
        doc,
        "- Đối với Ban Giám hiệu Trường THCS Trần Phú: Tiếp tục bảo dưỡng thiết bị trình chiếu tại các phòng học và phát triển thư viện "
        "học liệu số nội bộ gắn với công cụ rút gọn link, tạo mã QR để giáo viên chia sẻ bài luyện tập thuận tiện cho học sinh."
    )
    add_body_p(
        doc,
        "- Đối với Phòng/Sở Giáo dục và Đào tạo: Tổ chức thêm các chuyên đề thực hành ứng dụng AI thiết kế học liệu mô phỏng gắn với "
        "tiến trình bài dạy theo Công văn 5512 và xây dựng không gian chia sẻ học liệu mở trong cụm trường."
    )

    # ================= TÀI LIỆU THAM KHẢO & PHỤ LỤC =================
    add_heading_p(doc, "TÀI LIỆU THAM KHẢO VÀ PHỤ LỤC HỌC LIỆU MINH CHỨNG", level=1)
    add_body_p(doc, "1. Bộ Giáo dục và Đào tạo (2018), Chương trình Giáo dục phổ thông môn Toán (ban hành kèm theo Thông tư số 32/2018/TT-BGDĐT).", indent=False)
    add_body_p(doc, "2. Bộ Giáo dục và Đào tạo (2020), Công văn số 5512/BGDĐT-GDTrH ngày 18/12/2020 về việc xây dựng và tổ chức thực hiện kế hoạch giáo dục của nhà trường.", indent=False)
    add_body_p(doc, "3. Hà Huy Khoái (Tổng Chủ biên) và các tác giả (2021), Sách giáo khoa Toán 6 – Tập 1 (bộ Kết nối tri thức với cuộc sống), Chương V: Tính đối xứng của hình phẳng trong tự nhiên (trang 98–109), NXB Giáo dục Việt Nam.", indent=False)
    add_body_p(doc, "4. Danh mục học liệu số kèm theo hồ sơ chuyên đề (triển khai trực tuyến tại https://www.hoangthiencm.id.vn/doixung6/):", indent=False)
    add_styled_table(
        doc,
        ["TT", "Tên học liệu mô phỏng", "Vai trò trong tiến trình dạy học", "Điều kiện chạy"],
        [
            ["1", "Bài giảng tương tác All-in-One (5 tab)", "Bài giảng All-in-One 5 tab đồng bộ tiết học 45 phút (CV 5512)", "Offline 100%"],
            ["2", "Cổng tổng hợp Hệ sinh thái 04 Web App", "Cổng mở nhanh 04 học liệu mô phỏng tương tác", "Offline 100%"],
            ["3", "Phòng Thí Nghiệm Gấp 3D & Quay 180°", "Phòng thí nghiệm Gấp 3D (Bài 21) & Quay 180° M–O–M’ (Bài 22)", "Offline 100%"],
            ["4", "Đấu Trường Thao Tác Đối Xứng (2 chế độ)", "Luyện tập Mức 2: Nối chấm neo dựng trục & tô lưới 10×8", "Offline 100%"],
            ["5", "Phục Dựng Bản Vẽ Đối Xứng (20 bài trục & tâm ĐX)", "Luyện tập Mức 3: 20 bài lưới ô nguyên (10 Trục + 10 Tâm ĐX), chấm % tự động & tạo Ảnh Thật Gemini Canvas", "Offline + Gemini Canvas"],
            ["6", "Bàn Vẽ Gương Đối Xứng STEM (6 chế độ)", "Vận dụng STEM: Bàn vẽ gương 6 chế độ đối xứng, xuất ảnh PNG", "Offline 100%"],
        ],
        [1.0, 5.5, 6.7, 3.0],
        center_cols=[0, 3]
    )

    sig = doc.add_table(rows=1, cols=2)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_no_borders(sig)
    s0, s1 = sig.rows[0].cells
    s0.width, s1.width = Cm(8.5), Cm(8.0)
    ps = s1.paragraphs[0]
    ps.alignment = WD_ALIGN_PARAGRAPH.CENTER
    ps.paragraph_format.space_before = Pt(12)
    format_run(ps.add_run("Xuân Đông, ngày ..... tháng ..... năm 2026\n"), size=12, italic=True)
    format_run(ps.add_run("NHÓM TÁC GIẢ\n"), size=13, bold=True)
    format_run(ps.add_run("(Ký và ghi rõ họ tên)\n\n\n"), size=11.5, italic=True)
    format_run(ps.add_run("1. Hoàng Tấn Thiên\n2. Trần Sáng\n3. Lê Thị Bình"), size=13, bold=True)

    doc.save(OUT_DOCX)
    print("SAVED:", OUT_DOCX, "SIZE:", os.path.getsize(OUT_DOCX))


if __name__ == "__main__":
    build()
