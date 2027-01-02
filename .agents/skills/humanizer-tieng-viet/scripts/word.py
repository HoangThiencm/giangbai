#!/usr/bin/env python3
"""Sửa chữ trong file Word mà giữ nguyên định dạng, bảng, hình, đầu trang, chân trang.

1. python3 word.py xuat goc.docx bai.txt        mỗi đoạn thành một dòng có số: [[12]] nội dung
2. Sửa chữ trong bai.txt, giữ nguyên số ở đầu dòng.
   Thêm đoạn: viết một dòng không có số ngay dưới đoạn đứng trước. Bỏ đoạn: để trống sau số.
   [[12=]] là đoạn có hình, chú thích, liên kết hoặc đang theo dõi sửa đổi: chỉ đọc, phải sửa tay trong Word.
3. python3 word.py ghi goc.docx bai.txt moi.docx

Chữ giữ lại giữ định dạng cũ (đậm, nghiêng, màu); chữ mới lấy định dạng chính của đoạn.
File đang có thì không bị đè: bản cũ cất thành bai.cu-1.txt, moi.cu-1.docx.
"""
import html
import io
import os
import re
import sys
import zipfile
from collections import Counter
from difflib import SequenceMatcher
from xml.sax.saxutils import escape

import vanban as v

THE_P = re.compile(r"<w:p(?=[\s>/])[^>]*?(/?)>|</w:p>|<w:tbl(?=[\s>])|</w:tbl>")
RUN = re.compile(r"<w:r(?=[\s>])[^>]*>(.*?)</w:r>", re.S)
RPR = re.compile(r"\s*(<w:rPr\s*/>|<w:rPr(?=[\s>]).*?</w:rPr>)", re.S)
PPR = re.compile(r"\s*(<w:pPr\s*/>|<w:pPr(?=[\s>]).*?</w:pPr>)", re.S)
VO_HAI = re.compile(r"<w:(?:proofErr|bookmarkStart|bookmarkEnd|lastRenderedPageBreak|noBreakHyphen|softHyphen)\b[^>]*/>")
XUONG = " ⏎ "


def _xml(p):
    try:
        with zipfile.ZipFile(p) as z:
            x = z.read("word/document.xml").decode("utf-8")
    except FileNotFoundError:
        raise v.LoiDoc(f"Không thấy file {p}")
    except (zipfile.BadZipFile, KeyError, UnicodeDecodeError, OSError):
        raise v.LoiDoc(f"{p} không phải file .docx đọc được")
    if "<w:body" not in x:
        raise v.LoiDoc(f"{p} có cấu trúc lạ, mở bằng Word rồi lưu lại thành .docx")
    return x


def _doan(x):
    """Các đoạn ngoài cùng: (đầu, cuối, nằm trong bảng, có đoạn lồng bên trong)."""
    ra, sau, bang, dau, long_ = [], 0, 0, 0, False
    for m in THE_P.finditer(x):
        s = m.group(0)
        if s.startswith("<w:tbl"):
            bang += sau == 0
        elif s == "</w:tbl>":
            bang -= sau == 0
        elif s == "</w:p>":
            sau -= 1
            if sau == 0:
                ra.append((dau, m.end(), bang > 0, long_))
        elif m.group(1):
            if sau == 0:
                ra.append((m.start(), m.end(), bang > 0, False))
            else:
                long_ = True
        else:
            if sau == 0:
                dau, long_ = m.start(), False
            else:
                long_ = True
            sau += 1
    return ra


