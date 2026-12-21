import os, sys, re, pathlib
import docx
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

sys.path.insert(0, os.path.abspath('.'))
from TROLYTHIEN.engine.de_cuong_docx_helper import latex_to_omml

OUT_ROOT = pathlib.Path(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12\ON TAP HK 1 - DAY THEM')
FIG_ROOT = pathlib.Path(r'TROLYTHIEN\TEMP\14.12\twin_figs')
FIG_ROOT.mkdir(parents=True, exist_ok=True)


def set_borders_none(tbl):
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(f'<w:tblBorders {nsdecls("w")}>'
        '<w:top w:val="none"/><w:left w:val="none"/><w:bottom w:val="none"/>'
        '<w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>'
        '</w:tblBorders>')
    tblPr.append(borders)


def set_borders_grid(tbl, color="000000", sz="4"):
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        '</w:tblBorders>')
    tblPr.append(borders)


def set_cell_margins(cell, top=25, bottom=25, left=50, right=50):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val)); node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_bg(cell, hex_col):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_col}"/>'))


def add_rich(p, text, size=13, bold=False, italic=False):
    tokens = re.split(r'(\$[^$]+\$|\*\*[^*]+\*\*|\*[^*]+\*)', text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith('$') and tok.endswith('$') and len(tok) >= 2:
            omml = latex_to_omml(tok[1:-1])
            if omml is not None:
                sz2 = str(int(size * 2))
                for mr in omml.findall('.//{http://schemas.openxmlformats.org/officeDocument/2006/math}r'):
                    wrpr = mr.find('{http://schemas.openxmlformats.org/wordprocessingml/2006/main}rPr')
                    if wrpr is None:
                        wrpr = OxmlElement('w:rPr')
                        mr.insert(0, wrpr)
                    for tag_n in ('w:sz', 'w:szCs'):
                        el = wrpr.find(qn(tag_n))
                        if el is None:
                            el = OxmlElement(tag_n); wrpr.append(el)
                        el.set(qn('w:val'), sz2)
                p._element.append(omml)
            else:
                r = p.add_run(tok[1:-1]); r.font.name = "Times New Roman"; r.font.size = Pt(size)
        elif tok.startswith('**') and tok.endswith('**') and len(tok) >= 4:
            add_rich(p, tok[2:-2], size=size, bold=True, italic=italic)
        elif tok.startswith('*') and tok.endswith('*') and len(tok) >= 2:
            add_rich(p, tok[1:-1], size=size, bold=bold, italic=True)
        else:
            r = p.add_run(tok)
            r.font.name = "Times New Roman"; r.font.size = Pt(size)
            r.font.bold = bold; r.font.italic = italic


def add_p(container, text="", size=13, bold=False, italic=False,
          align=WD_ALIGN_PARAGRAPH.JUSTIFY, sb=0, sa=0.5, ls=1.00):
    p = container.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(sb); pf.space_after = Pt(sa); pf.line_spacing = ls
    if text and re.match(r'^(\*\*)?[a-d]\)(\*\*)?\s+', text):
        pf.first_line_indent = Cm(1.0)
    if text:
        add_rich(p, text, size=size, bold=bold, italic=italic)
    return p


def init_a4_doc():
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.00); sec.bottom_margin = Cm(1.00)
    sec.left_margin = Cm(2.00); sec.right_margin = Cm(1.50)
    return doc


def add_exam_header(doc, grade, exam_no):
    htbl = doc.add_table(rows=1, cols=2)
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_none(htbl)
    c0, c1 = htbl.rows[0].cells
    c0.width = Cm(7.5); c1.width = Cm(10.0)
    set_cell_margins(c0, 8, 8, 15, 15); set_cell_margins(c1, 8, 8, 15, 15)

    p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(1)
    add_rich(p0, "ÔN TẬP CUỐI HỌC KỲ 1", size=13)
    p0b = c0.add_paragraph(); p0b.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0b.paragraph_format.space_after = Pt(4)
    add_rich(p0b, "**LỚP DẠY THÊM TOÁN THCS**", size=12.5)

    bt = c0.add_table(rows=1, cols=1)
    bt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(bt, "000000", "6")
    bc = bt.rows[0].cells[0]; bc.width = Cm(4.8)
    set_cell_margins(bc, 30, 30, 50, 50)
    bp = bc.paragraphs[0]; bp.alignment = WD_ALIGN_PARAGRAPH.CENTER; bp.paragraph_format.space_after = Pt(0)
    add_rich(bp, f"**ĐỀ SỐ {exam_no:02d}**", size=13)

    p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1.paragraph_format.space_after = Pt(1)
    add_rich(p1, "**ĐỀ ÔN TẬP CUỐI HỌC KỲ 1 (SONG SINH)**", size=13)
    p1b = c1.add_paragraph(); p1b.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1b.paragraph_format.space_after = Pt(1)
    add_rich(p1b, "**NĂM HỌC: 2026 - 2027**", size=13)
    p1c = c1.add_paragraph(); p1c.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1c.paragraph_format.space_after = Pt(1)
    add_rich(p1c, f"**MÔN: TOÁN {grade}**", size=13)
    p1d = c1.add_paragraph(); p1d.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1d.paragraph_format.space_after = Pt(0)
    add_rich(p1d, "*Thời gian: 90 phút (Không kể thời gian phát đề)*", size=12)


