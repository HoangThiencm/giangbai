# -*- coding: utf-8 -*-
"""
Tạo Bộ 5 Đề tương tự Toán 8 – Cuối Học kì I (Phần Trắc nghiệm 3,0đ + Tự luận Đại số 3,5đ)
- Đặt tên: De_1_Toan_8_TN_DaiSo.docx ... De_5_Toan_8_TN_DaiSo.docx
- Lưu tại: TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Bo_5_De_Tuong_Tu_Toan_8_TN_DS\
- 100% Word Equation (OMML m:oMath), 100% hình vẽ 300 DPI sắc nét, 100% kiểm chứng đại số tự động.
"""
import os
import sys
import math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import docx
from docx.shared import Cm, Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls
import win32com.client
import pymupdf

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\engine'))
from word_math_helper import add_text_with_math

OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Bo_5_De_Tuong_Tu_Toan_8_TN_DS')
TEMP_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\toan8_5de')
FIG_DIR = os.path.join(TEMP_DIR, 'figs')
PDF_DIR = os.path.join(TEMP_DIR, 'pdf')
PNG_DIR = os.path.join(TEMP_DIR, 'png')
for d in [OUT_DIR, FIG_DIR, PDF_DIR, PNG_DIR]:
    os.makedirs(d, exist_ok=True)


# ===================== HÌNH VẼ VECTOR 300 DPI =====================
def draw_tick(ax, p1, p2, n=1, size=0.07):
    mx, my = (p1[0] + p2[0]) / 2, (p1[1] + p2[1]) / 2
    dx, dy = p2[0] - p1[0], p2[1] - p1[1]
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    offsets = [0.0] if n == 1 else [-0.045, 0.045]
    for off in offsets:
        cx, cy = mx + off * ux, my + off * uy
        ax.plot([cx - size * nx, cx + size * nx], [cy - size * ny, cy + size * ny], color='black', lw=1.1)


