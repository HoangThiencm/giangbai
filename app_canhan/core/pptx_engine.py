"""Engine xuất PowerPoint (.pptx) chuẩn Hợp đồng Trợ lý Thiên (30pt, Native Equation Cambria Math, 5 giao diện, 2 chế độ, hiệu ứng từng bước <p:bldLst>)."""

from __future__ import annotations

import math
import re
import sys
from dataclasses import dataclass
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

from core.config import TROLYTHIEN_DIR
from core.latex_utils import SOLUTIONS_END, SOLUTIONS_START, parse_questions

# Nạp bộ chuyển LaTeX -> Native OMML của Trợ lý Thiên
_ENGINE_DIR = str(TROLYTHIEN_DIR / "engine")
if _ENGINE_DIR not in sys.path:
    sys.path.insert(0, _ENGINE_DIR)
try:
    from de_cuong_docx_helper import latex_to_omml  # type: ignore
except Exception:
    latex_to_omml = None

FONT_MAIN = "Segoe UI"
P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
M_NS = "http://schemas.openxmlformats.org/officeDocument/2006/math"
A14_NS = "http://schemas.microsoft.com/office/drawing/2010/main"
MC_NS = "http://schemas.openxmlformats.org/markup-compatibility/2006"

WHITE = RGBColor(255, 255, 255)
EMERALD = RGBColor(4, 120, 87)
EMERALD_BG = RGBColor(236, 253, 245)
AMBER = RGBColor(180, 83, 9)
AMBER_BG = RGBColor(255, 251, 235)
GOLD = RGBColor(234, 179, 8)


# ---------------------------------------------------------------------------
# 5 GIAO DIỆN (THEMES) CHUẨN TRÌNH CHIẾU LỚP HỌC
# ---------------------------------------------------------------------------
@dataclass(frozen=True)
class SlideTheme:
    key: str
    name: str
    bg: tuple[int, int, int]
    cover_bg: tuple[int, int, int]
    header_bg: tuple[int, int, int]
    card_bg: tuple[int, int, int]
    stem_bg: tuple[int, int, int]
    accent: tuple[int, int, int]
    accent2: tuple[int, int, int]
    title_fg: tuple[int, int, int]
    body_fg: tuple[int, int, int]
    muted_fg: tuple[int, int, int]
    border: tuple[int, int, int]


THEMES: dict[str, SlideTheme] = {
    "navy_academic": SlideTheme(
        key="navy_academic",
        name="1. Xanh Học Thuật (Chuẩn Trần Phú)",
        bg=(248, 250, 252),
        cover_bg=(10, 28, 52),
        header_bg=(15, 41, 74),
        card_bg=(255, 255, 255),
        stem_bg=(239, 246, 255),
        accent=(29, 78, 216),
        accent2=(234, 179, 8),
        title_fg=(255, 255, 255),
        body_fg=(15, 23, 42),
        muted_fg=(71, 85, 105),
        border=(203, 213, 225),
    ),
    "chalkboard": SlideTheme(
        key="chalkboard",
        name="2. Bảng Xanh Phấn Trắng (Lớp Học)",
        bg=(20, 56, 44),
        cover_bg=(12, 36, 28),
        header_bg=(13, 40, 31),
        card_bg=(26, 70, 55),
        stem_bg=(18, 82, 62),
        accent=(16, 185, 129),
        accent2=(250, 204, 21),
        title_fg=(254, 249, 195),
        body_fg=(248, 250, 252),
        muted_fg=(167, 243, 208),
        border=(52, 112, 90),
    ),
    "clean_minimal": SlideTheme(
        key="clean_minimal",
        name="3. Sáng Tối Giản (Trắng & Xanh Ngọc)",
        bg=(255, 255, 255),
        cover_bg=(15, 76, 76),
        header_bg=(13, 148, 136),
        card_bg=(248, 253, 252),
        stem_bg=(240, 253, 250),
        accent=(15, 118, 110),
        accent2=(234, 88, 12),
        title_fg=(255, 255, 255),
        body_fg=(17, 24, 39),
        muted_fg=(75, 85, 99),
        border=(153, 246, 228),
    ),
    "warm_coral": SlideTheme(
        key="warm_coral",
        name="4. Cam Năng Động (Sáng Tạo)",
        bg=(255, 251, 245),
        cover_bg=(124, 45, 18),
        header_bg=(194, 65, 12),
        card_bg=(255, 255, 255),
        stem_bg=(255, 247, 237),
        accent=(234, 88, 12),
        accent2=(14, 116, 144),
        title_fg=(255, 255, 255),
        body_fg=(30, 27, 24),
        muted_fg=(120, 113, 108),
        border=(254, 215, 170),
    ),
    "royal_violet": SlideTheme(
        key="royal_violet",
        name="5. Tím Hiện Đại (Chuyên Đề)",
        bg=(248, 247, 255),
        cover_bg=(46, 16, 101),
        header_bg=(76, 29, 149),
        card_bg=(255, 255, 255),
        stem_bg=(245, 243, 255),
        accent=(124, 58, 237),
        accent2=(219, 39, 119),
        title_fg=(255, 255, 255),
        body_fg=(24, 24, 48),
        muted_fg=(100, 96, 132),
        border=(221, 214, 254),
    ),
}

