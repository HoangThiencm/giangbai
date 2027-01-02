#!/usr/bin/env python3
"""Đọc văn bản, tách câu, đếm chữ, ghi file mà không đè lên bản cũ. Phần dùng chung của các script khác, chỉ dùng thư viện chuẩn.

Xem thử một file được đọc và tách câu ra sao:  python3 vanban.py bai.docx
"""
import os
import re
import signal
import sys
import unicodedata
import zipfile
from xml.etree import ElementTree as ET

for _f in (sys.stdout, sys.stderr):  # cửa sổ lệnh Windows mặc định không in được chữ Việt
    if hasattr(_f, "reconfigure"):
        _f.reconfigure(encoding="utf-8", errors="replace")
if hasattr(signal, "SIGPIPE"):  # nối ống sang head thì dừng êm, không in lỗi
    signal.signal(signal.SIGPIPE, signal.SIG_DFL)

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
HO = set("nguyễn trần lê phạm hoàng huỳnh phan vũ võ đặng bùi đỗ hồ ngô dương lý đinh đoàn trịnh mai cao tô hà lưu "
         "lương thái châu tạ quách tống triệu kiều lâm vương trương đào chu nông lò quàng cầm vi".split())
# Chữ viết tắt luôn đứng trước một tên riêng hoặc con số: dấu chấm sau nó không kết thúc câu
TAT = set("tp tx tt q p ths th.s ts pgs gs bs ks ds ncs kts ls nxb tr đ/c mr mrs ms dr prof st no fig vs e.g i.e cf".split())
# Chữ viết tắt có thể đứng cuối câu: chỉ coi là hết câu khi chữ sau viết hoa
TAT_CUOI = {"v.v", "vv", "etc", "co", "ltd", "inc", "jr", "sr"}
DAU_DONG = re.compile(r"^\s*(?:(?:[-*•+–>]|#{1,6}|\d{1,3}[.)]|[a-zđA-ZĐ][.)]|[IVXLC]{1,5}[.)])\s+)+")


class LoiDoc(Exception):
    """Không đọc được file; thông báo viết để đưa thẳng cho người dùng."""


def chuan(t):
    t = unicodedata.normalize("NFC", t)
    return t.replace("\r\n", "\n").replace("\r", "\n").replace("\u00a0", " ").replace("\u200b", "")


def _doan_docx(goc):
    """Chữ của từng đoạn, theo thứ tự trong file; đoạn nằm trong khung chữ được tách riêng."""
    ra = []

    def gom(nut, chu):
        for con in nut:
            if con.tag == W + "p":
                moi = []
                ra.append(moi)
                gom(con, moi)
            elif con.tag == W + "t":
                chu.append(con.text or "")
            elif con.tag == W + "tab":
                chu.append("\t")
            elif con.tag in (W + "br", W + "cr"):
                chu.append("\n")
            elif con.tag not in (W + "del", W + "pPr", W + "rPr", W + "instrText"):
                gom(con, chu)

    gom(goc, [])
    return ["".join(x) for x in ra]


