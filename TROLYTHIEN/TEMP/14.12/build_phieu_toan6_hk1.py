# -*- coding: utf-8 -*-
"""
TẠO PHIẾU BÀI TẬP WORD PHONG CÁCH CHUYÊN ĐỀ LATEX — TOÁN 6 (ÔN TẬP CUỐI HK1)
Tuân thủ 100% hợp đồng TROLYTHIEN/2_TAO_BAI_TAP/PROMPT_TAO_PHIEU_BAI_TAP.md:
- Khổ A4 dọc, lề 1.5 cm (trên/dưới) và 1.55 cm (trái/phải)
- Phông Times New Roman 12 pt (nội dung), 11.5 pt (trong bảng 2 cột)
- Header: TOÁN 6 - THẦY THIÊN (không footer, không số trang, không quảng cáo)
- Màu sắc phong cách LaTeX: Xanh ngọc (#0D9488) phối Hồng cánh sen (#DB2777)
- Mỗi dạng: Thanh tên dạng xanh ngọc -> Hộp Phương pháp giải (nền xanh nhạt) -> Hộp Lưu ý (nền hồng nhạt)
  -> Bảng 2 cột bằng nhau (BÀI TẬP TẠI LỚP | BÀI TẬP SONG SINH), lặp header khi sang trang, cantSplit từng cặp
- 100% công thức toán bằng Word Equation gốc (m:oMath)
"""

import os
import sys
import docx
from docx.shared import Cm, Pt, RGBColor, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

sys.path.append(os.path.join(os.path.dirname(__file__), "..", "..", "engine"))
from de_cuong_docx_helper import add_text_with_math

# Bảng màu phong cách chuyên đề LaTeX (Xanh ngọc - Hồng cánh sen)
TEAL_DARK = "0F766E"
TEAL_MAIN = "0D9488"
TEAL_BG = "F0FDFA"
TEAL_CELL_BG = "F8FFFE"

PINK_DARK = "BE185D"
PINK_MAIN = "DB2777"
PINK_BG = "FDF2F8"
PINK_CELL_BG = "FFF9FC"

BORDER_LIGHT = "CBD5E1"
TEXT_DARK = (15, 23, 42)

FIGS_DIR = r"TROLYTHIEN/TEMP/14.12/figs"
OUT_PATH = r"TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/14.12/Phieu_Bai_Tap_Toan_6_On_Tap_Cuoi_HK1_v2.docx"


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag == qn("w:shd"):
            tcPr.remove(child)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:val="clear" w:color="auto" w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=80, bottom=80, left=130, right=130):
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag == qn("w:tcMar"):
            tcPr.remove(child)
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'  <w:top w:w="{top}" w:type="dxa"/>'
        f'  <w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'  <w:left w:w="{left}" w:type="dxa"/>'
        f'  <w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for child in list(tcPr):
        if child.tag == qn("w:tcBorders"):
            tcPr.remove(child)
    parts = []
    for side, spec in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        if spec is None:
            parts.append(f'<w:{side} w:val="none"/>')
        else:
            val, sz, color = spec
            parts.append(f'<w:{side} w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>')
    xml = f'<w:tcBorders {nsdecls("w")}>{"".join(parts)}</w:tcBorders>'
    tcPr.append(parse_xml(xml))


def set_table_borders(table, color=BORDER_LIGHT, sz=4):
    tblPr = table._tbl.tblPr
    for child in list(tblPr):
        if child.tag == qn("w:tblBorders"):
            tblPr.remove(child)
    xml = (
        f'<w:tblBorders {nsdecls("w")}>'
        f'  <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'  <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(parse_xml(xml))


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def set_table_fixed_width(table, col_widths_cm):
    table.autofit = False
    tblPr = table._tbl.tblPr
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    tblPr.append(tblLayout)
    total_dxa = int(sum(col_widths_cm) * 566.929)
    tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>')
    tblPr.append(tblW)
    for row in table.rows:
        for cell, w_cm in zip(row.cells, col_widths_cm):
            cell.width = Cm(w_cm)
            tcPr = cell._tc.get_or_add_tcPr()
            for child in list(tcPr):
                if child.tag == qn("w:tcW"):
                    tcPr.remove(child)
            tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(w_cm * 566.929)}" w:type="dxa"/>'))


