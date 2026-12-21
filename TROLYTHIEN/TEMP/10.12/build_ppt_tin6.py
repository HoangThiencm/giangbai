# -*- coding: utf-8 -*-
import os, re
from lxml import etree
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

RAW_FIG_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\10.12\figs_tin6')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\1_SOAN_KHBD\Ket_qua\10.12')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PPTX = os.path.join(OUT_DIR, 'On_Tap_De_Cuong_Tin_Hoc_6_HKI_2026_2027_30pt.pptx')

# Clean-crop screenshots so no browser/taskbar or answer spoilers appear
def prepare_images():
    # image1.png (Cau 7) -> clean already
    img1 = os.path.join(RAW_FIG_DIR, 'image1.png')
    # image2.png (Cau 13) -> crop center cursor diagram
    with Image.open(os.path.join(RAW_FIG_DIR, 'image2.png')) as im:
        w, h = im.size
        im.crop((int(w*0.39), int(h*0.38), int(w*0.665), int(h*0.70))).save(os.path.join(RAW_FIG_DIR, 'clean_q13.png'))
    # image3.png (Cau 19) -> crop context menu + surrounding photos
    with Image.open(os.path.join(RAW_FIG_DIR, 'image3.png')) as im:
        w, h = im.size
        im.crop((int(w*0.22), int(h*0.46), int(w*0.635), int(h*0.83))).save(os.path.join(RAW_FIG_DIR, 'clean_q19.png'))
    # image4.png (Cau 20) -> crop email structure diagram only (no answer spoiler!)
    with Image.open(os.path.join(RAW_FIG_DIR, 'image4.png')) as im:
        w, h = im.size
        im.crop((int(w*0.31), int(h*0.45), int(w*0.73), int(h*0.68))).save(os.path.join(RAW_FIG_DIR, 'clean_q20.png'))
    return {
        7: img1,
        13: os.path.join(RAW_FIG_DIR, 'clean_q13.png'),
        19: os.path.join(RAW_FIG_DIR, 'clean_q19.png'),
        20: os.path.join(RAW_FIG_DIR, 'clean_q20.png'),
    }

# Palette (Vibrant, high-contrast classroom theme for Grade 6 IT)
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
BG_OPT    = RGBColor(0xFF, 0xFF, 0xFF)
BG_ANS    = RGBColor(0xD4, 0xEF, 0xDF)
BG_WRONG  = RGBColor(0xFA, 0xDB, 0xD8)
BG_WARN   = RGBColor(0xFE, 0xF9, 0xE7)
BORDER_LT = RGBColor(0xCD, 0xD6, 0xDF)

FONT_NAME = "Times New Roman"

# ==============================================================================
# ON-CLICK APPEAR ANIMATION (<p:timing>)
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
# HELPERS
# ==============================================================================
def set_bg(slide, color=BG_SLIDE):
    fill = slide.background.fill
    fill.solid(); fill.fore_color.rgb = color

def set_notes(slide, text):
    slide.notes_slide.notes_text_frame.text = text.strip()

def add_rich(p, text, size_pt=30, color=DARK, bold=False, italic=False):
    tokens = re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text)
    for tok in tokens:
        if not tok: continue
        if tok.startswith('**') and tok.endswith('**') and len(tok) >= 4:
            add_rich(p, tok[2:-2], size_pt=size_pt, color=color, bold=True, italic=italic)
        elif tok.startswith('*') and tok.endswith('*') and len(tok) >= 2:
            add_rich(p, tok[1:-1], size_pt=size_pt, color=color, bold=bold, italic=True)
        else:
            r = p.add_run(); r.text = tok
            r.font.name = FONT_NAME; r.font.size = Pt(size_pt)
            r.font.bold = bold; r.font.italic = italic; r.font.color.rgb = color

def add_header(slide, title, badge_text, slide_num, total_slides):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.95))
    bar.fill.solid(); bar.fill.fore_color.rgb = NAVY; bar.line.fill.background()

    acc = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.95), Inches(13.333), Inches(0.06))
    acc.fill.solid(); acc.fill.fore_color.rgb = SKY; acc.line.fill.background()

    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(9.55), Inches(0.18), Inches(3.40), Inches(0.58))
    badge.adjustments[0] = 0.25
    badge.fill.solid(); badge.fill.fore_color.rgb = BLUE; badge.line.color.rgb = SKY; badge.line.width = Pt(1.2)
    btf = badge.text_frame; btf.vertical_anchor = MSO_ANCHOR.MIDDLE
    bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
    add_rich(bp, badge_text, size_pt=18, color=WHITE, bold=True)

    tb = slide.shapes.add_textbox(Inches(0.45), Inches(0.10), Inches(9.0), Inches(0.75))
    tf = tb.text_frame; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]; p.alignment = PP_ALIGN.LEFT
    t_sz = 27 if len(title) > 28 else 32
    add_rich(p, title, size_pt=t_sz, color=WHITE, bold=True)

    fline = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(7.10), Inches(12.433), Inches(0.02))
    fline.fill.solid(); fline.fill.fore_color.rgb = SKY; fline.line.fill.background()

    ftb = slide.shapes.add_textbox(Inches(0.45), Inches(7.13), Inches(9.5), Inches(0.30))
    add_rich(ftb.text_frame.paragraphs[0], "Trường THCS Trần Phú  |  Ôn tập HKI – Tin học 6  |  Năm học 2026 – 2027", size_pt=13, color=MUTED)

    ptb = slide.shapes.add_textbox(Inches(10.5), Inches(7.13), Inches(2.38), Inches(0.30))
    pp = ptb.text_frame.paragraphs[0]; pp.alignment = PP_ALIGN.RIGHT
    add_rich(pp, f"Slide {slide_num} / {total_slides}", size_pt=13, color=NAVY, bold=True)

