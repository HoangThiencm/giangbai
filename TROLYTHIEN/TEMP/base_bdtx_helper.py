# -*- coding: utf-8 -*-
"""
Script tạo 2 Kế hoạch Bồi dưỡng thường xuyên năm học 2026-2027:
1. Kế hoạch BDTX Cá nhân Hoàng Tấn Thiên (Tổ trưởng Tổ Toán - Tin)
2. Kế hoạch BDTX Tổ Toán - Tin học - Trường THCS Trần Phú
Chuẩn Nghị định 30/2020/NĐ-CP, Font Times New Roman 13pt, Header/Footer viền xanh #5B9BD5.
"""

import os
import sys
from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml, OxmlElement
from docx.oxml.ns import nsdecls, qn

COLOR_BLACK = RGBColor(0, 0, 0)
COLOR_RED = RGBColor(220, 20, 20)
COLOR_BLUE = "5B9BD5"


def create_base_document():
    doc = docx.Document()
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.79)     # 20 mm
        section.bottom_margin = Inches(0.79)  # 20 mm
        section.left_margin = Inches(1.18)    # 30 mm
        section.right_margin = Inches(0.59)   # 15 mm
        section.header_distance = Inches(0.45)
        section.footer_distance = Inches(0.45)

    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(13)
    normal_style.font.color.rgb = COLOR_BLACK
    normal_style.paragraph_format.line_spacing = 1.2
    normal_style.paragraph_format.space_before = Pt(2)
    normal_style.paragraph_format.space_after = Pt(2)
    normal_style.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    normal_style.paragraph_format.first_line_indent = Inches(0.5)  # 1.27 cm
    return doc


def set_cell_border(cell, **kwargs):
    """kwargs: top, bottom, left, right: dict(val='single', sz='4', color='000000')"""
    tc = cell._tc
    tcPr = tc.get_or_add_tcPr()
    tcBorders = tcPr.first_child_found_in("w:tcBorders")
    if tcBorders is None:
        tcBorders = OxmlElement('w:tcBorders')
        tcPr.append(tcBorders)
    for edge in ('top', 'left', 'bottom', 'right', 'insideH', 'insideV'):
        edge_data = kwargs.get(edge)
        if edge_data:
            tag = 'w:{}'.format(edge)
            element = tcBorders.find(qn(tag))
            if element is None:
                element = OxmlElement(tag)
                tcBorders.append(element)
            for key, val in edge_data.items():
                element.set(qn('w:{}'.format(key)), str(val))


def format_table_borders_closed(table):
    """Đóng khung kín 4 cạnh viền ngoài và các nét kẻ bên trong."""
    tblPr = table._tbl.tblPr
    old_borders = tblPr.find(qn('w:tblBorders'))
    if old_borders is not None:
        tblPr.remove(old_borders)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="single" w:sz="4" w:space="0" w:color="000000"/>\n'
        f'  <w:left w:val="single" w:sz="4" w:space="0" w:color="000000"/>\n'
        f'  <w:bottom w:val="single" w:sz="4" w:space="0" w:color="000000"/>\n'
        f'  <w:right w:val="single" w:sz="4" w:space="0" w:color="000000"/>\n'
        f'  <w:insideH w:val="single" w:sz="4" w:space="0" w:color="000000"/>\n'
        f'  <w:insideV w:val="single" w:sz="4" w:space="0" w:color="000000"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    header_tr = table.rows[0]._tr.get_or_add_trPr()
    header_tr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))


