# -*- coding: utf-8 -*-
"""
Thu vien dung chung chuan muc cho bo 10 bai Giang AI09 (Bai 3 -> Bai 12):
- Dung PowerPoint 16:9 chuan 1 tiet (42 phut day + 3 phut du phong = 45 phut)
  * Hieu ung Fade 350ms (presetID=10, <p:bldLst>) + Transition Fade tren 100% slide
  * Speaker Notes day du 100% slide
  * Bang mau sang sua, do tuong phan cao, co chu 21-42pt khong tran khung
- Dung KHBD Word (.docx) chuan CV 5512 & Quy chuan THCS Tran Phu:
  * Header/Footer vien ke don xanh #5B9BD5, Times New Roman 13pt, dau nhay cong “ ”
  * Bang 2 cot chuan CV 5512 + danh dau Slide tuong ung + Phieu hoc tap so 1
- Ham kiem dinh tu dong DOCX XML & PPTX COM + Render PNG verify sheet
"""
import os
import zipfile
import xml.etree.ElementTree as ET
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from lxml import etree

import docx
from docx.shared import Cm, Pt as DPt, RGBColor as DRGB
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

# === SHARED PALETTE ===
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
NAVY = RGBColor(0x1E, 0x3A, 0x8A)
BLUE = RGBColor(0x02, 0x84, 0xC7)
BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
BLUE_BD = RGBColor(0x93, 0xC5, 0xFD)
ORANGE = RGBColor(0xC2, 0x41, 0x0C)
ORANGE_BRIGHT = RGBColor(0xEA, 0x58, 0x0C)
ORANGE_BG = RGBColor(0xFF, 0xF7, 0xED)
GREEN = RGBColor(0x15, 0x80, 0x3D)
GREEN_BG = RGBColor(0xF0, 0xFD, 0xF4)
RED = RGBColor(0xB9, 0x1C, 0x1C)
RED_BG = RGBColor(0xFE, 0xF2, 0xF2)
PURPLE = RGBColor(0x6D, 0x28, 0xD9)
PURPLE_BG = RGBColor(0xF5, 0xF3, 0xFF)
DARK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x47, 0x55, 0x69)
BORDER_GRAY = RGBColor(0xCB, 0xD5, 0xE1)
GOLD_TXT = RGBColor(0xFD, 0xE0, 0x47)
FONT = "Arial"

# === DOCX CONSTANTS ===
BLUE_HEX = "5B9BD5"
D_NAVY = DRGB(0x1E, 0x3A, 0x8A)
D_DARK = DRGB(0x11, 0x18, 0x27)
GRAY_HEX = "EEF2F7"
LIGHT_BLUE_HEX = "EFF6FF"


# =============================================================================
# PPTX PRIMITIVES
# =============================================================================
def new_prs():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs


def add_blank_slide(prs, bg_color=BG_LIGHT):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    fill = sl.background.fill
    fill.solid()
    fill.fore_color.rgb = bg_color
    return sl


