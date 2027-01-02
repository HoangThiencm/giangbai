"""Bộ kiểm định Hard Gate tự động cho .docx, .tex (ex_test) và .pptx (tối đa 2 vòng tự sửa)."""

from __future__ import annotations

import re
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from core.latex_utils import compile_tex_local, find_latex_compiler, parse_questions


@dataclass
class VerifyReport:
    passed: bool
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)

    @property
    def summary(self) -> str:
        if self.passed:
            w = f" ({len(self.warnings)} lưu ý)" if self.warnings else ""
            return f"Hard Gate PASS{w}"
        return f"Hard Gate FAIL ({len(self.errors)} lỗi)"


def verify_docx(docx_path: Path, kind: str = "khbd") -> VerifyReport:
    """Kiểm tra trực tiếp word/document.xml và header/footer của file .docx theo AGENTS.md."""
    errors: list[str] = []
    warnings: list[str] = []

    if not docx_path.is_file():
        return VerifyReport(False, [f"Không tìm thấy tệp .docx: {docx_path}"])
    if not zipfile.is_zipfile(docx_path):
        return VerifyReport(False, ["Tệp .docx không hợp lệ (không đọc được cấu trúc ZIP)."])

    try:
        with zipfile.ZipFile(docx_path, "r") as zf:
            names = zf.namelist()
            if "word/document.xml" not in names:
                return VerifyReport(False, ["Tệp .docx thiếu word/document.xml."])
            doc_xml = zf.read("word/document.xml").decode("utf-8", errors="replace")
            hf_xml = ""
            for n in names:
                if n.startswith(("word/header", "word/footer")) and n.endswith(".xml"):
                    hf_xml += zf.read(n).decode("utf-8", errors="replace")
    except OSError as exc:
        return VerifyReport(False, [f"Lỗi đọc .docx: {exc}"])

    # Lấy văn bản thuần từ các thẻ <w:t>
    plain_text = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", doc_xml, flags=re.DOTALL))

    # 1. Kiểm tra rác bắt buộc cấm
    if re.search(r"\bphantom[A-Z]?\b", plain_text):
        errors.append("Phát hiện chữ rác 'phantom' trong nội dung Word.")
    if "***" in plain_text:
        errors.append("Phát hiện ký tự Markdown rác '***' rò rỉ ra Word.")
    if "khbd-ill:" in plain_text:
        errors.append("Phát hiện thẻ ảnh chưa được thay thế 'khbd-ill:'.")
    if "\u2312" in plain_text:
        errors.append("Phát hiện ký tự cung tròn thô '⌒' (U+2312); bắt buộc dùng OMML m:acc với \\u23DC.")

    # Kiểm tra các ý (i), (ii), (iii) bị viết dính liền trên cùng 1 đoạn <w:p> trong toàn bộ .docx
    glued_roman = 0
    for p_xml in re.findall(r"<w:p\b[^>]*>.*?</w:p>", doc_xml, flags=re.DOTALL):
        p_txt = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", p_xml, flags=re.DOTALL))
        if re.search(r"\(i\)\s+.+\(ii\)", p_txt, flags=re.IGNORECASE) or re.search(
            r"\(ii\)\s+.+\(iii\)", p_txt, flags=re.IGNORECASE
        ):
            glued_roman += 1
    if glued_roman > 0:
        errors.append(
            f"Phát hiện {glued_roman} đoạn văn viết dính liền các chỉ mục (i), (ii), (iii) trên cùng 1 đoạn; bắt buộc tách mỗi mục xuống dòng riêng."
        )

    # 2. Kiểm tra riêng cho KHBD & Bài tập
    if kind == "khbd":
        if "⇔" in plain_text or "\\Leftrightarrow" in plain_text:
            errors.append("KHBD chứa dấu tương đương '⇔' / '\\Leftrightarrow' (vi phạm quy chuẩn GDPT 2018).")
        if re.search(r"\bS\s*=\s*\{", plain_text):
            errors.append("KHBD chứa ký hiệu tập nghiệm 'S = {...}' (vi phạm quy chuẩn mới).")
        # Kiểm tra các ý a), b), c) hoặc Bước 1, Bước 2, Bước 3, Bước 4 bị viết dính liền trên cùng 1 đoạn <w:p>
        glued_abc = 0
        glued_steps = 0
        for p_xml in re.findall(r"<w:p\b[^>]*>.*?</w:p>", doc_xml, flags=re.DOTALL):
            p_txt = "".join(re.findall(r"<w:t[^>]*>(.*?)</w:t>", p_xml, flags=re.DOTALL))
            if re.search(r"(?:^|[:.\s])a\)\s+.+\sb\)\s+", p_txt) or re.search(r"(?:^|[:.\s])b\)\s+.+\sc\)\s+", p_txt):
                glued_abc += 1
            if re.search(r"Bước\s*1\b.+Bước\s*2\b", p_txt, flags=re.IGNORECASE) or re.search(
                r"Bước\s*2\b.+Bước\s*3\b", p_txt, flags=re.IGNORECASE
            ) or re.search(r"Bước\s*3\b.+Bước\s*4\b", p_txt, flags=re.IGNORECASE):
                glued_steps += 1
        if glued_abc > 0:
            errors.append(
                f"Phát hiện {glued_abc} đoạn văn viết dính liền các ý a), b), c) trên cùng 1 đoạn; bắt buộc tách mỗi ý a), b), c) xuống dòng thành đoạn riêng."
            )
        if glued_steps > 0:
            errors.append(
                f"Phát hiện {glued_steps} đoạn văn viết dính liền Bước 1, Bước 2, Bước 3, Bước 4 trên cùng 1 đoạn; bắt buộc tách mỗi Bước xuống dòng thành đoạn riêng."
            )
        if "5B9BD5" not in hf_xml.upper():
            warnings.append("Chưa thấy viền xanh dương #5B9BD5 trong Header/Footer.")
        if "a:blip" not in doc_xml:
            warnings.append("KHBD chưa có hình ảnh nhúng (a:blip = 0); kiểm tra nếu là bài Hình học / Luyện tập chung.")
    elif kind == "baitap":
        if "5B9BD5" not in hf_xml.upper():
            warnings.append("Chưa thấy Header/Footer viền xanh #5B9BD5.")
    elif kind in {"ktnb", "bienban"}:
        if "Phòng Giáo dục và Đào tạo" in plain_text or "UBND huyện" in plain_text:
            errors.append("Văn bản còn chứa cơ quan cấp huyện cũ (Phòng GD&ĐT / UBND huyện) — vi phạm mô hình chính quyền 2 cấp.")

    return VerifyReport(passed=(len(errors) == 0), errors=errors, warnings=warnings)


