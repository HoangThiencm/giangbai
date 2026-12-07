import os
import sys
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

sys.path.insert(0, os.path.abspath("TROLYTHIEN/engine"))
from docx import Document
from docx.shared import Inches, Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls
from de_cuong_docx_helper import add_text_with_math

OUT_DIR = "TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/07.12/TOAN_6"
IMG_DIR = "TROLYTHIEN/TEMP/07.12/img_toan6"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(IMG_DIR, exist_ok=True)

def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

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

def add_header_footer(doc, mon_label):
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.5)
    sec.bottom_margin = Cm(1.5)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.5)

    hdr = sec.header
    hp = hdr.paragraphs[0]
    hp.paragraph_format.space_after = Pt(0)
    htbl = hdr.add_table(rows=1, cols=2, width=Cm(17.5))
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    c0, c1 = htbl.rows[0].cells
    c0.width = Cm(8.75)
    c1.width = Cm(8.75)
    p0 = c0.paragraphs[0]
    r0 = p0.add_run("Trường THCS Trần Phú")
    r0.font.name = "Times New Roman"
    r0.font.size = Pt(11)
    p1 = c1.paragraphs[0]
    p1.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    r1 = p1.add_run("Giáo viên: Hoàng Tấn Thiên")
    r1.font.name = "Times New Roman"
    r1.font.size = Pt(11)
    tblPr = htbl._tbl.tblPr
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:bottom w:val="single" w:sz="6" w:space="0" w:color="5B9BD5"/>'
        f'</w:tblBorders>'
    ))

    ftr = sec.footer
    ftbl = ftr.add_table(rows=1, cols=3, width=Cm(17.5))
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    fc0, fc1, fc2 = ftbl.rows[0].cells
    fc0.width = Cm(7.0)
    fc1.width = Cm(4.375)
    fc2.width = Cm(6.125)
    fp0 = fc0.paragraphs[0]
    fr0 = fp0.add_run(mon_label)
    fr0.font.name = "Times New Roman"
    fr0.font.size = Pt(11)

    fp1 = fc1.paragraphs[0]
    fp1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    fr1a = fp1.add_run("- Trang ")
    fr1a.font.name = "Times New Roman"
    fr1a.font.size = Pt(11)
    fldSimple = OxmlElement('w:fldSimple')
    fldSimple.set(qn('w:instr'), 'PAGE')
    fp1._p.append(fldSimple)
    fr1b = fp1.add_run(" -")
    fr1b.font.name = "Times New Roman"
    fr1b.font.size = Pt(11)

    fp2 = fc2.paragraphs[0]
    fp2.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    fr2 = fp2.add_run("Năm học: 2026-2027")
    fr2.font.name = "Times New Roman"
    fr2.font.size = Pt(11)

    ftbl._tbl.tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="single" w:sz="6" w:space="0" w:color="5B9BD5"/>'
        f'</w:tblBorders>'
    ))

def add_p(doc, text="", bold=False, italic=False, align=WD_ALIGN_PARAGRAPH.LEFT, size=13, space_after=3):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if text:
        add_text_with_math(p, text, default_size_pt=size, bold=bold, italic=italic)
    return p

def draw_t6_shapes(idx):
    fig, ax = plt.subplots(figsize=(5.2, 3.2), dpi=220)
    ax.set_aspect('equal')
    ax.axis('off')
    L = 12 + idx * 2
    W = 8 + idx
    rect = patches.Rectangle((0, 0), L, W, linewidth=2, edgecolor='#1f4e79', facecolor='#e8f1fa')
    ax.add_patch(rect)
    cx, cy = L/2, W/2
    dx, dy = L*0.28, W*0.32
    diamond = patches.Polygon([[cx, cy+dy], [cx+dx, cy], [cx, cy-dy], [cx-dx, cy]],
                              closed=True, linewidth=1.8, edgecolor='#c00000', facecolor='#fce4d6')
    ax.add_patch(diamond)
    ax.text(L/2, -0.9, f"{L} m", ha='center', va='top', fontsize=11, fontweight='bold')
    ax.text(-0.6, W/2, f"{W} m", ha='right', va='center', fontsize=11, fontweight='bold')
    ax.plot([cx-dx, cx+dx], [cy, cy], '--', color='#555555', lw=1)
    ax.plot([cx, cx], [cy-dy, cy+dy], '--', color='#555555', lw=1)
    ax.set_xlim(-2.2, L+1.2)
    ax.set_ylim(-1.8, W+1.0)
    path = os.path.join(IMG_DIR, f"t6_de{idx}_bai5.png")
    plt.tight_layout()
    plt.savefig(path, bbox_inches='tight', transparent=False, facecolor='white')
    plt.close(fig)
    return path

