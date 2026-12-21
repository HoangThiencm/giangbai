# -*- coding: utf-8 -*-
import os, zipfile, re
from lxml import etree

SRC = os.path.abspath(r'TROLYTHIEN\4_DUYET_DE\Dau_vao\14.12-Tham dinh de thi da chot')
OUT = os.path.abspath(r'TROLYTHIEN\TEMP\14.12\dumps')
os.makedirs(OUT, exist_ok=True)

W_NS = 'http://schemas.openxmlformats.org/wordprocessingml/2006/main'
M_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/math'
A_NS = 'http://schemas.openxmlformats.org/drawingml/2006/main'
R_NS = 'http://schemas.openxmlformats.org/officeDocument/2006/relationships'

def omml_to_str(el):
    tag = etree.QName(el).localname
    if tag == 't': return el.text or ''
    if tag == 'f':
        num = ''.join(omml_to_str(c) for c in el.findall(f'{{{M_NS}}}num'))
        den = ''.join(omml_to_str(c) for c in el.findall(f'{{{M_NS}}}den'))
        return f'({num})/({den})'
    if tag == 'sSup':
        e = ''.join(omml_to_str(c) for c in el.findall(f'{{{M_NS}}}e'))
        sup = ''.join(omml_to_str(c) for c in el.findall(f'{{{M_NS}}}sup'))
        return f'{e}^{sup}'
    if tag == 'sSub':
        e = ''.join(omml_to_str(c) for c in el.findall(f'{{{M_NS}}}e'))
        sub = ''.join(omml_to_str(c) for c in el.findall(f'{{{M_NS}}}sub'))
        return f'{e}_{sub}'
    if tag == 'rad':
        deg = ''.join(omml_to_str(c) for c in el.findall(f'{{{M_NS}}}deg'))
        e = ''.join(omml_to_str(c) for c in el.findall(f'{{{M_NS}}}e'))
        return f'root[{deg}]({e})' if deg.strip() else f'sqrt({e})'
    if tag == 'acc':
        chr_el = el.find(f'.//{{{M_NS}}}chr')
        ch = chr_el.get(f'{{{M_NS}}}val') if chr_el is not None else '^'
        e = ''.join(omml_to_str(c) for c in el.findall(f'{{{M_NS}}}e'))
        return f'acc({ch},{e})'
    if tag == 'd':
        dpr = el.find(f'{{{M_NS}}}dPr')
        beg, end = '(', ')'
        if dpr is not None:
            bc = dpr.find(f'{{{M_NS}}}begChr'); ec = dpr.find(f'{{{M_NS}}}endChr')
            if bc is not None: beg = bc.get(f'{{{M_NS}}}val', '(')
            if ec is not None: end = ec.get(f'{{{M_NS}}}val', ')')
        inner = ', '.join(''.join(omml_to_str(x) for x in c) for c in el.findall(f'{{{M_NS}}}e'))
        return f'{beg}{inner}{end}'
    if tag == 'm':
        rows = []
        for mr in el.findall(f'{{{M_NS}}}mr'):
            cells = [''.join(omml_to_str(c) for c in e) for e in mr.findall(f'{{{M_NS}}}e')]
            rows.append(' ; '.join(cells))
        return '{ ' + ' | '.join(rows) + ' }'
    return ''.join(omml_to_str(c) for c in el)

def p_to_str(p):
    out = []
    for child in p:
        ln = etree.QName(child).localname
        if ln == 'r':
            for t in child.findall(f'.//{{{W_NS}}}t'): out.append(t.text or '')
        elif ln in ('oMath', 'oMathPara'):
            out.append('[' + omml_to_str(child) + ']')
        elif ln == 'hyperlink':
            for t in child.findall(f'.//{{{W_NS}}}t'): out.append(t.text or '')
    return ''.join(out).strip()

for root_dir, _, files in os.walk(SRC):
    grade = os.path.basename(root_dir)
    for fn in sorted(files):
        if not fn.endswith('.docx') or fn.startswith('~$'): continue
        fp = os.path.join(root_dir, fn)
        safe = f"{grade}__{fn}.txt"
        out_fp = os.path.join(OUT, safe)
        with zipfile.ZipFile(fp, 'r') as z:
            media = [os.path.basename(m) for m in z.namelist() if m.startswith('word/media/')]
            wmf_cnt = sum(1 for m in media if m.lower().endswith('.wmf') or m.lower().endswith('.emf'))
            doc = etree.fromstring(z.read('word/document.xml'))
            omml_cnt = len(doc.xpath('.//m:oMath', namespaces={'m': M_NS}))
            body = doc.find(f'{{{W_NS}}}body')
            lines = []
            for el in body:
                ln = etree.QName(el).localname
                if ln == 'p':
                    t = p_to_str(el)
                    if t: lines.append(t)
                elif ln == 'tbl':
                    lines.append('--- TABLE ---')
                    for tr in el.findall(f'{{{W_NS}}}tr'):
                        cells = []
                        for tc in tr.findall(f'{{{W_NS}}}tc'):
                            ct = ' / '.join(p_to_str(pp) for pp in tc.findall(f'{{{W_NS}}}p') if p_to_str(pp))
                            cells.append(ct)
                        lines.append(' | '.join(cells))
                    lines.append('--- END TABLE ---')
            full = '\n'.join(lines)
            flags = []
            if '⇔' in full: flags.append('HAS_IFF(⇔)')
            if 'phantom' in full.lower(): flags.append('HAS_PHANTOM')
            if '⌒' in full: flags.append('HAS_RAW_ARC(⌒)')
            if re.search(r'\bS\s*=\s*\{', full): flags.append('HAS_SET_S')
            if wmf_cnt > 0: flags.append(f'WMF/EMF={wmf_cnt}')
            with open(out_fp, 'w', encoding='utf-8') as f:
                f.write(f'FILE: {grade}/{fn}\nOMML: {omml_cnt} | MEDIA: {len(media)} ({media[:8]}) | FLAGS: {flags}\n\n')
                f.write(full)
            print(f'{grade:6s} | {fn:58s} | OMML={omml_cnt:3d} | IMG={len(media):2d} | {flags}')
