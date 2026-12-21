# -*- coding: utf-8 -*-
import os, sys, math, zipfile, re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon, Circle, Arc, Wedge

import docx
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan6'))
sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_de_toan9'))
import build_toan6_exams as T
import build_toan9_compact as C9
import draw_toan9_figures as D9

FIG_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan9\figs')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_9_HKI_2026_2027')
os.makedirs(FIG_DIR, exist_ok=True)
os.makedirs(OUT_DIR, exist_ok=True)

plt.rcParams['font.family'] = 'serif'
plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']

# ==============================================================================
# 1. AUTOMATED MATH AUDIT FOR ALL 5 TOÁN 9 EXAMS
# ==============================================================================
def audit_5_t9():
    # Đề 1
    assert 3/(3-2) + 1/(3+2) == 16/(3**2-4)
    assert 3*3+1 == 10 and 2*3-1 == 5
    assert 200+200 == 400 and round(1.15*200 + 1.10*200) == 450
    t1 = 230*200000 + 220*150000 # 46M + 33M = 79M
    assert t1 == 79000000 and int(t1 - 0.08*(t1 - 60000000)) == 77480000
    assert round(60*math.sqrt(3), 1) == 103.9
    assert round((60*math.sqrt(3)-60)/3, 1) == 14.6
    assert round(3.14 * 30**2 * 150 / 360) == 1178

    # Đề 2
    assert 2*2+5*3 == 19 and 2*2-3 == 1
    assert 70+80 == 150 and 70*80000 + 80*50000 == 9600000
    assert divmod(9600000 - 1600000, 500000) == (16, 0)
    assert math.isclose(math.sqrt(10**2 - 8**2), 6.0)
    assert math.isclose((50/3)**2, 10**2 + (40/3)**2)
    assert round(8*math.sin(math.radians(60)), 2) == 6.93
    assert round(8*math.cos(math.radians(45)) - 4, 2) == 1.66
    assert round(3.14 * 4**2 * 120 / 360, 2) == 16.75

    # Đề 3
    assert 1/(6-4) + 2/(6+4) == 14/(6**2-16)
    assert 4*4 - 3*3 == 7 and 4 + 3*3 == 13
    assert 300+300 == 600 and round(1.2*300 + 1.1*300) == 690
    t3 = 360*180000 + 330*150000 # 64.8M + 49.5M = 114.3M
    assert t3 == 114300000 and round(0.12*(t3 - 100000000)) == 1716000
    assert round(30*math.sqrt(3), 1) == 52.0
    assert round(30/math.sqrt(3), 1) == 17.3
    assert round((30*math.sqrt(3) - 30/math.sqrt(3))/2, 1) == 17.3
    assert round(3.14 * 20**2 * 90 / 360) == 314

    # Đề 4
    assert 5*3 + 2*2 == 19 and 2*3 - 2*2 == 2
    assert 48+32 == 80 and 48*45000 + 32*70000 == 4400000
    lai4 = 48*(60000-45000) + 32*(90000-70000) - 360000 # 720k + 640k - 360k = 1000k
    assert lai4 == 1000000 and divmod(lai4, 300000) == (3, 100000)
    assert math.isclose(math.sqrt(5**2 - 3**2), 4.0)
    assert math.isclose((25/4)**2, 5**2 + (15/4)**2)
    assert round(10*math.sin(math.radians(60)), 2) == 8.66
    assert round(10*math.cos(math.radians(45)) - 5, 2) == 2.07
    assert round(3.14 * 5**2 * 144 / 360, 2) == 31.40

    # Đề 5
    assert 2/(5-1) + 3/(5+1) == 24/(5**2-1)
    assert 3*2 + 4*3 == 18 and 3*2 - 3 == 3
    assert 120+80 == 200 and 120*180000 + 80*140000 == 32800000
    assert divmod(32800000 - 18800000, 4000000) == (3, 2000000)
    assert round(50*math.sqrt(3), 1) == 86.6
    assert round((50*math.sqrt(3) - 50)/2, 1) == 18.3
    assert round(3.14 * 40**2 * 135 / 360) == 1884
    print("ALL 5 TOAN 9 EXAMS MATH AUDIT PASSED 100%!")

audit_5_t9()

# ==============================================================================
# 2. DRAW FIGURES FOR ALL 5 TOÁN 9 EXAMS (300 DPI)
# ==============================================================================
D9.OUT_DIR = FIG_DIR

# Right triangles for Câu 9
D9.make_right_tri('d1_c9.png', ('A','B','C'), (8, 15, 17), fill='#EBF5FB')
D9.make_right_tri('d2_c9.png', ('H','I','K'), (9, 12, 15), fill='#FEF9E7')
D9.make_right_tri('d3_c9.png', ('P','Q','R'), (7, 24, 25), fill='#E8F8F5')
D9.make_right_tri('d4_c9.png', ('A','B','C'), (6, 8, 10), fill='#FDEDEC')
D9.make_right_tri('d5_c9.png', ('M','N','P'), (5, 12, 13), fill='#F4ECF7')

def make_central_angle(fname, deg, rad_lbl):
    fig, ax = plt.subplots(figsize=(3.1, 2.9), dpi=300)
    R = 5.0
    t1 = 90 - deg/2
    t2 = 90 + deg/2
    ax.add_patch(Circle((0,0), R, facecolor='#F8F9FA', edgecolor='#1B365D', lw=1.8))
    ax.add_patch(Wedge((0,0), R, t1, t2, facecolor='#D6EAF8', edgecolor='#2E86C1', lw=2.2))
    ax.add_patch(Arc((0,0), 2.4, 2.4, angle=0, theta1=t1, theta2=t2, color='#C0392B', lw=1.6))
    A = (R*math.cos(math.radians(t2)), R*math.sin(math.radians(t2)))
    B = (R*math.cos(math.radians(t1)), R*math.sin(math.radians(t1)))
    ax.plot(0,0,'o',color='#1B365D',markersize=4.5)
    ax.text(0,-0.75,'O',fontsize=11,fontweight='bold',ha='center',va='top')
    ax.text(A[0]-0.45,A[1]+0.3,'A',fontsize=11,fontweight='bold',ha='right',va='bottom')
    ax.text(B[0]+0.45,B[1]+0.3,'B',fontsize=11,fontweight='bold',ha='left',va='bottom')
    ax.text(0, 1.95, f'{deg}°', fontsize=10.5, fontweight='bold', color='#C0392B', ha='center')
    ax.set_xlim(-6.2,6.2); ax.set_ylim(-5.8,6.2); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR, fname), dpi=300, bbox_inches='tight', pad_inches=0.04)
    plt.close(fig)

make_central_angle('d1_c11.png', 100, '6 cm')
make_central_angle('d3_c11.png', 80, '4 cm')
make_central_angle('d5_c11.png', 140, '7 cm')

def make_two_tangents(fname, R_val):
    fig, ax = plt.subplots(figsize=(5.2, 3.4), dpi=300)
    R = 6.0; O = (0.0,0.0); M = (12.0,0.0)
    A = (3.0, 3*math.sqrt(3)); B = (3.0, -3*math.sqrt(3)); H = (3.0,0.0)
    ax.add_patch(Circle(O, R, facecolor='#F4F6F7', edgecolor='#1B365D', lw=2.0))
    for p1,p2,col,ls,lw in [(M,A,'#1B365D','-',2.0),(M,B,'#1B365D','-',2.0),(O,M,'#2E86C1','-',1.6),
                            (O,A,'#2E86C1','--',1.4),(O,B,'#2E86C1','--',1.4),(A,B,'#C0392B','-',1.6)]:
        ax.plot([p1[0],p2[0]],[p1[1],p2[1]],color=col,linestyle=ls,lw=lw)
    D9.draw_right_angle(ax, A, (O[0]-A[0],O[1]-A[1]), (M[0]-A[0],M[1]-A[1]), size=0.85, color='#1B365D')
    D9.draw_right_angle(ax, B, (O[0]-B[0],O[1]-B[1]), (M[0]-B[0],M[1]-B[1]), size=0.85, color='#1B365D')
    D9.draw_right_angle(ax, H, (1,0), (0,1), size=0.75, color='#C0392B')
    for pt in [O,M,A,B,H]: ax.plot(pt[0],pt[1],'o',color='#1B365D',markersize=4.0,zorder=5)
    ax.text(-0.6,-0.5,'O',fontsize=11.5,fontweight='bold',ha='right',va='top')
    ax.text(12.5,0,'M',fontsize=11.5,fontweight='bold',ha='left',va='center')
    ax.text(A[0]-0.1,A[1]+0.5,'A',fontsize=11.5,fontweight='bold',ha='center',va='bottom')
    ax.text(B[0]-0.1,B[1]-0.6,'B',fontsize=11.5,fontweight='bold',ha='center',va='top')
    ax.text(H[0]+0.35,-0.65,'H',fontsize=11,fontweight='bold',color='#C0392B',ha='left',va='top')
    ax.text(1.0,2.9,f'{R_val} cm',fontsize=10,fontweight='bold',color='#2E86C1',ha='right',va='center')
    ax.set_xlim(-7.0,13.8); ax.set_ylim(-7.2,7.2); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR, fname), dpi=300, bbox_inches='tight', pad_inches=0.04)
    plt.close(fig)

make_two_tangents('d1_b4.png', 5)
make_two_tangents('d3_b4.png', 4)
make_two_tangents('d5_b4.png', 8)

