"""Bộ chuẩn hóa trực tiếp tệp LaTeX (.tex) theo thể thức Nghị định 30/2020/NĐ-CP.

Chạy 100% cục bộ bằng quy tắc xác định (< 0.05s):
- KHÔNG cắt xén, KHÔNG bịa thêm nội dung của người dùng.
- KHÔNG sinh macro XeLaTeX phức tạp gây lỗi hiển thị Preview/PDF.
- Chuẩn hóa: lề giấy NĐ 30 (20/20/30/15mm), dấu nháy kép cong “...”,
  làm sạch macro rác, chuẩn hóa khối Quốc hiệu – Tiêu ngữ, đường kẻ dưới
  tên loại văn bản, khối Nơi nhận – Chữ ký, và cảnh báo cơ quan cấp huyện cũ.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field


@dataclass
class Nd30Report:
    changes: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)


_DOC_TYPES = (
    "KẾ HOẠCH",
    "BÁO CÁO",
    "BIÊN BẢN",
    "TỜ TRÌNH",
    "QUYẾT ĐỊNH",
    "THÔNG BÁO",
    "CÔNG VĂN",
    "CHƯƠNG TRÌNH",
    "HƯỚNG DẪN",
    "ĐỀ ÁN",
)


def _smart_quotes_outside_commands(text: str) -> str:
    """Chuyển dấu nháy kép thẳng "..." thành “...” trong văn bản tiếng Việt, bỏ qua phần preamble/lệnh."""
    out: list[str] = []
    in_math = False
    open_q = True
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch == "\\" and i + 1 < n:
            out.append(ch)
            out.append(text[i + 1])
            i += 2
            continue
        if ch == "$":
            in_math = not in_math
            out.append(ch)
            i += 1
            continue
        if ch == '"' and not in_math:
            out.append("“" if open_q else "”")
            open_q = not open_q
            i += 1
            continue
        if ch == "\n":
            open_q = True
        out.append(ch)
        i += 1
    return "".join(out)


def _clean_junk_macros(body: str, report: Nd30Report) -> str:
    orig = body
    # Xóa các lệnh trang trí XeLaTeX không cần thiết gây rác dấu {} trên Preview
    body = re.sub(r"\\fontsize\{[^}]*\}\{[^}]*\}\\selectfont\s*", "", body)
    body = re.sub(r"\\(?:rowcolor|arrayrulecolor)\{[^}]*\}\s*", "", body)
    body = re.sub(r"\\(?:begingroup|endgroup)\b\s*", "", body)
    body = re.sub(r"\\(?:arraybackslash|raggedright|raggedleft|centering)\b\s*", "", body)
    body = re.sub(r"\\(?:renewcommand|setlength)\{\\(?:arraystretch|tabcolsep|parskip|parindent)\}\{[^}]*\}\s*", "", body)
    # Gỡ minipage bọc ngoài gây in chữ \beginminipage\textwidth
    body = re.sub(r"\\begin\{minipage\}(?:\[[^\]]*\])?\{[^}]*\}\s*", "", body)
    body = re.sub(r"\\end\{minipage\}\s*", "", body)
    # Gỡ \mbox{...}, \parbox{...}{...}, \multicolumn{1}{...}{...} (lặp 3 vòng cho trường hợp lồng nhau)
    for _ in range(3):
        body = re.sub(r"\\mbox\{([^{}]*)\}", r"\1", body)
        body = re.sub(r"\\parbox(?:\[[^\]]*\])?\{[^}]*\}\{([^{}]*)\}", r"\1", body)
        body = re.sub(r"\\multicolumn\{1\}\{[^}]*\}\{([^{}]*)\}", r"\1", body)
    # Giữ nguyên \newline để xuống dòng BÊN TRONG ô bảng (không đổi thành \\ làm vỡ hàng bảng!)
    body = re.sub(r"\\par\b\s*", r"\\newline ", body)
    # Tự động thoát dấu % sau chữ số (vd 100% -> 100\%) để LaTeX không hiểu nhầm là comment và cắt mất phần sau dòng!
    body = re.sub(r"(\d)\s*(?<!\\)%", r"\1\\%", body)
    if body != orig:
        report.changes.append("Đã dọn sạch các lệnh LaTeX thừa (\\mbox, \\minipage, \\arraybackslash, \\par) & thoát dấu %")
    return body


def _normalize_geometry(preamble: str, report: Nd30Report) -> str:
    nd30_geom = r"\usepackage[a4paper,top=20mm,bottom=20mm,left=30mm,right=15mm]{geometry}"
    if re.search(r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{geometry\}", preamble):
        new_p = re.sub(
            r"\\usepackage\s*(?:\[[^\]]*\])?\s*\{geometry\}",
            lambda _m: nd30_geom,
            preamble,
            count=1,
        )
        if new_p != preamble:
            report.changes.append("Đã đặt lề chuẩn NĐ 30 (Trên 20mm, Dưới 20mm, Trái 30mm, Phải 15mm)")
        return new_p
    report.changes.append("Đã bổ sung khai báo lề chuẩn NĐ 30 (20/20/30/15mm)")
    return preamble.rstrip() + "\n" + nd30_geom + "\n"


def _strip_tex_wrappers(s: str) -> str:
    t = s.strip()
    for _ in range(3):
        t = re.sub(r"^\\(?:textbf|textit|underline|MakeUppercase)\{([\s\S]*)\}$", r"\1", t).strip()
    return t


def _normalize_quoc_hieu_table(body: str, report: Nd30Report) -> str:
    """Chuẩn hóa bảng Quốc hiệu – Tiêu ngữ 2 cột không viền đúng chuẩn NĐ 30."""
    pat = re.compile(r"\\begin\{tabular\}\{([^}]*)\}([\s\S]*?)\\end\{tabular\}")

    def _fix_tbl(m: re.Match) -> str:
        spec, content = m.group(1), m.group(2)
        if "CỘNG HÒA XÃ HỘI" not in content.upper() or "|" in spec:
            return m.group(0)
        # Tách các dòng hiện tại theo \\ (kể cả \\[...])
        raw_rows = [r.strip() for r in re.split(r"\\\\(?:\[[^\]]*\])?", content) if r.strip()]
        left_items: list[str] = []
        right_items: list[str] = []
        for row in raw_rows:
            if "\\rule" in row:
                continue
            parts = re.split(r"(?<!\\)&", row)
            if len(parts) >= 2:
                l_txt = parts[0].strip()
                r_txt = parts[1].strip()
                if l_txt:
                    left_items.append(l_txt)
                if r_txt:
                    right_items.append(r_txt)
        if len(left_items) < 2 or len(right_items) < 2:
            return m.group(0)

        l1 = _strip_tex_wrappers(left_items[0]).upper()
        l2 = f"\\textbf{{{_strip_tex_wrappers(left_items[1]).upper()}}}"
        l_rest = " \\\\ ".join(left_items[2:]) if len(left_items) > 2 else ""

        r1 = "\\textbf{CỘNG HÒA XÃ HỘI CHỦ NGHĨA VIỆT NAM}"
        r2 = "\\textbf{Độc lập - Tự do - Hạnh phúc}"
        r_rest = ""
        if len(right_items) > 2:
            r_raw = _strip_tex_wrappers(" ".join(right_items[2:]))
            r_rest = f"\\textit{{{r_raw}}}" if r_raw else ""

        lines = [
            r"\begin{tabular}{@{}C{70mm}@{}C{95mm}@{}}",
            f"{l1} & {r1} \\\\",
            f"{l2} & {r2} \\\\[-4pt]",
            r"\rule{18mm}{0.75pt} & \rule{49mm}{0.75pt} \\[2pt]",
        ]
        if l_rest or r_rest:
            lines.append(f"{l_rest} & {r_rest}")
        lines.append(r"\end{tabular}")
        report.changes.append("Đã chuẩn hóa khối Quốc hiệu – Tiêu ngữ & đường kẻ dưới (18mm / 49mm)")
        return "\n".join(lines)

    return pat.sub(_fix_tbl, body, count=1)


def _normalize_noi_nhan_table(body: str, report: Nd30Report) -> str:
    """Chuẩn hóa khối Nơi nhận & Chữ ký cuối văn bản (2 cột không viền, bám sát mép trên, đủ khoảng ký tên)."""
    pat = re.compile(r"\\begin\{tabular\}\{([^}]*)\}([\s\S]*?)\\end\{tabular\}")

    def _fix_tbl(m: re.Match) -> str:
        spec, content = m.group(1), m.group(2)
        if "nơi nhận" not in content.lower() or "|" in spec:
            return m.group(0)
        fixed = re.sub(
            r"\{?\s*(\\textit\{)?(\\textbf\{)?Nơi nhận:?\s*(\})?(\})?\s*\}?",
            r"\\textbf{\\textit{Nơi nhận:}}",
            content,
            count=1,
            flags=re.IGNORECASE,
        )
        # Đảm bảo giữa chức danh (HIỆU TRƯỞNG / TỔ TRƯỞNG...) và tên người ký có khoảng trống ký tên ~24mm (KHÔNG dùng \\ làm nhảy hàng bảng!)
        fixed = re.sub(
            r"(\\textbf\{(?:HIỆU TRƯỞNG|PHÓ HIỆU TRƯỞNG|TỔ TRƯỞNG|NGƯỜI LẬP|TM\.[^}]*)\})\s*(?:\\\\(?:\[[^\]]*\])?|\\newline|\\vspace\*?\{[^}]*\})*\s*(\\textbf\{)",
            r"\1 \\vspace*{24mm} \2",
            fixed,
        )
        # Bên trong 2 cột của bảng Nơi nhận (1 hàng duy nhất), đổi mọi \\ nội bộ thành \newline để không cắt cột trái/phải thành nhiều hàng!
        parts = re.split(r"(?<!\\)&", fixed, maxsplit=1)
        if len(parts) == 2:
            left_col = re.sub(r"\\\\(?:\[[^\]]*\])?", r"\\newline ", parts[0]).strip()
            right_col = re.sub(r"\\\\(?:\[[^\]]*\])?", r"\\newline ", parts[1]).strip()
            fixed = f"{left_col} & {right_col}"
        new_spec = "@{}L{90mm}@{}C{75mm}@{}"
        if new_spec != spec or fixed != content:
            report.changes.append("Đã chuẩn hóa khối Nơi nhận & Chữ ký cuối văn bản (đủ khoảng ký tên 24mm)")
        return f"\\begin{{tabular}}{{{new_spec}}}\n{fixed.strip()}\n\\end{{tabular}}"

    return pat.sub(_fix_tbl, body)


def _normalize_title_rule(body: str, report: Nd30Report) -> str:
    """Đảm bảo dưới Tên loại + Trích yếu trong \\begin{center}...\\end{center} có đúng 1 đường kẻ 55mm."""
    pat = re.compile(r"\\begin\{center\}([\s\S]*?)\\end\{center\}")

    def _fix_center(m: re.Match) -> str:
        inner = m.group(1)
        upper = inner.upper()
        if any(dt in upper for dt in _DOC_TYPES):
            if "\\rule" not in inner:
                report.changes.append("Đã bổ sung đường kẻ ngang (55mm) dưới Tên loại & Trích yếu")
                return "\\begin{center}\n" + inner.strip() + "\n\\\\[2pt]\n\\rule{55mm}{0.75pt}\n\\end{center}"
        return m.group(0)

    return pat.sub(_fix_center, body, count=1)


def _check_old_district_terms(body: str, report: Nd30Report) -> None:
    patterns = [
        (r"\bUBND\s+huyện\b", "UBND huyện"),
        (r"\bPhòng\s+GD\s*&\s*ĐT\b", "Phòng GD&ĐT"),
        (r"\bPhòng\s+Giáo\s+dục\s+và\s+Đào\s+tạo\b", "Phòng Giáo dục và Đào tạo"),
        (r"\bHuyện\s+ủy\b", "Huyện ủy"),
    ]
    found = [lbl for rx, lbl in patterns if re.search(rx, body, flags=re.IGNORECASE)]
    if found:
        report.warnings.append(
            "Phát hiện cụm từ cấp huyện cũ chưa rà soát (chính quyền 2 cấp): " + ", ".join(found)
        )


def normalize_tex_nd30(tex: str) -> tuple[str, Nd30Report]:
    """Chuẩn hóa nội dung tệp .tex theo NĐ 30/2020/NĐ-CP (hỗ trợ cả Văn bản hành chính & Đề thi ex_test)."""
    report = Nd30Report()
    src = (tex or "").replace("\r\n", "\n")
    is_exam = "ex_test" in src or "\\begin{ex}" in src or "\\begin{bt}" in src

    if "\\begin{document}" in src:
        idx = src.index("\\begin{document}")
        preamble = src[:idx]
        rest = src[idx:]
    else:
        preamble = (
            "\\documentclass[13pt,a4paper]{article}\n"
            "\\usepackage[utf8]{inputenc}\n"
            "\\usepackage[vietnamese]{babel}\n"
            "\\usepackage{amsmath,amssymb,array,longtable,xcolor,graphicx}\n"
            "\\newcolumntype{C}[1]{>{\\centering\\arraybackslash}p{#1}}\n"
            "\\newcolumntype{L}[1]{>{\\raggedright\\arraybackslash}p{#1}}\n"
        )
        rest = "\\begin{document}\n\n" + src.strip() + "\n\n\\end{document}\n"

    if not is_exam:
        preamble = _normalize_geometry(preamble, report)

    if "\\end{document}" in rest:
        end_idx = rest.rindex("\\end{document}")
        body = rest[len("\\begin{document}") : end_idx]
        tail = rest[end_idx:]
    else:
        body = rest[len("\\begin{document}") :]
        tail = "\n\\end{document}\n"

    body = _clean_junk_macros(body, report)
    if not is_exam:
        body = _normalize_quoc_hieu_table(body, report)
        body = _normalize_title_rule(body, report)
        body = _normalize_noi_nhan_table(body, report)

    quoted = _smart_quotes_outside_commands(body)
    if quoted != body:
        body = quoted
        report.changes.append("Đã chuyển dấu nháy kép thẳng sang dấu nháy kép cong (“...”) chuẩn NĐ 30")

    _check_old_district_terms(body, report)

    if not report.changes:
        report.changes.append("Tệp đã đúng thể thức cơ bản theo Nghị định 30/2020/NĐ-CP")

    new_tex = preamble.rstrip() + "\n\n\\begin{document}\n" + body.strip() + "\n" + tail.lstrip()
    return new_tex, report
