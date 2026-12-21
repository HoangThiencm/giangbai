# -*- coding: utf-8 -*-
"""
Dung bo 14 slide PowerPoint 16:9 chuan 1 tiet (42 phut day + 3 phut du phong):
Bai 2. AI tac dong den xa hoi — Giao duc Tri tue nhan tao 9
Tuan thu 100% QUY_CHUAN_SOAN_BAI_GIANG_PPT.md:
- Co chu ro net (tieu de 32-42pt, noi dung 22-28pt), khong tran khung
- Hieu ung Fade 350ms (<p:bldLst> day du) + Chuyen slide Fade muot tren 14/14 slide
- Speaker Notes day du cho 14/14 slide
- 3 hinh minh hoa vector sach dep, khong chu rac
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
OUT_PPTX = os.path.join(OUT_DIR, "AI09.02_Bai2_AI_tac_dong_den_xa_hoi_1Tiet.pptx")
ASSET_DIR = r"TROLYTHIEN\TEMP\14.12\bai2\assets"

IMG_DAILY = os.path.join(ASSET_DIR, "ill_b2_01_daily_ai.jpg")
IMG_FIELDS = os.path.join(ASSET_DIR, "ill_b2_02_three_fields.jpg")
IMG_JOBS = os.path.join(ASSET_DIR, "ill_b2_03_job_shift.jpg")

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
            r.font.size = Pt(pspec.get("size", 24))
            r.font.bold = pspec.get("bold", False)
            r.font.color.rgb = pspec.get("color", DARK)
            r.font.italic = pspec.get("italic", False)
    return tb


def add_header_footer(slide, badge_text, title_text, slide_num, total_slides=14,
                      badge_bg=NAVY, source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 9 – 10"):
    add_rect(slide, 0, 0, 13.333, 0.12, fill_color=badge_bg, rounded=False)
    badge_w = max(3.2, min(6.4, len(badge_text) * 0.125 + 0.5))
    b = add_rect(slide, 0.5, 0.26, badge_w, 0.42, fill_color=badge_bg, rounded=True)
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

    add_textbox(slide, 0.5, 0.74, 12.333, 0.70, [
        {"text": title_text, "size": 31, "bold": True, "color": NAVY, "sa": 0}
    ])
    add_rect(slide, 0.5, 1.46, 12.333, 0.03, fill_color=BORDER_GRAY, rounded=False)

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
    add_rect(s1, 0, 0, 0.35, 7.5, fill_color=NAVY, rounded=False)
    add_rect(s1, 0.35, 0, 0.10, 7.5, fill_color=GREEN, rounded=False)

    add_textbox(s1, 0.85, 0.55, 11.5, 0.45, [
        {"text": "TRƯỜNG THCS TRẦN PHÚ   •   GIÁO DỤC TRÍ TUỆ NHÂN TẠO 9   •   01 TIẾT (45 PHÚT)",
         "size": 16, "bold": True, "color": BLUE, "sa": 0}
    ])
    add_textbox(s1, 0.85, 1.25, 11.6, 1.75, [
        {"text": "BÀI 2. AI TÁC ĐỘNG ĐẾN XÃ HỘI", "size": 42, "bold": True, "color": NAVY, "sa": 8},
        {"text": "Ứng dụng thực tiễn • Chuyển dịch nghề nghiệp • Năng lực tương lai", "size": 24, "bold": True, "color": GREEN, "sa": 0},
    ])

    s1_box = add_rect(s1, 0.85, 3.20, 11.6, 3.35, fill_color=BLUE_BG, line_color=BLUE_BD, line_pt=1.5)
    s1_txt = add_textbox(s1, 1.15, 3.34, 11.0, 3.08, [
        {"text": "MỤC TIÊU BÀI HỌC HÔM NAY", "size": 21, "bold": True, "color": NAVY, "sa": 8},
        {"runs": [("1. ", 23, True, GREEN), ("Nêu được dẫn chứng ứng dụng AI trong Y tế, Nông nghiệp và Giao thông đô thị.", 23, False, DARK)], "sa": 6},
        {"runs": [("2. ", 23, True, GREEN), ("Phân tích sự chuyển dịch thị trường lao động và lí do AI tác động lớn đến xã hội.", 23, False, DARK)], "sa": 6},
        {"runs": [("3. ", 23, True, GREEN), ("Đề xuất năng lực đặc thù con người cần rèn luyện để thích ứng thời đại AI.", 23, False, DARK)], "sa": 0},
    ])
    add_fade_on_click(s1, [[s1_box, s1_txt]])

    add_textbox(s1, 0.85, 6.75, 11.6, 0.45, [
        {"text": "Giáo viên: Hoàng Tấn Thiên   |   Nguồn: SGK Giáo dục Trí tuệ nhân tạo 9 (trang 9 – 10)",
         "size": 14, "color": MUTED, "sa": 0}
    ])
    set_notes(s1, (
        "SLIDE 1 — MỞ ĐẦU BÀI HỌC (1 phút)\n"
        "- Click 1: Hiện khung Mục tiêu bài học khi GV giới thiệu.\n"
        "- Tổng thời lượng tiết học: 42 phút giảng dạy (4p + 10p + 11p + 10p + 7p) + 3 phút dự phòng."
    ))

    # =========================================================================
    # SLIDE 2: HOẠT ĐỘNG 1 — KHỞI ĐỘNG (3 phút)
    # =========================================================================
    s2 = prs.slides.add_slide(blank)
    set_slide_bg(s2)
    add_header_footer(s2, "HOẠT ĐỘNG 1 • KHỞI ĐỘNG (3 PHÚT)",
                      "AI đang hiện diện quanh ta mỗi ngày như thế nào?", 2, badge_bg=BLUE,
                      source_text="Liên hệ thực tế đời sống & PPTX gốc Slide 2")

    add_rect(s2, 0.5, 1.68, 12.333, 2.55, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.5)
    s2.shapes.add_picture(IMG_DAILY, Inches(3.85), Inches(1.76), height=Inches(2.38))

    s2_lbl = add_textbox(s2, 0.5, 4.30, 12.333, 0.42, [
        {"text": "Mở khóa khuôn mặt (FaceID)    •    Gợi ý mạng xã hội    •    Bản đồ số dẫn đường",
         "size": 21, "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER}
    ])

    s2_q_box = add_rect(s2, 0.5, 4.82, 12.333, 2.02, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    s2_q_txt = add_textbox(s2, 0.8, 4.96, 11.733, 1.78, [
        {"text": "CÂU HỎI KHỞI ĐỘNG (1 PHÚT):", "size": 21, "bold": True, "color": BLUE, "sa": 6},
        {"text": "Hãy kể tên 1 ứng dụng AI mà em hoặc gia đình đang dùng hằng ngày và cho biết nó giúp ích điều gì?",
         "size": 26, "bold": True, "color": DARK, "ls": 1.15}
    ])
    add_fade_on_click(s2, [[s2_lbl], [s2_q_box, s2_q_txt]])
    set_notes(s2, (
        "SLIDE 2 — KHỞI ĐỘNG (3 phút)\n"
        "- HS quan sát 3 hình minh họa quen thuộc → Click 1 hiện tên 3 ứng dụng → Click 2 hiện Câu hỏi khởi động.\n"
        "- Gọi nhanh 2 HS chia sẻ (1p) → Dẫn vào Hoạt động 2: AI đang thay đổi sâu rộng Y tế, Nông nghiệp và Giao thông như thế nào?"
    ))

    # =========================================================================
    # SLIDE 3: HOẠT ĐỘNG 2 — KHÁM PHÁ 3 LĨNH VỰC (Nhiệm vụ cặp đôi)
    # =========================================================================
    s3 = prs.slides.add_slide(blank)
    set_slide_bg(s3)
    add_header_footer(s3, "HOẠT ĐỘNG 2 • KHÁM PHÁ 1 (10 PHÚT)",
                      "Ứng dụng AI trong Y tế, Nông nghiệp và Giao thông đô thị", 3, badge_bg=NAVY,
                      source_text="Mục Khám phá, SGK Giáo dục Trí tuệ nhân tạo 9, trang 9")

    add_rect(s3, 0.5, 1.68, 12.333, 2.55, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.5)
    s3.shapes.add_picture(IMG_FIELDS, Inches(3.85), Inches(1.76), height=Inches(2.38))

    s3_lbl = add_textbox(s3, 0.5, 4.30, 12.333, 0.42, [
        {"text": "Y TẾ (Chẩn đoán hình ảnh)     •     NÔNG NGHIỆP (Drone AI)     •     GIAO THÔNG (Camera AI)",
         "size": 20, "bold": True, "color": NAVY, "align": PP_ALIGN.CENTER}
    ])

    s3_t_box = add_rect(s3, 0.5, 4.74, 12.333, 2.15, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    s3_t_txt = add_textbox(s3, 0.8, 4.86, 11.733, 1.92, [
        {"text": "THẢO LUẬN CẶP ĐÔI (3 PHÚT — ĐỌC SGK TRANG 9):", "size": 20, "bold": True, "color": ORANGE, "sa": 5},
        {"text": "1. Chỉ ra ít nhất 1 ứng dụng cụ thể của AI trong mỗi lĩnh vực: Y tế, Nông nghiệp, Giao thông.", "size": 22, "color": DARK, "sa": 5},
        {"text": "2. Việc ứng dụng AI mang lại lợi ích nổi bật gì cho con người trong từng lĩnh vực đó?", "size": 22, "color": DARK, "sa": 0},
    ])
    add_fade_on_click(s3, [[s3_lbl], [s3_t_box, s3_t_txt]])
    set_notes(s3, (
        "SLIDE 3 — GIAO NHIỆM VỤ KHÁM PHÁ 3 LĨNH VỰC (4 phút: 1p giao + 3p cặp đôi)\n"
        "- HS nhìn hình → Click 1 hiện 3 lĩnh vực → Click 2 hiện nhiệm vụ cặp đôi.\n"
        "- GV nhắc HS chú ý các từ khóa trang 9 SGK: phim X-quang, thiết bị bay không người lái (Drone), camera AI giao thông."
    ))

    # =========================================================================
    # SLIDE 4: CHỐT 3 LĨNH VỰC & ĐIỂM CHUNG CỦA AI
    # =========================================================================
    s4 = prs.slides.add_slide(blank)
    set_slide_bg(s4)
    add_header_footer(s4, "HOẠT ĐỘNG 2 • BÁO CÁO & PHÂN TÍCH (3 PHÚT)",
                      "Lợi ích nổi bật và điểm chung của AI trong đời sống", 4, badge_bg=NAVY,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 9")

    cols = [
        ("Y TẾ", "Quét phim X-quang, phát hiện sớm nốt mờ ung thư chính xác, hỗ trợ bác sĩ kịp thời.", BLUE_BG, BLUE),
        ("NÔNG NGHIỆP", "Drone camera AI phát hiện sâu bệnh, phun thuốc đúng vị trí, giảm hóa chất.", GREEN_BG, GREEN),
        ("GIAO THÔNG", "Camera AI điều tiết đèn theo thời gian thực, hỗ trợ phanh khẩn cấp an toàn.", ORANGE_BG, ORANGE_BRIGHT),
    ]
    grps4 = []
    for i, (h, b, bgc, acc) in enumerate(cols):
        x = 0.5 + i * 4.21
        bx = add_rect(s4, x, 1.70, 3.91, 3.15, fill_color=bgc, line_color=acc, line_pt=2)
        hd = add_rect(s4, x, 1.70, 3.91, 0.65, fill_color=acc, rounded=False)
        ht = add_textbox(s4, x + 0.1, 1.76, 3.71, 0.52, [
            {"text": h, "size": 22, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}
        ], valign=MSO_ANCHOR.MIDDLE)
        bt = add_textbox(s4, x + 0.16, 2.48, 3.59, 2.25, [
            {"text": b, "size": 22, "color": DARK, "ls": 1.18}
        ])
        grps4.append([bx, hd, ht, bt])

    c4_box = add_rect(s4, 0.5, 5.10, 12.333, 1.70, fill_color=NAVY, rounded=True)
    c4_txt = add_textbox(s4, 0.8, 5.24, 11.733, 1.42, [
        {"runs": [("ĐIỂM CHUNG VƯỢT TRỘI CỦA AI: ", 23, True, RGBColor(0xFD, 0xE0, 0x47)),
                  ("Xử lí lượng dữ liệu lớn cực nhanh, hoạt động liên tục 24/7 và đạt độ chính xác cao, giúp tối ưu hóa công việc cho con người.", 23, False, WHITE)],
         "ls": 1.2}
    ], valign=MSO_ANCHOR.MIDDLE)
    grps4.append([c4_box, c4_txt])

    add_fade_on_click(s4, grps4)
    set_notes(s4, (
        "SLIDE 4 — BÁO CÁO & CHỐT ĐIỂM CHUNG (3 phút)\n"
        "- Gọi 2–3 cặp đôi báo cáo lần lượt Y tế → Click 1; Nông nghiệp → Click 2; Giao thông → Click 3.\n"
        "- Hỏi mở rộng: 'Điểm chung nào giúp AI làm việc hiệu quả hơn con người ở cả 3 lĩnh vực?' → HS trả lời → Click 4 hiện thanh ĐIỂM CHUNG."
    ))

    # =========================================================================
    # SLIDE 5: ✎ GHI BÀI (PHẦN 1) — ỨNG DỤNG AI TRONG ĐỜI SỐNG
    # =========================================================================
    s5 = prs.slides.add_slide(blank)
    set_slide_bg(s5)
    add_header_footer(s5, "✎ GHI BÀI • PHẦN 1 (3 PHÚT)",
                      "1. Ứng dụng của AI trong các lĩnh vực đời sống", 5, badge_bg=GREEN,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 9")

    items5 = [
        ("• Y tế: ", "Quét phim X-quang, phát hiện sớm nốt mờ ung thư nhanh và chính xác, hỗ trợ bác sĩ chẩn đoán.", BLUE_BG, BLUE),
        ("• Nông nghiệp: ", "Drone camera AI phát hiện sâu bệnh, phun thuốc đúng vị trí, giảm lượng thuốc bảo vệ thực vật.", GREEN_BG, GREEN),
        ("• Giao thông đô thị: ", "Camera AI điều khiển đèn giao thông theo thời gian thực; hỗ trợ phanh khẩn cấp, lái xe an toàn.", ORANGE_BG, ORANGE_BRIGHT),
    ]
    grps5 = []
    for i, (lead, body, bgc, acc) in enumerate(items5):
        y = 1.75 + i * 1.68
        bx = add_rect(s5, 0.5, y, 12.333, 1.48, fill_color=bgc, line_color=acc, line_pt=2)
        tx = add_textbox(s5, 0.8, y + 0.14, 11.733, 1.22, [
            {"runs": [(lead, 25, True, acc), (body, 25, False, DARK)], "ls": 1.18}
        ], valign=MSO_ANCHOR.MIDDLE)
        grps5.append([bx, tx])

    add_fade_on_click(s5, grps5)
    set_notes(s5, (
        "SLIDE 5 — ✎ GHI BÀI PHẦN 1 (3 phút)\n"
        "- Bấm lần lượt Click 1 → 2 → 3 để HS ghi tóm tắt 3 ý chính vào vở."
    ))

    # =========================================================================
    # SLIDE 6: HOẠT ĐỘNG 3 — CHUYỂN DỊCH THỊ TRƯỜNG LAO ĐỘNG (Nhiệm vụ 2 dãy)
    # =========================================================================
    s6 = prs.slides.add_slide(blank)
    set_slide_bg(s6)
    add_header_footer(s6, "HOẠT ĐỘNG 3 • KHÁM PHÁ 2 (11 PHÚT)",
                      "Sự chuyển dịch thị trường lao động do AI", 6, badge_bg=NAVY,
                      source_text="Mục Thị trường lao động, SGK Giáo dục Trí tuệ nhân tạo 9, trang 10")

    add_rect(s6, 0.5, 1.66, 12.333, 2.35, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.5)
    s6.shapes.add_picture(IMG_JOBS, Inches(4.05), Inches(1.73), height=Inches(2.20))

    s6_d1_box = add_rect(s6, 0.5, 4.18, 5.95, 2.68, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    s6_d1_txt = add_textbox(s6, 0.72, 4.30, 5.52, 2.45, [
        {"text": "DÃY 1 • CÔNG VIỆC THU HẸP / THAY THẾ", "size": 19, "bold": True, "color": ORANGE, "sa": 8},
        {"text": "Đọc SGK trang 10 (3 phút): Liệt kê 3 công việc lặp lại, thủ công mà AI đang đảm nhiệm thay con người.", "size": 22, "color": DARK, "ls": 1.15}
    ])

    s6_d2_box = add_rect(s6, 6.883, 4.18, 5.95, 2.68, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    s6_d2_txt = add_textbox(s6, 7.103, 4.30, 5.52, 2.45, [
        {"text": "DÃY 2 • NGÀNH NGHỀ MỚI PHÁT TRIỂN", "size": 19, "bold": True, "color": BLUE, "sa": 8},
        {"text": "Đọc SGK trang 10 (3 phút): Liệt kê 3 ngành nghề kỹ năng số mới đòi hỏi tư duy sáng tạo và công nghệ.", "size": 22, "color": DARK, "ls": 1.15}
    ])
    add_fade_on_click(s6, [[s6_d1_box, s6_d1_txt], [s6_d2_box, s6_d2_txt]])
    set_notes(s6, (
        "SLIDE 6 — GIAO NHIỆM VỤ CHUYỂN DỊCH LAO ĐỘNG (5 phút: 2p giao + 3p nhóm làm Phiếu học tập số 1)\n"
        "- Click 1 hiện nhiệm vụ Dãy 1; Click 2 hiện nhiệm vụ Dãy 2.\n"
        "- GV lưu ý HS phân biệt rõ giữa 'lập trình AI' và 'quản trị hệ thống thông minh' theo sơ đồ trang 10 SGK."
    ))

    # =========================================================================
    # SLIDE 7: ĐỐI CHIẾU 2 NHÓM CÔNG VIỆC & CÂU HỎI TƯ DUY
    # =========================================================================
    s7 = prs.slides.add_slide(blank)
    set_slide_bg(s7)
    add_header_footer(s7, "HOẠT ĐỘNG 3 • BÁO CÁO & ĐỐI CHIẾU (3 PHÚT)",
                      "So sánh: Việc làm bị thay thế vs. Ngành nghề mới mở ra", 7, badge_bg=NAVY,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 10")

    c7_1_box = add_rect(s7, 0.5, 1.72, 5.95, 3.25, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    c7_1_txt = add_textbox(s7, 0.75, 1.86, 5.45, 3.0, [
        {"text": "CÔNG VIỆC BỊ THU HẸP / THAY THẾ", "size": 21, "bold": True, "color": ORANGE, "sa": 8},
        {"text": "• Công việc thủ công, lặp đi lặp lại theo quy trình cố định.", "size": 22, "color": DARK, "sa": 6},
        {"text": "• Nhập liệu, xử lí giấy tờ đơn giản.", "size": 22, "color": DARK, "sa": 6},
        {"text": "• Dịch thuật thô, bán hàng cơ bản.", "size": 22, "color": DARK, "sa": 0},
    ])

    c7_2_box = add_rect(s7, 6.883, 1.72, 5.95, 3.25, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    c7_2_txt = add_textbox(s7, 7.133, 1.86, 5.45, 3.0, [
        {"text": "NGÀNH NGHỀ KỸ NĂNG SỐ MỚI", "size": 21, "bold": True, "color": BLUE, "sa": 8},
        {"text": "• Huấn luyện dữ liệu AI, Lập trình AI.", "size": 22, "color": DARK, "sa": 6},
        {"text": "• Phân tích dữ liệu (Data Analytics).", "size": 22, "color": DARK, "sa": 6},
        {"text": "• Thiết kế nội dung số, Quản trị & vận hành hệ thống thông minh.", "size": 22, "color": DARK, "sa": 0},
    ])

    c7_3_box = add_rect(s7, 0.5, 5.18, 12.333, 1.65, fill_color=NAVY, rounded=True)
    c7_3_txt = add_textbox(s7, 0.8, 5.30, 11.733, 1.42, [
        {"runs": [("CHỐT TƯ DUY: ", 23, True, RGBColor(0xFD, 0xE0, 0x47)),
                  ("AI giỏi việc lặp lại có quy tắc cố định; con người chiếm ưu thế ở tư duy logic cao, sáng tạo và ra quyết định linh hoạt.", 23, False, WHITE)],
         "ls": 1.18}
    ], valign=MSO_ANCHOR.MIDDLE)

    add_fade_on_click(s7, [[c7_1_box, c7_1_txt], [c7_2_box, c7_2_txt], [c7_3_box, c7_3_txt]])
    set_notes(s7, (
        "SLIDE 7 — BÁO CÁO & ĐỐI CHIẾU LAO ĐỘNG (3 phút)\n"
        "- Mời đại diện Dãy 1 báo cáo → Click 1; đại diện Dãy 2 báo cáo → Click 2.\n"
        "- Hỏi cả lớp: 'Tại sao AI dễ thay thế nhập liệu, dịch thô nhưng khó thay thế quản trị hệ thống hay thiết kế sáng tạo?' → HS trả lời → Click 3 hiện CHỐT TƯ DUY."
    ))

    # =========================================================================
    # SLIDE 8: ✎ GHI BÀI (PHẦN 2) — CHUYỂN DỊCH LAO ĐỘNG & TÁC ĐỘNG LỚN CỦA AI
    # =========================================================================
    s8 = prs.slides.add_slide(blank)
    set_slide_bg(s8)
    add_header_footer(s8, "✎ GHI BÀI • PHẦN 2 (3 PHÚT)",
                      "2. Chuyển dịch lao động & Lí do AI tác động lớn đến xã hội", 8, badge_bg=GREEN,
                      source_text="Mục Thị trường lao động & AI Ghi nhớ, SGK trang 10")

    g8_1_box = add_rect(s8, 0.5, 1.72, 12.333, 2.38, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    g8_1_txt = add_textbox(s8, 0.8, 1.86, 11.733, 2.15, [
        {"text": "CHUYỂN DỊCH THỊ TRƯỜNG LAO ĐỘNG", "size": 21, "bold": True, "color": GREEN, "sa": 6},
        {"runs": [("• Thu hẹp / thay thế: ", 23, True, ORANGE), ("Các công việc thủ công, lặp lại, xử lí giấy tờ, dịch thô, bán hàng đơn giản.", 23, False, DARK)], "sa": 6},
        {"runs": [("• Mở ra ngành nghề mới: ", 23, True, BLUE), ("Huấn luyện dữ liệu AI, lập trình AI, phân tích dữ liệu, thiết kế nội dung số, quản trị hệ thống thông minh.", 23, False, DARK)], "sa": 0},
    ])

    g8_2_box = add_rect(s8, 0.5, 4.32, 12.333, 2.50, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    g8_2_txt = add_textbox(s8, 0.8, 4.46, 11.733, 2.25, [
        {"text": "2 LÍ DO CỐT LÕI AI TÁC ĐỘNG LỚN ĐẾN XÃ HỘI (MỤC GHI NHỚ)", "size": 21, "bold": True, "color": BLUE, "sa": 8},
        {"runs": [("1. Thay đổi phương thức lao động, sản xuất: ", 23, True, NAVY), ("Tự động hóa và nâng cao vượt bậc năng suất, chất lượng.", 23, False, DARK)], "sa": 6},
        {"runs": [("2. Hỗ trợ giải quyết các bài toán toàn cầu: ", 23, True, NAVY), ("Y tế, bảo vệ môi trường, phát triển đô thị thông minh.", 23, False, DARK)], "sa": 0},
    ])

    add_fade_on_click(s8, [[g8_1_box, g8_1_txt], [g8_2_box, g8_2_txt]])
    set_notes(s8, (
        "SLIDE 8 — ✎ GHI BÀI PHẦN 2 (3 phút)\n"
        "- Click 1: Hiện nội dung Chuyển dịch thị trường lao động → HS ghi vở.\n"
        "- Click 2: Hiện 2 lí do cốt lõi giải thích vì sao AI tác động lớn đến xã hội (từ mục AI Ghi nhớ trang 10 SGK)."
    ))

    # =========================================================================
    # SLIDE 9: HOẠT ĐỘNG 4 — LUYỆN TẬP 1 (BẢO VỆ MÔI TRƯỜNG)
    # =========================================================================
    s9 = prs.slides.add_slide(blank)
    set_slide_bg(s9)
    add_header_footer(s9, "HOẠT ĐỘNG 4 • LUYỆN TẬP (10 PHÚT)",
                      "Luyện tập 1: AI hỗ trợ bảo vệ môi trường và tài nguyên", 9, badge_bg=ORANGE_BRIGHT,
                      source_text="Luyện tập 1, SGK Giáo dục Trí tuệ nhân tạo 9, trang 10")

    add_rect(s9, 0.5, 1.85, 12.333, 2.35, fill_color=NAVY, rounded=True)
    add_textbox(s9, 0.9, 2.05, 11.533, 1.95, [
        {"text": "NHIỆM VỤ CÁ NHÂN (3 PHÚT — LUYỆN TẬP 1, TRANG 10 SGK):", "size": 20, "bold": True, "color": RGBColor(0xFD, 0xE0, 0x47), "sa": 10},
        {"text": "“Hãy nêu 2 dẫn chứng cụ thể chứng minh rằng việc ứng dụng AI giúp con người bảo vệ tài nguyên thiên nhiên và môi trường sống.”",
         "size": 27, "bold": True, "color": WHITE, "ls": 1.22}
    ], valign=MSO_ANCHOR.MIDDLE)

    s9_hint_box = add_rect(s9, 0.5, 4.42, 12.333, 2.42, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    s9_hint_txt = add_textbox(s9, 0.85, 4.56, 11.633, 2.15, [
        {"text": "GỢI Ý LIÊN HỆ TỪ HOẠT ĐỘNG 2:", "size": 21, "bold": True, "color": GREEN, "sa": 6},
        {"text": "• Trong Nông nghiệp: Drone AI phun thuốc chính xác giúp giảm chất gì ngấm xuống đất, nước?", "size": 22, "color": DARK, "sa": 6},
        {"text": "• Trong Giao thông & Đô thị: Camera AI giảm ùn tắc giúp giảm lượng khí gì thải ra không khí?", "size": 22, "color": DARK, "sa": 0},
    ])
    add_fade_on_click(s9, [[s9_hint_box, s9_hint_txt]])
    set_notes(s9, (
        "SLIDE 9 — GIAO BÀI TẬP LUYỆN TẬP 1 (4 phút: 1p giao + 3p cá nhân viết vở)\n"
        "- Câu hỏi hiện ngay để HS đọc; nếu HS lúng túng, GV bấm Click 1 hiện khung Gợi ý liên hệ."
    ))

    # =========================================================================
    # SLIDE 10: CHỐT ĐÁP ÁN LUYỆN TẬP 1 (3 dẫn chứng bảo vệ môi trường)
    # =========================================================================
    s10 = prs.slides.add_slide(blank)
    set_slide_bg(s10)
    add_header_footer(s10, "HOẠT ĐỘNG 4 • CHỐT LUYỆN TẬP 1 (3 PHÚT)",
                      "Dẫn chứng tiêu biểu: AI bảo vệ tài nguyên & môi trường", 10, badge_bg=ORANGE_BRIGHT,
                      source_text="SGK Giáo dục Trí tuệ nhân tạo 9, trang 10")

    evidences = [
        ("1. NÔNG NGHIỆP XANH", "Drone AI phun thuốc trừ sâu chính xác đúng điểm sâu bệnh → giảm hóa chất ngấm vào đất và nguồn nước.", GREEN_BG, GREEN),
        ("2. GIAO THÔNG SẠCH", "Camera AI điều phối đèn tín hiệu thông minh → giảm ùn tắc → giảm khí thải gây ô nhiễm không khí.", BLUE_BG, BLUE),
        ("3. ĐÔ THỊ TIẾT KIỆM", "AI quản lí năng lượng thông minh trong các tòa nhà, đô thị xanh → tiết kiệm điện, nước hiệu quả.", ORANGE_BG, ORANGE_BRIGHT),
    ]
    grps10 = []
    for i, (h, b, bgc, acc) in enumerate(evidences):
        x = 0.5 + i * 4.21
        bx = add_rect(s10, x, 1.85, 3.91, 4.75, fill_color=bgc, line_color=acc, line_pt=2)
        hd = add_rect(s10, x, 1.85, 3.91, 0.78, fill_color=acc, rounded=False)
        ht = add_textbox(s10, x + 0.1, 1.92, 3.71, 0.64, [
            {"text": h, "size": 21, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER}
        ], valign=MSO_ANCHOR.MIDDLE)
        bt = add_textbox(s10, x + 0.18, 2.82, 3.55, 3.55, [
            {"text": b, "size": 24, "color": DARK, "ls": 1.25}
        ])
        grps10.append([bx, hd, ht, bt])

    add_fade_on_click(s10, grps10)
    set_notes(s10, (
        "SLIDE 10 — CHỐT ĐÁP ÁN LUYỆN TẬP 1 (3 phút)\n"
        "- Gọi 2–3 HS nêu dẫn chứng của mình trước → Bấm lần lượt Click 1, 2, 3 để hiện 3 thẻ dẫn chứng chuẩn."
    ))

    # =========================================================================
    # SLIDE 11: KIỂM TRA NHANH — CÂU 1 (Y TẾ)
    # =========================================================================
    s11 = prs.slides.add_slide(blank)
    set_slide_bg(s11)
    add_header_footer(s11, "HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 1/2)",
                      "Câu 1: Tác động tích cực của AI trong lĩnh vực Y tế", 11, badge_bg=ORANGE_BRIGHT,
                      source_text="Câu hỏi củng cố (chọn lọc từ PPTX gốc Slide 23)")

    add_rect(s11, 0.5, 1.72, 12.333, 1.25, fill_color=NAVY, rounded=True)
    add_textbox(s11, 0.8, 1.84, 11.733, 1.02, [
        {"text": "Đâu là dẫn chứng tiêu biểu cho thấy tác động tích cực của AI trong lĩnh vực y tế?",
         "size": 26, "bold": True, "color": WHITE, "ls": 1.15}
    ], valign=MSO_ANCHOR.MIDDLE)

    opts1 = [
        ("A.", "AI thay thế hoàn toàn bác sĩ trong mọi ca phẫu thuật phức tạp."),
        ("B.", "AI tự chế tạo và kê đơn tất cả các loại thuốc không cần kiểm định."),
        ("C.", "AI hỗ trợ phân tích nhanh phim X-quang/CT, phát hiện sớm mầm bệnh."),
        ("D.", "AI giúp bệnh viện hoạt động không cần bất kì nhân viên y tế nào."),
    ]
    for i, (lbl, txt) in enumerate(opts1):
        y = 3.18 + i * 0.72
        add_rect(s11, 0.5, y, 12.333, 0.62, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.2)
        add_textbox(s11, 0.75, y + 0.05, 11.8, 0.52, [
            {"runs": [(lbl + "  ", 23, True, BLUE), (txt, 23, False, DARK)]}
        ], valign=MSO_ANCHOR.MIDDLE)

    ans1_box = add_rect(s11, 0.5, 6.18, 12.333, 0.74, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    ans1_txt = add_textbox(s11, 0.75, 6.24, 11.8, 0.62, [
        {"runs": [("✓ ĐÁP ÁN ĐÚNG: C — ", 23, True, GREEN),
                  ("AI là công cụ trợ lí đắc lực giúp bác sĩ chẩn đoán sớm, không thay thế hoàn toàn con người.", 22, False, DARK)]}
    ], valign=MSO_ANCHOR.MIDDLE)
    add_fade_on_click(s11, [[ans1_box, ans1_txt]])
    set_notes(s11, (
        "SLIDE 11 — KIỂM TRA NHANH CÂU 1 (1,5 phút)\n"
        "- HS đọc và giơ tay chọn đáp án A/B/C/D trong 30 giây → Bấm Click 1 hiện Đáp án C."
    ))

    # =========================================================================
    # SLIDE 12: KIỂM TRA NHANH — CÂU 2 (THỊ TRƯỜNG LAO ĐỘNG)
    # =========================================================================
    s12 = prs.slides.add_slide(blank)
    set_slide_bg(s12)
    add_header_footer(s12, "HOẠT ĐỘNG 4 • KIỂM TRA NHANH (CÂU 2/2)",
                      "Câu 2: Nhóm công việc dễ bị AI thay thế nhất", 12, badge_bg=ORANGE_BRIGHT,
                      source_text="Câu hỏi củng cố (chọn lọc từ PPTX gốc Slide 25)")

    add_rect(s12, 0.5, 1.72, 12.333, 1.25, fill_color=NAVY, rounded=True)
    add_textbox(s12, 0.8, 1.84, 11.733, 1.02, [
        {"text": "Trước tác động của AI đối với thị trường lao động, nhóm công việc nào có nguy cơ cao bị thay thế nhất?",
         "size": 26, "bold": True, "color": WHITE, "ls": 1.15}
    ], valign=MSO_ANCHOR.MIDDLE)

    opts2 = [
        ("A.", "Các công việc đòi hỏi sáng tạo nghệ thuật độc bản và đồng cảm sâu sắc."),
        ("B.", "Các công việc lặp lại đơn giản, theo quy trình cố định như nhập liệu, dịch thô."),
        ("C.", "Các ngành nghề nghiên cứu phát triển thuật toán và an ninh mạng."),
        ("D.", "Các công việc quản trị chiến lược, giáo dục và lãnh đạo con người."),
    ]
    for i, (lbl, txt) in enumerate(opts2):
        y = 3.18 + i * 0.72
        add_rect(s12, 0.5, y, 12.333, 0.62, fill_color=WHITE, line_color=BORDER_GRAY, line_pt=1.2)
        add_textbox(s12, 0.75, y + 0.05, 11.8, 0.52, [
            {"runs": [(lbl + "  ", 23, True, BLUE), (txt, 23, False, DARK)]}
        ], valign=MSO_ANCHOR.MIDDLE)

    ans2_box = add_rect(s12, 0.5, 6.18, 12.333, 0.74, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    ans2_txt = add_textbox(s12, 0.75, 6.24, 11.8, 0.62, [
        {"runs": [("✓ ĐÁP ÁN ĐÚNG: B — ", 23, True, GREEN),
                  ("Việc làm mang tính lặp lại, quy trình cứng dễ bị tự động hóa bằng AI nhất.", 22, False, DARK)]}
    ], valign=MSO_ANCHOR.MIDDLE)
    add_fade_on_click(s12, [[ans2_box, ans2_txt]])
    set_notes(s12, (
        "SLIDE 12 — KIỂM TRA NHANH CÂU 2 (1,5 phút)\n"
        "- HS chọn nhanh → Bấm Click 1 hiện Đáp án B → Chuyển sang Hoạt động 5 (Vận dụng)."
    ))

    # =========================================================================
    # SLIDE 13: HOẠT ĐỘNG 5 — VẬN DỤNG (NĂNG LỰC CON NGƯỜI CẦN RÈN LUYỆN)
    # =========================================================================
    s13 = prs.slides.add_slide(blank)
    set_slide_bg(s13)
    add_header_footer(s13, "HOẠT ĐỘNG 5 • VẬN DỤNG (7 PHÚT)",
                      "Hành trang của học sinh lớp 9 để thích ứng kỉ nguyên AI", 13, badge_bg=NAVY,
                      source_text="Luyện tập 2, SGK Giáo dục Trí tuệ nhân tạo 9, trang 10")

    add_rect(s13, 0.5, 1.70, 12.333, 1.48, fill_color=ORANGE_BG, line_color=ORANGE_BRIGHT, line_pt=2)
    add_textbox(s13, 0.8, 1.80, 11.733, 1.28, [
        {"text": "NHIỆM VỤ CÁ NHÂN (2 PHÚT VIẾT NHANH RA VỞ):", "size": 19, "bold": True, "color": ORANGE, "sa": 4},
        {"text": "Nêu ít nhất 3 năng lực đặc thù của con người mà AI không thể thay thế hoàn toàn và 1 hành động cụ thể em sẽ rèn luyện ngay từ hôm nay?",
         "size": 23, "bold": True, "color": DARK, "ls": 1.15}
    ])

    s13_l_box = add_rect(s13, 0.5, 3.42, 6.2, 3.40, fill_color=BLUE_BG, line_color=BLUE, line_pt=2)
    s13_l_txt = add_textbox(s13, 0.76, 3.56, 5.7, 3.12, [
        {"text": "NĂNG LỰC ĐẶC THÙ CỦA CON NGƯỜI", "size": 21, "bold": True, "color": BLUE, "sa": 8},
        {"text": "• Tư duy sáng tạo & Tư duy phản biện.", "size": 22, "color": DARK, "sa": 6},
        {"text": "• Cảm xúc, sự thấu cảm & Giao tiếp xã hội.", "size": 22, "color": DARK, "sa": 6},
        {"text": "• Giải quyết vấn đề phức tạp & Ý thức đạo đức.", "size": 22, "color": DARK, "sa": 0},
    ])

    s13_r_box = add_rect(s13, 6.98, 3.42, 5.853, 3.40, fill_color=GREEN_BG, line_color=GREEN, line_pt=2)
    s13_r_txt = add_textbox(s13, 7.24, 3.56, 5.35, 3.12, [
        {"text": "HÀNH ĐỘNG NGAY TỪ HÔM NAY", "size": 21, "bold": True, "color": GREEN, "sa": 8},
        {"text": "✓ Tích cực rèn luyện kỹ năng số, ngoại ngữ.", "size": 22, "color": DARK, "sa": 6},
        {"text": "✓ Tự suy nghĩ trước khi hỏi công cụ AI.", "size": 22, "color": DARK, "sa": 6},
        {"text": "✓ Học cách hợp tác, lắng nghe và tôn trọng đạo đức số.", "size": 22, "color": DARK, "sa": 0},
    ])
    add_fade_on_click(s13, [[s13_l_box, s13_l_txt], [s13_r_box, s13_r_txt]])
    set_notes(s13, (
        "SLIDE 13 — VẬN DỤNG: ĐỊNH HƯỚNG NĂNG LỰC BẢN THÂN (5 phút: 1p giao + 2p viết + 2p chia sẻ)\n"
        "- Gọi 2 HS đọc nhanh 3 năng lực và 1 hành động của mình; hỏi nhanh sự khác nhau giữa bài hát/bức tranh do AI vẽ và con người sáng tạo (cảm xúc & trải nghiệm sống).\n"
        "- Sau khi HS chia sẻ mới bấm Click 1 (Năng lực đặc thù) và Click 2 (Hành động ngay từ hôm nay)."
    ))

    # =========================================================================
    # SLIDE 14: THÔNG ĐIỆP CỐT LÕI & DẶN DÒ VỀ NHÀ
    # =========================================================================
    s14 = prs.slides.add_slide(blank)
    set_slide_bg(s14)
    add_header_footer(s14, "TỔNG KẾT & DẶN DÒ (2 PHÚT)",
                      "Thông điệp bài học và Nhiệm vụ về nhà", 14, badge_bg=GREEN,
                      source_text="KHBD AI09.02 & SGK Giáo dục Trí tuệ nhân tạo 9")

    add_rect(s14, 0.5, 1.72, 12.333, 1.62, fill_color=NAVY, rounded=True)
    add_textbox(s14, 0.9, 1.84, 11.533, 1.38, [
        {"text": "“Dùng AI thông minh để hỗ trợ tư duy — không để AI suy nghĩ thay chính mình!\nTrí tuệ và trái tim con người mới là yếu tố định hướng tương lai.”",
         "size": 25, "bold": True, "color": WHITE, "align": PP_ALIGN.CENTER, "ls": 1.22}
    ], valign=MSO_ANCHOR.MIDDLE)

    s14_hw_box = add_rect(s14, 0.5, 3.60, 12.333, 3.20, fill_color=WHITE, line_color=GREEN, line_pt=2)
    s14_hw_txt = add_textbox(s14, 0.85, 3.76, 11.633, 2.90, [
        {"text": "NHIỆM VỤ VỀ NHÀ", "size": 22, "bold": True, "color": GREEN, "sa": 10},
        {"runs": [("1. Tìm hiểu thực tế: ", 23, True, NAVY),
                  ("Tìm 1 ví dụ thực tế về ứng dụng AI tại địa phương em hoặc ở Việt Nam và ghi ngắn gọn vào vở bài tập.", 23, False, DARK)], "sa": 8},
        {"runs": [("2. Ôn tập kiến thức: ", 23, True, NAVY),
                  ("Ôn lại ứng dụng AI trong 3 lĩnh vực và sự chuyển dịch thị trường lao động.", 23, False, DARK)], "sa": 8},
        {"runs": [("3. Chuẩn bị bài mới: ", 23, True, ORANGE),
                  ("Đọc trước Bài 3 trong SGK Giáo dục Trí tuệ nhân tạo 9.", 23, False, DARK)], "sa": 0},
    ])
    add_fade_on_click(s14, [[s14_hw_box, s14_hw_txt]])
    set_notes(s14, (
        "SLIDE 14 — TỔNG KẾT & DẶN DÒ (2 phút + 3 phút dự phòng toàn tiết)\n"
        "- Chốt thông điệp cốt lõi → Bấm Click 1 hiện Nhiệm vụ về nhà.\n"
        "- Kết thúc tiết học gọn gàng trong 45 phút."
    ))

    for sl in prs.slides:
        add_slide_transition_fade(sl)

    prs.save(OUT_PPTX)
    print("SAVED PPTX BAI 2:", OUT_PPTX)


if __name__ == "__main__":
    build_deck()