DE_DATA = [
    {
        "de": 1,
        "tn": [
            ("Câu 1. Tập hợp các số tự nhiên khác 0 được kí hiệu là:", "A. $\\mathbb{N}$", "B. $\\mathbb{N}^*$", "C. $\\mathbb{Z}$", "D. $\\mathbb{Z}^*$", "B"),
            ("Câu 2. Số đối của số nguyên $-2026$ là:", "A. $2026$", "B. $-2026$", "C. $\\frac{1}{2026}$", "D. $0$", "A"),
            ("Câu 3. Trong các số sau, số nào chia hết cho cả $2$ và $5$?", "A. $125$", "B. $230$", "C. $412$", "D. $504$", "B"),
            ("Câu 4. Kết quả của phép tính $(-15) + (-25)$ là:", "A. $40$", "B. $-10$", "C. $-40$", "D. $10$", "C"),
            ("Câu 5. Sắp xếp các số nguyên $-5; 0; 3; -12$ theo thứ tự tăng dần là:", "A. $-12; -5; 0; 3$", "B. $0; 3; -5; -12$", "C. $-5; -12; 0; 3$", "D. $3; 0; -5; -12$", "A"),
            ("Câu 6. Trong các phát biểu sau, phát biểu nào đúng?", "A. $-7 > -3$", "B. $0 < -4$", "C. $-12 < -8$", "D. $5 < -5$", "C"),
            ("Câu 7. Hình nào sau đây KHÔNG có trục đối xứng?", "A. Hình vuông", "B. Hình tròn", "C. Hình bình hành", "D. Hình thang cân", "C"),
            ("Câu 8. Hình lục giác đều có bao nhiêu cạnh bằng nhau?", "A. $4$", "B. $5$", "C. $6$", "D. $8$", "C"),
            ("Câu 9. Chữ cái in hoa nào sau đây có tâm đối xứng?", "A. A", "B. H", "C. M", "D. T", "B"),
            ("Câu 10. Ước chung lớn nhất của $24$ và $36$ là:", "A. $6$", "B. $12$", "C. $18$", "D. $72$", "B"),
            ("Câu 11. Một hình thoi có độ dài hai đường chéo là $10\\text{ cm}$ và $8\\text{ cm}$. Diện tích hình thoi đó là:", "A. $80\\text{ cm}^2$", "B. $40\\text{ cm}^2$", "C. $36\\text{ cm}^2$", "D. $18\\text{ cm}^2$", "B"),
            ("Câu 12. Nhiệt độ ở một kho lạnh đang là $-4^\\circ\\text{C}$, tăng thêm $7^\\circ\\text{C}$ thì nhiệt độ mới là:", "A. $-11^\\circ\\text{C}$", "B. $11^\\circ\\text{C}$", "C. $3^\\circ\\text{C}$", "D. $-3^\\circ\\text{C}$", "C"),
        ],
        "b1a": "Tính giá trị biểu thức: $A = 2^3 \\cdot 15 - 2^3 \\cdot 5 + 20$",
        "b1b": "Tính hợp lí: $B = (-35) + 48 + (-65) + 52$",
        "b1c": "Liệt kê tất cả các ước nguyên của $-6$.",
        "b2a": "Tìm số nguyên $x$, biết: $x + 18 = -12$",
        "b2b": "Tìm số tự nhiên $x$, biết: $2x - 14 = 2^4$",
        "b2c": "Tìm số nguyên $x$, biết: $3(x - 2) = -15$",
        "b2d": "Tính: $45 - [30 - (5 - 2)^2]$",
        "b3a": "Kể tên $2$ hình phẳng trong tự nhiên hoặc hình học có cả trục đối xứng và tâm đối xứng.",
        "b3b": "Tính chu vi và diện tích một hình chữ nhật có chiều dài $12\\text{ cm}$ và chiều rộng $7\\text{ cm}$.",
        "b4": "Học sinh khối 6 của một trường có khoảng từ $200$ đến $250$ em. Khi xếp hàng $10$, hàng $12$ hay hàng $15$ đều vừa đủ. Tính số học sinh khối 6 của trường đó.",
        "b5": "Một mảnh vườn hình chữ nhật có chiều dài $14\\text{ m}$, chiều rộng $9\\text{ m}$. Ở chính giữa mảnh vườn người ta làm một bồn hoa hình thoi có hai đường chéo bằng $6\\text{ m}$ và $4\\text{ m}$ (như hình vẽ). Phần đất còn lại dùng để trồng cỏ.\n  a) Tính diện tích mảnh vườn hình chữ nhật.\n  b) Tính diện tích bồn hoa hình thoi và diện tích phần đất trồng cỏ.\n  c) Biết mỗi mét vuông cỏ giống có giá $45\\,000$ đồng. Tính số tiền mua cỏ giống."
    },
    {
        "de": 2,
        "tn": [
            ("Câu 1. Giá trị của lũy thừa $3^4$ là:", "A. $12$", "B. $81$", "C. $64$", "D. $27$", "B"),
            ("Câu 2. Số đối của số nguyên $15$ là:", "A. $-15$", "B. $15$", "C. $\\frac{1}{15}$", "D. $0$", "A"),
            ("Câu 3. Số nào sau đây chia hết cho $9$?", "A. $1234$", "B. $2345$", "C. $3456$", "D. $4567$", "C"),
            ("Câu 4. Kết quả của phép tính $(-12) \\cdot 5$ là:", "A. $60$", "B. $-60$", "C. $-7$", "D. $7$", "B"),
            ("Câu 5. Tập hợp các số nguyên kí hiệu là:", "A. $\\mathbb{N}$", "B. $\\mathbb{N}^*$", "C. $\\mathbb{Z}$", "D. $\\mathbb{Q}$", "C"),
            ("Câu 6. Trong các số $-9; -2; 0; 4$, số nhỏ nhất là:", "A. $0$", "B. $-2$", "C. $4$", "D. $-9$", "D"),
            ("Câu 7. Hình nào sau đây có đúng $4$ trục đối xứng?", "A. Hình chữ nhật", "B. Hình vuông", "C. Hình thoi", "D. Tam giác đều", "B"),
            ("Câu 8. Trong hình bình hành, khẳng định nào sau đây đúng?", "A. Bốn góc bằng nhau", "B. Hai đường chéo vuông góc", "C. Các cạnh đối song song và bằng nhau", "D. Bốn cạnh bằng nhau", "C"),
            ("Câu 9. Hình nào sau đây có tâm đối xứng?", "A. Tam giác đều", "B. Hình thang cân", "C. Hình bình hành", "D. Ngũ giác đều", "C"),
            ("Câu 10. Bội chung nhỏ nhất của $12$ và $18$ là:", "A. $6$", "B. $36$", "C. $72$", "D. $216$", "B"),
            ("Câu 11. Chu vi của một hình vuông có cạnh $9\\text{ cm}$ là:", "A. $18\\text{ cm}$", "B. $36\\text{ cm}$", "C. $81\\text{ cm}$", "D. $27\\text{ cm}$", "B"),
            ("Câu 12. Một tàu ngầm đang ở độ sâu $30\\text{ m}$ dưới mực nước biển, sau đó lặn xuống thêm $15\\text{ m}$. Độ sâu mới của tàu ngầm là:", "A. $-15\\text{ m}$", "B. $45\\text{ m}$", "C. $-45\\text{ m}$", "D. $15\\text{ m}$", "C"),
        ],
        "b1a": "Tính giá trị biểu thức: $A = 5^2 \\cdot 14 - 5^2 \\cdot 4 + 50$",
        "b1b": "Tính hợp lí: $B = (-125) \\cdot 7 \\cdot (-8)$",
        "b1c": "Tìm số đối của các số nguyên sau: $-19; 0; 2027$.",
        "b2a": "Tìm số nguyên $x$, biết: $x - 24 = -10$",
        "b2b": "Tìm số tự nhiên $x$, biết: $3x + 5 = 2^5$",
        "b2c": "Tìm số nguyên $x$, biết: $-4x = 36$",
        "b2d": "Tính: $100 - [60 - (7 - 3)^2]$",
        "b3a": "Vẽ một hình vuông cạnh $4\\text{ cm}$ và chỉ ra số trục đối xứng của hình vuông đó.",
        "b3b": "Một hình thang cân có đáy lớn $14\\text{ cm}$, đáy nhỏ $8\\text{ cm}$ và chiều cao $5\\text{ cm}$. Tính diện tích hình thang cân đó.",
        "b4": "Cô giáo chủ nhiệm muốn chia $48$ quyển vở và $36$ chiếc bút bi thành các phần thưởng như nhau. Hỏi có thể chia được nhiều nhất bao nhiêu phần thưởng? Khi đó mỗi phần thưởng có bao nhiêu quyển vở, bao nhiêu bút bi?",
        "b5": "Một sân trường hình chữ nhật có chiều dài $16\\text{ m}$, chiều rộng $10\\text{ m}$. Người ta làm một bồn hoa hình thoi ở giữa sân có hai đường chéo là $8\\text{ m}$ và $5\\text{ m}$ (như hình vẽ). Phần còn lại lát gạch.\n  a) Tính diện tích sân trường.\n  b) Tính diện tích bồn hoa và diện tích phần lát gạch.\n  c) Biết chi phí lát mỗi mét vuông gạch là $120\\,000$ đồng. Tính tổng tiền lát gạch."
    },
    {
        "de": 3,
        "tn": [
            ("Câu 1. Số tự nhiên liền sau của số $999$ là:", "A. $998$", "B. $1000$", "C. $1001$", "D. $990$", "B"),
            ("Câu 2. Số nguyên âm nào lớn nhất trong các số sau?", "A. $-100$", "B. $-10$", "C. $-1$", "D. $-999$", "C"),
            ("Câu 3. Số nào sau đây chia hết cho $3$ nhưng không chia hết cho $9$?", "A. $123$", "B. $126$", "C. $135$", "D. $144$", "A"),
            ("Câu 4. Kết quả của phép tính $(-28) : (-7)$ là:", "A. $-4$", "B. $4$", "C. $-21$", "D. $21$", "B"),
            ("Câu 5. Số đối của $-(-8)$ là:", "A. $8$", "B. $-8$", "C. $0$", "D. $\\frac{1}{8}$", "B"),
            ("Câu 6. Tổng các số nguyên $x$ thỏa mãn $-3 < x < 3$ là:", "A. $0$", "B. $3$", "C. $-3$", "D. $6$", "A"),
            ("Câu 7. Tam giác đều có mấy trục đối xứng?", "A. $1$", "B. $2$", "C. $3$", "D. $0$", "C"),
            ("Câu 8. Hình thang cân có hai đường chéo:", "A. Vuông góc với nhau", "B. Bằng nhau", "C. Song song với nhau", "D. Cắt nhau tại trung điểm mỗi đường", "B"),
            ("Câu 9. Hình nào sau đây vừa có trục đối xứng vừa có tâm đối xứng?", "A. Tam giác đều", "B. Hình thang cân", "C. Hình chữ nhật", "D. Hình bình hành", "C"),
            ("Câu 10. Số nào sau đây là số nguyên tố?", "A. $9$", "B. $15$", "C. $17$", "D. $21$", "C"),
            ("Câu 11. Diện tích hình bình hành có độ dài một cạnh $12\\text{ cm}$ và chiều cao tương ứng $5\\text{ cm}$ là:", "A. $60\\text{ cm}^2$", "B. $30\\text{ cm}^2$", "C. $34\\text{ cm}^2$", "D. $17\\text{ cm}^2$", "A"),
            ("Câu 12. Phép tính $(-18) + 25$ có kết quả là:", "A. $-43$", "B. $43$", "C. $-7$", "D. $7$", "D"),
        ],
        "b1a": "Tính giá trị biểu thức: $A = 4^2 \\cdot 27 + 4^2 \\cdot 73$",
        "b1b": "Tính hợp lí: $B = (-45) + 120 + (-55) + 80$",
        "b1c": "Biểu diễn các số $-3; -1; 0; 2$ trên trục số.",
        "b2a": "Tìm số nguyên $x$, biết: $x + 35 = 15$",
        "b2b": "Tìm số tự nhiên $x$, biết: $5(x - 3) = 3^2 + 11$",
        "b2c": "Tìm số nguyên $x$, biết: $2x - (-10) = -4$",
        "b2d": "Tính: $80 - [50 - (6 - 2)^2]$",
        "b3a": "Trong các chữ cái H, A, N, O, I, chữ cái nào có tâm đối xứng?",
        "b3b": "Tính chu vi một hình thoi có cạnh $15\\text{ cm}$.",
        "b4": "Một đội y tế có $36$ bác sĩ và $60$ y tá. Có thể chia đội y tế đó thành nhiều nhất bao nhiêu tổ để số bác sĩ và số y tá được chia đều vào mỗi tổ?",
        "b5": "Một khu đất hình chữ nhật có chiều dài $18\\text{ m}$, chiều rộng $11\\text{ m}$. Ở giữa khu đất người ta đào một ao cá hình thoi có hai đường chéo là $10\\text{ m}$ và $6\\text{ m}$ (như hình vẽ).\n  a) Tính chu vi khu đất hình chữ nhật.\n  b) Tính diện tích ao cá hình thoi và diện tích phần đất còn lại.\n  c) Trên phần đất còn lại người ta trồng rau, mỗi mét vuông thu hoạch được $3\\text{ kg}$ rau. Hỏi thu hoạch được bao nhiêu ki-lô-gam rau?"
    },
    {
        "de": 4,
        "tn": [
            ("Câu 1. Kết quả của phép tính $5^7 : 5^3$ dưới dạng một lũy thừa là:", "A. $5^{10}$", "B. $5^4$", "C. $1^4$", "D. $5^{21}$", "B"),
            ("Câu 2. Trong các số sau, số nào là số nguyên âm?", "A. $0$", "B. $12$", "C. $-7$", "D. $\\frac{1}{2}$", "C"),
            ("Câu 3. Số nào sau đây chia hết cho $2$?", "A. $135$", "B. $247$", "C. $368$", "D. $459$", "C"),
            ("Câu 4. Kết quả của phép tính $(-9) - (-14)$ là:", "A. $-23$", "B. $23$", "C. $-5$", "D. $5$", "D"),
            ("Câu 5. Sắp xếp các số $2; -6; 0; -1$ theo thứ tự giảm dần là:", "A. $2; 0; -1; -6$", "B. $-6; -1; 0; 2$", "C. $2; -1; 0; -6$", "D. $0; 2; -1; -6$", "A"),
            ("Câu 6. Tích của hai số nguyên âm là một số:", "A. Nguyên âm", "B. Nguyên dương", "C. Bằng $0$", "D. Không xác định", "B"),
            ("Câu 7. Hình chữ nhật có bao nhiêu trục đối xứng?", "A. $1$", "B. $2$", "C. $3$", "D. $4$", "B"),
            ("Câu 8. Hình thoi có đặc điểm nào sau đây?", "A. Bốn góc vuông", "B. Bốn cạnh bằng nhau", "C. Hai đường chéo bằng nhau", "D. Hai đường chéo song song", "B"),
            ("Câu 9. Tâm đối xứng của hình tròn là:", "A. Một điểm trên đường tròn", "B. Tâm của hình tròn", "C. Trung điểm một dây cung", "D. Không có", "B"),
            ("Câu 10. Phân tích số $60$ ra thừa số nguyên tố ta được:", "A. $2 \\cdot 3 \\cdot 10$", "B. $2^2 \\cdot 3 \\cdot 5$", "C. $4 \\cdot 15$", "D. $2^3 \\cdot 3 \\cdot 5$", "B"),
            ("Câu 11. Diện tích hình vuông có chu vi $24\\text{ cm}$ là:", "A. $36\\text{ cm}^2$", "B. $24\\text{ cm}^2$", "C. $16\\text{ cm}^2$", "D. $48\\text{ cm}^2$", "A"),
            ("Câu 12. Nếu $-12 \\cdot x = 48$ thì $x$ bằng:", "A. $4$", "B. $-4$", "C. $36$", "D. $-36$", "B"),
        ],
        "b1a": "Tính giá trị biểu thức: $A = 3^3 \\cdot 18 - 3^3 \\cdot 8 + 30$",
        "b1b": "Tính hợp lí: $B = (-25) \\cdot 19 \\cdot (-4)$",
        "b1c": "So sánh hai số nguyên sau: $-2026$ và $-2025$.",
        "b2a": "Tìm số nguyên $x$, biết: $x - 15 = -30$",
        "b2b": "Tìm số tự nhiên $x$, biết: $4x - 8 = 2^4$",
        "b2c": "Tìm số nguyên $x$, biết: $5(x + 1) = -25$",
        "b2d": "Tính: $120 - [70 - (8 - 3)^2]$",
        "b3a": "Kể tên $2$ hình có trục đối xứng nhưng không có tâm đối xứng.",
        "b3b": "Tính diện tích hình chữ nhật có chiều dài $15\\text{ cm}$ và chiều rộng $8\\text{ cm}$.",
        "b4": "Hai bạn An và Bình cùng học một trường. An cứ $12$ ngày trực nhật một lần, Bình cứ $18$ ngày trực nhật một lần. Lần đầu cả hai bạn cùng trực nhật vào một ngày. Hỏi sau ít nhất bao nhiêu ngày thì hai bạn lại cùng trực nhật lần tiếp theo?",
        "b5": "Một công viên mini hình chữ nhật có chiều dài $20\\text{ m}$, chiều rộng $12\\text{ m}$. Ở giữa công viên người ta xây một đài phun nước hình thoi có hai đường chéo là $8\\text{ m}$ và $6\\text{ m}$ (như hình vẽ).\n  a) Tính diện tích công viên hình chữ nhật.\n  b) Tính diện tích đài phun nước và diện tích phần sân xung quanh.\n  c) Người ta lát gạch toàn bộ phần sân xung quanh, biết mỗi mét vuông gạch giá $150\\,000$ đồng. Tính số tiền mua gạch."
    },
    {
        "de": 5,
        "tn": [
            ("Câu 1. Kết quả của phép tính $2^3 \\cdot 2^2$ là:", "A. $2^6$", "B. $2^5$", "C. $4^5$", "D. $4^6$", "B"),
            ("Câu 2. Số đối của $0$ là:", "A. $0$", "B. $1$", "C. $-1$", "D. Không có", "A"),
            ("Câu 3. Số nào sau đây chia hết cho cả $3$ và $5$?", "A. $125$", "B. $135$", "C. $140$", "D. $152$", "B"),
            ("Câu 4. Kết quả của phép tính $(-17) + 17$ là:", "A. $34$", "B. $-34$", "C. $0$", "D. $1$", "C"),
            ("Câu 5. Các ước của $-4$ là:", "A. $1; 2; 4$", "B. $-1; -2; -4$", "C. $\\pm 1; \\pm 2; \\pm 4$", "D. $0; 1; 2; 4$", "C"),
            ("Câu 6. Trong các khẳng định sau, khẳng định nào SAI?", "A. $-10 < -5$", "B. $3 > -3$", "C. $-1 > 0$", "D. $-8 < 2$", "C"),
            ("Câu 7. Hình lục giác đều có bao nhiêu trục đối xứng?", "A. $3$", "B. $4$", "C. $6$", "D. $12$", "C"),
            ("Câu 8. Trong tam giác đều, mỗi góc có số đo bằng:", "A. $45^\\circ$", "B. $60^\\circ$", "C. $90^\\circ$", "D. $120^\\circ$", "B"),
            ("Câu 9. Hình nào sau đây có vô số trục đối xứng?", "A. Hình vuông", "B. Hình thoi", "C. Hình tròn", "D. Hình chữ nhật", "C"),
            ("Câu 10. ƯCLN$(18, 27)$ là:", "A. $3$", "B. $9$", "C. $54$", "D. $18$", "B"),
            ("Câu 11. Chu vi hình chữ nhật có chiều dài $10\\text{ cm}$, chiều rộng $6\\text{ cm}$ là:", "A. $16\\text{ cm}$", "B. $32\\text{ cm}$", "C. $60\\text{ cm}$", "D. $20\\text{ cm}$", "B"),
            ("Câu 12. Giá trị của biểu thức $(-5) \\cdot (-6) + (-10)$ là:", "A. $20$", "B. $-40$", "C. $40$", "D. $-20$", "A"),
        ],
        "b1a": "Tính giá trị biểu thức: $A = 6^2 \\cdot 12 - 6^2 \\cdot 2 + 40$",
        "b1b": "Tính hợp lí: $B = (-50) \\cdot 13 \\cdot (-2)$",
        "b1c": "Liệt kê các số nguyên $x$ thỏa mãn $-4 \\le x < 3$.",
        "b2a": "Tìm số nguyên $x$, biết: $x + 22 = -8$",
        "b2b": "Tìm số tự nhiên $x$, biết: $3x - 7 = 2^4 + 4$",
        "b2c": "Tìm số nguyên $x$, biết: $-3(x - 4) = 18$",
        "b2d": "Tính: $95 - [45 - (9 - 4)^2]$",
        "b3a": "Nêu tên một số vật dụng trong thực tế có dạng hình có tâm đối xứng.",
        "b3b": "Tính diện tích hình thoi có độ dài hai đường chéo là $14\\text{ cm}$ và $10\\text{ cm}$.",
        "b4": "Một số sách khi xếp thành từng bó $12$ quyển, $15$ quyển hay $18$ quyển đều vừa đủ bó. Biết số sách trong khoảng từ $300$ đến $400$ quyển. Tính số sách đó.",
        "b5": "Một mảnh đất hình chữ nhật có chiều dài $22\\text{ m}$, chiều rộng $13\\text{ m}$. Ở giữa mảnh đất người ta làm một hồ nước hình thoi có hai đường chéo là $10\\text{ m}$ và $8\\text{ m}$ (như hình vẽ).\n  a) Tính diện tích mảnh đất hình chữ nhật.\n  b) Tính diện tích hồ nước và diện tích phần đất còn lại.\n  c) Phần đất còn lại được trồng hoa, chi phí trồng mỗi mét vuông hoa là $60\\,000$ đồng. Tính tổng chi phí trồng hoa."
    }
]

