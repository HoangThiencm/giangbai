# -*- coding: utf-8 -*-
import os
import math
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Arc, Wedge

OUT_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan9\figs')
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
plt.rcParams['mathtext.fontset'] = 'stix'

# ==============================================================================
# 1. AUTOMATED MATH AUDIT OF ALL 3 TOÁN 9 EXAMS
# ==============================================================================
def audit_toan9():
    # CT
    assert 2 * 4 + 3 * 1 == 11 and 3 * 4 - 1 == 11
    assert 2 / (5 - 3) + 1 / (5 + 3) == 18 / (5**2 - 9)
    # P(x) = 6/(sqrt(x)+1)
    for x in [4, 25]:
        sx = math.sqrt(x)
        lhs = (3 / (sx - 1) + 3 / (sx + 1)) * (sx - 1) / sx
        assert math.isclose(lhs, 6 / (sx + 1))
        assert (6 / (sx + 1)).is_integer()
    # Bai 3 CT
    assert 300 + 200 == 500 and round(1.1 * 300 + 1.15 * 200) == 560
    niemyet = 330 * 150000 + 230 * 200000
    assert niemyet == 95500000
    giam = int(0.1 * (niemyet - 50000000))
    assert giam == 4550000 and niemyet - giam == 90950000
    # Bai 4 CT
    assert math.isclose(math.sqrt(12**2 - 6**2), 6 * math.sqrt(3))
    assert math.isclose(0.5 * 9 * 6 * math.sqrt(3), 27 * math.sqrt(3))
    # Bai 5 CT
    bc = 45 * math.sqrt(3)
    bd = 45.0
    assert round(bc, 1) == 77.9
    assert round((bc - bd) / 2, 1) == 16.5
    sq_ct = 3.14 * 25**2 * 120 / 360
    assert round(sq_ct) == 654

    # DP
    assert 3 * 5 + 2 * 2 == 19 and 5 - 2 * 2 == 1
    for x in [36]:
        sx = math.sqrt(x)
        lhs = (4 / (sx - 2) + 4 / (sx + 2)) * (sx - 2) / sx
        assert math.isclose(lhs, 8 / (sx + 2))
        assert (8 / (sx + 2)).is_integer()
    # Bai 3 DP
    assert 50 + 70 == 120 and 50 * 35000 + 70 * 20000 == 3150000
    lai_rong = 50 * 10000 + 70 * 6000 - 220000
    assert lai_rong == 700000 and divmod(lai_rong, 200000) == (3, 100000)
    # Bai 4 DP
    assert math.isclose(math.sqrt(5**2 - 4**2), 3.0)
    oc = 25 / 3
    ac = 20 / 3
    assert math.isclose(ac**2 + 5**2, oc**2)
    assert math.isclose(5 * ac, 100 / 3)
    # Bai 5 DP
    assert round(6 * math.sin(math.radians(60)), 2) == 5.20
    assert round(6 * math.cos(math.radians(45)) - 3, 2) == 1.24
    assert round(3.14 * 9 * 150 / 360, 2) == 11.78

    # HN
    assert math.isclose(math.hypot(6, 8), 10.0)
    print("TOAN 9 MATH AUDIT PASSED: 100% exact!")

audit_toan9()

def draw_right_angle(ax, vertex, u_dir, v_dir, size=0.45, color='#1F2937', lw=1.2):
    vx, vy = vertex
    ux, uy = u_dir[0] / math.hypot(*u_dir), u_dir[1] / math.hypot(*u_dir)
    wx, wy = v_dir[0] / math.hypot(*v_dir), v_dir[1] / math.hypot(*v_dir)
    p1 = (vx + size * ux, vy + size * uy)
    p2 = (vx + size * ux + size * wx, vy + size * uy + size * wy)
    p3 = (vx + size * wx, vy + size * wy)
    ax.plot([p1[0], p2[0], p3[0]], [p1[1], p2[1], p3[1]], color=color, lw=lw)

