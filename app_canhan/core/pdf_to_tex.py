"""Bộ chuyển trực tiếp PDF văn bản (.pdf) -> LaTeX (.tex) cục bộ bằng PyMuPDF (giữ bảng, ảnh, đậm/nghiêng).

- Nếu PDF có text layer: trích xuất theo đúng thứ tự từ trên xuống dưới gồm bảng biểu (kèm tỷ lệ độ rộng cột thực),
  đoạn văn (giữ đậm/nghiêng/căn giữa/căn phải) và hình ảnh (lưu vào thư mục images/).
- Nếu PDF là bản scan ảnh (mật độ chữ rất thấp): trả về is_scanned=True để Tab 5 tự chuyển sang ACLI đọc bằng AI Vision.
"""

from __future__ import annotations

from pathlib import Path

import pymupdf

from core.docx_to_tex import _escape_tex


def _span_to_tex(span: dict) -> str:
    txt = span.get("text") or ""
    if not txt:
        return ""
    esc = _escape_tex(txt)
    if not esc.strip():
        return esc
    lead = esc[: len(esc) - len(esc.lstrip())]
    trail = esc[len(esc.rstrip()) :]
    core = esc.strip()
    flags = int(span.get("flags", 0))
    font_name = (span.get("font") or "").lower()
    is_bold = bool(flags & 16) or ("bold" in font_name) or ("bd" in font_name)
    is_italic = bool(flags & 2) or ("italic" in font_name) or ("oblique" in font_name)
    color_int = int(span.get("color", 0))
    r = (color_int >> 16) & 0xFF
    g = (color_int >> 8) & 0xFF
    b = color_int & 0xFF
    is_red = r >= 160 and g <= 85 and b <= 85

    if is_bold:
        core = f"\\textbf{{{core}}}"
    if is_italic:
        core = f"\\textit{{{core}}}"
    if is_red:
        core = f"\\textcolor{{red}}{{{core}}}"
    return lead + core + trail


def _table_to_tex(tbl_obj, page_w: float, content_w_mm: float = 165.0) -> str:
    rows = tbl_obj.extract() or []
    if not rows:
        return ""
    ncols = max((len(r) for r in rows if r), default=0)
    if ncols == 0:
        return ""

    # Tính tỷ lệ độ rộng cột thật từ bbox các ô ở hàng đầu tiên
    col_widths_mm: list[int] = []
    try:
        cells_boxes = tbl_obj.rows[0].cells if tbl_obj.rows else []
        raw_w = [max(10.0, (cb[2] - cb[0])) if cb else 40.0 for cb in cells_boxes]
        if len(raw_w) == ncols and sum(raw_w) > 10:
            tot = sum(raw_w)
            col_widths_mm = [max(10, round((w / tot) * content_w_mm)) for w in raw_w]
            diff = round(content_w_mm) - sum(col_widths_mm)
            if diff != 0 and col_widths_mm:
                widest = max(range(len(col_widths_mm)), key=lambda i: col_widths_mm[i])
                col_widths_mm[widest] = max(12, col_widths_mm[widest] + diff)
    except Exception:
        col_widths_mm = []
    if len(col_widths_mm) != ncols:
        base = round(content_w_mm / ncols)
        col_widths_mm = [base] * ncols

    spec = "|" + "|".join(f"L{{{w}mm}}" for w in col_widths_mm) + "|"
    tex_rows: list[str] = []
    for r_idx, row in enumerate(rows):
        cells_tex: list[str] = []
        for ci in range(ncols):
            raw = (row[ci] if ci < len(row) and row[ci] is not None else "").strip()
            lines = [_escape_tex(ln.strip()) for ln in raw.splitlines() if ln.strip()]
            cell_s = " \\newline ".join(lines)
            if r_idx == 0 and cell_s:
                cell_s = f"\\textbf{{{cell_s}}}"
            cells_tex.append(cell_s)
        if any(cells_tex):
            tex_rows.append(" & ".join(cells_tex) + " \\\\ \\hline")

    if not tex_rows:
        return ""
    header_row = tex_rows[0]
    body_rows = tex_rows[1:]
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


def _rect_overlaps_any(bbox: tuple[float, float, float, float], rects: list[tuple[float, float, float, float]]) -> bool:
    x0, y0, x1, y1 = bbox
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    for rx0, ry0, rx1, ry1 in rects:
        if rx0 - 2 <= cx <= rx1 + 2 and ry0 - 2 <= cy <= ry1 + 2:
            return True
    return False


