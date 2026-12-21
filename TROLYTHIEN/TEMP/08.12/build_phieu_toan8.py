# -*- coding: utf-8 -*-
import os
from docx import Document
from docx.shared import Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls

OUT_DIR = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12"
os.makedirs(OUT_DIR, exist_ok=True)
DOCX_PATH = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_Toan_8_HKI.docx")
MD_PATH = os.path.join(OUT_DIR, "Phieu_Nhan_Xet_MaTran_DeCuong_Toan_8_HKI.md")

def set_cell_shading(cell, fill):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill}"/>'))

def set_table_borders(table, color="000000", sz="4"):
    table._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        '</w:tblBorders>'
    ))

def set_row_cant_split(row):
    row._tr.get_or_add_trPr().append(OxmlElement('w:cantSplit'))

def set_row_header(row):
    row._tr.get_or_add_trPr().append(OxmlElement('w:tblHeader'))

def set_cell_margins(cell, top=60, bottom=60, left=100, right=100):
    cell._tc.get_or_add_tcPr().append(parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        '</w:tcMar>'
    ))

def add_p(doc, text="", bold=False, italic=False, size=13, align=WD_ALIGN_PARAGRAPH.LEFT,
          space_before=0, space_after=3, color=None):
    p = doc.add_paragraph()
    p.alignment = align
    pf = p.paragraph_format
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.15
    if text:
        r = p.add_run(text)
        r.font.name = "Times New Roman"
        r.font.size = Pt(size)
        r.bold = bold
        r.italic = italic
        if color:
            r.font.color.rgb = RGBColor(*color)
    return p

def add_labeled_p(doc, label, text, size=13, space_after=3):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_before = Pt(0)
    pf.space_after = Pt(space_after)
    pf.line_spacing = 1.15
    r1 = p.add_run(label); r1.font.name = "Times New Roman"; r1.font.size = Pt(size); r1.bold = True
    r2 = p.add_run(text); r2.font.name = "Times New Roman"; r2.font.size = Pt(size)
    return p

def add_styled_table(doc, headers, rows, col_widths_mm, font_size=10.5):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row); set_row_cant_split(hdr_row)
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]; cell.width = Mm(col_widths_mm[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, "D9E1F2"); set_cell_margins(cell)
        p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)
        r = p.add_run(h); r.font.name = "Times New Roman"; r.font.size = Pt(font_size); r.bold = True
    for rdata in rows:
        row = tbl.rows[len(tbl.rows) - len(rows) + rows.index(rdata)]
        set_row_cant_split(row)
        for ci, val in enumerate(rdata):
            cell = row.cells[ci]; cell.width = Mm(col_widths_mm[ci])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.TOP
            set_cell_margins(cell)
            p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2); p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.1
            r = p.add_run(val); r.font.name = "Times New Roman"; r.font.size = Pt(font_size)
    return tbl

LOI_MATRAN = [
    (
        "Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx",
        "Bảng 2 (R3, R5) so với Bảng 3 (R3, R6)",
        "Ma trận đặt Bài 1a ở CĐ 1 (Đa thức) và Bài 1b ở CĐ 2 (HĐT). Bản mô tả lại ghi ngược: Bài 1b ở CĐ 1 (R3) và Bài 1a ở CĐ 2 (R6).",
        "Đảo ngược vị trí Bài 1a và Bài 1b giữa Khung Ma trận và Bản đặc tả.",
        "Thống nhất Bài 1a và Bài 1b giữa Ma trận và Bản đặc tả (đồng thời kiểm tra khớp với đề thi khi ra đề)."
    ),
    (
        "Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx",
        "Bảng 3 (Bản đặc tả), dòng R3 và R6",
        "Bài 1b (R3) và Bài 1a (R6) đều đang ghi vào cột NB nhưng lại nằm trên dòng mức độ Thông hiểu.",
        "Đặt sai hàng mức độ nhận thức trong Bản đặc tả (câu NB phải nằm trên dòng Nhận biết R2, R5).",
        "Chuyển Bài 1a, 1b lên đúng dòng Nhận biết (R2, R5) và bổ sung YCCĐ nhận biết tương ứng."
    ),
    (
        "Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx",
        "Trang 1–2 (Đánh số mục lớn) và Trang 12",
        "Trang 1 ghi “I. MỤC TIÊU”, Trang 2 lặp lại “I. KHUNG MA TRẬN”, Trang 4 ghi “II. BẢN MÔ TẢ...”; cuối tệp dư 1 trang trắng (Trang 12).",
        "Lặp số La Mã “I.” hai lần và thừa trang trắng cuối tài liệu.",
        "Đánh lại số mục nhất quán (I. Mục tiêu → II. Khung ma trận → III. Bản mô tả...) và xóa trang trắng cuối tệp."
    ),
    (
        "Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx",
        "Trang 1 (Mục I.1), Trang 2 (Bảng 2 R5) và Trang 6 (Bảng 3 R11)",
        "Mục I.1 lặp cụm “phân tích đa thức thành nhân tử phân tích đa thức thành nhân tử”, thiếu chữ “biết” (“Nhận dấu hiệu...”); Bảng 2 R5 thiếu ngoặc mở “27,5%)”; Bảng 3 R11 viết “vàdấu hiệu”, thiếu chữ “hình” (“của chữ nhật”).",
        "Lỗi lặp từ, thiếu chữ, dính chữ và thiếu dấu ngoặc.",
        "Xóa cụm từ lặp, bổ sung “Nhận biết dấu hiệu...”, “hình chữ nhật”, thêm ngoặc “(27,5%)”, tách “và dấu hiệu”."
    )
]