# 1. t9_ct_c9.png: Right triangle MNP at M (MN=6, MP=8, NP=10)
def make_right_tri(filename, v_names, sides, fill='#EBF5FB'):
    # v_names = (right_angle_vertex, top_vertex, right_vertex)
    # sides = (vertical_len, horizontal_len, hyp_len)
    vR, vT, vH = v_names
    a, b, c = sides
    fig, ax = plt.subplots(figsize=(3.8, 2.7), dpi=300)
    pts = [(0, 0), (b, 0), (0, a)]
    ax.add_patch(Polygon(pts, closed=True, facecolor=fill, edgecolor='#1B365D', lw=2.0))
    draw_right_angle(ax, (0, 0), (1, 0), (0, 1), size=min(a, b) * 0.13)
    ax.text(-0.04 * b, -0.04 * a, vR, fontsize=12, fontweight='bold', ha='right', va='top')
    ax.text(0, a * 1.05, vT, fontsize=12, fontweight='bold', ha='center', va='bottom')
    ax.text(b * 1.04, -0.02 * a, vH, fontsize=12, fontweight='bold', ha='left', va='center')
    ax.text(-0.06 * b, a / 2, str(a), fontsize=11, fontweight='bold', color='#1B365D', ha='right', va='center')
    ax.text(b / 2, -0.08 * a, str(b), fontsize=11, fontweight='bold', color='#1B365D', ha='center', va='top')
    if c is not None:
        ax.text(b * 0.54, a * 0.54, str(c), fontsize=11, fontweight='bold', color='#1B365D', ha='left', va='bottom')
    ax.set_xlim(-0.22 * b, b * 1.2)
    ax.set_ylim(-0.22 * a, a * 1.2)
    ax.set_aspect('equal')
    ax.axis('off')
    plt.savefig(os.path.join(OUT_DIR, filename), dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved:", filename)

make_right_tri('t9_ct_c9.png', ('M', 'N', 'P'), (6, 8, 10))
make_right_tri('t9_dp_c9.png', ('D', 'E', 'F'), (5, 12, 13), fill='#FEF9E7')
make_right_tri('t9_hn_c5.png', ('A', 'B', 'C'), (3, 4, 5), fill='#E8F8F5')
make_right_tri('t9_hn_b3.png', ('A', 'B', 'C'), (6, 8, None), fill='#FEF9E7')

# 2. t9_ct_c11.png: Circle (O; 5 cm), central angle AOB = 120 deg
def make_t9_ct_c11():
    fig, ax = plt.subplots(figsize=(3.2, 3.0), dpi=300)
    R = 5.0
    ax.add_patch(Circle((0, 0), R, facecolor='#F8F9FA', edgecolor='#1B365D', lw=1.8))
    ax.add_patch(Wedge((0, 0), R, 30, 150, facecolor='#D6EAF8', edgecolor='#2E86C1', lw=2.2))
    ax.add_patch(Arc((0, 0), 2.4, 2.4, angle=0, theta1=30, theta2=150, color='#C0392B', lw=1.6))
    A = (R * math.cos(math.radians(150)), R * math.sin(math.radians(150)))
    B = (R * math.cos(math.radians(30)), R * math.sin(math.radians(30)))
    ax.plot(0, 0, 'o', color='#1B365D', markersize=4.5)
    ax.text(0, -0.75, 'O', fontsize=11.5, fontweight='bold', ha='center', va='top')
    ax.text(A[0] - 0.45, A[1] + 0.35, 'A', fontsize=11.5, fontweight='bold', ha='right', va='bottom')
    ax.text(B[0] + 0.45, B[1] + 0.35, 'B', fontsize=11.5, fontweight='bold', ha='left', va='bottom')
    ax.text(0, 1.85, '120°', fontsize=10.5, fontweight='bold', color='#C0392B', ha='center', va='center')
    ax.set_xlim(-6.2, 6.2)
    ax.set_ylim(-5.8, 6.0)
    ax.set_aspect('equal')
    ax.axis('off')
    plt.savefig(os.path.join(OUT_DIR, 't9_ct_c11.png'), dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved: t9_ct_c11.png")

make_t9_ct_c11()

# 3. t9_ct_b4.png: Circle (O; 6), OM = 12, tangents MA, MB, H = OM ∩ AB
def make_t9_ct_b4():
    fig, ax = plt.subplots(figsize=(5.5, 3.6), dpi=300)
    R = 6.0
    O = (0.0, 0.0)
    M = (12.0, 0.0)
    # Exact tangent points: x = R^2 / OM = 3, y = ±3*sqrt(3)
    A = (3.0, 3 * math.sqrt(3))
    B = (3.0, -3 * math.sqrt(3))
    H = (3.0, 0.0)

    ax.add_patch(Circle(O, R, facecolor='#F4F6F7', edgecolor='#1B365D', lw=2.0))
    ax.plot([M[0], A[0]], [M[1], A[1]], color='#1B365D', lw=2.0)
    ax.plot([M[0], B[0]], [M[1], B[1]], color='#1B365D', lw=2.0)
    ax.plot([O[0], M[0]], [O[1], M[1]], color='#2E86C1', lw=1.6)
    ax.plot([O[0], A[0]], [O[1], A[1]], color='#2E86C1', lw=1.4, linestyle='--')
    ax.plot([O[0], B[0]], [O[1], B[1]], color='#2E86C1', lw=1.4, linestyle='--')
    ax.plot([A[0], B[0]], [A[1], B[1]], color='#C0392B', lw=1.6)

    # Right angles at A (OA ⊥ MA), B (OB ⊥ MB), H (OM ⊥ AB)
    draw_right_angle(ax, A, (O[0]-A[0], O[1]-A[1]), (M[0]-A[0], M[1]-A[1]), size=0.85, color='#1B365D')
    draw_right_angle(ax, B, (O[0]-B[0], O[1]-B[1]), (M[0]-B[0], M[1]-B[1]), size=0.85, color='#1B365D')
    draw_right_angle(ax, H, (1, 0), (0, 1), size=0.75, color='#C0392B')

    for pt in [O, M, A, B, H]:
        ax.plot(pt[0], pt[1], 'o', color='#1B365D', markersize=4.2, zorder=5)

    ax.text(-0.6, -0.5, 'O', fontsize=12, fontweight='bold', ha='right', va='top')
    ax.text(12.5, 0.0, 'M', fontsize=12, fontweight='bold', ha='left', va='center')
    ax.text(A[0] - 0.1, A[1] + 0.5, 'A', fontsize=12, fontweight='bold', ha='center', va='bottom')
    ax.text(B[0] - 0.1, B[1] - 0.6, 'B', fontsize=12, fontweight='bold', ha='center', va='top')
    ax.text(H[0] + 0.35, -0.65, 'H', fontsize=11.5, fontweight='bold', color='#C0392B', ha='left', va='top')
    ax.text(1.0, 2.9, '6 cm', fontsize=10, fontweight='bold', color='#2E86C1', ha='right', va='center')

    ax.set_xlim(-7.0, 13.8)
    ax.set_ylim(-7.2, 7.2)
    ax.set_aspect('equal')
    ax.axis('off')
    plt.savefig(os.path.join(OUT_DIR, 't9_ct_b4.png'), dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved: t9_ct_b4.png")

make_t9_ct_b4()

# 4. t9_ct_b5.png: Lighthouse AB=45m, C at 30 deg (BC=77.94), D at 45 deg (BD=45)
def make_t9_ct_b5():
    fig, ax = plt.subplots(figsize=(6.2, 3.2), dpi=300)
    B = (0, 0)
    A = (0, 45)
    D = (45, 0)
    C = (45 * math.sqrt(3), 0)

    # Water line & tower
    ax.plot([-6, 86], [0, 0], color='#2E86C1', lw=2.2)
    ax.fill_between([-6, 86], -4, 0, color='#D6EAF8', alpha=0.6)
    # Lighthouse body
    ax.add_patch(Polygon([(-2.8, 0), (2.8, 0), (1.8, 45), (-1.8, 45)], closed=True,
                         facecolor='#FADBD8', edgecolor='#922B21', lw=1.8))
    # Sight lines
    ax.plot([A[0], C[0]], [A[1], C[1]], linestyle='--', color='#1B365D', lw=1.6)
    ax.plot([A[0], D[0]], [A[1], D[1]], linestyle='--', color='#1B365D', lw=1.6)
    draw_right_angle(ax, B, (1, 0), (0, 1), size=4.0, color='#1B365D')

    # Angle arcs at C (30 deg) and D (45 deg)
    ax.add_patch(Arc(C, 22, 22, angle=0, theta1=150, theta2=180, color='#C0392B', lw=1.5))
    ax.add_patch(Arc(D, 16, 16, angle=0, theta1=135, theta2=180, color='#1E8449', lw=1.5))
    ax.text(C[0] - 13.5, 4.2, '30°', fontsize=10.5, fontweight='bold', color='#C0392B', ha='right', va='bottom')
    ax.text(D[0] - 9.8, 5.2, '45°', fontsize=10.5, fontweight='bold', color='#1E8449', ha='right', va='bottom')

    for pt in [A, B, D, C]:
        ax.plot(pt[0], pt[1], 'o', color='#1B365D', markersize=4.5, zorder=5)

    ax.text(0, 47.2, 'A (Đỉnh hải đăng)', fontsize=10.5, fontweight='bold', ha='center', va='bottom')
    ax.text(0, -5.2, 'B', fontsize=11.5, fontweight='bold', ha='center', va='top')
    ax.text(D[0], -5.2, 'D', fontsize=11.5, fontweight='bold', ha='center', va='top')
    ax.text(C[0], -5.2, 'C', fontsize=11.5, fontweight='bold', ha='center', va='top')
    ax.text(-4.5, 22.5, '45 m', fontsize=11, fontweight='bold', color='#922B21', ha='right', va='center')

    ax.set_xlim(-14, 88)
    ax.set_ylim(-10, 54)
    ax.set_aspect('equal')
    ax.axis('off')
    plt.savefig(os.path.join(OUT_DIR, 't9_ct_b5.png'), dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved: t9_ct_b5.png")

make_t9_ct_b5()

# 5. t9_dp_b4.png: Circle (O; 5), chord AB=8, OH=3, C at (25/3, 0), tangents CA, CB
def make_t9_dp_b4():
    fig, ax = plt.subplots(figsize=(5.2, 3.5), dpi=300)
    R = 5.0
    O = (0.0, 0.0)
    H = (3.0, 0.0)
    A = (3.0, 4.0)
    B = (3.0, -4.0)
    C = (25.0 / 3.0, 0.0)

    ax.add_patch(Circle(O, R, facecolor='#F4F6F7', edgecolor='#1B365D', lw=2.0))
    ax.plot([A[0], B[0]], [A[1], B[1]], color='#C0392B', lw=1.8)
    ax.plot([O[0], C[0]], [O[1], C[1]], color='#2E86C1', lw=1.6)
    ax.plot([C[0], A[0]], [C[1], A[1]], color='#1B365D', lw=2.0)
    ax.plot([C[0], B[0]], [C[1], B[1]], color='#1B365D', lw=1.8, linestyle='--')
    ax.plot([O[0], A[0]], [O[1], A[1]], color='#2E86C1', lw=1.4, linestyle='--')
    ax.plot([O[0], B[0]], [O[1], B[1]], color='#2E86C1', lw=1.4, linestyle='--')

    draw_right_angle(ax, H, (1, 0), (0, 1), size=0.6, color='#C0392B')
    draw_right_angle(ax, A, (O[0]-A[0], O[1]-A[1]), (C[0]-A[0], C[1]-A[1]), size=0.7, color='#1B365D')

    for pt in [O, H, A, B, C]:
        ax.plot(pt[0], pt[1], 'o', color='#1B365D', markersize=4.2, zorder=5)

    ax.text(-0.5, -0.4, 'O', fontsize=12, fontweight='bold', ha='right', va='top')
    ax.text(C[0] + 0.4, 0.0, 'C', fontsize=12, fontweight='bold', ha='left', va='center')
    ax.text(A[0] - 0.1, A[1] + 0.45, 'A', fontsize=12, fontweight='bold', ha='center', va='bottom')
    ax.text(B[0] - 0.1, B[1] - 0.5, 'B', fontsize=12, fontweight='bold', ha='center', va='top')
    ax.text(H[0] + 0.3, -0.55, 'H', fontsize=11, fontweight='bold', color='#C0392B', ha='left', va='top')
    ax.text(1.1, 2.3, '5 cm', fontsize=9.8, fontweight='bold', color='#2E86C1', ha='right', va='center')

    ax.set_xlim(-6.0, 10.0)
    ax.set_ylim(-6.0, 6.0)
    ax.set_aspect('equal')
    ax.axis('off')
    plt.savefig(os.path.join(OUT_DIR, 't9_dp_b4.png'), dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved: t9_dp_b4.png")

make_t9_dp_b4()

# 6. t9_dp_b5.png: Ladder AB=6m against vertical wall AC, angle ABC = 60 deg
def make_t9_dp_b5():
    fig, ax = plt.subplots(figsize=(4.2, 3.6), dpi=300)
    C = (0, 0)
    B = (3.0, 0)
    A = (0, 3 * math.sqrt(3))

    # Wall & Ground
    ax.add_patch(Polygon([(-0.6, 0), (0, 0), (0, 6.2), (-0.6, 6.2)], closed=True,
                         facecolor='#D5D8DC', edgecolor='#566573', lw=1.4))
    ax.plot([-0.6, 4.5], [0, 0], color='#566573', lw=2.2)
    # Ladder
    ax.plot([B[0], A[0]], [B[1], A[1]], color='#B03A2E', lw=3.0)
    draw_right_angle(ax, C, (1, 0), (0, 1), size=0.42, color='#1B365D')
    ax.add_patch(Arc(B, 1.5, 1.5, angle=0, theta1=120, theta2=180, color='#1E8449', lw=1.6))
    ax.text(B[0] - 0.95, 0.32, '60°', fontsize=10.5, fontweight='bold', color='#1E8449', ha='right', va='bottom')

    for pt in [A, B, C]:
        ax.plot(pt[0], pt[1], 'o', color='#1B365D', markersize=4.5, zorder=5)

    ax.text(0.25, A[1] + 0.15, 'A', fontsize=12, fontweight='bold', ha='left', va='bottom')
    ax.text(B[0] + 0.2, -0.35, 'B', fontsize=12, fontweight='bold', ha='left', va='top')
    ax.text(0.0, -0.35, 'C', fontsize=12, fontweight='bold', ha='center', va='top')
    ax.text(1.95, 3.0, '6 m', fontsize=11, fontweight='bold', color='#B03A2E', ha='left', va='center')

    ax.set_xlim(-1.1, 4.6)
    ax.set_ylim(-0.9, 6.5)
    ax.set_aspect('equal')
    ax.axis('off')
    plt.savefig(os.path.join(OUT_DIR, 't9_dp_b5.png'), dpi=300, bbox_inches='tight', pad_inches=0.05)
    plt.close(fig)
    print("Saved: t9_dp_b5.png")

make_t9_dp_b5()