def add_box(slide, l, t, w, h, lines, bg=WHITE, bd=BORDER_LT, size_pt=30,
            bold=False, color=DARK, v_anchor=MSO_ANCHOR.MIDDLE, space_after=4, bd_pt=1.5):
    sh = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(l), Inches(t), Inches(w), Inches(h))
    sh.adjustments[0] = 0.04
    sh.fill.solid(); sh.fill.fore_color.rgb = bg
    sh.line.color.rgb = bd; sh.line.width = Pt(bd_pt)
    tf = sh.text_frame; tf.word_wrap = True
    tf.margin_left = Inches(0.18); tf.margin_right = Inches(0.16)
    tf.margin_top = Inches(0.06); tf.margin_bottom = Inches(0.06)
    tf.vertical_anchor = v_anchor
    for i, item in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            txt, col, bld = item
            add_rich(p, txt, size_pt=size_pt, color=col, bold=bld)
        else:
            add_rich(p, item, size_pt=size_pt, color=color, bold=bold)
    return sh

def add_pic_fit(slide, img_path, l, t, bw, bh):
    with Image.open(img_path) as im:
        iw, ih = im.size
    asp = iw / ih
    if asp > bw / bh:
        w, h = bw, bw / asp
    else:
        h, w = bh, bh * asp
    return slide.shapes.add_picture(img_path, Inches(l + (bw - w)/2), Inches(t + (bh - h)/2), Inches(w), Inches(h))

def add_section_slide(prs, sec_num, sec_title, subtitle, desc, slide_num, total_slides):
    s = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(s, NAVY)
    acc = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(2.15), Inches(11.7), Inches(0.08))
    acc.fill.solid(); acc.fill.fore_color.rgb = GOLD_BD; acc.line.fill.background()

    tb = s.shapes.add_textbox(Inches(0.8), Inches(1.25), Inches(11.7), Inches(0.8))
    add_rich(tb.text_frame.paragraphs[0], sec_num, size_pt=32, color=GOLD_BD, bold=True)

    tb2 = s.shapes.add_textbox(Inches(0.8), Inches(2.45), Inches(11.7), Inches(1.8))
    tf2 = tb2.text_frame; tf2.word_wrap = True
    add_rich(tf2.paragraphs[0], sec_title, size_pt=44, color=WHITE, bold=True)

    tb3 = s.shapes.add_textbox(Inches(0.8), Inches(4.45), Inches(11.7), Inches(1.6))
    tf3 = tb3.text_frame; tf3.word_wrap = True
    p = tf3.paragraphs[0]; p.space_after = Pt(10)
    add_rich(p, subtitle, size_pt=30, color=SKY, bold=True)
    p2 = tf3.add_paragraph()
    add_rich(p2, desc, size_pt=26, color=RGBColor(0xE5, 0xE8, 0xE8))

    ptb = s.shapes.add_textbox(Inches(10.5), Inches(7.05), Inches(2.38), Inches(0.32))
    pp = ptb.text_frame.paragraphs[0]; pp.alignment = PP_ALIGN.RIGHT
    add_rich(pp, f"Slide {slide_num} / {total_slides}", size_pt=14, color=SKY, bold=True)
    set_notes(s, f"Chuyển sang {sec_num}: {sec_title}. {desc}")