LOI_DECUONG = [
    (
        "Đề cương Toán 8 cuối HKI NH 2026-2027.docx",
        "Trang 3 — Phần II.B (Hình học), Bài 3",
        "Đề cho tam giác ABC (AB < AC); ý b) yêu cầu: “Tìm điều kiện của tam giác ABC để tứ giác ADCK là hình chữ nhật.”",
        "Mâu thuẫn giả thiết: ADCK là hình chữ nhật khi và chỉ khi AD ⊥ BC, tức tam giác ABC cân tại A (AB = AC), mâu thuẫn với điều kiện AB < AC đã cho ở đầu bài.",
        "Bỏ điều kiện “(AB < AC)” ở giả thiết ban đầu của Bài 3."
    )
]

# Build DOCX
doc = Document()
for s in doc.sections:
    s.page_width = Mm(210); s.page_height = Mm(297)
    s.top_margin = Mm(20); s.bottom_margin = Mm(20)
    s.left_margin = Mm(25); s.right_margin = Mm(15)

add_p(doc, "TRƯỜNG THCS TRẦN PHÚ — TỔ TOÁN – TIN", bold=True, size=12, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=2)
add_p(doc, "PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP", bold=True, size=14, align=WD_ALIGN_PARAGRAPH.CENTER, space_before=4, space_after=2)
add_p(doc, "Môn: Toán 8 — Kiểm tra cuối Học kì I, Năm học 2026–2027", italic=True, size=13, align=WD_ALIGN_PARAGRAPH.CENTER, space_after=8)

add_p(doc, "A. BỐI CẢNH HỒ SƠ THẨM ĐỊNH", bold=True, size=13, space_before=4, space_after=3)
add_labeled_p(doc, "1. Môn học & Khối lớp: ", "Toán 8 (Giáo viên biên soạn theo hồ sơ: Lê Thị Bình, Trần Long Hải).")
add_labeled_p(doc, "2. Kỳ kiểm tra & Thời lượng: ", "Kiểm tra đánh giá cuối Học kì I, năm học 2026–2027; thời lượng 90 phút; thang điểm 10,0.")
add_labeled_p(doc, "3. Hình thức kiểm tra: ", "Trắc nghiệm (3,0 điểm — 12 câu) kết hợp Tự luận (7,0 điểm — 5 bài).")
add_labeled_p(doc, "4. Hồ sơ đầu vào đã đọc & render trực quan: ", "Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx; Đề cương Toán 8 cuối HKI NH 2026-2027.docx (đã xuất PDF qua MS Word và kiểm tra trực tiếp toàn bộ 6 trang in, gồm 74 Word Equation, 106 MathType OLE và 127 hình ảnh/biểu đồ); đối chiếu với Phu-luc-3-Toan 8.docx.")
add_labeled_p(doc, "5. Phạm vi thẩm định: ", "Chức năng 1 (Ma trận & Bản đặc tả) và Chức năng 2 (Đề cương ôn tập, gồm 2 Đề tham khảo). Chưa bao gồm đề thi chính thức và hướng dẫn chấm.")

