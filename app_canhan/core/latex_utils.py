"""Phân tích, chỉnh sửa file .tex (gói ex_test): nhận diện câu, câu hình học, chèn lời giải cuối file & hình vẽ."""

from __future__ import annotations

import re
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

GEOMETRY_KEYWORDS = (
    "tam giác",
    "hình thang",
    "hình bình hành",
    "hình chữ nhật",
    "hình vuông",
    "hình thoi",
    "tứ giác",
    "đường tròn",
    "hình tròn",
    "hình chóp",
    "hình lăng trụ",
    "hình trụ",
    "hình nón",
    "hình cầu",
    "đường thẳng",
    "đoạn thẳng",
    "trung điểm",
    "đường cao",
    "đường trung tuyến",
    "phân giác",
    "tiếp tuyến",
    "cung tròn",
    "góc ",
    "vuông góc",
    "song song",
    "đồng dạng",
    "đối xứng",
    "thales",
    "pythagore",
    "pitago",
    "\\widehat",
    "\\triangle",
    "\\perp",
    "\\parallel",
    "\\wideparen",
    "\\angle",
)

QUESTION_ENV_RE = re.compile(
    r"\\begin\{(ex|bt)\}(.*?)\\end\{\1\}",
    re.DOTALL,
)

SOLUTIONS_START = "% === BAT_DAU_HUONG_DAN_GIAI_CUOI_FILE ==="
SOLUTIONS_END = "% === KET_THUC_HUONG_DAN_GIAI_CUOI_FILE ==="


@dataclass
class LatexQuestion:
    index: int  # 1-based
    env: str  # "ex" or "bt"
    start: int
    end: int
    body: str
    is_geometry: bool
    has_image: bool
    plain_summary: str


def is_geometry_text(text: str) -> bool:
    low = (text or "").lower()
    return any(kw in low for kw in GEOMETRY_KEYWORDS)


def _strip_latex_brief(text: str) -> str:
    s = re.sub(r"%[^\n]*", "", text or "")
    s = re.sub(r"\\loigiai\s*\{.*$", "", s, flags=re.DOTALL)
    s = re.sub(r"\s+", " ", s).strip()
    return s[:160]


def parse_questions(tex: str) -> list[LatexQuestion]:
    questions: list[LatexQuestion] = []
    for idx, m in enumerate(QUESTION_ENV_RE.finditer(tex or ""), start=1):
        env = m.group(1)
        body = m.group(2)
        questions.append(
            LatexQuestion(
                index=idx,
                env=env,
                start=m.start(),
                end=m.end(),
                body=body,
                is_geometry=is_geometry_text(body),
                has_image=("\\includegraphics" in body or "\\begin{tikzpicture}" in body),
                plain_summary=_strip_latex_brief(body),
            )
        )
    return questions


def upsert_solution_at_bottom(tex: str, question_index: int, solution_latex: str) -> str:
    """Đẩy/cập nhật bài giải của Câu `question_index` vào mục HƯỚNG DẪN GIẢI ở cuối file .tex."""
    sol_clean = (solution_latex or "").strip()
    if not sol_clean:
        return tex

    item_start = f"% --- LOI_GIAI_CAU_{question_index} ---"
    item_end = f"% --- HET_LOI_GIAI_CAU_{question_index} ---"
    prefix = "" if question_index == 0 else f"\\noindent\\textbf{{Câu {question_index}.}} "
    item_block = (
        f"{item_start}\n"
        f"{prefix}{sol_clean}\n\n"
        f"{item_end}"
    )

    if SOLUTIONS_START in tex and SOLUTIONS_END in tex:
        sec_start = tex.index(SOLUTIONS_START)
        sec_end = tex.index(SOLUTIONS_END) + len(SOLUTIONS_END)
        section = tex[sec_start:sec_end]

        pattern = re.compile(
            re.escape(item_start) + r".*?" + re.escape(item_end),
            re.DOTALL,
        )
        if pattern.search(section):
            new_section = pattern.sub(lambda _: item_block, section)
        else:
            insert_at = section.rindex(SOLUTIONS_END)
            new_section = section[:insert_at].rstrip() + "\n\n" + item_block + "\n" + SOLUTIONS_END
        return tex[:sec_start] + new_section + tex[sec_end:]

    full_section = (
        f"\n\n{SOLUTIONS_START}\n"
        "\\newpage\n"
        "\\section*{HƯỚNG DẪN GIẢI CHI TIẾT}\n\n"
        f"{item_block}\n"
        f"{SOLUTIONS_END}\n"
    )
    end_doc = tex.rfind("\\end{document}")
    if end_doc != -1:
        return tex[:end_doc].rstrip() + full_section + "\n" + tex[end_doc:]
    return tex.rstrip() + full_section


