# -*- coding: utf-8 -*-
import os, sys, re, math
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\08.12'))
from de_cuong_docx_helper import latex_to_omml
from build_ppt_answers import load_var_from_script
from mcq_explanations import MCQ_SOL_6, MCQ_SOL_9

EXAMS_6 = load_var_from_script(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan6\generate_5_de_toan6.py', 'EXAMS')
EXAMS_9 = load_var_from_script(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan9\generate_5_de_toan9.py', 'EXAMS_9')

FIG6_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan6\figs')
FIG9_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan9\figs')
OUT6 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_6_HKI_2026_2027\Dap_An_Bo_5_De_Toan_6_HKI_2026_2027.pptx')
OUT9 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_9_HKI_2026_2027\Dap_An_Bo_5_De_Toan_9_HKI_2026_2027.pptx')

# Colors & Namespaces
NAVY    = RGBColor(0x1B, 0x36, 0x5D)
BLUE    = RGBColor(0x1F, 0x61, 0x8D)
SKY     = RGBColor(0x5B, 0x9B, 0xD5)
GOLD    = RGBColor(0xD4, 0x88, 0x06)
RED     = RGBColor(0xC0, 0x39, 0x2B)
GREEN   = RGBColor(0x14, 0x5A, 0x32)
DARK    = RGBColor(0x1A, 0x20, 0x2C)
MUTED   = RGBColor(0x5D, 0x6D, 0x7E)
BG_SL   = RGBColor(0xF8, 0xFA, 0xFC)
WHITE   = RGBColor(0xFF, 0xFF, 0xFF)
Q_BG    = RGBColor(0xEB, 0xF5, 0xFB)
SOL_BG  = RGBColor(0xEA, 0xFA, 0xF1)
SOL_BD  = RGBColor(0x27, 0xAE, 0x60)

FONT_NAME = "Times New Roman"
A_NS   = "http://schemas.openxmlformats.org/drawingml/2006/main"
A14_NS = "http://schemas.microsoft.com/office/drawing/2010/main"
M_NS   = "http://schemas.openxmlformats.org/officeDocument/2006/math"
MC_NS  = "http://schemas.openxmlformats.org/markup-compatibility/2006"

def rgb_to_hex(rgb):
    return f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"

# ==============================================================================
# 100% NATIVE POWERPOINT EQUATION (a14:m / m:oMath) INJECTOR
# ==============================================================================
def add_omml_inline(p, latex_str, size_pt=30, color_rgb=DARK, bold=False):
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

def add_text_with_ppt_omml(p, text, size_pt=30, color_rgb=DARK, bold=False, italic=False):
    parts = re.split(r'(\$[^$]+\$)', text)
    for part in parts:
        if not part:
            continue
        if part.startswith('$') and part.endswith('$') and len(part) >= 2:
            add_omml_inline(p, part[1:-1], size_pt=size_pt, color_rgb=color_rgb, bold=bold)
        else:
            r = p.add_run(); r.text = part
            r.font.name = FONT_NAME; r.font.size = Pt(size_pt)
            r.font.bold = bold; r.font.italic = italic; r.font.color.rgb = color_rgb

# ==============================================================================
# NATIVE POWERPOINT ON-CLICK APPEAR ANIMATION (<p:timing>)
# ==============================================================================
def add_click_appear_animations(slide, shapes_to_animate):
    if not shapes_to_animate:
        return
    spids = [str(sh.shape_id) for sh in shapes_to_animate]
    ctn_id = 3
    pars_xml, blds_xml = [], []
    for spid in spids:
        id1, id2, id3, id4 = ctn_id, ctn_id + 1, ctn_id + 2, ctn_id + 3
        ctn_id += 4
        pars_xml.append(f'''
        <p:par>
          <p:cTn id="{id1}" fill="hold">
            <p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>
            <p:childTnLst>
              <p:par>
                <p:cTn id="{id2}" fill="hold">
                  <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                  <p:childTnLst>
                    <p:par>
                      <p:cTn id="{id3}" presetID="1" presetClass="entr" presetSubtype="0" fill="hold" nodeType="clickEffect">
                        <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                        <p:childTnLst>
                          <p:set>
                            <p:cBhvr>
                              <p:cTn id="{id4}" dur="1" fill="hold">
                                <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                              </p:cTn>
                              <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>
                              <p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>
                            </p:cBhvr>
                            <p:to><p:strVal val="visible"/></p:to>
                          </p:set>
                        </p:childTnLst>
                      </p:cTn>
                    </p:par>
                  </p:childTnLst>
                </p:cTn>
              </p:par>
            </p:childTnLst>
          </p:cTn>
        </p:par>''')
        blds_xml.append(f'<p:bldP spid="{spid}" grpId="0"/>')

    timing_xml = f'''
    <p:timing xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"
              xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main">
      <p:tnLst>
        <p:par>
          <p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">
            <p:childTnLst>
              <p:seq concurrent="1" nextAc="seek">
                <p:cTn id="2" dur="indefinite" nodeType="mainSeq">
                  <p:childTnLst>{"".join(pars_xml)}</p:childTnLst>
                </p:cTn>
                <p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
                <p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>
              </p:seq>
            </p:childTnLst>
          </p:cTn>
        </p:par>
      </p:tnLst>
      <p:bldLst>{"".join(blds_xml)}</p:bldLst>
    </p:timing>'''
    slide._element.append(etree.fromstring(timing_xml))

# ==============================================================================
# SLIDE BUILDING HELPERS (100% EQUATION OMML + 30pt)
# ==============================================================================
def new_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs

def set_bg(sl, rgb):
    fill = sl.background.fill; fill.solid(); fill.fore_color.rgb = rgb

def add_cover(prs, grade_str):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(sl, NAVY)
    bar = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.4), Inches(11.73), Inches(0.12))
    bar.fill.solid(); bar.fill.fore_color.rgb = GOLD; bar.line.fill.background()
    tb = sl.shapes.add_textbox(Inches(0.7), Inches(1.75), Inches(11.93), Inches(4.8))
    tf = tb.text_frame; tf.word_wrap = True
    for idx, (txt, sz, bold, ital, col, sb) in enumerate([
        ("TRƯỜNG THCS TRẦN PHÚ — TỔ TOÁN – TIN", 30, True, False, RGBColor(0xFB,0xE7,0xC6), 0),
        ("BÀI GIẢNG GIẢI CHI TIẾT BỘ 5 ĐỀ ÔN TẬP HKI", 38, True, False, WHITE, 24),
        (f"MÔN {grade_str.upper()} (ĐỀ 1 – ĐỀ 5)", 34, True, False, RGBColor(0x85,0xC1,0xE9), 18),
        ("100% Công thức Equation  •  Hiện Đề bài → Nhấn chuột hiện Bài giải chi tiết", 28, False, True, WHITE, 30),
        ("Năm học: 2026 – 2027   |   GV: Hoàng Tấn Thiên", 30, False, False, RGBColor(0xD5,0xF5,0xE3), 16),
    ]):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER; p.space_before = Pt(sb)
        r = p.add_run(); r.text = txt
        r.font.name = FONT_NAME; r.font.size = Pt(sz); r.font.bold = bold; r.font.italic = ital; r.font.color.rgb = col

