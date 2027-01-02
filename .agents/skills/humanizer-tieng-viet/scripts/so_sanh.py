#!/usr/bin/env python3
"""So bản gốc với bản sửa: có đổi nghĩa không, đã đổi đủ chưa, có mất nội dung không.

python3 so_sanh.py goc.txt sua.txt [--sua-sau] [--rut-gon]
python3 so_sanh.py loi-tho.txt bai.txt --viet-cung

--sua-sau: bản gốc do AI viết, đòi mức đổi của Sửa sâu.   --rut-gon: người dùng nhờ rút ngắn, bỏ kiểm độ dài.
--viet-cung: bản gốc là lời thô của người dùng; đo xem bài ra còn bao nhiêu phần là chữ của họ, không kể thứ tự.
Phần KHÓA NGHĨA so số liệu, tên riêng, mã hiệu, lời cấm, từ bắt buộc, giới hạn, điều kiện. Mỗi dòng báo là
một chỗ phải đọc lại, không phải lúc nào cũng là lỗi.
Mã thoát: 0 không có gì phải xem, 1 có chỗ phải xem, 2 lỗi đầu vào.
"""
import re
import sys
import unicodedata
from difflib import SequenceMatcher

import vanban as v

DAI_TU, DAI_DEN = 75, 120       # % độ dài bản gốc; ngoài khoảng này là rút gọn hoặc viết thêm
Y_NGUYEN, KHUNG = 30, 45        # ngưỡng của Sửa sâu, định từ vài cặp bài mẫu
GIU_CHU = 85                    # % chữ của người dùng phải còn trong bài Viết cùng; dưới mức này thì bot vẫn nhận ra văn AI
CHO_TRONG = re.compile(r"\[[^\]\n]*\]")
SO_CHU = {"không": 0, "một": 1, "hai": 2, "ba": 3, "bốn": 4, "tư": 4, "năm": 5, "sáu": 6, "bảy": 7, "tám": 8, "chín": 9, "mười": 10, "rưỡi": 0.5}

MO_CAU = set("theo khi tại ông bà anh chị em cô thầy bác chú do vì nếu giao trong ngày với đề kính ở từ còn mà và nhưng "
             "để hôm sáng chiều tối đọc xem gọi hỏi nhờ sau trước cả các những mọi một hai ba tuy bởi về gửi mời trên dưới qua bên giữa cuối đầu nhìn".split())

# loại -> (mẫu, nặng): nặng là đổi thì gần như chắc chắn đổi nghĩa
LOAI = {
    "lời cấm": (r"không được(?! coi| xem)|không cho phép|nghiêm cấm|\bcấm\b|tuyệt đối không|chưa được phép|không tự ý|\bđừng\b", True),
    "bắt buộc": (r"(?<!không )(?<!chẳng )(?<!chưa )(?<!có )\bphải\b(?! không| chăng)|bắt buộc|chịu trách nhiệm|có trách nhiệm|\byêu cầu\b(?= \w+ (?:phải|nộp|gửi|báo|thực|hoàn))", True),
    "giới hạn": (r"(?<!không )(?<!địa )\bchỉ (?!số|tiêu|đạo|ra|thị|huy|định|dẫn|là|báo(?! cho| cáo| trưởng))\w+|ngoại trừ|\btrừ (?:khi|trường)|tối đa|tối thiểu|ít nhất|nhiều nhất|không quá|không dưới|\btrước (?:ngày|\d)|\bsau (?:ngày|\d)", True),
    "điều kiện": (r"\bnếu\b|\bkhi\b|\btrước khi\b|\bsau khi\b|trong trường hợp|với điều kiện|\btrừ phi\b", False),
    "phủ định": (r"\b(?:không|chưa|chẳng|chả)\b(?! chỉ| những| ngừng| thể (?:thiếu|phủ nhận|bỏ qua)| nhỏ)", False),
}


def _don(t):
    """Bỏ dấu đầu dòng; khoảng số 70-80% đổi thành 70 – 80% cho khỏi lẫn với mã hiệu 471-76."""
    t = "\n".join(v.DAU_DONG.sub("", d) for d in v.chuan(t).split("\n"))
    return re.sub(r"\b(\d{1,3})-(\d{1,3})(?=\s?(?:%|°|[a-zà-ỹđ]))", lambda m: f"{m[1]} – {m[2]}" if int(m[1]) < int(m[2]) else m[0], t)


BOI = {"trăm": 100, "nghìn": 1000, "ngàn": 1000, "k": 1000, "triệu": 10**6, "tr": 10**6, "tỷ": 10**9, "tỉ": 10**9,
       "hundred": 100, "thousand": 1000, "million": 10**6, "billion": 10**9}
