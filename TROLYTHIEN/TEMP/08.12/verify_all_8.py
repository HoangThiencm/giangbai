# -*- coding: utf-8 -*-
import os, glob
from docx import Document

base = r"TROLYTHIEN\4_DUYET_DE\Ket_qua\08.12\Da_Chinh_Sua"

def all_text(p):
    doc = Document(p)
    lines = [par.text for par in doc.paragraphs]
    for t in doc.tables:
        for r in t.rows:
            seen, vals = set(), []
            for c in r.cells:
                if id(c._tc) not in seen:
                    seen.add(id(c._tc))
                    vals.append(c.text.strip().replace("\n", " "))
            lines.append(" | ".join(vals))
    return "\n".join(lines)

# Verify MT files
t6 = all_text(os.path.join(base, "MT - Tin 6 Thi HKI_Chuan_Hoa.docx"))
print("MT6 Tong:", [l for l in t6.splitlines() if l.startswith("Tổng") or l.startswith("Tổng")][:1])

t7 = all_text(os.path.join(base, "MT - Tin 7 Thi HKI_Chuan_Hoa.docx"))
assert "2025 - 2026" not in t7, "MT7 still has old exam!"
assert "hổ trợ" not in t7, "MT7 still has typo!"
assert "30%" in t7 and "10%" in t7, "MT7 % check"
print("MT7 OK: tables =", len(Document(os.path.join(base, "MT - Tin 7 Thi HKI_Chuan_Hoa.docx")).tables))

t8 = all_text(os.path.join(base, "MT - Tin 8 Thi HKI_Chuan_Hoa.docx"))
assert "Biét" not in t8, "MT8 still has Biét!"
assert "Trình bày dữ liệu bằng biểu đồ" in t8, "MT8 name check"
print("MT8 OK")

t9 = all_text(os.path.join(base, "MT - Tin 9 Thi HKI_Chuan_Hoa.docx"))
assert "sữ dụng" not in t9.lower(), "MT9 still has sữ dụng!"
print("MT9 Tong/Tile:", [l for l in t9.splitlines() if l.startswith("Tổng") or l.startswith("Tỉ lệ")][:2])

# Verify DC files
d6 = all_text(os.path.join(base, "DE CUONG TIN 6 - HKI - 2026-2027_Chuan_Hoa.docx"))
assert "virut" not in d6 and "có thế" not in d6 and "quản lý Internet." in d6
print("DC6 OK")

d7 = all_text(os.path.join(base, "DE CUONG TIN 7 - HKI - 2026-2027_Chuan_Hoa.docx"))
assert "ĐỀ CƯƠNG TIN 7" in d7 and "ĐỀ CƯƠNG TIN 6" not in d7
assert "D. Căn đều hai bên." in d7
assert "=SUM(A1:A7)" in d7 and "G7 là =SUM(D7:F7)" in d7 and "G9" not in d7
print("DC7 OK")

d8 = all_text(os.path.join(base, "DE CUONG TIN 8 - HKI - 2026-2027_Chuan_Hoa.docx"))
assert "Shoft" not in d8 and "Soft" not in d8 and "Imager" not in d8 and "cột ý nghĩa" not in d8
assert "Câu 7: Trong mỗi ý" in d8 and "Câu 8: Trong mỗi ý" not in d8
print("DC8 OK")

d9 = all_text(os.path.join(base, "DE CUONG TIN 9 - HKI - 2026-2027_Chuan_Hoa.docx"))
assert "chức năng năng" not in d9 and "”" not in d9.split("PHẦN II")[1]
assert "bằng giá trị tại ô C3" in d9 and "Data Validation" in d9
print("DC9 OK")

# Verify student handouts have 0 underlined options
for p in sorted(glob.glob(os.path.join(base, "Ban_Phat_HS", "*.docx"))):
    doc = Document(p)
    u_cnt = sum(1 for par in doc.paragraphs if any(r.underline for r in par.runs) and par.text.strip()[:2] in ("A.","B.","C.","D.","a)","b)","c)","d)"))
    print("HS handout:", os.path.basename(p), "underlined options =", u_cnt)