def add_divider(prs, exam_label, grade_str):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(sl, RGBColor(0x1F, 0x4E, 0x79))
    pill = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(2.5), Inches(1.9), Inches(8.33), Inches(3.6))
    pill.fill.solid(); pill.fill.fore_color.rgb = WHITE
    pill.line.color.rgb = GOLD; pill.line.width = Pt(3)
    tf = pill.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for idx, (txt, sz, bold, ital, col, sb) in enumerate([
        ("GIẢI CHI TIẾT ĐỀ ÔN TẬP CUỐI HKI", 30, True, False, BLUE, 0),
        (f"{exam_label} — {grade_str.upper()}", 42, True, False, NAVY, 12),
        ("I. Trắc nghiệm (12 câu)   •   II. Tự luận (5 bài)", 30, False, True, MUTED, 14),
    ]):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.CENTER; p.space_before = Pt(sb)
        r = p.add_run(); r.text = txt
        r.font.name = FONT_NAME; r.font.size = Pt(sz); r.font.bold = bold; r.font.italic = ital; r.font.color.rgb = col

def add_hdr_ftr(sl, title_txt, tag_txt, footer_txt):
    set_bg(sl, BG_SL)
    hdr = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.88))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = NAVY; hdr.line.fill.background()
    tb = sl.shapes.add_textbox(Inches(0.4), Inches(0.10), Inches(10.0), Inches(0.68))
    tf = tb.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    r = tf.paragraphs[0].add_run(); r.text = title_txt
    r.font.name = FONT_NAME; r.font.size = Pt(30); r.font.bold = True; r.font.color.rgb = WHITE

    if tag_txt:
        bdg = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.55), Inches(0.13), Inches(2.4), Inches(0.60))
        bdg.fill.solid(); bdg.fill.fore_color.rgb = GOLD; bdg.line.fill.background()
        btf = bdg.text_frame; btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run(); br.text = tag_txt
        br.font.name = FONT_NAME; br.font.size = Pt(26); br.font.bold = True; br.font.color.rgb = WHITE

    line = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.4), Inches(7.14), Inches(12.53), Inches(0.025))
    line.fill.solid(); line.fill.fore_color.rgb = SKY; line.line.fill.background()
    ftb = sl.shapes.add_textbox(Inches(0.4), Inches(7.17), Inches(12.53), Inches(0.30))
    fr = ftb.text_frame.paragraphs[0].add_run()
    fr.text = f"Trường THCS Trần Phú  |  {footer_txt}  |  Nhấn chuột để hiện Lời giải chi tiết"
    fr.font.name = FONT_NAME; fr.font.size = Pt(13); fr.font.color.rgb = MUTED