CON_SO = re.compile(r"(?<![\w-])(?:"
                    r"(?P<gio>\d{1,2})(?: ?(?:h|giờ|tiếng)(?: ?(?P<phut>\d{2})\b)?|g(?P<phut2>\d{2}))(?!\w)"
                    r"|(?:ngày )?(?P<ngay>\d{1,2}) tháng (?P<thang>\d{1,2})\b(?: năm (?P<nam>\d{4}))?"
                    r"|(?P<a>\d+)(?P<khoe>k|tr)(?P<b>\d)(?!\w)"
                    r"|(?P<so>\d+(?:[.,:/]\d+)*)(?: ?(?P<boi>trăm|nghìn|ngàn|k|triệu|tr|tỷ|tỉ|hundred|thousand|million|billion)(?!\w))?(?![\w-]*[a-zđ]\d)"
                    r")")


def _so(t):
    """{con số đã đưa về một cách viết: cách viết trong bài}.

    24,30 = 24,3 = 24.3 · 7h30 = 7 giờ 30 · 02 = 2 · 1.248 = 1248 · 480 nghìn = 480k = 480.000 · 51k7 = 51.700
    """
    anh, ra = not v.la_tieng_viet(t), {}
    tron = lambda x: f"{x:.6f}".rstrip("0").rstrip(".")
    for m in CON_SO.finditer(t.lower()):
        g = m.groupdict()
        if g["gio"]:
            k = f"{int(g['gio'])}:{g['phut'] or g['phut2'] or '00'}"
        elif g["ngay"]:
            k = "/".join(str(int(x)) for x in (g["ngay"], g["thang"], g["nam"]) if x)
        elif g["khoe"]:
            k = tron(float(f"{g['a']}.{g['b']}") * BOI[g["khoe"]])
        else:
            x = g["so"]
            if "/" in x or ":" in x:
                k = re.sub(r"\d+", lambda n: str(int(n.group(0))), x)
            elif re.fullmatch(r"\d{1,3}(?:,\d{3})+(?:\.\d+)?" if anh else r"\d{1,3}(?:\.\d{3})+(?:,\d+)?", x):
                k = tron(float(x.replace(",", "") if anh else x.replace(".", "").replace(",", ".")) * BOI.get(g["boi"], 1))
            elif re.fullmatch(r"\d+(?:[.,]\d+)?", x):
                k = tron(float(x.replace(",", ".")) * BOI.get(g["boi"], 1))
            else:
                k = x
        ra.setdefault(k, m.group(0).strip())
    return ra


def _ma(t):
    """Mã thiết bị, số hiệu văn bản: A3, 471-76, QT-ĐIỆN-05, 30/2020/NĐ-CP."""
    ds = re.findall(r"\b[\w]+(?:[-/][\w]+)+\b|\b[A-ZĐ]+\d+\w*\b", t)
    return {x for x in ds if re.search(r"\d", x) and re.search(r"[A-ZĐ-]", x) and not re.fullmatch(r"[\d/–-]+", x) or re.fullmatch(r"\d{2,4}-\d{2,3}", x)}


def _ten(t):
    """Tên riêng: từ hai chữ viết hoa liền nhau. Chữ mở câu chỉ tính khi không phải hư từ."""
    ra = set()
    for c in v.cau(t):
        w = list(re.finditer(r"\b[^\W\d_]+\b", c))
        if sum(x.group().isupper() for x in w) > 0.6 * len(w):
            continue  # dòng viết hoa toàn bộ
        i = 0
        while i < len(w):
            j = i
            while j < len(w) and w[j].group()[0].isupper() and (j == i or c[w[j - 1].end():w[j].start()] == " "):
                j += 1
            dau = i + (i == 0 and j > i and w[0].group().lower() in MO_CAU)
            ten = " ".join(x.group() for x in w[dau:j])
            if j - dau >= 2 and not re.match(r"(?:thứ (?:hai|ba|tư|năm|sáu|bảy)|chủ nhật)$", ten.lower()):
                ra.add(ten)
            i = max(j, i + 1)
    return ra


def _cau_co(t, mau):
    return [c for c in v.cau(t) if re.search(mau, c.lower())]


