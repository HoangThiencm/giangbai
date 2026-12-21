import os, shutil, pathlib
import win32com.client
import pymupdf

ROOT = pathlib.Path(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12')
TMP_PDF = pathlib.Path(r'TROLYTHIEN\TEMP\14.12\pdf_tmp')
TMP_PDF.mkdir(parents=True, exist_ok=True)

STEP_DIRS = [
    (ROOT / 'DE CHINH THUC', '3_DE_CHINH_THUC'),
    (ROOT / 'DE DU PHONG',   '4_DE_DU_PHONG'),
    (ROOT / 'DE HOÀ NHẬP',   '5_DE_HOA_NHAP'),
]
PACK = ROOT / 'DE THI HOC KY 1 - DA PHAN BIEN'

word = win32com.client.DispatchEx('Word.Application')
word.Visible = False
word.DisplayAlerts = 0

locked_files = []
try:
    for sdir, sub_name in STEP_DIRS:
        for docx_p in sorted(sdir.glob('*.docx')):
            if docx_p.name.startswith('~$'): continue
            pdf_p = docx_p.with_suffix('.pdf')
            tmp_out = TMP_PDF / pdf_p.name
            if tmp_out.exists():
                tmp_out.unlink()

            doc = word.Documents.Open(str(docx_p.resolve()), ReadOnly=True)
            doc.ExportAsFixedFormat(str(tmp_out.resolve()), 17)
            doc.Close(False)

            d = pymupdf.open(str(tmp_out))
            n = len(d)
            d.close()

            status = ""
            try:
                shutil.copy2(tmp_out, pdf_p)
            except PermissionError:
                locked_files.append(str(pdf_p))
                status = " [LOCKED IN VIEWER - synced to PACK]"

            print(f"{sub_name:16s} | {pdf_p.name:58s} | {n} pages{status}")

            # Sync both .docx and .pdf to DE THI HOC KY 1 - DA PHAN BIEN
            for g in ['6', '7', '8', '9']:
                if f'TOAN {g}' in docx_p.name:
                    dest_dir = PACK / f'TOAN {g}' / sub_name
                    dest_dir.mkdir(parents=True, exist_ok=True)
                    try:
                        shutil.copy2(docx_p, dest_dir / docx_p.name)
                    except PermissionError:
                        locked_files.append(str(dest_dir / docx_p.name))
                    try:
                        shutil.copy2(tmp_out, dest_dir / pdf_p.name)
                    except PermissionError:
                        locked_files.append(str(dest_dir / pdf_p.name))
                    break
finally:
    word.Quit()

# Render Toán 7 Chính thức (both pages) from TMP_PDF for visual QA
t7_pdf = TMP_PDF / 'KIEM TRA CUOI KY 1 - TOAN 7.pdf'
d = pymupdf.open(str(t7_pdf))
out_qa = pathlib.Path(r'TROLYTHIEN\TEMP\14.12\qa_margin_tab')
out_qa.mkdir(parents=True, exist_ok=True)
for i, page in enumerate(d):
    pix = page.get_pixmap(dpi=150)
    pix.save(str(out_qa / f't7_ct_p{i+1}.png'))
d.close()
print("LOCKED:", locked_files)
print("SYNC & QA RENDER COMPLETE!")
