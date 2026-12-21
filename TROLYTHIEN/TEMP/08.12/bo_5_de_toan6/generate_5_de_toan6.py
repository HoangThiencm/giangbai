# -*- coding: utf-8 -*-
import os, sys, math, zipfile, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Rectangle

import docx
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan6'))
import build_toan6_exams as T
import draw_all_figures as DF

FIG_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan6\figs')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_6_HKI_2026_2027')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']

# ==============================================================================
# 1. AUTOMATED MATH AUDIT FOR ALL 5 EXAMS
# ==============================================================================
def audit_5_exams():
    # Đề 1
    assert (-42) * 35 + 42 * (-65) + 500 == -3700
    assert 4**6 // 4**4 + 2**3 * (60 - (12 - 5)**2) - 2026**0 == 103
    assert math.lcm(8, 10, 12) == 120 and [k*120 for k in range(1,5) if 220 <= k*120 <= 280] == [240]
    assert 2*(24+15) == 78 and 24*15 == 360 and (12*8)//2 == 48 and 360-48 == 312
    assert 312*100000 + 48*75000 == 34800000
    assert 20*4 + 6*(-1) + 4*0 == 74
    s1 = (30*4 - 85)//(4 - (-1)); d1 = 30 - s1
    assert (d1, s1) == (23, 7) and d1*4 + s1*(-1) == 85

    # Đề 2
    assert (-55) * 63 - 55 * 37 + 300 == -5200
    assert 6**5 // 6**3 + 3**2 * (42 - (10 - 4)**2) - 2026**0 == 89
    assert math.gcd(96, 72, 48) == 24 and (96//24, 72//24, 48//24) == (4, 3, 2)
    assert math.isclose(math.hypot((28-16)/2, 8), 10.0)
    assert 16+28+10+10 == 64 and (16+28)*8//2 == 176 and 6*6 == 36 and 176-36 == 140
    assert 64*120000 + 140*30000 == 11880000
    assert 18*15000 + 2*(-10000) == 250000
    s2 = (40*15000 - 450000)//(15000 - (-10000)); d2 = 40 - s2
    assert (d2, s2) == (34, 6) and d2*15000 + s2*(-10000) == 450000

    # Đề 3
    assert 29 * (-74) + (-29) * 26 + 900 == -2000
    assert 7**4 // 7**2 + 2**2 * (35 - (8 - 3)**2) - 2026**0 == 88
    assert math.lcm(6, 8, 9) == 72 and [k*72 for k in range(1,6) if 200 <= k*72 <= 250] == [216]
    assert 2*(18+10) == 56 and 18*10 == 180 and 3*10 == 30 and 180-30 == 150
    assert 30*150000 + 150*40000 == 10500000
    assert 14*10 + 4*(-5) == 120
    s3 = (20*10 - 125)//(10 - (-5)); d3 = 20 - s3
    assert (d3, s3) == (15, 5) and d3*10 + s3*(-5) == 125

    # Đề 4
    assert (-48) * 81 - 48 * 19 + 800 == -4000
    assert 5**6 // 5**4 + 3**3 * (29 - (9 - 4)**2) - 2026**0 == 132
    assert math.gcd(108, 72, 54) == 18 and (108//18, 72//18, 54//18) == (6, 4, 3)
    assert 2*(22+14) == 72 and 22*14 == 308 and 8*6 == 48 and 308-48 == 260
    assert 260*110000 + 48*200000 == 38200000
    assert 30*20000 + 5*(-10000) == 550000
    s4 = (50*20000 - 760000)//(20000 - (-10000)); d4 = 50 - s4
    assert (d4, s4) == (42, 8) and d4*20000 + s4*(-10000) == 760000

    # Đề 5
    assert 63 * (-58) + (-63) * 42 + 300 == -6000
    assert 2**8 // 2**5 + 5**2 * (20 - (7 - 3)**2) - 2026**0 == 107
    assert math.lcm(9, 12, 15) == 180 and [k*180 for k in range(1,5) if 340 <= k*180 <= 400] == [360]
    assert math.isclose(math.hypot(8, 6), 10.0)
    assert 4*10 == 40 and (16*12)//2 == 96 and 4*4 == 16 and 96-16 == 80
    assert 40*125000 + 80*50000 == 9000000
    assert 15*6 + 5*(-2) == 80
    s5 = (24*6 - 96)//(6 - (-2)); d5 = 24 - s5
    assert (d5, s5) == (18, 6) and d5*6 + s5*(-2) == 96
    print("ALL 5 TOAN 6 EXAMS MATH AUDIT PASSED 100%!")

audit_5_exams()

# ==============================================================================
# 2. DRAW ALL FIGURES FOR THE 5 EXAMS (300 DPI)
# ==============================================================================
def make_4p(fname, specs, marks=True):
    fig, axes = plt.subplots(1, 4, figsize=(8.2, 2.05), dpi=300)
    colors = ['#DCEEFB', '#E2F5E9', '#FFF2CC', '#FCE4D6']
    for ax, (kind, label), col in zip(axes, specs, colors):
        DF.setup_ax(ax)
        DF.draw_shape(ax, kind, fill=col, marks=marks)
        ax.text(0, -1.25, label, ha='center', va='center', fontsize=11, fontweight='bold')
    plt.subplots_adjust(left=0.02, right=0.98, top=0.96, bottom=0.06, wspace=0.08)
    plt.savefig(os.path.join(FIG_DIR, fname), dpi=300, bbox_inches='tight', pad_inches=0.04)
    plt.close(fig)

# 4-panel figures for Đề 1..5
make_4p('d1_c7.png', [('arrow_up','H1'),('rhombus','H2'),('equilateral_tri','H3'),('isosceles_trap','H4')], marks=False) # B=H2
make_4p('d1_c8.png', [('parallelogram','Hình 1'),('isosceles_trap','Hình 2'),('square','Hình 3'),('rhombus','Hình 4')], marks=True) # C=Hình 3
make_4p('d1_b2c.png', [('square','Hình A'),('isosceles_trap','Hình B'),('parallelogram','Hình C'),('hexagon','Hình D')], marks=True)

make_4p('d2_c7.png', [('circle','H1'),('parallelogram','H2'),('equilateral_tri','H3'),('square','H4')], marks=False) # C=H3 (no center sym)
make_4p('d2_c8.png', [('equilateral_tri','Hình 1'),('rect','Hình 2'),('parallelogram','Hình 3'),('isosceles_trap','Hình 4')], marks=True) # A=Hình 1
make_4p('d2_b2c.png', [('rhombus','Hình A'),('equilateral_tri','Hình B'),('rect','Hình C'),('parallelogram','Hình D')], marks=True)

make_4p('d3_c7.png', [('equilateral_tri','H1'),('isosceles_trap','H2'),('arrow_up','H3'),('hexagon','H4')], marks=False) # D=H4
make_4p('d3_c8.png', [('rhombus','Hình 1'),('hexagon','Hình 2'),('rect','Hình 3'),('parallelogram','Hình 4')], marks=True) # B=Hình 2
make_4p('d3_b2c.png', [('isosceles_trap','Hình A'),('circle','Hình B'),('equilateral_tri','Hình C'),('square','Hình D')], marks=True)

make_4p('d4_c7.png', [('rect','H1'),('arrow_up','H2'),('rhombus','H3'),('hexagon','H4')], marks=False) # B=H2 (no center sym)
make_4p('d4_c8.png', [('isosceles_trap','Hình 1'),('parallelogram','Hình 2'),('rhombus','Hình 3'),('square','Hình 4')], marks=True) # D=Hình 4
make_4p('d4_b2c.png', [('parallelogram','Hình A'),('square','Hình B'),('isosceles_trap','Hình C'),('rhombus','Hình D')], marks=True)

make_4p('d5_c7.png', [('rect','H1'),('equilateral_tri','H2'),('isosceles_trap','H3'),('arrow_up','H4')], marks=False) # A=H1
make_4p('d5_c8.png', [('rect','Hình 1'),('parallelogram','Hình 2'),('equilateral_tri','Hình 3'),('isosceles_trap','Hình 4')], marks=True) # C=Hình 3
make_4p('d5_b2c.png', [('hexagon','Hình A'),('parallelogram','Hình B'),('equilateral_tri','Hình C'),('rect','Hình D')], marks=True)

# Word-problem Bài 4 figures for Đề 1..5
# Đề 1: HCN 24x15 + Bồn hoa thoi MP=12, NQ=8
def draw_d1_b4():
    fig, ax = plt.subplots(figsize=(5.4, 3.5), dpi=300)
    ax.add_patch(Rectangle((0,0), 24, 15, facecolor='#F2F3F4', edgecolor='#1B365D', lw=2.0))
    for v,u,w in [((0,0),(1,0),(0,1)),((24,0),(-1,0),(0,1)),((24,15),(-1,0),(0,-1)),((0,15),(1,0),(0,-1))]:
        DF.draw_right_angle(ax, v, u, w, size=1.0)
    M,N,P,Q = (6,7.5),(12,11.5),(18,7.5),(12,3.5)
    ax.add_patch(Polygon([M,N,P,Q], closed=True, facecolor='#D5F5E3', edgecolor='#1E8449', lw=1.9))
    ax.plot([6,18],[7.5,7.5],'--',color='#1E8449',lw=1.3)
    ax.plot([12,12],[3.5,11.5],'--',color='#1E8449',lw=1.3)
    DF.draw_right_angle(ax,(12,7.5),(1,0),(0,1),size=0.75,color='#1E8449',lw=1.1)
    ax.text(-0.6,15.4,'A',fontsize=11.5,fontweight='bold',ha='right')
    ax.text(24.6,15.4,'B',fontsize=11.5,fontweight='bold',ha='left')
    ax.text(24.6,-0.5,'C',fontsize=11.5,fontweight='bold',ha='left',va='top')
    ax.text(-0.6,-0.5,'D',fontsize=11.5,fontweight='bold',ha='right',va='top')
    ax.text(5.4,7.5,'M',fontsize=10.5,fontweight='bold',color='#145A32',ha='right',va='center')
    ax.text(12,12.1,'N',fontsize=10.5,fontweight='bold',color='#145A32',ha='center',va='bottom')
    ax.text(18.6,7.5,'P',fontsize=10.5,fontweight='bold',color='#145A32',ha='left',va='center')
    ax.text(12,2.9,'Q',fontsize=10.5,fontweight='bold',color='#145A32',ha='center',va='top')
    ax.text(12,15.7,'24 m',fontsize=11,fontweight='bold',color='#1B365D',ha='center')
    ax.text(24.8,7.5,'15 m',fontsize=11,fontweight='bold',color='#1B365D',ha='left',va='center')
    ax.annotate('',xy=(18,1.7),xytext=(6,1.7),arrowprops=dict(arrowstyle='<->',lw=1.1,color='#145A32'))
    ax.text(12,1.3,'MP = 12 m',fontsize=9.5,fontweight='bold',color='#145A32',ha='center',va='top')
    ax.annotate('',xy=(19.8,11.5),xytext=(19.8,3.5),arrowprops=dict(arrowstyle='<->',lw=1.1,color='#145A32'))
    ax.text(21.7,7.5,'NQ =\n8 m',fontsize=9.5,fontweight='bold',color='#145A32',ha='center',va='center')
    ax.set_xlim(-2.4,27.8); ax.set_ylim(-1.8,17.2); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR,'d1_b4.png'),dpi=300,bbox_inches='tight',pad_inches=0.04)
    plt.close(fig)

