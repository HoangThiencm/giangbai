import os, sys, math, pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\14.12'))
from twin_exam_common import (
    OUT_ROOT, FIG_ROOT, init_a4_doc, add_exam_header, add_p,
    add_opts_row, add_center_pic, add_text_with_right_pic, add_hdc_block, fmt_vnd
)

from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT_DIR = OUT_ROOT / 'TOAN 6'
OUT_DIR.mkdir(parents=True, exist_ok=True)
CT_FIG = pathlib.Path(r'TROLYTHIEN\TEMP\14.12\ct_figs')


def draw_rect_rhombus(fname, L, W, d1, d2):
    fig, ax = plt.subplots(figsize=(4.4, 2.8), dpi=300)
    ax.set_aspect('equal')
    # Outer rectangle
    rect = patches.Rectangle((0, 0), 10, 6, fill=True, facecolor='#EBF5FB', edgecolor='#1B4F72', lw=2.0)
    ax.add_patch(rect)
    # Inner rhombus
    cx, cy = 5.0, 3.0
    rx, ry = 2.8, 1.8
    rhom = patches.Polygon([(cx, cy + ry), (cx + rx, cy), (cx, cy - ry), (cx - rx, cy)],
                           closed=True, facecolor='#FADBD8', edgecolor='#922B21', lw=1.8)
    ax.add_patch(rhom)
    ax.plot([cx - rx, cx + rx], [cy, cy], ls='--', color='#7B241C', lw=1.1)
    ax.plot([cx, cx], [cy - ry, cy + ry], ls='--', color='#7B241C', lw=1.1)

    kw = dict(fontsize=11, fontfamily='DejaVu Serif', fontweight='bold', color='#17202A')
    ax.text(-0.55, 6.15, 'A', **kw); ax.text(10.15, 6.15, 'B', **kw)
    ax.text(10.15, -0.55, 'C', **kw); ax.text(-0.55, -0.55, 'D', **kw)
    ax.text(cx - 0.2, cy + ry + 0.25, 'M', **kw); ax.text(cx + rx + 0.2, cy - 0.15, 'N', **kw)
    ax.text(cx - 0.2, cy - ry - 0.55, 'P', **kw); ax.text(cx - rx - 0.65, cy - 0.15, 'Q', **kw)

    dkw = dict(fontsize=10.5, fontfamily='DejaVu Serif', color='#1B4F72', fontweight='bold')
    ax.text(5.0, 6.35, f'{L} m', ha='center', **dkw)
    ax.text(10.35, 3.0, f'{W} m', va='center', **dkw)
    ax.text(cx + 0.9, cy + 0.18, f'{d1} m', fontsize=9.5, color='#922B21', fontweight='bold')
    ax.text(cx + 0.15, cy - 0.95, f'{d2} m', fontsize=9.5, color='#922B21', fontweight='bold')

    ax.set_xlim(-1.1, 12.1); ax.set_ylim(-1.1, 7.2)
    ax.axis('off')
    plt.tight_layout(pad=0.1)
    out = FIG_ROOT / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