add_p(doc, "B. CHỨC NĂNG 1 — THẨM ĐỊNH MA TRẬN & BẢN ĐẶC TẢ", bold=True, size=13, space_before=6, space_after=3, color=(0, 51, 128))
add_labeled_p(doc, "• Kiểm chứng số học (Bảng 2): ",
    "Hàng ngang (chủ đề): CĐ 1 Đa thức (2,0đ = 20%) + CĐ 2 Hằng đẳng thức (2,75đ = 27,5%) + CĐ 3 Tứ giác (2,0đ = 20%) + CĐ 4 Định lí Thalès (1,5đ = 15%) + CĐ 5 Thu thập DL (1,25đ = 12,5%) + CĐ 6 Phân tích DL (0,5đ = 5%) = 10,0 điểm (100%). "
    "Hàng dọc (mức độ): NB = 2,5đ TN + 1,5đ TL = 4,0đ (40%); TH = 0,5đ TN + 2,5đ TL = 3,0đ (30%); VD = 2,5đ TL (25%); VDC = 0,5đ TL (5%). Tổng TN = 3,0đ (30%), TL = 7,0đ (70%), Tổng = 10,0 điểm (100%).", size=12)

add_p(doc, "1. Những điểm đạt:", bold=True, size=12, space_before=3, space_after=2)
for d in [
    "Phạm vi kiến thức bao phủ đủ cả 5 chương Học kì I (Chương I, II, III, IV, V), khớp 100% với Phụ lục III môn Toán 8.",
    "Toàn bộ phép toán số học hàng ngang, hàng dọc và tỉ lệ điểm (40% NB – 30% TH – 25% VD – 5% VDC; 30% TN – 70% TL) chính xác bằng 10,0 điểm (100%)."
]:
    add_p(doc, f"- {d}", size=12, space_after=2)

add_p(doc, "2. Lỗi xác định được (bắt buộc chỉnh sửa):", bold=True, size=12, space_before=3, space_after=3)
add_styled_table(doc, ["Tên tệp", "Câu / Mục", "Nội dung gốc", "Kết quả kiểm tra", "Đề nghị xử lý"], LOI_MATRAN, [30, 25, 38, 39, 38], font_size=10.5)

add_p(doc, "C. CHỨC NĂNG 2 — THẨM ĐỊNH ĐỀ CƯƠNG ÔN TẬP", bold=True, size=13, space_before=8, space_after=3, color=(0, 51, 128))
add_p(doc, "1. Những điểm đạt:", bold=True, size=12, space_before=2, space_after=2)
for d in [
    "Phạm vi bài tập Đại số (11 bài), Hình học (5 bài) và 2 Đề tham khảo bám sát đầy đủ 5 chương HKI trong Phụ lục III và Ma trận.",
    "Tự giải kiểm chứng các bài Đại số, Thống kê và Hình học: Bài 8 (x = -1, y = 1), Bài 9–11 Thống kê (số liệu đẹp, tổng 100%), Bài 1 Hình học (a: 8 cm, b: 4 cm, c: 6 cm thỏa bất đẳng thức tam giác, d: 15/7 cm), Bài 2, 4, 5 Hình học, Đề 1 (Câu 1–12, Bài 1–5: DB = 4 m), Đề 2 (Câu 1–8, 10–12, Bài 1–5: BC = 50 m) đều chính xác khoa học và tồn tại hình học."
]:
    add_p(doc, f"- {d}", size=12, space_after=2)

add_p(doc, "2. Lỗi xác định được (bắt buộc chỉnh sửa):", bold=True, size=12, space_before=3, space_after=3)
add_styled_table(doc, ["Tên tệp", "Câu / Mục", "Nội dung gốc", "Kết quả kiểm tra", "Đề nghị xử lý"], LOI_DECUONG, [30, 25, 38, 39, 38], font_size=10.5)

