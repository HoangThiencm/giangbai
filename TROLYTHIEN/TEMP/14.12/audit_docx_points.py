import re, pathlib, docx

ROOT = pathlib.Path(r'TROLYTHIEN\4_DUYET_DE\Ket_qua\14.12')
STEP_DIRS = [
    ROOT / 'DE CHINH THUC',
    ROOT / 'DE DU PHONG',
    ROOT / 'DE HOÀ NHẬP',
]

for sdir in STEP_DIRS:
    for dp in sorted(sdir.glob('*- CO DAP AN.docx')):
        if dp.name.startswith('~$'): continue
        d = docx.Document(str(dp))
        # Collect all text in body (paragraphs + tables)
        all_p = [p.text.strip() for p in d.paragraphs if p.text.strip()]
        # Split before HƯỚNG DẪN CHẤM
        hdc_idx = next((i for i, t in enumerate(all_p) if 'HƯỚNG DẪN CHẤM' in t), len(all_p))
        exam_p = all_p[:hdc_idx]

        # Also collect paragraphs inside tables before HDC (e.g., add_text_with_right_pic)
        # Iterate body children in order
        exam_texts = []
        hdc_tables = []
        in_hdc = False
        for child in d.element.body:
            tag = child.tag.split('}')[-1]
            if tag == 'p':
                txt = ''.join(child.itertext()).strip()
                if 'HƯỚNG DẪN CHẤM' in txt:
                    in_hdc = True
                if not in_hdc and txt:
                    exam_texts.append(txt)
            elif tag == 'tbl':
                if in_hdc:
                    # find matching docx Table
                    hdc_tables.append(child)
                else:
                    for p_el in child.findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}p'):
                        txt = ''.join(p_el.itertext()).strip()
                        if txt:
                            exam_texts.append(txt)

        exam_blob = '\n'.join(exam_texts)
        tn_m = re.search(r'PHẦN TRẮC NGHIỆM\s*\(([0-9,]+)\s*điểm\)', exam_blob)
        tl_m = re.search(r'PHẦN TỰ LUẬN\s*\(([0-9,]+)\s*điểm\)', exam_blob)
        tn_pts = float(tn_m.group(1).replace(',', '.')) if tn_m else -1
        tl_pts = float(tl_m.group(1).replace(',', '.')) if tl_m else -1

        caus = [int(x) for x in re.findall(r'^Câu\s+(\d+)\.', exam_blob, re.M)]
        bais = [(int(n), float(p.replace(',', '.'))) for n, p in re.findall(r'^Bài\s+(\d+)\.\s*\(([0-9,]+)\s*điểm\)', exam_blob, re.M)]
        bai_sum = round(sum(p for _, p in bais), 4)

        # HDC MCQ table (first table in HDC) and TL table (second table in HDC)
        mcq_ans_count = 0
        hdc_tl_sum = 0.0
        if len(hdc_tables) >= 2:
            # Count non-empty answer cells in row 1 of table 0 (excluding col 0 'Đáp án')
            rows0 = hdc_tables[0].findall('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tr')
            if len(rows0) >= 2:
                cells = rows0[1].findall('./{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tc')
                mcq_ans_count = sum(1 for c in cells[1:] if ''.join(c.itertext()).strip() in ('A','B','C','D'))
            # Sum col 2 (Thang điểm) in table 1 (skipping header row 0)
            rows1 = hdc_tables[1].findall('./{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tr')
            for r in rows1[1:]:
                cells = r.findall('./{http://schemas.openxmlformats.org/wordprocessingml/2006/main}tc')
                if len(cells) >= 3:
                    sc_txt = ''.join(cells[2].itertext()).strip()
                    # parse numbers like 0,5 or 0,25
                    nums = [float(x.replace(',', '.')) for x in re.findall(r'\d+(?:,\d+)?', sc_txt)]
                    hdc_tl_sum += sum(nums)
        hdc_tl_sum = round(hdc_tl_sum, 4)

        warns = []
        if round(tn_pts + tl_pts, 4) != 10.0:
            warns.append(f"TN({tn_pts})+TL({tl_pts})!=10")
        if caus != list(range(1, len(caus)+1)):
            warns.append(f"Cau seq={caus}")
        if [n for n,_ in bais] != list(range(1, len(bais)+1)):
            warns.append(f"Bai seq={[n for n,_ in bais]}")
        if bai_sum != round(tl_pts, 4):
            warns.append(f"BaiSum({bai_sum})!=TL({tl_pts})")
        if mcq_ans_count != len(caus):
            warns.append(f"MCQ_HDC({mcq_ans_count})!=Cau({len(caus)})")
        if hdc_tl_sum != round(tl_pts, 4):
            warns.append(f"TL_HDC({hdc_tl_sum})!=TL({tl_pts})")

        print(f"{dp.name:62s} | TN={tn_pts}({len(caus)}c/{mcq_ans_count}a) | TL={tl_pts}(Bai={bai_sum},HDC={hdc_tl_sum}) | {'OK' if not warns else 'WARN: ' + '; '.join(warns)}")
