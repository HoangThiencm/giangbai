# -*- coding: utf-8 -*-
import os, sys, re
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from de_cuong_docx_helper import latex_to_omml

# Palette
NAVY      = RGBColor(0x1B, 0x36, 0x5D)
BLUE      = RGBColor(0x1F, 0x61, 0x8D)
SKY       = RGBColor(0x5B, 0x9B, 0xD5)
TEAL      = RGBColor(0x0E, 0x66, 0x55)
GREEN     = RGBColor(0x14, 0x5A, 0x32)
GREEN_BD  = RGBColor(0x1E, 0x84, 0x49)
GOLD      = RGBColor(0xB7, 0x6E, 0x00)
GOLD_BD   = RGBColor(0xD4, 0x88, 0x06)
RED       = RGBColor(0xB0, 0x3A, 0x2E)
DARK      = RGBColor(0x1A, 0x20, 0x2C)
MUTED     = RGBColor(0x5D, 0x6D, 0x7E)
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)

BG_SLIDE  = RGBColor(0xF8, 0xFA, 0xFC)
BG_Q      = RGBColor(0xEB, 0xF5, 0xFB)
BG_SOL    = RGBColor(0xEA, 0xFA, 0xF1)
BG_ANS    = RGBColor(0xD4, 0xEF, 0xDF)
BG_WARN   = RGBColor(0xFE, 0xF9, 0xE7)
BORDER_LT = RGBColor(0xCD, 0xD6, 0xDF)

FONT_NAME = "Times New Roman"
A_NS   = "http://schemas.openxmlformats.org/drawingml/2006/main"
A14_NS = "http://schemas.microsoft.com/office/drawing/2010/main"
M_NS   = "http://schemas.openxmlformats.org/officeDocument/2006/math"
MC_NS  = "http://schemas.openxmlformats.org/markup-compatibility/2006"

def rgb_to_hex(rgb):
    return f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"

def add_omml_inline(p, latex_str, size_pt=26, color_rgb=DARK, bold=False):
    omml = latex_to_omml(latex_str)
    if omml is None:
        r = p.add_run(); r.text = latex_str
        r.font.name = FONT_NAME; r.font.size = Pt(size_pt); r.font.bold = bold; r.font.color.rgb = color_rgb
        return
    sz_val = str(int(size_pt * 100))
    hex_col = rgb_to_hex(color_rgb)
    for mr in omml.xpath('.//m:r', namespaces={'m': M_NS}):
        for wrpr in mr.xpath('./*[local-name()="rPr"]'):
            if wrpr.tag.endswith('}rPr') and 'wordprocessingml' in wrpr.tag:
                mr.remove(wrpr)
        arpr = etree.Element(f"{{{A_NS}}}rPr", lang="vi-VN", sz=sz_val, b="1" if bold else "0")
        sfill = etree.SubElement(arpr, f"{{{A_NS}}}solidFill")
        etree.SubElement(sfill, f"{{{A_NS}}}srgbClr", val=hex_col)
        etree.SubElement(arpr, f"{{{A_NS}}}latin", typeface="Cambria Math")
        mrpr = mr.find(f"{{{M_NS}}}rPr")
        if mrpr is not None:
            mr.insert(list(mr).index(mrpr) + 1, arpr)
        else:
            mr.insert(0, arpr)

    mc_ac = etree.Element(f"{{{MC_NS}}}AlternateContent", nsmap={'mc': MC_NS, 'a14': A14_NS, 'm': M_NS})
    choice = etree.SubElement(mc_ac, f"{{{MC_NS}}}Choice", Requires="a14")
    a14m = etree.SubElement(choice, f"{{{A14_NS}}}m")
    ompara = etree.SubElement(a14m, f"{{{M_NS}}}oMathPara")
    ompara.append(omml)
    p._p.append(mc_ac)

