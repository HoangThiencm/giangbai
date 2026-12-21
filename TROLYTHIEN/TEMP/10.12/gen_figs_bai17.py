# -*- coding: utf-8 -*-
import os, math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Arc
import fitz  # pymupdf

OUT_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\10.12\figs_bai17')
os.makedirs(OUT_DIR, exist_ok=True)
PDF_PATH = os.path.abspath(r'TROLYTHIEN\1_SOAN_KHBD\Dau_vao\10.12\Toan9_Chuong_5_Bai_17_Vi_tri_tuong_doi_cua_hai_duong_tron_Trang_104-107.pdf')

NAVY = '#1B365D'
BLUE = '#1F618D'
RED  = '#C0392B'
TEAL = '#117A65'
GOLD = '#D48806'
GRAY = '#5D6D7E'

plt.rcParams['font.family'] = 'DejaVu Serif'
plt.rcParams['mathtext.fontset'] = 'cm'

def save_fig(fig, name):
    path = os.path.join(OUT_DIR, name)
    fig.savefig(path, dpi=300, bbox_inches='tight', facecolor='white', pad_inches=0.08)
    plt.close(fig)
    print("Saved:", path)

def setup_ax(ax, xlim, ylim):
    ax.set_xlim(xlim)
    ax.set_ylim(ylim)
    ax.set_aspect('equal')
    ax.axis('off')

# ------------------------------------------------------------------
# 1 & 8: Crop H.5.30 (Nguyet thuc) and H.5.37 (May tre dan) from PDF
# ------------------------------------------------------------------
def crop_pdf_images():
    doc = fitz.open(PDF_PATH)
    # Page 1: H.5.30 is on the right side around y=28%-45%, x=73%-94%
    p1 = doc[0]
    r1 = p1.rect
    clip1 = fitz.Rect(r1.width * 0.745, r1.height * 0.285, r1.width * 0.935, r1.height * 0.435)
    pix1 = p1.get_pixmap(dpi=300, clip=clip1)
    p1_out = os.path.join(OUT_DIR, 'fig01_nguyet_thuc.png')
    pix1.save(p1_out)
    print("Saved:", p1_out)

    # Page 4: H.5.37 is on the right side around y=49%-64%, x=71%-92%
    p4 = doc[3]
    r4 = p4.rect
    clip4 = fitz.Rect(r4.width * 0.72, r4.height * 0.495, r4.width * 0.905, r4.height * 0.616)
    pix4 = p4.get_pixmap(dpi=300, clip=clip4)
    p4_out = os.path.join(OUT_DIR, 'fig08_may_tre_dan.png')
    pix4.save(p4_out)
    print("Saved:", p4_out)
    doc.close()

# ------------------------------------------------------------------
# 2: Hai duong tron cat nhau (Analytical Oxy)
# ------------------------------------------------------------------
def make_fig02_cat_nhau():
    fig, ax = plt.subplots(figsize=(5.6, 4.2))
    O = np.array([0.0, 0.0])
    R = 2.6
    Op = np.array([3.6, 0.0])
    Rp = 1.9
    d = np.linalg.norm(Op - O)
    # Exact intersection
    xA = (d**2 + R**2 - Rp**2) / (2 * d)
    yA = math.sqrt(R**2 - xA**2)
    A = np.array([xA, -yA])
    B = np.array([xA, yA])

    ax.add_patch(Circle(O, R, fill=False, ec=BLUE, lw=2.5))
    ax.add_patch(Circle(Op, Rp, fill=False, ec=RED, lw=2.5))

    # Segments
    ax.plot([O[0], Op[0]], [O[1], Op[1]], color=NAVY, lw=2.0)
    ax.plot([O[0], A[0]], [O[1], A[1]], color=BLUE, lw=1.6, ls='--')
    ax.plot([Op[0], A[0]], [Op[1], A[1]], color=RED, lw=1.6, ls='--')
    ax.plot([A[0], B[0]], [A[1], B[1]], color=GRAY, lw=1.3, ls=':')

    # Points
    for pt in [O, Op, A, B]:
        ax.plot(pt[0], pt[1], 'o', color=NAVY, ms=6, zorder=5)

    ax.text(O[0]-0.35, O[1]+0.15, r'$O$', fontsize=16, fontweight='bold', color=BLUE)
    ax.text(Op[0]+0.15, Op[1]+0.15, r"$O'$", fontsize=16, fontweight='bold', color=RED)
    ax.text(B[0]-0.05, B[1]+0.25, r'$B$', fontsize=16, fontweight='bold', color=NAVY, ha='center')
    ax.text(A[0]-0.05, A[1]-0.45, r'$A$', fontsize=16, fontweight='bold', color=NAVY, ha='center')
    ax.text(1.0, -1.05, r'$R$', fontsize=14, color=BLUE, fontweight='bold')
    ax.text(3.15, -0.95, r"$R'$", fontsize=14, color=RED, fontweight='bold')
    ax.text(1.75, -3.25, r"$R - R' < OO' < R + R'$", fontsize=15, color=NAVY, ha='center',
            bbox=dict(boxstyle='round,pad=0.3', fc='#EBF5FB', ec=BLUE, lw=1.2))

    setup_ax(ax, (-3.0, 5.9), (-3.7, 3.0))
    save_fig(fig, 'fig02_cat_nhau.png')

