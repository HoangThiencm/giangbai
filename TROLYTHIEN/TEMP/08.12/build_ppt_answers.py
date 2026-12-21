# -*- coding: utf-8 -*-
import os, sys, re, math
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

# Import verified exam specs from our generators (avoid re-running generators by importing functions/data safely)
# Note: generate_5_de_toan6.py and generate_5_de_toan9.py run at top level if imported directly,
# so we load only the EXAMS / EXAMS_9 AST or execute them cleanly. Better: extract EXAMS & EXAMS_9 cleanly via exec with a guard,
# OR parse from the generated .docx? No, exec-ing just the EXAMS dict slice from each script is 100% instant and exact!

def load_var_from_script(script_path, var_name):
    with open(script_path, 'r', encoding='utf-8') as f:
        src = f.read()
    # Slice from "EXAMS = [" or "EXAMS_9 = [" to "for spec in "
    m = re.search(rf'^({var_name}\s*=\s*\[.*?)(?=^for spec in )', src, flags=re.M | re.S)
    assert m, f"Could not find {var_name} in {script_path}"
    ns = {}
    exec(m.group(1), ns)
    return ns[var_name]

EXAMS_6 = load_var_from_script(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan6\generate_5_de_toan6.py', 'EXAMS')
EXAMS_9 = load_var_from_script(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan9\generate_5_de_toan9.py', 'EXAMS_9')

FIG6_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan6\figs')
FIG9_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\bo_5_de_toan9\figs')
OUT6 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_6_HKI_2026_2027\Dap_An_Bo_5_De_Toan_6_HKI_2026_2027.pptx')
OUT9 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_9_HKI_2026_2027\Dap_An_Bo_5_De_Toan_9_HKI_2026_2027.pptx')

# ==============================================================================
# LATEX -> CLEAN 30pt UNICODE MATH CONVERTER FOR POWERPOINT
# ==============================================================================
SUP_MAP = str.maketrans('0123456789', '⁰¹²³⁴⁵⁶⁷⁸⁹')

def _replace_fracs(s):
    # Handle nested/simple \frac{num}{den}
    while r'\frac{' in s:
        idx = s.find(r'\frac{')
        # parse num
        i = idx + 6
        depth = 1
        while i < len(s) and depth > 0:
            if s[i] == '{': depth += 1
            elif s[i] == '}': depth -= 1
            i += 1
        num = s[idx + 6 : i - 1]
        if i < len(s) and s[i] == '{':
            j = i + 1
            depth = 1
            while j < len(s) and depth > 0:
                if s[j] == '{': depth += 1
                elif s[j] == '}': depth -= 1
                j += 1
            den = s[i + 1 : j - 1]
            # Parenthesize if compound
            n_str = f"({num})" if any(op in num for op in ['+', '-']) and not (num.startswith('(') and num.endswith(')')) else num
            d_str = f"({den})" if any(op in den for op in ['+', '-', '·', ' ']) and not (den.startswith('(') and den.endswith(')')) else den
            rep = f"{n_str}/{d_str}"
            s = s[:idx] + rep + s[j:]
        else:
            break
    return s

def _replace_roots(s):
    s = re.sub(r'\\sqrt\[3\]\{([^{}]+)\}', lambda m: f"∛({m.group(1)})" if len(m.group(1)) > 2 else f"∛{m.group(1)}", s)
    while r'\sqrt{' in s:
        s = re.sub(r'\\sqrt\{([^{}]+)\}', lambda m: f"√({m.group(1)})" if any(c in m.group(1) for c in '+-· ') else f"√{m.group(1)}", s)
    return s

def latex_to_ppt(text):
    def conv_math(m):
        c = m.group(1)
        # Cases system of equations
        c = re.sub(r'\\begin\{cases\}(.*?)\\end\{cases\}',
                   lambda mm: '{ ' + ' ;  '.join(p.strip() for p in mm.group(1).split(r'\\')) + ' }',
                   c, flags=re.S)
        c = c.replace(r'\text{ }', ' ')
        c = re.sub(r'\\text\{([^{}]*)\}', r'\1', c)
        c = c.replace(r'\mathbb{N}^*', 'ℕ*').replace(r'\mathbb{N}', 'ℕ').replace(r'\mathbb{Z}', 'ℤ')
        c = re.sub(r'\\widehat\{([^{}]+)\}', r'∠\1', c)
        c = re.sub(r'\\wideparen\{([^{}]+)\}', r'cung \1', c)
        c = _replace_roots(c)
        c = _replace_fracs(c)
        c = c.replace(r'\cdot', ' · ').replace(r'\times', ' × ').replace(r'\pm', '±').replace(r'\%', '%').replace(r'\mid', ' | ').replace(r'\cap', ' ∩ ').replace(r'\alpha', 'α').replace(r'\beta', 'β')
        c = c.replace(r'\le', ' ≤ ').replace(r'\ge', ' ≥ ').replace(r'\ne', ' ≠ ')
        c = c.replace(r'\approx', ' ≈ ').replace(r'\Rightarrow', ' ⇒ ')
        c = c.replace(r'\notin', ' ∉ ').replace(r'\in', ' ∈ ')
        c = c.replace(r'\vdots', ' ⋮ ').replace(r'\perp', ' ⊥ ')
        c = c.replace(r'\triangle', '△').replace(r'\pi', 'π')
        c = c.replace(r'^\circ', '°').replace(r'\dots', '…')
        c = c.replace(r'\{', '{').replace(r'\}', '}')
        c = c.replace(r'\left', '').replace(r'\right', '')
        c = c.replace(r'\sin', 'sin').replace(r'\cos', 'cos').replace(r'\tan', 'tan').replace(r'\cot', 'cot')
        # Subscripts like S_{\triangle MAB} or S_q
        c = re.sub(r'_\{([^{}]+)\}', r'(\1)', c)
        c = re.sub(r'_([A-Za-z0-9])', r'\1', c)
        # Superscripts ^2, ^3, ^{...}
        c = re.sub(r'\^\{([0-9]+)\}', lambda mm: mm.group(1).translate(SUP_MAP), c)
        c = re.sub(r'\^([0-9])', lambda mm: mm.group(1).translate(SUP_MAP), c)
        # Clean spacing
        c = re.sub(r'\s+', ' ', c).strip()
        return c

    out = re.sub(r'\$([^$]+)\$', conv_math, text)
    out = out.replace('  ', ' ')
    assert '$' not in out and '\\' not in out, f"Unconverted LaTeX left: {out}"
    return out

# ==============================================================================
# POWERPOINT STYLING HELPERS (16:9 Widescreen, STRICT 30pt Body Font!)
# ==============================================================================
NAVY   = RGBColor(0x1B, 0x36, 0x5D)
BLUE   = RGBColor(0x2E, 0x86, 0xC1)
SKY    = RGBColor(0x5B, 0x9B, 0xD5)
GOLD   = RGBColor(0xD4, 0x88, 0x06)
RED    = RGBColor(0xC0, 0x39, 0x2B)
GREEN  = RGBColor(0x1E, 0x84, 0x49)
DARK   = RGBColor(0x1A, 0x20, 0x2C)
MUTED  = RGBColor(0x5D, 0x6D, 0x7E)
BG_SL  = RGBColor(0xF8, 0xFA, 0xFC)
WHITE  = RGBColor(0xFF, 0xFF, 0xFF)
TINT   = RGBColor(0xEB, 0xF5, 0xFB)

FONT_NAME = "Times New Roman"

def new_deck():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    return prs

def set_bg(slide, rgb):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = rgb

def add_cover_slide(prs, grade_str):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(sl, NAVY)
    # Accent bar
    bar = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.8), Inches(1.45), Inches(11.73), Inches(0.12))
    bar.fill.solid(); bar.fill.fore_color.rgb = GOLD; bar.line.fill.background()

    tb = sl.shapes.add_textbox(Inches(0.8), Inches(1.85), Inches(11.73), Inches(4.5))
    tf = tb.text_frame; tf.word_wrap = True
    p0 = tf.paragraphs[0]; p0.alignment = PP_ALIGN.CENTER
    r0 = p0.add_run(); r0.text = "TRƯỜNG THCS TRẦN PHÚ — TỔ TOÁN – TIN"
    r0.font.name = FONT_NAME; r0.font.size = Pt(30); r0.font.bold = True; r0.font.color.rgb = RGBColor(0xFB, 0xE7, 0xC6)

    p1 = tf.add_paragraph(); p1.alignment = PP_ALIGN.CENTER; p1.space_before = Pt(28)
    r1 = p1.add_run(); r1.text = f"ĐÁP ÁN CHI TIẾT BỘ 5 ĐỀ KIỂM TRA CUỐI HKI"
    r1.font.name = FONT_NAME; r1.font.size = Pt(38); r1.font.bold = True; r1.font.color.rgb = WHITE

    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER; p2.space_before = Pt(20)
    r2 = p2.add_run(); r2.text = f"MÔN {grade_str.upper()} (ĐỀ 1 – ĐỀ 5)"
    r2.font.name = FONT_NAME; r2.font.size = Pt(34); r2.font.bold = True; r2.font.color.rgb = RGBColor(0x85, 0xC1, 0xE9)

    p3 = tf.add_paragraph(); p3.alignment = PP_ALIGN.CENTER; p3.space_before = Pt(36)
    r3 = p3.add_run(); r3.text = "Năm học: 2026 – 2027   |   GV: Hoàng Tấn Thiên"
    r3.font.name = FONT_NAME; r3.font.size = Pt(30); r3.font.italic = True; r3.font.color.rgb = WHITE