def add_rich(p, text, size_pt=26, color=DARK, bold=False, italic=False):
    tokens = re.split(r'(\$[^$]+\$|\*\*[^*]+\*\*|\*[^*]+\*)', text)
    for tok in tokens:
        if not tok: continue
        if tok.startswith('$') and tok.endswith('$') and len(tok) >= 2:
            add_omml_inline(p, tok[1:-1], size_pt=size_pt, color_rgb=color, bold=bold)
        elif tok.startswith('**') and tok.endswith('**') and len(tok) >= 4:
            add_rich(p, tok[2:-2], size_pt=size_pt, color=color, bold=True, italic=italic)
        elif tok.startswith('*') and tok.endswith('*') and len(tok) >= 2:
            add_rich(p, tok[1:-1], size_pt=size_pt, color=color, bold=bold, italic=True)
        else:
            r = p.add_run(); r.text = tok
            r.font.name = FONT_NAME; r.font.size = Pt(size_pt)
            r.font.bold = bold; r.font.italic = italic; r.font.color.rgb = color

def add_click_appear(slide, shapes):
    shapes = [s for s in shapes if s is not None]
    if not shapes: return
    spids = [str(sh.shape_id) for sh in shapes]
    ctn_id = 3
    pars, blds = [], []
    for spid in spids:
        i1, i2, i3, i4 = ctn_id, ctn_id+1, ctn_id+2, ctn_id+3
        ctn_id += 4
        pars.append(f'''
        <p:par><p:cTn id="{i1}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst><p:childTnLst>
          <p:par><p:cTn id="{i2}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
            <p:par><p:cTn id="{i3}" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" nodeType="clickEffect">
              <p:stCondLst><p:cond delay="0"/></p:stCondLst><p:childTnLst>
                <p:set><p:cBhvr><p:cTn id="{i4}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>
                <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>
                </p:cBhvr><p:to><p:strVal val="visible"/></p:to></p:set>
              </p:childTnLst></p:cTn></p:par>
          </p:childTnLst></p:cTn></p:par>
        </p:childTnLst></p:cTn></p:par>''')
        blds.append(f'<p:bldP spid="{spid}" grpId="0"/>')
    xml = f'''<p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
      <p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>
        <p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(pars)}</p:childTnLst></p:cTn>
        <p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
        <p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst></p:seq>
      </p:childTnLst></p:cTn></p:par></p:tnLst><p:bldLst>{"".join(blds)}</p:bldLst></p:timing>'''
    slide._element.append(etree.fromstring(xml))

def set_bg(slide, color=BG_SLIDE):
    fill = slide.background.fill; fill.solid(); fill.fore_color.rgb = color

def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text.strip()

def add_header(slide, title, badge_text, footer_left, slide_num, total_slides):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.92))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()

    acc = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.92), Inches(13.333), Inches(0.06))
    acc.fill.solid(); acc.fill.fore_color.rgb = SKY; acc.line.fill.background()

    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.65), Inches(0.16), Inches(3.30), Inches(0.58))
    badge.adjustments[0] = 0.25
    badge.fill.solid(); badge.fill.fore_color.rgb = BLUE; badge.line.color.rgb = SKY; badge.line.width = Pt(1.2)
    btf = badge.text_frame; btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
    add_rich(bp, badge_text, size_pt=17, color=WHITE, bold=True)

    tb = slide.shapes.add_textbox(Inches(0.42), Inches(0.08), Inches(9.10), Inches(0.76))
    tf = tb.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    t_sz = 26 if len(title) > 36 else (28 if len(title) > 28 else 32)
    add_rich(p, title, size_pt=t_sz, color=WHITE, bold=True)

    fline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.42), Inches(7.10), Inches(12.49), Inches(0.02))
    fline.fill.solid(); fline.fill.fore_color.rgb = SKY; fline.line.fill.background()

    ftb = slide.shapes.add_textbox(Inches(0.42), Inches(7.13), Inches(9.8), Inches(0.30))
    add_rich(ftb.text_frame.paragraphs[0], footer_left, size_pt=13, color=MUTED)

    ptb = slide.shapes.add_textbox(Inches(10.5), Inches(7.13), Inches(2.41), Inches(0.30))
    pp = ptb.text_frame.paragraphs[0]; pp.alignment = PP_ALIGN.RIGHT
    add_rich(pp, f"Slide {slide_num} / {total_slides}", size_pt=13, color=NAVY, bold=True)

