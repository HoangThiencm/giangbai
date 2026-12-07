import os
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches

sys.path.insert(0, os.path.abspath("TROLYTHIEN/engine"))
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from de_cuong_docx_helper import add_text_with_math

OUT_DIR = "TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/07.12/TOAN_8"
IMG_DIR = "TROLYTHIEN/TEMP/07.12/img_toan8"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)

def set_cell_shading(cell, fill_hex):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>'))

def set_table_borders(table, color="000000", sz="4"):
    table._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="single" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'</w:tblBorders>'
    ))

def add_header_footer(doc, mon_label):
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.5)
    sec.bottom_margin = Cm(1.5)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.5)

    hdr = sec.header
    htbl = hdr.add_table(rows=1, cols=2, width=Cm(17.5))
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = htbl.rows[0].cells
    c0.width, c1.width = Cm(8.75), Cm(8.75)
    r0 = c0.paragraphs[0].add_run("Trường THCS Trần Phú")
    r0.font.name, r0.font.size = "Times New Roman", Pt(11)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p1.add_run("Giáo viên: Hoàng Tấn Thiên")
    r1.font.name, r1.font.size = "Times New Roman", Pt(11)
    htbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="0" w:color="5B9BD5"/></w:tblBorders>'
    ))

    ftr = sec.footer
    ftbl = ftr.add_table(rows=1, cols=3, width=Cm(17.5))
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    fc0, fc1, fc2 = ftbl.rows[0].cells
    fc0.width, fc1.width, fc2.width = Cm(7.0), Cm(4.375), Cm(6.125)
    fr0 = fc0.paragraphs[0].add_run(mon_label)
    fr0.font.name, fr0.font.size = "Times New Roman", Pt(11)
    fp1 = fc1.paragraphs[0]
    fp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr1a = fp1.add_run("- Trang ")
    fr1a.font.name, fr1a.font.size = "Times New Roman", Pt(11)
    fldSimple = OxmlElement('w:fldSimple')
    fldSimple.set(qn('w:instr'), 'PAGE')
    fp1._p.append(fldSimple)
    fr1b = fp1.add_run(" -")
    fr1b.font.name, fr1b.font.size = "Times New Roman", Pt(11)
    fp2 = fc2.paragraphs[0]
    fp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fr2 = fp2.add_run("Năm học: 2026-2027")
    fr2.font.name, fr2.font.size = "Times New Roman", Pt(11)
    ftbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}><w:top w:val="single" w:sz="6" w:space="0" w:color="5B9BD5"/></w:tblBorders>'
    ))

def add_p(doc, text="", bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, size=13, space_after=3):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        add_text_with_math(p, text, default_size_pt=size, bold=bold, italic=italic)
    return p

