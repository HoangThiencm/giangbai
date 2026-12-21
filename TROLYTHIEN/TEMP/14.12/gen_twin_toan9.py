import os, sys, math, pathlib
from fractions import Fraction
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\14.12'))
from twin_exam_common import (
    OUT_ROOT, FIG_ROOT, init_a4_doc, add_exam_header, add_p,
    add_opts_row, add_text_with_right_pic, add_hdc_block, fmt_vnd
)
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT_DIR = OUT_ROOT / 'TOAN 9'
OUT_DIR.mkdir(parents=True, exist_ok=True)


def draw_right_tri_t9(fname, de, df, ef):
    fig, ax = plt.subplots(figsize=(3.8, 2.2), dpi=300)
    ax.set_aspect('equal')
    D, E, F = (0.0, 0.0), (4.6, 0.0), (0.0, 2.4)
    ax.plot([D[0], E[0], F[0], D[0]], [D[1], E[1], F[1], D[1]], 'k-', lw=1.6)
    ax.plot([0.35, 0.35, 0.0], [0.0, 0.35, 0.35], 'k-', lw=1.0)
    kw = dict(fontsize=11, fontfamily='DejaVu Serif', fontweight='bold')
    ax.text(-0.4, -0.35, 'D', **kw); ax.text(4.75, -0.35, 'E', **kw); ax.text(-0.35, 2.55, 'F', **kw)
    lkw = dict(fontsize=10.5, fontfamily='DejaVu Serif', fontweight='bold', color='#1B4F72')
    ax.text(2.3, -0.45, f'{de}', ha='center', **lkw)
    ax.text(-0.55, 1.2, f'{df}', va='center', ha='center', **lkw)
    ax.text(2.55, 1.4, f'{ef}', ha='center', **lkw)
    ax.set_xlim(-0.95, 5.3); ax.set_ylim(-0.75, 3.0)
    ax.axis('off')
    plt.tight_layout(pad=0.1)
    out = FIG_ROOT / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


def draw_circle_t9(fname, R_lbl, AB_lbl):
    fig, ax = plt.subplots(figsize=(3.8, 2.9), dpi=300)
    ax.set_aspect('equal')
    r = 2.0
    circ = patches.Circle((0, 0), r, fill=False, edgecolor='#1B4F72', lw=1.6)
    ax.add_patch(circ)
    h = 1.2
    a = math.sqrt(r*r - h*h)  # 1.6
    cx = r*r / h  # 3.333
    O, H, A, B, C = (0, 0), (h, 0), (h, a), (h, -a), (cx, 0)
    ax.plot([O[0], C[0]], [O[1], C[1]], 'k-', lw=1.2)
    ax.plot([A[0], B[0]], [A[1], B[1]], 'k-', lw=1.4)
    ax.plot([O[0], A[0]], [O[1], A[1]], 'k-', lw=1.2)
    ax.plot([O[0], B[0]], [O[1], B[1]], 'k--', lw=1.0)
    ax.plot([C[0], A[0]], [C[1], A[1]], color='#922B21', lw=1.5)
    ax.plot([C[0], B[0]], [C[1], B[1]], color='#922B21', ls='--', lw=1.2)
    ax.plot([h-0.22, h-0.22, h], [0, 0.22, 0.22], 'k-', lw=0.9)
    for pt in [O, H, A, B, C]:
        ax.plot(pt[0], pt[1], 'ko', ms=3.5)
    kw = dict(fontsize=10.5, fontfamily='DejaVu Serif', fontweight='bold')
    ax.text(-0.42, -0.1, 'O', **kw); ax.text(h+0.08, -0.38, 'H', **kw)
    ax.text(h-0.1, a+0.2, 'A', **kw); ax.text(h-0.1, -a-0.4, 'B', **kw)
    ax.text(cx+0.15, -0.1, 'C', **kw)
    ax.text(0.35, 0.95, f'{R_lbl} cm', fontsize=9.5, color='#1B4F72', fontweight='bold')
    ax.text(-1.85, -2.35, f'R = {R_lbl} cm, AB = {AB_lbl} cm', fontsize=9, fontweight='bold', color='#17202A')
    ax.set_xlim(-2.3, 4.1); ax.set_ylim(-2.6, 2.4)
    ax.axis('off')
    plt.tight_layout(pad=0.1)
    out = FIG_ROOT / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