def _tach(p):
    """(thẻ mở, pPr, [(rPr, chữ)], khóa) của một đoạn."""
    m = re.match(r"<w:p(?=[\s>/])[^>]*>", p)
    mo = m.group(0)
    if mo.endswith("/>"):
        return mo, "", [], False
    than = re.sub(r"<w:r(?:\s[^>]*)?/>", "", p[m.end():-len("</w:p>")])  # run rỗng, bỏ đi không mất gì
    q = PPR.match(than)
    ppr = q.group(1) if q else ""
    than = than[q.end():] if q else than
    chu, khoa = [], False
    for r in RUN.finditer(than):
        nd = r.group(1)
        f = RPR.match(nd)
        rpr = f.group(1) if f else ""
        nd = VO_HAI.sub("", nd[f.end():] if f else nd)
        t = ""
        for con in re.finditer(r"<w:t(?=[\s>])[^>]*>([^<]*)</w:t>|<w:t\s*/>|<w:tab\s*/>|<w:br\s*/>|<w:cr\s*/>|(<[^>]+>)", nd):
            s = con.group(0)
            if con.group(2):
                khoa = True
            elif con.group(1) is not None:
                t += html.unescape(con.group(1))
            elif s.startswith("<w:tab"):
                t += "\t"
            elif not s.startswith("<w:t"):
                t += "\n"
        chu.append((rpr, t))
    if re.search(r"<", VO_HAI.sub("", RUN.sub("", than))):
        khoa = True
    return mo, ppr, chu, khoa


def _danh_sach(x):
    ra = []
    for a, b, bang, long_ in _doan(x):
        mo, ppr, chu, khoa = _tach(x[a:b])
        t = "".join(c for _, c in chu)
        if long_ or khoa:
            t = "".join(html.unescape(c) for c in re.findall(r"<w:t(?=[\s>])[^>]*>([^<]*)</w:t>", x[a:b])) or t
        if re.search(r"\w", t):
            ra.append({"dau": a, "cuoi": b, "bang": bang, "khoa": khoa or long_, "mo": mo, "ppr": ppr, "chu": chu, "t": t})
    return ra


def xuat(p):
    dong = []
    for i, d in enumerate(_danh_sach(_xml(p)), 1):
        dong.append(f"[[{i}{'=' if d['khoa'] else ''}]] " + v.chuan(d["t"]).replace("\n", XUONG).strip(" "))
    return "\n".join(dong) + "\n"


def _run(rpr, t):
    ra = ""
    for x in re.findall(r"\t|\n|[^\t\n]+", t):
        ra += "<w:tab/>" if x == "\t" else "<w:br/>" if x == "\n" else f'<w:t xml:space="preserve">{escape(x)}</w:t>'
    return f"<w:r>{rpr}{ra}</w:r>"


def _dinh_dang(chu, moi):
    """Gán định dạng cho chữ mới bằng cách so từng từ với chữ cũ."""
    cat = lambda t: re.findall(r"\s+|\w+|[^\w\s]", t)
    cu = [(tu, rpr) for rpr, t in chu for tu in cat(v.chuan(t))]
    nhieu = Counter()
    for rpr, t in chu:
        nhieu[rpr] += len(t)
    chinh = nhieu.most_common(1)[0][0] if nhieu else ""
    m = cat(moi)
    fm = [None] * len(m)
    for loai, a, b, c, d in SequenceMatcher(None, [x for x, _ in cu], m, autojunk=False).get_opcodes():
        if loai == "equal":
            for k in range(b - a):
                fm[c + k] = cu[a + k][1]
    for i, x in enumerate(fm):
        if x is None:
            truoc = next((fm[j] for j in range(i - 1, -1, -1) if fm[j] is not None), None)
            sau = next((fm[j] for j in range(i + 1, len(fm)) if fm[j] is not None), None)
            fm[i] = truoc if truoc is not None and truoc == sau else chinh
    ra, i = "", 0
    while i < len(m):
        j = i
        while j < len(m) and fm[j] == fm[i]:
            j += 1
        ra += _run(fm[i], "".join(m[i:j]))
        i = j
    return ra


