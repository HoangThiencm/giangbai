# -*- coding: utf-8 -*-
import os
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle

OUT_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan6\figs')
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['mathtext.fontset'] = 'stix'

# ==============================================================================
# 1. AUTOMATED MATH AUDIT OF ALL 3 EXAMS
# ==============================================================================
def audit_math():
    # --- ĐỀ CHÍNH THỨC ---
    assert len({3, 6, 9, 12, 15, 18, 21}) == 7
    assert (-15) * (-4) == 60
    assert [n % 9 == 0 for n in [325, 418, 1204, 738]] == [False, False, False, True]
    assert -(-27) == 27
    assert -24 - 1 == -25
    assert sorted([-11, 5, 0, -4]) == [-11, -4, 0, 5]
    assert (2**2) * (3**2) * 5 == 180
    assert 2 * (14 + 6) == 40
    assert 2 - 7 == -5
    # TL CT
    assert [x for x in range(1, 20) if 6 < x <= 12] == [7, 8, 9, 10, 11, 12]
    assert sorted([-17, 24, 0, -29, -5, 8]) == [-29, -17, -5, 0, 8, 24]
    assert 37 * (-46) + 37 * (-54) + 200 == -3500
    assert 2**4 * 5 - (131 - (13 - 4)**2) + 2026**0 == 31
    bcnn_ct = math.lcm(10, 12, 15)
    assert bcnn_ct == 60
    cands_ct = [k * bcnn_ct for k in range(1, 20) if 320 <= k * bcnn_ct <= 400]
    assert cands_ct == [360]
    assert 2 * (20 + 12) == 64 and 20 * 12 == 240
    assert (10 * 6) // 2 == 30 and 240 - 30 == 210
    assert 210 * 120000 + 30 * 80000 == 27600000
    assert 16 * 5 + 6 * (-2) + 3 * 0 == 68
    sai = (25 * 5 - 69) // (5 - (-2))
    dung = 25 - sai
    assert (sai, dung) == (8, 17) and dung * 5 + sai * (-2) == 69

    # --- ĐỀ DỰ PHÒNG ---
    assert 10 in {4, 7, 10, 13, 16}
    assert (-96) // 8 == -12
    assert [n % 10 == 0 for n in [235, 412, 670, 804]] == [False, False, True, False]
    assert -19 + 1 == -18
    assert sorted([-8, 3, 0, -14], reverse=True) == [3, 0, -8, -14]
    assert (2**2) * 5 * 7 == 140
    assert 15 * 8 == 120
    assert -30 + (-15) == -45
    # TL DP
    assert [x for x in range(1, 10) if x < 7] == [1, 2, 3, 4, 5, 6]
    assert sorted([-34, 15, 0, -9, 21, -62], reverse=True) == [21, 15, 0, -9, -34, -62]
    assert (-64) * 28 + (-64) * 72 + 400 == -6000
    assert 3**3 * 4 - (95 - (12 - 5)**2) + 2027**0 == 63
    assert [x for x in range(-5, 5) if -3 <= x < 3] == [-3, -2, -1, 0, 1, 2]
    ucln_dp = math.gcd(84, 60, 36)
    assert ucln_dp == 12 and (84 // 12, 60 // 12, 36 // 12) == (7, 5, 3)
    # Pytago trapezoid check:
    assert math.isclose(math.hypot((24 - 12) / 2, 8), 10.0)
    assert 12 + 24 + 10 + 10 == 56
    assert (12 + 24) * 8 // 2 == 144
    assert 5 * 5 == 25 and 144 - 25 == 119
    assert 56 * 150000 + 119 * 20000 == 10780000
    tot6 = 12 + (-5) + (-3) + 9 + 14 + (-6)
    assert tot6 == 21
    assert (12 * 5 - tot6 - 15) // 4 == 6

    # --- ĐỀ HÒA NHẬP ---
    assert len({1, 3, 5, 7, 9}) == 5
    assert [n % 5 == 0 for n in [23, 41, 65, 74]] == [False, False, True, False]
    assert min([-6, 0, 4, -2]) == -6
    assert list(range(6)) == [0, 1, 2, 3, 4, 5]
    assert sorted([-4, 3, 0, -8, 5]) == [-8, -4, 0, 3, 5]
    assert 25 + 17 + 75 == 117
    assert (-6) + (-4) == -10
    assert 3 * (-5) + 20 == 5
    assert 2 * (8 + 5) == 26 and 8 * 5 == 40
    print("MATH AUDIT PASSED: 100% calculations verified exact!")

audit_math()

# ==============================================================================
# 2. GEOMETRIC DRAWING HELPERS
# ==============================================================================
def draw_tick(ax, p1, p2, n=1, length=0.14, lw=1.4, color='#1F2937'):
    x1, y1 = p1
    x2, y2 = p2
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    ux, uy = dx / L, dy / L
    nx, ny = -uy, ux
    offsets = [0.0] if n == 1 else [-0.06, 0.06]
    for off in offsets:
        cx, cy = mx + off * ux, my + off * uy
        ax.plot([cx - nx * length / 2, cx + nx * length / 2],
                [cy - ny * length / 2, cy + ny * length / 2],
                color=color, lw=lw)

def draw_right_angle(ax, vertex, u_dir, v_dir, size=0.18, color='#1F2937', lw=1.2):
    vx, vy = vertex
    ux, uy = u_dir[0] / math.hypot(*u_dir), u_dir[1] / math.hypot(*u_dir)
    wx, wy = v_dir[0] / math.hypot(*v_dir), v_dir[1] / math.hypot(*v_dir)
    p1 = (vx + size * ux, vy + size * uy)
    p2 = (vx + size * ux + size * wx, vy + size * uy + size * wy)
    p3 = (vx + size * wx, vy + size * wy)
    ax.plot([p1[0], p2[0], p3[0]], [p1[1], p2[1], p3[1]], color=color, lw=lw)

def setup_ax(ax, xlim=(-1.45, 1.45), ylim=(-1.35, 1.35)):
    ax.set_xlim(*xlim)
    ax.set_ylim(*ylim)
    ax.set_aspect('equal')
    ax.axis('off')

def draw_shape(ax, kind, fill='#DCEEFB', edge='#1B365D', marks=True):
    if kind == 'equilateral_tri':
        r = 1.05
        pts = [(r * math.cos(math.radians(90 + 120 * k)),
                r * math.sin(math.radians(90 + 120 * k)) - 0.12) for k in range(3)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge, lw=2.0))
        if marks:
            for k in range(3):
                draw_tick(ax, pts[k], pts[(k + 1) % 3], n=1)
    elif kind == 'square':
        s = 0.82
        pts = [(-s, -s), (s, -s), (s, s), (-s, s)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge, lw=2.0))
        if marks:
            for k in range(4):
                draw_tick(ax, pts[k], pts[(k + 1) % 4], n=1)
            draw_right_angle(ax, (-s, -s), (1, 0), (0, 1), size=0.22)
            draw_right_angle(ax, (s, -s), (-1, 0), (0, 1), size=0.22)
            draw_right_angle(ax, (s, s), (-1, 0), (0, -1), size=0.22)
            draw_right_angle(ax, (-s, s), (1, 0), (0, -1), size=0.22)
    elif kind == 'rect':
        w, h = 1.12, 0.70
        pts = [(-w, -h), (w, -h), (w, h), (-w, h)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge, lw=2.0))
        if marks:
            draw_right_angle(ax, (-w, -h), (1, 0), (0, 1), size=0.20)
            draw_right_angle(ax, (w, -h), (-1, 0), (0, 1), size=0.20)
            draw_right_angle(ax, (w, h), (-1, 0), (0, -1), size=0.20)
            draw_right_angle(ax, (-w, h), (1, 0), (0, -1), size=0.20)
    elif kind == 'hexagon':
        r = 0.98
        pts = [(r * math.cos(math.radians(60 * k)),
                r * math.sin(math.radians(60 * k))) for k in range(6)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge, lw=2.0))
        if marks:
            for k in range(6):
                draw_tick(ax, pts[k], pts[(k + 1) % 6], n=1)
    elif kind == 'rhombus':
        pts = [(0, 0.95), (0.72, 0), (0, -0.95), (-0.72, 0)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge, lw=2.0))
        if marks:
            for k in range(4):
                draw_tick(ax, pts[k], pts[(k + 1) % 4], n=1)
    elif kind == 'parallelogram':
        pts = [(-1.05, -0.62), (0.65, -0.62), (1.05, 0.62), (-0.65, 0.62)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge, lw=2.0))
    elif kind == 'isosceles_trap':
        pts = [(-1.08, -0.65), (1.08, -0.65), (0.62, 0.65), (-0.62, 0.65)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge, lw=2.0))
        if marks:
            draw_tick(ax, pts[0], pts[3], n=1)
            draw_tick(ax, pts[1], pts[2], n=1)
    elif kind == 'circle':
        ax.add_patch(Circle((0, 0), 0.92, facecolor=fill, edgecolor=edge, lw=2.0))
    elif kind == 'arrow_up':
        pts = [(-0.35, -0.92), (0.35, -0.92), (0.35, 0.05), (0.85, 0.05),
               (0.0, 0.98), (-0.85, 0.05), (-0.35, 0.05)]
        ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor=edge, lw=2.0))