# ------------------------------------------------------------------
# 3: Hai duong tron tiep xuc nhau (Ngoai & Trong)
# ------------------------------------------------------------------
def make_fig03_tiep_xuc():
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(8.8, 3.8))

    # (a) Tiep xuc ngoai
    O1 = np.array([0.0, 0.0]); R1 = 2.1
    Op1 = np.array([3.5, 0.0]); Rp1 = 1.4
    A1 = np.array([2.1, 0.0])
    ax1.add_patch(Circle(O1, R1, fill=False, ec=BLUE, lw=2.4))
    ax1.add_patch(Circle(Op1, Rp1, fill=False, ec=RED, lw=2.4))
    ax1.plot([O1[0], Op1[0]], [O1[1], Op1[1]], color=NAVY, lw=2.0)
    for pt in [O1, Op1, A1]:
        ax1.plot(pt[0], pt[1], 'o', color=NAVY, ms=6, zorder=5)
    ax1.text(O1[0]-0.1, O1[1]+0.28, r'$O$', fontsize=15, fontweight='bold', color=BLUE, ha='center')
    ax1.text(Op1[0]+0.05, Op1[1]+0.28, r"$O'$", fontsize=15, fontweight='bold', color=RED, ha='center')
    ax1.text(A1[0], A1[1]+0.32, r'$A$', fontsize=15, fontweight='bold', color=TEAL, ha='center')
    ax1.text(1.05, -0.45, r'$R$', fontsize=13, color=BLUE, ha='center')
    ax1.text(2.8, -0.45, r"$R'$", fontsize=13, color=RED, ha='center')
    ax1.text(1.4, -2.85, r"a) Tiếp xúc ngoài ($OO' = R + R'$)", fontsize=13, fontweight='bold', color=NAVY, ha='center')
    setup_ax(ax1, (-2.5, 5.3), (-3.2, 2.5))

    # (b) Tiep xuc trong
    O2 = np.array([0.0, 0.0]); R2 = 2.4
    Op2 = np.array([1.0, 0.0]); Rp2 = 1.4
    A2 = np.array([2.4, 0.0])
    ax2.add_patch(Circle(O2, R2, fill=False, ec=BLUE, lw=2.4))
    ax2.add_patch(Circle(Op2, Rp2, fill=False, ec=RED, lw=2.4))
    ax2.plot([O2[0], A2[0]], [O2[1], A2[1]], color=NAVY, lw=2.0)
    for pt in [O2, Op2, A2]:
        ax2.plot(pt[0], pt[1], 'o', color=NAVY, ms=6, zorder=5)
    ax2.text(O2[0]-0.1, O2[1]+0.28, r'$O$', fontsize=15, fontweight='bold', color=BLUE, ha='center')
    ax2.text(Op2[0], Op2[1]+0.28, r"$O'$", fontsize=15, fontweight='bold', color=RED, ha='center')
    ax2.text(A2[0]+0.28, A2[1]+0.1, r'$A$', fontsize=15, fontweight='bold', color=TEAL, ha='left')
    ax2.text(0.0, -3.05, r"b) Tiếp xúc trong ($OO' = R - R'$)", fontsize=13, fontweight='bold', color=NAVY, ha='center')
    setup_ax(ax2, (-2.8, 3.2), (-3.4, 2.7))

    fig.tight_layout(w_pad=1.0)
    save_fig(fig, 'fig03_tiep_xuc.png')