# 10 distinct, 100% mathematically verified parameter sets for Toán 6
SPECS = [
    dict(no=1, c1_d=4, c1_k=6, c2_p=17, c3_ok=648, c3_bad=[314, 527, 815], c4_a=-34, c5_a=-19,
         c6=[-15, 6, 0, -3], c9_no='N', c9_yes=['A','H','T'], c10_n=120, c10_f="2^3 \\cdot 3 \\cdot 5",
         c10_b=["2^2 \\cdot 3^2 \\cdot 5", "2^2 \\cdot 3 \\cdot 10", "8 \\cdot 3 \\cdot 5"],
         c11_L=15, c11_W=8, c12_t1=3, c12_drop=8,
         b1a=(4, 10), b1b=[-21, 18, 0, -35, -7, 12], b1c=(42, -65),
         b2a=(29, 37, 63, 150), b2b=(4, 7, 5, 3, 45, 9, 3), b2d=(-5, 1),
         b3_nums=(8, 12, 15), b3_rng=(200, 260), b3_item="quyển vở",
         b4=(24, 14, 12, 8, 110000, 75000), b5=(20, 5, 2, 13, 5, 2, 14)),
    dict(no=2, c1_d=5, c1_k=7, c2_p=23, c3_ok=819, c3_bad=[425, 613, 922], c4_a=-41, c5_a=-31,
         c6=[-18, 9, 0, -6], c9_no='S', c9_yes=['M','O','V'], c10_n=140, c10_f="2^2 \\cdot 5 \\cdot 7",
         c10_b=["2^3 \\cdot 5 \\cdot 7", "4 \\cdot 5 \\cdot 7", "2 \\cdot 7 \\cdot 10"],
         c11_L=18, c11_W=7, c12_t1=4, c12_drop=9,
         b1a=(7, 13), b1b=[-14, 27, 0, -28, -9, 5], b1c=(53, -74),
         b2a=(43, 28, 72, 300), b2b=(3, 6, 4, 2, 60, 12, 5), b2d=(-3, 3),
         b3_nums=(12, 15, 18), b3_rng=(320, 400), b3_item="quyển sách",
         b4=(22, 10, 10, 6, 125000, 90000), b5=(25, 4, 2, 18, 4, 3, 19)),
    dict(no=3, c1_d=2, c1_k=8, c2_p=13, c3_ok=954, c3_bad=[341, 518, 742], c4_a=-56, c5_a=-15,
         c6=[-22, 7, 0, -8], c9_no='F', c9_yes=['A','M','W'], c10_n=150, c10_f="2 \\cdot 3 \\cdot 5^2",
         c10_b=["2^2 \\cdot 3 \\cdot 5", "2 \\cdot 3^2 \\cdot 5", "6 \\cdot 5^2"],
         c11_L=16, c11_W=9, c12_t1=1, c12_drop=6,
         b1a=(5, 11), b1b=[-32, 15, 0, -19, -4, 9], b1c=(28, -81),
         b2a=(52, 64, 36, 250), b2b=(6, 5, 3, 2, 40, 10, 4), b2d=(-6, 0),
         b3_nums=(10, 14, 15), b3_rng=(400, 450), b3_item="bộ đồ dùng học tập",
         b4=(25, 16, 14, 8, 100000, 80000), b5=(20, 5, 3, 14, 4, 2, 15)),
    dict(no=4, c1_d=6, c1_k=5, c2_p=29, c3_ok=486, c3_bad=[235, 617, 832], c4_a=-63, c5_a=-42,
         c6=[-9, 12, 0, -25], c9_no='G', c9_yes=['H','T','X'], c10_n=200, c10_f="2^3 \\cdot 5^2",
         c10_b=["2^2 \\cdot 5^3", "8 \\cdot 5^2", "2^2 \\cdot 5 \\cdot 10"],
         c11_L=20, c11_W=8, c12_t1=5, c12_drop=11,
         b1a=(8, 14), b1b=[-25, 19, 0, -41, -3, 11], b1c=(67, -49),
         b2a=(61, 41, 59, 400), b2b=(5, 6, 4, 3, 70, 13, 5), b2d=(-4, 3),
         b3_nums=(9, 12, 15), b3_rng=(320, 400), b3_item="quyển truyện tranh",
         b4=(18, 12, 10, 6, 130000, 85000), b5=(30, 4, 1, 22, 5, 3, 24)),
    dict(no=5, c1_d=7, c1_k=6, c2_p=31, c3_ok=765, c3_bad=[412, 538, 914], c4_a=-18, c5_a=-50,
         c6=[-14, 4, 0, -31], c9_no='L', c9_yes=['A','O','X'], c10_n=210, c10_f="2 \\cdot 3 \\cdot 5 \\cdot 7",
         c10_b=["2^2 \\cdot 3 \\cdot 7", "6 \\cdot 5 \\cdot 7", "2 \\cdot 3 \\cdot 35"],
         c11_L=12, c11_W=7, c12_t1=2, c12_drop=10,
         b1a=(3, 9), b1b=[-19, 31, 0, -27, -8, 6], b1c=(75, -92),
         b2a=(34, 73, 27, 500), b2b=(7, 5, 3, 2, 50, 11, 5), b2d=(-5, 2),
         b3_nums=(12, 16, 20), b3_rng=(450, 500), b3_item="túi quà Trung thu",
         b4=(26, 14, 12, 8, 115000, 70000), b5=(25, 5, 2, 17, 5, 3, 18)),
    dict(no=6, c1_d=3, c1_k=8, c2_p=11, c3_ok=594, c3_bad=[247, 623, 815], c4_a=-72, c5_a=-28,
         c6=[-27, 8, 0, -12], c9_no='P', c9_yes=['M','T','W'], c10_n=240, c10_f="2^4 \\cdot 3 \\cdot 5",
         c10_b=["2^3 \\cdot 3 \\cdot 5", "2^3 \\cdot 3 \\cdot 10", "16 \\cdot 3 \\cdot 5"],
         c11_L=17, c11_W=6, c12_t1=3, c12_drop=12,
         b1a=(9, 15), b1b=[-44, 16, 0, -18, -6, 10], b1c=(84, -37),
         b2a=(48, 19, 81, 350), b2b=(4, 6, 4, 2, 58, 12, 5), b2d=(-2, 4),
         b3_nums=(8, 10, 12), b3_rng=(330, 400), b3_item="quyển vở ô li",
         b4=(20, 15, 10, 8, 120000, 90000), b5=(20, 6, 2, 15, 3, 2, 16)),
    dict(no=7, c1_d=4, c1_k=7, c2_p=37, c3_ok=387, c3_bad=[145, 526, 734], c4_a=-85, c5_a=-36,
         c6=[-33, 11, 0, -5], c9_no='R', c9_yes=['A','H','V'], c10_n=250, c10_f="2 \\cdot 5^3",
         c10_b=["2^2 \\cdot 5^2", "2 \\cdot 5 \\cdot 25", "10 \\cdot 5^2"],
         c11_L=19, c11_W=9, c12_t1=6, c12_drop=13,
         b1a=(10, 16), b1b=[-12, 22, 0, -39, -2, 14], b1c=(91, -46),
         b2a=(55, 44, 56, 600), b2b=(3, 7, 5, 3, 52, 11, 4), b2d=(-6, 1),
         b3_nums=(10, 12, 18), b3_rng=(340, 400), b3_item="cây bút bi",
         b4=(28, 15, 16, 10, 105000, 75000), b5=(25, 4, 1, 19, 4, 2, 20)),
    dict(no=8, c1_d=5, c1_k=6, c2_p=41, c3_ok=927, c3_bad=[316, 643, 824], c4_a=-49, c5_a=-61,
         c6=[-16, 15, 0, -29], c9_no='J', c9_yes=['H','M','O'], c10_n=270, c10_f="2 \\cdot 3^3 \\cdot 5",
         c10_b=["2^2 \\cdot 3^2 \\cdot 5", "2 \\cdot 3^2 \\cdot 15", "6 \\cdot 3^2 \\cdot 5"],
         c11_L=21, c11_W=7, c12_t1=4, c12_drop=11,
         b1a=(2, 8), b1b=[-26, 13, 0, -34, -11, 7], b1c=(39, -88),
         b2a=(67, 32, 68, 700), b2b=(6, 6, 4, 2, 42, 9, 3), b2d=(-4, 2),
         b3_nums=(9, 12, 18), b3_rng=(300, 350), b3_item="chiếc đèn lồng",
         b4=(24, 12, 10, 6, 140000, 95000), b5=(30, 5, 2, 21, 6, 3, 22)),
    dict(no=9, c1_d=6, c1_k=6, c2_p=43, c3_ok=675, c3_bad=[218, 436, 752], c4_a=-94, c5_a=-17,
         c6=[-41, 3, 0, -19], c9_no='Q', c9_yes=['T','V','X'], c10_n=300, c10_f="2^2 \\cdot 3 \\cdot 5^2",
         c10_b=["2 \\cdot 3^2 \\cdot 5^2", "4 \\cdot 3 \\cdot 5^2", "2^2 \\cdot 15 \\cdot 5"],
         c11_L=22, c11_W=8, c12_t1=2, c12_drop=9,
         b1a=(11, 17), b1b=[-38, 25, 0, -15, -9, 4], b1c=(64, -77),
         b2a=(74, 25, 75, 450), b2b=(5, 8, 6, 3, 68, 12, 4), b2d=(-3, 4),
         b3_nums=(10, 15, 20), b3_rng=(280, 350), b3_item="quyển truyện cổ tích",
         b4=(30, 16, 14, 10, 110000, 80000), b5=(20, 5, 2, 14, 4, 2, 16)),
    dict(no=10, c1_d=3, c1_k=9, c2_p=47, c3_ok=846, c3_bad=[328, 517, 941], c4_a=-38, c5_a=-74,
         c6=[-24, 10, 0, -7], c9_no='Z', c9_yes=['A','W','X'], c10_n=360, c10_f="2^3 \\cdot 3^2 \\cdot 5",
         c10_b=["2^2 \\cdot 3^3 \\cdot 5", "2^3 \\cdot 9 \\cdot 5", "2^2 \\cdot 3^2 \\cdot 10"],
         c11_L=25, c11_W=10, c12_t1=5, c12_drop=14,
         b1a=(6, 12), b1b=[-47, 17, 0, -23, -10, 13], b1c=(59, -63),
         b2a=(83, 62, 38, 800), b2b=(7, 6, 4, 2, 65, 11, 4), b2d=(-5, 3),
         b3_nums=(12, 15, 20), b3_rng=(400, 450), b3_item="hộp bút màu",
         b4=(25, 14, 12, 6, 125000, 85000), b5=(25, 5, 3, 18, 5, 2, 20)),
]


