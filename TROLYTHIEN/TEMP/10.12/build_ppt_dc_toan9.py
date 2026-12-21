# -*- coding: utf-8 -*-
import os, sys
from pptx import Presentation
from pptx.util import Inches

sys.path.insert(0, os.path.abspath(r'TROLYTHIEN\TEMP\10.12'))
from ppt_math_engine import (
    add_cover_slide, add_section_slide, add_mcq_slide, add_essay_slide,
    NAVY, BLUE, GREEN, RED, GOLD, WHITE, DARK
)

FIG9 = os.path.abspath(r'TROLYTHIEN\TEMP\10.12\figs_dc_toan9')
OUT_DIR = os.path.abspath(r'TROLYTHIEN\1_SOAN_KHBD\Ket_qua\10.12')
os.makedirs(OUT_DIR, exist_ok=True)
OUT_PPTX = os.path.join(OUT_DIR, 'On_Tap_De_Cuong_Toan_9_HKI_2026_2027_Co_Loi_Giai.pptx')
FOOTER = "Trường THCS Trần Phú  |  Ôn tập CKI – Toán 9  |  Năm học 2026 – 2027"

def img(name):
    return os.path.join(FIG9, name)

def build():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    builders = []
    def reg(fn): builders.append(fn)

    # 1. Cover
    reg(lambda sn, tot: add_cover_slide(
        prs, "TRƯỜNG THCS TRẦN PHÚ  •  TỔ TOÁN – TIN",
        "ÔN TẬP ĐỀ CƯƠNG CUỐI HỌC KÌ I", "MÔN TOÁN 9  —  NĂM HỌC 2026 – 2027",
        [
            ("CẤU TRÚC ÔN TẬP (Công thức Equation gốc • Ẩn đáp án theo click chuột)", GOLD, True),
            ("• Phần A: Đại số (Bài 1 → Bài 5 — Căn thức, PT/BPT/HPT & 10 bài thực tế)", WHITE, False),
            ("• Phần B: Hình học (Bài 1 → Bài 15 — Hệ thức lượng & Đường tròn)", WHITE, False),
            ("• Phần C & D: Đề minh họa 1 & 2 (24 câu TN + 9 bài Tự luận)", WHITE, False),
        ]
    ))

    # --- SECTION A: ĐẠI SỐ ---
    reg(lambda sn, tot: add_section_slide(
        prs, "PHẦN A", "TỰ LUẬN ĐẠI SỐ", "Bài 1 → Bài 5 (Căn thức, Phương trình, BPT, Hệ PT & Thực tế)",
        "Mỗi ý a, b, c trình bày riêng từng dòng rõ ràng → Nhấn chuột hiện lời giải chi tiết!", sn, tot
    ))

    # Bài 1 (a-h -> 4 slides, 2 ý/slide)
    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 1 (Ý a, b)", "PHẦN A • BÀI 1/5", FOOTER, sn, tot,
        q_lines=[
            "Thực hiện phép tính và rút gọn:",
            "a) $A = \\sqrt{12} + \\sqrt{27} - \\sqrt{48}$",
            "b) $B = \\sqrt{18} - 2\\sqrt{8} + \\sqrt{50}$",
        ],
        sol_lines=[
            "a) $A = 2\\sqrt{3} + 3\\sqrt{3} - 4\\sqrt{3} = (2 + 3 - 4)\\sqrt{3} = \\sqrt{3}$.",
            "b) $B = 3\\sqrt{2} - 2 \\cdot 2\\sqrt{2} + 5\\sqrt{2} = (3 - 4 + 5)\\sqrt{2} = 4\\sqrt{2}$.",
        ], q_h=2.25, q_sz=26, sol_sz=26
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 1 (Ý c, d)", "PHẦN A • BÀI 1/5", FOOTER, sn, tot,
        q_lines=[
            "Thực hiện phép tính và rút gọn:",
            "c) $C = \\sqrt{(2 - \\sqrt{5})^2} + \\sqrt{(2 + \\sqrt{5})^2}$",
            "d) $D = \\frac{6 + 2\\sqrt{3}}{\\sqrt{3} + 1} - \\frac{2}{\\sqrt{3} - 2} + \\sqrt[3]{-27}$",
        ],
        sol_lines=[
            "c) $C = |2 - \\sqrt{5}| + |2 + \\sqrt{5}| = (\\sqrt{5} - 2) + (2 + \\sqrt{5}) = 2\\sqrt{5}$.",
            "d) $D = \\frac{2\\sqrt{3}(\\sqrt{3} + 1)}{\\sqrt{3} + 1} - \\frac{2(\\sqrt{3} + 2)}{3 - 4} + (-3)$",
            ("      $= 2\\sqrt{3} + 2\\sqrt{3} + 4 - 3 = 4\\sqrt{3} + 1$.", GREEN, True),
        ], q_h=2.45, q_sz=24, sol_sz=24
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 1 (Ý e, f)", "PHẦN A • BÀI 1/5", FOOTER, sn, tot,
        q_lines=[
            "Thực hiện phép tính và rút gọn:",
            "e) $E = 2\\sqrt{27} - \\sqrt{75} + \\sqrt[3]{64}$",
            "f) $F = \\sqrt{9x^2} - 2x + 1$ (với $x < 0$)",
        ],
        sol_lines=[
            "e) $E = 2 \\cdot 3\\sqrt{3} - 5\\sqrt{3} + 4 = 6\\sqrt{3} - 5\\sqrt{3} + 4 = \\sqrt{3} + 4$.",
            "f) $F = |3x| - 2x + 1$. Vì $x < 0$ nên $|3x| = -3x$.",
            ("    Suy ra $F = -3x - 2x + 1 = -5x + 1$.", GREEN, True),
        ], q_h=2.25, q_sz=26, sol_sz=25
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 1 (Ý g, h)", "PHẦN A • BÀI 1/5", FOOTER, sn, tot,
        q_lines=[
            "Thực hiện phép tính và rút gọn:",
            "g) $G = \\sqrt{x^2 - 6x + 9} + x$ (với $x \\ge 3$)",
            "h) $H = \\sqrt[3]{125a^3} + 2a$",
        ],
        sol_lines=[
            "g) $G = \\sqrt{(x - 3)^2} + x = |x - 3| + x$. Vì $x \\ge 3$ nên $|x - 3| = x - 3$.",
            "    Suy ra $G = x - 3 + x = 2x - 3$.",
            ("h) $H = \\sqrt[3]{(5a)^3} + 2a = 5a + 2a = 7a$.", GREEN, True),
        ], q_h=2.25, q_sz=26, sol_sz=25
    ))

    # Bài 2
    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 2 (Ý a)", "PHẦN A • BÀI 2/5", FOOTER, sn, tot,
        q_lines=[
            "Cho $P = \\left(\\frac{\\sqrt{x}}{\\sqrt{x} + 2} - \\frac{4\\sqrt{x}}{4 - x}\\right) : \\frac{\\sqrt{x} + 2}{\\sqrt{x} - 2}$ (với $x \\ge 0,\\; x \\neq 4$).",
            "a) Rút gọn biểu thức $P$.",
        ],
        sol_lines=[
            "• $P = \\left(\\frac{\\sqrt{x}}{\\sqrt{x} + 2} + \\frac{4\\sqrt{x}}{(\\sqrt{x} - 2)(\\sqrt{x} + 2)}\\right) \\cdot \\frac{\\sqrt{x} - 2}{\\sqrt{x} + 2}$",
            "• $P = \\frac{\\sqrt{x}(\\sqrt{x} - 2) + 4\\sqrt{x}}{(\\sqrt{x} - 2)(\\sqrt{x} + 2)} \\cdot \\frac{\\sqrt{x} - 2}{\\sqrt{x} + 2} = \\frac{x + 2\\sqrt{x}}{(\\sqrt{x} + 2)^2}$",
            ("• $P = \\frac{\\sqrt{x}(\\sqrt{x} + 2)}{(\\sqrt{x} + 2)^2} = \\frac{\\sqrt{x}}{\\sqrt{x} + 2}$.", GREEN, True),
        ], q_h=1.95, q_sz=24, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 2 (Ý b, c)", "PHẦN A • BÀI 2/5", FOOTER, sn, tot,
        q_lines=[
            "Với $P = \\frac{\\sqrt{x}}{\\sqrt{x} + 2}$ ($x \\ge 0,\\; x \\neq 4$):",
            "b) Tính giá trị của $P$ khi $x = 9$.",
            "c) Tìm $x \\in \\mathbb{Z}$ để $P \\in \\mathbb{Z}$.",
        ],
        sol_lines=[
            "b) Thay $x = 9$ (TMĐK) vào $P$:  $P = \\frac{\\sqrt{9}}{\\sqrt{9} + 2} = \\frac{3}{5}$.",
            "c) $P = \\frac{\\sqrt{x} + 2 - 2}{\\sqrt{x} + 2} = 1 - \\frac{2}{\\sqrt{x} + 2}$.",
            "    Để $P \\in \\mathbb{Z}$ thì $\\sqrt{x} + 2 \\in \\text{Ư}(2)$. Vì $\\sqrt{x} + 2 \\ge 2$ nên $\\sqrt{x} + 2 = 2$.",
            ("    Suy ra $\\sqrt{x} = 0 \\Rightarrow x = 0$ (thỏa mãn). Vậy $x = 0$.", GREEN, True),
        ], q_h=2.25, q_sz=24, sol_sz=23
    ))

    # Bài 3
    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 3 (Ý a, b, c)", "PHẦN A • BÀI 3/5", FOOTER, sn, tot,
        q_lines=[
            "Cho $Q = \\left(\\frac{\\sqrt{x}}{\\sqrt{x} - 1} - \\frac{1}{x - \\sqrt{x}}\\right) : \\frac{\\sqrt{x} + 1}{\\sqrt{x} - 1}$ ($x > 0,\\; x \\neq 1$).",
            "a) Rút gọn $Q$.       b) Tính $Q$ khi $x = 4$.       c) Tìm $x$ để $Q > 0$.",
        ],
        sol_lines=[
            "a) $Q = \\frac{x - 1}{\\sqrt{x}(\\sqrt{x} - 1)} \\cdot \\frac{\\sqrt{x} - 1}{\\sqrt{x} + 1} = \\frac{(\\sqrt{x} - 1)(\\sqrt{x} + 1)}{\\sqrt{x}(\\sqrt{x} + 1)} = \\frac{\\sqrt{x} - 1}{\\sqrt{x}}$.",
            "b) Khi $x = 4$ (TMĐK):  $Q = \\frac{\\sqrt{4} - 1}{\\sqrt{4}} = \\frac{1}{2}$.",
            ("c) $Q > 0$ (vì $\\sqrt{x} > 0$) $\\Rightarrow \\sqrt{x} - 1 > 0 \\Rightarrow \\sqrt{x} > 1 \\Rightarrow x > 1$ (TMĐK).", GREEN, True),
        ], q_h=2.05, q_sz=23, sol_sz=23
    ))

    # Bài 4 (a-l -> 6 slides, 2 ý/slide)
    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 4 (Ý a, b)", "PHẦN A • BÀI 4/5", FOOTER, sn, tot,
        q_lines=[
            "Giải các phương trình sau:",
            "a) $(3x - 2)(2x + 5) = 0$",
            "b) $x^2 - 4x = 3x - 12$",
        ],
        sol_lines=[
            "a) $3x - 2 = 0$ hoặc $2x + 5 = 0 \\Rightarrow x = \\frac{2}{3}$ hoặc $x = -\\frac{5}{2}$.",
            "b) $x(x - 4) - 3(x - 4) = 0 \\Rightarrow (x - 4)(x - 3) = 0$",
            ("    Suy ra $x = 4$ hoặc $x = 3$.", GREEN, True),
        ], q_h=2.25, q_sz=26, sol_sz=25
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 4 (Ý c, d)", "PHẦN A • BÀI 4/5", FOOTER, sn, tot,
        q_lines=[
            "Giải các phương trình chứa ẩn ở mẫu:",
            "c) $\\frac{2}{x + 1} + \\frac{1}{x - 2} = \\frac{2x + 1}{(x + 1)(x - 2)}$",
            "d) $\\frac{x}{x - 1} - \\frac{2}{x + 1} = \\frac{x^2 + 1}{x^2 - 1}$",
        ],
        sol_lines=[
            "c) ĐKXĐ: $x \\neq -1,\\; x \\neq 2$. Quy đồng khử mẫu: $2(x - 2) + (x + 1) = 2x + 1$",
            "    $\\Rightarrow 3x - 3 = 2x + 1 \\Rightarrow x = 4$ (thỏa mãn ĐKXĐ).",
            "d) ĐKXĐ: $x \\neq \\pm 1$. Quy đồng khử mẫu: $x(x + 1) - 2(x - 1) = x^2 + 1$",
            ("    $\\Rightarrow x^2 - x + 2 = x^2 + 1 \\Rightarrow x = 1$ (loại). Phương trình vô nghiệm.", RED, True),
        ], q_h=2.40, q_sz=24, sol_sz=22
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 4 (Ý e, f, g)", "PHẦN A • BÀI 4/5", FOOTER, sn, tot,
        q_lines=[
            "Giải các bất phương trình:",
            "e) $3x - 5 \\le 5x + 3$",
            "f) $\\frac{2x - 1}{3} - \\frac{x + 2}{2} < 1$",
            "g) $\\frac{2x + 3}{4} - \\frac{x - 1}{3} \\ge 1$",
        ],
        sol_lines=[
            "e) $3x - 5x \\le 3 + 5 \\Rightarrow -2x \\le 8 \\Rightarrow x \\ge -4$.",
            "f) Nhân 2 vế với $6$: $2(2x - 1) - 3(x + 2) < 6 \\Rightarrow x - 8 < 6 \\Rightarrow x < 14$.",
            ("g) Nhân 2 vế với $12$: $3(2x + 3) - 4(x - 1) \\ge 12 \\Rightarrow 2x \\ge -1 \\Rightarrow x \\ge -\\frac{1}{2}$.", GREEN, True),
        ], q_h=2.75, q_sz=23, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 4 (Ý h, i)", "PHẦN A • BÀI 4/5", FOOTER, sn, tot,
        q_lines=[
            "Giải các hệ phương trình:",
            "h) $2x - y = 3$  và  $x + 2y = 4$",
            "i) $3x + 2y = 7$  và  $2x - 3y = -4$",
        ],
        sol_lines=[
            "h) Từ PT(1): $y = 2x - 3$. Thế vào PT(2): $x + 2(2x - 3) = 4 \\Rightarrow 5x = 10 \\Rightarrow x = 2$.",
            "    Suy ra $y = 1$. Nghiệm duy nhất của hệ là $(x;\\; y) = (2;\\; 1)$.",
            "i) Nhân PT(1) với $3$, PT(2) với $2$ rồi cộng: $13x = 13 \\Rightarrow x = 1 \\Rightarrow y = 2$.",
            ("    Nghiệm duy nhất của hệ là $(x;\\; y) = (1;\\; 2)$.", GREEN, True),
        ], q_h=2.25, q_sz=25, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐẠI SỐ — BÀI 4 (Ý j, k, l)", "PHẦN A • BÀI 4/5", FOOTER, sn, tot,
        q_lines=[
            "Giải các hệ phương trình:",
            "j) $0{,}5x + 0{,}2y = 0{,}7$  và  $3x - 2y = 1$",
            "k) $3x + 2y = 8$  và  $2x - y = 3$",
            "l) $2(x - 1) + 3(y + 2) = 13$  và  $3(x - 1) - 2(y + 2) = 0$",
        ],
        sol_lines=[
            "j) Nhân PT(1) với $10$: $5x + 2y = 7$. Cộng PT(2): $8x = 8 \\Rightarrow x = 1,\\; y = 1$.",
            "k) Nhân PT(2) với $2$ rồi cộng PT(1): $7x = 14 \\Rightarrow x = 2,\\; y = 1$.",
            ("l) Đặt $u = x - 1,\\; v = y + 2 \\Rightarrow u = 2,\\; v = 3 \\Rightarrow (x;\\; y) = (3;\\; 1)$.", GREEN, True),
        ], q_h=2.65, q_sz=23, sol_sz=23
    ))

    # Bài 5 (10 bài toán thực tế a-j -> 10 slides)
    B5_REAL = [
        ("a", "Quãng đường TP.HCM – Cần Thơ dài $170\\text{ km}$. Xe khách đi từ TP.HCM; sau $1\\text{ giờ }40\\text{ phút}$, xe tải đi từ Cần Thơ về TP.HCM và gặp xe khách sau $40\\text{ phút}$. Tính vận tốc mỗi xe, biết xe khách nhanh hơn xe tải $15\\text{ km/h}$.",
         [
             "• Gọi $x, y$ ($\\text{km/h}$, $x > y > 0$) là vận tốc xe khách và xe tải.",
             "• Thời gian xe tải đi: $40\\text{ phút} = \\frac{2}{3}\\text{ giờ}$; xe khách đi: $2\\text{ giờ }20\\text{ phút} = \\frac{7}{3}\\text{ giờ}$.",
             "• Hệ PT: $x - y = 15$  và  $\\frac{7}{3}x + \\frac{2}{3}y = 170$ (hay $7x + 2y = 510$).",
             ("• Giải hệ được $x = 60$, $y = 45$ (TMĐK). Vậy xe khách $60\\text{ km/h}$, xe tải $45\\text{ km/h}$.", GREEN, True),
         ]),
        ("b", "Lúc $7\\text{ giờ}$, xe máy đi từ $A$. Sau $30\\text{ phút}$, ô tô xuất phát từ $A$ đuổi theo với vận tốc lớn hơn xe máy $20\\text{ km/h}$ và đuổi kịp lúc $9\\text{ giờ}$. Tính vận tốc mỗi xe.",
         [
             "• Gọi $x$ ($\\text{km/h}$, $x > 0$) là vận tốc xe máy $\\Rightarrow$ vận tốc ô tô là $x + 20$ ($\\text{km/h}$).",
             "• Thời gian xe máy đi: $9 - 7 = 2\\text{ giờ}$; ô tô đi: $2 - 0{,}5 = 1{,}5\\text{ giờ}$.",
             "• Phương trình quãng đường bằng nhau:  $2x = 1{,}5(x + 20) \\Rightarrow 0{,}5x = 30 \\Rightarrow x = 60$.",
             ("• Vậy vận tốc xe máy là $60\\text{ km/h}$, vận tốc ô tô là $80\\text{ km/h}$.", GREEN, True),
         ]),
        ("c", "Một ca nô xuôi dòng $60\\text{ km}$ và ngược dòng $48\\text{ km}$ hết $6\\text{ giờ}$; nếu xuôi dòng $40\\text{ km}$ và ngược dòng $80\\text{ km}$ hết $7\\text{ giờ}$. Tính vận tốc riêng của ca nô và vận tốc dòng nước.",
         [
             "• Gọi $x, y$ ($\\text{km/h}$, $x > y > 0$) là vận tốc riêng ca nô và vận tốc dòng nước.",
             "• Đặt $u = \\frac{1}{x + y},\\; v = \\frac{1}{x - y}$: ta có $60u + 48v = 6$ và $40u + 80v = 7$.",
             "• Giải hệ: $u = \\frac{1}{20},\\; v = \\frac{1}{16} \\Rightarrow x + y = 20$ và $x - y = 16$.",
             ("• Suy ra $x = 18$, $y = 2$. Vậy vận tốc ca nô $18\\text{ km/h}$, dòng nước $2\\text{ km/h}$.", GREEN, True),
         ]),
        ("d", "Mua hai loại hàng trả $21{,}7$ triệu đồng (gồm VAT $10\\%$ loại I và $8\\%$ loại II). Nếu VAT đều là $9\\%$ thì phải trả $21{,}8$ triệu đồng. Tính tiền mỗi loại hàng chưa có VAT.",
         [
             "• Gọi $x, y$ (triệu đồng, $x, y > 0$) là tiền loại I và loại II chưa có VAT.",
             "• Theo đề bài: $1{,}1x + 1{,}08y = 21{,}7$  và  $1{,}09(x + y) = 21{,}8 \\Rightarrow x + y = 20$.",
             "• Thế $y = 20 - x$:  $1{,}1x + 1{,}08(20 - x) = 21{,}7 \\Rightarrow 0{,}02x = 0{,}1 \\Rightarrow x = 5$.",
             ("• Suy ra $y = 15$. Vậy loại I là $5$ triệu đồng, loại II là $15$ triệu đồng.", GREEN, True),
         ]),
        ("e", "Lớp 9A mua $45$ vé tham quan gồm vé người lớn ($50\\,000\\text{ đ/vé}$) và vé học sinh ($30\\,000\\text{ đ/vé}$) hết tổng cộng $1\\,450\\,000$ đồng. Tính số vé mỗi loại.",
         [
             "• Gọi $x, y$ ($x, y \\in \\mathbb{N}^*$) là số vé người lớn và số vé học sinh.",
             "• Hệ PT: $x + y = 45$  và  $50\\,000x + 30\\,000y = 1\\,450\\,000$ (hay $5x + 3y = 145$).",
             "• Thế $y = 45 - x$:  $5x + 3(45 - x) = 145 \\Rightarrow 2x = 10 \\Rightarrow x = 5$.",
             ("• Suy ra $y = 40$. Vậy có $5$ vé người lớn và $40$ vé học sinh.", GREEN, True),
         ]),
        ("f", "Tháng thứ nhất hai tổ làm được $800$ chi tiết máy. Tháng thứ hai tổ I vượt mức $15\\%$, tổ II vượt mức $20\\%$ nên cả hai tổ làm được $945$ chi tiết. Tính số chi tiết mỗi tổ làm tháng thứ nhất.",
         [
             "• Gọi $x, y$ ($x, y \\in \\mathbb{N}^*$) là số chi tiết máy tổ I, tổ II làm tháng thứ nhất.",
             "• Số chi tiết làm vượt mức: $945 - 800 = 145$ chi tiết.",
             "• Hệ PT: $x + y = 800$  và  $0{,}15x + 0{,}2y = 145$.",
             ("• Giải hệ: $x = 300$, $y = 500$. Vậy tổ I làm $300$, tổ II làm $500$ chi tiết.", GREEN, True),
         ]),
        ("g", "Hai đội làm chung một đoạn đường trong $24$ ngày thì xong. Nếu đội I làm $10$ ngày và đội II làm $12$ ngày thì xong $45\\%$ công việc. Tính thời gian mỗi đội làm riêng xong việc.",
         [
             "• Gọi $x, y$ (ngày, $x, y > 24$) là thời gian đội I, đội II làm riêng xong việc.",
             "• Hệ PT: $\\frac{1}{x} + \\frac{1}{y} = \\frac{1}{24}$  và  $\\frac{10}{x} + \\frac{12}{y} = \\frac{45}{100} = \\frac{9}{20}$.",
             "• Đặt $u = \\frac{1}{x},\\; v = \\frac{1}{y} \\Rightarrow 2v = \\frac{9}{20} - \\frac{10}{24} = \\frac{1}{30} \\Rightarrow v = \\frac{1}{60},\\; u = \\frac{1}{40}$.",
             ("• Vậy đội I làm riêng $40$ ngày, đội II làm riêng $60$ ngày.", GREEN, True),
         ]),
        ("h", "Một mảnh vườn hình chữ nhật có chu vi $64\\text{ m}$. Nếu tăng chiều dài $2\\text{ m}$ và tăng chiều rộng $3\\text{ m}$ thì diện tích tăng $88\\text{ m}^2$. Tính chiều dài và chiều rộng ban đầu.",
         [
             "• Gọi $x, y$ ($\\text{m}$, $x > y > 0$) là chiều dài và chiều rộng ban đầu.",
             "• Nửa chu vi: $x + y = 32$.",
             "• Diện tích tăng: $(x + 2)(y + 3) - xy = 88 \\Rightarrow 3x + 2y = 82$.",
             ("• Giải hệ: $x = 18$, $y = 14$ (TMĐK). Vậy chiều dài $18\\text{ m}$, chiều rộng $14\\text{ m}$.", GREEN, True),
         ]),
        ("i", "Một hãng taxi có giá mở cửa là $12$ nghìn đồng (cho $1\\text{ km}$ đầu) và $15$ nghìn đồng cho mỗi kilômét tiếp theo. Với $200$ nghìn đồng, hành khách đi được tối đa bao nhiêu kilômét?",
         [
             "• Gọi $x$ ($\\text{km}$, $x \\ge 1$) là số kilômét hành khách đi được.",
             "• Bất phương trình: $12 + 15(x - 1) \\le 200 \\Rightarrow 15(x - 1) \\le 188$.",
             "• Suy ra $x - 1 \\le \\frac{188}{15} \\approx 12{,}53 \\Rightarrow x \\le 13{,}53$.",
             ("• Vậy hành khách đi được tối đa $13\\text{ km}$.", GREEN, True),
         ]),
        ("j", "Tìm các hệ số nguyên dương $x, y$ để cân bằng các phương trình phản ứng hóa học:\n1) $4\\text{Al} + x\\text{O}_2 \\to y\\text{Al}_2\\text{O}_3$\n2) $x\\text{Fe} + y\\text{O}_2 \\to 2\\text{Fe}_3\\text{O}_4$",
         [
             "1) Cân bằng số nguyên tử Al và O: $2y = 4$ và $2x = 3y \\Rightarrow y = 2,\\; x = 3$.",
             "    PTHH: $4\\text{Al} + 3\\text{O}_2 \\to 2\\text{Al}_2\\text{O}_3$.",
             "2) Cân bằng số nguyên tử Fe và O: $x = 2 \\cdot 3 = 6$ và $2y = 2 \\cdot 4 = 8 \\Rightarrow y = 4$.",
             ("    PTHH: $6\\text{Fe} + 4\\text{O}_2 \\to 2\\text{Fe}_3\\text{O}_4$ (rút gọn: $3\\text{Fe} + 2\\text{O}_2 \\to \\text{Fe}_3\\text{O}_4$).", GREEN, True),
         ]),
    ]
    for code, qtxt, slines in B5_REAL:
        qlines = qtxt.split('\n')
        reg(lambda sn, tot, code=code, qlines=qlines, slines=slines:
            add_essay_slide(prs, f"ĐẠI SỐ — BÀI 5 (Ý {code})", f"PHẦN A • BÀI 5{code}", FOOTER, sn, tot,
                            q_lines=qlines, sol_lines=slines, q_h=2.25, q_sz=23, sol_sz=22))

    # --- SECTION B: HÌNH HỌC ---
    reg(lambda sn, tot: add_section_slide(
        prs, "PHẦN B", "TỰ LUẬN HÌNH HỌC", "Bài 1 → Bài 15 (Hệ thức lượng tam giác vuông & Đường tròn)",
        "Tích hợp đầy đủ hình vẽ thực tế từ đề cương và lời giải chi tiết từng bước!", sn, tot
    ))

    # Bài 1-3 Hình học
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 1", "PHẦN B • BÀI 1/15", FOOTER, sn, tot,
        q_lines=["Cho $\\Delta ABC$ vuông tại $A$ có $AB = 6\\text{ cm}$, $AC = 8\\text{ cm}$. Tính cạnh huyền $BC$ và các tỉ số lượng giác của góc $B$, góc $C$."],
        sol_lines=[
            "• Theo định lí Pythagore: $BC = \\sqrt{6^2 + 8^2} = \\sqrt{100} = 10\\;(\\text{cm})$.",
            "• Tỉ số lượng giác góc $B$: $\\sin B = \\frac{8}{10} = \\frac{4}{5}$; $\\cos B = \\frac{3}{5}$; $\\tan B = \\frac{4}{3}$; $\\cot B = \\frac{3}{4}$.",
            ("• Vì $\\widehat{B} + \\widehat{C} = 90^\\circ$: $\\sin C = \\frac{3}{5}$; $\\cos C = \\frac{4}{5}$; $\\tan C = \\frac{3}{4}$; $\\cot C = \\frac{4}{3}$.", GREEN, True),
        ], q_h=1.80, q_sz=25, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 2", "PHẦN B • BÀI 2/15", FOOTER, sn, tot,
        q_lines=[
            "Giải $\\Delta ABC$ vuông tại $A$, biết:",
            "a) $BC = 10\\text{ cm}$, $\\widehat{B} = 35^\\circ$",
            "b) $AB = 5\\text{ cm}$, $AC = 12\\text{ cm}$",
        ],
        sol_lines=[
            "a) $\\widehat{C} = 90^\\circ - 35^\\circ = 55^\\circ$.",
            "    $AC = 10 \\cdot \\sin 35^\\circ \\approx 5{,}74\\text{ cm}$;   $AB = 10 \\cdot \\cos 35^\\circ \\approx 8{,}19\\text{ cm}$.",
            "b) $BC = \\sqrt{5^2 + 12^2} = 13\\text{ cm}$.",
            ("    $\\tan B = \\frac{12}{5} = 2{,}4 \\Rightarrow \\widehat{B} \\approx 67^\\circ 23'$;   $\\widehat{C} \\approx 22^\\circ 37'$.", GREEN, True),
        ], q_h=2.25, q_sz=24, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 3", "PHẦN B • BÀI 3/15", FOOTER, sn, tot,
        q_lines=[
            "a) Thang dài $3{,}5\\text{ m}$ dựa vào tường tạo với mặt đất góc $65^\\circ$. Tính khoảng cách từ chân thang đến chân tường (làm tròn 2 chữ số thập phân).",
            "b) Tia nắng tạo với mặt đất góc $34^\\circ$, bóng cột cờ dài $12\\text{ m}$. Tính chiều cao cột cờ (làm tròn 1 chữ số thập phân).",
        ],
        sol_lines=[
            "a) Khoảng cách từ chân thang đến chân tường là:",
            "      $d = 3{,}5 \\cdot \\cos 65^\\circ \\approx 1{,}48\\;(\\text{m})$.",
            "b) Chiều cao của cột cờ là:",
            ("      $h = 12 \\cdot \\tan 34^\\circ \\approx 8{,}1\\;(\\text{m})$.", GREEN, True),
        ], q_h=2.55, q_sz=23, sol_sz=24
    ))

    # Bài 4, 5 (có hình gốc image1, image2)
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 4 (CHIỀU CAO TÒA NHÀ)", "PHẦN B • BÀI 4/15", FOOTER, sn, tot,
        q_lines=["Đặt giác kế $CD = 1{,}6\\text{ m}$ cách tòa nhà $CA = 20\\text{ m}$, góc nâng $\\widehat{BDH} = 38^\\circ$. Tính chiều cao $AB$ của tòa nhà (làm tròn 1 chữ số thập phân)."],
        sol_lines=[
            "• Ta có $DH = CA = 20\\text{ m}$, $HA = CD = 1{,}6\\text{ m}$.",
            "• Trong $\\Delta BDH$ vuông tại $H$:",
            "      $BH = DH \\cdot \\tan 38^\\circ = 20 \\cdot \\tan 38^\\circ \\approx 15{,}63\\;(\\text{m})$.",
            ("• Chiều cao tòa nhà: $AB = 15{,}63 + 1{,}6 \\approx 17{,}2\\;(\\text{m})$.", GREEN, True),
        ], q_h=2.25, q_sz=23, sol_sz=23, img_path=img('image1.png'), img_side='right'
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 5 (CHIỀU RỘNG KHÚC SÔNG)", "PHẦN B • BÀI 5/15", FOOTER, sn, tot,
        q_lines=["Thuyền đi từ $B$ sang $C$ lệch phương vuông góc $AB$ góc $\\widehat{ABC} = 35^\\circ$, cập bến tại $C$ cách $A$ khoảng $AC = 140\\text{ m}$. Tính chiều rộng $AB$ (làm tròn đến mét)."],
        sol_lines=[
            "• Xét $\\Delta ABC$ vuông tại $A$:",
            "      $\\tan B = \\frac{AC}{AB} \\Rightarrow AB = \\frac{AC}{\\tan 35^\\circ}$.",
            "• Thay số: $AB = \\frac{140}{\\tan 35^\\circ} \\approx 199{,}94\\;(\\text{m})$.",
            ("• Vậy chiều rộng khúc sông khoảng $200\\text{ m}$.", GREEN, True),
        ], q_h=2.25, q_sz=23, sol_sz=23, img_path=img('image2.png'), img_side='right'
    ))

    # Bài 6
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 6 (CUNG TRÒN & HÌNH QUẠT)", "PHẦN B • BÀI 6/15", FOOTER, sn, tot,
        q_lines=[
            "a) Đường tròn $(O; 6\\text{ cm})$, $\\widehat{AOB} = 120^\\circ$. Tính độ dài cung nhỏ $AB$ và diện tích hình quạt $OAB$ ($\\pi \\approx 3{,}14$).",
            "b) Bánh pizza đường kính $30\\text{ cm}$ cắt thành $8$ miếng bằng nhau. Tính diện tích mỗi miếng (làm tròn 1 chữ số thập phân).",
        ],
        sol_lines=[
            "a) Độ dài cung nhỏ $AB$: $l = \\frac{120}{180} \\cdot \\pi \\cdot 6 = 4\\pi \\approx 12{,}56\\;(\\text{cm})$.",
            "    Diện tích hình quạt $OAB$: $S_q = \\frac{120}{360} \\cdot \\pi \\cdot 6^2 = 12\\pi \\approx 37{,}68\\;(\\text{cm}^2)$.",
            ("b) Bán kính $R = 15\\text{ cm} \\Rightarrow S_{\\text{miếng}} = \\frac{3{,}14 \\cdot 15^2}{8} \\approx 88{,}3\\;(\\text{cm}^2)$.", GREEN, True),
        ], q_h=2.55, q_sz=23, sol_sz=23
    ))

    # Bài 7, 8, 9 (có hình gốc image3, image4, image5)
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 7 (BỒN HOA VÀNH KHUYÊN)", "PHẦN B • BÀI 7/15", FOOTER, sn, tot,
        q_lines=["Bồn hoa hình vành khuyên bán kính $R = 45\\text{ cm}$, $r = 15\\text{ cm}$. Chi phí $400\\,000\\text{ đ/m}^2$. Tính diện tích ($\\text{m}^2$, làm tròn 2 CSTP) và số tiền ($\\pi \\approx 3{,}14$)."],
        sol_lines=[
            "• Đổi: $R = 0{,}45\\text{ m}$;  $r = 0{,}15\\text{ m}$.",
            "• Diện tích hình vành khuyên:",
            "      $S = 3{,}14 \\cdot (0{,}45^2 - 0{,}15^2) = 0{,}5652 \\approx 0{,}57\\;(\\text{m}^2)$.",
            ("• Số tiền: $0{,}57 \\cdot 400\\,000 = 228\\,000$ đồng (chính xác: $226\\,080$ đ).", GREEN, True),
        ], q_h=2.30, q_sz=22, sol_sz=22, img_path=img('image3.png'), img_side='right'
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 8 (QUẠT GIẤY)", "PHẦN B • BÀI 8/15", FOOTER, sn, tot,
        q_lines=["Quạt giấy góc ở tâm $150^\\circ$, $R = 30\\text{ cm}$, $r = 10\\text{ cm}$. Tính diện tích giấy dán **cả hai mặt** ($\\pi \\approx 3{,}14$, làm tròn hàng đơn vị $\\text{cm}^2$)."],
        sol_lines=[
            "• Diện tích giấy dán 1 mặt quạt là:",
            "      $S_1 = \\frac{150}{360} \\cdot 3{,}14 \\cdot (30^2 - 10^2) = \\frac{5}{12} \\cdot 3{,}14 \\cdot 800 \\approx 1046{,}67\\;(\\text{cm}^2)$.",
            ("• Diện tích giấy dán cả 2 mặt: $S = 2S_1 \\approx 2093\\;(\\text{cm}^2)$.", GREEN, True),
        ], q_h=2.15, q_sz=23, sol_sz=22, img_path=img('image4.png'), img_side='right'
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 9 (HÌNH VIÊN PHÂN)", "PHẦN B • BÀI 9/15", FOOTER, sn, tot,
        q_lines=["Họa tiết ghép từ $2$ hình viên phân bằng nhau, mỗi hình có góc ở tâm $\\widehat{AOB} = 90^\\circ$, $R = 2\\text{ dm}$. Tính diện tích họa tiết ($\\pi \\approx 3{,}14$)."],
        sol_lines=[
            "• Diện tích hình quạt $OAB$: $S_q = \\frac{90}{360} \\cdot 3{,}14 \\cdot 2^2 = 3{,}14\\;(\\text{dm}^2)$.",
            "• Diện tích $\\Delta OAB$ vuông cân: $S_{\\Delta} = \\frac{1}{2} \\cdot 2 \\cdot 2 = 2\\;(\\text{dm}^2)$.",
            "• Diện tích 1 viên phân: $S_1 = 3{,}14 - 2 = 1{,}14\\;(\\text{dm}^2)$.",
            ("• Diện tích họa tiết (2 viên phân): $S = 2 \\cdot 1{,}14 = 2{,}28\\;(\\text{dm}^2)$.", GREEN, True),
        ], q_h=2.20, q_sz=23, sol_sz=22, img_path=img('image5.png'), img_side='right'
    ))

    # Bài 10
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 10 (VỊ TRÍ TƯƠNG ĐỐI)", "PHẦN B • BÀI 10/15", FOOTER, sn, tot,
        q_lines=[
            "a) Xét vị trí tương đối của $(O; 5\\text{ cm})$ và đường thẳng $a$ khi:  1) $d = 3\\text{ cm}$;  2) $d = 5\\text{ cm}$;  3) $d = 7\\text{ cm}$.",
            "b) Xét vị trí tương đối của $(O; 5\\text{ cm})$ và $(O'; 3\\text{ cm})$ khi $OO'$ bằng:  1) $8\\text{ cm}$;  2) $2\\text{ cm}$;  3) $6\\text{ cm}$;  4) $10\\text{ cm}$.",
        ],
        sol_lines=[
            "a) 1) $d = 3 < 5$: **Cắt nhau**;   2) $d = 5 = R$: **Tiếp xúc**;   3) $d = 7 > 5$: **Không giao nhau**.",
            "b) Với $R + R' = 8$, $R - R' = 2$:",
            "    1) $OO' = 8 = R + R'$: **Tiếp xúc ngoài**;     2) $OO' = 2 = R - R'$: **Tiếp xúc trong**;",
            ("    3) $2 < 6 < 8$: **Cắt nhau**;                      4) $10 > 8$: **Ngoài nhau**.", GREEN, True),
        ], q_h=2.45, q_sz=23, sol_sz=23
    ))

    # Bài 11-15 (Đường tròn tổng hợp)
    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 11", "PHẦN B • BÀI 11/15", FOOTER, sn, tot,
        q_lines=[
            "Cho $(O; 5\\text{ cm})$, dây $AB = 8\\text{ cm}$. Kẻ $OH \\perp AB$ tại $H$.",
            "a) Tính độ dài đoạn thẳng $OH$.",
            "b) Tia $OH$ cắt tiếp tuyến tại $A$ ở $M$. Chứng minh $MB$ là tiếp tuyến của $(O)$ và tính $AM$.",
        ],
        sol_lines=[
            "a) $OH \\perp AB \\Rightarrow H$ là trung điểm $AB \\Rightarrow HA = 4\\text{ cm}$.",
            "    Pythagore trong $\\Delta OHA$: $OH = \\sqrt{5^2 - 4^2} = 3\\;(\\text{cm})$.",
            "b) $OM$ là trung trực $AB \\Rightarrow MA = MB$; $\\Delta OAM = \\Delta OBM$ (c.c.c) $\\Rightarrow \\widehat{OBM} = \\widehat{OAM} = 90^\\circ \\Rightarrow MB$ là tiếp tuyến.",
            ("    $\\Delta OAM$ vuông tại $A$, đường cao $AH$: $\\frac{AM}{OA} = \\frac{AH}{OH} \\Rightarrow AM = \\frac{5 \\cdot 4}{3} = \\frac{20}{3}\\;(\\text{cm})$.", GREEN, True),
        ], q_h=2.40, q_sz=23, sol_sz=21
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 12", "PHẦN B • BÀI 12/15", FOOTER, sn, tot,
        q_lines=[
            "Từ $A$ ngoài $(O; R)$ với $OA = 2R$, vẽ tiếp tuyến $AB, AC$ và đường kính $BD$.",
            "a) Chứng minh $A, B, O, C$ cùng thuộc một đường tròn.",
            "b) Chứng minh $OA \\perp BC$ tại $H$ và $CD \\parallel OA$.       c) Tính chu vi, diện tích $\\Delta ABC$ theo $R$.",
        ],
        sol_lines=[
            "a) $\\widehat{ABO} = \\widehat{ACO} = 90^\\circ \\Rightarrow B, C$ thuộc đường tròn đường kính $OA \\Rightarrow A, B, O, C$ cùng thuộc 1 đường tròn.",
            "b) $AB = AC, OB = OC \\Rightarrow OA$ là trung trực $BC \\Rightarrow OA \\perp BC$. Lại có $\\widehat{BCD} = 90^\\circ$ (góc nội tiếp chắn nửa đường tròn) $\\Rightarrow CD \\perp BC \\Rightarrow CD \\parallel OA$.",
            ("c) $\\cos\\widehat{BOA} = \\frac{R}{2R} = \\frac{1}{2} \\Rightarrow \\widehat{BOA} = 60^\\circ \\Rightarrow \\Delta ABC$ đều cạnh $AB = R\\sqrt{3}$. Chu vi $= 3R\\sqrt{3}$; $S = \\frac{3R^2\\sqrt{3}}{4}$.", GREEN, True),
        ], q_h=2.45, q_sz=22, sol_sz=20
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 13", "PHẦN B • BÀI 13/15", FOOTER, sn, tot,
        q_lines=[
            "Nửa đường tròn $(O; R)$ đường kính $AB$, tiếp tuyến $Ax, By$. Tiếp tuyến tại $M$ cắt $Ax, By$ tại $C, D$.",
            "a) Chứng minh $CD = AC + BD$ và $\\widehat{COD} = 90^\\circ$.       b) Chứng minh $AC \\cdot BD = R^2$.",
            "c) $I$ là trung điểm $CD$. Chứng minh $AB$ là tiếp tuyến đường tròn đường kính $CD$.",
        ],
        sol_lines=[
            "a) Tính chất 2 tiếp tuyến cắt nhau: $CA = CM, DB = DM \\Rightarrow CD = AC + BD$; $OC, OD$ là phân giác 2 góc kề bù $\\Rightarrow \\widehat{COD} = 90^\\circ$.",
            "b) $\\Delta COD$ vuông tại $O$, đường cao $OM \\Rightarrow CM \\cdot DM = OM^2 \\Rightarrow AC \\cdot BD = R^2$.",
            ("c) $OI$ là đường trung bình hình thang $ABDC \\Rightarrow OI \\perp AB$ và $OI = \\frac{AC + BD}{2} = \\frac{CD}{2} = R_{(I)} \\Rightarrow AB$ là tiếp tuyến của $(I; IC)$.", GREEN, True),
        ], q_h=2.50, q_sz=22, sol_sz=20
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 14", "PHẦN B • BÀI 14/15", FOOTER, sn, tot,
        q_lines=[
            "Cho $(O)$ đường kính $AB$, $C$ nằm giữa $A$ và $O$, vẽ $(O')$ đường kính $CB$. Dây $DE \\perp AC$ tại trung điểm $H$ của $AC$.",
            "a) Tứ giác $ADCE$ là hình gì?       b) $K = DB \\cap (O')$. Chứng minh $E, C, K$ thẳng hàng.",
            "c) Chứng minh $HK$ là tiếp tuyến của đường tròn $(O')$.",
        ],
        sol_lines=[
            "a) $AC \\perp DE$ tại trung điểm $H$ của cả $AC$ và $DE \\Rightarrow ADCE$ là **hình thoi**.",
            "b) $\\widehat{CKB} = 90^\\circ$ (góc nội tiếp chắn nửa $(O')$) $\\Rightarrow CK \\perp BD$. Mà $AD \\perp BD$ và $EC \\parallel AD \\Rightarrow EC \\perp BD \\Rightarrow E, C, K$ thẳng hàng.",
            ("c) $\\Delta DKE$ vuông tại $K$ có $KH$ là trung tuyến $\\Rightarrow KH = HE \\Rightarrow \\widehat{HKE} = \\widehat{HEK} = \\widehat{O'KC}$... suy ra $\\widehat{HKO'} = 90^\\circ \\Rightarrow HK$ là tiếp tuyến của $(O')$.", GREEN, True),
        ], q_h=2.50, q_sz=22, sol_sz=20
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "HÌNH HỌC — BÀI 15", "PHẦN B • BÀI 15/15", FOOTER, sn, tot,
        q_lines=[
            "Cho $\\Delta ABC$ nhọn nội tiếp $(O; R)$, hai đường cao $BE, CF$ cắt nhau tại $H$.",
            "a) Chứng minh $B, F, E, C$ cùng thuộc một đường tròn và xác định tâm $I$.",
            "b) Chứng minh $EF < BC$.       c) Vẽ đường kính $AD$. Chứng minh $BHCD$ là hình bình hành.",
        ],
        sol_lines=[
            "a) $\\widehat{BFC} = \\widehat{BEC} = 90^\\circ \\Rightarrow B, F, E, C$ cùng thuộc đường tròn đường kính $BC$, tâm $I$ là trung điểm $BC$.",
            "b) Trong đường tròn $(I)$, $EF$ là dây không đi qua tâm, $BC$ là đường kính $\\Rightarrow EF < BC$.",
            ("c) $\\widehat{ABD} = \\widehat{ACD} = 90^\\circ \\Rightarrow BD \\perp AB$ và $CD \\perp AC$. Mà $CH \\perp AB, BH \\perp AC \\Rightarrow BH \\parallel CD$ và $CH \\parallel BD \\Rightarrow BHCD$ là hình bình hành.", GREEN, True),
        ], q_h=2.45, q_sz=22, sol_sz=20
    ))

    # --- SECTION C: ĐỀ MINH HỌA 1 ---
    reg(lambda sn, tot: add_section_slide(
        prs, "PHẦN C", "ĐỀ MINH HỌA 1", "12 câu Trắc nghiệm (3,0đ) + 5 bài Tự luận (7,0đ)",
        "Cấu trúc chuẩn đề kiểm tra Cuối Học kì I Toán 9!", sn, tot
    ))

    M1_MCQ = [
        (1, "**Câu 1:** Phương trình nào sau đây là phương trình bậc nhất hai ẩn?", ["A. $x^2 - 3y = 1$", "B. $4x + 5y = -2$", "C. $0x + 0y = 7$", "D. $2xy + y = 3$"], "B", "Dạng ax + by = c với a, b không đồng thời bằng 0."),
        (2, "**Câu 2:** Cặp số $(1;\\; -2)$ là nghiệm của hệ phương trình nào?", ["A. $x + y = -1;\\; 2x - y = 4$", "B. $3x + y = 5;\\; x - 2y = 5$", "C. $2x + y = 4;\\; x + 3y = -5$", "D. $x - y = -1;\\; 3x + 2y = -1$"], "A", "Thử (1; -2): 1 + (-2) = -1 và 2(1) - (-2) = 4."),
        (3, "**Câu 3:** Các nghiệm của phương trình tích $(2x - 4)(x + 3) = 0$ là:", ["A. $2$ và $3$", "B. $-2$ và $3$", "C. $2$ và $-3$", "D. $-2$ và $-3$"], "C", "2x - 4 = 0 => x = 2; x + 3 = 0 => x = -3."),
        (4, "**Câu 4:** Nếu $a < b$, khẳng định nào sau đây đúng?", ["A. $a + 4 > b + 4$", "B. $-3a < -3b$", "C. $6a < 6b$", "D. $2 - a < 2 - b$"], "C", "Nhân hai vế với số dương 6 giữ nguyên chiều."),
        (5, "**Câu 5:** Nghiệm của bất phương trình $-4x + 12 \\ge 0$ là:", ["A. $x \\ge 3$", "B. $x \\le 3$", "C. $x \\ge -3$", "D. $x \\le -3$"], "B", "-4x >= -12 => x <= 3."),
        (6, "**Câu 6:** Bất phương trình nào là bất phương trình bậc nhất một ẩn?", ["A. $0x - 5 > 0$", "B. $x + 2y \\le 4$", "C. $x^2 + 3x > 0$", "D. $7 - 2x < 0$"], "D", "7 - 2x < 0 có a = -2 khác 0."),
        (7, "**Câu 7:** Căn bậc hai số học của $81$ là:", ["A. $9$", "B. $-9$", "C. $9$ và $-9$", "D. $81$"], "A", "Căn bậc hai số học là số không âm: 9."),
        (8, "**Câu 8:** Giá trị của biểu thức $\\sqrt[3]{-125}$ là:", ["A. $5$", "B. $-5$", "C. $25$", "D. $-25$"], "B", "(-5)^3 = -125."),
        (9, "**Câu 9:** Điều kiện xác định của căn thức $\\sqrt{4x - 8}$ là:", ["A. $x > 2$", "B. $x < 2$", "C. $x \\le 2$", "D. $x \\ge 2$"], "D", "4x - 8 >= 0 => x >= 2."),
        (10, "**Câu 10:** Cho $\\Delta MNP$ vuông tại $M$. Tỉ số $\\cos P$ bằng:", ["A. $\\frac{MN}{NP}$", "B. $\\frac{MP}{NP}$", "C. $\\frac{MN}{MP}$", "D. $\\frac{MP}{MN}$"], "B", "cos P = kề / huyền = MP / NP."),
        (11, "**Câu 11:** Cho đường tròn $(O; 5\\text{ cm})$ và dây $AB$. Khẳng định nào đúng?", ["A. $AB \\le 5\\text{ cm}$", "B. $AB \\le 10\\text{ cm}$", "C. $AB = 10\\text{ cm}$", "D. $AB < 5\\text{ cm}$"], "B", "Dây cung luôn <= đường kính 2R = 10 cm."),
        (12, "**Câu 12:** Hai đường tròn $(O; 6\\text{ cm})$ và $(O'; 2\\text{ cm})$ có $OO' = 4\\text{ cm}$. Vị trí tương đối là:", ["A. Cắt nhau", "B. Tiếp xúc ngoài", "C. Tiếp xúc trong", "D. Không giao nhau"], "C", "OO' = 4 = 6 - 2 = R - R' -> tiếp xúc trong."),
    ]
    for qn, qt, opts, ans, exp in M1_MCQ:
        reg(lambda sn, tot, qn=qn, qt=qt, opts=opts, ans=ans, exp=exp:
            add_mcq_slide(prs, f"ĐỀ MINH HỌA 1 — CÂU {qn}", f"ĐỀ MH1 • TN {qn}/12", FOOTER, sn, tot, qt, opts, ans, exp))

    # Đề MH1 Tự luận
    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ MH1 — BÀI 1 (1 & 2)", "ĐỀ MH1 • BÀI 1/5", FOOTER, sn, tot,
        q_lines=[
            "1) Tính: $A = \\sqrt{50} + 3\\sqrt{18} - 2\\sqrt{32}$.",
            "2) Rút gọn: $B = \\left(\\frac{1}{\\sqrt{x} - 2} - \\frac{1}{\\sqrt{x} + 2}\\right) \\cdot \\frac{\\sqrt{x} + 2}{4}$ ($x \\ge 0,\\; x \\neq 4$).",
        ],
        sol_lines=[
            "1) $A = 5\\sqrt{2} + 9\\sqrt{2} - 8\\sqrt{2} = 6\\sqrt{2}$.",
            "2) $B = \\frac{(\\sqrt{x} + 2) - (\\sqrt{x} - 2)}{(\\sqrt{x} - 2)(\\sqrt{x} + 2)} \\cdot \\frac{\\sqrt{x} + 2}{4} = \\frac{4}{(\\sqrt{x} - 2)(\\sqrt{x} + 2)} \\cdot \\frac{\\sqrt{x} + 2}{4} = \\frac{1}{\\sqrt{x} - 2}$.",
        ], q_h=2.15, q_sz=24, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ MH1 — BÀI 1 (3) & BÀI 2", "ĐỀ MH1 • BÀI 1–2", FOOTER, sn, tot,
        q_lines=[
            "1.3a) $(3x - 6)(2x + 5) = 0$       1.3b) $2x + 3y = 12$ và $4x - y = 3$.",
            "2a) Bán $60\\text{ kg}$ cam ($30\\,000\\text{ đ/kg}$) và xoài ($45\\,000\\text{ đ/kg}$) thu $2\\,100\\,000$ đ. Tính mỗi loại.",
            "2b) Giải bất phương trình: $\\frac{3x - 1}{2} - \\frac{x + 2}{3} > 1$.",
        ],
        sol_lines=[
            "• 1.3a) $x = 2$ hoặc $x = -\\frac{5}{2}$.       • 1.3b) $x = \\frac{3}{2},\\; y = 3$ (nhân PT2 với 3 cộng PT1: $14x = 21$).",
            "• 2a) $x + y = 60$ và $30x + 45y = 2100 \\Rightarrow x = 40\\text{ kg}$ cam, $y = 20\\text{ kg}$ xoài.",
            ("• 2b) Nhân $6$: $3(3x - 1) - 2(x + 2) > 6 \\Rightarrow 7x > 13 \\Rightarrow x > \\frac{13}{7}$.", GREEN, True),
        ], q_h=2.55, q_sz=22, sol_sz=22
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ MH1 — BÀI 3 (HÌNH HỌC)", "ĐỀ MH1 • BÀI 3/5", FOOTER, sn, tot,
        q_lines=[
            "Từ $A$ ngoài $(O; R)$ kẻ tiếp tuyến $AB, AC$; $H = OA \\cap BC$; đường kính $BD$.",
            "a) Chứng minh $A, B, O, C$ cùng thuộc 1 đường tròn.    b) $OA \\perp BC$ tại $H$ và $OH \\cdot OA = R^2$.",
            "c) Chứng minh $CD \\parallel OA$ và tính độ dài cung nhỏ $CD$ biết $\\widehat{AOB} = 60^\\circ$.",
        ],
        sol_lines=[
            "a) $\\widehat{ABO} = \\widehat{ACO} = 90^\\circ \\Rightarrow A, B, O, C$ cùng thuộc đường tròn đường kính $OA$.",
            "b) $OA$ là trung trực $BC \\Rightarrow OA \\perp BC$. $\\Delta OBA$ vuông tại $B$, đường cao $BH \\Rightarrow OH \\cdot OA = OB^2 = R^2$.",
            ("c) $CD \\perp BC$ và $OA \\perp BC \\Rightarrow CD \\parallel OA$. $\\widehat{BOC} = 120^\\circ \\Rightarrow \\widehat{COD} = 60^\\circ \\Rightarrow l_{\\wideparen{CD}} = \\frac{60}{180}\\pi R = \\frac{\\pi R}{3}$.", GREEN, True),
        ], q_h=2.50, q_sz=22, sol_sz=20
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ MH1 — BÀI 4 & BÀI 5", "ĐỀ MH1 • BÀI 4–5", FOOTER, sn, tot,
        q_lines=[
            "Bài 4: Hải đăng $AB = 45\\text{ m}$, góc nâng $\\widehat{ACB} = 28^\\circ$. Tính $CB$ (làm tròn mét).",
            "Bài 5: Sân chơi hình vành khuyên $R = 10\\text{ m}$, $r = 6\\text{ m}$. Tính diện tích ($\\pi \\approx 3{,}14$).",
        ],
        sol_lines=[
            "• Bài 4: Trong $\\Delta ABC$ vuông tại $B$: $CB = \\frac{AB}{\\tan 28^\\circ} = \\frac{45}{\\tan 28^\\circ} \\approx 85\\;(\\text{m})$.",
            ("• Bài 5: $S = \\pi(R^2 - r^2) = 3{,}14 \\cdot (10^2 - 6^2) = 3{,}14 \\cdot 64 = 200{,}96\\;(\\text{m}^2)$.", GREEN, True),
        ], q_h=2.35, q_sz=23, sol_sz=23, img_path=img('image6.png'), img_side='right'
    ))

    # --- SECTION D: ĐỀ MINH HỌA 2 ---
    reg(lambda sn, tot: add_section_slide(
        prs, "PHẦN D", "ĐỀ MINH HỌA 2", "12 câu Trắc nghiệm (3,0đ) + 4 bài Tự luận (7,0đ)",
        "Tổng ôn luyện đề chuẩn bị tự tin cho kì kiểm tra Cuối Học kì I!", sn, tot
    ))

    M2_MCQ = [
        (1, "**Câu 1:** Phương trình nào sau đây là phương trình bậc nhất hai ẩn?", ["A. $0x - 4y = 8$", "B. $x^2 + y^2 = 1$", "C. $0x + 0y = 0$", "D. $\\frac{1}{x} + y = 2$"], "A", "a = 0, b = -4 khác 0 nên là PT bậc nhất hai ẩn."),
        (2, "**Câu 2:** Cặp số $(3;\\; -1)$ là nghiệm của hệ phương trình nào?", ["A. $x + y = 2;\\; 2x + y = 5$", "B. $x - 2y = 1;\\; 3x + 2y = 7$", "C. $2x - y = 5;\\; x + 3y = 1$", "D. $x + 2y = 1;\\; 3x - y = 8$"], "A", "Thử (3; -1): 3 + (-1) = 2 và 2(3) + (-1) = 5."),
        (3, "**Câu 3:** Các nghiệm của phương trình tích $x(3x - 9) = 0$ là:", ["A. $3$", "B. $0$ và $3$", "C. $0$ và $-3$", "D. $0$ và $9$"], "B", "x = 0 hoặc 3x - 9 = 0 => x = 3."),
        (4, "**Câu 4:** Cho $x < y$, bất đẳng thức nào sau đây **sai**?", ["A. $x + 7 < y + 7$", "B. $-5x > -5y$", "C. $3x - 2 < 3y - 2$", "D. $-2x + 1 < -2y + 1$"], "D", "Nhân -2 phải đổi chiều thành -2x + 1 > -2y + 1."),
        (5, "**Câu 5:** Nghiệm của bất phương trình $-5x + 15 < 0$ là:", ["A. $x < 3$", "B. $x > 3$", "C. $x > -3$", "D. $x < -3$"], "B", "-5x < -15 => x > 3."),
        (6, "**Câu 6:** Căn bậc hai số học của $144$ là:", ["A. $-12$", "B. $12$ và $-12$", "C. $12$", "D. $72$"], "C", "Căn bậc hai số học là 12."),
        (7, "**Câu 7:** Rút gọn biểu thức $\\sqrt{9a^2}$ với $a < 0$ ta được:", ["A. $3a$", "B. $-3a$", "C. $9a$", "D. $-9a$"], "B", "|3a| = -3a vì a < 0."),
        (8, "**Câu 8:** Giá trị của biểu thức $\\sqrt[3]{-27} + \\sqrt{25}$ là:", ["A. $2$", "B. $-2$", "C. $8$", "D. $-8$"], "A", "-3 + 5 = 2."),
        (9, "**Câu 9:** Biểu thức $\\sqrt{6 - 2x}$ xác định khi:", ["A. $x \\ge 3$", "B. $x > 3$", "C. $x \\le 3$", "D. $x < 3$"], "C", "6 - 2x >= 0 => x <= 3."),
        (10, "**Câu 10:** Cho $\\Delta ABC$ vuông tại $A$ có $AB = 6\\text{ cm}$, $AC = 8\\text{ cm}$. Khi đó $\\tan B$ bằng:", ["A. $\\frac{3}{4}$", "B. $\\frac{4}{3}$", "C. $\\frac{3}{5}$", "D. $\\frac{4}{5}$"], "B", "tan B = AC / AB = 8/6 = 4/3."),
        (11, "**Câu 11:** Diện tích hình quạt tròn bán kính $R = 6\\text{ cm}$, góc ở tâm $60^\\circ$ là:", ["A. $2\\pi\\text{ cm}^2$", "B. $4\\pi\\text{ cm}^2$", "C. $6\\pi\\text{ cm}^2$", "D. $12\\pi\\text{ cm}^2$"], "C", "(60/360) . pi . 36 = 6 pi."),
        (12, "**Câu 12:** Đường thẳng $a$ và $(O; 5\\text{ cm})$ cắt nhau khi khoảng cách $d$ thỏa mãn:", ["A. $d = 5\\text{ cm}$", "B. $d > 5\\text{ cm}$", "C. $d < 5\\text{ cm}$", "D. $d \\ge 5\\text{ cm}$"], "C", "Cắt nhau khi d < R = 5 cm."),
    ]
    for qn, qt, opts, ans, exp in M2_MCQ:
        reg(lambda sn, tot, qn=qn, qt=qt, opts=opts, ans=ans, exp=exp:
            add_mcq_slide(prs, f"ĐỀ MINH HỌA 2 — CÂU {qn}", f"ĐỀ MH2 • TN {qn}/12", FOOTER, sn, tot, qt, opts, ans, exp))

    # Đề MH2 Tự luận
    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ MH2 — BÀI 1 (1, 2, 3)", "ĐỀ MH2 • BÀI 1/4", FOOTER, sn, tot,
        q_lines=[
            "1) Tính: $A = \\sqrt{45} - 2\\sqrt{20} + \\frac{6}{\\sqrt{5}}$.",
            "2) Rút gọn: $B = \\left(\\frac{1}{\\sqrt{x} + 1} + \\frac{2}{x - 1}\\right) : \\frac{\\sqrt{x} + 2}{x - 1}$ ($x \\ge 0,\\; x \\neq 1$).",
            "3a) $x(x - 4) + 3(x - 4) = 0$;      3b) $4x + y = 7$ và $3x - 2y = 8$.",
        ],
        sol_lines=[
            "1) $A = 3\\sqrt{5} - 4\\sqrt{5} + \\frac{6\\sqrt{5}}{5} = \\frac{\\sqrt{5}}{5}$.",
            "2) $B = \\frac{\\sqrt{x} - 1 + 2}{x - 1} \\cdot \\frac{x - 1}{\\sqrt{x} + 2} = \\frac{\\sqrt{x} + 1}{\\sqrt{x} + 2}$.",
            ("3a) $(x - 4)(x + 3) = 0 \\Rightarrow x = 4$ hoặc $x = -3$.     3b) $(x;\\; y) = (2;\\; -1)$.", GREEN, True),
        ], q_h=2.55, q_sz=22, sol_sz=22
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ MH2 — BÀI 2 (THỰC TẾ)", "ĐỀ MH2 • BÀI 2/4", FOOTER, sn, tot,
        q_lines=[
            "a) Mảnh đất HCN chu vi $68\\text{ m}$. Tăng dài $3\\text{ m}$, giảm rộng $2\\text{ m}$ thì diện tích tăng $6\\text{ m}^2$. Tính kích thước ban đầu.",
            "b) Có $120\\,000$ đồng mua vở giá $9\\,500\\text{ đ/quyển}$. Mua được nhiều nhất bao nhiêu quyển?",
        ],
        sol_lines=[
            "a) $x + y = 34$ và $(x + 3)(y - 2) - xy = 6 \\Rightarrow -2x + 3y = 12$.",
            "    Giải hệ: $5y = 80 \\Rightarrow y = 16\\text{ m}$, $x = 18\\text{ m}$.",
            ("b) $9500x \\le 120000 \\Rightarrow x \\le 12{,}63 \\Rightarrow$ mua được nhiều nhất $12$ quyển vở.", GREEN, True),
        ], q_h=2.40, q_sz=23, sol_sz=23
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ MH2 — BÀI 3 (HÌNH HỌC)", "ĐỀ MH2 • BÀI 3/4", FOOTER, sn, tot,
        q_lines=[
            "Từ $M$ ngoài $(O; R)$ với $OM = 2R$, kẻ hai tiếp tuyến $MA, MB$ của $(O)$.",
            "a) Chứng minh $M, A, O, B$ cùng thuộc 1 đường tròn.",
            "b) Chứng minh $MO$ là trung trực $AB$ và tính $MA$.     c) Tính $\\widehat{AOB}$ và diện tích hình quạt $OAB$.",
        ],
        sol_lines=[
            "a) $\\widehat{MAO} = \\widehat{MBO} = 90^\\circ \\Rightarrow M, A, O, B$ cùng thuộc đường tròn đường kính $OM$.",
            "b) $MA = MB, OA = OB \\Rightarrow MO$ là trung trực $AB$. Pythagore: $MA = \\sqrt{(2R)^2 - R^2} = R\\sqrt{3}$.",
            ("c) $\\cos\\widehat{AOM} = \\frac{R}{2R} = \\frac{1}{2} \\Rightarrow \\widehat{AOM} = 60^\\circ \\Rightarrow \\widehat{AOB} = 120^\\circ$. $S_q = \\frac{120}{360}\\pi R^2 = \\frac{\\pi R^2}{3}$.", GREEN, True),
        ], q_h=2.50, q_sz=22, sol_sz=21
    ))

    reg(lambda sn, tot: add_essay_slide(
        prs, "ĐỀ MH2 — BÀI 4 (KHÚC SÔNG)", "ĐỀ MH2 • BÀI 4/4", FOOTER, sn, tot,
        q_lines=["Khúc sông rộng $AB = 150\\text{ m}$, thuyền đi từ $B$ đến $C$ tạo góc $\\widehat{ABC} = 32^\\circ$. Tính quãng đường $BC$ (làm tròn 1 chữ số thập phân)."],
        sol_lines=[
            "• Xét $\\Delta ABC$ vuông tại $A$:",
            "      $\\cos\\widehat{ABC} = \\frac{AB}{BC} \\Rightarrow BC = \\frac{AB}{\\cos 32^\\circ}$.",
            ("• Thay số: $BC = \\frac{150}{\\cos 32^\\circ} \\approx 176{,}9\\;(\\text{m})$.", GREEN, True),
        ], q_h=2.15, q_sz=24, sol_sz=24, img_path=img('image8.png'), img_side='right'
    ))

    tot = len(builders)
    for idx, fn in enumerate(builders, start=1):
        fn(idx, tot)

    prs.save(OUT_PPTX)
    print(f"SAVED TOAN 9 PPTX ({tot} slides):", OUT_PPTX)

if __name__ == '__main__':
    build()
