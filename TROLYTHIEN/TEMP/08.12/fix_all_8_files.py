# -*- coding: utf-8 -*-
import os, re, shutil, zipfile
from PIL import Image
from docx import Document
from docx.shared import Pt, Inches
from docx.oxml.ns import qn

SRC_DIR = r"TROLYTHIEN\4_DUYET_DE\Dau_vao\08.12-Tham dinh Tin hoc"
OUT_DIR = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua"
OUT_HS = os.path.join(OUT_DIR, "Ban_Phat_HS")
IMG_DIR = r"TROLYTHIEN\TEMP\08.12\fixed_img"
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(OUT_HS, exist_ok=True)

# Trim tiny blue text residue at top of tin6_cau7_clean.png
im6 = Image.open(os.path.join(IMG_DIR, "tin6_cau7_clean.png"))
im6 = im6.crop((0, 10, im6.width, im6.height))
im6.save(os.path.join(IMG_DIR, "tin6_cau7_clean.png"))

def set_cell_text(cell, text, bold=None, align=None):
    # Preserve first paragraph & run style where possible
    p = cell.paragraphs[0]
    for extra in cell.paragraphs[1:]:
        extra._element.getparent().remove(extra._element)
    font_name, font_size, was_bold = "Times New Roman", Pt(11), False
    if p.runs:
        r0 = p.runs[0]
        if r0.font.name: font_name = r0.font.name
        if r0.font.size: font_size = r0.font.size
        if r0.bold is not None: was_bold = r0.bold
    p.text = ""
    lines = text.split("\n")
    for li, line in enumerate(lines):
        tp = p if li == 0 else cell.add_paragraph()
        if align is not None:
            tp.alignment = align
        r = tp.add_run(line)
        r.font.name = font_name
        r.font.size = font_size
        r.bold = was_bold if bold is None else bold

def unique_cells(row):
    out, prev = [], None
    for c in row.cells:
        if prev is not None and c._tc is prev:
            continue
        prev = c._tc
        out.append(c)
    return out

def replace_media_in_docx(docx_path, replacements):
    """replacements: dict { 'word/media/image1.png': 'local/path.png' }"""
    tmp = docx_path + ".tmp"
    with zipfile.ZipFile(docx_path, 'r') as zin, zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            if item.filename in replacements:
                with open(replacements[item.filename], 'rb') as f:
                    zout.writestr(item, f.read())
            else:
                zout.writestr(item, zin.read(item.filename))
    os.replace(tmp, docx_path)

# =====================================================================
# PART 1: FIX 4 MATRIX & SPEC FILES
# =====================================================================