def make_chord_tangent(fname, R_val, OH_ratio, HA_ratio):
    fig, ax = plt.subplots(figsize=(5.0, 3.3), dpi=300)
    R = 5.0; O = (0.0,0.0); oh = R*OH_ratio; ha = R*HA_ratio; oc = R/OH_ratio
    H=(oh,0); A=(oh,ha); B=(oh,-ha); C=(oc,0)
    ax.add_patch(Circle(O, R, facecolor='#F4F6F7', edgecolor='#1B365D', lw=2.0))
    for p1,p2,col,ls,lw in [(A,B,'#C0392B','-',1.8),(O,C,'#2E86C1','-',1.6),(C,A,'#1B365D','-',2.0),
                            (C,B,'#1B365D','--',1.8),(O,A,'#2E86C1','--',1.4),(O,B,'#2E86C1','--',1.4)]:
        ax.plot([p1[0],p2[0]],[p1[1],p2[1]],color=col,linestyle=ls,lw=lw)
    D9.draw_right_angle(ax, H, (1,0), (0,1), size=0.6, color='#C0392B')
    D9.draw_right_angle(ax, A, (O[0]-A[0],O[1]-A[1]), (C[0]-A[0],C[1]-A[1]), size=0.68, color='#1B365D')
    for pt in [O,H,A,B,C]: ax.plot(pt[0],pt[1],'o',color='#1B365D',markersize=4.0,zorder=5)
    ax.text(-0.5,-0.4,'O',fontsize=11.5,fontweight='bold',ha='right',va='top')
    ax.text(C[0]+0.35,0,'C',fontsize=11.5,fontweight='bold',ha='left',va='center')
    ax.text(A[0]-0.1,A[1]+0.45,'A',fontsize=11.5,fontweight='bold',ha='center',va='bottom')
    ax.text(B[0]-0.1,B[1]-0.5,'B',fontsize=11.5,fontweight='bold',ha='center',va='top')
    ax.text(H[0]+0.3,-0.55,'H',fontsize=10.5,fontweight='bold',color='#C0392B',ha='left',va='top')
    ax.text(oh*0.42, ha*0.62, f'{R_val} cm', fontsize=9.8, fontweight='bold', color='#2E86C1', ha='right')
    ax.set_xlim(-5.8, oc+1.6); ax.set_ylim(-5.8, 5.8); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR, fname), dpi=300, bbox_inches='tight', pad_inches=0.04)
    plt.close(fig)

make_chord_tangent('d2_b4.png', 10, 0.6, 0.8)
make_chord_tangent('d4_b4.png', 5, 0.8, 0.6)

def make_elevation(fname, h_lbl, top_lbl, angD, angC):
    fig, ax = plt.subplots(figsize=(5.8, 3.0), dpi=300)
    H = 45.0
    d_x = H / math.tan(math.radians(angD))
    c_x = H / math.tan(math.radians(angC))
    B=(0,0); A=(0,H); D=(d_x,0); C=(c_x,0)
    ax.plot([-6, c_x+8], [0,0], color='#2E86C1', lw=2.0)
    ax.add_patch(Polygon([(-2.5,0),(2.5,0),(1.7,H),(-1.7,H)], closed=True, facecolor='#FADBD8', edgecolor='#922B21', lw=1.7))
    ax.plot([0,c_x],[H,0],'--',color='#1B365D',lw=1.5)
    ax.plot([0,d_x],[H,0],'--',color='#1B365D',lw=1.5)
    D9.draw_right_angle(ax, B, (1,0), (0,1), size=3.8, color='#1B365D')
    ax.add_patch(Arc(C, 20, 20, angle=0, theta1=180-angC, theta2=180, color='#C0392B', lw=1.5))
    ax.add_patch(Arc(D, 15, 15, angle=0, theta1=180-angD, theta2=180, color='#1E8449', lw=1.5))
    ax.text(c_x-12.5, 4.0, f'{angC}°', fontsize=10, fontweight='bold', color='#C0392B', ha='right')
    ax.text(d_x-9.0, 5.2, f'{angD}°', fontsize=10, fontweight='bold', color='#1E8449', ha='right')
    for pt in [A,B,D,C]: ax.plot(pt[0],pt[1],'o',color='#1B365D',markersize=4.2,zorder=5)
    ax.text(0, H+2.2, top_lbl, fontsize=10, fontweight='bold', ha='center', va='bottom')
    ax.text(0,-4.5,'B',fontsize=11,fontweight='bold',ha='center',va='top')
    ax.text(d_x,-4.5,'D',fontsize=11,fontweight='bold',ha='center',va='top')
    ax.text(c_x,-4.5,'C',fontsize=11,fontweight='bold',ha='center',va='top')
    ax.text(-4.2, H/2, h_lbl, fontsize=10.5, fontweight='bold', color='#922B21', ha='right', va='center')
    ax.set_xlim(-14, c_x+10); ax.set_ylim(-9, H+9); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR, fname), dpi=300, bbox_inches='tight', pad_inches=0.04)
    plt.close(fig)

make_elevation('d1_b5.png', '60 m', 'A (Đỉnh tháp)', 45, 30)
make_elevation('d3_b5.png', '30 m', 'A (Đỉnh cột cờ)', 60, 30)
make_elevation('d5_b5.png', '50 m', 'A (Đỉnh tòa nhà)', 45, 30)

def make_ladder(fname, len_lbl, ang_deg=60):
    fig, ax = plt.subplots(figsize=(4.0, 3.4), dpi=300)
    C=(0,0); B=(3.0,0); A=(0, 3*math.sqrt(3))
    ax.add_patch(Polygon([(-0.6,0),(0,0),(0,6.2),(-0.6,6.2)], closed=True, facecolor='#D5D8DC', edgecolor='#566573', lw=1.4))
    ax.plot([-0.6,4.5],[0,0],color='#566573',lw=2.2)
    ax.plot([B[0],A[0]],[B[1],A[1]],color='#B03A2E',lw=2.8)
    D9.draw_right_angle(ax, C, (1,0), (0,1), size=0.42, color='#1B365D')
    ax.add_patch(Arc(B, 1.5, 1.5, angle=0, theta1=180-ang_deg, theta2=180, color='#1E8449', lw=1.6))
    ax.text(B[0]-0.95, 0.32, f'{ang_deg}°', fontsize=10.5, fontweight='bold', color='#1E8449', ha='right')
    for pt in [A,B,C]: ax.plot(pt[0],pt[1],'o',color='#1B365D',markersize=4.2,zorder=5)
    ax.text(0.25, A[1]+0.15,'A',fontsize=11.5,fontweight='bold',ha='left')
    ax.text(B[0]+0.2,-0.35,'B',fontsize=11.5,fontweight='bold',ha='left',va='top')
    ax.text(0,-0.35,'C',fontsize=11.5,fontweight='bold',ha='center',va='top')
    ax.text(1.95, 3.0, len_lbl, fontsize=10.5, fontweight='bold', color='#B03A2E', ha='left')
    ax.set_xlim(-1.1,4.6); ax.set_ylim(-0.9,6.5); ax.set_aspect('equal'); ax.axis('off')
    plt.savefig(os.path.join(FIG_DIR, fname), dpi=300, bbox_inches='tight', pad_inches=0.04)
    plt.close(fig)

make_ladder('d2_b5.png', '8 m', 60)
make_ladder('d4_b5.png', '10 m', 60)
print("ALL 18 FIGURES FOR 5 TOAN 9 EXAMS DRAWN!")

# ==============================================================================
# 3. BUILDER FOR 5 COMPACT 2-PAGE TOÁN 9 EXAMS
# ==============================================================================
def build_one_t9(spec):
    T.FIG_DIR = FIG_DIR
    doc = C9.setup_compact_doc_9("Môn: Toán 9")
    C9.add_masthead_9_compact(doc, spec['label_upper'])
    C9.add_sec_hd(doc, "I. PHẦN TRẮC NGHIỆM (3,0 điểm) — Khoanh tròn chữ cái trước câu trả lời đúng nhất:")

    for idx, q in enumerate(spec['mcqs'], 1):
        if q.get('side_fig'):
            C9.add_mcq_with_side_fig(doc, f"Câu {idx}. ", q['stem'], q['opts'], q['side_fig'], fig_w_cm=q.get('fig_w', 3.6), opt_cols=4)
        else:
            C9.add_p(doc, q['stem'], bold_prefix=f"Câu {idx}. ", keep_with_next=True)
            C9.add_mcq_compact(doc, q['opts'], cols=q.get('cols', 4))

    C9.add_sec_hd(doc, "II. PHẦN TỰ LUẬN (7,0 điểm)")
    C9.add_p(doc, "(1,5 điểm) Giải các phương trình, hệ phương trình và bất phương trình sau:", bold_prefix="Bài 1. ", sb=2, sa=1, keep_with_next=True)
    C9.add_3col_row(doc, spec['b1'])

    C9.add_p(doc, "(1,5 điểm)", bold_prefix="Bài 2. ", sb=2, sa=1, keep_with_next=True)
    for pref, txt in spec['b2']:
        C9.add_p(doc, txt, bold_prefix=pref, indent_cm=0.35)

    C9.add_p(doc, "(1,0 điểm) " + spec['b3_stem'], bold_prefix="Bài 3. ", sb=2.5, sa=1, keep_with_next=True)
    for pref, txt in spec['b3_subs']:
        C9.add_p(doc, txt, bold_prefix=pref, indent_cm=0.35)

    C9.add_problem_with_side_fig(doc, "Bài 4. ", "(2,0 điểm) " + spec['b4_stem'], spec['b4_subs'], spec['b4_fig'], fig_w_cm=5.6)
    C9.add_problem_with_side_fig(doc, "Bài 5. ", "(1,0 điểm) " + spec['b5_stem'], spec['b5_subs'], spec['b5_fig'], fig_w_cm=spec.get('b5_w', 5.8))

    C9.add_end_compact(doc)
    C9.add_answer_key_9(doc, spec['label_upper'], spec['mcq_ans'], 0.25, spec['tl_rows'], "7,0")

    out_path = os.path.join(OUT_DIR, spec['filename'])
    doc.save(out_path)
    print("Saved:", out_path)