def add_omml_box(sl, left, top, width, height, fill_rgb, border_rgb, lines, font_pt=30, v_anchor=MSO_ANCHOR.TOP):
    """lines: list of (prefix_bold, body_with_dollar_math, prefix_color, body_color)"""
    box = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    box.adjustments[0] = 0.03
    box.fill.solid(); box.fill.fore_color.rgb = fill_rgb
    box.line.color.rgb = border_rgb; box.line.width = Pt(1.75)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.20); tf.margin_right = Inches(0.20)
    tf.margin_top = Inches(0.09); tf.margin_bottom = Inches(0.08)
    tf.vertical_anchor = v_anchor

    for idx, (pref, body, pcol, bcol) in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(2 if idx > 0 else 0)
        p.space_after = Pt(2)
        if pref:
            r1 = p.add_run(); r1.text = pref
            r1.font.name = FONT_NAME; r1.font.size = Pt(font_pt); r1.font.bold = True; r1.font.color.rgb = pcol
        if body:
            add_text_with_ppt_omml(p, body, size_pt=font_pt, color_rgb=bcol)
    return box

def add_option_card_omml(sl, left, top, width, height, letter, text_latex, font_pt=30):
    card = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    card.adjustments[0] = 0.08
    card.fill.solid(); card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = RGBColor(0xB8, 0xC9, 0xDC); card.line.width = Pt(1.5)

    bdg_w = 0.66
    bdg_h = min(0.66, height - 0.14)
    bdg = sl.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(left + 0.14), Inches(top + (height - bdg_h) / 2),
        Inches(bdg_w), Inches(bdg_h)
    )
    bdg.adjustments[0] = 0.2
    bdg.fill.solid(); bdg.fill.fore_color.rgb = NAVY; bdg.line.fill.background()
    btf = bdg.text_frame; btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    btf.margin_left = btf.margin_right = btf.margin_top = btf.margin_bottom = 0
    bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
    br = bp.add_run(); br.text = letter.rstrip('.')
    br.font.name = FONT_NAME; br.font.size = Pt(28); br.font.bold = True; br.font.color.rgb = WHITE

    tb = sl.shapes.add_textbox(
        Inches(left + 0.14 + bdg_w + 0.16), Inches(top + 0.04),
        Inches(width - bdg_w - 0.38), Inches(height - 0.08)
    )
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = tf.margin_right = tf.margin_top = tf.margin_bottom = 0
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    add_text_with_ppt_omml(p, text_latex, size_pt=font_pt, color_rgb=DARK)
    return card