# ==============================================================================
# DATA FROM DE CUONG TIN 6 - HKI - 2026-2027_Chuan_Hoa.docx (100% VERBATIM)
# ==============================================================================
MCQ_QUESTIONS = [
    (1, "Khi Minh nhìn thấy đèn giao thông chuyển sang màu xanh và các xe ở chiều đèn đỏ đã dừng lại, những gì Minh “thấy” đó được gọi là gì?",
     ["A. Thông tin", "B. Dữ liệu", "C. Kết quả xử lý", "D. Hiểu biết"], "B",
     "Những tín hiệu màu sắc, hình ảnh Minh thu nhận trực tiếp bằng mắt trước khi xử lí là dữ liệu."),
    (2, "Tờ báo bạn đang đọc được xem là gì trong mối quan hệ với thông tin và dữ liệu?",
     ["A. Thông tin, vì chứa tin tức và nội dung.",
      "B. Dữ liệu, vì chỉ là ký tự và hình ảnh.",
      "C. Vật mang tin, chứa dữ liệu để tạo thông tin khi đọc.",
      "D. Tri thức, vì cung cấp kiến thức cho người đọc."], "C",
     "Tờ báo là vật mang tin, chứa các chữ viết/hình ảnh (dữ liệu) giúp người đọc thu nhận thông tin."),
    (3, "Hoạt động ghi nhớ hoặc ghi chép thông tin ra giấy thuộc bước nào của quá trình xử lí thông tin?",
     ["A. Thu nhận thông tin.", "B. Lưu trữ thông tin.", "C. Xử lí thông tin.", "D. Truyền thông tin."], "B",
     "Ghi nhớ trong não hoặc ghi chép ra giấy là hoạt động lưu trữ thông tin."),
    (4, "Giác quan nào sau đây giúp con người thu nhận thông tin về màu sắc và ánh sáng?",
     ["A. Tai.", "B. Mắt.", "C. Mũi.", "D. Lưỡi."], "B",
     "Mắt (thị giác) giúp thu nhận thông tin dạng hình ảnh, màu sắc, ánh sáng."),
    (5, "Dãy các kí hiệu 0 và 1 dùng để biểu diễn một số được gọi là gì?",
     ["A. Dãy số.", "B. Dãy kí tự.", "C. Dãy bit.", "D. Dãy mã."], "C",
     "Mỗi kí hiệu 0 hoặc 1 là một bit; dãy các kí hiệu 0 và 1 gọi là dãy bit."),
    (6, "Một mạng máy tính thường gồm những thành phần chủ yếu nào?",
     ["A. Chỉ có máy tính và dây cáp.",
      "B. Thiết bị đầu cuối, thiết bị kết nối và phần mềm mạng.",
      "C. Chỉ có phần mềm và người dùng.",
      "D. Chỉ có Internet."], "B",
     "3 thành phần cơ bản: thiết bị đầu cuối, thiết bị kết nối và phần mềm mạng."),
    (7, "Hình ảnh bên minh họa điều gì về mạng máy tính?",
     ["A. Mạng máy tính chỉ dành cho hai người sử dụng.",
      "B. Mạng máy tính cho phép người dùng trao đổi dữ liệu.",
      "C. Mạng máy tính chỉ có thể kết nối qua đám mây.",
      "D. Mạng máy tính chỉ dùng để chơi game."], "B",
     "Hai máy tính kết nối qua mạng máy tính để chia sẻ và trao đổi dữ liệu."),
    (8, "Một văn phòng nhỏ có 3 máy tính và 1 máy in. Để tất cả các máy tính đều có thể in tài liệu trên máy in đó mà không cần di chuyển máy in, giải pháp nào phù hợp nhất?",
     ["A. Mua thêm 3 máy in cho mỗi máy tính.",
      "B. Kết nối 3 máy tính và máy in thành một mạng máy tính.",
      "C. Sao chép tài liệu vào USB rồi cắm vào máy tính có máy in.",
      "D. Gửi tài liệu qua email cho người dùng máy tính có máy in."], "B",
     "Mạng máy tính cho phép dùng chung tài nguyên phần cứng như máy in."),
    (9, "Một người dùng thường xuyên di chuyển giữa các phòng trong nhà và muốn duy trì kết nối Internet liên tục trên máy tính xách tay. Loại kết nối nào đáp ứng tốt nhất?",
     ["A. Kết nối có dây Ethernet.",
      "B. Kết nối không dây Wi-Fi.",
      "C. Kết nối qua cổng USB.",
      "D. Kết nối bằng cáp đồng trục truyền thống."], "B",
     "Kết nối không dây Wi-Fi giúp di chuyển linh hoạt mà vẫn duy trì kết nối mạng."),
    (10, "Đặc điểm nào sau đây cho thấy Internet không thuộc sở hữu của bất kỳ tổ chức hay cá nhân nào?",
     ["A. Tính toàn cầu.", "B. Tính tương tác.", "C. Tính không chủ sở hữu.", "D. Tính đa dạng."], "C",
     "Internet có tính không chủ sở hữu."),
    (11, "Một công ty muốn quảng bá sản phẩm mới đến hàng triệu khách hàng trên toàn thế giới. Đặc điểm nào của Internet giúp thực hiện điều này?",
     ["A. Tính lưu trữ.", "B. Tính ẩn danh.", "C. Tính toàn cầu.", "D. Tính cập nhật."], "C",
     "Tính toàn cầu giúp kết nối và truyền tải thông tin tới mọi nơi trên thế giới."),
    (12, "Một người cao tuổi muốn học cách dùng điện thoại thông minh bằng cách tìm các video hướng dẫn trên Internet. Họ đang tận dụng lợi ích nào của Internet?",
     ["A. Lợi ích cung cấp tiện ích đời sống.",
      "B. Lợi ích tìm kiếm và khai thác nguồn tài liệu phong phú.",
      "C. Lợi ích trao đổi thông tin nhanh chóng, hiệu quả.",
      "D. Lợi ích giải trí và thư giãn trực tuyến."], "B",
     "Tìm video hướng dẫn học tập thuộc lợi ích tìm kiếm và khai thác nguồn tài liệu phong phú."),
    (13, "Khi di chuyển con trỏ chuột vào một siêu liên kết, biểu tượng con trỏ chuột thường chuyển thành hình gì?",
     ["A. Hình đồng hồ cát", "B. Hình mũi tên", "C. Hình tam giác ngược", "D. Hình bàn tay"], "D",
     "Con trỏ chuột chuyển từ hình mũi tên sang hình bàn tay khi trỏ vào siêu liên kết."),
    (14, "Đâu là một ví dụ về trình duyệt web phổ biến?",
     ["A. Microsoft Word", "B. Google Chrome", "C. Youtube Music", "D. Windows 11"], "B",
     "Google Chrome là trình duyệt web; Word là soạn thảo, Windows 11 là hệ điều hành."),
    (15, "Bạn đang xem một trang web và thấy một từ hoặc cụm từ được gạch chân, có màu khác. Khi di chuyển chuột vào đó, con trỏ biến thành hình bàn tay. Bạn có thể làm gì?",
     ["A. Kéo thả để di chuyển nó.",
      "B. Nháy chuột để chuyển đến một trang hoặc nội dung liên quan khác.",
      "C. Sao chép văn bản đó.",
      "D. Xóa yếu tố đó khỏi trang."], "B",
     "Đó là siêu liên kết: nháy chuột để mở trang web hoặc nội dung liên quan."),
    (16, "Trong ngữ cảnh tìm kiếm thông tin trên Internet, “từ khoá” là gì?",
     ["A. Một địa chỉ website cụ thể.",
      "B. Một từ hoặc cụm từ liên quan đến nội dung cần tìm.",
      "C. Một phần mềm hỗ trợ tìm kiếm.",
      "D. Một tên người dùng để đăng nhập."], "B",
     "Từ khóa là từ hoặc cụm từ ngắn gọn đại diện cho nội dung cần tìm kiếm."),
    (17, "Mục đích của việc đặt từ khoá trong dấu ngoặc kép (“ ”) khi tìm kiếm là gì?",
     ["A. Để tăng số lượng kết quả tìm kiếm.",
      "B. Để thu hẹp phạm vi tìm kiếm và nhận kết quả chính xác hơn.",
      "C. Để tìm kiếm các từ đồng nghĩa.",
      "D. Để bỏ qua một số từ trong cụm từ khoá."], "B",
     "Đặt cụm từ trong dấu ngoặc kép giúp tìm chính xác đúng cụm từ đó, thu hẹp kết quả."),
    (18, "Mỗi địa chỉ thư điện tử có đặc điểm gì trên toàn cầu?",
     ["A. Có thể trùng lặp với nhiều người khác.",
      "B. Là duy nhất trên toàn cầu.",
      "C. Chỉ duy nhất trong cùng một quốc gia.",
      "D. Có thể thay đổi hàng ngày."], "B",
     "Mỗi địa chỉ email là duy nhất trên toàn cầu để tránh gửi nhầm thư."),
    (19, "Bạn đã tìm thấy một hình ảnh minh họa phù hợp cho bài tập trên Internet. Để lưu hình ảnh đó về máy tính, bạn sẽ làm gì sau khi nháy chuột phải vào hình ảnh?",
     ["A. Chọn “Sao chép hình ảnh”.",
      "B. Chọn “Mở hình ảnh trong thẻ mới”.",
      "C. Chọn “Lưu hình ảnh thành...”.",
      "D. Chọn “Kiểm tra”."], "C",
     "Chọn “Lưu hình ảnh thành...” (Save image as...) để tải tệp ảnh về máy tính."),
    (20, "Trong địa chỉ thư điện tử, phần “tên đăng nhập” do ai quy định?",
     ["A. Do nhà cung cấp dịch vụ quy định.",
      "B. Do người sử dụng tự chọn khi đăng kí.",
      "C. Do hệ thống tự động tạo ra.",
      "D. Do cơ quan quản lí mạng quy định."], "B",
     "Tên đăng nhập (trước kí tự @) do người dùng tự chọn (không trùng người khác)."),
    (21, "Phát biểu nào sau đây KHÔNG phải là đặc điểm của Internet?",
     ["A. Phạm vi hoạt động trên toàn cầu",
      "B. Có nhiều dịch vụ đa dạng và phong phú",
      "C. Không thuộc quyền sở hữu của ai",
      "D. Thông tin chính xác tuyệt đối"], "D",
     "Thông tin trên Internet rất phong phú nhưng không phải lúc nào cũng chính xác tuyệt đối."),
    (22, "Đâu KHÔNG phải là thiết bị kết nối?",
     ["A. Đường truyền dữ liệu", "B. Bộ chia", "C. Bộ chuyển mạch", "D. Máy tính"], "D",
     "Máy tính là thiết bị đầu cuối, không phải thiết bị kết nối."),
    (23, "Mạng máy tính gồm các thành phần nào?",
     ["A. Máy tính và thiết bị kết nối",
      "B. Thiết bị đầu cuối và thiết bị kết nối",
      "C. Thiết bị đầu cuối, thiết bị kết nối và phần mềm mạng",
      "D. Máy tính và phần mềm mạng"], "C",
     "Đủ 3 thành phần: thiết bị đầu cuối, thiết bị kết nối và phần mềm mạng."),
    (24, "Thiết bị nào sau đây KHÔNG phải thiết bị đầu cuối?",
     ["A. Máy tính", "B. Máy in", "C. Bộ định tuyến", "D. Máy quét"], "C",
     "Bộ định tuyến (Router) là thiết bị kết nối mạng."),
    (25, "Một máy tính bảng đang được kết nối với mạng không dây. Máy tính bảng là thành phần nào trong mạng máy tính?",
     ["A. Thiết bị đầu cuối", "B. Thiết bị kết nối", "C. Phần mềm mạng", "D. Thiết bị vào"], "A",
     "Máy tính bảng, điện thoại thông minh, máy tính đều là thiết bị đầu cuối."),
    (26, "Để kết nối với Internet, máy tính phải được cài đặt và cung cấp dịch vụ bởi:",
     ["A. Người quản trị mạng máy tính.",
      "B. Người quản trị mạng xã hội.",
      "C. Nhà cung cấp dịch vụ Internet.",
      "D. Một máy tính khác."], "C",
     "Nhà cung cấp dịch vụ Internet (ISP) như VNPT, Viettel, FPT..."),
]

