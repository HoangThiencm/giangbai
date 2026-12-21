# -*- coding: utf-8 -*-
import os
import docx
from docx.shared import Pt, Mm, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

RED = RGBColor(0xFF, 0x00, 0x00)
BLACK = RGBColor(0x00, 0x00, 0x00)


def set_font(run, size=13, bold=False, italic=False, color=BLACK, name="Times New Roman"):
    run.font.name = name
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run.font.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), name)
    rFonts.set(qn("w:hAnsi"), name)
    rFonts.set(qn("w:cs"), name)
    rFonts.set(qn("w:eastAsia"), name)


def add_p(doc, parts, align=WD_ALIGN_PARAGRAPH.JUSTIFY, size=13, bold=False, italic=False,
          indent=True, space_before=1.5, space_after=2.5, line_spacing=1.18, keep_with_next=False):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.line_spacing = line_spacing
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.first_line_indent = Inches(0.5) if (indent and align not in (WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.RIGHT)) else Inches(0)
    pf.keep_with_next = keep_with_next

    if isinstance(parts, str):
        r = p.add_run(parts)
        set_font(r, size=size, bold=bold, italic=italic)
    else:
        for item in parts:
            if isinstance(item, str):
                r = p.add_run(item)
                set_font(r, size=size, bold=bold, italic=italic)
            else:
                text, kw = item
                r = p.add_run(text)
                set_font(
                    r,
                    size=kw.get("size", size),
                    bold=kw.get("bold", bold),
                    italic=kw.get("italic", italic),
                    color=kw.get("color", BLACK),
                )
    return p


def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = OxmlElement("w:tcMar")
    for m, val in [("top", top), ("bottom", bottom), ("left", left), ("right", right)]:
        node = OxmlElement(f"w:{m}")
        node.set(qn("w:w"), str(val))
        node.set(qn("w:type"), "dxa")
        tcMar.append(node)
    tcPr.append(tcMar)


