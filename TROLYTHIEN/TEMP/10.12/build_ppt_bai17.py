# -*- coding: utf-8 -*-
import os, sys, re
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from de_cuong_docx_helper import latex_to_omml

FIG_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\10.12\figs_bai17')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\1_SOAN_KHBD\Ket_qua\10.12')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PPTX = os.path.join(OUT_DIR, 'Bai_Giang_Toan9_Bai17_Vi_Tri_Tuong_Doi_Hai_Duong_Tron_Tiet21_22.pptx')

# Palette
NAVY      = RGBColor(0x1B, 0x36, 0x5D)
BLUE      = RGBColor(0x1F, 0x61, 0x8D)
SKY       = RGBColor(0x5B, 0x9B, 0xD5)
TEAL      = RGBColor(0x11, 0x7A, 0x65)
GREEN     = RGBColor(0x14, 0x5A, 0x32)
GREEN_BD  = RGBColor(0x1E, 0x84, 0x49)
GOLD      = RGBColor(0xB7, 0x6E, 0x00)
GOLD_BD   = RGBColor(0xD4, 0x88, 0x06)
RED       = RGBColor(0xB0, 0x3A, 0x2E)
DARK      = RGBColor(0x1A, 0x20, 0x2C)
MUTED     = RGBColor(0x5D, 0x6D, 0x7E)
WHITE     = RGBColor(0xFF, 0xFF, 0xFF)

BG_SLIDE  = RGBColor(0xF8, 0xFA, 0xFC)
BG_TASK   = RGBColor(0xEB, 0xF5, 0xFB)
BG_NOTE   = RGBColor(0xEA, 0xFA, 0xF1)
BG_WARN   = RGBColor(0xFE, 0xF9, 0xE7)
BG_OPT    = RGBColor(0xFF, 0xFF, 0xFF)
BG_ANS    = RGBColor(0xD4, 0xEF, 0xDF)
BORDER_LT = RGBColor(0xD6, 0xDB, 0xDF)

FONT_NAME = "Times New Roman"
A_NS   = "http://schemas.openxmlformats.org/drawingml/2006/main"
A14_NS = "http://schemas.microsoft.com/office/drawing/2010/main"
M_NS   = "http://schemas.openxmlformats.org/officeDocument/2006/math"
MC_NS  = "http://schemas.openxmlformats.org/markup-compatibility/2006"

TOTAL_SLIDES = 18

def rgb_to_hex(rgb):
    return f"{rgb[0]:02X}{rgb[1]:02X}{rgb[2]:02X}"

# ==============================================================================
# NATIVE POWERPOINT EQUATION (a14:m / m:oMath)
# ==============================================================================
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

def add_rich_text(p, text, size_pt=26, color_rgb=DARK, bold=False, italic=False):
    """Supports $...$ for native OMML equations, **...** for bold, and *...* for italic."""
    tokens = re.split(r'(\$[^$]+\$|\*\*[^*]+\*\*|\*[^*]+\*)', text)
    for tok in tokens:
        if not tok:
            continue
        if tok.startswith('$') and tok.endswith('$') and len(tok) >= 2:
            add_omml_inline(p, tok[1:-1], size_pt=size_pt, color_rgb=color_rgb, bold=bold)
        elif tok.startswith('**') and tok.endswith('**') and len(tok) >= 4:
            add_rich_text(p, tok[2:-2], size_pt=size_pt, color_rgb=color_rgb, bold=True, italic=italic)
        elif tok.startswith('*') and tok.endswith('*') and len(tok) >= 2:
            add_rich_text(p, tok[1:-1], size_pt=size_pt, color_rgb=color_rgb, bold=bold, italic=True)
        else:
            r = p.add_run(); r.text = tok
            r.font.name = FONT_NAME; r.font.size = Pt(size_pt)
            r.font.bold = bold; r.font.italic = italic; r.font.color.rgb = color_rgb

# ==============================================================================
# NATIVE ON-CLICK APPEAR ANIMATIONS (<p:timing>)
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
# LAYOUT HELPERS
# ==============================================================================
def set_slide_bg(slide, color=BG_SLIDE):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color

def set_notes(slide, text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text.strip()

def add_header(slide, title, badge_text, slide_num):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.00))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()

    acc = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(1.00), Inches(13.333), Inches(0.06))
    acc.fill.solid(); acc.fill.fore_color.rgb = SKY
    acc.line.fill.background()

    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.80), Inches(0.20), Inches(3.15), Inches(0.58))
    badge.adjustments[0] = 0.25
    badge.fill.solid(); badge.fill.fore_color.rgb = BLUE
    badge.line.color.rgb = SKY; badge.line.width = Pt(1.2)
    btf = badge.text_frame; btf.word_wrap = True; btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
    r = bp.add_run(); r.text = badge_text
    r.font.name = FONT_NAME; r.font.size = Pt(17); r.font.bold = True; r.font.color.rgb = WHITE

    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.12), Inches(9.25), Inches(0.76))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    t_sz = 30 if len(title) > 32 else 34
    add_rich_text(p, title, size_pt=t_sz, color_rgb=WHITE, bold=True)

    fline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(7.08), Inches(12.433), Inches(0.02))
    fline.fill.solid(); fline.fill.fore_color.rgb = SKY
    fline.line.fill.background()

    ftb = slide.shapes.add_textbox(Inches(0.45), Inches(7.11), Inches(9.5), Inches(0.32))
    ftf = ftb.text_frame; fp = ftf.paragraphs[0]
    fr = fp.add_run(); fr.text = "Trường THCS Trần Phú  |  Toán 9 – Hình học  |  Bài 17: Vị trí tương đối của hai đường tròn"
    fr.font.name = FONT_NAME; fr.font.size = Pt(13); fr.font.color.rgb = MUTED

    ptb = slide.shapes.add_textbox(Inches(10.5), Inches(7.11), Inches(2.38), Inches(0.32))
    ptf = ptb.text_frame; pp = ptf.paragraphs[0]; pp.alignment = PP_ALIGN.RIGHT
    pr = pp.add_run(); pr.text = f"Slide {slide_num} / {TOTAL_SLIDES}"
    pr.font.name = FONT_NAME; pr.font.size = Pt(13); pr.font.bold = True; pr.font.color.rgb = NAVY

def add_img_frame(slide, left, top, width, height):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    sh.adjustments[0] = 0.04
    sh.fill.solid(); sh.fill.fore_color.rgb = WHITE
    sh.line.color.rgb = BORDER_LT; sh.line.width = Pt(1.2)
    return sh