# ------------------------------------------------------------------
# 4: Hai duong tron khong giao nhau (Ngoai nhau, Dung nhau, Dong tam)
# ------------------------------------------------------------------
def make_fig04_khong_giao_nhau():
    fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(10.5, 3.6))

    # (a) Ngoai nhau
    O1 = np.array([0.0, 0.0]); R1 = 1.6
    Op1 = np.array([3.6, 0.0]); Rp1 = 1.2
    ax1.add_patch(Circle(O1, R1, fill=False, ec=BLUE, lw=2.3))
    ax1.add_patch(Circle(Op1, Rp1, fill=False, ec=RED, lw=2.3))
    ax1.plot([O1[0], Op1[0]], [O1[1], Op1[1]], color=NAVY, lw=1.8)
    for pt in [O1, Op1]:
        ax1.plot(pt[0], pt[1], 'o', color=NAVY, ms=5.5, zorder=5)
    ax1.text(O1[0], O1[1]+0.28, r'$O$', fontsize=14, fontweight='bold', color=BLUE, ha='center')
    ax1.text(Op1[0], Op1[1]+0.28, r"$O'$", fontsize=14, fontweight='bold', color=RED, ha='center')
    ax1.text(1.6, -2.35, "a) Ngoài nhau\n" + r"$OO' > R + R'$", fontsize=12.5, fontweight='bold', color=NAVY, ha='center')
    setup_ax(ax1, (-2.0, 5.2), (-2.9, 2.0))

    # (b) Dung nhau
    O2 = np.array([0.0, 0.0]); R2 = 2.0
    Op2 = np.array([0.55, 0.0]); Rp2 = 1.0
    ax2.add_patch(Circle(O2, R2, fill=False, ec=BLUE, lw=2.3))
    ax2.add_patch(Circle(Op2, Rp2, fill=False, ec=RED, lw=2.3))
    ax2.plot([O2[0], Op2[0]], [O2[1], Op2[1]], color=NAVY, lw=1.8)
    for pt in [O2, Op2]:
        ax2.plot(pt[0], pt[1], 'o', color=NAVY, ms=5.5, zorder=5)
    ax2.text(O2[0]-0.15, O2[1]+0.26, r'$O$', fontsize=14, fontweight='bold', color=BLUE, ha='center')
    ax2.text(Op2[0]+0.15, Op2[1]+0.26, r"$O'$", fontsize=14, fontweight='bold', color=RED, ha='center')
    ax2.text(0.0, -2.7, r"b) $(O)$ đựng $(O')$" + "\n" + r"$OO' < R - R'$", fontsize=12.5, fontweight='bold', color=NAVY, ha='center')
    setup_ax(ax2, (-2.4, 2.4), (-3.2, 2.3))

    # (c) Dong tam
    O3 = np.array([0.0, 0.0]); R3 = 2.0; Rp3 = 1.1
    ax3.add_patch(Circle(O3, R3, fill=False, ec=BLUE, lw=2.3))
    ax3.add_patch(Circle(O3, Rp3, fill=False, ec=RED, lw=2.3))
    ax3.plot(0, 0, 'o', color=NAVY, ms=5.5, zorder=5)
    ax3.text(0.0, 0.28, r"$O \equiv O'$", fontsize=13.5, fontweight='bold', color=NAVY, ha='center')
    ax3.text(0.0, -2.7, "c) Đồng tâm\n" + r"$OO' = 0,\; R \neq R'$", fontsize=12.5, fontweight='bold', color=TEAL, ha='center')
    setup_ax(ax3, (-2.4, 2.4), (-3.2, 2.3))

    fig.tight_layout(w_pad=0.8)
    save_fig(fig, 'fig04_khong_giao_nhau.png')