PPT_MODES = {
    "de_cuong_de_thi": "Đề cương / Đề thi",
    "bai_giang": "Bài giảng điện tử",
}


def _rgb(tup: tuple[int, int, int]) -> RGBColor:
    return RGBColor(tup[0], tup[1], tup[2])


def _rgb_hex(color: RGBColor) -> str:
    return f"{color[0]:02X}{color[1]:02X}{color[2]:02X}"


# ---------------------------------------------------------------------------
# POWERPOINT NATIVE EQUATION (<mc:AlternateContent><a14:m><m:oMath>) 30PT
# ---------------------------------------------------------------------------
def _normalize_latex_for_omml(latex_str: str) -> str:
    s = (latex_str or "").strip()
    # Chuẩn hóa \heva{&a \\ &b} -> \begin{cases} a \\ b \end{cases}
    if "\\heva" in s:
        m = re.search(r"\\heva\s*\{(.*)\}", s, flags=re.DOTALL)
        if m:
            inner = re.sub(r"(^|\\\\)\s*&", r"\1", m.group(1)).strip()
            s = s[:m.start()] + r"\begin{cases}" + inner + r"\end{cases}" + s[m.end():]
    s = s.replace("\\dfrac", "\\frac").replace("\\,", " ")
    return s


def _build_ppt_equation_xml(latex_str: str, font_size: int = 30, color: RGBColor = RGBColor(15, 23, 42), bold: bool = False):
    if latex_to_omml is None:
        return None
    norm = _normalize_latex_for_omml(latex_str)
    try:
        omml_docx = latex_to_omml(norm)
    except Exception:
        return None
    if omml_docx is None:
        return None

    omml = etree.fromstring(etree.tostring(omml_docx, encoding="utf-8"))
    sz_val = str(int(round(font_size * 100)))
    hex_col = _rgb_hex(color)
    b_attr = ' b="1"' if bold else ""

    for mr in omml.xpath(".//m:r", namespaces={"m": M_NS}):
        for child in list(mr):
            if child.tag.endswith("}rPr") and child.tag.startswith("{http://schemas.openxmlformats.org/wordprocessingml"):
                mr.remove(child)
        a_rPr = etree.fromstring(
            f'<a:rPr xmlns:a="{A_NS}" lang="vi-VN" sz="{sz_val}"{b_attr}>'
            f'<a:solidFill><a:srgbClr val="{hex_col}"/></a:solidFill>'
            f'<a:latin typeface="Cambria Math"/>'
            f"</a:rPr>"
        )
        insert_idx = 1 if (len(mr) > 0 and mr[0].tag == f"{{{M_NS}}}rPr") else 0
        mr.insert(insert_idx, a_rPr)

    fallback_txt = "".join(omml.itertext())
    mc_ac = etree.Element(f"{{{MC_NS}}}AlternateContent", nsmap={"mc": MC_NS})
    choice = etree.SubElement(mc_ac, f"{{{MC_NS}}}Choice", nsmap={"a14": A14_NS})
    choice.set("Requires", "a14")
    a14_m = etree.SubElement(choice, f"{{{A14_NS}}}m")
    omath_para = etree.SubElement(a14_m, f"{{{M_NS}}}oMathPara", nsmap={"m": M_NS})
    omath_para.append(omml)

    fallback = etree.SubElement(mc_ac, f"{{{MC_NS}}}Fallback")
    fb_r = etree.SubElement(fallback, f"{{{A_NS}}}r", nsmap={"a": A_NS})
    fb_r.append(
        etree.fromstring(
            f'<a:rPr xmlns:a="{A_NS}" lang="vi-VN" sz="{sz_val}"{b_attr}>'
            f'<a:solidFill><a:srgbClr val="{hex_col}"/></a:solidFill>'
            f'<a:latin typeface="Cambria Math"/>'
            f"</a:rPr>"
        )
    )
    fb_t = etree.SubElement(fb_r, f"{{{A_NS}}}t")
    fb_t.text = fallback_txt
    return mc_ac


