# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

OUT_DIR = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12"
os.makedirs(OUT_DIR, exist_ok=True)
DOCX_PATH = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_TinHoc_6_7_8_9_HKI.docx")
MD_PATH = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_TinHoc_6_7_8_9_HKI.md")

# ---- Helper XML ----
def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>')
    tcPr.append(shd)

def set_table_borders(table, color="000000", sz="4"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    )
    tblPr.append(borders)

def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:cantSplit'))

def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement('w:tblHeader'))

def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def add_p(doc, text="", bold=False, italic=False, size=13, align=WD_ALIGN_PARAGRAPH.LEFT,
          space_before=0, space_after=3, color=None, first_indent=0):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.15
    if first_indent:
        pf.first_line_indent = Mm(first_indent)
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        if color:
            r.font.color.rgb = RGBColor(*color)
    return p

def add_labeled_p(doc, label, text, size=13, space_after=3, first_indent=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.15
    if first_indent:
        pf.first_line_indent = Mm(first_indent)
    r1 = p.add_run(label)
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(size)
    r1.bold = True
    r2 = p.add_run(text)
    r2.font.name = "Times New Roman"
    r2.font.size = Pt(size)
    return p

def add_styled_table(doc, headers, rows, col_widths_mm, font_size=11):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    # Header
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        cell.width = Mm(col_widths_mm[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "D9E1F2")
        set_cell_margins(cell)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.1
        r = p.add_run(h)
        r.font.name = "Times New Roman"
        r.font.size = Pt(font_size)
        r.bold = True
    # Body
    for ri, rdata in enumerate(rows):
        row = tbl.rows[ri + 1]
        set_row_cant_split(row)
        for ci, val in enumerate(rdata):
            cell = row.cells[ci]
            cell.width = Mm(col_widths_mm[ci])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_margins(cell)
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(val)
            r.font.name = "Times New Roman"
            r.font.size = Pt(font_size)
    return tbl

# ---- Structured Audit Data ----
GRADES = [
    {
        "title": "I. KHỐI 6 — TIN HỌC 6 (KIỂM TRA CUỐI HỌC KÌ I)",
        "files": "MT - Tin 6 Thi HKI.docx; DE  CUONG TIN 6 - HKI - 2026-2027.docx",
        "ppct": "Phu-luc-3-Tin 6 (Tich hop AI).docx (Phạm vi HKI: Bài 1 đến Bài 8, Tiết 1–16; Tiết 17 Ôn tập; Tiết 18 KT cuối HKI).",
        "math_check": (
            "Kiểm chứng số học Ma trận (quy đổi: 1 TN = 0,25đ; 1 TNĐS = 0,5đ; 2 TL = 3,0đ): "
            "• Thời gian: 2 + 4 + 3 + 4 + 5 + 3 + 12 + 12 = 45 phút (Đạt). "
            "• % Chủ đề: CĐ A (5 TN + 2 TNĐS = 2,25đ = 22,5%) + CĐ B (7 TN + 1 TNĐS = 2,25đ = 22,5%) + CĐ C (8 TN + 1 TNĐS + 2 TL = 5,5đ = 55%) = 100% (Đạt). "
            "• Cột NB = 1 + 2 + 1 + 1 + 1 + 2 + 2 + 2 = 12 TN (3,0đ = 30%, bảng ghi 40%). "
            "• Cột TH = 1 TN + 1 TNĐS + 1 TNĐS + 1 TN + 1 TNĐS + 1 TNĐS = 6 câu (2 TN + 4 TNĐS = 2,5đ = 25%, bảng ghi 30%). "
            "• Cột VD = 2 TN + 2 TN + 1 TN + (1 TN + 1 TL) = 7 câu (6 TN + 1 TL, bảng ghi Tổng = 6). "
            "• Cột VDC = 1 TL."
        ),
        "dat": [
            "Phạm vi kiến thức của Ma trận và Đề cương (8 bài thuộc 3 chủ đề A, B, C) khớp Phụ lục 3 Tin 6 (Bài 1–8).",
            "Tổng thời gian làm bài trong Ma trận bằng 45 phút; tổng tỉ lệ điểm 3 chủ đề bằng 100% (22,5% + 22,5% + 55%).",
            "Đề cương đủ 3 dạng câu hỏi (26 TN 4 lựa chọn, 4 TN Đúng/Sai, 4 Tự luận); lời giải 4 câu Tự luận đúng kiến thức (Câu 3: 2 GB = 2048 MB; 2048 : 4 = 512 bản nhạc)."
        ],
        "loi": [
            (
                "MT - Tin 6 Thi HKI.docx",
                "Bảng 1 (Ma trận), dòng Tổng (R11), cột VD",
                "Cột VD ghi tổng: 6; các ô thành phần gồm 2TN, 2TN, 1TN, 1TN / 1TL.",
                "Tổng thực tế cột VD là 7 câu (6 TN + 1 TL), không phải 6.",
                "Sửa ô Tổng cột VD hoặc điều chỉnh số câu thành phần cho khớp."
            ),
            (
                "MT - Tin 6 Thi HKI.docx",
                "Bảng 1 (Ma trận), dòng Tỉ lệ (%) và Tỉ lệ chung (%)",
                "Ghi NB 40%, TH 30%, VD 20%, VDC 10% (Tỉ lệ chung 70% – 30%).",
                "Tính theo số câu (TN = 0,25đ, TNĐS = 0,5đ): NB = 12×0,25 = 3,0đ (30%); TH = 2×0,25 + 4×0,5 = 2,5đ (25%); NB+TH = 55% ≠ 70%; VD+VDC = 45% ≠ 30%.",
                "Điều chỉnh lại phân bổ câu hỏi hoặc cập nhật dòng tỉ lệ % để khớp 100% phép cộng thành phần."
            ),
            (
                "MT - Tin 6 Thi HKI.docx",
                "Bảng 2 (Bản đặc tả), dòng R9 (Thư điện tử)",
                "Cột VD ghi 1TL; cột VDC để trống.",
                "Lệch với Ma trận (Bảng 1, R10 đặt 1TL ở cột VDC).",
                "Thống nhất vị trí 1TL Bài Thư điện tử giữa Ma trận và Bản đặc tả."
            ),
            (
                "MT - Tin 6 Thi HKI.docx",
                "Bảng 2 (Bản đặc tả), các dòng R3, R4, R5, R6, R7, R8, R9",
                "R3 có 2TN (NB) nhưng thiếu YCCĐ NB; R4 ghi YCCĐ VD/VDC nhưng không có câu, lại thiếu YCCĐ TH; R5–R9 có câu VD/VDC nhưng không có YCCĐ VD/VDC.",
                "YCCĐ trong Bản đặc tả chưa khớp với các cột mức độ có câu hỏi.",
                "Bổ sung đủ YCCĐ ứng với từng mức độ có câu hỏi; lược bỏ hoặc chuyển YCCĐ không gắn câu hỏi theo mẫu áp dụng."
            ),
            (
                "DE  CUONG TIN 6 - HKI - 2026-2027.docx",
                "Phần I, Câu 7 (ảnh image1.png)",
                "Chèn ảnh chụp toàn màn hình web app.onluyen.vn kèm thanh tác vụ Windows và dòng chữ xanh “ĐÁP ÁN ĐÚNG” ở phương án B.",
                "Ảnh chụp chưa cắt sạch và làm lộ trực tiếp đáp án.",
                "Thay bằng ảnh hình minh họa cắt gọn, không chứa giao diện trình duyệt và nhãn đáp án."
            ),
            (
                "DE  CUONG TIN 6 - HKI - 2026-2027.docx",
                "Phần II (TNĐS), Câu 4, ý d)",
                "“d) Can thiệp quá mức của bố mẹ vào việc sử dụng Internet làm con cái mất quyền tự do.” (đang gạch chân chọn Đúng).",
                "Sai đáp án: đoạn ngữ liệu khuyên học sinh hỏi ý kiến bố mẹ để được hướng dẫn và bảo vệ; ý d) là phát biểu Sai.",
                "Bỏ gạch chân ở ý d) (chỉ giữ ý b là Đúng)."
            ),
            (
                "DE  CUONG TIN 6 - HKI - 2026-2027.docx",
                "Phần II (TNĐS), Câu 3, ý c)",
                "“c) Chính phủ của các quốc gia là những người duy nhất điều hành và quản lý”",
                "Câu bị cụt, thiếu tân ngữ ở cuối.",
                "Bổ sung đầy đủ: “...điều hành và quản lí Internet.”"
            ),
            (
                "DE  CUONG TIN 6 - HKI - 2026-2027.docx",
                "Phần III, Câu 2 và Câu 4",
                "Câu 2 viết “virut”; Câu 4 viết “ưu điểm hơn, Các thiết bị trong mạng có thế linh hoạt...”.",
                "Lỗi chính tả và viết hoa sau dấu phẩy.",
                "Sửa “virut” thành “vi-rút” (hoặc “virus”); sửa “có thế” thành “có thể”; bỏ viết hoa chữ “Các”."
            )
        ],
        "xac_minh": [
            "Đề cương đang gạch chân sẵn toàn bộ đáp án Phần I và Phần II: cần xác nhận mục đích phát cho học sinh (nếu phát bản tự luyện thì bỏ gạch chân; nếu phát bản kèm đáp án thì ghi chú rõ ở đầu phần)."
        ],
        "goi_y": [
            "Thống nhất cách đánh dấu câu ở Phần I (hiện lẫn “Câu 1 :”, “Câu 2 ”, “Câu 21.”, “Câu 26. :”)."
        ],
        "ket_luan": "Ma trận & Bản đặc tả: CẦN CHỈNH SỬA | Đề cương ôn tập: CẦN CHỈNH SỬA."
    },
    {
        "title": "II. KHỐI 7 — TIN HỌC 7 (KIỂM TRA CUỐI HỌC KÌ I)",
        "files": "MT - Tin 7 Thi HKI.docx; DE  CUONG TIN 7 - HKI - 2026-2027.docx",
        "ppct": "Phu-luc-3-Tin 7 (Tich hop AI).docx (Phạm vi HKI: Bài 1 đến Bài 8, Tiết 1–16; Tiết 17 Ôn tập; Tiết 18 KT cuối HKI).",
        "math_check": (
            "Kiểm chứng số học Ma trận (theo thang điểm ghi trong tệp: 1 TN = 0,25đ; 1 TNĐS = 0,5đ; 2 TL = 3,0đ): "
            "• Thời gian: 4 + 4 + 4 + 4 + 4 + 3 + 1 + 21 = 45 phút (Đạt). "
            "• Số câu từng cột: NB = 12 TN (3,0đ = 30%); TH = 6 TN + 4 TNĐS = 10 câu (3,5đ = 35%); VD = 2 TN + 1 TL (2,0đ = 20%); VDC = 1 TL (1,5đ = 15%). "
            "• Tổng TN = 20×0,25 + 4×0,5 = 7,0đ (70%), TL = 3,0đ (30%) — nhưng bảng ghi 60% – 40%. "
            "• % Chủ đề thực tế: CĐ 1 (6 TN + 3 TNĐS) = 3,0đ = 30% (bảng ghi 22,5%); CĐ 2 (2 TN + 1 TNĐS) = 1,0đ = 10% (bảng ghi 17,5%); CĐ 3 = 1,0đ = 10% (Đạt); CĐ 4 = 5,0đ = 50% (Đạt)."
        ),
        "dat": [
            "Phạm vi 8 bài (Bài 1–8) khớp Phụ lục 3 Tin 7; tổng thời gian Ma trận đúng 45 phút.",
            "Số lượng câu hỏi theo từng mức độ khớp 1-1 giữa Ma trận và Bản đặc tả (12 NB, 10 TH, 3 VD, 1 VDC).",
            "Câu 25 Đề cương định dạng đúng chỉ số trên (ab² + 2a²b + b²)."
        ],
        "loi": [
            (
                "MT - Tin 7 Thi HKI.docx",
                "Bảng 1 (Ma trận), dòng Tỉ lệ (%) và Tỉ lệ chung (%), cột TN / TL",
                "Ghi TN = 60%, TL = 40%.",
                "Với 20 TN (0,25đ/câu) + 4 TNĐS (0,5đ/câu) = 7,0đ (70%) và 2 TL = 3,0đ (30%), dòng tỉ lệ TN/TL bị lệch 10%.",
                "Sửa tỉ lệ TN – TL thành 70% – 30% (hoặc điều chỉnh thang điểm nếu thực tế là 60% – 40%)."
            ),
            (
                "MT - Tin 7 Thi HKI.docx",
                "Bảng 1 (Ma trận), cột % Tổng điểm (CĐ 1 và CĐ 2)",
                "CĐ 1 ghi 22,5%; CĐ 2 ghi 17,5%.",
                "CĐ 1 có 6 TN + 3 TNĐS = 3,0đ (30%); CĐ 2 có 2 TN + 1 TNĐS = 1,0đ (10%). Hai ô sai bù trừ nhau nên tổng vẫn là 100%.",
                "Sửa % Tổng điểm CĐ 1 thành 30% và CĐ 2 thành 10%."
            ),
            (
                "MT - Tin 7 Thi HKI.docx",
                "Phần sau Bảng đặc tả (Bảng 4–5 và nội dung Đề bài)",
                "Đính kèm trọn bộ “ĐỀ THI LÝ THUYẾT HỌC KỲ I / Năm học: 2025 - 2026” ngay trong tệp Ma trận năm học 2026 - 2027.",
                "Lẫn đề thi năm học cũ vào tệp Ma trận; 2 câu TL đính kèm (Câu 25–26) chỉ ở mức Nhận biết, không khớp Ma trận (1 TL VD + 1 TL VDC).",
                "Xóa phần đề thi năm 2025–2026 khỏi tệp Ma trận (tách riêng tệp đề thi khi xây dựng đề)."
            ),
            (
                "MT - Tin 7 Thi HKI.docx",
                "Bảng 2 (Bản đặc tả), dòng R4, R9, R10",
                "R9 viết “Công cụ hổ trợ tính toán”; R10 thừa 1 dòng trống; R4 (Bài 3) có 1 TN VD và R9 (Bài 8) có 1 TL VDC nhưng thiếu YCCĐ tương ứng.",
                "Sai chính tả, thừa dòng bảng và thiếu mô tả YCCĐ ở mức VD/VDC.",
                "Sửa “hổ trợ” thành “hỗ trợ”, xóa dòng R10 thừa, bổ sung YCCĐ VD (Bài 3) và VDC (Bài 8)."
            ),
            (
                "DE  CUONG TIN 7 - HKI - 2026-2027.docx",
                "Tiêu đề đầu trang (dòng 1)",
                "“ĐỀ CƯƠNG TIN 6 HKI NĂM HỌC 2026-2027”",
                "Sai tên khối lớp (ghi nhầm Tin 6 cho đề cương Tin 7).",
                "Sửa thành “ĐỀ CƯƠNG TIN 7 HKI NĂM HỌC 2026-2027”."
            ),
            (
                "DE  CUONG TIN 7 - HKI - 2026-2027.docx",
                "Phần I, Câu 12 (ảnh image1.png)",
                "Trên ảnh chụp bảng tính có khung chú thích màu hồng ghi sẵn: “Vùng dữ liệu được đánh dấu có địa chỉ: B4:E11.”",
                "Lộ trực tiếp đáp án A ngay trên hình vẽ của câu hỏi.",
                "Cắt bỏ phần khung chú thích màu hồng bên phải bảng tính."
            ),
            (
                "DE  CUONG TIN 7 - HKI - 2026-2027.docx",
                "Phần I, Câu 13",
                "Chỉ có 3 phương án: A. Căn giữa ô; B. Căn phải ô; C. Căn trái ô.",
                "Thiếu phương án D.",
                "Bổ sung phương án “D. Căn đều hai bên.” (tương tự Câu 14)."
            ),
            (
                "DE  CUONG TIN 7 - HKI - 2026-2027.docx",
                "Phần II (TNĐS), đánh số thứ tự câu",
                "Đánh số lần lượt: Câu 4 → Câu 2 → Câu 3 → Câu 4.",
                "Thiếu Câu 1, lặp Câu 4 hai lần.",
                "Đánh lại số thứ tự đúng: Câu 1, Câu 2, Câu 3, Câu 4."
            ),
            (
                "DE  CUONG TIN 7 - HKI - 2026-2027.docx",
                "Phần III (Tự luận), Câu 2 (Giải thích)",
                "“Ví dụ: SUM(A1:A7) - Tính tổng...”",
                "Thiếu dấu “=” ở đầu công thức hàm.",
                "Sửa thành “=SUM(A1:A7)”."
            ),
            (
                "DE  CUONG TIN 7 - HKI - 2026-2027.docx",
                "Phần III (Tự luận), Câu 3 (đề bài, ảnh image4.png và Giải thích)",
                "Đề hỏi sao chép từ E5 sang E6, F6, G7; Giải thích ghi “Công thức ô G9 là =SUM(D9:F9)”; ảnh Excel tô màu các ô E8, F9, G10.",
                "Sai đáp án ý thứ 3 (ô G7 phải là =SUM(D7:F7), không phải G9); hình minh họa tô sai vị trí cả 3 ô đích so với đề.",
                "Sửa lời giải ý 3 thành “Công thức ô G7 là =SUM(D7:F7)” và cập nhật lại ảnh Excel (hoặc sửa đề khớp 3 ô tô màu E8, F9, G10)."
            ),
            (
                "DE  CUONG TIN 7 - HKI - 2026-2027.docx",
                "Phần I, Câu 22 (phương án C) và Câu 25 (phương án A)",
                "Câu 22C: “Mạng xã hội chỉ có một mặt tốt vì có rất nhiều nhược điểm.”; Câu 25A: “a*b*b+.2a*a*b+b*b”.",
                "Câu 22C diễn đạt mâu thuẫn; Câu 25A dư dấu chấm trước số 2.",
                "Chỉnh lại diễn đạt Câu 22C (ví dụ: “Mạng xã hội chỉ có mặt tốt, không có nhược điểm.”); bỏ dấu chấm thừa ở Câu 25A."
            )
        ],
        "xac_minh": [
            "Xác nhận mục đích gạch chân đáp án sẵn trong Đề cương trước khi phát cho học sinh.",
            "Cơ cấu điểm 30% – 35% – 20% – 15% trong Ma trận Tin 7 khác với 40% – 30% – 20% – 10% của Tin 6, 8, 9: cần xác nhận đã được tổ thống nhất."
        ],
        "goi_y": [
            "Bổ sung khung chữ ký GV ra đề cương và Tổ chuyên môn ở cuối Đề cương Tin 7 cho đồng bộ với Tin 6."
        ],
        "ket_luan": "Ma trận & Bản đặc tả: CẦN CHỈNH SỬA | Đề cương ôn tập: CẦN CHỈNH SỬA."
    },
    {
        "title": "III. KHỐI 8 — TIN HỌC 8 (KIỂM TRA CUỐI HỌC KÌ I)",
        "files": "MT - Tin 8 Thi HKI.docx; DE  CUONG TIN 8 - HKI - 2026-2027.docx",
        "ppct": "Phu-luc-3-Tin 8 (Tich hop AI).docx (Phạm vi HKI: Bài 1 đến Bài 10a, Tiết 1–16; Tiết 17 Ôn tập; Tiết 18 KT cuối HKI).",
        "math_check": (
            "Kiểm chứng số học Ma trận (1 TN = 0,25đ; 1 TNĐS = 0,5đ; 3 TL = 3,0đ, mỗi câu 1,0đ): "
            "• Thời gian: 5 + 6 + 2 + 2 + 12 + 10 + 6 + 2 = 45 phút (Đạt). "
            "• NB = 16 TN = 4,0đ (40%); TH = 4 TN + 4 TNĐS = 8 câu = 3,0đ (30%); VD = 2 TL = 2,0đ (20%); VDC = 1 TL = 1,0đ (10%). "
            "• TN = 24 câu = 7,0đ (70%); TL = 3 câu = 3,0đ (30%). "
            "• % Chủ đề/Đơn vị kiến thức: 12,5 + 15 + 5 + 5 + 22,5 + 22,5 + 12,5 + 5 = 100% (Đạt toàn bộ)."
        ),
        "dat": [
            "Toàn bộ phép toán số học của Bảng Ma trận (số câu, thời gian 45 phút, tỉ lệ 40–30–20–10, 70% TN – 30% TL, % từng dòng cộng đúng 100%) chính xác.",
            "Đề cương đủ 3 phần (26 TN 4 lựa chọn, 7 TN Đúng/Sai, 3 Tự luận), bám sát các bài 1–9a trong Ma trận."
        ],
        "loi": [
            (
                "MT - Tin 8 Thi HKI.docx",
                "Bảng 2 (Bản đặc tả), dòng R18–R20 so với Bảng 1 (Ma trận), dòng R7–R9",
                "Ma trận đặt 2 TL mức VD ở Bảng tính (R7, R8) và 1 TL mức VDC ở Soạn thảo (R9). Bản đặc tả lại đặt 1 TL VD + 1 TL VDC ở Bảng tính (R18–R19) và 1 TL VD ở Soạn thảo (R20).",
                "Lệch phân bố câu Tự luận giữa Ma trận và Bản đặc tả ở hai chủ đề Bảng tính và Soạn thảo văn bản.",
                "Đề nghị tổ thống nhất vị trí câu TL mức VD và VDC, sau đó đồng bộ Ma trận và Bản đặc tả."
            ),
            (
                "MT - Tin 8 Thi HKI.docx",
                "Bảng 2 (Bản đặc tả), dòng R15–R17",
                "R15 viết “Biét được”, bỏ trống cột Nội dung; R16 là dòng trắng; R17 ghi “5TN” không tách rõ 4TN + 1TNĐS như Ma trận.",
                "Lỗi chính tả, thừa dòng trống và chưa đồng nhất ký hiệu TN / TNĐS với Ma trận.",
                "Sửa “Biét” thành “Biết”, xóa dòng R16, điền tên Nội dung ở R15 và ghi rõ “4TN, 1TNĐS” ở R17."
            ),
            (
                "DE  CUONG TIN 8 - HKI - 2026-2027.docx",
                "Phần I, Câu 16 (kèm ảnh image2.png)",
                "Hỏi chức năng “Then by Họ đệm” (ảnh chú thích là tiêu chí sắp xếp thứ hai). Bản gốc gạch chân phương án A (“chỉ dựa trên cột Họ đệm...”).",
                "SAI ĐÁP ÁN: đáp án đúng là D (“Thiết lập Họ đệm là tiêu chí sắp xếp phụ, áp dụng khi tiêu chí chính có giá trị trùng lặp”).",
                "Chuyển gạch chân đáp án từ A sang D."
            ),
            (
                "DE  CUONG TIN 8 - HKI - 2026-2027.docx",
                "Phần II (TNĐS), Câu 8, ý d)",
                "“d) Biểu đồ hình quạt tròn phù hợp khi trình bày tỷ trọng của từng phần trong tổng thể để làm nổi bật mức độ quan trọng của từng phần.”",
                "THIẾU ĐÁP ÁN ĐÚNG: ý d) là phát biểu Đúng (khớp Câu 20 Phần I), nhưng bản gốc chỉ gạch chân ý b).",
                "Bổ sung gạch chân đáp án Đúng cho ý d) (cả b và d đều Đúng)."
            ),
            (
                "DE  CUONG TIN 8 - HKI - 2026-2027.docx",
                "Phần II (TNĐS), đánh số câu",
                "Từ Câu 6 nhảy thẳng sang Câu 8.",
                "Thiếu số thứ tự Câu 7.",
                "Đổi “Câu 8” thành “Câu 7”."
            ),
            (
                "DE  CUONG TIN 8 - HKI - 2026-2027.docx",
                "Phần I, Câu 20 – Câu 21 (ảnh image5.png)",
                "Ảnh bảng khảo sát lớp 8A (dữ liệu của Câu 21) bị chèn ngay dưới phương án D của Câu 20, trước dòng “Câu 21:”.",
                "Đặt nhầm vị trí hình minh họa khiến học sinh dễ nhầm lẫn.",
                "Di chuyển ảnh bảng khảo sát xuống dưới lời dẫn của Câu 21."
            ),
            (
                "DE  CUONG TIN 8 - HKI - 2026-2027.docx",
                "Phần III (Tự luận), Câu 1 và Câu 2",
                "Câu 1 viết: “nhóm lệnh Shoft & Filter, chọn lệnh Soft”, “ở Soft by”. Câu 2 viết: “B2. InsertPicture”, “B3. Chọn hình  Insert”.",
                "Sai chính tả tên lệnh Excel 3 lần liên tiếp (Shoft/Soft thay vì Sort); thiếu ký hiệu mũi tên chỉ thao tác.",
                "Sửa thành “Sort & Filter”, “Sort”, “Sort by”; Câu 2 sửa thành “Insert → Pictures”, “Chọn hình → Insert”."
            ),
            (
                "DE  CUONG TIN 8 - HKI - 2026-2027.docx",
                "Phần I (Câu 25, 26) và Phần II (Câu 2, Câu 8)",
                "Câu 25A viết “Insert Imager” (thiếu mũi tên và sai chính tả); Câu 26 xếp A–C trên một dòng, B–D dòng dưới; Câu 8 Phần II viết “có cột ý nghĩa”; Câu 2 Phần II rơi dấu chấm xuống dòng.",
                "Lỗi chính tả và lỗi trình bày phương án.",
                "Sửa “Imager” thành “Images” và thêm mũi tên “→”; xếp lại A–B / C–D ở Câu 26; sửa “cột ý nghĩa” thành “một ý nghĩa”; ghép dấu chấm ở Câu 2 Phần II."
            )
        ],
        "xac_minh": [
            "Theo Phụ lục 3 Tin 8, HKI còn học Bài 10a (Định dạng nâng cao cho trang chiếu, 2 tiết, tuần 15–16) nhưng Ma trận dừng ở Bài 9a: đề nghị tổ xác nhận phạm vi kiểm tra cuối HKI.",
            "Ma trận R8 ghi tên bài “Trực quan hoá dữ liệu”, còn Phụ lục 3 ghi “Bài 7. Trình bày dữ liệu bằng biểu đồ”: cần thống nhất tên bài theo Phụ lục 3."
        ],
        "goi_y": [
            "Câu 9 Phần I: phương án C (“Cả hai nguồn đều có thể hữu ích nhưng cần đánh giá kỹ...”) mang tính thận trọng hợp lý, dễ gây tranh luận với đáp án B; nên chỉnh lại câu hỏi hoặc phương án nhiễu cho dứt khoát hơn."
        ],
        "ket_luan": "Ma trận & Bản đặc tả: CẦN CHỈNH SỬA | Đề cương ôn tập: CẦN CHỈNH SỬA."
    },
    {
        "title": "IV. KHỐI 9 — TIN HỌC 9 (KIỂM TRA CUỐI HỌC KÌ I)",
        "files": "MT - Tin 9 Thi HKI.docx; DE  CUONG TIN 9 - HKI - 2026-2027.docx",
        "ppct": "Phu-luc-3-Tin 9 (Tich hop AI).docx (Phạm vi HKI: Bài 1–4, Bài 5–6, Bài 7–8, Bài 9a, Bài 10a; Tiết 17 Ôn tập; Tiết 18 KT cuối HKI).",
        "math_check": (
            "Kiểm chứng số học Ma trận (28 TN × 0,25đ = 7,0đ = 70%; 2 TL = 3,0đ = 30%): "
            "• Thời gian: 7 + 6 + 11 + 4 + 17 = 45 phút (Đạt). "
            "• % Chủ đề: 17,5 + 15 + 27,5 + 10 + 30 = 100% (Đạt). "
            "• Số câu từng cột: NB = 4 + 4 + 6 + 2 = 16 TN (4,0đ = 40%); TH = 3 + 2 + 5 + 2 = 12 TN (3,0đ = 30%); VD = 1 TL; VDC = 1 TL (nhưng dòng Tổng Ma trận ghi cột VDC = 2). "
            "• Tỉ lệ % VD – VDC mâu thuẫn: Ma trận ghi 10% – 20%; Bản đặc tả ghi 20% – 10%."
        ),
        "dat": [
            "Thời gian 45 phút, tổng 28 TN (70%) + 2 TL (30%) và % theo 5 bài/chủ đề cộng đúng 100%.",
            "Đề cương khớp cấu trúc 2 phần (28 TN 4 lựa chọn + 3 Tự luận luyện hàm COUNTIF); 27/28 câu trắc nghiệm đánh dấu đáp án chính xác."
        ],
        "loi": [
            (
                "MT - Tin 9 Thi HKI.docx",
                "Bảng 1 (Ma trận), dòng Tổng (R8), cột VDC",
                "Cột VDC chỉ có 1TL (Bài 10a), nhưng ô Tổng ghi “2”.",
                "Sai phép cộng cột VDC (1 ≠ 2).",
                "Sửa ô Tổng cột VDC từ “2” thành “1”."
            ),
            (
                "MT - Tin 9 Thi HKI.docx",
                "Bảng 1 (R9) so với Bảng 2 (R8), cột VD và VDC",
                "Ma trận ghi: VD = 10% (7p), VDC = 20% (10p). Bản đặc tả ghi ngược: VD = 20%, VDC = 10%.",
                "Mâu thuẫn tỉ lệ điểm giữa Ma trận và Bản đặc tả.",
                "Đề nghị tổ chuyên môn thống nhất cơ cấu 20% VD – 10% VDC hay 10% VD – 20% VDC và sửa đồng bộ cả 2 bảng."
            ),
            (
                "MT - Tin 9 Thi HKI.docx",
                "Bảng 1 (R5) và Bảng 2 (R3, R4, R5, R6)",
                "Viết “sữ dụng” nhiều lần; R3 dư dấu chấm (“minh hoạ..”); R6 có 1 TL VDC nhưng không ghi YCCĐ mức VDC.",
                "Lỗi chính tả và thiếu YCCĐ mức VDC ở Bài 10a.",
                "Sửa toàn bộ “sữ dụng” thành “sử dụng”; bỏ dấu chấm thừa; bổ sung YCCĐ VDC cho Bài 10a."
            ),
            (
                "DE  CUONG TIN 9 - HKI - 2026-2027.docx",
                "Phần I, Câu 24",
                "“Hành vi nào sau đây là thiếu văn hoá khi hoạt động trong môi trường số?” — Bản gốc gạch chân đáp án B (“Sử dụng phần mềm không có bản quyền”).",
                "SAI ĐÁP ÁN: “Sử dụng phần mềm không có bản quyền” là hành vi vi phạm pháp luật; hành vi thiếu văn hóa là A (“Dùng từ ngữ phản cảm khi bình luận trên các diễn đàn, mạng xã hội”).",
                "Chuyển gạch chân đáp án từ B sang A."
            ),
            (
                "DE  CUONG TIN 9 - HKI - 2026-2027.docx",
                "Phần I, Câu 25",
                "“Em có thể tạo bài trình chiếu để trình bày thông tin bằng phần mềm nào?”",
                "Lệch phạm vi Ma trận: kiến thức thuộc Bài 7–8 (Trình bày thông tin trong trao đổi và hợp tác), nhưng Ma trận Tin 9 chỉ có Bài 1, 2, 4, 9a, 10a.",
                "Thay Câu 25 bằng câu thuộc Bài 9a (Xác thực dữ liệu) hoặc bổ sung Bài 7–8 vào Ma trận nếu có kiểm tra."
            ),
            (
                "DE  CUONG TIN 9 - HKI - 2026-2027.docx",
                "Phần II (Tự luận), Câu 30",
                "“= Countif(A2:A7,”>1000”)”",
                "Dùng dấu ngoặc kép cong (“””) trong công thức Excel sẽ gây lỗi cú pháp nếu học sinh gõ theo.",
                "Đổi sang dấu ngoặc kép thẳng chuẩn công thức Excel: =COUNTIF(A2:A7,\">1000\")."
            ),
            (
                "DE  CUONG TIN 9 - HKI - 2026-2027.docx",
                "Phần II (Tự luận), Câu 31 (Giải thích)",
                "“Đây là hàm đếm số ô trong vùng A1:A5 có giá trị số như ô C3”",
                "Diễn đạt chưa chính xác: COUNTIF(A1:A5, C3) đếm số ô có giá trị bằng giá trị ô C3 (có thể là số hoặc chuỗi, không chỉ giá trị số).",
                "Sửa thành: “...đếm số ô trong vùng A1:A5 có giá trị bằng giá trị tại ô C3.”"
            ),
            (
                "DE  CUONG TIN 9 - HKI - 2026-2027.docx",
                "Phần I, Câu 27, Câu 28 và các câu 5, 6, 12, 13, 21, 23",
                "Câu 27 viết “chức năng năng gì?”; Câu 28D viết “xlsx.” thiếu dấu chấm đầu; các câu 5, 6, 12, 13, 21, 23 đảo thứ tự nhãn phương án (A–C / B–D; Câu 12: A, C, B, D).",
                "Lỗi chính tả và lỗi thứ tự trình bày phương án trắc nghiệm.",
                "Xóa 1 chữ “năng” ở Câu 27; sửa “xlsx.” thành “.xlsx”; sắp xếp lại thứ tự A–B / C–D nhất quán."
            )
        ],
        "xac_minh": [
            "Theo Phụ lục 3 Tin 9, HKI còn có Bài 5–6 (Phần mềm mô phỏng) và Bài 7–8 (Trình bày thông tin trong trao đổi và hợp tác) nhưng Ma trận không đưa vào: đề nghị tổ xác nhận có lược bỏ do đã kiểm tra giữa kỳ/thực hành hay không."
        ],
        "goi_y": [
            "Bổ sung tên hàm viết hoa chuẩn (=COUNTIF) và bổ sung khung chữ ký cuối Đề cương."
        ],
        "ket_luan": "Ma trận & Bản đặc tả: CẦN CHỈNH SỬA | Đề cương ôn tập: CẦN CHỈNH SỬA."
    }
]

# ---- Build DOCX ----
doc = Document()
for s in doc.sections:
    s.page_width = Mm(210)
    s.page_height = Mm(297)
    s.top_margin = Mm(20)
    s.bottom_margin = Mm(20)
    s.left_margin = Mm(25)
    s.right_margin = Mm(15)

add_p(doc, "TRƯỜNG THCS TRẦN PHÚ — TỔ TOÁN – TIN", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(doc, "PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2)
add_p(doc, "Môn: Tin học (Khối 6, 7, 8, 9) — Kiểm tra cuối Học kì I, Năm học 2026–2027", italic=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

add_p(doc, "A. BỐI CẢNH HỒ SƠ THẨM ĐỊNH", bold=True, size=13, space_before=4, space_after=3)
add_labeled_p(doc, "1. Môn học & Khối lớp: ", "Tin học — Khối 6, 7, 8, 9 (Giáo viên bộ môn theo hồ sơ: Dương Quang Tùng).")
add_labeled_p(doc, "2. Kỳ kiểm tra & Thời lượng: ", "Kiểm tra cuối Học kì I, năm học 2026–2027; thời lượng 45 phút/bài.")
add_labeled_p(doc, "3. Hình thức kiểm tra: ", "Trắc nghiệm kết hợp Tự luận (Khối 6, 7, 8: TN 4 lựa chọn + TN Đúng/Sai + Tự luận; Khối 9: TN 4 lựa chọn + Tự luận).")
add_labeled_p(doc, "4. Phạm vi thẩm định: ", "Chức năng 1 (Thẩm định Ma trận & Bản đặc tả) và Chức năng 2 (Thẩm định Đề cương ôn tập, đối chiếu Ma trận – Đặc tả – Phụ lục 3).")
add_labeled_p(doc, "5. Hồ sơ đầu vào đã đọc: ", "08 tệp Word tại TROLYTHIEN/4_DUYET_DE/Dau_vao/08.12-Tham dinh Tin hoc/ (4 tệp Ma trận + Đặc tả, 4 tệp Đề cương) và 04 tệp PPCT Phụ lục 3 Tin học 6–9 tại TROLYTHIEN/3_DUYET_GIAO_AN/Dau_vao/. Đã trích xuất và kiểm tra trực tiếp toàn bộ hình ảnh nhúng, dấu gạch chân đáp án và công thức/chỉ số.")
add_labeled_p(doc, "6. Tình trạng hồ sơ: ", "Đủ Ma trận, Bản đặc tả, Đề cương và Phụ lục 3 cho cả 4 khối (chưa bao gồm tệp Đề thi chính thức và Hướng dẫn chấm; riêng tệp MT - Tin 7 có dính 1 đề thi năm học cũ 2025–2026).")

add_p(doc, "B. TỔNG HỢP KẾT LUẬN NHANH 4 KHỐI", bold=True, size=13, space_before=6, space_after=4)
summary_rows = [
    ("Tin học 6", "CẦN CHỈNH SỬA (lệch tổng VD, lệch tỉ lệ % NB/TH, lệch 1TL Đặc tả vs Ma trận)", "CẦN CHỈNH SỬA (lộ đáp án ảnh Câu 7, sai đáp án ý d Câu 4 Phần II, cụt câu 3c)"),
    ("Tin học 7", "CẦN CHỈNH SỬA (sai tỉ lệ TN/TL 60–40, sai % CĐ 1–2, lẫn đề năm học cũ 2025–2026)", "CẦN CHỈNH SỬA (nhầm tiêu đề Tin 6, lộ đáp án ảnh Câu 12, thiếu D Câu 13, sai ô G9/ảnh Câu 3 TL)"),
    ("Tin học 8", "CẦN CHỈNH SỬA (Ma trận đúng số học, nhưng Bản đặc tả lệch vị trí TL VD/VDC)", "CẦN CHỈNH SỬA (sai đáp án Câu 16, thiếu đáp án ý d Câu 8 Phần II, sai lệnh Soft/Shoft)"),
    ("Tin học 9", "CẦN CHỈNH SỬA (ô Tổng VDC ghi 2 thay vì 1; Ma trận vs Đặc tả ngược tỉ lệ 10–20%)", "CẦN CHỈNH SỬA (sai đáp án Câu 24, Câu 25 lệch Ma trận, nháy cong Excel Câu 30)")
]
add_styled_table(doc, ["Khối lớp", "Kết luận Ma trận & Bản đặc tả", "Kết luận Đề cương ôn tập"], summary_rows, [25, 72, 73], font_size=11)

add_p(doc, "C. CHI TIẾT THẨM ĐỊNH TỪNG KHỐI (BẰNG CHỨNG TRUY VẾT)", bold=True, size=13, space_before=8, space_after=4)

for g in GRADES:
    add_p(doc, g["title"], bold=True, size=13, space_before=6, space_after=3, color=(0, 51, 128))
    add_labeled_p(doc, "• Hồ sơ: ", g["files"], size=12)
    add_labeled_p(doc, "• Đối chiếu PPCT: ", g["ppct"], size=12)
    add_labeled_p(doc, "• Phép toán kiểm chứng: ", g["math_check"], size=12)

    add_p(doc, "1. Những điểm đạt:", bold=True, size=12, space_before=3, space_after=2)
    for d in g["dat"]:
        add_p(doc, f"- {d}", size=12, space_after=2)

    add_p(doc, "2. Lỗi xác định được (bắt buộc chỉnh sửa):", bold=True, size=12, space_before=3, space_after=3)
    add_styled_table(
        doc,
        ["Tên tệp", "Câu / Mục", "Nội dung gốc", "Kết quả kiểm tra", "Đề nghị xử lý"],
        g["loi"],
        [28, 25, 38, 40, 39],
        font_size=10.5
    )

    add_p(doc, "3. Điểm cần xác minh (tổ chuyên môn thống nhất):", bold=True, size=12, space_before=4, space_after=2)
    for x in g["xac_minh"]:
        add_p(doc, f"- {x}", size=12, space_after=2)

    add_p(doc, "4. Gợi ý cải thiện (không bắt buộc):", bold=True, size=12, space_before=3, space_after=2)
    for gy in g["goi_y"]:
        add_p(doc, f"- {gy}", size=12, space_after=2)

    add_labeled_p(doc, "5. Kết luận: ", g["ket_luan"], size=12, space_after=6)

doc.save(DOCX_PATH)

# ---- Build Markdown ----
md_lines = [
    "# PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP",
    "**Môn: Tin học (Khối 6, 7, 8, 9) — Kiểm tra cuối Học kì I, Năm học 2026–2027**  ",
    "*Đơn vị: Trường THCS Trần Phú — Tổ Toán – Tin*",
    "",
    "## A. Bối cảnh hồ sơ thẩm định",
    "- **Môn học & Khối lớp:** Tin học — Khối 6, 7, 8, 9 (GVBM theo hồ sơ: Dương Quang Tùng).",
    "- **Kỳ kiểm tra & Thời lượng:** Cuối Học kì I, năm học 2026–2027; 45 phút.",
    "- **Hình thức:** Trắc nghiệm kết hợp Tự luận (Khối 6, 7, 8: TN 4 lựa chọn + TN Đúng/Sai + Tự luận; Khối 9: TN 4 lựa chọn + Tự luận).",
    "- **Phạm vi thẩm định:** Chức năng 1 (Ma trận + Bản đặc tả) và Chức năng 2 (Đề cương ôn tập, đối chiếu Ma trận – Đặc tả – Phụ lục 3).",
    "- **Tình trạng hồ sơ:** Đủ 8 tệp Ma trận/Đề cương và 4 tệp Phụ lục 3 Tin học 6–9. Đã kiểm tra trực tiếp hình ảnh nhúng, gạch chân đáp án và phép toán thành phần.",
    "",
    "## B. Tổng hợp kết luận nhanh",
    "| Khối | Ma trận & Bản đặc tả | Đề cương ôn tập |",
    "|---|---|---|",
]
for r in summary_rows:
    md_lines.append(f"| {r[0]} | {r[1]} | {r[2]} |")

md_lines.append("")
md_lines.append("## C. Chi tiết thẩm định từng khối")
for g in GRADES:
    md_lines.append(f"\n### {g['title']}")
    md_lines.append(f"- **Hồ sơ:** `{g['files']}`")
    md_lines.append(f"- **Đối chiếu PPCT:** {g['ppct']}")
    md_lines.append(f"- **Kiểm chứng số học:** {g['math_check']}")
    md_lines.append("\n**1. Những điểm đạt:**")
    for d in g["dat"]:
        md_lines.append(f"- {d}")
    md_lines.append("\n**2. Lỗi xác định được:**")
    md_lines.append("| Tên tệp | Câu / Mục | Nội dung gốc | Kết quả kiểm tra | Đề nghị xử lý |")
    md_lines.append("|---|---|---|---|---|")
    for row in g["loi"]:
        esc = [c.replace("|", "\\|") for c in row]
        md_lines.append(f"| {esc[0]} | {esc[1]} | {esc[2]} | {esc[3]} | {esc[4]} |")
    md_lines.append("\n**3. Điểm cần xác minh:**")
    for x in g["xac_minh"]:
        md_lines.append(f"- {x}")
    md_lines.append("\n**4. Gợi ý cải thiện:**")
    for gy in g["goi_y"]:
        md_lines.append(f"- {gy}")
    md_lines.append(f"\n**5. Kết luận:** **{g['ket_luan']}**")

with open(MD_PATH, "w", encoding="utf-8") as f:
    f.write("\n".join(md_lines) + "\n")

print("SAVED:", DOCX_PATH)
print("SAVED:", MD_PATH)
