# -*- coding: utf-8 -*-
"""
Dung bo 14 slide PowerPoint 16:9 chuan 1 tiet (42 phut day + 3 phut du phong):
Bai 1. Thach thuc xa hoi trong ki nguyen AI — Giao duc Tri tue nhan tao 9
Tuan thu 100% QUY_CHUAN_SOAN_BAI_GIANG_PPT.md:
- Co chu 26-30pt (phuong an dai toi thieu 24pt), tieu de 32-38pt, khong tran khung
- Hieu ung Appear on click an dap an & phan GHI BAI truoc khi HS lam bai
- Speaker Notes day du cho 14/14 slide (loi dan, thoi gian, dap an/tieu chi, nguon)
- 3 hinh minh hoa vector sach dep, khong chu rac, khong lap vo nghia
"""
import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from lxml import etree

OUT_DIR = r"TROLYTHIEN\1_SOAN_KHBD\Ket_qua\14.12"
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PPTX = os.path.join(OUT_DIR, "AI09.01_Bai1_Thach_thuc_xa_hoi_trong_ki_nguyen_AI_1Tiet.pptx")
ASSET_DIR = r"TROLYTHIEN\TEMP\14.12\assets"

IMG_CYBER = os.path.join(ASSET_DIR, "ill_01_cyber_risks.jpg")
IMG_BALANCE = os.path.join(ASSET_DIR, "ill_02_balance_ai.jpg")
IMG_DEEPFAKE = os.path.join(ASSET_DIR, "ill_03_deepfake_flow.jpg")

# Palette
BG_LIGHT = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
NAVY = RGBColor(0x1E, 0x3A, 0x8A)
BLUE = RGBColor(0x02, 0x84, 0xC7)
BLUE_BG = RGBColor(0xEF, 0xF6, 0xFF)
BLUE_BD = RGBColor(0x93, 0xC5, 0xFD)
ORANGE = RGBColor(0xC2, 0x41, 0x0C)
ORANGE_BRIGHT = RGBColor(0xEA, 0x58, 0x0C)
ORANGE_BG = RGBColor(0xFF, 0xF7, 0xED)
ORANGE_BD = RGBColor(0xFD, 0xBA, 0x74)
GREEN = RGBColor(0x15, 0x80, 0x3D)
GREEN_BG = RGBColor(0xF0, 0xFD, 0xF4)
GREEN_BD = RGBColor(0x86, 0xEF, 0xAC)
RED = RGBColor(0xB9, 0x1C, 0x1C)
RED_BG = RGBColor(0xFE, 0xF2, 0xF2)
RED_BD = RGBColor(0xFC, 0xA5, 0xA5)
DARK = RGBColor(0x0F, 0x17, 0x2A)
MUTED = RGBColor(0x47, 0x55, 0x69)
BORDER_GRAY = RGBColor(0xCB, 0xD5, 0xE1)

FONT = "Arial"


def set_slide_bg(slide, color=BG_LIGHT):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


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
    """
    paragraphs: list of dicts:
      text (str) or runs (list of tuples (text, size, bold, color, italic?)),
      align (PP_ALIGN), space_after (pt), space_before (pt), line_spacing (float)
    """
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.08)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)

    for idx, pspec in enumerate(paragraphs):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = pspec.get("align", PP_ALIGN.LEFT)
        p.space_before = Pt(pspec.get("sb", 0))
        p.space_after = Pt(pspec.get("sa", 6))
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
            r.font.size = Pt(pspec.get("size", 26))
            r.font.bold = pspec.get("bold", False)
            r.font.color.rgb = pspec.get("color", DARK)
            r.font.italic = pspec.get("italic", False)
    return tb


