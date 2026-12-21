# -*- coding: utf-8 -*-
"""
Tạo 2 trang bìa Word trang trọng (chuẩn A4, đóng khung viền đôi nghệ thuật)
cho 2 Kế hoạch Bồi dưỡng thường xuyên năm học 2026 - 2027:
1. Bìa Kế hoạch BDTX Cá nhân - Hoàng Tấn Thiên
2. Bìa Kế hoạch BDTX Tổ Toán - Tin học
"""

from pathlib import Path
import docx
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn

COLOR_NAVY = RGBColor(31, 78, 121)     # Xanh dương đậm trang trọng (#1F4E79)
COLOR_RED_DARK = RGBColor(192, 0, 0)   # Đỏ đô nổi bật (#C00000)
COLOR_BLACK = RGBColor(0, 0, 0)
COLOR_GRAY = RGBColor(89, 89, 89)


def set_page_border_double(section, color_hex="1F4E79"):
    """Thêm khung viền trang đôi chuẩn OOXML tính theo vùng văn bản (offsetFrom='text')
    để khung nằm gọn trong vùng an toàn máy in (cách mép trái ~23mm, trên/dưới/phải ~14mm),
    tuyệt đối không bị cắt khung hay đụng lề khi in ấn và đóng gáy."""
    sectPr = section._sectPr
    old_pgBorders = sectPr.find(qn('w:pgBorders'))
    if old_pgBorders is not None:
        sectPr.remove(old_pgBorders)

    pgBorders = parse_xml(
        f'<w:pgBorders {nsdecls("w")} w:offsetFrom="text">\n'
        f'  <w:top w:val="double" w:sz="18" w:space="18" w:color="{color_hex}"/>\n'
        f'  <w:left w:val="double" w:sz="18" w:space="18" w:color="{color_hex}"/>\n'
        f'  <w:bottom w:val="double" w:sz="18" w:space="18" w:color="{color_hex}"/>\n'
        f'  <w:right w:val="double" w:sz="18" w:space="18" w:color="{color_hex}"/>\n'
        f'</w:pgBorders>'
    )

    pgMar = sectPr.find(qn('w:pgMar'))
    if pgMar is not None:
        pgMar.addnext(pgBorders)
    else:
        sectPr.append(pgBorders)


def set_table_no_borders(table):
    tblPr = table._tbl.tblPr
    old_borders = tblPr.find(qn('w:tblBorders'))
    if old_borders is not None:
        tblPr.remove(old_borders)
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>\n'
        f'  <w:top w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:left w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:bottom w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:right w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:insideH w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'  <w:insideV w:val="none" w:sz="0" w:space="0" w:color="auto"/>\n'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)


def add_center_line(doc, text, size=14, bold=False, italic=False, color=COLOR_BLACK, space_before=0, space_after=4, line_spacing=1.2):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Inches(0)
    p.paragraph_format.space_before = Pt(space_before)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line_spacing
    r = p.add_run(text)
    r.font.name = "Times New Roman"
    r.font.size = Pt(size)
    r.bold = bold
    r.italic = italic
    r.font.color.rgb = color
    return p