def convert_pdf_to_nd30_tex(pdf_path: Path, output_tex: Path) -> tuple[bool, str]:
    """Chuyển PDF text sang .tex cục bộ. Trả về (ok, message_or_reason)."""
    doc = pymupdf.open(str(pdf_path))
    try:
        if len(doc) == 0:
            return False, "Tệp PDF rỗng."
        total_chars = sum(len(p.get_text("text").strip()) for p in doc)
        if total_chars / max(len(doc), 1) < 40:
            return False, "SCANNED_PDF"

        img_dir = output_tex.parent / "images"
        img_idx = 0
        body_blocks: list[str] = []

        for p_idx, page in enumerate(doc):
            pw, ph = page.rect.width, page.rect.height
            page_items: list[tuple[float, str]] = []

            # 1. Tìm bảng trên trang
            tbl_rects: list[tuple[float, float, float, float]] = []
            try:
                tf = page.find_tables()
                for t in tf.tables:
                    tb = tuple(t.bbox)
                    if len(t.extract() or []) >= 2:
                        t_tex = _table_to_tex(t, pw)
                        if t_tex:
                            tbl_rects.append(tb)
                            page_items.append((tb[1], t_tex))
            except Exception:
                pass

            # 2. Trích xuất hình ảnh thật (bỏ qua ảnh quá nhỏ kiểu icon/logo < 35pt)
            for info in page.get_image_info(xrefs=True):
                xref = info.get("xref")
                bbox = info.get("bbox")
                if not xref or not bbox:
                    continue
                bw, bh = bbox[2] - bbox[0], bbox[3] - bbox[1]
                if bw < 35 or bh < 35:
                    continue
                try:
                    raw = doc.extract_image(xref)
                    if not raw or not raw.get("image"):
                        continue
                    ext = "." + (raw.get("ext") or "png").lower()
                    img_idx += 1
                    fname = f"pdf_img_{img_idx}{ext}"
                    img_dir.mkdir(parents=True, exist_ok=True)
                    (img_dir / fname).write_bytes(raw["image"])
                    w_frac = max(0.22, min(0.92, round(bw / max(pw * 0.78, 1.0), 2)))
                    page_items.append(
                        (bbox[1], f"\\begin{{center}}\\includegraphics[width={w_frac}\\linewidth]{{images/{fname}}}\\end{{center}}")
                    )
                except Exception:
                    continue

            # 3. Trích xuất các khối văn bản nằm ngoài bảng
            pdict = page.get_text("dict")
            for blk in pdict.get("blocks", []):
                if blk.get("type") != 0:
                    continue
                bbox = tuple(blk.get("bbox", (0, 0, 0, 0)))
                if _rect_overlaps_any(bbox, tbl_rects):
                    continue
                # Bỏ qua số trang đơn lẻ ở sát mép trên/dưới (< 14mm hoặc > ph - 14mm)
                lines_tex: list[str] = []
                for ln in blk.get("lines", []):
                    s_tex = "".join(_span_to_tex(sp) for sp in ln.get("spans", [])).strip()
                    if s_tex:
                        lines_tex.append(s_tex)
                blk_tex = " ".join(lines_tex).strip()
                if not blk_tex:
                    continue
                plain = "".join(
                    sp.get("text", "") for ln in blk.get("lines", []) for sp in ln.get("spans", [])
                ).strip()
                if plain.isdigit() and (bbox[1] < 45 or bbox[3] > ph - 45):
                    continue

                # Nhận diện căn giữa / căn phải theo tọa độ ngang của khối
                left_gap = bbox[0]
                right_gap = pw - bbox[2]
                blk_w = bbox[2] - bbox[0]
                if blk_w < pw * 0.65 and abs(left_gap - right_gap) < 28:
                    blk_tex = f"\\begin{{center}}{blk_tex}\\end{{center}}"
                elif blk_w < pw * 0.55 and left_gap > pw * 0.42:
                    blk_tex = f"\\begin{{flushright}}{blk_tex}\\end{{flushright}}"
                page_items.append((bbox[1], blk_tex))

            page_items.sort(key=lambda it: it[0])
            for _y, item_tex in page_items:
                body_blocks.append(item_tex)

        preamble = (
            "% !TEX program = xelatex\n"
            "\\documentclass[13pt,a4paper]{article}\n"
            "\\usepackage[utf8]{inputenc}\n"
            "\\usepackage[vietnamese]{babel}\n"
            "\\usepackage{amsmath,amssymb,xcolor,array,longtable,graphicx}\n"
            "\\usepackage[a4paper,top=20mm,bottom=20mm,left=30mm,right=15mm]{geometry}\n"
            "\\newcolumntype{L}[1]{>{\\raggedright\\arraybackslash}p{#1}}\n"
            "\\newcolumntype{C}[1]{>{\\centering\\arraybackslash}p{#1}}\n"
            "\\newcolumntype{R}[1]{>{\\raggedleft\\arraybackslash}p{#1}}\n\n"
            "\\begin{document}\n"
        )
        full_tex = preamble + "\n\n".join(body_blocks) + "\n\n\\end{document}\n"
        output_tex.parent.mkdir(parents=True, exist_ok=True)
        output_tex.write_text(full_tex, encoding="utf-8")
        return True, f"Đã chuyển PDF ({len(doc)} trang) sang LaTeX cục bộ."
    finally:
        doc.close()
