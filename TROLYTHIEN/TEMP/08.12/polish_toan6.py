import os
import docx
from docx.shared import Pt
import win32com.client
import fitz

dc_path = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_6\ĐỀ_CƯƠNG_CKI_TOÁN_6_2026-2027_Chuan_Hoa.docx')
mt_path = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_6\MA_TRAN_CKI_TOAN_6_2026_2027_Chuan_Hoa.docx')

# 1. Fix Đề cương P116: unbold '-2' and clean stray space before '.'
doc_dc = docx.Document(dc_path)
p116 = doc_dc.paragraphs[116]
assert 'B. -2' in p116.text, f"Unexpected P116: {p116.text}"
p116.runs[3].text = 'B.'
p116.runs[4].text = ' -2°C.'
doc_dc.save(dc_path)
print("Saved DC fix:", repr(p116.text))

# 2. Fix Ma trận: bold-italic edited cells in Bản đặc tả + align Hoàng Tấn Thiên signature
doc_mt = docx.Document(mt_path)
bdt = doc_mt.tables[2]
for (ri, ci) in [(12, 6), (20, 6), (22, 5)]:
    cell = bdt.rows[ri].cells[ci]
    for p in cell.paragraphs:
        for r in p.runs:
            if r.text.strip():
                r.bold = True
                r.italic = True

sig_tbl = doc_mt.tables[-1]
# Match R0C2 (which has P0 + 1 blank P1) and R1C2 (which has 1 blank P0 + P1 name)
c00 = sig_tbl.rows[0].cells[0]
p_blank1 = c00.add_paragraph('')
p_blank1.paragraph_format.space_before = c00.paragraphs[0].paragraph_format.space_before

c10 = sig_tbl.rows[1].cells[0]
p_name = c10.paragraphs[0]
p_blank2 = p_name.insert_paragraph_before('')
p_blank2.paragraph_format.space_before = p_name.paragraph_format.space_before

doc_mt.save(mt_path)
print("Saved MT fixes.")

# 3. Export both to PDF via Word COM and render touched pages
out_dir = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\toan6_verify')
os.makedirs(out_dir, exist_ok=True)
dc_pdf = os.path.join(out_dir, 'DC_check2.pdf')
mt_pdf = os.path.join(out_dir, 'MT_check2.pdf')

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    for src, dst in [(dc_path, dc_pdf), (mt_path, mt_pdf)]:
        d = word.Documents.Open(src, ReadOnly=True)
        d.ExportAsFixedFormat(dst, 17)
        d.Close(False)
finally:
    word.Quit()

# Render DC page 5 and MT pages 6, 7, 8
for prefix, pdf_path, pages in [('DC2', dc_pdf, [5]), ('MT2', mt_pdf, [6, 7, 8])]:
    pdf = fitz.open(pdf_path)
    print(f"{prefix}: total pages = {len(pdf)}")
    for pno in pages:
        if pno <= len(pdf):
            pix = pdf[pno - 1].get_pixmap(dpi=150)
            out_png = os.path.join(out_dir, f'{prefix}_p{pno:02d}.png')
            pix.save(out_png)
            print("  Rendered:", out_png)
    pdf.close()
