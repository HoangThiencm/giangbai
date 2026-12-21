# -*- coding: utf-8 -*-
import os, sys
from pptx import Presentation
from pptx.util import Inches

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\10.12'))
from ppt_math_engine import (
    add_cover_slide, add_section_slide, add_mcq_slide, add_essay_slide,
    NAVY, BLUE, GREEN, RED, GOLD, WHITE, DARK
)

FIG6 = os.path.abspath(r'TROLYTHIEN\TEMP\10.12\figs_dc_toan6_clean')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\1_SOAN_KHBD\Ket_qua\10.12')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PPTX = os.path.join(OUT_DIR, 'On_Tap_De_Cuong_Toan_6_HKI_2026_2027_Co_Loi_Giai.pptx')
FOOTER = "Trường THCS Trần Phú  |  Ôn tập CKI – Toán 6  |  Năm học 2026 – 2027"

def img(name):
    return os.path.join(FIG6, name)

def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)

    # Pre-build list of slide callbacks so total_slides is exact!
    builders = []
    def reg(fn):
        builders.append(fn)

    # 1. Cover
    reg(lambda sn, tot: add_cover_slide(
        prs, "TRƯỜNG THCS TRẦN PHÚ  •  TỔ TOÁN – TIN",
        "ÔN TẬP ĐỀ CƯƠNG CUỐI HỌC KÌ I", "MÔN TOÁN 6  —  NĂM HỌC 2026 – 2027",
        [
            ("CẤU TRÚC ÔN TẬP (Công thức Equation gốc • Ẩn đáp án theo click chuột)", GOLD, True),
            ("• Phần A: Tự luận Số học (Bài 1 → Bài 11)", WHITE, False),
            ("• Phần B: Tự luận Hình học (Bài 12 → Bài 14)", WHITE, False),
            ("• Phần C & D: Đề tham khảo số 1 & số 2 (24 câu TN + 12 bài TL)", WHITE, False),
        ]
    ))

    # --- SECTION A: SỐ HỌC ---
    reg(lambda sn, tot: add_section_slide(
        prs, "PHẦN A", "TỰ LUẬN SỐ HỌC", "Bài 1 → Bài 11 (Tập hợp, Số nguyên, ƯCLN, BCNN)",
        "Mỗi ý a, b, c trình bày riêng từng dòng rõ ràng → Nhấn chuột hiện lời giải chi tiết!", sn, tot
    ))

    # Bài 1
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 1", "PHẦN A • BÀI 1/11", FOOTER, sn, tot,
        q_lines=[
            "a) Viết tập hợp $A = \\{x \\in \\mathbb{N}^* \\mid x \\le 6\\}$ bằng cách liệt kê các phần tử.",
            "b) Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-15;\\; 28;\\; 0;\\; -31;\\; -4;\\; 9$.",
            "c) Tìm số đối của các số $42$ và $-65$.",
        ],
        sol_lines=[
            "a) $A = \\{1;\\; 2;\\; 3;\\; 4;\\; 5;\\; 6\\}$.",
            "b) Thứ tự tăng dần: $-31;\\; -15;\\; -4;\\; 0;\\; 9;\\; 28$.",
            "c) Số đối của $42$ là $-42$; số đối của $-65$ là $65$.",
        ], q_h=2.40, q_sz=24, sol_sz=26
    ))

    # Bài 2
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 2", "PHẦN A • BÀI 2/11", FOOTER, sn, tot,
        q_lines=[
            "a) Liệt kê các số nguyên tố lớn hơn $10$ và nhỏ hơn $25$.",
            "b) Sắp xếp các số nguyên sau theo thứ tự tăng dần: $-84;\\; 12;\\; -15;\\; 0;\\; -1$.",
            "c) Viết tập hợp $P$ các bội tự nhiên của $4$ nhỏ hơn $50$.",
        ],
        sol_lines=[
            "a) Các số nguyên tố cần tìm là: $11;\\; 13;\\; 17;\\; 19;\\; 23$.",
            "b) Thứ tự tăng dần: $-84;\\; -15;\\; -1;\\; 0;\\; 12$.",
            "c) $P = \\{0;\\; 4;\\; 8;\\; 12;\\; 16;\\; 20;\\; 24;\\; 28;\\; 32;\\; 36;\\; 40;\\; 44;\\; 48\\}$.",
        ], q_h=2.40, q_sz=24, sol_sz=25
    ))

    # Bài 3
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 3", "PHẦN A • BÀI 3/11", FOOTER, sn, tot,
        q_lines=[
            "Viết các tập hợp sau bằng cách liệt kê các phần tử:",
            "a) Tập hợp $B$ các số nguyên $x$ thỏa mãn $-4 \\le x < 2$.",
            "b) Tập hợp $C$ các số nguyên âm lớn hơn $-6$.",
            "c) Tập hợp $D$ gồm các ước nguyên của $-2$.",
        ],
        sol_lines=[
            "a) $B = \\{-4;\\; -3;\\; -2;\\; -1;\\; 0;\\; 1\\}$.",
            "b) $C = \\{-5;\\; -4;\\; -3;\\; -2;\\; -1\\}$.",
            "c) $D = \\{-2;\\; -1;\\; 1;\\; 2\\}$.",
        ], q_h=2.65, q_sz=24, sol_sz=26
    ))

    # Bài 4 (a, b, c)
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 4 (Ý a, b, c)", "PHẦN A • BÀI 4/11", FOOTER, sn, tot,
        q_lines=[
            "Tìm số nguyên $x$, biết:",
            "a) $4x - 16 = -8$",
            "b) $x + 42 = (-6) \\cdot (-5)$",
            "c) $65 - 5 \\cdot (x + 3) = 50$",
        ],
        sol_lines=[
            "a) $4x = -8 + 16 = 8 \\Rightarrow x = 8 : 4 = 2$.",
            "b) $x + 42 = 30 \\Rightarrow x = 30 - 42 = -12$.",
            "c) $5(x + 3) = 65 - 50 = 15 \\Rightarrow x + 3 = 3 \\Rightarrow x = 0$.",
        ], q_h=2.55, q_sz=25, sol_sz=25
    ))

    # Bài 4 (d, e, g)
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 4 (Ý d, e, g)", "PHẦN A • BÀI 4/11", FOOTER, sn, tot,
        q_lines=[
            "Tìm số nguyên $x$, biết:",
            "d) $4x - 15 = -7$",
            "e) $x + 42 = (-6) \\cdot (-8)$",
            "g) $85 - 5 \\cdot (x + 3) = 70$",
        ],
        sol_lines=[
            "d) $4x = -7 + 15 = 8 \\Rightarrow x = 8 : 4 = 2$.",
            "e) $x + 42 = 48 \\Rightarrow x = 48 - 42 = 6$.",
            "g) $5(x + 3) = 85 - 70 = 15 \\Rightarrow x + 3 = 3 \\Rightarrow x = 0$.",
        ], q_h=2.55, q_sz=25, sol_sz=25
    ))

    # Bài 5 (a, b, c)
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 5 (Ý a, b, c)", "PHẦN A • BÀI 5/11", FOOTER, sn, tot,
        q_lines=[
            "Thực hiện phép tính (tính hợp lý nếu có thể):",
            "a) $125 + (-48) + (-125) + 68$",
            "b) $(-15) \\cdot 4 + (-20) : (-5)$",
            "c) $3^2 \\cdot 5 - 2^3 \\cdot 3 + 2026^0$",
        ],
        sol_lines=[
            "a) $[125 + (-125)] + [(-48) + 68] = 0 + 20 = 20$.",
            "b) $(-60) + 4 = -56$.",
            "c) $9 \\cdot 5 - 8 \\cdot 3 + 1 = 45 - 24 + 1 = 22$.",
        ], q_h=2.55, q_sz=25, sol_sz=25
    ))

    # Bài 5 (d, e, g)
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 5 (Ý d, e, g)", "PHẦN A • BÀI 5/11", FOOTER, sn, tot,
        q_lines=[
            "Thực hiện phép tính (tính hợp lý nếu có thể):",
            "d) $45 \\cdot (-37) + 45 \\cdot (-63)$",
            "e) $(18 - 29) - (158 - 29 + 18)$",
            "g) $4^3 : 8 + 3^2 \\cdot (-2) - 15$",
        ],
        sol_lines=[
            "d) $45 \\cdot [(-37) + (-63)] = 45 \\cdot (-100) = -4500$.",
            "e) $18 - 29 - 158 + 29 - 18 = (18 - 18) + (29 - 29) - 158 = -158$.",
            "g) $64 : 8 + 9 \\cdot (-2) - 15 = 8 - 18 - 15 = -25$.",
        ], q_h=2.55, q_sz=25, sol_sz=24
    ))

    # Bài 6
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 6 (BCNN)", "PHẦN A • BÀI 6/11", FOOTER, sn, tot,
        q_lines=[
            "Khối lớp 6 của một trường THCS khi xếp hàng $4$, hàng $5$, hàng $6$ thì đều vừa đủ hàng. Tính số học sinh khối 6 của trường đó, biết rằng số học sinh nằm trong khoảng từ $200$ đến $260$ học sinh.",
        ],
        sol_lines=[
            "• Gọi $x$ là số học sinh khối 6 ($x \\in \\mathbb{N}^*$, $200 \\le x \\le 260$).",
            "• Theo đề bài: $x \\vdots 4$, $x \\vdots 5$, $x \\vdots 6 \\Rightarrow x \\in \\text{BC}(4, 5, 6)$.",
            "• Ta có: $4 = 2^2$; $5 = 5$; $6 = 2 \\cdot 3 \\Rightarrow \\text{BCNN}(4, 5, 6) = 2^2 \\cdot 3 \\cdot 5 = 60$.",
            "• $\\text{BC}(4, 5, 6) = \\{0;\\; 60;\\; 120;\\; 180;\\; 240;\\; 300;\\; \\dots\\}$.",
            ("• Vì $200 \\le x \\le 260$ nên $x = 240$. Vậy khối 6 có $240$ học sinh.", GREEN, True),
        ], q_h=2.05, q_sz=25, sol_sz=23
    ))

    # Bài 7
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 7 (ƯCLN)", "PHẦN A • BÀI 7/11", FOOTER, sn, tot,
        q_lines=[
            "Phần thưởng cho học sinh của một lớp học gồm $128$ quyển vở, $48$ bút chì, $192$ nhãn vở. Có thể chia được nhiều nhất thành bao nhiêu phần thưởng như nhau, mỗi phần thưởng gồm bao nhiêu vở, bút chì, nhãn vở?",
        ],
        sol_lines=[
            "• Gọi $x$ là số phần thưởng nhiều nhất có thể chia ($x \\in \\mathbb{N}^*$).",
            "• Ta có $x = \\text{ƯCLN}(128, 48, 192)$.",
            "• $128 = 2^7$; $48 = 2^4 \\cdot 3$; $192 = 2^6 \\cdot 3 \\Rightarrow \\text{ƯCLN}(128, 48, 192) = 2^4 = 16$.",
            ("• Vậy chia được nhiều nhất $16$ phần thưởng.", GREEN, True),
            "• Mỗi phần gồm: $128 : 16 = 8$ vở;  $48 : 16 = 3$ bút chì;  $192 : 16 = 12$ nhãn vở.",
        ], q_h=2.05, q_sz=24, sol_sz=23
    ))

    # Bài 8
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 8 (ƯCLN)", "PHẦN A • BÀI 8/11", FOOTER, sn, tot,
        q_lines=[
            "Khối 6 có $200$ học sinh, khối 7 có $176$ học sinh, khối 8 có $152$ học sinh. Trong buổi sinh hoạt dưới cờ, cả 3 khối xếp thành các hàng dọc như nhau. Hỏi xếp được nhiều nhất bao nhiêu hàng dọc để mỗi khối không lẻ hàng?",
        ],
        sol_lines=[
            "• Gọi $x$ là số hàng dọc nhiều nhất có thể xếp ($x \\in \\mathbb{N}^*$).",
            "• Theo đề bài: $x = \\text{ƯCLN}(200, 176, 152)$.",
            "• Phân tích: $200 = 2^3 \\cdot 5^2$;  $176 = 2^4 \\cdot 11$;  $152 = 2^3 \\cdot 19$.",
            "• Suy ra $\\text{ƯCLN}(200, 176, 152) = 2^3 = 8$.",
            ("• Vậy có thể xếp được nhiều nhất thành $8$ hàng dọc.", GREEN, True),
        ], q_h=2.05, q_sz=24, sol_sz=24
    ))

    # Bài 9
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 9 (SỐ NGUYÊN THỰC TẾ)", "PHẦN A • BÀI 9/11", FOOTER, sn, tot,
        q_lines=[
            "An, Bình, Châu và Minh cùng lặn biển ở Nha Trang. An đạt độ sâu $21\\text{ m}$, Bình lặn sâu $15\\text{ m}$, Châu lặn sâu $19\\text{ m}$, Minh lặn sâu $14\\text{ m}$. Biểu thị độ sâu dưới dạng số nguyên và viết tên từ người lặn sâu nhất đến nông nhất.",
        ],
        sol_lines=[
            "• Biểu thị độ sâu (dưới mực nước biển) bằng số nguyên âm:",
            "   An: $-21\\text{ m}$;   Bình: $-15\\text{ m}$;   Châu: $-19\\text{ m}$;   Minh: $-14\\text{ m}$.",
            "• Vì $-21 < -19 < -15 < -14$ nên thứ tự từ người lặn sâu nhất đến nông nhất là:",
            ("   **An → Châu → Bình → Minh.**", GREEN, True),
        ], q_h=2.25, q_sz=24, sol_sz=25
    ))

    # Bài 10
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 10 (NHIỆT ĐỘ PARIS)", "PHẦN A • BÀI 10/11", FOOTER, sn, tot,
        q_lines=[
            "Một ngày tại Paris có nhiệt độ là $-5^\\circ\\text{C}$. Theo dự báo ngày hôm sau tăng thêm $3^\\circ\\text{C}$.",
            "a) Hỏi nhiệt độ dự báo của ngày hôm sau là bao nhiêu?",
            "b) Thực tế, nhiệt độ ngày hôm sau tăng thêm $8^\\circ\\text{C}$. Hỏi nhiệt độ thực tế ngày hôm sau là bao nhiêu?",
        ],
        sol_lines=[
            "a) Nhiệt độ dự báo của ngày hôm sau là:",
            "      $-5 + 3 = -2\\;( ^\\circ\\text{C})$.",
            "b) Nhiệt độ thực tế của ngày hôm sau là:",
            ("      $-5 + 8 = 3\\;( ^\\circ\\text{C})$.", GREEN, True),
        ], q_h=2.55, q_sz=24, sol_sz=26
    ))

    # Bài 11
    reg(lambda sn, tot: add_essay_slide(
        prs, "SỐ HỌC — BÀI 11 (NHIỆT ĐỘ NAM CỰC)", "PHẦN A • BÀI 11/11", FOOTER, sn, tot,
        q_lines=[
            "Nhiệt độ đầu tuần tại một trạm nghiên cứu ở Nam Cực là $-25^\\circ\\text{C}$. Sau $7$ ngày nhiệt độ tại đây là $-39^\\circ\\text{C}$. Hỏi trung bình mỗi ngày nhiệt độ thay đổi bao nhiêu độ C?",
        ],
        sol_lines=[
            "• Tổng mức thay đổi nhiệt độ sau $7$ ngày là:",
            "      $-39 - (-25) = -39 + 25 = -14\\;( ^\\circ\\text{C})$.",
            "• Trung bình mỗi ngày nhiệt độ thay đổi là:",
            "      $(-14) : 7 = -2\\;( ^\\circ\\text{C})$.",
            ("• Kết luận: Trung bình mỗi ngày nhiệt độ giảm $2^\\circ\\text{C}$ (thay đổi $-2^\\circ\\text{C}$).", GREEN, True),
        ], q_h=2.05, q_sz=25, sol_sz=24
    ))

    # --- SECTION B: HÌNH HỌC ---
    reg(lambda sn, tot: add_section_slide(
        prs, "PHẦN B", "TỰ LUẬN HÌNH HỌC", "Bài 12 → Bài 14 (Chu vi, Diện tích & Tính đối xứng)",
        "Áp dụng công thức hình chữ nhật, tính chi phí thực tế và nhận diện trục/tâm đối xứng.", sn, tot
    ))

    # Bài 12a
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 12 (Ý a)", "PHẦN B • BÀI 12/14", FOOTER, sn, tot,
        q_lines=[
            "Một mảnh vườn hình chữ nhật có chiều rộng $14\\text{ m}$, chiều dài hơn chiều rộng $11\\text{ m}$.",
            "a) Tính chu vi và diện tích của mảnh vườn đó.",
        ],
        sol_lines=[
            "• Chiều dài mảnh vườn là:  $14 + 11 = 25\\;(\\text{m})$.",
            "• Chu vi mảnh vườn là:  $2 \\cdot (25 + 14) = 78\\;(\\text{m})$.",
            ("• Diện tích mảnh vườn là:  $25 \\cdot 14 = 350\\;(\\text{m}^2)$.", GREEN, True),
        ], q_h=2.10, q_sz=26, sol_sz=27
    ))

    # Bài 12b
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 12 (Ý b)", "PHẦN B • BÀI 12/14", FOOTER, sn, tot,
        q_lines=[
            "b) Phủ phân bón hữu cơ với chi phí $40\\,000\\text{ đồng/m}^2$ (diện tích $350\\text{ m}^2$) và làm hàng rào xung quanh với giá $150\\,000\\text{ đồng/m}$ (chu vi $78\\text{ m}$). Tính tổng số tiền cần chi trả.",
        ],
        sol_lines=[
            "• Tiền mua phân bón hữu cơ là:",
            "      $350 \\cdot 40\\,000 = 14\\,000\\,000$ (đồng).",
            "• Tiền làm hàng rào bảo vệ là:",
            "      $78 \\cdot 150\\,000 = 11\\,700\\,000$ (đồng).",
            ("• Tổng số tiền cần chi trả: $14\\,000\\,000 + 11\\,700\\,000 = 25\\,700\\,000$ (đồng).", GREEN, True),
        ], q_h=2.15, q_sz=24, sol_sz=24
    ))

    # Bài 13
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 13", "PHẦN B • BÀI 13/14", FOOTER, sn, tot,
        q_lines=[
            "Nền một căn phòng có diện tích $30\\text{ m}^2$, lát bằng loại gạch có diện tích mỗi viên là $0{,}25\\text{ m}^2$.",
            "a) Tính tổng số viên gạch đủ để lát nền căn phòng đó.",
            "b) Giá thi công là $110\\,000\\text{ đồng/m}^2$. Tính số tiền để lát hết nền phòng.",
        ],
        sol_lines=[
            "a) Tổng số viên gạch cần dùng là:",
            "      $30 : 0{,}25 = 120$ (viên gạch).",
            "b) Số tiền để lát hết nền gạch căn phòng là:",
            ("      $30 \\cdot 110\\,000 = 3\\,300\\,000$ (đồng).", GREEN, True),
        ], q_h=2.45, q_sz=24, sol_sz=26
    ))

    # Bài 14 (1 & 2)
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 14 (Ý 1)", "PHẦN B • BÀI 14/14", FOOTER, sn, tot,
        q_lines=["1. Trong các hình dưới đây, hình nào có **trục đối xứng**?"],
        sol_lines=[
            "• Các hình có trục đối xứng là: **Hình a)** (lá cờ), **Hình c)** (cỏ 3 lá), **Hình d)** (biển cấm).",
            "• **Hình b)** (chữ P) không có trục đối xứng.",
        ], q_h=1.05, q_sz=27, sol_sz=26, img_path=img('t6_b14_1.png'), img_side='middle'
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 14 (Ý 2 & 3)", "PHẦN B • BÀI 14/14", FOOTER, sn, tot,
        q_lines=[
            "2. Cho các hình dưới đây, hình nào có **tâm đối xứng**?",
            "3. Nêu cách vẽ trục đối xứng của hình chữ nhật $GHIK$.",
        ],
        sol_lines=[
            "• Ý 2: Hình có tâm đối xứng là **Hình 4** (hình mặt trời).",
            "• Ý 3: Hình chữ nhật $GHIK$ có **2 trục đối xứng**, đó là hai đường thẳng đi qua trung điểm của hai cặp cạnh đối diện ($GH, KI$ và $GK, HI$).",
        ], q_h=1.35, q_sz=24, sol_sz=23, img_path=img('t6_b14_2.png'), img_side='middle'
    ))

    # --- SECTION C: ĐỀ THAM KHẢO SỐ 1 ---
    reg(lambda sn, tot: add_section_slide(
        prs, "PHẦN C", "ĐỀ THAM KHẢO SỐ 1", "12 câu Trắc nghiệm + 6 bài Tự luận",
        "Luyện tốc độ làm bài theo đúng cấu trúc đề kiểm tra Cuối Học kì I!", sn, tot
    ))

    D1_MCQ = [
        (1, "**Câu 1:** Số phần tử của tập hợp $A = \\{2;\\; 5;\\; 8;\\; 11;\\; 14;\\; 17\\}$ là:", ["A. $10$", "B. $4$", "C. $6$", "D. $5$"], "C", "Đếm được 6 phần tử.", None),
        (2, "**Câu 2:** Kết quả của phép tính $(-12) \\cdot (-3)$ là:", ["A. $-15$", "B. $-9$", "C. $-36$", "D. $36$"], "D", "Tích hai số nguyên âm là số nguyên dương: 36.", None),
        (3, "**Câu 3:** Trong các số sau, số chia hết cho $9$ là:", ["A. $139$", "B. $216$", "C. $343$", "D. $5401$"], "B", "2 + 1 + 6 = 9 chia hết cho 9.", None),
        (4, "**Câu 4:** Số đối của $-18$ là:", ["A. $18$", "B. $-18$", "C. $9$", "D. $-9$"], "A", "Số đối của -18 là 18.", None),
        (5, "**Câu 5:** Số liền trước của số $-35$ là:", ["A. $34$", "B. $-34$", "C. $-36$", "D. $36$"], "C", "Số liền trước của -35 là -35 - 1 = -36.", None),
        (6, "**Câu 6:** Kết quả sắp xếp các số nguyên $-9;\\; 2;\\; 0;\\; -3$ theo thứ tự tăng dần là:", ["A. $-9;\\; -3;\\; 0;\\; 2$", "B. $0;\\; 2;\\; -3;\\; -9$", "C. $2;\\; 0;\\; -3;\\; -9$", "D. $-9;\\; -3;\\; 2;\\; 0$"], "A", "-9 < -3 < 0 < 2.", None),
        (7, "**Câu 7:** Trong các hình sau, hình có tâm đối xứng là:", ["A. H1", "B. H2", "C. H3", "D. H4"], "B", "Hình H2 (quả bóng) có tâm đối xứng.", img('t6_d1_c7.png')),
        (8, "**Câu 8:** Trong hình bên dưới, hình có dạng hình vuông là:", ["A. Hình 3", "B. Hình 4", "C. Hình 1", "D. Hình 2"], "C", "Hình 1 có 4 cạnh bằng nhau và 4 góc vuông.", img('t6_d1_c8.png')),
        (9, "**Câu 9:** Trong các chữ cái in hoa sau, chữ cái nào **không** có trục đối xứng?", ["A. Chữ H", "B. Chữ X", "C. Chữ N", "D. Chữ O"], "C", "Chữ N có tâm đối xứng nhưng không có trục đối xứng.", None),
        (10, "**Câu 10:** Số $120$ được phân tích ra thừa số nguyên tố là:", ["A. $2 \\cdot 3 \\cdot 5$", "B. $2^3 \\cdot 3 \\cdot 5$", "C. $2^2 \\cdot 3 \\cdot 5^2$", "D. $2 \\cdot 3^2 \\cdot 5$"], "B", "120 = 8 . 15 = 2^3 . 3 . 5.", None),
        (11, "**Câu 11:** Mảnh vườn hình chữ nhật rộng $30\\text{ m}$, dài $40\\text{ m}$. Chu vi mảnh vườn là:", ["A. $1200\\text{ m}^2$", "B. $1200\\text{ m}$", "C. $140\\text{ m}^2$", "D. $140\\text{ m}$"], "D", "Chu vi = 2.(30 + 40) = 140 m (chú ý đơn vị m!).", None),
        (12, "**Câu 12:** Nhiệt độ kho đông lạnh là $-5^\\circ\\text{C}$. Mỗi phút tăng $2^\\circ\\text{C}$. Sau $10$ phút nhiệt độ là:", ["A. $-5^\\circ\\text{C}$", "B. $20^\\circ\\text{C}$", "C. $15^\\circ\\text{C}$", "D. $-15^\\circ\\text{C}$"], "C", "-5 + 10 . 2 = 15 độ C.", None),
    ]
    for qn, qt, opts, ans, exp, imp in D1_MCQ:
        reg(lambda sn, tot, qn=qn, qt=qt, opts=opts, ans=ans, exp=exp, imp=imp:
            add_mcq_slide(prs, f"ĐỀ 1 — TRẮC NGHIỆM CÂU {qn}", f"ĐỀ 1 • TN {qn}/12", FOOTER, sn, tot, qt, opts, ans, exp, imp))

    # Đề 1 Tự luận
    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 1 — TỰ LUẬN BÀI 1", "ĐỀ 1 • BÀI 1/6", FOOTER, sn, tot,
        q_lines=[
            "a) Viết tập hợp $A = \\{x \\in \\mathbb{N} \\mid 5 \\le x < 12\\}$ bằng cách liệt kê các phần tử.",
            "b) Sắp xếp theo thứ tự tăng dần: $-12;\\; 35;\\; 0;\\; -22;\\; -3;\\; 4$.",
            "c) Tìm số đối của số $26$ và $-47$.",
        ],
        sol_lines=[
            "a) $A = \\{5;\\; 6;\\; 7;\\; 8;\\; 9;\\; 10;\\; 11\\}$.",
            "b) Thứ tự tăng dần: $-22;\\; -12;\\; -3;\\; 0;\\; 4;\\; 35$.",
            "c) Số đối của $26$ là $-26$; số đối của $-47$ là $47$.",
        ], q_h=2.40, q_sz=24, sol_sz=26
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 1 — TỰ LUẬN BÀI 2 (Ý a, b)", "ĐỀ 1 • BÀI 2/6", FOOTER, sn, tot,
        q_lines=[
            "a) Tìm $x$, biết: $8 - x = (-5) \\cdot (-6)$.",
            "b) Thực hiện phép tính: $9^{34} : 9^{32} - 5 \\cdot 3^2 + 2026^0$.",
        ],
        sol_lines=[
            "a) $8 - x = 30 \\Rightarrow x = 8 - 30 = -22$.",
            "b) $9^{34} : 9^{32} - 5 \\cdot 3^2 + 2026^0 = 9^2 - 5 \\cdot 9 + 1$",
            ("      $= 81 - 45 + 1 = 37$.", GREEN, True),
        ], q_h=1.95, q_sz=26, sol_sz=26
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 1 — TỰ LUẬN BÀI 2 (Ý c, d)", "ĐỀ 1 • BÀI 2/6", FOOTER, sn, tot,
        q_lines=[
            "c) Viết tập hợp $B$ gồm các ước nguyên của $7$.",
            "d) Tính hợp lý (nếu có thể): $15 \\cdot 8 - 15 \\cdot 6 + 34$.",
        ],
        sol_lines=[
            "c) $B = \\{-7;\\; -1;\\; 1;\\; 7\\}$.",
            "d) $15 \\cdot 8 - 15 \\cdot 6 + 34 = 15 \\cdot (8 - 6) + 34$",
            ("      $= 15 \\cdot 2 + 34 = 30 + 34 = 64$.", GREEN, True),
        ], q_h=1.95, q_sz=26, sol_sz=26
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 1 — TỰ LUẬN BÀI 3", "ĐỀ 1 • BÀI 3/6", FOOTER, sn, tot,
        q_lines=["Trong các hình ảnh dưới đây, hình nào có **trục đối xứng**, hình nào có **tâm đối xứng**?"],
        sol_lines=[
            "• Hình có **trục đối xứng**: **A** (Con bướm), **B** (Chiếc lá phong), **D** (Ngôi sao 5 cánh).",
            "• Hình có **tâm đối xứng**: **C** (Chong chóng 4 cánh đều nhau).",
        ], q_h=1.10, q_sz=26, sol_sz=25, img_path=img('t6_d1_b3.png'), img_side='middle'
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 1 — TỰ LUẬN BÀI 4", "ĐỀ 1 • BÀI 4/6", FOOTER, sn, tot,
        q_lines=[
            "Thư viện một trường có khoảng từ $500$ đến $600$ quyển sách. Nếu xếp vào mỗi ngăn $12$ quyển, $15$ quyển hoặc $18$ quyển thì vừa đủ ngăn. Tính số sách của thư viện.",
        ],
        sol_lines=[
            "• Gọi $x$ là số quyển sách ($x \\in \\mathbb{N}^*$, $500 \\le x \\le 600$).",
            "• Ta có $x \\in \\text{BC}(12, 15, 18)$.",
            "• $12 = 2^2 \\cdot 3$; $15 = 3 \\cdot 5$; $18 = 2 \\cdot 3^2 \\Rightarrow \\text{BCNN}(12, 15, 18) = 2^2 \\cdot 3^2 \\cdot 5 = 180$.",
            "• $\\text{BC}(12, 15, 18) = \\{0;\\; 180;\\; 360;\\; 540;\\; 720;\\; \\dots\\}$.",
            ("• Vì $500 \\le x \\le 600$ nên $x = 540$. Vậy thư viện có $540$ quyển sách.", GREEN, True),
        ], q_h=2.00, q_sz=25, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 1 — TỰ LUẬN BÀI 5", "ĐỀ 1 • BÀI 5/6", FOOTER, sn, tot,
        q_lines=[
            "Một ngày tại Đà Lạt, nhiệt độ là $-4^\\circ\\text{C}$. Theo dự báo ngày hôm sau tăng thêm $6^\\circ\\text{C}$.",
            "a) Hỏi nhiệt độ dự báo của ngày hôm sau là bao nhiêu?",
            "b) Thực tế, nhiệt độ ngày hôm sau tăng thêm $8^\\circ\\text{C}$ so với ngày hôm trước. Hỏi nhiệt độ thực tế ngày hôm sau là bao nhiêu?",
        ],
        sol_lines=[
            "a) Nhiệt độ dự báo của ngày hôm sau là:  $-4 + 6 = 2\\;( ^\\circ\\text{C})$.",
            ("b) Nhiệt độ thực tế của ngày hôm sau là:  $-4 + 8 = 4\\;( ^\\circ\\text{C})$.", GREEN, True),
        ], q_h=2.65, q_sz=24, sol_sz=26
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 1 — TỰ LUẬN BÀI 6", "ĐỀ 1 • BÀI 6/6", FOOTER, sn, tot,
        q_lines=[
            "Một nền nhà hình chữ nhật có chiều rộng $5\\text{ m}$ và chiều dài $15\\text{ m}$.",
            "a) Tính diện tích nền nhà đó.",
            "b) Bác Hải lát nền bằng những viên gạch hình vuông cạnh $0{,}5\\text{ m}$. Hỏi cần bao nhiêu viên gạch?",
        ],
        sol_lines=[
            "a) Diện tích nền nhà là:  $5 \\cdot 15 = 75\\;(\\text{m}^2)$.",
            "b) Diện tích một viên gạch hình vuông là:  $0{,}5 \\cdot 0{,}5 = 0{,}25\\;(\\text{m}^2)$.",
            ("• Số viên gạch cần dùng là:  $75 : 0{,}25 = 300$ (viên gạch).", GREEN, True),
        ], q_h=2.45, q_sz=24, sol_sz=26
    ))

    # --- SECTION D: ĐỀ THAM KHẢO SỐ 2 ---
    reg(lambda sn, tot: add_section_slide(
        prs, "PHẦN D", "ĐỀ THAM KHẢO SỐ 2", "12 câu Trắc nghiệm + 6 bài Tự luận",
        "Củng cố toàn diện trước khi bước vào kì kiểm tra Cuối Học kì I!", sn, tot
    ))

    D2_MCQ = [
        (1, "**Câu 1:** Tập hợp các ước nguyên của $13$ là:", ["A. $\\text{Ư}(13) = \\{1;\\; 13\\}$", "B. $\\text{Ư}(13) = \\{-1;\\; -13\\}$", "C. $\\text{Ư}(13) = \\{0;\\; 13;\\; 26;\\; \\dots\\}$", "D. $\\text{Ư}(13) = \\{-13;\\; -1;\\; 1;\\; 13\\}$"], "D", "Ước nguyên gồm cả ước âm và ước dương.", None),
        (2, "**Câu 2:** Kết quả của phép tính $105 : (-5)$ là:", ["A. $21$", "B. $-21$", "C. $525$", "D. $-525$"], "B", "105 : (-5) = -21.", None),
        (3, "**Câu 3:** Trong các số sau: $218;\\; 532;\\; 614;\\; 921$. Số chia hết cho $3$ là:", ["A. $218$", "B. $532$", "C. $614$", "D. $921$"], "D", "9 + 2 + 1 = 12 chia hết cho 3.", None),
        (4, "**Câu 4:** Kết quả của phép tính $(-31) - (-11)$ là:", ["A. $42$", "B. $-42$", "C. $20$", "D. $-20$"], "D", "-31 + 11 = -20.", None),
        (5, "**Câu 5:** Số liền sau của số nguyên $-40$ là:", ["A. $-41$", "B. $39$", "C. $-39$", "D. $41$"], "C", "Số liền sau của -40 là -40 + 1 = -39.", None),
        (6, "**Câu 6:** Kết quả sắp xếp các số nguyên $-15;\\; 7;\\; 0;\\; -6$ theo thứ tự tăng dần là:", ["A. $-15;\\; -6;\\; 0;\\; 7$", "B. $7;\\; 0;\\; -6;\\; -15$", "C. $-6;\\; -15;\\; 0;\\; 7$", "D. $0;\\; 7;\\; -6;\\; -15$"], "A", "-15 < -6 < 0 < 7.", None),
        (7, "**Câu 7:** Trong các hình sau, hình **không** có trục đối xứng là:", ["A. Hình chữ nhật", "B. Hình thoi", "C. Hình bình hành", "D. Hình vuông"], "C", "Hình bình hành tổng quát chỉ có tâm đối xứng, không có trục đối xứng.", None),
        (8, "**Câu 8:** Trong các hình sau, hình có trục đối xứng là:", ["A. Hình a", "B. Hình b", "C. Cả hai hình", "D. Không có hình nào"], "C", "Chữ D có 1 trục ngang; chữ H có 2 trục ngang và dọc.", img('t6_d2_c8.png')),
        (9, "**Câu 9:** Trong các số tự nhiên sau: $39;\\; 51;\\; 79;\\; 99$. Số nguyên tố là:", ["A. $39$", "B. $51$", "C. $79$", "D. $99$"], "C", "39, 51, 99 đều chia hết cho 3; chỉ có 79 là số nguyên tố.", None),
        (10, "**Câu 10:** Phân tích số $120$ ra thừa số nguyên tố ta được kết quả là:", ["A. $2^2 \\cdot 3 \\cdot 10$", "B. $8 \\cdot 3 \\cdot 5$", "C. $2^3 \\cdot 3 \\cdot 5$", "D. $2 \\cdot 3^2 \\cdot 5$"], "C", "120 = 2^3 . 3 . 5.", None),
        (11, "**Câu 11:** Cho hình vuông $EFGH$ có chu vi bằng $48\\text{ cm}$. Độ dài cạnh hình vuông là:", ["A. $8\\text{ cm}$", "B. $12\\text{ cm}$", "C. $16\\text{ cm}$", "D. $24\\text{ cm}$"], "B", "Cạnh = 48 : 4 = 12 cm.", None),
        (12, "**Câu 12:** Nhiệt độ ban đêm trên đỉnh núi là $-2^\\circ\\text{C}$. Đến rạng sáng giảm thêm $4^\\circ\\text{C}$. Nhiệt độ rạng sáng là:", ["A. $-6^\\circ\\text{C}$", "B. $-2^\\circ\\text{C}$", "C. $2^\\circ\\text{C}$", "D. $6^\\circ\\text{C}$"], "A", "-2 - 4 = -6 độ C.", None),
    ]
    for qn, qt, opts, ans, exp, imp in D2_MCQ:
        reg(lambda sn, tot, qn=qn, qt=qt, opts=opts, ans=ans, exp=exp, imp=imp:
            add_mcq_slide(prs, f"ĐỀ 2 — TRẮC NGHIỆM CÂU {qn}", f"ĐỀ 2 • TN {qn}/12", FOOTER, sn, tot, qt, opts, ans, exp, imp))

    # Đề 2 Tự luận
    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 2 — TỰ LUẬN BÀI 1", "ĐỀ 2 • BÀI 1/6", FOOTER, sn, tot,
        q_lines=[
            "a) Liệt kê các số nguyên tố có một chữ số.",
            "b) Sắp xếp các số nguyên sau theo thứ tự **giảm dần**: $-50;\\; 9;\\; -18;\\; 0;\\; -3$.",
            "c) Viết tập hợp $Q$ các ước tự nhiên của $30$.",
        ],
        sol_lines=[
            "a) Các số nguyên tố có một chữ số là: $2;\\; 3;\\; 5;\\; 7$.",
            "b) Thứ tự giảm dần: $9;\\; 0;\\; -3;\\; -18;\\; -50$.",
            "c) $Q = \\{1;\\; 2;\\; 3;\\; 5;\\; 6;\\; 10;\\; 15;\\; 30\\}$.",
        ], q_h=2.40, q_sz=24, sol_sz=26
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 2 — TỰ LUẬN BÀI 2", "ĐỀ 2 • BÀI 2/6", FOOTER, sn, tot,
        q_lines=[
            "Viết các tập hợp sau bằng cách liệt kê các phần tử:",
            "a) Tập hợp $M$ các số nguyên $x$ thỏa mãn $-5 \\le x \\le 0$.",
            "b) Tập hợp $N$ các số nguyên âm lớn hơn $-9$.",
            "c) Tập hợp $P$ gồm các ước nguyên của $-7$.",
        ],
        sol_lines=[
            "a) $M = \\{-5;\\; -4;\\; -3;\\; -2;\\; -1;\\; 0\\}$.",
            "b) $N = \\{-8;\\; -7;\\; -6;\\; -5;\\; -4;\\; -3;\\; -2;\\; -1\\}$.",
            "c) $P = \\{-7;\\; -1;\\; 1;\\; 7\\}$.",
        ], q_h=2.60, q_sz=24, sol_sz=26
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 2 — TỰ LUẬN BÀI 3 (3.1 & 3.2)", "ĐỀ 2 • BÀI 3/6", FOOTER, sn, tot,
        q_lines=[
            "3.1. Bỏ dấu ngoặc rồi tính:   a) $323 - (581 + 123 - 781)$",
            "                                              b) $(76 - 27) - (11 + 73)$",
            "3.2. Tính:   a) $(-25) \\cdot 37 \\cdot (-4)$        b) $396 : (-12)$",
        ],
        sol_lines=[
            "• 3.1a) $323 - 581 - 123 + 781 = (323 - 123) + (781 - 581) = 200 + 200 = 400$.",
            "• 3.1b) $76 - 27 - 11 - 73 = (76 - 11) - (27 + 73) = 65 - 100 = -35$.",
            "• 3.2a) $[(-25) \\cdot (-4)] \\cdot 37 = 100 \\cdot 37 = 3700$.",
            "• 3.2b) $396 : (-12) = -33$.",
        ], q_h=2.35, q_sz=23, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 2 — TỰ LUẬN BÀI 3 (3.3)", "ĐỀ 2 • BÀI 3/6", FOOTER, sn, tot,
        q_lines=["3.3. Tìm số nguyên $x$, biết:  $100 - 5 \\cdot (x + 2) = 75$."],
        sol_lines=[
            "• $5 \\cdot (x + 2) = 100 - 75$",
            "• $5 \\cdot (x + 2) = 25$",
            "• $x + 2 = 25 : 5 = 5$",
            ("• $x = 5 - 2 = 3$. Vậy $x = 3$.", GREEN, True),
        ], q_h=1.40, q_sz=28, sol_sz=28
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 2 — TỰ LUẬN BÀI 4", "ĐỀ 2 • BÀI 4/6", FOOTER, sn, tot,
        q_lines=["Trong các hình dưới đây, hình nào có **tâm đối xứng**? Hình nào có **trục đối xứng**?"],
        sol_lines=[
            "• Hình có **tâm đối xứng**: **H1** và **H2**.",
            "• Hình có **trục đối xứng**: **H1**, **H2** và **H3**.",
        ], q_h=1.10, q_sz=26, sol_sz=26, img_path=img('t6_d2_b4.png'), img_side='middle'
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 2 — TỰ LUẬN BÀI 5 (Ý a, b)", "ĐỀ 2 • BÀI 5/6", FOOTER, sn, tot,
        q_lines=[
            "a) Chia đều $171$ bút chì, $63$ bút bi, $27$ cục tẩy vào các túi quà. Tính số túi quà nhiều nhất.",
            "b) Anh Minh nạp $2\\,000\\,000$ đ, thanh toán hóa đơn $450\\,000$ đ, chuyển bạn $1\\,200\\,000$ đ. Biểu thị bằng số nguyên và xếp từ nhỏ đến lớn.",
        ],
        sol_lines=[
            "a) Số túi quà nhiều nhất là $\\text{ƯCLN}(171, 63, 27)$.",
            "    $171 = 3^2 \\cdot 19$; $63 = 3^2 \\cdot 7$; $27 = 3^3 \\Rightarrow \\text{ƯCLN} = 3^2 = 9$ (túi quà).",
            "b) Các số nguyên: $+2\\,000\\,000$;  $-450\\,000$;  $-1\\,200\\,000$.",
            ("    Sắp xếp nhỏ → lớn: $-1\\,200\\,000;\\; -450\\,000;\\; +2\\,000\\,000$.", GREEN, True),
        ], q_h=2.45, q_sz=23, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ 2 — TỰ LUẬN BÀI 6 (HÌNH THOI)", "ĐỀ 2 • BÀI 6/6", FOOTER, sn, tot,
        q_lines=[
            "Mảnh vườn hình thoi $ABCD$ có $AC = 40\\text{ m}$, $BD = 30\\text{ m}$, cạnh $25\\text{ m}$.",
            "a) Tính diện tích mảnh vườn.",
            "b) Rào xung quanh giá $120\\,000\\text{ đ/m}$. Tính tiền mua lưới.",
        ],
        sol_lines=[
            "a) Diện tích mảnh vườn hình thoi là:",
            "      $S = \\frac{40 \\cdot 30}{2} = 600\\;(\\text{m}^2)$.",
            "b) Chu vi mảnh vườn là:  $4 \\cdot 25 = 100\\;(\\text{m})$.",
            ("• Số tiền mua lưới: $100 \\cdot 120\\,000 = 12\\,000\\,000$ (đồng).", GREEN, True),
        ], q_h=2.45, q_sz=23, sol_sz=24, img_path=img('t6_d2_b6.png'), img_side='right'
    ))

    tot = len(builders)
    for idx, fn in enumerate(builders, start=1):
        fn(idx, tot)

    prs.save(OUT_PPTX)
    print(f"SAVED TOAN 6 PPTX ({tot} slides):", OUT_PPTX)

if __name__ == '__main__':
    build()