def add_box(slide, l, t, w, h, lines, header=None, bg=WHITE, bd=BORDER_LT, header_color=BLUE,
            size_pt=26, header_pt=None, color=DARK, v_anchor=MSO_ANCHOR.TOP, space_after=4, bd_pt=1.5):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.adjustments[0] = 0.03
    sh.fill.solid(); sh.fill.fore_color.rgb = bg
    sh.line.color.rgb = bd; sh.line.width = Pt(bd_pt)
    tf = sh.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.18); tf.margin_right = Inches(0.16)
    tf.margin_top = Inches(0.06); tf.margin_bottom = Inches(0.06)
    tf.vertical_anchor = v_anchor

    first = True
    if header:
        p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT; p.space_after = Pt(4)
        add_rich(p, header, size_pt=(header_pt or min(size_pt, 26)), color=header_color, bold=True)
        first = False
    for item in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            txt, col, bld = item
            add_rich(p, txt, size_pt=size_pt, color=col, bold=bld)
        else:
            add_rich(p, item, size_pt=size_pt, color=color)
    return sh

def add_pic_box(slide, img_path, l, t, w, h):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.adjustments[0] = 0.03
    sh.fill.solid(); sh.fill.fore_color.rgb = WHITE
    sh.line.color.rgb = BORDER_LT; sh.line.width = Pt(1.2)
    with Image.open(img_path) as im:
        iw, ih = im.size
    bw, bh = w - 0.16, h - 0.16
    asp = iw / ih
    if asp > bw / bh:
        pw, ph = bw, bw / asp
    else:
        ph, pw = bh, bh * asp
    slide.shapes.add_picture(img_path, Inches(l + 0.08 + (bw - pw)/2), Inches(t + 0.08 + (bh - ph)/2), Inches(pw), Inches(ph))
    return sh

def add_section_slide(prs, sec_num, sec_title, subtitle, desc, slide_num, total_slides):
    s = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(s, NAVY)
    acc = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.15), Inches(11.7), Inches(0.08))
    acc.fill.solid(); acc.fill.fore_color.rgb = GOLD_BD; acc.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.25), Inches(11.7), Inches(0.8))
    add_rich(tb.text_frame.paragraphs[0], sec_num, size_pt=30, color=GOLD_BD, bold=True)
    tb2 = s.shapes.add_textbox(Inches(0.8), Inches(2.45), Inches(11.7), Inches(1.8))
    tf2 = tb2.text_frame; tf2.word_wrap = True
    add_rich(tf2.paragraphs[0], sec_title, size_pt=42, color=WHITE, bold=True)
    tb3 = s.shapes.add_textbox(Inches(0.8), Inches(4.45), Inches(11.7), Inches(1.6))
    tf3 = tb3.text_frame; tf3.word_wrap = True
    p = tf3.paragraphs[0]; p.space_after = Pt(8)
    add_rich(p, subtitle, size_pt=28, color=SKY, bold=True)
    p2 = tf3.add_paragraph()
    add_rich(p2, desc, size_pt=24, color=RGBColor(0xE5, 0xE8, 0xE8))
    ptb = s.shapes.add_textbox(Inches(10.5), Inches(7.05), Inches(2.38), Inches(0.32))
    pp = ptb.text_frame.paragraphs[0]; pp.alignment = PP_ALIGN.RIGHT
    add_rich(pp, f"Slide {slide_num} / {total_slides}", size_pt=14, color=SKY, bold=True)
    set_notes(s, f"Chuyển sang {sec_num}: {sec_title}. {desc}")