# --- 1. MT - Tin 6 ---
def fix_mt_tin6():
    src = os.path.join(SRC_DIR, "MT - Tin 6 Thi HKI.docx")
    dst = os.path.join(OUT_DIR, "MT - Tin 6 Thi HKI_Chuan_Hoa.docx")
    doc = Document(src)
    t1 = doc.tables[0]
    # Table 1 rows R3..R10 (8 lessons), R11=Tong, R12=Ti le %, R13=Ti le chung
    # Unique cell indices per data row:
    # 0:TT, 1:ND, 2:DVKT, 3:NB_CH, 4:NB_T, 5:TH_CH, 6:TH_T, 7:VD_CH, 8:VD_T, 9:VDC_CH, 10:VDC_T, 11:TN, 12:TL, 13:Time, 14:%
    row_updates = {
        3:  ("1TN", "1", "1TN", "1", "", "", "", "", "2TN", "", "2", "22.5%"),
        4:  ("2TN", "2", "1TNĐS", "2", "", "", "", "", "3TN", "", "4", "22.5%"),
        5:  ("1TN", "1", "1TNĐS", "2", "", "", "", "", "2TN", "", "3", "22.5%"),
        6:  ("2TN", "2", "2TN", "2", "", "", "", "", "4TN", "", "4", "22.5%"),
        7:  ("3TN", "3", "1TNĐS", "2", "", "", "", "", "4TN", "", "5", "22.5%"),
        8:  ("3TN", "3", "", "", "", "", "", "", "3TN", "", "3", "55%"),
        9:  ("2TN", "2", "1TN\n1TNĐS", "3", "1TL", "10", "", "", "4TN", "1TL", "15", "55%"),
        10: ("2TN", "2", "", "", "", "", "1TL", "7", "2TN", "1TL", "9", "55%"),
    }
    for ri, vals in row_updates.items():
        cs = unique_cells(t1.rows[ri])
        # cs[3..14] = 12 cells
        for offset, val in enumerate(vals):
            if 3 + offset < len(cs):
                # skip merged % cells except first row of each CD
                if offset == 11 and ri in (4, 5, 7, 9, 10):
                    continue
                set_cell_text(cs[3 + offset], val)
    # R11: Tong -> 0:Tong, 1:16, 2:16, 3:8, 4:12, 5:1, 6:10, 7:1, 8:7, 9:24, 10:2, 11:45, 12:10
    cs11 = unique_cells(t1.rows[11])
    tong_vals = ["16", "16", "8", "12", "1", "10", "1", "7", "24", "2", "45", "10"]
    for i, v in enumerate(tong_vals):
        if 1 + i < len(cs11):
            set_cell_text(cs11[1 + i], v)

    # Table 2 (Ban dac ta): sync counts & YCCD
    t2 = doc.tables[1]
    spec_updates = {
        2: ("Nhận biết:\n- Nhận biết được thông tin và dữ liệu.\nThông hiểu:\n- Nêu được ví dụ minh hoạ tầm quan trọng của thông tin.", "1TN", "1TN", "", ""),
        3: ("Nhận biết:\n- Biết được các hoạt động cơ bản trong quá trình xử lí thông tin.\nThông hiểu:\n- Nêu được ví dụ minh hoạ cụ thể cho thu thập, lưu trữ, xử lí và truyền thông tin.", "2TN", "1TNĐS", "", ""),
        4: ("Nhận biết:\n- Biết được tên và độ lớn các đơn vị đo dung lượng thông tin (Byte, KB, MB, GB).\nThông hiểu:\n- Hiểu cách biểu diễn thông tin trong máy tính bằng dãy bit.", "1TN", "1TNĐS", "", ""),
        5: ("Nhận biết:\n- Biết được các thành phần chủ yếu của mạng máy tính.\nThông hiểu:\n- Hiểu lợi ích của mạng máy tính trong thực tế.", "2TN", "2TN", "", ""),
        6: ("Nhận biết:\n- Biết Internet là gì và các đặc điểm cơ bản của Internet.\nThông hiểu:\n- Hiểu được những lợi ích chính của Internet.", "3TN", "1TNĐS", "", ""),
        7: ("Nhận biết:\n- Trình bày được sơ lược các khái niệm WWW, website, địa chỉ website, trình duyệt, siêu liên kết.", "3TN", "", "", ""),
        8: ("Nhận biết:\n- Biết công dụng của máy tìm kiếm, từ khoá.\nThông hiểu:\n- Xác định được từ khoá ứng với mục đích tìm kiếm cho trước.\nVận dụng:\n- Vận dụng tìm kiếm, lưu trữ và khai thác thông tin trên Internet phục vụ học tập.", "2TN", "1TN\n1TNĐS", "1TL", ""),
        9: ("Nhận biết:\n- Biết thư điện tử, tài khoản và thành phần địa chỉ thư điện tử.\nVận dụng cao:\n- Phân tích ưu, nhược điểm và vận dụng sử dụng thư điện tử an toàn, hiệu quả trong tình huống thực tế.", "2TN", "", "", "1TL"),
    }
    for ri, (yccd, nb, th, vd, vdc) in spec_updates.items():
        cs = unique_cells(t2.rows[ri])
        # R2..R9 unique cells: 0:TT, 1:ND, 2:DVKT, 3:YCCD, 4:NB, 5:TH, 6:VD, 7:VDC
        set_cell_text(cs[3], yccd)
        set_cell_text(cs[4], nb)
        set_cell_text(cs[5], th)
        set_cell_text(cs[6], vd)
        set_cell_text(cs[7], vdc)

    doc.save(dst)
    print("FIXED:", dst)