def draw_ladder_t9(fname, L_val):
    fig, ax = plt.subplots(figsize=(3.0, 3.2), dpi=300)
    ax.set_aspect('equal')
    C, B, A = (0.0, 0.0), (2.2, 0.0), (0.0, 3.8)
    ax.plot([0, 0], [0, 4.3], color='#566573', lw=2.8)
    ax.plot([-0.3, 3.1], [0, 0], color='#566573', lw=2.4)
    ax.plot([A[0], B[0]], [A[1], B[1]], color='#B03A2E', lw=2.2)
    ax.plot([0.28, 0.28, 0.0], [0.0, 0.28, 0.28], 'k-', lw=0.9)
    arc = patches.Arc(B, 0.95, 0.95, angle=0, theta1=120, theta2=180, color='#1F618D', lw=1.3)
    ax.add_patch(arc)
    kw = dict(fontsize=10.5, fontfamily='DejaVu Serif', fontweight='bold')
    ax.text(-0.42, 3.75, 'A', **kw); ax.text(2.3, -0.1, 'B', **kw); ax.text(-0.42, -0.35, 'C', **kw)
    ax.text(1.35, 2.05, f'{L_val} m', fontsize=10.5, fontweight='bold', color='#B03A2E')
    ax.text(1.35, 0.28, '60°', fontsize=10, fontweight='bold', color='#1F618D')
    ax.set_xlim(-0.7, 3.2); ax.set_ylim(-0.6, 4.5)
    ax.axis('off')
    plt.tight_layout(pad=0.1)
    out = FIG_ROOT / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


def fmt_frac(fr):
    if fr.denominator == 1:
        return str(fr.numerator)
    if fr.numerator < 0:
        return f"-\\frac{{{-fr.numerator}}}{{{fr.denominator}}}"
    return f"\\frac{{{fr.numerator}}}{{{fr.denominator}}}"