# ==============================================================================
# MCQ SLIDE: 100% NATIVE OMML + 4-CARD GRID + DETAILED SOLUTION ON CLICK!
# ==============================================================================
def approx_plain_len(s):
    return len(re.sub(r'\\[a-zA-Z]+|[{}$]', '', s))

def add_mcq_slide_omml(prs, exam_lbl, grade_str, q_num, q_spec, ans_letter, sol_expl, fig_dir):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    add_hdr_ftr(sl, f"{exam_lbl} — Trắc nghiệm: Câu {q_num}", "Trắc nghiệm", f"{grade_str} – HKI 2026-2027")

    stem = q_spec['stem']
    opts = q_spec['opts']
    has_cases = any(r'\begin{cases}' in t for _, t in opts)

    fig_name = q_spec.get('fig') or q_spec.get('side_fig')
    fig_path = os.path.join(fig_dir, fig_name) if fig_name else None

    if q_spec.get('fig'):
        add_omml_box(sl, 0.4, 0.98, 12.53, 0.95, Q_BG, SKY, [(f"Câu {q_num}. ", stem, NAVY, DARK)], font_pt=30, v_anchor=MSO_ANCHOR.MIDDLE)
        sl.shapes.add_picture(fig_path, Inches(2.4), Inches(2.00), width=Inches(8.5))
        gap = 0.22
        cw = (12.53 - 3 * gap) / 4
        for i, (l, t) in enumerate(opts):
            add_option_card_omml(sl, 0.4 + i * (cw + gap), 4.18, cw, 0.85, l, t, font_pt=30)
        sol_box = add_omml_box(sl, 0.4, 5.15, 12.53, 1.90, SOL_BG, SOL_BD, [
            ("Lời giải: ", sol_expl, GREEN, DARK),
            ("⇒ Đáp án đúng: ", f"Chọn {ans_letter}", GREEN, RED),
        ], font_pt=28)
    elif q_spec.get('side_fig'):
        add_omml_box(sl, 0.4, 1.00, 8.35, 1.65, Q_BG, SKY, [(f"Câu {q_num}. ", stem, NAVY, DARK)], font_pt=30)
        sl.shapes.add_picture(fig_path, Inches(9.0), Inches(1.15), width=Inches(3.85))
        gap_x, gap_y = 0.22, 0.16
        cw = (8.35 - gap_x) / 2
        ch = 0.98
        for i, (l, t) in enumerate(opts):
            col, row = i % 2, i // 2
            add_option_card_omml(sl, 0.4 + col * (cw + gap_x), 2.80 + row * (ch + gap_y), cw, ch, l, t, font_pt=30)
        sol_box = add_omml_box(sl, 0.4, 5.08, 12.53, 1.96, SOL_BG, SOL_BD, [
            ("Lời giải: ", sol_expl, GREEN, DARK),
            ("⇒ Đáp án đúng: ", f"Chọn {ans_letter}", GREEN, RED),
        ], font_pt=28)
    else:
        q_len = approx_plain_len(stem)
        q_h = 0.98 if (q_len <= 56 and has_cases) else (1.02 if q_len <= 44 else (1.48 if q_len <= 92 else 1.85))
        add_omml_box(sl, 0.4, 0.98, 12.53, q_h, Q_BG, SKY, [(f"Câu {q_num}. ", stem, NAVY, DARK)], font_pt=30, v_anchor=MSO_ANCHOR.MIDDLE if q_h < 1.1 else MSO_ANCHOR.TOP)

        gap_x, gap_y = 0.28, 0.14
        cw = (12.53 - gap_x) / 2
        opt_top = 0.98 + q_h + 0.12
        ch = 1.34 if has_cases else (1.02 if q_h <= 1.5 else 0.92)
        opt_pt = 26 if has_cases else 30
        for i, (l, t) in enumerate(opts):
            col, row = i % 2, i // 2
            add_option_card_omml(sl, 0.4 + col * (cw + gap_x), opt_top + row * (ch + gap_y), cw, ch, l, t, font_pt=opt_pt)

        sol_top = opt_top + 2 * ch + gap_y + 0.16
        sol_h = max(1.45, 7.04 - sol_top)
        sol_box = add_omml_box(sl, 0.4, sol_top, 12.53, sol_h, SOL_BG, SOL_BD, [
            ("Lời giải: ", sol_expl, GREEN, DARK),
            ("⇒ Đáp án đúng: ", f"Chọn {ans_letter}", GREEN, RED),
        ], font_pt=28 if has_cases else 30)

    add_click_appear_animations(sl, [sol_box])