def doc(duong_dan):
    """Đọc .txt, .md (UTF-8, UTF-16) hoặc .docx thành chữ."""
    try:
        if str(duong_dan).lower().endswith(".docx"):
            with zipfile.ZipFile(duong_dan) as z:
                return chuan("\n".join(_doan_docx(ET.fromstring(z.read("word/document.xml")))))
        with open(duong_dan, "rb") as f:
            b = f.read()
        return chuan(b.decode("utf-16" if b[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"))
    except FileNotFoundError:
        raise LoiDoc(f"Không thấy file {duong_dan}")
    except (UnicodeDecodeError, zipfile.BadZipFile, KeyError, ET.ParseError, OSError) as e:
        raise LoiDoc(f"Không đọc được {duong_dan}: chỉ nhận .txt, .md (UTF-8) và .docx ({type(e).__name__})")


def thay_file(p, b):
    """Ghi cả file. Bản đang có mà khác thì cất thành .cu-1, .cu-2… chứ không đè. Trả về tên bản cất."""
    cat = None
    if os.path.exists(p):
        with open(p, "rb") as f:
            if f.read() == b:
                return None
    with open(p + ".tam", "wb") as f:
        f.write(b)
    if os.path.exists(p):
        (goc, duoi), i = os.path.splitext(p), 1
        while os.path.exists(f"{goc}.cu-{i}{duoi}"):
            i += 1
        cat = f"{goc}.cu-{i}{duoi}"
        os.rename(p, cat)
    os.replace(p + ".tam", p)
    return cat


def noi_file(p, chu):
    """Viết nối vào cuối, không đụng byte nào đã có; theo bảng mã và kiểu xuống dòng của chính file đó."""
    b = b""
    if os.path.exists(p):
        with open(p, "rb") as f:
            b = f.read()
    ma = {b"\xff\xfe": "utf-16-le", b"\xfe\xff": "utf-16-be"}.get(b[:2], "utf-8")
    cu = b.decode(ma)
    s = cu.replace("\r\n", "\n")
    if s:
        chu = "\n" * max(0, 2 - len(s) + len(s.rstrip("\n"))) + chu
    with open(p, "ab") as f:
        f.write((chu.replace("\n", "\r\n") if "\r\n" in cu else chu).encode(ma))


def _het_cau(t, i, j):
    sau = t[j:].lstrip()
    if not sau:
        return True
    thuong, dau = sau[0].islower(), t[i:j]
    if "…" in dau or ".." in dau:
        return not thuong
    if dau[0] in "!?":
        return not (thuong and re.search(r"[\"”’»)\]]", dau))
    truoc = t[:i].split()
    w = truoc[-1].lstrip("(\"“‘[").lower() if truoc else ""
    if w in TAT:
        return False
    if w in TAT_CUOI:
        return not thuong
    if len(w) == 1 and w.isalpha() and len(truoc) > 1:  # Nguyễn V. A.
        ke = truoc[-2].rstrip(".").lower()
        if ke in HO or (len(ke) == 1 and truoc[-2].endswith(".")):
            return False
    return True


def cau_dong(d):
    """Tách một dòng thành các câu, bỏ số thứ tự và dấu đầu dòng."""
    d = DAU_DONG.sub("", d.strip())
    ra, dau = [], 0
    for m in re.finditer(r"[.!?…]+[\"”’»)\]]*(?=\s|$)", d):
        if _het_cau(d, m.start(), m.end()):
            ra.append(d[dau:m.end()].strip())
            dau = m.end()
    ra.append(d[dau:].strip())
    return [c for c in ra if re.search(r"\w", c)]


def cau(t):
    return [c for d in chuan(t).split("\n") for c in cau_dong(d)]


def chu(s):
    """Danh sách chữ (âm tiết), viết thường; một con số tính một chữ."""
    return re.findall(r"\d+(?:[.,:/]\d+)*|[^\W\d_]+", s.lower())


def _noi_dong(t):
    """File chữ bị ngắt dòng cứng ở cột 70–100 thì nối lại thành đoạn."""
    dong = [d for d in t.split("\n") if d.strip()]
    if len(dong) < 6 or "\n\n" not in t:
        return t
    dai = [d for d in dong if 55 <= len(d.strip()) <= 100]
    ho = sum(not re.search(r"[.!?…:;|\"”]\s*$", d) for d in dai)
    if len(dai) < 0.6 * len(dong) or ho < 0.6 * len(dai):
        return t
    return "\n\n".join(re.sub(r"\n(?!\s*(?:[-*•|#>]|\d+[.)]))", " ", d) for d in re.split(r"\n\s*\n", t))


def _doan_va_cau(t):
    """(đoạn văn nguyên chữ, danh sách câu) của từng đoạn văn xuôi. Bỏ bảng, khối mã, đề mục."""
    t = re.sub(r"(?ms)^\s*```.*?^\s*```\s*$", "", chuan(t))
    for d in _noi_dong(t).split("\n"):
        s = d.strip()
        if not re.search(r"\w", s) or s.startswith(("|", "#")):
            continue
        c = cau_dong(s)
        if len(c) == 1 and len(chu(c[0])) <= 12 and not re.search(r"[.!?…:;,\"”]\s*$", s) and not DAU_DONG.match(d):
            continue  # dòng ngắn không dấu kết: đề mục
        if c:
            yield " ".join(re.sub(r"^(?:[-*•+–>]\s+)+", "", s).split()), c


def doan_xuoi(t):
    """Các đoạn văn xuôi, mỗi đoạn là danh sách câu."""
    return [c for _, c in _doan_va_cau(t)]


def doan_chu(t):
    """Các đoạn văn xuôi, giữ nguyên từng chữ, kể cả mặt cười hay dấu […] đứng riêng."""
    return [d for d, _ in _doan_va_cau(t)]


def la_tieng_viet(t):
    a = re.findall(r"[^\W\d_]", t.lower())
    dau = sum(ch in "ăâđêôơưàảãáạằẳẵắặầẩẫấậèẻẽéẹềểễếệìỉĩíịòỏõóọồổỗốộờởỡớợùủũúụừửữứựỳỷỹýỵ" for ch in a)
    return not a or dau / len(a) > 0.06


def main():
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    try:
        t = doc(sys.argv[1])
    except LoiDoc as e:
        print(e)
        sys.exit(2)
    d = doan_xuoi(t)
    print(f"{len(chu(t))} chữ, {len(d)} đoạn văn xuôi, {sum(map(len, d))} câu")
    for i, x in enumerate(d, 1):
        for c in x:
            print(f"[đoạn {i}, {len(chu(c))} chữ] {c}")


if __name__ == "__main__":
    main()