def verify_tex(tex_path: Path) -> VerifyReport:
    """Kiểm tra cấu trúc mã LaTeX (ex_test) và biên dịch thử nếu máy có xelatex/pdflatex."""
    errors: list[str] = []
    warnings: list[str] = []

    if not tex_path.is_file():
        return VerifyReport(False, [f"Không tìm thấy tệp .tex: {tex_path}"])

    text = tex_path.read_text(encoding="utf-8", errors="replace")
    if "\\begin{document}" not in text or "\\end{document}" not in text:
        errors.append("Thiếu cặp thẻ \\begin{document} ... \\end{document}.")

    if "ex_test" in text:
        for env in ("ex", "bt"):
            n_open = len(re.findall(rf"\\begin\{{{env}\}}", text))
            n_close = len(re.findall(rf"\\end\{{{env}\}}", text))
            if n_open != n_close:
                errors.append(f"Lệch số thẻ \\begin{{{env}}} ({n_open}) và \\end{{{env}}} ({n_close}).")
        qs = parse_questions(text)
        if not qs:
            errors.append("Chưa tìm thấy câu hỏi \\begin{ex} hoặc \\begin{bt} nào trong file .tex.")

    if find_latex_compiler():
        ok, log = compile_tex_local(tex_path)
        if not ok:
            errors.append(f"Biên dịch LaTeX báo lỗi: {log[-400:]}")

    return VerifyReport(passed=(len(errors) == 0), errors=errors, warnings=warnings)