# --- 2. MT - Tin 7 ---
def fix_mt_tin7():
    src = os.path.join(SRC_DIR, "MT - Tin 7 Thi HKI.docx")
    dst = os.path.join(OUT_DIR, "MT - Tin 7 Thi HKI_Chuan_Hoa.docx")
    doc = Document(src)
    t1 = doc.tables[0]
    # Fix %Tong diem for CD1 (R3 -> 30%) and CD2 (R6 -> 10%)
    set_cell_text(unique_cells(t1.rows[3])[-1], "30%")
    set_cell_text(unique_cells(t1.rows[6])[-1], "10%")
    # Fix typo in R10: hổ trợ -> hỗ trợ
    for c in unique_cells(t1.rows[10]):
        if "hổ trợ" in c.text:
            set_cell_text(c, c.text.replace("hổ trợ", "hỗ trợ"))
    # Fix R12 & R13: 60 -> 70, 40 -> 30
    for ri in (12, 13):
        for c in unique_cells(t1.rows[ri]):
            t = c.text.strip()
            if t == "60": set_cell_text(c, "70")
            elif t == "40": set_cell_text(c, "30")

    # Fix Table 2 (Ban dac ta)
    t2 = doc.tables[1]
    # R4 (Bai 3): add VD YCCD
    cs4 = unique_cells(t2.rows[4])
    if "Vận dụng" not in cs4[3].text:
        set_cell_text(cs4[3], cs4[3].text.strip() + "\nVận dụng:\n– Thực hiện được các thao tác quản lí tệp và thư mục (đổi tên, sao chép, di chuyển, xóa) trong tình huống thực tế.")
    # R9 (Bai 8): fix hổ trợ -> hỗ trợ & add VDC YCCD
    cs9 = unique_cells(t2.rows[9])
    set_cell_text(cs9[2], cs9[2].text.replace("hổ trợ", "hỗ trợ"))
    if "Vận dụng cao" not in cs9[3].text:
        set_cell_text(cs9[3], cs9[3].text.strip() + "\nVận dụng cao:\n– Vận dụng linh hoạt các hàm tính toán để giải quyết bài toán thực tế trên trang tính.")
    # Delete extra empty row R10 (only "4 | Chủ đề 4 (E)")
    if len(unique_cells(t2.rows[10])) <= 2 or not any(c.text.strip() for c in unique_cells(t2.rows[10])[2:]):
        t2._tbl.remove(t2.rows[10]._tr)

    # Remove old 2025-2026 exam after Table 3 (signature block)
    sig_tbl_el = doc.tables[2]._tbl
    body = doc.element.body
    found = False
    to_remove = []
    for child in list(body):
        if found:
            if child.tag.endswith('sectPr'):
                continue
            to_remove.append(child)
        elif child is sig_tbl_el:
            found = True
    for el in to_remove:
        body.remove(el)

    doc.save(dst)
    print("FIXED:", dst)

# --- 3. MT - Tin 8 ---
def fix_mt_tin8():
    src = os.path.join(SRC_DIR, "MT - Tin 8 Thi HKI.docx")
    dst = os.path.join(OUT_DIR, "MT - Tin 8 Thi HKI_Chuan_Hoa.docx")
    doc = Document(src)
    t1 = doc.tables[0]
    # Standardize R8 name to match Phu luc 3
    for c in unique_cells(t1.rows[8]):
        if "Trực quan hoá dữ liệu" in c.text:
            set_cell_text(c, "Trình bày dữ liệu bằng biểu đồ")

    # Fix Table 2 (Ban dac ta)
    t2 = doc.tables[1]
    # R15: fix Biét -> Biết, fill col 0
    cs15 = unique_cells(t2.rows[15])
    if not cs15[0].text.strip():
        set_cell_text(cs15[0], "Chủ đề 4:\nỨng dụng Tin học")
    set_cell_text(cs15[2], cs15[2].text.replace("Biét", "Biết"))
    # R17: 5TN -> 4TN, 1TNĐS
    cs17 = unique_cells(t2.rows[17])
    if cs17[4].text.strip() == "5TN":
        set_cell_text(cs17[4], "4TN\n1TNĐS")
    # R18 (Bang tinh VD): 1TL -> 2TL (matching Ma tran R7 + R8)
    cs18 = unique_cells(t2.rows[18])
    set_cell_text(cs18[5], "2TL")
    # R19 (Bang tinh VDC): clear 1TL (since Ma tran has 0 VDC in Bang tinh)
    cs19 = unique_cells(t2.rows[19])
    set_cell_text(cs19[6], "")
    # R20 (Soan thao van ban): move 1TL from VD (col 5) to VDC (col 6), update Muc do to "Nhận biết / Vận dụng cao"
    cs20 = unique_cells(t2.rows[20])
    set_cell_text(cs20[1], "Nhận biết /\nVận dụng cao")
    set_cell_text(cs20[5], "")
    set_cell_text(cs20[6], "1TL")
    # Delete blank row R16
    if not any(c.text.strip() for c in unique_cells(t2.rows[16])):
        t2._tbl.remove(t2.rows[16]._tr)

    doc.save(dst)
    print("FIXED:", dst)