def add_exam_divider(prs, exam_label, grade_str):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    set_bg(sl, RGBColor(0x1F, 0x4E, 0x79))
    # Centered pill
    pill = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(3.2), Inches(2.0), Inches(6.93), Inches(3.4))
    pill.fill.solid(); pill.fill.fore_color.rgb = WHITE
    pill.line.color.rgb = GOLD; pill.line.width = Pt(3)
    tf = pill.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE

    p0 = tf.paragraphs[0]; p0.alignment = PP_ALIGN.CENTER
    r0 = p0.add_run(); r0.text = f"ĐÁP ÁN CHI TIẾT"
    r0.font.name = FONT_NAME; r0.font.size = Pt(32); r0.font.bold = True; r0.font.color.rgb = BLUE

    p1 = tf.add_paragraph(); p1.alignment = PP_ALIGN.CENTER; p1.space_before = Pt(12)
    r1 = p1.add_run(); r1.text = f"{exam_label} — {grade_str.upper()}"
    r1.font.name = FONT_NAME; r1.font.size = Pt(42); r1.font.bold = True; r1.font.color.rgb = NAVY

    p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER; p2.space_before = Pt(12)
    r2 = p2.add_run(); r2.text = "Kiểm tra cuối Học kì I (2026 – 2027)"
    r2.font.name = FONT_NAME; r2.font.size = Pt(30); r2.font.italic = True; r2.font.color.rgb = MUTED