add_p(doc, "3. Điểm cần xác minh & Gợi ý cải thiện (không bắt buộc):", bold=True, size=12, space_before=4, space_after=2)
for g in [
    "Phần I Trắc nghiệm ghi “(GV đã đưa trên OLM)” nên chưa thẩm định được ngân hàng câu hỏi trên OLM (chỉ thẩm định 24 câu trắc nghiệm trong 2 Đề tham khảo).",
    "Lưu ý kỹ thuật khi in/xuất PDF: Bài 4b và Bài 6c (trang 1) dùng đối tượng MathType OLE (hiển thị đầy đủ dấu ngoặc trong Word có cài font MathType), nhưng dễ bị mất nét dấu ngoặc khi chuyển sang PDF hoặc mở trên máy thiếu font MathType — khuyến nghị kiểm tra bản in thử trước khi nhân bản.",
    "Đề 2 Câu 9 có sẵn ký hiệu vòng cung xanh góc bằng nhau tại đỉnh A trên hình vẽ (nhưng nét mảnh màu xanh lá, khi in đen trắng dễ mờ — gợi ý tô đậm hơn hoặc ghi thêm lời dẫn “AD là tia phân giác góc BAC”).",
    "Đề 1 Bài 4 cho giả thiết “đường cao AH” và Đề 2 Bài 4 gọi điểm “N là trung điểm BC” nhưng cả hai giả thiết này không được sử dụng trong các ý a, b, c: gợi ý lược bỏ cho gọn đề.",
    "Thống nhất kiểu đánh nhãn ý nhỏ (hiện lẫn “a/”, “b/” với “a)”, “b)”; trang 1 Bài 1 viết thường chữ “tìm” sau dấu “?”; trang 6 Đề 2 Bài 2a thiếu khoảng trắng “a)Thực hiện”)."
]:
    add_p(doc, f"- {g}", size=12, space_after=2)

add_p(doc, "D. KẾT LUẬN THẨM ĐỊNH", bold=True, size=13, space_before=6, space_after=3)
add_labeled_p(doc, "• Ma trận & Bản đặc tả Toán 8: ", "CẦN CHỈNH SỬA (đồng bộ lại vị trí Bài 1a, Bài 1b và hàng mức độ trong Bản đặc tả; sửa lỗi lặp từ/chính tả).", size=13)
add_labeled_p(doc, "• Đề cương ôn tập Toán 8: ", "CẦN CHỈNH SỬA NHẸ (bỏ ràng buộc AB < AC ở Hình học Bài 3 để tránh mâu thuẫn với ý b; kiểm tra bản in thử các công thức MathType ở Bài 4b, 6c và vòng cung phân giác ở Đề 2 Câu 9 khi in đen trắng).", size=13)

doc.save(DOCX_PATH)

# Build MD
md = [
    "# PHIẾU NHẬN XÉT, GÓP Ý THẨM ĐỊNH MA TRẬN, BẢN ĐẶC TẢ VÀ ĐỀ CƯƠNG ÔN TẬP — TOÁN 8 (CUỐI HKI 2026–2027)",
    "*Trường THCS Trần Phú — Tổ Toán – Tin | GV biên soạn: Lê Thị Bình, Trần Long Hải*",
    "",
    "## A. Bối cảnh hồ sơ",
    "- **Môn / Lớp / Kỳ:** Toán 8 — Cuối Học kì I, năm học 2026–2027; 90 phút; TN 3,0đ (12 câu) + TL 7,0đ (5 bài).",
    "- **Hồ sơ đã kiểm tra & render trực quan 6/6 trang:** `Matran_TOAN8_KiemtraCK_1-2026-2027 (1).docx`, `Đề cương Toán 8 cuối HKI NH 2026-2027.docx`, đối chiếu `Phu-luc-3-Toan 8.docx`.",
    "",
    "## B. Chức năng 1 — Ma trận & Bản đặc tả",
    "- **Kiểm chứng số học:** Hàng ngang `2,0 + 2,75 + 2,0 + 1,5 + 1,25 + 0,5 = 10,0đ (100%)`. Hàng dọc `NB 4,0đ (40%) + TH 3,0đ (30%) + VD 2,5đ (25%) + VDC 0,5đ (5%) = 10,0đ (100%)`. Phạm vi khớp 100% Phụ lục 3 (Chương I–V).",
    "",
    "| Tên tệp | Câu / Mục | Nội dung gốc | Kết quả kiểm tra | Đề nghị xử lý |",
    "|---|---|---|---|---|",
]
for r in LOI_MATRAN:
    md.append("| " + " | ".join(r) + " |")
md += [
    "",
    "## C. Chức năng 2 — Đề cương ôn tập",
    "| Tên tệp | Câu / Mục | Nội dung gốc | Kết quả kiểm tra | Đề nghị xử lý |",
    "|---|---|---|---|---|",
]
for r in LOI_DECUONG:
    md.append("| " + " | ".join(r) + " |")
md += [
    "",
    "## D. Kết luận",
    "- **Ma trận & Bản đặc tả Toán 8:** **CẦN CHỈNH SỬA**.",
    "- **Đề cương ôn tập Toán 8:** **CẦN CHỈNH SỬA**."
]
with open(MD_PATH, "w", encoding="utf-8") as f:
    f.write("\n".join(md) + "\n")

print("SAVED:", DOCX_PATH)
print("SAVED:", MD_PATH)