# --- 4. MT - Tin 9 ---
def fix_mt_tin9():
    src = os.path.join(SRC_DIR, "MT - Tin 9 Thi HKI.docx")
    dst = os.path.join(OUT_DIR, "MT - Tin 9 Thi HKI_Chuan_Hoa.docx")
    doc = Document(src)
    t1 = doc.tables[0]
    # R5: sữ dụng -> sử dụng
    for c in unique_cells(t1.rows[5]):
        if "sữ dụng" in c.text:
            set_cell_text(c, c.text.replace("sữ dụng", "sử dụng"))
    # R8 (Tong): col VDC (index 7 in unique_cells: 0:Tong, 1:16, 2:16, 3:12, 4:12, 5:1, 6:7, 7:2, 8:10...) -> 2 -> 1
    cs8 = unique_cells(t1.rows[8])
    if cs8[7].text.strip() == "2":
        set_cell_text(cs8[7], "1")
    # R9 (Ti le %): VD 10 -> 20, VDC 20 -> 10 (matching Ban dac ta 20% - 10% and 40-30-20-10)
    cs9 = unique_cells(t1.rows[9])
    # unique_cells R9: 0:Ti le %, 1:40, 2:30, 3:10, 4:20, 5:70, 6:30, 7:100, 8:100%
    if cs9[3].text.strip() == "10" and cs9[4].text.strip() == "20":
        set_cell_text(cs9[3], "20")
        set_cell_text(cs9[4], "10")

    # Table 2 (Ban dac ta)
    t2 = doc.tables[1]
    for ri in range(2, 7):
        for c in unique_cells(t2.rows[ri]):
            t = c.text
            nt = t.replace("sữ dụng", "sử dụng").replace("Sữ dụng", "Sử dụng").replace("minh hoạ..", "minh hoạ.")
            if nt != t:
                set_cell_text(c, nt)
    # R6 (Bai 10a): add VDC YCCD
    cs6 = unique_cells(t2.rows[6])
    if "Vận dụng cao" not in cs6[3].text:
        set_cell_text(cs6[3], cs6[3].text.strip() + "\nVận dụng cao:\n- Giải thích và vận dụng hàm COUNTIF kết hợp điều kiện so sánh hoặc tham chiếu ô để giải quyết bài toán thực tế.")

    doc.save(dst)
    print("FIXED:", dst)


# =====================================================================
# PART 2: FIX 4 REVIEW OUTLINE FILES (+ STUDENT HANDOUT VERSIONS)
# =====================================================================

def set_para_underline_letter(para, underline_on):
    """Toggle underline on the option letter (e.g. A., B., a), d)) at start of paragraph."""
    for r in para.runs:
        if r.text.strip():
            # Apply to first 1-2 non-empty runs covering letter + dot/paren
            if underline_on:
                r.underline = True
            else:
                r.underline = False
            if any(ch in r.text for ch in ('.', ')')) or len(r.text.strip()) >= 2:
                break

def strip_all_option_underlines(doc):
    """Create student version: remove underline from A./B./C./D. and a)/b)/c)/d) answers."""
    for p in doc.paragraphs:
        t = p.text.strip()
        if re.match(r'^([A-D]\.|[a-d]\))', t):
            for r in p.runs:
                if r.underline:
                    r.underline = False

def replace_in_para_runs(p, old, new):
    if old not in p.text:
        return False
    # Try single-run replacement first to preserve formatting
    for r in p.runs:
        if old in r.text:
            r.text = r.text.replace(old, new)
            return True
    # Fallback: rebuild preserving first run font
    full = p.text.replace(old, new)
    fn = p.runs[0].font.name if p.runs and p.runs[0].font.name else "Times New Roman"
    fs = p.runs[0].font.size if p.runs and p.runs[0].font.size else Pt(13)
    b = p.runs[0].bold if p.runs else None
    p.text = ""
    r = p.add_run(full)
    r.font.name = fn
    r.font.size = fs
    r.bold = b
    return True