def verify_pptx(pptx_path: Path) -> VerifyReport:
    """Kiểm tra file .pptx: mở hợp lệ, có hiệu ứng <p:timing>, cỡ chữ & không chồng chéo khung nội dung."""
    errors: list[str] = []
    warnings: list[str] = []

    if not pptx_path.is_file():
        return VerifyReport(False, [f"Không tìm thấy tệp .pptx: {pptx_path}"])

    try:
        from pptx import Presentation

        prs = Presentation(str(pptx_path))
        slides = list(prs.slides)
    except Exception as exc:
        return VerifyReport(False, [f"Tệp .pptx bị hỏng không mở được: {exc}"])

    if len(slides) < 2:
        errors.append("File PowerPoint có ít hơn 2 slide.")

    has_timing = False
    for s_idx, slide in enumerate(slides, start=1):
        xml = slide._element.xml
        if "timing" in xml:
            has_timing = True
        # Kiểm tra va chạm (overlap) giữa các hộp text/ảnh chính (bỏ qua thanh nền header/footer)
        boxes: list[tuple[str, int, int, int, int]] = []
        for sh in slide.shapes:
            if not (sh.has_text_frame or sh.shape_type == 13):  # 13 = PICTURE
                continue
            if sh.has_text_frame and not sh.text_frame.text.strip():
                continue
            # Bỏ qua header/footer mảnh
            if sh.top < 1_050_000 or sh.top > 6_200_000:
                continue
            boxes.append((sh.name, sh.left, sh.top, sh.left + sh.width, sh.top + sh.height))

        for i in range(len(boxes)):
            for j in range(i + 1, len(boxes)):
                n1, l1, t1, r1, b1 = boxes[i]
                n2, l2, t2, r2, b2 = boxes[j]
                ix = max(0, min(r1, r2) - max(l1, l2))
                iy = max(0, min(b1, b2) - max(t1, t2))
                if ix > 150_000 and iy > 150_000:  # chồng > ~0.16 inch
                    errors.append(f"Slide {s_idx}: phát hiện 2 khung nội dung ({n1} & {n2}) chồng đè lên nhau.")
                    break

    if not has_timing:
        errors.append("Chưa có hiệu ứng xuất hiện từng bước (<p:timing>) trên các slide.")

    return VerifyReport(passed=(len(errors) == 0), errors=errors, warnings=warnings)


def verify_output(result_path: str | Path, kind: str) -> VerifyReport:
    if not kind:
        return VerifyReport(True)
    p = Path(str(result_path))
    ext = p.suffix.lower()
    if kind in {"khbd", "ktnb", "bienban", "baitap"} and ext == ".docx":
        return verify_docx(p, kind)
    if kind == "tex" or ext == ".tex":
        return verify_tex(p)
    if kind == "pptx" or ext == ".pptx":
        return verify_pptx(p)
    return VerifyReport(True)


def build_fix_prompt(result_path: Path, report: VerifyReport, round_num: int) -> str:
    err_lines = "\n".join(f"- {e}" for e in report.errors)
    return (
        f"VÒNG TỰ SỬA LỖI HARD GATE (VÒNG {round_num}/2)\n"
        f"Tệp thành phẩm vừa tạo tại `{result_path.resolve()}` chưa vượt qua kiểm định tự động với các lỗi sau:\n"
        f"{err_lines}\n\n"
        "YÊU CẦU:\n"
        f"- Sửa TRIỆT ĐỂ toàn bộ các lỗi trên trực tiếp vào tệp `{result_path.resolve()}` (giữ nguyên toàn bộ nội dung đúng đã làm).\n"
        "- Không tạo thêm tệp rác; kiểm tra lại tệp đầu ra hợp lệ trước khi kết thúc.\n"
        f"- Dòng cuối cùng bắt buộc ghi đúng: `KET_QUA: {result_path.resolve()}`\n"
    )
