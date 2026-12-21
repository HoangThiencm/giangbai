import sys, os, glob
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

def iter_block(doc):
    body = doc.element.body
    for child in body.iterchildren():
        tag = child.tag.split('}')[1]
        if tag == 'p':
            yield Paragraph(child, doc)
        elif tag == 'tbl':
            yield Table(child, doc)

def cell_text(c):
    return ' / '.join(p.text.strip() for p in c.paragraphs if p.text.strip())

def dump(path, out):
    doc = Document(path)
    lines = []
    ti = 0
    for b in iter_block(doc):
        if isinstance(b, Paragraph):
            t = b.text.strip()
            if t:
                lines.append(t)
        else:
            ti += 1
            lines.append(f'=== TABLE {ti} ({len(b.rows)} rows) ===')
            for ri, row in enumerate(b.rows):
                cells = []
                prev = None
                for c in row.cells:
                    if prev is not None and c._tc is prev:
                        cells.append('<')
                        continue
                    prev = c._tc
                    cells.append(cell_text(c))
                lines.append(f'R{ri}: ' + ' | '.join(cells))
            lines.append('=== END TABLE ===')
    with open(out, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    return len('\n'.join(lines))

if __name__ == '__main__':
    outdir = sys.argv[1]
    os.makedirs(outdir, exist_ok=True)
    for p in sys.argv[2:]:
        name = os.path.splitext(os.path.basename(p))[0].replace(' ', '_')
        out = os.path.join(outdir, name + '.txt')
        n = dump(p, out)
        print(n, out)