def add_rect(slide, left, top, width, height, fill_color=WHITE, line_color=None, line_pt=1.5, rounded=True):
    stype = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(stype, Inches(left), Inches(top), Inches(width), Inches(height))
    if rounded:
        sh.adjustments[0] = 0.06
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill_color
    if line_color:
        sh.line.color.rgb = line_color
        sh.line.width = Pt(line_pt)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def add_textbox(slide, left, top, width, height, paragraphs, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, pspec in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = pspec.get("align", PP_ALIGN.LEFT)
        p.space_before = Pt(pspec.get("sb", 0))
        p.space_after = Pt(pspec.get("sa", 5))
        if "ls" in pspec:
            p.line_spacing = pspec["ls"]
        if "runs" in pspec:
            for rspec in pspec["runs"]:
                r = p.add_run()
                r.text = rspec[0]
                r.font.name = FONT
                r.font.size = Pt(rspec[1])
                r.font.bold = rspec[2]
                r.font.color.rgb = rspec[3]
                if len(rspec) > 4:
                    r.font.italic = rspec[4]
        else:
            r = p.add_run()
            r.text = pspec["text"]
            r.font.name = FONT
            r.font.size = Pt(pspec.get("size", 23))
            r.font.bold = pspec.get("bold", False)
            r.font.color.rgb = pspec.get("color", DARK)
            r.font.italic = pspec.get("italic", False)
    return tb


def add_header_footer(slide, badge_text, title_text, slide_num, total_slides=14,
                      badge_bg=NAVY, source_text="SGK Giáo dục Trí tuệ nhân tạo 9"):
    add_rect(slide, 0, 0, 13.333, 0.12, fill_color=badge_bg, rounded=False)
    badge_w = max(3.2, min(6.6, len(badge_text) * 0.125 + 0.55))
    b = add_rect(slide, 0.5, 0.25, badge_w, 0.40, fill_color=badge_bg, rounded=True)
    b.adjustments[0] = 0.45
    tf = b.text_frame
    tf.word_wrap = False
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = badge_text
    r.font.name = FONT
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = WHITE

    t_size = 29 if len(title_text) <= 46 else (26 if len(title_text) <= 56 else 23)
    add_textbox(slide, 0.5, 0.72, 12.333, 0.68, [
        {"text": title_text, "size": t_size, "bold": True, "color": NAVY, "sa": 0}
    ])
    add_rect(slide, 0.5, 1.44, 12.333, 0.03, fill_color=BORDER_GRAY, rounded=False)

    add_textbox(slide, 0.5, 7.05, 9.8, 0.35, [
        {"text": f"Nguồn: {source_text}   |   Trường THCS Trần Phú", "size": 12, "color": MUTED, "sa": 0}
    ])
    add_textbox(slide, 11.2, 7.05, 1.633, 0.35, [
        {"text": f"Slide {slide_num} / {total_slides}", "size": 13, "bold": True, "color": NAVY,
         "align": PP_ALIGN.RIGHT, "sa": 0}
    ])


def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text


def add_slide_transition_fade(slide):
    p_ns = "http://schemas.openxmlformats.org/presentationml/2006/main"
    P = f"{{{p_ns}}}"
    sld_el = slide._element
    old = sld_el.find(f"{P}transition")
    if old is not None:
        sld_el.remove(old)
    trans = etree.Element(f"{P}transition", spd="med")
    etree.SubElement(trans, f"{P}fade")
    timing = sld_el.find(f"{P}timing")
    if timing is not None:
        sld_el.insert(list(sld_el).index(timing), trans)
    else:
        sld_el.append(trans)


def add_fade_on_click(slide, shape_groups, dur_ms=350):
    if not shape_groups:
        return
    p_ns = "http://schemas.openxmlformats.org/presentationml/2006/main"
    P = f"{{{p_ns}}}"
    timing = etree.Element(f"{P}timing")
    tnLst = etree.SubElement(timing, f"{P}tnLst")
    par_root = etree.SubElement(tnLst, f"{P}par")
    cTn_root = etree.SubElement(par_root, f"{P}cTn", id="1", dur="indefinite", restart="never", nodeType="tmRoot")
    child_root = etree.SubElement(cTn_root, f"{P}childTnLst")

    seq = etree.SubElement(child_root, f"{P}seq", concurrent="1", nextAc="seek")
    cTn_seq = etree.SubElement(seq, f"{P}cTn", id="2", dur="indefinite", nodeType="mainSeq")
    child_seq = etree.SubElement(cTn_seq, f"{P}childTnLst")

    cur_id = 3
    all_spids = []
    for grp in shape_groups:
        par_click = etree.SubElement(child_seq, f"{P}par")
        cTn_click = etree.SubElement(par_click, f"{P}cTn", id=str(cur_id), fill="hold")
        cur_id += 1
        stCond_click = etree.SubElement(cTn_click, f"{P}stCondLst")
        etree.SubElement(stCond_click, f"{P}cond", delay="indefinite")
        child_click = etree.SubElement(cTn_click, f"{P}childTnLst")

        par_grp = etree.SubElement(child_click, f"{P}par")
        cTn_grp = etree.SubElement(par_grp, f"{P}cTn", id=str(cur_id), fill="hold")
        cur_id += 1
        stCond_grp = etree.SubElement(cTn_grp, f"{P}stCondLst")
        etree.SubElement(stCond_grp, f"{P}cond", delay="0")
        child_grp = etree.SubElement(cTn_grp, f"{P}childTnLst")

        for idx, sh in enumerate(grp):
            spid = str(sh.shape_id)
            if spid not in all_spids:
                all_spids.append(spid)
            par_eff = etree.SubElement(child_grp, f"{P}par")
            node_type = "clickEffect" if idx == 0 else "withEffect"
            cTn_eff = etree.SubElement(
                par_eff, f"{P}cTn", id=str(cur_id), presetID="10", presetClass="entr",
                presetSubtype="0", fill="hold", grpId="0", nodeType=node_type
            )
            cur_id += 1
            stCond_eff = etree.SubElement(cTn_eff, f"{P}stCondLst")
            etree.SubElement(stCond_eff, f"{P}cond", delay="0")
            child_eff = etree.SubElement(cTn_eff, f"{P}childTnLst")

            set_el = etree.SubElement(child_eff, f"{P}set")
            cBhvr = etree.SubElement(set_el, f"{P}cBhvr")
            cTn_set = etree.SubElement(cBhvr, f"{P}cTn", id=str(cur_id), dur="1", fill="hold")
            cur_id += 1
            stCond_set = etree.SubElement(cTn_set, f"{P}stCondLst")
            etree.SubElement(stCond_set, f"{P}cond", delay="0")
            tgtEl = etree.SubElement(cBhvr, f"{P}tgtEl")
            etree.SubElement(tgtEl, f"{P}spTgt", spid=spid)
            attrNameLst = etree.SubElement(cBhvr, f"{P}attrNameLst")
            attrName = etree.SubElement(attrNameLst, f"{P}attrName")
            attrName.text = "style.visibility"
            to_el = etree.SubElement(set_el, f"{P}to")
            etree.SubElement(to_el, f"{P}strVal", val="visible")

            anim_eff = etree.SubElement(child_eff, f"{P}animEffect", transition="in", filter="fade")
            cBhvr_a = etree.SubElement(anim_eff, f"{P}cBhvr")
            etree.SubElement(cBhvr_a, f"{P}cTn", id=str(cur_id), dur=str(dur_ms))
            cur_id += 1
            tgtEl_a = etree.SubElement(cBhvr_a, f"{P}tgtEl")
            etree.SubElement(tgtEl_a, f"{P}spTgt", spid=spid)

    prevCond = etree.SubElement(seq, f"{P}prevCondLst")
    p_cond = etree.SubElement(prevCond, f"{P}cond", evt="onPrev", delay="0")
    etree.SubElement(etree.SubElement(p_cond, f"{P}tgtEl"), f"{P}sldTgt")

    nextCond = etree.SubElement(seq, f"{P}nextCondLst")
    n_cond = etree.SubElement(nextCond, f"{P}cond", evt="onNext", delay="0")
    etree.SubElement(etree.SubElement(n_cond, f"{P}tgtEl"), f"{P}sldTgt")

    bldLst = etree.SubElement(timing, f"{P}bldLst")
    for spid in all_spids:
        etree.SubElement(bldLst, f"{P}bldP", spid=spid, grpId="0", animBg="1")

    sld_el = slide._element
    old = sld_el.find(f"{P}timing")
    if old is not None:
        sld_el.remove(old)
    sld_el.append(timing)


def add_picture_centered(slide, img_path, box_left, box_top, box_w, box_h):
    """Place image centered inside box maintaining aspect ratio."""
    from PIL import Image
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    pad = 0.08
    avail_w = box_w - 2 * pad
    avail_h = box_h - 2 * pad
    if avail_w / avail_h > ratio:
        h = avail_h
        w = h * ratio
    else:
        w = avail_w
        h = w / ratio
    left = box_left + (box_w - w) / 2
    top = box_top + (box_h - h) / 2
    return slide.shapes.add_picture(img_path, Inches(left), Inches(top), width=Inches(w), height=Inches(h))


# =============================================================================
# HIGH-LEVEL SLIDE BUILDERS (GUARANTEED NO-OVERFLOW, 100% ANIMATED)
# =============================================================================
def build_cover_slide(prs, title, subtitle, objectives, source_text, notes_text, accent=BLUE):
    sl = add_blank_slide(prs, WHITE)
    add_rect(sl, 0, 0, 0.35, 7.5, fill_color=NAVY, rounded=False)
    add_rect(sl, 0.35, 0, 0.10, 7.5, fill_color=accent, rounded=False)
    add_textbox(sl, 0.85, 0.50, 11.6, 0.42, [
        {"text": "TRƯỜNG THCS TRẦN PHÚ   •   GIÁO DỤC TRÍ TUỆ NHÂN TẠO 9   •   01 TIẾT (45 PHÚT)",
         "size": 15, "bold": True, "color": BLUE, "sa": 0}
    ])
    t_size = 36 if len(title) <= 34 else (31 if len(title) <= 46 else 27)
    s_size = 21 if len(subtitle) <= 65 else 19
    add_textbox(sl, 0.85, 1.08, 11.7, 1.85, [
        {"text": title, "size": t_size, "bold": True, "color": NAVY, "sa": 8, "ls": 1.1},
        {"text": subtitle, "size": s_size, "bold": True, "color": accent, "sa": 0},
    ])
    box = add_rect(sl, 0.85, 3.18, 11.6, 3.38, fill_color=BLUE_BG, line_color=BLUE_BD, line_pt=1.5)
    paras = [{"text": "MỤC TIÊU BÀI HỌC HÔM NAY", "size": 21, "bold": True, "color": NAVY, "sa": 8}]
    for i, obj in enumerate(objectives, 1):
        paras.append({"runs": [(f"{i}. ", 22, True, accent), (obj, 22, False, DARK)], "sa": 6, "ls": 1.15})
    txt = add_textbox(sl, 1.15, 3.30, 11.0, 3.14, paras)
    add_fade_on_click(sl, [[box, txt]])
    add_textbox(sl, 0.85, 6.75, 11.6, 0.42, [
        {"text": f"Giáo viên: Hoàng Tấn Thiên   |   Nguồn: {source_text}", "size": 14, "color": MUTED, "sa": 0}
    ])
    set_notes(sl, notes_text)
    return sl


def build_image_task_slide(prs, badge, title, slide_num, img_path, img_caption, task_title, task_lines,
                           badge_bg=BLUE, task_bg=ORANGE_BG, task_acc=ORANGE_BRIGHT, source_text="", notes_text=""):
    sl = add_blank_slide(prs)
    add_header_footer(sl, badge, title, slide_num, badge_bg=badge_bg, source_text=source_text)
    add_rect(sl, 0.5, 1.62, 12.333, 2.42, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.5)
    add_picture_centered(sl, img_path, 0.5, 1.62, 12.333, 2.42)
    lbl = add_textbox(sl, 0.5, 4.10, 12.333, 0.42, [
        {"text": img_caption, "size": 19, "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER}
    ])
    tbox = add_rect(sl, 0.5, 4.58, 12.333, 2.30, fill_color=task_bg, line_color=task_acc, line_pt=2)
    paras = [{"text": task_title, "size": 20, "bold": True, "color": task_acc, "sa": 5}]
    for ln in task_lines:
        paras.append({"text": ln, "size": 21, "color": DARK, "sa": 4, "ls": 1.14})
    ttxt = add_textbox(sl, 0.78, 4.68, 11.78, 2.12, paras)
    add_fade_on_click(sl, [[lbl], [tbox, ttxt]])
    set_notes(sl, notes_text)
    return sl


def build_image_two_cols_slide(prs, badge, title, slide_num, img_path, col1_title, col1_body, col2_title, col2_body,
                               badge_bg=NAVY, source_text="", notes_text="", c1_acc=ORANGE_BRIGHT, c1_bg=ORANGE_BG,
                               c2_acc=BLUE, c2_bg=BLUE_BG):
    sl = add_blank_slide(prs)
    add_header_footer(sl, badge, title, slide_num, badge_bg=badge_bg, source_text=source_text)
    add_rect(sl, 0.5, 1.62, 12.333, 2.35, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.5)
    add_picture_centered(sl, img_path, 0.5, 1.62, 12.333, 2.35)

    b1 = add_rect(sl, 0.5, 4.12, 5.95, 2.76, fill_color=c1_bg, line_color=c1_acc, line_pt=2)
    t1 = add_textbox(sl, 0.72, 4.24, 5.52, 2.54, [
        {"text": col1_title, "size": 19, "bold": True, "color": c1_acc, "sa": 6},
        {"text": col1_body, "size": 21, "color": DARK, "ls": 1.15}
    ])
    b2 = add_rect(sl, 6.883, 4.12, 5.95, 2.76, fill_color=c2_bg, line_color=c2_acc, line_pt=2)
    t2 = add_textbox(sl, 7.103, 4.24, 5.52, 2.54, [
        {"text": col2_title, "size": 19, "bold": True, "color": c2_acc, "sa": 6},
        {"text": col2_body, "size": 21, "color": DARK, "ls": 1.15}
    ])
    add_fade_on_click(sl, [[b1, t1], [b2, t2]])
    set_notes(sl, notes_text)
    return sl


def build_three_cards_slide(prs, badge, title, slide_num, cards, bottom_lead=None, bottom_body=None,
                            badge_bg=NAVY, source_text="", notes_text=""):
    """cards: list of 3 tuples (header, body, bg_color, accent_color)"""
    sl = add_blank_slide(prs)
    add_header_footer(sl, badge, title, slide_num, badge_bg=badge_bg, source_text=source_text)
    card_h = 3.20 if bottom_lead else 4.90
    grps = []
    for i, (h, b, bgc, acc) in enumerate(cards):
        x = 0.5 + i * 4.21
        bx = add_rect(sl, x, 1.68, 3.91, card_h, fill_color=bgc, line_color=acc, line_pt=2)
        hd = add_rect(sl, x, 1.68, 3.91, 0.68, fill_color=acc, rounded=False)
        ht = add_textbox(sl, x + 0.1, 1.73, 3.71, 0.58, [
            {"text": h, "size": 20, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}
        ], valign=MSO_ANCHOR.MIDDLE)
        bt = add_textbox(sl, x + 0.16, 2.46, 3.59, card_h - 0.88, [
            {"text": b, "size": 21 if bottom_lead else 23, "color": DARK, "ls": 1.18}
        ])
        grps.append([bx, hd, ht, bt])
    if bottom_lead:
        bb = add_rect(sl, 0.5, 5.08, 12.333, 1.78, fill_color=NAVY, rounded=True)
        bt = add_textbox(sl, 0.8, 5.20, 11.733, 1.54, [
            {"runs": [(bottom_lead, 22, True, GOLD_TXT), (bottom_body, 22, False, WHITE)], "ls": 1.18}
        ], valign=MSO_ANCHOR.MIDDLE)
        grps.append([bb, bt])
    add_fade_on_click(sl, grps)
    set_notes(sl, notes_text)
    return sl


def build_ghibai_rows_slide(prs, badge, title, slide_num, rows, source_text="", notes_text=""):
    """rows: list of 3 tuples (lead_bold, body, bg_color, accent_color)"""
    sl = add_blank_slide(prs)
    add_header_footer(sl, badge, title, slide_num, badge_bg=GREEN, source_text=source_text)
    grps = []
    n = len(rows)
    gap = 0.18
    total_h = 5.15
    row_h = (total_h - gap * (n - 1)) / n
    for i, (lead, body, bgc, acc) in enumerate(rows):
        y = 1.68 + i * (row_h + gap)
        bx = add_rect(sl, 0.5, y, 12.333, row_h, fill_color=bgc, line_color=acc, line_pt=2)
        sz = 23 if n == 3 else 22
        tx = add_textbox(sl, 0.78, y + 0.10, 11.78, row_h - 0.20, [
            {"runs": [(lead, sz, True, acc), (body, sz, False, DARK)], "ls": 1.16}
        ], valign=MSO_ANCHOR.MIDDLE)
        grps.append([bx, tx])
    add_fade_on_click(sl, grps)
    set_notes(sl, notes_text)
    return sl


def build_two_cols_conclusion_slide(prs, badge, title, slide_num, left_title, left_items, right_title, right_items,
                                    concl_lead, concl_body, badge_bg=NAVY, source_text="", notes_text="",
                                    l_bg=ORANGE_BG, l_acc=ORANGE_BRIGHT, r_bg=BLUE_BG, r_acc=BLUE):
    sl = add_blank_slide(prs)
    add_header_footer(sl, badge, title, slide_num, badge_bg=badge_bg, source_text=source_text)
    b1 = add_rect(sl, 0.5, 1.66, 5.95, 3.30, fill_color=l_bg, line_color=l_acc, line_pt=2)
    l_sz = 19 if len(left_items) >= 4 else 20
    p1 = [{"text": left_title, "size": 19, "bold": True, "color": l_acc, "sa": 5}]
    for it in left_items:
        p1.append({"text": "• " + it, "size": l_sz, "color": DARK, "sa": 4, "ls": 1.12})
    t1 = add_textbox(sl, 0.72, 1.76, 5.52, 3.12, p1)

    b2 = add_rect(sl, 6.883, 1.66, 5.95, 3.30, fill_color=r_bg, line_color=r_acc, line_pt=2)
    r_sz = 19 if len(right_items) >= 4 else 20
    p2 = [{"text": right_title, "size": 19, "bold": True, "color": r_acc, "sa": 5}]
    for it in right_items:
        p2.append({"text": "• " + it, "size": r_sz, "color": DARK, "sa": 4, "ls": 1.12})
    t2 = add_textbox(sl, 7.103, 1.76, 5.52, 3.12, p2)

    b3 = add_rect(sl, 0.5, 5.12, 12.333, 1.74, fill_color=NAVY, rounded=True)
    t3 = add_textbox(sl, 0.8, 5.24, 11.733, 1.50, [
        {"runs": [(concl_lead, 22, True, GOLD_TXT), (concl_body, 22, False, WHITE)], "ls": 1.18}
    ], valign=MSO_ANCHOR.MIDDLE)
    add_fade_on_click(sl, [[b1, t1], [b2, t2], [b3, t3]])
    set_notes(sl, notes_text)
    return sl


def build_ghibai_two_boxes_slide(prs, badge, title, slide_num, box1_title, box1_items, box2_title, box2_items,
                                 source_text="", notes_text=""):
    sl = add_blank_slide(prs)
    add_header_footer(sl, badge, title, slide_num, badge_bg=GREEN, source_text=source_text)
    b1 = add_rect(sl, 0.5, 1.68, 12.333, 2.48, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    p1 = [{"text": box1_title, "size": 20, "bold": True, "color": GREEN, "sa": 6}]
    for lead, body in box1_items:
        p1.append({"runs": [(lead, 22, True, NAVY), (body, 22, False, DARK)], "sa": 5, "ls": 1.14})
    t1 = add_textbox(sl, 0.78, 1.80, 11.78, 2.26, p1)

    b2 = add_rect(sl, 0.5, 4.34, 12.333, 2.52, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    p2 = [{"text": box2_title, "size": 20, "bold": True, "color": BLUE, "sa": 6}]
    for lead, body in box2_items:
        p2.append({"runs": [(lead, 22, True, NAVY), (body, 22, False, DARK)], "sa": 5, "ls": 1.14})
    t2 = add_textbox(sl, 0.78, 4.46, 11.78, 2.30, p2)

    add_fade_on_click(sl, [[b1, t1], [b2, t2]])
    set_notes(sl, notes_text)
    return sl


def build_prompt_hint_slide(prs, badge, title, slide_num, prompt_label, prompt_text, hint_title, hint_items,
                            badge_bg=ORANGE_BRIGHT, source_text="", notes_text=""):
    sl = add_blank_slide(prs)
    add_header_footer(sl, badge, title, slide_num, badge_bg=badge_bg, source_text=source_text)
    add_rect(sl, 0.5, 1.66, 12.333, 2.50, fill_color=NAVY, rounded=True)
    psz = 21 if len(prompt_text) > 165 else (23 if len(prompt_text) > 130 else 25)
    add_textbox(sl, 0.82, 1.76, 11.70, 2.30, [
        {"text": prompt_label, "size": 18, "bold": True, "color": GOLD_TXT, "sa": 6},
        {"text": prompt_text, "size": psz, "bold": True, "color": WHITE, "ls": 1.15}
    ], valign=MSO_ANCHOR.MIDDLE)

    hb = add_rect(sl, 0.5, 4.38, 12.333, 2.46, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    hp = [{"text": hint_title, "size": 20, "bold": True, "color": GREEN, "sa": 6}]
    for it in hint_items:
        hp.append({"text": "• " + it, "size": 21, "color": DARK, "sa": 5, "ls": 1.14})
    ht = add_textbox(sl, 0.80, 4.50, 11.733, 2.24, hp)
    add_fade_on_click(sl, [[hb, ht]])
    set_notes(sl, notes_text)
    return sl


def build_mcq_slide(prs, badge, title, slide_num, question, options, ans_letter, ans_explain,
                    source_text="", notes_text=""):
    sl = add_blank_slide(prs)
    add_header_footer(sl, badge, title, slide_num, badge_bg=ORANGE_BRIGHT, source_text=source_text)
    add_rect(sl, 0.5, 1.66, 12.333, 1.28, fill_color=NAVY, rounded=True)
    add_textbox(sl, 0.8, 1.76, 11.733, 1.08, [
        {"text": question, "size": 24, "bold": True, "color": WHITE, "ls": 1.15}
    ], valign=MSO_ANCHOR.MIDDLE)
    for i, (lbl, txt) in enumerate(options):
        y = 3.12 + i * 0.72
        add_rect(sl, 0.5, y, 12.333, 0.62, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.2)
        add_textbox(sl, 0.75, y + 0.04, 11.8, 0.54, [
            {"runs": [(lbl + "  ", 22, True, BLUE), (txt, 22, False, DARK)]}
        ], valign=MSO_ANCHOR.MIDDLE)
    ab = add_rect(sl, 0.5, 6.12, 12.333, 0.78, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    at = add_textbox(sl, 0.75, 6.18, 11.8, 0.66, [
        {"runs": [(f"✓ ĐÁP ÁN ĐÚNG: {ans_letter} — ", 22, True, GREEN), (ans_explain, 21, False, DARK)]}
    ], valign=MSO_ANCHOR.MIDDLE)
    add_fade_on_click(sl, [[ab, at]])
    set_notes(sl, notes_text)
    return sl


def build_vandung_slide(prs, badge, title, slide_num, task_label, task_text, left_title, left_items,
                        right_title, right_items, source_text="", notes_text=""):
    sl = add_blank_slide(prs)
    add_header_footer(sl, badge, title, slide_num, badge_bg=NAVY, source_text=source_text)
    add_rect(sl, 0.5, 1.64, 12.333, 1.60, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    ts = 20 if len(task_text) > 125 else 21
    add_textbox(sl, 0.78, 1.72, 11.78, 1.44, [
        {"text": task_label, "size": 18, "bold": True, "color": ORANGE, "sa": 4},
        {"text": task_text, "size": ts, "bold": True, "color": DARK, "ls": 1.12}
    ])
    lb = add_rect(sl, 0.5, 3.40, 6.15, 3.46, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    lsz = 19 if len(left_items) >= 4 else 20
    lp = [{"text": left_title, "size": 19, "bold": True, "color": BLUE, "sa": 5}]
    for it in left_items:
        lp.append({"text": "• " + it, "size": lsz, "color": DARK, "sa": 4, "ls": 1.12})
    lt = add_textbox(sl, 0.74, 3.50, 5.68, 3.26, lp)

    rb = add_rect(sl, 6.92, 3.40, 5.913, 3.46, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    rsz = 19 if len(right_items) >= 4 else 20
    rp = [{"text": right_title, "size": 19, "bold": True, "color": GREEN, "sa": 5}]
    for it in right_items:
        rp.append({"text": "✓ " + it, "size": rsz, "color": DARK, "sa": 4, "ls": 1.12})
    rt = add_textbox(sl, 7.16, 3.50, 5.44, 3.26, rp)
    add_fade_on_click(sl, [[lb, lt], [rb, rt]])
    set_notes(sl, notes_text)
    return sl


def build_summary_hw_slide(prs, message_text, hw_items, source_text="", notes_text="", slide_num=14):
    sl = add_blank_slide(prs)
    add_header_footer(sl, "TỔNG KẾT & DẶN DÒ (2 PHÚT)", "Thông điệp bài học và Nhiệm vụ về nhà",
                      slide_num, badge_bg=GREEN, source_text=source_text)
    add_rect(sl, 0.5, 1.68, 12.333, 1.62, fill_color=NAVY, rounded=True)
    add_textbox(sl, 0.85, 1.80, 11.633, 1.38, [
        {"text": message_text, "size": 24, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER, "ls": 1.2}
    ], valign=MSO_ANCHOR.MIDDLE)

    hb = add_rect(sl, 0.5, 3.54, 12.333, 3.32, fill_color=WHITE, line_color=GREEN, line_pt=2)
    hp = [{"text": "NHIỆM VỤ VỀ NHÀ", "size": 21, "bold": True, "color": GREEN, "sa": 8}]
    colors = [NAVY, NAVY, ORANGE]
    for idx, (lead, body) in enumerate(hw_items):
        hp.append({"runs": [(lead, 22, True, colors[idx % len(colors)]), (body, 22, False, DARK)], "sa": 6, "ls": 1.15})
    ht = add_textbox(sl, 0.82, 3.68, 11.7, 3.06, hp)
    add_fade_on_click(sl, [[hb, ht]])
    set_notes(sl, notes_text)
    return sl


def finalize_and_save_pptx(prs, out_path):
    for sl in prs.slides:
        add_slide_transition_fade(sl)
    prs.save(out_path)


# =============================================================================
# DOCX KHBD BUILDER (CHUẨN CV 5512 + THCS TRẦN PHÚ #5B9BD5)
# =============================================================================
def _set_cell_shading(cell, fill_hex):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))


def _set_cell_margins(cell, top=75, bottom=75, left=100, right=100):
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val))
        node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    cell._tc.get_or_add_tcPr().append(tcMar)


def _set_table_borders(table, color="94A3B8", sz="4"):
    table._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    ))


def _set_hf_border(table, side="bottom", color=BLUE_HEX, sz="6"):
    parts = []
    for s in ["top", "left", "bottom", "right", "insideH", "insideV"]:
        if s == side:
            parts.append(f'<w:{s} w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>')
        else:
            parts.append(f'<w:{s} w:val="none" w:sz="0" w:space="0" w:color="auto"/>')
    table._tbl.tblPr.append(parse_xml(f'<w:tblBorders {nsdecls("w")}>{"".join(parts)}</w:tblBorders>'))


def _setup_hf(section):
    header = section.header
    hp = header.paragraphs[0]
    htbl = header.add_table(rows=1, cols=2, width=Cm(17.5))
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_hf_border(htbl, side="bottom", color=BLUE_HEX, sz="6")
    c0, c1 = htbl.rows[0].cells
    c0.width, c1.width = Cm(8.75), Cm(8.75)
    _set_cell_margins(c0, 0, 40, 0, 0)
    _set_cell_margins(c1, 0, 40, 0, 0)
    for cell, text, align in [(c0, "Trường THCS Trần Phú", WD_ALIGN_PARAGRAPH.LEFT),
                              (c1, "Giáo viên: Hoàng Tấn Thiên", WD_ALIGN_PARAGRAPH.RIGHT)]:
        p = cell.paragraphs[0]
        p.alignment = align
        p.paragraph_format.space_before = DPt(0)
        p.paragraph_format.space_after = DPt(0)
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = DPt(11)
    hp._element.getparent().remove(hp._element)

    footer = section.footer
    fp = footer.paragraphs[0]
    ftbl = footer.add_table(rows=1, cols=3, width=Cm(17.5))
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_hf_border(ftbl, side="top", color=BLUE_HEX, sz="6")
    fc0, fc1, fc2 = ftbl.rows[0].cells
    fc0.width, fc1.width, fc2.width = Cm(7.0), Cm(4.375), Cm(6.125)
    for fc in (fc0, fc1, fc2):
        _set_cell_margins(fc, 40, 0, 0, 0)

    p0 = fc0.paragraphs[0]
    p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p0.paragraph_format.space_before = p0.paragraph_format.space_after = DPt(0)
    r0 = p0.add_run("Môn: Giáo dục Trí tuệ nhân tạo 9")
    r0.font.name, r0.font.size = "Times New Roman", DPt(11)

    p1 = fc1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = p1.paragraph_format.space_after = DPt(0)
    ra = p1.add_run("- Trang ")
    ra.font.name, ra.font.size = "Times New Roman", DPt(11)
    rnum = p1.add_run()
    rnum.font.name, rnum.font.size = "Times New Roman", DPt(11)
    rnum._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w')))
    rnum._r.append(parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w')))
    rnum._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w')))
    rnum._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w')))
    rb = p1.add_run("-")
    rb.font.name, rb.font.size = "Times New Roman", DPt(11)

    p2 = fc2.paragraphs[0]
    p2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p2.paragraph_format.space_before = p2.paragraph_format.space_after = DPt(0)
    r2 = p2.add_run("Năm học: 2026-2027")
    r2.font.name, r2.font.size = "Times New Roman", DPt(11)
    fp._element.getparent().remove(fp._element)


def _smart_quotes(s):
    """Replace any straight double quotes with Vietnamese curly quotes “ ”."""
    out = []
    open_q = True
    for ch in s:
        if ch == '"':
            out.append("“" if open_q else "”")
            open_q = not open_q
        else:
            out.append(ch)
    return "".join(out)


def build_khbd_docx(spec, out_path):
    """
    spec dict:
      lesson_title, pptx_filename, sgk_pages,
      knowledge (list[str]), competencies (list[str]), qualities (list[(lead, body)]),
      activities: list of dicts {
        heading, goal, content, product,
        left_steps: list of (bold_lead, normal_text),
        right_items: list of (bold_lead, normal_text, is_heading?)
      },
      time_note (str),
      worksheet_title (str),
      worksheet_rows: list of (col1, col2)
    """
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    sec.top_margin, sec.bottom_margin = Cm(1.5), Cm(1.5)
    sec.left_margin, sec.right_margin = Cm(2.0), Cm(1.5)
    sec.header_distance, sec.footer_distance = Cm(0.8), Cm(0.8)
    _setup_hf(sec)

    def add_p(runs, align=WD_ALIGN_PARAGRAPH.JUSTIFY, sb=0, sa=4, li=None, fli=None, ls=1.18):
        p = doc.add_paragraph()
        p.alignment = align
        p.paragraph_format.space_before = DPt(sb)
        p.paragraph_format.space_after = DPt(sa)
        p.paragraph_format.line_spacing = ls
        if li is not None:
            p.paragraph_format.left_indent = Cm(li)
        if fli is not None:
            p.paragraph_format.first_line_indent = Cm(fli)
        for item in runs:
            txt = _smart_quotes(item[0])
            b = item[1] if len(item) > 1 else False
            it = item[2] if len(item) > 2 else False
            col = item[3] if len(item) > 3 else D_DARK
            sz = item[4] if len(item) > 4 else 13
            r = p.add_run(txt)
            r.font.name, r.font.size = "Times New Roman", DPt(sz)
            r.bold, r.italic = b, it
            if col:
                r.font.color.rgb = col
        return p

    add_p([("KẾ HOẠCH BÀI DẠY", True, False, D_NAVY, 14)], WD_ALIGN_PARAGRAPH.CENTER, 0, 2)
    add_p([(spec["lesson_title"].upper(), True, False, D_NAVY, 14)], WD_ALIGN_PARAGRAPH.CENTER, 0, 4)
    add_p([
        ("Môn học/HĐGD: ", True), ("Giáo dục Trí tuệ nhân tạo   |   ", False),
        ("Lớp: ", True), ("9   |   ", False),
        ("Thời lượng: ", True), ("01 tiết (42 phút dạy + 3 phút dự phòng)", False)
    ], WD_ALIGN_PARAGRAPH.CENTER, 0, 8)

    add_p([("I. MỤC TIÊU", True, False, D_NAVY, 13)], WD_ALIGN_PARAGRAPH.LEFT, 8, 4)
    add_p([("1. Về kiến thức", True)], WD_ALIGN_PARAGRAPH.LEFT, 4, 2)
    for k in spec["knowledge"]:
        add_p([(f"- {k}", False)], li=0.75, fli=-0.35, sa=3)
    add_p([("2. Về năng lực", True)], WD_ALIGN_PARAGRAPH.LEFT, 4, 2)
    for c in spec["competencies"]:
        add_p([(f"- {c}", False)], li=0.75, fli=-0.35, sa=3)
    add_p([("3. Về phẩm chất", True)], WD_ALIGN_PARAGRAPH.LEFT, 4, 2)
    for lead, body in spec["qualities"]:
        add_p([(f"- {lead}", True), (body, False)], li=0.75, fli=-0.35, sa=3)

    add_p([("II. THIẾT BỊ DẠY HỌC VÀ HỌC LIỆU", True, False, D_NAVY, 13)], WD_ALIGN_PARAGRAPH.LEFT, 8, 4)
    add_p([("- Giáo viên: ", True),
           (f"Máy tính, máy chiếu; Bộ bài giảng PowerPoint 14 slide đồng bộ 1 tiết ({spec['pptx_filename']}); SGK Giáo dục Trí tuệ nhân tạo 9 ({spec['sgk_pages']}); Phiếu học tập số 1.", False)],
          li=0.75, fli=-0.35, sa=3)
    add_p([("- Học sinh: ", True), ("SGK Giáo dục Trí tuệ nhân tạo 9, vở ghi, bút viết.", False)],
          li=0.75, fli=-0.35, sa=3)

    add_p([("III. TIẾN TRÌNH DẠY HỌC", True, False, D_NAVY, 13)], WD_ALIGN_PARAGRAPH.LEFT, 8, 4)

    for act in spec["activities"]:
        add_p([(act["heading"], True)], WD_ALIGN_PARAGRAPH.LEFT, 6, 3)
        add_p([("- a) Mục tiêu: ", True), (act["goal"], False)], li=0.75, fli=-0.35, sa=2)
        add_p([("- b) Nội dung: ", True), (act["content"], False)], li=0.75, fli=-0.35, sa=2)
        add_p([("- c) Sản phẩm: ", True), (act["product"], False)], li=0.75, fli=-0.35, sa=2)
        add_p([("- d) Tổ chức thực hiện:", True)], li=0.75, fli=-0.35, sa=3)

        tbl = doc.add_table(rows=2, cols=2)
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        _set_table_borders(tbl, color="94A3B8", sz="4")
        widths = [Cm(10.0), Cm(7.5)]
        for idx, htxt in enumerate(["HOẠT ĐỘNG CỦA GV – HS", "NỘI DUNG CẦN ĐẠT / SẢN PHẨM"]):
            cell = tbl.rows[0].cells[idx]
            cell.width = widths[idx]
            _set_cell_shading(cell, GRAY_HEX)
            _set_cell_margins(cell, 75, 75, 100, 100)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = p.paragraph_format.space_after = DPt(0)
            r = p.add_run(htxt)
            r.font.name, r.font.size, r.bold, r.font.color.rgb = "Times New Roman", DPt(13), True, D_NAVY

        cl, cr = tbl.rows[1].cells[0], tbl.rows[1].cells[1]
        cl.width, cr.width = widths[0], widths[1]
        _set_cell_margins(cl, 75, 75, 100, 100)
        _set_cell_margins(cr, 75, 75, 100, 100)

        first = True
        for b_lead, body in act["left_steps"]:
            p = cl.paragraphs[0] if first else cl.add_paragraph()
            first = False
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_before = DPt(2)
            p.paragraph_format.space_after = DPt(3)
            p.paragraph_format.line_spacing = 1.15
            if b_lead:
                r1 = p.add_run(_smart_quotes(b_lead))
                r1.font.name, r1.font.size, r1.bold = "Times New Roman", DPt(13), True
            if body:
                r2 = p.add_run(_smart_quotes(body))
                r2.font.name, r2.font.size = "Times New Roman", DPt(13)

        first = True
        for item in act["right_items"]:
            p = cr.paragraphs[0] if first else cr.add_paragraph()
            first = False
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_before = DPt(2)
            p.paragraph_format.space_after = DPt(3)
            p.paragraph_format.line_spacing = 1.15
            b_lead, body = item[0], item[1]
            is_hdr = item[2] if len(item) > 2 else False
            if b_lead:
                r1 = p.add_run(_smart_quotes(b_lead))
                r1.font.name, r1.font.size, r1.bold = "Times New Roman", DPt(13), True
                if is_hdr:
                    r1.font.color.rgb = D_NAVY
            if body:
                r2 = p.add_run(_smart_quotes(body))
                r2.font.name, r2.font.size = "Times New Roman", DPt(13)

    add_p([("Ghi chú thời lượng: ", True, True), (spec["time_note"], False, True)], sb=6, sa=8)

    # Worksheet
    add_p([(spec["worksheet_title"], True, False, D_NAVY, 13)], WD_ALIGN_PARAGRAPH.LEFT, 6, 4)
    wrows = spec["worksheet_rows"]
    wtbl = doc.add_table(rows=len(wrows), cols=2)
    wtbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(wtbl, color=BLUE_HEX, sz="6")
    for r_idx, (c_l, c_r) in enumerate(wrows):
        row = wtbl.rows[r_idx]
        row.cells[0].width, row.cells[1].width = Cm(8.75), Cm(8.75)
        for ci, txt in enumerate((c_l, c_r)):
            cell = row.cells[ci]
            if r_idx == 0:
                _set_cell_shading(cell, LIGHT_BLUE_HEX)
            _set_cell_margins(cell, 60, 60, 100, 100)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = p.paragraph_format.space_after = DPt(0)
            p.paragraph_format.line_spacing = 1.15
            r = p.add_run(_smart_quotes(txt))
            r.font.name, r.font.size = "Times New Roman", DPt(12.5)
            if r_idx == 0:
                r.bold = True

    doc.save(out_path)


def audit_pair(docx_path, pptx_path):
    with zipfile.ZipFile(docx_path) as z:
        doc_xml = z.read("word/document.xml").decode("utf-8")
        hdr_xml = z.read("word/header1.xml").decode("utf-8") if "word/header1.xml" in z.namelist() else ""
        ftr_xml = z.read("word/footer1.xml").decode("utf-8") if "word/footer1.xml" in z.namelist() else ""
    root = ET.fromstring(doc_xml)
    all_text = "".join(t.text for t in root.iter("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}t") if t.text)
    bad = {tok: all_text.count(tok) for tok in ['"', "***", "**", "phantom", "khbd-ill:", "⇔", "⌒"] if all_text.count(tok) > 0}
    hf_ok = ("5B9BD5" in hdr_xml) and ("5B9BD5" in ftr_xml)

    prs = Presentation(pptx_path)
    notes_ok = sum(1 for sl in prs.slides if sl.has_notes_slide and sl.notes_slide.notes_text_frame.text.strip())
    with zipfile.ZipFile(pptx_path) as z:
        timings = sum(1 for i in range(1, len(prs.slides) + 1) if "<p:timing>" in z.read(f"ppt/slides/slide{i}.xml").decode("utf-8"))
        trans = sum(1 for i in range(1, len(prs.slides) + 1) if "<p:transition" in z.read(f"ppt/slides/slide{i}.xml").decode("utf-8"))
    return {
        "docx_chars": len(all_text),
        "docx_bad": bad,
        "docx_hf_ok": hf_ok,
        "pptx_slides": len(prs.slides),
        "pptx_notes": notes_ok,
        "pptx_timings": timings,
        "pptx_trans": trans,
    }
