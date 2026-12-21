import os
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
        shape.adjustments[0] = 0.06
    return shape

def add_header_footer(slide, title_text, slide_num, accent_rgb):
    # Top banner
    add_rect(slide, 0, 0, 13.333, 1.05, accent_rgb)
    tb = slide.shapes.add_textbox(Inches(0.55), Inches(0.18), Inches(10.8), Inches(0.7))
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    r = p.add_run()
    r.text = title_text
    r.font.name = FONT_NAME
    r.font.size = Pt(24)
    r.font.bold = True
    r.font.color.rgb = RGBColor(255, 255, 255)

    # Slide number pill
    pill = add_rect(slide, 11.65, 0.25, 1.25, 0.52, (255, 255, 255), rounded=True)
    ptf = pill.text_frame
    ptf.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = ptf.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pr = pp.add_run()
    pr.text = f"Slide {slide_num}/6"
    pr.font.name = FONT_NAME
    pr.font.size = Pt(14)
    pr.font.bold = True
    pr.font.color.rgb = RGBColor(*accent_rgb)

    # Footer
    add_rect(slide, 0, 7.05, 13.333, 0.45, (241, 245, 249))
    ftb = slide.shapes.add_textbox(Inches(0.55), Inches(7.1), Inches(12.2), Inches(0.35))
    ftf = ftb.text_frame
    fp = ftf.paragraphs[0]
    fr = fp.add_run()
    fr.text = "Sản phẩm 1: Chủ động phòng, chống thiên tai  |  Kiểm tra Cuối kì I – Lớp 6"
    fr.font.name = FONT_NAME
    fr.font.size = Pt(12)
    fr.font.color.rgb = RGBColor(71, 85, 105)

def add_card(slide, left, top, width, height, heading, bullets, card_bg, border_rgb, heading_rgb):
    add_rect(slide, left, top, width, height, card_bg, border_rgb=border_rgb, border_pt=1.5, rounded=True)
    tb = slide.shapes.add_textbox(Inches(left + 0.25), Inches(top + 0.18), Inches(width - 0.5), Inches(height - 0.35))
    tf = tb.text_frame
    tf.word_wrap = True

    p0 = tf.paragraphs[0]
    p0.space_after = Pt(8)
    r0 = p0.add_run()
    r0.text = heading
    r0.font.name = FONT_NAME
    r0.font.size = Pt(18)
    r0.font.bold = True
    r0.font.color.rgb = RGBColor(*heading_rgb)

    for b_bold, b_rest in bullets:
        p = tf.add_paragraph()
        p.space_after = Pt(8)
        p.line_spacing = 1.2
        if b_bold:
            rb = p.add_run()
            rb.text = b_bold
            rb.font.name = FONT_NAME
            rb.font.size = Pt(15.5)
            rb.font.bold = True
            rb.font.color.rgb = RGBColor(15, 23, 42)
        rr = p.add_run()
        rr.text = b_rest
        rr.font.name = FONT_NAME
        rr.font.size = Pt(15.5)
        rr.font.color.rgb = RGBColor(30, 41, 59)

# ==================== SLIDE 1: COVER ====================
s1 = prs.slides.add_slide(blank_layout)
add_rect(s1, 0, 0, 13.333, 7.5, (240, 249, 255))
add_rect(s1, 0, 0, 0.35, 7.5, (29, 78, 216))

# Badge
badge = add_rect(s1, 0.85, 0.85, 4.9, 0.55, (219, 234, 254), border_rgb=(37, 99, 235), border_pt=1.5, rounded=True)
btf = badge.text_frame
btf.vertical_anchor = MSO_ANCHOR.MIDDLE
bp = btf.paragraphs[0]
bp.alignment = PP_ALIGN.CENTER
br = bp.add_run()
br.text = "KIỂM TRA CUỐI KÌ I – LỚP 6"
br.font.name = FONT_NAME
br.font.size = Pt(16)
br.font.bold = True
br.font.color.rgb = RGBColor(30, 58, 138)

# Main Title
ttb = s1.shapes.add_textbox(Inches(0.85), Inches(1.75), Inches(7.1), Inches(2.2))
ttf = ttb.text_frame
ttf.word_wrap = True
tp1 = ttf.paragraphs[0]
tp1.space_after = Pt(10)
tr1 = tp1.add_run()
tr1.text = "SẢN PHẨM 1:\nCHỦ ĐỘNG PHÒNG,\nCHỐNG THIÊN TAI"
tr1.font.name = FONT_NAME
tr1.font.size = Pt(38)
tr1.font.bold = True
tr1.font.color.rgb = RGBColor(15, 23, 42)