TF_QUESTIONS = [
    (1, "Máy tính ngày nay đã trở thành một công cụ không thể thiếu trong nhiều lĩnh vực của đời sống. Nó có khả năng thực hiện các hoạt động xử lí thông tin một cách hiệu quả, từ việc tiếp nhận dữ liệu từ người dùng cho đến việc hiển thị kết quả. Để làm được điều đó, máy tính được cấu tạo từ nhiều thành phần khác nhau, mỗi thành phần đảm nhiệm một vai trò riêng biệt trong quá trình xử lí thông tin.",
     [
         ("a) Máy tính có khả năng thu nhận thông tin thông qua các thiết bị vào như bàn phím, chuột.", True),
         ("b) Bộ xử lí (CPU) của máy tính chịu trách nhiệm chính trong việc lưu trữ thông tin.", False),
         ("c) Màn hình và máy in là các thiết bị ra, có chức năng truyền thông tin đến người dùng.", True),
         ("d) Máy tính thực hiện quá trình xử lí thông tin thông qua sự phối hợp của bốn thành phần chính.", True),
     ],
     "a) Đúng; b) Sai (CPU thực hiện xử lí thông tin, bộ nhớ mới lưu trữ); c) Đúng; d) Đúng (thiết bị vào, bộ xử lí, bộ nhớ, thiết bị ra)."),
    (2, "Trong hệ thống máy tính, việc biểu diễn các con số là một trong những ứng dụng cơ bản của hệ nhị phân. Để máy tính có thể “hiểu” và thao tác với các giá trị số, mỗi con số sẽ được chuyển đổi thành một dãy các kí hiệu 0 và 1. Độ dài của dãy kí hiệu này phụ thuộc vào phạm vi của các số cần biểu diễn. Ví dụ, để biểu diễn các số từ 0 đến 7, chúng ta chỉ cần một dãy gồm ba kí hiệu nhị phân. Quá trình chuyển đổi này giúp máy tính xử lí dữ liệu số một cách hiệu quả.",
     [
         ("a) Để biểu diễn số 7 trong máy tính, cần ít nhất 3 kí hiệu 0 và 1.", True),
         ("b) Số 0 trong hệ nhị phân được biểu diễn bằng dãy 000 khi sử dụng 3 kí hiệu.", True),
         ("c) Việc biểu diễn các số trong máy tính luôn yêu cầu độ dài dãy kí hiệu nhị phân cố định, không phụ thuộc vào phạm vi số.", False),
         ("d) Các số từ 0 đến 7 có thể được biểu diễn bằng cách sử dụng phương pháp chia dãy số thành hai nửa (trái, phải) và ghi lại vị trí.", True),
     ],
     "a) Đúng (7 = 111); b) Đúng; c) Sai (độ dài phụ thuộc phạm vi số cần biểu diễn); d) Đúng (cách biểu diễn nhị phân trong SGK Tin 6)."),
    (3, "Một đặc điểm quan trọng khác của Internet là tính không chủ sở hữu. Internet là một mạng máy tính công cộng toàn cầu, không thuộc sở hữu hay do bất kì một tổ chức hoặc cá nhân nào điều hành. Điều này có nghĩa là không có một thực thể duy nhất nào kiểm soát toàn bộ Internet, mà nó được vận hành bởi sự hợp tác của hàng triệu mạng lưới và máy chủ trên khắp thế giới.",
     [
         ("a) Internet không thuộc sở hữu của một cá nhân hay tổ chức nào duy nhất.", True),
         ("b) Tính không chủ sở hữu có nghĩa là không có một thực thể nào kiểm soát toàn bộ Internet.", True),
         ("c) Chính phủ của các quốc gia là những người duy nhất điều hành và quản lý Internet.", False),
         ("d) Internet là một mạng máy tính riêng tư, chỉ dành cho một số người được cấp phép.", False),
     ],
     "a) Đúng; b) Đúng; c) Sai; d) Sai (Internet là mạng công cộng toàn cầu)."),
    (4, "Khi truy cập Internet, đặc biệt là đối với trẻ em và thanh thiếu niên, việc tìm kiếm và tiếp cận thông tin cần có sự giám sát. Trên mạng có cả những thông tin bổ ích, lành mạnh nhưng cũng tồn tại những nội dung độc hại, không phù hợp. Vì vậy, trước khi khám phá các trang web mới hoặc những chủ đề nhạy cảm, việc hỏi ý kiến người lớn hoặc bố mẹ là một hành động cần thiết để được hướng dẫn và bảo vệ.",
     [
         ("a) Tất cả thông tin trên Internet đều an toàn và phù hợp với mọi lứa tuổi.", False),
         ("b) Trẻ em và thanh thiếu niên nên hỏi ý kiến bố mẹ trước khi truy cập các trang web lạ.", True),
         ("c) Internet chỉ chứa thông tin bổ ích và không có nội dung độc hại.", False),
         ("d) Can thiệp quá mức của bố mẹ vào việc sử dụng Internet làm con cái mất quyền tự do.", False),
     ],
     "a) Sai; b) Đúng; c) Sai; d) Sai (theo đáp án đề cương: sự hướng dẫn của bố mẹ là cần thiết để bảo vệ trẻ em)."),
]

