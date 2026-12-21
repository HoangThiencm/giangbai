import os
from lxml import etree
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

os.makedirs("TROLYTHIEN/1_SOAN_KHBD/Ket_qua/19.12", exist_ok=True)
img_dir = "TROLYTHIEN/TEMP/19.12/ppt_imgs"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

FONT_NAME = "Arial"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"

def add_rect(slide, left, top, width, height, fill_rgb, border_rgb=None, border_pt=1.5, rounded=False):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shape = slide.shapes.add_shape(shape_type, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = RGBColor(*fill_rgb)
    if border_rgb:
        shape.line.color.rgb = RGBColor(*border_rgb)
        shape.line.width = Pt(border_pt)
    else:
        shape.line.fill.background()
    if rounded:
        shape.adjustments[0] = 0.05
    return shape

def add_header_footer(slide, title_text, slide_num, accent_rgb):
    add_rect(slide, 0, 0, 13.333, 1.08, accent_rgb)
    tb = slide.shapes.add_textbox(Inches(0.5), Inches(0.14), Inches(10.8), Inches(0.8))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title_text
    r.font.name = FONT_NAME
    r.font.size = Pt(28)
    r.font.bold = True
    r.font.color.rgb = RGBColor(255, 255, 255)

    pill = add_rect(slide, 11.45, 0.24, 1.48, 0.58, (255, 255, 255), rounded=True)
    ptf = pill.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pr = pp.add_run()
    pr.text = f"{slide_num}/15"
    pr.font.name = FONT_NAME
    pr.font.size = Pt(18)
    pr.font.bold = True
    pr.font.color.rgb = RGBColor(*accent_rgb)

    add_rect(slide, 0, 7.05, 13.333, 0.45, (241, 245, 249))
    ftb = slide.shapes.add_textbox(Inches(0.5), Inches(7.08), Inches(12.3), Inches(0.38))
    ftf = ftb.text_frame
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = "Sản phẩm 1: Chủ động phòng, chống thiên tai  |  Kiểm tra Cuối kì I – Lớp 6"
    fr.font.name = FONT_NAME
    fr.font.size = Pt(14)
    fr.font.color.rgb = RGBColor(71, 85, 105)

def add_big_card(slide, left, top, width, height, heading, body_parts, card_bg, border_rgb, heading_rgb, body_pt=30, heading_pt=32):
    card = add_rect(slide, left, top, width, height, card_bg, border_rgb=border_rgb, border_pt=2.0, rounded=True)
    tb = slide.shapes.add_textbox(Inches(left + 0.28), Inches(top + 0.22), Inches(width - 0.56), Inches(height - 0.44))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP

    if heading:
        p0 = tf.paragraphs[0]
        p0.space_after = Pt(12)
        r0 = p0.add_run()
        r0.text = heading
        r0.font.name = FONT_NAME
        r0.font.size = Pt(heading_pt)
        r0.font.bold = True
        r0.font.color.rgb = RGBColor(*heading_rgb)
        first_para = False
    else:
        first_para = True

    for idx, (b_bold, b_rest) in enumerate(body_parts):
        p = tf.paragraphs[0] if (first_para and idx == 0) else tf.add_paragraph()
        p.space_after = Pt(10)
        p.line_spacing = 1.18
        if b_bold:
            rb = p.add_run()
            rb.text = b_bold
            rb.font.name = FONT_NAME
            rb.font.size = Pt(body_pt)
            rb.font.bold = True
            rb.font.color.rgb = RGBColor(15, 23, 42)
        rr = p.add_run()
        rr.text = b_rest
        rr.font.name = FONT_NAME
        rr.font.size = Pt(body_pt)
        rr.font.color.rgb = RGBColor(30, 41, 59)
    return [card, tb]

def add_slide_effects(slide, anim_shapes, trans_type="fade"):
    sld = slide._element
    # Remove existing transition/timing if any
    for tag in ("transition", "timing"):
        old = sld.find(f"{{{P_NS}}}{tag}")
        if old is not None:
            sld.remove(old)

    # 1. Slide Transition
    trans_map = {
        "fade": '<p:fade xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"/>',
        "wipe": '<p:wipe xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" dir="r"/>',
        "push": '<p:push xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" dir="l"/>',
        "cover": '<p:cover xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main" dir="l"/>',
    }
    trans_inner = trans_map.get(trans_type, trans_map["fade"])
    trans_xml = f'<p:transition xmlns:p="{P_NS}" spd="med" advClick="1">{trans_inner}</p:transition>'
    sld.append(etree.fromstring(trans_xml))

    # 2. Entrance Animations (fade/wipe) on key shapes
    if not anim_shapes:
        return
    par_blocks = []
    ctn_id = 5
    for idx, shp in enumerate(anim_shapes):
        spid = shp.shape_id
        delay = 150 + idx * 250
        node_type = "afterEffect" if idx > 0 else "withEffect"
        filter_name = "wipe(right)" if idx % 2 == 1 else "fade"
        par_blocks.append(f'''
          <p:par>
            <p:cTn id="{ctn_id}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" nodeType="{node_type}">
              <p:stCondLst><p:cond delay="{delay}"/></p:stCondLst>
              <p:childTnLst>
                <p:set>
                  <p:cBhvr>
                    <p:cTn id="{ctn_id+1}" dur="1" fill="hold">
                      <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                    </p:cTn>
                    <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>
                    <p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst>
                  </p:cBhvr>
                  <p:to><p:strVal val="visible"/></p:to>
                </p:set>
                <p:animEffect transition="in" filter="{filter_name}">
                  <p:cBhvr>
                    <p:cTn id="{ctn_id+2}" dur="500"/>
                    <p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>
                  </p:cBhvr>
                </p:animEffect>
              </p:childTnLst>
            </p:cTn>
          </p:par>''')
        ctn_id += 4

    timing_xml = f'''<p:timing xmlns:p="{P_NS}">
      <p:tnLst>
        <p:par>
          <p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">
            <p:childTnLst>
              <p:seq concurrent="1" nextAc="seek">
                <p:cTn id="2" dur="indefinite" nodeType="mainSeq">
                  <p:childTnLst>
                    <p:par>
                      <p:cTn id="3" fill="hold">
                        <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                        <p:childTnLst>
                          <p:par>
                            <p:cTn id="4" fill="hold">
                              <p:stCondLst><p:cond delay="0"/></p:stCondLst>
                              <p:childTnLst>{''.join(par_blocks)}</p:childTnLst>
                            </p:cTn>
                          </p:par>
                        </p:childTnLst>
                      </p:cTn>
                    </p:par>
                  </p:childTnLst>
                </p:cTn>
                <p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>
                <p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>
              </p:seq>
            </p:childTnLst>
          </p:cTn>
        </p:par>
      </p:tnLst>
    </p:timing>'''
    sld.append(etree.fromstring(timing_xml))

def add_img_panel(slide, img_path, bg_rgb, border_rgb):
    frame = add_rect(slide, 8.2, 1.32, 4.65, 5.48, bg_rgb, border_rgb=border_rgb, border_pt=2.0, rounded=True)
    pic = slide.shapes.add_picture(img_path, Inches(8.35), Inches(1.82), width=Inches(4.35))
    return [frame, pic]

# ==================== SLIDE 1: COVER ====================
s1 = prs.slides.add_slide(blank_layout)
add_rect(s1, 0, 0, 13.333, 7.5, (240, 249, 255))
add_rect(s1, 0, 0, 0.35, 7.5, (29, 78, 216))

badge = add_rect(s1, 0.8, 0.75, 6.2, 0.65, (219, 234, 254), border_rgb=(37, 99, 235), border_pt=2, rounded=True)
btf = badge.text_frame
btf.vertical_anchor = MSO_ANCHOR.MIDDLE
bp = btf.paragraphs[0]
bp.alignment = PP_ALIGN.CENTER
br = bp.add_run()
br.text = "KIỂM TRA CUỐI KÌ I – LỚP 6"
br.font.name = FONT_NAME
br.font.size = Pt(24)
br.font.bold = True
br.font.color.rgb = RGBColor(30, 58, 138)

ttb = s1.shapes.add_textbox(Inches(0.8), Inches(1.7), Inches(7.2), Inches(2.5))
ttf = ttb.text_frame
ttf.word_wrap = True
tp = ttf.paragraphs[0]
tr = tp.add_run()
tr.text = "SẢN PHẨM 1:\nCHỦ ĐỘNG PHÒNG,\nCHỐNG THIÊN TAI"
tr.font.name = FONT_NAME
tr.font.size = Pt(40)
tr.font.bold = True
tr.font.color.rgb = RGBColor(15, 23, 42)

info_box = add_rect(s1, 0.8, 4.65, 7.1, 2.05, (255, 255, 255), border_rgb=(147, 197, 253), border_pt=2, rounded=True)
itb = s1.shapes.add_textbox(Inches(1.05), Inches(4.85), Inches(6.6), Inches(1.65))
itf = itb.text_frame
itf.word_wrap = True
ip1 = itf.paragraphs[0]
ip1.space_after = Pt(12)
ir1 = ip1.add_run()
ir1.text = "Họ và tên: ........................................"
ir1.font.name = FONT_NAME
ir1.font.size = Pt(30)
ir1.font.bold = True
ir1.font.color.rgb = RGBColor(30, 41, 59)

ip2 = itf.add_paragraph()
ir2 = ip2.add_run()
ir2.text = "Lớp: 6......     Nhóm: ......"
ir2.font.name = FONT_NAME
ir2.font.size = Pt(30)
ir2.font.bold = True
ir2.font.color.rgb = RGBColor(30, 41, 59)

f1 = add_rect(s1, 8.2, 1.05, 4.65, 5.65, (255, 255, 255), border_rgb=(147, 197, 253), border_pt=2, rounded=True)
p1 = s1.shapes.add_picture(f"{img_dir}/slide1_cover.png", Inches(8.35), Inches(1.55), width=Inches(4.35))
add_slide_effects(s1, [ttb, info_box, p1], "fade")

# ==================== SLIDE 2: MỤC TIÊU ====================
s2 = prs.slides.add_slide(blank_layout)
add_header_footer(s2, "NỘI DUNG TRÌNH BÀY SẢN PHẨM 1", 2, (29, 78, 216))
c2 = add_big_card(
    s2, 0.55, 1.32, 7.4, 5.48,
    "4 nội dung trọng tâm:",
    [
        ("1. Chọn 2 loại thiên tai: ", "Bão và Dông sét."),
        ("2. Dấu hiệu nhận biết: ", "Cảnh báo và hiện tượng."),
        ("3. Tự bảo vệ an toàn: ", "Việc cần làm & Giải thích."),
        ("4. Thông điệp: ", "Tuyên truyền cộng đồng.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 64, 175), body_pt=30, heading_pt=32
)
i2 = add_img_panel(s2, f"{img_dir}/slide1_cover.png", (240, 249, 255), (147, 197, 253))
add_slide_effects(s2, c2 + i2, "wipe")

# ==================== SLIDE 3: 4 LOẠI THIÊN TAI ====================
s3 = prs.slides.add_slide(blank_layout)
add_header_footer(s3, "CÁC LOẠI THIÊN TAI ĐÃ HỌC", 3, (29, 78, 216))
c3 = add_big_card(
    s3, 0.55, 1.32, 7.4, 5.48,
    "4 loại thiên tai thường gặp:",
    [
        ("• Bão ", "(Em chọn trình bày)"),
        ("• Dông sét ", "(Em chọn trình bày)"),
        ("• Lũ lụt", ""),
        ("• Sạt lở đất", "")
    ],
    (248, 250, 252), (100, 116, 139), (30, 41, 59), body_pt=30, heading_pt=32
)
i3 = add_img_panel(s3, f"{img_dir}/extra_4_thien_tai.png", (248, 250, 252), (148, 163, 184))
add_slide_effects(s3, c3 + i3, "push")

# ==================== SLIDE 4: BÃO - CẢNH BÁO ====================
s4 = prs.slides.add_slide(blank_layout)
add_header_footer(s4, "1. BÃO – CẢNH BÁO TỪ CƠ QUAN KHÍ TƯỢNG", 4, (29, 78, 216))
c4 = add_big_card(
    s4, 0.55, 1.32, 7.4, 5.48,
    "Theo dõi thông tin chính thức:",
    [
        ("• Bản tin dự báo: ", "Báo hiệu áp thấp nhiệt đới mạnh lên thành bão."),
        ("• Tin bão khẩn cấp: ", "Cảnh báo hướng đi, sức gió và vùng nguy hiểm.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 64, 175), body_pt=30, heading_pt=32
)
i4 = add_img_panel(s4, f"{img_dir}/slide2_bao_dau_hieu.png", (248, 250, 252), (148, 163, 184))
add_slide_effects(s4, c4 + i4, "cover")

# ==================== SLIDE 5: BÃO - DẤU HIỆU TỰ NHIÊN ====================
s5 = prs.slides.add_slide(blank_layout)
add_header_footer(s5, "1. BÃO – DẤU HIỆU NHẬN BIẾT TỰ NHIÊN", 5, (29, 78, 216))
c5 = add_big_card(
    s5, 0.55, 1.32, 7.4, 5.48,
    "Quan sát bầu trời và thời tiết:",
    [
        ("• Bầu trời: ", "Mây đen kéo đến dày đặc, không khí oi bức."),
        ("• Gió và mưa: ", "Gió mạnh dần, đổi hướng; mưa to kéo dài.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 64, 175), body_pt=30, heading_pt=32
)
i5 = add_img_panel(s5, f"{img_dir}/slide2_bao_dau_hieu.png", (248, 250, 252), (148, 163, 184))
add_slide_effects(s5, c5 + i5, "fade")

# ==================== SLIDE 6: BÃO - VIỆC 1 ====================
s6 = prs.slides.add_slide(blank_layout)
add_header_footer(s6, "1. BÃO – TỰ BẢO VỆ (VIỆC LÀM 1)", 6, (5, 150, 105))
c6 = add_big_card(
    s6, 0.55, 1.32, 7.4, 5.48,
    "Chằng chống nhà, tỉa cành cây",
    [
        ("• Cách làm: ", "Gia cố mái nhà, cửa sổ; cắt tỉa cành cây lớn trước bão."),
        ("• Vì sao? ", "Tránh gió giật làm tốc mái, cây gãy đổ đè vào nhà.")
    ],
    (236, 253, 245), (16, 185, 129), (6, 95, 70), body_pt=30, heading_pt=32
)
i6 = add_img_panel(s6, f"{img_dir}/slide3_bao_bao_ve.png", (236, 253, 245), (52, 211, 153))
add_slide_effects(s6, c6 + i6, "wipe")

# ==================== SLIDE 7: BÃO - VIỆC 2 ====================
s7 = prs.slides.add_slide(blank_layout)
add_header_footer(s7, "1. BÃO – TỰ BẢO VỆ (VIỆC LÀM 2)", 7, (5, 150, 105))
c7 = add_big_card(
    s7, 0.55, 1.32, 7.4, 5.48,
    "Ở trong nhà kín & Ngắt điện",
    [
        ("• Cách làm: ", "Ở yên trong nhà kiên cố, tránh cửa kính, ngắt cầu dao."),
        ("• Vì sao? ", "Phòng vật bay va đập, kính vỡ và tránh chập điện, điện giật.")
    ],
    (236, 253, 245), (16, 185, 129), (6, 95, 70), body_pt=30, heading_pt=32
)
i7 = add_img_panel(s7, f"{img_dir}/slide3_bao_bao_ve.png", (236, 253, 245), (52, 211, 153))
add_slide_effects(s7, c7 + i7, "push")

# ==================== SLIDE 8: BÃO - VIỆC 3 ====================
s8 = prs.slides.add_slide(blank_layout)
add_header_footer(s8, "1. BÃO – TỰ BẢO VỆ (VIỆC LÀM 3)", 8, (5, 150, 105))
c8 = add_big_card(
    s8, 0.55, 1.32, 7.4, 5.48,
    "Chuẩn bị túi đồ dùng khẩn cấp",
    [
        ("• Cách làm: ", "Sẵn sàng đèn pin, nước sạch, đồ ăn khô, thuốc men."),
        ("• Vì sao? ", "Chủ động sinh hoạt an toàn khi mất điện, mất nước.")
    ],
    (236, 253, 245), (16, 185, 129), (6, 95, 70), body_pt=30, heading_pt=32
)
i8 = add_img_panel(s8, f"{img_dir}/extra_tui_khan_cap.png", (236, 253, 245), (52, 211, 153))
add_slide_effects(s8, c8 + i8, "cover")

# ==================== SLIDE 9: DÔNG SÉT - DẤU HIỆU ====================
s9 = prs.slides.add_slide(blank_layout)
add_header_footer(s9, "2. DÔNG SÉT – DẤU HIỆU TRÊN BẦU TRỜI", 9, (217, 119, 6))
c9 = add_big_card(
    s9, 0.55, 1.32, 7.4, 5.48,
    "Nhận biết cơn dông sắp đến:",
    [
        ("• Mây dông: ", "Trời bỗng tối sầm nhanh, mây đen kịt dày đặc."),
        ("• Gió lạnh: ", "Gió thổi giật mạnh kèm hơi lạnh đột ngột.")
    ],
    (255, 251, 235), (245, 158, 11), (146, 64, 14), body_pt=30, heading_pt=32
)
i9 = add_img_panel(s9, f"{img_dir}/slide4_dong_set_dau_hieu.png", (255, 251, 235), (251, 191, 36))
add_slide_effects(s9, c9 + i9, "fade")

# ==================== SLIDE 10: DÔNG SÉT - QUY TẮC 30S ====================
s10 = prs.slides.add_slide(blank_layout)
add_header_footer(s10, "2. DÔNG SÉT – CẢNH BÁO NGUY HIỂM (30 GIÂY)", 10, (217, 119, 6))
c10 = add_big_card(
    s10, 0.55, 1.32, 7.4, 5.48,
    "Quan sát tia chớp và tiếng sấm:",
    [
        ("• Sấm chớp: ", "Tia chớp lóe sáng và tiếng sấm rền vang gần dần."),
        ("• Quy tắc 30s: ", "Từ lúc thấy chớp đến tiếng sấm dưới 30 giây là rất nguy hiểm!")
    ],
    (254, 243, 199), (217, 119, 6), (146, 64, 14), body_pt=30, heading_pt=32
)
i10 = add_img_panel(s10, f"{img_dir}/extra_30s.png", (255, 251, 235), (251, 191, 36))
add_slide_effects(s10, c10 + i10, "wipe")

# ==================== SLIDE 11: DÔNG SÉT - VIỆC 1 ====================
s11 = prs.slides.add_slide(blank_layout)
add_header_footer(s11, "2. DÔNG SÉT – TỰ BẢO VỆ (VIỆC LÀM 1)", 11, (37, 99, 235))
c11 = add_big_card(
    s11, 0.55, 1.32, 7.4, 5.48,
    "Vào nhà kín, tránh cây cao",
    [
        ("• Cách làm: ", "Tìm nhà kiên cố trú ẩn; tránh cây cao, cột điện."),
        ("• Vì sao? ", "Vật nhô cao rất dễ hút tia sét đánh trực tiếp.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 58, 138), body_pt=30, heading_pt=32
)
i11 = add_img_panel(s11, f"{img_dir}/slide5_dong_set_bao_ve.png", (239, 246, 255), (96, 165, 250))
add_slide_effects(s11, c11 + i11, "push")

# ==================== SLIDE 12: DÔNG SÉT - VIỆC 2 ====================
s12 = prs.slides.add_slide(blank_layout)
add_header_footer(s12, "2. DÔNG SÉT – TỰ BẢO VỆ (VIỆC LÀM 2)", 12, (37, 99, 235))
c12 = add_big_card(
    s12, 0.55, 1.32, 7.4, 5.48,
    "Ngắt điện & Tránh tiếp xúc nước",
    [
        ("• Cách làm: ", "Ngắt thiết bị điện, tránh dùng điện thoại có dây và nước."),
        ("• Vì sao? ", "Dòng sét lan truyền qua dây dẫn và nước gây điện giật.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 58, 138), body_pt=30, heading_pt=32
)
i12 = add_img_panel(s12, f"{img_dir}/slide5_dong_set_bao_ve.png", (239, 246, 255), (96, 165, 250))
add_slide_effects(s12, c12 + i12, "cover")

# ==================== SLIDE 13: DÔNG SÉT - VIỆC 3 ====================
s13 = prs.slides.add_slide(blank_layout)
add_header_footer(s13, "2. DÔNG SÉT – TỰ BẢO VỆ (VIỆC LÀM 3)", 13, (37, 99, 235))
c13 = add_big_card(
    s13, 0.55, 1.32, 7.4, 5.48,
    "Hạ thấp người nếu ở ngoài trời",
    [
        ("• Cách làm: ", "Ngồi xổm, chụm hai chân, không nằm xuống đất."),
        ("• Vì sao? ", "Giảm độ cao tránh hút sét và hạn chế dòng điện dưới đất.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 58, 138), body_pt=30, heading_pt=32
)
i13 = add_img_panel(s13, f"{img_dir}/slide4_dong_set_dau_hieu.png", (255, 251, 235), (251, 191, 36))
add_slide_effects(s13, c13 + i13, "fade")

# ==================== SLIDE 14: TÌNH HUỐNG VẬN DỤNG ====================
s14 = prs.slides.add_slide(blank_layout)
add_header_footer(s14, "TÌNH HUỐNG THỰC TẾ: GẶP SÉT KHI ĐI HỌC VỀ", 14, (124, 58, 237))
c14 = add_big_card(
    s14, 0.55, 1.32, 7.4, 5.48,
    "3 bước xử lí an toàn:",
    [
        ("Bước 1: ", "Dừng di chuyển ở nơi trống trải."),
        ("Bước 2: ", "Vào ngay nhà kiên cố gần nhất."),
        ("Bước 3: ", "Chờ tạnh hẳn và báo tin cho gia đình.")
    ],
    (245, 243, 255), (124, 58, 237), (91, 33, 182), body_pt=30, heading_pt=32
)
i14 = add_img_panel(s14, f"{img_dir}/slide5_dong_set_bao_ve.png", (239, 246, 255), (167, 139, 250))
add_slide_effects(s14, c14 + i14, "wipe")

# ==================== SLIDE 15: THÔNG ĐIỆP TUYÊN TRUYỀN ====================
s15 = prs.slides.add_slide(blank_layout)
add_header_footer(s15, "THÔNG ĐIỆP TUYÊN TRUYỀN & KẾT THÚC", 15, (234, 88, 12))

msg_box = add_rect(s15, 0.55, 1.32, 7.4, 3.3, (255, 237, 213), border_rgb=(234, 88, 12), border_pt=2.5, rounded=True)
mtf = msg_box.text_frame
mtf.word_wrap = True
mtf.vertical_anchor = MSO_ANCHOR.MIDDLE
mp = mtf.paragraphs[0]
mp.alignment = PP_ALIGN.CENTER
mp.line_spacing = 1.25
mr = mp.add_run()
mr.text = "“CHỦ ĐỘNG NHẬN BIẾT\nKỊP THỜI ỨNG PHÓ\nAN TOÀN TRƯỚC MỌI THIÊN TAI!”"
mr.font.name = FONT_NAME
mr.font.size = Pt(30)
mr.font.bold = True
mr.font.color.rgb = RGBColor(154, 52, 18)

thanks_box = add_rect(s15, 0.55, 4.9, 7.4, 1.9, (255, 255, 255), border_rgb=(251, 146, 60), border_pt=2, rounded=True)
ttb15 = s15.shapes.add_textbox(Inches(0.8), Inches(5.15), Inches(6.9), Inches(1.4))
ttf15 = ttb15.text_frame
ttf15.word_wrap = True
tp15 = ttf15.paragraphs[0]
tp15.alignment = PP_ALIGN.CENTER
tr15 = tp15.add_run()
tr15.text = "Cảm ơn Thầy/Cô và các bạn\nđã chú ý lắng nghe!"
tr15.font.name = FONT_NAME
tr15.font.size = Pt(30)
tr15.font.bold = True
tr15.font.color.rgb = RGBColor(194, 65, 12)

i15 = add_img_panel(s15, f"{img_dir}/slide6_thong_diep.png", (255, 247, 237), (251, 146, 60))
add_slide_effects(s15, [msg_box, thanks_box, ttb15] + i15, "fade")

out_pptx = "TROLYTHIEN/1_SOAN_KHBD/Ket_qua/19.12/SanPham1_ChuDongPhongChongThienTai_Lop6.pptx"
prs.save(out_pptx)
print("Saved 15-slide PPTX:", out_pptx, "Slides:", len(prs.slides))