def set_cell_shading(cell, fill_hex):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_table_borders(table, color="000000", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def remove_table_borders(table):
    set_table_borders(table, color="FFFFFF", sz="0", val="none")


def set_repeat_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    trPr.append(tblHeader)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    cantSplit = OxmlElement("w:cantSplit")
    trPr.append(cantSplit)


def set_table_fixed_layout(table, col_widths_mm):
    tblPr = table._tbl.tblPr
    tblLayout = parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>')
    tblPr.append(tblLayout)
    total_dxa = sum(int(round(w * 56.6929)) for w in col_widths_mm)
    tblW = parse_xml(f'<w:tblW {nsdecls("w")} w:w="{total_dxa}" w:type="dxa"/>')
    tblPr.append(tblW)
    tblGrid = table._tbl.tblGrid
    if tblGrid is not None:
        table._tbl.remove(tblGrid)
    new_grid = OxmlElement("w:tblGrid")
    for w in col_widths_mm:
        gc = OxmlElement("w:gridCol")
        gc.set(qn("w:w"), str(int(round(w * 56.6929))))
        new_grid.append(gc)
    table._tbl.insert(1, new_grid)
    for row in table.rows:
        for j, w in enumerate(col_widths_mm):
            tcPr = row.cells[j]._tc.get_or_add_tcPr()
            for old in tcPr.findall(qn("w:tcW")):
                tcPr.remove(old)
            tcW = OxmlElement("w:tcW")
            tcW.set(qn("w:w"), str(int(round(w * 56.6929))))
            tcW.set(qn("w:type"), "dxa")
            tcPr.append(tcW)


def add_centered_rule(container, width_mm=45, sz="6", space_after_pt=0):
    tbl = container.add_table(rows=1, cols=1)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_fixed_layout(tbl, [width_mm])

    tblPr = tbl._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
        f'<w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'<w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

    row = tbl.rows[0]
    trPr = row._tr.get_or_add_trPr()
    trHeight = OxmlElement("w:trHeight")
    trHeight.set(qn("w:val"), "40")
    trHeight.set(qn("w:hRule"), "exact")
    trPr.append(trHeight)

    cell = row.cells[0]
    set_cell_margins(cell, 0, 0, 0, 0)
    p = cell.paragraphs[0]
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    p.paragraph_format.line_spacing = Pt(2)
    set_font(p.add_run(""), size=2)

    if space_after_pt > 0:
        sp = container.add_paragraph()
        sp.paragraph_format.space_before = Pt(0)
        sp.paragraph_format.space_after = Pt(space_after_pt)
        sp.paragraph_format.line_spacing = Pt(2)
        set_font(sp.add_run(""), size=2)


def add_page_number_footer(section):
    section.different_first_page_header_footer = True
    footer = section.footer
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(0)
    r1 = p.add_run()
    set_font(r1, size=11)
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    r1._r.append(fldChar1)
    r1._r.append(instrText)
    r1._r.append(fldChar2)
    r1._r.append(fldChar3)


def build_report(out_docx):
    doc = docx.Document()

    # A4 Portrait, NĐ 30/2020/NĐ-CP margins (Top 20, Bottom 20, Left 30, Right 15 mm -> 165mm width)
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Mm(20)
    sec.bottom_margin = Mm(20)
    sec.left_margin = Mm(30)
    sec.right_margin = Mm(15)
    add_page_number_footer(sec)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)

    # Top-right Form label
    p_form = doc.add_paragraph()
    p_form.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_form.paragraph_format.space_before = Pt(0)
    p_form.paragraph_format.space_after = Pt(6)
    p_form.paragraph_format.line_spacing = 1.05
    set_font(p_form.add_run("Mẫu số PC04"), size=11, bold=True)
    set_font(p_form.add_run("\n(Ban hành kèm theo Nghị định số 105/2025/NĐ-CP ngày 15/5/2025 của Chính phủ)"), size=10, italic=True)

    # Header 2-col table (65mm + 100mm = 165mm)
    hdr = doc.add_table(rows=1, cols=2)
    hdr.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr.autofit = False
    remove_table_borders(hdr)
    set_table_fixed_layout(hdr, [65, 100])

    c_left, c_right = hdr.rows[0].cells[0], hdr.rows[0].cells[1]
    set_cell_margins(c_left, 0, 0, 0, 0)
    set_cell_margins(c_right, 0, 0, 0, 0)

    p1 = c_left.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p1.paragraph_format.space_before = Pt(0)
    p1.paragraph_format.space_after = Pt(1)
    p1.paragraph_format.line_spacing = 1.1
    set_font(p1.add_run("UBND XÃ XUÂN ĐÔNG"), size=12)

    p2 = c_left.add_paragraph()
    p2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p2.paragraph_format.space_before = Pt(0)
    p2.paragraph_format.space_after = Pt(2)
    p2.paragraph_format.line_spacing = 1.1
    set_font(p2.add_run("TRƯỜNG THCS TRẦN PHÚ"), size=12, bold=True)

    add_centered_rule(c_left, width_mm=26, sz="6", space_after_pt=0)

    p3 = c_left.add_paragraph()
    p3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3.paragraph_format.space_before = Pt(4)
    p3.paragraph_format.space_after = Pt(0)
    set_font(p3.add_run("Số: "), size=13)
    set_font(p3.add_run("..."), size=13, color=RED)
    set_font(p3.add_run("/BC-THCS.TP"), size=13)

    pr1 = c_right.paragraphs[0]
    pr1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr1.paragraph_format.space_before = Pt(0)
    pr1.paragraph_format.space_after = Pt(1)
    pr1.paragraph_format.line_spacing = 1.1
    set_font(pr1.add_run("CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM"), size=12, bold=True)

    pr2 = c_right.add_paragraph()
    pr2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr2.paragraph_format.space_before = Pt(0)
    pr2.paragraph_format.space_after = Pt(2)
    pr2.paragraph_format.line_spacing = 1.1
    set_font(pr2.add_run("Độc lập - Tự do - Hạnh phúc"), size=13, bold=True)

    add_centered_rule(c_right, width_mm=56, sz="6", space_after_pt=0)

    pr3 = c_right.add_paragraph()
    pr3.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr3.paragraph_format.space_before = Pt(4)
    pr3.paragraph_format.space_after = Pt(0)
    set_font(pr3.add_run("Xuân Đông, ngày 14 tháng 12 năm 2026"), size=13, italic=True)

    # Title
    add_p(doc, "BÁO CÁO", align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True, indent=False,
          space_before=12, space_after=2, line_spacing=1.15, keep_with_next=True)
    add_p(doc, "Kết quả thực hiện công tác phòng cháy, chữa cháy, cứu nạn, cứu hộ\ncuối năm 2026",
          align=WD_ALIGN_PARAGRAPH.CENTER, size=13.5, bold=True, indent=False,
          space_before=0, space_after=3, line_spacing=1.15, keep_with_next=True)
    add_centered_rule(doc, width_mm=52, sz="6", space_after_pt=6)

    # Kính gửi (2-col table, clean hanging indent)
    kg = doc.add_table(rows=1, cols=2)
    kg.alignment = WD_TABLE_ALIGNMENT.CENTER
    kg.autofit = False
    remove_table_borders(kg)
    set_table_fixed_layout(kg, [36, 129])
    set_row_cant_split(kg.rows[0])

    kg_l, kg_r = kg.rows[0].cells[0], kg.rows[0].cells[1]
    set_cell_margins(kg_l, 20, 40, 0, 50)
    set_cell_margins(kg_r, 20, 40, 20, 0)

    p_kgl = kg_l.paragraphs[0]
    p_kgl.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p_kgl.paragraph_format.space_before = Pt(0)
    p_kgl.paragraph_format.space_after = Pt(0)
    p_kgl.paragraph_format.line_spacing = 1.2
    set_font(p_kgl.add_run("Kính gửi:"), size=13, italic=True)

    recipients = [
        "- Ủy ban nhân dân xã Xuân Đông (qua Công an xã Xuân Đông);",
        "- Phòng Cảnh sát PCCC và CNCH – Công an thành phố Đồng Nai (Đội CC&CNCH khu vực 8);",
        "- Phòng Văn hóa – Xã hội xã Xuân Đông.",
    ]
    for idx, rec in enumerate(recipients):
        p_r = kg_r.paragraphs[0] if idx == 0 else kg_r.add_paragraph()
        p_r.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_r.paragraph_format.space_before = Pt(0)
        p_r.paragraph_format.space_after = Pt(2)
        p_r.paragraph_format.line_spacing = 1.2
        p_r.paragraph_format.left_indent = Mm(4)
        p_r.paragraph_format.first_line_indent = Mm(-4)
        set_font(p_r.add_run(rec), size=13)

    # Thông tin chung của cơ sở (chỉ tách CS1 và CS2 ở phần này)
    add_p(doc, [
        ("Tên cơ sở: ", {"bold": True}),
        ("Trường Trung học cơ sở Trần Phú (đơn vị sự nghiệp công lập, lĩnh vực Giáo dục).", {}),
    ], space_before=6)
    add_p(doc, [
        ("Người đứng đầu cơ sở: ", {"bold": True}),
        ("Ông Bùi Ngọc Nam – Chức vụ: Hiệu trưởng – Điện thoại: 0975.685.166.", {}),
    ])
    add_p(doc, [
        ("Địa điểm và quy mô cơ sở:", {"bold": True}),
    ], space_after=1)
    add_p(doc,
          "- Cơ sở 1: Ấp Bể Bạc (Ấp 7), xã Xuân Đông, thành phố Đồng Nai (đưa vào hoạt động năm 2010). Tổng diện tích sử dụng, xây dựng: 7.900 m², gồm: khu Hiệu bộ (tầng trệt) 100 m², Thư viện 120 m², khu phòng học 2.304 m², phòng Tin học 52 m² và sân phục vụ PCCC khoảng 200 m².")
    add_p(doc, [
        ("- Cơ sở 2: ", {}),
        ("...", {"color": RED}),
        (", xã Xuân Đông, thành phố Đồng Nai (đưa vào hoạt động năm ", {}),
        ("...", {"color": RED}),
        ("). Tổng diện tích sử dụng, xây dựng: ", {}),
        ("...", {"color": RED}),
        (" m², gồm các khối nhà: ", {}),
        ("...", {"color": RED}),
        (".", {}),
    ])
    add_p(doc,
          "Thực hiện khoản 2 Điều 14 Nghị định số 105/2025/NĐ-CP ngày 15/5/2025 của Chính phủ quy định chi tiết một số điều và biện pháp thi hành Luật Phòng cháy, chữa cháy và cứu nạn, cứu hộ số 55/2024/QH15; Kế hoạch số 01/KH-UBND ngày 06/01/2026 của UBND xã Xuân Đông, Trường THCS Trần Phú báo cáo kết quả thực hiện công tác phòng cháy, chữa cháy, cứu nạn, cứu hộ (PCCC và CNCH) cuối năm 2026 (từ ngày 01/01/2026 đến ngày 14/12/2026) của nhà trường như sau:")

    # SECTION I (dùng chung toàn trường)
    add_p(doc, "I. KẾT QUẢ THỰC HIỆN CÔNG TÁC PHÒNG CHÁY, CHỮA CHÁY, CỨU NẠN, CỨU HỘ",
          bold=True, indent=False, space_before=8, space_after=4, keep_with_next=True)

    # 1. Hồ sơ và tổ chức lực lượng
    add_p(doc, "1. Hồ sơ quản lý, tổ chức lực lượng và triển khai công tác PCCC tại đơn vị",
          bold=True, indent=True, space_before=3, space_after=2, keep_with_next=True)
    add_p(doc,
          "- Ban hành kế hoạch, quy định và hồ sơ theo dõi PCCC: Căn cứ Kế hoạch số 01/KH-UBND ngày 06/01/2026 của UBND xã Xuân Đông, nhà trường đã ban hành Kế hoạch số 06/KH-THCS.TP ngày 07/01/2026 về thực hiện công tác đảm bảo an toàn PCCC và CNCH năm 2026; duy trì thực hiện Quyết định số 03/QĐ-PCCC.TP ngày 01/10/2025 ban hành Nội quy an toàn PCCC và CNCH, Quyết định số 02/QĐ-PCCC.TP ngày 01/10/2025 phân công 09 giáo viên, nhân viên phụ trách công tác PCCC và CNCH và Phương án chữa cháy, CNCH cơ sở (Mẫu số PC06 theo Nghị định số 105/2025/NĐ-CP).")
    add_p(doc, [
        ("- Kiện toàn lực lượng và huấn luyện nghiệp vụ PCCC, CNCH: Duy trì Đội PCCC cơ sở của nhà trường (21 đội viên theo Phiếu thông tin cơ sở ngày 01/10/2025, Đội trưởng là ông Bùi Ngọc Nam – Hiệu trưởng). Thực hiện Kế hoạch số 2132/KH-PC07-KV8 ngày 04/11/2026 của Phòng Cảnh sát PCCC và CNCH – Công an thành phố Đồng Nai, nhà trường đã ban hành Công văn số 01/PCCC-ĐK ngày 04/11/2026 cử 20 người (03 người đứng đầu cơ sở và 17 thành viên Đội PCCC cơ sở, danh sách tại Phụ lục kèm theo) tham gia huấn luyện, bồi dưỡng nghiệp vụ PCCC, CNCH định kỳ năm 2026 (kết quả kiểm tra nghiệp vụ: ", {}),
        ("...", {"color": RED}),
        ("/20 người đạt yêu cầu).", {}),
    ])
    add_p(doc,
          "- Công tác tuyên truyền, tập huấn và diễn tập phương án: Trong năm 2026, nhà trường tổ chức tuyên truyền thường xuyên, rộng khắp (trên 12 buổi tuyên truyền lồng ghép trong các buổi sinh hoạt dưới cờ, sinh hoạt lớp, họp hội đồng sư phạm, phát thanh học đường, bảng tin và các nhóm Zalo phụ huynh, học sinh) cho 100% CBGVNV và học sinh; tích hợp kiến thức, kỹ năng PCCC và CNCH vào giảng dạy theo Thông tư số 06/2022/TT-BGDĐT, hưởng ứng Ngày toàn dân PCCC 04/10/2026 và duy trì mạng lưới “Tuyên truyền viên nhí” về PCCC. Đồng thời, nhà trường đã tổ chức 01 buổi diễn tập phương án chữa cháy và thoát nạn cho CBGVNV và học sinh toàn trường (tiếp nối Kế hoạch tập huấn số 73/KH-PCCC.TP).")
    add_p(doc,
          "- Công tác tự kiểm tra an toàn PCCC: Nhà trường duy trì nghiêm túc chế độ tự kiểm tra an toàn PCCC định kỳ hằng tháng (12 lượt/năm theo Kế hoạch số 06/KH-THCS.TP) và kiểm tra đột xuất trước các dịp lễ, Tết theo Mẫu số PC02 (tiếp nối Biên bản tự kiểm tra số 01/BB-PCCC.TP ngày 15/8/2025), kịp thời rà soát hệ thống điện, nguồn lửa, nguồn nhiệt và lối thoát nạn.")
    add_p(doc, [
        ("- Về bảo hiểm cháy, nổ bắt buộc: Nhà trường đã mua bảo hiểm cháy, nổ bắt buộc tại Công ty Cổ phần Bảo hiểm Viễn Đông – Chi nhánh Đồng Nai theo Giấy chứng nhận số 25-03-11-020303-0033364, tổng số tiền bảo hiểm 9.174.194.000 đồng (nhà xưởng: 8.865.874.625 đồng; máy móc: 308.319.376 đồng), tổng phí bảo hiểm 5.045.807 đồng, thời hạn từ 08 giờ 00 ngày 01/11/2025 đến 08 giờ 00 ngày 01/11/2026 (tình trạng tái tục giai đoạn 2026 – 2027: ", {}),
        ("...", {"color": RED}),
        (").", {}),
    ])
    add_p(doc,
          "- Khai báo, cập nhật dữ liệu trên Hệ thống Cơ sở dữ liệu về PCCC, CNCH và truyền tin báo cháy: Nhà trường đã khai báo đầy đủ các thông tin về PCCC theo quy định và tiếp tục rà soát, cập nhật định kỳ trong năm 2026.")

    # 2. Nội dung về CSVC, hệ thống và phương tiện PCCC
    add_p(doc, "2. Cơ sở vật chất, trang bị và tình trạng hoạt động của hệ thống, phương tiện PCCC và CNCH",
          bold=True, indent=True, space_before=4, space_after=2, keep_with_next=True)
    add_p(doc,
          "- Hệ thống giao thông phục vụ chữa cháy: Khuôn viên nhà trường có đường ra vào cổng rộng 6 m, cổng vào cao 3 m, rộng 4 – 5 m; tuyến đường hành lang bê tông rộng 4 m bao quanh trường, sân bên trong và bên ngoài phục vụ PCCC khoảng 200 m², xe chữa cháy di chuyển và tiếp cận thuận lợi.")
    add_p(doc,
          "- Hệ thống điện phục vụ phòng cháy và chữa cháy: Sử dụng hệ thống điện lưới 3 pha 220V cấp cho các tầng phòng học, có aptomat bảo vệ từng khu vực.")
    add_p(doc,
          "- Nguồn nước chữa cháy: Nhà trường có 01 bể nước dùng cho công tác PCCC dung tích 20 m³, nguồn nước duy trì ổn định, xe chữa cháy tiếp cận lấy nước được (khu vực lân cận không có sông, hồ, ao, suối).")
    add_p(doc,
          "- Tình trạng trang bị, bảo trì và hoạt động của hệ thống, phương tiện PCCC và CNCH (tổng hợp theo Biên bản nghiệm thu bảo trì ngày 02/11/2025 của HKD Cơ sở PCCC Xuân Lộc, Sổ theo dõi phương tiện PCCC và Báo cáo rà soát ngày 01/4/2026):",
          keep_with_next=True)

    # Table 1: Phương tiện PCCC dùng chung toàn trường (total width 165mm)
    t1_headers = [
        "STT",
        "Tên hệ thống, phương tiện PCCC và CNCH",
        "Số lượng",
        "Tình trạng hoạt động",
        "Ngày kiểm tra, bảo dưỡng gần nhất",
    ]
    t1_rows = [
        ("1", "Bình chữa cháy xách tay (11 bình bột MFZ8, 12 bình khí CO2 MT5, 06 bình khí CO2 MT3)",
         "29 bình\n(rà soát 01/4/2026: 28 bình)",
         "Hoạt động tốt",
         "02/11/2025 – 11/11/2025"),
        ("2", "Hệ thống báo cháy tự động (cấp năm 2022: 01 tủ trung tâm tại khu Hiệu bộ, nút ấn, đầu báo cháy tại phòng học)",
         "01 bộ",
         "Hoạt động tốt",
         "01/4/2026"),
        ("3", "Hệ thống cấp nước chữa cháy và chữa cháy bằng nước (01 tủ điều khiển, 03 trụ bơm, 13 hộp đựng ống dây/tủ họng nước, 13 đầu vòi/họng tiếp nước)",
         "01 hệ thống",
         "Máy bơm nước bị hư",
         "01/4/2026"),
        ("4", "Hệ thống chống sét đánh thẳng",
         "01 bộ",
         "Đã bảo trì, đo kiểm tra, hoạt động tốt",
         "02/11/2025 – 11/11/2025"),
        ("5", "Hệ thống đèn chiếu sáng sự cố, chỉ dẫn thoát nạn",
         "12 bộ",
         "Hoạt động tốt",
         "01/4/2026"),
        ("6", "Dụng cụ phá dỡ thô sơ và phương tiện CNCH (đèn pin, rìu, xà beng, búa tạ, kìm cộng lực, thang, cuốc, xẻng, quần áo bảo hộ, ủng)",
         "10 loại\n(08 dụng cụ, 02 bộ bảo hộ, 02 đôi ủng)",
         "Hoạt động tốt (giao Bảo vệ quản lý)",
         "Theo dõi thường xuyên"),
    ]

    t1 = doc.add_table(rows=len(t1_rows) + 1, cols=5)
    t1.alignment = WD_TABLE_ALIGNMENT.CENTER
    t1.autofit = False
    set_table_borders(t1, color="000000", sz="4")
    widths_t1 = [10, 62, 26, 37, 30]
    set_table_fixed_layout(t1, widths_t1)

    hr1 = t1.rows[0]
    set_repeat_header(hr1)
    set_row_cant_split(hr1)
    for j, htxt in enumerate(t1_headers):
        cell = hr1.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, 60, 60, 60, 60)
        set_cell_shading(cell, "F2F2F2")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.1
        set_font(p.add_run(htxt), size=11, bold=True)

    for i, rdata in enumerate(t1_rows):
        row = t1.rows[i + 1]
        set_row_cant_split(row)
        for j, val in enumerate(rdata):
            cell = row.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, 50, 50, 60, 60)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (0, 2, 4) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.1
            set_font(p.add_run(val), size=10.5, color=BLACK)

    add_p(doc,
          "- Tình trạng duy trì điều kiện an toàn phòng cháy trong sử dụng nguồn lửa, nguồn nhiệt, thiết bị điện, chất dễ cháy, nổ: Nhà trường thực hiện nghiêm túc, bảo đảm an toàn theo quy định; trong suốt năm 2026 không để xảy ra vụ cháy, nổ, tai nạn, sự cố nào.",
          space_before=5)

    # SECTION II
    add_p(doc, "II. KẾT QUẢ THỰC HIỆN CÁC YÊU CẦU, KIẾN NGHỊ CỦA CƠ QUAN CÓ THẨM QUYỀN VÀ TỒN TẠI",
          bold=True, indent=False, space_before=8, space_after=4, keep_with_next=True)
    add_p(doc, "1. Kết quả thực hiện các yêu cầu, kiến nghị của cơ quan có thẩm quyền",
          bold=True, indent=True, space_before=2, space_after=2, keep_with_next=True)
    add_p(doc,
          "- Trong năm 2026 (qua đợt kiểm tra của cơ quan PCCC tháng 8/2026 và quá trình tự kiểm tra định kỳ), nhà trường đảm bảo tốt các điều kiện an toàn PCCC tại đơn vị, chấp hành nghiêm các quy định của pháp luật và không có vi phạm hành chính bị xử lý.")

    add_p(doc, "2. Các tồn tại, hạn chế hiện nay",
          bold=True, indent=True, space_before=3, space_after=2, keep_with_next=True)
    add_p(doc,
          "- Hiện nhà trường vẫn chưa nhận được văn bản thẩm duyệt, thiết kế, hồ sơ hoàn công và văn bản chấp thuận kết quả nghiệm thu về PCCC đối với công trình hệ thống PCCC được đầu tư, cấp mới năm 2022 (nhà trường đã liên hệ các cấp và có văn bản báo cáo UBND xã Xuân Đông).")
    add_p(doc, [
        ("- Máy bơm nước thuộc hệ thống cấp nước chữa cháy của nhà trường bị hư hỏng (đã báo cáo tại Báo cáo số 82/BC-PCCC.TP ngày 10/11/2025 và Báo cáo rà soát ngày 01/4/2026; tình trạng khắc phục đến tháng 12/2026: ", {}),
        ("...", {"color": RED}),
        (").", {}),
    ])
    add_p(doc,
          "- Một số hạng mục (29 bình chữa cháy xách tay, hệ thống chống sét đánh thẳng bảo trì ngày 02/11/2025 và Giấy chứng nhận bảo hiểm cháy, nổ bắt buộc hết hạn ngày 01/11/2026) đã đến chu kỳ kiểm tra, bảo dưỡng và tái tục cho giai đoạn 2026 – 2027.")

    # SECTION III
    add_p(doc, "III. ĐỀ XUẤT, KIẾN NGHỊ ĐỐI VỚI CƠ QUAN QUẢN LÝ",
          bold=True, indent=False, space_before=8, space_after=4, keep_with_next=True)
    add_p(doc,
          "1. Đề nghị các cấp có thẩm quyền sớm cung cấp cho Trường THCS Trần Phú hồ sơ hoàn công và văn bản nghiệm thu về PCCC đối với công trình trang bị hệ thống PCCC năm 2022 để hoàn thiện hồ sơ quản lý theo quy định.")
    add_p(doc,
          "2. Đề nghị Ủy ban nhân dân xã Xuân Đông quan tâm hỗ trợ bố trí kinh phí trang bị mới hoặc sửa chữa 01 máy bơm nước phục vụ hệ thống cấp nước chữa cháy; đồng thời xem xét hỗ trợ kinh phí bảo dưỡng, nạp sạc phương tiện PCCC và tái tục bảo hiểm cháy, nổ bắt buộc cho nhà trường.")
    add_p(doc,
          "3. Đề nghị Công an xã Xuân Đông và Đội CC&CNCH khu vực 8 tiếp tục quan tâm hướng dẫn chuyên môn, hỗ trợ công tác cập nhật thông tin trên Hệ thống Cơ sở dữ liệu về PCCC, CNCH và phối hợp tổ chức tuyên truyền, tập huấn, diễn tập phương án chữa cháy, thoát nạn cho CBGVNV và học sinh trong năm 2027.")

    add_p(doc,
          "Trên đây là Báo cáo kết quả thực hiện công tác phòng cháy, chữa cháy, cứu nạn, cứu hộ cuối năm 2026 của Trường THCS Trần Phú. Kính trình các cơ quan có thẩm quyền xem xét, tổng hợp./.",
          keep_with_next=True)

    # Signature block
    sig = doc.add_table(rows=1, cols=2)
    sig.alignment = WD_TABLE_ALIGNMENT.CENTER
    sig.autofit = False
    remove_table_borders(sig)
    set_table_fixed_layout(sig, [85, 80])
    set_row_cant_split(sig.rows[0])

    sc_left, sc_right = sig.rows[0].cells[0], sig.rows[0].cells[1]
    set_cell_margins(sc_left, 80, 0, 0, 0)
    set_cell_margins(sc_right, 80, 0, 0, 0)

    pl = sc_left.paragraphs[0]
    pl.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pl.paragraph_format.space_before = Pt(4)
    pl.paragraph_format.space_after = Pt(2)
    pl.paragraph_format.line_spacing = 1.15
    set_font(pl.add_run("Nơi nhận:"), size=12, bold=True, italic=True)

    for line in [
        "- Như trên;",
        "- Ban Giám hiệu nhà trường;",
        "- Ban Chỉ đạo, Đội PCCC cơ sở;",
        "- Lưu: VT, Hồ sơ PCCC.",
    ]:
        p_nn = sc_left.add_paragraph()
        p_nn.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p_nn.paragraph_format.space_before = Pt(0)
        p_nn.paragraph_format.space_after = Pt(1)
        p_nn.paragraph_format.line_spacing = 1.1
        set_font(p_nn.add_run(line), size=11)

    pr = sc_right.paragraphs[0]
    pr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr.paragraph_format.space_before = Pt(4)
    pr.paragraph_format.space_after = Pt(2)
    set_font(pr.add_run("NGƯỜI ĐỨNG ĐẦU CƠ SỞ\nHIỆU TRƯỞNG"), size=13, bold=True)

    pr_note = sc_right.add_paragraph()
    pr_note.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr_note.paragraph_format.space_before = Pt(0)
    pr_note.paragraph_format.space_after = Pt(36)
    set_font(pr_note.add_run("(Ký, ghi rõ họ tên và đóng dấu)"), size=11, italic=True)

    pr_name = sc_right.add_paragraph()
    pr_name.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pr_name.paragraph_format.space_before = Pt(0)
    pr_name.paragraph_format.space_after = Pt(0)
    set_font(pr_name.add_run("Bùi Ngọc Nam"), size=13, bold=True)

    # Page break -> Phụ lục danh sách 20 người
    doc.add_page_break()
    add_p(doc, "PHỤ LỤC", align=WD_ALIGN_PARAGRAPH.CENTER, size=14, bold=True, indent=False,
          space_before=0, space_after=2, keep_with_next=True)
    add_p(doc, "DANH SÁCH NGƯỜI ĐỨNG ĐẦU CƠ SỞ VÀ THÀNH VIÊN ĐỘI PCCC CƠ SỞ\nTHAM GIA HUẤN LUYỆN NGHIỆP VỤ PCCC, CNCH NĂM 2026",
          align=WD_ALIGN_PARAGRAPH.CENTER, size=13, bold=True, indent=False,
          space_before=0, space_after=2, keep_with_next=True)
    add_p(doc, [
        ("(Kèm theo Báo cáo số ", {"italic": True, "size": 12}),
        ("...", {"italic": True, "size": 12, "color": RED}),
        ("/BC-THCS.TP ngày 14 tháng 12 năm 2026 của Trường THCS Trần Phú)", {"italic": True, "size": 12}),
    ], align=WD_ALIGN_PARAGRAPH.CENTER, indent=False, space_before=0, space_after=8, keep_with_next=True)

    members = [
        ("1", "Bùi Ngọc Nam", "1978", "030778008534", "13/04/2021", "Người đứng đầu cơ sở"),
        ("2", "Đinh Văn Đông", "1977", "051077001191", "09/04/2021", "Người đứng đầu cơ sở"),
        ("3", "Nguyễn Ngọc Nam", "1981", "075081001686", "20/04/2021", "Người đứng đầu cơ sở"),
        ("4", "Đinh Tiên Cộng", "1986", "075086011548", "18/08/2022", "Thành viên Đội PCCC cơ sở"),
        ("5", "Trần Hữu Đức", "1985", "042085008981", "16/09/2024", "Thành viên Đội PCCC cơ sở"),
        ("6", "Trần Thanh Thiện", "1979", "075079001512", "21/04/2021", "Thành viên Đội PCCC cơ sở"),
        ("7", "Lương Văn Dũng", "1982", "040082011748", "12/08/2021", "Thành viên Đội PCCC cơ sở"),
        ("8", "Trần Văn Bẩu", "1982", "080382000765", "13/04/2021", "Thành viên Đội PCCC cơ sở"),
        ("9", "Trần Sáng", "1989", "075089014841", "10/05/2021", "Thành viên Đội PCCC cơ sở"),
        ("10", "Nguyễn Hoàng Giáp", "1986", "089086015861", "26/01/2026", "Thành viên Đội PCCC cơ sở"),
        ("11", "Ngô Thị Thu Hà", "1983", "075183001894", "16/12/2022", "Thành viên Đội PCCC cơ sở"),
        ("12", "Nguyễn Thị Hằng", "1985", "030185022106", "21/11/2025", "Thành viên Đội PCCC cơ sở"),
        ("13", "Nguyễn Ngọc Lan Anh", "1986", "030186012673", "03/08/2020", "Thành viên Đội PCCC cơ sở"),
        ("14", "Trần Thị Thuận", "1987", "027187008531", "24/06/2022", "Thành viên Đội PCCC cơ sở"),
        ("15", "Phạm Thị Hồng Huệ", "1980", "042180005824", "21/06/2021", "Thành viên Đội PCCC cơ sở"),
        ("16", "Trần Thị Hoài Nga", "1988", "075188016549", "10/08/2021", "Thành viên Đội PCCC cơ sở"),
        ("17", "Nguyễn Thị Mỹ", "1985", "040185018277", "07/02/2025", "Thành viên Đội PCCC cơ sở"),
        ("18", "Nguyễn Thụy Ngọc Bích", "1985", "075185015159", "23/07/2025", "Thành viên Đội PCCC cơ sở"),
        ("19", "Lê Anh Tuấn", "1979", "020579003045", "19/04/2021", "Thành viên Đội PCCC cơ sở"),
        ("20", "Nguyễn Xuân Vũ", "1979", "042079004312", "05/08/2022", "Thành viên Đội PCCC cơ sở"),
    ]

    t2 = doc.add_table(rows=len(members) + 1, cols=6)
    t2.alignment = WD_TABLE_ALIGNMENT.CENTER
    t2.autofit = False
    set_table_borders(t2, color="000000", sz="4")
    widths_t2 = [11, 40, 15, 28, 22, 49]
    set_table_fixed_layout(t2, widths_t2)
    t2_headers = ["STT", "Họ và tên", "Năm sinh", "Số CCCD", "Ngày cấp", "Đối tượng"]

    hr2 = t2.rows[0]
    set_repeat_header(hr2)
    set_row_cant_split(hr2)
    for j, htxt in enumerate(t2_headers):
        cell = hr2.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_margins(cell, 50, 50, 50, 50)
        set_cell_shading(cell, "F2F2F2")
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        set_font(p.add_run(htxt), size=10.5, bold=True)

    for i, m in enumerate(members):
        row = t2.rows[i + 1]
        set_row_cant_split(row)
        for j, val in enumerate(m):
            cell = row.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_margins(cell, 38, 38, 50, 50)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in (0, 2, 3, 4) else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            set_font(p.add_run(val), size=10.5)

    add_p(doc, "Tổng cộng: 20 người (03 người đứng đầu cơ sở, 17 thành viên Đội PCCC cơ sở).",
          bold=True, italic=True, indent=False, space_before=6, space_after=4)

    os.makedirs(os.path.dirname(out_docx), exist_ok=True)
    doc.save(out_docx)
    print("Saved:", out_docx)


if __name__ == "__main__":
    out = "TROLYTHIEN/8_TAO_BAO_CAO/Ket_qua/14.12/Bao_Cao_PCCC_CNCH_Cuoi_Nam_2026_Mau_PC04_THCS_Tran_Phu.docx"
    build_report(out)
