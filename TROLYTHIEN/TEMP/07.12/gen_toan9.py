import os
import sys
import math
import numpy as np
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

OUT_DIR = "TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/07.12/TOAN_9"
IMG_DIR = "TROLYTHIEN/TEMP/07.12/img_toan9"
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

def draw_t9_circle(idx):
    # Vẽ chính xác đường tròn (O; R) và hai tiếp tuyến AB, AC với OA = 2R
    fig, ax = plt.subplots(figsize=(4.8, 3.4), dpi=220)
    ax.set_aspect('equal')
    ax.axis('off')
    R = 1.5
    OA = 2 * R
    # O at (0,0), A at (OA, 0)
    circle = patches.Circle((0, 0), R, fill=False, edgecolor='#1f4e79', linewidth=1.8)
    ax.add_patch(circle)
    # Tiếp điểm B, C: cos(theta) = R / OA = 0.5 => theta = 60 deg
    th = math.pi / 3
    Bx, By = R * math.cos(th), R * math.sin(th)
    Cx, Cy = R * math.cos(th), -R * math.sin(th)
    Ax, Ay = OA, 0.0
    # Đường nối
    ax.plot([Ax, Bx], [Ay, By], 'k-', lw=1.6)
    ax.plot([Ax, Cx], [Ay, Cy], 'k-', lw=1.6)
    ax.plot([0, Bx], [0, By], 'b--', lw=1.2)
    ax.plot([0, Cx], [0, Cy], 'b--', lw=1.2)
    ax.plot([0, Ax], [0, Ay], 'r-', lw=1.2)
    ax.plot([Bx, Cx], [By, Cy], 'g--', lw=1.2)
    # Điểm
    for px, py, lbl, dx, dy in [
        (0, 0, "O", -0.22, -0.05),
        (Ax, Ay, "A", 0.15, -0.05),
        (Bx, By, "B", 0.05, 0.18),
        (Cx, Cy, "C", 0.05, -0.25),
    ]:
        ax.plot(px, py, 'ko', markersize=3.5)
        ax.text(px+dx, py+dy, lbl, fontsize=11, fontweight='bold')
    ax.set_xlim(-R-0.5, OA+0.6)
    ax.set_ylim(-R-0.5, R+0.5)
    path = os.path.join(IMG_DIR, f"t9_de{idx}_circle.png")
    plt.tight_layout()
    plt.savefig(path, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return path

DE_DATA = [
    {
        "de": 1,
        "tn": [
            ("Câu 1. Căn bậc hai số học của $16$ là:", "A. $4$", "B. $-4$", "C. $\\pm 4$", "D. $256$", "A"),
            ("Câu 2. Điều kiện xác định của biểu thức $\\sqrt{x - 3}$ là:", "A. $x > 3$", "B. $x \\ge 3$", "C. $x \\le 3$", "D. $x < 3$", "B"),
            ("Câu 3. Kết quả của phép tính $\\sqrt{12} \\cdot \\sqrt{3}$ là:", "A. $36$", "B. $6$", "C. $15$", "D. $9$", "B"),
            ("Câu 4. Nghiệm của phương trình $2x - 6 = 0$ là:", "A. $x = 3$", "B. $x = -3$", "C. $x = 6$", "D. $x = 4$", "A"),
            ("Câu 5. Bất phương trình $x + 2 > 5$ có nghiệm là:", "A. $x > 7$", "B. $x < 3$", "C. $x > 3$", "D. $x \\ge 3$", "C"),
            ("Câu 6. Cặp số $(1; 2)$ là nghiệm của phương trình nào sau đây?", "A. $x + y = 3$", "B. $x - y = 3$", "C. $2x + y = 5$", "D. $x + 2y = 1$", "A"),
            ("Câu 7. Cho $\\triangle ABC$ vuông tại $A$. Khi đó $\\sin B$ bằng:", "A. $\\frac{AB}{BC}$", "B. $\\frac{AC}{BC}$", "C. $\\frac{AC}{AB}$", "D. $\\frac{AB}{AC}$", "B"),
            ("Câu 8. Giá trị của $\\tan 45^\\circ$ là:", "A. $0$", "B. $\\frac{1}{2}$", "C. $1$", "D. $\\sqrt{3}$", "C"),
            ("Câu 9. Đường thẳng $a$ và đường tròn $(O; 5\\text{ cm})$ có khoảng cách $d = 5\\text{ cm}$ thì vị trí tương đối là:", "A. Cắt nhau", "B. Tiếp xúc nhau", "C. Không giao nhau", "D. Trùng nhau", "B"),
            ("Câu 10. Hai đường tròn $(O; 5\\text{ cm})$ và $(O'; 3\\text{ cm})$ có $OO' = 8\\text{ cm}$ thì:", "A. Cắt nhau", "B. Tiếp xúc ngoài", "C. Tiếp xúc trong", "D. Ở ngoài nhau", "B"),
            ("Câu 11. Độ dài cung tròn $60^\\circ$ của đường tròn bán kính $R = 6\\text{ cm}$ là:", "A. $2\\pi\\text{ cm}$", "B. $4\\pi\\text{ cm}$", "C. $6\\pi\\text{ cm}$", "D. $\\pi\\text{ cm}$", "A"),
            ("Câu 12. Căn bậc ba của $-27$ là:", "A. $3$", "B. $-3$", "C. $\\pm 3$", "D. $-9$", "B"),
        ],
        "b1a": "Tính: $A = \\sqrt{18} - 2\\sqrt{8} + \\sqrt{50}$",
        "b1b": "Rút gọn biểu thức: $P = \\left(\\frac{1}{\\sqrt{x} - 1} - \\frac{1}{\\sqrt{x} + 1}\\right) : \\frac{2}{x - 1}$ (với $x \\ge 0, x \\ne 1$).",
        "b2a": "Giải bất phương trình: $3x - 5 \\le x + 3$",
        "b2b": "Giải hệ phương trình: $\\begin{cases} 2x + y = 5 \\\\ x - y = 1 \\end{cases}$",
        "b3": "Lớp 9A mua $45$ vé tham quan gồm vé người lớn ($50\\,000$ đồng/vé) và vé học sinh ($30\\,000$ đồng/vé) hết tổng cộng $1\\,450\\,000$ đồng. Tính số vé mỗi loại.",
        "b4": "Một chiếc thang dài $3{,}5\\text{ m}$ dựa vào tường tạo với mặt đất một góc an toàn $65^\\circ$. Tính khoảng cách từ chân thang đến chân tường (làm tròn đến chữ số thập phân thứ hai).",
        "b5": "Từ điểm $A$ nằm ngoài đường tròn $(O; R)$ sao cho $OA = 2R$, vẽ hai tiếp tuyến $AB, AC$ với đường tròn ($B, C$ là các tiếp điểm) (như hình vẽ).\n  a) Chứng minh bốn điểm $A, B, O, C$ cùng thuộc một đường tròn.\n  b) Chứng minh $OA \\perp BC$ tại $H$.\n  c) Tính chu vi và diện tích của $\\triangle ABC$ theo $R$."
    },
    {
        "de": 2,
        "tn": [
            ("Câu 1. Giá trị của $\\sqrt{(-7)^2}$ là:", "A. $-7$", "B. $7$", "C. $49$", "D. $\\pm 7$", "B"),
            ("Câu 2. Biểu thức $\\sqrt{2x + 4}$ xác định khi:", "A. $x \\ge -2$", "B. $x \\le -2$", "C. $x > -2$", "D. $x \\ge 2$", "A"),
            ("Câu 3. Kết quả của $\\frac{\\sqrt{48}}{\\sqrt{3}}$ là:", "A. $16$", "B. $4$", "C. $8$", "D. $2$", "B"),
            ("Câu 4. Phương trình $(x - 2)(x + 5) = 0$ có các nghiệm là:", "A. $x = 2; x = 5$", "B. $x = -2; x = 5$", "C. $x = 2; x = -5$", "D. $x = -2; x = -5$", "C"),
            ("Câu 5. Hệ phương trình $\\begin{cases} x + y = 4 \\\\ x - y = 2 \\end{cases}$ có nghiệm là:", "A. $(3; 1)$", "B. $(1; 3)$", "C. $(2; 2)$", "D. $(4; 0)$", "A"),
            ("Câu 6. Bất đẳng thức nào sau đây đúng?", "A. $-3 > -2$", "B. $5 < 3$", "C. $-4 \\le -4$", "D. $0 < -1$", "C"),
            ("Câu 7. Cho $\\triangle ABC$ vuông tại $A$ có $AB = 3, AC = 4$. Giá trị $\\tan B$ bằng:", "A. $\\frac{3}{4}$", "B. $\\frac{4}{3}$", "C. $\\frac{3}{5}$", "D. $\\frac{4}{5}$", "B"),
            ("Câu 8. Nếu $\\alpha + \\beta = 90^\\circ$ thì:", "A. $\\sin \\alpha = \\cos \\beta$", "B. $\\sin \\alpha = \\sin \\beta$", "C. $\\tan \\alpha = \\tan \\beta$", "D. $\\cos \\alpha = \\tan \\beta$", "A"),
            ("Câu 9. Tiếp tuyến của đường tròn tại tiếp điểm thì:", "A. Song song với bán kính", "B. Vuông góc với bán kính đi qua tiếp điểm", "C. Cắt bán kính tại trung điểm", "D. Tạo góc $45^\\circ$ với bán kính", "B"),
            ("Câu 10. Hai đường tròn $(O; 5\\text{ cm})$ và $(O'; 3\\text{ cm})$ có $OO' = 6\\text{ cm}$ thì:", "A. Cắt nhau", "B. Tiếp xúc ngoài", "C. Tiếp xúc trong", "D. Đựng nhau", "A"),
            ("Câu 11. Diện tích hình quạt tròn bán kính $R = 6\\text{ cm}$, cung $90^\\circ$ là:", "A. $9\\pi\\text{ cm}^2$", "B. $6\\pi\\text{ cm}^2$", "C. $36\\pi\\text{ cm}^2$", "D. $3\\pi\\text{ cm}^2$", "A"),
            ("Câu 12. Căn bậc ba của $64$ là:", "A. $8$", "B. $4$", "C. $-4$", "D. $16$", "B"),
        ],
        "b1a": "Tính: $A = 2\\sqrt{27} - \\sqrt{48} + \\sqrt{12}$",
        "b1b": "Rút gọn biểu thức: $P = \\left(\\frac{\\sqrt{x}}{\\sqrt{x} + 2} + \\frac{2}{\\sqrt{x} + 2}\\right) \\cdot \\frac{\\sqrt{x} - 2}{x + 1}$ (với $x \\ge 0$).",
        "b2a": "Giải phương trình: $\\frac{x + 1}{x - 1} = 3$",
        "b2b": "Giải hệ phương trình: $\\begin{cases} 3x - 2y = 4 \\\\ x + 2y = 4 \\end{cases}$",
        "b3": "Một mảnh vườn hình chữ nhật có chu vi $64\\text{ m}$. Nếu tăng chiều dài thêm $2\\text{ m}$ và tăng chiều rộng thêm $3\\text{ m}$ thì diện tích mảnh vườn tăng thêm $88\\text{ m}^2$. Tính chiều dài và chiều rộng ban đầu của mảnh vườn.",
        "b4": "Tia nắng mặt trời tạo với mặt đất một góc $34^\\circ$, bóng của một cột cờ trên mặt đất dài $12\\text{ m}$. Tính chiều cao của cột cờ (làm tròn đến chữ số thập phân thứ nhất).",
        "b5": "Cho đường tròn $(O; 5\\text{ cm})$, dây $AB = 8\\text{ cm}$. Kẻ $OH \\perp AB$ tại $H$.\n  a) Tính độ dài đoạn thẳng $OH$.\n  b) Tia $OH$ cắt tiếp tuyến tại $A$ của đường tròn $(O)$ ở điểm $M$. Chứng minh $MB$ là tiếp tuyến của đường tròn $(O)$.\n  c) Tính độ dài đoạn thẳng $AM$."
    },
    {
        "de": 3,
        "tn": [
            ("Câu 1. Số nào sau đây có căn bậc hai số học bằng $9$?", "A. $3$", "B. $81$", "C. $-81$", "D. $18$", "B"),
            ("Câu 2. Kết quả trục căn thức ở mẫu của $\\frac{6}{\\sqrt{3}}$ là:", "A. $2\\sqrt{3}$", "B. $3\\sqrt{3}$", "C. $6\\sqrt{3}$", "D. $\\sqrt{3}$", "A"),
            ("Câu 3. Biểu thức $\\sqrt{(2 - \\sqrt{5})^2}$ bằng:", "A. $2 - \\sqrt{5}$", "B. $\\sqrt{5} - 2$", "C. $2 + \\sqrt{5}$", "D. $-2 - \\sqrt{5}$", "B"),
            ("Câu 4. Nghiệm của bất phương trình $-2x > 6$ là:", "A. $x > -3$", "B. $x < -3$", "C. $x > 3$", "D. $x < 3$", "B"),
            ("Câu 5. Phương trình nào sau đây là phương trình bậc nhất hai ẩn?", "A. $2x^2 + y = 1$", "B. $3x - 2y = 5$", "C. $xy = 4$", "D. $0x + 0y = 2$", "B"),
            ("Câu 6. Cho $\\triangle ABC$ vuông tại $A$, $\\widehat{B} = 30^\\circ$, $BC = 10\\text{ cm}$. Độ dài cạnh $AC$ là:", "A. $5\\text{ cm}$", "B. $5\\sqrt{3}\\text{ cm}$", "C. $10\\sqrt{3}\\text{ cm}$", "D. $20\\text{ cm}$", "A"),
            ("Câu 7. Giá trị $\\sin 30^\\circ$ bằng:", "A. $\\frac{1}{2}$", "B. $\\frac{\\sqrt{2}}{2}$", "C. $\\frac{\\sqrt{3}}{2}$", "D. $1$", "A"),
            ("Câu 8. Đường tròn có bao nhiêu trục đối xứng?", "A. $1$", "B. $2$", "C. $4$", "D. Vô số", "D"),
            ("Câu 9. Đường thẳng $a$ cắt đường tròn $(O; R)$ tại hai điểm phân biệt khi khoảng cách $d$ từ $O$ đến $a$ thỏa mãn:", "A. $d > R$", "B. $d = R$", "C. $d < R$", "D. $d = 2R$", "C"),
            ("Câu 10. Hai tiếp tuyến của một đường tròn cắt nhau tại một điểm thì:", "A. Điểm đó cách đều hai tiếp điểm", "B. Hai tiếp tuyến song song", "C. Hai tiếp tuyến vuông góc", "D. Tâm đường tròn nằm trên tiếp tuyến", "A"),
            ("Câu 11. Một chiếc bánh pizza đường kính $30\\text{ cm}$ cắt thành $8$ miếng bằng nhau. Góc ở tâm mỗi miếng là:", "A. $30^\\circ$", "B. $45^\\circ$", "C. $60^\\circ$", "D. $90^\\circ$", "B"),
            ("Câu 12. Căn bậc ba của $125$ là:", "A. $5$", "B. $25$", "C. $-5$", "D. $15$", "A"),
        ],
        "b1a": "Tính: $A = \\sqrt{20} - 3\\sqrt{45} + 2\\sqrt{5}$",
        "b1b": "Rút gọn biểu thức: $P = \\frac{x - 4}{\\sqrt{x} - 2} - \\sqrt{x}$ (với $x \\ge 0, x \\ne 4$).",
        "b2a": "Giải bất phương trình: $5x - 2 > 3x + 6$",
        "b2b": "Giải hệ phương trình: $\\begin{cases} x + 3y = 7 \\\\ 2x - y = 0 \\end{cases}$",
        "b3": "Trong tháng thứ nhất, hai tổ sản xuất làm được $800$ chi tiết máy. Sang tháng thứ hai, tổ I làm vượt mức $15\\%$, tổ II làm vượt mức $20\\%$ nên cả hai tổ làm được $945$ chi tiết máy. Tính số chi tiết máy mỗi tổ làm được trong tháng thứ nhất.",
        "b4": "Cho $\\triangle ABC$ vuông tại $A$ có $AB = 6\\text{ cm}$, $AC = 8\\text{ cm}$. Tính độ dài cạnh huyền $BC$ và các tỉ số lượng giác của góc $B$.",
        "b5": "Từ điểm $A$ nằm ngoài đường tròn $(O; 4\\text{ cm})$ sao cho $OA = 8\\text{ cm}$, vẽ hai tiếp tuyến $AB, AC$ với đường tròn ($B, C$ là các tiếp điểm) (như hình vẽ).\n  a) Chứng minh $OA$ là đường trung trực của đoạn thẳng $BC$.\n  b) Tính độ dài đoạn thẳng $AB$.\n  c) Tính số đo góc $\\widehat{BOC}$."
    },
    {
        "de": 4,
        "tn": [
            ("Câu 1. Với $a < 0$, biểu thức $\\sqrt{a^2}$ bằng:", "A. $a$", "B. $-a$", "C. $a^2$", "D. $-a^2$", "B"),
            ("Câu 2. Kết quả của $\\sqrt{32} : \\sqrt{2}$ là:", "A. $16$", "B. $4$", "C. $8$", "D. $2$", "B"),
            ("Câu 3. Điều kiện xác định của $\\frac{1}{\\sqrt{x} - 2}$ là:", "A. $x \\ge 0$", "B. $x \\ne 4$", "C. $x \\ge 0$ và $x \\ne 4$", "D. $x > 4$", "C"),
            ("Câu 4. Nghiệm của phương trình $3x + 9 = 0$ là:", "A. $x = 3$", "B. $x = -3$", "C. $x = 6$", "D. $x = -6$", "B"),
            ("Câu 5. Hệ phương trình $\\begin{cases} x + y = 5 \\\\ x - y = 1 \\end{cases}$ có nghiệm là:", "A. $(3; 2)$", "B. $(2; 3)$", "C. $(4; 1)$", "D. $(1; 4)$", "A"),
            ("Câu 6. Trong $\\triangle ABC$ vuông tại $A$, $\\cos C$ bằng:", "A. $\\frac{AB}{BC}$", "B. $\\frac{AC}{BC}$", "C. $\\frac{AB}{AC}$", "D. $\\frac{AC}{AB}$", "B"),
            ("Câu 7. Giá trị $\\cos 60^\\circ$ bằng:", "A. $\\frac{1}{2}$", "B. $\\frac{\\sqrt{3}}{2}$", "C. $\\frac{\\sqrt{2}}{2}$", "D. $1$", "A"),
            ("Câu 8. Dây lớn nhất của một đường tròn bán kính $R$ có độ dài là:", "A. $R$", "B. $2R$", "C. $\\pi R$", "D. $2\\pi R$", "B"),
            ("Câu 9. Hai đường tròn $(O; 5\\text{ cm})$ và $(O'; 3\\text{ cm})$ có $OO' = 10\\text{ cm}$ thì:", "A. Cắt nhau", "B. Tiếp xúc ngoài", "C. Ở ngoài nhau", "D. Đựng nhau", "C"),
            ("Câu 10. Công thức tính diện tích hình tròn bán kính $R$ là:", "A. $2\\pi R$", "B. $\\pi R^2$", "C. $\\pi R$", "D. $4\\pi R^2$", "B"),
            ("Câu 11. Căn bậc ba của $-8$ là:", "A. $2$", "B. $-2$", "C. $4$", "D. $-4$", "B"),
            ("Câu 12. Bất phương trình $2x - 4 < 0$ có nghiệm là:", "A. $x < 2$", "B. $x > 2$", "C. $x \\le 2$", "D. $x < -2$", "A"),
        ],
        "b1a": "Tính: $A = 3\\sqrt{12} - \\sqrt{75} + \\sqrt{27}$",
        "b1b": "Rút gọn biểu thức: $P = \\left(\\frac{\\sqrt{x}}{\\sqrt{x} - 1} - \\frac{1}{\\sqrt{x} - 1}\\right) \\cdot \\frac{2}{\\sqrt{x} + 1}$ (với $x \\ge 0, x \\ne 1$).",
        "b2a": "Giải phương trình: $x^2 - 5x = 0$",
        "b2b": "Giải hệ phương trình: $\\begin{cases} 2x + 3y = 8 \\\\ x - y = -1 \\end{cases}$",
        "b3": "Một hãng taxi có giá mở cửa là $12$ nghìn đồng và giá cước $15$ nghìn đồng cho mỗi kilômét tiếp theo. Hỏi với $200$ nghìn đồng, hành khách đi được tối đa bao nhiêu kilômét (làm tròn đến hàng đơn vị)?",
        "b4": "Giải $\\triangle ABC$ vuông tại $A$, biết $AB = 5\\text{ cm}$, $AC = 12\\text{ cm}$.",
        "b5": "Từ điểm $A$ nằm ngoài đường tròn $(O; R)$ sao cho $OA = 2R$, vẽ hai tiếp tuyến $AB, AC$ với đường tròn ($B, C$ là các tiếp điểm) (như hình vẽ).\n  a) Chứng minh $AB = AC$ và $AO$ là tia phân giác của $\\widehat{BAC}$.\n  b) Tính số đo góc $\\widehat{BAC}$.\n  c) Tính độ dài cung nhỏ $\\wideparen{BC}$ theo $R$."
    },
    {
        "de": 5,
        "tn": [
            ("Câu 1. Kết quả của $\\sqrt{81} - \\sqrt{16}$ là:", "A. $5$", "B. $\\sqrt{65}$", "C. $13$", "D. $25$", "A"),
            ("Câu 2. Biểu thức $\\sqrt{5 - x}$ xác định khi:", "A. $x \\ge 5$", "B. $x \\le 5$", "C. $x > 5$", "D. $x < 5$", "B"),
            ("Câu 3. Kết quả của $\\sqrt{25 \\cdot 9}$ là:", "A. $15$", "B. $34$", "C. $225$", "D. $8$", "A"),
            ("Câu 4. Nghiệm của bất phương trình $x - 4 \\ge 1$ là:", "A. $x \\ge 5$", "B. $x \\le 5$", "C. $x \\ge 3$", "D. $x > 5$", "A"),
            ("Câu 5. Cặp số $(2; -1)$ là nghiệm của hệ phương trình nào?", "A. $\\begin{cases} x + y = 1 \\\\ x - y = 3 \\end{cases}$", "B. $\\begin{cases} x + y = 3 \\\\ x - y = 1 \\end{cases}$", "C. $\\begin{cases} 2x + y = 1 \\\\ x - y = 3 \\end{cases}$", "D. $\\begin{cases} x + 2y = 2 \\\\ x - y = 1 \\end{cases}$", "A"),
            ("Câu 6. Trong $\\triangle ABC$ vuông tại $A$, $\\cot B$ bằng:", "A. $\\frac{AB}{AC}$", "B. $\\frac{AC}{AB}$", "C. $\\frac{AB}{BC}$", "D. $\\frac{AC}{BC}$", "A"),
            ("Câu 7. Giá trị $\\sin^2 35^\\circ + \\cos^2 35^\\circ$ bằng:", "A. $0$", "B. $1$", "C. $2$", "D. $35$", "B"),
            ("Câu 8. Tâm đối xứng của đường tròn là:", "A. Một điểm trên đường tròn", "B. Tâm của đường tròn", "C. Trung điểm một dây", "D. Không có", "B"),
            ("Câu 9. Hai đường tròn $(O; 5\\text{ cm})$ và $(O'; 3\\text{ cm})$ có $OO' = 2\\text{ cm}$ thì:", "A. Tiếp xúc ngoài", "B. Tiếp xúc trong", "C. Cắt nhau", "D. Ở ngoài nhau", "B"),
            ("Câu 10. Chu vi đường tròn bán kính $R = 5\\text{ cm}$ là:", "A. $5\\pi\\text{ cm}$", "B. $10\\pi\\text{ cm}$", "C. $25\\pi\\text{ cm}$", "D. $20\\pi\\text{ cm}$", "B"),
            ("Câu 11. Căn bậc ba của $27$ là:", "A. $3$", "B. $-3$", "C. $9$", "D. $\\pm 3$", "A"),
            ("Câu 12. Phương trình $2x + 4 = 0$ có nghiệm là:", "A. $x = 2$", "B. $x = -2$", "C. $x = 4$", "D. $x = -4$", "B"),
        ],
        "b1a": "Tính: $A = \\sqrt{45} + \\sqrt{20} - 2\\sqrt{5}$",
        "b1b": "Rút gọn biểu thức: $P = \\frac{x - 9}{\\sqrt{x} + 3} + 3$ (với $x \\ge 0$).",
        "b2a": "Giải bất phương trình: $4x + 1 < 2x + 7$",
        "b2b": "Giải hệ phương trình: $\\begin{cases} 3x + y = 7 \\\\ x - y = 1 \\end{cases}$",
        "b3": "Lúc $7$ giờ, một xe máy đi từ $A$. Sau $30$ phút, một ô tô xuất phát từ $A$ đuổi theo với vận tốc lớn hơn xe máy $20\\text{ km/h}$ và đuổi kịp xe máy lúc $9$ giờ. Tính vận tốc của mỗi xe.",
        "b4": "Cho đường tròn $(O; 6\\text{ cm})$ và góc ở tâm $\\widehat{AOB} = 60^\\circ$. Tính độ dài cung nhỏ $\\wideparen{AB}$ và diện tích hình quạt tròn $OAB$ (lấy $\\pi \\approx 3{,}14$).",
        "b5": "Từ điểm $A$ nằm ngoài đường tròn $(O; 3\\text{ cm})$ sao cho $OA = 6\\text{ cm}$, vẽ hai tiếp tuyến $AB, AC$ với đường tròn ($B, C$ là các tiếp điểm) (như hình vẽ).\n  a) Chứng minh bốn điểm $A, B, O, C$ cùng thuộc một đường tròn.\n  b) Chứng minh $OA \\perp BC$ tại $H$.\n  c) Tính độ dài đoạn thẳng $BC$."
    }
]

for d in DE_DATA:
    idx = d["de"]
    circle_path = draw_t9_circle(idx)

    doc = Document()
    add_header_footer(doc, "Môn: Toán – Đại số & Hình học 9")

    add_p(doc, f"ĐỀ THAM KHẢO KIỂM TRA CUỐI HỌC KÌ I – SỐ {idx}", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, space_after=2)
    add_p(doc, "Môn: Toán 9 – Thời gian làm bài: 90 phút (Không kể thời gian phát đề)", italic=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=12, space_after=8)

    add_p(doc, "I. TRẮC NGHIỆM KHÁCH QUAN (3,0 điểm)", bold=True, size=13, space_after=4)
    for q, a, b, c, d_opt, _ in d["tn"]:
        add_p(doc, q, size=13, space_after=1)
        add_p(doc, f"    {a}          {b}          {c}          {d_opt}", size=13, space_after=3)

    add_p(doc, "II. TỰ LUẬN (7,0 điểm)", bold=True, size=13, space_after=4)
    add_p(doc, "Bài 1 (1,5 điểm):", bold=True, size=13, space_after=2)
    add_p(doc, f"  a) {d['b1a']}", size=13, space_after=2)
    add_p(doc, f"  b) {d['b1b']}", size=13, space_after=4)

    add_p(doc, "Bài 2 (1,5 điểm):", bold=True, size=13, space_after=2)
    add_p(doc, f"  a) {d['b2a']}", size=13, space_after=2)
    add_p(doc, f"  b) {d['b2b']}", size=13, space_after=4)

    add_p(doc, f"Bài 3 (1,0 điểm): {d['b3']}", size=13, space_after=4)
    add_p(doc, f"Bài 4 (0,5 điểm): {d['b4']}", size=13, space_after=4)
    add_p(doc, f"Bài 5 (2,5 điểm): {d['b5']}", size=13, space_after=4)

    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.add_run().add_picture(circle_path, width=Cm(8.5))

    doc.add_page_break()
    add_p(doc, f"ĐÁP ÁN VÀ HƯỚNG DẪN CHẤM – ĐỀ SỐ {idx} (TOÁN 9)", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, size=14, space_after=6)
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
    add_p(doc, "• Bài 1 (1,5 điểm): Ý a đúng đạt 0,75 điểm; ý b rút gọn đúng đạt 0,75 điểm.", size=13, space_after=2)
    add_p(doc, "• Bài 2 (1,5 điểm): Ý a đúng đạt 0,75 điểm; ý b giải hệ đúng đạt 0,75 điểm.", size=13, space_after=2)
    add_p(doc, "• Bài 3 (1,0 điểm): Lập phương trình/hệ phương trình đúng (0,5đ); giải và kết luận đúng (0,5đ).", size=13, space_after=2)
    add_p(doc, "• Bài 4 (0,5 điểm): Áp dụng đúng tỉ số lượng giác / công thức cung tròn và kết luận đúng.", size=13, space_after=2)
    add_p(doc, "• Bài 5 (2,5 điểm): Ý a đúng (1,0đ); ý b đúng (0,75đ); ý c đúng (0,75đ).", size=13, space_after=2)

    out_file = os.path.join(OUT_DIR, f"De_Tham_Khao_CKI_Toan9_So_{idx}.docx")
    doc.save(out_file)
    print("Saved:", out_file)