# ------------------------------------------------------------------
# 5: Strip 5 truong hop cho Bang Tong Ket
# ------------------------------------------------------------------
def make_fig05_tong_ket():
    fig, axes = plt.subplots(1, 5, figsize=(12.0, 2.2))
    configs = [
        ("Cắt nhau\n(2 điểm chung)", (0,0), 1.3, (1.7,0), 1.0),
        ("Tiếp xúc ngoài\n(1 điểm chung)", (0,0), 1.2, (2.0,0), 0.8),
        ("Tiếp xúc trong\n(1 điểm chung)", (0,0), 1.4, (0.55,0), 0.85),
        ("Ngoài nhau\n(0 điểm chung)", (0,0), 1.0, (2.4,0), 0.8),
        ("Đựng nhau\n(0 điểm chung)", (0,0), 1.4, (0.35,0), 0.7),
    ]
    for ax, (title, c1, r1, c2, r2) in zip(axes, configs):
        ax.add_patch(Circle(c1, r1, fill=False, ec=BLUE, lw=2.2))
        ax.add_patch(Circle(c2, r2, fill=False, ec=RED, lw=2.2))
        ax.plot([c1[0], c2[0]], [c1[1], c2[1]], color=NAVY, lw=1.4)
        ax.plot(c1[0], c1[1], 'o', color=BLUE, ms=4)
        ax.plot(c2[0], c2[1], 'o', color=RED, ms=4)
        cx = (min(c1[0]-r1, c2[0]-r2) + max(c1[0]+r1, c2[0]+r2)) / 2
        ax.text(cx, -2.05, title, fontsize=10.5, fontweight='bold', color=NAVY, ha='center', va='top')
        setup_ax(ax, (cx-2.1, cx+2.1), (-2.8, 1.8))
    fig.tight_layout(w_pad=0.3)
    save_fig(fig, 'fig05_tong_ket_5th.png')

# ------------------------------------------------------------------
# 6: Bai 5.26 (3 truong hop O, A, O' thang hang)
# ------------------------------------------------------------------
def make_fig06_bai526():
    fig, axes = plt.subplots(1, 3, figsize=(10.5, 3.3))
    # a) A nam giua O va O'
    ax = axes[0]
    O, A, Op = (0,0), (1.5,0), (2.6,0)
    ax.add_patch(Circle(O, 1.5, fill=False, ec=BLUE, lw=2.2))
    ax.add_patch(Circle(Op, 1.1, fill=False, ec=RED, lw=2.2))
    ax.plot([O[0], Op[0]], [0, 0], color=NAVY, lw=1.8)
    for pt, lbl, col in [(O, r'$O$', BLUE), (A, r'$A$', TEAL), (Op, r"$O'$", RED)]:
        ax.plot(pt[0], pt[1], 'o', color=NAVY, ms=5)
        ax.text(pt[0], 0.25, lbl, fontsize=13.5, fontweight='bold', color=col, ha='center')
    ax.text(1.1, -2.1, "a) A giữa O và O'\nTiếp xúc ngoài", fontsize=11.5, fontweight='bold', color=NAVY, ha='center')
    setup_ax(ax, (-1.8, 4.0), (-2.6, 1.8))

    # b) O nam giua A va O'
    ax = axes[1]
    A, O, Op = (-1.6,0), (-0.6,0), (0.6,0) # O'A = 2.2, OA = 1.0
    ax.add_patch(Circle(O, 1.0, fill=False, ec=BLUE, lw=2.2))
    ax.add_patch(Circle(Op, 2.2, fill=False, ec=RED, lw=2.2))
    ax.plot([A[0], Op[0]], [0, 0], color=NAVY, lw=1.8)
    for pt, lbl, col in [(A, r'$A$', TEAL), (O, r'$O$', BLUE), (Op, r"$O'$", RED)]:
        ax.plot(pt[0], pt[1], 'o', color=NAVY, ms=5)
        ax.text(pt[0], 0.28, lbl, fontsize=13.5, fontweight='bold', color=col, ha='center')
    ax.text(0.6, -2.85, "b) O giữa A và O'\nTiếp xúc trong", fontsize=11.5, fontweight='bold', color=NAVY, ha='center')
    setup_ax(ax, (-2.0, 3.1), (-3.4, 2.5))

    # c) O' nam giua A va O
    ax = axes[2]
    O, Op, A = (-0.6,0), (0.6,0), (1.6,0) # OA = 2.2, O'A = 1.0
    ax.add_patch(Circle(O, 2.2, fill=False, ec=BLUE, lw=2.2))
    ax.add_patch(Circle(Op, 1.0, fill=False, ec=RED, lw=2.2))
    ax.plot([O[0], A[0]], [0, 0], color=NAVY, lw=1.8)
    for pt, lbl, col in [(O, r'$O$', BLUE), (Op, r"$O'$", RED), (A, r'$A$', TEAL)]:
        ax.plot(pt[0], pt[1], 'o', color=NAVY, ms=5)
        ax.text(pt[0], 0.28, lbl, fontsize=13.5, fontweight='bold', color=col, ha='center')
    ax.text(-0.6, -2.85, "c) O' giữa A và O\nTiếp xúc trong", fontsize=11.5, fontweight='bold', color=NAVY, ha='center')
    setup_ax(ax, (-3.1, 2.0), (-3.4, 2.5))

    fig.tight_layout(w_pad=0.6)
    save_fig(fig, 'fig06_bai526.png')