def khoa_nghia(goc, sua):
    """Danh sách {'loai', 'mo_ta', 'nang'}: những thứ mang nghĩa đã đổi giữa hai bản."""
    ra = []
    g, s = _don(goc), CHO_TRONG.sub(" ", _don(sua))
    sg, ss, w = _so(g), _so(s), v.chu(s)
    chu_so = {str(SO_CHU[x]) for x in w if x in SO_CHU}
    mg, ms = _ma(g), _ma(s)
    khung = {x for x in ms - mg if re.fullmatch(r"H\d", x) and f"{x[1]}:00" in sg}  # dân trade viết khung 4 giờ là H4
    ms -= khung
    mat = [x for x in sg if x not in ss and x not in chu_so and f"H{x[0]}" not in khung]
    goc_chu = {str(SO_CHU[x]) for x in v.chu(g) if x in SO_CHU}
    them = [x for x in ss if x not in sg and x not in goc_chu]
    if mat:
        ra.append({"loai": "số", "nang": True, "mo_ta": "Số có ở bản gốc, không còn ở bản sửa: " + ", ".join(sg[x] for x in mat)})
    if them:
        ra.append({"loai": "số thêm", "nang": True, "mo_ta": "Số chỉ có ở bản sửa, nguồn ở đâu: " + ", ".join(ss[x] for x in them)})
    if mg - ms:
        ra.append({"loai": "mã", "nang": True, "mo_ta": "Mã hiệu không còn thấy: " + ", ".join(sorted(mg - ms))})
    if ms - mg:
        ra.append({"loai": "mã thêm", "nang": True, "mo_ta": "Mã hiệu chỉ có ở bản sửa: " + ", ".join(sorted(ms - mg))})
    lg, ls = " ".join(v.chu(g)), " ".join(v.chu(s))
    co = lambda x, kho: " ".join(v.chu(x)) in kho
    mat = sorted(x for x in _ten(g) if not co(x, ls))
    them = sorted(x for x in _ten(s) if not co(x, lg))
    if mat:
        ra.append({"loai": "tên", "nang": True, "mo_ta": "Tên không còn thấy: " + ", ".join(mat)})
    if them:
        ra.append({"loai": "tên thêm", "nang": True, "mo_ta": "Tên chỉ có ở bản sửa: " + ", ".join(them)})
    for loai, (mau, nang) in LOAI.items():
        a, b = len(re.findall(mau, g.lower())), len(re.findall(mau, s.lower()))
        if b < a if nang else a != b and abs(a - b) >= max(1, 0.34 * max(a, b)):
            ra.append({"loai": loai, "nang": nang, "mo_ta": f"{loai.capitalize()}: {a} → {b}. Bản gốc: " + " | ".join(c[:90] for c in _cau_co(g, mau)[:3])})
    return ra


def _lcs(a, b):
    """Độ dài dãy con chung dài nhất, tính bằng bit nên file dài vẫn nhanh."""
    vi = {}
    for i, x in enumerate(b):
        vi[x] = vi.get(x, 0) | 1 << i
    day = (1 << len(b)) - 1
    s = day
    for x in a:
        u = s & vi.get(x, 0)
        s = (s + u | s - u) & day
    return len(b) - bin(s).count("1")


def muc_doi(goc, sua):
    cg, cs = v.cau(goc), v.cau(sua)
    tg = [v.chu(c) for c in cg]
    tu_do = [c for c in cs if not re.search(LOAI["lời cấm"][0] + "|" + LOAI["bắt buộc"][0], c.lower())]  # câu cấm, câu buộc thì giữ nguyên là đúng
    giu = []
    for c in tu_do:
        w = v.chu(c)
        gan = [x for x in tg if x and w and min(len(x), len(w)) / max(len(x), len(w)) >= 0.6]
        r = max((SequenceMatcher(None, x, w, autojunk=False).ratio() for x in gan), default=0)
        if r >= 0.75:
            giu.append(c)
    a, b, d = v.chu(goc), v.chu(sua), v.chu(" ".join(tu_do))
    cap = lambda x: list(zip(x, x[1:]))
    trung = lambda x: 100 * _lcs(cap(a), cap(x)) / max(1, len(x) - 1)
    return {
        "y_nguyen": 100 * len(giu) / max(1, len(cs)), "khung": trung(b), "khung_tu_do": trung(d), "chu_tu_do": len(d), "dai": 100 * len(b) / max(1, len(a)),
        "cau": (len(cg), len(cs)), "doan": (len(v.doan_xuoi(goc)), len(v.doan_xuoi(sua))), "giu": giu,
    }


def _tron(t):
    """Chữ bỏ dấu, để sửa chính tả, thêm dấu không bị tính là chữ mới."""
    t = unicodedata.normalize("NFD", CHO_TRONG.sub(" ", v.chuan(t)).lower().replace("đ", "d"))
    return re.findall(r"\w+", "".join(c for c in t if unicodedata.category(c) != "Mn"))


