#!/usr/bin/env python3
"""Chấm thử một bài như một con bot: bài nghiêng về văn người hay văn AI qua skill, và câu nào lộ nhất.

python3 may_do.py bai.txt [--json]

Bot chỉ nhìn chữ nối, trợ từ, dấu câu, không nhìn đề tài, con số, cách xưng hô. Tiếng Việt có hai bot chấm cùng lúc:
- "skill": học văn AI viết theo chính skill này, nên bắt được tật riêng của skill, thứ mà soat.py không thấy;
- "thường": học văn chatbot trả lời thẳng (ChatGPT, Gemini, Grok, Claude và hãng khác), chưa qua skill.
Tiếng Anh có một bot, học văn chatbot tới đời 2026; nó chưa học văn tiếng Anh của skill.
Chúng không phải GPTZero, Turnitin hay Copyleaks; qua được chúng không có nghĩa là qua được các bot ấy.
Mã thoát: 0 chưa thấy gì, 1 bị báo, 2 không chấm được.
"""
import json
import math
import os
import re
import sys
from collections import Counter
from functools import lru_cache

import vanban as v

GIU = set("""và là của có không được cho với các những một để trong khi thì mà nên vì do bởi tại từ đến đã đang sẽ vẫn còn cũng chỉ mới lại ra vào lên xuống về qua theo như nếu tuy nhưng song hoặc hay
này đó kia ấy nào gì sao bao mỗi mọi từng cả rất quá lắm hơn nhất ngay luôn rồi xong phải cần nhằm bằng trên dưới sau trước giữa ngoài tới đều cùng nhau tự chưa chẳng đừng bị việc sự cái chiếc
thế vậy đây đấy à ạ nhé nhỉ thôi chứ trừ riêng khác thêm bớt tức hễ cứ càng vừa lúc đâu làm mấy nhiều ít hầu toàn bộ""".split())
GIU_ANH = set("""a an the and or but so because if then than that which who whom whose what when where why how while although though however also too very really just only even still already yet again not no nor never
of in on at to for from by with without into onto over under between through during before after about against as like up down out off i you he she it we they me him her us them my your his its our their this these those there here
is are was were be been being am do does did have has had will would can could should may might must shall one some any all each every both either neither few many much more most less least other another such same own
now well maybe perhaps quite rather almost always often sometimes usually s t re ve ll d m""".split())
CUA_SO, IT_NHAT = 70, 60  # chấm từng khúc chừng ấy chữ rồi lấy trung bình; dưới 60 chữ thì không chấm


def nhin(t, giu=GIU):
    """Bài qua mắt con bot: chữ nào không phải chữ nối, trợ từ, dấu câu thì thành x."""
    t = re.sub(r"\[[^\]\n]{1,80}\]|https?://\S+|[*_#>|`]+", " ", v.chuan(t).lower())
    t = re.sub(r"[‘’]", "'", t)
    t = re.sub(r"[“”]", '"', re.sub(r"[–—]", "-", re.sub(r"\d+(?:[.,:/]\d+)*", "x", t)))
    return [w if w in giu or not re.match(r"\w", w) else "x" for w in re.findall(r"\w+|[^\w\s]", t)]


def dac_trung(t, giu=GIU):
    """Cụm 1–4 mẩu liền nhau và số lần có mặt."""
    w = nhin(t, giu)
    return Counter(" ".join(w[i:i + n]) for n in (1, 2, 3, 4) for i in range(len(w) - n + 1))


def diem(t, hoc):
    """Dương là nghiêng về văn AI. hoc: {'nang': {cụm: (độ hiếm, trọng số)}, 'nen': hằng số}"""
    tong = dai = 0
    for k, n in dac_trung(t, GIU_ANH if hoc.get("anh") else GIU).items():
        if k in hoc["nang"]:
            hiem, nang = hoc["nang"][k]
            x = (1 + math.log(n)) * hiem
            tong += x * nang
            dai += x * x
    return hoc["nen"] + tong / math.sqrt(dai or 1)


