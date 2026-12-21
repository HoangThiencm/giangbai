import os, sys, math, pathlib
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\14.12'))
from twin_exam_common import (
    OUT_ROOT, FIG_ROOT, init_a4_doc, add_exam_header, add_p,
    add_opts_row, add_center_pic, add_text_with_right_pic, add_hdc_block
)
from docx.enum.text import WD_ALIGN_PARAGRAPH

OUT_DIR = OUT_ROOT / 'TOAN 8'
OUT_DIR.mkdir(parents=True, exist_ok=True)
CT_FIG = pathlib.Path(r'TROLYTHIEN\TEMP\14.12\ct_figs')


def draw_pie_t8(fname, title, labels, pcts):
    assert abs(sum(pcts) - 100.0) < 1e-6
    fig, ax = plt.subplots(figsize=(4.8, 3.0), dpi=300)
    colors = ['#5DADE2', '#58D68D', '#F5B041']
    wedges, texts, autotexts = ax.pie(
        pcts, labels=None, autopct=lambda p: f'{p:.1f}%'.replace('.', ','),
        startangle=120, colors=colors,
        wedgeprops=dict(edgecolor='black', linewidth=0.9),
        textprops=dict(fontsize=9.5, fontweight='bold', color='#17202A')
    )
    ax.legend(wedges, labels, loc='center left', bbox_to_anchor=(0.95, 0.5),
              fontsize=9.5, frameon=False)
    ax.set_title(title, fontsize=10, fontweight='bold', pad=6)
    plt.tight_layout(pad=0.2)
    out = FIG_ROOT / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


def draw_midline_t8(fname, bc_val):
    fig, ax = plt.subplots(figsize=(3.4, 2.4), dpi=300)
    ax.set_aspect('equal')
    A, B, C = (2.2, 3.6), (0.0, 0.0), (5.4, 0.0)
    M = ((A[0]+B[0])/2, (A[1]+B[1])/2)
    N = ((A[0]+C[0])/2, (A[1]+C[1])/2)
    ax.plot([A[0], B[0], C[0], A[0]], [A[1], B[1], C[1], A[1]], 'k-', lw=1.6)
    ax.plot([M[0], N[0]], [M[1], N[1]], color='#1F618D', lw=1.6)
    # Midpoint tick marks
    for p1, p2 in [(A, M), (M, B)]:
        mx, my = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2
        ax.plot([mx-0.14, mx+0.14], [my+0.07, my-0.07], 'k-', lw=1.2)
    for p1, p2 in [(A, N), (N, C)]:
        mx, my = (p1[0]+p2[0])/2, (p1[1]+p2[1])/2
        ax.plot([mx-0.12, mx+0.12], [my-0.09, my+0.09], 'k-', lw=1.2)
        ax.plot([mx-0.06, mx+0.18], [my-0.15, my+0.03], 'k-', lw=1.2)
    kw = dict(fontsize=11, fontfamily='DejaVu Serif', fontweight='bold')
    ax.text(A[0]-0.1, A[1]+0.2, 'A', **kw)
    ax.text(B[0]-0.4, B[1]-0.25, 'B', **kw)
    ax.text(C[0]+0.15, C[1]-0.25, 'C', **kw)
    ax.text(M[0]-0.55, M[1]+0.05, 'M', **kw)
    ax.text(N[0]+0.2, N[1]+0.05, 'N', **kw)
    ax.text((M[0]+N[0])/2, M[1]+0.18, 'x', ha='center', fontsize=11.5, fontweight='bold', color='#1F618D', style='italic')
    ax.text((B[0]+C[0])/2, -0.5, f'{bc_val} cm', ha='center', fontsize=11, fontweight='bold')
    ax.set_xlim(-0.8, 6.2); ax.set_ylim(-0.85, 4.25)
    ax.axis('off')
    plt.tight_layout(pad=0.1)
    out = FIG_ROOT / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