def add_card(slide, left, top, width, height, header_text=None, lines=None,
             bg_color=WHITE, border_color=BORDER_LT, header_color=NAVY,
             size_pt=25, header_pt=None, space_after=4, border_pt=1.5, v_anchor=MSO_ANCHOR.TOP):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    sh.adjustments[0] = 0.04
    sh.fill.solid(); sh.fill.fore_color.rgb = bg_color
    sh.line.color.rgb = border_color; sh.line.width = Pt(border_pt)
    tf = sh.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.20); tf.margin_right = Inches(0.18)
    tf.margin_top = Inches(0.08); tf.margin_bottom = Inches(0.08)
    tf.vertical_anchor = v_anchor

    first = True
    if header_text:
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(4)
        h_sz = header_pt if header_pt else min(size_pt + 1, 26)
        add_rich_text(p, header_text, size_pt=h_sz, color_rgb=header_color, bold=True)
        first = False

    if lines:
        for item in lines:
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.alignment = PP_ALIGN.LEFT
            p.space_after = Pt(space_after)
            if isinstance(item, tuple):
                txt, col, bld = item
                add_rich_text(p, txt, size_pt=size_pt, color_rgb=col, bold=bld)
            else:
                add_rich_text(p, item, size_pt=size_pt, color_rgb=DARK)
    return sh

def add_picture_fit(slide, img_name, box_left, box_top, box_w, box_h):
    path = os.path.join(FIG_DIR, img_name)
    with Image.open(path) as im:
        iw, ih = im.size
    aspect = iw / ih
    box_aspect = box_w / box_h
    if aspect > box_aspect:
        w = box_w
        h = box_w / aspect
    else:
        h = box_h
        w = box_h * aspect
    l = box_left + (box_w - w) / 2
    t = box_top + (box_h - h) / 2
    return slide.shapes.add_picture(path, Inches(l), Inches(t), Inches(w), Inches(h))