# Subtitle
stb = s1.shapes.add_textbox(Inches(0.85), Inches(4.3), Inches(7.1), Inches(0.8))
stf = stb.text_frame
stf.word_wrap = True
sp = stf.paragraphs[0]
sr = sp.add_run()
sr.text = "Tìm hiểu dấu hiệu nhận biết, cách tự bảo vệ an toàn\nvà thông điệp tuyên truyền về Bão & Dông sét"
sr.font.name = FONT_NAME
sr.font.size = Pt(18)
sr.font.color.rgb = RGBColor(51, 65, 85)

# Student info box
add_rect(s1, 0.85, 5.45, 7.0, 1.3, (255, 255, 255), border_rgb=(147, 197, 253), border_pt=1.5, rounded=True)
itb = s1.shapes.add_textbox(Inches(1.1), Inches(5.62), Inches(6.5), Inches(1.0))
itf = itb.text_frame
itf.word_wrap = True
ip1 = itf.paragraphs[0]
ip1.space_after = Pt(8)
ir1 = ip1.add_run()
ir1.text = "Họ và tên: ..........................................................................."
ir1.font.name = FONT_NAME
ir1.font.size = Pt(16)
ir1.font.bold = True
ir1.font.color.rgb = RGBColor(30, 41, 59)

ip2 = itf.add_paragraph()
ir2 = ip2.add_run()
ir2.text = "Lớp: 6..........          Nhóm: .........."
ir2.font.name = FONT_NAME
ir2.font.size = Pt(16)
ir2.font.bold = True
ir2.font.color.rgb = RGBColor(30, 41, 59)

# Right image
add_rect(s1, 8.2, 1.15, 4.55, 5.4, (255, 255, 255), border_rgb=(147, 197, 253), border_pt=2, rounded=True)
s1.shapes.add_picture(f"{img_dir}/slide1_cover.png", Inches(8.35), Inches(1.6), width=Inches(4.25))

# ==================== SLIDE 2: BÃO - DẤU HIỆU ====================
s2 = prs.slides.add_slide(blank_layout)
add_header_footer(s2, "1. THIÊN TAI BÃO: DẤU HIỆU & CẢNH BÁO NHẬN BIẾT", 2, (29, 78, 216))