def _add_formatted_runs(p, text: str, font_size: int = 30, color: RGBColor = RGBColor(15, 23, 42), bold: bool = False, italic: bool = False) -> None:
    """Hỗ trợ hỗn hợp $...$ (PowerPoint Native Equation Cambria Math) và **in đậm**."""
    for part in re.split(r"(\*\*[^*]+\*\*)", text or ""):
        if not part:
            continue
        is_bold = bold
        if part.startswith("**") and part.endswith("**"):
            part = part[2:-2]
            is_bold = True
        pos = 0
        for m in re.finditer(r"\$([^\$]+)\$", part):
            st, en = m.span()
            if st > pos:
                r = p.add_run()
                r.text = part[pos:st]
                r.font.name = FONT_MAIN
                r.font.size = Pt(font_size)
                r.font.color.rgb = color
                r.font.bold = is_bold
                r.font.italic = italic
            eq_el = _build_ppt_equation_xml(m.group(1).strip(), font_size=font_size, color=color, bold=is_bold)
            if eq_el is not None:
                p._p.append(eq_el)
            else:
                r_fb = p.add_run()
                r_fb.text = m.group(1).strip()
                r_fb.font.name = "Cambria Math"
                r_fb.font.size = Pt(font_size)
                r_fb.font.color.rgb = color
                r_fb.font.bold = is_bold
            pos = en
        if pos < len(part):
            r = p.add_run()
            r.text = part[pos:]
            r.font.name = FONT_MAIN
            r.font.size = Pt(font_size)
            r.font.color.rgb = color
            r.font.bold = is_bold
            r.font.italic = italic


# ---------------------------------------------------------------------------
# HIỆU ỨNG XUẤT HIỆN TỪNG BƯỚC CHUẨN POWERPOINT (<p:timing> + <p:bldLst>)
# ---------------------------------------------------------------------------
def apply_slide_animations(slide, anim_items: list[dict]) -> None:
    if not anim_items:
        return
    nid = 3
    click_pars_xml: list[str] = []
    bld_spids: set[int] = set()

    for item in anim_items:
        spid = item["spid"]
        if item["mode"] == "para":
            ps, pe = item["p_start"], item["p_end"]
            tgt_xml = f'<p:spTgt spid="{spid}"><p:txEl><p:pRg st="{ps}" end="{pe}"/></p:txEl></p:spTgt>'
            bld_spids.add(spid)
        else:
            tgt_xml = f'<p:spTgt spid="{spid}"/>'

        c1, c2, c3, c4, c5 = nid, nid + 1, nid + 2, nid + 3, nid + 4
        nid += 5
        click_pars_xml.append(
            f'<p:par><p:cTn id="{c1}" fill="hold"><p:stCondLst><p:cond delay="indefinite"/></p:stCondLst>'
            f'<p:childTnLst><p:par><p:cTn id="{c2}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f'<p:childTnLst><p:par><p:cTn id="{c3}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" grpId="0" nodeType="clickEffect">'
            f'<p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            f"<p:childTnLst>"
            f'<p:set><p:cBhvr><p:cTn id="{c4}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
            f'<p:tgtEl>{tgt_xml}</p:tgtEl><p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
            f'<p:to><p:strVal val="visible"/></p:to></p:set>'
            f'<p:animEffect transition="in" filter="fade"><p:cBhvr><p:cTn id="{c5}" dur="260"/><p:tgtEl>{tgt_xml}</p:tgtEl></p:cBhvr></p:animEffect>'
            f"</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>"
        )

    bld_xml = ""
    if bld_spids:
        bld_xml = "<p:bldLst>" + "".join(
            f'<p:bldP spid="{sid}" grpId="0" build="p"/>' for sid in sorted(bld_spids)
        ) + "</p:bldLst>"

    timing_xml = (
        f'<p:timing xmlns:p="{P_NS}" xmlns:a="{A_NS}">'
        f'<p:tnLst><p:par><p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot"><p:childTnLst>'
        f'<p:seq concurrent="1" nextAc="seek"><p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
        f'{"".join(click_pars_xml)}'
        f"</p:childTnLst></p:cTn>"
        f'<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
        f'<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
        f"</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst>{bld_xml}</p:timing>"
    )
    sld_el = slide._element
    old = sld_el.find(f"{{{P_NS}}}timing")
    if old is not None:
        sld_el.remove(old)
    sld_el.append(etree.fromstring(timing_xml.encode("utf-8")))


# ---------------------------------------------------------------------------
# LÀM SẠCH MÃ LATEX NHƯNG GIỮ NGUYÊN $...$ ĐỂ CHUYỂN THÀNH NATIVE EQUATION
# ---------------------------------------------------------------------------
def _clean_text_keep_math(text: str) -> str:
    s = re.sub(r"%[^\n]*", "", text or "")
    s = re.sub(r"\\begin\s*\{center\}|\\end\s*\{center\}", "", s)
    s = re.sub(r"\\includegraphics(?:\[[^\]]*\])?\{[^}]+\}", "", s)
    s = re.sub(r"\\textbf\{([^{}]*)\}", r"**\1**", s)
    s = re.sub(r"\\textit\{([^{}]*)\}", r"\1", s)
    s = re.sub(r"\\underline\{([^{}]*)\}", r"\1", s)
    s = s.replace("\\noindent", "").replace("\\True", "")
    s = s.replace("---", "—").replace("--", "–")
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n{3,}", "\n\n", s)
    return s.strip()


