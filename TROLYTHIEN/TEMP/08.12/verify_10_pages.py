# -*- coding: utf-8 -*-
import os, win32com.client, pymupdf

VER_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\08.12\verify_10_exams')
os.makedirs(VER_DIR, exist_ok=True)

d6 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_6_HKI_2026_2027')
d9 = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Bo_5_De_Toan_9_HKI_2026_2027')

targets = [(f"T6_D{i}", os.path.join(d6, f"De_{i}_Toan_6_HKI_2026_2027.docx")) for i in range(1, 6)] + \
          [(f"T9_D{i}", os.path.join(d9, f"De_{i}_Toan_9_HKI_2026_2027.docx")) for i in range(1, 6)]

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
word.DisplayAlerts = 0
try:
    for tag, path in targets:
        pdf_path = os.path.join(VER_DIR, f"{tag}.pdf")
        doc = word.Documents.Open(path, ReadOnly=True)
        doc.ExportAsFixedFormat(pdf_path, 17)
        doc.Close(False)
        pdf = pymupdf.open(pdf_path)
        ans_page = None
        for pi in range(len(pdf)):
            if "HƯỚNG DẪN CHẤM" in pdf[pi].get_text():
                ans_page = pi + 1
                break
        exam_pages = (ans_page - 1) if ans_page else len(pdf)
        print(f"[{tag}] total={len(pdf)} pages | exam_pages={exam_pages} | answer_starts_p={ans_page}")
        if tag in ("T6_D1", "T9_D1"):
            for pi in range(min(2, len(pdf))):
                pdf[pi].get_pixmap(dpi=130).save(os.path.join(VER_DIR, f"{tag}_p{pi+1:02d}.png"))
        pdf.close()
finally:
    word.Quit()
print("PAGE COUNT VERIFICATION COMPLETE!")