def add_styled_run(p, text, size_pt=12, bold=False, italic=False, color_rgb=TEXT_DARK):
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size_pt)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = RGBColor(*color_rgb)
    # Đặt font EastAsia/CS đồng bộ
    rPr = r._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), "Times New Roman")
    rFonts.set(qn("w:hAnsi"), "Times New Roman")
    rFonts.set(qn("w:cs"), "Times New Roman")
    return r


def add_rich_math_p(container, text, prefix=None, prefix_color=TEXT_DARK, size_pt=11.5,
                    space_before=1.5, space_after=2.5, line_spacing=1.15, keep_with_next=False, align=None):
    p = container.add_paragraph()
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    p.paragraph_format.keep_with_next = keep_with_next
    if align is not None:
        p.alignment = align
    if prefix:
        add_styled_run(p, prefix, size_pt=size_pt, bold=True, color_rgb=prefix_color)
    add_text_with_math(p, text, default_size_pt=size_pt)
    return p


def add_dang_banner(doc, title_text):
    """Thanh tiêu đề dạng bài nền xanh ngọc, chữ trắng in đậm, giữ liền với phần dưới."""
    tbl = doc.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    cell = tbl.cell(0, 0)
    set_cell_shading(cell, TEAL_MAIN)
    set_cell_margins(cell, top=80, bottom=80, left=160, right=140)
    set_cell_borders(
        cell,
        top=("single", 6, TEAL_DARK),
        bottom=("single", 6, TEAL_DARK),
        left=("single", 18, PINK_MAIN),
        right=("single", 6, TEAL_DARK),
    )
    set_table_fixed_width(tbl, [17.9])
    set_row_cant_split(tbl.rows[0])

    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.keep_with_next = True
    add_styled_run(p, title_text, size_pt=12, bold=True, color_rgb=(255, 255, 255))

    # Khoảng đệm mảnh giữ liền với hộp Phương pháp giải
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(2)
    sp.paragraph_format.line_spacing = 0.5
    sp.paragraph_format.keep_with_next = True


def add_method_and_note_box(doc, method_lines, note_lines):
    """Hộp Phương pháp giải (nền xanh ngọc rất nhạt) và Lưu ý (nền hồng rất nhạt)."""
    # Hộp Phương pháp giải
    t1 = doc.add_table(rows=1, cols=1)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    c1 = t1.cell(0, 0)
    set_cell_shading(c1, TEAL_BG)
    set_cell_margins(c1, top=70, bottom=70, left=140, right=130)
    set_cell_borders(
        c1,
        top=("single", 4, "99F6E4"),
        bottom=("single", 4, "99F6E4"),
        left=("single", 18, TEAL_MAIN),
        right=("single", 4, "99F6E4"),
    )
    set_table_fixed_width(t1, [17.9])
    set_row_cant_split(t1.rows[0])

    p0 = c1.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(2)
    p0.paragraph_format.line_spacing = 1.15
    p0.paragraph_format.keep_with_next = True
    add_styled_run(p0, "Phương pháp giải: ", size_pt=11.5, bold=True, color_rgb=(15, 118, 110))
    add_text_with_math(p0, method_lines[0], default_size_pt=11.5)
    for line in method_lines[1:]:
        add_rich_math_p(c1, line, size_pt=11.5, space_before=1, space_after=1.5, line_spacing=1.15, keep_with_next=True)

    sp1 = doc.add_paragraph()
    sp1.paragraph_format.space_before = Pt(0)
    sp1.paragraph_format.space_after = Pt(2)
    sp1.paragraph_format.line_spacing = 0.4
    sp1.paragraph_format.keep_with_next = True

    # Hộp Lưu ý
    t2 = doc.add_table(rows=1, cols=1)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    c2 = t2.cell(0, 0)
    set_cell_shading(c2, PINK_BG)
    set_cell_margins(c2, top=65, bottom=65, left=140, right=130)
    set_cell_borders(
        c2,
        top=("single", 4, "FBCFE8"),
        bottom=("single", 4, "FBCFE8"),
        left=("single", 18, PINK_MAIN),
        right=("single", 4, "FBCFE8"),
    )
    set_table_fixed_width(t2, [17.9])
    set_row_cant_split(t2.rows[0])

    p1 = c2.paragraphs[0]
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(1.5)
    p1.paragraph_format.line_spacing = 1.15
    p1.paragraph_format.keep_with_next = True
    add_styled_run(p1, "Lưu ý: ", size_pt=11.5, bold=True, color_rgb=(190, 24, 93))
    add_text_with_math(p1, note_lines[0], default_size_pt=11.5)
    for line in note_lines[1:]:
        add_rich_math_p(c2, line, size_pt=11.5, space_before=1, space_after=1.5, line_spacing=1.15, keep_with_next=True)

    sp2 = doc.add_paragraph()
    sp2.paragraph_format.space_before = Pt(0)
    sp2.paragraph_format.space_after = Pt(3)
    sp2.paragraph_format.line_spacing = 0.4
    sp2.paragraph_format.keep_with_next = True