# ------------------------------------------------------------------
# 7: Bai 5.27 (Tiep xuc ngoai tai A, cat tai B, C -> OB // O'C)
# ------------------------------------------------------------------
def make_fig07_bai527():
    fig, ax = plt.subplots(figsize=(6.2, 4.3))
    O = np.array([0.0, 0.0]); R = 2.4
    Op = np.array([4.0, 0.0]); Rp = 1.6
    A = np.array([2.4, 0.0])

    # Secant through A at angle theta = 38 deg from x-axis
    th = math.radians(38)
    u = np.array([math.cos(th), math.sin(th)])
    # Intersection with (O; R): |A + t*u - O|^2 = R^2 => t = -2 * dot(A-O, u)
    tB = -2 * np.dot(A - O, u)
    B = A + tB * u
    # Intersection with (O'; R'): |A + t*u - O'|^2 = Rp^2 => t = -2 * dot(A-O', u)
    tC = -2 * np.dot(A - Op, u)
    C = A + tC * u

    ax.add_patch(Circle(O, R, fill=False, ec=BLUE, lw=2.4))
    ax.add_patch(Circle(Op, Rp, fill=False, ec=RED, lw=2.4))

    # Line OO' and secant BC
    ax.plot([O[0], Op[0]], [O[1], Op[1]], color=NAVY, lw=2.0)
    ax.plot([B[0]-0.4*u[0], C[0]+0.4*u[0]], [B[1]-0.4*u[1], C[1]+0.4*u[1]], color=TEAL, lw=2.0)
    # Parallel radii OB and O'C
    ax.plot([O[0], B[0]], [O[1], B[1]], color=GOLD, lw=2.6)
    ax.plot([Op[0], C[0]], [Op[1], C[1]], color=GOLD, lw=2.6)

    # Points
    for pt in [O, Op, A, B, C]:
        ax.plot(pt[0], pt[1], 'o', color=NAVY, ms=6, zorder=6)

    # Angle marks (equal angles at B, A left, A right, C)
    # Angle OAB is 38 deg (between AO (180 deg) and AB (180+38=218 deg))
    ax.add_patch(Arc(A, 0.9, 0.9, angle=0, theta1=180, theta2=218, color=RED, lw=1.8))
    ax.add_patch(Arc(A, 0.9, 0.9, angle=0, theta1=0, theta2=38, color=RED, lw=1.8))
    # Angle OBA: vector BO and BA
    ang_BO = math.degrees(math.atan2(O[1]-B[1], O[0]-B[0]))
    ang_BA = math.degrees(math.atan2(A[1]-B[1], A[0]-B[0]))
    ax.add_patch(Arc(B, 0.9, 0.9, angle=0, theta1=ang_BA, theta2=ang_BO, color=RED, lw=1.8))
    # Angle O'CA: vector CA and CO'
    ang_CA = math.degrees(math.atan2(A[1]-C[1], A[0]-C[0]))
    ang_COp = math.degrees(math.atan2(Op[1]-C[1], Op[0]-C[0]))
    ax.add_patch(Arc(C, 0.85, 0.85, angle=0, theta1=ang_CA, theta2=ang_COp, color=RED, lw=1.8))

    ax.text(O[0]-0.32, O[1]+0.18, r'$O$', fontsize=15, fontweight='bold', color=BLUE)
    ax.text(Op[0]+0.15, Op[1]-0.38, r"$O'$", fontsize=15, fontweight='bold', color=RED)
    ax.text(A[0]+0.12, A[1]-0.52, r'$A$', fontsize=15, fontweight='bold', color=TEAL, ha='left')
    ax.text(B[0]-0.15, B[1]-0.42, r'$B$', fontsize=15, fontweight='bold', color=NAVY, ha='center')
    ax.text(C[0]+0.15, C[1]+0.2, r'$C$', fontsize=15, fontweight='bold', color=NAVY, ha='left')

    setup_ax(ax, (-2.8, 6.0), (-2.8, 2.8))
    save_fig(fig, 'fig07_bai527.png')