def create_cover_doc(
    out_path: Path,
    main_title_2: str,
    subtitle_line: str,
    info_rows: list,
    border_color: str = "1F4E79"
):
    doc = docx.Document()
    for section in doc.sections:
        section.page_width = Inches(8.27)
        section.page_height = Inches(11.69)
        section.top_margin = Inches(0.85)     # ~21.5 mm (khung cách mép trên ~15 mm)
        section.bottom_margin = Inches(0.85)  # ~21.5 mm (khung cách mép dưới ~15 mm)
        section.left_margin = Inches(1.18)    # 30 mm (chừa rộng đóng gáy, khung cách mép trái ~23.5 mm)
        section.right_margin = Inches(0.85)   # ~21.5 mm (khung cách mép phải ~15 mm)
        set_page_border_double(section, color_hex=border_color)

    normal_style = doc.styles['Normal']
    normal_style.font.name = 'Times New Roman'
    normal_style.font.size = Pt(13)

    # PHẦN ĐẦU TRANG: CƠ QUAN CHỦ QUẢN & ĐƠN VỊ (CHÍNH QUYỀN 2 CẤP)
    add_center_line(doc, "UBND XÃ XUÂN ĐÔNG", size=14, bold=True, color=COLOR_BLACK, space_before=10, space_after=3)
    add_center_line(doc, "TRƯỜNG TRUNG HỌC CƠ SỞ TRẦN PHÚ", size=15, bold=True, color=COLOR_NAVY, space_before=0, space_after=3)
    add_center_line(doc, "TỔ CHUYÊN MÔN TOÁN – TIN HỌC", size=13.5, bold=True, color=COLOR_BLACK, space_before=0, space_after=6)
    add_center_line(doc, "────────────  ❖  ────────────", size=12, bold=False, color=COLOR_NAVY, space_before=0, space_after=55)

    # PHẦN GIỮA TRANG: TIÊU ĐỀ HỒ SƠ NỔI BẬT
    add_center_line(doc, "KẾ HOẠCH", size=28, bold=True, color=COLOR_NAVY, space_before=16, space_after=10)
    add_center_line(doc, main_title_2, size=19.5, bold=True, color=COLOR_RED_DARK, space_before=4, space_after=10, line_spacing=1.25)
    add_center_line(doc, subtitle_line, size=13.5, bold=True, color=COLOR_NAVY, space_before=2, space_after=10)
    add_center_line(doc, "NĂM HỌC 2026 – 2027", size=16, bold=True, color=COLOR_NAVY, space_before=4, space_after=12)
    add_center_line(doc, "✦ ✦ ✦", size=13, bold=False, color=COLOR_RED_DARK, space_before=6, space_after=50)

    # KHỐI THÔNG TIN (BẢNG 2 CỘT KHÔNG VIỀN THẲNG HÀNG, GỌN TRONG VÙNG KHUNG)
    tbl = doc.add_table(rows=len(info_rows), cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_no_borders(tbl)

    for idx, (label, val) in enumerate(info_rows):
        c0, c1 = tbl.rows[idx].cells
        c0.width = Inches(2.15)
        c1.width = Inches(3.85)

        p0 = c0.paragraphs[0]
        p0.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p0.paragraph_format.first_line_indent = Inches(0)
        p0.paragraph_format.space_before = Pt(4)
        p0.paragraph_format.space_after = Pt(4)
        p0.paragraph_format.line_spacing = 1.25
        r0 = p0.add_run(label)
        r0.font.name = "Times New Roman"
        r0.font.size = Pt(13.5)
        r0.bold = True
        r0.font.color.rgb = COLOR_NAVY

        p1 = c1.paragraphs[0]
        p1.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p1.paragraph_format.first_line_indent = Inches(0)
        p1.paragraph_format.space_before = Pt(4)
        p1.paragraph_format.space_after = Pt(4)
        p1.paragraph_format.line_spacing = 1.25
        r1 = p1.add_run(val)
        r1.font.name = "Times New Roman"
        r1.font.size = Pt(13.5)
        r1.bold = (idx == 0)
        r1.font.color.rgb = COLOR_BLACK

    # PHẦN CHÂN TRANG BÌA
    add_center_line(doc, "", size=12, space_before=75, space_after=0)
    add_center_line(doc, "Xuân Đông, tháng 11 năm 2026", size=13.5, bold=True, italic=True, color=COLOR_NAVY, space_before=10, space_after=0)

    out_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        doc.save(str(out_path))
        print(f"Đã xuất bìa thành công: {out_path}")
    except PermissionError:
        fallback = out_path.with_name(out_path.stem + "_Chuan_In" + out_path.suffix)
        doc.save(str(fallback))
        print(f"File gốc đang mở trong Word, đã lưu bản cập nhật tại: {fallback}")


def main():
    out_dir = Path("TROLYTHIEN/8_TAO_BAO_CAO/Ket_qua/30.11")

    # 1. Bìa Kế hoạch BDTX Cá nhân Hoàng Tấn Thiên
    create_cover_doc(
        out_path=out_dir / "Bia_Ke_Hoach_BDTX_Ca_Nhan_Hoang_Tan_Thien_2026_2027.docx",
        main_title_2="BỒI DƯỠNG THƯỜNG XUYÊN CÁ NHÂN",
        subtitle_line="VÀ BÁO CÁO KẾT QUẢ TRÊN HỆ THỐNG TEMIS",
        info_rows=[
            ("Họ và tên giáo viên:", "Hoàng Tấn Thiên"),
            ("Chức vụ:", "Tổ trưởng Tổ chuyên môn Toán – Tin học"),
            ("Môn giảng dạy:", "Toán (Khối 6, Khối 9)"),
            ("Đơn vị công tác:", "Trường THCS Trần Phú (Cơ sở 1 & Cơ sở 2)"),
            ("Căn cứ thực hiện:", "KH 6931/KH-SGDĐT & KH 154/KH-THCS.TP"),
        ],
        border_color="1F4E79"
    )

    # 2. Bìa Kế hoạch BDTX Tổ Toán - Tin học
    create_cover_doc(
        out_path=out_dir / "Bia_Ke_Hoach_BDTX_To_Toan_Tin_2026_2027.docx",
        main_title_2="TỔ CHỨC BỒI DƯỠNG THƯỜNG XUYÊN",
        subtitle_line="VÀ BÁO CÁO KẾT QUẢ TRÊN HỆ THỐNG TEMIS",
        info_rows=[
            ("Tổ chuyên môn:", "Tổ Toán – Tin học"),
            ("Tổ trưởng phụ trách:", "Hoàng Tấn Thiên"),
            ("Quy mô đội ngũ:", "09 giáo viên (Cơ sở 1 & Cơ sở 2)"),
            ("Đơn vị:", "Trường THCS Trần Phú, xã Xuân Đông"),
            ("Căn cứ thực hiện:", "KH 6931/KH-SGDĐT & KH 154/KH-THCS.TP"),
        ],
        border_color="1F4E79"
    )


if __name__ == "__main__":
    main()