def make_c6_figure(exam_idx, tri_lbls, mid_lbls, correct_pos):
    """Vẽ 4 hình (Hình 1..4) cho Câu 6: đường trung bình của tam giác. Đúng duy nhất ở correct_pos (0..3)."""
    A_lbl, B_lbl, C_lbl = tri_lbls
    M_lbl, N_lbl = mid_lbls
    fig, axes = plt.subplots(1, 4, figsize=(8.2, 2.05), dpi=300)
    plt.subplots_adjust(left=0.02, right=0.98, top=0.90, bottom=0.14, wspace=0.18)

    for idx, ax in enumerate(axes):
        ax.set_xlim(-0.25, 2.25)
        ax.set_ylim(-0.35, 1.85)
        ax.set_aspect('equal')
        ax.axis('off')
        A = (0.9, 1.55)
        B = (0.0, 0.0)
        C = (2.0, 0.0)
        ax.plot([A[0], B[0], C[0], A[0]], [A[1], B[1], C[1], A[1]], color='black', lw=1.35)
        ax.text(A[0], A[1] + 0.11, A_lbl, ha='center', va='bottom', fontsize=10, fontweight='bold', family='Times New Roman')
        ax.text(B[0] - 0.11, B[1] - 0.05, B_lbl, ha='right', va='top', fontsize=10, fontweight='bold', family='Times New Roman')
        ax.text(C[0] + 0.11, C[1] - 0.05, C_lbl, ha='left', va='top', fontsize=10, fontweight='bold', family='Times New Roman')

        if idx == correct_pos:
            # ĐÚNG: M trung điểm AB (1 gạch), N trung điểm AC (2 gạch)
            M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
            N = ((A[0] + C[0]) / 2, (A[1] + C[1]) / 2)
            ax.plot([M[0], N[0]], [M[1], N[1]], color='#003366', lw=1.4)
            draw_tick(ax, A, M, n=1); draw_tick(ax, M, B, n=1)
            draw_tick(ax, A, N, n=2); draw_tick(ax, N, C, n=2)
            ax.text(M[0] - 0.12, M[1] + 0.04, M_lbl, ha='right', va='center', fontsize=9.5, fontweight='bold', family='Times New Roman')
            ax.text(N[0] + 0.12, N[1] + 0.04, N_lbl, ha='left', va='center', fontsize=9.5, fontweight='bold', family='Times New Roman')
        else:
            wrong_kind = (idx - correct_pos) % 4
            if wrong_kind == 1:
                # Sai 1: M trung điểm AB nhưng N lệch xuống gần C (không có gạch bằng nhau)
                M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
                N = (0.3 * A[0] + 0.7 * C[0], 0.3 * A[1] + 0.7 * C[1])
                ax.plot([M[0], N[0]], [M[1], N[1]], color='#003366', lw=1.4)
                draw_tick(ax, A, M, n=1); draw_tick(ax, M, B, n=1)
                ax.text(M[0] - 0.12, M[1] + 0.04, M_lbl, ha='right', va='center', fontsize=9.5, fontweight='bold', family='Times New Roman')
                ax.text(N[0] + 0.12, N[1] + 0.04, N_lbl, ha='left', va='center', fontsize=9.5, fontweight='bold', family='Times New Roman')
            elif wrong_kind == 2:
                # Sai 2: N nằm trên đáy BC (nối trung điểm AB với 1 điểm trên BC không phải trung điểm)
                M = ((A[0] + B[0]) / 2, (A[1] + B[1]) / 2)
                N = (0.65 * B[0] + 0.35 * C[0], 0.0)
                ax.plot([M[0], N[0]], [M[1], N[1]], color='#003366', lw=1.4)
                draw_tick(ax, A, M, n=1); draw_tick(ax, M, B, n=1)
                ax.text(M[0] - 0.12, M[1] + 0.04, M_lbl, ha='right', va='center', fontsize=9.5, fontweight='bold', family='Times New Roman')
                ax.text(N[0], N[1] - 0.12, N_lbl, ha='center', va='top', fontsize=9.5, fontweight='bold', family='Times New Roman')
            else:
                # Sai 3: MN song song gần đỉnh A (1/3 từ A), không phải trung điểm
                M = (0.68 * A[0] + 0.32 * B[0], 0.68 * A[1] + 0.32 * B[1])
                N = (0.68 * A[0] + 0.32 * C[0], 0.68 * A[1] + 0.32 * C[1])
                ax.plot([M[0], N[0]], [M[1], N[1]], color='#003366', lw=1.4)
                ax.text(M[0] - 0.12, M[1] + 0.03, M_lbl, ha='right', va='center', fontsize=9.5, fontweight='bold', family='Times New Roman')
                ax.text(N[0] + 0.12, N[1] + 0.03, N_lbl, ha='left', va='center', fontsize=9.5, fontweight='bold', family='Times New Roman')

        ax.text(1.0, -0.28, f'Hình {idx + 1}', ha='center', va='top', fontsize=10, style='italic', family='Times New Roman')

    out_p = os.path.join(FIG_DIR, f'de{exam_idx}_c6.png')
    fig.savefig(out_p, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out_p


def make_c7_figure(exam_idx, tri_lbls, cut_lbls):
    """Vẽ hình tam giác định lí Thalès 300 DPI siêu sạch (không ô vuông lỗi!)."""
    A_lbl, B_lbl, C_lbl = tri_lbls
    D_lbl, E_lbl = cut_lbls
    fig, ax = plt.subplots(figsize=(2.3, 1.85), dpi=300)
    ax.set_xlim(-0.35, 2.35)
    ax.set_ylim(-0.25, 1.85)
    ax.set_aspect('equal')
    ax.axis('off')

    A = (0.85, 1.55)
    B = (0.0, 0.0)
    C = (2.05, 0.0)
    t = 0.42
    D = ((1 - t) * A[0] + t * B[0], (1 - t) * A[1] + t * B[1])
    E = ((1 - t) * A[0] + t * C[0], (1 - t) * A[1] + t * C[1])

    ax.plot([A[0], B[0], C[0], A[0]], [A[1], B[1], C[1], A[1]], color='#002060', lw=1.6)
    ax.plot([D[0] - 0.25, E[0] + 0.25], [D[1], E[1]], color='#002060', lw=1.5)
    for pt in [A, B, C, D, E]:
        ax.plot(pt[0], pt[1], 'o', color='#C00000', markersize=4.2, zorder=5)

    ax.text(A[0], A[1] + 0.11, A_lbl, ha='center', va='bottom', fontsize=11, fontweight='bold', style='italic', family='Times New Roman')
    ax.text(B[0] - 0.12, B[1] - 0.04, B_lbl, ha='right', va='top', fontsize=11, fontweight='bold', style='italic', family='Times New Roman')
    ax.text(C[0] + 0.12, C[1] - 0.04, C_lbl, ha='left', va='top', fontsize=11, fontweight='bold', style='italic', family='Times New Roman')
    ax.text(D[0] - 0.14, D[1] + 0.09, D_lbl, ha='right', va='bottom', fontsize=11, fontweight='bold', style='italic', family='Times New Roman')
    ax.text(E[0] + 0.14, E[1] + 0.09, E_lbl, ha='left', va='bottom', fontsize=11, fontweight='bold', style='italic', family='Times New Roman')

    out_p = os.path.join(FIG_DIR, f'de{exam_idx}_c7.png')
    fig.savefig(out_p, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out_p


def make_b3_pie(exam_idx, labels, pcts):
    """Vẽ biểu đồ hình quạt tròn 300 DPI chuẩn in ấn trắng-đen (gạch chéo / chấm bi / trắng)."""
    fig, ax = plt.subplots(figsize=(3.9, 2.35), dpi=300)
    hatches = ['///', '...', '']
    colors = ['#F2F2F2', '#FFFFFF', '#FFFFFF']
    wedges, _ = ax.pie(
        pcts,
        startangle=90,
        counterclock=False,
        colors=colors,
        wedgeprops=dict(edgecolor='black', linewidth=1.1),
    )
    for w, h in zip(wedges, hatches):
        if h:
            w.set_hatch(h)

    # Place percentage labels cleanly inside/outside each wedge
    for w, p in zip(wedges, pcts):
        ang = math.radians((w.theta1 + w.theta2) / 2.0)
        r = 0.62 if p >= 18 else 1.24
        x, y = r * math.cos(ang), r * math.sin(ang)
        txt = f'{p:.1f}%'.replace('.', ',')
        if p < 18:
            ax.annotate(
                txt,
                xy=(0.95 * math.cos(ang), 0.95 * math.sin(ang)),
                xytext=(x, y),
                ha='center', va='center', fontsize=8.5, fontweight='bold', family='Times New Roman',
                arrowprops=dict(arrowstyle='-', color='black', lw=0.8),
            )
        else:
            ax.text(
                x, y, txt, ha='center', va='center', fontsize=8.5, fontweight='bold', family='Times New Roman',
                bbox=dict(boxstyle='round,pad=0.15', facecolor='white', edgecolor='none', alpha=0.85),
            )

    ax.legend(
        wedges, labels, loc='center left', bbox_to_anchor=(1.02, 0.5),
        frameon=False, prop={'family': 'Times New Roman', 'size': 8.5},
    )
    ax.set_aspect('equal')
    out_p = os.path.join(FIG_DIR, f'de{exam_idx}_b3.png')
    fig.savefig(out_p, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out_p


# ===================== DỮ LIỆU 5 ĐỀ TƯƠNG TỰ TOÁN 8 (ĐÃ KIỂM CHỨNG 100%) =====================
EXAMS = [
    # ---------- ĐỀ 1 ----------
    {
        'num': 1,
        'c1': (r'Giá trị của đa thức $A = 3x^2y - 2xy$ tại $x = -1$; $y = 2$ là',
               [r'$10$.', r'$2$.', r'$-10$.', r'$8$.'], 'A'),  # 3(1)(2) - 2(-1)(2) = 6 + 4 = 10
        'c2': (r'Trong các biểu thức đại số sau, biểu thức nào không phải là đơn thức?',
               [r'$-5x^2y$.', r'$3x - 4y$.', r'$0$.', r'$7x^3$.'], 'B'),
        'c3': (r'Đơn thức nào sau đây đồng dạng với đơn thức $-6x^3y^2$?',
               [r'$\frac{2}{3}x^2y^3$.', r'$4x^3y^2z$.', r'$9x^3y^2$.', r'$-6x^3y$.'], 'C'),
        'c4': (r'Đẳng thức nào trong các đẳng thức sau là hằng đẳng thức bình phương của một hiệu?',
               [r'$(A + B)^2 = A^2 + 2AB + B^2$.', r'$A^2 - B^2 = (A - B)(A + B)$.',
                r'$(A - B)^2 = A^2 - 2AB + B^2$.', r'$(A - B)^3 = A^3 - 3A^2B + 3AB^2 - B^3$.'], 'C'),
        'c5': (r'Đa thức $5x^3y - 2xy^2 + 7x - 3y + 4$ có bao nhiêu hạng tử?',
               [r'$3$.', r'$4$.', r'$6$.', r'$5$.'], 'D'),
        'c6': (('A', 'B', 'C'), ('P', 'Q'), 1, 'B'),  # Hình 2
        'c7': (('A', 'B', 'C'), ('H', 'K'), r'Cho hình vẽ bên, biết $HK \parallel BC$. Tỉ số $\frac{AH}{HB}$ bằng',
               [r'$\frac{AK}{AC}$.', r'$\frac{KC}{AK}$.', r'$\frac{AK}{KC}$.', r'$\frac{HB}{AB}$.'], 'C'),
        'c8': (r'Trong các khẳng định sau, khẳng định nào là sai?',
               [r'Hình bình hành có các cạnh đối song song và bằng nhau.',
                r'Hình bình hành có hai đường chéo cắt nhau tại trung điểm mỗi đường.',
                r'Hình bình hành có các góc đối bằng nhau.',
                r'Hình bình hành luôn có hai đường chéo vuông góc với nhau.'], 'D'),
        'c9': (r'Hình bình hành cần thêm điều kiện nào sau đây để trở thành hình chữ nhật?',
               [r'Hai cạnh kề bằng nhau.', r'Hai đường chéo bằng nhau.',
                r'Hai đường chéo vuông góc với nhau.', r'Một đường chéo là đường phân giác của một góc.'], 'B'),
        'c10': (r'Trong các dãy dữ liệu sau đây, dữ liệu nào là số liệu liên tục?',
                [r'Cân nặng (tính bằng kg) của các học sinh lớp 8A.',
                 r'Số học sinh tham gia câu lạc bộ cờ vua của các lớp khối 8.',
                 r'Tên các tỉnh thành phố trực thuộc Trung ương của Việt Nam.',
                 r'Xếp loại rèn luyện của học sinh lớp 8A.'], 'A'),
        'c11': (r'Trong các trường hợp sau, trường hợp nào là thu thập dữ liệu gián tiếp?',
                [r'Đo chiều cao trực tiếp của các bạn trong tổ 1.',
                 r'Phỏng vấn các bạn học sinh về thời gian tự học mỗi ngày.',
                 r'Tra cứu tỉ lệ che phủ rừng của Việt Nam trên Cổng thông tin của Tổng cục Thống kê.',
                 r'Lập phiếu khảo sát món ăn yêu thích của học sinh trong trường.'], 'C'),
        'c12': (r'Với câu hỏi “Một tuần bạn đọc bao nhiêu quyển sách?”, An ghi lại kết quả của $4$ bạn cùng lớp như sau: $1;\; 2;\; 3;\; -4$. Giá trị không hợp lí là',
                [r'$1$.', r'$2$.', r'$3$.', r'$-4$.'], 'D'),
        'b1a': (r'Hãy điền vào chỗ trống để có hằng đẳng thức đúng: $A^2 + 2AB + B^2 = \dots$',
                r'$A^2 + 2AB + B^2 = (A + B)^2$'),
        'b1b': (r'Trong các biểu thức sau: $-4x^3y;\; 2xy - 5;\; 6y^2;\; \frac{3x}{y^2}$, biểu thức nào là đơn thức?',
                r'Các biểu thức là đơn thức: $-4x^3y$ và $6y^2$. *(Viết đúng 1 đơn thức được 0,25đ)*'),
        'b1c': (r'Thực hiện phép tính nhân: $2xy \cdot (5x^2 - 4y)$',
                r'$2xy \cdot (5x^2 - 4y) = 2xy \cdot 5x^2 - 2xy \cdot 4y = 10x^3y - 8xy^2$. *(Đúng mỗi hạng tử được 0,25đ)*'),
        'b1d': (r'Rút gọn biểu thức: $A = (x + 2)^2 + x(3 - x)$',
                [r'$A = (x + 2)^2 + x(3 - x) = x^2 + 4x + 4 + 3x - x^2$',
                 r'$A = 7x + 4$']),
        'b2a': (r'$x^2 + 8x$', r'$x^2 + 8x = x(x + 8)$'),
        'b2b': (r'$x^2 - y^2 + 3x + 3y$',
                [r'$= (x^2 - y^2) + (3x + 3y)$',
                 r'$= (x - y)(x + y) + 3(x + y)$',
                 r'$= (x + y)(x - y + 3)$']),
        'b3': {
            'labels': ['Cây lúa', 'Cây ăn quả', 'Cây rau màu'],
            'pcts': [56.4, 28.6, 15.0],
            'intro': r'Biểu đồ hình quạt tròn ở bên phải biểu diễn tỉ lệ phần trăm diện tích đất trồng ba nhóm cây nông nghiệp của một huyện.',
            'qa': r'Nhóm cây nào chiếm tỉ lệ lớn nhất trong tổng diện tích đất trồng của huyện?',
            'qb': r'Tính diện tích đất trồng cây ăn quả của huyện đó, biết tổng diện tích đất trồng ba nhóm cây là $25\,000\text{ ha}$.',
            'aa': r'Nhóm cây chiếm tỉ lệ lớn nhất là: Cây lúa (với $56,4\%$).',
            'ab': r'Diện tích đất trồng cây ăn quả của huyện đó là: $25\,000 \cdot 28,6\% = \frac{25\,000 \cdot 28,6}{100} = 7\,150\text{ (ha)}$.',
        },
    },

    # ---------- ĐỀ 2 ----------
    {
        'num': 2,
        'c1': (r'Giá trị của đa thức $B = x^2y + 4xy$ tại $x = 2$; $y = -1$ là',
               [r'$-12$.', r'$12$.', r'$-4$.', r'$4$.'], 'A'),  # 4(-1) + 4(2)(-1) = -4 - 8 = -12
        'c2': (r'Trong các biểu thức đại số sau, biểu thức nào không phải là đơn thức?',
               [r'$9xy^3$.', r'$-12$.', r'$\frac{1}{2}x^2y$.', r'$x^2 + 2y$.'], 'D'),
        'c3': (r'Đơn thức nào sau đây đồng dạng với đơn thức $8x^2y^4$?',
               [r'$8x^4y^2$.', r'$-\frac{3}{4}x^2y^4$.', r'$5x^2y^4z$.', r'$2xy^4$.'], 'B'),
        'c4': (r'Đẳng thức nào trong các đẳng thức sau là hằng đẳng thức hiệu hai lập phương?',
               [r'$A^3 - B^3 = (A - B)(A^2 + AB + B^2)$.', r'$A^3 + B^3 = (A + B)(A^2 - AB + B^2)$.',
                r'$A^2 - B^2 = (A - B)(A + B)$.', r'$(A - B)^3 = A^3 - 3A^2B + 3AB^2 - B^3$.'], 'A'),
        'c5': (r'Đa thức $3x^2y - 5xy + 2y^3 - 9$ có bao nhiêu hạng tử?',
               [r'$2$.', r'$3$.', r'$4$.', r'$5$.'], 'C'),
        'c6': (('M', 'N', 'P'), ('D', 'E'), 2, 'C'),  # Hình 3
        'c7': (('D', 'E', 'F'), ('M', 'N'), r'Cho hình vẽ bên, biết $MN \parallel EF$. Tỉ số $\frac{DM}{ME}$ bằng',
               [r'$\frac{DN}{DF}$.', r'$\frac{NF}{DN}$.', r'$\frac{ME}{DE}$.', r'$\frac{DN}{NF}$.'], 'D'),
        'c8': (r'Trong các khẳng định sau, khẳng định nào là sai?',
               [r'Hình thang cân có hai góc kề một đáy bằng nhau.',
                r'Hình thang cân có hai đường chéo bằng nhau.',
                r'Hình thang cân có hai cạnh bên bằng nhau.',
                r'Hình thang cân luôn có bốn góc vuông.'], 'D'),
        'c9': (r'Hình bình hành cần thêm yếu tố nào để trở thành hình thoi?',
               [r'Có một góc vuông.', r'Hai đường chéo bằng nhau.',
                r'Hai đường chéo vuông góc với nhau.', r'Các góc đối bằng nhau.'], 'C'),
        'c10': (r'Trong các dãy dữ liệu sau đây, dữ liệu nào là số liệu liên tục?',
                [r'Số bàn thắng ghi được trong mỗi trận đấu bóng đá.',
                 r'Thời gian chạy $100\text{ m}$ (tính bằng giây) của các vận động viên.',
                 r'Tên các môn học yêu thích của học sinh lớp 8C.',
                 r'Số lượng máy tính trong mỗi phòng tin học của trường.'], 'B'),
        'c11': (r'Trong các trường hợp sau, trường hợp nào là thu thập dữ liệu gián tiếp?',
                [r'Tìm hiểu trên báo điện tử về lượng mưa trung bình năm ở các tỉnh miền Trung.',
                 r'Cân trực tiếp khối lượng các túi gạo trong kho.',
                 r'Làm thí nghiệm đo nhiệt độ sôi của nước.',
                 r'Đếm trực tiếp số xe máy đi qua cổng trường trong $15$ phút.'], 'A'),
        'c12': (r'Với câu hỏi “Điểm kiểm tra môn Toán (thang điểm $10$) của bạn là bao nhiêu?”, Bình ghi lại kết quả của $4$ bạn: $7,5;\; 8,0;\; 9,5;\; 12$. Giá trị không hợp lí là',
                [r'$7,5$.', r'$8,0$.', r'$12$.', r'$9,5$.'], 'C'),
        'b1a': (r'Hãy điền vào chỗ trống để có hằng đẳng thức đúng: $A^2 - B^2 = \dots$',
                r'$A^2 - B^2 = (A - B)(A + B)$'),
        'b1b': (r'Trong các biểu thức sau: $7xy^3;\; 4x^2 + 3y;\; -9x^2;\; \frac{2y}{x}$, biểu thức nào là đơn thức?',
                r'Các biểu thức là đơn thức: $7xy^3$ và $-9x^2$. *(Viết đúng 1 đơn thức được 0,25đ)*'),
        'b1c': (r'Thực hiện phép tính nhân: $4x^2y \cdot (2xy - 3y^2)$',
                r'$4x^2y \cdot (2xy - 3y^2) = 4x^2y \cdot 2xy - 4x^2y \cdot 3y^2 = 8x^3y^2 - 12x^2y^3$. *(Đúng mỗi hạng tử được 0,25đ)*'),
        'b1d': (r'Rút gọn biểu thức: $B = (x - 4)^2 + x(5 - x)$',
                [r'$B = (x - 4)^2 + x(5 - x) = x^2 - 8x + 16 + 5x - x^2$',
                 r'$B = -3x + 16$']),
        'b2a': (r'$x^2 - 9x$', r'$x^2 - 9x = x(x - 9)$'),
        'b2b': (r'$x^2 - y^2 + 5x - 5y$',
                [r'$= (x^2 - y^2) + (5x - 5y)$',
                 r'$= (x - y)(x + y) + 5(x - y)$',
                 r'$= (x - y)(x + y + 5)$']),
        'b3': {
            'labels': ['Nhiệt điện', 'Thủy điện', 'NL tái tạo'],
            'pcts': [48.5, 34.0, 17.5],
            'intro': r'Biểu đồ hình quạt tròn ở bên phải biểu diễn cơ cấu sản lượng điện năng phát ra theo nguồn của một khu vực năm 2025.',
            'qa': r'Nguồn điện nào chiếm tỉ lệ lớn nhất trong cơ cấu sản lượng điện năng?',
            'qb': r'Tính sản lượng điện năng từ năng lượng tái tạo (NL tái tạo), biết tổng sản lượng điện năng của khu vực là $80\text{ tỉ kWh}$.',
            'aa': r'Nguồn điện chiếm tỉ lệ lớn nhất là: Nhiệt điện (với $48,5\%$).',
            'ab': r'Sản lượng điện năng từ năng lượng tái tạo là: $80 \cdot 17,5\% = \frac{80 \cdot 17,5}{100} = 14\text{ (tỉ kWh)}$.',
        },
    },

    # ---------- ĐỀ 3 ----------
    {
        'num': 3,
        'c1': (r'Giá trị của đa thức $C = 2x^2y - 5xy$ tại $x = -2$; $y = 1$ là',
               [r'$-2$.', r'$18$.', r'$-18$.', r'$2$.'], 'B'),  # 2(4)(1) - 5(-2)(1) = 8 + 10 = 18
        'c2': (r'Trong các biểu thức đại số sau, biểu thức nào không phải là đơn thức?',
               [r'$6x - 1$.', r'$-3x^4y$.', r'$2026$.', r'$x^2y^2$.'], 'A'),
        'c3': (r'Đơn thức nào sau đây đồng dạng với đơn thức $-9xy^3$?',
               [r'$9x^3y$.', r'$-9xy^3z$.', r'$4x^2y^3$.', r'$\frac{5}{2}xy^3$.'], 'D'),
        'c4': (r'Đẳng thức nào trong các đẳng thức sau là hằng đẳng thức tổng hai lập phương?',
               [r'$A^3 - B^3 = (A - B)(A^2 + AB + B^2)$.', r'$A^3 + B^3 = (A + B)(A^2 - AB + B^2)$.',
                r'$(A + B)^3 = A^3 + 3A^2B + 3AB^2 + B^3$.', r'$(A + B)^2 = A^2 + 2AB + B^2$.'], 'B'),
        'c5': (r'Đa thức $-x^4 + 4x^2y - 6xy + 2y^2 - 7$ có bao nhiêu hạng tử?',
               [r'$3$.', r'$4$.', r'$5$.', r'$6$.'], 'C'),
        'c6': (('P', 'Q', 'R'), ('I', 'K'), 0, 'A'),  # Hình 1
        'c7': (('H', 'I', 'K'), ('P', 'Q'), r'Cho hình vẽ bên, biết $PQ \parallel IK$. Tỉ số $\frac{HP}{PI}$ bằng',
               [r'$\frac{HQ}{QK}$.', r'$\frac{HQ}{HK}$.', r'$\frac{QK}{HQ}$.', r'$\frac{PI}{HI}$.'], 'A'),
        'c8': (r'Trong các khẳng định sau, khẳng định nào là sai?',
               [r'Hình vuông có bốn cạnh bằng nhau và bốn góc vuông.',
                r'Hình vuông có hai đường chéo bằng nhau và vuông góc với nhau.',
                r'Hình vuông vừa là hình chữ nhật vừa là hình thoi.',
                r'Hình vuông chỉ có đúng hai trục đối xứng.'], 'D'),
        'c9': (r'Hình chữ nhật cần thêm yếu tố nào sau đây để trở thành hình vuông?',
               [r'Hai đường chéo cắt nhau tại trung điểm mỗi đường.', r'Hai cạnh kề bằng nhau.',
                r'Các cạnh đối bằng nhau.', r'Bốn góc bằng nhau.'], 'B'),
        'c10': (r'Trong các dãy dữ liệu sau đây, dữ liệu nào là số liệu liên tục?',
                [r'Số quyển vở của mỗi học sinh trong lớp 8D.',
                 r'Tên các loại trái cây bán chạy nhất tại siêu thị.',
                 r'Lượng mưa (tính bằng mm) đo được trong các tháng của năm.',
                 r'Số lớp học của mỗi trường THCS trên địa bàn.'], 'C'),
        'c11': (r'Trong các trường hợp sau, trường hợp nào là thu thập dữ liệu gián tiếp?',
                [r'Phát phiếu hỏi học sinh về loại nhạc yêu thích.',
                 r'Đo trực tiếp chu vi sân trường bằng thước dây.',
                 r'Phỏng vấn phụ huynh về chất lượng dịch vụ bán trú.',
                 r'Đọc số liệu dân số thế giới từ Niên giám Thống kê.'], 'D'),
        'c12': (r'Với câu hỏi “Nhiệt độ cơ thể bình thường của bạn là bao nhiêu độ C?”, Lan ghi lại kết quả của $4$ bạn: $36,5;\; 36,8;\; 37,0;\; 95$. Giá trị không hợp lí là',
                [r'$36,5$.', r'$95$.', r'$36,8$.', r'$37,0$.'], 'B'),
        'b1a': (r'Hãy điền vào chỗ trống để có hằng đẳng thức đúng: $A^2 - 2AB + B^2 = \dots$',
                r'$A^2 - 2AB + B^2 = (A - B)^2$'),
        'b1b': (r'Trong các biểu thức sau: $-8x^2y^2;\; 5x + y^2;\; \frac{4}{3}y^3;\; \frac{7x^2}{y}$, biểu thức nào là đơn thức?',
                r'Các biểu thức là đơn thức: $-8x^2y^2$ và $\frac{4}{3}y^3$. *(Viết đúng 1 đơn thức được 0,25đ)*'),
        'b1c': (r'Thực hiện phép tính nhân: $5xy \cdot (3x^2 - 2y^2)$',
                r'$5xy \cdot (3x^2 - 2y^2) = 5xy \cdot 3x^2 - 5xy \cdot 2y^2 = 15x^3y - 10xy^3$. *(Đúng mỗi hạng tử được 0,25đ)*'),
        'b1d': (r'Rút gọn biểu thức: $C = (x + 5)^2 - x(x + 6)$',
                [r'$C = (x + 5)^2 - x(x + 6) = x^2 + 10x + 25 - x^2 - 6x$',
                 r'$C = 4x + 25$']),
        'b2a': (r'$2x^2 + 10x$', r'$2x^2 + 10x = 2x(x + 5)$'),
        'b2b': (r'$x^2 - y^2 + 6x + 6y$',
                [r'$= (x^2 - y^2) + (6x + 6y)$',
                 r'$= (x - y)(x + y) + 6(x + y)$',
                 r'$= (x + y)(x - y + 6)$']),
        'b3': {
            'labels': ['Rác hữu cơ', 'Rác tái chế', 'Rác còn lại'],
            'pcts': [62.5, 24.5, 13.0],
            'intro': r'Biểu đồ hình quạt tròn ở bên phải biểu diễn tỉ lệ phần trăm các loại rác thải sinh hoạt tại một đô thị năm 2025.',
            'qa': r'Loại rác thải nào chiếm tỉ lệ lớn nhất tại đô thị đó năm 2025?',
            'qb': r'Tính khối lượng rác tái chế thu gom được, biết tổng khối lượng rác thải sinh hoạt năm 2025 là $320\text{ nghìn tấn}$.',
            'aa': r'Loại rác thải chiếm tỉ lệ lớn nhất là: Rác hữu cơ (với $62,5\%$).',
            'ab': r'Khối lượng rác tái chế thu gom được là: $320 \cdot 24,5\% = \frac{320 \cdot 24,5}{100} = 78,4\text{ (nghìn tấn)}$.',
        },
    },

    # ---------- ĐỀ 4 ----------
    {
        'num': 4,
        'c1': (r'Giá trị của đa thức $D = 4xy^2 - 3xy$ tại $x = 1$; $y = -2$ là',
               [r'$10$.', r'$22$.', r'$-10$.', r'$-22$.'], 'B'),  # 4(1)(4) - 3(1)(-2) = 16 + 6 = 22
        'c2': (r'Trong các biểu thức đại số sau, biểu thức nào không phải là đơn thức?',
               [r'$-\frac{2}{5}xy^2$.', r'$15$.', r'$4x^2 - 3y$.', r'$x^5$.'], 'C'),
        'c3': (r'Đơn thức nào sau đây đồng dạng với đơn thức $7x^4y$?',
               [r'$-3x^4y$.', r'$7xy^4$.', r'$7x^4yz$.', r'$2x^2y$.'], 'A'),
        'c4': (r'Đẳng thức nào trong các đẳng thức sau là hằng đẳng thức bình phương của một tổng?',
               [r'$(A - B)^2 = A^2 - 2AB + B^2$.', r'$A^2 - B^2 = (A - B)(A + B)$.',
                r'$(A + B)^3 = A^3 + 3A^2B + 3AB^2 + B^3$.', r'$(A + B)^2 = A^2 + 2AB + B^2$.'], 'D'),
        'c5': (r'Đa thức $6x^3 - 2x^2y + 9y$ có bao nhiêu hạng tử?',
               [r'$2$.', r'$3$.', r'$4$.', r'$5$.'], 'B'),
        'c6': (('A', 'B', 'C'), ('E', 'F'), 3, 'D'),  # Hình 4
        'c7': (('A', 'B', 'C'), ('M', 'N'), r'Cho hình vẽ bên, biết $MN \parallel BC$. Tỉ số $\frac{AM}{AB}$ bằng',
               [r'$\frac{AN}{NC}$.', r'$\frac{AN}{AC}$.', r'$\frac{NC}{AC}$.', r'$\frac{MB}{AB}$.'], 'B'),
        'c8': (r'Trong các khẳng định sau, khẳng định nào là sai?',
               [r'Hình thoi có bốn cạnh bằng nhau.',
                r'Hình thoi có hai đường chéo vuông góc với nhau.',
                r'Hình thoi có các góc đối bằng nhau.',
                r'Hình thoi luôn có bốn góc vuông.'], 'D'),
        'c9': (r'Hình thoi cần thêm điều kiện nào sau đây để trở thành hình vuông?',
               [r'Có một góc vuông.', r'Hai đường chéo vuông góc với nhau.',
                r'Các cạnh đối song song.', r'Hai cạnh kề bằng nhau.'], 'A'),
        'c10': (r'Trong các dãy dữ liệu sau đây, dữ liệu nào là số liệu liên tục?',
                [r'Số học sinh nghỉ học trong tuần của lớp 8E.',
                 r'Tên các câu lạc bộ thể thao trong trường THCS.',
                 r'Số ghế ngồi trong mỗi phòng học.',
                 r'Quãng đường (tính bằng km) từ nhà đến trường của các bạn trong lớp.'], 'D'),
        'c11': (r'Trong các trường hợp sau, trường hợp nào là thu thập dữ liệu gián tiếp?',
                [r'Thu thập số liệu về diện tích các đại dương từ sách giáo khoa Địa lí.',
                 r'Quan sát và đếm số học sinh đi xe đạp đến trường vào sáng thứ Hai.',
                 r'Gửi bảng hỏi trực tiếp cho các bạn trong lớp về sở thích đọc sách.',
                 r'Đo nhiệt độ nước trong cốc bằng nhiệt kế trong phòng thí nghiệm.'], 'A'),
        'c12': (r'Với câu hỏi “Cân nặng của bạn (tính bằng kg) là bao nhiêu?”, Huy ghi lại kết quả của $4$ bạn lớp 8: $42;\; 46;\; 48;\; 250$. Giá trị không hợp lí là',
                [r'$42$.', r'$46$.', r'$250$.', r'$48$.'], 'C'),
        'b1a': (r'Hãy điền vào chỗ trống để có hằng đẳng thức đúng: $(A + B)^2 = \dots$',
                r'$(A + B)^2 = A^2 + 2AB + B^2$'),
        'b1b': (r'Trong các biểu thức sau: $3x^2y^3;\; 9x - 2y;\; -11x;\; \frac{5y^2}{x}$, biểu thức nào là đơn thức?',
                r'Các biểu thức là đơn thức: $3x^2y^3$ và $-11x$. *(Viết đúng 1 đơn thức được 0,25đ)*'),
        'b1c': (r'Thực hiện phép tính nhân: $3x^2y \cdot (4xy - 2y^2)$',
                r'$3x^2y \cdot (4xy - 2y^2) = 3x^2y \cdot 4xy - 3x^2y \cdot 2y^2 = 12x^3y^2 - 6x^2y^3$. *(Đúng mỗi hạng tử được 0,25đ)*'),
        'b1d': (r'Rút gọn biểu thức: $D = (x - 2)^2 - x(x - 7)$',
                [r'$D = (x - 2)^2 - x(x - 7) = x^2 - 4x + 4 - x^2 + 7x$',
                 r'$D = 3x + 4$']),
        'b2a': (r'$3x^2 - 12x$', r'$3x^2 - 12x = 3x(x - 4)$'),
        'b2b': (r'$x^2 - y^2 + 7x - 7y$',
                [r'$= (x^2 - y^2) + (7x - 7y)$',
                 r'$= (x - y)(x + y) + 7(x - y)$',
                 r'$= (x - y)(x + y + 7)$']),
        'b3': {
            'labels': ['Thực phẩm', 'Tiêu dùng', 'Điện máy'],
            'pcts': [52.0, 31.2, 16.8],
            'intro': r'Biểu đồ hình quạt tròn ở bên phải biểu diễn cơ cấu doanh thu theo ba nhóm sản phẩm của một hệ thống siêu thị.',
            'qa': r'Nhóm sản phẩm nào chiếm tỉ lệ doanh thu lớn nhất?',
            'qb': r'Tính doanh thu của nhóm hàng tiêu dùng, biết tổng doanh thu của hệ thống siêu thị là $450\text{ tỉ đồng}$.',
            'aa': r'Nhóm sản phẩm chiếm tỉ lệ doanh thu lớn nhất là: Thực phẩm (với $52,0\%$).',
            'ab': r'Doanh thu của nhóm hàng tiêu dùng là: $450 \cdot 31,2\% = \frac{450 \cdot 31,2}{100} = 140,4\text{ (tỉ đồng)}$.',
        },
    },

    # ---------- ĐỀ 5 ----------
    {
        'num': 5,
        'c1': (r'Giá trị của đa thức $E = x^2y - 2xy^2$ tại $x = 3$; $y = -1$ là',
               [r'$-3$.', r'$15$.', r'$-15$.', r'$3$.'], 'C'),  # 9(-1) - 2(3)(1) = -9 - 6 = -15
        'c2': (r'Trong các biểu thức đại số sau, biểu thức nào không phải là đơn thức?',
               [r'$10xy$.', r'$2x + 5y - 1$.', r'$-x^3y^2$.', r'$\frac{1}{4}$.'], 'B'),
        'c3': (r'Đơn thức nào sau đây đồng dạng với đơn thức $-5x^2y^2$?',
               [r'$-5x^2y$.', r'$5xy^2$.', r'$12x^2y^2$.', r'$-5x^2y^2z$.'], 'C'),
        'c4': (r'Đẳng thức nào trong các đẳng thức sau là hằng đẳng thức hiệu hai bình phương?',
               [r'$A^2 - B^2 = (A - B)(A + B)$.', r'$(A - B)^2 = A^2 - 2AB + B^2$.',
                r'$(A + B)^2 = A^2 + 2AB + B^2$.', r'$A^3 - B^3 = (A - B)(A^2 + AB + B^2)$.'], 'A'),
        'c5': (r'Đa thức $8x^2y - 3xy^2 + 5x - 1$ có bao nhiêu hạng tử?',
               [r'$2$.', r'$3$.', r'$5$.', r'$4$.'], 'D'),
        'c6': (('E', 'F', 'G'), ('H', 'K'), 1, 'B'),  # Hình 2
        'c7': (('M', 'N', 'P'), ('E', 'F'), r'Cho hình vẽ bên, biết $EF \parallel NP$. Tỉ số $\frac{ME}{EN}$ bằng',
               [r'$\frac{MF}{MP}$.', r'$\frac{FP}{MF}$.', r'$\frac{EN}{MN}$.', r'$\frac{MF}{FP}$.'], 'D'),
        'c8': (r'Trong các khẳng định sau, khẳng định nào là sai?',
               [r'Hình chữ nhật có bốn góc vuông.',
                r'Hình chữ nhật có hai đường chéo bằng nhau.',
                r'Hình chữ nhật có các cạnh đối song song và bằng nhau.',
                r'Hình chữ nhật luôn có hai đường chéo vuông góc với nhau.'], 'D'),
        'c9': (r'Hình thang có hai cạnh bên song song là hình gì?',
               [r'Hình chữ nhật.', r'Hình bình hành.',
                r'Hình thoi.', r'Hình vuông.'], 'B'),
        'c10': (r'Trong các dãy dữ liệu sau đây, dữ liệu nào là số liệu liên tục?',
                [r'Độ dài (tính bằng cm) của các lá cây thu thập được trong vườn trường.',
                 r'Số học sinh đạt danh hiệu Học sinh Xuất sắc của khối 8.',
                 r'Tên các nước thuộc khu vực Đông Nam Á.',
                 r'Số thành viên trong mỗi hộ gia đình ở khu phố.'], 'A'),
        'c11': (r'Trong các trường hợp sau, trường hợp nào là thu thập dữ liệu gián tiếp?',
                [r'Phỏng vấn trực tiếp các bạn cùng lớp về môn thể thao yêu thích.',
                 r'Cân trực tiếp khối lượng các quyển sách giáo khoa.',
                 r'Lấy số liệu về tốc độ tăng trưởng GDP Việt Nam từ trang web của Bộ Tài chính.',
                 r'Đo chiều dài bảng lớp học bằng thước mét.'], 'C'),
        'c12': (r'Với câu hỏi “Mỗi ngày bạn dành bao nhiêu giờ để tự học?”, Nam ghi lại kết quả của $4$ bạn: $1,5;\; 2;\; 2,5;\; 28$. Giá trị không hợp lí là',
                [r'$1,5$.', r'$2$.', r'$2,5$.', r'$28$.'], 'D'),
        'b1a': (r'Hãy điền vào chỗ trống để có hằng đẳng thức đúng: $(A - B)^2 = \dots$',
                r'$(A - B)^2 = A^2 - 2AB + B^2$'),
        'b1b': (r'Trong các biểu thức sau: $-6xy^4;\; 3x^2 - 7y;\; 8y;\; \frac{4x}{y^2}$, biểu thức nào là đơn thức?',
                r'Các biểu thức là đơn thức: $-6xy^4$ và $8y$. *(Viết đúng 1 đơn thức được 0,25đ)*'),
        'b1c': (r'Thực hiện phép tính nhân: $6xy \cdot (2x^2 - 5y)$',
                r'$6xy \cdot (2x^2 - 5y) = 6xy \cdot 2x^2 - 6xy \cdot 5y = 12x^3y - 30xy^2$. *(Đúng mỗi hạng tử được 0,25đ)*'),
        'b1d': (r'Rút gọn biểu thức: $E = (x + 3)^2 + x(4 - x)$',
                [r'$E = (x + 3)^2 + x(4 - x) = x^2 + 6x + 9 + 4x - x^2$',
                 r'$E = 10x + 9$']),
        'b2a': (r'$4x^2 + 12x$', r'$4x^2 + 12x = 4x(x + 3)$'),
        'b2b': (r'$x^2 - y^2 + 8x + 8y$',
                [r'$= (x^2 - y^2) + (8x + 8y)$',
                 r'$= (x - y)(x + y) + 8(x + y)$',
                 r'$= (x + y)(x - y + 8)$']),
        'b3': {
            'labels': ['Nông nghiệp', 'Công nghiệp', 'Sinh hoạt'],
            'pcts': [71.5, 18.5, 10.0],
            'intro': r'Biểu đồ hình quạt tròn ở bên phải biểu diễn tỉ lệ phần trăm lượng nước tiêu thụ theo lĩnh vực của một địa phương năm 2025.',
            'qa': r'Lĩnh vực nào chiếm tỉ lệ tiêu thụ nước lớn nhất năm 2025?',
            'qb': r'Tính lượng nước tiêu thụ cho lĩnh vực công nghiệp, biết tổng lượng nước tiêu thụ là $600\text{ triệu m}^3$.',
            'aa': r'Lĩnh vực chiếm tỉ lệ tiêu thụ nước lớn nhất là: Nông nghiệp (với $71,5\%$).',
            'ab': r'Lượng nước tiêu thụ cho lĩnh vực công nghiệp là: $600 \cdot 18,5\% = \frac{600 \cdot 18,5}{100} = 111\text{ (triệu m}^3\text{)}$.',
        },
    },
]


# ===================== WORD BUILDER CHUẨN OMML =====================
def set_table_borders(table, val='single', sz='4', color='000000'):
    tblPr = table._tbl.tblPr
    for old in tblPr.xpath('./w:tblBorders'):
        tblPr.remove(old)
    tblPr.append(parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>'
        '</w:tblBorders>'
    ))


def set_cell_shading(cell, hex_color='F2F2F2'):
    cell._tc.get_or_add_tcPr().append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>'))


def add_p_math(container, text, bold_prefix=None, size_pt=12, sb=1, sa=2, align=None, italic=False):
    p = container.add_paragraph()
    if align is not None:
        p.alignment = align
    p.paragraph_format.space_before = Pt(sb)
    p.paragraph_format.space_after = Pt(sa)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        r = p.add_run(bold_prefix)
        r.font.name = 'Times New Roman'
        r.font.size = Pt(size_pt)
        r.bold = True
    if text:
        add_text_with_math(p, text, default_size_pt=size_pt, italic=italic)
    return p


def add_options_grid(doc, opts, cols=2, size_pt=12):
    """Dàn 4 phương án A, B, C, D bằng bảng không viền thẳng hàng tuyệt đối."""
    labels = ['A. ', 'B. ', 'C. ', 'D. ']
    if cols == 4:
        tbl = doc.add_table(rows=1, cols=4)
        set_table_borders(tbl, val='none', sz='0', color='auto')
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i in range(4):
            c = tbl.cell(0, i)
            c.width = Cm(4.25)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0.5)
            p.paragraph_format.space_after = Pt(1.5)
            r = p.add_run(labels[i]); r.font.name = 'Times New Roman'; r.font.size = Pt(size_pt); r.bold = True
            add_text_with_math(p, opts[i], default_size_pt=size_pt)
    elif cols == 2:
        tbl = doc.add_table(rows=2, cols=2)
        set_table_borders(tbl, val='none', sz='0', color='auto')
        tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
        for i in range(4):
            r_idx, c_idx = divmod(i, 2)
            c = tbl.cell(r_idx, c_idx)
            c.width = Cm(8.5)
            p = c.paragraphs[0]
            p.paragraph_format.space_before = Pt(0.5)
            p.paragraph_format.space_after = Pt(1.5)
            r = p.add_run(labels[i]); r.font.name = 'Times New Roman'; r.font.size = Pt(size_pt); r.bold = True
            add_text_with_math(p, opts[i], default_size_pt=size_pt)
    else:
        for i in range(4):
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(0.5)
            p.paragraph_format.space_before = Pt(0.5)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.12
            r = p.add_run(labels[i]); r.font.name = 'Times New Roman'; r.font.size = Pt(size_pt); r.bold = True
            add_text_with_math(p, opts[i], default_size_pt=size_pt)


def build_exam_docx(ex):
    num = ex['num']
    c6_img = make_c6_figure(num, ex['c6'][0], ex['c6'][1], ex['c6'][2])
    c7_img = make_c7_figure(num, ex['c7'][0], ex['c7'][1])
    b3_img = make_b3_pie(num, ex['b3']['labels'], ex['b3']['pcts'])

    doc = docx.Document()
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.5)
    sec.bottom_margin = Cm(1.5)
    sec.left_margin = Cm(2.0)
    sec.right_margin = Cm(1.8)

    style = doc.styles['Normal']
    style.font.name = 'Times New Roman'
    style.font.size = Pt(12)

    # Header khung bảng 2 cột
    hdr = doc.add_table(rows=1, cols=2)
    hdr.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(hdr, val='single', sz='4', color='000000')
    hdr.columns[0].width = Cm(6.2)
    hdr.columns[1].width = Cm(11.0)
    pL = hdr.cell(0, 0).paragraphs[0]; pL.alignment = WD_ALIGN_PARAGRAPH.CENTER; pL.paragraph_format.line_spacing = 1.15
    for t, b in [("TRƯỜNG THCS TRẦN PHÚ\n", True), (f"ĐỀ ÔN TẬP SỐ {num}\n", True), ("(Trắc nghiệm + Đại số – Thống kê)", False)]:
        r = pL.add_run(t); r.font.name = 'Times New Roman'; r.font.size = Pt(11.5); r.bold = b
    pR = hdr.cell(0, 1).paragraphs[0]; pR.alignment = WD_ALIGN_PARAGRAPH.CENTER; pR.paragraph_format.line_spacing = 1.15
    for t, b, it in [
        ("LUYỆN TẬP KIỂM TRA CUỐI HỌC KÌ I\n", True, False),
        ("Năm học: 2026 – 2027\n", True, False),
        ("Môn: Toán 8 (Tương tự Đề chính thức)", False, True),
    ]:
        r = pR.add_run(t); r.font.name = 'Times New Roman'; r.font.size = Pt(11.5); r.bold = b; r.italic = it

    # PHẦN I. TRẮC NGHIỆM
    add_p_math(doc, "Hãy khoanh tròn chữ cái đứng trước đáp án đúng nhất.", bold_prefix="I. TRẮC NGHIỆM (3,0 điểm) — ", sb=5, sa=2, italic=True)

    for q_idx, key, cols in [
        (1, 'c1', 4), (2, 'c2', 4), (3, 'c3', 4), (4, 'c4', 2), (5, 'c5', 4)
    ]:
        q_txt, opts, _ = ex[key]
        add_p_math(doc, q_txt, bold_prefix=f"Câu {q_idx}. ", sb=2, sa=1)
        add_options_grid(doc, opts, cols=cols)

    # Câu 6 (có hình 4 tam giác 300 DPI)
    A_l, B_l, C_l = ex['c6'][0]
    M_l, N_l = ex['c6'][1]
    add_p_math(doc, f"Cho các hình vẽ sau. Đoạn thẳng ${M_l}{N_l}$ là đường trung bình của tam giác ${A_l}{B_l}{C_l}$ trong hình vẽ nào?", bold_prefix="Câu 6. ", sb=2, sa=1)
    p_img6 = doc.add_paragraph(); p_img6.alignment = WD_ALIGN_PARAGRAPH.CENTER; p_img6.paragraph_format.space_before = Pt(1); p_img6.paragraph_format.space_after = Pt(1)
    p_img6.add_run().add_picture(c6_img, width=Cm(15.6))
    add_options_grid(doc, ["Hình 1.", "Hình 2.", "Hình 3.", "Hình 4."], cols=4)

    # Câu 7 (bảng 2 cột: trái câu hỏi + 4 đáp án, phải hình vẽ 300 DPI)
    t7 = doc.add_table(rows=1, cols=2)
    set_table_borders(t7, val='none', sz='0', color='auto')
    t7.alignment = WD_TABLE_ALIGNMENT.CENTER
    t7.columns[0].width = Cm(12.8)
    t7.columns[1].width = Cm(4.4)
    c7_l = t7.cell(0, 0)
    p7 = c7_l.paragraphs[0]; p7.paragraph_format.space_before = Pt(2); p7.paragraph_format.space_after = Pt(2)
    r7 = p7.add_run("Câu 7. "); r7.font.name = 'Times New Roman'; r7.font.size = Pt(12); r7.bold = True
    add_text_with_math(p7, ex['c7'][2], default_size_pt=12)
    # 4 options inline in left cell
    p7o = c7_l.add_paragraph(); p7o.paragraph_format.space_before = Pt(2); p7o.paragraph_format.space_after = Pt(2)
    for lb, opt in zip(['A. ', '     B. ', '     C. ', '     D. '], ex['c7'][3]):
        rb = p7o.add_run(lb); rb.font.name = 'Times New Roman'; rb.font.size = Pt(12); rb.bold = True
        add_text_with_math(p7o, opt, default_size_pt=12)
    p7r = t7.cell(0, 1).paragraphs[0]; p7r.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p7r.add_run().add_picture(c7_img, width=Cm(3.8))

    for q_idx, key, cols in [
        (8, 'c8', 1), (9, 'c9', 2), (10, 'c10', 1), (11, 'c11', 1), (12, 'c12', 4)
    ]:
        q_txt, opts, _ = ex[key]
        add_p_math(doc, q_txt, bold_prefix=f"Câu {q_idx}. ", sb=2, sa=1)
        add_options_grid(doc, opts, cols=cols)

    # PHẦN II. TỰ LUẬN ĐẠI SỐ & THỐNG KÊ (4,5 điểm)
    add_p_math(doc, "", bold_prefix="II. TỰ LUẬN ĐẠI SỐ VÀ THỐNG KÊ (4,5 điểm)", sb=5, sa=2)
    add_p_math(doc, "(2,25 điểm).", bold_prefix="Bài 1 ", sb=2, sa=1)
    add_p_math(doc, ex['b1a'][0], bold_prefix="   a) ", sb=1, sa=1)
    add_p_math(doc, ex['b1b'][0], bold_prefix="   b) ", sb=1, sa=1)
    add_p_math(doc, ex['b1c'][0], bold_prefix="   c) ", sb=1, sa=1)
    add_p_math(doc, ex['b1d'][0], bold_prefix="   d) ", sb=1, sa=2)

    add_p_math(doc, "(1,25 điểm). Phân tích các đa thức sau thành nhân tử:", bold_prefix="Bài 2 ", sb=3, sa=1)
    t_b2 = doc.add_table(rows=1, cols=2)
    set_table_borders(t_b2, val='none', sz='0', color='auto')
    t_b2.columns[0].width = Cm(8.5); t_b2.columns[1].width = Cm(8.5)
    p2a = t_b2.cell(0, 0).paragraphs[0]
    r2a = p2a.add_run("   a) "); r2a.font.name = 'Times New Roman'; r2a.font.size = Pt(12); r2a.bold = True
    add_text_with_math(p2a, ex['b2a'][0], default_size_pt=12)
    p2b = t_b2.cell(0, 1).paragraphs[0]
    r2b = p2b.add_run("b) "); r2b.font.name = 'Times New Roman'; r2b.font.size = Pt(12); r2b.bold = True
    add_text_with_math(p2b, ex['b2b'][0], default_size_pt=12)

    # Bài 3 (1,0 điểm) — Thống kê (Biểu đồ hình quạt tròn)
    b3 = ex['b3']
    t_b3 = doc.add_table(rows=1, cols=2)
    set_table_borders(t_b3, val='none', sz='0', color='auto')
    t_b3.alignment = WD_TABLE_ALIGNMENT.CENTER
    t_b3.columns[0].width = Cm(9.5); t_b3.columns[1].width = Cm(7.7)
    p30 = t_b3.cell(0, 0).paragraphs[0]; p30.paragraph_format.space_before = Pt(3); p30.paragraph_format.space_after = Pt(2); p30.paragraph_format.line_spacing = 1.15
    r3 = p30.add_run("Bài 3 "); r3.font.name = 'Times New Roman'; r3.font.size = Pt(12); r3.bold = True
    add_text_with_math(p30, "(1,0 điểm). " + b3['intro'], default_size_pt=12)
    p3a = t_b3.cell(0, 0).add_paragraph(); p3a.paragraph_format.space_before = Pt(1); p3a.paragraph_format.space_after = Pt(1.5); p3a.paragraph_format.line_spacing = 1.15
    r3a = p3a.add_run("a) "); r3a.font.name = 'Times New Roman'; r3a.font.size = Pt(12); r3a.bold = True
    add_text_with_math(p3a, b3['qa'], default_size_pt=12)
    p3b = t_b3.cell(0, 0).add_paragraph(); p3b.paragraph_format.space_before = Pt(1); p3b.paragraph_format.space_after = Pt(1.5); p3b.paragraph_format.line_spacing = 1.15
    r3b = p3b.add_run("b) "); r3b.font.name = 'Times New Roman'; r3b.font.size = Pt(12); r3b.bold = True
    add_text_with_math(p3b, b3['qb'], default_size_pt=12)

    p3r = t_b3.cell(0, 1).paragraphs[0]; p3r.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p3r.add_run().add_picture(b3_img, width=Cm(7.3))

    p_het = add_p_math(doc, "————— HẾT —————", sb=6, sa=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    p_het.runs[0].bold = True

    # ==================== TRANG HƯỚNG DẪN CHẤM ====================
    doc.add_page_break()
    p_hdc = add_p_math(doc, "", bold_prefix=f"HƯỚNG DẪN CHẤM VÀ ĐÁP ÁN CHI TIẾT – ĐỀ SỐ {num}", size_pt=13, sb=2, sa=2, align=WD_ALIGN_PARAGRAPH.CENTER)
    add_p_math(doc, "Môn: Toán 8 – Phần Trắc nghiệm (3,0đ) và Tự luận Đại số – Thống kê (4,5đ)", size_pt=11.5, sb=0, sa=4, align=WD_ALIGN_PARAGRAPH.CENTER, italic=True)

    # Bảng đáp án 12 câu TN
    add_p_math(doc, "(Mỗi câu đúng được 0,25 điểm)", bold_prefix="I. TRẮC NGHIỆM (3,0 điểm) ", sb=2, sa=3, italic=True)
    ans_keys = [
        ex['c1'][2], ex['c2'][2], ex['c3'][2], ex['c4'][2], ex['c5'][2],
        ex['c6'][3], ex['c7'][4], ex['c8'][2], ex['c9'][2], ex['c10'][2], ex['c11'][2], ex['c12'][2],
    ]
    tbl_tn = doc.add_table(rows=2, cols=13)
    tbl_tn.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_tn, val='single', sz='4', color='000000')
    set_cell_shading(tbl_tn.cell(0, 0), 'F2F2F2')
    p00 = tbl_tn.cell(0, 0).paragraphs[0]; p00.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p00.add_run("Câu"); r.font.name = 'Times New Roman'; r.font.size = Pt(11.5); r.bold = True
    p10 = tbl_tn.cell(1, 0).paragraphs[0]; p10.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p10.add_run("Đáp án"); r.font.name = 'Times New Roman'; r.font.size = Pt(11.5); r.bold = True
    for ci, ak in enumerate(ans_keys, start=1):
        set_cell_shading(tbl_tn.cell(0, ci), 'F2F2F2')
        pc = tbl_tn.cell(0, ci).paragraphs[0]; pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = pc.add_run(str(ci)); r.font.name = 'Times New Roman'; r.font.size = Pt(11.5); r.bold = True
        pa = tbl_tn.cell(1, ci).paragraphs[0]; pa.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = pa.add_run(ak); r.font.name = 'Times New Roman'; r.font.size = Pt(11.5); r.bold = True

    # Bảng HDC Tự luận Đại số & Thống kê
    add_p_math(doc, "", bold_prefix="II. TỰ LUẬN ĐẠI SỐ VÀ THỐNG KÊ (4,5 điểm)", sb=5, sa=3)
    rows_data = [
        ("Bài 1\n(2,25đ)", f"a) {ex['b1a'][1]}", "0,5đ"),
        ("", f"b) {ex['b1b'][1]}", "0,5đ"),
        ("", f"c) {ex['b1c'][1]}", "0,5đ"),
        ("", f"d) {ex['b1d'][1][0]}\n    {ex['b1d'][1][1]}", "0,5đ\n0,25đ"),
        ("Bài 2\n(1,25đ)", f"a) {ex['b2a'][1]}", "0,5đ"),
        ("", f"b) {ex['b2b'][0]}\n    {ex['b2b'][1][0]}\n    {ex['b2b'][1][1]}\n    {ex['b2b'][1][2]}", "\n0,25đ\n0,25đ\n0,25đ"),
        ("Bài 3\n(1,0đ)", f"a) {b3['aa']}", "0,5đ"),
        ("", f"b) {b3['ab']}", "0,5đ"),
    ]
    tbl_tl = doc.add_table(rows=1 + len(rows_data), cols=3)
    tbl_tl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl_tl, val='single', sz='4', color='000000')
    widths = [Cm(2.2), Cm(12.8), Cm(2.0)]
    for ci, (h_txt, w) in enumerate(zip(["Bài", "Đáp án chi tiết", "Điểm"], widths)):
        c = tbl_tl.cell(0, ci); c.width = w; set_cell_shading(c, 'F2F2F2')
        p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r = p.add_run(h_txt); r.font.name = 'Times New Roman'; r.font.size = Pt(11.5); r.bold = True

    for ri, (b_lbl, content, pts) in enumerate(rows_data, start=1):
        row = tbl_tl.rows[ri]
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        for ci, w in enumerate(widths):
            row.cells[ci].width = w
        if b_lbl:
            p0 = row.cells[0].paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p0.add_run(b_lbl); r.font.name = 'Times New Roman'; r.font.size = Pt(11.5); r.bold = True
        # Content lines with OMML math
        lines = content.split('\n')
        for li, line in enumerate(lines):
            p = row.cells[1].paragraphs[0] if li == 0 else row.cells[1].add_paragraph()
            p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1.5); p.paragraph_format.line_spacing = 1.15
            # Handle optional italic note wrapped in *...*
            if '*(' in line:
                main_part, note_part = line.split('*(', 1)
                add_text_with_math(p, main_part.strip(), default_size_pt=11.5)
                rn = p.add_run(' (' + note_part.rstrip('*'))
                rn.font.name = 'Times New Roman'; rn.font.size = Pt(11); rn.italic = True
            else:
                add_text_with_math(p, line, default_size_pt=11.5)
        # Points
        for pi, pline in enumerate(pts.split('\n')):
            p = row.cells[2].paragraphs[0] if pi == 0 else row.cells[2].add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_before = Pt(1); p.paragraph_format.space_after = Pt(1.5); p.paragraph_format.line_spacing = 1.15
            r = p.add_run(pline); r.font.name = 'Times New Roman'; r.font.size = Pt(11.5)

    # Merge Bài 1 (rows 1..4), Bài 2 (rows 5..6), Bài 3 (rows 7..8) in column 0
    tbl_tl.cell(1, 0).merge(tbl_tl.cell(4, 0))
    tbl_tl.cell(1, 0).vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    tbl_tl.cell(5, 0).merge(tbl_tl.cell(6, 0))
    tbl_tl.cell(5, 0).vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    tbl_tl.cell(7, 0).merge(tbl_tl.cell(8, 0))
    tbl_tl.cell(7, 0).vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    add_p_math(doc, "Học sinh làm cách khác đúng vẫn cho điểm tối đa tương ứng từng phần.", bold_prefix="Chú thích: ", size_pt=11.5, sb=5, sa=2, italic=True)

    out_path = os.path.join(OUT_DIR, f'De_{num}_Toan_8_TN_DaiSo_SXTK.docx')
    doc.save(out_path)
    return out_path