def _extract_brace_args(src: str, start: int, count: int) -> list[str]:
    out: list[str] = []
    i, n = start, len(src)
    for _ in range(count):
        while i < n and src[i].isspace():
            i += 1
        if i >= n or src[i] != "{":
            break
        depth, body_start = 0, i + 1
        while i < n:
            if src[i] == "\\" and i + 1 < n:
                i += 2
                continue
            if src[i] == "{":
                depth += 1
            elif src[i] == "}":
                depth -= 1
                if depth == 0:
                    out.append(src[body_start:i])
                    i += 1
                    break
            i += 1
    return out


def _extract_question_parts(body: str, base_dir: Path) -> dict:
    img_match = re.search(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body)
    img_path: Path | None = None
    if img_match:
        rel = img_match.group(1).strip()
        for cand in (base_dir / rel, base_dir / "images" / Path(rel).name):
            if cand.is_file():
                img_path = cand
                break

    choices: list[tuple[str, str, bool]] = []  # (label, text_with_math, is_true)
    choice_m = re.search(r"\\choice(?!TF)\b", body)
    stem_raw = body
    if choice_m:
        stem_raw = body[:choice_m.start()]
        raw_opts = _extract_brace_args(body, choice_m.end(), 4)
        for lbl, opt in zip(["A", "B", "C", "D"], raw_opts):
            is_true = "\\True" in opt
            choices.append((lbl, _clean_text_keep_math(opt), is_true))

    loigiai_m = re.search(r"\\loigiai\s*\{", body)
    inline_sol = ""
    if loigiai_m:
        if not choice_m:
            stem_raw = body[:loigiai_m.start()]
        sol_args = _extract_brace_args(body, loigiai_m.end() - 1, 1)
        if sol_args:
            inline_sol = _clean_text_keep_math(sol_args[0])

    return {
        "stem": _clean_text_keep_math(stem_raw),
        "choices": choices,
        "inline_sol": inline_sol,
        "image": img_path,
    }


def _extract_bottom_solutions(tex: str) -> dict[int, str]:
    sols: dict[int, str] = {}
    if SOLUTIONS_START not in tex or SOLUTIONS_END not in tex:
        return sols
    sec = tex[tex.index(SOLUTIONS_START):tex.index(SOLUTIONS_END)]
    pat = re.compile(r"% --- LOI_GIAI_CAU_(\d+) ---(.*?)% --- HET_LOI_GIAI_CAU_\1 ---", re.DOTALL)
    for m in pat.finditer(sec):
        idx = int(m.group(1))
        body = re.sub(r"\\noindent\\textbf\{Câu \d+\.\}", "", m.group(2))
        sols[idx] = _clean_text_keep_math(body)
    return sols


def _rect(slide, l: float, t: float, w: float, h: float, fill: RGBColor, border: RGBColor | None = None, border_pt: float = 1.5, rounded: bool = False):
    st = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    sh = slide.shapes.add_shape(st, Inches(l), Inches(t), Inches(w), Inches(h))
    if rounded:
        sh.adjustments[0] = 0.04
    sh.fill.solid()
    sh.fill.fore_color.rgb = fill
    if border:
        sh.line.color.rgb = border
        sh.line.width = Pt(border_pt)
    else:
        sh.line.fill.background()
    return sh


def _textbox(slide, l: float, t: float, w: float, h: float, lines: list, size: int = 30, color: RGBColor = RGBColor(15, 23, 42),
             bold: bool = False, align=PP_ALIGN.LEFT, spacing: float = 1.10, valign=MSO_ANCHOR.TOP, space_after: int = 8):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.10)
    tf.margin_right = Inches(0.10)
    tf.margin_top = Inches(0.05)
    tf.margin_bottom = Inches(0.05)
    for idx, item in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.line_spacing = spacing
        p.alignment = align
        p.space_after = Pt(space_after)
        if isinstance(item, str):
            _add_formatted_runs(p, item, font_size=size, color=color, bold=bold)
        elif isinstance(item, tuple):
            txt, opts = item
            p.alignment = opts.get("align", align)
            p.space_after = Pt(opts.get("space_after", space_after))
            _add_formatted_runs(
                p, txt,
                font_size=opts.get("size", size),
                color=opts.get("color", color),
                bold=opts.get("bold", bold),
                italic=opts.get("italic", False),
            )
    return tb