EXAMS_9 = [
    # ---------- ĐỀ 1 TOÁN 9 ----------
    {
        'filename': 'De_1_Toan_9_HKI_2026_2027.docx', 'label_upper': 'ĐỀ 1',
        'mcq_ans': ['C','B','D','A','B','C','A','D','B','C','A','D'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Điều kiện xác định của phương trình $\frac{2}{x - 4} - \frac{5}{x + 1} = 1$ là", 'opts': [("A.",r"$x \ne 4$."),("B.",r"$x \ne -1$."),("C.",r"$x \ne 4$ và $x \ne -1$."),("D.",r"$x \ne -4$ và $x \ne 1$.")]},
            {'stem': "Phương trình nào sau đây là phương trình bậc nhất hai ẩn?", 'opts': [("A.",r"$x^2 - y = 2$."),("B.",r"$4x + 5y = -1$."),("C.",r"$0x + 0y = 3$."),("D.",r"$2xy + x = 5$.")]},
            {'stem': r"Cặp số $(1; -2)$ là nghiệm của hệ phương trình nào sau đây?", 'opts': [
                ("A.",r"$\begin{cases}x+y=3\\2x-y=4\end{cases}$"),("B.",r"$\begin{cases}x-y=1\\x+y=-1\end{cases}$"),
                ("C.",r"$\begin{cases}2x+y=4\\x-y=3\end{cases}$"),("D.",r"$\begin{cases}x+y=-1\\2x-y=4\end{cases}$")
            ]},
            {'stem': r"Cho $a > b$. Khẳng định nào sau đây là sai?", 'opts': [("A.",r"$-4a > -4b$."),("B.",r"$a + 3 > b + 3$."),("C.",r"$2a > 2b$."),("D.",r"$a - 5 > b - 5$.")]},
            {'stem': r"Nghiệm của bất phương trình $4x - 12 < 0$ là", 'opts': [("A.",r"$x > 3$."),("B.",r"$x < 3$."),("C.",r"$x \le 3$."),("D.",r"$x < -3$.")]},
            {'stem': r"Căn bậc ba của $-125$ là", 'opts': [("A.","$5$."),("B.","$-25$."),("C.","$-5$."),("D.","$25$.")]},
            {'stem': r"Điều kiện xác định của căn thức $\sqrt{3x - 9}$ là", 'opts': [("A.",r"$x \ge 3$."),("B.",r"$x > 3$."),("C.",r"$x \le 3$."),("D.",r"$x \ge -3$.")]},
            {'stem': r"Giá trị của biểu thức $\sqrt{(2 - \sqrt{5})^2}$ là", 'opts': [("A.",r"$2 - \sqrt{5}$."),("B.",r"$2 + \sqrt{5}$."),("C.",r"$-1$."),("D.",r"$\sqrt{5} - 2$.")]},
            {'stem': r"Cho $\triangle ABC$ vuông tại $A$ như hình vẽ bên. Giá trị của $\sin C$ bằng", 'side_fig': 'd1_c9.png', 'opts': [("A.",r"$\frac{15}{17}$."),("B.",r"$\frac{8}{17}$."),("C.",r"$\frac{8}{15}$."),("D.",r"$\frac{15}{8}$.")]},
            {'stem': r"Giá trị của biểu thức $\tan 45^\circ + \cot 45^\circ$ bằng", 'opts': [("A.","$1$."),("B.","$0$."),("C.","$2$."),("D.",r"$\sqrt{2}$.")]},
            {'stem': r"Cho đường tròn $(O; 6\text{ cm})$ và góc ở tâm $\widehat{AOB} = 100^\circ$ (hình vẽ). Số đo cung nhỏ $\wideparen{AB}$ bằng", 'side_fig': 'd1_c11.png', 'fig_w': 3.0, 'opts': [("A.",r"$100^\circ$."),("B.",r"$50^\circ$."),("C.",r"$260^\circ$."),("D.",r"$80^\circ$.")]},
            {'stem': r"Hai đường tròn $(O; 8\text{ cm})$ và $(O'; 3\text{ cm})$ có $OO' = 12\text{ cm}$. Vị trí tương đối của chúng là", 'opts': [("A.","Cắt nhau."),("B.","Tiếp xúc ngoài."),("C.","Tiếp xúc trong."),("D.","Ở ngoài nhau.")]},
        ],
        'b1': [("a) ", r"$\frac{3}{x-2} + \frac{1}{x+2} = \frac{16}{x^2-4}$"), ("b) ", r"$\begin{cases}3x+y=10\\2x-y=5\end{cases}$"), ("c) ", r"$5x - 4 \le 3(x + 2)$")],
        'b2': [
            ("a) ", r"Tính giá trị biểu thức: $A = \sqrt{27} - 2\sqrt{12} + \sqrt{75} - \sqrt[3]{8}$."),
            ("b) ", r"Rút gọn biểu thức: $P = \left(\frac{2}{\sqrt{x}-1} + \frac{2}{\sqrt{x}+1}\right)\cdot\frac{\sqrt{x}-1}{\sqrt{x}}$ với $x > 0, x \ne 1$."),
            ("c) ", r"Tìm tất cả các giá trị nguyên của $x$ để biểu thức $P$ nhận giá trị nguyên."),
        ],
        'b3_stem': r"Một xưởng giày dự định sản xuất hai mẫu giày thể thao và giày da với tổng kế hoạch $400$ đôi. Thực tế mẫu giày thể thao làm vượt mức $15\%$ và giày da vượt mức $10\%$ nên cả xưởng hoàn thành $450$ đôi.",
        'b3_subs': [
            ("a) ", "Tính số đôi giày mỗi loại theo kế hoạch ban đầu."),
            ("b) ", r"Biết giá bán mỗi đôi giày thể thao là $200\text{ }000$ đồng, giày da là $150\text{ }000$ đồng. Đại lí nhập toàn bộ số giày thực tế và được giảm $8\%$ cho phần tiền vượt quá $60\text{ }000\text{ }000$ đồng. Tính tổng số tiền đại lí phải thanh toán."),
        ],
        'b4_stem': r"Cho đường tròn $(O; 5\text{ cm})$ và điểm $M$ ngoài đường tròn sao cho $OM = 10\text{ cm}$. Kẻ hai tiếp tuyến $MA, MB$ của $(O)$ ($A, B$ là tiếp điểm). Gọi $H = OM \cap AB$ (hình vẽ).",
        'b4_subs': [
            ("a) ", r"Chứng minh bốn điểm $M, A, O, B$ cùng thuộc một đường tròn. Chỉ rõ tâm và bán kính."),
            ("b) ", r"Chứng minh $OM \perp AB$ tại $H$ và tính $MA, OH, AB$."),
            ("c) ", r"Tính chu vi và diện tích $\triangle MAB$."),
        ],
        'b4_fig': 'd1_b4.png',
        'b5_stem': r"Một tháp truyền hình cao $AB = 60\text{ m}$ dựng thẳng đứng trên mặt đất phẳng ($B$ là chân tháp). Một ô tô đi thẳng về phía $B$. Tại $C$ nhìn lên $A$ với góc nâng $\widehat{ACB} = 30^\circ$; sau $3$ phút đi đều đến $D$ (giữa $B, C$) nhìn lên $A$ với góc nâng $\widehat{ADB} = 45^\circ$ (hình vẽ).",
        'b5_subs': [
            ("a) ", r"Tính khoảng cách $BD$ và $BC$ (làm tròn đến chữ số thập phân thứ nhất)."),
            ("b) ", r"Tính vận tốc trung bình của ô tô ($\text{m/phút}$, làm tròn đến chữ số thập phân thứ nhất). Biết quanh $B$ có vùng phát sóng phụ dạng hình quạt tròn bán kính $R = 30\text{ m}$, góc ở tâm $150^\circ$. Tính diện tích vùng phát sóng đó ($\pi \approx 3,14$, làm tròn đến hàng đơn vị)."),
        ],
        'b5_fig': 'd1_b5.png',
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"ĐKXĐ: $x \ne \pm 2$. Khử mẫu: $3(x+2)+(x-2)=16$", "0,25"), (r"$4x+4=16 \Rightarrow x=3$ (TMĐK). Vậy $x=3$.", "0,25")]),
            ("Bài 1b\n(0,5 đ)", [(r"Cộng hai phương trình: $5x=15 \Rightarrow x=3$.", "0,25"), (r"Thay $x=3$ được $y=1$. Nghiệm $(x;y)=(3;1)$.", "0,25")]),
            ("Bài 1c\n(0,5 đ)", [(r"$5x-4 \le 3x+6 \Rightarrow 2x \le 10$", "0,25"), (r"$\Rightarrow x \le 5$. Nghiệm của BPT là $x \le 5$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$A = 3\sqrt{3} - 4\sqrt{3} + 5\sqrt{3} - 2$", "0,25"), (r"$A = 4\sqrt{3} - 2$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$P = \frac{4\sqrt{x}}{(\sqrt{x}-1)(\sqrt{x}+1)}\cdot\frac{\sqrt{x}-1}{\sqrt{x}}$", "0,25"), (r"$P = \frac{4}{\sqrt{x}+1}$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [(r"$P \in \mathbb{Z} \Rightarrow \sqrt{x}+1 \in \text{Ư}(4)$ và $\sqrt{x}+1 > 1$", "0,25"), (r"$\sqrt{x}+1 \in \{2; 4\} \Rightarrow x \in \{1; 9\}$. Loại $x=1 \Rightarrow x=9$.", "0,25")]),
            ("Bài 3a\n(0,5 đ)", [(r"Hệ PT: $\begin{cases}x+y=400\\1,15x+1,1y=450\end{cases}$", "0,25"), (r"Giải ra $x=200$ (giày thể thao), $y=200$ (giày da).", "0,25")]),
            ("Bài 3b\n(0,5 đ)", [(r"Thực tế: $230$ đôi thể thao, $220$ đôi da. Tiền niêm yết: $79\text{ }000\text{ }000$ đ.", "0,25"), (r"Giảm $8\%\cdot 19\text{ }000\text{ }000 = 1\text{ }520\text{ }000$ đ. Thực trả: $77\text{ }480\text{ }000$ đ.", "0,25")]),
            ("Bài 4a\n(0,5 đ)", [(r"$\widehat{OAM}=\widehat{OBM}=90^\circ$", "0,25"), (r"$M, A, O, B$ cùng thuộc đường tròn đường kính $OM$ (tâm trung điểm $OM$, bán kính $5\text{ cm}$).", "0,25")]),
            ("Bài 4b\n(1,0 đ)", [(r"$OA=OB, MA=MB \Rightarrow OM \perp AB$ tại $H$.", "0,25"), (r"$MA = \sqrt{10^2-5^2} = 5\sqrt{3}\text{ cm}$.", "0,25"), (r"$\cos\widehat{AOM} = \frac{5}{10} = \frac{1}{2} \Rightarrow \widehat{AOM} = 60^\circ$.", "0,25"), (r"$OH = 2,5\text{ cm}$; $AB = 2AH = 5\sqrt{3}\text{ cm}$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"Chu vi $\triangle MAB$: $3\cdot 5\sqrt{3} = 15\sqrt{3}\text{ cm}$.", "0,25"), (r"$MH = 7,5\text{ cm} \Rightarrow S_{\triangle MAB} = \frac{1}{2}\cdot 7,5\cdot 5\sqrt{3} = \frac{75\sqrt{3}}{4}\text{ cm}^2$.", "0,25")]),
            ("Bài 5a\n(0,5 đ)", [(r"$BD = 60\text{ m}$.", "0,25"), (r"$BC = \frac{60}{\tan 30^\circ} = 60\sqrt{3} \approx 103,9\text{ m}$.", "0,25")]),
            ("Bài 5b\n(0,5 đ)", [(r"$CD = 60\sqrt{3}-60 \approx 43,92\text{ m} \Rightarrow v = \frac{CD}{3} \approx 14,6\text{ m/phút}$.", "0,25"), (r"$S_q \approx \frac{3,14\cdot 30^2\cdot 150}{360} \approx 1178\text{ m}^2$.", "0,25")]),
        ]
    },
    # ---------- ĐỀ 2 TOÁN 9 ----------
    {
        'filename': 'De_2_Toan_9_HKI_2026_2027.docx', 'label_upper': 'ĐỀ 2',
        'mcq_ans': ['A','C','B','D','A','B','C','D','C','A','D','B'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Nghiệm của phương trình tích $(3x - 12)(x + 5) = 0$ là", 'opts': [("A.",r"$x = 4$ hoặc $x = -5$."),("B.",r"$x = -4$ hoặc $x = 5$."),("C.",r"$x = 4$ hoặc $x = 5$."),("D.",r"$x = -4$ hoặc $x = -5$.")]},
            {'stem': "Hệ phương trình nào sau đây là hệ hai phương trình bậc nhất hai ẩn?", 'opts': [
                ("A.",r"$\begin{cases}x^2+y=1\\x-y=2\end{cases}$"),("B.",r"$\begin{cases}xy=3\\x+y=4\end{cases}$"),
                ("C.",r"$\begin{cases}2x-y=5\\x+3y=1\end{cases}$"),("D.",r"$\begin{cases}\frac{2}{x}+y=1\\x-y=3\end{cases}$")
            ]},
            {'stem': r"Cặp số $(3; -1)$ là nghiệm của hệ phương trình nào?", 'opts': [
                ("A.",r"$\begin{cases}x+y=4\\x-y=2\end{cases}$"),("B.",r"$\begin{cases}x+y=2\\x-2y=5\end{cases}$"),
                ("C.",r"$\begin{cases}x-y=2\\2x+y=7\end{cases}$"),("D.",r"$\begin{cases}2x+y=4\\x+y=2\end{cases}$")
            ]},
            {'stem': r"Cho $a < b$. Khẳng định nào sau đây là đúng?", 'opts': [("A.",r"$-2a < -2b$."),("B.",r"$3a > 3b$."),("C.",r"$a - 1 > b - 1$."),("D.",r"$5a + 2 < 5b + 2$.")]},
            {'stem': "Bất phương trình nào sau đây là bất phương trình bậc nhất một ẩn?", 'opts': [("A.",r"$4x - 7 \ge 0$."),("B.",r"$x^2 + 1 > 0$."),("C.",r"$0x - 3 < 0$."),("D.",r"$x + y \le 2$.")]},
            {'stem': r"Căn bậc hai số học của $144$ là", 'opts': [("A.","$-12$."),("B.","$12$."),("C.","$12$ và $-12$."),("D.","$72$.")]},
            {'stem': r"Điều kiện xác định của căn thức $\sqrt{8 - 2x}$ là", 'opts': [("A.",r"$x \ge 4$."),("B.",r"$x > 4$."),("C.",r"$x \le 4$."),("D.",r"$x < 4$.")]},
            {'stem': r"Giá trị của biểu thức $\sqrt[3]{64} - \sqrt{(-6)^2}$ là", 'opts': [("A.","$10$."),("B.","$2$."),("C.","$-10$."),("D.","$-2$.")]},
            {'stem': r"Cho $\triangle HIK$ vuông tại $H$ như hình vẽ bên. Giá trị của $\tan K$ bằng", 'side_fig': 'd2_c9.png', 'opts': [("A.",r"$\frac{4}{3}$."),("B.",r"$\frac{3}{5}$."),("C.",r"$\frac{3}{4}$."),("D.",r"$\frac{4}{5}$.")]},
            {'stem': r"Giá trị của biểu thức $\cos 30^\circ \cdot 2 - \sqrt{3}$ bằng", 'opts': [("A.","$0$."),("B.","$1$."),("C.",r"$\sqrt{3}$."),("D.","$2$.")]},
            {'stem': "Số tâm đối xứng của một đường tròn là", 'opts': [("A.","$0$."),("B.","$2$."),("C.","Vô số."),("D.","$1$.")]},
            {'stem': r"Hai đường tròn $(O; 9\text{ cm})$ và $(O'; 4\text{ cm})$ có $OO' = 13\text{ cm}$. Vị trí tương đối của chúng là", 'opts': [("A.","Cắt nhau."),("B.","Tiếp xúc ngoài."),("C.","Tiếp xúc trong."),("D.","Ở ngoài nhau.")]},
        ],
        'b1': [("a) ", r"$(2x-8)(3x+5)=0$"), ("b) ", r"$\begin{cases}2x+5y=19\\2x-y=1\end{cases}$"), ("c) ", r"$6x - 7 > 2(x + 1) + 3$")],
        'b2': [
            ("a) ", r"Tính giá trị biểu thức: $A = \sqrt{50} - 3\sqrt{18} + \sqrt{72} + \sqrt[3]{-27}$."),
            ("b) ", r"Rút gọn biểu thức: $P = \left(\frac{5}{\sqrt{x}-1} + \frac{5}{\sqrt{x}+1}\right)\cdot\frac{\sqrt{x}-1}{\sqrt{x}}$ với $x > 0, x \ne 1$."),
            ("c) ", r"Tìm tất cả các giá trị nguyên của $x$ để biểu thức $P$ nhận giá trị nguyên."),
        ],
        'b3_stem': r"Trong buổi chiếu phim gây quỹ thiện nguyện, ban tổ chức bán được $150$ vé gồm vé người lớn ($80\text{ }000$ đồng/vé) và vé học sinh ($50\text{ }000$ đồng/vé), thu được tổng cộng $9\text{ }600\text{ }000$ đồng.",
        'b3_subs': [
            ("a) ", "Tính số vé người lớn và số vé học sinh đã bán."),
            ("b) ", r"Sau khi trừ chi phí thuê rạp và tổ chức là $1\text{ }600\text{ }000$ đồng, toàn bộ số tiền còn lại được chia thành các phần quà trị giá $500\text{ }000$ đồng/suất. Hỏi ban tổ chức trao được nhiều nhất bao nhiêu suất quà?"),
        ],
        'b4_stem': r"Cho đường tròn $(O; 10\text{ cm})$, dây $AB = 16\text{ cm}$. Kẻ $OH \perp AB$ tại $H$. Tia $OH$ cắt tiếp tuyến tại $A$ của đường tròn $(O)$ tại $C$ (hình vẽ).",
        'b4_subs': [
            ("a) ", r"Chứng minh $H$ là trung điểm của $AB$ và tính $OH$."),
            ("b) ", r"Chứng minh $CB$ là tiếp tuyến của $(O)$ và bốn điểm $O, A, C, B$ cùng thuộc một đường tròn."),
            ("c) ", r"Tính $OC, AC$ và diện tích tứ giác $OACB$."),
        ],
        'b4_fig': 'd2_b4.png',
        'b5_stem': r"Một chiếc thang dài $AB = 8\text{ m}$ dựa vào bức tường thẳng đứng tạo với mặt đất góc $\widehat{ABC} = 60^\circ$ (đầu thang tại $A$, chân thang tại $B$, chân tường tại $C$, hình vẽ).",
        'b5_subs': [
            ("a) ", r"Tính khoảng cách $BC$ và chiều cao $AC$ (làm tròn đến chữ số thập phân thứ hai)."),
            ("b) ", r"Cần dịch chân thang $B$ ra xa tường thêm bao nhiêu mét để thang tạo với mặt đất góc $45^\circ$ (làm tròn đến chữ số thập phân thứ hai)? Đèn gắn tại $A$ chiếu xuống mặt đất vùng sáng hình quạt tròn tâm $C$, bán kính $BC = 4\text{ m}$, góc ở tâm $120^\circ$. Tính diện tích vùng sáng đó ($\pi \approx 3,14$, làm tròn đến chữ số thập phân thứ hai)."),
        ],
        'b5_fig': 'd2_b5.png', 'b5_w': 4.1,
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"$2x-8=0$ hoặc $3x+5=0$", "0,25"), (r"$x=4$ hoặc $x=-\frac{5}{3}$.", "0,25")]),
            ("Bài 1b\n(0,5 đ)", [(r"Trừ hai PT: $6y=18 \Rightarrow y=3$.", "0,25"), (r"Thay $y=3 \Rightarrow x=2$. Nghiệm $(2; 3)$.", "0,25")]),
            ("Bài 1c\n(0,5 đ)", [(r"$6x-7 > 2x+5 \Rightarrow 4x > 12$", "0,25"), (r"$\Rightarrow x > 3$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$A = 5\sqrt{2} - 9\sqrt{2} + 6\sqrt{2} - 3$", "0,25"), (r"$A = 2\sqrt{2} - 3$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$P = \frac{10\sqrt{x}}{(\sqrt{x}-1)(\sqrt{x}+1)}\cdot\frac{\sqrt{x}-1}{\sqrt{x}}$", "0,25"), (r"$P = \frac{10}{\sqrt{x}+1}$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [(r"$\sqrt{x}+1 \in \text{Ư}(10)$ và $> 1 \Rightarrow \sqrt{x}+1 \in \{2; 5; 10\}$.", "0,25"), (r"$x \in \{1; 16; 81\}$. Loại $x=1 \Rightarrow x \in \{16; 81\}$.", "0,25")]),
            ("Bài 3a\n(0,5 đ)", [(r"Hệ PT: $\begin{cases}x+y=150\\80\text{ }000x+50\text{ }000y=9\text{ }600\text{ }000\end{cases}$", "0,25"), (r"Giải ra $x=70$ vé người lớn, $y=80$ vé học sinh.", "0,25")]),
            ("Bài 3b\n(0,5 đ)", [(r"Số tiền còn lại: $9\text{ }600\text{ }000 - 1\text{ }600\text{ }000 = 8\text{ }000\text{ }000$ đồng.", "0,25"), (r"Số suất quà: $8\text{ }000\text{ }000 : 500\text{ }000 = 16$ suất.", "0,25")]),
            ("Bài 4a\n(0,5 đ)", [(r"$\triangle OAB$ cân tại $O$, $OH\perp AB \Rightarrow H$ là trung điểm $AB \Rightarrow HA=8\text{ cm}$.", "0,25"), (r"$OH = \sqrt{10^2-8^2} = 6\text{ cm}$.", "0,25")]),
            ("Bài 4b\n(1,0 đ)", [(r"$OH$ trung trực $AB \Rightarrow CA=CB, \widehat{AOC}=\widehat{BOC}$.", "0,25"), (r"$\triangle OAC = \triangle OBC$ (c.g.c).", "0,25"), (r"$\widehat{OBC}=\widehat{OAC}=90^\circ \Rightarrow CB$ là tiếp tuyến của $(O)$.", "0,25"), (r"$O, A, C, B$ cùng thuộc đường tròn đường kính $OC$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"$\cos\widehat{AOC}=\frac{3}{5}, \tan\widehat{AOC}=\frac{4}{3} \Rightarrow OC=\frac{50}{3}\text{ cm}, AC=\frac{40}{3}\text{ cm}$.", "0,25"), (r"$S_{OACB} = OA\cdot AC = 10\cdot\frac{40}{3} = \frac{400}{3}\text{ cm}^2$.", "0,25")]),
            ("Bài 5a\n(0,5 đ)", [(r"$BC = 8\cos 60^\circ = 4\text{ m}$.", "0,25"), (r"$AC = 8\sin 60^\circ = 4\sqrt{3} \approx 6,93\text{ m}$.", "0,25")]),
            ("Bài 5b\n(0,5 đ)", [(r"$BC' = 8\cos 45^\circ = 4\sqrt{2} \approx 5,66\text{ m}$; dịch thêm $1,66\text{ m}$.", "0,25"), (r"$S_q \approx \frac{3,14\cdot 4^2\cdot 120}{360} \approx 16,75\text{ m}^2$.", "0,25")]),
        ]
    },
    # ---------- ĐỀ 3 TOÁN 9 ----------
    {
        'filename': 'De_3_Toan_9_HKI_2026_2027.docx', 'label_upper': 'ĐỀ 3',
        'mcq_ans': ['D','A','B','C','D','A','B','C','D','B','C','A'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Điều kiện xác định của phương trình $\frac{1}{x - 6} + \frac{2}{x + 3} = 3$ là", 'opts': [("A.",r"$x \ne 6$."),("B.",r"$x \ne -3$."),("C.",r"$x \ne -6$ và $x \ne 3$."),("D.",r"$x \ne 6$ và $x \ne -3$.")]},
            {'stem': "Phương trình nào sau đây là phương trình bậc nhất hai ẩn?", 'opts': [("A.",r"$5x - y = 7$."),("B.",r"$x^2 + y^2 = 4$."),("C.",r"$0x + 0y = 1$."),("D.",r"$xy = 8$.")]},
            {'stem': r"Cặp số $(-2; 1)$ là nghiệm của hệ phương trình nào?", 'opts': [
                ("A.",r"$\begin{cases}x+y=1\\x-y=-3\end{cases}$"),("B.",r"$\begin{cases}x+y=-1\\2x+y=-3\end{cases}$"),
                ("C.",r"$\begin{cases}x-y=3\\2x+y=-3\end{cases}$"),("D.",r"$\begin{cases}x+2y=2\\x-y=-3\end{cases}$")
            ]},
            {'stem': r"Cho $x \le y$. Khẳng định nào sau đây là sai?", 'opts': [("A.",r"$x + 4 \le y + 4$."),("B.",r"$2x \le 2y$."),("C.",r"$-3x \le -3y$."),("D.",r"$x - 2 \le y - 2$.")]},
            {'stem': r"Nghiệm của bất phương trình $-2x + 8 \ge 0$ là", 'opts': [("A.",r"$x \ge 4$."),("B.",r"$x > 4$."),("C.",r"$x \le -4$."),("D.",r"$x \le 4$.")]},
            {'stem': r"Căn bậc ba của $216$ là", 'opts': [("A.","$6$."),("B.","$-6$."),("C.","$36$."),("D.","$16$.")]},
            {'stem': r"Điều kiện xác định của căn thức $\sqrt{4x + 12}$ là", 'opts': [("A.",r"$x \ge 3$."),("B.",r"$x \ge -3$."),("C.",r"$x \le -3$."),("D.",r"$x > -3$.")]},
            {'stem': r"Giá trị của biểu thức $\sqrt{(4 - \sqrt{15})^2}$ là", 'opts': [("A.",r"$\sqrt{15} - 4$."),("B.",r"$4 + \sqrt{15}$."),("C.",r"$4 - \sqrt{15}$."),("D.","$1$.")]},
            {'stem': r"Cho $\triangle PQR$ vuông tại $P$ như hình vẽ bên. Giá trị của $\cos Q$ bằng", 'side_fig': 'd3_c9.png', 'opts': [("A.",r"$\frac{24}{25}$."),("B.",r"$\frac{7}{24}$."),("C.",r"$\frac{24}{7}$."),("D.",r"$\frac{7}{25}$.")]},
            {'stem': r"Với góc nhọn $\alpha$, khẳng định nào sau đây là đúng?", 'opts': [("A.",r"$\sin\alpha = \tan\alpha$."),("B.",r"$\sin(90^\circ - \alpha) = \cos\alpha$."),("C.",r"$\tan(90^\circ - \alpha) = \tan\alpha$."),("D.",r"$\cos(90^\circ - \alpha) = \cos\alpha$.")]},
            {'stem': r"Cho đường tròn $(O; 4\text{ cm})$ và góc ở tâm $\widehat{AOB} = 80^\circ$ (hình vẽ). Số đo cung lớn $\wideparen{AB}$ bằng", 'side_fig': 'd3_c11.png', 'fig_w': 3.0, 'opts': [("A.",r"$80^\circ$."),("B.",r"$160^\circ$."),("C.",r"$280^\circ$."),("D.",r"$100^\circ$.")]},
            {'stem': r"Hai đường tròn $(O; 7\text{ cm})$ và $(O'; 5\text{ cm})$ có $OO' = 1\text{ cm}$. Vị trí tương đối của chúng là", 'opts': [("A.","Đựng nhau."),("B.","Tiếp xúc trong."),("C.","Cắt nhau."),("D.","Ở ngoài nhau.")]},
        ],
        'b1': [("a) ", r"$\frac{1}{x-4} + \frac{2}{x+4} = \frac{14}{x^2-16}$"), ("b) ", r"$\begin{cases}4x-3y=7\\x+3y=13\end{cases}$"), ("c) ", r"$3(x - 2) + 1 \ge x + 5$")],
        'b2': [
            ("a) ", r"Tính giá trị biểu thức: $A = \sqrt{20} + 2\sqrt{45} - \sqrt{80} - \sqrt[3]{64}$."),
            ("b) ", r"Rút gọn biểu thức: $P = \left(\frac{3}{\sqrt{x}-2} + \frac{3}{\sqrt{x}+2}\right)\cdot\frac{\sqrt{x}-2}{\sqrt{x}}$ với $x > 0, x \ne 4$."),
            ("c) ", r"Tìm tất cả các giá trị nguyên của $x$ để biểu thức $P$ nhận giá trị nguyên."),
        ],
        'b3_stem': r"Trong tháng đầu, hai tổ sản xuất may được tổng cộng $600$ chiếc áo. Sang tháng sau, tổ I vượt mức $20\%$, tổ II vượt mức $10\%$ nên cả hai tổ may được $690$ chiếc áo.",
        'b3_subs': [
            ("a) ", "Tính số áo mỗi tổ may được trong tháng đầu."),
            ("b) ", r"Biết doanh thu mỗi chiếc áo tổ I là $180\text{ }000$ đồng, tổ II là $150\text{ }000$ đồng. Công ty thưởng $12\%$ trên phần tổng doanh thu tháng sau vượt quá $100\text{ }000\text{ }000$ đồng. Tính số tiền thưởng cả hai tổ nhận được."),
        ],
        'b4_stem': r"Cho đường tròn $(O; 4\text{ cm})$ và điểm $M$ ngoài đường tròn sao cho $OM = 8\text{ cm}$. Kẻ hai tiếp tuyến $MA, MB$ của $(O)$ ($A, B$ là tiếp điểm). Gọi $H = OM \cap AB$ (hình vẽ).",
        'b4_subs': [
            ("a) ", r"Chứng minh bốn điểm $M, A, O, B$ cùng thuộc một đường tròn. Chỉ rõ tâm và bán kính."),
            ("b) ", r"Chứng minh $OM \perp AB$ tại $H$ và tính $MA, OH, AB$."),
            ("c) ", r"Tính chu vi và diện tích $\triangle MAB$."),
        ],
        'b4_fig': 'd3_b4.png',
        'b5_stem': r"Một cột cờ cao $AB = 30\text{ m}$ dựng thẳng đứng trên sân phẳng ($B$ là chân cột cờ). Một người đi bộ tiến thẳng về phía $B$. Tại $C$ nhìn lên đỉnh $A$ với góc nâng $\widehat{ACB} = 30^\circ$; sau $2$ phút đi đều đến $D$ nhìn lên $A$ với góc nâng $\widehat{ADB} = 60^\circ$ (hình vẽ).",
        'b5_subs': [
            ("a) ", r"Tính khoảng cách $BD$ và $BC$ (làm tròn đến chữ số thập phân thứ nhất)."),
            ("b) ", r"Tính vận tốc trung bình của người đi bộ ($\text{m/phút}$, làm tròn đến chữ số thập phân thứ nhất). Biết đèn pha chân cột $B$ chiếu sáng vùng hình quạt tròn bán kính $R = 20\text{ m}$, góc ở tâm $90^\circ$. Tính diện tích vùng sáng đó ($\pi \approx 3,14$, làm tròn đến hàng đơn vị)."),
        ],
        'b5_fig': 'd3_b5.png',
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"ĐKXĐ: $x \ne \pm 4$. Khử mẫu: $(x+4)+2(x-4)=14$", "0,25"), (r"$3x-4=14 \Rightarrow x=6$ (TMĐK). Vậy $x=6$.", "0,25")]),
            ("Bài 1b\n(0,5 đ)", [(r"Cộng hai PT: $5x=20 \Rightarrow x=4$.", "0,25"), (r"Thay $x=4 \Rightarrow y=3$. Nghiệm $(4; 3)$.", "0,25")]),
            ("Bài 1c\n(0,5 đ)", [(r"$3x-5 \ge x+5 \Rightarrow 2x \ge 10$", "0,25"), (r"$\Rightarrow x \ge 5$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$A = 2\sqrt{5} + 6\sqrt{5} - 4\sqrt{5} - 4$", "0,25"), (r"$A = 4\sqrt{5} - 4$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$P = \frac{6\sqrt{x}}{(\sqrt{x}-2)(\sqrt{x}+2)}\cdot\frac{\sqrt{x}-2}{\sqrt{x}}$", "0,25"), (r"$P = \frac{6}{\sqrt{x}+2}$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [(r"$\sqrt{x}+2 \in \text{Ư}(6)$ và $> 2 \Rightarrow \sqrt{x}+2 \in \{3; 6\}$.", "0,25"), (r"$\sqrt{x} \in \{1; 4\} \Rightarrow x \in \{1; 16\}$ (đều thỏa mãn ĐKXĐ).", "0,25")]),
            ("Bài 3a\n(0,5 đ)", [(r"Hệ PT: $\begin{cases}x+y=600\\1,2x+1,1y=690\end{cases}$", "0,25"), (r"Giải ra $x=300$ áo (tổ I), $y=300$ áo (tổ II).", "0,25")]),
            ("Bài 3b\n(0,5 đ)", [(r"Tháng sau: $360$ áo (tổ I), $330$ áo (tổ II). Doanh thu: $114\text{ }300\text{ }000$ đ.", "0,25"), (r"Tiền thưởng: $12\% \cdot 14\text{ }300\text{ }000 = 1\text{ }716\text{ }000$ (đồng).", "0,25")]),
            ("Bài 4a\n(0,5 đ)", [(r"$\widehat{OAM}=\widehat{OBM}=90^\circ$", "0,25"), (r"$M, A, O, B$ cùng thuộc đường tròn đường kính $OM$ (tâm trung điểm $OM$, bán kính $4\text{ cm}$).", "0,25")]),
            ("Bài 4b\n(1,0 đ)", [(r"$OA=OB, MA=MB \Rightarrow OM \perp AB$ tại $H$.", "0,25"), (r"$MA = \sqrt{8^2-4^2} = 4\sqrt{3}\text{ cm}$.", "0,25"), (r"$\cos\widehat{AOM} = \frac{4}{8} = \frac{1}{2} \Rightarrow \widehat{AOM} = 60^\circ$.", "0,25"), (r"$OH = 2\text{ cm}$; $AB = 2AH = 4\sqrt{3}\text{ cm}$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"Chu vi $\triangle MAB$: $12\sqrt{3}\text{ cm}$.", "0,25"), (r"$MH = 6\text{ cm} \Rightarrow S_{\triangle MAB} = \frac{1}{2}\cdot 6\cdot 4\sqrt{3} = 12\sqrt{3}\text{ cm}^2$.", "0,25")]),
            ("Bài 5a\n(0,5 đ)", [(r"$BD = \frac{30}{\tan 60^\circ} = 10\sqrt{3} \approx 17,3\text{ m}$.", "0,25"), (r"$BC = \frac{30}{\tan 30^\circ} = 30\sqrt{3} \approx 52,0\text{ m}$.", "0,25")]),
            ("Bài 5b\n(0,5 đ)", [(r"$CD = 20\sqrt{3} \approx 34,64\text{ m} \Rightarrow v = \frac{CD}{2} \approx 17,3\text{ m/phút}$.", "0,25"), (r"$S_q \approx \frac{3,14\cdot 20^2\cdot 90}{360} = 314\text{ m}^2$.", "0,25")]),
        ]
    },
    # ---------- ĐỀ 4 TOÁN 9 ----------
    {
        'filename': 'De_4_Toan_9_HKI_2026_2027.docx', 'label_upper': 'ĐỀ 4',
        'mcq_ans': ['B','D','A','C','B','D','A','C','A','D','B','C'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Nghiệm của phương trình tích $(4x - 8)(x + 7) = 0$ là", 'opts': [("A.",r"$x = 2$ hoặc $x = 7$."),("B.",r"$x = 2$ hoặc $x = -7$."),("C.",r"$x = -2$ hoặc $x = 7$."),("D.",r"$x = -2$ hoặc $x = -7$.")]},
            {'stem': "Hệ phương trình nào sau đây là hệ hai phương trình bậc nhất hai ẩn?", 'opts': [
                ("A.",r"$\begin{cases}x^2-y=3\\x+y=1\end{cases}$"),("B.",r"$\begin{cases}xy=2\\2x-y=5\end{cases}$"),
                ("C.",r"$\begin{cases}\frac{1}{x}+y=4\\x+y=2\end{cases}$"),("D.",r"$\begin{cases}3x+y=4\\x-2y=-5\end{cases}$")
            ]},
            {'stem': r"Cặp số $(4; 1)$ là nghiệm của hệ phương trình nào?", 'opts': [
                ("A.",r"$\begin{cases}x+y=5\\x-2y=2\end{cases}$"),("B.",r"$\begin{cases}x-y=5\\x+y=3\end{cases}$"),
                ("C.",r"$\begin{cases}2x+y=7\\x-y=3\end{cases}$"),("D.",r"$\begin{cases}x+3y=5\\2x-y=7\end{cases}$")
            ]},
            {'stem': r"Cho $a > b$. Khẳng định nào sau đây là đúng?", 'opts': [("A.",r"$-5a > -5b$."),("B.",r"$a - 3 < b - 3$."),("C.",r"$4a + 1 > 4b + 1$."),("D.",r"$-a > -b$.")]},
            {'stem': "Bất phương trình nào sau đây là bất phương trình bậc nhất một ẩn?", 'opts': [("A.",r"$x^2 - 9 \le 0$."),("B.",r"$7x + 14 > 0$."),("C.",r"$0x + 2 \ge 0$."),("D.",r"$3x - y < 1$.")]},
            {'stem': r"Căn bậc hai số học của $121$ là", 'opts': [("A.","$-11$."),("B.","$11$ và $-11$."),("C.","$22$."),("D.","$11$.")]},
            {'stem': r"Điều kiện xác định của căn thức $\sqrt{6 - 3x}$ là", 'opts': [("A.",r"$x \le 2$."),("B.",r"$x \ge 2$."),("C.",r"$x < 2$."),("D.",r"$x > 2$.")]},
            {'stem': r"Giá trị của biểu thức $\sqrt[3]{-27} + \sqrt{(-5)^2}$ là", 'opts': [("A.","$-8$."),("B.","$8$."),("C.","$2$."),("D.","$-2$.")]},
            {'stem': r"Cho $\triangle ABC$ vuông tại $A$ như hình vẽ bên. Giá trị của $\cot B$ bằng", 'side_fig': 'd4_c9.png', 'opts': [("A.",r"$\frac{3}{4}$."),("B.",r"$\frac{4}{3}$."),("C.",r"$\frac{3}{5}$."),("D.",r"$\frac{4}{5}$.")]},
            {'stem': r"Giá trị của biểu thức $2\sin 30^\circ + \tan 45^\circ$ bằng", 'opts': [("A.","$1$."),("B.",r"$\sqrt{3}$."),("C.","$0$."),("D.","$2$.")]},
            {'stem': "Đường thẳng $d$ và đường tròn $(O; R)$ tiếp xúc nhau khi khoảng cách $h$ từ $O$ đến $d$ thỏa mãn", 'opts': [("A.",r"$h < R$."),("B.",r"$h = R$."),("C.",r"$h > R$."),("D.",r"$h = 2R$.")]},
            {'stem': r"Hai đường tròn $(O; 8\text{ cm})$ và $(O'; 5\text{ cm})$ có $OO' = 3\text{ cm}$. Vị trí tương đối của chúng là", 'opts': [("A.","Tiếp xúc ngoài."),("B.","Cắt nhau."),("C.","Tiếp xúc trong."),("D.","Ở ngoài nhau.")]},
        ],
        'b1': [("a) ", r"$(4x-12)(5x+2)=0$"), ("b) ", r"$\begin{cases}5x+2y=19\\2x-2y=2\end{cases}$"), ("c) ", r"$7x + 2 < 4(x + 3) + 5$")],
        'b2': [
            ("a) ", r"Tính giá trị biểu thức: $A = \sqrt{28} - 2\sqrt{63} + \sqrt{112} + \sqrt[3]{125}$."),
            ("b) ", r"Rút gọn biểu thức: $P = \left(\frac{9}{2(\sqrt{x}-2)} + \frac{9}{2(\sqrt{x}+2)}\right)\cdot\frac{\sqrt{x}-2}{\sqrt{x}}$ với $x > 0, x \ne 4$."),
            ("c) ", r"Tìm tất cả các giá trị nguyên của $x$ để biểu thức $P$ nhận giá trị nguyên."),
        ],
        'b3_stem': r"Một cửa hàng nhập tổng cộng $80\text{ kg}$ hai loại trái cây là táo và nho hết $4\text{ }400\text{ }000$ đồng. Biết giá nhập mỗi ki-lô-gam táo là $45\text{ }000$ đồng và nho là $70\text{ }000$ đồng.",
        'b3_subs': [
            ("a) ", "Tính khối lượng táo và nho cửa hàng đã nhập."),
            ("b) ", r"Cửa hàng bán hết toàn bộ với giá $60\text{ }000$ đồng/kg táo và $90\text{ }000$ đồng/kg nho, chi phí vận chuyển là $360\text{ }000$ đồng. Số tiền lãi ròng dùng mua các thùng sữa trị giá $300\text{ }000$ đồng/thùng tặng nhà mở. Hỏi mua được nhiều nhất bao nhiêu thùng và còn dư bao nhiêu tiền?"),
        ],
        'b4_stem': r"Cho đường tròn $(O; 5\text{ cm})$, dây $AB = 6\text{ cm}$. Kẻ $OH \perp AB$ tại $H$. Tia $OH$ cắt tiếp tuyến tại $A$ của $(O)$ ở điểm $C$ (hình vẽ).",
        'b4_subs': [
            ("a) ", r"Chứng minh $H$ là trung điểm của $AB$ và tính $OH$."),
            ("b) ", r"Chứng minh $CB$ là tiếp tuyến của $(O)$ và bốn điểm $O, A, C, B$ cùng thuộc một đường tròn."),
            ("c) ", r"Tính $OC, AC$ và diện tích tứ giác $OACB$."),
        ],
        'b4_fig': 'd4_b4.png',
        'b5_stem': r"Một dây cáp căng thẳng dài $AB = 10\text{ m}$ nối từ đỉnh cột điện thẳng đứng $A$ xuống điểm neo $B$ trên mặt đất tạo với mặt đất góc $\widehat{ABC} = 60^\circ$ ($C$ là chân cột, hình vẽ).",
        'b5_subs': [
            ("a) ", r"Tính khoảng cách $BC$ và chiều cao cột điện $AC$ (làm tròn đến chữ số thập phân thứ hai)."),
            ("b) ", r"Cần dịch điểm neo $B$ ra xa chân cột thêm bao nhiêu mét để dây cáp dài $10\text{ m}$ tạo với mặt đất góc $45^\circ$ (làm tròn đến chữ số thập phân thứ hai)? Biết quanh chân cột $C$ có vùng cách li hình quạt tròn bán kính $BC = 5\text{ m}$, góc ở tâm $144^\circ$. Tính diện tích vùng cách li đó ($\pi \approx 3,14$, làm tròn đến chữ số thập phân thứ hai)."),
        ],
        'b5_fig': 'd4_b5.png', 'b5_w': 4.1,
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"$4x-12=0$ hoặc $5x+2=0$", "0,25"), (r"$x=3$ hoặc $x=-\frac{2}{5}$.", "0,25")]),
            ("Bài 1b\n(0,5 đ)", [(r"Cộng hai PT: $7x=21 \Rightarrow x=3$.", "0,25"), (r"Thay $x=3 \Rightarrow y=2$. Nghiệm $(3; 2)$.", "0,25")]),
            ("Bài 1c\n(0,5 đ)", [(r"$7x+2 < 4x+17 \Rightarrow 3x < 15$", "0,25"), (r"$\Rightarrow x < 5$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$A = 2\sqrt{7} - 6\sqrt{7} + 4\sqrt{7} + 5$", "0,25"), (r"$A = 5$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$P = \frac{9\sqrt{x}}{(\sqrt{x}-2)(\sqrt{x}+2)}\cdot\frac{\sqrt{x}-2}{\sqrt{x}}$", "0,25"), (r"$P = \frac{9}{\sqrt{x}+2}$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [(r"$\sqrt{x}+2 \in \text{Ư}(9)$ và $> 2 \Rightarrow \sqrt{x}+2 \in \{3; 9\}$.", "0,25"), (r"$\sqrt{x} \in \{1; 7\} \Rightarrow x \in \{1; 49\}$ (thỏa mãn ĐKXĐ).", "0,25")]),
            ("Bài 3a\n(0,5 đ)", [(r"Hệ PT: $\begin{cases}x+y=80\\45\text{ }000x+70\text{ }000y=4\text{ }400\text{ }000\end{cases}$", "0,25"), (r"Giải ra $x=48\text{ kg}$ táo, $y=32\text{ kg}$ nho.", "0,25")]),
            ("Bài 3b\n(0,5 đ)", [(r"Lãi gộp: $48\cdot 15\text{ }000 + 32\cdot 20\text{ }000 = 1\text{ }360\text{ }000$ đ. Lãi ròng: $1\text{ }000\text{ }000$ đ.", "0,25"), (r"$1\text{ }000\text{ }000 = 3\cdot 300\text{ }000 + 100\text{ }000 \Rightarrow$ tối đa $3$ thùng, dư $100\text{ }000$ đ.", "0,25")]),
            ("Bài 4a\n(0,5 đ)", [(r"$H$ là trung điểm $AB \Rightarrow HA = 3\text{ cm}$.", "0,25"), (r"$OH = \sqrt{5^2-3^2} = 4\text{ cm}$.", "0,25")]),
            ("Bài 4b\n(1,0 đ)", [(r"$OH$ trung trực $AB \Rightarrow CA=CB, \widehat{AOC}=\widehat{BOC}$.", "0,25"), (r"$\triangle OAC = \triangle OBC$ (c.g.c).", "0,25"), (r"$\widehat{OBC}=\widehat{OAC}=90^\circ \Rightarrow CB$ là tiếp tuyến của $(O)$.", "0,25"), (r"$O, A, C, B$ cùng thuộc đường tròn đường kính $OC$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"$\cos\widehat{AOC}=\frac{4}{5}, \tan\widehat{AOC}=\frac{3}{4} \Rightarrow OC=\frac{25}{4}\text{ cm}, AC=\frac{15}{4}\text{ cm}$.", "0,25"), (r"$S_{OACB} = OA\cdot AC = 5\cdot\frac{15}{4} = \frac{75}{4}\text{ cm}^2$.", "0,25")]),
            ("Bài 5a\n(0,5 đ)", [(r"$BC = 10\cos 60^\circ = 5\text{ m}$.", "0,25"), (r"$AC = 10\sin 60^\circ = 5\sqrt{3} \approx 8,66\text{ m}$.", "0,25")]),
            ("Bài 5b\n(0,5 đ)", [(r"$BC' = 10\cos 45^\circ = 5\sqrt{2} \approx 7,07\text{ m}$; dịch thêm $2,07\text{ m}$.", "0,25"), (r"$S_q \approx \frac{3,14\cdot 5^2\cdot 144}{360} = 31,40\text{ m}^2$.", "0,25")]),
        ]
    },
    # ---------- ĐỀ 5 TOÁN 9 ----------
    {
        'filename': 'De_5_Toan_9_HKI_2026_2027.docx', 'label_upper': 'ĐỀ 5',
        'mcq_ans': ['A','B','C','D','C','D','B','A','B','A','D','C'], # 3A,3B,3C,3D
        'mcqs': [
            {'stem': r"Điều kiện xác định của phương trình $\frac{4}{x - 7} + \frac{1}{x + 5} = 0$ là", 'opts': [("A.",r"$x \ne 7$ và $x \ne -5$."),("B.",r"$x \ne -7$ và $x \ne 5$."),("C.",r"$x \ne 7$."),("D.",r"$x \ne -5$.")]},
            {'stem': "Phương trình nào sau đây là phương trình bậc nhất hai ẩn?", 'opts': [("A.",r"$x^2 + 3y = 2$."),("B.",r"$-2x + 7y = 9$."),("C.",r"$xy + 2x = 1$."),("D.",r"$0x + 0y = 6$.")]},
            {'stem': r"Cặp số $(2; 3)$ là nghiệm của hệ phương trình nào?", 'opts': [
                ("A.",r"$\begin{cases}x+y=6\\x-y=-1\end{cases}$"),("B.",r"$\begin{cases}x-y=1\\2x+y=7\end{cases}$"),
                ("C.",r"$\begin{cases}x+y=5\\2x-y=1\end{cases}$"),("D.",r"$\begin{cases}2x+y=5\\x+y=5\end{cases}$")
            ]},
            {'stem': r"Cho $a < b$. Khẳng định nào sau đây là sai?", 'opts': [("A.",r"$a + 6 < b + 6$."),("B.",r"$a - 2 < b - 2$."),("C.",r"$4a < 4b$."),("D.",r"$-3a < -3b$.")]},
            {'stem': r"Nghiệm của bất phương trình $5x - 20 \ge 0$ là", 'opts': [("A.",r"$x > 4$."),("B.",r"$x \le 4$."),("C.",r"$x \ge 4$."),("D.",r"$x \ge -4$.")]},
            {'stem': r"Căn bậc ba của $-343$ là", 'opts': [("A.","$7$."),("B.","$-49$."),("C.","$49$."),("D.","$-7$.")]},
            {'stem': r"Điều kiện xác định của căn thức $\sqrt{5x - 15}$ là", 'opts': [("A.",r"$x > 3$."),("B.",r"$x \ge 3$."),("C.",r"$x \le 3$."),("D.",r"$x \ge -3$.")]},
            {'stem': r"Giá trị của biểu thức $\sqrt{(5 - \sqrt{27})^2}$ là", 'opts': [("A.",r"$\sqrt{27} - 5$."),("B.",r"$5 - \sqrt{27}$."),("C.",r"$5 + \sqrt{27}$."),("D.","$2$.")]},
            {'stem': r"Cho $\triangle MNP$ vuông tại $M$ như hình vẽ bên. Giá trị của $\sin N$ bằng", 'side_fig': 'd5_c9.png', 'opts': [("A.",r"$\frac{5}{13}$."),("B.",r"$\frac{12}{13}$."),("C.",r"$\frac{5}{12}$."),("D.",r"$\frac{12}{5}$.")]},
            {'stem': r"Giá trị của biểu thức $\sin^2 35^\circ + \cos^2 35^\circ$ bằng", 'opts': [("A.","$1$."),("B.","$0$."),("C.","$2$."),("D.",r"$\frac{1}{2}$.")]},
            {'stem': r"Cho đường tròn $(O; 7\text{ cm})$ và góc ở tâm $\widehat{AOB} = 140^\circ$ (hình vẽ). Số đo cung nhỏ $\wideparen{AB}$ bằng", 'side_fig': 'd5_c11.png', 'fig_w': 3.0, 'opts': [("A.",r"$70^\circ$."),("B.",r"$220^\circ$."),("C.",r"$40^\circ$."),("D.",r"$140^\circ$.")]},
            {'stem': r"Hai đường tròn $(O; 10\text{ cm})$ và $(O'; 6\text{ cm})$ có $OO' = 12\text{ cm}$. Vị trí tương đối của chúng là", 'opts': [("A.","Tiếp xúc ngoài."),("B.","Ở ngoài nhau."),("C.","Cắt nhau."),("D.","Tiếp xúc trong.")]},
        ],
        'b1': [("a) ", r"$\frac{2}{x-1} + \frac{3}{x+1} = \frac{24}{x^2-1}$"), ("b) ", r"$\begin{cases}3x+4y=18\\3x-y=3\end{cases}$"), ("c) ", r"$8x - 3 \ge 5(x - 1) + 14$")],
        'b2': [
            ("a) ", r"Tính giá trị biểu thức: $A = \sqrt{98} - 3\sqrt{32} + \sqrt{72} - \sqrt[3]{-64}$."),
            ("b) ", r"Rút gọn biểu thức: $P = \left(\frac{6}{\sqrt{x}-3} + \frac{6}{\sqrt{x}+3}\right)\cdot\frac{\sqrt{x}-3}{\sqrt{x}}$ với $x > 0, x \ne 9$."),
            ("c) ", r"Tìm tất cả các giá trị nguyên của $x$ để biểu thức $P$ nhận giá trị nguyên."),
        ],
        'b3_stem': r"Một nông trại bán tổng cộng $200$ con gà và vịt thu được $32\text{ }800\text{ }000$ đồng. Biết giá bán mỗi con gà là $180\text{ }000$ đồng và mỗi con vịt là $140\text{ }000$ đồng.",
        'b3_subs': [
            ("a) ", "Tính số con gà và số con vịt nông trại đã bán."),
            ("b) ", r"Sau khi trừ chi phí con giống và thức ăn là $18\text{ }800\text{ }000$ đồng, chủ trang trại dùng toàn bộ tiền lãi để mua máy ấp trứng giá $4\text{ }000\text{ }000$ đồng/máy. Hỏi mua được nhiều nhất bao nhiêu máy và còn dư bao nhiêu tiền?"),
        ],
        'b4_stem': r"Cho đường tròn $(O; 8\text{ cm})$ và điểm $M$ ngoài đường tròn sao cho $OM = 16\text{ cm}$. Kẻ hai tiếp tuyến $MA, MB$ của $(O)$ ($A, B$ là tiếp điểm). Gọi $H = OM \cap AB$ (hình vẽ).",
        'b4_subs': [
            ("a) ", r"Chứng minh bốn điểm $M, A, O, B$ cùng thuộc một đường tròn. Chỉ rõ tâm và bán kính."),
            ("b) ", r"Chứng minh $OM \perp AB$ tại $H$ và tính $MA, OH, AB$."),
            ("c) ", r"Tính chu vi và diện tích $\triangle MAB$."),
        ],
        'b4_fig': 'd5_b4.png',
        'b5_stem': r"Một tòa nhà cao $AB = 50\text{ m}$ dựng thẳng đứng trên mặt đất phẳng ($B$ là chân tòa nhà). Một xe máy đi thẳng về phía $B$. Tại $C$ nhìn lên đỉnh $A$ với góc nâng $\widehat{ACB} = 30^\circ$; sau $2$ phút đi đều đến $D$ nhìn lên $A$ với góc nâng $\widehat{ADB} = 45^\circ$ (hình vẽ).",
        'b5_subs': [
            ("a) ", r"Tính khoảng cách $BD$ và $BC$ (làm tròn đến chữ số thập phân thứ nhất)."),
            ("b) ", r"Tính vận tốc trung bình của xe máy ($\text{m/phút}$, làm tròn đến chữ số thập phân thứ nhất). Biết camera an ninh tại $B$ quét vùng hình quạt tròn bán kính $R = 40\text{ m}$, góc ở tâm $135^\circ$. Tính diện tích vùng camera quét được ($\pi \approx 3,14$, làm tròn đến hàng đơn vị)."),
        ],
        'b5_fig': 'd5_b5.png',
        'tl_rows': [
            ("Bài 1a\n(0,5 đ)", [(r"ĐKXĐ: $x \ne \pm 1$. Khử mẫu: $2(x+1)+3(x-1)=24$", "0,25"), (r"$5x-1=24 \Rightarrow x=5$ (TMĐK). Vậy $x=5$.", "0,25")]),
            ("Bài 1b\n(0,5 đ)", [(r"Trừ hai PT: $5y=15 \Rightarrow y=3$.", "0,25"), (r"Thay $y=3 \Rightarrow x=2$. Nghiệm $(2; 3)$.", "0,25")]),
            ("Bài 1c\n(0,5 đ)", [(r"$8x-3 \ge 5x+9 \Rightarrow 3x \ge 12$", "0,25"), (r"$\Rightarrow x \ge 4$.", "0,25")]),
            ("Bài 2a\n(0,5 đ)", [(r"$A = 7\sqrt{2} - 12\sqrt{2} + 6\sqrt{2} - (-4)$", "0,25"), (r"$A = \sqrt{2} + 4$", "0,25")]),
            ("Bài 2b\n(0,5 đ)", [(r"$P = \frac{12\sqrt{x}}{(\sqrt{x}-3)(\sqrt{x}+3)}\cdot\frac{\sqrt{x}-3}{\sqrt{x}}$", "0,25"), (r"$P = \frac{12}{\sqrt{x}+3}$", "0,25")]),
            ("Bài 2c\n(0,5 đ)", [(r"$\sqrt{x}+3 \in \text{Ư}(12)$ và $> 3 \Rightarrow \sqrt{x}+3 \in \{4; 6; 12\}$.", "0,25"), (r"$\sqrt{x} \in \{1; 3; 9\} \Rightarrow x \in \{1; 9; 81\}$. Loại $x=9 \Rightarrow x \in \{1; 81\}$.", "0,25")]),
            ("Bài 3a\n(0,5 đ)", [(r"Hệ PT: $\begin{cases}x+y=200\\180\text{ }000x+140\text{ }000y=32\text{ }800\text{ }000\end{cases}$", "0,25"), (r"Giải ra $x=120$ con gà, $y=80$ con vịt.", "0,25")]),
            ("Bài 3b\n(0,5 đ)", [(r"Tiền lãi: $32\text{ }800\text{ }000 - 18\text{ }800\text{ }000 = 14\text{ }000\text{ }000$ đồng.", "0,25"), (r"$14\text{ }000\text{ }000 = 3\cdot 4\text{ }000\text{ }000 + 2\text{ }000\text{ }000 \Rightarrow$ tối đa $3$ máy, dư $2\text{ }000\text{ }000$ đ.", "0,25")]),
            ("Bài 4a\n(0,5 đ)", [(r"$\widehat{OAM}=\widehat{OBM}=90^\circ$", "0,25"), (r"$M, A, O, B$ cùng thuộc đường tròn đường kính $OM$ (tâm trung điểm $OM$, bán kính $8\text{ cm}$).", "0,25")]),
            ("Bài 4b\n(1,0 đ)", [(r"$OA=OB, MA=MB \Rightarrow OM \perp AB$ tại $H$.", "0,25"), (r"$MA = \sqrt{16^2-8^2} = 8\sqrt{3}\text{ cm}$.", "0,25"), (r"$\cos\widehat{AOM} = \frac{8}{16} = \frac{1}{2} \Rightarrow \widehat{AOM} = 60^\circ$.", "0,25"), (r"$OH = 4\text{ cm}$; $AB = 2AH = 8\sqrt{3}\text{ cm}$.", "0,25")]),
            ("Bài 4c\n(0,5 đ)", [(r"Chu vi $\triangle MAB$: $24\sqrt{3}\text{ cm}$.", "0,25"), (r"$MH = 12\text{ cm} \Rightarrow S_{\triangle MAB} = \frac{1}{2}\cdot 12\cdot 8\sqrt{3} = 48\sqrt{3}\text{ cm}^2$.", "0,25")]),
            ("Bài 5a\n(0,5 đ)", [(r"$BD = 50\text{ m}$.", "0,25"), (r"$BC = \frac{50}{\tan 30^\circ} = 50\sqrt{3} \approx 86,6\text{ m}$.", "0,25")]),
            ("Bài 5b\n(0,5 đ)", [(r"$CD = 50\sqrt{3}-50 \approx 36,60\text{ m} \Rightarrow v = \frac{CD}{2} \approx 18,3\text{ m/phút}$.", "0,25"), (r"$S_q \approx \frac{3,14\cdot 40^2\cdot 135}{360} \approx 1884\text{ m}^2$.", "0,25")]),
        ]
    },
]

for spec in EXAMS_9:
    build_one_t9(spec)

# XML Hard Gate Audit on all 5 Toán 9 files
print("\n=== XML HARD GATE AUDIT (5 ĐỀ TOÁN 9) ===")
for spec in EXAMS_9:
    p = os.path.join(OUT_DIR, spec['filename'])
    with zipfile.ZipFile(p) as z:
        doc_xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
        hdr_xml = z.read("word/header1.xml").decode("utf-8", errors="ignore")
        ftr_xml = z.read("word/footer1.xml").decode("utf-8", errors="ignore")
        om = doc_xml.count("<m:oMath")
        im = doc_xml.count("<a:blip")
        raw_d = len(re.findall(r'\$', re.sub(r'<[^>]+>', '', doc_xml)))
        ok = (raw_d == 0 and "phantom" not in doc_xml and "***" not in doc_xml and "⇔" not in doc_xml
              and "⌒" not in doc_xml and "5B9BD5" in hdr_xml and "5B9BD5" in ftr_xml)
        print(f"[{spec['label_upper']}] oMath={om}, images={im}, raw_$={raw_d}, PASS={ok}")