def fill_problem_cell(cell, prob_dict, bg_hex, label_color):
    set_cell_shading(cell, bg_hex)
    set_cell_margins(cell, top=85, bottom=85, left=120, right=120)
    cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP

    # Dòng đầu: Bài X. ...
    p0 = cell.paragraphs[0]
    p0.paragraph_format.space_before = Pt(0)
    p0.paragraph_format.space_after = Pt(2.5)
    p0.paragraph_format.line_spacing = 1.15
    add_styled_run(p0, f"{prob_dict['title']} ", size_pt=11.5, bold=True, color_rgb=label_color)
    if prob_dict.get("lead"):
        add_text_with_math(p0, prob_dict["lead"], default_size_pt=11.5)

    # Ảnh chèn ngay sau lead (nếu image_pos == 'after_lead')
    if prob_dict.get("image") and prob_dict.get("image_pos", "end") == "after_lead":
        p_img = cell.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(3)
        p_img.paragraph_format.space_after = Pt(3)
        r_img = p_img.add_run()
        r_img.add_picture(prob_dict["image"], width=Cm(prob_dict.get("image_width_cm", 7.8)))

    # Các câu nhỏ a), b), c)...
    for item in prob_dict.get("items", []):
        sub_lbl, sub_txt = item
        add_rich_math_p(
            cell, sub_txt, prefix=f"{sub_lbl} ", prefix_color=TEXT_DARK,
            size_pt=11.5, space_before=1.5, space_after=2, line_spacing=1.15
        )

    # Ảnh chèn ở cuối (mặc định)
    if prob_dict.get("image") and prob_dict.get("image_pos", "end") == "end":
        p_img = cell.add_paragraph()
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(2)
        r_img = p_img.add_run()
        r_img.add_picture(prob_dict["image"], width=Cm(prob_dict.get("image_width_cm", 7.6)))


