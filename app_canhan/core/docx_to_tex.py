r"""Bộ chuyển trực tiếp Word (.docx) -> LaTeX (.tex) cục bộ giữ sát bản gốc (< 0.5s).

Bảo toàn tối đa cấu trúc gốc của tệp Word:
- Đọc lề trang thật (top/bottom/left/right mm) từ doc.sections[0].
- Đọc độ rộng cột bảng thật từ w:tblGrid/w:gridCol (hoặc w:tcW), quy đổi khớp vùng chữ thực cho mọi số cột.
- Đọc căn lề ngang từng ô/đoạn, đậm/nghiêng/gạch chân, chữ đỏ (#FF0000), khoảng trống ký tên (\vspace*{24mm}).
- Trích xuất hình ảnh nhúng (w:drawing -> images/...) kèm độ rộng thực (width=...\linewidth).
- Bảo toàn công thức toán OMML (m:oMath) sang cú pháp LaTeX ($...$).
- Dùng \newline bên trong ô bảng và \\ \hline chỉ ở cuối hàng bảng; không sinh macro rác.
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.table import Table
from docx.text.paragraph import Paragraph

W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"

_TWIPS_PER_MM = 56.692913
_EMU_PER_MM = 36000.0


def _escape_tex(text: str) -> str:
    s = text or ""
    s = s.replace("\\", "\\textbackslash{}")
    for ch, rep in (
        ("&", "\\&"),
        ("%", "\\%"),
        ("$", "\\$"),
        ("#", "\\#"),
        ("_", "\\_"),
        ("{", "\\{"),
        ("}", "\\}"),
        ("~", "\\textasciitilde{}"),
        ("^", "\\textasciicircum{}"),
    ):
        s = s.replace(ch, rep)
    for sym, rep in (
        ("≥", "$\\ge$"),
        ("≤", "$\\le$"),
        ("≠", "$\\ne$"),
        ("±", "$\\pm$"),
        ("×", "$\\times$"),
        ("÷", "$\\div$"),
        ("°", "$^\\circ$"),
    ):
        s = s.replace(sym, rep)
    return s


def _omml_to_latex(node) -> str:
    """Chuyển đổi đệ quy các cấu trúc phổ biến của Word OMML (m:oMath) sang LaTeX."""
    tag = node.tag.split("}")[-1] if isinstance(node.tag, str) else ""
    if tag == "t":
        txt = node.text or ""
        for sym, rep in (
            ("×", "\\times "),
            ("÷", "\\div "),
            ("±", "\\pm "),
            ("≤", "\\le "),
            ("≥", "\\ge "),
            ("≠", "\\ne "),
            ("∞", "\\infty "),
            ("π", "\\pi "),
            ("α", "\\alpha "),
            ("β", "\\beta "),
            ("Δ", "\\Delta "),
            ("⇒", "\\Rightarrow "),
            ("⇔", "\\Leftrightarrow "),
            ("°", "^\\circ"),
            ("·", "\\cdot "),
        ):
            txt = txt.replace(sym, rep)
        return txt
    if tag == "f":
        num = node.find(f"{{{M_NS}}}num")
        den = node.find(f"{{{M_NS}}}den")
        return f"\\frac{{{_omml_to_latex(num) if num is not None else ''}}}{{{_omml_to_latex(den) if den is not None else ''}}}"
    if tag == "sSup":
        e = node.find(f"{{{M_NS}}}e")
        sup = node.find(f"{{{M_NS}}}sup")
        return f"{{{_omml_to_latex(e) if e is not None else ''}}}^{{{_omml_to_latex(sup) if sup is not None else ''}}}"
    if tag == "sSub":
        e = node.find(f"{{{M_NS}}}e")
        sub = node.find(f"{{{M_NS}}}sub")
        return f"{{{_omml_to_latex(e) if e is not None else ''}}}_{{{_omml_to_latex(sub) if sub is not None else ''}}}"
    if tag == "sSubSup":
        e = node.find(f"{{{M_NS}}}e")
        sub = node.find(f"{{{M_NS}}}sub")
        sup = node.find(f"{{{M_NS}}}sup")
        return (
            f"{{{_omml_to_latex(e) if e is not None else ''}}}"
            f"_{{{_omml_to_latex(sub) if sub is not None else ''}}}"
            f"^{{{_omml_to_latex(sup) if sup is not None else ''}}}"
        )
    if tag == "rad":
        deg = node.find(f"{{{M_NS}}}deg")
        e = node.find(f"{{{M_NS}}}e")
        deg_txt = _omml_to_latex(deg).strip() if deg is not None else ""
        e_txt = _omml_to_latex(e) if e is not None else ""
        return f"\\sqrt[{deg_txt}]{{{e_txt}}}" if deg_txt else f"\\sqrt{{{e_txt}}}"
    if tag == "d":
        beg_el = node.find(f"{{{M_NS}}}dPr/{{{M_NS}}}begChr")
        end_el = node.find(f"{{{M_NS}}}dPr/{{{M_NS}}}endChr")
        beg = beg_el.get(f"{{{M_NS}}}val") if beg_el is not None else "("
        end = end_el.get(f"{{{M_NS}}}val") if end_el is not None else ")"
        inner = ",".join(_omml_to_latex(ch) for ch in node if ch.tag.endswith("}e"))
        lb = "\\{" if beg == "{" else (beg or "(")
        rb = "\\}" if end == "}" else (end or ")")
        return f"\\left{lb}{inner}\\right{rb}"
    return "".join(_omml_to_latex(ch) for ch in node)


def _is_red_run_el(r_el) -> bool:
    rPr = r_el.find(qn("w:rPr"))
    if rPr is None:
        return False
    col = rPr.find(qn("w:color"))
    if col is None:
        return False
    val = (col.get(qn("w:val")) or "").strip().upper()
    if len(val) == 6:
        try:
            r, g, b = int(val[0:2], 16), int(val[2:4], 16), int(val[4:6], 16)
            return r >= 160 and g <= 85 and b <= 85
        except ValueError:
            return False
    return False


def _run_flag(rPr, tag_name: str) -> bool:
    if rPr is None:
        return False
    el = rPr.find(qn(f"w:{tag_name}"))
    if el is None:
        return False
    val = (el.get(qn("w:val")) or "").lower()
    return val not in {"0", "false", "none"}


def _extract_images_from_run(r_el, doc: Document, img_dir: Path, img_counter: list[int], content_w_mm: float) -> list[str]:
    out: list[str] = []
    for drawing in r_el.findall(f".//{{{W_NS}}}drawing"):
        blip = drawing.find(f".//{{{A_NS}}}blip")
        if blip is None:
            continue
        rid = blip.get(f"{{{R_NS}}}embed")
        if not rid or rid not in doc.part.related_parts:
            continue
        part = doc.part.related_parts[rid]
        blob = getattr(part, "blob", None)
        if not blob:
            continue
        ext = Path(str(getattr(part, "partname", "img.png"))).suffix.lower() or ".png"
        if ext not in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".bmp"}:
            ext = ".png"
        img_counter[0] += 1
        fname = f"word_img_{img_counter[0]}{ext}"
        img_dir.mkdir(parents=True, exist_ok=True)
        (img_dir / fname).write_bytes(blob)

        # Tính chiều rộng thực từ wp:extent/@cx (EMU)
        width_frac = 0.48
        ext_el = drawing.find(f".//{{{WP_NS}}}extent")
        if ext_el is not None:
            try:
                cx_mm = int(ext_el.get("cx") or "0") / _EMU_PER_MM
                if cx_mm > 5:
                    width_frac = max(0.18, min(0.95, round(cx_mm / max(content_w_mm, 120.0), 2)))
            except ValueError:
                pass
        out.append(f"\\includegraphics[width={width_frac}\\linewidth]{{images/{fname}}}")
    return out


def _format_para_tex(
    para: Paragraph,
    doc: Document,
    img_dir: Path,
    img_counter: list[int],
    content_w_mm: float,
) -> str:
    """Chuyển toàn bộ đoạn Word (chữ + định dạng + màu đỏ + ảnh + công thức OMML) sang LaTeX sạch."""
    parts: list[str] = []
    for child in para._p:
        tag = child.tag.split("}")[-1] if isinstance(child.tag, str) else ""
        if tag == "oMath":
            math_tex = _omml_to_latex(child).strip()
            if math_tex:
                parts.append(f"${math_tex}$")
        elif tag == "oMathPara":
            for om in child.findall(f"{{{M_NS}}}oMath"):
                math_tex = _omml_to_latex(om).strip()
                if math_tex:
                    parts.append(f"$${math_tex}$$")
        elif tag == "r":
            imgs = _extract_images_from_run(child, doc, img_dir, img_counter, content_w_mm)
            if imgs:
                parts.extend(imgs)
            txt = "".join(t.text or "" for t in child.findall(qn("w:t")))
            if not txt:
                if child.find(qn("w:br")) is not None:
                    parts.append(" \\newline ")
                continue
            esc = _escape_tex(txt)
            if not esc.strip():
                parts.append(esc)
                continue
            rPr = child.find(qn("w:rPr"))
            lead = esc[: len(esc) - len(esc.lstrip())]
            trail = esc[len(esc.rstrip()) :]
            core = esc.strip()
            if _run_flag(rPr, "b"):
                core = f"\\textbf{{{core}}}"
            if _run_flag(rPr, "i"):
                core = f"\\textit{{{core}}}"
            if _run_flag(rPr, "u"):
                core = f"\\underline{{{core}}}"
            if _is_red_run_el(child):
                core = f"\\textcolor{{red}}{{{core}}}"
            parts.append(lead + core + trail)
    return "".join(parts).strip()


def _has_bottom_border(p_el) -> bool:
    pPr = p_el.find(qn("w:pPr"))
    if pPr is None:
        return False
    pBdr = pPr.find(qn("w:pBdr"))
    if pBdr is None:
        return False
    bot = pBdr.find(qn("w:bottom"))
    if bot is None:
        return False
    val = (bot.get(qn("w:val")) or "").lower()
    return val not in {"", "none", "nil"}


def _table_has_borders(tbl: Table) -> bool:
    tblPr = tbl._tbl.find(qn("w:tblPr"))
    if tblPr is not None:
        bdr = tblPr.find(qn("w:tblBorders"))
        if bdr is not None:
            for side in ("top", "bottom", "left", "right", "insideH", "insideV"):
                el = bdr.find(qn(f"w:{side}"))
                if el is not None and (el.get(qn("w:val")) or "").lower() not in {"", "none", "nil"}:
                    return True
    for row in tbl.rows[:2]:
        for cell in row.cells:
            tcPr = cell._tc.find(qn("w:tcPr"))
            if tcPr is None:
                continue
            tcBdr = tcPr.find(qn("w:tcBorders"))
            if tcBdr is None:
                continue
            for side in ("top", "bottom", "left", "right"):
                el = tcBdr.find(qn(f"w:{side}"))
                if el is not None and (el.get(qn("w:val")) or "").lower() not in {"", "none", "nil"}:
                    return True
    return False


def _read_table_col_widths_mm(tbl: Table, ncols: int, content_w_mm: float) -> list[int]:
    """Đọc độ rộng cột thật từ w:tblGrid/w:gridCol (fallback w:tcW) và quy đổi đúng tổng content_w_mm."""
    raw_mm: list[float] = []
    tblGrid = tbl._tbl.find(qn("w:tblGrid"))
    if tblGrid is not None:
        for gc in tblGrid.findall(qn("w:gridCol")):
            w_val = gc.get(qn("w:w"))
            if w_val and w_val.isdigit():
                raw_mm.append(int(w_val) / _TWIPS_PER_MM)
    if len(raw_mm) != ncols and tbl.rows:
        raw_mm = []
        seen_tcs: set[int] = set()
        for c in tbl.rows[0].cells:
            if id(c._tc) in seen_tcs:
                continue
            seen_tcs.add(id(c._tc))
            tcW = c._tc.find(f"{qn('w:tcPr')}/{qn('w:tcW')}")
            w_val = tcW.get(qn("w:w")) if tcW is not None else None
            if w_val and w_val.isdigit():
                raw_mm.append(int(w_val) / _TWIPS_PER_MM)
            else:
                raw_mm.append(content_w_mm / max(ncols, 1))
    if len(raw_mm) != ncols or sum(raw_mm) <= 10:
        base = round(content_w_mm / max(ncols, 1))
        return [base] * ncols
    total = sum(raw_mm)
    scaled = [max(10, round((w / total) * content_w_mm)) for w in raw_mm]
    diff = round(content_w_mm) - sum(scaled)
    if diff != 0 and scaled:
        widest = max(range(len(scaled)), key=lambda i: scaled[i])
        scaled[widest] = max(12, scaled[widest] + diff)
    return scaled


def _detect_col_alignments(tbl: Table, ncols: int) -> list[str]:
    """Đọc căn lề ngang thật của từng cột dựa vào các hàng dữ liệu trong Word."""
    aligns: list[str] = []
    sample_rows = tbl.rows[1:6] if len(tbl.rows) > 1 else tbl.rows[:1]
    for ci in range(ncols):
        votes = {"C": 0, "R": 0, "L": 0}
        for r in sample_rows:
            if ci >= len(r.cells):
                continue
            for p in r.cells[ci].paragraphs:
                if not p.text.strip():
                    continue
                if p.alignment == WD_ALIGN_PARAGRAPH.CENTER:
                    votes["C"] += 1
                elif p.alignment == WD_ALIGN_PARAGRAPH.RIGHT:
                    votes["R"] += 1
                else:
                    votes["L"] += 1
        if votes["C"] > votes["L"] and votes["C"] >= votes["R"]:
            aligns.append("C")
        elif votes["R"] > votes["L"] and votes["R"] > votes["C"]:
            aligns.append("R")
        else:
            aligns.append("L")
    return aligns


def _unique_row_cells(row) -> list:
    seen: set[int] = set()
    out = []
    for c in row.cells:
        cid = id(c._tc)
        if cid not in seen:
            seen.add(cid)
            out.append(c)
    return out


def _cell_tex(
    cell,
    doc: Document,
    img_dir: Path,
    img_counter: list[int],
    content_w_mm: float,
    preserve_sig_gap: bool = False,
) -> str:
    """Chuyển toàn bộ đoạn trong 1 ô bảng sang chuỗi LaTeX dùng \\newline (KHÔNG dùng \\\\ làm vỡ hàng bảng!)."""
    lines: list[str] = []
    blank_streak = 0
    for p in cell.paragraphs:
        t = _format_para_tex(p, doc, img_dir, img_counter, content_w_mm)
        if t:
            if preserve_sig_gap and blank_streak >= 2 and lines:
                gap_mm = min(30, max(20, blank_streak * 7))
                lines.append(f"\\vspace*{{{gap_mm}mm}}")
            blank_streak = 0
            lines.append(t)
        elif _has_bottom_border(p._p):
            blank_streak = 0
            lines.append("\\rule{32mm}{0.75pt}")
        else:
            blank_streak += 1
    out = ""
    for item in lines:
        if not out:
            out = item
        elif item.startswith("\\vspace*{") or out.endswith("}") and "\\vspace*{" in out[-15:]:
            out += " " + item
        else:
            out += " \\newline " + item
    return out


def _convert_table(
    tbl: Table,
    doc: Document,
    img_dir: Path,
    img_counter: list[int],
    content_w_mm: float,
) -> str:
    if not tbl.rows:
        return ""
    unique_rows = [_unique_row_cells(r) for r in tbl.rows]
    ncols = max((len(r) for r in unique_rows), default=0)
    if ncols == 0:
        return ""

    full_txt = " ".join(c.text for r in unique_rows for c in r)
    bordered = _table_has_borders(tbl)

    # 1. Bảng Quốc hiệu - Tiêu ngữ (2 cột không viền chuẩn NĐ 30)
    if not bordered and ncols == 2 and "CỘNG HÒA XÃ HỘI" in full_txt.upper():
        left_lines: list[str] = []
        right_lines: list[str] = []
        for r in unique_rows:
            if len(r) >= 1:
                for p in r[0].paragraphs:
                    t = _format_para_tex(p, doc, img_dir, img_counter, content_w_mm)
                    if t:
                        left_lines.append(t)
            if len(r) >= 2:
                for p in r[1].paragraphs:
                    t = _format_para_tex(p, doc, img_dir, img_counter, content_w_mm)
                    if t:
                        right_lines.append(t)
        l_top = left_lines[0] if len(left_lines) > 0 else ""
        l_mid = left_lines[1] if len(left_lines) > 1 else ""
        l_bot = " \\newline ".join(left_lines[2:]) if len(left_lines) > 2 else ""
        r_top = right_lines[0] if len(right_lines) > 0 else ""
        r_mid = right_lines[1] if len(right_lines) > 1 else ""
        r_bot = " \\newline ".join(right_lines[2:]) if len(right_lines) > 2 else ""
        w_l = round(content_w_mm * 0.42)
        w_r = round(content_w_mm) - w_l
        return (
            f"\\begin{{tabular}}{{@{{}}C{{{w_l}mm}}@{{}}C{{{w_r}mm}}@{{}}}}\n"
            f"{l_top} & {r_top} \\\\\n"
            f"{l_mid} & {r_mid} \\\\[-4pt]\n"
            "\\rule{18mm}{0.75pt} & \\rule{49mm}{0.75pt} \\\\[2pt]\n"
            f"{l_bot} & {r_bot}\n"
            "\\end{tabular}\n"
        )

    # 2. Bảng không viền khác (Nơi nhận | Hiệu trưởng, chữ ký...)
    if not bordered:
        is_noi_nhan = "nơi nhận" in full_txt.lower()
        widths = _read_table_col_widths_mm(tbl, ncols, content_w_mm)
        spec = "@{}" + "@{}".join(
            f"{'L' if i == 0 else 'C'}{{{widths[i]}mm}}" for i in range(ncols)
        ) + "@{}"
        if is_noi_nhan and ncols == 2:
            left_parts: list[str] = []
            right_parts: list[str] = []
            for r in unique_rows:
                if len(r) >= 1:
                    t = _cell_tex(r[0], doc, img_dir, img_counter, content_w_mm, preserve_sig_gap=False)
                    if t:
                        left_parts.append(t)
                if len(r) >= 2:
                    t = _cell_tex(r[1], doc, img_dir, img_counter, content_w_mm, preserve_sig_gap=True)
                    if t:
                        right_parts.append(t)
            l_all = " \\newline ".join(left_parts)
            r_all = " \\vspace*{24mm} ".join(right_parts) if len(right_parts) >= 2 and "\\vspace*" not in " ".join(right_parts) else " \\newline ".join(right_parts)
            return f"\\begin{{tabular}}{{{spec}}}\n{l_all} & {r_all}\n\\end{{tabular}}\n"

        rows_tex: list[str] = []
        for r in unique_rows:
            cells_tex = [
                _cell_tex(c, doc, img_dir, img_counter, content_w_mm, preserve_sig_gap=True)
                for c in r
            ]
            while len(cells_tex) < ncols:
                cells_tex.append("")
            if any(cells_tex):
                rows_tex.append(" & ".join(cells_tex))
        return f"\\begin{{tabular}}{{{spec}}}\n" + " \\\\\n".join(rows_tex) + "\n\\end{tabular}\n"

    # 3. Bảng dữ liệu có viền: đọc độ rộng cột & căn lề THẬT từ Word (mọi số cột!)
    widths = _read_table_col_widths_mm(tbl, ncols, content_w_mm)
    aligns = _detect_col_alignments(tbl, ncols)
    spec = "|" + "|".join(f"{aligns[i]}{{{widths[i]}mm}}" for i in range(ncols)) + "|"

    rows_tex = []
    for r_idx, r in enumerate(unique_rows):
        cells_tex = [
            _cell_tex(c, doc, img_dir, img_counter, content_w_mm, preserve_sig_gap=False)
            for c in r
        ]
        while len(cells_tex) < ncols:
            cells_tex.append("")
        rows_tex.append(" & ".join(cells_tex) + " \\\\ \\hline")

    header_row = rows_tex[0] if rows_tex else ""
    body_rows = rows_tex[1:] if len(rows_tex) > 1 else []
    return (
        f"\\begin{{longtable}}{{{spec}}}\n"
        "\\hline\n"
        f"{header_row}\n"
        "\\endfirsthead\n"
        "\\hline\n"
        f"{header_row}\n"
        "\\endhead\n"
        + "\n".join(body_rows)
        + "\n\\end{longtable}\n"
    )


def _read_margins_mm(doc: Document) -> tuple[int, int, int, int]:
    """Đọc lề trang thật (top, bottom, left, right) theo mm từ Word."""
    try:
        sec = doc.sections[0]
        top = max(10, min(40, round(sec.top_margin.mm))) if sec.top_margin else 20
        bot = max(10, min(40, round(sec.bottom_margin.mm))) if sec.bottom_margin else 20
        left = max(10, min(45, round(sec.left_margin.mm))) if sec.left_margin else 30
        right = max(10, min(40, round(sec.right_margin.mm))) if sec.right_margin else 15
        return top, bot, left, right
    except Exception:
        return 20, 20, 30, 15


def convert_docx_to_nd30_tex(docx_path: Path, output_tex: Path) -> Path:
    """Đọc trực tiếp .docx bằng python-docx và xuất .tex sạch, giữ sát bố cục bản gốc."""
    doc = Document(str(docx_path))
    top_mm, bot_mm, left_mm, right_mm = _read_margins_mm(doc)
    content_w_mm = max(120.0, 210.0 - left_mm - right_mm)
    img_dir = output_tex.parent / "images"
    img_counter = [0]

    preamble = (
        "% !TEX program = xelatex\n"
        "\\documentclass[13pt,a4paper]{article}\n"
        "\\usepackage[utf8]{inputenc}\n"
        "\\usepackage[vietnamese]{babel}\n"
        "\\usepackage{amsmath,amssymb,xcolor,array,longtable,graphicx}\n"
        f"\\usepackage[a4paper,top={top_mm}mm,bottom={bot_mm}mm,left={left_mm}mm,right={right_mm}mm]{{geometry}}\n"
        "\\newcolumntype{L}[1]{>{\\raggedright\\arraybackslash}p{#1}}\n"
        "\\newcolumntype{C}[1]{>{\\centering\\arraybackslash}p{#1}}\n"
        "\\newcolumntype{R}[1]{>{\\raggedleft\\arraybackslash}p{#1}}\n\n"
        "\\begin{document}\n"
    )

    body_blocks: list[str] = []
    for child in doc.element.body.iterchildren():
        tag = child.tag.split("}")[-1]
        if tag == "p":
            para = Paragraph(child, doc)
            txt = _format_para_tex(para, doc, img_dir, img_counter, content_w_mm)
            if not txt:
                if _has_bottom_border(child):
                    body_blocks.append("\\begin{center}\\rule{55mm}{0.75pt}\\end{center}")
                continue
            align = para.alignment
            if align == WD_ALIGN_PARAGRAPH.CENTER:
                body_blocks.append(f"\\begin{{center}}{txt}\\end{{center}}")
                if _has_bottom_border(child):
                    body_blocks.append("\\begin{center}\\rule{55mm}{0.75pt}\\end{center}")
            elif align == WD_ALIGN_PARAGRAPH.RIGHT:
                body_blocks.append(f"\\begin{{flushright}}{txt}\\end{{flushright}}")
            else:
                body_blocks.append(txt)
                if _has_bottom_border(child):
                    body_blocks.append("\\begin{center}\\rule{55mm}{0.75pt}\\end{center}")
        elif tag == "tbl":
            tbl = Table(child, doc)
            t_tex = _convert_table(tbl, doc, img_dir, img_counter, content_w_mm)
            if t_tex:
                body_blocks.append(t_tex)

    full_tex = preamble + "\n\n".join(body_blocks) + "\n\n\\end{document}\n"
    output_tex.parent.mkdir(parents=True, exist_ok=True)
    output_tex.write_text(full_tex, encoding="utf-8")
    return output_tex
