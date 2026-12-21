# -*- coding: utf-8 -*-
import os
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_DOCX = os.path.join(OUT_DIR, 'Phieu_Phan_Bien_Tham_Dinh_De_CKI_Toan_6_7_8_9_14_12.docx')

NAVY = RGBColor(0x1B, 0x36, 0x5D)
RED  = RGBColor(0xC0, 0x39, 0x2B)
GREEN = RGBColor(0x14, 0x5A, 0x32)
GOLD = RGBColor(0xB7, 0x6E, 0x00)
DARK = RGBColor(0x1A, 0x1A, 0x1A)

def set_cell_bg(cell, hex_col):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_col}"/>'))

def set_table_borders(tbl, color="BFBFBF", sz="4"):
    tblPr = tbl._tbl.tblPr
    borders = parse_xml(f'''
    <w:tblBorders {nsdecls("w")}>
      <w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
      <w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>
    </w:tblBorders>''')
    tblPr.append(borders)

def set_cell_margins(cell, top=80, bottom=80, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement('w:tcMar')
    for m, val in [('top', top), ('bottom', bottom), ('left', left), ('right', right)]:
        node = OxmlElement(f'w:{m}')
        node.set(qn('w:w'), str(val)); node.set(qn('w:type'), 'dxa')
        tcMar.append(node)
    tcPr.append(tcMar)

def add_page_number_field(run):
    fld1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instr = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fld2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fld3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fld1); run._r.append(instr); run._r.append(fld2); run._r.append(fld3)

def setup_header_footer(section):
    section.different_first_page_header_footer = False
    # Header: 2-col table with bottom border #5B9BD5
    hdr = section.header
    htbl = hdr.add_table(rows=1, cols=2, width=Cm(17.5))
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    htbl._tbl.tblPr.append(parse_xml(f'''
    <w:tblBorders {nsdecls("w")}>
      <w:top w:val="none"/><w:left w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>
      <w:bottom w:val="single" w:sz="6" w:space="0" w:color="5B9BD5"/>
    </w:tblBorders>'''))
    c0, c1 = htbl.rows[0].cells
    p0 = c0.paragraphs[0]; r0 = p0.add_run("Trường THCS Trần Phú")
    r0.font.name = "Times New Roman"; r0.font.size = Pt(11)
    p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p1.add_run("Giáo viên: Hoàng Tấn Thiên")
    r1.font.name = "Times New Roman"; r1.font.size = Pt(11)

    # Footer: 3-col table with top border #5B9BD5
    ftr = section.footer
    ftbl = ftr.add_table(rows=1, cols=3, width=Cm(17.5))
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    ftbl._tbl.tblPr.append(parse_xml(f'''
    <w:tblBorders {nsdecls("w")}>
      <w:bottom w:val="none"/><w:left w:val="none"/><w:right w:val="none"/><w:insideH w:val="none"/><w:insideV w:val="none"/>
      <w:top w:val="single" w:sz="6" w:space="0" w:color="5B9BD5"/>
    </w:tblBorders>'''))
    widths = [Cm(7.0), Cm(4.375), Cm(6.125)]
    for i, w in enumerate(widths): ftbl.rows[0].cells[i].width = w
    fp0 = ftbl.rows[0].cells[0].paragraphs[0]
    fr0 = fp0.add_run("Tổ Toán – Tin | Thẩm định đề CKI")
    fr0.font.name = "Times New Roman"; fr0.font.size = Pt(11)
    fp1 = ftbl.rows[0].cells[1].paragraphs[0]; fp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr1a = fp1.add_run("- Trang "); fr1a.font.name = "Times New Roman"; fr1a.font.size = Pt(11)
    fr1b = fp1.add_run(); fr1b.font.name = "Times New Roman"; fr1b.font.size = Pt(11); add_page_number_field(fr1b)
    fr1c = fp1.add_run(" -"); fr1c.font.name = "Times New Roman"; fr1c.font.size = Pt(11)
    fp2 = ftbl.rows[0].cells[2].paragraphs[0]; fp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fr2 = fp2.add_run("Năm học: 2026-2027")
    fr2.font.name = "Times New Roman"; fr2.font.size = Pt(11)