def set_table_no_borders(table):
    tblPr = table._tbl.tblPr
    old_borders = tblPr.find(qn('w:tblBorders'))
    if old_borders is not None:
        tblPr.remove(old_borders)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def setup_native_header_footer(doc, header_right_text="Giáo viên: Hoàng Tấn Thiên", footer_left_text="Môn: Toán – Tổ Toán - Tin"):
    for section in doc.sections:
        section.different_first_page_header_footer = False
        
        # --- HEADER ---
        header = section.header
        header.is_linked_to_previous = False
        for p in header.paragraphs:
            p.text = ""
        tbl_h = header.add_table(rows=1, cols=2, width=Inches(6.5))
        tbl_h.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_no_borders(tbl_h)
        c0, c1 = tbl_h.rows[0].cells
        c0.width = Inches(3.25)
        c1.width = Inches(3.25)
        
        # Đường kẻ dưới màu xanh dương #5B9BD5 (size 6)
        border_blue_bottom = {'bottom': {'val': 'single', 'sz': '6', 'color': COLOR_BLUE}}
        set_cell_border(c0, **border_blue_bottom)
        set_cell_border(c1, **border_blue_bottom)
        
        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p0.paragraph_format.first_line_indent = Inches(0)
        p0.paragraph_format.space_before = Pt(0)
        p0.paragraph_format.space_after = Pt(2)
        r0 = p0.add_run("Trường THCS Trần Phú")
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(11)
        r0.font.color.rgb = COLOR_BLACK
        
        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p1.paragraph_format.first_line_indent = Inches(0)
        p1.paragraph_format.space_before = Pt(0)
        p1.paragraph_format.space_after = Pt(2)
        r1 = p1.add_run(header_right_text)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(11)
        r1.font.color.rgb = COLOR_BLACK
        
        # --- FOOTER ---
        footer = section.footer
        footer.is_linked_to_previous = False
        for p in footer.paragraphs:
            p.text = ""
        tbl_f = footer.add_table(rows=1, cols=3, width=Inches(6.5))
        tbl_f.alignment = WD_TABLE_ALIGNMENT.CENTER
        set_table_no_borders(tbl_f)
        fc0, fc1, fc2 = tbl_f.rows[0].cells
        fc0.width = Inches(2.6)  # 40%
        fc1.width = Inches(1.6)  # 25%
        fc2.width = Inches(2.3)  # 35%
        
        border_blue_top = {'top': {'val': 'single', 'sz': '6', 'color': COLOR_BLUE}}
        set_cell_border(fc0, **border_blue_top)
        set_cell_border(fc1, **border_blue_top)
        set_cell_border(fc2, **border_blue_top)
        
        fp0 = fc0.paragraphs[0]
        fp0.alignment = WD_ALIGN_PARAGRAPH.LEFT
        fp0.paragraph_format.first_line_indent = Inches(0)
        fp0.paragraph_format.space_before = Pt(2)
        fp0.paragraph_format.space_after = Pt(0)
        fr0 = fp0.add_run(footer_left_text)
        fr0.font.name = "Times New Roman"
        fr0.font.size = Pt(10)
        fr0.font.color.rgb = COLOR_BLACK
        
        fp1 = fc1.paragraphs[0]
        fp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
        fp1.paragraph_format.first_line_indent = Inches(0)
        fp1.paragraph_format.space_before = Pt(2)
        fp1.paragraph_format.space_after = Pt(0)
        fr1_pre = fp1.add_run("- Trang ")
        fr1_pre.font.name = "Times New Roman"
        fr1_pre.font.size = Pt(10)
        # XML Field Page chuẩn OOXML (phải nằm trong thẻ <w:r>)
        r_pg = fp1.add_run()
        r_pg.font.name = "Times New Roman"
        r_pg.font.size = Pt(10)
        fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
        instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
        fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
        fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
        r_pg._r.append(fldChar1)
        r_pg._r.append(instrText)
        r_pg._r.append(fldChar2)
        r_pg._r.append(fldChar3)
        fr1_post = fp1.add_run(" -")
        fr1_post.font.name = "Times New Roman"
        fr1_post.font.size = Pt(10)
        
        fp2 = fc2.paragraphs[0]
        fp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        fp2.paragraph_format.first_line_indent = Inches(0)
        fp2.paragraph_format.space_before = Pt(2)
        fp2.paragraph_format.space_after = Pt(0)
        fr2 = fp2.add_run("Năm học: 2026-2027")
        fr2.font.name = "Times New Roman"
        fr2.font.size = Pt(10)
        fr2.font.color.rgb = COLOR_BLACK


def remove_all_tables_first_line_indent(doc):
    for table in doc.tables:
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.first_line_indent = Inches(0)


def add_run_parsed(paragraph, text, default_bold=False, default_italic=False, default_size=13, default_color=COLOR_BLACK):
    """Phân tích các đoạn [CHỮ ĐỎ: ...] hoặc văn bản bình thường."""
    tokens = re.split(r'(\[CHỮ ĐỎ:[^\]]+\])', text)
    for token in tokens:
        if not token:
            continue
        if token.startswith('[CHỮ ĐỎ:') and token.endswith(']'):
            red_content = token[8:-1].strip()
            r = paragraph.add_run(red_content)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(default_size)
            r.font.color.rgb = COLOR_RED
            r.bold = default_bold
            r.italic = default_italic
        else:
            r = paragraph.add_run(token)
            r.font.name = 'Times New Roman'
            r.font.size = Pt(default_size)
            r.font.color.rgb = default_color
            r.bold = default_bold
            r.italic = default_italic


def add_p(doc, text="", bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.JUSTIFY, space_before=2, space_after=2, indent=True, size=13):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.2
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.first_line_indent = Inches(0.5) if indent else Inches(0)
    if text:
        add_run_parsed(p, text, default_bold=bold, default_italic=italic, default_size=size)
    return p


def add_heading_1(doc, title_text):
    return add_p(doc, title_text, bold=True, space_before=6, space_after=3, indent=True, size=13)


def add_heading_2(doc, title_text):
    return add_p(doc, title_text, bold=True, italic=True, space_before=4, space_after=2, indent=True, size=13)


def add_can_cu(doc, list_cancu):
    for i, cc in enumerate(list_cancu):
        add_p(doc, cc, italic=True, space_before=1, space_after=1, indent=True, size=13)


# Import re for regex parsing in add_run_parsed
import re

print("Base setup module ready.")