# --- 5. DE CUONG TIN 6 ---
def fix_dc_tin6():
    src = os.path.join(SRC_DIR, "DE  CUONG TIN 6 - HKI - 2026-2027.docx")
    dst = os.path.join(OUT_DIR, "DE CUONG TIN 6 - HKI - 2026-2027_Chuan_Hoa.docx")
    dst_hs = os.path.join(OUT_HS, "DE CUONG TIN 6 - HKI - 2026-2027 (Ban HS).docx")
    doc = Document(src)
    in_p2 = False
    cur_q2 = ""
    for p in doc.paragraphs:
        t = p.text.strip()
        if "PHẦN II" in t: in_p2 = True
        if "PHẦN III" in t: in_p2 = False
        if in_p2 and t.startswith("Câu "): cur_q2 = t[:10]

        # Fix Câu 3c cut-off sentence
        if t.startswith("c) Chính phủ của các quốc gia") and not t.endswith("Internet."):
            p.runs[-1].text = p.runs[-1].text.rstrip() + " Internet."

        # Fix Câu 4d wrong underline in Phần II
        if in_p2 and cur_q2.startswith("Câu 4") and t.startswith("d)"):
            for r in p.runs:
                r.underline = False

        # Fix typos in Phần III
        replace_in_para_runs(p, "virut", "vi-rút")
        replace_in_para_runs(p, "có thế", "có thể")
        replace_in_para_runs(p, "hơn, Các thiết bị", "hơn. Các thiết bị")
        replace_in_para_runs(p, "Câu 26. :", "Câu 26:")
        replace_in_para_runs(p, "Câu 1 :", "Câu 1:")

    doc.save(dst)
    # Replace image1.png with clean cropped image
    replace_media_in_docx(dst, {"word/media/image1.png": os.path.join(IMG_DIR, "tin6_cau7_clean.png")})
    # Student version
    doc_hs = Document(dst)
    strip_all_option_underlines(doc_hs)
    doc_hs.save(dst_hs)
    print("FIXED:", dst)

# --- 6. DE CUONG TIN 7 ---
def fix_dc_tin7():
    src = os.path.join(SRC_DIR, "DE  CUONG TIN 7 - HKI - 2026-2027.docx")
    dst = os.path.join(OUT_DIR, "DE CUONG TIN 7 - HKI - 2026-2027_Chuan_Hoa.docx")
    dst_hs = os.path.join(OUT_HS, "DE CUONG TIN 7 - HKI - 2026-2027 (Ban HS).docx")
    doc = Document(src)

    in_p2 = False
    p2_first_q_fixed = False
    c13_c_para = None
    in_c13 = False

    for p in doc.paragraphs:
        t = p.text.strip()
        # 1. Fix Title TIN 6 -> TIN 7
        if "ĐỀ CƯƠNG TIN 6" in t:
            replace_in_para_runs(p, "ĐỀ CƯƠNG TIN 6", "ĐỀ CƯƠNG TIN 7")

        # Track Câu 13
        if t.startswith("Câu 13:"): in_c13 = True
        elif t.startswith("Câu 14:"): in_c13 = False
        if in_c13 and t.startswith("C."):
            c13_c_para = p

        # Fix Câu 22C and 25A
        replace_in_para_runs(p, "Mạng xã hội chỉ có một mặt tốt vì có rất nhiều nhược điểm.", "Mạng xã hội chỉ có mặt tốt, không có nhược điểm.")
        replace_in_para_runs(p, "a*b*b+.2a*a*b+b*b", "a*b*b+2a*a*b+b*b")

        # Fix Phần II numbering (first Câu 4 -> Câu 1)
        if "PHẦN II" in t: in_p2 = True
        if "PHẦN III" in t: in_p2 = False
        if in_p2 and not p2_first_q_fixed and t.startswith("Câu 4:"):
            replace_in_para_runs(p, "Câu 4:", "Câu 1:")
            p2_first_q_fixed = True

        # Fix Phần III Câu 2 missing '=' and Câu 3 G9 -> G7
        replace_in_para_runs(p, "Ví dụ: SUM(A1:A7)", "Ví dụ: =SUM(A1:A7)")
        replace_in_para_runs(p, "Công thức ô G9 là =SUM(D9:F9)", "Công thức ô G7 là =SUM(D7:F7)")

    # Insert missing D. Căn đều hai bên. after Câu 13 C.
    if c13_c_para is not None:
        new_p = doc.add_paragraph()
        r = new_p.add_run("D. Căn đều hai bên.")
        r.font.name = "Times New Roman"
        r.font.size = Pt(13)
        c13_c_para._p.addnext(new_p._p)

    doc.save(dst)
    # Replace image1.png (Cau 12) and image4.png (TL Cau 3)
    replace_media_in_docx(dst, {
        "word/media/image1.png": os.path.join(IMG_DIR, "tin7_cau12_clean.png"),
        "word/media/image4.png": os.path.join(IMG_DIR, "tin7_tl3_clean.png"),
    })
    doc_hs = Document(dst)
    strip_all_option_underlines(doc_hs)
    doc_hs.save(dst_hs)
    print("FIXED:", dst)

