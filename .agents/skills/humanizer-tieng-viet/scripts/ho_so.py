#!/usr/bin/env python3
"""Lập hồ sơ giọng từ vài bài người dùng tự viết (chưa qua AI).

python3 ho_so.py bai1.txt bai2.docx bai3.md [-o ho-so-giong.md]

Nên có 2–5 bài cùng loại với bài sắp sửa, tổng từ 300 chữ. Lập lại lên file cũ thì phần điền tay được chép sang,
bản cũ cất thành ho-so-giong.cu-1.md. File tạo ra vừa cho người đọc, vừa cho máy:
  python3 soat.py bai.txt --ho-so ho-so-giong.md   so bài mới với chính số liệu của người viết.
"""
import json
import os
import re
import sys
from collections import Counter
from statistics import median

import soat as s
import vanban as v

XUNG = ["chúng tôi", "tụi mình", "bọn mình", "tụi em", "mình", "tôi", "em", "tui", "tớ", "cô", "thầy"]
CUOI = "nhé nhỉ à ạ đấy thôi luôn rồi chứ nha nữa đâu lắm ha hen".split()
NOI = ["thì", "mà", "nên", "vì", "nhưng", "còn", "chứ", "vậy", "nếu", "rồi", "tuy nhiên", "bên cạnh đó", "ngoài ra", "do đó", "vì vậy", "đồng thời"]
DAU = {"chấm than": r"!", "ba chấm": r"…|\.\.\.", "ngoặc đơn": r"\(", "hai chấm": r":(?=\s)", "chấm phẩy": r";", "gạch ngang": r"\s[–—-]\s", "emoji": s.EMOJI.pattern}


def _k(x, n):
    return round(1000 * x / max(1, n), 1)