def add_twin_table(doc, pairs):
    """Bảng 2 cột bằng nhau: Cột trái BÀI TẬP TẠI LỚP, Cột phải BÀI TẬP SONG SINH."""
    tbl = doc.add_table(rows=1 + len(pairs), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl, color=BORDER_LIGHT, sz=4)

    # Hàng tiêu đề
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)

    c_left, c_right = hdr_row.cells[0], hdr_row.cells[1]
    set_cell_shading(c_left, TEAL_MAIN)
    set_cell_shading(c_right, PINK_MAIN)
    set_cell_margins(c_left, top=75, bottom=75, left=100, right=100)
    set_cell_margins(c_right, top=75, bottom=75, left=100, right=100)

    p_l = c_left.paragraphs[0]
    p_l.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_l.paragraph_format.space_before = Pt(0)
    p_l.paragraph_format.space_after = Pt(0)
    add_styled_run(p_l, "BÀI TẬP TẠI LỚP", size_pt=11.5, bold=True, color_rgb=(255, 255, 255))

    p_r = c_right.paragraphs[0]
    p_r.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_r.paragraph_format.space_before = Pt(0)
    p_r.paragraph_format.space_after = Pt(0)
    add_styled_run(p_r, "BÀI TẬP SONG SINH", size_pt=11.5, bold=True, color_rgb=(255, 255, 255))

    for idx, (left_prob, right_prob) in enumerate(pairs, start=1):
        row = tbl.rows[idx]
        set_row_cant_split(row)
        fill_problem_cell(row.cells[0], left_prob, TEAL_CELL_BG, (15, 118, 110))
        fill_problem_cell(row.cells[1], right_prob, PINK_CELL_BG, (190, 24, 93))

    set_table_fixed_width(tbl, [8.95, 8.95])

    # Khoảng cách gọn giữa các dạng (không ngắt trang thủ công)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(6)
    sp.paragraph_format.line_spacing = 0.6


