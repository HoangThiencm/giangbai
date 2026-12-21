import os, sys, math, pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import docx
from docx.shared import Pt, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\14.12'))
from twin_exam_common import (
    set_borders_none, set_borders_grid, set_cell_margins, set_cell_bg,
    add_rich, add_p, init_a4_doc, add_opts_row, add_center_pic,
    add_text_with_right_pic, add_hdc_block
)

OUT_DIR = pathlib.Path(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\17.12\TOAN 8 - 5 DE ON TAP 4 TRANG')
OUT_DIR.mkdir(parents=True, exist_ok=True)
FIG_DIR = pathlib.Path(r'TROLYTHIEN\TEMP\17.12\t8_4p_figs')
FIG_DIR.mkdir(parents=True, exist_ok=True)
CT_FIG = pathlib.Path(r'TROLYTHIEN\TEMP\14.12\ct_figs')


def add_exam_header_4p(doc, exam_no):
    htbl = doc.add_table(rows=1, cols=2)
    htbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_none(htbl)
    c0, c1 = htbl.rows[0].cells
    c0.width = Cm(7.5); c1.width = Cm(10.0)
    set_cell_margins(c0, 6, 6, 15, 15); set_cell_margins(c1, 6, 6, 15, 15)

    p0 = c0.paragraphs[0]; p0.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0.paragraph_format.space_after = Pt(1)
    add_rich(p0, "ÔN TẬP CUỐI HỌC KỲ 1", size=13)
    p0b = c0.add_paragraph(); p0b.alignment = WD_ALIGN_PARAGRAPH.CENTER; p0b.paragraph_format.space_after = Pt(3)
    add_rich(p0b, "**TRƯỜNG THCS TRẦN PHÚ**", size=12.5)

    bt = c0.add_table(rows=1, cols=1)
    bt.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(bt, "000000", "6")
    bc = bt.rows[0].cells[0]; bc.width = Cm(4.8)
    set_cell_margins(bc, 25, 25, 45, 45)
    bp = bc.paragraphs[0]; bp.alignment = WD_ALIGN_PARAGRAPH.CENTER; bp.paragraph_format.space_after = Pt(0)
    add_rich(bp, f"**ĐỀ LUYỆN TẬP SỐ {exam_no:02d}**", size=12.5)

    p1 = c1.paragraphs[0]; p1.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1.paragraph_format.space_after = Pt(1)
    add_rich(p1, "**PHIẾU ÔN TẬP CUỐI HỌC KỲ 1**", size=13)
    p1b = c1.add_paragraph(); p1b.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1b.paragraph_format.space_after = Pt(1)
    add_rich(p1b, "**NĂM HỌC: 2026 - 2027**", size=13)
    p1c = c1.add_paragraph(); p1c.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1c.paragraph_format.space_after = Pt(1)
    add_rich(p1c, "**MÔN: TOÁN 8**", size=13)
    p1d = c1.add_paragraph(); p1d.alignment = WD_ALIGN_PARAGRAPH.CENTER; p1d.paragraph_format.space_after = Pt(0)
    add_rich(p1d, "*Thời gian: 90 phút — Họ và tên: ........................................*", size=12)


def add_dotted_lines(container, count=3, ls=1.28, sa=1.5, width_cm=17.50, indent_cm=0.0):
    """Add dotted writing lines using right-aligned dot leader tab inside doc or table cell."""
    for _ in range(count):
        p = container.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p.paragraph_format
        pf.space_before = Pt(0); pf.space_after = Pt(sa); pf.line_spacing = ls
        if indent_cm > 0:
            pf.left_indent = Cm(indent_cm)
        pf.tab_stops.add_tab_stop(Cm(width_cm), docx.enum.text.WD_TAB_ALIGNMENT.RIGHT,
                                   docx.enum.text.WD_TAB_LEADER.DOTS)
        r = p.add_run("\t")
        r.font.name = "Times New Roman"; r.font.size = Pt(13)


def add_two_col_work(doc, left_text, right_text, dot_count=3, indent_cm=1.0):
    """Render two sub-items side-by-side in 2 clean columns, each with its own dotted lines."""
    t = doc.add_table(rows=1, cols=2)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_none(t)
    w_col = 8.75
    for ci, txt in enumerate([left_text, right_text]):
        c = t.rows[0].cells[ci]
        c.width = Cm(w_col)
        set_cell_margins(c, 15, 15, int(indent_cm * 567) if ci == 0 else 120, 100 if ci == 0 else 0)
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(0); p.paragraph_format.space_after = Pt(1.5)
        p.paragraph_format.line_spacing = 1.05
        add_rich(p, txt, size=13)
        if dot_count > 0:
            usable = w_col - (indent_cm if ci == 0 else 0.22) - 0.18
            add_dotted_lines(c, count=dot_count, ls=1.28, sa=1.5, width_cm=usable)


def add_mcq_answer_box(doc):
    """Add a 2-row answer grid (Câu 1..12) for students to fill in."""
    p_lbl = add_p(doc, "**Bảng trả lời trắc nghiệm** *(HS điền chữ cái A, B, C hoặc D vào ô tương ứng)*:",
                  size=12, sb=2, sa=2)
    t = doc.add_table(rows=2, cols=13)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_borders_grid(t, "000000", "4")
    t.rows[0].cells[0].paragraphs[0].add_run("Câu").bold = True
    t.rows[1].cells[0].paragraphs[0].add_run("Đáp án").bold = True
    for i in range(13):
        for r in (0, 1):
            c = t.rows[r].cells[i]
            c.width = Cm(1.9 if i == 0 else 1.30)
            set_cell_margins(c, 30, 30, 15, 15)
            if r == 0:
                set_cell_bg(c, "F2F2F2")
            p = c.paragraphs[0]; p.alignment = WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.space_after = Pt(0)
            if i > 0 and r == 0:
                add_rich(p, f"**{i}**", size=11)


def draw_pie(fname, title, labels, pcts):
    assert abs(sum(pcts) - 100.0) < 1e-6
    fig, ax = plt.subplots(figsize=(4.8, 3.0), dpi=300)
    colors = ['#5DADE2', '#58D68D', '#F5B041']
    wedges, _, _ = ax.pie(
        pcts, labels=None, autopct=lambda p: f'{p:.1f}%'.replace('.', ','),
        startangle=120, colors=colors,
        wedgeprops=dict(edgecolor='black', linewidth=0.9),
        textprops=dict(fontsize=9.5, fontweight='bold', color='#17202A')
    )
    ax.legend(wedges, labels, loc='center left', bbox_to_anchor=(0.95, 0.5), fontsize=9.5, frameon=False)
    ax.set_title(title, fontsize=10, fontweight='bold', pad=6)
    plt.tight_layout(pad=0.2)
    out = FIG_DIR / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


def draw_midline(fname, bc_val):
    fig, ax = plt.subplots(figsize=(3.4, 2.3), dpi=300)
    ax.set_aspect('equal')
    A, B, C = (2.2, 3.5), (0.0, 0.0), (5.4, 0.0)
    M, N = ((A[0]+B[0])/2, (A[1]+B[1])/2), ((A[0]+C[0])/2, (A[1]+C[1])/2)
    ax.plot([A[0], B[0], C[0], A[0]], [A[1], B[1], C[1], A[1]], 'k-', lw=1.6)
    ax.plot([M[0], N[0]], [M[1], N[1]], color='#1F618D', lw=1.6)
    for p1, p2 in [(A, M), (M, B)]:
        mx, my = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2
        ax.plot([mx-0.14, mx+0.14], [my+0.07, my-0.07], 'k-', lw=1.2)
    for p1, p2 in [(A, N), (N, C)]:
        mx, my = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2
        ax.plot([mx-0.12, mx+0.12], [my-0.09, my+0.09], 'k-', lw=1.2)
        ax.plot([mx-0.06, mx+0.18], [my-0.15, my+0.03], 'k-', lw=1.2)
    kw = dict(fontsize=11, fontfamily='DejaVu Serif', fontweight='bold')
    ax.text(A[0]-0.1, A[1]+0.2, 'A', **kw); ax.text(B[0]-0.4, B[1]-0.25, 'B', **kw); ax.text(C[0]+0.15, C[1]-0.25, 'C', **kw)
    ax.text(M[0]-0.55, M[1]+0.05, 'M', **kw); ax.text(N[0]+0.2, N[1]+0.05, 'N', **kw)
    ax.text((M[0]+N[0])/2, M[1]+0.18, 'x', ha='center', fontsize=11.5, fontweight='bold', color='#1F618D', style='italic')
    ax.text((B[0]+C[0])/2, -0.48, f'{bc_val} cm', ha='center', fontsize=11, fontweight='bold')
    ax.set_xlim(-0.8, 6.2); ax.set_ylim(-0.8, 4.15)
    ax.axis('off')
    plt.tight_layout(pad=0.1)
    out = FIG_DIR / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


def draw_bisector(fname, ab, ac, bc):
    fig, ax = plt.subplots(figsize=(4.0, 2.3), dpi=300)
    ax.set_aspect('equal')
    A, B, C = (2.1, 3.1), (0.0, 0.0), (5.8, 0.0)
    D = (B[0] + (ab / (ab + ac)) * (C[0] - B[0]), 0.0)
    ax.plot([A[0], B[0], C[0], A[0]], [A[1], B[1], C[1], A[1]], 'k-', lw=1.6)
    ax.plot([A[0], D[0]], [A[1], D[1]], color='#B03A2E', ls='--', lw=1.6)
    for pt in [A, B, C, D]:
        ax.plot(pt[0], pt[1], 'o', color='#1F618D', ms=4.2)
    kw = dict(fontsize=10.5, fontfamily='DejaVu Serif', fontweight='bold')
    ax.text(A[0]-0.1, A[1]+0.2, 'A (Điểm 1)', ha='center', **kw)
    ax.text(B[0]-0.2, B[1]-0.45, 'B (Điểm 2)', ha='center', **kw)
    ax.text(C[0]+0.1, C[1]-0.45, 'C (Điểm 3)', ha='center', **kw)
    ax.text(D[0], D[1]-0.45, 'D (Điểm 4)', ha='center', color='#B03A2E', **kw)
    ax.text(0.55, 1.8, f'{ab} m', fontsize=10, fontweight='bold', color='#1B4F72')
    ax.text(4.15, 1.8, f'{ac} m', fontsize=10, fontweight='bold', color='#1B4F72')
    ax.text(2.9, -0.85, f'BC = {bc} m', ha='center', fontsize=10, fontweight='bold')
    ax.set_xlim(-1.0, 6.8); ax.set_ylim(-1.05, 3.75)
    ax.axis('off')
    plt.tight_layout(pad=0.1)
    out = FIG_DIR / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


SPECS = [
    dict(no=1, c1=(2, 3, 2), c3=(2, 3), c5=4, c12_bad=350, c12_ok=[148, 155, 162],
         b1a=[("A^2 + 2AB + B^2", "(A + B)^2"), ("A^2 - B^2", "(A - B)(A + B)")],
         b1b=("-2x^2y^3", "3x^3y^2 + 5", "5y", "\\frac{3y^2}{x}", "-\\frac{1}{2}xy", "x + y", 2),
         b1c=[(2, 3, 4), (3, 2, 5)],
         b1d=[(2, 3), (3, 1)],
         b2a=[6, 9], b2b=[3, 5],
         pie_title="TỈ LỆ PHÁT THẢI KHÍ NHÀ KÍNH", pie_lbls=["Năng lượng", "Nông nghiệp", "Chất thải"], pie_pcts=[75.0, 15.0, 10.0], pie_tot=400,
         bc41=10, b5=(12, 18, 25), b5_ctx="vườn cây ăn quả"),
    dict(no=2, c1=(3, 1, 2), c3=(3, 2), c5=3, c12_bad=420, c12_ok=[150, 158, 164],
         b1a=[("A^2 - 2AB + B^2", "(A - B)^2"), ("(A + B)^2", "A^2 + 2AB + B^2")],
         b1b=("-4x^3y", "2x^2 + 7", "6x", "\\frac{5y}{x}", "\\frac{2}{3}x^2y^2", "2x - 1", 4),
         b1c=[(4, 2, 5), (2, 5, 3)],
         b1d=[(4, 2), (1, 5)],
         b2a=[8, 12], b2b=[4, 2],
         pie_title="CƠ CẤU DOANH THU QUÝ I", pie_lbls=["Bán lẻ", "Bán sỉ", "Trực tuyến"], pie_pcts=[60.0, 25.0, 15.0], pie_tot=500,
         bc41=12, b5=(10, 15, 20), b5_ctx="công viên cây xanh"),
    dict(no=3, c1=(2, 2, 4), c3=(2, 4), c5=5, c12_bad=380, c12_ok=[145, 152, 160],
         b1a=[("A^3 + B^3", "(A + B)(A^2 - AB + B^2)"), ("A^2 - B^2", "(A - B)(A + B)")],
         b1b=("7xy^2", "x^3 - 4y", "-9y", "\\frac{x}{y^2}", "0", "3x + 2y", 0),
         b1c=[(3, 4, 2), (5, 2, 3)],
         b1d=[(5, 4), (2, 6)],
         b2a=[10, 15], b2b=[6, 4],
         pie_title="TỈ LỆ RÁC THẢI SINH HOẠT", pie_lbls=["Hữu cơ", "Nhựa", "Giấy & khác"], pie_pcts=[65.0, 20.0, 15.0], pie_tot=320,
         bc41=14, b5=(14, 21, 30), b5_ctx="khu trồng hoa"),
    dict(no=4, c1=(4, 1, 3), c3=(4, 2), c5=4, c12_bad=500, c12_ok=[151, 159, 166],
         b1a=[("A^3 - B^3", "(A - B)(A^2 + AB + B^2)"), ("(A - B)^2", "A^2 - 2AB + B^2")],
         b1b=("-5x^2y", "4xy + 1", "8x^3", "\\frac{2}{x}", "-\\frac{3}{4}y^2", "x^2 - 9", 2),
         b1c=[(2, 5, 3), (4, 3, 2)],
         b1d=[(3, 5), (4, 1)],
         b2a=[7, 14], b2b=[5, 7],
         pie_title="TỈ LỆ DIỆN TÍCH CÂY TRỒNG", pie_lbls=["Lúa", "Cây ăn quả", "Hoa màu"], pie_pcts=[55.0, 30.0, 15.0], pie_tot=600,
         bc41=16, b5=(16, 24, 35), b5_ctx="vườn ươm giống"),
    dict(no=5, c1=(1, 4, 3), c3=(3, 3), c5=3, c12_bad=390, c12_ok=[149, 156, 163],
         b1a=[("A^2 + 2AB + B^2", "(A + B)^2"), ("A^3 + B^3", "(A + B)(A^2 - AB + B^2)")],
         b1b=("9x^2y^3", "x + y^2", "-3x", "\\frac{4y}{x^2}", "5", "2x^2 - y", 0),
         b1c=[(5, 3, 4), (3, 3, 5)],
         b1d=[(6, 2), (2, 7)],
         b2a=[11, 16], b2b=[8, 3],
         pie_title="TỈ LỆ SẢN LƯỢNG ĐIỆN", pie_lbls=["Nhiệt điện", "Thủy điện", "Tái tạo"], pie_pcts=[50.0, 30.0, 20.0], pie_tot=450,
         bc41=18, b5=(18, 27, 40), b5_ctx="sân tập thể thao"),
]


def add_exam_4p(doc, s):
    no = s['no']
    add_exam_header_4p(doc, no)

    # TRANG 1: PHẦN TRẮC NGHIỆM (12 câu) + BẢNG ĐIỀN ĐÁP ÁN
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Khoanh tròn và điền chữ cái đứng trước câu trả lời đúng vào bảng bên dưới:*", size=13, sb=2, sa=1)

    x0, y0, k1 = s['c1']
    v1 = x0*x0*y0 - k1*x0*y0
    add_p(doc, f"**Câu 1.** Giá trị của đa thức $A = x^2y - {k1}xy$ tại $x = {x0};\\; y = {y0}$ là:", sa=0.5)
    add_opts_row(doc, [f"A. ${v1+6}$.", f"B. ${v1}$.", f"C. ${v1-4}$.", f"D. ${v1+10}$."])

    add_p(doc, "**Câu 2.** Trong các biểu thức đại số sau, biểu thức nào **không phải** là đơn thức?", sa=0.5)
    add_opts_row(doc, [f"A. ${no+1}x + {no+2}y$.", f"B. ${no+2}x^2y$.", "C. $0$.", f"D. $-{no}xy^2$."])

    m3, n3 = s['c3']
    add_p(doc, f"**Câu 3.** Đơn thức nào sau đây đồng dạng với đơn thức $-{no+3}x^{m3}y^{n3}$?", sa=0.5)
    add_opts_row(doc, [
        f"A. $\\frac{{2}}{{5}}x^{m3+1}y^{n3}$.", f"B. $8x^{m3}y^{n3}z$.",
        f"C. $-6x^{n3}y^{m3+1}$.", f"D. ${no+5}x^{m3}y^{n3}$."
    ])

    add_p(doc, "**Câu 4.** Đẳng thức nào trong các đẳng thức sau là hằng đẳng thức hiệu của hai bình phương?", sa=0.5)
    add_opts_row(doc, [
        "A. $(A - B)^2 = A^2 - 2AB + B^2$.", "B. $(A + B)^2 = A^2 + 2AB + B^2$.",
        "C. $(A - B)^3 = A^3 - 3A^2B + 3AB^2 - B^3$.", "D. $A^2 - B^2 = (A - B)(A + B)$."
    ], cols=2)

    terms5 = [f"{no+1}xy", "-3x^3y^2", "+ 4y", f"- {no}", "+ x^2"][:s['c5']]
    add_p(doc, f"**Câu 5.** Đa thức ${' '.join(terms5)}$ có bao nhiêu hạng tử?", sa=0.5)
    add_opts_row(doc, [f"A. ${s['c5']-2}$.", f"B. ${s['c5']}$.", f"C. ${s['c5']-1}$.", f"D. ${s['c5']+1}$."])

    add_p(doc, "**Câu 6.** Cho các hình vẽ dưới đây. Đoạn thẳng $MN$ là đường trung bình của $\\Delta ABC$ trong hình nào?", sa=0.5)
    add_center_pic(doc, CT_FIG / 't8_c6.png', 14.5)
    add_opts_row(doc, ["A. Hình 1.", "B. Hình 2.", "C. Hình 3.", "D. Hình 4."])

    add_text_with_right_pic(doc, [
        "**Câu 7.** Cho hình vẽ bên, biết $DE \\parallel BC$. Tỉ số $\\frac{AD}{DB}$ bằng:",
        "**A.** $\\frac{AE}{AC}$.        **B.** $\\frac{EC}{AE}$.        **C.** $\\frac{AE}{EC}$.        **D.** $\\frac{BD}{AB}$."
    ], CT_FIG / 't8_c7.png', pic_w_cm=5.0, size=13)

    add_p(doc, "**Câu 8.** Trong các khẳng định sau, khẳng định nào là **sai**?", sa=0.5)
    add_opts_row(doc, [
        "A. Hình chữ nhật có hai đường chéo bằng nhau.", "B. Hình chữ nhật có $4$ góc vuông.",
        "C. Hình chữ nhật có hai đường chéo cắt nhau tại trung điểm mỗi đường.", "D. Hình chữ nhật có hai cạnh kề bằng nhau."
    ], cols=2)

    add_p(doc, "**Câu 9.** Hình thoi cần thêm yếu tố nào để trở thành hình vuông?", sa=0.5)
    add_opts_row(doc, [
        "A. Hai đường chéo vuông góc.", "B. Hai đường chéo bằng nhau.",
        "C. Các góc đối bằng nhau.", "D. Hai cạnh kề bằng nhau."
    ], cols=2)

    add_p(doc, "**Câu 10.** Trong các dãy dữ liệu sau đây, dữ liệu nào là số liệu liên tục?", sa=0.5)
    add_opts_row(doc, [
        "A. Số học sinh của mỗi lớp khối 8.", "B. Tên các bạn tổ 1 của lớp 8A.",
        "C. Tên các môn thể thao yêu thích.", "D. Chiều cao (tính bằng cm) của học sinh lớp 8A."
    ], cols=2)

    add_p(doc, "**Câu 11.** Trong các trường hợp sau, trường hợp nào là thu thập dữ liệu gián tiếp?", sa=0.5)
    add_opts_row(doc, [
        "A. Tra cứu số liệu dân số trên trang web Tổng cục Thống kê.", "B. Lập phiếu hỏi về món ăn học sinh yêu thích.",
        "C. Phỏng vấn trực tiếp học sinh về thời gian tự học.", "D. Làm thí nghiệm đo nhiệt độ sôi của nước."
    ], cols=2)

    ok12 = s['c12_ok']; bad12 = s['c12_bad']
    add_p(doc, f"**Câu 12.** Với câu hỏi *“Bạn cao bao nhiêu centimet?”*, giáo viên ghi kết quả của 4 bạn: ${ok12[0]};\\; {ok12[1]};\\; {ok12[2]};\\; {bad12}$. Giá trị không hợp lí là:", sa=0.5)
    add_opts_row(doc, [f"A. ${ok12[0]}$.", f"B. ${ok12[2]}$.", f"C. ${bad12}$.", f"D. ${ok12[1]}$."])

    add_mcq_answer_box(doc)

    # SANG PHẦN TỰ LUẬN TỰ NHIÊN (KHÔNG NGẮT TRANG TRỐNG)
    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", sb=4, sa=2)

    # Bài 1 (Đại số — mỗi ý a, b, c, d chia 2 cột rõ ràng kèm dòng chấm riêng từng cột)
    add_p(doc, "**Bài 1. (2,25 điểm)**", sa=1.5)
    (l1, r1), (l2, r2) = s['b1a']
    add_p(doc, "a) Điền vào chỗ trống để có hằng đẳng thức đúng:", sa=1)
    add_two_col_work(doc, f"1) ${l1} = \\dots\\dots\\dots\\dots$", f"2) ${l2} = \\dots\\dots\\dots\\dots$", dot_count=0, indent_cm=1.5)

    b_exprs = ";\\; ".join(s['b1b'][:6])
    add_p(doc, f"b) Trong các biểu thức sau: ${b_exprs}$, hãy chỉ ra các đơn thức và tìm bậc của mỗi đơn thức tìm được.", sa=1)
    add_dotted_lines(doc, count=3, indent_cm=1.0)

    (a1, b1, c1), (a2, b2, c2) = s['b1c']
    add_p(doc, "c) Thực hiện phép tính nhân:", sa=1)
    add_two_col_work(doc, f"1) ${a1}xy \\cdot ({b1}x^2 - {c1}y)$", f"2) $-{a2}x^2y \\cdot ({b2}x - {c2}y^2)$", dot_count=3, indent_cm=1.5)

    (k1, m1), (k2, m2) = s['b1d']
    add_p(doc, "d) Rút gọn các biểu thức sau:", sa=1)
    add_two_col_work(doc, f"1) $A = (x + {k1})^2 + x({m1} - x)$", f"2) $B = (x - {k2})^2 + x({m2} + x)$", dot_count=4, indent_cm=1.5)

    # Bài 2 (Phân tích đa thức thành nhân tử — 4 ý chia 2 cột gọn gàng, mỗi ý có dòng chấm riêng)
    p2a1, p2a2 = s['b2a']
    p2b1, p2b2 = s['b2b']
    add_p(doc, "**Bài 2. (1,25 điểm)** Phân tích các đa thức sau thành nhân tử:", sa=1)
    add_two_col_work(doc, f"a) $x^2 + {p2a1}x$", f"b) ${p2a2}x^2 - 3x$", dot_count=3, indent_cm=1.0)
    add_two_col_work(doc, f"c) $x^2 - y^2 + {p2b1}x + {p2b1}y$", f"d) $x^2 - y^2 - {p2b2}x + {p2b2}y$", dot_count=4, indent_cm=1.0)

    # Bài 3 (Thống kê — đổi số liệu & ngữ cảnh)
    fig3 = draw_pie(f"t8_4p_de{no:02d}_b3.png", s['pie_title'], s['pie_lbls'], s['pie_pcts'])
    val3b = round(s['pie_tot'] * s['pie_pcts'][1] / 100.0, 2)
    val3b_str = str(int(val3b)) if val3b == int(val3b) else str(val3b).replace('.', '{,}')
    add_text_with_right_pic(doc, [
        f"**Bài 3. (1,0 điểm)** Biểu đồ hình quạt tròn bên biểu diễn tỉ lệ ba nhóm: {s['pie_lbls'][0]}, {s['pie_lbls'][1]}, {s['pie_lbls'][2]}.",
        "a) Nhóm nào chiếm tỉ lệ lớn nhất trên biểu đồ?",
        f"b) Tính giá trị của nhóm {s['pie_lbls'][1]}, biết tổng giá trị cả ba nhóm là ${s['pie_tot']}$ đơn vị."
    ], fig3, pic_w_cm=6.8, size=13)
    add_dotted_lines(doc, count=5)

    # Bài 4 (Hình học — giữ nguyên cấu trúc)
    fig4 = draw_midline(f"t8_4p_de{no:02d}_b41.png", s['bc41'])
    x41 = s['bc41'] // 2
    add_text_with_right_pic(doc, [
        "**Bài 4. (2,0 điểm)**",
        "**4.1.** Tính độ dài $x$ trong hình vẽ bên.",
        "**4.2.** Cho $\\Delta ABC$ cân tại $A$ có $AM$ là đường cao ($M \\in BC$). Gọi $D$ là trung điểm của $AC$, trên tia đối của tia $DM$ lấy điểm $E$ sao cho $DE = DM$."
    ], fig4, pic_w_cm=5.2, size=13)
    add_dotted_lines(doc, count=4)

    add_p(doc, "a) Vẽ hình và chứng minh $AMCE$ là hình chữ nhật.", sa=1)
    add_dotted_lines(doc, count=17)
    add_p(doc, "b) Gọi $I$ là trung điểm của $AM$. Chứng minh ba điểm $B, I, E$ thẳng hàng.", sa=1)
    add_dotted_lines(doc, count=12)

    # Bài 5 (Thực tế phân giác — đổi số liệu & ngữ cảnh)
    ab, ac, bc = s['b5']
    g5 = math.gcd(ab, ac)
    p5, q5 = ab // g5, ac // g5
    assert bc % (p5 + q5) == 0
    dc5 = bc * q5 // (p5 + q5)
    fig5 = draw_bisector(f"t8_4p_de{no:02d}_b5.png", ab, ac, bc)
    add_text_with_right_pic(doc, [
        f"**Bài 5. (0,5 điểm)** Một {s['b5_ctx']} có dạng $\\Delta ABC$ với $AB = {ab}\\text{{ m}}$, $AC = {ac}\\text{{ m}}$, $BC = {bc}\\text{{ m}}$. Ở $A, B, C$ đặt các trụ mốc số 1, 2, 3. Người ta kéo đường dây từ $A$ theo tia phân giác $\\widehat{{BAC}}$ cắt $BC$ tại $D$ (trụ mốc số 4). Hỏi trụ số 4 cách trụ số 3 bao nhiêu mét?"
    ], fig5, pic_w_cm=5.8, size=13)
    add_dotted_lines(doc, count=8)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sb=2, sa=0)

    mcqs = ['B','A','D','D','B','C','C','D','B','D','A','C']
    deg5 = s['b1b'][6]
    deg_str = "không có bậc" if s['b1b'][4] == "0" else f"bậc {deg5}"
    deg1 = 5 if no in (1, 5) else (4 if no == 2 else 3)
    deg3 = 3 if no == 4 else 1
    tl_rows = [
        ("Bài 1\n(2,25đ)", [
            f"a) 1) ${l1} = {r1}$;   2) ${l2} = {r2}$.",
            f"b) Các đơn thức: ${s['b1b'][0]}$ (bậc {deg1}), ${s['b1b'][2]}$ (bậc {deg3}), ${s['b1b'][4]}$ ({deg_str}).",
            f"c) 1) ${a1*b1}x^3y - {a1*c1}xy^2$;   2) $-{a2*b2}x^3y + {a2*c2}x^2y^3$.",
            f"d) 1) $A = {2*k1+m1}x + {k1*k1}$;   2) $B = {m2-2*k2}x + {k2*k2}$."
        ], "2,25"),
        ("Bài 2\n(1,25đ)", [
            f"a) $x(x + {p2a1})$;   b) $x({p2a2}x - 3)$.",
            f"c) $(x + y)(x - y + {p2b1})$;   d) $(x - y)(x + y - {p2b2})$."
        ], "1,25"),
        ("Bài 3\n(1,0đ)", [
            f"a) Nhóm lớn nhất: **{s['pie_lbls'][0]}** (${str(s['pie_pcts'][0]).replace('.', '{,}')}\\%$).",
            f"b) Nhóm {s['pie_lbls'][1]}: ${s['pie_tot']}\\cdot {str(s['pie_pcts'][1]).replace('.', '{,}')}\\% = {val3b_str}$ đơn vị."
        ], "1,00"),
        ("Bài 4\n(2,0đ)", [
            f"4.1. $MN$ là đường trung bình $\\Delta ABC \\Rightarrow x = {x41}\\text{{ cm}}$.",
            "4.2. a) $AMCE$ có hai đường chéo cắt nhau tại trung điểm $D$ và $\\widehat{AMC}=90^\\circ \\Rightarrow$ HCN.",
            "b) $AE \\parallel BM, AE = BM \\Rightarrow ABME$ là HBH $\\Rightarrow B, I, E$ thẳng hàng."
        ], "2,00"),
        ("Bài 5\n(0,5đ)", [
            f"$\\frac{{DB}}{{DC}} = \\frac{{{ab}}}{{{ac}}} = \\frac{{{p5}}}{{{q5}}} \\Rightarrow DC = {dc5}\\text{{ m}}$."
        ], "0,50"),
    ]
    return mcqs, tl_rows


master = init_a4_doc()
for idx, s in enumerate(SPECS):
    d1 = init_a4_doc()
    mcqs, tl_rows = add_exam_4p(d1, s)
    p_ind = OUT_DIR / f"De_{s['no']:02d}_Toan_8_Phieu_Lam_Bai_4_Trang.docx"
    try:
        d1.save(str(p_ind))
    except PermissionError:
        p_alt = OUT_DIR / f"De_{s['no']:02d}_Toan_8_Phieu_Lam_Bai_4_Trang_MOI.docx"
        d1.save(str(p_alt))
        print(f"LOCKED {p_ind.name} -> saved {p_alt.name}")

    if idx > 0:
        master.add_page_break()
    add_exam_4p(master, s)
    master.add_page_break()
    add_hdc_block(master, 8, s['no'], mcqs, tl_rows)

master.save(str(OUT_DIR / "Tron_Bo_5_De_Va_Dap_An_Toan_8_4_Trang.docx"))
print("GENERATED 5 x 4-PAGE TOAN 8 WORKSHEETS + MASTER!")
