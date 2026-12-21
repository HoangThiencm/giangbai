import zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

src = "TROLYTHIEN/2_TAO_BAI_TAP/Dau_vao/30.11/Phieu_Toan9_Can_bac_hai_Phan_dang_bo_sung.docx"
ns = {
    "w": "http://schemas.openxmlformats.org/wordprocessingml/2006/main",
    "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
}
W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"

with zipfile.ZipFile(src) as z:
    root = ET.fromstring(z.read("word/document.xml"))

body = root.find("w:body", ns)
out_lines = []
t_idx = 0
p_idx = 0
for child in body:
    tag = child.tag.split("}")[-1]
    if tag == "p":
        p_idx += 1
        pPr = child.find("w:pPr", ns)
        jc = pPr.find("w:jc", ns).attrib.get(W + "val", "") if pPr is not None and pPr.find("w:jc", ns) is not None else ""
        shd = pPr.find("w:shd", ns).attrib.get(W + "fill", "") if pPr is not None and pPr.find("w:shd", ns) is not None else ""
        pbdr = pPr.find("w:pBdr", ns) is not None if pPr is not None else False
        sp = pPr.find("w:spacing", ns).attrib if pPr is not None and pPr.find("w:spacing", ns) is not None else {}
        sp_s = {k.split("}")[-1]: v for k, v in sp.items()}
        texts, fonts, sizes, colors, bolds = [], set(), set(), set(), set()
        for r in child.findall(".//w:r", ns):
            rPr = r.find("w:rPr", ns)
            if rPr is not None:
                rf = rPr.find("w:rFonts", ns)
                if rf is not None:
                    fonts.add(rf.attrib.get(W + "ascii", ""))
                sz = rPr.find("w:sz", ns)
                if sz is not None:
                    sizes.add(sz.attrib.get(W + "val", ""))
                col = rPr.find("w:color", ns)
                if col is not None:
                    colors.add(col.attrib.get(W + "val", ""))
                if rPr.find("w:b", ns) is not None:
                    bolds.add("B")
            for t in r.findall("w:t", ns):
                if t.text:
                    texts.append(t.text)
        m_cnt = len(child.findall(".//m:oMath", ns))
        pb = any(br.attrib.get(W + "type") == "page" for br in child.findall(".//w:br", ns))
        txt = "".join(texts).strip()
        out_lines.append(
            f"P{p_idx:02d} [jc={jc} shd={shd} bdr={pbdr} pb={pb} sp={sp_s} f={fonts} sz={sizes} col={colors} b={bolds} math={m_cnt}]: {txt[:120]}"
        )
    elif tag == "tbl":
        t_idx += 1
        rows = child.findall("w:tr", ns)
        grid = child.find("w:tblGrid", ns)
        cols = [c.attrib.get(W + "w", "") for c in grid.findall("w:gridCol", ns)] if grid is not None else []
        tblPr = child.find("w:tblPr", ns)
        bdrs = tblPr.find("w:tblBorders", ns) is not None if tblPr is not None else False
        bdr_info = ""
        if bdrs:
            bdr_el = tblPr.find("w:tblBorders", ns)
            bdr_info = ",".join(
                f"{b.tag.split('}')[-1]}={b.attrib.get(W+'val','')}/{b.attrib.get(W+'color','')}"
                for b in bdr_el
            )
        r0_info = []
        if rows:
            for tc in rows[0].findall("w:tc", ns):
                tcPr = tc.find("w:tcPr", ns)
                fill = tcPr.find("w:shd", ns).attrib.get(W + "fill", "") if tcPr is not None and tcPr.find("w:shd", ns) is not None else ""
                tc_txt = "".join(t.text or "" for t in tc.findall(".//w:t", ns)).strip()[:40]
                r0_info.append(f"({fill}: {tc_txt})")
        out_lines.append(
            f"TBL{t_idx:02d} [rows={len(rows)} cols={len(cols)} grid={cols} bdr=({bdr_info})] R0={r0_info}"
        )

Path("TROLYTHIEN/TEMP/30.11/structure.txt").write_text("\n".join(out_lines), encoding="utf-8")
print("\n".join(out_lines))
