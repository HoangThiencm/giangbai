"""
Chuyển đổi Phieu_Toan9_Can_bac_hai_Phan_dang_bo_sung.docx (qua pandoc_raw.tex + thuộc tính XML gốc)
thành mã nguồn LaTeX (main.tex) bám sát 100% bố cục, màu sắc, bảng biểu, header và 662 công thức OMML gốc.
"""

import re
from pathlib import Path

RAW_TEX = Path("TROLYTHIEN/TEMP/30.11/pandoc_raw.tex")
OUT_DIR = Path("TROLYTHIEN/2_TAO_BAI_TAP/Ket_qua/30.11/Phieu_Toan9_Can_bac_hai_Phan_dang_bo_sung_LaTeX")
OUT_DIR.mkdir(parents=True, exist_ok=True)
OUT_TEX = OUT_DIR / "main.tex"

# Ký tự tiếng Việt có dấu để nhận diện chữ thật trong \text{...}
VIET_CHARS = re.compile(
    r"[àáạảãâầấậẩẫăằắặẳẵèéẹẻẽêềếệểễìíịỉĩòóọỏõôồốộổỗơờớợởỡùúụủũưừứựửữỳýỵỷỹđ"
    r"ÀÁẠẢÃÂẦẤẬẨẪĂẰẮẶẲẴÈÉẸẺẼÊỀẾỆỂỄÌÍỊỈĨÒÓỌỎÕÔỒỐỘỔỖƠỜỚỢỞỠÙÚỤỦŨƯỪỨỰỬỮỲÝỴỶỸĐ]"
)

UNICODE_MATH_MAP = {
    "≥": r" \ge ",
    "≤": r" \le ",
    "≠": r" \ne ",
    "≈": r" \approx ",
    "−": "-",
    "–": "-",
    "·": r" \cdot ",
    "×": r" \times ",
    "÷": r" \div ",
    "±": r" \pm ",
    "⇒": r" \Rightarrow ",
    "⇔": r" \Leftrightarrow ",
    "∞": r" \infty ",
    "π": r" \pi ",
    "°": r"^\circ ",
    "…": r"\dots ",
}


def clean_math_expr(expr: str) -> str:
    """Làm sạch các mảnh \\text{...} do Word <m:nor/> sinh ra trong công thức OMML."""

    def replace_text_cmd(m: re.Match) -> str:
        inner = m.group(1)
        # Nếu chứa chữ tiếng Việt có dấu hoặc từ dài >= 3 chữ cái thuần chữ (ví dụ 'với', 'hoặc', 'cm', 'kg') -> giữ \text{...}
        if VIET_CHARS.search(inner):
            return r"\text{" + inner + "}"
        if re.fullmatch(r"\s*[A-Za-z]{3,}\s*", inner):
            return r"\text{" + inner + "}"
        # Còn lại là ký hiệu/biến/số toán học bị bọc \text{}
        s = inner
        for k, v in UNICODE_MATH_MAP.items():
            s = s.replace(k, v)
        return s

    # Lặp vài lần để xử lý mọi \text{...} đơn giản không lồng ngoặc nhọn
    prev = None
    cur = expr
    while prev != cur:
        prev = cur
        cur = re.sub(r"\\text\{([^{}]*)\}", replace_text_cmd, cur)

    # Thay nốt các ký tự Unicode toán học còn sót ngoài \text{}
    for k, v in UNICODE_MATH_MAP.items():
        cur = cur.replace(k, v)

    # Chuẩn hóa khoảng trắng thừa
    cur = re.sub(r"\s{2,}", " ", cur).strip()
    # Chỉ chèn dấu cách sau lệnh toán khi ký tự kế tiếp là chữ số (tránh cắt \left, \geq, \neq)
    cur = re.sub(r"(\\(?:ge|le|ne|geq|neq|leq|approx|cdot|times|div|pm|Rightarrow|Leftrightarrow))([0-9])", r"\1 \2", cur)
    return cur