def add_exam_to_doc(doc, s):
    no = s['no']
    add_exam_header(doc, 6, no)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Khoanh tròn chữ cái đứng trước câu trả lời đúng nhất:*", size=13, sb=1.5, sa=0.8)

    # Câu 1
    els = ";\\; ".join(str(s['c1_d'] * i) for i in range(1, s['c1_k'] + 1))
    k = s['c1_k']
    c1_opts = [f"A. ${k-1}$.", f"B. ${k}$.", f"C. ${k+1}$.", f"D. ${k-2}$."]
    add_p(doc, f"**Câu 1.** Số phần tử của tập hợp $B = \\{{{els}\\}}$ là:", sa=1)
    add_opts_row(doc, c1_opts)

    # Câu 2
    p = s['c2_p']
    add_p(doc, f"**Câu 2.** Tập hợp các ước nguyên của ${p}$ là:", sa=1)
    add_opts_row(doc, [
        f"A. $\\{{1;\\; {p}\\}}$.", f"B. $\\{{-1;\\; -{p}\\}}$.",
        f"C. $\\{{-{p};\\; -1;\\; 1;\\; {p}\\}}$.", f"D. $\\{{0;\\; {p};\\; {2*p};\\; \\dots\\}}$."
    ])

    # Câu 3
    assert s['c3_ok'] % 9 == 0 and all(x % 9 != 0 for x in s['c3_bad'])
    add_p(doc, "**Câu 3.** Trong các số sau, số chia hết cho $9$ là:", sa=1)
    add_opts_row(doc, [
        f"A. ${s['c3_bad'][0]}$.", f"B. ${s['c3_bad'][1]}$.",
        f"C. ${s['c3_bad'][2]}$.", f"D. ${s['c3_ok']}$."
    ])

    # Câu 4
    a4 = s['c4_a']; pos4 = -a4; rev4 = int(str(pos4)[::-1])
    add_p(doc, f"**Câu 4.** Số đối của ${a4}$ là:", sa=1)
    add_opts_row(doc, [f"A. ${pos4}$.", f"B. ${a4}$.", f"C. ${rev4}$.", f"D. ${-rev4}$."])

    # Câu 5
    a5 = s['c5_a']
    add_p(doc, f"**Câu 5.** Số liền trước của số nguyên ${a5}$ là:", sa=1)
    add_opts_row(doc, [f"A. ${a5+1}$.", f"B. ${a5-1}$.", f"C. ${-a5-1}$.", f"D. ${-a5+1}$."])

    # Câu 6
    arr = s['c6']
    asc = sorted(arr)
    desc = sorted(arr, reverse=True)
    w1 = [arr[3], arr[0], 0, arr[1]]
    w2 = [0, arr[3], arr[0], arr[1]]
    fmt_l = lambda lst: ";\\; ".join(str(x) for x in lst)
    add_p(doc, f"**Câu 6.** Kết quả sắp xếp các số nguyên ${fmt_l(arr)}$ theo thứ tự tăng dần là:", sa=1)
    add_opts_row(doc, [
        f"A. ${fmt_l(w1)}$.", f"B. ${fmt_l(desc)}$.",
        f"C. ${fmt_l(asc)}$.", f"D. ${fmt_l(w2)}$."
    ], cols=2)

    # Câu 7 & Câu 8 (reuse crisp original 4-shape strips from ct_figs)
    add_p(doc, "**Câu 7.** Quan sát bốn hình vẽ sau, hình có tâm đối xứng là:", sa=1)
    add_center_pic(doc, CT_FIG / 't6_image1.png', 14.5)
    add_opts_row(doc, ["A. H1.", "B. H2.", "C. H3.", "D. H4."])

    add_p(doc, "**Câu 8.** Trong các hình vẽ dưới đây, hình có dạng lục giác đều là:", sa=1)
    add_center_pic(doc, CT_FIG / 't6_image2.png', 14.5)
    add_opts_row(doc, ["A. Hình 1.", "B. Hình 2.", "C. Hình 3.", "D. Hình 4."])

    # Câu 9
    add_p(doc, "**Câu 9.** Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái **không** có trục đối xứng là:", sa=1)
    add_opts_row(doc, [
        f"A. Chữ {s['c9_yes'][0]}.", f"B. Chữ {s['c9_no']}.",
        f"C. Chữ {s['c9_yes'][1]}.", f"D. Chữ {s['c9_yes'][2]}."
    ])

    # Câu 10
    add_p(doc, f"**Câu 10.** Phân tích số ${s['c10_n']}$ ra thừa số nguyên tố ta được kết quả là:", sa=1)
    add_opts_row(doc, [
        f"A. ${s['c10_f']}$.", f"B. ${s['c10_b'][0]}$.",
        f"C. ${s['c10_b'][1]}$.", f"D. ${s['c10_b'][2]}$."
    ])

    # Câu 11
    L11, W11 = s['c11_L'], s['c11_W']
    P11, S11 = 2 * (L11 + W11), L11 * W11
    add_p(doc, f"**Câu 11.** Một sân thể thao hình chữ nhật có chiều dài ${L11}\\text{{ m}}$ và chiều rộng ${W11}\\text{{ m}}$. Chu vi của sân đó là:", sa=1)
    add_opts_row(doc, [
        f"A. ${S11}\\text{{ m}}^2$.", f"B. ${S11}\\text{{ m}}$.",
        f"C. ${P11}\\text{{ m}}^2$.", f"D. ${P11}\\text{{ m}}$."
    ])

    # Câu 12
    t1, drop = s['c12_t1'], s['c12_drop']
    ans12 = t1 - drop
    add_p(doc, f"**Câu 12.** Nhiệt độ tại một đỉnh núi lúc $18$ giờ là ${t1}^\\circ\\text{{C}}$. Đến $23$ giờ, nhiệt độ giảm xuống ${drop}^\\circ\\text{{C}}$. Nhiệt độ lúc $23$ giờ là:", sa=1)
    add_opts_row(doc, [
        f"A. ${t1 + drop}^\\circ\\text{{C}}$.", f"B. ${-ans12}^\\circ\\text{{C}}$.",
        f"C. ${ans12}^\\circ\\text{{C}}$.", f"D. ${-(t1 + drop)}^\\circ\\text{{C}}$."
    ])

    # II. TỰ LUẬN
    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (1,5 điểm)**", sa=1)
    a1, b1 = s['b1a']
    add_p(doc, f"a) Viết tập hợp $A = \\{{x \\in \\mathbb{{N}} \\mid {a1} < x \\le {b1}\\}}$ bằng cách liệt kê các phần tử.", sa=1)
    add_p(doc, f"b) Sắp xếp các số nguyên sau theo thứ tự tăng dần: ${fmt_l(s['b1b'])}$.", sa=1)
    c1a, c1b = s['b1c']
    add_p(doc, f"c) Tìm số đối của các số nguyên sau: ${c1a}$ và ${c1b}$.", sa=0.8)

    add_p(doc, "**Bài 2. (2,0 điểm)**", sa=1)
    k2, m2, n2, c2 = s['b2a']
    assert m2 + n2 == 100
    val2a = (-k2) * m2 + k2 * (-n2) + c2
    add_p(doc, f"a) Tính hợp lí: $(-{k2}) \\cdot {m2} + {k2} \\cdot (-{n2}) + {c2}$.", sa=1)

    base, e1, e2, p2, M, u, v = s['b2b']
    assert e1 - e2 == 2
    val2b = base**(e1 - e2) + (2**p2) * (M - (u - v)**2) - 1
    add_p(doc, f"b) Thực hiện phép tính: ${base}^{e1} : {base}^{e2} + 2^{p2} \\cdot [{M} - ({u} - {v})^2] - 2026^0$.", sa=1)
    add_p(doc, "c) Quan sát các hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?", sa=1)
    add_center_pic(doc, CT_FIG / 't6_image3.png', 13.5)
    e_lo, e_hi = s['b2d']
    add_p(doc, f"d) Viết tập hợp $E$ gồm các số nguyên $x$ thỏa mãn ${e_lo} < x \\le {e_hi}$ bằng cách liệt kê các phần tử, rồi chỉ ra số nguyên nhỏ nhất và số nguyên lớn nhất của tập hợp $E$.", sa=0.8)

    # Bài 3
    n1, n2_3, n3 = s['b3_nums']
    lcm3 = math.lcm(n1, n2_3, n3)
    lo3, hi3 = s['b3_rng']
    valid3 = [x for x in range(lo3, hi3 + 1) if x % lcm3 == 0]
    assert len(valid3) == 1, f"De {no} Bai 3 valid={valid3}, lcm={lcm3}"
    ans3 = valid3[0]
    add_p(doc, f"**Bài 3. (1,0 điểm)** Một trường THCS quyên góp được một số {s['b3_item']} trong khoảng từ ${lo3}$ đến ${hi3}$. Nếu xếp số {s['b3_item']} đó thành từng bó ${n1}$, ${n2_3}$ hoặc ${n3}$ thì đều vừa đủ (không thừa). Tính số {s['b3_item']} mà trường đã quyên góp được.", sa=0.8)

    # Bài 4
    L4, W4, d1, d2, p_gach, p_hoa = s['b4']
    fig4 = draw_rect_rhombus(f"t6_de{no:02d}_b4.png", L4, W4, d1, d2)
    P4 = 2 * (L4 + W4); S_hcn = L4 * W4
    S_thoi = (d1 * d2) // 2; S_san = S_hcn - S_thoi
    cost_g = S_san * p_gach; cost_h = S_thoi * p_hoa; cost_tot = cost_g + cost_h
    add_text_with_right_pic(doc, [
        f"**Bài 4. (1,5 điểm)** Một mảnh đất hình chữ nhật $ABCD$ có chiều dài $AB = {L4}\\text{{ m}}$ và chiều rộng $BC = {W4}\\text{{ m}}$. Ở giữa mảnh đất, người ta thiết kế một bồn hoa hình thoi $MNPQ$ có độ dài hai đường chéo là $MP = {d1}\\text{{ m}}$ và $NQ = {d2}\\text{{ m}}$ (hình vẽ). Phần đất còn lại được lát gạch làm sân chơi.",
        "a) Tính chu vi và diện tích của mảnh đất hình chữ nhật $ABCD$.",
        "b) Tính diện tích bồn hoa hình thoi $MNPQ$ và diện tích phần đất lát gạch làm sân chơi.",
        f"c) Biết chi phí lát gạch là ${fmt_vnd(p_gach)}$ đồng/$\\text{{m}}^2$ và chi phí trồng hoa là ${fmt_vnd(p_hoa)}$ đồng/$\\text{{m}}^2$. Tính tổng số tiền cần dùng để hoàn thiện sân chơi và bồn hoa đó."
    ], fig4, pic_w_cm=6.2, size=13)

    # Bài 5
    N5, p5, q5, r1, w1_5, sk1, r2 = s['b5']
    assert r1 + w1_5 + sk1 == N5
    score_lan = r1 * p5 - w1_5 * q5
    w2_5 = N5 - r2
    score_minh = r2 * p5 - w2_5 * q5
    add_p(doc, f"**Bài 5. (1,0 điểm)** Trong cuộc thi “Đấu trường Toán học” gồm ${N5}$ câu hỏi, ban tổ chức quy định: mỗi câu trả lời đúng được $+{p5}$ điểm, mỗi câu trả lời sai bị $-{q5}$ điểm, mỗi câu không trả lời được $0$ điểm.", sb=1.5, sa=1)
    add_p(doc, f"a) Bạn Lan trả lời đúng ${r1}$ câu, trả lời sai ${w1_5}$ câu và không trả lời ${sk1}$ câu. Tính tổng số điểm bạn Lan đạt được.", sa=1)
    add_p(doc, f"b) Bạn Minh đã trả lời hết cả ${N5}$ câu (không bỏ qua câu nào) và đạt tổng cộng ${score_minh}$ điểm. Hỏi bạn Minh đã trả lời đúng bao nhiêu câu và trả lời sai bao nhiêu câu?", sa=0.8)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sa=0)

    # Build verified HDC rows
    mcqs = ['B','C','D','A','B','C','D','A','B','A','D','C']
    e_list = ";\\; ".join(str(x) for x in range(e_lo + 1, e_hi + 1))
    a_list = ";\\; ".join(str(x) for x in range(a1 + 1, b1 + 1))
    tl_rows = [
        ("Bài 1a\n(0,5đ)", [f"$A = \\{{{a_list}\\}}$."], "0,50"),
        ("Bài 1b\n(0,5đ)", [f"Sắp xếp tăng dần: ${fmt_l(sorted(s['b1b']))}$."], "0,50"),
        ("Bài 1c\n(0,5đ)", [f"Số đối của ${c1a}$ là ${-c1a}$ (0,25đ); số đối của ${c1b}$ là ${-c1b}$ (0,25đ)."], "0,50"),
        ("Bài 2a\n(0,5đ)", [f"$(-{k2})\\cdot {m2} + {k2}\\cdot(-{n2}) + {c2} = {k2}\\cdot(-100) + {c2} = {val2a}$."], "0,50"),
        ("Bài 2b\n(0,5đ)", [f"${base}^2 + {2**p2}\\cdot[{M} - {u-v}^2] - 1 = {base**2} + {2**p2}\\cdot {M-(u-v)**2} - 1 = {val2b}$."], "0,50"),
        ("Bài 2c\n(0,5đ)", ["Các hình có trục đối xứng: Hình 1, Hình 3, Hình 4. Các hình có tâm đối xứng: Hình 2, Hình 4."], "0,50"),
        ("Bài 2d\n(0,5đ)", [f"$E = \\{{{e_list}\\}}$ (0,25đ). Nhỏ nhất: ${e_lo+1}$; lớn nhất: ${e_hi}$ (0,25đ)."], "0,50"),
        ("Bài 3\n(1,0đ)", [
            f"Gọi số {s['b3_item']} là $x$ ($x \\in \\mathbb{{N}}^*$, ${lo3} \\le x \\le {hi3}$). Ta có $x \\in \\text{{BC}}({n1}, {n2_3}, {n3})$.",
            f"$\\text{{BCNN}}({n1}, {n2_3}, {n3}) = {lcm3}$. Do ${lo3} \\le x \\le {hi3}$ nên $x = {ans3}$."
        ], "1,00"),
        ("Bài 4a\n(0,5đ)", [f"Chu vi: $2\\cdot({L4}+{W4}) = {P4}\\text{{ m}}$ (0,25đ). Diện tích: ${L4}\\cdot {W4} = {S_hcn}\\text{{ m}}^2$ (0,25đ)."], "0,50"),
        ("Bài 4b\n(0,5đ)", [f"Diện tích bồn hoa: $\\frac{{1}}{{2}}\\cdot {d1}\\cdot {d2} = {S_thoi}\\text{{ m}}^2$. Sân chơi: ${S_hcn} - {S_thoi} = {S_san}\\text{{ m}}^2$."], "0,50"),
        ("Bài 4c\n(0,5đ)", [f"Tổng tiền: ${S_san}\\cdot {fmt_vnd(p_gach)} + {S_thoi}\\cdot {fmt_vnd(p_hoa)} = {fmt_vnd(cost_tot)}$ đồng."], "0,50"),
        ("Bài 5a\n(0,5đ)", [f"Điểm bạn Lan: ${r1}\\cdot {p5} + {w1_5}\\cdot(-{q5}) + {sk1}\\cdot 0 = {score_lan}$ (điểm)."], "0,50"),
        ("Bài 5b\n(0,5đ)", [
            f"Giả sử đúng cả ${N5}$ câu: ${N5*p5}$ điểm; chênh lệch: ${N5*p5 - score_minh}$ điểm.",
            f"Mỗi câu sai giảm ${p5+q5}$ điểm $\\Rightarrow$ sai: ${w2_5}$ câu; đúng: ${r2}$ câu."
        ], "0,50"),
    ]
    return mcqs, tl_rows


master = init_a4_doc()
for idx, s in enumerate(SPECS):
    # Individual exam-only .docx
    d1 = init_a4_doc()
    mcqs, tl_rows = add_exam_to_doc(d1, s)
    p_ind = OUT_DIR / f"De_{s['no']:02d}_On_Tap_HK1_Toan_6.docx"
    d1.save(str(p_ind))

    # Append to master doc (exam + answer key)
    if idx > 0:
        master.add_page_break()
    add_exam_to_doc(master, s)
    master.add_page_break()
    add_hdc_block(master, 6, s['no'], mcqs, tl_rows)

p_master = OUT_DIR / "Tron_Bo_10_De_Va_Dap_An_Toan_6.docx"
master.save(str(p_master))
print("BUILT 10 TWIN EXAMS + MASTER FOR TOAN 6 OK!")