def draw_t8_chart(idx):
    fig, ax = plt.subplots(figsize=(5.0, 2.8), dpi=220)
    quarters = ["Quý I", "Quý II", "Quý III", "Quý IV"]
    vals = [120 + idx*10, 150 + idx*15, 135 + idx*10, 180 + idx*20]
    bars = ax.bar(quarters, vals, color=['#4472c4', '#ed7d31', '#a5a5a5', '#ffc000'], width=0.5)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width()/2, v + 4, str(v), ha='center', va='bottom', fontsize=10, fontweight='bold')
    ax.set_ylim(0, max(vals) + 40)
    ax.set_ylabel("Sản lượng (tấn)", fontsize=10)
    ax.set_title(f"Sản lượng thủy sản năm 202{5+idx%2}", fontsize=11, fontweight='bold')
    ax.grid(axis='y', linestyle='--', alpha=0.4)
    path = os.path.join(IMG_DIR, f"t8_de{idx}_chart.png")
    plt.tight_layout()
    plt.savefig(path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path

def draw_t8_thales(idx):
    fig, ax = plt.subplots(figsize=(4.2, 3.0), dpi=220)
    ax.set_aspect('equal')
    ax.axis('off')
    A = (1.5, 4.0)
    B = (0.0, 0.0)
    C = (5.0, 0.0)
    t = 0.45
    M = (A[0] + t*(B[0]-A[0]), A[1] + t*(B[1]-A[1]))
    N = (A[0] + t*(C[0]-A[0]), A[1] + t*(C[1]-A[1]))
    ax.plot([A[0], B[0], C[0], A[0]], [A[1], B[1], C[1], A[1]], 'k-', lw=1.8)
    ax.plot([M[0], N[0]], [M[1], N[1]], 'b-', lw=1.6)
    ax.text(A[0], A[1]+0.2, "A", ha='center', va='bottom', fontsize=11, fontweight='bold')
    ax.text(B[0]-0.2, B[1]-0.1, "B", ha='right', va='top', fontsize=11, fontweight='bold')
    ax.text(C[0]+0.2, C[1]-0.1, "C", ha='left', va='top', fontsize=11, fontweight='bold')
    ax.text(M[0]-0.25, M[1]+0.05, "M", ha='right', va='center', fontsize=11, fontweight='bold', color='blue')
    ax.text(N[0]+0.25, N[1]+0.05, "N", ha='left', va='center', fontsize=11, fontweight='bold', color='blue')
    ax.set_xlim(-0.8, 5.8)
    ax.set_ylim(-0.6, 4.6)
    path = os.path.join(IMG_DIR, f"t8_de{idx}_thales.png")
    plt.tight_layout()
    plt.savefig(path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path

DE_DATA = [
    {
        "de": 1,
        "tn": [
            ("Câu 1. Bậc của đơn thức $-3x^2y^3z$ là:", "A. $3$", "B. $5$", "C. $6$", "D. $7$", "C"),
            ("Câu 2. Biểu thức nào sau đây là đơn thức?", "A. $x + y$", "B. $2x^2y$", "C. $\\frac{x}{y}$", "D. $x^2 - 1$", "B"),
            ("Câu 3. Kết quả của phép nhân $2x(x - 3)$ là:", "A. $2x^2 - 3$", "B. $2x^2 - 6x$", "C. $2x - 6$", "D. $x^2 - 6x$", "B"),
            ("Câu 4. Khai triển hằng đẳng thức $(x + 2)^2$ ta được:", "A. $x^2 + 4$", "B. $x^2 + 2x + 4$", "C. $x^2 + 4x + 4$", "D. $x^2 - 4x + 4$", "C"),
            ("Câu 5. Kết quả phép chia $(6x^3y^2) : (2xy)$ là:", "A. $3x^2y$", "B. $3x^3y^2$", "C. $4x^2y$", "D. $3xy$", "A"),
            ("Câu 6. Cho $\\triangle ABC$ có $MN \\parallel BC$ ($M \\in AB, N \\in AC$). Theo định lí Thalès ta có:", "A. $\\frac{AM}{AB} = \\frac{AN}{AC}$", "B. $\\frac{AM}{MB} = \\frac{AC}{AN}$", "C. $\\frac{AB}{MB} = \\frac{AN}{NC}$", "D. $\\frac{AM}{MN} = \\frac{AB}{BC}$", "A"),
            ("Câu 7. Đường trung bình của tam giác có độ dài bằng:", "A. Độ dài cạnh đáy", "B. Nửa độ dài cạnh thứ ba", "C. Hai lần cạnh thứ ba", "D. Một phần ba cạnh thứ ba", "B"),
            ("Câu 8. Tứ giác có bốn cạnh bằng nhau và bốn góc bằng nhau là:", "A. Hình chữ nhật", "B. Hình thoi", "C. Hình vuông", "D. Hình bình hành", "C"),
            ("Câu 9. Hình bình hành có một góc vuông là:", "A. Hình thang cân", "B. Hình thoi", "C. Hình chữ nhật", "D. Hình vuông", "C"),
            ("Câu 10. Dữ liệu nào sau đây là dữ liệu định lượng?", "A. Tên các môn học", "B. Chiều cao của học sinh (cm)", "C. Xếp loại hạnh kiểm", "D. Sở thích cá nhân", "B"),
            ("Câu 11. Để biểu diễn tỉ lệ phần trăm các loại học lực của một lớp, biểu đồ thích hợp nhất là:", "A. Biểu đồ đoạn thẳng", "B. Biểu đồ hình quạt tròn", "C. Biểu đồ tranh", "D. Bảng số liệu", "B"),
            ("Câu 12. Trong biểu đồ cột, chiều cao của mỗi cột biểu thị:", "A. Tên đối tượng", "B. Giá trị của dữ liệu", "C. Thời gian thu thập", "D. Đơn vị đo", "B"),
        ],
        "b1a": "Thực hiện phép tính: $2x(3x - 5) - 6x^2$",
        "b1b": "Rút gọn biểu thức: $(x + 3)^2 - (x - 3)(x + 3)$",
        "b1c": "Thực hiện phép chia: $(12x^3y^2 - 8x^2y^3 + 4xy) : (4xy)$",
        "b1d": "Tính giá trị biểu thức $A = x^2 - 4x + 4$ tại $x = 102$.",
        "b2a": "Phân tích đa thức thành nhân tử: $3x^2 - 6xy$",
        "b2b": "Phân tích đa thức thành nhân tử: $x^2 - 9 + 2(x - 3)$",
        "b3a": "Quan sát biểu đồ sản lượng thủy sản (hình dưới). Hãy cho biết quý nào có sản lượng cao nhất và cao hơn quý thấp nhất bao nhiêu tấn?",
        "b41": "Cho $\\triangle ABC$ có $MN \\parallel BC$ ($M \\in AB, N \\in AC$), biết $AM = 4\\text{ cm}$, $MB = 2\\text{ cm}$, $AN = 6\\text{ cm}$. Tính độ dài đoạn thẳng $NC$ (như hình vẽ).",
        "b42": "Cho $\\triangle ABC$ vuông tại $A$, đường trung tuyến $AM$. Kẻ $MD \\perp AB$ tại $D$, $ME \\perp AC$ tại $E$.\n  a) Chứng minh tứ giác $ADME$ là hình chữ nhật.\n  b) Gọi $I$ là điểm đối xứng với $M$ qua $E$. Chứng minh tứ giác $AMCI$ là hình thoi.",
        "b5": "Giữa hai điểm $B$ và $C$ bị ngăn cách bởi một hồ nước. Để đo khoảng cách $BC$, người ta chọn điểm $A$ và xác định trung điểm $M$ của $AB$, trung điểm $N$ của $AC$, đo được $MN = 45\\text{ m}$. Tính khoảng cách $BC$."
    },
    {
        "de": 2,
        "tn": [
            ("Câu 1. Hệ số của đơn thức $-7x^3y^2$ là:", "A. $3$", "B. $5$", "C. $-7$", "D. $2$", "C"),
            ("Câu 2. Đa thức $x^2y - 3xy + 5$ có bậc là:", "A. $2$", "B. $3$", "C. $4$", "D. $5$", "B"),
            ("Câu 3. Kết quả của $(x - 1)(x + 1)$ là:", "A. $x^2 - 1$", "B. $x^2 + 1$", "C. $x^2 - 2x + 1$", "D. $x^2 + 2x + 1$", "A"),
            ("Câu 4. Giá trị của $x^2 - 2x + 1$ tại $x = 11$ là:", "A. $100$", "B. $121$", "C. $144$", "D. $81$", "A"),
            ("Câu 5. Tổng của hai đơn thức $3x^2y$ và $-5x^2y$ là:", "A. $8x^2y$", "B. $-2x^2y$", "C. $-2x^4y^2$", "D. $2x^2y$", "B"),
            ("Câu 6. Nếu $AD$ là đường phân giác của $\\triangle ABC$ ($D \\in BC$) thì:", "A. $\\frac{DB}{DC} = \\frac{AB}{AC}$", "B. $\\frac{DB}{DC} = \\frac{AC}{AB}$", "C. $\\frac{AD}{AB} = \\frac{DC}{AC}$", "D. $DB = DC$", "A"),
            ("Câu 7. Cho $\\triangle ABC$ có $M, N$ lần lượt là trung điểm của $AB, AC$. Biết $BC = 14\\text{ cm}$, độ dài $MN$ là:", "A. $28\\text{ cm}$", "B. $7\\text{ cm}$", "C. $14\\text{ cm}$", "D. $3{,}5\\text{ cm}$", "B"),
            ("Câu 8. Hình thoi có hai đường chéo:", "A. Bằng nhau", "B. Vuông góc với nhau", "C. Song song", "D. Không cắt nhau", "B"),
            ("Câu 9. Tổng số đo bốn góc của một tứ giác bằng:", "A. $180^\\circ$", "B. $270^\\circ$", "C. $360^\\circ$", "D. $90^\\circ$", "C"),
            ("Câu 10. Phương pháp thu thập dữ liệu nào sau đây là gián tiếp?", "A. Đo chiều cao học sinh", "B. Phỏng vấn trực tiếp", "C. Tra cứu trên trang web chính thống", "D. Đếm số xe qua cổng", "C"),
            ("Câu 11. Dữ liệu nào KHÔNG phải là số liệu?", "A. Cân nặng (kg)", "B. Số học sinh giỏi", "C. Quốc tịch", "D. Điểm kiểm tra", "C"),
            ("Câu 12. Biểu đồ đoạn thẳng thường dùng để biểu diễn:", "A. Sự thay đổi của dữ liệu theo thời gian", "B. Tỉ lệ phần trăm", "C. So sánh các loại trái cây", "D. Dữ liệu định tính", "A"),
        ],
        "b1a": "Thực hiện phép tính: $3x(x^2 - 2x + 1) - 3x^3$",
        "b1b": "Rút gọn biểu thức: $(2x - 1)^2 - 4x(x - 1)$",
        "b1c": "Thực hiện phép chia: $(15x^4y^2 - 10x^3y^3) : (5x^2y^2)$",
        "b1d": "Tính nhanh: $99^2 + 2 \\cdot 99 + 1$",
        "b2a": "Phân tích đa thức thành nhân tử: $5x^2y - 10xy^2$",
        "b2b": "Phân tích đa thức thành nhân tử: $x^2 - y^2 + 4x - 4y$",
        "b3a": "Quan sát biểu đồ sản lượng thủy sản (hình dưới). Tính tổng sản lượng thủy sản của cả $4$ quý.",
        "b41": "Cho $\\triangle ABC$ có $MN \\parallel BC$ ($M \\in AB, N \\in AC$), biết $AM = 6\\text{ cm}$, $AB = 9\\text{ cm}$, $NC = 4\\text{ cm}$. Tính độ dài đoạn thẳng $AN$.",
        "b42": "Cho hình bình hành $ABCD$ có $AB = 2AD$. Gọi $E, F$ lần lượt là trung điểm của $AB$ và $CD$.\n  a) Chứng minh tứ giác $AEFD$ là hình thoi.\n  b) Chứng minh $AF \\perp DE$.",
        "b5": "Một người cắm một chiếc cọc cao $1{,}5\\text{ m}$ vuông góc với mặt đất và đo được bóng của cọc dài $2\\text{ m}$. Cùng lúc đó, bóng của một cái cây dài $8\\text{ m}$. Tính chiều cao của cái cây."
    },
    {
        "de": 3,
        "tn": [
            ("Câu 1. Đơn thức đồng dạng với $-4x^2y$ là:", "A. $-4xy^2$", "B. $5x^2y$", "C. $2x^2y^2$", "D. $-4x^2$", "B"),
            ("Câu 2. Kết quả phép tính $(2x^2y) \\cdot (-3xy^3)$ là:", "A. $-6x^3y^4$", "B. $-6x^2y^3$", "C. $6x^3y^4$", "D. $-x^3y^4$", "A"),
            ("Câu 3. Khai triển $(x - 3)^2$ ta được:", "A. $x^2 - 9$", "B. $x^2 - 3x + 9$", "C. $x^2 - 6x + 9$", "D. $x^2 + 6x + 9$", "C"),
            ("Câu 4. Biểu thức $x^3 + 8$ viết dưới dạng tích là:", "A. $(x + 2)(x^2 - 2x + 4)$", "B. $(x + 2)(x^2 + 2x + 4)$", "C. $(x - 2)(x^2 + 2x + 4)$", "D. $(x + 2)^3$", "A"),
            ("Câu 5. Bậc của đa thức $5x^4 - 2x^2y^3 + 7$ là:", "A. $4$", "B. $5$", "C. $6$", "D. $9$", "B"),
            ("Câu 6. Cho $\\triangle ABC$ có $MN \\parallel BC$, $AM = 3, MB = 6, AN = 4$. Độ dài $NC$ là:", "A. $2$", "B. $8$", "C. $6$", "D. $12$", "B"),
            ("Câu 7. Trong $\\triangle ABC$, $AD$ là đường phân giác, $AB = 4, AC = 6, BD = 2$. Độ dài $DC$ là:", "A. $3$", "B. $4$", "C. $1{,}5$", "D. $6$", "A"),
            ("Câu 8. Hình chữ nhật có hai cạnh kề bằng nhau là:", "A. Hình thoi", "B. Hình vuông", "C. Hình bình hành", "D. Hình thang cân", "B"),
            ("Câu 9. Hình thang có hai đường chéo bằng nhau là:", "A. Hình thang vuông", "B. Hình thang cân", "C. Hình bình hành", "D. Hình thoi", "B"),
            ("Câu 10. Dữ liệu về màu sắc yêu thích của học sinh là:", "A. Dữ liệu định lượng", "B. Dữ liệu định tính", "C. Số liệu rời rạc", "D. Số liệu liên tục", "B"),
            ("Câu 11. Một biểu đồ hình quạt tròn có tổng các tỉ lệ phần trăm bằng:", "A. $50\\%$", "B. $100\\%$", "C. $180\\%$", "D. $360\\%$", "B"),
            ("Câu 12. Khi lập bảng thống kê số học sinh vắng mặt trong tuần, dữ liệu thu được thuộc loại:", "A. Số liệu", "B. Không phải số liệu", "C. Dữ liệu chữ", "D. Dữ liệu hình ảnh", "A"),
        ],
        "b1a": "Thực hiện phép tính: $4x(x - 2) - (2x - 1)^2$",
        "b1b": "Rút gọn biểu thức: $(x + 2)^3 - x^3 - 6x^2$",
        "b1c": "Thực hiện phép chia: $(18x^3y - 12x^2y^2 + 6xy) : (6xy)$",
        "b1d": "Tính giá trị biểu thức $B = x^2 + 6x + 9$ tại $x = 97$.",
        "b2a": "Phân tích đa thức thành nhân tử: $x^2 - 4x$",
        "b2b": "Phân tích đa thức thành nhân tử: $x^2 - 16 + 3(x + 4)$",
        "b3a": "Quan sát biểu đồ sản lượng thủy sản (hình dưới). Tính tỉ số phần trăm sản lượng Quý IV so với Quý I.",
        "b41": "Cho $\\triangle ABC$ có $MN \\parallel BC$ ($M \\in AB, N \\in AC$), biết $AM = 5\\text{ cm}$, $MB = 10\\text{ cm}$, $BC = 18\\text{ cm}$. Tính độ dài đoạn thẳng $MN$.",
        "b42": "Cho $\\triangle ABC$ cân tại $A$, đường cao $AH$. Gọi $M$ là trung điểm của $AC$, $D$ là điểm đối xứng với $H$ qua $M$.\n  a) Chứng minh tứ giác $AHCD$ là hình chữ nhật.\n  b) Chứng minh tứ giác $ABHD$ là hình bình hành.",
        "b5": "Để đo chiều rộng $BC$ của một khúc sông, người ta chọn điểm $A$ trên bờ, xác định trung điểm $M$ của $AB$, trung điểm $N$ của $AC$ và đo được $MN = 32\\text{ m}$. Tính chiều rộng $BC$ của khúc sông."
    },
    {
        "de": 4,
        "tn": [
            ("Câu 1. Kết quả phép cộng $2x^2y + 5x^2y$ là:", "A. $7x^4y^2$", "B. $7x^2y$", "C. $10x^2y$", "D. $7xy$", "B"),
            ("Câu 2. Tích $(x + 4)(x - 4)$ bằng:", "A. $x^2 - 8$", "B. $x^2 + 16$", "C. $x^2 - 16$", "D. $x^2 - 8x + 16$", "C"),
            ("Câu 3. Kết quả của phép chia $8x^5 : (-2x^2)$ là:", "A. $-4x^3$", "B. $4x^3$", "C. $-4x^7$", "D. $-6x^3$", "A"),
            ("Câu 4. Biểu thức $x^2 - 10x + 25$ viết dưới dạng bình phương là:", "A. $(x - 5)^2$", "B. $(x + 5)^2$", "C. $(x - 25)^2$", "D. $(x - 10)^2$", "A"),
            ("Câu 5. Giá trị của đa thức $P = x^2 - y^2$ tại $x = 5, y = 3$ là:", "A. $2$", "B. $16$", "C. $34$", "D. $4$", "B"),
            ("Câu 6. Cho $\\triangle ABC$, $M$ là trung điểm $AB$, $N$ là trung điểm $AC$. Nếu $MN = 5\\text{ cm}$ thì $BC$ bằng:", "A. $2{,}5\\text{ cm}$", "B. $5\\text{ cm}$", "C. $10\\text{ cm}$", "D. $15\\text{ cm}$", "C"),
            ("Câu 7. Cho $\\triangle ABC$ có $DE \\parallel BC$ ($D \\in AB, E \\in AC$). Khẳng định nào đúng?", "A. $\\frac{AD}{DB} = \\frac{AE}{EC}$", "B. $\\frac{AD}{AB} = \\frac{EC}{AC}$", "C. $\\frac{DB}{AB} = \\frac{AE}{AC}$", "D. $AD = AE$", "A"),
            ("Câu 8. Tứ giác có hai cạnh đối song song và bằng nhau là:", "A. Hình thang cân", "B. Hình bình hành", "C. Hình thoi", "D. Hình vuông", "B"),
            ("Câu 9. Hình thoi có một góc vuông là:", "A. Hình chữ nhật", "B. Hình vuông", "C. Hình bình hành", "D. Hình thang cân", "B"),
            ("Câu 10. Dữ liệu nào sau đây là dữ liệu định lượng?", "A. Giới tính", "B. Nhiệt độ trung bình hàng ngày", "C. Tên các tỉnh thành", "D. Môn thể thao yêu thích", "B"),
            ("Câu 11. Để so sánh điểm trung bình môn Toán và Ngữ văn của hai lớp 8A và 8B, ta nên dùng:", "A. Biểu đồ cột kép", "B. Biểu đồ quạt tròn", "C. Biểu đồ đoạn thẳng", "D. Biểu đồ tranh", "A"),
            ("Câu 12. Trong bảng thống kê, tổng các tần số bằng:", "A. $100$", "B. Tổng số đối tượng được điều tra", "C. Số lớn nhất", "D. Trung bình cộng", "B"),
        ],
        "b1a": "Thực hiện phép tính: $5x(x - 1) - 5x^2 + 3x$",
        "b1b": "Rút gọn biểu thức: $(x - 2)^2 + (x + 2)^2 - 2x^2$",
        "b1c": "Thực hiện phép chia: $(20x^3y^2 - 15x^2y + 5xy) : (5xy)$",
        "b1d": "Tính nhanh: $103^2 - 9$",
        "b2a": "Phân tích đa thức thành nhân tử: $7x^2 - 14x$",
        "b2b": "Phân tích đa thức thành nhân tử: $x^2 - 25 + 5(x - 5)$",
        "b3a": "Quan sát biểu đồ sản lượng thủy sản (hình dưới). Quý II tăng bao nhiêu tấn so với Quý I?",
        "b41": "Cho $\\triangle ABC$ có $MN \\parallel BC$ ($M \\in AB, N \\in AC$), biết $AM = 3\\text{ cm}$, $MB = 6\\text{ cm}$, $AN = 4\\text{ cm}$. Tính $AC$.",
        "b42": "Cho hình chữ nhật $ABCD$. Gọi $E, F, G, H$ lần lượt là trung điểm của các cạnh $AB, BC, CD, DA$.\n  a) Chứng minh tứ giác $EFGH$ là hình thoi.\n  b) Khi hình chữ nhật $ABCD$ có $AB = AD$ thì tứ giác $EFGH$ là hình gì? Vì sao?",
        "b5": "Một chiếc thang dài $5\\text{ m}$ tựa vào tường, chân thang cách tường $3\\text{ m}$. Tính độ cao từ mặt đất lên đến đỉnh thang."
    },
    {
        "de": 5,
        "tn": [
            ("Câu 1. Biểu thức nào sau đây KHÔNG phải là đơn thức?", "A. $5$", "B. $-2x^3y$", "C. $x + 2y$", "D. $\\frac{1}{2}xy^2$", "C"),
            ("Câu 2. Kết quả của phép tính $(x + 5)^2$ là:", "A. $x^2 + 25$", "B. $x^2 + 5x + 25$", "C. $x^2 + 10x + 25$", "D. $x^2 - 10x + 25$", "C"),
            ("Câu 3. Kết quả của $(10x^4y^3) : (2x^2y)$ là:", "A. $5x^2y^2$", "B. $5x^6y^4$", "C. $8x^2y^2$", "D. $5x^2y^3$", "A"),
            ("Câu 4. Biểu thức $x^3 - 27$ bằng:", "A. $(x - 3)(x^2 + 3x + 9)$", "B. $(x - 3)(x^2 - 3x + 9)$", "C. $(x + 3)(x^2 - 3x + 9)$", "D. $(x - 3)^3$", "A"),
            ("Câu 5. Bậc của đơn thức $9x^3y^4$ là:", "A. $3$", "B. $4$", "C. $7$", "D. $9$", "C"),
            ("Câu 6. Trong $\\triangle ABC$, $AD$ là đường phân giác, biết $AB = 6, AC = 9, BD = 4$. Độ dài $DC$ là:", "A. $6$", "B. $5$", "C. $8$", "D. $3$", "A"),
            ("Câu 7. Đường trung bình của $\\triangle ABC$ song song với $BC$ có độ dài $6\\text{ cm}$. Độ dài $BC$ là:", "A. $3\\text{ cm}$", "B. $6\\text{ cm}$", "C. $12\\text{ cm}$", "D. $18\\text{ cm}$", "C"),
            ("Câu 8. Hình bình hành có hai đường chéo bằng nhau là:", "A. Hình thoi", "B. Hình chữ nhật", "C. Hình thang cân", "D. Hình vuông", "B"),
            ("Câu 9. Hình vuông có cạnh bằng $5\\text{ cm}$ thì độ dài đường chéo là:", "A. $5\\text{ cm}$", "B. $10\\text{ cm}$", "C. $\\sqrt{50}\\text{ cm}$", "D. $25\\text{ cm}$", "C"),
            ("Câu 10. Dữ liệu nào là dữ liệu định tính?", "A. Tuổi của giáo viên", "B. Tên các loài hoa", "C. Số trang sách", "D. Diện tích phòng học", "B"),
            ("Câu 11. Biểu đồ nào thích hợp nhất để theo dõi nhiệt độ trung bình các tháng trong năm?", "A. Biểu đồ đoạn thẳng", "B. Biểu đồ quạt tròn", "C. Biểu đồ tranh", "D. Bảng phân loại", "A"),
            ("Câu 12. Trong một lớp học có $40$ học sinh, có $10$ học sinh giỏi. Tỉ lệ phần trăm học sinh giỏi là:", "A. $10\\%$", "B. $20\\%$", "C. $25\\%$", "D. $40\\%$", "C"),
        ],
        "b1a": "Thực hiện phép tính: $2x(x + 3) - (x + 1)^2$",
        "b1b": "Rút gọn biểu thức: $(3x - 2)(3x + 2) - 9x^2$",
        "b1c": "Thực hiện phép chia: $(24x^3y^2 - 16x^2y^2 + 8xy) : (8xy)$",
        "b1d": "Tính giá trị biểu thức $C = x^2 - 8x + 16$ tại $x = 104$.",
        "b2a": "Phân tích đa thức thành nhân tử: $4x^2y - 8xy$",
        "b2b": "Phân tích đa thức thành nhân tử: $x^2 - 36 + 2(x + 6)$",
        "b3a": "Quan sát biểu đồ sản lượng thủy sản (hình dưới). Tính sản lượng trung bình mỗi quý.",
        "b41": "Cho $\\triangle ABC$ có $MN \\parallel BC$ ($M \\in AB, N \\in AC$), biết $AM = 8\\text{ cm}$, $MB = 4\\text{ cm}$, $AN = 10\\text{ cm}$. Tính $NC$.",
        "b42": "Cho $\\triangle ABC$ vuông tại $A$ ($AB < AC$), đường trung tuyến $AM$. Kẻ $MN \\perp AB$ tại $N$, $MP \\perp AC$ tại $P$.\n  a) Chứng minh tứ giác $ANMP$ là hình chữ nhật.\n  b) Gọi $K$ là điểm đối xứng với $M$ qua $N$. Chứng minh tứ giác $AMBK$ là hình thoi.",
        "b5": "Một cột cờ có bóng trên mặt đất dài $6\\text{ m}$. Cùng thời điểm đó, một thanh sắt cao $2\\text{ m}$ cắm thẳng đứng có bóng dài $1{,}5\\text{ m}$. Tính chiều cao của cột cờ."
    }
]

for d in DE_DATA:
    idx = d["de"]
    chart_path = draw_t8_chart(idx)
    thales_path = draw_t8_thales(idx)

    doc = Document()
    add_header_footer(doc, "Môn: Toán – Đại số & Hình học 8")

    add_p(doc, f"ĐỀ THAM KHẢO KIỂM TRA CUỐI HỌC KÌ I – SỐ {idx}", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, space_after=2)
    add_p(doc, "Môn: Toán 8 – Thời gian làm bài: 90 phút (Không kể thời gian phát đề)", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12, space_after=8)

    add_p(doc, "I. TRẮC NGHIỆM KHÁCH QUAN (3,0 điểm)", bold=True, size=13, space_after=4)
    for q, a, b, c, d_opt, _ in d["tn"]:
        add_p(doc, q, size=13, space_after=1)
        add_p(doc, f"    {a}          {b}          {c}          {d_opt}", size=13, space_after=3)

    add_p(doc, "II. TỰ LUẬN (7,0 điểm)", bold=True, size=13, space_after=4)
    add_p(doc, "Bài 1 (2,0 điểm):", bold=True, size=13, space_after=2)
    add_p(doc, f"  a) {d['b1a']}", size=13, space_after=2)
    add_p(doc, f"  b) {d['b1b']}", size=13, space_after=2)
    add_p(doc, f"  c) {d['b1c']}", size=13, space_after=2)
    add_p(doc, f"  d) {d['b1d']}", size=13, space_after=4)

    add_p(doc, "Bài 2 (1,5 điểm):", bold=True, size=13, space_after=2)
    add_p(doc, f"  a) {d['b2a']}", size=13, space_after=2)
    add_p(doc, f"  b) {d['b2b']}", size=13, space_after=4)

    add_p(doc, f"Bài 3 (0,5 điểm): {d['b3a']}", size=13, space_after=2)
    p_c = doc.add_paragraph()
    p_c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_c.add_run().add_picture(chart_path, width=Cm(9.5))

    add_p(doc, "Bài 4 (2,5 điểm):", bold=True, size=13, space_after=2)
    add_p(doc, f"  4.1) {d['b41']}", size=13, space_after=2)
    p_t = doc.add_paragraph()
    p_t.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_t.add_run().add_picture(thales_path, width=Cm(6.5))
    add_p(doc, f"  4.2) {d['b42']}", size=13, space_after=4)

    add_p(doc, f"Bài 5 (0,5 điểm): {d['b5']}", size=13, space_after=4)

    doc.add_page_break()
    add_p(doc, f"ĐÁP ÁN VÀ HƯỚNG DẪN CHẤM – ĐỀ SỐ {idx} (TOÁN 8)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, space_after=6)
    add_p(doc, "I. BẢNG ĐÁP ÁN TRẮC NGHIỆM (Mỗi câu đúng 0,25 điểm)", bold=True, size=13, space_after=4)
    tbl = doc.add_table(rows=2, cols=13)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    tbl.rows[0].cells[0].paragraphs[0].add_run("Câu").bold = True
    tbl.rows[1].cells[0].paragraphs[0].add_run("Đáp án").bold = True
    set_cell_shading(tbl.rows[0].cells[0], "F2F2F2")
    for i in range(12):
        c_hdr, c_ans = tbl.rows[0].cells[i+1], tbl.rows[1].cells[i+1]
        set_cell_shading(c_hdr, "F2F2F2")
        p_h = c_hdr.paragraphs[0]
        p_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_h.add_run(str(i+1)).bold = True
        p_a = c_ans.paragraphs[0]
        p_a.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_a.add_run(d["tn"][i][5])

    add_p(doc, "", space_after=6)
    add_p(doc, "II. HƯỚNG DẪN CHẤM TỰ LUẬN (7,0 điểm)", bold=True, size=13, space_after=4)
    add_p(doc, "• Bài 1 (2,0 điểm): Mỗi ý đúng đạt 0,5 điểm.", size=13, space_after=2)
    add_p(doc, "• Bài 2 (1,5 điểm): Ý a đạt 0,5 điểm; ý b đạt 1,0 điểm.", size=13, space_after=2)
    add_p(doc, "• Bài 3 (0,5 điểm): Đọc đúng số liệu và tính toán chính xác đạt 0,5 điểm.", size=13, space_after=2)
    add_p(doc, "• Bài 4 (2,5 điểm): Bài 4.1 đúng đạt 0,5 điểm; Bài 4.2 vẽ hình đúng (0,5đ), ý a (0,5đ), ý b (1,0đ).", size=13, space_after=2)
    add_p(doc, "• Bài 5 (0,5 điểm): Áp dụng đúng định lí Thalès / đường trung bình / Pythagore và kết luận đúng.", size=13, space_after=2)

    out_file = os.path.join(OUT_DIR, f"De_Tham_Khao_CKI_Toan8_So_{idx}.docx")
    doc.save(out_file)
    print("Saved:", out_file)