def add_header_footer(sl, title_text, pt_badge, footer_left):
    set_bg(sl, BG_SL)
    # Header bar
    hdr = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(1.02))
    hdr.fill.solid(); hdr.fill.fore_color.rgb = NAVY; hdr.line.fill.background()
    tb = sl.shapes.add_textbox(Inches(0.45), Inches(0.16), Inches(10.2), Inches(0.75))
    tf = tb.text_frame; tf.word_wrap = True; tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    r = p.add_run(); r.text = title_text
    r.font.name = FONT_NAME; r.font.size = Pt(30); r.font.bold = True; r.font.color.rgb = WHITE

    if pt_badge:
        bdg = sl.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.85), Inches(0.18), Inches(2.05), Inches(0.66))
        bdg.fill.solid(); bdg.fill.fore_color.rgb = GOLD; bdg.line.fill.background()
        btf = bdg.text_frame; btf.vertical_anchor = MSO_ANCHOR.MIDDLE
        bp = btf.paragraphs[0]; bp.alignment = PP_ALIGN.CENTER
        br = bp.add_run(); br.text = pt_badge
        br.font.name = FONT_NAME; br.font.size = Pt(28); br.font.bold = True; br.font.color.rgb = WHITE

    # Subtle bottom line & footer
    line = sl.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.45), Inches(7.05), Inches(12.43), Inches(0.03))
    line.fill.solid(); line.fill.fore_color.rgb = SKY; line.line.fill.background()
    ftb = sl.shapes.add_textbox(Inches(0.45), Inches(7.08), Inches(12.43), Inches(0.36))
    fp = ftb.text_frame.paragraphs[0]
    fr = fp.add_run(); fr.text = f"Trường THCS Trần Phú  |  {footer_left}  |  GV: Hoàng Tấn Thiên"
    fr.font.name = FONT_NAME; fr.font.size = Pt(14); fr.font.color.rgb = MUTED