# ==============================================================================
# ESSAY SLIDES: 100% NATIVE OMML + STEP-BY-STEP CLICK ANIMATION!
# ==============================================================================
def add_tl_slide_omml(prs, exam_lbl, grade_str, bai_title, q_text, sol_steps, fig_path=None):
    step_list = []
    for t, _ in sol_steps:
        for seg in t.split('\n'):
            seg = seg.strip()
            if seg:
                step_list.append(seg)

    cpl = 29 if fig_path else 45
    q_lines = max(1, math.ceil((approx_plain_len(q_text) + 8) / cpl))
    s_lines = sum(max(1, math.ceil((approx_plain_len(s) + 3) / cpl)) for s in step_list)
    has_tall = any(r'\frac' in s or r'\begin{cases}' in s for s in step_list + [q_text])

    if q_lines + s_lines <= (6 if has_tall else 7) and len(step_list) <= 2:
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        add_hdr_ftr(sl, f"{exam_lbl} — {bai_title}", "Tự luận", f"{grade_str} – HKI 2026-2027")
        w = 8.2 if fig_path else 12.53
        q_h = min(2.4, max(1.30, 0.55 + q_lines * 0.62))
        add_omml_box(sl, 0.4, 1.00, w, q_h, Q_BG, SKY, [("Đề bài: ", q_text, NAVY, DARK)], font_pt=30)
        sol_top = 1.00 + q_h + 0.16
        sol_h = 7.04 - sol_top
        sol_lines = [("Bài giải:", "", GREEN, GREEN)] + [("▸ ", s, BLUE, DARK) for s in step_list]
        sol_box = add_omml_box(sl, 0.4, sol_top, w, sol_h, SOL_BG, SOL_BD, sol_lines, font_pt=30)
        if fig_path and os.path.exists(fig_path):
            sl.shapes.add_picture(fig_path, Inches(8.8), Inches(1.40), width=Inches(4.15))
        add_click_appear_animations(sl, [sol_box])
    else:
        # Slide 1: Đề bài (+ Hình vẽ)
        sl_q = prs.slides.add_slide(prs.slide_layouts[6])
        add_hdr_ftr(sl_q, f"{exam_lbl} — {bai_title} (Đề bài)", "Tự luận", f"{grade_str} – HKI 2026-2027")
        w = 8.2 if fig_path else 12.53
        q_paras = [("Đề bài:", "", NAVY, NAVY)] + [("", seg, DARK, DARK) for seg in q_text.split('\n') if seg.strip()]
        add_omml_box(sl_q, 0.4, 1.02, w, 5.95, Q_BG, SKY, q_paras, font_pt=30)
        if fig_path and os.path.exists(fig_path):
            sl_q.shapes.add_picture(fig_path, Inches(8.8), Inches(1.40), width=Inches(4.15))

        # Slide 2+: Bài giải từng bước (mỗi click hiện 1 bước!)
        max_sl = 5 if (fig_path or has_tall) else 6
        chunks = []; cur = []; cur_l = 0
        for s in step_list:
            nl = max(1, math.ceil((approx_plain_len(s) + 3) / cpl)) + (1 if r'\begin{cases}' in s else 0)
            if cur and (cur_l + nl > max_sl or len(cur) >= 3):
                chunks.append(cur); cur = []; cur_l = 0
            cur.append(s); cur_l += nl
        if cur: chunks.append(cur)

        for ci, ch in enumerate(chunks):
            sfx = f" ({ci+1}/{len(chunks)})" if len(chunks) > 1 else ""
            sl_s = prs.slides.add_slide(prs.slide_layouts[6])
            add_hdr_ftr(sl_s, f"{exam_lbl} — {bai_title} (Bài giải{sfx})", "Bài giải", f"{grade_str} – HKI 2026-2027")
            if fig_path and os.path.exists(fig_path):
                sl_s.shapes.add_picture(fig_path, Inches(8.8), Inches(1.40), width=Inches(4.15))
            anim_shapes = []
            cur_y = 1.02
            avail_h = 5.98
            weights = [max(1, math.ceil((approx_plain_len(s) + 3) / cpl)) + (1 if r'\begin{cases}' in s else 0) for s in ch]
            tot_w = sum(weights)
            for s, wt in zip(ch, weights):
                bh = max(1.15, (avail_h - 0.14 * (len(ch) - 1)) * (wt / tot_w))
                if cur_y + bh > 7.04:
                    bh = max(1.0, 7.04 - cur_y)
                b = add_omml_box(sl_s, 0.4, cur_y, w, bh, SOL_BG, SOL_BD, [("▸ ", s, GREEN, DARK)], font_pt=30, v_anchor=MSO_ANCHOR.MIDDLE)
                anim_shapes.append(b)
                cur_y += bh + 0.14
            add_click_appear_animations(sl_s, anim_shapes)