def clean_all_math(text: str) -> str:
    return re.sub(r"\\\((.*?)\\\)", lambda m: r"\(" + clean_math_expr(m.group(1)) + r"\)", text, flags=re.DOTALL)


def format_cell_content(cell_text: str) -> str:
    """Chuẩn hóa nội dung một ô bảng: tô màu tiêu đề Bài X. và giữ xuống dòng gọn gàng."""
    cell_text = cell_text.strip()
    # Tách theo đoạn (blank lines trong pandoc)
    paras = [p.strip() for p in re.split(r"\n\s*\n", cell_text) if p.strip()]
    out_paras = []
    for idx, p in enumerate(paras):
        # Tiêu đề Bài X.
        p = re.sub(r"^\\textbf\{(Bài\s+\d+\.?)\}", r"{\\color{ppTxt}\\textbf{\1}}", p)
        # Bỏ dấu xuống dòng cứng thừa bên trong đoạn
        p = re.sub(r"\s*\n\s*", " ", p)
        out_paras.append(p)
    # Nối các đoạn trong ô bằng \par\vspace{2.5pt} (dùng \newline hoặc \par trong p{...} column)
    return "\n\\par\\vspace{2.5pt}\n".join(out_paras)


def build():
    raw = RAW_TEX.read_text(encoding="utf-8")
    raw = clean_all_math(raw)

    # Tách các khối bằng longtable
    # Cấu trúc lặp: P_dang, P_pp, P_luuy, {\def\LTcaptype{none} ... \end{longtable} }
    table_pattern = re.compile(
        r"\{\\def\\LTcaptype\{none\}.*?\\end\{longtable\}\s*\}",
        flags=re.DOTALL,
    )

    body_parts = []
    pos = 0
    tbl_count = 0

    for m in table_pattern.finditer(raw):
        before = raw[pos:m.start()].strip()
        pos = m.end()

        # Xử lý các đoạn trước bảng (Dạng X, Phương pháp giải, Lưu ý)
        if before:
            blocks = [b.strip() for b in re.split(r"\n\s*\n", before) if b.strip()]
            for b in blocks:
                if b.startswith(r"\textbf{BÀI:"):
                    title_inner = re.sub(r"^\\textbf\{(.*)\}$", r"\1", b, flags=re.DOTALL)
                    body_parts.append(f"\\baibox{{{title_inner}}}\n")
                elif b.startswith(r"\textbf{Dạng "):
                    # Banner Dạng X
                    title_inner = re.sub(r"^\\textbf\{(.*)\}$", r"\1", b, flags=re.DOTALL)
                    body_parts.append(
                        f"\\dangbox{{{title_inner}}}\n"
                    )
                elif b.startswith(r"\textbf{Phương pháp giải.}"):
                    rest = b[len(r"\textbf{Phương pháp giải.}"):].strip()
                    body_parts.append(
                        f"\\ppbox{{{rest}}}\n"
                    )
                elif b.startswith(r"\textbf{Lưu ý.}"):
                    rest = b[len(r"\textbf{Lưu ý.}"):].strip()
                    body_parts.append(
                        f"\\luuybox{{{rest}}}\n"
                    )
                else:
                    body_parts.append(b + "\n\n")

        # Xử lý bảng longtable
        tbl_count += 1
        tbl_raw = m.group(0)
        # Lấy phần thân sau \endlastfoot đến \end{longtable}
        m_body = re.search(r"\\endlastfoot\s*(.*?)\\end\{longtable\}", tbl_raw, flags=re.DOTALL)
        if not m_body:
            continue
        rows_raw = m_body.group(1).strip()
        # Tách các hàng kết thúc bằng \\ (không nằm trong \text{} hay math — các hàng Pandoc kết thúc bằng " \\" ở cuối dòng)
        raw_rows = re.split(r"\\\\\s*(?:\n|$)", rows_raw)
        latex_rows = []
        for rr in raw_rows:
            rr = rr.strip()
            if not rr:
                continue
            # Tách 2 cột bằng " & " (chỉ có 2 cột, kiểm tra không có & trong math)
            parts = rr.split(" & ")
            if len(parts) == 2:
                c1 = format_cell_content(parts[0])
                c2 = format_cell_content(parts[1])
                latex_rows.append(f"{c1}\n&\n{c2} \\\\ \\hline")
            else:
                # Fallback nếu có & trong ô (hiếm)
                c1 = format_cell_content(parts[0])
                c2 = format_cell_content(" & ".join(parts[1:])) if len(parts) > 1 else ""
                latex_rows.append(f"{c1}\n&\n{c2} \\\\ \\hline")

        tbl_latex = (
            "\\begin{longtable}{|"
            ">{\\columncolor{colLeftBg}\\raggedright\\arraybackslash}p{\\colW}|"
            ">{\\columncolor{colRightBg}\\raggedright\\arraybackslash}p{\\colW}|}\n"
            "\\hline\n"
            "\\multicolumn{1}{|>{\\columncolor{colLeftHdr}\\centering\\arraybackslash}p{\\colW}|}{\\textcolor{white}{\\sffamily\\textbf{BÀI TẬP TẠI LỚP}}} &\n"
            "\\multicolumn{1}{|>{\\columncolor{colRightHdr}\\centering\\arraybackslash}p{\\colW}|}{\\textcolor{white}{\\sffamily\\textbf{BÀI TẬP TƯƠNG TỰ}}} \\\\ \\hline\n"
            "\\endfirsthead\n"
            "\\hline\n"
            "\\multicolumn{1}{|>{\\columncolor{colLeftHdr}\\centering\\arraybackslash}p{\\colW}|}{\\textcolor{white}{\\sffamily\\textbf{BÀI TẬP TẠI LỚP}}} &\n"
            "\\multicolumn{1}{|>{\\columncolor{colRightHdr}\\centering\\arraybackslash}p{\\colW}|}{\\textcolor{white}{\\sffamily\\textbf{BÀI TẬP TƯƠNG TỰ}}} \\\\ \\hline\n"
            "\\endhead\n"
            "\\endfoot\n"
            "\\endlastfoot\n"
            + "\n".join(latex_rows)
            + "\n\\end{longtable}\n"
        )
        body_parts.append(tbl_latex)

    # Phần còn lại sau bảng cuối (nếu có)
    tail = raw[pos:].strip()
    if tail:
        body_parts.append(tail + "\n")

    preamble = r"""\documentclass[11pt,a4paper]{article}

% Khổ giấy & lề bám sát file Word gốc (A4, T=1.5cm, B=1.4cm, L=1.5cm, R=1.5cm)
\usepackage[
  a4paper,
  top=1.5cm,
  bottom=1.4cm,
  left=1.5cm,
  right=1.5cm,
  headheight=26pt,
  headsep=10pt,
  includehead
]{geometry}

% Phông chữ chuyên khảo Toán LaTeX (TeX Gyre Pagella + Pagella Math, tiêu đề Segoe UI)
\usepackage{fontspec}
\setmainfont{texgyrepagella-regular.otf}[
  BoldFont = texgyrepagella-bold.otf,
  ItalicFont = texgyrepagella-italic.otf,
  BoldItalicFont = texgyrepagella-bolditalic.otf
]
\setsansfont{Segoe UI}

\usepackage{amsmath, amssymb}
\usepackage{unicode-math}
\setmathfont{texgyrepagella-math.otf}

% Màu sắc, bảng biểu và khung tiêu đề bám sát file Word gốc
\usepackage[table]{xcolor}
\usepackage{array}
\usepackage{longtable}
\usepackage{colortbl}
\usepackage{fancyhdr}
\usepackage{needspace}

\definecolor{hdrTeal}{HTML}{00A4C0}
\definecolor{dangTeal}{HTML}{009DB8}
\definecolor{ppBg}{HTML}{EAF7F6}
\definecolor{ppTxt}{HTML}{00878A}
\definecolor{luuyBg}{HTML}{FFF2F7}
\definecolor{luuyTxt}{HTML}{DF007A}
\definecolor{colLeftHdr}{HTML}{008E95}
\definecolor{colRightHdr}{HTML}{E50083}
\definecolor{colLeftBg}{HTML}{F5FBFC}
\definecolor{colRightBg}{HTML}{FFF8FB}
\definecolor{tblBorder}{HTML}{A7BBC6}

% Header lặp mọi trang giống file Word gốc (không có footer)
\pagestyle{fancy}
\fancyhf{}
\renewcommand{\headrulewidth}{0pt}
\renewcommand{\footrulewidth}{0pt}
\fancyhead[C]{%
  \colorbox{hdrTeal}{%
    \parbox{\dimexpr\textwidth-2\fboxsep\relax}{%
      \centering\vspace{2pt}\textcolor{white}{\sffamily\textbf{\fontsize{13.5}{16.5}\selectfont TOÁN 9 - THẦY THIÊN}}\vspace{2pt}%
    }%
  }%
}

% Cấu hình khoảng cách đoạn & bảng
\setlength{\parindent}{0pt}
\setlength{\parskip}{0pt}
\setlength{\LTpre}{4pt}
\setlength{\LTpost}{8pt}
\setlength{\tabcolsep}{5pt}
\renewcommand{\arraystretch}{1.28}
\arrayrulecolor{tblBorder}
\setlength{\arrayrulewidth}{0.5pt}

% Chiều rộng mỗi cột bảng 2 cột đều nhau khớp đúng \textwidth
\newlength{\colW}
\setlength{\colW}{\dimexpr0.5\textwidth - 2\tabcolsep - 1.5\arrayrulewidth\relax}

\definecolor{baiRed}{HTML}{FF0000}

% Macro cho tiêu đề Bài đầu trang 1
\newcommand{\baibox}[1]{%
  \noindent\colorbox{dangTeal}{%
    \parbox{\dimexpr\textwidth-2\fboxsep\relax}{%
      \centering\vspace{2pt}\textcolor{baiRed}{\sffamily\textbf{\fontsize{13.5}{16.5}\selectfont #1}}\vspace{2pt}%
    }%
  }\par\nopagebreak\vspace{2pt}%
}

% Macro cho 3 khung đầu mỗi Dạng
\newcommand{\dangbox}[1]{%
  \needspace{13\baselineskip}%
  \vspace{6pt}%
  \noindent\colorbox{dangTeal}{%
    \parbox{\dimexpr\textwidth-2\fboxsep\relax}{%
      \vspace{1.5pt}\textcolor{white}{\sffamily\textbf{\fontsize{11.5}{14}\selectfont #1}}\vspace{1.5pt}%
    }%
  }\par\nopagebreak\vspace{2pt}%
}

\newcommand{\ppbox}[1]{%
  \noindent\colorbox{ppBg}{%
    \parbox{\dimexpr\textwidth-2\fboxsep\relax}{%
      \vspace{1pt}\textcolor{ppTxt}{\textbf{Phương pháp giải.}} #1\vspace{1pt}%
    }%
  }\par\nopagebreak\vspace{2pt}%
}

\newcommand{\luuybox}[1]{%
  \noindent\colorbox{luuyBg}{%
    \parbox{\dimexpr\textwidth-2\fboxsep\relax}{%
      \vspace{1pt}\textcolor{luuyTxt}{\textbf{Lưu ý.}} #1\vspace{1pt}%
    }%
  }\par\nopagebreak\vspace{2pt}%
}

\begin{document}
"""

    full_tex = preamble + "\n".join(body_parts) + "\n\\end{document}\n"
    OUT_TEX.write_text(full_tex, encoding="utf-8")
    print(f"OK: Đã sinh {OUT_TEX} với {tbl_count} bảng.")


if __name__ == "__main__":
    build()