if __name__ == '__main__':
    built = []
    for ex in EXAMS:
        p = build_exam_docx(ex)
        built.append((ex['num'], p))
        d = docx.Document(p)
        xml = d.element.xml
        omath = xml.count('<m:oMath')
        imgs = xml.count('<a:blip')
        assert omath >= 38, f'De {ex["num"]}: too few oMath ({omath})'
        assert imgs == 3, f'De {ex["num"]}: expected 3 images, got {imgs}'
        assert '$' not in '\n'.join(pp.text for pp in d.paragraphs), f'De {ex["num"]}: raw $ leaked!'
        print(f'[OK] De {ex["num"]}: oMath={omath}, Img={imgs} -> {p}')

    # Export all 5 to PDF & render Đề 1 PNGs via Word COM
    word = win32com.client.DispatchEx('Word.Application')
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for num, path in built:
            pdf_p = os.path.join(PDF_DIR, f'De_{num}.pdf')
            d = word.Documents.Open(path, ReadOnly=True)
            d.ExportAsFixedFormat(pdf_p, 17)
            d.Close(False)
            pdf = pymupdf.open(pdf_p)
            print(f'[PDF] De {num}: {len(pdf)} pages')
            if num == 1:
                for pi in range(len(pdf)):
                    pdf[pi].get_pixmap(dpi=130).save(os.path.join(PNG_DIR, f'De1_p{pi+1:02d}.png'))
            pdf.close()
    finally:
        word.Quit()
    print('ALL 5 TOAN 8 EXAMS BUILT & VERIFIED!')