# Đề 2: Hình thang cân AB=16, CD=28, AH=8, AD=BC=10 + Sân vuông 6x6
def draw_d2_b4():
    fig, ax = plt.subplots(figsize=(5.6, 3.0), dpi=300)
    D,C,B,A = (0,0),(28,0),(22,8),(6,8)
    ax.add_patch(Polygon([D,C,B,A], closed=True, facecolor='#E8F8F5', edgecolor='#1B365D', lw=2.0))
    ax.plot([6,6],[8,0],'--',color='#C0392B',lw=1.4)
    DF.draw_right_angle(ax,(6,0),(1,0),(0,1),size=0.8,color='#C0392B',lw=1.2)
    ax.add_patch(Rectangle((12,1.0), 6, 6, facecolor='#FDEBD0', edgecolor='#B9770E', lw=1.8))
    ax.text(15,4.0,'Sân vuông\n6 m × 6 m',fontsize=9.5,fontweight='bold',color='#7E5109',ha='center',va='center')
    ax.text(5.6,8.4,'A',fontsize=11.5,fontweight='bold',ha='right')
    ax.text(22.4,8.4,'B',fontsize=11.5,fontweight='bold',ha='left')
    ax.text(28.5,-0.3,'C',fontsize=11.5,fontweight='bold',ha='left',va='top')
    ax.text(-0.5,-0.3,'D',fontsize=11.5,fontweight='bold',ha='right',va='top')
    ax.text(6.0,-0.4,'H',fontsize=10.5,fontweight='bold',color='#C0392B',ha='center',va='top')
    ax.text(14,8.5,'16 m',fontsize=11,fontweight='bold',color='#1B365D',ha='center')
    ax.text(15.5,-0.9,'28 m',fontsize=11,fontweight='bold',color='#1B365D',ha='center',va='top')
    ax.text(5.4,4.0,'8 m',fontsize=10.5,fontweight='bold',color='#C0392B',ha='right',va='center')
    ax.text(2.1,4.4,'10 m',fontsize=10.5,fontweight='bold',color='#1B365D',ha='right',va='center')
    ax.text(25.9,4.4,'10 m',fontsize=10.5,fontweight='bold',color='#1B365D',ha='left',va='center')
    ax.set_xlim(-2.0,30.0); ax.set_ylim(-2.1,10.0); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR,'d2_b4.png'),dpi=300,bbox_inches='tight',pad_inches=0.04)
    plt.close(fig)

# Đề 3: HCN 18x10 + Lối đi hình bình hành đáy 3m, cao 10m
def draw_d3_b4():
    fig, ax = plt.subplots(figsize=(5.4, 3.2), dpi=300)
    ax.add_patch(Rectangle((0,0), 18, 10, facecolor='#D5F5E3', edgecolor='#1B365D', lw=2.0))
    # Parallelogram path from x=6..9 at bottom to x=9..12 at top
    pts = [(6,0),(9,0),(12,10),(9,10)]
    ax.add_patch(Polygon(pts, closed=True, facecolor='#D5D8DC', edgecolor='#566573', lw=1.8))
    ax.text(9.0,5.0,'Lối đi',fontsize=10,fontweight='bold',color='#2C3E50',ha='center',va='center',rotation=72)
    ax.text(-0.5,10.3,'A',fontsize=11.5,fontweight='bold',ha='right')
    ax.text(18.5,10.3,'B',fontsize=11.5,fontweight='bold',ha='left')
    ax.text(18.5,-0.4,'C',fontsize=11.5,fontweight='bold',ha='left',va='top')
    ax.text(-0.5,-0.4,'D',fontsize=11.5,fontweight='bold',ha='right',va='top')
    ax.text(9,10.6,'18 m',fontsize=11,fontweight='bold',color='#1B365D',ha='center')
    ax.text(18.7,5.0,'10 m',fontsize=11,fontweight='bold',color='#1B365D',ha='left',va='center')
    ax.text(7.5,-0.6,'3 m',fontsize=10.5,fontweight='bold',color='#C0392B',ha='center',va='top')
    ax.annotate('',xy=(9,-0.25),xytext=(6,-0.25),arrowprops=dict(arrowstyle='<->',lw=1.1,color='#C0392B'))
    ax.set_xlim(-1.8,21.5); ax.set_ylim(-1.8,12.0); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR,'d3_b4.png'),dpi=300,bbox_inches='tight',pad_inches=0.04)
    plt.close(fig)

# Đề 4: HCN 22x14 + Hồ nước HCN 8x6 ở giữa
def draw_d4_b4():
    fig, ax = plt.subplots(figsize=(5.4, 3.4), dpi=300)
    ax.add_patch(Rectangle((0,0), 22, 14, facecolor='#F2F3F4', edgecolor='#1B365D', lw=2.0))
    ax.add_patch(Rectangle((7,4), 8, 6, facecolor='#AED6F1', edgecolor='#1F618D', lw=1.8))
    ax.text(11,7,'Hồ nước\n8 m × 6 m',fontsize=10,fontweight='bold',color='#154360',ha='center',va='center')
    for v,u,w in [((0,0),(1,0),(0,1)),((22,0),(-1,0),(0,1)),((22,14),(-1,0),(0,-1)),((0,14),(1,0),(0,-1))]:
        DF.draw_right_angle(ax, v, u, w, size=0.9)
    ax.text(-0.5,14.4,'A',fontsize=11.5,fontweight='bold',ha='right')
    ax.text(22.5,14.4,'B',fontsize=11.5,fontweight='bold',ha='left')
    ax.text(22.5,-0.4,'C',fontsize=11.5,fontweight='bold',ha='left',va='top')
    ax.text(-0.5,-0.4,'D',fontsize=11.5,fontweight='bold',ha='right',va='top')
    ax.text(11,14.6,'22 m',fontsize=11,fontweight='bold',color='#1B365D',ha='center')
    ax.text(22.7,7.0,'14 m',fontsize=11,fontweight='bold',color='#1B365D',ha='left',va='center')
    ax.set_xlim(-2.0,25.5); ax.set_ylim(-1.6,16.0); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR,'d4_b4.png'),dpi=300,bbox_inches='tight',pad_inches=0.04)
    plt.close(fig)

# Đề 5: Hình thoi AC=16, BD=12, cạnh 10 + Bồn cây vuông 4x4 ở giữa
def draw_d5_b4():
    fig, ax = plt.subplots(figsize=(5.4, 3.6), dpi=300)
    A,B,C,D = (-8,0),(0,6),(8,0),(0,-6)
    ax.add_patch(Polygon([A,B,C,D], closed=True, facecolor='#FEF9E7', edgecolor='#1B365D', lw=2.0))
    ax.plot([-8,8],[0,0],'--',color='#7F8C8D',lw=1.2)
    ax.plot([0,0],[-6,6],'--',color='#7F8C8D',lw=1.2)
    # Square 4x4 centered at (0,0): corners (±2, ±2) -> check inside rhombus |x|/8 + |y|/6 = 2/8 + 2/6 = 7/12 < 1!
    ax.add_patch(Rectangle((-2,-2), 4, 4, facecolor='#A9DFBF', edgecolor='#1E8449', lw=1.8))
    ax.text(0,0,'4 m × 4 m',fontsize=9.2,fontweight='bold',color='#145A32',ha='center',va='center')
    ax.text(-8.5,0,'A',fontsize=11.5,fontweight='bold',ha='right',va='center')
    ax.text(0,6.5,'B',fontsize=11.5,fontweight='bold',ha='center',va='bottom')
    ax.text(8.5,0,'C',fontsize=11.5,fontweight='bold',ha='left',va='center')
    ax.text(0,-6.6,'D',fontsize=11.5,fontweight='bold',ha='center',va='top')
    ax.text(4.6,3.5,'10 m',fontsize=10.5,fontweight='bold',color='#1B365D',ha='left')
    ax.text(-4.6,3.5,'10 m',fontsize=10.5,fontweight='bold',color='#1B365D',ha='right')
    ax.annotate('',xy=(8,-7.8),xytext=(-8,-7.8),arrowprops=dict(arrowstyle='<->',lw=1.1,color='#C0392B'))
    ax.text(0,-8.1,'AC = 16 m',fontsize=10,fontweight='bold',color='#C0392B',ha='center',va='top')
    ax.annotate('',xy=(9.6,6),xytext=(9.6,-6),arrowprops=dict(arrowstyle='<->',lw=1.1,color='#C0392B'))
    ax.text(10.0,0,'BD =\n12 m',fontsize=10,fontweight='bold',color='#C0392B',ha='left',va='center')
    ax.set_xlim(-10.0,13.0); ax.set_ylim(-9.6,7.6); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR,'d5_b4.png'),dpi=300,bbox_inches='tight',pad_inches=0.04)
    plt.close(fig)

draw_d1_b4(); draw_d2_b4(); draw_d3_b4(); draw_d4_b4(); draw_d5_b4()
print("ALL 20 FIGURES FOR 5 TOAN 6 EXAMS DRAWN!")

# ==============================================================================
# 3. COMPACT 2-PAGE EXAM + 2-PAGE ANSWER KEY BUILDER FOR TOÁN 6
# ==============================================================================
sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan9'))
import build_toan9_compact as C9