def build_phieu():
    doc = docx.Document()

    # Thiết lập khổ A4 dọc, lề 1.5 cm trên/dưới, 1.55 cm trái/phải (vùng in ngang = 21 - 3.1 = 17.9 cm)
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.5)
    sec.bottom_margin = Cm(1.5)
    sec.left_margin = Cm(1.55)
    sec.right_margin = Cm(1.55)
    sec.header_distance = Cm(0.75)
    sec.footer_distance = Cm(0.5)

    # Header: TOÁN 6 - THẦY THIÊN (không footer, không số trang)
    header = sec.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    hp.paragraph_format.space_before = Pt(0)
    hp.paragraph_format.space_after = Pt(2)
    add_styled_run(hp, "TOÁN 6 - THẦY THIÊN", size_pt=10.5, bold=True, color_rgb=(15, 118, 110))
    # Đường kẻ mảnh dưới header
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="2" w:color="{TEAL_MAIN}"/></w:pBdr>')
    hp._p.get_or_add_pPr().append(pBdr)

    # Đảm bảo footer trống hoàn toàn
    footer = sec.footer
    footer.paragraphs[0].text = ""

    # Tiêu đề chính của phiếu bài tập
    title_tbl = doc.add_table(rows=1, cols=1)
    title_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tc = title_tbl.cell(0, 0)
    set_cell_shading(tc, TEAL_BG)
    set_cell_margins(tc, top=110, bottom=110, left=160, right=160)
    set_cell_borders(
        tc,
        top=("single", 14, TEAL_MAIN),
        bottom=("single", 14, PINK_MAIN),
        left=("single", 6, TEAL_MAIN),
        right=("single", 6, PINK_MAIN),
    )
    set_table_fixed_width(title_tbl, [17.9])

    tp1 = tc.paragraphs[0]
    tp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp1.paragraph_format.space_before = Pt(0)
    tp1.paragraph_format.space_after = Pt(2)
    add_styled_run(tp1, "PHIẾU BÀI TẬP ÔN TẬP CUỐI HỌC KÌ I", size_pt=15, bold=True, color_rgb=(15, 118, 110))

    tp2 = tc.add_paragraph()
    tp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    tp2.paragraph_format.space_before = Pt(0)
    tp2.paragraph_format.space_after = Pt(0)
    add_styled_run(tp2, "MÔN TOÁN 6", size_pt=12, bold=True, color_rgb=(190, 24, 93))

    sp_top = doc.add_paragraph()
    sp_top.paragraph_format.space_before = Pt(0)
    sp_top.paragraph_format.space_after = Pt(5)
    sp_top.paragraph_format.line_spacing = 0.5

    # =========================================================================
    # DẠNG 1: TẬP HỢP, THỨ TỰ TRONG TẬP HỢP SỐ NGUYÊN VÀ SỐ ĐỐI
    # =========================================================================
    add_dang_banner(doc, "DẠNG 1. TẬP HỢP, THỨ TỰ TRONG TẬP HỢP SỐ NGUYÊN VÀ SỐ ĐỐI")
    add_method_and_note_box(
        doc,
        method_lines=[
            "Để liệt kê các phần tử của tập hợp, xác định đúng tập số ($\\mathbb{N}$ hay $\\mathbb{Z}$) và chọn tất cả các số thỏa mãn điều kiện chặn hai đầu.",
            "• So sánh số nguyên: mọi số nguyên âm đều nhỏ hơn $0$ và nhỏ hơn mọi số nguyên dương; giữa hai số nguyên âm, số nào có phần số tự nhiên lớn hơn thì nhỏ hơn.",
            "• Số đối của số nguyên $a$ là $-a$; số đối của $-a$ là $a$; số đối của $0$ là $0$.",
        ],
        note_lines=[
            "Phân biệt kĩ dấu $<$ (không lấy đầu mút) và dấu $\\le$ (có lấy đầu mút). Khi viết tập hợp bằng cách liệt kê, mỗi phần tử chỉ viết một lần, ngăn cách bởi dấu chấm phẩy.",
            "Khi sắp xếp tăng dần các số nguyên âm, dễ nhầm thứ tự ngược (chẳng hạn $-35 < -21$, không phải $-21 < -35$).",
        ],
    )
    add_twin_table(doc, [
        (
            {
                "title": "Bài 1.",
                "lead": "",
                "items": [
                    ("a)", r"Viết tập hợp $A = \{x \in \mathbb{N} \mid 4 < x \le 10\}$ bằng cách liệt kê các phần tử."),
                    ("b)", r"Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-21;\; 18;\; 0;\; -35;\; -7;\; 12$."),
                    ("c)", r"Tìm số đối của các số nguyên sau: $42$ và $-65$."),
                ],
            },
            {
                "title": "Bài 2.",
                "lead": "",
                "items": [
                    ("a)", r"Viết tập hợp $B = \{x \in \mathbb{N} \mid 6 \le x < 12\}$ bằng cách liệt kê các phần tử."),
                    ("b)", r"Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-19;\; 24;\; 0;\; -42;\; -9;\; 15$."),
                    ("c)", r"Tìm số đối của các số nguyên sau: $57$ và $-83$."),
                ],
            },
        ),
        (
            {
                "title": "Bài 3.",
                "lead": r"Viết tập hợp $E$ gồm các số nguyên $x$ thỏa mãn $-5 < x \le 1$ bằng cách liệt kê các phần tử, rồi chỉ ra số nguyên nhỏ nhất và số nguyên lớn nhất của tập hợp $E$.",
                "items": [],
            },
            {
                "title": "Bài 4.",
                "lead": r"Viết tập hợp $F$ gồm các số nguyên $x$ thỏa mãn $-6 \le x < 2$ bằng cách liệt kê các phần tử, rồi chỉ ra số nguyên nhỏ nhất và số nguyên lớn nhất của tập hợp $F$.",
                "items": [],
            },
        ),
    ])

    # =========================================================================
    # DẠNG 2: THỰC HIỆN PHÉP TÍNH VÀ TÍNH HỢP LÍ
    # =========================================================================
    add_dang_banner(doc, "DẠNG 2. THỰC HIỆN PHÉP TÍNH VÀ TÍNH HỢP LÍ")
    add_method_and_note_box(
        doc,
        method_lines=[
            r"Với bài tính hợp lí: biến đổi dấu để làm xuất hiện thừa số chung rồi áp dụng tính chất phân phối $a \cdot b + a \cdot c = a \cdot (b + c)$ nhằm tạo tổng tròn chục, tròn trăm.",
            r"• Với biểu thức có lũy thừa và dấu ngoặc: thực hiện theo thứ tự trong ngoặc $( ) \to [ ] \to \{ \}$; trong mỗi ngoặc tính lũy thừa trước, rồi nhân chia, cuối cùng cộng trừ. Dùng quy tắc $a^m : a^n = a^{m - n}$ ($a \ne 0,\; m \ge n$) và $a^0 = 1$ ($a \ne 0$).",
        ],
        note_lines=[
            "Khi đổi dấu trong tích, nhớ $(-a) \\cdot b = a \\cdot (-b) = -(a \\cdot b)$ để gom đúng thừa số chung.",
            "Không tính $a^0 = 0$; không trừ trước khi tính nhân hoặc lũy thừa.",
        ],
    )
    add_twin_table(doc, [
        (
            {
                "title": "Bài 5.",
                "lead": "",
                "items": [
                    ("a)", r"Tính hợp lí: $(-29) \cdot 37 + 29 \cdot (-63) + 150$."),
                    ("b)", r"Thực hiện phép tính: $4^7 : 4^5 + 2^3 \cdot [45 - {(9 - 3)}^2] - 2026^0$."),
                ],
            },
            {
                "title": "Bài 6.",
                "lead": "",
                "items": [
                    ("a)", r"Tính hợp lí: $(-34) \cdot 42 + 34 \cdot (-58) + 240$."),
                    ("b)", r"Thực hiện phép tính: $5^6 : 5^4 + 3^2 \cdot [50 - {(11 - 4)}^2] - 2027^0$."),
                ],
            },
        ),
    ])

    # =========================================================================
    # DẠNG 3: BÀI TOÁN THỰC TẾ VỀ BỘI CHUNG NHỎ NHẤT
    # =========================================================================
    add_dang_banner(doc, "DẠNG 3. BÀI TOÁN THỰC TẾ VỀ BỘI CHUNG NHỎ NHẤT")
    add_method_and_note_box(
        doc,
        method_lines=[
            "Bước 1: Gọi đại lượng cần tìm là $x$ (ghi rõ đơn vị và điều kiện $x \\in \\mathbb{N}^*$, kèm khoảng chặn).",
            "• Bước 2: Từ dữ kiện chia vừa đủ cho $a, b, c$ suy ra $x \\in \\text{BC}(a, b, c)$.",
            "• Bước 3: Phân tích $a, b, c$ ra thừa số nguyên tố để tìm $\\text{BCNN}(a, b, c)$, suy ra $\\text{BC}(a, b, c)$, đối chiếu điều kiện khoảng chặn và kết luận.",
        ],
        note_lines=[
            "Khi tìm $\\text{BCNN}$, phải chọn cả thừa số nguyên tố chung và riêng, mỗi thừa số lấy với số mũ lớn nhất.",
            "Nhớ kiểm tra điều kiện $x$ nằm đúng trong khoảng đề bài cho trước khi kết luận.",
        ],
    )
    add_twin_table(doc, [
        (
            {
                "title": "Bài 7.",
                "lead": r"Một trường THCS quyên góp được một số quyển vở trong khoảng từ $200$ đến $260$. Nếu xếp số quyển vở đó thành từng bó $8$, $12$ hoặc $15$ thì đều vừa đủ (không thừa). Tính số quyển vở mà trường đã quyên góp được.",
                "items": [],
            },
            {
                "title": "Bài 8.",
                "lead": r"Thư viện một trường THCS có một số cuốn sách trong khoảng từ $300$ đến $400$. Nếu xếp số sách đó thành từng chồng $10$, $12$ hoặc $18$ cuốn thì đều vừa đủ (không thừa). Tính số cuốn sách của thư viện đó.",
                "items": [],
            },
        ),
    ])

    # =========================================================================
    # DẠNG 4: HÌNH CÓ TRỤC ĐỐI XỨNG VÀ HÌNH CÓ TÂM ĐỐI XỨNG
    # =========================================================================
    add_dang_banner(doc, "DẠNG 4. HÌNH CÓ TRỤC ĐỐI XỨNG VÀ HÌNH CÓ TÂM ĐỐI XỨNG")
    add_method_and_note_box(
        doc,
        method_lines=[
            "Hình có trục đối xứng khi tồn tại đường thẳng $d$ chia hình thành hai phần mà nếu gấp theo $d$ thì hai phần chồng khít lên nhau.",
            "• Hình có tâm đối xứng khi tồn tại điểm $O$ sao cho quay hình quanh $O$ nửa vòng ($180^\\circ$) thì hình thu được chồng khít với chính nó ở vị trí ban đầu.",
        ],
        note_lines=[
            "Một hình có thể chỉ có trục đối xứng, chỉ có tâm đối xứng, có cả hai, hoặc không có cả hai. Tránh nhầm lẫn giữa gấp đôi (đối xứng trục) và quay nửa vòng (đối xứng tâm).",
        ],
    )
    add_twin_table(doc, [
        (
            {
                "title": "Bài 9.",
                "lead": "Quan sát các hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?",
                "items": [],
                "image": os.path.join(FIGS_DIR, "bai9_doi_xung.png"),
                "image_pos": "end",
                "image_width_cm": 8.2,
            },
            {
                "title": "Bài 10.",
                "lead": "Quan sát các hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?",
                "items": [],
                "image": os.path.join(FIGS_DIR, "bai10_doi_xung.png"),
                "image_pos": "end",
                "image_width_cm": 8.2,
            },
        ),
    ])

    # =========================================================================
    # DẠNG 5: CHU VI, DIỆN TÍCH HÌNH PHẲNG TRONG THỰC TIỄN
    # =========================================================================
    add_dang_banner(doc, "DẠNG 5. CHU VI, DIỆN TÍCH HÌNH PHẲNG TRONG THỰC TIỄN")
    add_method_and_note_box(
        doc,
        method_lines=[
            "Hình chữ nhật kích thước $a, b$: chu vi $C = 2(a + b)$, diện tích $S = a \\cdot b$.",
            "• Hình thoi có độ dài hai đường chéo $d_1, d_2$: diện tích $S = \\frac{d_1 \\cdot d_2}{2}$.",
            "• Diện tích phần còn lại bằng diện tích hình lớn trừ diện tích hình nằm bên trong; chi phí bằng diện tích nhân đơn giá tương ứng.",
        ],
        note_lines=[
            "Kiểm tra thống nhất đơn vị đo trước khi tính; nhớ chia $2$ khi tính diện tích hình thoi và ghi rõ đơn vị $\\text{m}$, $\\text{m}^2$, đồng ở kết quả.",
        ],
    )
    add_twin_table(doc, [
        (
            {
                "title": "Bài 11.",
                "lead": r"Một mảnh đất hình chữ nhật $ABCD$ có chiều dài $AB = 24\text{ m}$ và chiều rộng $BC = 14\text{ m}$. Ở giữa mảnh đất, người ta thiết kế một bồn hoa hình thoi $MNPQ$ có độ dài hai đường chéo là $MP = 12\text{ m}$ và $NQ = 8\text{ m}$ (hình vẽ). Phần đất còn lại được lát gạch làm sân chơi.",
                "image": os.path.join(FIGS_DIR, "bai11_manh_dat.png"),
                "image_pos": "after_lead",
                "image_width_cm": 6.2,
                "items": [
                    ("a)", r"Tính chu vi và diện tích của mảnh đất hình chữ nhật $ABCD$."),
                    ("b)", r"Tính diện tích bồn hoa hình thoi $MNPQ$ và diện tích phần đất lát gạch làm sân chơi."),
                    ("c)", r"Biết chi phí lát gạch là $110\,000$ đồng/$\text{m}^2$ và chi phí trồng hoa là $75\,000$ đồng/$\text{m}^2$. Tính tổng số tiền cần dùng để hoàn thiện sân chơi và bồn hoa đó."),
                ],
            },
            {
                "title": "Bài 12.",
                "lead": r"Một khu vườn hình chữ nhật $EFGH$ có chiều dài $EF = 30\text{ m}$ và chiều rộng $FG = 16\text{ m}$. Ở giữa khu vườn, người ta xây một hồ cá hình thoi $IJKL$ có độ dài hai đường chéo là $IK = 10\text{ m}$ và $JL = 14\text{ m}$ (hình vẽ). Phần đất còn lại được trồng cỏ.",
                "image": os.path.join(FIGS_DIR, "bai12_khu_vuon.png"),
                "image_pos": "after_lead",
                "image_width_cm": 6.2,
                "items": [
                    ("a)", r"Tính chu vi và diện tích của khu vườn hình chữ nhật $EFGH$."),
                    ("b)", r"Tính diện tích hồ cá hình thoi $IJKL$ và diện tích phần đất trồng cỏ."),
                    ("c)", r"Biết chi phí trồng cỏ là $60\,000$ đồng/$\text{m}^2$ và chi phí làm hồ cá là $120\,000$ đồng/$\text{m}^2$. Tính tổng số tiền cần dùng để hoàn thiện khu vườn đó."),
                ],
            },
        ),
    ])

    # =========================================================================
    # DẠNG 6: BÀI TOÁN THỰC TẾ VỀ PHÉP TÍNH SỐ NGUYÊN
    # =========================================================================
    add_dang_banner(doc, "DẠNG 6. BÀI TOÁN THỰC TẾ VỀ PHÉP TÍNH SỐ NGUYÊN")
    add_method_and_note_box(
        doc,
        method_lines=[
            "Tính tổng điểm: nhân số câu mỗi loại với số điểm quy định tương ứng (dùng số nguyên dương cho điểm cộng, số nguyên âm cho điểm trừ) rồi cộng các tích lại.",
            "• Tìm số câu đúng và sai khi biết tổng số câu và tổng điểm (phương pháp giả thiết tạm): giả sử trả lời đúng tất cả các câu để tính số điểm tối đa; lấy hiệu số điểm tối đa với điểm thực tế rồi chia cho độ chênh lệch điểm giữa một câu đúng và một câu sai để tìm số câu sai.",
        ],
        note_lines=[
            "Độ chênh lệch giữa một câu đúng ($+a$ điểm) và một câu sai ($-b$ điểm) là $a - (-b) = a + b$ điểm (không phải $a - b$). Luôn thử lại kết quả vào tổng điểm để kiểm chứng.",
        ],
    )
    add_twin_table(doc, [
        (
            {
                "title": "Bài 13.",
                "lead": r"Trong cuộc thi “Đấu trường Toán học” gồm $20$ câu hỏi, ban tổ chức quy định: mỗi câu trả lời đúng được $+5$ điểm, mỗi câu trả lời sai bị $-2$ điểm, mỗi câu không trả lời được $0$ điểm.",
                "items": [
                    ("a)", r"Bạn Lan trả lời đúng $13$ câu, trả lời sai $5$ câu và không trả lời $2$ câu. Tính tổng số điểm bạn Lan đạt được."),
                    ("b)", r"Bạn Minh đã trả lời hết cả $20$ câu (không bỏ qua câu nào) và đạt tổng cộng $58$ điểm. Hỏi bạn Minh đã trả lời đúng bao nhiêu câu và trả lời sai bao nhiêu câu?"),
                ],
            },
            {
                "title": "Bài 14.",
                "lead": r"Trong cuộc thi “Rung chuông vàng” gồm $25$ câu hỏi, ban tổ chức quy định: mỗi câu trả lời đúng được $+4$ điểm, mỗi câu trả lời sai bị $-1$ điểm, mỗi câu không trả lời được $0$ điểm.",
                "items": [
                    ("a)", r"Bạn Nam trả lời đúng $18$ câu, trả lời sai $4$ câu và không trả lời $3$ câu. Tính tổng số điểm bạn Nam đạt được."),
                    ("b)", r"Bạn Hoa đã trả lời hết cả $25$ câu (không bỏ qua câu nào) và đạt tổng cộng $75$ điểm. Hỏi bạn Hoa đã trả lời đúng bao nhiêu câu và trả lời sai bao nhiêu câu?"),
                ],
            },
        ),
    ])

    os.makedirs(os.path.dirname(OUT_PATH), exist_ok=True)
    doc.save(OUT_PATH)
    print(f"OK: Đã xuất phiếu bài tập tại {OUT_PATH}")


if __name__ == "__main__":
    build_phieu()