# ==============================================================================
# BUILD BOTH FULL DECKS (TOÁN 6 & TOÁN 9)
# ==============================================================================
def build_deck_6():
    prs = new_deck()
    add_cover(prs, "Toán 6")
    for spec in EXAMS_6:
        lbl = spec['label_upper']
        add_divider(prs, lbl, "Toán 6")
        sols = MCQ_SOL_6[lbl]
        for idx, q in enumerate(spec['mcqs'], 1):
            add_mcq_slide_omml(prs, lbl, "Toán 6", idx, q, spec['mcq_ans'][idx - 1], sols[idx - 1], FIG6_DIR)
        sol_map = {k.split('\n')[0]: v for k, v in spec['tl_rows']}
        for tag, (_, qtxt) in zip(["Bài 1a", "Bài 1b", "Bài 1c"], spec['b1']):
            add_tl_slide_omml(prs, lbl, "Toán 6", tag, qtxt, sol_map[tag])
        add_tl_slide_omml(prs, lbl, "Toán 6", "Bài 2a", spec['b2a'], sol_map["Bài 2a"])
        add_tl_slide_omml(prs, lbl, "Toán 6", "Bài 2b", spec['b2b'], sol_map["Bài 2b"])
        add_tl_slide_omml(prs, lbl, "Toán 6", "Bài 2c", spec['b2c'], sol_map["Bài 2c"], fig_path=os.path.join(FIG6_DIR, spec['b2c_fig']))
        add_tl_slide_omml(prs, lbl, "Toán 6", "Bài 2d", spec['b2d'], sol_map["Bài 2d"])
        add_tl_slide_omml(prs, lbl, "Toán 6", "Bài 3", spec['b3'], sol_map["Bài 3"])
        b4_fig = os.path.join(FIG6_DIR, spec['b4_fig'])
        for idx_s, (tag, (pref, subq)) in enumerate(zip(["Bài 4a", "Bài 4b", "Bài 4c"], spec['b4_subs'])):
            full_q = (spec['b4_stem'] + "\n" + pref + subq) if idx_s == 0 else (pref + subq)
            add_tl_slide_omml(prs, lbl, "Toán 6", tag, full_q, sol_map[tag], fig_path=b4_fig)
        for idx_s, (tag, (pref, subq)) in enumerate(zip(["Bài 5a", "Bài 5b"], spec['b5_subs'])):
            full_q = (spec['b5_stem'] + "\n" + pref + subq) if idx_s == 0 else (pref + subq)
            add_tl_slide_omml(prs, lbl, "Toán 6", tag, full_q, sol_map[tag])
    prs.save(OUT6)
    print(f"Saved OMML PPT Toán 6 ({len(prs.slides)} slides): {OUT6}")

