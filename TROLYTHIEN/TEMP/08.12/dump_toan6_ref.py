import docx

mt_path = r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_6\MA_TRAN_CKI_TOAN_6_2026_2027_Chuan_Hoa.docx'
dc_path = r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_6\ĐỀ_CƯƠNG_CKI_TOÁN_6_2026-2027_Chuan_Hoa.docx'

doc_mt = docx.Document(mt_path)
print("=== MA TRAN TABLES ===")
for ti, tbl in enumerate(doc_mt.tables):
    print(f"\n--- TABLE {ti} ({len(tbl.rows)}x{len(tbl.columns)}) ---")
    for ri, row in enumerate(tbl.rows):
        vals = [c.text.strip().replace('\n', ' | ') for c in row.cells]
        print(f"R{ri}: {vals}")

doc_dc = docx.Document(dc_path)
print("\n=== DE CUONG PARAGRAPHS ===")
for i, p in enumerate(doc_dc.paragraphs):
    t = p.text.strip()
    if t:
        print(f"P{i}: {t}")
