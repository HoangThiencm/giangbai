# -*- coding: utf-8 -*-
import os, re, zipfile, docx

SRC = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\09.12-Tham dinh de tin\DE THI')
MT_DIR = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua')
OUT_TMP = os.path.abspath(r'TROLYTHIEN\TEMP\09.12\tin')
os.makedirs(OUT_TMP, exist_ok=True)

files = sorted(os.listdir(SRC))
print("=== FILES IN 09.12-Tham dinh de tin/DE THI ===")
for f in files:
    print(" -", f)

def extract_full(path, out_txt):
    with zipfile.ZipFile(path) as z:
        xml = z.read("word/document.xml").decode("utf-8", errors="ignore")
        om = xml.count("<m:oMath"); ole = xml.count("OLEObject"); img = xml.count("<a:blip")
    doc = docx.Document(path)
    lines = [f"=== {os.path.basename(path)} | oMath={om}, OLE={ole}, Img={img}, paras={len(doc.paragraphs)}, tables={len(doc.tables)} ==="]
    # Check underlined runs (leaked answers on exam!) and stray [digits]
    u_hits = []
    bracket_hits = []
    for i, p in enumerate(doc.paragraphs):
        t = p.text.strip()
        if t:
            # mark underlined runs if any
            u_runs = [r.text for r in p.runs if r.underline and r.text.strip()]
            u_mark = f" [UNDERLINED: {u_runs}]" if u_runs else ""
            if u_runs:
                u_hits.append((i, u_runs))
            if re.search(r'\[\d+\]', t):
                bracket_hits.append((i, t[:80]))
            lines.append(f"P{i}: {t}{u_mark}")
    for ti, tbl in enumerate(doc.tables):
        lines.append(f"\n--- TABLE {ti} ({len(tbl.rows)}x{len(tbl.columns)}) ---")
        for ri, row in enumerate(tbl.rows):
            vals = [c.text.strip().replace('\n', ' | ') for c in row.cells]
            lines.append(f"  R{ri}: {vals}")
    with open(out_txt, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"  -> {os.path.basename(path)}: oMath={om}, Img={img}, underlined_paras={len(u_hits)}, bracket_noise={len(bracket_hits)}")

for idx, f in enumerate(files):
    if f.endswith('.docx'):
        extract_full(os.path.join(SRC, f), os.path.join(OUT_TMP, f"tin_{idx}_{f}.txt"))

# Also dump the 4 Tin học matrices from 08.12 Da_Chinh_Sua for 1-1 comparison
print("\n=== MATRICES IN 08.12 Da_Chinh_Sua ===")
for f in sorted(os.listdir(MT_DIR)):
    if f.startswith("MT") and f.endswith(".docx"):
        print(" -", f)
        extract_full(os.path.join(MT_DIR, f), os.path.join(OUT_TMP, f"mt_{f}.txt"))
