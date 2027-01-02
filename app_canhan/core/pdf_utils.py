"""Đóng số trang sắc nét trực tiếp lên file PDF xuất ra (dùng PyMuPDF/fitz)."""

from __future__ import annotations

from pathlib import Path

import pymupdf


def stamp_pdf_page_numbers(
    pdf_path: Path,
    enabled: bool = True,
    position: str = "top",  # "top" | "bottom"
    start_page: int = 2,    # 1-based; nếu = 2 thì trang 1 không đánh, trang 2 đánh "2"...
    fmt: str = "number",    # "number" ("2") | "trang" ("Trang 2") | "trang_total" ("Trang 2 / 8")
) -> bool:
    """Chèn số trang chính giữa đầu trang hoặc chân trang từ trang `start_page` trở đi."""
    if not enabled or not pdf_path.is_file():
        return False

    tmp_path = pdf_path.with_suffix(".numbered.pdf")
    doc = pymupdf.open(str(pdf_path))
    total = len(doc)
    start_p = max(1, int(start_page))

    try:
        for idx in range(total):
            page_num = idx + 1
            if page_num < start_p:
                continue
            page = doc[idx]
            rect = page.rect
            if fmt == "trang":
                label = f"Trang {page_num}"
            elif fmt == "trang_total":
                label = f"Trang {page_num} / {total}"
            else:
                label = str(page_num)

            # Tọa độ A4 chuẩn: đầu trang cách mép trên ~10mm (28pt), chân trang cách mép dưới ~10mm
            if position == "bottom":
                box = pymupdf.Rect(0, rect.height - 34, rect.width, rect.height - 10)
            else:
                box = pymupdf.Rect(0, 12, rect.width, 36)

            page.insert_textbox(
                box,
                label,
                fontsize=12,
                fontname="tiro",  # Times-Roman chuẩn hành chính
                color=(0.07, 0.09, 0.15),
                align=pymupdf.TEXT_ALIGN_CENTER,
            )

        doc.save(str(tmp_path), garbage=4, deflate=True)
    finally:
        doc.close()

    tmp_path.replace(pdf_path)
    return True