def _add_chrome(slide, theme: SlideTheme, tag: str, title: str, footer_left: str, slide_no: int) -> None:
    _rect(slide, 0, 0, 13.333, 0.72, _rgb(theme.header_bg))
    _rect(slide, 0, 0.72, 13.333, 0.05, _rgb(theme.accent))
    pill = _rect(slide, 0.25, 0.11, 2.35, 0.50, _rgb(theme.accent), rounded=True)
    pill.adjustments[0] = 0.25
    _textbox(
        slide, 0.25, 0.11, 2.35, 0.50,
        [(tag, {"size": 18, "color": WHITE, "bold": True, "align": PP_ALIGN.CENTER, "space_after": 0})],
        valign=MSO_ANCHOR.MIDDLE,
    )
    _textbox(
        slide, 2.75, 0.06, 10.35, 0.60,
        [(title, {"size": 28, "color": _rgb(theme.title_fg), "bold": True, "space_after": 0})],
        valign=MSO_ANCHOR.MIDDLE,
    )
    _rect(slide, 0.30, 7.14, 12.733, 0.015, _rgb(theme.border))
    _textbox(
        slide, 0.30, 7.15, 10.6, 0.32,
        [(footer_left, {"size": 13, "color": _rgb(theme.muted_fg), "space_after": 0})],
        valign=MSO_ANCHOR.MIDDLE,
    )
    _textbox(
        slide, 11.4, 7.15, 1.63, 0.32,
        [(f"Trang {slide_no}", {"size": 13, "color": _rgb(theme.header_bg if theme.key != 'chalkboard' else theme.accent2), "bold": True, "align": PP_ALIGN.RIGHT, "space_after": 0})],
        valign=MSO_ANCHOR.MIDDLE,
    )


def _add_picture_fit(slide, image_path: Path, box_l: float, box_t: float, box_w: float, box_h: float, border_col: RGBColor):
    _rect(slide, box_l, box_t, box_w, box_h, WHITE, border=border_col, border_pt=1.25, rounded=True)
    from PIL import Image

    with Image.open(image_path) as im:
        iw, ih = im.size
    pad = 0.14
    scale = min((box_w - 2 * pad) / max(1, iw), (box_h - 2 * pad) / max(1, ih))
    dw, dh = iw * scale, ih * scale
    pic = slide.shapes.add_picture(
        str(image_path),
        Inches(box_l + (box_w - dw) / 2),
        Inches(box_t + (box_h - dh) / 2),
        width=Inches(dw),
        height=Inches(dh),
    )
    return pic


def _clean_char_len(s: str) -> int:
    return len(re.sub(r"\$|\\[a-zA-Z]+|[\^*_{}]", "", s or ""))


def _paginate_lines(lines: list[str], chars_per_line: int, max_lines: int) -> list[list[str]]:
    pages: list[list[str]] = []
    cur: list[str] = []
    used = 0
    for ln in lines:
        need = max(1, math.ceil(_clean_char_len(ln) / max(18, chars_per_line)))
        if cur and used + need > max_lines:
            pages.append(cur)
            cur = [ln]
            used = need
        else:
            cur.append(ln)
            used += need
    if cur:
        pages.append(cur)
    return pages or [[]]