def add_cover_slide(prs, tag, title, subtitle, bullets):
    s = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(s, NAVY)
    gl = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.52), Inches(11.7), Inches(0.08))
    gl.fill.solid(); gl.fill.fore_color.rgb = GOLD_BD; gl.line.fill.background()
    tb = s.shapes.add_textbox(Inches(0.8), Inches(0.65), Inches(11.7), Inches(0.75))
    add_rich(tb.text_frame.paragraphs[0], tag, size_pt=25, color=SKY, bold=True)
    tb2 = s.shapes.add_textbox(Inches(0.8), Inches(1.80), Inches(11.7), Inches(1.85))
    tf2 = tb2.text_frame; tf2.word_wrap = True
    add_rich(tf2.paragraphs[0], title, size_pt=44, color=GOLD_BD, bold=True)
    p2 = tf2.add_paragraph(); p2.space_before = Pt(6)
    add_rich(p2, subtitle, size_pt=36, color=WHITE, bold=True)
    add_box(s, 0.8, 3.95, 11.7, 2.85, bullets, bg=RGBColor(0x21, 0x43, 0x70), bd=SKY,
            size_pt=26, color=WHITE, v_anchor=MSO_ANCHOR.MIDDLE, space_after=6)
    return s

def add_mcq_slide(prs, title, badge, footer_left, sn, total, q_text, opts, ans_letter, explain, img_path=None):
    s = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(s)
    add_header(s, title, badge, footer_left, sn, total)
    max_opt = max(len(o) for o in opts)
    if img_path:
        q_sz = 26 if len(q_text) > 100 else 28
        add_box(s, 0.42, 1.12, 12.49, 1.25, [q_text], bg=BG_Q, bd=BLUE, size_pt=q_sz, v_anchor=MSO_ANCHOR.MIDDLE)
        add_pic_box(s, img_path, 0.42, 2.50, 12.49, 2.20)
        # 2x2 options below image
        bw, bh = 6.12, 0.96
        coords = [(0.42, 4.86), (6.79, 4.86), (0.42, 5.94), (6.79, 5.94)]
        o_sz = 26 if max_opt > 24 else 28
        ov = None
        for (ox, oy), otxt in zip(coords, opts):
            add_box(s, ox, oy, bw, bh, [otxt], bg=WHITE, bd=SKY, size_pt=o_sz, color=NAVY, v_anchor=MSO_ANCHOR.MIDDLE)
            if otxt.startswith(ans_letter + "."):
                ov = add_box(s, ox, oy, bw, bh, [(f"✓ {otxt}", GREEN, True)], bg=BG_ANS, bd=GREEN_BD, size_pt=o_sz, v_anchor=MSO_ANCHOR.MIDDLE, bd_pt=2.5)
        add_click_appear(s, [ov])
    else:
        q_sz = 26 if len(q_text) > 120 else 30
        q_h = 1.95 if len(q_text) > 110 else (1.60 if len(q_text) > 65 else 1.35)
        add_box(s, 0.42, 1.12, 12.49, q_h, [q_text], bg=BG_Q, bd=BLUE, size_pt=q_sz, v_anchor=MSO_ANCHOR.MIDDLE)
        otop = 1.12 + q_h + 0.16
        avail = 6.96 - otop
        if max_opt <= 30:
            bw = 6.12
            bh = min(1.85, (avail - 0.18)/2.0)
            coords = [(0.42, otop), (6.79, otop), (0.42, otop + bh + 0.18), (6.79, otop + bh + 0.18)]
            ov = None
            for (ox, oy), otxt in zip(coords, opts):
                add_box(s, ox, oy, bw, bh, [otxt], bg=WHITE, bd=SKY, size_pt=28, color=NAVY, v_anchor=MSO_ANCHOR.MIDDLE)
                if otxt.startswith(ans_letter + "."):
                    ov = add_box(s, ox, oy, bw, bh, [(f"✓ {otxt}", GREEN, True)], bg=BG_ANS, bd=GREEN_BD, size_pt=28, v_anchor=MSO_ANCHOR.MIDDLE, bd_pt=2.5)
            add_click_appear(s, [ov])
        else:
            bh = (avail - 0.30)/4.0
            o_sz = 25 if max_opt > 68 else 28
            ov = None
            for i, otxt in enumerate(opts):
                oy = otop + i*(bh + 0.10)
                add_box(s, 0.42, oy, 12.49, bh, [otxt], bg=WHITE, bd=SKY, size_pt=o_sz, color=NAVY, v_anchor=MSO_ANCHOR.MIDDLE)
                if otxt.startswith(ans_letter + "."):
                    ov = add_box(s, 0.42, oy, 12.49, bh, [(f"✓ {otxt}", GREEN, True)], bg=BG_ANS, bd=GREEN_BD, size_pt=o_sz, v_anchor=MSO_ANCHOR.MIDDLE, bd_pt=2.5)
            add_click_appear(s, [ov])
    set_notes(s, f"Đáp án đúng: {ans_letter}. {explain}")
    return s

