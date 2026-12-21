import docx

mt9 = r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_9\ma tran bang dac ta toan 9_Chuan_Hoa.docx'
dc9 = r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_9\DE CUONG TOAN 9 HKI_Chuan_Hoa.docx'

doc_mt = docx.Document(mt9)
print("=== MA TRAN TOAN 9 TABLES ===")
for ti, tbl in enumerate(doc_mt.tables):
    print(f"\n--- TABLE {ti} ({len(tbl.rows)}x{len(tbl.columns)}) ---")
    for ri, row in enumerate(tbl.rows):
        vals = [c.text.strip().replace('\n', ' | ') for c in row.cells]
        print(f"R{ri}: {vals}")

doc_dc = docx.Document(dc9)
print("\n=== DE CUONG TOAN 9 PARAGRAPHS (first 140 non-empty) ===")
cnt = 0
for i, p in enumerate(doc_dc.paragraphs):
    t = p.text.strip()
    if t:
        print(f"P{i}: {t}")
        cnt += 1
        if cnt >= 140:
            break
