"""Bộ chuyển ngược LaTeX (.tex) -> Microsoft Word (.docx) chuẩn NĐ 30 / Đề thi Toán THCS.

- Hỗ trợ cả Văn bản hành chính (bảng không viền Quốc hiệu / Nơi nhận, bảng dữ liệu longtable, chữ đỏ #FF0000, ảnh)
  lẫn Đề thi Toán gói ex_test (\\begin{ex}...\\choice, \\begin{bt}, đáp án cuối file).
- Tái sử dụng de_cuong_docx_helper.latex_to_omml (nếu có) để dựng 100% Word Equation gốc (OMML) cho công thức Toán.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Mm, Pt, RGBColor

from core.config import REPO_ROOT


def _load_omml_helper():
    eng_dir = REPO_ROOT / "TROLYTHIEN" / "engine"
    if eng_dir.is_dir() and str(eng_dir) not in sys.path:
        sys.path.insert(0, str(eng_dir))
    try:
        from de_cuong_docx_helper import latex_to_omml  # type: ignore

        return latex_to_omml
    except Exception:
        return None


_LATEX_TO_OMML = _load_omml_helper()


def _parse_geometry_mm(tex: str) -> tuple[float, float, float, float]:
    is_exam = "ex_test" in tex or "\\begin{ex}" in tex
    top, bot, left, right = (15.0, 15.0, 16.0, 15.0) if is_exam else (20.0, 20.0, 30.0, 15.0)
    m = re.search(r"\\usepackage\s*\[([^\]]+)\]\s*\{geometry\}", tex)
    if m:
        opts = m.group(1)
        for key, default in (("top", top), ("bottom", bot), ("left", left), ("right", right)):
            km = re.search(rf"\b{key}\s*=\s*([0-9.]+)\s*(mm|cm)\b", opts, flags=re.IGNORECASE)
            if km:
                val = float(km.group(1)) * (10.0 if km.group(2).lower() == "cm" else 1.0)
                if key == "top":
                    top = val
                elif key == "bottom":
                    bot = val
                elif key == "left":
                    left = val
                elif key == "right":
                    right = val
    return top, bot, left, right


def _set_table_borders(tbl, visible: bool) -> None:
    tblPr = tbl._tbl.tblPr
    val = "single" if visible else "none"
    sz = "4" if visible else "0"
    bdr = parse_xml(
        f'<w:tblBorders {nsdecls("w")}>'
        f'<w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="333333"/>'
        f'<w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="333333"/>'
        f'<w:left w:val="{val}" w:sz="{sz}" w:space="0" w:color="333333"/>'
        f'<w:right w:val="{val}" w:sz="{sz}" w:space="0" w:color="333333"/>'
        f'<w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="333333"/>'
        f'<w:insideV w:val="{val}" w:sz="{sz}" w:space="0" w:color="333333"/>'
        "</w:tblBorders>"
    )
    old = tblPr.find(qn("w:tblBorders"))
    if old is not None:
        tblPr.remove(old)
    tblPr.append(bdr)


def _shade_cell(cell, hex_color: str) -> None:
    tcPr = cell._tc.get_or_add_tcPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    tcPr.append(shd)


def _unescape_tex(s: str) -> str:
    s = s.replace("\\%", "%").replace("\\&", "&").replace("\\_", "_").replace("\\#", "#").replace("\\$", "$")
    s = s.replace("---", "—").replace("--", "–")
    return s


def _append_rich_runs(
    para,
    tex_seg: str,
    base_dir: Path,
    bold: bool = False,
    italic: bool = False,
    underline: bool = False,
    red: bool = False,
    font_pt: float = 13.0,
) -> None:
    """Chèn văn bản, định dạng lồng nhau, ảnh và công thức toán OMML vào paragraph Word."""
    s = tex_seg or ""
    pos = 0
    n = len(s)

    def _add_plain(txt: str) -> None:
        clean = _unescape_tex(txt)
        if not clean:
            return
        run = para.add_run(clean)
        run.font.name = "Times New Roman"
        run.font.size = Pt(font_pt)
        run.bold = bold
        run.italic = italic
        run.underline = underline
        if red:
            run.font.color.rgb = RGBColor(0xDC, 0x26, 0x26)

    while pos < n:
        # 1. Công thức toán $...$ hoặc $$...$$
        if s[pos] == "$" and (pos == 0 or s[pos - 1] != "\\"):
            is_disp = pos + 1 < n and s[pos + 1] == "$"
            delim_len = 2 if is_disp else 1
            end = s.find("$$" if is_disp else "$", pos + delim_len)
            if end > pos:
                math_raw = s[pos + delim_len : end].strip()
                if math_raw and _LATEX_TO_OMML is not None:
                    try:
                        omml_el = _LATEX_TO_OMML(math_raw)
                        if omml_el is not None:
                            para._p.append(omml_el)
                            pos = end + delim_len
                            continue
                    except Exception:
                        pass
                _add_plain(math_raw)
                pos = end + delim_len
                continue

        # 2. Lệnh định dạng \textbf{}, \textit{}, \underline{}, \textcolor{red}{}, \includegraphics[]{}, \rule{}{}
        if s[pos] == "\\":
            m_cmd = re.match(
                r"\\(textbf|textit|underline|textcolor|includegraphics|rule|newline|vspace\*?|hspace\*?)\b",
                s[pos:],
            )
            if m_cmd:
                cmd = m_cmd.group(1)
                after = pos + len(m_cmd.group(0))
                if cmd == "newline":
                    para.add_run().add_break()
                    pos = after
                    continue
                if cmd.startswith(("vspace", "hspace")):
                    arg_m = re.match(r"\s*\{([^}]*)\}", s[after:])
                    if arg_m:
                        if cmd.startswith("vspace") and "mm" in arg_m.group(1):
                            try:
                                mm_v = float(re.sub(r"[^0-9.]", "", arg_m.group(1)) or "0")
                                if mm_v >= 10:
                                    for _ in range(max(2, int(mm_v // 7))):
                                        para.add_run().add_break()
                            except ValueError:
                                pass
                        pos = after + len(arg_m.group(0))
                        continue
                if cmd == "rule":
                    arg_m = re.match(r"\s*\{([^}]*)\}\s*\{([^}]*)\}", s[after:])
                    if arg_m:
                        run = para.add_run("────────────")
                        run.font.name = "Times New Roman"
                        run.font.size = Pt(10)
                        pos = after + len(arg_m.group(0))
                        continue
                if cmd == "includegraphics":
                    arg_m = re.match(r"(?:\[([^\]]*)\])?\s*\{([^}]+)\}", s[after:])
                    if arg_m:
                        rel_img = arg_m.group(2).strip()
                        cand = base_dir / rel_img
                        if not cand.is_file():
                            cand = base_dir / "images" / Path(rel_img).name
                        if cand.is_file():
                            w_frac = 0.45
                            wm = re.search(r"width\s*=\s*([0-9.]+)", arg_m.group(1) or "")
                            if wm:
                                w_frac = max(0.2, min(0.95, float(wm.group(1))))
                            para.add_run().add_picture(str(cand), width=Mm(165.0 * w_frac))
                        pos = after + len(arg_m.group(0))
                        continue
                if cmd == "textcolor":
                    arg_m = re.match(r"\s*\{([^}]*)\}\s*\{", s[after:])
                    if arg_m:
                        col_name = arg_m.group(1).lower()
                        brace_start = after + len(arg_m.group(0)) - 1
                        inner, next_pos = _extract_balanced_brace(s, brace_start)
                        _append_rich_runs(
                            para,
                            inner,
                            base_dir,
                            bold=bold,
                            italic=italic,
                            underline=underline,
                            red=("red" in col_name),
                            font_pt=font_pt,
                        )
                        pos = next_pos
                        continue
                if cmd in {"textbf", "textit", "underline"}:
                    if after < n and s[after] == "{":
                        inner, next_pos = _extract_balanced_brace(s, after)
                        _append_rich_runs(
                            para,
                            inner,
                            base_dir,
                            bold=bold or (cmd == "textbf"),
                            italic=italic or (cmd == "textit"),
                            underline=underline or (cmd == "underline"),
                            red=red,
                            font_pt=font_pt,
                        )
                        pos = next_pos
                        continue

        # 3. Văn bản thường đến ký tự đặc biệt tiếp theo
        nxt = n
        for ch in ("$", "\\"):
            idx = s.find(ch, pos + 1)
            if idx != -1 and idx < nxt:
                nxt = idx
        _add_plain(s[pos:nxt])
        pos = nxt


def _extract_balanced_brace(src: str, start: int) -> tuple[str, int]:
    if start >= len(src) or src[start] != "{":
        return "", start
    depth = 0
    i = start
    while i < len(src):
        if src[i] == "\\" and i + 1 < len(src):
            i += 2
            continue
        if src[i] == "{":
            depth += 1
        elif src[i] == "}":
            depth -= 1
            if depth == 0:
                return src[start + 1 : i], i + 1
        i += 1
    return src[start + 1 :], len(src)


def _add_table_from_tex(doc: Document, col_spec: str, tbl_body: str, base_dir: Path) -> None:
    has_borders = "|" in col_spec
    cleaned = re.sub(r"\\endfirsthead[\s\S]*?\\endhead", "", tbl_body)
    cleaned = re.sub(r"\\(?:endfirsthead|endhead|endfoot|endlastfoot|hline|toprule|midrule|bottomrule|centering|arraybackslash)\b", "", cleaned)
    cleaned = re.sub(r"\\cellcolor\{[^}]*\}", "", cleaned).strip()

    col_specs = re.findall(r"([LCRlcrpmb])(?:\{([0-9.]+)\s*(mm|cm)\})?", re.sub(r"@\{[^}]*\}|>\{[^}]*\}", "", col_spec))
    expected_cols = max(1, len(col_specs))
    widths_mm = [
        float(w) * (10.0 if u == "cm" else 1.0) if w else (165.0 / expected_cols)
        for _c, w, u in col_specs
    ]

    is_noi_nhan = (not has_borders) and ("nơi nhận" in cleaned.lower())
    if is_noi_nhan:
        p2 = re.split(r"(?<!\\)&", cleaned, maxsplit=1)
        rows = [[p2[0].strip(), p2[1].strip() if len(p2) > 1 else ""]]
    else:
        raw_rows = [r.strip() for r in re.split(r"\\\\(?:\[[^\]]*\])?", cleaned) if r.strip()]
        rows = []
        for rr in raw_rows:
            cells = [c.strip() for c in re.split(r"(?<!\\)&", rr)]
            while len(cells) < expected_cols:
                cells.append("")
            rows.append(cells[:expected_cols])

    if not rows:
        return
    tbl = doc.add_table(rows=len(rows), cols=expected_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    _set_table_borders(tbl, visible=has_borders)

    for r_idx, row_cells in enumerate(rows):
        for c_idx, cell_tex in enumerate(row_cells):
            cell = tbl.rows[r_idx].cells[c_idx]
            if c_idx < len(widths_mm):
                cell.width = Mm(widths_mm[c_idx])
            if has_borders and r_idx == 0:
                _shade_cell(cell, "F2F2F2")
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            if has_borders and r_idx == 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif not has_borders:
                p.alignment = WD_ALIGN_PARAGRAPH.LEFT if (is_noi_nhan and c_idx == 0) else WD_ALIGN_PARAGRAPH.CENTER
            elif c_idx < len(col_specs) and col_specs[c_idx][0] in {"C", "c"}:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            elif c_idx < len(col_specs) and col_specs[c_idx][0] in {"R", "r"}:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            f_pt = 11.5 if (is_noi_nhan and c_idx == 0) else 13.0
            _append_rich_runs(p, cell_tex, base_dir, font_pt=f_pt)


def convert_tex_to_docx(tex_content: str, output_docx: Path, base_dir: Path | None = None) -> Path:
    """Xuất nội dung LaTeX (.tex) sang tệp Microsoft Word (.docx) hoàn chỉnh."""
    src = (tex_content or "").replace("\r\n", "\n")
    work_dir = base_dir or output_docx.parent
    top_mm, bot_mm, left_mm, right_mm = _parse_geometry_mm(src)

    doc = Document()
    sec = doc.sections[0]
    sec.page_width = Mm(210)
    sec.page_height = Mm(297)
    sec.top_margin = Mm(top_mm)
    sec.bottom_margin = Mm(bot_mm)
    sec.left_margin = Mm(left_mm)
    sec.right_margin = Mm(right_mm)

    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(13)

    body = src
    if "\\begin{document}" in body:
        body = body[body.index("\\begin{document}") + len("\\begin{document}") :]
    if "\\end{document}" in body:
        body = body[: body.rindex("\\end{document}")]
    # Bỏ các dòng comment bắt đầu bằng %
    body = re.sub(r"^[ \t]*%[^\n]*$", "", body, flags=re.MULTILINE)

    # Tách lần lượt theo bảng (tabular/longtable - hỗ trợ colSpec có ngoặc lồng như @{}C{69mm}@{}),
    # khối căn giữa/phải, câu hỏi ex/bt, và đoạn văn thường
    token_re = re.compile(
        r"\\begin\{(tabular|longtable)\}"
        r"|\\begin\{(center|flushright)\}([\s\S]*?)\\end\{\2\}"
        r"|\\begin\{(ex|bt)\}([\s\S]*?)\\end\{\4\}"
        r"|\\section\*?\{([^}]+)\}"
        r"|\\newpage\b"
    )

    ex_num = 0
    bt_num = 0
    pos = 0
    n_body = len(body)
    while pos < n_body:
        m = token_re.search(body, pos)
        if not m:
            break
        before = body[pos : m.start()].strip()
        if before:
            for ln in [x.strip() for x in re.split(r"\n+", before) if x.strip()]:
                p = doc.add_paragraph()
                p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
                p.paragraph_format.first_line_indent = Cm(1.27)
                p.paragraph_format.space_before = Pt(3)
                p.paragraph_format.space_after = Pt(3)
                _append_rich_runs(p, ln, work_dir)

        if m.group(1):  # tabular / longtable
            env_name = m.group(1)
            cur = m.end()
            while cur < n_body and body[cur].isspace():
                cur += 1
            col_spec, body_start = _extract_balanced_brace(body, cur)
            end_tag = f"\\end{{{env_name}}}"
            end_idx = body.find(end_tag, body_start)
            if end_idx < 0:
                pos = m.end()
                continue
            tbl_body = body[body_start:end_idx]
            _add_table_from_tex(doc, col_spec, tbl_body, work_dir)
            pos = end_idx + len(end_tag)
            continue

        pos = m.end()
        if m.group(2):  # center / flushright
            align = WD_ALIGN_PARAGRAPH.CENTER if m.group(2) == "center" else WD_ALIGN_PARAGRAPH.RIGHT
            for ln in [x.strip() for x in re.split(r"\\\\(?:\[[^\]]*\])?|\n+", m.group(3)) if x.strip()]:
                p = doc.add_paragraph()
                p.alignment = align
                p.paragraph_format.space_before = Pt(2)
                p.paragraph_format.space_after = Pt(2)
                _append_rich_runs(p, ln, work_dir)
        elif m.group(4):  # ex / bt
            env = m.group(4)
            q_body = m.group(5).strip()
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.space_after = Pt(3)
            if env == "ex":
                ex_num += 1
                lbl = f"Câu {ex_num}. "
            else:
                bt_num += 1
                lbl = f"Bài {bt_num}. "
            r_lbl = p.add_run(lbl)
            r_lbl.bold = True
            r_lbl.font.name = "Times New Roman"
            r_lbl.font.size = Pt(13)
            c_idx = q_body.find("\\choice")
            if c_idx >= 0:
                stem = q_body[:c_idx].strip()
                _append_rich_runs(p, stem, work_dir)
                rest = q_body[c_idx + len("\\choice") :]
                opts: list[str] = []
                cur = 0
                for _ in range(4):
                    while cur < len(rest) and rest[cur].isspace():
                        cur += 1
                    if cur < len(rest) and rest[cur] == "{":
                        o_txt, cur = _extract_balanced_brace(rest, cur)
                        opts.append(o_txt.replace("\\True", "").strip())
                if opts:
                    p_opt = doc.add_paragraph()
                    p_opt.paragraph_format.space_before = Pt(1)
                    p_opt.paragraph_format.space_after = Pt(4)
                    for idx_o, o_txt in enumerate(opts):
                        if idx_o > 0:
                            p_opt.add_run("     ")
                        rl = p_opt.add_run(f"{'ABCD'[idx_o]}. ")
                        rl.bold = True
                        rl.font.name = "Times New Roman"
                        rl.font.size = Pt(13)
                        _append_rich_runs(p_opt, o_txt, work_dir)
            else:
                _append_rich_runs(p, q_body, work_dir)
        elif m.group(6):  # \section*{...}
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(3)
            _append_rich_runs(p, m.group(6).strip(), work_dir, bold=True)
        else:  # \newpage
            doc.add_page_break()

    tail = body[pos:].strip()
    if tail:
        for ln in [x.strip() for x in re.split(r"\n+", tail) if x.strip()]:
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            p.paragraph_format.first_line_indent = Cm(1.27)
            p.paragraph_format.space_before = Pt(3)
            p.paragraph_format.space_after = Pt(3)
            _append_rich_runs(p, ln, work_dir)

    output_docx.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(output_docx))
    return output_docx