def add_opts_row(doc, opts, cols=4, size=13):
    rows = (len(opts) + cols - 1) // cols
    t = doc.add_table(rows=rows, cols=cols)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_none(t)
    w = Cm(17.50 / cols)
    idx = 0
    for r in range(rows):
        for c in range(cols):
            if idx >= len(opts):
                break
            cell = t.rows[r].cells[c]; cell.width = w
            set_cell_margins(cell, 2, 2, 16, 8)
            p = cell.paragraphs[0]; p.paragraph_format.space_after = Pt(1); p.paragraph_format.line_spacing = 1.00
            if c == 0 and re.match(r'^(\*\*)?[a-d]\)(\*\*)?\s+', opts[idx]):
                p.paragraph_format.first_line_indent = Cm(1.0)
            txt = re.sub(r'^([A-D]\.)(\s+)', r'**\1**\2', opts[idx])
            add_rich(p, txt, size=size)
            idx += 1


def add_center_pic(doc, img_path, width_cm):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(img_path), width=Cm(width_cm))


def add_text_with_right_pic(doc, lines, img_path, pic_w_cm=6.2, size=13):
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_none(t)
    c0, c1 = t.rows[0].cells
    c0.width = Cm(17.50 - pic_w_cm - 0.25); c1.width = Cm(pic_w_cm + 0.3)
    set_cell_margins(c0, 8, 8, 0, 50); set_cell_margins(c1, 8, 8, 20, 0)
    c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    for i, ln in enumerate(lines):
        p = c0.paragraphs[0] if i == 0 else c0.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        p.paragraph_format.space_after = Pt(0.5); p.paragraph_format.line_spacing = 1.00
        if re.match(r'^(\*\*)?[a-d]\)(\*\*)?\s+', ln):
            p.paragraph_format.first_line_indent = Cm(1.0)
        add_rich(p, ln, size=size)
    pc = c1.paragraphs[0]; pc.alignment = WD_ALIGN_PARAGRAPH.CENTER; pc.paragraph_format.space_after = Pt(0)
    pc.add_run().add_picture(str(img_path), width=Cm(pic_w_cm))


def add_hdc_block(doc, grade, exam_no, mcqs, tl_rows):
    add_p(doc, f"**ĐÁP ÁN & HƯỚNG DẪN CHẤM — ĐỀ SỐ {exam_no:02d} (TOÁN {grade})**",
          size=12.5, align=WD_ALIGN_PARAGRAPH.CENTER, sb=2, sa=3)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm — Mỗi câu đúng 0,25 điểm)**", size=11.5, sa=2)
    mt = doc.add_table(rows=2, cols=13)
    mt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(mt, "000000", "4")
    mt.rows[0].cells[0].paragraphs[0].add_run("Câu").bold = True
    mt.rows[1].cells[0].paragraphs[0].add_run("Đáp án").bold = True
    for i in range(13):
        for r in (0, 1):
            cell = mt.rows[r].cells[i]
            cell.width = Cm(1.9 if i == 0 else 1.30)
            set_cell_margins(cell, 20, 20, 15, 15)
            if r == 0:
                set_cell_bg(cell, "EBF5FB")
            p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            if i > 0:
                add_rich(p, f"**{i}**" if r == 0 else f"**{mcqs[i-1]}**", size=10.5)

    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", size=11.5, sb=4, sa=2)
    tt = doc.add_table(rows=len(tl_rows) + 1, cols=3)
    tt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(tt, "000000", "4")
    for ci, htxt in enumerate(["Bài / Ý", "Nội dung đáp án & lời giải tóm tắt", "Điểm"]):
        cell = tt.rows[0].cells[ci]
        set_cell_bg(cell, "EBF5FB"); set_cell_margins(cell, 22, 22, 35, 35)
        p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        add_rich(p, f"**{htxt}**", size=11)
    for ri, (lbl, lines, sc) in enumerate(tl_rows, 1):
        c0, c1, c2 = tt.rows[ri].cells
        c0.width = Cm(2.2); c1.width = Cm(13.5); c2.width = Cm(1.8)
        for c in (c0, c1, c2):
            set_cell_margins(c, 18, 18, 35, 35)
        p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(0)
        add_rich(p0, f"**{lbl}**", size=10.5)
        for li, ln in enumerate(lines):
            p1 = c1.paragraphs[0] if li == 0 else c1.add_paragraph()
            p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p1.paragraph_format.space_after = Pt(1); p1.paragraph_format.line_spacing = 1.02
            add_rich(p1, ln, size=10.5)
        p2 = c2.paragraphs[0]; p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(0)
        add_rich(p2, f"**{sc}**", size=10.5)


def fmt_vnd(n):
    return f"{int(n):,}".replace(",", "\\,")