# ==============================================================================
# BUILD PRESENTATION
# ==============================================================================
def build():
    img_map = prepare_images()
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    TOTAL = 1 + 1 + len(MCQ_QUESTIONS) + 1 + len(TF_QUESTIONS)*2 + 1 + 4 + 1  # 43 slides
    sn = 0

    # --------------------------------------------------------------------------
    # SLIDE 1: TRANG BÌA
    # --------------------------------------------------------------------------
    sn += 1
    s1 = prs.slides.add_slide(blank); set_bg(s1, NAVY)
    gl = s1.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.55), Inches(11.7), Inches(0.08))
    gl.fill.solid(); gl.fill.fore_color.rgb = GOLD_BD; gl.line.fill.background()

    tb = s1.shapes.add_textbox(Inches(0.8), Inches(0.68), Inches(11.7), Inches(0.75))
    add_rich(tb.text_frame.paragraphs[0], "TRƯỜNG THCS TRẦN PHÚ  •  TỔ TOÁN – TIN HỌC", size_pt=26, color=SKY, bold=True)

    tb2 = s1.shapes.add_textbox(Inches(0.8), Inches(1.85), Inches(11.7), Inches(1.85))
    tf2 = tb2.text_frame; tf2.word_wrap = True
    add_rich(tf2.paragraphs[0], "ÔN TẬP ĐỀ CƯƠNG HỌC KÌ I", size_pt=46, color=GOLD_BD, bold=True)
    p2 = tf2.add_paragraph(); p2.space_before = Pt(6)
    add_rich(p2, "MÔN TIN HỌC 6  —  NĂM HỌC 2026 – 2027", size_pt=38, color=WHITE, bold=True)

    add_box(s1, 0.8, 4.05, 11.7, 2.75, [
        ("CẤU TRÚC ÔN TẬP (Cỡ chữ 30pt – Ẩn đáp án tương tác)", GOLD_BD, True),
        ("• Phần I: 26 câu Trắc nghiệm nhiều phương án lựa chọn", WHITE, False),
        ("• Phần II: 4 câu Trắc nghiệm Đúng / Sai (16 ý)", WHITE, False),
        ("• Phần III: 4 câu Tự luận trọng tâm & tính dung lượng", WHITE, False),
    ], bg=RGBColor(0x21, 0x43, 0x70), bd=SKY, size_pt=28, v_anchor=MSO_ANCHOR.MIDDLE, space_after=6)

    set_notes(s1, "Trang bìa Ôn tập Đề cương Tin học 6 HKI (2026-2027). Nguồn: DE CUONG TIN 6 - HKI - 2026-2027_Chuan_Hoa.docx. Nhấn Click chuột trên từng slide để hiện đáp án sau khi HS trả lời.")

    # --------------------------------------------------------------------------
    # SECTION I DIVIDER
    # --------------------------------------------------------------------------
    sn += 1
    add_section_slide(prs, "PHẦN I", "TRẮC NGHIỆM NHIỀU LỰA CHỌN",
                      "26 câu hỏi trọng tâm Học kì I",
                      "HS đọc đề, chọn nhanh phương án A / B / C / D → GV nhấn chuột hiện đáp án đúng!", sn, TOTAL)

    # --------------------------------------------------------------------------
    # 26 MCQ SLIDES (30pt!)
    # --------------------------------------------------------------------------
    for q_num, stem, opts, ans_letter, explain in MCQ_QUESTIONS:
        sn += 1
        s = prs.slides.add_slide(blank); set_bg(s)
        add_header(s, f"PHẦN I — CÂU {q_num}", f"TRẮC NGHIỆM • {q_num}/26", sn, TOTAL)

        has_img = q_num in img_map
        max_opt_len = max(len(o) for o in opts)

        if has_img:
            # Left column: question + 4 stacked options; Right column: clean image
            q_sz = 26 if len(stem) > 110 else 30
            q_h = 1.95 if len(stem) > 100 else 1.55
            add_box(s, 0.45, 1.15, 7.65, q_h, [f"**Câu {q_num}:** {stem}"],
                    bg=BG_Q, bd=BLUE, size_pt=q_sz, v_anchor=MSO_ANCHOR.MIDDLE)

            # Image frame on right
            imf = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.30), Inches(1.15), Inches(4.58), Inches(4.65))
            imf.adjustments[0] = 0.04
            imf.fill.solid(); imf.fill.fore_color.rgb = WHITE; imf.line.color.rgb = BORDER_LT
            add_pic_fit(s, img_map[q_num], 8.42, 1.27, 4.34, 4.41)

            # 4 stacked options on left
            opt_top = 1.15 + q_h + 0.14
            avail_h = 6.02 - opt_top
            opt_h = (avail_h - 0.24) / 4.0
            o_sz = 24 if max_opt_len > 48 else (26 if max_opt_len > 34 else 30)
            ans_overlay = None
            for idx, opt_txt in enumerate(opts):
                oy = opt_top + idx * (opt_h + 0.08)
                add_box(s, 0.45, oy, 7.65, opt_h, [opt_txt], bg=BG_OPT, bd=SKY, size_pt=o_sz, bold=False, color=NAVY)
                if opt_txt.startswith(ans_letter + "."):
                    ans_overlay = add_box(s, 0.45, oy, 7.65, opt_h, [(f"✓ {opt_txt}", GREEN, True)],
                                          bg=BG_ANS, bd=GREEN_BD, size_pt=o_sz, bd_pt=2.5)
            # Answer badge bottom right
            badge_ans = add_box(s, 8.30, 5.95, 4.58, 1.00, [(f"✓ Đáp án đúng: {ans_letter}", GREEN, True)],
                                bg=BG_ANS, bd=GREEN_BD, size_pt=30, bd_pt=2.5)
            anim_list = [ans_overlay, badge_ans] if ans_overlay else [badge_ans]
            # Animate both together? Just animate ans_overlay on click 1 and badge_ans on click 1? Simpler: animate ans_overlay only OR badge_ans!
            # Actually 1 click revealing ans_overlay (bright green highlight right on the correct option) is super clean!
            add_click_appear_animations(s, [ans_overlay] if ans_overlay else [badge_ans])
            if ans_overlay:
                # remove duplicate badge_ans so 1 click does it all cleanly
                sp = badge_ans._element
                sp.getparent().remove(sp)
        else:
            # Full-width layout at 30pt!
            q_sz = 28 if len(stem) > 135 else 30
            q_h = 2.05 if len(stem) > 125 else (1.75 if len(stem) > 75 else 1.45)
            add_box(s, 0.45, 1.15, 12.43, q_h, [f"**Câu {q_num}:** {stem}"],
                    bg=BG_Q, bd=BLUE, size_pt=q_sz, v_anchor=MSO_ANCHOR.MIDDLE)

            opt_top = 1.15 + q_h + 0.18
            avail_h = 6.95 - opt_top

            if max_opt_len <= 32:
                # 2x2 grid at full 30pt!
                box_w = 6.08
                box_h = min(1.85, (avail_h - 0.20) / 2.0)
                coords = [(0.45, opt_top), (6.80, opt_top), (0.45, opt_top + box_h + 0.20), (6.80, opt_top + box_h + 0.20)]
                ans_overlay = None
                for (ox, oy), opt_txt in zip(coords, opts):
                    add_box(s, ox, oy, box_w, box_h, [opt_txt], bg=BG_OPT, bd=SKY, size_pt=30, color=NAVY)
                    if opt_txt.startswith(ans_letter + "."):
                        ans_overlay = add_box(s, ox, oy, box_w, box_h, [(f"✓ {opt_txt}", GREEN, True)],
                                              bg=BG_ANS, bd=GREEN_BD, size_pt=30, bd_pt=2.5)
                add_click_appear_animations(s, [ans_overlay])
            else:
                # 4 full-width rows — fits 30pt effortlessly!
                opt_h = (avail_h - 0.30) / 4.0
                o_sz = 26 if max_opt_len > 75 else (28 if max_opt_len > 60 else 30)
                ans_overlay = None
                for idx, opt_txt in enumerate(opts):
                    oy = opt_top + idx * (opt_h + 0.10)
                    add_box(s, 0.45, oy, 12.43, opt_h, [opt_txt], bg=BG_OPT, bd=SKY, size_pt=o_sz, color=NAVY)
                    if opt_txt.startswith(ans_letter + "."):
                        ans_overlay = add_box(s, 0.45, oy, 12.43, opt_h, [(f"✓ {opt_txt}", GREEN, True)],
                                              bg=BG_ANS, bd=GREEN_BD, size_pt=o_sz, bd_pt=2.5)
                add_click_appear_animations(s, [ans_overlay])

        set_notes(s, f"Câu {q_num} — Đáp án đúng: {ans_letter}.\nGiải thích cho GV: {explain}")

    # --------------------------------------------------------------------------
    # SECTION II DIVIDER
    # --------------------------------------------------------------------------
    sn += 1
    add_section_slide(prs, "PHẦN II", "TRẮC NGHIỆM ĐÚNG / SAI",
                      "4 câu hỏi đọc hiểu (16 phát biểu a, b, c, d)",
                      "Slide 1 đọc đoạn thông tin (30pt) → Slide 2 xét từng ý a, b, c, d và nhấn chuột hiện kết quả ĐÚNG / SAI!", sn, TOTAL)

    # --------------------------------------------------------------------------
    # 4 TRUE/FALSE QUESTIONS (2 SLIDES EACH = 8 SLIDES)
    # --------------------------------------------------------------------------
    for tf_num, passage, stmts, tf_explain in TF_QUESTIONS:
        # Slide A: Reading Passage (30pt!)
        sn += 1
        sa = prs.slides.add_slide(blank); set_bg(sa)
        add_header(sa, f"PHẦN II — CÂU {tf_num}: ĐỌC ĐOẠN THÔNG TIN", f"ĐÚNG / SAI • CÂU {tf_num}/4", sn, TOTAL)
        p_sz = 28 if len(passage) > 360 else 30
        add_box(sa, 0.55, 1.30, 12.23, 5.50, [
            (f"Đọc kĩ đoạn thông tin sau để trả lời 4 ý a, b, c, d:", BLUE, True),
            passage,
        ], bg=BG_Q, bd=BLUE, size_pt=p_sz, v_anchor=MSO_ANCHOR.MIDDLE, space_after=14)
        set_notes(sa, f"Phần II - Câu {tf_num} (Đoạn thông tin). Cho HS đọc to hoặc đọc thầm 30 giây trước khi chuyển sang slide 4 phát biểu.")

        # Slide B: 4 Statements + 4 click-reveal ĐÚNG / SAI badges
        sn += 1
        sb = prs.slides.add_slide(blank); set_bg(sb)
        add_header(sb, f"PHẦN II — CÂU {tf_num}: CHỌN ĐÚNG HOẶC SAI", f"ĐÚNG / SAI • CÂU {tf_num}/4", sn, TOTAL)

        anim_badges = []
        row_h = 1.32
        for idx, (st_txt, is_true) in enumerate(stmts):
            ry = 1.20 + idx * (row_h + 0.14)
            st_sz = 24 if len(st_txt) > 95 else (26 if len(st_txt) > 78 else 28)
            add_box(sb, 0.45, ry, 10.35, row_h, [st_txt], bg=WHITE, bd=SKY, size_pt=st_sz, color=DARK)
            lbl = "ĐÚNG ✓" if is_true else "SAI ✗"
            bg_c = BG_ANS if is_true else BG_WRONG
            bd_c = GREEN_BD if is_true else RED
            tx_c = GREEN if is_true else RED
            b = add_box(sb, 10.95, ry, 1.93, row_h, [(lbl, tx_c, True)], bg=bg_c, bd=bd_c, size_pt=28, bd_pt=2.5)
            b.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
            anim_badges.append(b)

        add_click_appear_animations(sb, anim_badges)
        set_notes(sb, f"Phần II - Câu {tf_num} — Đáp án:\n{tf_explain}")

    # --------------------------------------------------------------------------
    # SECTION III DIVIDER
    # --------------------------------------------------------------------------
    sn += 1
    add_section_slide(prs, "PHẦN III", "CÂU HỎI TỰ LUẬN",
                      "4 câu hỏi trọng tâm (Lý thuyết & Bài tập tính dung lượng)",
                      "HS thảo luận / viết nhanh ra nháp → GV nhấn chuột hiện đáp án chuẩn từng phần!", sn, TOTAL)

    # --------------------------------------------------------------------------
    # 4 ESSAY SLIDES (30pt!)
    # --------------------------------------------------------------------------
    # Câu 1 TL
    sn += 1
    se1 = prs.slides.add_slide(blank); set_bg(se1)
    add_header(se1, "PHẦN III — TỰ LUẬN CÂU 1", "TỰ LUẬN • 1/4", sn, TOTAL)
    add_box(se1, 0.45, 1.25, 12.43, 1.45, ["**Câu 1:** Máy tìm kiếm là gì?"], bg=BG_Q, bd=BLUE, size_pt=32)
    a_e1 = add_box(se1, 0.45, 3.00, 12.43, 3.85, [
        ("✎ Đáp án chuẩn:", GREEN, True),
        "Máy tìm kiếm là một **Website đặc biệt**, giúp người sử dụng **tìm kiếm thông tin trên Internet** một cách nhanh chóng, hiệu quả thông qua các **từ khóa**.",
    ], bg=BG_ANS, bd=GREEN_BD, size_pt=30, space_after=12, bd_pt=2.0)
    add_click_appear_animations(se1, [a_e1])
    set_notes(se1, "Tự luận Câu 1: Máy tìm kiếm là một Website đặc biệt giúp tìm kiếm thông tin trên Internet nhanh chóng, hiệu quả thông qua từ khóa (ví dụ: Google, Bing...).")

    # Câu 2 TL (Ưu điểm & Nhược điểm side-by-side)
    sn += 1
    se2 = prs.slides.add_slide(blank); set_bg(se2)
    add_header(se2, "PHẦN III — TỰ LUẬN CÂU 2", "TỰ LUẬN • 2/4", sn, TOTAL)
    add_box(se2, 0.45, 1.18, 12.43, 1.15, ["**Câu 2:** Nêu ưu điểm, nhược điểm của thư điện tử?"], bg=BG_Q, bd=BLUE, size_pt=30)
    a_e2a = add_box(se2, 0.45, 2.50, 6.08, 4.42, [
        ("✓ ƯU ĐIỂM:", GREEN, True),
        "• Thời gian gửi và nhận nhanh.",
        "• Có thể gửi 1 lúc cho nhiều người.",
        "• Có thể gửi kèm tệp.",
        "• Lưu trữ và tìm kiếm thư dễ dàng.",
        "• Chi phí thấp.",
    ], bg=BG_ANS, bd=GREEN_BD, size_pt=26, v_anchor=MSO_ANCHOR.TOP, space_after=6, bd_pt=2.0)
    a_e2b = add_box(se2, 6.80, 2.50, 6.08, 4.42, [
        ("⚠ NHƯỢC ĐIỂM:", RED, True),
        "• Phải kết nối mạng mới dùng được.",
        "• Có thể kèm theo vi-rút máy tính.",
        "• Có thể bị làm phiền bởi thư rác.",
        "• Có thể bị lừa đảo bởi các thư giả mạo.",
    ], bg=BG_WARN, bd=GOLD_BD, size_pt=26, v_anchor=MSO_ANCHOR.TOP, space_after=8, bd_pt=2.0)
    add_click_appear_animations(se2, [a_e2a, a_e2b])
    set_notes(se2, "Tự luận Câu 2: Click 1 hiện 5 ưu điểm; Click 2 hiện 4 nhược điểm của thư điện tử.")

    # Câu 3 TL (Bài toán đổi GB -> MB)
    sn += 1
    se3 = prs.slides.add_slide(blank); set_bg(se3)
    add_header(se3, "PHẦN III — TỰ LUẬN CÂU 3", "TỰ LUẬN • 3/4", sn, TOTAL)
    add_box(se3, 0.45, 1.22, 12.43, 1.75, [
        "**Câu 3:** Một thẻ nhớ **2 GB** chứa được khoảng bao nhiêu bản nhạc? Biết rằng mỗi bản nhạc có dung lượng khoảng **4 MB**."
    ], bg=BG_Q, bd=BLUE, size_pt=30)
    a_e3 = add_box(se3, 0.45, 3.20, 12.43, 3.70, [
        ("✎ Bài giải:", GREEN, True),
        "• Đổi: **2 GB = 2 × 1024 MB = 2048 MB**",
        "• Số bản nhạc có thể lưu trữ trong thẻ nhớ là:",
        ("      2048 : 4 = 512 (bản nhạc)", BLUE, True),
        ("• Đáp số: 512 bản nhạc.", RED, True),
    ], bg=BG_ANS, bd=GREEN_BD, size_pt=29, v_anchor=MSO_ANCHOR.MIDDLE, space_after=6, bd_pt=2.0)
    add_click_appear_animations(se3, [a_e3])
    set_notes(se3, "Tự luận Câu 3: Nhấn mạnh quy đổi chuẩn 1 GB = 1024 MB (tránh lỗi HS nhân 1000). Đáp số: 512 bản nhạc.")

    # Câu 4 TL (Đường truyền có dây vs không dây)
    sn += 1
    se4 = prs.slides.add_slide(blank); set_bg(se4)
    add_header(se4, "PHẦN III — TỰ LUẬN CÂU 4", "TỰ LUẬN • 4/4", sn, TOTAL)
    add_box(se4, 0.45, 1.22, 12.43, 1.75, [
        "**Câu 4:** Theo em trong 2 loại đường truyền **có dây** và **không dây** thì loại nào có ưu điểm hơn? Lấy ví dụ minh họa."
    ], bg=BG_Q, bd=BLUE, size_pt=30)
    a_e4 = add_box(se4, 0.45, 3.20, 12.43, 3.70, [
        ("✎ Đáp án gợi ý:", GREEN, True),
        "• **Đường truyền không dây** có nhiều ưu điểm hơn: các thiết bị trong mạng có thể **linh hoạt thay đổi vị trí** mà vẫn duy trì kết nối mạng.",
        ("• Ví dụ: Trên xe khách, hành khách có thể sử dụng điện thoại di động truy cập Internet mà không cần dây nối.", BLUE, False),
    ], bg=BG_ANS, bd=GREEN_BD, size_pt=28, v_anchor=MSO_ANCHOR.MIDDLE, space_after=10, bd_pt=2.0)
    add_click_appear_animations(se4, [a_e4])
    set_notes(se4, "Tự luận Câu 4: Câu hỏi mở có tiêu chí chấp nhận — HS nêu được tính linh hoạt di chuyển của mạng không dây và lấy được 1 ví dụ thực tế đúng (xe khách, quán cà phê, các phòng trong nhà...).")

    # --------------------------------------------------------------------------
    # FINAL SUMMARY SLIDE
    # --------------------------------------------------------------------------
    sn += 1
    sf = prs.slides.add_slide(blank); set_bg(sf)
    add_header(sf, "TỔNG KẾT & LƯU Ý KHI LÀM BÀI THI HKI", "CHÚC CÁC EM THI TỐT!", sn, TOTAL)
    add_box(sf, 0.45, 1.28, 12.43, 5.60, [
        ("⚠ 4 ĐIỀU CẦN NHỚ TRƯỚC KHI VÀO PHÒNG THI:", GOLD, True),
        "1. Đọc kĩ từ khóa phủ định (**KHÔNG phải**) trong câu trắc nghiệm.",
        "2. Phân biệt rõ: **Thiết bị đầu cuối** (máy tính, máy in, máy quét) và **Thiết bị kết nối** (bộ chia, bộ chuyển mạch, bộ định tuyến, đường truyền).",
        "3. Phần **Đúng / Sai**: đọc kĩ đoạn thông tin gốc trước khi đánh dấu từng ý.",
        "4. Tự luận tính dung lượng: nhớ quy đổi **1 GB = 1024 MB**.",
    ], bg=BG_WARN, bd=GOLD_BD, size_pt=28, v_anchor=MSO_ANCHOR.MIDDLE, space_after=12, bd_pt=2.0)
    set_notes(sf, "Tổng kết buổi ôn tập Đề cương Tin học 6 HKI. Chúc các em làm bài kiểm tra đạt kết quả cao!")

    assert sn == TOTAL, f"Expected {TOTAL} slides, got {sn}"
    prs.save(OUT_PPTX)
    print(f"SAVED TIN 6 PPTX ({sn} slides):", OUT_PPTX)

if __name__ == '__main__':
    build()