SPECS9 = [
    dict(no=1, c1=(2, 4, 3), c3=(2, 1), c6=64, c7=7, c8=(4, 3), c9=(3, 4, 5), c12=(8, 3),
         b1a=(2, 4, 3, 5), b1b=(4, 1), b1c=(5, 2, 3, 2, 4),
         b2a=(2, 3, 4, 5, 3), b2b=(3, 1),
         b3=(100, 40000, 25000, 40, 28000, 17000, 200000, 200000),
         b4=(10, 6, 8), b5=(8, 120)),
    dict(no=2, c1=(3, 2, 5), c3=(-2, 4), c6=100, c7=9, c8=(3, 5), c9=(8, 15, 17), c12=(9, 4),
         b1a=(3, 5, 2, 7), b1b=(3, 2), b1c=(6, 1, 4, 1, 5),
         b2a=(3, 2, 3, 4, 2), b2b=(6, 2),
         b3=(120, 30000, 18000, 50, 20000, 12000, 180000, 200000),
         b4=(13, 5, 12), b5=(10, 150)),
    dict(no=3, c1=(2, 5, 2), c3=(1, -3), c6=49, c7=6, c8=(5, 2), c9=(6, 8, 10), c12=(7, 2),
         b1a=(4, 3, 3, 4), b1b=(6, 1), b1c=(7, 5, 5, 2, 3),
         b2a=(2, 4, 3, 5, 4), b2b=(4, 1),
         b3=(140, 45000, 25000, 60, 32000, 18000, 240000, 250000),
         b4=(15, 9, 12), b5=(6, 120)),
    dict(no=4, c1=(4, 2, 6), c3=(3, -1), c6=121, c7=11, c8=(2, 6), c9=(7, 24, 25), c12=(10, 3),
         b1a=(2, 6, 5, 3), b1b=(2, 3), b1c=(5, 4, 3, 1, 5),
         b2a=(5, 2, 3, 4, 3), b2b=(5, 2),
         b3=(110, 35000, 20000, 50, 24000, 14000, 190000, 200000),
         b4=(17, 8, 15), b5=(12, 135)),
    dict(no=5, c1=(3, 4, 1), c3=(-1, 5), c6=144, c7=8, c8=(4, 7), c9=(9, 12, 15), c12=(11, 5),
         b1a=(5, 2, 2, 9), b1b=(4, 3), b1c=(8, 2, 6, 2, 4),
         b2a=(3, 3, 4, 5, 2), b2b=(3, 2),
         b3=(150, 40000, 22000, 70, 30000, 16000, 280000, 250000),
         b4=(20, 12, 16), b5=(8, 150)),
    dict(no=6, c1=(2, 6, 4), c3=(2, -2), c6=36, c7=10, c8=(5, 3), c9=(5, 12, 13), c12=(12, 4),
         b1a=(3, 4, 4, 5), b1b=(5, 3), b1c=(6, 5, 4, 1, 7),
         b2a=(2, 5, 3, 6, 3), b2b=(4, 3),
         b3=(90, 50000, 30000, 40, 36000, 22000, 160000, 200000),
         b4=(25, 15, 20), b5=(10, 120)),
    dict(no=7, c1=(5, 2, 3), c3=(-3, 2), c6=169, c7=12, c8=(3, 4), c9=(12, 16, 20), c12=(13, 6),
         b1a=(2, 5, 3, 7), b1b=(3, 4), b1c=(7, 1, 5, 2, 3),
         b2a=(3, 4, 2, 5, 4), b2b=(6, 1),
         b3=(130, 36000, 24000, 60, 26000, 18000, 220000, 200000),
         b4=(10, 8, 6), b5=(6, 135)),
    dict(no=8, c1=(2, 7, 5), c3=(4, -2), c6=196, c7=4, c8=(6, 2), c9=(10, 24, 26), c12=(14, 5),
         b1a=(4, 2, 5, 6), b1b=(7, 2), b1c=(9, 3, 7, 1, 6),
         b2a=(2, 3, 5, 6, 2), b2b=(5, 1),
         b3=(160, 42000, 26000, 75, 30000, 18000, 300000, 300000),
         b4=(13, 12, 5), b5=(12, 150)),
    dict(no=9, c1=(3, 5, 2), c3=(-2, 3), c6=25, c7=15, c8=(4, 5), c9=(15, 20, 25), c12=(15, 7),
         b1a=(3, 6, 2, 3), b1b=(5, 4), b1c=(5, 7, 3, 1, 4),
         b2a=(5, 3, 2, 4, 3), b2b=(6, 3),
         b3=(100, 48000, 28000, 45, 34000, 20000, 210000, 250000),
         b4=(15, 12, 9), b5=(8, 135)),
    dict(no=10, c1=(4, 3, 7), c3=(1, 4), c6=16, c7=14, c8=(5, 6), c9=(16, 30, 34), c12=(16, 9),
         b1a=(2, 7, 3, 8), b1b=(6, 3), b1c=(6, 4, 4, 2, 6),
         b2a=(2, 6, 4, 7, 4), b2b=(6, 3),
         b3=(125, 38000, 22000, 55, 28000, 16000, 230000, 200000),
         b4=(17, 15, 8), b5=(10, 135)),
]