def generate_pptx_from_tex(
    tex_content: str,
    base_dir: Path,
    output_pptx: Path,
    teacher: str,
    unit: str,
    grade: str,
    mode: str = "de_cuong_de_thi",
    theme_key: str = "navy_academic",
    deck_title: str = "",
) -> Path:
    """Sinh file PowerPoint (.pptx) chuẩn Hợp đồng Trợ lý Thiên (30pt, Native Equation, 5 theme, 2 chế độ, hiệu ứng từng bước)."""
    theme = THEMES.get(theme_key, THEMES["navy_academic"])
    mode_label = PPT_MODES.get(mode, PPT_MODES["de_cuong_de_thi"])

    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    title_final = (deck_title or "").strip() or (
        f"BÀI GIẢNG ĐIỆN TỬ MÔN TOÁN — {grade.upper()}"
        if mode == "bai_giang"
        else f"ĐỀ CƯƠNG & ĐỀ KIỂM TRA MÔN TOÁN — {grade.upper()}"
    )
    footer_left = f"{unit}  |  GV: {teacher}  |  {grade}"

    def new_slide(bg_rgb: RGBColor | None = None, notes: str = ""):
        s = prs.slides.add_slide(blank)
        fill = s.background.fill
        fill.solid()
        fill.fore_color.rgb = bg_rgb or _rgb(theme.bg)
        if notes:
            s.notes_slide.notes_text_frame.text = notes
        return s

    # --- 1. TRANG BÌA (chuẩn ppt_engine_30pt.py) ---
    s_cov = new_slide(_rgb(theme.cover_bg), notes=f"Trang bìa: {title_final} — GV: {teacher}")
    _rect(s_cov, 0, 0, 0.32, 7.5, _rgb(theme.accent2))
    badge = _rect(s_cov, 0.85, 0.65, 6.8, 0.58, _rgb(theme.accent), rounded=True)
    badge.adjustments[0] = 0.2
    _textbox(
        s_cov, 0.85, 0.65, 6.8, 0.58,
        [(f"{unit.upper()}  •  {grade.upper()}", {"size": 21, "color": WHITE, "bold": True, "align": PP_ALIGN.CENTER, "space_after": 0})],
        valign=MSO_ANCHOR.MIDDLE,
    )
    _textbox(
        s_cov, 0.85, 1.65, 11.8, 2.4,
        [
            (mode_label.upper(), {"size": 32, "color": _rgb(theme.accent2), "bold": True, "space_after": 12}),
            (title_final, {"size": 44, "color": WHITE, "bold": True, "space_after": 0}),
        ],
        spacing=1.15,
    )
    _rect(s_cov, 0.85, 4.45, 11.6, 0.04, _rgb(theme.accent2))
    _textbox(
        s_cov, 0.85, 4.78, 11.6, 1.25,
        [
            ("Trình chiếu 30pt  •  Công thức Native Equation  •  Hiệu ứng từng bước",
             {"size": 28, "color": RGBColor(219, 234, 254), "space_after": 14}),
            (f"Giáo viên thực hiện: {teacher}  |  {unit}",
             {"size": 24, "color": RGBColor(203, 213, 225), "space_after": 0}),
        ],
    )
    slide_no = 1

    questions = parse_questions(tex_content)
    bottom_sols = _extract_bottom_solutions(tex_content)

    # Nếu là Bài giảng điện tử -> thêm slide Mục tiêu & Tiến trình
    if mode == "bai_giang":
        slide_no += 1
        s_obj = new_slide(notes="Giới thiệu mục tiêu tiết học. Cho HS đọc nhanh 1 phút.")
        _add_chrome(s_obj, theme, "KHỞI ĐỘNG", "Mục tiêu & Tiến trình tiết học", footer_left, slide_no)
        _rect(s_obj, 0.30, 0.88, 12.73, 5.15, _rgb(theme.card_bg), border=_rgb(theme.border), rounded=True)
        bullets = [
            "• Nắm vững kiến thức trọng tâm và phương pháp giải từng dạng toán.",
            "• Rèn luyện kỹ năng trình bày bài giải chặt chẽ, chính xác.",
            "• Trình tự: Giao nhiệm vụ → HS thực hiện → GV chốt → ✎ GHI BÀI.",
        ]
        tb = _textbox(s_obj, 0.50, 1.05, 12.33, 4.85, bullets, size=30, color=_rgb(theme.body_fg), spacing=1.22, space_after=16)
        ghi_box = _rect(s_obj, 0.30, 6.16, 12.73, 0.86, EMERALD_BG, border=EMERALD, border_pt=2.0, rounded=True)
        _textbox(
            s_obj, 0.48, 6.20, 12.35, 0.78,
            [("✎ GHI BÀI: Ghi chép phần chốt kiến thức sau khi hoàn thành nhiệm vụ.", {"size": 28, "color": EMERALD, "bold": True, "space_after": 0})],
            valign=MSO_ANCHOR.MIDDLE,
        )
        anims = [{"spid": tb.shape_id, "mode": "para", "p_start": i, "p_end": i} for i in range(len(bullets))]
        anims.append({"spid": ghi_box.shape_id, "mode": "shape"})
        apply_slide_animations(s_obj, anims)

    ex_num = 0
    bt_num = 0
    for q in questions:
        parts = _extract_question_parts(q.body, base_dir)
        stem = parts["stem"]
        choices = parts["choices"]
        img = parts["image"]
        sol_text = bottom_sols.get(q.index) or parts["inline_sol"]

        # ===== A. CÂU TRẮC NGHIỆM (1 SLIDE TRỌN VẸN VỚI 4 THẺ 2×2 + ĐÁP ÁN CLICK HIỆN) =====
        if choices:
            ex_num += 1
            slide_no += 1
            ans_list = [f"**{lbl}.** {txt}" for lbl, txt, ok in choices if ok]
            ans_str = "; ".join(ans_list) if ans_list else "(Chưa đánh dấu đáp án)"
            s = new_slide(notes=f"Câu {ex_num} (Trắc nghiệm). Đáp án đúng: {ans_str}")
            tag = "CỦNG CỐ" if mode == "bai_giang" else "TRẮC NGHIỆM"
            _add_chrome(s, theme, tag, f"Câu {ex_num}", footer_left, slide_no)

            # Khung Đề bài phía trên (hiện sẵn, 30pt đậm, Native Equation)
            clen = _clean_char_len(stem)
            stmt_h = 1.05 if clen <= 70 else (1.48 if clen <= 140 else 1.85)
            _rect(s, 0.30, 0.86, 12.73, stmt_h, _rgb(theme.stem_bg), border=_rgb(theme.accent), border_pt=1.8, rounded=True)
            _textbox(
                s, 0.46, 0.90, 12.40, stmt_h - 0.08,
                [(stem, {"size": 30, "color": _rgb(theme.body_fg), "bold": True, "space_after": 0})],
                valign=MSO_ANCHOR.MIDDLE, spacing=1.08,
            )

            top_y = 0.86 + stmt_h + 0.14
            ans_h = 0.76
            grid_bottom = 7.02 - ans_h - 0.12
            grid_h = max(2.2, grid_bottom - top_y)
            has_img = img is not None and img.is_file()
            grid_w = 8.10 if has_img else 12.73

            # Xếp 4 thẻ A, B, C, D dạng 2x2 gọn đẹp (hoặc 4 hàng nếu phương án rất dài)
            max_opt_len = max((_clean_char_len(t) for _, t, _ in choices), default=0)
            anims: list[dict] = []

            if max_opt_len <= 42 and not (has_img and max_opt_len > 26):
                # Lưới 2x2
                gap = 0.14
                cw = (grid_w - gap) / 2
                ch = (grid_h - gap) / 2
                for idx_c, (lbl, txt, _ok) in enumerate(choices[:4]):
                    r_i, c_i = divmod(idx_c, 2)
                    x = 0.30 + c_i * (cw + gap)
                    y = top_y + r_i * (ch + gap)
                    _rect(s, x, y, cw, ch, _rgb(theme.card_bg), border=_rgb(theme.border), border_pt=1.4, rounded=True)
                    _textbox(
                        s, x + 0.14, y + 0.06, cw - 0.28, ch - 0.12,
                        [(f"**{lbl}.** {txt}", {"size": 28 if max_opt_len > 28 else 30, "color": _rgb(theme.body_fg), "space_after": 0})],
                        valign=MSO_ANCHOR.MIDDLE, spacing=1.06,
                    )
            else:
                # 4 hàng ngang full chiều rộng (không bao giờ tràn)
                gap = 0.10
                ch = (grid_h - gap * 3) / 4
                for idx_c, (lbl, txt, _ok) in enumerate(choices[:4]):
                    y = top_y + idx_c * (ch + gap)
                    _rect(s, 0.30, y, grid_w, ch, _rgb(theme.card_bg), border=_rgb(theme.border), border_pt=1.4, rounded=True)
                    _textbox(
                        s, 0.44, y + 0.04, grid_w - 0.28, ch - 0.08,
                        [(f"**{lbl}.** {txt}", {"size": 26 if max_opt_len > 55 else 28, "color": _rgb(theme.body_fg), "space_after": 0})],
                        valign=MSO_ANCHOR.MIDDLE, spacing=1.04,
                    )

            if has_img and img is not None:
                pic = _add_picture_fit(s, img, 8.58, top_y, 4.45, grid_h, _rgb(theme.border))
                anims.append({"spid": pic.shape_id, "mode": "shape"})

            # Thanh chốt đáp án đúng — Click mới hiện!
            ans_box = _rect(s, 0.30, 7.02 - ans_h, 12.73, ans_h, EMERALD_BG, border=EMERALD, border_pt=2.0, rounded=True)
            tf_a = ans_box.text_frame
            tf_a.word_wrap = True
            tf_a.vertical_anchor = MSO_ANCHOR.MIDDLE
            tf_a.margin_left = Inches(0.18)
            tf_a.margin_right = Inches(0.18)
            pa = tf_a.paragraphs[0]
            pa.space_after = Pt(0)
            _add_formatted_runs(pa, f"✓ Đáp án đúng: {ans_str}", font_size=30, color=EMERALD, bold=True)
            anims.append({"spid": ans_box.shape_id, "mode": "shape"})
            apply_slide_animations(s, anims)
            continue

        # ===== B. CÂU TỰ LUẬN (CHUẨN add_problem_slide: ĐỀ BÀI TRÊN, CÁC Ý/BƯỚC HIỆN TỪNG CLICK, HÌNH BÊN PHẢI) =====
        bt_num += 1
        raw_lines = [ln.strip() for ln in stem.splitlines() if ln.strip()]
        lead_stmt = raw_lines[0] if raw_lines else f"Bài {bt_num}"
        sub_lines = raw_lines[1:] if len(raw_lines) > 1 else []

        has_img = img is not None and img.is_file()
        chars_lim = 36 if has_img else 58
        pages = _paginate_lines(sub_lines, chars_lim, 6) if sub_lines else [[]]

        for p_idx, page_lines in enumerate(pages, start=1):
            slide_no += 1
            suffix = f" (tiếp {p_idx}/{len(pages)})" if len(pages) > 1 else ""
            s = new_slide(notes=f"Bài {bt_num}{suffix}. Giao nhiệm vụ cho HS đọc đề và thảo luận trước khi chốt lời giải.")
            tag = "VÍ DỤ / LUYỆN TẬP" if mode == "bai_giang" else "TỰ LUẬN"
            _add_chrome(s, theme, tag, f"Bài {bt_num}{suffix}", footer_left, slide_no)

            lead_len = _clean_char_len(lead_stmt)
            stmt_h = 0.96 if (p_idx > 1 or lead_len <= 70) else (1.42 if lead_len <= 145 else 1.88)
            _rect(s, 0.30, 0.86, 12.73, stmt_h, _rgb(theme.stem_bg), border=_rgb(theme.accent), border_pt=1.8, rounded=True)
            _textbox(
                s, 0.46, 0.90, 12.40, stmt_h - 0.08,
                [(lead_stmt, {"size": 28 if lead_len > 140 else 30, "color": _rgb(theme.body_fg), "bold": True, "space_after": 0})],
                valign=MSO_ANCHOR.MIDDLE, spacing=1.06,
            )

            cur_y = 0.86 + stmt_h + 0.12
            body_h = 7.04 - cur_y
            show_img = has_img and p_idx == 1 and img is not None
            body_w = 8.05 if show_img else 12.73

            anims: list[dict] = []
            if page_lines:
                _rect(s, 0.30, cur_y, body_w, body_h, _rgb(theme.card_bg), border=_rgb(theme.border), rounded=True)
                tb = _textbox(
                    s, 0.48, cur_y + 0.10, body_w - 0.32, body_h - 0.18,
                    page_lines, size=30, color=_rgb(theme.body_fg), spacing=1.14, space_after=12,
                )
                for i in range(len(page_lines)):
                    anims.append({"spid": tb.shape_id, "mode": "para", "p_start": i, "p_end": i})

            if show_img and img is not None:
                pic = _add_picture_fit(s, img, 8.53, cur_y, 4.50, body_h, _rgb(theme.border))
                anims.append({"spid": pic.shape_id, "mode": "shape"})

            apply_slide_animations(s, anims)

        # Slide Hướng dẫn giải chi tiết (nếu có lời giải cuối file hoặc \loigiai)
        if sol_text:
            sol_lines = [ln.strip() for ln in sol_text.splitlines() if ln.strip()]
            sol_pages = _paginate_lines(sol_lines, 58, 6)
            for s_idx, sp in enumerate(sol_pages, start=1):
                slide_no += 1
                suffix = f" ({s_idx}/{len(sol_pages)})" if len(sol_pages) > 1 else ""
                s_sol = new_slide(notes=f"Hướng dẫn giải Bài {bt_num}{suffix}.")
                _add_chrome(s_sol, theme, "LỜI GIẢI", f"Hướng dẫn giải — Bài {bt_num}{suffix}", footer_left, slide_no)

                has_ghi = mode == "bai_giang" and s_idx == len(sol_pages)
                card_h = 5.15 if has_ghi else 6.14
                _rect(s_sol, 0.30, 0.88, 12.73, card_h, _rgb(theme.card_bg), border=_rgb(theme.border), rounded=True)
                tb_s = _textbox(
                    s_sol, 0.48, 0.98, 12.38, card_h - 0.16,
                    sp, size=30, color=_rgb(theme.body_fg), spacing=1.12, space_after=10,
                )
                anims_s = [{"spid": tb_s.shape_id, "mode": "para", "p_start": i, "p_end": i} for i in range(len(sp))]
                if has_ghi:
                    gb = _rect(s_sol, 0.30, 6.16, 12.73, 0.86, EMERALD_BG, border=EMERALD, border_pt=2.0, rounded=True)
                    tf_g = gb.text_frame
                    tf_g.vertical_anchor = MSO_ANCHOR.MIDDLE
                    tf_g.margin_left = Inches(0.16)
                    pg = tf_g.paragraphs[0]
                    pg.space_after = Pt(0)
                    _add_formatted_runs(pg, "✎ GHI BÀI: Ghi lại các bước trình bày chuẩn vào vở.", font_size=28, color=EMERALD, bold=True)
                    anims_s.append({"spid": gb.shape_id, "mode": "shape"})
                apply_slide_animations(s_sol, anims_s)

    output_pptx.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(output_pptx))
    return output_pptx
