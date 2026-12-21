import re, pathlib, ast

BASE = pathlib.Path(r'TROLYTHIEN\TEMP\14.12')
SCRIPTS = [
    'build_de_chinh_thuc_678.py',
    'build_de_du_phong_6789.py',
    'build_de_hoa_nhap_679.py',
]

for fn in SCRIPTS:
    txt = (BASE / fn).read_text(encoding='utf-8')
    print(f"\n==================== {fn} ====================")
    # Split by def build_toan
    funcs = re.split(r'(?=def build_toan)', txt)[1:]
    for f in funcs:
        name = re.match(r'def (build_toan\w+)', f).group(1)
        # 1. Extract TN total & TL total from headers
        tn_m = re.search(r'PHẦN TRẮC NGHIỆM\s*\(([0-9,]+)\s*điểm\)', f)
        tl_m = re.search(r'PHẦN TỰ LUẬN\s*\(([0-9,]+)\s*điểm\)', f)
        tn_pts = float(tn_m.group(1).replace(',', '.')) if tn_m else -1
        tl_pts = float(tl_m.group(1).replace(',', '.')) if tl_m else -1

        # 2. Extract Bài X. (Y điểm)
        bais = re.findall(r'\*\*Bài\s+(\d+)\.\s*\(([0-9,]+)\s*điểm\)\*\*', f)
        bai_sum = sum(float(p.replace(',', '.')) for _, p in bais)
        bai_nums = [int(n) for n, _ in bais]

        # 3. Extract Câu X.
        caus = [int(n) for n in re.findall(r'\*\*Câu\s+(\d+)\.\*\*', f)]

        # 4. Extract mcqs list
        mcq_m = re.search(r'mcqs\s*=\s*(\[[^\]]+\])', f)
        mcqs = ast.literal_eval(mcq_m.group(1)) if mcq_m else []

        # 5. Extract tl_rows scores
        tl_m2 = re.search(r'tl_rows\s*=\s*\[(.*?)\n    \]', f, re.S)
        hdc_scores = []
        if tl_m2:
            # 3rd element of each tuple is score string like "0,5" or "0,25 + 0,25"
            for sc in re.findall(r',\s*"([0-9,.\s+đ]+)"\s*(?:,|\))', tl_m2.group(1)):
                if re.match(r'^[0-9,]+$', sc.strip()):
                    hdc_scores.append(float(sc.strip().replace(',', '.')))
        hdc_sum = round(sum(hdc_scores), 4)

        # 6. Check common spelling / formatting traps
        traps = []
        if round(tn_pts + tl_pts, 4) != 10.0:
            traps.append(f"TN({tn_pts})+TL({tl_pts}) != 10")
        if round(bai_sum, 4) != round(tl_pts, 4):
            traps.append(f"Sum(Bai)={bai_sum} != TL({tl_pts})")
        if bai_nums != list(range(1, len(bai_nums)+1)):
            traps.append(f"Bai numbering not sequential: {bai_nums}")
        if caus != list(range(1, len(caus)+1)):
            traps.append(f"Cau numbering not sequential: {caus}")
        if len(mcqs) != len(caus):
            traps.append(f"len(mcqs)={len(mcqs)} != len(caus)={len(caus)}")
        if round(hdc_sum, 4) != round(tl_pts, 4):
            traps.append(f"Sum(HDC TL)={hdc_sum} != TL({tl_pts})")

        print(f"  {name:22s} | TN={tn_pts} ({len(caus)} cau, {len(mcqs)} ans) | TL={tl_pts} (Bai={bai_sum}, HDC={hdc_sum}) | {'OK' if not traps else 'WARN: ' + '; '.join(traps)}")