for d in DE_DATA:
    idx = d["de"]
    img_path = draw_t6_shapes(idx)
    doc = Document()
    add_header_footer(doc, "Môn: Toán – Số học & Hình học 6")

    add_p(doc, f"ĐỀ THAM KHẢO KIỂM TRA CUỐI HỌC KÌ I – SỐ {idx}", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, space_after=2)
    add_p(doc, "Môn: Toán 6 – Thời gian làm bài: 90 phút (Không kể thời gian phát đề)", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12, space_after=8)

    add_p(doc, "I. TRẮC NGHIỆM KHÁCH QUAN (3,0 điểm)", bold=True, size=13, space_after=4)
    for q, a, b, c, d_opt, _ in d["tn"]:
        add_p(doc, q, bold=False, size=13, space_after=1)
        add_p(doc, f"    {a}          {b}          {c}          {d_opt}", size=13, space_after=3)

    add_p(doc, "II. TỰ LUẬN (7,0 điểm)", bold=True, size=13, space_after=4)
    add_p(doc, "Bài 1 (1,5 điểm):", bold=True, size=13, space_after=2)
    add_p(doc, f"  a) {d['b1a']}", size=13, space_after=2)
    add_p(doc, f"  b) {d['b1b']}", size=13, space_after=2)
    add_p(doc, f"  c) {d['b1c']}", size=13, space_after=4)

    add_p(doc, "Bài 2 (2,0 điểm):", bold=True, size=13, space_after=2)
    add_p(doc, f"  a) {d['b2a']}", size=13, space_after=2)
    add_p(doc, f"  b) {d['b2b']}", size=13, space_after=2)
    add_p(doc, f"  c) {d['b2c']}", size=13, space_after=2)
    add_p(doc, f"  d) {d['b2d']}", size=13, space_after=4)

    add_p(doc, "Bài 3 (1,0 điểm):", bold=True, size=13, space_after=2)
    add_p(doc, f"  a) {d['b3a']}", size=13, space_after=2)
    add_p(doc, f"  b) {d['b3b']}", size=13, space_after=4)

    add_p(doc, f"Bài 4 (1,0 điểm): {d['b4']}", size=13, space_after=4)
    add_p(doc, f"Bài 5 (1,5 điểm): {d['b5']}", size=13, space_after=4)

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(img_path, width=Cm(9.5))

    doc.add_page_break()
    add_p(doc, f"ĐÁP ÁN VÀ HƯỚNG DẪN CHẤM – ĐỀ SỐ {idx} (TOÁN 6)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, space_after=6)
    add_p(doc, "I. BẢNG ĐÁP ÁN TRẮC NGHIỆM (Mỗi câu đúng 0,25 điểm)", bold=True, size=13, space_after=4)
    tbl = doc.add_table(rows=2, cols=13)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    tbl.rows[0].cells[0].paragraphs[0].add_run("Câu").bold = True
    tbl.rows[1].cells[0].paragraphs[0].add_run("Đáp án").bold = True
    set_cell_shading(tbl.rows[0].cells[0], "F2F2F2")
    for i in range(12):
        c_hdr = tbl.rows[0].cells[i+1]
        c_ans = tbl.rows[1].cells[i+1]
        set_cell_shading(c_hdr, "F2F2F2")
        p_h = c_hdr.paragraphs[0]
        p_h.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_h.add_run(str(i+1)).bold = True
        p_a = c_ans.paragraphs[0]
        p_a.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_a.add_run(d["tn"][i][5])

    add_p(doc, "", space_after=6)
    add_p(doc, "II. HƯỚNG DẪN CHẤM TỰ LUẬN (7,0 điểm)", bold=True, size=13, space_after=4)
    add_p(doc, "• Bài 1 (1,5 điểm): Mỗi ý đúng đạt 0,5 điểm (tính đúng thứ tự phép tính, áp dụng tính chất hợp lí, liệt kê đầy đủ).", size=13, space_after=2)
    add_p(doc, "• Bài 2 (2,0 điểm): Mỗi ý đúng đạt 0,5 điểm (chuyển vế/tìm x đúng quy tắc dấu).", size=13, space_after=2)
    add_p(doc, "• Bài 3 (1,0 điểm): Mỗi ý đúng đạt 0,5 điểm.", size=13, space_after=2)
    add_p(doc, "• Bài 4 (1,0 điểm): Lập luận tìm ƯCLN hoặc BCNN đúng (0,5đ); đối chiếu điều kiện và kết luận đúng (0,5đ).", size=13, space_after=2)
    add_p(doc, "• Bài 5 (1,5 điểm): Tính đúng diện tích hình chữ nhật (0,5đ); tính đúng diện tích hình thoi và phần còn lại (0,5đ); tính đúng chi phí/sản lượng (0,5đ).", size=13, space_after=2)

    out_file = os.path.join(OUT_DIR, f"De_Tham_Khao_CKI_Toan6_So_{idx}.docx")
    doc.save(out_file)
    print("Saved:", out_file)