def add_mcq_slide(prs, exam_label, grade_str, mcq_ans):
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(sl, f"{exam_label} — I. PHẦN TRẮC NGHIỆM (12 câu)", "3,0 điểm", f"{grade_str} – HKI 2026-2027")

    # Subtitle
    tb = sl.shapes.add_textbox(Inches(0.5), Inches(1.18), Inches(12.3), Inches(0.65))
    p = tb.text_frame.paragraphs[0]; p.alignment = PP_ALIGN.CENTER
    r = p.add_run(); r.text = "Mỗi câu trả lời đúng được 0,25 điểm"
    r.font.name = FONT_NAME; r.font.size = Pt(30); r.font.italic = True; r.font.bold = True; r.font.color.rgb = BLUE

    # Two stacked 2x7 tables (Câu 1-6 & Câu 7-12) so every cell is comfortably 30pt!
    for block_idx, (start_q, top_in) in enumerate([(0, 2.0), (6, 4.45)]):
        tbl_shape = sl.shapes.add_table(2, 7, Inches(0.55), Inches(top_in), Inches(12.23), Inches(2.05))
        tbl = tbl_shape.table
        tbl.columns[0].width = Inches(2.45)
        for ci in range(1, 7):
            tbl.columns[ci].width = Inches((12.23 - 2.45) / 6)
        hdrs = ["Câu"] + [str(start_q + i + 1) for i in range(6)]
        vals = ["Đáp án"] + mcq_ans[start_q : start_q + 6]
        for ci in range(7):
            for ri, txt in enumerate([hdrs[ci], vals[ci]]):
                cell = tbl.cell(ri, ci)
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                cell.fill.solid()
                if ri == 0:
                    cell.fill.fore_color.rgb = NAVY
                elif ci == 0:
                    cell.fill.fore_color.rgb = RGBColor(0xE8, 0xEE, 0xF5)
                else:
                    cell.fill.fore_color.rgb = WHITE if (ci % 2 == 1) else TINT
                cp = cell.text_frame.paragraphs[0]
                cp.alignment = PP_ALIGN.CENTER
                cr = cp.add_run(); cr.text = txt
                cr.font.name = FONT_NAME; cr.font.size = Pt(30); cr.font.bold = True
                if ri == 0:
                    cr.font.color.rgb = WHITE
                elif ci == 0:
                    cr.font.color.rgb = NAVY
                else:
                    cr.font.color.rgb = RED

def estimate_lines(items, chars_per_line=46):
    total = 0
    for txt, pt in items:
        for seg in txt.split('\n'):
            full = f"• {seg} ({pt} đ)"
            total += max(1, math.ceil(len(full) / chars_per_line))
    return total

def add_tl_slide(prs, title_text, pt_badge, footer_left, entries, fig_path=None):
    """entries: list of (sub_heading_or_None, [(clean_line, pt_str), ...])"""
    sl = prs.slides.add_slide(prs.slide_layouts[6])
    add_header_footer(sl, title_text, pt_badge, footer_left)

    box_w = Inches(8.15) if fig_path else Inches(12.35)
    tb = sl.shapes.add_textbox(Inches(0.5), Inches(1.18), box_w, Inches(5.75))
    tf = tb.text_frame; tf.word_wrap = True

    first_p = True
    for sub_hd, steps in entries:
        if sub_hd:
            p = tf.paragraphs[0] if first_p else tf.add_paragraph()
            first_p = False
            p.space_before = Pt(6 if tf.paragraphs[0] != p else 0)
            p.space_after = Pt(4)
            r = p.add_run(); r.text = sub_hd
            r.font.name = FONT_NAME; r.font.size = Pt(30); r.font.bold = True; r.font.color.rgb = BLUE

        for line_txt, pt_str in steps:
            for s_i, seg in enumerate(line_txt.split('\n')):
                p = tf.paragraphs[0] if first_p else tf.add_paragraph()
                first_p = False
                p.space_before = Pt(3)
                p.space_after = Pt(4)
                r1 = p.add_run(); r1.text = ("• " if s_i == 0 else "  ") + seg
                r1.font.name = FONT_NAME; r1.font.size = Pt(30); r1.font.color.rgb = DARK
                if s_i == len(line_txt.split('\n')) - 1 and pt_str:
                    r2 = p.add_run(); r2.text = f"  [{pt_str}đ]"
                    r2.font.name = FONT_NAME; r2.font.size = Pt(30); r2.font.bold = True; r2.font.color.rgb = GREEN

    if fig_path and os.path.exists(fig_path):
        # Place crisp figure on right panel
        sl.shapes.add_picture(fig_path, Inches(8.85), Inches(1.65), width=Inches(4.05))