def khuc(t):
    """Chia bài thành từng khúc câu liền nhau; khúc cuối quá ngắn thì nhập vào khúc trước."""
    ra, dang = [], []
    for c in v.cau(t):
        dang.append(" ".join(c.split()))
        if sum(len(x.split()) for x in dang) >= CUA_SO:
            ra.append(dang)
            dang = []
    if dang:
        if ra and sum(len(x.split()) for x in dang) < CUA_SO * .6:
            ra[-1] += dang
        else:
            ra.append(dang)
    return ra


def diem_bai(t, hoc):
    k = khuc(t)
    return sum(diem(" ".join(x), hoc) for x in k) / max(1, len(k))


@lru_cache(None)
def _hoc(ten="may_do.json"):
    with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), ten), encoding="utf-8") as f:
        return json.load(f)


def _mot_bot(t, h):
    d, lo, dai = diem_bai(t, h), [], min(len(khuc(t)), len(h["nguong"])) - 1  # bài dài thì điểm đều hơn, ngưỡng thấp hơn
    nguong, moc = h["nguong"][dai], h["moc_nguoi"][dai]
    for k in khuc(t) if d > nguong else []:
        ca = diem(" ".join(k), h)
        for i, c in enumerate(k):
            if len(c.split()) >= 5 and len(k) > 1:
                lo.append((ca - diem(" ".join(k[:i] + k[i + 1:]), h), c))
    lo.sort(key=lambda x: -x[0])
    return {"bao": d > nguong, "diem": round(d, 2), "nguong": nguong, "nguoi_cao_hon": sum(x >= d for x in moc) / len(moc), "cau": [c for _, c in lo[:max(1, min(5, len(lo) // 4))]]}


def cham(t):
    """None nếu bài quá ngắn. kieu: bot nào báo, [] nếu không bot nào báo. Các số lấy của bot thấy bài giống văn AI nhất."""
    if len(v.chu(t)) < IT_NHAT:
        return None
    viet = v.la_tieng_viet(t)
    ra = {k: _mot_bot(t, _hoc(f)) for k, f in ((("skill", "may_do.json"), ("thường", "may_do_ai.json")) if viet else (("thường", "may_do_en.json"),))}
    kieu = sorted((k for k in ra if ra[k]["bao"]), key=lambda k: ra[k]["nguoi_cao_hon"])
    return dict(ra[kieu[0]] if kieu else min(ra.values(), key=lambda x: x["nguoi_cao_hon"]), anh=not viet, kieu=kieu)


def main():
    a = [x for x in sys.argv[1:] if x != "--json"]
    if len(a) != 1:
        print(__doc__)
        sys.exit(2)
    try:
        t = v.doc(a[0])
    except v.LoiDoc as e:
        print(e)
        sys.exit(2)
    r = cham(t)
    if r is None:
        print(f"Không chấm: bài dưới {IT_NHAT} chữ.")
        sys.exit(2)
    if "--json" in sys.argv:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        n, loai = 100 * r["nguoi_cao_hon"], "văn AI tiếng Anh" if r["anh"] else {"skill": "văn AI qua skill", "thường": "văn chatbot"}[r["kieu"][0]] if r["kieu"] else "văn AI"
        print((f"BỊ BÁO: bài giống {loai}." if r["bao"] else f"CHƯA THẤY GIỐNG {loai}.")
              + f" Trong 100 bài người viết dài cỡ này có {'chưa tới 1' if n < 1 else f'khoảng {n:.0f}'} bài giống văn AI bằng hoặc hơn bài này.")
        if r["cau"]:
            print("\nCâu lộ nhất, nhờ người dùng nói lại bằng lời của họ; trợ lý đừng tự viết lại:")
            for c in r["cau"]:
                print("- " + c)
        print("\nCác bot này tự dựng, không phải GPTZero, Turnitin hay Copyleaks. Kết quả chỉ để sửa bài, không chứng minh ai viết.")
    sys.exit(1 if r["bao"] else 0)


if __name__ == "__main__":
    main()