def insert_figure_into_question(tex: str, question_index: int, rel_image_path: str, caption: str = "") -> str:
    """Chèn lệnh \\includegraphics vào đúng câu `question_index` (trước \\choice hoặc \\end{ex/bt})."""
    questions = parse_questions(tex)
    target = next((q for q in questions if q.index == question_index), None)
    if target is None:
        return tex

    img_posix = rel_image_path.replace("\\", "/")
    fig_block = (
        "\n\\begin{center}\n"
        f"\\includegraphics[width=0.45\\linewidth]{{{img_posix}}}\n"
        "\\end{center}\n"
    )
    if caption.strip():
        fig_block = (
            "\n\\begin{center}\n"
            f"\\includegraphics[width=0.45\\linewidth]{{{img_posix}}}\\\\\n"
            f"\\textit{{{caption.strip()}}}\n"
            "\\end{center}\n"
        )

    full_block = tex[target.start:target.end]
    # Chèn trước \choice / \choiceTF / \shortans / \loigiai nếu có, ngược lại trước \end{ex/bt}
    anchor_match = re.search(r"\\(choiceTF|choice|shortans|loigiai)\b", full_block)
    if anchor_match:
        pos = anchor_match.start()
        updated = full_block[:pos].rstrip() + fig_block + full_block[pos:]
    else:
        end_tag = f"\\end{{{target.env}}}"
        pos = full_block.rfind(end_tag)
        updated = full_block[:pos].rstrip() + fig_block + full_block[pos:]

    return tex[:target.start] + updated + tex[target.end:]


def insert_figure_into_solution(tex: str, question_index: int, rel_image_path: str) -> str:
    """Chèn hình vẽ vào phần đáp án/hướng dẫn giải của Câu `question_index` ở cuối file .tex."""
    img_posix = rel_image_path.replace("\\", "/")
    fig_cmd = f"\n\\includegraphics[width=0.45\\linewidth]{{{img_posix}}}\n"

    item_start = f"% --- LOI_GIAI_CAU_{question_index} ---"
    item_end = f"% --- HET_LOI_GIAI_CAU_{question_index} ---"

    if item_start in tex and item_end in tex:
        s = tex.index(item_start)
        e = tex.index(item_end) + len(item_end)
        block = tex[s:e]
        if img_posix in block:
            return tex
        # Chèn ngay sau tiêu đề \noindent\textbf{Câu N.} hoặc trước item_end
        hdr_m = re.search(rf"\\noindent\\textbf\{{Câu {question_index}\.\}}", block)
        if hdr_m:
            pos = hdr_m.end()
            new_block = block[:pos] + fig_cmd + block[pos:]
        else:
            end_pos = block.rindex(item_end)
            new_block = block[:end_pos].rstrip() + fig_cmd + "\n" + item_end
        return tex[:s] + new_block + tex[e:]

    # Nếu câu này chưa có lời giải cuối file thì tạo mới mục lời giải kèm hình vẽ
    return upsert_solution_at_bottom(tex, question_index, fig_cmd.strip())


def find_latex_compiler() -> str | None:
    for name in ("xelatex", "pdflatex"):
        found = shutil.which(name)
        if found:
            return found
    return None


def compile_tex_local(tex_path: Path) -> tuple[bool, str]:
    """Biên dịch .tex bằng xelatex/pdflatex nếu máy có cài."""
    compiler = find_latex_compiler()
    if not compiler:
        return False, "Chưa cài xelatex/pdflatex trên máy."
    try:
        res = subprocess.run(
            [compiler, "-interaction=nonstopmode", "-halt-on-error", tex_path.name],
            cwd=str(tex_path.parent),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
            check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        return False, str(exc)
    pdf_path = tex_path.with_suffix(".pdf")
    if res.returncode == 0 and pdf_path.is_file():
        return True, str(pdf_path)
    return False, (res.stdout + "\n" + res.stderr)[-1500:]


def starter_tex_template(teacher: str, unit: str, grade: str) -> str:
    return (
        "\\documentclass[12pt,a4paper]{article}\n"
        "\\usepackage[utf8]{inputenc}\n"
        "\\usepackage[vietnamese]{babel}\n"
        "\\usepackage{amsmath,amssymb,graphicx}\n"
        "\\usepackage[dethi]{ex_test}\n\n"
        f"% Đơn vị: {unit}\n"
        f"% Giáo viên: {teacher}\n"
        f"% Khối: {grade}\n\n"
        "\\begin{document}\n\n"
        "\\section*{PHẦN I. TRẮC NGHIỆM KHÁCH QUAN}\n\n"
        "\\begin{ex}\n"
        "Giá trị của biểu thức $A = \\dfrac{2x - 1}{x + 3}$ tại $x = 2$ là\n"
        "\\choice\n"
        "{\\True $\\dfrac{3}{5}$}\n"
        "{$\\dfrac{5}{3}$}\n"
        "{$1$}\n"
        "{$-\\dfrac{3}{5}$}\n"
        "\\end{ex}\n\n"
        "\\section*{PHẦN II. TỰ LUẬN}\n\n"
        "\\begin{bt}\n"
        "Cho tam giác $ABC$ vuông tại $A$ ($AB < AC$), đường cao $AH$. "
        "Gọi $M$ là trung điểm của $BC$. Chứng minh rằng $\\triangle HBA \\sim \\triangle ABC$.\n"
        "\\end{bt}\n\n"
        "\\end{document}\n"
    )
