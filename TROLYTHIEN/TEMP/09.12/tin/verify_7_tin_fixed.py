# -*- coding: utf-8 -*-
"""Kiểm định tự động 100% 7 file đề Tin học 6–9 đã chỉnh sửa + xuất PDF xác minh qua Word COM."""
import os
import docx
import win32com.client
import pymupdf

DST_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\09.12\Da_Chinh_Sua_Tin')
PDF_DIR = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\tin\pdf_fixed')
os.makedirs(PDF_DIR, exist_ok=True)

FORBIDDEN = [
    'virut', 'Shoft & Filter', 'Soft by', 'InsertPicture', 'Insert  Imager',
    'chức năng năng', '= Countif(', 'D. xlsx.', 'từ câu 1 đến câu 20',
    'Can thiệp quá mức của bố mẹ',
]

def check_all():
    errors = []
    files = sorted(f for f in os.listdir(DST_DIR) if f.endswith('.docx'))
    assert len(files) == 7, f'Expected 7 files, got {len(files)}'

    for fn in files:
        path = os.path.join(DST_DIR, fn)
        doc = docx.Document(path)
        full_text = '\n'.join(p.text for p in doc.paragraphs)

        # 1. Check forbidden strings (skip 'từ câu 1 đến câu 20' for non-HN files!)
        for bad in FORBIDDEN:
            if bad == 'từ câu 1 đến câu 20' and 'HOA NHAP' not in fn:
                continue
            if bad in full_text:
                errors.append(f'{fn}: STILL CONTAINS "{bad}"')

        # 2. Check leaked underlines in Tin 8
        if 'TIN 8' in fn:
            for p in doc.paragraphs:
                if p.text.strip() == 'ĐỀ BÀI.':
                    continue
                for r in p.runs:
                    if r.underline and r.text.strip():
                        errors.append(f'{fn}: STILL UNDERLINED "{r.text}" in "{p.text[:50]}"')
            # Check answers
            t2 = doc.tables[2]
            if t2.rows[3].cells[6].text.strip() != 'D':
                errors.append(f'{fn}: Câu 16 answer != D')
            t3 = doc.tables[3]
            if t3.rows[4].cells[4].text.strip() != 'Đúng':
                errors.append(f'{fn}: Câu 24d answer != Đúng')

        # 3. Check Tin 6 HN has HDC & 14-answer table
        if 'TIN 6' in fn and 'HOA NHAP' in fn:
            if 'HƯỚNG DẪN CHẤM' not in full_text:
                errors.append(f'{fn}: Missing HDC')
            if len(doc.tables) < 4:
                errors.append(f'{fn}: Missing answer table (tables={len(doc.tables)})')

        # 4. Check Tin 7 Chính thức answers & option D
        if fn == 'DE TIN 7 - HKI - 2026-2027.docx':
            t2 = doc.tables[2]
            for (r, c, q) in [(1, 7, 7), (1, 9, 9), (1, 10, 10), (3, 9, 19)]:
                val = t2.rows[r].cells[c].text.strip()
                if val != 'B':
                    errors.append(f'{fn}: Câu {q} answer={val}, expected B')
            if 'Ví dụ: =SUM(A1:A7)' not in full_text:
                errors.append(f'{fn}: Missing =SUM(A1:A7) in HDC')
            if full_text.count('D. Căn đều hai bên.') < 2:
                errors.append(f'{fn}: Missing option D in Câu 13')

        # 5. Check Tin 7 HN answers & option D
        if fn == 'DE TIN 7 - HKI - 2026-2027 (HOA NHAP).docx':
            t2 = doc.tables[2]
            for (c, q) in [(7, 7), (9, 9)]:
                if t2.rows[1].cells[c].text.strip() != 'B':
                    errors.append(f'{fn}: Câu {q} answer != B')
            if full_text.count('D. Căn đều hai bên.') < 2:
                errors.append(f'{fn}: Missing option D in Câu 10')

        # 6. Check Tin 9 Chính thức Câu 24 = A
        if fn == 'DE TIN 9 - HKI - 2026-2027.docx':
            t2 = doc.tables[2]
            if t2.rows[4].cells[10].text.strip() != 'A':
                errors.append(f'{fn}: Câu 24 answer != A')
            if '=COUNTIF(A2:A7, ">1000")' not in full_text:
                errors.append(f'{fn}: Missing clean =COUNTIF(A2:A7, ">1000")')

        # 7. Check Tin 9 HN 3.0 points
        if 'TIN 9' in fn and 'HOA NHAP' in fn:
            if 'Câu 15: (3,0 điểm)' not in full_text:
                errors.append(f'{fn}: Câu 15 not updated to 3,0 điểm')

    if errors:
        print('VERIFICATION FAILED:')
        for e in errors:
            print('  [ERR]', e)
        raise SystemExit(1)
    print('[PASS] All 7 Tin học files passed 100% automated content & answer-key checks!')

    # Export all 7 to PDF via Word COM
    word = win32com.client.DispatchEx('Word.Application')
    word.Visible = False
    word.DisplayAlerts = 0
    try:
        for fn in files:
            src = os.path.join(DST_DIR, fn)
            pdf_p = os.path.join(PDF_DIR, fn.replace('.docx', '.pdf'))
            d = word.Documents.Open(src, ReadOnly=True)
            d.ExportAsFixedFormat(pdf_p, 17)
            d.Close(False)
            pdf = pymupdf.open(pdf_p)
            print(f'  [PDF OK] {fn} -> {len(pdf)} pages')
            pdf.close()
    finally:
        word.Quit()


if __name__ == '__main__':
    check_all()