# ==============================================================================
# BUILD ALL 18 SLIDES
# ==============================================================================
def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # --------------------------------------------------------------------------
    # SLIDE 1: TRANG BÌA & MỤC TIÊU BÀI HỌC
    # --------------------------------------------------------------------------
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, NAVY)
    rp = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.6), Inches(0), Inches(4.733), Inches(7.5))
    rp.fill.solid(); rp.fill.fore_color.rgb = RGBColor(0x14, 0x2A, 0x4A)
    rp.line.fill.background()
    gl = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.7), Inches(1.38), Inches(7.3), Inches(0.08))
    gl.fill.solid(); gl.fill.fore_color.rgb = GOLD_BD
    gl.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.7), Inches(0.60), Inches(7.6), Inches(0.65))
    p = tb.text_frame.paragraphs[0]
    add_rich_text(p, "TOÁN 9 – HÌNH HỌC (KNTT)  •  CHƯƠNG V  •  TIẾT 21–22", size_pt=21, color_rgb=SKY, bold=True)

    tb2 = s1.shapes.add_textbox(Inches(0.7), Inches(1.62), Inches(7.6), Inches(2.1))
    tf2 = tb2.text_frame; tf2.word_wrap = True
    p = tf2.paragraphs[0]
    add_rich_text(p, "BÀI 17", size_pt=38, color_rgb=GOLD_BD, bold=True)
    p2 = tf2.add_paragraph(); p2.space_before = Pt(4)
    add_rich_text(p2, "VỊ TRÍ TƯƠNG ĐỐI CỦA HAI ĐƯỜNG TRÒN", size_pt=38, color_rgb=WHITE, bold=True)

    add_card(s1, 0.7, 3.95, 7.5, 2.95,
             header_text="MỤC TIÊU BÀI HỌC (SGK tr.104 – Tiết 21, 22)",
             lines=[
                 ("• Nhận biết 3 vị trí tương đối của hai đường tròn (cắt nhau, tiếp xúc nhau, không giao nhau).", WHITE, False),
                 ("• Nắm vững hệ thức liên hệ giữa $OO'$ với $R, R'$ và vận dụng giải bài tập thực tiễn.", WHITE, False),
             ],
             bg_color=RGBColor(0x21, 0x43, 0x70), border_color=SKY, header_color=GOLD_BD,
             size_pt=23, header_pt=23, space_after=8)

    pic_bg = add_img_frame(s1, 9.0, 0.95, 3.9, 3.25)
    pic_bg.line.color.rgb = SKY
    add_picture_fit(s1, 'fig02_cat_nhau.png', 9.1, 1.05, 3.7, 3.05)

    info = s1.shapes.add_textbox(Inches(8.95), Inches(4.50), Inches(4.0), Inches(2.3))
    itf = info.text_frame; itf.word_wrap = True
    for txt, sz, col, bld in [
        ("Trường THCS Trần Phú", 24, WHITE, True),
        ("Giáo viên: Hoàng Tấn Thiên", 22, SKY, False),
        ("Năm học: 2026 – 2027", 20, RGBColor(0xD6, 0xDB, 0xDF), False),
        ("Thời lượng: 2 tiết (90 phút)", 20, GOLD_BD, True),
    ]:
        ip = itf.paragraphs[0] if not itf.paragraphs[0].text else itf.add_paragraph()
        ip.space_after = Pt(8)
        add_rich_text(ip, txt, size_pt=sz, color_rgb=col, bold=bld)

    set_notes(s1, """[TIẾT 1 - 1 phút] Giới thiệu Bài 17: Vị trí tương đối của hai đường tròn (PPCT Tiết 21-22, Tuần 14).
Nguồn: SGK Toán 9 KNTT Tập 1, trang 104-107 & Phụ lục 3 Toán 9.
GV nêu ngắn gọn mục tiêu bài học để HS nắm định hướng 2 tiết học.""")

    # --------------------------------------------------------------------------
    # SLIDE 2: KHỞI ĐỘNG – HIỆN TƯỢNG NGUYỆT THỰC (5 phút)
    # --------------------------------------------------------------------------
    s2 = prs.slides.add_slide(blank); set_slide_bg(s2)
    add_header(s2, "KHỞI ĐỘNG: HIỆN TƯỢNG NGUYỆT THỰC", "TIẾT 1 • 5 PHÚT", 2)

    add_card(s2, 0.45, 1.25, 7.6, 3.60,
             header_text="Quan sát hình ảnh (SGK tr.104 – Hình 5.30)",
             lines=[
                 "• Nguyệt thực xảy ra khi Mặt Trăng đi vào vùng bóng của Trái Đất (che khuất một phần hoặc toàn bộ).",
                 "• Xem Mặt Trăng và bóng Trái Đất là hai hình tròn: theo em, hai đường tròn có thể có những vị trí nào với nhau?",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=26, space_after=10)

    w2 = add_card(s2, 0.45, 5.05, 7.6, 1.85,
             header_text="⚠ QUY ƯỚC (SGK tr.104)",
             lines=[
                 "Khi nói **hai đường tròn** mà không giải thích gì thêm, ta hiểu đó là **hai đường tròn phân biệt**.",
             ],
             bg_color=BG_WARN, border_color=GOLD_BD, header_color=GOLD, size_pt=25)

    add_img_frame(s2, 8.35, 1.25, 4.53, 5.65)
    add_picture_fit(s2, 'fig01_nguyet_thuc.png', 8.55, 1.45, 4.13, 4.55)
    cap = s2.shapes.add_textbox(Inches(8.55), Inches(6.18), Inches(4.13), Inches(0.55))
    cp = cap.text_frame.paragraphs[0]; cp.alignment = PP_ALIGN.CENTER
    add_rich_text(cp, "Hình 5.30 – Nguyệt thực (SGK tr.104)", size_pt=20, color_rgb=MUTED, italic=True)

    add_click_appear_animations(s2, [w2])
    set_notes(s2, """[TIẾT 1 - HĐ Khởi động: 5 phút] Nguồn: SGK Toán 9 KNTT tr.104, Hình 5.30.
- GV chiếu Hình 5.30, đặt câu hỏi mở: hai đường tròn có thể có bao nhiêu điểm chung?
- Tiêu chí chấp nhận: HS dự đoán được các tình huống (cắt nhau/che 1 phần, chạm nhau, nằm hẳn bên trong/bên ngoài).
- Click để hiện Quy ước hai đường tròn phân biệt. Dẫn dắt vào Mục 1.""")

    # --------------------------------------------------------------------------
    # SLIDE 3: MỤC 1 – HAI ĐƯỜNG TRÒN CẮT NHAU (HĐ1 & GHI BÀI)
    # --------------------------------------------------------------------------
    s3 = prs.slides.add_slide(blank); set_slide_bg(s3)
    add_header(s3, "1. HAI ĐƯỜNG TRÒN CẮT NHAU", "TIẾT 1 • KHÁM PHÁ", 3)

    add_card(s3, 0.45, 1.22, 7.15, 2.50,
             header_text="HĐ1 (SGK tr.104 – H.5.31, H.5.32)",
             lines=[
                 "Cho $\\Delta OAO'$ ($O'A < OA$), có $OA - O'A < OO' < OA + O'A$.",
                 "Vẽ $(O; OA)$ và $(O'; O'A)$. Hai đường tròn có mấy điểm chung?",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=24, header_pt=24, space_after=6)

    gb3 = add_card(s3, 0.45, 3.88, 7.15, 3.05,
             header_text="✎ GHI BÀI",
             lines=[
                 "• Hai đường tròn có đúng **2 điểm chung** gọi là **hai đường tròn cắt nhau** (2 điểm chung là 2 **giao điểm**).",
                 ("• Hệ thức cắt nhau (với $R > R'$):", GREEN, True),
                 ("      $R - R' < OO' < R + R'$", RED, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=23, header_pt=24, space_after=4)

    add_img_frame(s3, 7.85, 1.22, 5.03, 5.71)
    add_picture_fit(s3, 'fig02_cat_nhau.png', 7.98, 1.40, 4.78, 4.80)
    cap3 = s3.shapes.add_textbox(Inches(7.98), Inches(6.30), Inches(4.78), Inches(0.45))
    cp3 = cap3.text_frame.paragraphs[0]; cp3.alignment = PP_ALIGN.CENTER
    add_rich_text(cp3, "Hai đường tròn cắt nhau tại A và B", size_pt=20, color_rgb=MUTED, italic=True)

    add_click_appear_animations(s3, [gb3])
    set_notes(s3, """[TIẾT 1 - HĐ 2.1: 7 phút] Nguồn: SGK tr.104 (HĐ1, Khung kiến thức, Nhận xét).
- Bước 1: HS dùng compa vẽ vào vở theo HĐ1 (3 phút), đếm được 2 điểm chung A, B.
- Bước 2: GV hỏi vì sao có bất đẳng thức OA - O'A < OO' < OA + O'A? (Bất đẳng thức tam giác).
- Bước 3: Click hiện khung ✎ GHI BÀI cho HS ghi vở (3 phút).""")

    # --------------------------------------------------------------------------
    # SLIDE 4: VÍ DỤ 1 & LUYỆN TẬP 1
    # --------------------------------------------------------------------------
    s4 = prs.slides.add_slide(blank); set_slide_bg(s4)
    add_header(s4, "VÍ DỤ 1 & LUYỆN TẬP 1", "TIẾT 1 • THỰC HÀNH", 4)

    add_card(s4, 0.45, 1.22, 5.95, 2.25,
             header_text="Ví dụ 1 (SGK tr.104)",
             lines=[
                 "Cho $OO' = 5\\text{ cm}$. Giải thích tại sao $(O; 4\\text{ cm})$ và $(O'; 3\\text{ cm})$ cắt nhau.",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=24, header_pt=25)

    sol4a = add_card(s4, 0.45, 3.62, 5.95, 3.30,
             header_text="Lời giải Ví dụ 1",
             lines=[
                 "Đặt $R = 4\\text{ cm},\\; R' = 3\\text{ cm}$.",
                 "Ta có $R - R' = 1\\text{ cm},\\; R + R' = 7\\text{ cm}$.",
                 "Vì $1 < 5 < 7$ nên $R - R' < OO' < R + R'$.",
                 ("Vậy hai đường tròn cắt nhau.", GREEN, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=23, header_pt=24, space_after=5)

    add_card(s4, 6.70, 1.22, 6.18, 2.25,
             header_text="Luyện tập 1 (SGK tr.105)",
             lines=[
                 "Cho $(O; 5\\text{ cm})$ và $OI = 2\\text{ cm}$. Xét vị trí tương đối với $(I; r)$ khi:  a) $r = 4\\text{ cm}$;   b) $r = 6\\text{ cm}$.",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=24, header_pt=25)

    sol4b = add_card(s4, 6.70, 3.62, 6.18, 3.30,
             header_text="Lời giải Luyện tập 1",
             lines=[
                 "a) $R = 5,\\; r = 4$: có $5 - 4 = 1 < 2 < 9 = 5 + 4$",
                 ("    → Hai đường tròn cắt nhau.", GREEN, True),
                 "b) $r = 6 > R = 5$: có $6 - 5 = 1 < 2 < 11 = 6 + 5$",
                 ("    → Hai đường tròn cắt nhau.", GREEN, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=23, header_pt=24, space_after=4)

    add_click_appear_animations(s4, [sol4a, sol4b])
    set_notes(s4, """[TIẾT 1 - HĐ 2.1 tiếp: 5 phút] Nguồn: SGK tr.104 (Ví dụ 1) & tr.105 (Luyện tập 1).
- GV hướng dẫn nhanh Ví dụ 1 (Click 1 hiện lời giải).
- HS tự làm Luyện tập 1 vào vở trong 3 phút; chú ý câu b) r = 6 > R = 5 nên lấy hiệu r - R!
- Click 2 hiện lời giải Luyện tập 1 để HS đối chiếu.""")

    # --------------------------------------------------------------------------
    # SLIDE 5: CỦNG CỐ NHANH MỤC 1 (TRẮC NGHIỆM)
    # --------------------------------------------------------------------------
    s5 = prs.slides.add_slide(blank); set_slide_bg(s5)
    add_header(s5, "CỦNG CỐ NHANH MỤC 1 (TRẮC NGHIỆM)", "TIẾT 1 • 3 PHÚT", 5)

    add_card(s5, 0.45, 1.25, 12.43, 1.55,
             header_text="Câu hỏi (Ví dụ bổ sung)",
             lines=[
                 "Cho hai đường tròn $(O; 7\\text{ cm})$ và $(O'; 3\\text{ cm})$. Giá trị nào của $OO'$ để hai đường tròn cắt nhau?",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=26, header_pt=25)

    opts5 = [
        ("A. $OO' = 4\\text{ cm}$", 0.45, 3.05),
        ("B. $OO' = 6\\text{ cm}$", 6.80, 3.05),
        ("C. $OO' = 10\\text{ cm}$", 0.45, 4.20),
        ("D. $OO' = 12\\text{ cm}$", 6.80, 4.20),
    ]
    for txt, l, t in opts5:
        add_card(s5, l, t, 6.08, 0.92, lines=[(txt, NAVY, True)], bg_color=BG_OPT, border_color=SKY, size_pt=28, v_anchor=MSO_ANCHOR.MIDDLE)

    ans5 = add_card(s5, 0.45, 5.40, 12.43, 1.50,
             header_text="✓ Đáp án đúng: B ($OO' = 6\\text{ cm}$)",
             lines=[
                 "Giải thích: Hai đường tròn cắt nhau khi $7 - 3 < OO' < 7 + 3$, tức là $4 < OO' < 10$. Chỉ có $6\\text{ cm}$ thỏa mãn.",
             ],
             bg_color=BG_ANS, border_color=GREEN_BD, header_color=GREEN, size_pt=24, header_pt=25)

    add_click_appear_animations(s5, [ans5])
    set_notes(s5, """[TIẾT 1 - Củng cố Mục 1: 3 phút] Nguồn: Ví dụ bổ sung kiểm tra hệ thức cắt nhau.
- HS giơ thẻ A/B/C/D trong 30 giây.
- GV mời 1 HS giải thích tại sao A (OO'=4) và C (OO'=10) không chọn (vì dấu < nghiêm ngặt) -> dẫn sang Mục 2: Tiếp xúc nhau!
- Click hiện đáp án B.""")

    # --------------------------------------------------------------------------
    # SLIDE 6: MỤC 2 – HAI ĐƯỜNG TRÒN TIẾP XÚC NHAU (HĐ2 & GHI BÀI)
    # --------------------------------------------------------------------------
    s6 = prs.slides.add_slide(blank); set_slide_bg(s6)
    add_header(s6, "2. HAI ĐƯỜNG TRÒN TIẾP XÚC NHAU", "TIẾT 1 • KHÁM PHÁ", 6)

    add_card(s6, 0.45, 1.20, 12.43, 1.50,
             header_text="HĐ2 (SGK tr.105 – H.5.33, H.5.34)",
             lines=[
                 "Xét a) $OO' = OA + O'A$;  b) $OO' = OA - O'A$. Vẽ $(O; OA)$ và $(O'; O'A)$ — có mấy điểm chung?",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=24, header_pt=24)

    add_img_frame(s6, 0.45, 2.85, 6.25, 4.08)
    add_picture_fit(s6, 'fig03_tiep_xuc.png', 0.55, 2.95, 6.05, 3.88)

    gb6 = add_card(s6, 6.95, 2.85, 5.93, 4.08,
             header_text="✎ GHI BÀI",
             lines=[
                 "• Có **duy nhất 1 điểm chung** gọi là **hai đường tròn tiếp xúc nhau** (điểm chung là **tiếp điểm**).",
                 ("• Tiếp xúc ngoài: $OO' = R + R'$", BLUE, True),
                 ("• Tiếp xúc trong: $OO' = R - R'$ ($R > R'$)", RED, True),
                 ("• Tính chất: Tiếp điểm **thẳng hàng** với hai tâm.", GREEN, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=23, header_pt=25, space_after=6)

    add_click_appear_animations(s6, [gb6])
    set_notes(s6, """[TIẾT 1 - HĐ 2.2: 8 phút] Nguồn: SGK tr.105 (HĐ2, Khung kiến thức, Chú ý, Nhận xét 1 & 2).
- HS quan sát 2 vị trí của A trên đường thẳng OO' và nhận xét chỉ có 1 điểm chung A.
- Nhấn mạnh tính chất quan trọng: Tiếp điểm A luôn thẳng hàng với hai tâm O, O' (dùng cho Bài 5.27).
- Click hiện khung ✎ GHI BÀI.""")

    # --------------------------------------------------------------------------
    # SLIDE 7: VÍ DỤ 2 & LUYỆN TẬP 2
    # --------------------------------------------------------------------------
    s7 = prs.slides.add_slide(blank); set_slide_bg(s7)
    add_header(s7, "VÍ DỤ 2 & LUYỆN TẬP 2", "TIẾT 1 • THỰC HÀNH", 7)

    add_card(s7, 0.45, 1.22, 5.95, 2.30,
             header_text="Ví dụ 2 (SGK tr.105)",
             lines=[
                 "Cho $OO' = 5\\text{ cm}$. Giải thích tại sao $(O; 3\\text{ cm})$ và $(O'; 2\\text{ cm})$ tiếp xúc nhau. Tiếp xúc trong hay ngoài?",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=23, header_pt=24)

    sol7a = add_card(s7, 0.45, 3.68, 5.95, 3.25,
             header_text="Lời giải Ví dụ 2",
             lines=[
                 "Đặt $R = 3\\text{ cm}$ và $R' = 2\\text{ cm}$.",
                 "Ta thấy $5\\text{ cm} = 3\\text{ cm} + 2\\text{ cm}$, tức là:",
                 ("   $OO' = R + R'$", BLUE, True),
                 ("Vậy hai đường tròn tiếp xúc ngoài.", GREEN, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=24, header_pt=24, space_after=6)

    add_card(s7, 6.70, 1.22, 6.18, 2.30,
             header_text="Luyện tập 2 (SGK tr.105)",
             lines=[
                 "Cho $OO' = 3\\text{ cm}$. Giải thích tại sao $(O; 8\\text{ cm})$ và $(O'; 5\\text{ cm})$ tiếp xúc nhau. Tiếp xúc trong hay ngoài?",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=23, header_pt=24)

    sol7b = add_card(s7, 6.70, 3.68, 6.18, 3.25,
             header_text="Lời giải Luyện tập 2",
             lines=[
                 "Đặt $R = 8\\text{ cm}$ và $R' = 5\\text{ cm}$ ($R > R'$).",
                 "Ta thấy $3\\text{ cm} = 8\\text{ cm} - 5\\text{ cm}$, tức là:",
                 ("   $OO' = R - R'$", RED, True),
                 ("Vậy hai đường tròn tiếp xúc trong.", GREEN, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=24, header_pt=24, space_after=6)

    add_click_appear_animations(s7, [sol7a, sol7b])
    set_notes(s7, """[TIẾT 1 - HĐ 2.2 tiếp: 6 phút] Nguồn: SGK tr.105 (Ví dụ 2 & Luyện tập 2).
- Click 1 hiện lời giải Ví dụ 2.
- HS tự làm Luyện tập 2 trong 3 phút, 1 HS lên bảng trình bày.
- Click 2 hiện lời giải Luyện tập 2.""")

    # --------------------------------------------------------------------------
    # SLIDE 8: CỦNG CỐ NHANH MỤC 2 (TRẮC NGHIỆM)
    # --------------------------------------------------------------------------
    s8 = prs.slides.add_slide(blank); set_slide_bg(s8)
    add_header(s8, "CỦNG CỐ NHANH MỤC 2 (TRẮC NGHIỆM)", "TIẾT 1 • 3 PHÚT", 8)

    add_card(s8, 0.45, 1.25, 12.43, 1.55,
             header_text="Câu hỏi (Ví dụ bổ sung)",
             lines=[
                 "Hai đường tròn $(O; 9\\text{ cm})$ và $(O'; 4\\text{ cm})$ tiếp xúc nhau. Khoảng cách $OO'$ có thể nhận giá trị nào?",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=26, header_pt=25)

    opts8 = [
        ("A. Chỉ $OO' = 13\\text{ cm}$", 0.45, 3.05),
        ("B. Chỉ $OO' = 5\\text{ cm}$", 6.80, 3.05),
        ("C. $OO' = 13\\text{ cm}$ hoặc $OO' = 5\\text{ cm}$", 0.45, 4.20),
        ("D. $5\\text{ cm} < OO' < 13\\text{ cm}$", 6.80, 4.20),
    ]
    for txt, l, t in opts8:
        add_card(s8, l, t, 6.08, 0.92, lines=[(txt, NAVY, True)], bg_color=BG_OPT, border_color=SKY, size_pt=25, v_anchor=MSO_ANCHOR.MIDDLE)

    ans8 = add_card(s8, 0.45, 5.40, 12.43, 1.50,
             header_text="✓ Đáp án đúng: C ($13\\text{ cm}$ hoặc $5\\text{ cm}$)",
             lines=[
                 "Giải thích: Tiếp xúc ngoài khi $OO' = 9 + 4 = 13\\text{ cm}$; tiếp xúc trong khi $OO' = 9 - 4 = 5\\text{ cm}$.",
             ],
             bg_color=BG_ANS, border_color=GREEN_BD, header_color=GREEN, size_pt=24, header_pt=25)

    add_click_appear_animations(s8, [ans8])
    set_notes(s8, """[TIẾT 1 - Củng cố Mục 2: 3 phút] Nguồn: Ví dụ bổ sung.
- Bẫy thường gặp: HS chỉ nhớ tiếp xúc ngoài (A) mà quên tiếp xúc trong (B).
- Click hiện đáp án C, khắc sâu 2 trường hợp tiếp xúc.""")

    # --------------------------------------------------------------------------
    # SLIDE 9: CHỐT TIẾT 1 & DẶN DÒ CHUẨN BỊ TIẾT 2
    # --------------------------------------------------------------------------
    s9 = prs.slides.add_slide(blank); set_slide_bg(s9)
    add_header(s9, "TỔNG KẾT TIẾT 1 & CHUẨN BỊ TIẾT 2", "TIẾT 1 • 5 PHÚT", 9)

    add_card(s9, 0.45, 1.28, 12.43, 2.75,
             header_text="Đã hoàn thành trong Tiết 1 (với $R > R'$)",
             lines=[
                 "1. **Hai đường tròn cắt nhau** (2 điểm chung):  $R - R' < OO' < R + R'$",
                 "2. **Hai đường tròn tiếp xúc nhau** (1 điểm chung — tiếp điểm thẳng hàng 2 tâm):",
                 "     • Tiếp xúc ngoài: $OO' = R + R'$         • Tiếp xúc trong: $OO' = R - R'$",
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=25, header_pt=25, space_after=8)

    add_card(s9, 0.45, 4.25, 12.43, 2.65,
             header_text="⚠ NHIỆM VỤ CHUẨN BỊ CHO TIẾT 2",
             lines=[
                 "• Học thuộc 2 hệ thức vừa học, xem trước Mục 3: *Hai đường tròn không giao nhau* (SGK tr.106).",
                 "• **Thực hành nhóm (SGK tr.106):** Mỗi bàn cắt sẵn 2 hình tròn giấy (1 hình sáng nhỏ tượng trưng Mặt Trăng, 1 hình tối to hơn tượng trưng bóng Trái Đất) để mô phỏng Nguyệt thực.",
             ],
             bg_color=BG_WARN, border_color=GOLD_BD, header_color=GOLD, size_pt=24, header_pt=25, space_after=8)

    set_notes(s9, """[TIẾT 1 - Chốt tiết: 5 phút] Tổng cộng Tiết 1 = 42 phút giảng dạy + 3 phút dự phòng = 45 phút.
- GV nhắc HS chuẩn bị 2 hình tròn giấy cho phần Thực hành ở Tiết 2 (SGK tr.106).""")

    # --------------------------------------------------------------------------
    # SLIDE 10: CHUYỂN TIẾP TIẾT 2
    # --------------------------------------------------------------------------
    s10 = prs.slides.add_slide(blank); set_slide_bg(s10)
    add_header(s10, "TIẾT 2: KHỞI ĐỘNG NHANH – ÔN BÀI CŨ", "TIẾT 2 • 2 PHÚT", 10)

    add_card(s10, 0.45, 1.32, 12.43, 2.30,
             header_text="Câu hỏi kiểm tra nhanh đầu giờ",
             lines=[
                 "Cho hai đường tròn $(O; 6\\text{ cm})$ và $(O'; 2\\text{ cm})$. Nêu nhanh vị trí tương đối khi:",
                 "   a) $OO' = 8\\text{ cm}$;          b) $OO' = 5\\text{ cm}$;          c) $OO' = 10\\text{ cm}$ ?",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=26, header_pt=26, space_after=8)

    ans10 = add_card(s10, 0.45, 3.88, 12.43, 2.95,
             header_text="Đáp án & Dẫn vào Mục 3",
             lines=[
                 "• a) $OO' = 8 = 6 + 2$  →  **Tiếp xúc ngoài**.",
                 "• b) $6 - 2 = 4 < 5 < 8 = 6 + 2$  →  **Cắt nhau**.",
                 ("• c) $OO' = 10 > 6 + 2$  →  Hai đường tròn có điểm chung nào không?  →  **Học Mục 3!**", RED, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=25, header_pt=25, space_after=8)

    add_click_appear_animations(s10, [ans10])
    set_notes(s10, """[TIẾT 2 - Khởi động nhanh: 2 phút] Nguồn: Ví dụ bổ sung kết nối Tiết 1 sang Tiết 2.
- Gọi nhanh 1 HS trả lời a), b), rồi dùng câu c) dẫn tự nhiên sang Mục 3: Hai đường tròn không giao nhau.""")

    # --------------------------------------------------------------------------
    # SLIDE 11: MỤC 3 – HAI ĐƯỜNG TRÒN KHÔNG GIAO NHAU (HĐ3 & GHI BÀI)
    # --------------------------------------------------------------------------
    s11 = prs.slides.add_slide(blank); set_slide_bg(s11)
    add_header(s11, "3. HAI ĐƯỜNG TRÒN KHÔNG GIAO NHAU", "TIẾT 2 • KHÁM PHÁ", 11)

    add_card(s11, 0.45, 1.20, 12.43, 1.48,
             header_text="HĐ3 (SGK tr.106 – H.5.35, H.5.36)",
             lines=[
                 "Xét a) $OO' > OA + O'B$ và b) $OO' < OA - O'B$. Vẽ $(O; OA)$ và $(O'; O'B)$ — có điểm chung nào không?",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=24, header_pt=24)

    add_img_frame(s11, 0.45, 2.80, 12.43, 2.15)
    add_picture_fit(s11, 'fig04_khong_giao_nhau.png', 0.65, 2.85, 12.03, 2.05)

    gb11 = add_card(s11, 0.45, 5.08, 12.43, 1.88,
             header_text="✎ GHI BÀI (0 điểm chung – với $R > R'$)",
             lines=[
                 "• **Ngoài nhau:** $OO' > R + R'$.          • **$(O; R)$ đựng $(O'; R')$:** $OO' < R - R'$.",
                 ("• Đặc biệt: Khi $O \\equiv O'$ và $R \\neq R'$ ($OO' = 0$) ta có **hai đường tròn đồng tâm**.", TEAL, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=24, header_pt=24, space_after=5)

    add_click_appear_animations(s11, [gb11])
    set_notes(s11, """[TIẾT 2 - HĐ 2.3: 6 phút] Nguồn: SGK tr.106 (HĐ3, Khung kiến thức, Chú ý, Nhận xét).
- HS quan sát 3 hình: ngoài nhau, đựng nhau và trường hợp đặc biệt đồng tâm (bia bắn cung, mặt đĩa CD).
- Click hiện ✎ GHI BÀI.""")

    # --------------------------------------------------------------------------
    # SLIDE 12: VÍ DỤ 3 & LUYỆN TẬP 3
    # --------------------------------------------------------------------------
    s12 = prs.slides.add_slide(blank); set_slide_bg(s12)
    add_header(s12, "VÍ DỤ 3 & LUYỆN TẬP 3", "TIẾT 2 • THỰC HÀNH", 12)

    add_card(s12, 0.45, 1.22, 5.95, 2.25,
             header_text="Ví dụ 3 (SGK tr.106)",
             lines=[
                 "Xác định vị trí tương đối của $(O; 3\\text{ cm})$ và $(O'; 5\\text{ cm})$, biết rằng $OO' > 8\\text{ cm}$.",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=24, header_pt=24)

    sol12a = add_card(s12, 0.45, 3.65, 5.95, 3.25,
             header_text="Lời giải Ví dụ 3",
             lines=[
                 "Đặt $R = 3\\text{ cm}$ và $R' = 5\\text{ cm}$.",
                 "Ta có $R + R' = 3 + 5 = 8\\text{ cm}$.",
                 "Vì $OO' > 8\\text{ cm}$ nên $OO' > R + R'$.",
                 ("Vậy $(O; 3\\text{ cm})$ và $(O'; 5\\text{ cm})$ ngoài nhau.", GREEN, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=23, header_pt=24, space_after=5)

    add_card(s12, 6.70, 1.22, 6.18, 2.25,
             header_text="Luyện tập 3 (SGK tr.106)",
             lines=[
                 "Cho $OO' = 2\\text{ cm}$. Xác định vị trí tương đối của $(O; 5\\text{ cm})$ và $(O'; r)$, biết rằng $r < 3\\text{ cm}$.",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=24, header_pt=24)

    sol12b = add_card(s12, 6.70, 3.65, 6.18, 3.25,
             header_text="Lời giải Luyện tập 3",
             lines=[
                 "Vì $r < 3$ nên $5 > r$ và $5 - r > 5 - 3 = 2$.",
                 "Suy ra $OO' = 2 < 5 - r = R - r$.",
                 ("Vậy đường tròn $(O; 5\\text{ cm})$ đựng đường tròn $(O'; r)$.", GREEN, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=24, header_pt=24, space_after=6)

    add_click_appear_animations(s12, [sol12a, sol12b])
    set_notes(s12, """[TIẾT 2 - HĐ 2.3 tiếp: 5 phút] Nguồn: SGK tr.106 (Ví dụ 3 & Luyện tập 3).
- Click 1 hiện lời giải Ví dụ 3.
- HS suy nghĩ Luyện tập 3 (2 phút): biến đổi từ r < 3 sang 5 - r > 2.
- Click 2 hiện lời giải Luyện tập 3.""")

    # --------------------------------------------------------------------------
    # SLIDE 13: TRANH LUẬN & CỦNG CỐ MỤC 3
    # --------------------------------------------------------------------------
    s13 = prs.slides.add_slide(blank); set_slide_bg(s13)
    add_header(s13, "TRANH LUẬN & CỦNG CỐ MỤC 3", "TIẾT 2 • 3 PHÚT", 13)

    add_card(s13, 0.45, 1.22, 12.43, 2.15,
             header_text="Tranh luận (SGK tr.107)",
             lines=[
                 "Tròn cho rằng: Nói *“hai đường tròn không cắt nhau”* cũng có nghĩa là *“hai đường tròn không giao nhau”*.",
                 "**Theo em, Tròn nói đúng hay sai? Giải thích.**",
             ],
             bg_color=BG_WARN, border_color=GOLD_BD, header_color=GOLD, size_pt=25, header_pt=25, space_after=6)

    ans13a = add_card(s13, 0.45, 3.55, 12.43, 1.60,
             header_text="✓ Kết luận: Tròn nói SAI!",
             lines=[
                 "Vì ngoài trường hợp **không giao nhau** (0 điểm chung), hai đường tròn không cắt nhau còn có thể **tiếp xúc nhau** (có 1 điểm chung).",
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=24, header_pt=24)

    ans13b = add_card(s13, 0.45, 5.30, 12.43, 1.65,
             header_text="Hỏi nhanh (Ví dụ bổ sung): Hai đường tròn đồng tâm $(O; 5\\text{ cm})$ và $(O; 2\\text{ cm})$ có $OO'$ bằng bao nhiêu?",
             lines=[
                 ("→ $OO' = 0\\text{ cm}$ (vì $O \\equiv O'$, thỏa mãn $0 < 5 - 2 = 3$, đường tròn lớn đựng đường tròn nhỏ).", BLUE, True),
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=NAVY, size_pt=22, header_pt=22)

    add_click_appear_animations(s13, [ans13a, ans13b])
    set_notes(s13, """[TIẾT 2 - Tranh luận: 3 phút] Nguồn: SGK tr.107 (Tranh luận) + câu hỏi phụ về đồng tâm.
- Cho HS thảo luận cặp đôi 1 phút để phản biện bạn Tròn.
- Click 1 hiện giải thích chuẩn. Click 2 hỏi nhanh về đường tròn đồng tâm.""")

    # --------------------------------------------------------------------------
    # SLIDE 14: BẢNG TỔNG KẾT 3 VỊ TRÍ TƯƠNG ĐỐI (SGK tr.107)
    # --------------------------------------------------------------------------
    s14 = prs.slides.add_slide(blank); set_slide_bg(s14)
    add_header(s14, "✎ GHI BÀI: BẢNG TỔNG KẾT (SGK tr.107)", "TIẾT 2 • HỆ THỐNG HÓA", 14)

    add_img_frame(s14, 0.45, 1.18, 12.43, 1.82)
    add_picture_fit(s14, 'fig05_tong_ket_5th.png', 0.55, 1.22, 12.23, 1.74)

    rows, cols = 6, 3
    tbl_shape = s14.shapes.add_table(rows, cols, Inches(0.45), Inches(3.12), Inches(12.43), Inches(3.75))
    tbl = tbl_shape.table
    tbl.columns[0].width = Inches(5.63)
    tbl.columns[1].width = Inches(2.20)
    tbl.columns[2].width = Inches(4.60)

    table_data = [
        ["Vị trí tương đối của $(O; R)$ và $(O'; R')$ ($R \\ge R'$)", "Số điểm chung", "Hệ thức giữa $OO'$ với $R, R'$"],
        ["Hai đường tròn cắt nhau", "2", "$R - R' < OO' < R + R'$"],
        ["Hai đường tròn tiếp xúc ngoài", "1", "$OO' = R + R'$"],
        ["Hai đường tròn tiếp xúc trong", "1", "$OO' = R - R' > 0$"],
        ["Hai đường tròn ngoài nhau (không giao nhau)", "0", "$OO' > R + R'$"],
        ["Đường tròn $(O)$ đựng $(O')$ (không giao nhau)", "0", "$OO' < R - R'$"],
    ]

    for r_idx, row_vals in enumerate(table_data):
        tbl.rows[r_idx].height = Inches(0.62 if r_idx == 0 else 0.60)
        for c_idx, val in enumerate(row_vals):
            cell = tbl.cell(r_idx, c_idx)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            cell.margin_top = Inches(0.03); cell.margin_bottom = Inches(0.03)
            cell.fill.solid()
            if r_idx == 0:
                cell.fill.fore_color.rgb = NAVY
            else:
                cell.fill.fore_color.rgb = BG_TASK if r_idx % 2 == 1 else WHITE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if (r_idx == 0 or c_idx >= 1) else PP_ALIGN.LEFT
            col_rgb = WHITE if r_idx == 0 else (RED if c_idx == 2 else DARK)
            add_rich_text(p, val, size_pt=19 if r_idx == 0 else 20, color_rgb=col_rgb, bold=(r_idx == 0 or c_idx == 2))

    set_notes(s14, """[TIẾT 2 - Hệ thống hóa: 4 phút] Nguồn: Bảng tổng kết SGK tr.107.
- GV cho HS đối chiếu hình ảnh trực quan (trên) với bảng hệ thức (dưới) và kẻ bảng tóm tắt vào vở.""")

    # --------------------------------------------------------------------------
    # SLIDE 15: LUYỆN TẬP CUỐI BÀI – BÀI 5.25 (SGK tr.107)
    # --------------------------------------------------------------------------
    s15 = prs.slides.add_slide(blank); set_slide_bg(s15)
    add_header(s15, "LUYỆN TẬP: BÀI 5.25 (SGK tr.107)", "TIẾT 2 • 4 PHÚT", 15)

    add_card(s15, 0.45, 1.25, 12.43, 1.80,
             header_text="Đề bài 5.25",
             lines=[
                 "Cho $OO' = 5\\text{ cm}$. Mỗi đường tròn sau có vị trí tương đối như thế nào với $(O; 3\\text{ cm})$?",
                 "   a) $(O'; 3\\text{ cm})$;            b) $(O'; 1\\text{ cm})$;            c) $(O'; 8\\text{ cm})$.",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=25, header_pt=25, space_after=6)

    sol15 = add_card(s15, 0.45, 3.25, 12.43, 3.65,
             header_text="Lời giải chi tiết",
             lines=[
                 "a) $(O; 3\\text{ cm})$ và $(O'; 3\\text{ cm})$: có $3 - 3 = 0 < 5 < 6 = 3 + 3$  →  **Hai đường tròn cắt nhau**.",
                 "b) $(O; 3\\text{ cm})$ và $(O'; 1\\text{ cm})$: có $OO' = 5 > 3 + 1 = 4$  →  **Hai đường tròn ngoài nhau**.",
                 "c) $(O; 3\\text{ cm})$ và $(O'; 8\\text{ cm})$: có $OO' = 5 = 8 - 3$  →  **Hai đường tròn tiếp xúc trong**.",
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=24, header_pt=25, space_after=10)

    add_click_appear_animations(s15, [sol15])
    set_notes(s15, """[TIẾT 2 - Luyện tập Bài 5.25: 4 phút] Nguồn: SGK tr.107, Bài 5.25.
- Gọi 3 HS làm nhanh trên bảng (mỗi em 1 ý).
- Click hiện lời giải chuẩn để cả lớp chấm chéo.""")

    # --------------------------------------------------------------------------
    # SLIDE 16: LUYỆN TẬP CUỐI BÀI – BÀI 5.26 (SGK tr.107)
    # --------------------------------------------------------------------------
    s16 = prs.slides.add_slide(blank); set_slide_bg(s16)
    add_header(s16, "LUYỆN TẬP: BÀI 5.26 (SGK tr.107)", "TIẾT 2 • 4 PHÚT", 16)

    add_card(s16, 0.45, 1.20, 12.43, 1.50,
             header_text="Đề bài 5.26",
             lines=[
                 "Cho ba điểm thẳng hàng $O, A, O'$. Viết hệ thức giữa $OO', OA, O'A$ và xét vị trí tương đối của $(O; OA)$ và $(O'; O'A)$ khi:  a) $A$ giữa $O, O'$;   b) $O$ giữa $A, O'$;   c) $O'$ giữa $A, O$.",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=23, header_pt=24)

    add_img_frame(s16, 0.45, 2.82, 12.43, 2.08)
    add_picture_fit(s16, 'fig06_bai526.png', 0.65, 2.86, 12.03, 2.00)

    sol16 = add_card(s16, 0.45, 5.02, 12.43, 1.92,
             header_text="Lời giải nhanh",
             lines=[
                 "a) $OO' = OA + O'A$ → **Tiếp xúc ngoài**.       b) $OO' = O'A - OA$ → **Tiếp xúc trong** ($(O')$ đựng $(O)$).",
                 "c) $OO' = OA - O'A$ → **Tiếp xúc trong** ($(O)$ đựng $(O')$).",
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=22, header_pt=23, space_after=5)

    add_click_appear_animations(s16, [sol16])
    set_notes(s16, """[TIẾT 2 - Luyện tập Bài 5.26: 4 phút] Nguồn: SGK tr.107, Bài 5.26.
- HS vẽ 3 hình vào nháp, viết hệ thức cộng đoạn thẳng.
- Click hiện lời giải đối chiếu.""")

    # --------------------------------------------------------------------------
    # SLIDE 17: TỰ LUẬN CHỨNG MINH – BÀI 5.27 (SGK tr.107)
    # --------------------------------------------------------------------------
    s17 = prs.slides.add_slide(blank); set_slide_bg(s17)
    add_header(s17, "TỰ LUẬN: BÀI 5.27 (SGK tr.107)", "TIẾT 2 • 6 PHÚT", 17)

    add_card(s17, 0.45, 1.20, 12.43, 1.48,
             header_text="Đề bài 5.27",
             lines=[
                 "Cho $(O)$ và $(O')$ tiếp xúc ngoài tại $A$. Một đường thẳng qua $A$ cắt $(O)$ tại $B$ và cắt $(O')$ tại $C$. **Chứng minh $OB \\parallel O'C$.**",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=23, header_pt=24)

    add_img_frame(s17, 0.45, 2.80, 5.25, 4.12)
    add_picture_fit(s17, 'fig07_bai527.png', 0.55, 2.90, 5.05, 3.92)

    sol17 = add_card(s17, 5.90, 2.80, 6.98, 4.12,
             header_text="Chứng minh từng bước",
             lines=[
                 "• Vì $(O)$ và $(O')$ tiếp xúc ngoài tại $A$ nên $O, A, O'$ thẳng hàng.",
                 "• $\\Delta OAB$ cân tại $O$ ($OA = OB$) $\\Rightarrow \\widehat{OBA} = \\widehat{OAB}$.",
                 "• $\\Delta O'AC$ cân tại $O'$ ($O'A = O'C$) $\\Rightarrow \\widehat{O'CA} = \\widehat{O'AC}$.",
                 "• Mà $\\widehat{OAB} = \\widehat{O'AC}$ (hai góc đối đỉnh).",
                 ("• Suy ra $\\widehat{OBA} = \\widehat{O'CA}$ (so le trong) $\\Rightarrow OB \\parallel O'C$.", GREEN, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=21, header_pt=23, space_after=5)

    add_click_appear_animations(s17, [sol17])
    set_notes(s17, """[TIẾT 2 - Tự luận Bài 5.27: 6 phút] Nguồn: SGK tr.107, Bài 5.27.
- GV gợi ý sơ đồ ngược: Muốn chứng minh OB // O'C -> chỉ ra 2 góc so le trong bằng nhau (góc OBA = góc O'CA) -> bắc cầu qua 2 góc đối đỉnh tại A nhờ O, A, O' thẳng hàng!
- HS tự trình bày 4 phút, 1 HS lên bảng. Click hiện lời chứng minh chuẩn.""")

    # --------------------------------------------------------------------------
    # SLIDE 18: THỰC HÀNH – VẬN DỤNG THỰC TIỄN & HƯỚNG DẪN TỰ HỌC
    # --------------------------------------------------------------------------
    s18 = prs.slides.add_slide(blank); set_slide_bg(s18)
    add_header(s18, "THỰC HÀNH & VẬN DỤNG THỰC TIỄN", "TIẾT 2 • 8 PHÚT", 18)

    add_card(s18, 0.45, 1.22, 6.20, 2.85,
             header_text="1. Thực hành Nguyệt thực (SGK tr.106)",
             lines=[
                 "Dùng 2 hình tròn giấy đã chuẩn bị:",
                 "• a) Nguyệt thực một phần → **Hai đường tròn cắt nhau**.",
                 "• b) Nguyệt thực toàn phần → **Đựng nhau** (hoặc tiếp xúc trong).",
             ],
             bg_color=BG_TASK, border_color=BLUE, header_color=BLUE, size_pt=22, header_pt=23, space_after=5)

    add_card(s18, 0.45, 4.22, 6.20, 2.70,
             header_text="2. Bài 5.24 – Mây tre đan (SGK tr.107)",
             lines=[
                 "Quan sát hình bên, chỉ ra:",
                 "• Vài cặp đường tròn **cắt nhau**.",
                 "• Vài cặp đường tròn **không giao nhau**.",
             ],
             bg_color=BG_WARN, border_color=GOLD_BD, header_color=GOLD, size_pt=22, header_pt=23, space_after=5)

    add_img_frame(s18, 6.90, 1.22, 2.85, 2.85)
    add_picture_fit(s18, 'fig08_may_tre_dan.png', 7.00, 1.30, 2.65, 2.68)

    add_img_frame(s18, 9.95, 1.22, 2.93, 2.85)
    add_picture_fit(s18, 'fig09_banh_rang.png', 10.02, 1.32, 2.79, 2.65)

    vd18 = add_card(s18, 6.90, 4.22, 5.98, 2.70,
             header_text="3. Vận dụng mở & Tự học ở nhà",
             lines=[
                 "• **Kĩ thuật (Ví dụ bổ sung):** Hai bánh răng bán kính $R_1 = 6\\text{ cm},\\; R_2 = 4\\text{ cm}$ ăn khớp ngoài thì $O_1O_2 = 10\\text{ cm}$.",
                 ("• **Về nhà:** Ôn bảng tổng kết tr.107, chuẩn bị *Luyện tập chung* (Tiết 23).", GREEN, True),
             ],
             bg_color=BG_NOTE, border_color=GREEN_BD, header_color=GREEN, size_pt=21, header_pt=22, space_after=6)

    add_click_appear_animations(s18, [vd18])
    set_notes(s18, """[TIẾT 2 - Thực hành & Vận dụng: 8 phút] Nguồn: SGK tr.106-107 (Thực hành, Bài 5.24) + Ví dụ bổ sung (Bánh răng ăn khớp).
- HS thực hành ghép 2 hình tròn giấy trên bàn (3 phút) và trả lời nhanh Bài 5.24 (2 phút).
- Câu hỏi mở (tiêu chí chấp nhận): HS chỉ đúng ít nhất 2 cặp đường tròn cắt nhau và 2 cặp không giao nhau trong H.5.37.
- Click hiện ứng dụng hai bánh răng ăn khớp và dặn dò chuẩn bị Tiết 23 (Luyện tập chung).
Tổng thời lượng Tiết 2: 2 + 14 + 18 + 8 = 42 phút + 3 phút dự phòng = 45 phút.""")

    prs.save(OUT_PPTX)
    print("SAVED POLISHED PPTX:", OUT_PPTX)

if __name__ == '__main__':
    build()