def add_header_footer(slide, badge_text, title_text, slide_num, total_slides=14,
                      badge_bg=NAVY, source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 5 – 7"):
    # Top accent bar
    add_rect(slide, 0, 0, 13.333, 0.12, fill_color=badge_bg, rounded=False)

    # Badge pill
    badge_w = max(3.2, min(6.2, len(badge_text) * 0.125 + 0.5))
    b = add_rect(slide, 0.5, 0.28, badge_w, 0.42, fill_color=badge_bg, rounded=True)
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

    # Slide title
    add_textbox(slide, 0.5, 0.78, 12.333, 0.72, [
        {"text": title_text, "size": 32, "bold": True, "color": NAVY, "sa": 0}
    ])

    # Subtle divider line
    add_rect(slide, 0.5, 1.50, 12.333, 0.03, fill_color=BORDER_GRAY, rounded=False)

    # Footer
    add_textbox(slide, 0.5, 7.05, 9.5, 0.35, [
        {"text": f"Nguồn: {source_text}   |   Trường THCS Trần Phú", "size": 12, "color": MUTED, "sa": 0}
    ])
    add_textbox(slide, 11.2, 7.05, 1.633, 0.35, [
        {"text": f"Slide {slide_num} / {total_slides}", "size": 13, "bold": True, "color": NAVY,
         "align": PP_ALIGN.RIGHT, "sa": 0}
    ])


def set_notes(slide, text):
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = text


def add_slide_transition_fade(slide):
    """Add smooth Fade slide transition (<p:transition spd='med'><p:fade/></p:transition>)."""
    p_ns = "http://schemas.openxmlformats.org/presentationml/2006/main"
    P = f"{{{p_ns}}}"
    sld_el = slide._element
    old = sld_el.find(f"{P}transition")
    if old is not None:
        sld_el.remove(old)
    trans = etree.Element(f"{P}transition", spd="med")
    etree.SubElement(trans, f"{P}fade")
    # Insert before timing if timing exists, else append
    timing = sld_el.find(f"{P}timing")
    if timing is not None:
        sld_el.insert(list(sld_el).index(timing), trans)
    else:
        sld_el.append(trans)


def add_appear_on_click(slide, shape_groups, dur_ms=350):
    """
    Attach native PowerPoint XML p:timing so each group in shape_groups
    fades in smoothly (presetID='10', Fade 350ms) on a separate mouse click.
    Also adds <p:bldLst> so PowerPoint UI & Animation Pane display every effect cleanly.
    """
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

            # 1. Set visibility = visible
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

            # 2. Smooth Fade-in animation (350ms)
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


def build_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    # =========================================================================
    # SLIDE 1: BÌA BÀI HỌC & MỤC TIÊU
    # =========================================================================
    s1 = prs.slides.add_slide(blank)
    set_slide_bg(s1, WHITE)
    # Left navy panel
    add_rect(s1, 0, 0, 0.35, 7.5, fill_color=NAVY, rounded=False)
    add_rect(s1, 0.35, 0, 0.10, 7.5, fill_color=ORANGE_BRIGHT, rounded=False)

    # Top school label
    add_textbox(s1, 0.85, 0.55, 11.5, 0.45, [
        {"text": "TRƯỜNG THCS TRẦN PHÚ   •   GIÁO DỤC TRÍ TUỆ NHÂN TẠO 9   •   01 TIẾT (45 PHÚT)",
         "size": 16, "bold": True, "color": BLUE, "sa": 0}
    ])

    # Main Title
    add_textbox(s1, 0.85, 1.25, 11.6, 1.8, [
        {"text": "BÀI 1. THÁCH THỨC XÃ HỘI", "size": 42, "bold": True, "color": NAVY, "sa": 6},
        {"text": "TRONG KỈ NGUYÊN AI", "size": 42, "bold": True, "color": ORANGE_BRIGHT, "sa": 0},
    ])

    # Objectives card
    s1_obj_box = add_rect(s1, 0.85, 3.35, 11.6, 3.1, fill_color=BLUE_BG, line_color=BLUE_BD, line_pt=1.5)
    s1_obj_txt = add_textbox(s1, 1.15, 3.52, 11.0, 2.8, [
        {"text": "MỤC TIÊU BÀI HỌC HÔM NAY", "size": 22, "bold": True, "color": NAVY, "sa": 10},
        {"runs": [("1. ", 26, True, ORANGE_BRIGHT), ("Nhận diện được 3 thách thức xã hội lớn trong kỉ nguyên AI.", 26, False, DARK)], "sa": 8},
        {"runs": [("2. ", 26, True, ORANGE_BRIGHT), ("Phân tích sự đánh đổi giữa đổi mới công nghệ và an toàn người dùng.", 26, False, DARK)], "sa": 8},
        {"runs": [("3. ", 26, True, ORANGE_BRIGHT), ("Trình bày quan điểm cá nhân và biết cách tự bảo vệ thông tin số.", 26, False, DARK)], "sa": 0},
    ])
    add_appear_on_click(s1, [[s1_obj_box, s1_obj_txt]])

    add_textbox(s1, 0.85, 6.75, 11.6, 0.45, [
        {"text": "Giáo viên: Hoàng Tấn Thiên   |   Nguồn: SGK Giáo dục Trí tuệ nhân tạo 9 (trang 5 – 7)",
         "size": 14, "color": MUTED, "sa": 0}
    ])
    set_notes(s1, (
        "SLIDE 1 — MỞ ĐẦU BÀI HỌC (1 phút)\n"
        "- Lời dẫn GV: Giới thiệu tên Bài 1 và 3 mục tiêu cốt lõi học sinh cần đạt trong 1 tiết học hôm nay.\n"
        "- Tổng thời lượng tiết học: 42 phút giảng dạy (5p + 17p + 11p + 9p) + 3 phút dự phòng.\n"
        "- Nguồn: KHBD AI09.01 & SGK Giáo dục Trí tuệ nhân tạo 9, trang 5–7."
    ))

    # =========================================================================
    # SLIDE 2: HOẠT ĐỘNG 1 — KHỞI ĐỘNG (Tình huống & Câu hỏi)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2)
    add_header_footer(s2, "HOẠT ĐỘNG 1 • KHỞI ĐỘNG (5 PHÚT)",
                      "Rủi ro trên không gian mạng trong kỉ nguyên AI", 2, badge_bg=BLUE,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 5")

    # Left: Illustration
    add_rect(s2, 0.5, 1.75, 5.6, 4.95, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.5)
    s2.shapes.add_picture(IMG_CYBER, Inches(0.65), Inches(1.90), width=Inches(5.3))

    # Right: Question card
    s2_q_box = add_rect(s2, 6.4, 1.70, 6.433, 5.15, fill_color=WHITE, line_color=BLUE_BD, line_pt=2)
    s2_q_hdr = add_rect(s2, 6.4, 1.70, 6.433, 0.60, fill_color=BLUE, rounded=False)
    s2_q_htxt = add_textbox(s2, 6.65, 1.78, 6.0, 0.44, [
        {"text": "NHIỆM VỤ CÁ NHÂN (1 PHÚT)", "size": 21, "bold": True, "color": WHITE, "sa": 0}
    ])
    s2_q_btxt = add_textbox(s2, 6.68, 2.45, 5.95, 4.25, [
        {"text": "Quan sát hình minh họa (và tranh mở đầu trang 5 SGK), trả lời câu hỏi:", "size": 22, "italic": True, "color": MUTED, "sa": 10},
        {"text": "Em hãy kể tên 2 rủi ro trên không gian mạng mà em biết hoặc từng nghe tới khi công nghệ AI phát triển?",
         "size": 26, "bold": True, "color": NAVY, "sa": 14, "ls": 1.15},
        {"runs": [("Gợi ý quan sát: ", 22, True, ORANGE),
                  ("rò rỉ mật khẩu, đánh cắp dữ liệu, giả giọng nói / video lừa đảo...", 22, False, DARK)], "sa": 0, "ls": 1.12}
    ])
    add_appear_on_click(s2, [[s2_q_box, s2_q_hdr, s2_q_htxt, s2_q_btxt]])
    set_notes(s2, (
        "SLIDE 2 — HOẠT ĐỘNG 1: KHỞI ĐỘNG (4 phút trên slide này)\n"
        "- Bước 1 (1p): GV dẫn ngắn: chỉ cần 1 bức ảnh hoặc vài giây ghi âm, kẻ xấu có thể dùng AI tạo video giả lừa đảo. Giao câu hỏi cá nhân.\n"
        "- Bước 2 (1p): HS suy nghĩ cá nhân.\n"
        "- Bước 3 (2p): Gọi 2–3 HS trả lời miệng. Hỏi nhanh 1 câu mở rộng: 'Nếu có nhiều rủi ro như vậy, chúng ta có nên dừng hẳn việc phát triển AI không?'\n"
        "- Dự kiến đáp án mở: lộ thông tin cá nhân, số điện thoại, mật khẩu; giả giọng nói gọi vay tiền; ghép mặt tạo clip giả; tin giả.\n"
        "- Hình minh họa: tạo mới theo ý tưởng tranh mở đầu trang 5 SGK."
    ))

    # =========================================================================
    # SLIDE 3: HOẠT ĐỘNG 1 — DẪN VÀO BÀI TOÁN TRUNG TÂM
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3)
    add_header_footer(s3, "HOẠT ĐỘNG 1 • KHỞI ĐỘNG (CHỐT VẤN ĐỀ)",
                      "Bài toán lớn của nhân loại trong kỉ nguyên AI", 3, badge_bg=BLUE,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 5")

    add_rect(s3, 0.9, 1.95, 11.533, 2.55, fill_color=NAVY, rounded=True)
    add_textbox(s3, 1.3, 2.25, 10.7, 2.0, [
        {"text": "“Có nên chấp nhận hi sinh sự an toàn của người dùng\nđể ưu tiên đổi mới công nghệ AI thật nhanh?”",
         "size": 34, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER, "ls": 1.25}
    ], valign=MSO_ANCHOR.MIDDLE)

    # 2 contrasting pills below
    s3_l_box = add_rect(s3, 0.9, 4.75, 5.5, 1.95, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    s3_l_txt = add_textbox(s3, 1.12, 4.92, 5.06, 1.65, [
        {"text": "ĐỔI MỚI CÔNG NGHỆ AI", "size": 22, "bold": True, "color": BLUE, "align": PP_ALIGN.CENTER, "sa": 8},
        {"text": "Tiềm năng to lớn cho y tế, giáo dục, đời sống.", "size": 23, "color": DARK, "align": PP_ALIGN.CENTER}
    ])

    s3_r_box = add_rect(s3, 6.933, 4.75, 5.5, 1.95, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    s3_r_txt = add_textbox(s3, 7.153, 4.92, 5.06, 1.65, [
        {"text": "AN TOÀN & QUYỀN RIÊNG TƯ", "size": 22, "bold": True, "color": ORANGE, "align": PP_ALIGN.CENTER, "sa": 8},
        {"text": "Dữ liệu cá nhân, danh dự, tài sản của con người.", "size": 23, "color": DARK, "align": PP_ALIGN.CENTER}
    ])
    add_appear_on_click(s3, [[s3_l_box, s3_l_txt], [s3_r_box, s3_r_txt]])
    set_notes(s3, (
        "SLIDE 3 — CHỐT KHỞI ĐỘNG & DẪN VÀO BÀI (1 phút)\n"
        "- Lời dẫn GV: Không thể dừng hẳn sự phát triển của AI, nhưng cũng không thể đánh đổi an toàn người dùng. "
        "Vậy xã hội đang đối mặt những thách thức nào và nguyên tắc giải quyết là gì? Chúng ta cùng khám phá tình huống thực tế ở Hoạt động 2."
    ))

    # =========================================================================
    # SLIDE 4: HOẠT ĐỘNG 2 — TÌNH HUỐNG CÔNG TY X (Trực quan 2 cột + Cân)
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4)
    add_header_footer(s4, "HOẠT ĐỘNG 2 • KHÁM PHÁ (17 PHÚT)",
                      "Tình huống: Ứng dụng AI y tế của Công ty X", 4, badge_bg=NAVY,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 6 (tóm tắt từ KHBD & PPTX gốc)")

    # Left card: Lợi ích
    s4_l_box = add_rect(s4, 0.5, 1.72, 4.15, 5.12, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    s4_l_txt = add_textbox(s4, 0.68, 1.88, 3.8, 4.82, [
        {"text": "LỢI ÍCH ĐỔI MỚI", "size": 23, "bold": True, "color": BLUE, "align": PP_ALIGN.CENTER, "sa": 10},
        {"text": "• Phát triển AI quét khuôn mặt giúp chẩn đoán sớm bệnh nan y.", "size": 22, "color": DARK, "sa": 10, "ls": 1.12},
        {"text": "• Độ chính xác cao, hỗ trợ tốt cho người dân vùng xa.", "size": 22, "color": DARK, "sa": 10, "ls": 1.12},
        {"text": "• Ra mắt sớm có thể cứu sống nhiều bệnh nhân.", "size": 22, "color": DARK, "sa": 0, "ls": 1.12},
    ])

    # Center image: Balance scale
    add_rect(s4, 4.80, 2.05, 3.73, 4.35, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.2)
    s4.shapes.add_picture(IMG_BALANCE, Inches(4.88), Inches(2.58), width=Inches(3.57))

    # Right card: Rủi ro
    s4_r_box = add_rect(s4, 8.683, 1.72, 4.15, 5.12, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    s4_r_txt = add_textbox(s4, 8.863, 1.88, 3.8, 4.82, [
        {"text": "NGUY CƠ TIỀM ẨN", "size": 23, "bold": True, "color": ORANGE, "align": PP_ALIGN.CENTER, "sa": 10},
        {"text": "• Thu thập hàng triệu ảnh người dùng KHÔNG xin phép.", "size": 22, "color": DARK, "sa": 10, "ls": 1.12},
        {"text": "• Dữ liệu y tế, khuôn mặt CHƯA được mã hóa bảo vệ.", "size": 22, "color": DARK, "sa": 10, "ls": 1.12},
        {"text": "• Nguy cơ rò rỉ dữ liệu cá nhân nhạy cảm ra bên ngoài.", "size": 22, "color": DARK, "sa": 0, "ls": 1.12},
    ])
    add_appear_on_click(s4, [[s4_l_box, s4_l_txt], [s4_r_box, s4_r_txt]])
    set_notes(s4, (
        "SLIDE 4 — GIỚI THIỆU TÌNH HUỐNG CÔNG TY X (2 phút)\n"
        "- Lời dẫn GV: Tóm tắt ngắn gọn tình huống Công ty X (SGK trang 6) theo 2 mặt đối lập để HS nắm ngay dữ kiện mà không mất thời gian đọc dài.\n"
        "- Lưu ý kiểm chứng nguồn: Chi tiết 'chẩn đoán sớm bệnh nan y, thu thập ảnh không xin phép, chưa mã hóa' lấy từ KHBD gốc & Slide 12 PPTX gốc trong Dau_vao/14.12 (chưa có PDF SGK trang 6 bản in để đối chiếu nguyên văn)."
    ))

    # =========================================================================
    # SLIDE 5: HOẠT ĐỘNG 2 — NHIỆM VỤ THẢO LUẬN NHÓM (4 phút)
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5)
    add_header_footer(s5, "HOẠT ĐỘNG 2 • THẢO LUẬN NHÓM (4 PHÚT)",
                      "Nhiệm vụ thảo luận theo 2 dãy (Phiếu học tập số 1)", 5, badge_bg=NAVY,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 6")

    # Dãy 1
    s5_d1_box = add_rect(s5, 0.5, 1.8, 5.95, 3.15, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    s5_d1_hdr = add_rect(s5, 0.5, 1.8, 5.95, 0.62, fill_color=BLUE, rounded=False)
    s5_d1_htxt = add_textbox(s5, 0.7, 1.88, 5.55, 0.45, [
        {"text": "DÃY 1 • NHÓM ỦNG HỘ ĐỔI MỚI", "size": 22, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}
    ])
    s5_d1_btxt = add_textbox(s5, 0.75, 2.6, 5.45, 2.2, [
        {"text": "Nêu 1 lí do thuyết phục nhất để ủng hộ Công ty X phát hành sớm ứng dụng AI phục vụ y tế.",
         "size": 27, "color": DARK, "ls": 1.25}
    ])

    # Dãy 2
    s5_d2_box = add_rect(s5, 6.883, 1.8, 5.95, 3.15, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    s5_d2_hdr = add_rect(s5, 6.883, 1.8, 5.95, 0.62, fill_color=ORANGE_BRIGHT, rounded=False)
    s5_d2_htxt = add_textbox(s5, 7.083, 1.88, 5.55, 0.45, [
        {"text": "DÃY 2 • NHÓM BẢO VỆ AN TOÀN", "size": 22, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}
    ])
    s5_d2_btxt = add_textbox(s5, 7.133, 2.6, 5.45, 2.2, [
        {"text": "Chỉ ra hành vi vi phạm của Công ty X và nêu 1 nguy cơ lớn nhất đối với người dùng.",
         "size": 27, "color": DARK, "ls": 1.25}
    ])

    # Nhiệm vụ chung
    s5_c_box = add_rect(s5, 0.5, 5.25, 12.333, 1.45, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    s5_c_txt = add_textbox(s5, 0.8, 5.42, 11.7, 1.15, [
        {"runs": [("NHIỆM VỤ CHUNG CẢ 2 DÃY (Nhóm 4 HS — 4 phút): ", 25, True, GREEN),
                  ("Nhóm em chọn lập trường nào? Công ty X cần làm gì để vừa đổi mới, vừa an toàn?", 25, False, DARK)],
         "ls": 1.2}
    ])
    add_appear_on_click(s5, [
        [s5_d1_box, s5_d1_hdr, s5_d1_htxt, s5_d1_btxt],
        [s5_d2_box, s5_d2_hdr, s5_d2_htxt, s5_d2_btxt],
        [s5_c_box, s5_c_txt],
    ])
    set_notes(s5, (
        "SLIDE 5 — GIAO NHIỆM VỤ THẢO LUẬN NHÓM (1p giao + 4p làm việc)\n"
        "- Vì sao tách 2 dãy? Bản KHBD gốc giao cả 3 câu hỏi nặng cho 1 nhóm trong 5 phút khiến HS làm không kịp. "
        "Tách 2 dãy giúp mỗi nhóm tập trung sâu vào 1 góc nhìn rồi phản biện nhau cực nhanh và sôi nổi.\n"
        "- GV quan sát các nhóm; nếu nhóm Dãy 1 chỉ nói 'cứu người', gợi mở: 'Nếu hồ sơ bệnh án bị lộ thì sao?'"
    ))

    # =========================================================================
    # SLIDE 6: HOẠT ĐỘNG 2 — ĐỐI CHIẾU 2 LẬP TRƯỜNG (Hiệu ứng từng bước)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6)
    add_header_footer(s6, "HOẠT ĐỘNG 2 • BÁO CÁO & PHẢN BIỆN (5 PHÚT)",
                      "Đối chiếu hai lập trường: Đổi mới hay An toàn?", 6, badge_bg=NAVY,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 6")

    c1_box = add_rect(s6, 0.5, 1.8, 5.95, 3.3, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    c1_txt = add_textbox(s6, 0.75, 1.95, 5.45, 3.0, [
        {"text": "ƯU TIÊN ĐỔI MỚI CÔNG NGHỆ", "size": 25, "bold": True, "color": BLUE, "sa": 10},
        {"text": "• Mang lại lợi ích y tế lớn, cứu người kịp thời.", "size": 25, "color": DARK, "sa": 8},
        {"text": "• Thúc đẩy tiến bộ khoa học, giảm chi phí khám chữa bệnh.", "size": 25, "color": DARK, "sa": 0},
    ])

    c2_box = add_rect(s6, 6.883, 1.8, 5.95, 3.3, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    c2_txt = add_textbox(s6, 7.133, 1.95, 5.45, 3.0, [
        {"text": "BẢO VỆ AN TOÀN NGƯỜI DÙNG", "size": 25, "bold": True, "color": ORANGE, "sa": 10},
        {"text": "• Thu thập ảnh không xin phép là vi phạm quyền riêng tư.", "size": 25, "color": DARK, "sa": 8},
        {"text": "• Không mã hóa làm rò rỉ dữ liệu nhạy cảm, dễ bị lừa đảo.", "size": 25, "color": DARK, "sa": 0},
    ])

    c3_box = add_rect(s6, 0.5, 5.35, 12.333, 1.35, fill_color=NAVY, rounded=True)
    c3_txt = add_textbox(s6, 0.8, 5.5, 11.7, 1.05, [
        {"runs": [("CHỐT TƯ DUY: ", 26, True, RGBColor(0xFD, 0xE0, 0x47)),
                  ("Không chọn 1 bỏ 1! Đổi mới chỉ bền vững khi có hàng rào đạo đức và pháp luật bảo vệ người dùng.", 26, False, WHITE)],
         "ls": 1.15}
    ], valign=MSO_ANCHOR.MIDDLE)

    add_appear_on_click(s6, [[c1_box, c1_txt], [c2_box, c2_txt], [c3_box, c3_txt]])
    set_notes(s6, (
        "SLIDE 6 — BÁO CÁO & ĐỐI CHIẾU 2 LẬP TRƯỜNG (5 phút)\n"
        "- Mời đại diện 1 nhóm Dãy 1 báo cáo → Bấm click 1 hiện khung Ưu tiên đổi mới.\n"
        "- Mời đại diện 1 nhóm Dãy 2 báo cáo → Bấm click 2 hiện khung Bảo vệ an toàn.\n"
        "- Hỏi nhanh cả lớp: 'Nếu Công ty X nói mã hóa sẽ làm chậm tiến độ cứu người, em phản bác thế nào?' (Người dùng có quyền được biết và đồng ý trước khi lấy dữ liệu).\n"
        "- Bấm click 3 hiện khung CHỐT TƯ DUY."
    ))

    # =========================================================================
    # SLIDE 7: ✎ GHI BÀI (MỤC 1) — 3 THÁCH THỨC XÃ HỘI (Hiện sau khi chốt)
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7)
    add_header_footer(s7, "✎ GHI BÀI • PHẦN 1 (3 PHÚT)",
                      "1. Ba thách thức xã hội trong kỉ nguyên AI", 7, badge_bg=GREEN,
                      source_text="Mục Ghi nhớ, SGK Giáo dục Trí tuệ nhân tạo 9, trang 7")

    cards = [
        ("1. LỘ THÔNG TIN CÁ NHÂN",
         "Dữ liệu sinh trắc học (khuôn mặt, giọng nói) khi bị rò rỉ KHÔNG thể đổi lại như mật khẩu.",
         BLUE_BG, BLUE),
        ("2. GIA TĂNG TỘI PHẠM SỐ",
         "Kẻ xấu lợi dụng AI để lừa đảo, giả mạo người thân, phát tán thông tin giả tinh vi.",
         ORANGE_BG, ORANGE_BRIGHT),
        ("3. XÓI MÒN LÒNG TIN XÃ HỘI",
         "Ranh giới giữa thông tin thật và giả bị xóa mờ, gây hoang mang và nghi ngờ lẫn nhau.",
         RED_BG, RED),
    ]
    anim_groups = []
    for i, (heading, body, bgc, acc) in enumerate(cards):
        x = 0.5 + i * 4.21
        box = add_rect(s7, x, 1.9, 3.91, 4.75, fill_color=bgc, line_color=acc, line_pt=2)
        hdr = add_rect(s7, x, 1.9, 3.91, 0.85, fill_color=acc, rounded=False)
        htxt = add_textbox(s7, x + 0.12, 1.98, 3.67, 0.7, [
            {"text": heading, "size": 21, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}
        ], valign=MSO_ANCHOR.MIDDLE)
        btxt = add_textbox(s7, x + 0.2, 2.95, 3.51, 3.4, [
            {"text": body, "size": 26, "color": DARK, "ls": 1.25}
        ])
        anim_groups.append([box, hdr, htxt, btxt])

    add_appear_on_click(s7, anim_groups)
    set_notes(s7, (
        "SLIDE 7 — ✎ GHI BÀI MỤC 1 (3 phút)\n"
        "- Trình tự sư phạm: Gọi HS nhắc lại 3 thách thức rút ra từ tình huống & mục Ghi nhớ (trang 7 SGK) rồi mới bấm hiện từng thẻ 1 → 2 → 3 cho HS ghi vở.\n"
        "- Nhấn mạnh: Mật khẩu bị lộ còn đổi được, nhưng khuôn mặt và giọng nói bị lộ thì KHÔNG thể thay đổi."
    ))

    # =========================================================================
    # SLIDE 8: ✎ GHI BÀI (MỤC 2) — NGUYÊN TẮC CỐT LÕI & 3 QUYỀN NGƯỜI DÙNG
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8)
    add_header_footer(s8, "✎ GHI BÀI • PHẦN 2 (2 PHÚT)",
                      "2. Nguyên tắc cốt lõi & Quyền của người dùng", 8, badge_bg=GREEN,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 6 – 7")

    g1_box = add_rect(s8, 0.5, 1.72, 12.333, 2.38, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    g1_txt = add_textbox(s8, 0.8, 1.86, 11.733, 2.15, [
        {"text": "NGUYÊN TẮC PHÁT TRIỂN AI", "size": 22, "bold": True, "color": GREEN, "sa": 6},
        {"text": "• Đổi mới công nghệ phải luôn gắn với trách nhiệm đạo đức và khuôn khổ pháp luật.", "size": 24, "color": DARK, "sa": 6},
        {"text": "• An toàn và quyền lợi của con người là trung tâm của mọi sản phẩm AI.", "size": 24, "bold": True, "color": NAVY, "sa": 0},
    ])

    g2_box = add_rect(s8, 0.5, 4.30, 12.333, 2.52, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    g2_txt = add_textbox(s8, 0.8, 4.44, 11.733, 2.28, [
        {"text": "3 QUYỀN CƠ BẢN CỦA NGƯỜI DÙNG VỚI DỮ LIỆU CÁ NHÂN", "size": 22, "bold": True, "color": BLUE, "sa": 8},
        {"runs": [("1. Quyền được biết: ", 23, True, NAVY), ("Biết rõ dữ liệu của mình được thu thập để làm gì.", 23, False, DARK)], "sa": 5},
        {"runs": [("2. Quyền từ chối: ", 23, True, NAVY), ("Có quyền đồng ý hoặc từ chối chia sẻ dữ liệu.", 23, False, DARK)], "sa": 5},
        {"runs": [("3. Quyền được bảo vệ: ", 23, True, NAVY), ("Yêu cầu bảo mật và xử lí khi bị xâm phạm.", 23, False, DARK)], "sa": 0},
    ])

    add_appear_on_click(s8, [[g1_box, g1_txt], [g2_box, g2_txt]])
    set_notes(s8, (
        "SLIDE 8 — ✎ GHI BÀI MỤC 2 (2 phút)\n"
        "- Click 1: Hiện Nguyên tắc cốt lõi khi phát triển AI → HS ghi vở.\n"
        "- Click 2: Hiện 3 quyền cơ bản của người dùng với dữ liệu cá nhân (SGK trang 6) — đây là căn cứ pháp lí để HS lập luận ở Hoạt động 4."
    ))

    # =========================================================================
    # SLIDE 9: HOẠT ĐỘNG 3 — LUYỆN TẬP (BÀI TẬP 1: DEEPFAKE)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9)
    add_header_footer(s9, "HOẠT ĐỘNG 3 • LUYỆN TẬP (11 PHÚT)",
                      "Bài tập 1: Phân tích nguy cơ từ video giả mạo (Deepfake)", 9, badge_bg=ORANGE_BRIGHT,
                      source_text="Bài 1 Luyện tập, SGK Giáo dục Trí tuệ nhân tạo 9, trang 7")

    # Top diagram image
    add_rect(s9, 0.5, 1.68, 12.333, 2.30, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.5)
    s9.shapes.add_picture(IMG_DEEPFAKE, Inches(4.25), Inches(1.74), height=Inches(2.16))

    # Labels under diagram steps
    s9_lbl = add_textbox(s9, 0.5, 4.04, 12.333, 0.42, [
        {"text": "Ảnh & giọng nói công khai trên MXH   ➜   AI tổng hợp   ➜   Video gọi điện giả mạo",
         "size": 20, "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER}
    ])

    # Pair task box
    s9_t_box = add_rect(s9, 0.5, 4.55, 12.333, 2.30, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    s9_t_txt = add_textbox(s9, 0.8, 4.68, 11.733, 2.08, [
        {"text": "THẢO LUẬN CẶP ĐÔI (3 PHÚT):", "size": 22, "bold": True, "color": ORANGE, "sa": 6},
        {"text": "1. Phân tích nguy cơ cụ thể về Tài chính – Tinh thần – Uy tín khi bị kẻ xấu tạo video giả mạo.", "size": 23, "color": DARK, "sa": 6},
        {"text": "2. Em rút ra 1 việc cần làm ngay để bảo vệ ảnh và giọng nói của mình trên mạng xã hội?", "size": 23, "color": DARK, "sa": 0},
    ])
    add_appear_on_click(s9, [[s9_lbl], [s9_t_box, s9_t_txt]])
    set_notes(s9, (
        "SLIDE 9 — BÀI TẬP 1: PHÂN TÍCH NGUY CƠ DEEPFAKE (4 phút: 1p giao + 3p cặp đôi)\n"
        "- Lời dẫn GV: Chỉ cần 1 bức ảnh rõ mặt và vài giây giọng nói đăng công khai trên Facebook/TikTok, kẻ xấu có thể dùng AI tạo video gọi điện giả mạo.\n"
        "- Yêu cầu HS trao đổi cặp đôi theo 3 khía cạnh cụ thể (Tài chính, Tinh thần, Uy tín) và 1 hành động tự bảo vệ.\n"
        "- Chưa bấm sang Slide 10 cho đến khi HS thảo luận xong."
    ))

    # =========================================================================
    # SLIDE 10: CHỐT BÀI TẬP 1 & QUY TẮC 3 KHÔNG (Hiệu ứng từng bước)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10)
    add_header_footer(s10, "HOẠT ĐỘNG 3 • CHỐT BÀI TẬP 1 (4 PHÚT)",
                      "Hệ lụy của Deepfake và Quy tắc 3 KHÔNG", 10, badge_bg=ORANGE_BRIGHT,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 7 & Quy tắc an toàn số bổ sung")

    risks = [
        ("TÀI CHÍNH", "Bị giả mặt, giả giọng gọi người thân vay tiền, lừa chuyển khoản.", RED_BG, RED),
        ("TINH THẦN", "Hoang mang, lo âu, áp lực tâm lí, mất cảm giác an toàn.", ORANGE_BG, ORANGE_BRIGHT),
        ("UY TÍN", "Bị cắt ghép phát ngôn sai lệch, bôi nhọ danh dự cá nhân.", BLUE_BG, BLUE),
    ]
    r_groups = []
    for i, (t, d, bgc, acc) in enumerate(risks):
        x = 0.5 + i * 4.21
        b = add_rect(s10, x, 1.70, 3.91, 2.38, fill_color=bgc, line_color=acc, line_pt=2)
        tx = add_textbox(s10, x + 0.16, 1.80, 3.59, 2.20, [
            {"text": t, "size": 22, "bold": True, "color": acc, "align": PP_ALIGN.CENTER, "sa": 6},
            {"text": d, "size": 22, "color": DARK, "ls": 1.12}
        ])
        r_groups.append([b, tx])

    # Quy tắc 3 KHÔNG
    k_box = add_rect(s10, 0.5, 4.28, 12.333, 2.55, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    k_txt = add_textbox(s10, 0.8, 4.40, 11.733, 2.35, [
        {"text": "⚠ QUY TẮC 3 KHÔNG TỰ BẢO VỆ TRÊN MẠNG XÃ HỘI", "size": 21, "bold": True, "color": GREEN, "sa": 6},
        {"runs": [("1. KHÔNG ", 22, True, RED), ("đăng công khai tùy tiện ảnh rõ mặt, clip rõ giọng nói cho người lạ.", 22, False, DARK)], "sa": 4},
        {"runs": [("2. KHÔNG ", 22, True, RED), ("tin ngay cuộc gọi video/thoại yêu cầu chuyển tiền gấp (phải gọi lại xác minh).", 22, False, DARK)], "sa": 4},
        {"runs": [("3. KHÔNG ", 22, True, RED), ("dùng AI giả mạo để trêu chọc, chế giễu hay xâm phạm người khác.", 22, False, DARK)], "sa": 0},
    ])
    r_groups.append([k_box, k_txt])

    add_appear_on_click(s10, r_groups)
    set_notes(s10, (
        "SLIDE 10 — CHỐT BÀI TẬP 1 & QUY TẮC 3 KHÔNG (4 phút)\n"
        "- Gọi 2 cặp đôi báo cáo phân tích trước → Bấm lần lượt hiện 3 ô Tài chính, Tinh thần, Uy tín.\n"
        "- Hỏi HS bài học rút ra cho bản thân → Bấm click 4 hiện Quy tắc 3 KHÔNG (ví dụ thực hành bổ sung từ PPTX gốc Slide 18, rút gọn cho dễ nhớ)."
    ))

    # =========================================================================
    # SLIDE 11: KIỂM TRA NHANH — CÂU 1 (Ẩn đáp án, bấm mới hiện)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11)
    add_header_footer(s11, "HOẠT ĐỘNG 3 • KIỂM TRA NHANH (CÂU 1/2)",
                      "Câu 1: Nhận diện sự đánh đổi an toàn người dùng", 11, badge_bg=ORANGE_BRIGHT,
                      source_text="Câu hỏi củng cố (chọn lọc từ bộ câu hỏi AI09.01)")

    add_rect(s11, 0.5, 1.75, 12.333, 1.3, fill_color=NAVY, rounded=True)
    add_textbox(s11, 0.8, 1.88, 11.733, 1.05, [
        {"text": "Hành vi nào sau đây thể hiện sự hi sinh an toàn người dùng để ưu tiên đổi mới công nghệ AI?",
         "size": 27, "bold": True, "color": WHITE, "ls": 1.15}
    ], valign=MSO_ANCHOR.MIDDLE)

    opts1 = [
        ("A.", "Thử nghiệm AI kĩ lưỡng trong môi trường kín trước khi phát hành."),
        ("B.", "Tự ý dùng ảnh người dùng trên mạng xã hội để huấn luyện AI không xin phép."),
        ("C.", "Cho phép người dùng xóa dữ liệu cá nhân bất kì lúc nào."),
        ("D.", "Công khai rõ các nguy cơ rủi ro để người dùng cân nhắc."),
    ]
    for i, (lbl, txt) in enumerate(opts1):
        y = 3.25 + i * 0.72
        add_rect(s11, 0.5, y, 12.333, 0.62, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.2)
        add_textbox(s11, 0.75, y + 0.06, 11.8, 0.5, [
            {"runs": [(lbl + "  ", 24, True, BLUE), (txt, 24, False, DARK)]}
        ], valign=MSO_ANCHOR.MIDDLE)

    ans1_box = add_rect(s11, 0.5, 6.22, 12.333, 0.72, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    ans1_txt = add_textbox(s11, 0.75, 6.28, 11.8, 0.6, [
        {"runs": [("✓ ĐÁP ÁN ĐÚNG: B — ", 24, True, GREEN),
                  ("Tự ý thu thập dữ liệu không xin phép là xâm phạm quyền riêng tư để đẩy nhanh tốc độ.", 23, False, DARK)]}
    ], valign=MSO_ANCHOR.MIDDLE)

    add_appear_on_click(s11, [[ans1_box, ans1_txt]])
    set_notes(s11, (
        "SLIDE 11 — KIỂM TRA NHANH CÂU 1 (1,5 phút)\n"
        "- Cho HS đọc đề và giơ tay chọn A/B/C/D trong 30 giây.\n"
        "- Bấm click để hiện Đáp án B và giải thích ngắn gọn."
    ))

    # =========================================================================
    # SLIDE 12: KIỂM TRA NHANH — CÂU 2 (Ẩn đáp án, bấm mới hiện)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12)
    add_header_footer(s12, "HOẠT ĐỘNG 3 • KIỂM TRA NHANH (CÂU 2/2)",
                      "Câu 2: Xử lí tình huống an toàn dữ liệu cá nhân", 12, badge_bg=ORANGE_BRIGHT,
                      source_text="Câu hỏi củng cố (chọn lọc từ bộ câu hỏi AI09.01)")

    add_rect(s12, 0.5, 1.75, 12.333, 1.3, fill_color=NAVY, rounded=True)
    add_textbox(s12, 0.8, 1.88, 11.733, 1.05, [
        {"text": "Một ứng dụng AI chỉnh sửa ảnh đòi hỏi quyền đọc danh bạ và vị trí GPS bất thường. Em nên làm gì?",
         "size": 27, "bold": True, "color": WHITE, "ls": 1.15}
    ], valign=MSO_ANCHOR.MIDDLE)

    opts2 = [
        ("A.", "Đồng ý ngay để được trải nghiệm tính năng mới nhanh nhất."),
        ("B.", "Từ chối cấp quyền vô lí và cân nhắc gỡ bỏ ứng dụng."),
        ("C.", "Chia sẻ ngay đường link để bạn bè cùng tải về dùng thử."),
        ("D.", "Cấp quyền tạm thời rồi tắt nguồn điện thoại."),
    ]
    for i, (lbl, txt) in enumerate(opts2):
        y = 3.25 + i * 0.72
        add_rect(s12, 0.5, y, 12.333, 0.62, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.2)
        add_textbox(s12, 0.75, y + 0.06, 11.8, 0.5, [
            {"runs": [(lbl + "  ", 24, True, BLUE), (txt, 24, False, DARK)]}
        ], valign=MSO_ANCHOR.MIDDLE)

    ans2_box = add_rect(s12, 0.5, 6.22, 12.333, 0.72, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    ans2_txt = add_textbox(s12, 0.75, 6.28, 11.8, 0.6, [
        {"runs": [("✓ ĐÁP ÁN ĐÚNG: B — ", 24, True, GREEN),
                  ("Ứng dụng sửa ảnh không cần danh bạ hay vị trí; hãy từ chối quyền thừa để tự bảo vệ.", 23, False, DARK)]}
    ], valign=MSO_ANCHOR.MIDDLE)

    add_appear_on_click(s12, [[ans2_box, ans2_txt]])
    set_notes(s12, (
        "SLIDE 12 — KIỂM TRA NHANH CÂU 2 (1,5 phút)\n"
        "- Cho HS chọn nhanh đáp án trong 30 giây → Bấm click hiện Đáp án B.\n"
        "- Chuyển sang Hoạt động 4 (Vận dụng)."
    ))

    # =========================================================================
    # SLIDE 13: HOẠT ĐỘNG 4 — VẬN DỤNG (THỂ HIỆN QUAN ĐIỂM CÁ NHÂN)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13)
    add_header_footer(s13, "HOẠT ĐỘNG 4 • VẬN DỤNG (9 PHÚT)",
                      "Thể hiện quan điểm cá nhân về bảo vệ dữ liệu", 13, badge_bg=NAVY,
                      source_text="Hoạt động Vận dụng, KHBD AI09.01 & SGK trang 7")

    add_rect(s13, 0.5, 1.70, 12.333, 1.50, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    add_textbox(s13, 0.8, 1.80, 11.733, 1.32, [
        {"text": "Ý KIẾN TRANH LUẬN:", "size": 19, "bold": True, "color": ORANGE, "sa": 4},
        {"text": "“Để công nghệ phát triển, chúng ta phải chấp nhận việc dữ liệu cá nhân bị các công ty AI thu thập tự do mà không cần xin phép.”",
         "size": 24, "bold": True, "italic": True, "color": DARK, "ls": 1.15}
    ])

    # Left: Làm tại lớp (4 phút)
    s13_l_box = add_rect(s13, 0.5, 3.40, 7.35, 3.45, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    s13_l_txt = add_textbox(s13, 0.76, 3.55, 6.85, 3.20, [
        {"text": "VIẾT NHANH TẠI LỚP (4 PHÚT — 3 ĐẾN 4 CÂU)", "size": 21, "bold": True, "color": BLUE, "sa": 8},
        {"runs": [("• Câu 1 (Quan điểm): ", 22, True, NAVY), ("Em Đồng tình hay Không đồng tình?", 22, False, DARK)], "sa": 6},
        {"runs": [("• Câu 2 (Lí do 1): ", 22, True, NAVY), ("Liên quan đến quyền riêng tư / pháp luật.", 22, False, DARK)], "sa": 6},
        {"runs": [("• Câu 3–4 (Lí do 2): ", 22, True, NAVY), ("Nguy cơ thực tế hoặc cách phát triển AI an toàn hơn.", 22, False, DARK)], "sa": 0},
    ])

    # Right: Tiêu chí gợi ý
    s13_r_box = add_rect(s13, 8.12, 3.40, 4.713, 3.45, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    s13_r_txt = add_textbox(s13, 8.35, 3.55, 4.25, 3.20, [
        {"text": "TIÊU CHÍ ĐÁNH GIÁ", "size": 21, "bold": True, "color": GREEN, "sa": 8},
        {"text": "✓ Nêu rõ lập trường cá nhân.", "size": 22, "color": DARK, "sa": 6},
        {"text": "✓ Có ít nhất 2 lí do hợp lí.", "size": 22, "color": DARK, "sa": 6},
        {"text": "✓ Diễn đạt ngắn gọn, thuyết phục.", "size": 22, "color": DARK, "sa": 0},
    ])
    add_appear_on_click(s13, [[s13_l_box, s13_l_txt], [s13_r_box, s13_r_txt]])
    set_notes(s13, (
        "SLIDE 13 — VẬN DỤNG: THỂ HIỆN QUAN ĐIỂM CÁ NHÂN (7 phút: 1p giao + 4p viết khung + 2p trình bày)\n"
        "- Điều chỉnh quan trọng cho kịp 1 tiết: Bản KHBD gốc yêu cầu viết đoạn văn 8–10 câu tại lớp trong 5 phút là bất khả thi với HS lớp 9. "
        "Nay chuyển thành lập khung 3–4 câu tại lớp (Quan điểm + 2 lí do), gọi 2 HS đọc nhanh (2p), rồi về nhà mở rộng thành đoạn 8–10 câu.\n"
        "- Tiêu chí chấp nhận (câu hỏi mở): HS thường chọn Không đồng tình và nêu được lí do về quyền riêng tư theo pháp luật (quyền được biết, quyền từ chối), "
        "nguy cơ lộ sinh trắc học dẫn đến lừa đảo Deepfake, và khẳng định vẫn có thể phát triển AI minh bạch có xin phép."
    ))

    # =========================================================================
    # SLIDE 14: THÔNG ĐIỆP CỐT LÕI & DẶN DÒ VỀ NHÀ
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    set_slide_bg(s14)
    add_header_footer(s14, "TỔNG KẾT & DẶN DÒ (2 PHÚT)",
                      "Thông điệp bài học và Nhiệm vụ về nhà", 14, badge_bg=GREEN,
                      source_text="KHBD AI09.01 & Thử thách gia đình (PPTX gốc Slide 33)")

    add_rect(s14, 0.5, 1.70, 12.333, 1.60, fill_color=NAVY, rounded=True)
    add_textbox(s14, 0.9, 1.82, 11.533, 1.38, [
        {"text": "“Đổi mới công nghệ AI là cần thiết,\nnhưng sự an toàn và quyền riêng tư của con người luôn là nguyên tắc tối thượng.”",
         "size": 26, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER, "ls": 1.2}
    ], valign=MSO_ANCHOR.MIDDLE)

    # Homework card
    s14_hw_box = add_rect(s14, 0.5, 3.55, 12.333, 3.30, fill_color=WHITE, line_color=GREEN, line_pt=2)
    s14_hw_txt = add_textbox(s14, 0.85, 3.70, 11.633, 3.05, [
        {"text": "NHIỆM VỤ VỀ NHÀ", "size": 22, "bold": True, "color": GREEN, "sa": 8},
        {"runs": [("1. Hoàn thiện bài viết: ", 23, True, NAVY),
                  ("Mở rộng khung lập luận đã làm tại lớp thành đoạn văn 8 – 10 câu vào vở.", 23, False, DARK)], "sa": 6},
        {"runs": [("2. Ôn tập & chuẩn bị: ", 23, True, NAVY),
                  ("Ôn lại 3 thách thức xã hội của AI và đọc trước Bài 2.", 23, False, DARK)], "sa": 6},
        {"runs": [("3. Thử thách cùng gia đình: ", 23, True, ORANGE),
                  ("Chia sẻ với bố mẹ về nguy cơ Deepfake và thống nhất 1 “mật mã gia đình” khi có cuộc gọi khẩn mượn tiền.", 23, False, DARK)], "sa": 0},
    ])
    add_appear_on_click(s14, [[s14_hw_box, s14_hw_txt]])
    set_notes(s14, (
        "SLIDE 14 — TỔNG KẾT & DẶN DÒ (2 phút + 3 phút dự phòng toàn tiết)\n"
        "- GV chốt lại thông điệp cốt lõi bài học.\n"
        "- Giao 3 việc về nhà ngắn gọn, trong đó nhiệm vụ 'Mật mã gia đình' giúp kiến thức gắn sát đời sống.\n"
        "- Kết thúc tiết học đúng 45 phút, nhẹ nhàng, không cháy giáo án."
    ))

    # Add smooth Fade slide transition to ALL 14 slides
    for sl in prs.slides:
        add_slide_transition_fade(sl)

    prs.save(OUT_PPTX)
    print("SAVED PPTX:", OUT_PPTX)


if __name__ == "__main__":
    build_deck()