def draw_bisector_t8(fname, ab, ac, bc):
    fig, ax = plt.subplots(figsize=(4.0, 2.4), dpi=300)
    ax.set_aspect('equal')
    A, B, C = (2.1, 3.2), (0.0, 0.0), (5.8, 0.0)
    ratio = ab / (ab + ac)
    D = (B[0] + ratio * (C[0] - B[0]), 0.0)
    ax.plot([A[0], B[0], C[0], A[0]], [A[1], B[1], C[1], A[1]], 'k-', lw=1.6)
    ax.plot([A[0], D[0]], [A[1], D[1]], color='#B03A2E', ls='--', lw=1.6)
    for pt in [A, B, C, D]:
        ax.plot(pt[0], pt[1], 'o', color='#1F618D', ms=4.5)
    kw = dict(fontsize=10.5, fontfamily='DejaVu Serif', fontweight='bold')
    ax.text(A[0]-0.1, A[1]+0.2, 'A (Vòi 1)', ha='center', **kw)
    ax.text(B[0]-0.2, B[1]-0.45, 'B (Vòi 2)', ha='center', **kw)
    ax.text(C[0]+0.1, C[1]-0.45, 'C (Vòi 3)', ha='center', **kw)
    ax.text(D[0], D[1]-0.45, 'D (Vòi 4)', ha='center', color='#B03A2E', **kw)
    ax.text(0.55, 1.85, f'{ab} m', fontsize=10, fontweight='bold', color='#1B4F72')
    ax.text(4.15, 1.85, f'{ac} m', fontsize=10, fontweight='bold', color='#1B4F72')
    ax.text(2.9, -0.88, f'BC = {bc} m', ha='center', fontsize=10, fontweight='bold', color='#17202A')
    ax.set_xlim(-1.0, 6.8); ax.set_ylim(-1.1, 3.85)
    ax.axis('off')
    plt.tight_layout(pad=0.1)
    out = FIG_ROOT / fname
    fig.savefig(out, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return out


SPECS8 = [
    dict(no=1, c1=(2, 3, 2), c3=(2, 3), c5=4, c12_bad=350, c12_ok=[148, 155, 162],
         b1a=("A^2 + 2AB + B^2", "(A + B)^2"), b1c=(2, 3, 4), b1d=(2, 3),
         b2a=8, b2b=3, pie_title="TỈ LỆ PHÁT THẢI KHÍ NHÀ KÍNH",
         pie_lbls=["Năng lượng", "Nông nghiệp", "Chất thải"], pie_pcts=[75.0, 15.0, 10.0], pie_tot=400,
         bc41=10, b5=(12, 18, 25)),
    dict(no=2, c1=(3, 1, 2), c3=(3, 2), c5=3, c12_bad=420, c12_ok=[150, 158, 164],
         b1a=("A^2 - B^2", "(A - B)(A + B)"), b1c=(4, 2, 5), b1d=(3, 1),
         b2a=5, b2b=4, pie_title="CƠ CẤU DOANH THU QUÝ I",
         pie_lbls=["Bán lẻ", "Bán sỉ", "Trực tuyến"], pie_pcts=[60.0, 25.0, 15.0], pie_tot=500,
         bc41=12, b5=(10, 15, 20)),
    dict(no=3, c1=(2, 2, 4), c3=(2, 4), c5=5, c12_bad=380, c12_ok=[145, 152, 160],
         b1a=("A^2 - 2AB + B^2", "(A - B)^2"), b1c=(3, 4, 2), b1d=(4, 2),
         b2a=9, b2b=5, pie_title="TỈ LỆ RÁC THẢI SINH HOẠT",
         pie_lbls=["Hữu cơ", "Nhựa", "Giấy & khác"], pie_pcts=[65.0, 20.0, 15.0], pie_tot=320,
         bc41=14, b5=(14, 21, 30)),
    dict(no=4, c1=(4, 1, 3), c3=(4, 2), c5=4, c12_bad=500, c12_ok=[151, 159, 166],
         b1a=("(A + B)^2", "A^2 + 2AB + B^2"), b1c=(5, 2, 3), b1d=(2, 5),
         b2a=7, b2b=6, pie_title="TỈ LỆ DIỆN TÍCH CÂY TRỒNG",
         pie_lbls=["Lúa", "Cây ăn quả", "Hoa màu"], pie_pcts=[55.0, 30.0, 15.0], pie_tot=600,
         bc41=16, b5=(16, 24, 35)),
    dict(no=5, c1=(1, 4, 3), c3=(3, 3), c5=3, c12_bad=390, c12_ok=[149, 156, 163],
         b1a=("(A - B)^2", "A^2 - 2AB + B^2"), b1c=(2, 5, 3), b1d=(5, 4),
         b2a=10, b2b=7, pie_title="TỈ LỆ SẢN LƯỢNG ĐIỆN",
         pie_lbls=["Nhiệt điện", "Thủy điện", "Tái tạo"], pie_pcts=[50.0, 30.0, 20.0], pie_tot=450,
         bc41=18, b5=(18, 27, 40)),
    dict(no=6, c1=(2, 1, 5), c3=(2, 5), c5=4, c12_bad=450, c12_ok=[153, 160, 167],
         b1a=("A^3 + B^3", "(A + B)(A^2 - AB + B^2)"), b1c=(3, 3, 5), b1d=(3, 4),
         b2a=12, b2b=8, pie_title="CƠ CẤU CHI TIÊU GIA ĐÌNH",
         pie_lbls=["Sinh hoạt", "Học tập", "Tiết kiệm"], pie_pcts=[52.0, 28.0, 20.0], pie_tot=250,
         bc41=20, b5=(15, 25, 32)),
    dict(no=7, c1=(3, 2, 5), c3=(4, 3), c5=5, c12_bad=410, c12_ok=[147, 154, 161],
         b1a=("A^3 - B^3", "(A - B)(A^2 + AB + B^2)"), b1c=(4, 3, 2), b1d=(1, 6),
         b2a=4, b2b=9, pie_title="TỈ LỆ HỌC SINH THAM GIA CLB",
         pie_lbls=["Thể thao", "STEM - Tin", "Nghệ thuật"], pie_pcts=[48.0, 32.0, 20.0], pie_tot=350,
         bc41=22, b5=(12, 16, 21)),
    dict(no=8, c1=(2, 3, 5), c3=(3, 4), c5=4, c12_bad=480, c12_ok=[152, 157, 165],
         b1a=("A^2 + 2AB + B^2", "(A + B)^2"), b1c=(5, 3, 4), b1d=(4, 1),
         b2a=11, b2b=3, pie_title="TỈ LỆ NGUỒN NƯỚC SỬ DỤNG",
         pie_lbls=["Nông nghiệp", "Công nghiệp", "Sinh hoạt"], pie_pcts=[70.0, 20.0, 10.0], pie_tot=550,
         bc41=24, b5=(18, 24, 35)),
    dict(no=9, c1=(1, 3, 4), c3=(2, 2), c5=3, c12_bad=360, c12_ok=[146, 155, 168],
         b1a=("A^2 - B^2", "(A - B)(A + B)"), b1c=(6, 2, 3), b1d=(6, 2),
         b2a=14, b2b=5, pie_title="TỈ LỆ SÁCH TRONG THƯ VIỆN",
         pie_lbls=["Sách giáo khoa", "Tham khảo", "Truyện"], pie_pcts=[45.0, 35.0, 20.0], pie_tot=800,
         bc41=26, b5=(20, 30, 40)),
    dict(no=10, c1=(3, 2, 4), c3=(5, 2), c5=4, c12_bad=520, c12_ok=[150, 161, 169],
         b1a=("A^2 - 2AB + B^2", "(A - B)^2"), b1c=(3, 5, 2), b1d=(2, 7),
         b2a=15, b2b=4, pie_title="TỈ LỆ PHƯƠNG TIỆN ĐẾN TRƯỜNG",
         pie_lbls=["Xe đạp", "Đi bộ", "Phụ huynh đưa"], pie_pcts=[56.0, 24.0, 20.0], pie_tot=750,
         bc41=28, b5=(21, 28, 42)),
]


def add_exam8(doc, s):
    no = s['no']
    add_exam_header(doc, 8, no)
    add_p(doc, "**I. PHẦN TRẮC NGHIỆM (3,0 điểm)** *Hãy chọn đáp án đúng nhất:*", size=13, sb=1.5, sa=0.8)

    # Câu 1
    x0, y0, k1 = s['c1']
    v1 = x0*x0*y0 - k1*x0*y0
    d1s = [v1 + 6, v1, v1 - 4, v1 + 10]
    add_p(doc, f"**Câu 1.** Giá trị của đa thức $A = x^2y - {k1}xy$ tại $x = {x0};\\; y = {y0}$ là:", sa=1)
    add_opts_row(doc, [f"A. ${d1s[0]}$.", f"B. ${d1s[1]}$.", f"C. ${d1s[2]}$.", f"D. ${d1s[3]}$."])

    # Câu 2
    add_p(doc, "**Câu 2.** Trong các biểu thức đại số sau, biểu thức nào **không phải** là đơn thức?", sa=1)
    add_opts_row(doc, [f"A. ${no+1}x + {no+2}y$.", f"B. ${no+2}x^2y$.", "C. $0$.", f"D. $-{no}xy^2$."])

    # Câu 3
    m3, n3 = s['c3']
    add_p(doc, f"**Câu 3.** Đơn thức nào sau đây đồng dạng với đơn thức $-{no+3}x^{m3}y^{n3}$?", sa=1)
    add_opts_row(doc, [
        f"A. $\\frac{{2}}{{5}}x^{m3+1}y^{n3}$.", f"B. $8x^{m3}y^{n3}z$.",
        f"C. $-6x^{n3}y^{m3+1}$.", f"D. ${no+5}x^{m3}y^{n3}$."
    ])

    # Câu 4
    add_p(doc, "**Câu 4.** Đẳng thức nào trong các đẳng thức sau là hằng đẳng thức hiệu của hai bình phương?", sa=1)
    add_opts_row(doc, [
        "A. $(A - B)^2 = A^2 - 2AB + B^2$.",
        "B. $(A + B)^2 = A^2 + 2AB + B^2$.",
        "C. $(A - B)^3 = A^3 - 3A^2B + 3AB^2 - B^3$.",
        "D. $A^2 - B^2 = (A - B)(A + B)$."
    ], cols=2)

    # Câu 5
    terms5 = [f"{no+1}xy", f"-3x^3y^2", f"+ 4y", f"- {no}", f"+ x^2"][:s['c5']]
    poly5 = " ".join(terms5)
    add_p(doc, f"**Câu 5.** Đa thức ${poly5}$ có bao nhiêu hạng tử?", sa=1)
    add_opts_row(doc, [f"A. ${s['c5']-2}$.", f"B. ${s['c5']}$.", f"C. ${s['c5']-1}$.", f"D. ${s['c5']+1}$."])

    # Câu 6 & Câu 7
    add_p(doc, "**Câu 6.** Cho các hình vẽ dưới đây. Đoạn thẳng $MN$ là đường trung bình của $\\Delta ABC$ trong hình nào?", sa=1)
    add_center_pic(doc, CT_FIG / 't8_c6.png', 15.2)
    add_opts_row(doc, ["A. Hình 1.", "B. Hình 2.", "C. Hình 3.", "D. Hình 4."])

    add_text_with_right_pic(doc, [
        "**Câu 7.** Cho hình vẽ bên, biết $DE \\parallel BC$. Tỉ số $\\frac{AD}{DB}$ bằng:",
        "**A.** $\\frac{AE}{AC}$.        **B.** $\\frac{EC}{AE}$.        **C.** $\\frac{AE}{EC}$.        **D.** $\\frac{BD}{AB}$."
    ], CT_FIG / 't8_c7.png', pic_w_cm=5.4, size=13)

    # Câu 8 & Câu 9
    add_p(doc, "**Câu 8.** Trong các khẳng định sau, khẳng định nào là **sai**?", sa=1)
    add_opts_row(doc, [
        "A. Hình chữ nhật có hai đường chéo bằng nhau.",
        "B. Hình chữ nhật có $4$ góc vuông.",
        "C. Hình chữ nhật có hai đường chéo cắt nhau tại trung điểm mỗi đường.",
        "D. Hình chữ nhật có hai cạnh kề bằng nhau."
    ], cols=2)

    add_p(doc, "**Câu 9.** Hình thoi cần thêm yếu tố nào để trở thành hình vuông?", sa=1)
    add_opts_row(doc, [
        "A. Hai đường chéo vuông góc.", "B. Hai đường chéo bằng nhau.",
        "C. Các góc đối bằng nhau.", "D. Hai cạnh kề bằng nhau."
    ], cols=2)

    # Câu 10 & Câu 11
    add_p(doc, "**Câu 10.** Trong các dãy dữ liệu sau đây, dữ liệu nào là số liệu liên tục?", sa=1)
    add_opts_row(doc, [
        "A. Số học sinh của mỗi lớp khối 8.",
        "B. Tên các bạn tổ 1 của lớp 8A.",
        "C. Tên các môn thể thao yêu thích.",
        "D. Chiều cao (tính bằng cm) của học sinh lớp 8A."
    ], cols=2)

    add_p(doc, "**Câu 11.** Trong các trường hợp sau, trường hợp nào là thu thập dữ liệu gián tiếp?", sa=1)
    add_opts_row(doc, [
        "A. Tra cứu số liệu dân số trên trang web Tổng cục Thống kê.",
        "B. Lập phiếu hỏi về món ăn học sinh yêu thích.",
        "C. Phỏng vấn trực tiếp học sinh về thời gian tự học.",
        "D. Làm thí nghiệm đo nhiệt độ sôi của nước."
    ], cols=2)

    # Câu 12
    ok12 = s['c12_ok']; bad12 = s['c12_bad']
    add_p(doc, f"**Câu 12.** Với câu hỏi *“Bạn cao bao nhiêu centimet?”*, giáo viên ghi kết quả của 4 bạn: ${ok12[0]};\\; {ok12[1]};\\; {ok12[2]};\\; {bad12}$. Giá trị không hợp lí là:", sa=1)
    add_opts_row(doc, [f"A. ${ok12[0]}$.", f"B. ${ok12[2]}$.", f"C. ${bad12}$.", f"D. ${ok12[1]}$."])

    # II. TỰ LUẬN
    add_p(doc, "**II. PHẦN TỰ LUẬN (7,0 điểm)**", sb=1.5, sa=0.8)
    add_p(doc, "**Bài 1. (2,25 điểm)**", sa=1)
    lhs, rhs = s['b1a']
    add_p(doc, f"a) Điền vào chỗ trống để có hằng đẳng thức đúng: ${lhs} = \\dots$", sa=1)
    add_p(doc, f"b) Trong các biểu thức sau: $-{no+1}x^2y^3;\\; {no+2}x^3y^2 + 5;\\; {no+4}y;\\; \\frac{{3y^2}}{{x}}$, biểu thức nào là đơn thức?", sa=1)
    a1c, b1c, c1c = s['b1c']
    k1d, m1d = s['b1d']
    add_p(doc, f"c) Thực hiện phép tính nhân: ${a1c}xy \\cdot ({b1c}x^2 - {c1c}y)$.        d) Rút gọn biểu thức: $A = (x + {k1d})^2 + x({m1d} - x)$.", sa=0.8)

    k2a, k2b = s['b2a'], s['b2b']
    add_p(doc, f"**Bài 2. (1,25 điểm)** Phân tích các đa thức sau thành nhân tử:     a) $x^2 + {k2a}x$         b) $x^2 - y^2 + {k2b}x + {k2b}y$.", sa=0.8)

    # Bài 3
    fig3 = draw_pie_t8(f"t8_de{no:02d}_b3.png", s['pie_title'], s['pie_lbls'], s['pie_pcts'])
    val3b = round(s['pie_tot'] * s['pie_pcts'][1] / 100.0, 2)
    val3b_str = str(int(val3b)) if val3b == int(val3b) else str(val3b).replace('.', '{,}')
    add_text_with_right_pic(doc, [
        f"**Bài 3. (1,0 điểm)** Biểu đồ hình quạt tròn bên biểu diễn tỉ lệ ba nhóm: {s['pie_lbls'][0]}, {s['pie_lbls'][1]}, {s['pie_lbls'][2]}.",
        "a) Nhóm nào chiếm tỉ lệ lớn nhất trên biểu đồ?",
        f"b) Tính giá trị của nhóm {s['pie_lbls'][1]}, biết tổng giá trị cả ba nhóm là ${s['pie_tot']}$ đơn vị."
    ], fig3, pic_w_cm=7.2, size=13)

    # Bài 4
    fig4 = draw_midline_t8(f"t8_de{no:02d}_b41.png", s['bc41'])
    x41 = s['bc41'] // 2
    add_text_with_right_pic(doc, [
        "**Bài 4. (2,0 điểm)**",
        "**4.1.** Tính độ dài $x$ trong hình vẽ bên.",
        "**4.2.** Cho $\\Delta ABC$ cân tại $A$ có $AM$ là đường cao ($M \\in BC$). Gọi $D$ là trung điểm của $AC$, trên tia đối của tia $DM$ lấy điểm $E$ sao cho $DE = DM$.",
        "a) Chứng minh $AMCE$ là hình chữ nhật.",
        "b) Gọi $I$ là trung điểm của $AM$. Chứng minh ba điểm $B, I, E$ thẳng hàng."
    ], fig4, pic_w_cm=5.6, size=13)

    # Bài 5
    ab, ac, bc = s['b5']
    g5 = math.gcd(ab, ac)
    p5, q5 = ab // g5, ac // g5
    assert bc % (p5 + q5) == 0, f"De {no} Bai 5 non-integer DC: {ab},{ac},{bc}"
    dc5 = bc * q5 // (p5 + q5)
    fig5 = draw_bisector_t8(f"t8_de{no:02d}_b5.png", ab, ac, bc)
    add_text_with_right_pic(doc, [
        f"**Bài 5. (0,5 điểm)** Vườn cây có dạng $\\Delta ABC$ với $AB = {ab}\\text{{ m}}$, $AC = {ac}\\text{{ m}}$, $BC = {bc}\\text{{ m}}$. Ở $A, B, C$ có các vòi tưới số 1, 2, 3. Người ta dẫn đường ống từ $A$ theo tia phân giác $\\widehat{{BAC}}$ cắt $BC$ tại $D$ (vòi tưới số 4). Hỏi vòi số 4 cách vòi số 3 bao nhiêu mét?"
    ], fig5, pic_w_cm=6.4, size=13)

    add_p(doc, "**--Hết--**", size=13, align=WD_ALIGN_PARAGRAPH.CENTER, sb=1.2, sa=0)

    mcqs = ['B','A','D','D','B','C','C','D','B','D','A','C']
    tl_rows = [
        ("Bài 1\n(2,25đ)", [
            f"a) ${lhs} = {rhs}$ (0,5đ).",
            f"b) Các đơn thức: $-{no+1}x^2y^3$ và ${no+4}y$ (0,5đ).",
            f"c) ${a1c}xy\\cdot({b1c}x^2 - {c1c}y) = {a1c*b1c}x^3y - {a1c*c1c}xy^2$ (0,5đ).",
            f"d) $A = x^2 + {2*k1d}x + {k1d*k1d} + {m1d}x - x^2 = {2*k1d + m1d}x + {k1d*k1d}$ (0,75đ)."
        ], "2,25"),
        ("Bài 2\n(1,25đ)", [
            f"a) $x^2 + {k2a}x = x(x + {k2a})$ (0,5đ).",
            f"b) $x^2 - y^2 + {k2b}x + {k2b}y = (x + y)(x - y + {k2b})$ (0,75đ)."
        ], "1,25"),
        ("Bài 3\n(1,0đ)", [
            f"a) Nhóm lớn nhất: **{s['pie_lbls'][0]}** (${str(s['pie_pcts'][0]).replace('.', '{,}')}\\%$) (0,5đ).",
            f"b) Nhóm {s['pie_lbls'][1]}: ${s['pie_tot']}\\cdot {str(s['pie_pcts'][1]).replace('.', '{,}')}\\% = {val3b_str}$ đơn vị (0,5đ)."
        ], "1,00"),
        ("Bài 4\n(2,0đ)", [
            f"4.1. $MN$ là đường trung bình $\\Delta ABC \\Rightarrow x = \\frac{{1}}{{2}}BC = {x41}\\text{{ cm}}$ (0,5đ).",
            "4.2. Vẽ hình đúng (0,25đ). a) $AMCE$ có hai đường chéo cắt nhau tại trung điểm $D$ và $\\widehat{AMC}=90^\\circ \\Rightarrow$ HCN (0,75đ).",
            "b) $AE \\parallel BM, AE = BM \\Rightarrow ABME$ là HBH $\\Rightarrow$ hai đường chéo $AM, BE$ cắt nhau tại trung điểm $I \\Rightarrow B, I, E$ thẳng hàng (0,5đ)."
        ], "2,00"),
        ("Bài 5\n(0,5đ)", [
            f"$AD$ là phân giác $\\widehat{{BAC}} \\Rightarrow \\frac{{DB}}{{DC}} = \\frac{{AB}}{{AC}} = \\frac{{{ab}}}{{{ac}}} = \\frac{{{p5}}}{{{q5}}}$.",
            f"$\\frac{{DB}}{{{p5}}} = \\frac{{DC}}{{{q5}}} = \\frac{{{bc}}}{{{p5+q5}}} = {bc//(p5+q5)} \\Rightarrow DC = {dc5}\\text{{ m}}$ (0,5đ)."
        ], "0,50"),
    ]
    return mcqs, tl_rows


master = init_a4_doc()
for idx, s in enumerate(SPECS8):
    d1 = init_a4_doc()
    mcqs, tl_rows = add_exam8(d1, s)
    d1.save(str(OUT_DIR / f"De_{s['no']:02d}_On_Tap_HK1_Toan_8.docx"))
    if idx > 0:
        master.add_page_break()
    add_exam8(master, s)
    master.add_page_break()
    add_hdc_block(master, 8, s['no'], mcqs, tl_rows)

master.save(str(OUT_DIR / "Tron_Bo_10_De_Va_Dap_An_Toan_8.docx"))
print("BUILT 10 TWIN EXAMS + MASTER FOR TOAN 8 OK!")