add_card(
    s2, 0.55, 1.35, 7.2, 2.5,
    "Cảnh báo chính thức từ cơ quan khí tượng",
    [
        ("• Bản tin dự báo thời tiết: ", "Thông báo xuất hiện áp thấp nhiệt đới mạnh lên thành bão trên đài, tivi, điện thoại."),
        ("• Tin bão khẩn cấp: ", "Cảnh báo hướng di chuyển, sức gió giật và vùng có nguy cơ ảnh hưởng trực tiếp.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 64, 175)
)

add_card(
    s2, 0.55, 4.1, 7.2, 2.65,
    "Dấu hiệu nhận biết trong tự nhiên",
    [
        ("• Bầu trời & không khí: ", "Mây đen kéo đến dày đặc, bầu trời tối sầm, không khí oi bức bất thường trước bão."),
        ("• Gió & mưa: ", "Gió thổi mạnh dần, đổi hướng liên tục; mưa lớn kéo dài, sóng biển dâng cao.")
    ],
    (248, 250, 252), (100, 116, 139), (30, 41, 59)
)

add_rect(s2, 8.05, 1.35, 4.7, 5.4, (248, 250, 252), border_rgb=(148, 163, 184), border_pt=1.5, rounded=True)
s2.shapes.add_picture(f"{img_dir}/slide2_bao_dau_hieu.png", Inches(8.2), Inches(1.85), width=Inches(4.4))

# ==================== SLIDE 3: BÃO - TỰ BẢO VỆ ====================
s3 = prs.slides.add_slide(blank_layout)
add_header_footer(s3, "1. THIÊN TAI BÃO: CÁCH TỰ BẢO VỆ AN TOÀN", 3, (5, 150, 105))

add_card(
    s3, 0.55, 1.35, 7.2, 1.65,
    "Việc 1: Chằng chống nhà cửa, cắt tỉa cành cây trước bão",
    [
        ("• Vì sao? ", "Giúp mái nhà không bị gió giật tốc mái và hạn chế cây gãy đổ đè vào nhà gây thương tích.")
    ],
    (236, 253, 245), (16, 185, 129), (6, 95, 70)
)

add_card(
    s3, 0.55, 3.2, 7.2, 1.75,
    "Việc 2: Ở trong nhà kiên cố, tránh cửa kính và ngắt cầu dao điện",
    [
        ("• Vì sao? ", "Phòng tránh vật bay va đập, kính vỡ và ngăn nguy cơ chập điện, điện giật khi mưa gió lớn.")
    ],
    (236, 253, 245), (16, 185, 129), (6, 95, 70)
)

add_card(
    s3, 0.55, 5.15, 7.2, 1.65,
    "Việc 3: Chuẩn bị túi khẩn cấp (đèn pin, nước sạch, đồ khô)",
    [
        ("• Vì sao? ", "Chủ động sinh hoạt an toàn khi mất điện, mất nước và sẵn sàng sơ tán kịp thời.")
    ],
    (236, 253, 245), (16, 185, 129), (6, 95, 70)
)

add_rect(s3, 8.05, 1.35, 4.7, 5.45, (236, 253, 245), border_rgb=(52, 211, 153), border_pt=1.5, rounded=True)
s3.shapes.add_picture(f"{img_dir}/slide3_bao_bao_ve.png", Inches(8.2), Inches(1.85), width=Inches(4.4))

# ==================== SLIDE 4: DÔNG SÉT - DẤU HIỆU ====================
s4 = prs.slides.add_slide(blank_layout)
add_header_footer(s4, "2. THIÊN TAI DÔNG SÉT: DẤU HIỆU & CẢNH BÁO NHẬN BIẾT", 4, (217, 119, 6))

add_card(
    s4, 0.55, 1.35, 7.2, 2.45,
    "Dấu hiệu nhận biết trên bầu trời",
    [
        ("• Mây dông đối lưu: ", "Trời bỗng tối sầm nhanh, xuất hiện đám mây đen kịt dày đặc."),
        ("• Gió lạnh đột ngột: ", "Gió thổi giật mạnh kèm hơi lạnh báo hiệu cơn dông sắp ập đến.")
    ],
    (255, 251, 235), (245, 158, 11), (146, 64, 14)
)

add_card(
    s4, 0.55, 4.05, 7.2, 2.7,
    "Cảnh báo nguy hiểm trực tiếp (Quy tắc 30 giây)",
    [
        ("• Sấm và chớp: ", "Xuất hiện tia chớp lóe sáng và tiếng sấm rền vang ngày càng gần."),
        ("• Quy tắc 30 giây: ", "Nếu từ lúc thấy chớp đến khi nghe tiếng sấm dưới 30 giây, sét đang ở rất gần và cực kỳ nguy hiểm.")
    ],
    (254, 243, 199), (217, 119, 6), (146, 64, 14)
)

add_rect(s4, 8.05, 1.35, 4.7, 5.4, (255, 251, 235), border_rgb=(251, 191, 36), border_pt=1.5, rounded=True)
s4.shapes.add_picture(f"{img_dir}/slide4_dong_set_dau_hieu.png", Inches(8.2), Inches(1.85), width=Inches(4.4))

# ==================== SLIDE 5: DÔNG SÉT - TỰ BẢO VỆ ====================
s5 = prs.slides.add_slide(blank_layout)
add_header_footer(s5, "2. THIÊN TAI DÔNG SÉT: CÁCH TỰ BẢO VỆ AN TOÀN", 5, (37, 99, 235))

add_card(
    s5, 0.55, 1.35, 7.2, 1.7,
    "Việc 1: Vào nhà kín trú ẩn; không đứng dưới cây cao, cột điện",
    [
        ("• Vì sao? ", "Cây cao và cột điện là vật nhô cao rất dễ hút tia sét đánh trực tiếp gây nguy hiểm tính mạng.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 58, 138)
)

add_card(
    s5, 0.55, 3.25, 7.2, 1.7,
    "Việc 2: Ngắt thiết bị điện, tránh dùng điện thoại có dây và nước",
    [
        ("• Vì sao? ", "Dòng sét có thể lan truyền qua đường dây điện, đường dây dẫn và môi trường nước gây điện giật.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 58, 138)
)

add_card(
    s5, 0.55, 5.15, 7.2, 1.65,
    "Việc 3: Ở ngoài trời phải hạ thấp người (ngồi xổm, chụm chân)",
    [
        ("• Vì sao? ", "Giảm độ cao cơ thể để tránh hút sét và không nằm xuống đất để hạn chế dòng điện lan truyền.")
    ],
    (239, 246, 255), (59, 130, 246), (30, 58, 138)
)

add_rect(s5, 8.05, 1.35, 4.7, 5.45, (239, 246, 255), border_rgb=(96, 165, 250), border_pt=1.5, rounded=True)
s5.shapes.add_picture(f"{img_dir}/slide5_dong_set_bao_ve.png", Inches(8.2), Inches(1.85), width=Inches(4.4))

# ==================== SLIDE 6: THÔNG ĐIỆP TUYÊN TRUYỀN ====================
s6 = prs.slides.add_slide(blank_layout)
add_header_footer(s6, "THÔNG ĐIỆP TUYÊN TRUYỀN PHÒNG, CHỐNG THIÊN TAI", 6, (234, 88, 12))

# Big Message Banner
msg_box = add_rect(s6, 0.55, 1.35, 7.2, 1.95, (255, 237, 213), border_rgb=(234, 88, 12), border_pt=2.5, rounded=True)
mtf = msg_box.text_frame
mtf.word_wrap = True
mtf.vertical_anchor = MSO_ANCHOR.MIDDLE
mp1 = mtf.paragraphs[0]
mp1.alignment = PP_ALIGN.CENTER
mp1.space_after = Pt(6)
mr1 = mp1.add_run()
mr1.text = "THÔNG ĐIỆP CỦA EM"
mr1.font.name = FONT_NAME
mr1.font.size = Pt(15)
mr1.font.bold = True
mr1.font.color.rgb = RGBColor(194, 65, 12)

mp2 = mtf.add_paragraph()
mp2.alignment = PP_ALIGN.CENTER
mr2 = mp2.add_run()
mr2.text = "“CHỦ ĐỘNG NHẬN BIẾT – KỊP THỜI ỨNG PHÓ\nAN TOÀN TRƯỚC MỌI THIÊN TAI!”"
mr2.font.name = FONT_NAME
mr2.font.size = Pt(20)
mr2.font.bold = True
mr2.font.color.rgb = RGBColor(154, 52, 18)

add_card(
    s6, 0.55, 3.55, 7.2, 3.2,
    "3 hành động nhỏ – An toàn lớn cho học sinh Lớp 6",
    [
        ("1. Nhận biết sớm: ", "Theo dõi bản tin dự báo và quan sát dấu hiệu tự nhiên xung quanh."),
        ("2. Bảo vệ đúng cách: ", "Thực hiện ngay các việc cần làm an toàn khi có bão, dông sét."),
        ("3. Lan tỏa ý thức: ", "Nhắc nhở gia đình, bạn bè cùng chuẩn bị và phòng, chống thiên tai.")
    ],
    (255, 255, 255), (251, 146, 60), (154, 52, 18)
)

add_rect(s6, 8.05, 1.35, 4.7, 5.4, (255, 247, 237), border_rgb=(251, 146, 60), border_pt=1.5, rounded=True)
s6.shapes.add_picture(f"{img_dir}/slide6_thong_diep.png", Inches(8.2), Inches(1.65), width=Inches(4.4))
thanks_tb = s6.shapes.add_textbox(Inches(8.15), Inches(6.05), Inches(4.5), Inches(0.55))
ttf6 = thanks_tb.text_frame
tp6 = ttf6.paragraphs[0]
tp6.alignment = PP_ALIGN.CENTER
tr6 = tp6.add_run()
tr6.text = "Cảm ơn Thầy/Cô và các bạn đã lắng nghe!"
tr6.font.name = FONT_NAME
tr6.font.size = Pt(14)
tr6.font.bold = True
tr6.font.italic = True
tr6.font.color.rgb = RGBColor(154, 52, 18)

out_pptx = "TROLYTHIEN/1_SOAN_KHBD/Ket_qua/19.12/SanPham1_ChuDongPhongChongThienTai_Lop6.pptx"
prs.save(out_pptx)
print("Saved PPTX:", out_pptx, "Slides:", len(prs.slides))