def lap(cac_bai):
    bai = [v.chuan(t) for t in cac_bai]
    doan = [d for t in bai for d in v.doan_xuoi(t)]
    cau = [c for d in doan for c in d]
    dai = sorted(len(v.chu(c)) for c in cau) or [0]
    t = "\n".join(bai)
    thap, n = t.lower(), len(v.chu(t))
    dem = {x: len(re.findall(rf"\b{x}\b", thap)) for x in XUNG}
    dem["mình"] -= dem["tụi mình"] + dem["bọn mình"]
    dem["em"] -= dem["tụi em"] + len(re.findall(r"\b(?:các|mấy|nhiều|những|cho|anh|chị|trẻ) em\b", thap))
    dem["tôi"] -= dem["chúng tôi"]
    # cụm riêng: lặp ở từ hai bài trở lên, không phải cụm toàn hư từ
    co = Counter()
    for b in bai:
        cum = set()
        for c in v.cau(b):
            w = [x for x in v.chu(c) if not x[0].isdigit()]
            cum |= {" ".join(w[i:i + k]) for k in (2, 3) for i in range(len(w) - k + 1)}
        co.update(cum)
    hu = set("của và là có được các những một cho trong với không này đó khi để từ ở ra vào đã đang sẽ cũng như người thì mà".split())
    cuoi = Counter(w[-1] for w in map(v.chu, cau) if w and w[-1] in CUOI)
    rieng = [g for g, m in co.most_common(400) if m >= 2 and not set(g.split()) & hu][:12]
    return {
        "so_bai": len(bai), "so_chu": n,
        "cau": {"ngan": dai[len(dai) // 10], "giua": round(median(dai)), "dai": dai[min(len(dai) - 1, len(dai) * 9 // 10)], "dai_nhat": dai[-1],
                "tu_35_chu": round(100 * sum(x >= 35 for x in dai) / len(dai)), "duoi_7_chu": round(100 * sum(x < 7 for x in dai) / len(dai))},
        "cau_moi_doan": round(sum(map(len, doan)) / max(1, len(doan)), 1),
        "xung": max(dem, key=dem.get) if max(dem.values()) > 0 else "",
        "noi": {x: _k(len(re.findall(rf"\b{x}\b", thap)), n) for x in NOI},
        "cuoi_cau": dict(cuoi.most_common(6)),
        "dau": {ten: _k(len(re.findall(p, t)), n) for ten, p in DAU.items()},
        "chinh_ta": {q["ten"]: q["an"] if a > b else q["bn"] for q in s.LUAT["nhat_quan"]
                     if (a := len(re.findall(q["a"], thap))) != (b := len(re.findall(q["b"], thap)))},
        "mo_bai": [" ".join(d[0][0].split()[:12]) for b in bai if (d := v.doan_xuoi(b))],
        "cum_rieng": rieng,
    }


def so(h, t):
    """Bài mới khác thói quen của người viết ở đâu."""
    ra, m = [], lap([t])
    if m["so_chu"] < 20:
        return ra
    a, b = h["cau"], m["cau"]
    if m["so_chu"] >= 100 and b["dai_nhat"] < 0.65 * a["dai"]:
        ra.append(f"câu dài nhất {b['dai_nhat']} chữ; người viết hay có câu tới {a['dai']} chữ")
    if m["so_chu"] >= 100 and not a["duoi_7_chu"] and b["duoi_7_chu"] >= 15:
        ra.append(f"{b['duoi_7_chu']}% câu dưới 7 chữ; người viết gần như không viết câu ngắn vậy")
    if h["xung"] and m["xung"] and h["xung"] != m["xung"]:
        ra.append(f"xưng \"{m['xung']}\"; bài mẫu xưng \"{h['xung']}\" (đổi vai theo yêu cầu thì bỏ qua)")
    if m["so_chu"] >= 100:
        thieu = [x for x, k in h["noi"].items() if k >= 8 and m["noi"][x] < 0.25 * k]
        if thieu:
            ra.append("vắng từ người viết hay dùng: " + ", ".join(f"{x} ({h['noi'][x]:.0f}/1.000 chữ)" for x in thieu))
    thua = [x for x, k in m["noi"].items() if h["noi"][x] == 0 and len(re.findall(rf"\b{x}\b", t.lower())) >= 2]
    if thua:
        ra.append("từ nối người viết không dùng: " + ", ".join(thua))
    for ten, k in m["dau"].items():
        if h["dau"][ten] == 0 and len(re.findall(DAU[ten], t)) >= 2:
            ra.append(f"có {len(re.findall(DAU[ten], t))} dấu {ten}; bài mẫu không dùng")
    for ten, x in m["chinh_ta"].items():
        if h["chinh_ta"].get(ten, x) != x:
            ra.append(f"viết {x}; người viết quen viết {h['chinh_ta'][ten]}")
    return ra


DAU_TAY = "Điền thêm bằng lời, máy không đo được:"
TAY = """- Hay nghiêng về đâu, hay bênh hoặc chê cái gì:
- Từ không bao giờ dùng:
- Lỗi hay cách viết riêng muốn giữ:"""


def phan_tay(t):
    """Phần người dùng điền tay trong hồ sơ cũ, kể cả dòng viết thêm dưới cùng."""
    m = re.search(rf"(?s){DAU_TAY}\n(.*?)\n```json.*?\n```(.*)", t)
    return "\n\n".join(x.strip() for x in m.groups() if x.strip()) if m else TAY


def viet(h, tay=TAY):
    so_viet = lambda k: f"{k:g}".replace(".", ",")
    n = sorted(((k, x) for x, k in h["noi"].items() if k >= 2), reverse=True)
    d = [f"{x} {so_viet(k)}" for x, k in h["dau"].items() if k]
    canh = "" if h["so_chu"] >= 300 else f"\n> Mới có {h['so_chu']} chữ mẫu, số liệu còn lỏng. Thêm bài để đủ 300 chữ trở lên.\n"
    return f"""# Hồ sơ giọng

Lập từ {h['so_bai']} bài, {h['so_chu']} chữ do người dùng tự viết.
{canh}
- Câu: thường khoảng {h['cau']['giua']} chữ, câu dài tới {h['cau']['dai']}, dài nhất {h['cau']['dai_nhat']}; {h['cau']['tu_35_chu']}% câu từ 35 chữ, {h['cau']['duoi_7_chu']}% câu dưới 7 chữ. Mỗi đoạn khoảng {so_viet(h['cau_moi_doan'])} câu.
- Xưng: {h['xung'] or 'chưa rõ'}.
- Từ nối hay dùng (trên 1.000 chữ): {', '.join(f'{x} {so_viet(k)}' for k, x in n) or 'chưa rõ'}.
- Từ cuối câu: {', '.join(f'{x} ({k})' for x, k in h['cuoi_cau'].items()) or 'không có'}.
- Dấu câu (trên 1.000 chữ): {', '.join(d) or 'chỉ chấm, phẩy'}.
- Chính tả: {', '.join(f'{k}: viết {x}' for k, x in h['chinh_ta'].items()) or 'chưa thấy cặp nào phải chọn'}.
- Cụm hay lặp: {', '.join(h['cum_rieng']) or 'chưa đủ bài để thấy'}.
- Cách mở bài: {' | '.join(h['mo_bai'])}

{DAU_TAY}

{tay}

```json
{json.dumps(h, ensure_ascii=False)}
```
"""


def doc_ho_so(p):
    m = re.search(r"```json\s*(\{.*?\})\s*```", v.doc(p), re.S)
    if not m:
        raise v.LoiDoc(f"{p} không phải hồ sơ do ho_so.py tạo (thiếu khối json)")
    try:
        return json.loads(m.group(1))
    except ValueError:
        raise v.LoiDoc(f"Khối json trong {p} bị hỏng, lập lại hồ sơ")


def main():
    a, ra = sys.argv[1:], None
    if "-o" in a:
        i = a.index("-o")
        ra = a[i + 1] if i + 1 < len(a) else None
        del a[i:i + 2]
    if not a or a[0].startswith("-"):
        print(__doc__)
        sys.exit(2)
    try:
        bai, lap_moi = [v.doc(p) for p in a], ra and not os.path.exists(ra)
        cu = "" if lap_moi or not ra else v.doc(ra)
        h = lap(bai)
        m = viet(h, phan_tay(cu))
        cat = v.thay_file(ra, m.encode()) if ra else None
    except (v.LoiDoc, OSError) as e:
        print(e)
        sys.exit(2)
    nghi = [p for p, t in zip(a, bai) if (r := s.soat(t))["dau_hieu"] and len([x for x in r["dau_hieu"] if x["muc"] in ("kt", "manh", "vua")]) >= 4]
    if ra:
        print(f"Đã ghi {ra}" + (f", giữ lại phần điền tay. Bản cũ cất ở {cat}" if cat else ""))
        if lap_moi:
            print("HỒ SƠ MỚI. Người dùng có hồ sơ cũ thì đừng để file này thay file cũ: xin file cũ, đặt đúng tên này rồi chạy lại, phần họ điền tay sẽ được chép sang.")
        dem = re.search(r'"so_bai": (\d+), "so_chu": (\d+)', cu)
        if dem and int(dem.group(2)) > h["so_chu"]:
            print(f"Lưu ý: hồ sơ cũ lập từ {dem.group(1)} bài, {dem.group(2)} chữ; lần này chỉ có {h['so_bai']} bài, {h['so_chu']} chữ. Muốn thêm bài thì đưa cả bài cũ lẫn bài mới.")
    else:
        print(m)
    for p in nghi:
        print(f"Lưu ý: {p} có nhiều dấu hiệu văn AI, hỏi lại người dùng đây có phải bài họ tự viết không.")


if __name__ == "__main__":
    main()