def add_essay_slide(prs, title, badge, footer_left, sn, total, q_lines, sol_lines,
                    q_h=2.05, q_sz=26, sol_sz=25, img_path=None, img_side='right', note=""):
    s = prs.slides.add_slide(prs.slide_layouts[6]); set_bg(s)
    add_header(s, title, badge, footer_left, sn, total)
    if img_path and img_side == 'right':
        add_box(s, 0.42, 1.12, 7.80, q_h, q_lines, header="Đề bài", bg=BG_Q, bd=BLUE, size_pt=q_sz, header_pt=22, space_after=4)
        add_pic_box(s, img_path, 8.38, 1.12, 4.53, 5.84)
        sol_top = 1.12 + q_h + 0.14
        sol_sh = add_box(s, 0.42, sol_top, 7.80, 6.96 - sol_top, sol_lines, header="✎ Lời giải chi tiết",
                         bg=BG_SOL, bd=GREEN_BD, header_color=GREEN, size_pt=sol_sz, header_pt=22, space_after=4, bd_pt=2.0)
        add_click_appear(s, [sol_sh])
    elif img_path and img_side == 'middle':
        add_box(s, 0.42, 1.10, 12.49, q_h, q_lines, bg=BG_Q, bd=BLUE, size_pt=q_sz, space_after=3)
        im_top = 1.10 + q_h + 0.10
        im_h = 2.05
        add_pic_box(s, img_path, 0.42, im_top, 12.49, im_h)
        sol_top = im_top + im_h + 0.12
        sol_sh = add_box(s, 0.42, sol_top, 12.49, 6.98 - sol_top, sol_lines, header="✎ Lời giải chi tiết",
                         bg=BG_SOL, bd=GREEN_BD, header_color=GREEN, size_pt=sol_sz, header_pt=22, space_after=4, bd_pt=2.0)
        add_click_appear(s, [sol_sh])
    else:
        add_box(s, 0.42, 1.12, 12.49, q_h, q_lines, header="Đề bài", bg=BG_Q, bd=BLUE, size_pt=q_sz, header_pt=22, space_after=4)
        sol_top = 1.12 + q_h + 0.14
        sol_sh = add_box(s, 0.42, sol_top, 12.49, 6.96 - sol_top, sol_lines, header="✎ Lời giải chi tiết",
                         bg=BG_SOL, bd=GREEN_BD, header_color=GREEN, size_pt=sol_sz, header_pt=22, space_after=4, bd_pt=2.0)
        add_click_appear(s, [sol_sh])
    set_notes(s, note or f"{title}: HS tự làm vào vở, sau đó GV nhấn chuột hiện lời giải chi tiết.")
    return s