# --- 7. DE CUONG TIN 8 ---
def fix_dc_tin8():
    src = os.path.join(SRC_DIR, "DE  CUONG TIN 8 - HKI - 2026-2027.docx")
    dst = os.path.join(OUT_DIR, "DE CUONG TIN 8 - HKI - 2026-2027_Chuan_Hoa.docx")
    dst_hs = os.path.join(OUT_HS, "DE CUONG TIN 8 - HKI - 2026-2027 (Ban HS).docx")
    doc = Document(src)

    in_c16 = False
    in_c26 = False
    in_p2 = False
    in_p2_c8 = False
    c20_d_para = None
    c21_prompt_para = None
    prev_para = None
    to_delete = []

    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("Câu 16:"): in_c16 = True
        elif t.startswith("Câu 17:"): in_c16 = False

        # Fix Câu 16 answer: un-underline A, underline D
        if in_c16:
            if t.startswith("A."):
                for r in p.runs: r.underline = False
            elif t.startswith("D."):
                set_para_underline_letter(p, True)

        # Locate Câu 20 D (contains image5) and Câu 21 prompt
        if t.startswith("D. Biểu đồ đường."):
            c20_d_para = p
        if t.startswith("Dựa vào bảng dưới đây"):
            c21_prompt_para = p

        # Fix Câu 25 arrows & Imager
        if "Insert" in t and ("Imager" in t or "Picture" in t or "Shapes" in t):
            replace_in_para_runs(p, "Insert  Imager", "Insert → Images")
            replace_in_para_runs(p, "Insert  Picture", "Insert → Pictures")
            replace_in_para_runs(p, "Insert  Shapes", "Insert → Shapes")
            replace_in_para_runs(p, "Insert  Symbol", "Insert → Symbol")

        # Fix Câu 26 option ordering (A/C -> A/B, B/D -> C/D)
        if t.startswith("Câu 26."): in_c26 = True
        elif "PHẦN II" in t: in_c26 = False
        if in_c26 and t.startswith("A. Footer"):
            p.text = ""
            r = p.add_run("A. Footer                        ")
            r.font.name = "Times New Roman"; r.font.size = Pt(13)
            r2 = p.add_run("B")
            r2.font.name = "Times New Roman"; r2.font.size = Pt(13); r2.underline = True
            r3 = p.add_run(". Header")
            r3.font.name = "Times New Roman"; r3.font.size = Pt(13)
        elif in_c26 and t.startswith("B. Header"):
            p.text = ""
            r = p.add_run("C. Page Number               D. Đáp án khác")
            r.font.name = "Times New Roman"; r.font.size = Pt(13)

        # Phần II fixes
        if "PHẦN II" in t: in_p2 = True
        if "PHẦN III" in t: in_p2 = False
        # Stray dot paragraph in Câu 2 Phần II
        if in_p2 and t == "." and prev_para is not None:
            if prev_para.runs:
                prev_para.runs[-1].text = prev_para.runs[-1].text.rstrip() + "."
            to_delete.append(p)
            continue

        if in_p2 and t.startswith("Câu 8:"):
            replace_in_para_runs(p, "Câu 8:", "Câu 7:")
            in_p2_c8 = True
        elif in_p2 and t.startswith("Câu "):
            in_p2_c8 = False

        if in_p2_c8:
            replace_in_para_runs(p, "có cột ý nghĩa", "có một ý nghĩa")
            if t.startswith("d)"):
                set_para_underline_letter(p, True)

        # Phần III fixes
        replace_in_para_runs(p, "Shoft & Filter", "Sort & Filter")
        replace_in_para_runs(p, "chọn lệnh Soft", "chọn lệnh Sort")
        replace_in_para_runs(p, "Soft by", "Sort by")
        replace_in_para_runs(p, "InsertPicture", "Insert → Pictures")
        replace_in_para_runs(p, "Chọn hình  Insert", "Chọn hình → Insert")

        prev_para = p

    # Move drawing from c20_d_para to a new paragraph right after c21_prompt_para
    if c20_d_para is not None and c21_prompt_para is not None:
        drawings = list(c20_d_para._p.iter(qn('w:drawing')))
        if drawings:
            img_p = doc.add_paragraph()
            for dr in drawings:
                run_el = dr.getparent()
                img_p._p.append(run_el)
            c21_prompt_para._p.addnext(img_p._p)

    for p in to_delete:
        p._element.getparent().remove(p._element)

    doc.save(dst)
    doc_hs = Document(dst)
    strip_all_option_underlines(doc_hs)
    doc_hs.save(dst_hs)
    print("FIXED:", dst)