def add_p(doc, text="", bold=False, italic=False, color=DARK, size=13, align=WD_ALIGN_PARAGRAPH.JUSTIFY, indent=0, space_before=0, space_after=4):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.15
    if indent: pf.first_line_indent = Cm(indent)
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"; r.font.size = Pt(size)
        r.font.bold = bold; r.font.italic = italic; r.font.color.rgb = color
    return p

def add_bullet(doc, lead, body, lead_color=NAVY):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.left_indent = Cm(0.6); pf.space_before = Pt(1); pf.space_after = Pt(4); pf.line_spacing = 1.15
    r1 = p.add_run("• " + lead)
    r1.font.name = "Times New Roman"; r1.font.size = Pt(13); r1.font.bold = True; r1.font.color.rgb = lead_color
    r2 = p.add_run(body)
    r2.font.name = "Times New Roman"; r2.font.size = Pt(13); r2.font.color.rgb = DARK
    return p

def build():
    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0); sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.8); sec.bottom_margin = Cm(1.8)
    sec.left_margin = Cm(2.0); sec.right_margin = Cm(1.5)
    setup_header_footer(sec)

    # Admin header table
    atbl = doc.add_table(rows=1, cols=2)
    atbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = atbl.rows[0].cells
    p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p0.add_run("TRƯỜNG THCS TRẦN PHÚ\n"); r.font.name="Times New Roman"; r.font.size=Pt(12)
    r = p0.add_run("TỔ TOÁN – TIN"); r.font.name="Times New Roman"; r.font.size=Pt(12); r.font.bold=True
    p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p1.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM\n"); r.font.name="Times New Roman"; r.font.size=Pt(12); r.font.bold=True
    r = p1.add_run("Độc lập – Tự do – Hạnh phúc"); r.font.name="Times New Roman"; r.font.size=Pt(12); r.font.bold=True; r.font.underline=True

    add_p(doc, "PHIẾU PHẢN BIỆN, THẨM ĐỊNH BỘ ĐỀ KIỂM TRA CUỐI HỌC KÌ I", bold=True, color=NAVY, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=10, space_after=2)
    add_p(doc, "Môn: Toán 6, 7, 8, 9 (Đợt rà soát sau chỉnh sửa – Ngày 14/12/2026)", italic=True, color=DARK, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

    add_p(doc, "I. TỔNG HỢP KẾT LUẬN THẨM ĐỊNH THEO KHỐI LỚP", bold=True, color=NAVY, size=13, space_before=6, space_after=4)

    # Summary Table
    t = doc.add_table(rows=5, cols=4)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(t, "5B9BD5", "4")
    headers = ["Khối lớp", "Hồ sơ thẩm định (14.12)", "Kết luận", "Nội dung cần xử lý / lưu ý"]
    rows_data = [
        ("Toán 6", "Ma trận (2), Đề Chính thức, Dự phòng, HSHN (đã rà lại bản gửi mới)", "Chính thức & Dự phòng: CÓ THỂ SỬ DỤNG\nHSHN: CẦN CHỈNH SỬA (đã xuất bản sửa)", "1) HDC HSHN ghi nhầm tiêu đề Tự luận (7,0đ → 4,0đ).\n2) Bản đặc tả HSHN lệch 4 mã câu & thừa 1 ý TL2b.\n3) Góp ý nhỏ Bài 5 Dự phòng: “bị trừ -15 000 đồng”."),
        ("Toán 7", "Ma trận (2), Đề & HDC Chính thức, Dự phòng, HSHN (6 tệp)", "CẦN CHỈNH SỬA", "1) LỖI ĐỎ Bài 3c Dự phòng: Đề hỏi mức Tốt (4/18), HDC giải mức Đạt (6/18).\n2) Đề & HDC HSHN nhảy số Bài 1 → 3 → 4.\n3) Ma trận HSHN gõ nhầm 20 → 2,0.\n4) HDC Chính thức Bài 4a lặp từ “thì”.\n5) ⚠ Cảnh báo kiểm tra MathType ký hiệu góc trên Word."),
        ("Toán 8", "Ma trận (1), Đề & HDC Chính thức, Dự phòng (4 tệp)", "CÓ THỂ SỬ DỤNG", "Kiến thức, đáp án, thang điểm 10,0đ đạt 100%.\n⚠ Cảnh báo: Đề chính thức dùng 34 công thức MathType (Bài 1d bị ẩn ngoặc khi xuất PDF) — đã xác minh hiện đủ trên Word, nhưng cần kiểm tra kỹ khi in/chuyển máy."),
        ("Toán 9", "Đề Dự phòng, Đề HSHN (thiếu Đề Chính thức & Ma trận)", "Dự phòng & HSHN: CÓ THỂ SỬ DỤNG\n(Chưa đủ hồ sơ đối chiếu toàn khối)", "1) Hai đề hiện có đạt 100% kiến thức & OMML sạch.\n2) Thiếu Đề chính thức & Ma trận trong thư mục 14.12.\n3) Kiểm tra lại tên GV ký (Trần Sáng vs tên file T.Thiên)."),
    ]
    col_w = [Cm(2.0), Cm(4.2), Cm(3.8), Cm(7.5)]
    for ci, h in enumerate(headers):
        cell = t.rows[0].cells[ci]; cell.width = col_w[ci]; set_cell_bg(cell, "1B365D"); set_cell_margins(cell)
        p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h); r.font.name="Times New Roman"; r.font.size=Pt(12); r.font.bold=True; r.font.color.rgb=RGBColor(0xFF,0xFF,0xFF)
    for ri, rvals in enumerate(rows_data, start=1):
        bg = "F2F7FC" if ri % 2 == 1 else "FFFFFF"
        for ci, val in enumerate(rvals):
            cell = t.rows[ri].cells[ci]; cell.width = col_w[ci]; set_cell_bg(cell, bg); set_cell_margins(cell)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER if ci in (0,2) else WD_ALIGN_PARAGRAPH.LEFT
            r = p.add_run(val); r.font.name="Times New Roman"; r.font.size=Pt(11.5)
            if ci == 0: r.font.bold = True; r.font.color.rgb = NAVY
            elif ci == 2:
                r.font.bold = True
                r.font.color.rgb = RED if "CẦN CHỈNH SỬA" in val else GREEN

    # Section II: Detailed 4-element evidence
    add_p(doc, "II. PHẢN BIỆN CHI TIẾT THEO BẰNG CHỨNG 4 THÀNH TỐ", bold=True, color=NAVY, size=13, space_before=10, space_after=4)

    # TOAN 6
    add_p(doc, "1. Khối Toán 6", bold=True, color=NAVY, size=13, space_before=4, space_after=2)
    add_bullet(doc, "Chỗ đạt: ", "Đề chính thức, Đề dự phòng và Ma trận chính thức (đã sửa) đạt chuẩn 100% về kiến thức, thang điểm 10,0đ (40% NB – 30% TH – 20% VD – 10% VDC), sử dụng 100% Word Equation (OMML) sạch.", GREEN)
    add_bullet(doc, "[Lỗi Đỏ 1 — HDC HSHN] ", "Vị trí: ĐỀ_HSHN_HDC_CKI_TOÁN_6_2026_2027.docx (phần HDC, mục II) → Quan sát: Tiêu đề ghi “II. PHẦN TỰ LUẬN (7,0 điểm)” trong khi Phần I đã là 6,0 điểm và tổng cuối bảng HDC là 4,0 điểm → Phân tích: Mâu thuẫn tổng điểm (6,0 + 7,0 = 13,0đ) → Kiến nghị: Sửa thành “II. PHẦN TỰ LUẬN (4,0 điểm)”.", RED)
    add_bullet(doc, "[Lỗi Đỏ 2 — Bản đặc tả HSHN] ", "Vị trí: MA_TRAN_HSHN_CKI_TOAN_6_2026_2027.docx (Mục III) → Quan sát: Khung ma trận và Đề HSHN có 8 ý tự luận (1a, 1b, 1c, 2a, 2b, 2c, 3a, 3b), nhưng Bản đặc tả sót mã cũ thành 9 ý (thừa TL2b lũy thừa; ghi sai TL2d thay vì TL2c, TL4b thay vì TL3b, TL2c thay vì TL2b) → Phân tích: Không thống nhất giữa Ma trận – Bản đặc tả – Đề thi → Kiến nghị: Xóa TL2b thừa và chỉnh khớp đúng 8 mã câu (đã hỗ trợ xuất bản sửa tại Ket_qua/14.12/TOAN 6/).", RED)
    add_bullet(doc, "[Góp ý nhỏ — Đề dự phòng & Đề HSHN] ", "Đề dự phòng Bài 5 ghi “mỗi sản phẩm bị lỗi bị trừ -15 000 đồng” nên chỉnh thành “được tính -15 000 đồng” hoặc “bị trừ 15 000 đồng” cho chuẩn ngữ nghĩa. Đề HSHN nên rút gọn 23 dòng chấm thừa sau Bài 3 và bổ sung dấu chấm cuối Bài 1c.", GOLD)

    # TOAN 7
    add_p(doc, "2. Khối Toán 7", bold=True, color=NAVY, size=13, space_before=6, space_after=2)
    add_bullet(doc, "Chỗ đạt: ", "Ma trận chính thức cân đối đúng 10,0 điểm (40% NB – 30% TH – 30% VD). Đáp án 24 câu trắc nghiệm (Chính thức & Dự phòng) và các bài tính toán Bài 1, 2, 5, 6 chính xác.", GREEN)
    add_bullet(doc, "[Lỗi Đỏ 1 — Lệch đề & sai đáp án Dự phòng] ", "Vị trí: Đề dự phòng & HDC dự phòng Toán 7 – Bài 3c → Quan sát: Đề hỏi tỉ lệ bạn nam nấu ăn mức “Tốt” (4 bạn / tổng 18 bạn), nhưng HDC lại tính cho mức “Đạt” (6·100/18 = 33,(3)%) → Phân tích: Đáp án sai hoàn toàn so với câu hỏi đề bài; kết quả đúng cho mức Tốt là 4·100/18 = 22,(2)% → Kiến nghị: Sửa HDC Bài 3c thành 22,(2)% (hoặc sửa đề hỏi mức Đạt).", RED)
    add_bullet(doc, "[Lỗi Đỏ 2 — Nhảy số bài Đề HSHN] ", "Vị trí: Đề HSHN & HDC HSHN Toán 7 → Quan sát: Phần Tự luận đánh số Bài 1 → Bài 3 → Bài 4 (bị mất Bài 2); tiêu đề HDC ghi “I. TRẮC NGHIỆM. 6,0 điểm)” thiếu dấu mở ngoặc “(” → Phân tích: Gây hoang mang cho học sinh hòa nhập tưởng đề in thiếu bài → Kiến nghị: Đánh lại số thứ tự Bài 1, Bài 2, Bài 3 và sửa dấu ngoặc tiêu đề HDC.", RED)
    add_bullet(doc, "[Lỗi Đỏ 3 — Sai số học Ma trận HSHN] ", "Vị trí: MA TRAN DE HOA NHAP TOAN 7 CKI NH26-27.docx (hàng Tổng số điểm, cột Thông hiểu TL) → Quan sát: Ghi “20” thay vì “2,0” → Kiến nghị: Sửa thành “2,0”.", RED)
    add_bullet(doc, "[Lỗi trình bày — HDC Chính thức Bài 4a] ", "Đề cho “Hai góc đối đỉnh thì....”, HDC ghi điền “thì bằng nhau” (bị lặp từ “thì”) → Kiến nghị: Sửa thành “bằng nhau”.", GOLD)
    add_bullet(doc, "[⚠ Cảnh báo kiểm tra MathType trên Word] ", "Toàn bộ 6 tệp Đề & HDC Toán 7 sử dụng công thức MathType (WMF); khi xuất PDF tự động bị ẩn dấu mũ góc (xOy, yOz, BAE, BKE, MID, KIP...). Đề nghị Tổ trưởng & GV kiểm tra trực tiếp hiển thị trên máy in trước khi nhân bản, hoặc chuyển sang Word Equation (OMML) để bảo đảm không lỗi font khi chuyển máy.", GOLD)

    # TOAN 8
    add_p(doc, "3. Khối Toán 8", bold=True, color=NAVY, size=13, space_before=6, space_after=2)
    add_bullet(doc, "Chỗ đạt: ", "Cả Đề chính thức, Đề dự phòng và 2 bản HDC đều chính xác 100% về kiến thức, đáp án, thang điểm 10,0đ. Đề dự phòng và 2 bản HDC đã dùng Word Equation (OMML) rất sạch.", GREEN)
    add_bullet(doc, "[⚠ Cảnh báo kiểm tra MathType trên Word — Đề chính thức] ", "Đề chính thức Toán 8 vẫn dùng 34 đối tượng MathType (WMF); khi xuất PDF, Bài 1d bị ẩn 2 cặp dấu ngoặc đơn (đã được Tổ trưởng xác minh vẫn hiển thị đúng A = (x + 1)² + x(2 - x) khi mở trực tiếp trên Word). Khuyến nghị in trực tiếp từ máy đã kiểm tra hiển thị hoặc chuyển sang OMML để tránh rủi ro mất ngoặc trên máy in khác. Ngoài ra, bổ sung ô tổng “100%” ở cuối hàng Tỉ lệ chung trong Ma trận.", GOLD)

    # TOAN 9
    add_p(doc, "4. Khối Toán 9", bold=True, color=NAVY, size=13, space_before=6, space_after=2)
    add_bullet(doc, "Chỗ đạt: ", "Đề dự phòng và Đề hòa nhập Toán 9 dùng 100% OMML sạch, tự giải độc lập đúng 100% toàn bộ câu trắc nghiệm và tự luận, thang điểm chuẩn 10,0đ.", GREEN)
    add_bullet(doc, "[Thiếu hồ sơ & thống nhất người ký] ", "Thư mục 14.12/TOAN 9 chưa có Đề chính thức và Ma trận – Bản đặc tả nên chưa thể đối soát trùng lặp giữa Đề chính thức và Đề dự phòng. Đồng thời, kiểm tra lại tên GV ra đề trong khung ký (“Trần Sáng”) so với tên tệp (“T.Thiên”) cho thống nhất.", GOLD)

    # Signature table
    add_p(doc, "", space_before=8)
    stbl = doc.add_table(rows=2, cols=2)
    stbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    sc0, sc1 = stbl.rows[0].cells
    p = sc0.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("DUYỆT CỦA BAN GIÁM HIỆU"); r.font.name="Times New Roman"; r.font.size=Pt(12); r.font.bold=True
    p = sc1.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("TỔ TRƯỞNG CHUYÊN MÔN\n\n\n\nHoàng Tấn Thiên"); r.font.name="Times New Roman"; r.font.size=Pt(12); r.font.bold=True

    doc.save(OUT_DOCX)
    print("SAVED PHAN BIEN DOCX:", OUT_DOCX)

if __name__ == '__main__':
    build()