def ghi(goc, sua, moi):
    if os.path.abspath(goc) == os.path.abspath(moi):
        raise v.LoiDoc("File mới trùng tên bản gốc. Đặt tên khác để giữ lại bản gốc.")
    x, ds = _xml(goc), None
    ds = _danh_sach(x)
    dong, cuoi = {}, None
    for l in v.doc(sua).split("\n"):
        m = re.match(r"\[\[(\d+)=?\]\]\s?(.*)$", l)
        if m:
            cuoi = int(m.group(1))
            dong[cuoi] = [m.group(2).strip(" ")]
        elif l.strip() and cuoi:
            dong[cuoi].append(l.strip())
    kq = {"da_sua": 0, "them": 0, "bo": 0, "khoa": [], "thieu": [i for i in range(1, len(ds) + 1) if i not in dong]}
    if not dong:
        raise v.LoiDoc(f"{sua} không có dòng nào mở bằng [[số]]. Dùng file do lệnh xuat tạo ra.")
    ra, vi = [], 0
    for i, d in enumerate(ds, 1):
        ra.append(x[vi:d["dau"]])
        vi = d["cuoi"]
        cu, nd = v.chuan(d["t"]).replace("\n", XUONG).strip(" "), dong.get(i)
        if nd is None or nd == [cu]:
            ra.append(x[d["dau"]:d["cuoi"]])
            continue
        if d["khoa"]:
            kq["khoa"].append(i)
            ra.append(x[d["dau"]:d["cuoi"]])
            continue
        if nd == [""]:
            kq["bo"] += 1
            if d["bang"]:
                ra.append(f"{d['mo']}{d['ppr']}</w:p>")
            continue
        kq["da_sua"] += nd[0] != cu
        kq["them"] += len(nd) - 1
        ra.append(f"{d['mo']}{d['ppr']}{_dinh_dang(d['chu'], nd[0].replace(XUONG, chr(10)))}</w:p>" if nd[0] != cu else x[d["dau"]:d["cuoi"]])
        chinh = max(d["chu"], key=lambda c: len(c[1]))[0] if d["chu"] else ""
        ra += [f"<w:p>{d['ppr']}{_run(chinh, t)}</w:p>" for t in nd[1:]]
    ra.append(x[vi:])
    goi = io.BytesIO()
    with zipfile.ZipFile(goc) as a, zipfile.ZipFile(goi, "w", zipfile.ZIP_DEFLATED) as b:
        for n in a.infolist():
            b.writestr(n, "".join(ra).encode("utf-8") if n.filename == "word/document.xml" else a.read(n.filename))
    kq["cat"] = v.thay_file(moi, goi.getvalue())
    return kq


def main():
    a = sys.argv[1:]
    try:
        if len(a) == 3 and a[0] == "xuat":
            s = xuat(a[1])
            cat = v.thay_file(a[2], s.encode())
            khoa = re.findall(r"(?m)^\[\[(\d+)=\]\]", s)
            print(f"Đã ghi {a[2]}: {s.count(chr(10))} đoạn" + (f"; đoạn chỉ đọc: {', '.join(khoa)}" if khoa else "") + (f". Bản đang sửa dở cất ở {cat}" if cat else ""))
        elif len(a) == 4 and a[0] == "ghi":
            r = ghi(a[1], a[2], a[3])
            print(f"Đã ghi {a[3]}: sửa {r['da_sua']} đoạn, thêm {r['them']}, bỏ {r['bo']}." + (f" Bản cũ cất ở {r['cat']}." if r["cat"] else ""))
            if r["khoa"]:
                print("Chưa sửa vì có hình, chú thích hoặc liên kết, báo người dùng sửa tay: đoạn " + ", ".join(map(str, r["khoa"])))
            if r["thieu"]:
                print("Không thấy trong file sửa, giữ nguyên bản gốc: đoạn " + ", ".join(map(str, r["thieu"])))
        else:
            print(__doc__)
            sys.exit(2)
    except (v.LoiDoc, OSError) as e:
        print(e)
        sys.exit(2)


if __name__ == "__main__":
    main()