def build_ppt_deck(exams, grade_str, fig_dir, out_path):
    prs = new_deck()
    add_cover_slide(prs, grade_str)

    for spec in exams:
        lbl = spec['label_upper']
        add_exam_divider(prs, lbl, grade_str)
        add_mcq_slide(prs, lbl, grade_str, spec['mcq_ans'])

        # Group tl_rows by main Bài number (Bài 1, Bài 2, Bài 3, Bài 4, Bài 5)
        groups = {}
        order = []
        for row_lbl, steps in spec['tl_rows']:
            clean_lbl = row_lbl.replace('\n', ' ')
            main_bai = clean_lbl.split()[0] + ' ' + clean_lbl.split()[1][:1] # e.g. "Bài 1"
            if main_bai not in groups:
                groups[main_bai] = []
                order.append(main_bai)
            clean_steps = [(latex_to_ppt(t), p) for t, p in steps]
            groups[main_bai].append((clean_lbl, clean_steps))

        for main_bai in order:
            sub_list = groups[main_bai]
            # Decide if we show a figure on Bài 4 or Bài 5
            fig_path = None
            if main_bai == "Bài 4" and spec.get('b4_fig'):
                fig_path = os.path.join(fig_dir, spec['b4_fig'])
            elif main_bai == "Bài 5" and spec.get('b5_fig'):
                fig_path = os.path.join(fig_dir, spec['b5_fig'])

            max_lines = 7 if fig_path else 8
            cpl = 31 if fig_path else 46

            # Pack sub-items into slides without EVER overflowing 30pt!
            cur_entries = []
            cur_lines = 0
            part_no = 1
            slides_for_bai = []

            for sub_lbl, steps in sub_list:
                # Split individual steps if a single sub_lbl has many steps (e.g. Bài 3 or Bài 4b)
                need = 1 + estimate_lines(steps, cpl)
                if cur_entries and cur_lines + need > max_lines:
                    slides_for_bai.append(cur_entries)
                    cur_entries = []
                    cur_lines = 0
                if need > max_lines:
                    # Split steps across 2 slides
                    half = math.ceil(len(steps) / 2)
                    slides_for_bai.append([(sub_lbl, steps[:half])])
                    slides_for_bai.append([(sub_lbl + " (tiếp)", steps[half:])])
                else:
                    cur_entries.append((sub_lbl, steps))
                    cur_lines += need
            if cur_entries:
                slides_for_bai.append(cur_entries)

            for idx_s, entries in enumerate(slides_for_bai):
                suffix = f" ({idx_s+1}/{len(slides_for_bai)})" if len(slides_for_bai) > 1 else ""
                # Compute total points shown on this slide
                tot_pt = 0.0
                for _, stps in entries:
                    for _, ps in stps:
                        tot_pt += float(ps.replace(',', '.'))
                badge = f"{tot_pt:.2f}".rstrip('0').rstrip('.').replace('.', ',') + " đ"
                add_tl_slide(
                    prs,
                    f"{lbl} — {main_bai}{suffix}",
                    badge,
                    f"{grade_str} – HKI 2026-2027",
                    entries,
                    fig_path=fig_path
                )

    prs.save(out_path)
    print(f"Saved PPT ({len(prs.slides)} slides, 30pt): {out_path}")

if __name__ == '__main__':
    build_ppt_deck(EXAMS_6, "Toán 6", FIG6_DIR, OUT6)
    build_ppt_deck(EXAMS_9, "Toán 9", FIG9_DIR, OUT9)