def add_exam9(doc, s):
    no = s['no']
    add_exam_header(doc, 9, no)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Khoanh tròn chữ cái đứng trước câu trả lời đúng nhất:*", size=13, sb=1.5, sa=0.8)

    # Câu 1
    a1, r1, r2 = s['c1']
    add_p(doc, f"**Câu 1.** Nghiệm của phương trình tích $({a1}x - {a1*r1})(x + {r2}) = 0$ là:", sa=1)
    add_opts_row(doc, [
        f"A. $x = {r1}$ hoặc $x = {r2}$.", f"B. $x = {-r1}$ hoặc $x = {-r2}$.",
        f"C. $x = {-r1}$ hoặc $x = {r2}$.", f"D. $x = {r1}$ hoặc $x = {-r2}$."
    ], cols=2)

    # Câu 2
    add_p(doc, "**Câu 2.** Hệ phương trình nào sau đây là hệ hai phương trình bậc nhất hai ẩn?", sa=1)
    add_opts_row(doc, [
        f"A. $\\begin{{cases}} x - {no+1}y = 3 \\\\ {no+2}x + y = -1 \\end{{cases}}$",
        "B. $\\begin{cases} x^2 + y = 2 \\\\ x - y = 1 \\end{cases}$",
        "C. $\\begin{cases} xy = 4 \\\\ x + y = 5 \\end{cases}$",
        "D. $\\begin{cases} \\frac{1}{x} + y = 2 \\\\ x - y = 0 \\end{cases}$"
    ], cols=4)

    # Câu 3
    x3, y3 = s['c3']
    s3_1 = x3 + y3; s3_2 = 2*x3 + y3
    add_p(doc, f"**Câu 3.** Cặp số $({x3};\\; {y3})$ là nghiệm của hệ phương trình nào sau đây?", sa=1)
    add_opts_row(doc, [
        f"A. $\\begin{{cases}} x + y = {s3_1+2} \\\\ x - y = {x3-y3-1} \\end{{cases}}$",
        f"B. $\\begin{{cases}} x - y = {x3-y3+2} \\\\ 2x + y = {s3_2+3} \\end{{cases}}$",
        f"C. $\\begin{{cases}} x + y = {s3_1} \\\\ 2x + y = {s3_2} \\end{{cases}}$",
        f"D. $\\begin{{cases}} x + y = {-s3_1-1} \\\\ 2x - y = {2*x3-y3+2} \\end{{cases}}$"
    ], cols=4)

    # Câu 4
    add_p(doc, "**Câu 4.** Cho hai số thực $m > n$. Khẳng định nào sau đây là đúng?", sa=1)
    add_opts_row(doc, [
        f"A. $-{no+2}m > -{no+2}n$.", f"B. ${no+2}m - 1 > {no+2}n - 1$.",
        f"C. $m + {no} < n + {no}$.", f"D. $-m + {no+3} > -n + {no+3}$."
    ])

    # Câu 5
    add_p(doc, "**Câu 5.** Bất phương trình nào sau đây là bất phương trình bậc nhất một ẩn?", sa=1)
    add_opts_row(doc, [
        f"A. $x^2 - {no+3} > 0$.", "B. $0x + 5 < 0$.",
        f"C. $-{no+4}x + {2*(no+4)} \\le 0$.", "D. $2x + y \\ge 1$."
    ])

    # Câu 6
    n6 = s['c6']; r6 = int(math.isqrt(n6))
    add_p(doc, f"**Câu 6.** Căn bậc hai số học của ${n6}$ là:", sa=1)
    add_opts_row(doc, [f"A. ${r6}$.", f"B. ${-r6}$.", f"C. ${r6}$ và ${-r6}$.", f"D. ${n6}$."])

    # Câu 7
    a7 = s['c7']
    add_p(doc, f"**Câu 7.** Điều kiện xác định của căn thức $\\sqrt{{{a7} - x}}$ là:", sa=1)
    add_opts_row(doc, [f"A. $x \\ge {a7}$.", f"B. $x > {a7}$.", f"C. $x < {a7}$.", f"D. $x \\le {a7}$."])

    # Câu 8
    a8, b8 = s['c8']
    v8 = a8 - b8
    add_p(doc, f"**Câu 8.** Giá trị của biểu thức $\\sqrt[3]{{{a8**3}}} - \\sqrt{{(-{b8})^2}}$ là:", sa=1)
    add_opts_row(doc, [f"A. ${a8+b8}$.", f"B. ${v8}$.", f"C. ${-v8 if v8 != 0 else v8+2}$.", f"D. ${a8*b8}$."])

    # Câu 9
    de, df, ef = s['c9']
    assert de*de + df*df == ef*ef
    g9 = math.gcd(de, ef)
    fig9 = draw_right_tri_t9(f"t9_de{no:02d}_c9.png", de, df, ef)
    f_cos = fmt_frac(Fraction(de, ef))
    f_sin = fmt_frac(Fraction(df, ef))
    f_tan = fmt_frac(Fraction(df, de))
    f_cot = fmt_frac(Fraction(de, df))
    add_text_with_right_pic(doc, [
        "**Câu 9.** Cho tam giác $DEF$ vuông tại $D$ có độ dài các cạnh như hình vẽ bên. Giá trị của $\\cos E$ bằng:",
        f"**A.** ${f_cos}$.        **B.** ${f_sin}$.        **C.** ${f_tan}$.        **D.** ${f_cot}$."
    ], fig9, pic_w_cm=5.8, size=13)

    # Câu 10
    add_p(doc, "**Câu 10.** Giá trị của biểu thức $\\sin 30^\\circ + \\cos 60^\\circ$ là:", sa=1)
    add_opts_row(doc, ["A. $\\frac{1}{2}$.", "B. $\\sqrt{3}$.", "C. $0$.", "D. $1$."])

    # Câu 11
    add_p(doc, "**Câu 11.** Số trục đối xứng của một đường tròn là:", sa=1)
    add_opts_row(doc, ["A. $1$.", "B. Vô số.", "C. $2$.", "D. $4$."])

    # Câu 12
    R12, r12 = s['c12']
    add_p(doc, f"**Câu 12.** Cho hai đường tròn $(O; {R12}\\text{{ cm}})$ và $(O'; {r12}\\text{{ cm}})$ có $OO' = {R12 - r12}\\text{{ cm}}$. Vị trí tương đối của hai đường tròn đó là:", sa=1)
    add_opts_row(doc, ["A. Tiếp xúc ngoài.", "B. Cắt nhau.", "C. Tiếp xúc trong.", "D. Đựng nhau."])

    # II. TỰ LUẬN
    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (1,5 điểm)** Giải các phương trình, hệ phương trình và bất phương trình sau:", sa=1)
    pa, pr1, pb, pc = s['b1a']
    bx0, by0 = s['b1b']
    rhs1 = 3*bx0 + 2*by0; rhs2 = bx0 - 2*by0
    ca, cb, cc, cd, ce = s['b1c']
    # ca*x + cb > cc*(x - cd) - ce  => (ca - cc)*x > -cc*cd - ce - cb
    rhs_ineq = -cc*cd - ce - cb
    assert (ca - cc) == 2 and rhs_ineq % 2 == 0
    x_bound = rhs_ineq // 2
    add_opts_row(doc, [
        f"a) $({pa}x - {pa*pr1})({pb}x + {pc}) = 0$;",
        f"b) $\\begin{{cases}} 3x + 2y = {rhs1} \\\\ x - 2y = {rhs2} \\end{{cases}}$;",
        f"c) ${ca}x + {cb} > {cc}(x - {cd}) - {ce}$."
    ], cols=3, size=13)

    # Bài 2
    add_p(doc, "**Bài 2. (1,5 điểm)**", sa=1)
    rad, k1, k2, k3, cb3 = s['b2a']
    coeff_b = k1 + 2*k2 - k3
    add_p(doc, f"a) Tính giá trị biểu thức: $B = \\sqrt{{{rad*k1*k1}}} + 2\\sqrt{{{rad*k2*k2}}} - \\sqrt{{{rad*k3*k3}}} + \\sqrt[3]{{-{cb3**3}}}$.", sa=1)
    p2b, m2b = s['b2b']
    # Q = (p/(sqrt(x)-m) + p/(sqrt(x)+m)) * (sqrt(x)-m)/sqrt(x) = 2p / (sqrt(x) + m)
    numQ = 2 * p2b
    sol_x = []
    for d in range(m2b + 1, numQ + 1):
        if numQ % d == 0:
            sx = d - m2b
            xval = sx * sx
            if xval > 0 and xval != m2b * m2b:
                sol_x.append(xval)
    assert len(sol_x) >= 1, f"De {no} Bai 2c no integer x!"
    add_p(doc, f"b) Rút gọn biểu thức: $Q = \\left(\\frac{{{p2b}}}{{\\sqrt{{x}} - {m2b}}} + \\frac{{{p2b}}}{{\\sqrt{{x}} + {m2b}}}\\right) \\cdot \\frac{{\\sqrt{{x}} - {m2b}}}{{\\sqrt{{x}}}}$ với $x > 0$ và $x \\neq {m2b*m2b}$.", sa=1)
    add_p(doc, "c) Tìm tất cả các giá trị nguyên của $x$ để biểu thức $Q$ nhận giá trị nguyên.", sa=0.8)

    # Bài 3
    tot3, p_tk, p_tt, x_tk, c_tk, c_tt, fee3, schol3 = s['b3']
    y_tt = tot3 - x_tk
    rev3 = x_tk * p_tk + y_tt * p_tt
    gross3 = x_tk * (p_tk - c_tk) + y_tt * (p_tt - c_tt)
    net3 = gross3 - fee3
    n_schol, rem3 = divmod(net3, schol3)
    assert n_schol >= 1
    add_p(doc, f"**Bài 3. (1,0 điểm)** Trong hội chợ sách gây quỹ khuyến học, lớp 9A bán ${tot3}$ quyển sách gồm sách tham khảo (${fmt_vnd(p_tk)}$ đ/quyển) và truyện tranh (${fmt_vnd(p_tt)}$ đ/quyển), thu được ${fmt_vnd(rev3)}$ đồng.", sa=1)
    add_p(doc, "a) Tính số quyển sách tham khảo và số quyển truyện tranh lớp 9A đã bán.", sa=1)
    add_p(doc, f"b) Biết giá nhập mỗi quyển sách tham khảo là ${fmt_vnd(c_tk)}$ đ, truyện tranh là ${fmt_vnd(c_tt)}$ đ và chi phí gian hàng là ${fmt_vnd(fee3)}$ đ. Toàn bộ tiền lãi ròng dùng mua học bổng ${fmt_vnd(schol3)}$ đ/suất. Hỏi mua được nhiều nhất bao nhiêu suất và còn dư bao nhiêu tiền?", sa=0.8)

    # Bài 4
    R4, h4, a4 = s['b4']
    assert h4*h4 + a4*a4 == R4*R4
    AB4 = 2 * a4
    oc4 = Fraction(R4*R4, h4)
    ac4 = Fraction(R4*a4, h4)
    s_oacb = Fraction(R4*R4*a4, h4)
    fig4 = draw_circle_t9(f"t9_de{no:02d}_b4.png", R4, AB4)
    add_text_with_right_pic(doc, [
        f"**Bài 4. (2,0 điểm)** Cho đường tròn $(O; {R4}\\text{{ cm}})$, dây $AB = {AB4}\\text{{ cm}}$. Kẻ $OH \\perp AB$ tại $H$. Tia $OH$ cắt tiếp tuyến tại $A$ của $(O)$ ở điểm $C$ (hình vẽ).",
        "a) Chứng minh $H$ là trung điểm của $AB$ và tính độ dài $OH$.",
        "b) Chứng minh $CB$ là tiếp tuyến của $(O)$ và bốn điểm $O, A, C, B$ cùng thuộc một đường tròn.",
        "c) Tính độ dài $OC$, $AC$ và diện tích tứ giác $OACB$."
    ], fig4, pic_w_cm=5.8, size=13)

    # Bài 5
    L5, ang5 = s['b5']
    bc5 = L5 / 2.0
    ac5 = L5 * math.sqrt(3) / 2.0
    bc5_p = L5 * math.sqrt(2) / 2.0
    shift5 = bc5_p - bc5
    sq5 = 3.14 * (bc5 ** 2) * ang5 / 360.0
    fig5 = draw_ladder_t9(f"t9_de{no:02d}_b5.png", L5)
    bc5_str = str(int(bc5)) if bc5 == int(bc5) else f"{bc5:.1f}".replace('.', '{,}')
    add_text_with_right_pic(doc, [
        f"**Bài 5. (1,0 điểm)** Chiếc thang dài $AB = {L5}\\text{{ m}}$ dựa vào tường thẳng đứng tạo với mặt đất góc $\\widehat{{ABC}} = 60^\\circ$ (hình vẽ).",
        "a) Tính khoảng cách $BC$ và chiều cao $AC$ (làm tròn 2 chữ số thập phân).",
        f"b) Cần dịch chân thang $B$ ra xa tường thêm bao nhiêu mét để thang tạo với mặt đất góc $45^\\circ$ (làm tròn 2 CSTP)? Bóng đèn tại $A$ chiếu vùng sáng hình quạt tâm $C$, bán kính $BC = {bc5_str}\\text{{ m}}$, góc ở tâm ${ang5}^\\circ$. Tính diện tích vùng sáng ($\\pi \\approx 3{{,}}14$, làm tròn 2 CSTP)."
    ], fig5, pic_w_cm=5.0, size=13)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sb=1.2, sa=0)

    mcqs = ['D','A','C','B','C','A','D','B','A','D','B','C']
    sol_x_str = ";\\; ".join(str(v) for v in sol_x)
    f_r2 = fmt_frac(Fraction(-pc, pb))
    tl_rows = [
        ("Bài 1\n(1,5đ)", [
            f"a) $x = {pr1}$ hoặc $x = {f_r2}$ (0,5đ).",
            f"b) Cộng 2 PT: $4x = {rhs1+rhs2} \\Rightarrow x = {bx0},\\; y = {by0}$. Nghiệm $(x;\\; y) = ({bx0};\\; {by0})$ (0,5đ).",
            f"c) $2x > {rhs_ineq} \\Rightarrow x > {x_bound}$ (0,5đ)."
        ], "1,50"),
        ("Bài 2\n(1,5đ)", [
            f"a) $B = {k1}\\sqrt{{{rad}}} + {2*k2}\\sqrt{{{rad}}} - {k3}\\sqrt{{{rad}}} - {cb3} = {coeff_b}\\sqrt{{{rad}}} - {cb3}$ (0,5đ).",
            f"b) $Q = \\frac{{{numQ}\\sqrt{{x}}}}{{(\\sqrt{{x}}-{m2b})(\\sqrt{{x}}+{m2b})}}\\cdot\\frac{{\\sqrt{{x}}-{m2b}}}{{\\sqrt{{x}}}} = \\frac{{{numQ}}}{{\\sqrt{{x}}+{m2b}}}$ (0,5đ).",
            f"c) Đối chiếu ĐK $x > 0, x \\neq {m2b*m2b}$ thu được $x \\in \\{{{sol_x_str}\\}}$ (0,5đ)."
        ], "1,50"),
        ("Bài 3\n(1,0đ)", [
            f"a) Giải hệ thu được $x = {x_tk}$ (tham khảo), $y = {y_tt}$ (truyện tranh) (0,5đ).",
            f"b) Lãi gộp: ${fmt_vnd(gross3)}$ đ; lãi ròng: ${fmt_vnd(net3)}$ đ $\\Rightarrow$ mua được ${n_schol}$ suất, dư ${fmt_vnd(rem3)}$ đồng (0,5đ)."
        ], "1,00"),
        ("Bài 4\n(2,0đ)", [
            f"a) $H$ là trung điểm $AB \\Rightarrow HA = {a4}\\text{{ cm}}$; Pythagore: $OH = {h4}\\text{{ cm}}$ (0,5đ).",
            "b) $\\Delta OAC = \\Delta OBC$ (c.g.c) $\\Rightarrow CB$ là tiếp tuyến; $O, A, C, B$ cùng thuộc đường tròn đường kính $OC$ (1,0đ).",
            f"c) $OC = {fmt_frac(oc4)}\\text{{ cm}},\\; AC = {fmt_frac(ac4)}\\text{{ cm}},\\; S_{{OACB}} = {fmt_frac(s_oacb)}\\text{{ cm}}^2$ (0,5đ)."
        ], "2,00"),
        ("Bài 5\n(1,0đ)", [
            f"a) $BC = {bc5_str}\\text{{ m}}$; $AC = {L5}\\sin 60^\\circ \\approx {f'{ac5:.2f}'.replace('.', '{,}')}\\text{{ m}}$ (0,5đ).",
            f"b) $BC' \\approx {f'{bc5_p:.2f}'.replace('.', '{,}')}\\text{{ m}} \\Rightarrow$ dịch thêm ${f'{shift5:.2f}'.replace('.', '{,}')}\\text{{ m}}$; $S_q \\approx {f'{sq5:.2f}'.replace('.', '{,}')}\\text{{ m}}^2$ (0,5đ)."
        ], "1,00"),
    ]
    return mcqs, tl_rows


master = init_a4_doc()
for idx, s in enumerate(SPECS9):
    d1 = init_a4_doc()
    mcqs, tl_rows = add_exam9(d1, s)
    d1.save(str(OUT_DIR / f"De_{s['no']:02d}_On_Tap_HK1_Toan_9.docx"))
    if idx > 0:
        master.add_page_break()
    add_exam9(master, s)
    master.add_page_break()
    add_hdc_block(master, 9, s['no'], mcqs, tl_rows)

master.save(str(OUT_DIR / "Tron_Bo_10_De_Va_Dap_An_Toan_9.docx"))
print("BUILT 10 TWIN EXAMS + MASTER FOR TOAN 9 OK!")
