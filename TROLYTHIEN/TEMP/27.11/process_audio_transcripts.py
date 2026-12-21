# -*- coding: utf-8 -*-
import os
import sys
import datetime
from docx import Document
from docx.shared import Inches, Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_run_font(run, name='Times New Roman', size_pt=13, bold=False, italic=False, color_rgb=(0,0,0)):
    run.font.name = name
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    if color_rgb:
        run.font.color.rgb = RGBColor(*color_rgb)
    rPr = run._r.get_or_add_rPr()
    rFonts = parse_xml(f'<w:rFonts {nsdecls("w")} w:ascii="{name}" w:hAnsi="{name}" w:cs="{name}" w:eastAsia="{name}"/>')
    rPr.append(rFonts)

def create_formatted_docx(doc_title, sub_title, text_paragraphs, output_docx_path, is_structured=False):
    doc = Document()
    for section in doc.sections:
        section.page_width = Mm(210)
        section.page_height = Mm(297)
        section.top_margin = Mm(20)
        section.bottom_margin = Mm(20)
        section.left_margin = Mm(30)
        section.right_margin = Mm(15)

    # Tiêu đề
    p_title = doc.add_paragraph()
    p_title.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_title.paragraph_format.space_before = Pt(0)
    p_title.paragraph_format.space_after = Pt(3)
    r_title = p_title.add_run(doc_title)
    set_run_font(r_title, size_pt=14, bold=True, color_rgb=(0, 32, 96))

    # Thông tin phụ
    if sub_title:
        p_sub = doc.add_paragraph()
        p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_sub.paragraph_format.space_before = Pt(0)
        p_sub.paragraph_format.space_after = Pt(14)
        r_sub = p_sub.add_run(sub_title)
        set_run_font(r_sub, size_pt=11.5, italic=True, color_rgb=(80, 80, 80))

    # Nội dung
    for item in text_paragraphs:
        item = item.strip()
        if not item:
            continue
        p = doc.add_paragraph()
        p.paragraph_format.line_spacing = 1.2
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(3)

        # Tiêu đề mục La Mã (I., II., ...)
        if is_structured and any(item.startswith(f"{rome}.") for rome in ["I", "II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]):
            p.paragraph_format.first_line_indent = Inches(0)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(4)
            r = p.add_run(item)
            set_run_font(r, size_pt=13, bold=True, color_rgb=(192, 0, 0))
        # Đoạn đối thoại / phân vai (kể cả có mốc thời gian [MM:SS])
        elif item.startswith("[") and ":" in item and "]:" not in item.split(" ", 1)[0]:
            p.paragraph_format.first_line_indent = Inches(0.5)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            # Split at the speaker colon after timestamp, e.g. "[00:25] Sư Phụ: ..."
            close_idx = item.find("]")
            colon_idx = item.find(":", close_idx) if close_idx != -1 else -1
            if colon_idx != -1 and colon_idx - close_idx < 45:
                r_spk = p.add_run(item[:colon_idx + 1] + " ")
                set_run_font(r_spk, size_pt=13, bold=True, color_rgb=(0, 32, 96))
                r_cnt = p.add_run(item[colon_idx + 1:].strip())
                set_run_font(r_cnt, size_pt=13, bold=False)
            else:
                r = p.add_run(item)
                set_run_font(r, size_pt=13, bold=False)
        elif any(item.startswith(prefix) for prefix in ["Sư Phụ:", "Bậc Thầy:", "Thượng Hoàng:", "Tịnh Bảo:", "Thiện Hướng:", "Ngọc Thiện:", "Ngọc Liên:", "Đệ tử:"]):
            p.paragraph_format.first_line_indent = Inches(0.5)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            parts = item.split(':', 1)
            r_spk = p.add_run(parts[0] + ": ")
            set_run_font(r_spk, size_pt=13, bold=True, color_rgb=(0, 32, 96))
            r_cnt = p.add_run(parts[1].strip())
            set_run_font(r_cnt, size_pt=13, bold=False)
        else:
            p.paragraph_format.first_line_indent = Inches(0.5)
            p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            r = p.add_run(item)
            set_run_font(r, size_pt=13, bold=False)

    os.makedirs(os.path.dirname(output_docx_path), exist_ok=True)
    doc.save(output_docx_path)
    print(f"Created docx: {output_docx_path}")

def save_text_file(content_text, output_txt_path):
    os.makedirs(os.path.dirname(output_txt_path), exist_ok=True)
    with open(output_txt_path, 'w', encoding='utf-8') as f:
        f.write(content_text.strip() + "\n")
    print(f"Created txt: {output_txt_path}")