def build_deck_9():
    prs = new_deck()
    add_cover(prs, "Toán 9")
    for spec in EXAMS_9:
        lbl = spec['label_upper']
        add_divider(prs, lbl, "Toán 9")
        sols = MCQ_SOL_9[lbl]
        for idx, q in enumerate(spec['mcqs'], 1):
            add_mcq_slide_omml(prs, lbl, "Toán 9", idx, q, spec['mcq_ans'][idx - 1], sols[idx - 1], FIG9_DIR)
        sol_map = {k.split('\n')[0]: v for k, v in spec['tl_rows']}
        for tag, (_, qtxt), verb in zip(["Bài 1a", "Bài 1b", "Bài 1c"], spec['b1'],
                                        ["Giải phương trình: ", "Giải hệ phương trình: ", "Giải bất phương trình: "]):
            add_tl_slide_omml(prs, lbl, "Toán 9", tag, verb + qtxt, sol_map[tag])
        for tag, (_, qtxt) in zip(["Bài 2a", "Bài 2b", "Bài 2c"], spec['b2']):
            add_tl_slide_omml(prs, lbl, "Toán 9", tag, qtxt, sol_map[tag])
        for idx_s, (tag, (pref, subq)) in enumerate(zip(["Bài 3a", "Bài 3b"], spec['b3_subs'])):
            full_q = (spec['b3_stem'] + "\n" + pref + subq) if idx_s == 0 else (pref + subq)
            add_tl_slide_omml(prs, lbl, "Toán 9", tag, full_q, sol_map[tag])
        b4_fig = os.path.join(FIG9_DIR, spec['b4_fig'])
        for idx_s, (tag, (pref, subq)) in enumerate(zip(["Bài 4a", "Bài 4b", "Bài 4c"], spec['b4_subs'])):
            full_q = (spec['b4_stem'] + "\n" + pref + subq) if idx_s == 0 else (pref + subq)
            add_tl_slide_omml(prs, lbl, "Toán 9", tag, full_q, sol_map[tag], fig_path=b4_fig)
        b5_fig = os.path.join(FIG9_DIR, spec['b5_fig'])
        for idx_s, (tag, (pref, subq)) in enumerate(zip(["Bài 5a", "Bài 5b"], spec['b5_subs'])):
            full_q = (spec['b5_stem'] + "\n" + pref + subq) if idx_s == 0 else (pref + subq)
            add_tl_slide_omml(prs, lbl, "Toán 9", tag, full_q, sol_map[tag], fig_path=b5_fig)
    prs.save(OUT9)
    print(f"Saved OMML PPT Toán 9 ({len(prs.slides)} slides): {OUT9}")

if __name__ == '__main__':
    build_deck_6()
    build_deck_9()