# --- 8. DE CUONG TIN 9 ---
def fix_dc_tin9():
    src = os.path.join(SRC_DIR, "DE  CUONG TIN 9 - HKI - 2026-2027.docx")
    dst = os.path.join(OUT_DIR, "DE CUONG TIN 9 - HKI - 2026-2027_Chuan_Hoa.docx")
    dst_hs = os.path.join(OUT_HS, "DE CUONG TIN 9 - HKI - 2026-2027 (Ban HS).docx")
    doc = Document(src)

    in_c24 = False
    in_c25 = False
    c25_replaced_lines = 0

    def set_two_opts(p, left_lbl, left_txt, left_u, right_lbl, right_txt, right_u):
        p.text = ""
        for idx, (lbl, txt, u) in enumerate([(left_lbl, left_txt, left_u), (right_lbl, right_txt, right_u)]):
            if idx == 1:
                sp = p.add_run("\t")
                sp.font.name = "Times New Roman"; sp.font.size = Pt(13)
            r1 = p.add_run(lbl)
            r1.font.name = "Times New Roman"; r1.font.size = Pt(13); r1.underline = u
            r2 = p.add_run(txt)
            r2.font.name = "Times New Roman"; r2.font.size = Pt(13)

    for p in doc.paragraphs:
        t = p.text.strip()
        # Fix Câu 5, 6, 12, 13, 21, 23 inverted A/C - B/D layout
        if t.startswith("A. Kết nối toàn cầu") and "C. Cảm thụ" in t:
            set_two_opts(p, "A", ". Kết nối toàn cầu với tốc độ cao.", False, "B", ". Lưu trữ dữ liệu với dung lượng lớn.", False)
        elif t.startswith("B. Lưu trữ dữ liệu") and "D. Tính toán" in t:
            set_two_opts(p, "C", ". Cảm thụ văn học.", True, "D", ". Tính toán nhanh.", False)

        elif t.startswith("A. Tạo ra thông tin") and "C. Tăng nguy cơ" in t:
            set_two_opts(p, "A", ". Tạo ra thông tin sai lệch và tin tức giả mạo.", False, "B", ". Rác thải từ những sản phẩm công nghệ lỗi thời.", True)
        elif t.startswith("B. Rác thải từ") and "D. Bạo lực" in t:
            set_two_opts(p, "C", ". Tăng nguy cơ thất nghiệp.", False, "D", ". Bạo lực mạng.", False)

        elif t.startswith("A. 1.") and "C. 3." in t and "B. 2." in t:
            p.text = ""
            for lbl, txt, u in [("A", ". 1.          ", False), ("B", ". 2.          ", False), ("C", ". 3.          ", False), ("D", ". 4.", True)]:
                r1 = p.add_run(lbl); r1.font.name = "Times New Roman"; r1.font.size = Pt(13); r1.underline = u
                r2 = p.add_run(txt); r2.font.name = "Times New Roman"; r2.font.size = Pt(13)

        elif t.startswith("A. Tính sử dụng được.") and "C. Tính cập nhật." in t:
            set_two_opts(p, "A", ". Tính sử dụng được.", False, "B", ". Tính hấp dẫn.", True)
        elif t.startswith("B. Tính hấp dẫn.") and "D. Tính đầy đủ." in t:
            set_two_opts(p, "C", ". Tính cập nhật.", False, "D", ". Tính đầy đủ.", False)

        elif t.startswith("A. Gây ra các vấn đề") and "C. Thách thức" in t:
            set_two_opts(p, "A", ". Gây ra các vấn đề về cột sống.", False, "B", ". Suy giảm sự sáng tạo.", False)
        elif t.startswith("B. Suy giảm sự sáng tạo.") and "D. Nguy cơ trầm cảm" in t:
            set_two_opts(p, "C", ". Thách thức về an ninh dữ liệu.", False, "D", ". Nguy cơ trầm cảm và lo lắng.", True)

        elif t.startswith("A. Internet Banking.") and "C. Học online." in t:
            set_two_opts(p, "A", ". Internet Banking.", False, "B", ". Mua sắm trực tuyến.", False)
        elif t.startswith("B. Mua sắm trực tuyến.") and "D. Tổ chức đánh bạc" in t:
            set_two_opts(p, "C", ". Học online.", False, "D", ". Tổ chức đánh bạc trực tuyến.", True)

        # Fix Câu 24 answer: un-underline B, underline A
        if t.startswith("Câu 24:"): in_c24 = True
        elif t.startswith("Câu 25:"): in_c24 = False
        if in_c24:
            if t.startswith("A."): set_para_underline_letter(p, True)
            elif t.startswith("B."):
                for r in p.runs: r.underline = False

        # Replace Câu 25 (out of Matrix scope) with Bài 9a Data Validation question
        if t.startswith("Câu 25:"):
            in_c25 = True
            p.text = ""
            r1 = p.add_run("Câu 25: "); r1.font.name = "Times New Roman"; r1.font.size = Pt(13); r1.bold = True
            r2 = p.add_run("Để mở hộp thoại xác thực dữ liệu (Data Validation) trong phần mềm bảng tính, em chọn dải lệnh nào?")
            r2.font.name = "Times New Roman"; r2.font.size = Pt(13)
        elif t.startswith("Câu 26:"):
            in_c25 = False
        elif in_c25:
            if c25_replaced_lines == 0:
                set_two_opts(p, "A", ". Home.", False, "B", ". Insert.", False)
                c25_replaced_lines += 1
            elif c25_replaced_lines == 1:
                set_two_opts(p, "C", ". Data.", True, "D", ". View.", False)
                c25_replaced_lines += 1

        # Fix Câu 27 & 28
        replace_in_para_runs(p, "chức năng năng gì?", "chức năng gì?")
        replace_in_para_runs(p, "D. xlsx.", "D. .xlsx.")
        if t.startswith("A. .docx.") and "D. xlsx." not in t and "xlsx." in t:
            replace_in_para_runs(p, "xlsx.", ".xlsx.")

        # Fix Câu 30 curly quotes -> straight Excel quotes & uppercase COUNTIF
        if "Countif(A2:A7," in t:
            replace_in_para_runs(p, '= Countif(A2:A7,”>1000”)', '=COUNTIF(A2:A7,">1000")')
        if "Countif(A1:A5,C3)" in t:
            replace_in_para_runs(p, "= Countif(A1:A5,C3)", "=COUNTIF(A1:A5,C3)")
        if "Countif(Range,criteria)" in t:
            replace_in_para_runs(p, "= Countif(Range,criteria)", "=COUNTIF(Range, criteria)")

        # Fix Câu 31 explanation
        replace_in_para_runs(p, "có giá trị số như ô C3", "có giá trị bằng giá trị tại ô C3")

    doc.save(dst)
    doc_hs = Document(dst)
    strip_all_option_underlines(doc_hs)
    doc_hs.save(dst_hs)
    print("FIXED:", dst)

if __name__ == "__main__":
    fix_mt_tin6()
    fix_mt_tin7()
    fix_mt_tin8()
    fix_mt_tin9()
    fix_dc_tin6()
    fix_dc_tin7()
    fix_dc_tin8()
    fix_dc_tin9()
    print("ALL 8 FILES + 4 STUDENT HANDOUTS GENERATED SUCCESSFULLY!")