def chu_nguoi_dung(tho, bai):
    """Phần chữ trong bài lấy từ lời người dùng: chữ nằm trong một cặp liền nhau từng có ở lời thô. 'cau': câu dưới một nửa là của họ."""
    a = _tron(tho)
    cap, tong, giu, la = set(zip(a, a[1:])), 0, 0, []
    for c in v.cau(CHO_TRONG.sub(" ", bai)):
        w = _tron(c)
        co = {j for i in range(len(w) - 1) if (w[i], w[i + 1]) in cap for j in (i, i + 1)} if len(w) > 1 else {0} if w and w[0] in a else set()
        # chữ đứng một mình giữa hai phần của họ, và chữ đầu câu, cũng là của họ nếu lời thô có chữ ấy
        co |= {i for i in range(len(w)) if i not in co and w[i] in a and (i == 0 or i - 1 in co) and (i == len(w) - 1 or i + 1 in co)}
        tong, giu = tong + len(w), giu + len(co)
        if w and len(co) < len(w) / 2:
            la.append(c)
    return {"giu": 100 * giu / max(1, tong), "cau": la}


def chua_du_sau(m):
    """Bản sửa của bài AI viết còn bám bản gốc quá. Dưới 80 chữ thì số liệu, tên chiếm gần hết bài, không xét."""
    return m["chu_tu_do"] >= 80 and (m["y_nguyen"] > Y_NGUYEN or m["khung_tu_do"] > KHUNG)


def main():
    a = sys.argv[1:]
    sau, rut, cung = "--sua-sau" in a, "--rut-gon" in a, "--viet-cung" in a
    a = [x for x in a if x not in ("--sua-sau", "--rut-gon", "--viet-cung")]
    if len(a) != 2:
        print(__doc__)
        sys.exit(2)
    try:
        goc, sua = v.doc(a[0]), v.doc(a[1])
    except v.LoiDoc as e:
        print(e)
        sys.exit(2)
    if not v.cau(goc) or not v.cau(sua):
        print("File trống.")
        sys.exit(2)
    kn, m, loi = khoa_nghia(goc, sua), muc_doi(goc, sua), []
    nang = [x for x in kn if x["nang"]]
    print("KHÓA NGHĨA: " + ("không thấy gì đổi" if not kn else f"{len(nang)} chỗ phải đối chiếu"))
    for x in nang:
        print("! " + x["mo_ta"])
    for x in kn:
        if not x["nang"]:
            print("- xem thêm: " + x["mo_ta"])
    if cung:
        c = chu_nguoi_dung(goc, sua)
        print(f"\nCHỮ CỦA NGƯỜI DÙNG: {c['giu']:.0f}% (cần từ {GIU_CHU}%)")
        for x in c["cau"]:
            print("   chữ của AI: " + x)
        dat = c["giu"] >= GIU_CHU
        print("\nKẾT QUẢ: " + ("ĐẠT" if dat and not nang else "PHẢI XEM LẠI" + ("" if dat else ": trả câu chữ về như người dùng nói, thiếu ý thì hỏi họ, đừng viết thêm")))
        sys.exit(0 if dat and not nang else 1)
    print(f"\nMỨC ĐỔI (không tính câu cấm, câu buộc): {m['y_nguyen']:.0f}% câu gần như y nguyên, {m['khung_tu_do']:.0f}% chữ giữ đúng thứ tự cũ; "
          f"{m['cau'][0]} → {m['cau'][1]} câu, {m['doan'][0]} → {m['doan'][1]} đoạn")
    if sau and m["chu_tu_do"] < 80:
        print("   (bài ngắn: mức đổi chỉ để tham khảo)")
    if sau and chua_du_sau(m):
        loi.append(f"đổi còn ít cho Sửa sâu (tối đa {Y_NGUYEN}% câu y nguyên, {KHUNG}% chữ giữ thứ tự): viết lại từ danh sách ý")
        for c in m["giu"][:5]:
            print("   còn nguyên: " + c)
    print(f"ĐỘ DÀI: {m['dai']:.0f}% bản gốc")
    if not rut and not DAI_TU <= m["dai"] <= DAI_DEN:
        loi.append("ngắn đi nhiều, xem có rơi ý nào không (bản gốc toàn lời rỗng thì nói với người dùng còn thiếu gì)" if m["dai"] < DAI_TU else "dài thêm nhiều, kiểm tra ý tự thêm")
    print("\nKẾT QUẢ: " + ("ĐẠT" if not nang and not loi else "PHẢI XEM LẠI" + (": " + "; ".join(loi) if loi else "")))
    sys.exit(1 if nang or loi else 0)


if __name__ == "__main__":
    main()
