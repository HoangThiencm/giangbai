import docx
from lxml import etree

dc_path = r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_6\ĐỀ_CƯƠNG_CKI_TOÁN_6_2026-2027_Chuan_Hoa.docx'
doc = docx.Document(dc_path)
print("=== DE CUONG ===")
for i, p in enumerate(doc.paragraphs):
    t = p.text
    if 'Viết tập hợp' in t or ('-2' in t and 'C' in t) or 'B. -2' in t or 'B. -' in t:
        print(f'P{i}: {repr(t)}')
        xml_str = etree.tostring(p._p, encoding='unicode')
        print('  HAS_OMATH:', 'oMath' in xml_str, 'HAS_OLE:', 'OLEObject' in xml_str)
        for j, r in enumerate(p.runs):
            print(f'    R{j}: bold={r.bold} text={repr(r.text)}')
        if 'oMath' in xml_str:
            for mt in p._p.xpath('.//*[local-name()="t"]'):
                if mt.text:
                    tag = mt.tag.split('}')[-1]
                    print(f'    XML_T ({tag}): {repr(mt.text)}')

mt_path = r'TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua_Toan_6\MA_TRAN_CKI_TOAN_6_2026_2027_Chuan_Hoa.docx'
doc2 = docx.Document(mt_path)
print("\n=== MA TRAN SIGNATURES (last table) ===")
tbl = doc2.tables[-1]
for ri, row in enumerate(tbl.rows):
    for ci, cell in enumerate(row.cells):
        print(f'R{ri}C{ci}:')
        for pi, p in enumerate(cell.paragraphs):
            print(f'  P{pi}: space_before={p.paragraph_format.space_before} text={repr(p.text)}')

print("\n=== MA TRAN BAN DAC TA EDITED CELLS ===")
bdt = doc2.tables[2]
for ri, row in enumerate(bdt.rows):
    for ci, cell in enumerate(row.cells):
        txt = cell.text.strip()
        if any(k in txt for k in ['TL1.b', 'TL2d', 'TN 11', 'TL4a', 'TN7,9', 'TL2c']):
            print(f'BDT R{ri}C{ci}: {repr(txt)}')
            for pi, p in enumerate(cell.paragraphs):
                for rj, r in enumerate(p.runs):
                    print(f'  P{pi}R{rj}: bold={r.bold} italic={r.italic} text={repr(r.text)}')