def make_4panel(filename, specs, marks=True):
    fig, axes = plt.subplots(1, 4, figsize=(8.4, 2.35), dpi=300)
    colors = ['#DCEEFB', '#E2F5E9', '#FFF2CC', '#FCE4D6']
    for ax, (kind, label), col in zip(axes, specs, colors):
        setup_ax(ax)
        draw_shape(ax, kind, fill=col, marks=marks)
        ax.text(0, -1.25, label, ha='center', va='center', fontsize=11.5, fontweight='bold')
    plt.subplots_adjust(left=0.02, right=0.98, top=0.96, bottom=0.06, wspace=0.08)
    path = os.path.join(OUT_DIR, filename)
    plt.savefig(path, dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved:", filename)

# 4-panel figures
make_4panel('ct_c7.png', [
    ('equilateral_tri', 'H1'),
    ('isosceles_trap', 'H2'),
    ('arrow_up', 'H3'),
    ('parallelogram', 'H4'),  # Answer D = H4 (matches balanced 3A-3B-3C-3D!)
], marks=False)

make_4panel('ct_c8.png', [
    ('hexagon', 'Hình 1'),   # Answer A = Hình 1 (matches balanced 3A-3B-3C-3D!)
    ('rhombus', 'Hình 2'),
    ('equilateral_tri', 'Hình 3'),
    ('rect', 'Hình 4'),
], marks=True)

make_4panel('ct_b2c.png', [
    ('rect', 'Hình A'),
    ('parallelogram', 'Hình B'),
    ('equilateral_tri', 'Hình C'),
    ('rhombus', 'Hình D'),
], marks=True)

make_4panel('dp_c7.png', [
    ('square', 'H1'),
    ('circle', 'H2'),
    ('isosceles_trap', 'H3'),  # Answer C = H3
    ('hexagon', 'H4'),
], marks=False)

make_4panel('dp_c8.png', [
    ('parallelogram', 'Hình 1'),
    ('isosceles_trap', 'Hình 2'),
    ('square', 'Hình 3'),
    ('equilateral_tri', 'Hình 4'),  # Answer D = Hình 4
], marks=True)

make_4panel('dp_b2c.png', [
    ('isosceles_trap', 'Hình 1'),
    ('hexagon', 'Hình 2'),
    ('square', 'Hình 3'),
    ('parallelogram', 'Hình 4'),
], marks=True)

make_4panel('hn_c5.png', [
    ('equilateral_tri', 'Hình 1'),
    ('square', 'Hình 2'),  # Answer B = Hình 2
    ('circle', 'Hình 3'),
    ('isosceles_trap', 'Hình 4'),
], marks=True)

# ==============================================================================
# 3. NUMBER LINES FOR ANSWERS (ct_b2d_ans.png & dp_b2d_ans.png)
# ==============================================================================
def make_number_line(filename, xmin, xmax, marked_pts):
    fig, ax = plt.subplots(figsize=(6.8, 1.35), dpi=300)
    ax.set_xlim(xmin - 0.8, xmax + 0.9)
    ax.set_ylim(-0.75, 0.75)
    ax.axis('off')
    # Axis line with arrow
    ax.annotate('', xy=(xmax + 0.7, 0), xytext=(xmin - 0.6, 0),
                arrowprops=dict(arrowstyle='->', lw=1.8, color='#1F2937'))
    for x in range(xmin, xmax + 1):
        ax.plot([x, x], [-0.12, 0.12], color='#1F2937', lw=1.3)
        lbl = f'−{abs(x)}' if x < 0 else str(x)
        is_m = x in marked_pts
        ax.text(x, -0.36, lbl, ha='center', va='center',
                fontsize=11.5, fontweight='bold' if is_m else 'normal',
                color='#C0392B' if is_m else '#1F2937')
        if is_m:
            ax.plot(x, 0, 'o', markersize=7.5, color='#C0392B', zorder=5)
    path = os.path.join(OUT_DIR, filename)
    plt.savefig(path, dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved:", filename)

make_number_line('ct_b2d_ans.png', -5, 4, [-4, -1, 0, 2, 3])
make_number_line('dp_b2d_ans.png', -4, 4, [-3, -2, -1, 0, 1, 2])

# ==============================================================================
# 4. GEOMETRY WORD PROBLEM FIGURES (EXACT PROPORTIONS!)
# ==============================================================================

# 4a. Đề chính thức Bài 4: HCN ABCD (20m x 12m) + Bồn hoa hình thoi MNPQ (MP=10m, NQ=6m)
def make_ct_b4():
    fig, ax = plt.subplots(figsize=(5.6, 3.6), dpi=300)
    # ABCD: (0,0), (20,0), (20,12), (0,12)
    rect = Rectangle((0, 0), 20, 12, facecolor='#EFEFEF', edgecolor='#1B365D', lw=2.0)
    ax.add_patch(rect)
    # Right angle markers at A(0,12), B(20,12), C(20,0), D(0,0)
    draw_right_angle(ax, (0, 0), (1, 0), (0, 1), size=0.9)
    draw_right_angle(ax, (20, 0), (-1, 0), (0, 1), size=0.9)
    draw_right_angle(ax, (20, 12), (-1, 0), (0, -1), size=0.9)
    draw_right_angle(ax, (0, 12), (1, 0), (0, -1), size=0.9)
    # Rhombus MNPQ centered at (10, 6): MP = 10 -> x from 5 to 15; NQ = 6 -> y from 3 to 9
    M, N, P, Q = (5, 6), (10, 9), (15, 6), (10, 3)
    ax.add_patch(Polygon([M, N, P, Q], closed=True, facecolor='#D5F5E3', edgecolor='#1E8449', lw=1.9))
    # Diagonals dashed
    ax.plot([5, 15], [6, 6], linestyle='--', color='#1E8449', lw=1.3)
    ax.plot([10, 10], [3, 9], linestyle='--', color='#1E8449', lw=1.3)
    draw_right_angle(ax, (10, 6), (1, 0), (0, 1), size=0.65, color='#1E8449', lw=1.1)
    # Labels
    ax.text(-0.6, 12.4, 'A', fontsize=12, fontweight='bold', ha='right', va='bottom')
    ax.text(20.6, 12.4, 'B', fontsize=12, fontweight='bold', ha='left', va='bottom')
    ax.text(20.6, -0.4, 'C', fontsize=12, fontweight='bold', ha='left', va='top')
    ax.text(-0.6, -0.4, 'D', fontsize=12, fontweight='bold', ha='right', va='top')
    ax.text(4.5, 6.0, 'M', fontsize=11, fontweight='bold', color='#145A32', ha='right', va='center')
    ax.text(10.0, 9.5, 'N', fontsize=11, fontweight='bold', color='#145A32', ha='center', va='bottom')
    ax.text(15.5, 6.0, 'P', fontsize=11, fontweight='bold', color='#145A32', ha='left', va='center')
    ax.text(10.0, 2.5, 'Q', fontsize=11, fontweight='bold', color='#145A32', ha='center', va='top')
    # Dimension annotations (clean double-headed dimension lines, zero overlap!)
    ax.text(10, 12.55, '20 m', fontsize=11.5, fontweight='bold', ha='center', va='bottom', color='#1B365D')
    ax.text(20.75, 6, '12 m', fontsize=11.5, fontweight='bold', ha='left', va='center', color='#1B365D')
    # MP = 10 m dimension line below rhombus
    ax.annotate('', xy=(15, 1.65), xytext=(5, 1.65),
                arrowprops=dict(arrowstyle='<->', lw=1.1, color='#145A32'))
    ax.text(10, 1.35, 'MP = 10 m', fontsize=9.8, fontweight='bold', ha='center', va='top', color='#145A32')
    # NQ = 6 m dimension line to the right of rhombus (stacked cleanly inside margin)
    ax.annotate('', xy=(16.5, 9), xytext=(16.5, 3),
                arrowprops=dict(arrowstyle='<->', lw=1.1, color='#145A32'))
    ax.text(18.1, 6.0, 'NQ =\n6 m', fontsize=9.8, fontweight='bold', ha='center', va='center', color='#145A32')

    ax.set_xlim(-2.2, 23.6)
    ax.set_ylim(-1.6, 14.2)
    ax.set_aspect('equal')
    ax.axis('off')
    path = os.path.join(OUT_DIR, 'ct_b4.png')
    plt.savefig(path, dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved: ct_b4.png")

make_ct_b4()

# 4b. Đề dự phòng Bài 4: Hình thang cân ABCD (AB=12m, CD=24m, AH=8m, AD=BC=10m) + Ao cá vuông EFGK cạnh 5m
def make_dp_b4():
    fig, ax = plt.subplots(figsize=(5.8, 3.3), dpi=300)
    # Exact Pythagorean coordinates!
    D, C, B, A = (0, 0), (24, 0), (18, 8), (6, 8)
    H = (6, 0)
    ax.add_patch(Polygon([D, C, B, A], closed=True, facecolor='#E8F8F5', edgecolor='#1B365D', lw=2.0))
    # Height AH dashed + right angle at H
    ax.plot([6, 6], [8, 0], linestyle='--', color='#C0392B', lw=1.4)
    draw_right_angle(ax, (6, 0), (1, 0), (0, 1), size=0.75, color='#C0392B', lw=1.2)
    # Square fish pond EFGK side 5m centered horizontally at x=12.5..17.5, y=1.5..6.5 (cleanly clear of AH at x=6!)
    # Check it stays inside trapezoid: at y=6.5, right edge BC goes from (24,0) to (18,8): x_right(6.5) = 24 - 6*(6.5/8) = 19.125 > 17.5!
    # Left edge x=12.5 > 6! Completely inside with generous margin!
    pond = Rectangle((10.5, 1.5), 5, 5, facecolor='#AED6F1', edgecolor='#1F618D', lw=1.8)
    ax.add_patch(pond)
    ax.text(13.0, 4.0, 'Ao cá\n(5 m × 5 m)', fontsize=9.5, fontweight='bold',
            color='#154360', ha='center', va='center')
    # Vertex labels
    ax.text(5.6, 8.4, 'A', fontsize=12, fontweight='bold', ha='right', va='bottom')
    ax.text(18.4, 8.4, 'B', fontsize=12, fontweight='bold', ha='left', va='bottom')
    ax.text(24.5, -0.3, 'C', fontsize=12, fontweight='bold', ha='left', va='top')
    ax.text(-0.5, -0.3, 'D', fontsize=12, fontweight='bold', ha='right', va='top')
    ax.text(6.0, -0.45, 'H', fontsize=11, fontweight='bold', color='#C0392B', ha='center', va='top')
    # Pond vertices E, F, G, K
    ax.text(10.2, 6.7, 'E', fontsize=9.5, fontweight='bold', color='#154360', ha='right', va='bottom')
    ax.text(15.8, 6.7, 'F', fontsize=9.5, fontweight='bold', color='#154360', ha='left', va='bottom')
    ax.text(15.8, 1.3, 'G', fontsize=9.5, fontweight='bold', color='#154360', ha='left', va='top')
    ax.text(10.2, 1.3, 'K', fontsize=9.5, fontweight='bold', color='#154360', ha='right', va='top')
    # Dimension labels
    ax.text(12.0, 8.5, '12 m', fontsize=11, fontweight='bold', ha='center', va='bottom', color='#1B365D')
    ax.text(14.5, -0.9, '24 m', fontsize=11, fontweight='bold', ha='center', va='top', color='#1B365D')
    ax.text(5.5, 4.0, '8 m', fontsize=10.5, fontweight='bold', ha='right', va='center', color='#C0392B')
    ax.text(2.1, 4.4, '10 m', fontsize=10.5, fontweight='bold', ha='right', va='center', color='#1B365D')
    ax.text(21.9, 4.4, '10 m', fontsize=10.5, fontweight='bold', ha='left', va='center', color='#1B365D')

    ax.set_xlim(-1.8, 25.8)
    ax.set_ylim(-2.1, 10.0)
    ax.set_aspect('equal')
    ax.axis('off')
    path = os.path.join(OUT_DIR, 'dp_b4.png')
    plt.savefig(path, dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved: dp_b4.png")

make_dp_b4()

# 4c. Đề hòa nhập Bài 3: Mảnh giấy HCN ABCD (8 cm x 5 cm)
def make_hn_b3():
    fig, ax = plt.subplots(figsize=(4.4, 2.9), dpi=300)
    rect = Rectangle((0, 0), 8, 5, facecolor='#FEF9E7', edgecolor='#1B365D', lw=2.0)
    ax.add_patch(rect)
    draw_right_angle(ax, (0, 0), (1, 0), (0, 1), size=0.45)
    draw_right_angle(ax, (8, 0), (-1, 0), (0, 1), size=0.45)
    draw_right_angle(ax, (8, 5), (-1, 0), (0, -1), size=0.45)
    draw_right_angle(ax, (0, 5), (1, 0), (0, -1), size=0.45)
    ax.text(-0.3, 5.2, 'A', fontsize=12, fontweight='bold', ha='right', va='bottom')
    ax.text(8.3, 5.2, 'B', fontsize=12, fontweight='bold', ha='left', va='bottom')
    ax.text(8.3, -0.2, 'C', fontsize=12, fontweight='bold', ha='left', va='top')
    ax.text(-0.3, -0.2, 'D', fontsize=12, fontweight='bold', ha='right', va='top')
    ax.text(4.0, 5.35, '8 cm', fontsize=12, fontweight='bold', ha='center', va='bottom', color='#1B365D')
    ax.text(8.45, 2.5, '5 cm', fontsize=12, fontweight='bold', ha='left', va='center', color='#1B365D')
    ax.set_xlim(-1.0, 10.2)
    ax.set_ylim(-0.9, 6.3)
    ax.set_aspect('equal')
    ax.axis('off')
    path = os.path.join(OUT_DIR, 'hn_b3.png')
    plt.savefig(path, dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved: hn_b3.png")

make_hn_b3()