# ------------------------------------------------------------------
# 9: Hai banh rang an khop (Ung dung thuc tien)
# ------------------------------------------------------------------
def make_fig09_banh_rang():
    fig, ax = plt.subplots(figsize=(5.5, 3.2))
    O1 = np.array([0.0, 0.0]); R1 = 1.6
    O2 = np.array([2.6, 0.0]); R2 = 1.0
    # Draw gear-like teeth (simplified aesthetic)
    for (cx, cy), R, n_teeth, col, phase in [(O1, R1, 16, BLUE, 0), (O2, R2, 10, RED, math.pi/10)]:
        th = np.linspace(0, 2*math.pi, n_teeth*8, endpoint=False)
        r = R + 0.12 * np.sign(np.sin(n_teeth * th + phase))
        x = cx + r * np.cos(th)
        y = cy + r * np.sin(th)
        ax.plot(np.append(x, x[0]), np.append(y, y[0]), color=col, lw=1.6, alpha=0.65)
        ax.add_patch(Circle((cx, cy), R, fill=False, ec=col, lw=2.0, ls='--'))
        ax.add_patch(Circle((cx, cy), 0.25, fill=True, fc=col, ec=NAVY, lw=1.2))
    ax.plot([O1[0], O2[0]], [0, 0], color=NAVY, lw=2.0)
    ax.plot(1.6, 0, 'o', color=TEAL, ms=6, zorder=6)
    ax.text(0.0, 0.45, r'$O_1$', fontsize=14, fontweight='bold', color=BLUE, ha='center')
    ax.text(2.6, 0.45, r'$O_2$', fontsize=14, fontweight='bold', color=RED, ha='center')
    ax.text(1.3, -2.15, r"Bánh răng ăn khớp: $O_1O_2 = R_1 + R_2$", fontsize=12.5, fontweight='bold', color=NAVY, ha='center')
    setup_ax(ax, (-2.0, 4.0), (-2.5, 2.0))
    save_fig(fig, 'fig09_banh_rang.png')

if __name__ == '__main__':
    crop_pdf_images()
    make_fig02_cat_nhau()
    make_fig03_tiep_xuc()
    make_fig04_khong_giao_nhau()
    make_fig05_tong_ket()
    make_fig06_bai526()
    make_fig07_bai527()
    make_fig09_banh_rang()
    print("ALL FIGURES GENERATED SUCCESSFULLY!")