def build_one_exam(spec):
    T.FIG_DIR = FIG_DIR
    doc = C9.setup_compact_doc_9("Môn: Toán 6")
    # Masthead for Lớp 6
    tbl = doc.add_table(rows=1, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_grid_borders(tbl, color="404040", sz="4")
    c0, c1 = tbl.cell(0, 0), tbl.cell(0, 1)
    c0.width = Cm(6.6); c1.width = Cm(11.4)
    T.set_cell_margins(c0, 35, 35, 60, 60); T.set_cell_margins(c1, 35, 35, 60, 60)
    c0.vertical_alignment = WD_ALIGN_VERTICAL.CENTER; c1.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
    p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(0); p0.paragraph_format.line_spacing = 1.05
    T.format_run(p0.add_run("UBND XÃ XUÂN ĐÔNG\n"), size_pt=10.5)
    T.format_run(p0.add_run("TRƯỜNG THCS TRẦN PHÚ\n"), size_pt=11, bold=True)
    T.format_run(p0.add_run(spec['label_upper']), size_pt=11, bold=True)
    p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1.paragraph_format.space_after = Pt(0); p1.paragraph_format.line_spacing = 1.05
    T.format_run(p1.add_run("KIỂM TRA ĐÁNH GIÁ CUỐI HỌC KÌ I – NĂM HỌC 2026 – 2027\n"), size_pt=11.5, bold=True)
    T.format_run(p1.add_run("Môn: Toán – Lớp 6  |  "), size_pt=11, bold=True)
    T.format_run(p1.add_run("Thời gian: 90 phút (không kể thời gian giao đề)"), size_pt=10.5, italic=True)
    p_st = doc.add_paragraph(); p_st.paragraph_format.space_before = Pt(2); p_st.paragraph_format.space_after = Pt(2)
    T.format_run(p_st.add_run("Họ và tên học sinh: ........................................................................   Lớp: 6/....   SBD: ............"), size_pt=11)

    C9.add_sec_hd(doc, "I. PHẦN TRẮC NGHIỆM (3,0 điểm) — Khoanh tròn chữ cái trước câu trả lời đúng nhất:")

    for idx, q in enumerate(spec['mcqs'], 1):
        C9.add_p(doc, q['stem'], bold_prefix=f"Câu {idx}. ", keep_with_next=True)
        if q.get('fig'):
            p_im = doc.add_paragraph()
            p_im.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p_im.paragraph_format.space_before = Pt(1)
            p_im.paragraph_format.space_after = Pt(1)
            p_im.paragraph_format.keep_with_next = True
            p_im.add_run().add_picture(os.path.join(FIG_DIR, q['fig']), width=Cm(12.2))
        C9.add_mcq_compact(doc, q['opts'], cols=q.get('cols', 4))

    C9.add_sec_hd(doc, "II. PHẦN TỰ LUẬN (7,0 điểm)")

    # Bài 1
    C9.add_p(doc, "(1,5 điểm)", bold_prefix="Bài 1. ", sb=2, sa=1, keep_with_next=True)
    for pref, txt in spec['b1']:
        C9.add_p(doc, txt, bold_prefix=pref, indent_cm=0.35)

    # Bài 2
    C9.add_p(doc, "(2,0 điểm)", bold_prefix="Bài 2. ", sb=2, sa=1, keep_with_next=True)
    C9.add_p(doc, spec['b2a'], bold_prefix="a) ", indent_cm=0.35)
    C9.add_p(doc, spec['b2b'], bold_prefix="b) ", indent_cm=0.35)
    C9.add_p(doc, spec['b2c'], bold_prefix="c) ", indent_cm=0.35, keep_with_next=True)
    p_im2 = doc.add_paragraph(); p_im2.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_im2.paragraph_format.space_before = Pt(1); p_im2.paragraph_format.space_after = Pt(1)
    p_im2.add_run().add_picture(os.path.join(FIG_DIR, spec['b2c_fig']), width=Cm(12.2))
    C9.add_p(doc, spec['b2d'], bold_prefix="d) ", indent_cm=0.35)

    # Bài 3
    C9.add_p(doc, "(1,0 điểm) " + spec['b3'], bold_prefix="Bài 3. ", sb=2.5, sa=1)

    # Bài 4 (side figure!)
    C9.add_problem_with_side_fig(
        doc, "Bài 4. ", "(1,5 điểm) " + spec['b4_stem'], spec['b4_subs'],
        spec['b4_fig'], fig_w_cm=6.0
    )

    # Bài 5 (VDC thực tế)
    C9.add_p(doc, "(1,0 điểm) " + spec['b5_stem'], bold_prefix="Bài 5. ", sb=2.5, sa=1, keep_with_next=True)
    for pref, txt in spec['b5_subs']:
        C9.add_p(doc, txt, bold_prefix=pref, indent_cm=0.35)

    C9.add_end_compact(doc)

    # Answer Key (compact 2 pages)
    doc.add_page_break()
    p_hd = doc.add_paragraph(); p_hd.alignment = WD_ALIGN_PARAGRAPH.CENTER; p_hd.paragraph_format.space_after = Pt(2)
    T.format_run(p_hd.add_run("HƯỚNG DẪN CHẤM VÀ THANG ĐIỂM CHI TIẾT\n"), size_pt=12.5, bold=True)
    T.format_run(p_hd.add_run(f"{spec['label_upper']} – MÔN TOÁN LỚP 6 – HỌC KÌ I (2026 – 2027)"), size_pt=11, bold=True, italic=True)

    C9.add_sec_hd(doc, "I. PHẦN TRẮC NGHIỆM (3,0 điểm — Mỗi câu trả lời đúng được 0,25 điểm)")
    tbl_m = doc.add_table(rows=2, cols=13); tbl_m.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_grid_borders(tbl_m)
    for ci, (h, v) in enumerate(zip(["Câu"] + [str(i) for i in range(1,13)], ["Đáp án"] + spec['mcq_ans'])):
        ct, cb = tbl_m.cell(0, ci), tbl_m.cell(1, ci)
        w = Cm(2.0) if ci == 0 else Cm(16.0/12)
        ct.width = w; cb.width = w
        T.set_cell_margins(ct, 35, 35, 20, 20); T.set_cell_margins(cb, 35, 35, 20, 20)
        T.set_cell_shading(ct, "E8EEF5")
        if ci == 0: T.set_cell_shading(cb, "F2F2F2")
        pt = ct.paragraphs[0]; pt.alignment = WD_ALIGN_PARAGRAPH.CENTER; pt.paragraph_format.space_after = Pt(0)
        T.format_run(pt.add_run(h), size_pt=10.5, bold=True)
        pb = cb.paragraphs[0]; pb.alignment = WD_ALIGN_PARAGRAPH.CENTER; pb.paragraph_format.space_after = Pt(0)
        T.format_run(pb.add_run(v), size_pt=11, bold=True)
    T.prevent_row_split(tbl_m.rows[0]); T.prevent_row_split(tbl_m.rows[1])

    C9.add_sec_hd(doc, "II. PHẦN TỰ LUẬN (7,0 điểm)")
    tbl_t = doc.add_table(rows=1, cols=3); tbl_t.alignment = WD_TABLE_ALIGNMENT.CENTER
    T.set_table_grid_borders(tbl_t)
    widths = [Cm(2.1), Cm(14.0), Cm(1.9)]
    hdr = tbl_t.rows[0]; T.repeat_header_row(hdr); T.prevent_row_split(hdr)
    for ci, ht in enumerate(["Bài / Ý", "Nội dung đáp án chi tiết", "Điểm"]):
        cell = hdr.cells[ci]; cell.width = widths[ci]
        T.set_cell_shading(cell, "E8EEF5"); T.set_cell_margins(cell, 45, 45, 60, 60)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
        T.format_run(p.add_run(ht), size_pt=11, bold=True)

    for label, steps in spec['tl_rows']:
        first_idx = len(tbl_t.rows)
        for s_idx, (content, pt_str) in enumerate(steps):
            r = tbl_t.add_row(); T.prevent_row_split(r)
            for ci in range(3):
                r.cells[ci].width = widths[ci]; T.set_cell_margins(r.cells[ci], 35, 35, 60, 60)
                r.cells[ci].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if s_idx == 0:
                p0 = r.cells[0].paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(0)
                T.format_run(p0.add_run(label), size_pt=10.5, bold=True)
            c1 = r.cells[1]; p1 = c1.paragraphs[0]; p1.paragraph_format.space_after = Pt(1); p1.paragraph_format.line_spacing = 1.1
            lines = content.split('\n')
            T.add_text_with_math(p1, lines[0], default_size_pt=11)
            for ex in lines[1:]:
                C9.add_p(c1, ex, size_pt=11, sb=0.5, sa=0.5)
            p2 = r.cells[2].paragraphs[0]; p2.alignment = WD_ALIGN_PARAGRAPH.CENTER; p2.paragraph_format.space_after = Pt(0)
            T.format_run(p2.add_run(pt_str), size_pt=10.5, bold=True)
        if len(steps) > 1:
            tbl_t.cell(first_idx, 0).merge(tbl_t.cell(first_idx + len(steps) - 1, 0))

    rtot = tbl_t.add_row(); T.prevent_row_split(rtot)
    rtot.cells[0].merge(rtot.cells[1])
    T.set_cell_shading(rtot.cells[0], "F2F2F2"); T.set_cell_shading(rtot.cells[2], "F2F2F2")
    T.set_cell_margins(rtot.cells[0], 45, 45, 60, 60); T.set_cell_margins(rtot.cells[2], 45, 45, 60, 60)
    pt0 = rtot.cells[0].paragraphs[0]; pt0.alignment = WD_ALIGN_PARAGRAPH.RIGHT; pt0.paragraph_format.space_after = Pt(0)
    T.format_run(pt0.add_run("TỔNG ĐIỂM PHẦN TỰ LUẬN (Toàn bài: 10,0 điểm)"), size_pt=11, bold=True)
    pt2 = rtot.cells[2].paragraphs[0]; pt2.alignment = WD_ALIGN_PARAGRAPH.CENTER; pt2.paragraph_format.space_after = Pt(0)
    T.format_run(pt2.add_run("7,0 đ"), size_pt=11, bold=True)

    p_note = doc.add_paragraph(); p_note.paragraph_format.space_before = Pt(4); p_note.paragraph_format.space_after = Pt(5)
    T.format_run(p_note.add_run("Lưu ý chung: "), size_pt=10.5, bold=True, italic=True)
    T.format_run(p_note.add_run("Học sinh giải theo cách khác nhưng lập luận chặt chẽ, kết quả chính xác vẫn cho điểm tối đa tương ứng từng phần."), size_pt=10.5, italic=True)

    sig = doc.add_table(rows=1, cols=2); sig.alignment = WD_TABLE_ALIGNMENT.CENTER; T.set_table_no_borders(sig)
    sig.columns[0].width = Cm(9.0); sig.columns[1].width = Cm(9.0)
    s0 = sig.cell(0, 0).paragraphs[0]; s0.alignment = WD_ALIGN_PARAGRAPH.CENTER
    T.format_run(s0.add_run("DUYỆT CỦA TỔ TRƯỞNG CHUYÊN MÔN\n\n\n"), size_pt=11, bold=True)
    T.format_run(s0.add_run("Hoàng Tấn Thiên"), size_pt=11, bold=True)
    s1 = sig.cell(0, 1).paragraphs[0]; s1.alignment = WD_ALIGN_PARAGRAPH.CENTER
    T.format_run(s1.add_run("GIÁO VIÊN RA ĐỀ\n\n\n"), size_pt=11, bold=True)
    T.format_run(s1.add_run("..........................................."), size_pt=11, italic=True)
    T.prevent_row_split(sig.rows[0])

    out_path = os.path.join(OUT_DIR, spec['filename'])
    doc.save(out_path)
    print("Saved:", out_path)


# ==============================================================================
# 4. SPECIFICATIONS FOR 5 DISTINCT TOÁN 6 EXAMS (Đề 1 .. Đề 5)
# ==============================================================================
EXAMS = [
    # ---------- ĐỀ 1 ----------
    {
        'filename': 'De_1_Toan_6_HKI_2026_2027.docx',
        'label_upper': 'ĐỀ 1',
        'mcq_ans': ['C','A','D','B','A','D','B','C','D','A','B','C'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Số phần tử của tập hợp $C = \{5; 10; 15; 20; 25; 30\}$ là", 'opts': [("A.","$5$."),("B.","$7$."),("C.","$6$."),("D.","$8$.")]},
            {'stem': r"Kết quả của phép tính $(-14) \cdot (-5)$ là", 'opts': [("A.","$70$."),("B.","$-70$."),("C.","$-19$."),("D.","$19$.")]},
            {'stem': r"Trong các số sau, số chia hết cho $3$ là", 'opts': [("A.","$412$."),("B.","$536$."),("C.","$704$."),("D.","$825$.")]},
            {'stem': r"Số đối của $-43$ là", 'opts': [("A.","$-43$."),("B.","$43$."),("C.","$34$."),("D.","$-34$.")]},
            {'stem': r"Số liền trước của số nguyên $-16$ là", 'opts': [("A.","$-17$."),("B.","$-15$."),("C.","$15$."),("D.","$17$.")]},
            {'stem': r"Sắp xếp các số nguyên $-13; 4; 0; -7$ theo thứ tự tăng dần là", 'opts': [("A.","$-7; -13; 0; 4$."),("B.","$4; 0; -7; -13$."),("C.","$0; -7; -13; 4$."),("D.","$-13; -7; 0; 4$.")], 'cols': 2},
            {'stem': "Quan sát bốn hình vẽ sau, hình có tâm đối xứng là", 'fig': 'd1_c7.png', 'opts': [("A.","H1."),("B.","H2."),("C.","H3."),("D.","H4.")]},
            {'stem': "Trong các hình vẽ dưới đây, hình có dạng hình vuông là", 'fig': 'd1_c8.png', 'opts': [("A.","Hình 1."),("B.","Hình 2."),("C.","Hình 3."),("D.","Hình 4.")]},
            {'stem': "Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái không có trục đối xứng là", 'opts': [("A.","Chữ H."),("B.","Chữ A."),("C.","Chữ X."),("D.","Chữ S.")]},
            {'stem': r"Phân tích số $150$ ra thừa số nguyên tố ta được kết quả là", 'opts': [("A.",r"$2 \cdot 3 \cdot 5^2$."),("B.",r"$2^2 \cdot 3 \cdot 5$."),("C.",r"$6 \cdot 5^2$."),("D.",r"$2 \cdot 3^2 \cdot 5$.")]},
            {'stem': r"Một khu đất hình chữ nhật có chiều dài $18\text{ m}$ và chiều rộng $12\text{ m}$. Chu vi khu đất đó là", 'opts': [("A.",r"$216\text{ m}$."),("B.",r"$60\text{ m}$."),("C.",r"$60\text{ m}^2$."),("D.",r"$216\text{ m}^2$.")]},
            {'stem': r"Nhiệt độ trong phòng thí nghiệm đang là $3^\circ\text{C}$. Người ta hạ nhiệt độ giảm đi $9^\circ\text{C}$. Nhiệt độ sau khi hạ là", 'opts': [("A.",r"$12^\circ\text{C}$."),("B.",r"$6^\circ\text{C}$."),("C.",r"$-6^\circ\text{C}$."),("D.",r"$-12^\circ\text{C}$.")]},
        ],
        'b1': [
            ("a) ", r"Viết tập hợp $A = \{x \in \mathbb{N} \mid 8 \le x < 14\}$ bằng cách liệt kê các phần tử."),
            ("b) ", r"Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-21; 16; 0; -38; -4; 7$."),
            ("c) ", r"Tìm số đối của các số nguyên sau: $54$ và $-81$."),
        ],
        'b2a': r"Tính hợp lí: $(-42) \cdot 35 + 42 \cdot (-65) + 500$.",
        'b2b': r"Thực hiện phép tính: $4^6 : 4^4 + 2^3 \cdot [60 - (12 - 5)^2] - 2026^0$.",
        'b2c': "Quan sát bốn hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?",
        'b2c_fig': 'd1_b2c.png',
        'b2d': r"Viết tập hợp $E$ gồm các số nguyên $x$ thỏa mãn $-5 < x \le 1$ bằng cách liệt kê các phần tử, rồi chỉ ra số nguyên nhỏ nhất và lớn nhất của tập hợp $E$.",
        'b3': r"Hội trường của một trường THCS có khoảng từ $220$ đến $280$ chiếc ghế. Nếu xếp số ghế đó thành từng hàng $8$ ghế, $10$ ghế hoặc $12$ ghế thì đều vừa đủ hàng. Tính số chiếc ghế có trong hội trường đó.",
        'b4_stem': r"Một sân trường hình chữ nhật $ABCD$ có chiều dài $AB = 24\text{ m}$, chiều rộng $BC = 15\text{ m}$. Ở giữa sân có một bồn hoa hình thoi $MNPQ$ với hai đường chéo $MP = 12\text{ m}$, $NQ = 8\text{ m}$ (hình vẽ). Phần còn lại được lát gạch.",
        'b4_subs': [
            ("a) ", r"Tính chu vi và diện tích sân trường hình chữ nhật $ABCD$."),
            ("b) ", r"Tính diện tích bồn hoa hình thoi $MNPQ$ và diện tích phần lát gạch."),
            ("c) ", r"Biết chi phí lát gạch là $100\text{ }000$ đồng/$\text{m}^2$ và trồng hoa là $75\text{ }000$ đồng/$\text{m}^2$. Tính tổng số tiền cần chi trả."),
        ],
        'b4_fig': 'd1_b4.png',
        'b5_stem': r"Trong kì thi trắc nghiệm Tin học gồm $30$ câu hỏi, mỗi câu trả lời đúng được $+4$ điểm, mỗi câu trả lời sai bị $-1$ điểm, mỗi câu bỏ qua được $0$ điểm.",
        'b5_subs': [
            ("a) ", r"Bạn Hà trả lời đúng $20$ câu, sai $6$ câu và bỏ qua $4$ câu. Tính số điểm bạn Hà đạt được."),
            ("b) ", r"Bạn An trả lời hết cả $30$ câu (không bỏ qua câu nào) và đạt tổng cộng $85$ điểm. Hỏi bạn An đã trả lời đúng bao nhiêu câu và sai bao nhiêu câu?"),
        ],
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"$A = \{8; 9; 10; 11; 12; 13\}$", "0,50")]),
            ("Bài 1b\n(0,5 đ)", [(r"Thứ tự tăng dần: $-38; -21; -4; 0; 7; 16$.", "0,50")]),
            ("Bài 1c\n(0,5 đ)", [(r"Số đối của $54$ là $-54$.", "0,25"), (r"Số đối của $-81$ là $81$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$(-42)\cdot 35 + 42\cdot(-65) + 500 = 42\cdot[(-35)+(-65)] + 500$", "0,25"), (r"$= 42\cdot(-100) + 500 = -4200 + 500 = -3700$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$4^6:4^4 + 2^3\cdot[60 - (12-5)^2] - 2026^0 = 4^2 + 8\cdot[60 - 7^2] - 1$", "0,25"), (r"$= 16 + 8\cdot(60-49) - 1 = 16 + 8\cdot 11 - 1 = 103$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [("Các hình có trục đối xứng: Hình A, Hình B, Hình D.", "0,25"), ("Các hình có tâm đối xứng: Hình A, Hình C, Hình D.", "0,25")]),
            ("Bài 2d\n(0,5 đ)", [(r"$E = \{-4; -3; -2; -1; 0; 1\}$", "0,25"), (r"Số nhỏ nhất là $-4$; số lớn nhất là $1$.", "0,25")]),
            ("Bài 3\n(1,0 đ)", [
                (r"Gọi số ghế là $x$ ($x \in \mathbb{N}^*$, $220 \le x \le 280$). Do $x \vdots 8, 10, 12$ nên $x \in \text{BC}(8, 10, 12)$.", "0,25"),
                (r"$8 = 2^3$; $10 = 2\cdot 5$; $12 = 2^2\cdot 3 \Rightarrow \text{BCNN}(8, 10, 12) = 2^3\cdot 3\cdot 5 = 120$.", "0,25"),
                (r"$\text{BC}(8, 10, 12) = \{0; 120; 240; 360; \dots\}$.", "0,25"),
                (r"Vì $220 \le x \le 280$ nên $x = 240$. Vậy hội trường có $240$ chiếc ghế.", "0,25"),
            ]),
            ("Bài 4a\n(0,5 đ)", [(r"Chu vi $ABCD$: $2\cdot(24+15) = 78\text{ (m)}$.", "0,25"), (r"Diện tích $ABCD$: $24\cdot 15 = 360\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4b\n(0,5 đ)", [(r"Diện tích bồn hoa $MNPQ$: $\frac{1}{2}\cdot 12\cdot 8 = 48\text{ (m}^2\text{)}$.", "0,25"), (r"Diện tích phần lát gạch: $360 - 48 = 312\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"Tiền lát gạch: $312\cdot 100\text{ }000 = 31\text{ }200\text{ }000$ đ; tiền trồng hoa: $48\cdot 75\text{ }000 = 3\text{ }600\text{ }000$ đ.", "0,25"), (r"Tổng số tiền: $31\text{ }200\text{ }000 + 3\text{ }600\text{ }000 = 34\text{ }800\text{ }000$ (đồng).", "0,25")]),
            ("Bài 5a\n(0,4 đ)", [(r"Điểm của Hà: $20\cdot 4 + 6\cdot(-1) + 4\cdot 0 = 80 - 6 = 74$ (điểm).", "0,40")]),
            ("Bài 5b\n(0,6 đ)", [
                (r"Giả sử An đúng cả $30$ câu thì được $30\cdot 4 = 120$ điểm; thực tế hụt $120 - 85 = 35$ điểm.", "0,20"),
                (r"Thay $1$ câu đúng bằng $1$ câu sai, điểm giảm: $4 - (-1) = 5$ điểm.", "0,20"),
                (r"Số câu sai: $35 : 5 = 7$ (câu); số câu đúng: $30 - 7 = 23$ (câu).", "0,20"),
            ]),
        ]
    },
    # ---------- ĐỀ 2 ----------
    {
        'filename': 'De_2_Toan_6_HKI_2026_2027.docx',
        'label_upper': 'ĐỀ 2',
        'mcq_ans': ['A','D','B','C','B','A','C','A','D','C','D','B'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Cho tập hợp $M = \{2; 5; 8; 11; 14\}$. Khẳng định nào sau đây là đúng?", 'opts': [("A.",r"$11 \in M$."),("B.",r"$5 \notin M$."),("C.",r"$9 \in M$."),("D.",r"$14 \notin M$.")]},
            {'stem': r"Kết quả của phép tính $(-84) : 7$ là", 'opts': [("A.","$12$."),("B.","$-14$."),("C.","$14$."),("D.","$-12$.")]},
            {'stem': r"Trong các số sau, số chia hết cho $9$ là", 'opts': [("A.","$235$."),("B.","$648$."),("C.","$512$."),("D.","$719$.")]},
            {'stem': r"Số đối của $67$ là", 'opts': [("A.","$76$."),("B.","$-76$."),("C.","$-67$."),("D.","$67$.")]},
            {'stem': r"Số liền sau của số nguyên $-28$ là", 'opts': [("A.","$-29$."),("B.","$-27$."),("C.","$27$."),("D.","$29$.")]},
            {'stem': r"Sắp xếp các số nguyên $-6; 9; 0; -15$ theo thứ tự giảm dần là", 'opts': [("A.","$9; 0; -6; -15$."),("B.","$-15; -6; 0; 9$."),("C.","$9; 0; -15; -6$."),("D.","$-6; -15; 0; 9$.")], 'cols': 2},
            {'stem': "Quan sát bốn hình vẽ sau, hình không có tâm đối xứng là", 'fig': 'd2_c7.png', 'opts': [("A.","H1."),("B.","H2."),("C.","H3."),("D.","H4.")]},
            {'stem': "Trong các hình vẽ dưới đây, hình có dạng tam giác đều là", 'fig': 'd2_c8.png', 'opts': [("A.","Hình 1."),("B.","Hình 2."),("C.","Hình 3."),("D.","Hình 4.")]},
            {'stem': "Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái có trục đối xứng là", 'opts': [("A.","Chữ N."),("B.","Chữ S."),("C.","Chữ Z."),("D.","Chữ M.")]},
            {'stem': r"Phân tích số $210$ ra thừa số nguyên tố ta được kết quả là", 'opts': [("A.",r"$2 \cdot 3 \cdot 35$."),("B.",r"$6 \cdot 5 \cdot 7$."),("C.",r"$2 \cdot 3 \cdot 5 \cdot 7$."),("D.",r"$2^2 \cdot 5 \cdot 7$.")]},
            {'stem': r"Một hình bình hành có độ dài cạnh đáy $16\text{ cm}$ và chiều cao tương ứng $9\text{ cm}$. Diện tích hình bình hành đó là", 'opts': [("A.",r"$50\text{ cm}^2$."),("B.",r"$72\text{ cm}^2$."),("C.",r"$144\text{ cm}$."),("D.",r"$144\text{ cm}^2$.")]},
            {'stem': r"Một thợ lặn đang ở độ sâu $-18\text{ m}$ (so với mực nước biển), sau đó lặn thêm $12\text{ m}$ nữa. Độ cao mới của thợ lặn là", 'opts': [("A.",r"$-6\text{ m}$."),("B.",r"$-30\text{ m}$."),("C.",r"$30\text{ m}$."),("D.",r"$6\text{ m}$.")]},
        ],
        'b1': [
            ("a) ", r"Viết tập hợp $B = \{x \in \mathbb{N}^* \mid x \le 7\}$ bằng cách liệt kê các phần tử."),
            ("b) ", r"Sắp xếp các số nguyên sau theo thứ tự giảm dần: $-19; 25; 0; -41; 6; -8$."),
            ("c) ", r"Tìm số đối của các số nguyên sau: $-72$ và $39$."),
        ],
        'b2a': r"Tính hợp lí: $(-55) \cdot 63 - 55 \cdot 37 + 300$.",
        'b2b': r"Thực hiện phép tính: $6^5 : 6^3 + 3^2 \cdot [42 - (10 - 4)^2] - 2026^0$.",
        'b2c': "Quan sát bốn hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?",
        'b2c_fig': 'd2_b2c.png',
        'b2d': r"Viết tập hợp $P$ gồm các số nguyên $x$ thỏa mãn $-4 \le x < 4$ bằng cách liệt kê các phần tử, rồi tính tổng các phần tử của tập hợp $P$.",
        'b3': r"Một cửa hàng văn phòng phẩm muốn chia đều $96$ bút bi xanh, $72$ bút bi đỏ và $48$ bút chì vào các hộp quà giống hệt nhau. Hỏi có thể chia được nhiều nhất bao nhiêu hộp quà? Khi đó mỗi hộp có bao nhiêu bút mỗi loại?",
        'b4_stem': r"Một khu vườn hình thang cân $ABCD$ có đáy nhỏ $AB = 16\text{ m}$, đáy lớn $CD = 28\text{ m}$, chiều cao $AH = 8\text{ m}$ và hai cạnh bên $AD = BC = 10\text{ m}$ (hình vẽ). Bên trong có một sân vuông cạnh $6\text{ m}$, phần đất còn lại trồng hoa.",
        'b4_subs': [
            ("a) ", r"Tính chu vi và diện tích khu vườn hình thang cân $ABCD$."),
            ("b) ", r"Tính diện tích sân vuông và diện tích phần đất trồng hoa."),
            ("c) ", r"Chi phí làm hàng rào quanh khu vườn là $120\text{ }000$ đồng/$\text{m}$ và chi phí trồng hoa là $30\text{ }000$ đồng/$\text{m}^2$. Tính tổng số tiền cần chi trả."),
        ],
        'b4_fig': 'd2_b4.png',
        'b5_stem': r"Một nhân viên giao hàng công nghệ được trả $+15\text{ }000$ đồng cho mỗi đơn giao đúng giờ và bị trừ $-10\text{ }000$ đồng cho mỗi đơn giao trễ.",
        'b5_subs': [
            ("a) ", r"Hôm qua anh Hùng giao $18$ đơn đúng giờ và $2$ đơn trễ. Tính số tiền anh Hùng nhận được."),
            ("b) ", r"Trong hai ngày cuối tuần, anh Hùng giao tổng cộng $40$ đơn hàng và nhận được $450\text{ }000$ đồng. Hỏi anh đã giao bao nhiêu đơn đúng giờ và bao nhiêu đơn bị trễ?"),
        ],
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"$B = \{1; 2; 3; 4; 5; 6; 7\}$", "0,50")]),
            ("Bài 1b\n(0,5 đ)", [(r"Thứ tự giảm dần: $25; 6; 0; -8; -19; -41$.", "0,50")]),
            ("Bài 1c\n(0,5 đ)", [(r"Số đối của $-72$ là $72$.", "0,25"), (r"Số đối của $39$ là $-39$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$(-55)\cdot 63 - 55\cdot 37 + 300 = (-55)\cdot(63 + 37) + 300$", "0,25"), (r"$= (-55)\cdot 100 + 300 = -5500 + 300 = -5200$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$6^5:6^3 + 3^2\cdot[42 - (10-4)^2] - 2026^0 = 6^2 + 9\cdot[42 - 6^2] - 1$", "0,25"), (r"$= 36 + 9\cdot(42-36) - 1 = 36 + 54 - 1 = 89$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [("Các hình có trục đối xứng: Hình A, Hình B, Hình C.", "0,25"), ("Các hình có tâm đối xứng: Hình A, Hình C, Hình D.", "0,25")]),
            ("Bài 2d\n(0,5 đ)", [(r"$P = \{-4; -3; -2; -1; 0; 1; 2; 3\}$", "0,25"), (r"Tổng các phần tử: $(-4) + [(-3)+3] + [(-2)+2] + [(-1)+1] + 0 = -4$.", "0,25")]),
            ("Bài 3\n(1,0 đ)", [
                (r"Gọi số hộp nhiều nhất là $x$ ($x \in \mathbb{N}^*$). Ta có $x = \text{ƯCLN}(96, 72, 48)$.", "0,25"),
                (r"$96 = 2^5\cdot 3$; $72 = 2^3\cdot 3^2$; $48 = 2^4\cdot 3$.", "0,25"),
                (r"$\text{ƯCLN}(96, 72, 48) = 2^3\cdot 3 = 24$. Chia được nhiều nhất $24$ hộp.", "0,25"),
                (r"Mỗi hộp có: $96:24 = 4$ bút xanh; $72:24 = 3$ bút đỏ; $48:24 = 2$ bút chì.", "0,25"),
            ]),
            ("Bài 4a\n(0,5 đ)", [(r"Chu vi $ABCD$: $16 + 28 + 10 + 10 = 64\text{ (m)}$.", "0,25"), (r"Diện tích $ABCD$: $\frac{(16+28)\cdot 8}{2} = 176\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4b\n(0,5 đ)", [(r"Diện tích sân vuông: $6^2 = 36\text{ (m}^2\text{)}$.", "0,25"), (r"Diện tích phần trồng hoa: $176 - 36 = 140\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"Tiền hàng rào: $64\cdot 120\text{ }000 = 7\text{ }680\text{ }000$ đ; tiền hoa: $140\cdot 30\text{ }000 = 4\text{ }200\text{ }000$ đ.", "0,25"), (r"Tổng số tiền: $7\text{ }680\text{ }000 + 4\text{ }200\text{ }000 = 11\text{ }880\text{ }000$ (đồng).", "0,25")]),
            ("Bài 5a\n(0,4 đ)", [(r"Tiền anh Hùng nhận hôm qua: $18\cdot 15\text{ }000 + 2\cdot(-10\text{ }000) = 270\text{ }000 - 20\text{ }000 = 250\text{ }000$ (đồng).", "0,40")]),
            ("Bài 5b\n(0,6 đ)", [
                (r"Giả sử cả $40$ đơn đều đúng giờ thì nhận $40\cdot 15\text{ }000 = 600\text{ }000$ đ; hụt $600\text{ }000 - 450\text{ }000 = 150\text{ }000$ đ.", "0,20"),
                (r"Mỗi đơn trễ làm giảm: $15\text{ }000 - (-10\text{ }000) = 25\text{ }000$ (đồng).", "0,20"),
                (r"Số đơn trễ: $150\text{ }000 : 25\text{ }000 = 6$ (đơn); số đơn đúng giờ: $40 - 6 = 34$ (đơn).", "0,20"),
            ]),
        ]
    },
    # ---------- ĐỀ 3 ----------
    {
        'filename': 'De_3_Toan_6_HKI_2026_2027.docx',
        'label_upper': 'ĐỀ 3',
        'mcq_ans': ['B','C','A','D','C','B','D','B','A','D','C','A'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Số phần tử của tập hợp $D = \{1; 4; 7; 10; 13; 16; 19; 22\}$ là", 'opts': [("A.","$7$."),("B.","$8$."),("C.","$9$."),("D.","$6$.")]},
            {'stem': r"Kết quả của phép tính $(-16) \cdot 5$ là", 'opts': [("A.","$80$."),("B.","$-21$."),("C.","$-80$."),("D.","$21$.")]},
            {'stem': r"Trong các số sau, số chia hết cho cả $2$ và $5$ là", 'opts': [("A.","$940$."),("B.","$525$."),("C.","$614$."),("D.","$308$.")]},
            {'stem': r"Số đối của $-95$ là", 'opts': [("A.","$-95$."),("B.","$-59$."),("C.","$59$."),("D.","$95$.")]},
            {'stem': r"Số liền trước của số nguyên $-50$ là", 'opts': [("A.","$-49$."),("B.","$49$."),("C.","$-51$."),("D.","$51$.")]},
            {'stem': r"Sắp xếp các số nguyên $-20; 3; 0; -9$ theo thứ tự tăng dần là", 'opts': [("A.","$-9; -20; 0; 3$."),("B.","$-20; -9; 0; 3$."),("C.","$3; 0; -9; -20$."),("D.","$0; -9; -20; 3$.")], 'cols': 2},
            {'stem': "Quan sát bốn hình vẽ sau, hình có tâm đối xứng là", 'fig': 'd3_c7.png', 'opts': [("A.","H1."),("B.","H2."),("C.","H3."),("D.","H4.")]},
            {'stem': "Trong các hình vẽ dưới đây, hình có dạng lục giác đều là", 'fig': 'd3_c8.png', 'opts': [("A.","Hình 1."),("B.","Hình 2."),("C.","Hình 3."),("D.","Hình 4.")]},
            {'stem': "Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái không có trục đối xứng là", 'opts': [("A.","Chữ N."),("B.","Chữ O."),("C.","Chữ T."),("D.","Chữ W.")]},
            {'stem': r"Phân tích số $240$ ra thừa số nguyên tố ta được kết quả là", 'opts': [("A.",r"$2^3 \cdot 3 \cdot 10$."),("B.",r"$16 \cdot 3 \cdot 5$."),("C.",r"$2^3 \cdot 3^2 \cdot 5$."),("D.",r"$2^4 \cdot 3 \cdot 5$.")]},
            {'stem': r"Một hình vuông có chu vi bằng $52\text{ cm}$. Độ dài cạnh của hình vuông đó là", 'opts': [("A.",r"$12\text{ cm}$."),("B.",r"$14\text{ cm}$."),("C.",r"$13\text{ cm}$."),("D.",r"$26\text{ cm}$.")]},
            {'stem': r"Lúc sáng sớm nhiệt độ ở Sa Pa là $-1^\circ\text{C}$. Đến trưa nhiệt độ tăng thêm $8^\circ\text{C}$. Nhiệt độ buổi trưa là", 'opts': [("A.",r"$7^\circ\text{C}$."),("B.",r"$9^\circ\text{C}$."),("C.",r"$-7^\circ\text{C}$."),("D.",r"$-9^\circ\text{C}$.")]},
        ],
        'b1': [
            ("a) ", r"Viết tập hợp $A = \{x \in \mathbb{N} \mid 10 < x \le 16\}$ bằng cách liệt kê các phần tử."),
            ("b) ", r"Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-14; 32; 0; -45; -2; 11$."),
            ("c) ", r"Tìm số đối của các số nguyên sau: $68$ và $-93$."),
        ],
        'b2a': r"Tính hợp lí: $29 \cdot (-74) + (-29) \cdot 26 + 900$.",
        'b2b': r"Thực hiện phép tính: $7^4 : 7^2 + 2^2 \cdot [35 - (8 - 3)^2] - 2026^0$.",
        'b2c': "Quan sát bốn hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?",
        'b2c_fig': 'd3_b2c.png',
        'b2d': r"Viết tập hợp $Q$ gồm các số nguyên $x$ thỏa mãn $-3 < x \le 3$ bằng cách liệt kê các phần tử, rồi tính tổng các phần tử của tập hợp $Q$.",
        'b3': r"Một giá sách của lớp 6B có khoảng từ $200$ đến $250$ quyển sách. Nếu xếp số sách đó thành từng chồng $6$ quyển, $8$ quyển hoặc $9$ quyển thì đều vừa đủ chồng. Tính số quyển sách có trên giá.",
        'b4_stem': r"Một mảnh vườn hình chữ nhật $ABCD$ có chiều dài $AB = 18\text{ m}$, chiều rộng $BC = 10\text{ m}$. Người ta làm một lối đi hình bình hành có đáy $3\text{ m}$, chiều cao $10\text{ m}$ chạy ngang qua vườn (hình vẽ), phần còn lại trồng cỏ.",
        'b4_subs': [
            ("a) ", r"Tính chu vi và diện tích mảnh vườn hình chữ nhật $ABCD$."),
            ("b) ", r"Tính diện tích lối đi hình bình hành và diện tích phần trồng cỏ."),
            ("c) ", r"Biết chi phí lát sỏi lối đi là $150\text{ }000$ đồng/$\text{m}^2$ và trồng cỏ là $40\text{ }000$ đồng/$\text{m}^2$. Tính tổng số tiền cần chi trả."),
        ],
        'b4_fig': 'd3_b4.png',
        'b5_stem': r"Trong hội thi “Rung Chuông Vàng” gồm $20$ câu hỏi, mỗi câu trả lời đúng được $+10$ điểm, mỗi câu trả lời sai bị $-5$ điểm, không trả lời được $0$ điểm.",
        'b5_subs': [
            ("a) ", r"Bạn Mai trả lời đúng $14$ câu, sai $4$ câu và bỏ qua $2$ câu. Tính tổng số điểm của bạn Mai."),
            ("b) ", r"Bạn Bình trả lời hết cả $20$ câu (không bỏ qua câu nào) và đạt tổng cộng $125$ điểm. Hỏi bạn Bình đã trả lời đúng bao nhiêu câu và sai bao nhiêu câu?"),
        ],
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"$A = \{11; 12; 13; 14; 15; 16\}$", "0,50")]),
            ("Bài 1b\n(0,5 đ)", [(r"Thứ tự tăng dần: $-45; -14; -2; 0; 11; 32$.", "0,50")]),
            ("Bài 1c\n(0,5 đ)", [(r"Số đối của $68$ là $-68$.", "0,25"), (r"Số đối của $-93$ là $93$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$29\cdot(-74) + (-29)\cdot 26 + 900 = 29\cdot[(-74)+(-26)] + 900$", "0,25"), (r"$= 29\cdot(-100) + 900 = -2900 + 900 = -2000$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$7^4:7^2 + 2^2\cdot[35 - (8-3)^2] - 2026^0 = 7^2 + 4\cdot[35 - 5^2] - 1$", "0,25"), (r"$= 49 + 4\cdot(35-25) - 1 = 49 + 40 - 1 = 88$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [("Các hình có trục đối xứng: Hình A, Hình B, Hình C, Hình D.", "0,25"), ("Các hình có tâm đối xứng: Hình B, Hình D.", "0,25")]),
            ("Bài 2d\n(0,5 đ)", [(r"$Q = \{-2; -1; 0; 1; 2; 3\}$", "0,25"), (r"Tổng các phần tử: $[(-2)+2] + [(-1)+1] + 0 + 3 = 3$.", "0,25")]),
            ("Bài 3\n(1,0 đ)", [
                (r"Gọi số sách là $x$ ($x \in \mathbb{N}^*$, $200 \le x \le 250$). Suy ra $x \in \text{BC}(6, 8, 9)$.", "0,25"),
                (r"$6 = 2\cdot 3$; $8 = 2^3$; $9 = 3^2 \Rightarrow \text{BCNN}(6, 8, 9) = 2^3\cdot 3^2 = 72$.", "0,25"),
                (r"$\text{BC}(6, 8, 9) = \{0; 72; 144; 216; 288; \dots\}$.", "0,25"),
                (r"Vì $200 \le x \le 250$ nên $x = 216$. Vậy trên giá có $216$ quyển sách.", "0,25"),
            ]),
            ("Bài 4a\n(0,5 đ)", [(r"Chu vi $ABCD$: $2\cdot(18+10) = 56\text{ (m)}$.", "0,25"), (r"Diện tích $ABCD$: $18\cdot 10 = 180\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4b\n(0,5 đ)", [(r"Diện tích lối đi hình bình hành: $3\cdot 10 = 30\text{ (m}^2\text{)}$.", "0,25"), (r"Diện tích phần trồng cỏ: $180 - 30 = 150\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"Tiền lát sỏi: $30\cdot 150\text{ }000 = 4\text{ }500\text{ }000$ đ; tiền cỏ: $150\cdot 40\text{ }000 = 6\text{ }000\text{ }000$ đ.", "0,25"), (r"Tổng số tiền: $4\text{ }500\text{ }000 + 6\text{ }000\text{ }000 = 10\text{ }500\text{ }000$ (đồng).", "0,25")]),
            ("Bài 5a\n(0,4 đ)", [(r"Điểm của Mai: $14\cdot 10 + 4\cdot(-5) + 2\cdot 0 = 140 - 20 = 120$ (điểm).", "0,40")]),
            ("Bài 5b\n(0,6 đ)", [
                (r"Giả sử Bình đúng cả $20$ câu thì được $20\cdot 10 = 200$ điểm; hụt $200 - 125 = 75$ điểm.", "0,20"),
                (r"Thay $1$ câu đúng bằng $1$ câu sai, điểm giảm: $10 - (-5) = 15$ điểm.", "0,20"),
                (r"Số câu sai: $75 : 15 = 5$ (câu); số câu đúng: $20 - 5 = 15$ (câu).", "0,20"),
            ]),
        ]
    },
    # ---------- ĐỀ 4 ----------
    {
        'filename': 'De_4_Toan_6_HKI_2026_2027.docx',
        'label_upper': 'ĐỀ 4',
        'mcq_ans': ['D','B','C','A','D','C','B','D','C','B','A','A'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Cho tập hợp $H = \{3; 7; 11; 15; 19\}$. Khẳng định nào sau đây là sai?", 'opts': [("A.",r"$7 \in H$."),("B.",r"$10 \notin H$."),("C.",r"$19 \in H$."),("D.",r"$15 \notin H$.")]},
            {'stem': r"Kết quả của phép tính $(-120) : (-6)$ là", 'opts': [("A.","$-20$."),("B.","$20$."),("C.","$-12$."),("D.","$12$.")]},
            {'stem': r"Trong các số sau, số chia hết cho $3$ nhưng không chia hết cho $9$ là", 'opts': [("A.","$108$."),("B.","$235$."),("C.","$411$."),("D.","$729$.")]},
            {'stem': r"Số đối của $52$ là", 'opts': [("A.","$-52$."),("B.","$52$."),("C.","$-25$."),("D.","$25$.")]},
            {'stem': r"Số liền sau của số nguyên $-31$ là", 'opts': [("A.","$-32$."),("B.","$30$."),("C.","$32$."),("D.","$-30$.")]},
            {'stem': r"Sắp xếp các số nguyên $-18; 6; 0; -5$ theo thứ tự giảm dần là", 'opts': [("A.","$-18; -5; 0; 6$."),("B.","$6; 0; -18; -5$."),("C.","$6; 0; -5; -18$."),("D.","$-5; -18; 0; 6$.")], 'cols': 2},
            {'stem': "Quan sát bốn hình vẽ sau, hình không có tâm đối xứng là", 'fig': 'd4_c7.png', 'opts': [("A.","H1."),("B.","H2."),("C.","H3."),("D.","H4.")]},
            {'stem': "Trong các hình vẽ dưới đây, hình có dạng hình vuông là", 'fig': 'd4_c8.png', 'opts': [("A.","Hình 1."),("B.","Hình 2."),("C.","Hình 3."),("D.","Hình 4.")]},
            {'stem': "Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái có trục đối xứng là", 'opts': [("A.","Chữ S."),("B.","Chữ Z."),("C.","Chữ X."),("D.","Chữ N.")]},
            {'stem': r"Phân tích số $168$ ra thừa số nguyên tố ta được kết quả là", 'opts': [("A.",r"$8 \cdot 3 \cdot 7$."),("B.",r"$2^3 \cdot 3 \cdot 7$."),("C.",r"$2^2 \cdot 6 \cdot 7$."),("D.",r"$2^2 \cdot 3^2 \cdot 7$.")]},
            {'stem': r"Một mảnh vải hình thoi có độ dài hai đường chéo là $12\text{ dm}$ và $8\text{ dm}$. Diện tích mảnh vải đó là", 'opts': [("A.",r"$48\text{ dm}^2$."),("B.",r"$96\text{ dm}^2$."),("C.",r"$40\text{ dm}^2$."),("D.",r"$48\text{ dm}$.")]},
            {'stem': r"Tài khoản của anh Tuấn có $500\text{ }000$ đồng, sau đó anh chi tiêu hết $650\text{ }000$ đồng (dùng hạn mức thấu chi). Số dư mới là", 'opts': [("A.",r"$-150\text{ }000$ đ."),("B.",r"$150\text{ }000$ đ."),("C.",r"$-1\text{ }150\text{ }000$ đ."),("D.",r"$1\text{ }150\text{ }000$ đ.")]},
        ],
        'b1': [
            ("a) ", r"Viết tập hợp $C = \{x \in \mathbb{N} \mid 4 \le x \le 9\}$ bằng cách liệt kê các phần tử."),
            ("b) ", r"Sắp xếp các số nguyên sau theo thứ tự giảm dần: $-27; 14; 0; -63; 5; -11$."),
            ("c) ", r"Tìm số đối của các số nguyên sau: $-46$ và $89$."),
        ],
        'b2a': r"Tính hợp lí: $(-48) \cdot 81 - 48 \cdot 19 + 800$.",
        'b2b': r"Thực hiện phép tính: $5^6 : 5^4 + 3^3 \cdot [29 - (9 - 4)^2] - 2026^0$.",
        'b2c': "Quan sát bốn hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?",
        'b2c_fig': 'd4_b2c.png',
        'b2d': r"Viết tập hợp $K$ gồm các số nguyên $x$ thỏa mãn $-6 < x \le -1$ bằng cách liệt kê các phần tử, rồi chỉ ra số nguyên nhỏ nhất và lớn nhất của tập hợp $K$.",
        'b3': r"Đội tình nguyện có $108$ quyển truyện, $72$ tập giấy vẽ và $54$ hộp bút màu cần chia đều thành các phần quà giống nhau gửi tặng thiếu nhi vùng cao. Hỏi có thể chia được nhiều nhất bao nhiêu phần quà? Khi đó mỗi phần quà có bao nhiêu truyện, tập giấy và hộp màu?",
        'b4_stem': r"Một khuôn viên hình chữ nhật $ABCD$ có chiều dài $AB = 22\text{ m}$, chiều rộng $BC = 14\text{ m}$. Ở giữa người ta xây một hồ nước hình chữ nhật dài $8\text{ m}$, rộng $6\text{ m}$ (hình vẽ), phần còn lại xung quanh lát đá.",
        'b4_subs': [
            ("a) ", r"Tính chu vi và diện tích khuôn viên hình chữ nhật $ABCD$."),
            ("b) ", r"Tính diện tích hồ nước và diện tích phần lát đá xung quanh."),
            ("c) ", r"Biết chi phí lát đá là $110\text{ }000$ đồng/$\text{m}^2$ và chi phí chống thấm đáy hồ là $200\text{ }000$ đồng/$\text{m}^2$. Tính tổng số tiền cần chi trả."),
        ],
        'b4_fig': 'd4_b4.png',
        'b5_stem': r"Tại một xưởng đóng gói hàng xuất khẩu, mỗi kiện hàng đạt chuẩn được cộng $+20\text{ }000$ đồng tiền công, mỗi kiện hàng bị lỗi bị trừ $-10\text{ }000$ đồng.",
        'b5_subs': [
            ("a) ", r"Trong ca sáng, chị Lan đóng được $30$ kiện đạt chuẩn và $5$ kiện bị lỗi. Tính tiền công ca sáng của chị Lan."),
            ("b) ", r"Trong cả ngày, anh Huy đóng tổng cộng $50$ kiện hàng và nhận được $760\text{ }000$ đồng. Hỏi anh Huy đóng được bao nhiêu kiện đạt chuẩn và bao nhiêu kiện bị lỗi?"),
        ],
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"$C = \{4; 5; 6; 7; 8; 9\}$", "0,50")]),
            ("Bài 1b\n(0,5 đ)", [(r"Thứ tự giảm dần: $14; 5; 0; -11; -27; -63$.", "0,50")]),
            ("Bài 1c\n(0,5 đ)", [(r"Số đối của $-46$ là $46$.", "0,25"), (r"Số đối của $89$ là $-89$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$(-48)\cdot 81 - 48\cdot 19 + 800 = (-48)\cdot(81 + 19) + 800$", "0,25"), (r"$= (-48)\cdot 100 + 800 = -4800 + 800 = -4000$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$5^6:5^4 + 3^3\cdot[29 - (9-4)^2] - 2026^0 = 5^2 + 27\cdot[29 - 5^2] - 1$", "0,25"), (r"$= 25 + 27\cdot(29-25) - 1 = 25 + 108 - 1 = 132$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [("Các hình có trục đối xứng: Hình B, Hình C, Hình D.", "0,25"), ("Các hình có tâm đối xứng: Hình A, Hình B, Hình D.", "0,25")]),
            ("Bài 2d\n(0,5 đ)", [(r"$K = \{-5; -4; -3; -2; -1\}$", "0,25"), (r"Số nhỏ nhất là $-5$; số lớn nhất là $-1$.", "0,25")]),
            ("Bài 3\n(1,0 đ)", [
                (r"Gọi số phần quà nhiều nhất là $x$ ($x \in \mathbb{N}^*$). Ta có $x = \text{ƯCLN}(108, 72, 54)$.", "0,25"),
                (r"$108 = 2^2\cdot 3^3$; $72 = 2^3\cdot 3^2$; $54 = 2\cdot 3^3$.", "0,25"),
                (r"$\text{ƯCLN}(108, 72, 54) = 2\cdot 3^2 = 18$. Chia được nhiều nhất $18$ phần quà.", "0,25"),
                (r"Mỗi phần có: $108:18 = 6$ truyện; $72:18 = 4$ tập giấy; $54:18 = 3$ hộp màu.", "0,25"),
            ]),
            ("Bài 4a\n(0,5 đ)", [(r"Chu vi $ABCD$: $2\cdot(22+14) = 72\text{ (m)}$.", "0,25"), (r"Diện tích $ABCD$: $22\cdot 14 = 308\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4b\n(0,5 đ)", [(r"Diện tích hồ nước: $8\cdot 6 = 48\text{ (m}^2\text{)}$.", "0,25"), (r"Diện tích phần lát đá: $308 - 48 = 260\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"Tiền lát đá: $260\cdot 110\text{ }000 = 28\text{ }600\text{ }000$ đ; chống thấm: $48\cdot 200\text{ }000 = 9\text{ }600\text{ }000$ đ.", "0,25"), (r"Tổng số tiền: $28\text{ }600\text{ }000 + 9\text{ }600\text{ }000 = 38\text{ }200\text{ }000$ (đồng).", "0,25")]),
            ("Bài 5a\n(0,4 đ)", [(r"Tiền công chị Lan: $30\cdot 20\text{ }000 + 5\cdot(-10\text{ }000) = 600\text{ }000 - 50\text{ }000 = 550\text{ }000$ (đồng).", "0,40")]),
            ("Bài 5b\n(0,6 đ)", [
                (r"Giả sử cả $50$ kiện đều chuẩn thì nhận $50\cdot 20\text{ }000 = 1\text{ }000\text{ }000$ đ; hụt $1\text{ }000\text{ }000 - 760\text{ }000 = 240\text{ }000$ đ.", "0,20"),
                (r"Mỗi kiện lỗi làm giảm: $20\text{ }000 - (-10\text{ }000) = 30\text{ }000$ (đồng).", "0,20"),
                (r"Số kiện lỗi: $240\text{ }000 : 30\text{ }000 = 8$ (kiện); số kiện chuẩn: $50 - 8 = 42$ (kiện).", "0,20"),
            ]),
        ]
    },
    # ---------- ĐỀ 5 ----------
    {
        'filename': 'De_5_Toan_6_HKI_2026_2027.docx',
        'label_upper': 'ĐỀ 5',
        'mcq_ans': ['B','A','C','D','C','A','A','C','B','D','B','D'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Số phần tử của tập hợp $T = \{0; 2; 4; 6; 8; 10; 12\}$ là", 'opts': [("A.","$6$."),("B.","$7$."),("C.","$8$."),("D.","$5$.")]},
            {'stem': r"Kết quả của phép tính $(-18) \cdot (-5)$ là", 'opts': [("A.","$90$."),("B.","$-90$."),("C.","$-23$."),("D.","$23$.")]},
            {'stem': r"Trong các số sau, số chia hết cho cả $3$ và $5$ là", 'opts': [("A.","$215$."),("B.","$320$."),("C.","$465$."),("D.","$512$.")]},
            {'stem': r"Số đối của $-78$ là", 'opts': [("A.","$-78$."),("B.","$-87$."),("C.","$87$."),("D.","$78$.")]},
            {'stem': r"Số liền trước của số nguyên $-61$ là", 'opts': [("A.","$-60$."),("B.","$60$."),("C.","$-62$."),("D.","$62$.")]},
            {'stem': r"Sắp xếp các số nguyên $-12; 8; 0; -4$ theo thứ tự tăng dần là", 'opts': [("A.","$-12; -4; 0; 8$."),("B.","$-4; -12; 0; 8$."),("C.","$8; 0; -4; -12$."),("D.","$0; -4; -12; 8$.")], 'cols': 2},
            {'stem': "Quan sát bốn hình vẽ sau, hình có tâm đối xứng là", 'fig': 'd5_c7.png', 'opts': [("A.","H1."),("B.","H2."),("C.","H3."),("D.","H4.")]},
            {'stem': "Trong các hình vẽ dưới đây, hình có dạng tam giác đều là", 'fig': 'd5_c8.png', 'opts': [("A.","Hình 1."),("B.","Hình 2."),("C.","Hình 3."),("D.","Hình 4.")]},
            {'stem': "Trong các chữ cái in hoa sau (viết theo nét chuẩn đối xứng), chữ cái không có trục đối xứng là", 'opts': [("A.","Chữ V."),("B.","Chữ Z."),("C.","Chữ Y."),("D.","Chữ U.")]},
            {'stem': r"Phân tích số $252$ ra thừa số nguyên tố ta được kết quả là", 'opts': [("A.",r"$4 \cdot 9 \cdot 7$."),("B.",r"$2^2 \cdot 3 \cdot 21$."),("C.",r"$2^3 \cdot 3^2 \cdot 7$."),("D.",r"$2^2 \cdot 3^2 \cdot 7$.")]},
            {'stem': r"Một hình thang cân có hai đáy dài $10\text{ cm}$, $16\text{ cm}$ và chiều cao $6\text{ cm}$. Diện tích hình thang cân đó là", 'opts': [("A.",r"$156\text{ cm}^2$."),("B.",r"$78\text{ cm}^2$."),("C.",r"$32\text{ cm}^2$."),("D.",r"$78\text{ cm}$.")]},
            {'stem': r"Nhiệt độ trong tủ cấp đông đang là $-12^\circ\text{C}$. Khi tắt điện $2$ giờ, nhiệt độ tăng thêm $5^\circ\text{C}$. Nhiệt độ mới là", 'opts': [("A.",r"$-17^\circ\text{C}$."),("B.",r"$7^\circ\text{C}$."),("C.",r"$17^\circ\text{C}$."),("D.",r"$-7^\circ\text{C}$.")]},
        ],
        'b1': [
            ("a) ", r"Viết tập hợp $D = \{x \in \mathbb{N}^* \mid x < 8\}$ bằng cách liệt kê các phần tử."),
            ("b) ", r"Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-33; 19; 0; -52; -7; 12$."),
            ("c) ", r"Tìm số đối của các số nguyên sau: $94$ và $-61$."),
        ],
        'b2a': r"Tính hợp lí: $63 \cdot (-58) + (-63) \cdot 42 + 300$.",
        'b2b': r"Thực hiện phép tính: $2^8 : 2^5 + 5^2 \cdot [20 - (7 - 3)^2] - 2026^0$.",
        'b2c': "Quan sát bốn hình vẽ sau, hãy cho biết hình nào có trục đối xứng, hình nào có tâm đối xứng?",
        'b2c_fig': 'd5_b2c.png',
        'b2d': r"Viết tập hợp $S$ gồm các số nguyên $x$ thỏa mãn $-5 \le x < 4$ bằng cách liệt kê các phần tử, rồi tính tổng các phần tử của tập hợp $S$.",
        'b3': r"Số học sinh khối 6 của một trường THCS nằm trong khoảng từ $340$ đến $400$ học sinh. Khi xếp hàng $9$, hàng $12$ hoặc hàng $15$ đều vừa đủ hàng. Tính số học sinh khối 6 của trường đó.",
        'b4_stem': r"Một khu tiểu cảnh hình thoi $ABCD$ có hai đường chéo $AC = 16\text{ m}$, $BD = 12\text{ m}$ và độ dài mỗi cạnh bằng $10\text{ m}$ (hình vẽ). Ở giữa đặt một bồn cây hình vuông cạnh $4\text{ m}$, phần còn lại lát gạch.",
        'b4_subs': [
            ("a) ", r"Tính chu vi và diện tích khu tiểu cảnh hình thoi $ABCD$."),
            ("b) ", r"Tính diện tích bồn cây hình vuông và diện tích phần lát gạch."),
            ("c) ", r"Người ta làm viền bảo vệ xung quanh khu tiểu cảnh với giá $125\text{ }000$ đồng/$\text{m}$ và lát gạch với giá $50\text{ }000$ đồng/$\text{m}^2$. Tính tổng chi phí."),
        ],
        'b4_fig': 'd5_b4.png',
        'b5_stem': r"Trong giải đấu Bắn cung thể thao gồm $24$ mũi tên, mỗi mũi tên bắn trúng hồng tâm được $+6$ điểm, mỗi mũi tên bắn trượt bị $-2$ điểm.",
        'b5_subs': [
            ("a) ", r"Ở lượt đấu đầu, vận động viên Minh bắn trúng $15$ mũi tên và trượt $5$ mũi tên (còn $4$ mũi chưa bắn). Tính số điểm hiện tại của Minh."),
            ("b) ", r"Vận động viên Dũng bắn hết cả $24$ mũi tên và đạt tổng cộng $96$ điểm. Hỏi Dũng đã bắn trúng bao nhiêu mũi tên và bắn trượt bao nhiêu mũi tên?"),
        ],
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"$D = \{1; 2; 3; 4; 5; 6; 7\}$", "0,50")]),
            ("Bài 1b\n(0,5 đ)", [(r"Thứ tự tăng dần: $-52; -33; -7; 0; 12; 19$.", "0,50")]),
            ("Bài 1c\n(0,5 đ)", [(r"Số đối của $94$ là $-94$.", "0,25"), (r"Số đối của $-61$ là $61$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$63\cdot(-58) + (-63)\cdot 42 + 300 = 63\cdot[(-58)+(-42)] + 300$", "0,25"), (r"$= 63\cdot(-100) + 300 = -6300 + 300 = -6000$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$2^8:2^5 + 5^2\cdot[20 - (7-3)^2] - 2026^0 = 2^3 + 25\cdot[20 - 4^2] - 1$", "0,25"), (r"$= 8 + 25\cdot(20-16) - 1 = 8 + 100 - 1 = 107$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [("Các hình có trục đối xứng: Hình A, Hình C, Hình D.", "0,25"), ("Các hình có tâm đối xứng: Hình A, Hình B, Hình D.", "0,25")]),
            ("Bài 2d\n(0,5 đ)", [(r"$S = \{-5; -4; -3; -2; -1; 0; 1; 2; 3\}$", "0,25"), (r"Tổng các phần tử: $(-5) + (-4) + [(-3)+3] + [(-2)+2] + [(-1)+1] + 0 = -9$.", "0,25")]),
            ("Bài 3\n(1,0 đ)", [
                (r"Gọi số học sinh khối 6 là $x$ ($x \in \mathbb{N}^*$, $340 \le x \le 400$). Suy ra $x \in \text{BC}(9, 12, 15)$.", "0,25"),
                (r"$9 = 3^2$; $12 = 2^2\cdot 3$; $15 = 3\cdot 5 \Rightarrow \text{BCNN}(9, 12, 15) = 2^2\cdot 3^2\cdot 5 = 180$.", "0,25"),
                (r"$\text{BC}(9, 12, 15) = \{0; 180; 360; 540; \dots\}$.", "0,25"),
                (r"Vì $340 \le x \le 400$ nên $x = 360$. Vậy khối 6 có $360$ học sinh.", "0,25"),
            ]),
            ("Bài 4a\n(0,5 đ)", [(r"Chu vi hình thoi $ABCD$: $4\cdot 10 = 40\text{ (m)}$.", "0,25"), (r"Diện tích hình thoi $ABCD$: $\frac{1}{2}\cdot 16\cdot 12 = 96\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4b\n(0,5 đ)", [(r"Diện tích bồn cây hình vuông: $4^2 = 16\text{ (m}^2\text{)}$.", "0,25"), (r"Diện tích phần lát gạch: $96 - 16 = 80\text{ (m}^2\text{)}$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"Tiền viền bảo vệ: $40\cdot 125\text{ }000 = 5\text{ }000\text{ }000$ đ; tiền lát gạch: $80\cdot 50\text{ }000 = 4\text{ }000\text{ }000$ đ.", "0,25"), (r"Tổng chi phí: $5\text{ }000\text{ }000 + 4\text{ }000\text{ }000 = 9\text{ }000\text{ }000$ (đồng).", "0,25")]),
            ("Bài 5a\n(0,4 đ)", [(r"Điểm của Minh: $15\cdot 6 + 5\cdot(-2) = 90 - 10 = 80$ (điểm).", "0,40")]),
            ("Bài 5b\n(0,6 đ)", [
                (r"Giả sử Dũng trúng cả $24$ mũi thì được $24\cdot 6 = 144$ điểm; hụt $144 - 96 = 48$ điểm.", "0,20"),
                (r"Thay $1$ mũi trúng bằng $1$ mũi trượt, điểm giảm: $6 - (-2) = 8$ điểm.", "0,20"),
                (r"Số mũi trượt: $48 : 8 = 6$ (mũi); số mũi trúng: $24 - 6 = 18$ (mũi).", "0,20"),
            ]),
        ]
    },
]

for spec in EXAMS:
    build_one_exam(spec)

# XML Hard Gate Audit on all 5 files
print("\n=== XML HARD GATE AUDIT (5 ĐỀ TOÁN 6) ===")
for spec in EXAMS:
    p = os.path.join(OUT_DIR, spec['filename'])
    with zipfile.ZipFile(p) as z:
        doc_xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
        hdr_xml = z.read("word/header1.xml").decode("utf-8", errors="ignore")
        ftr_xml = z.read("word/footer1.xml").decode("utf-8", errors="ignore")
        om = doc_xml.count("<m:oMath")
        im = doc_xml.count("<a:blip")
        raw_d = len(re.findall(r'\$', re.sub(r'<[^>]+>', '', doc_xml)))
        ok = (raw_d == 0 and "phantom" not in doc_xml and "***" not in doc_xml and "⇔" not in doc_xml
              and "5B9BD5" in hdr_xml and "5B9BD5" in ftr_xml)
        print(f"[{spec['label_upper']}] oMath={om}, images={im}, raw_$={raw_d}, PASS={ok}")
