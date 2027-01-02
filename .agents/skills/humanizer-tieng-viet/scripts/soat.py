#!/usr/bin/env python3
"""Soát một bài: dấu hiệu văn AI, nhịp câu, khuôn lặp, chỗ viết không nhất quán.

python3 soat.py bai.txt [--giong GD-07] [--ho-so ho-so-giong.md] [--truoc cu1.txt cu2.txt] [--json]

Nhận .txt, .md, .docx; tiếng Việt hoặc tiếng Anh (tự nhận ra). Luật nằm ở luat.json, mốc so sánh
đo từ bài người viết (references/so-lieu-doi-chieu.md). Đây là thước để sửa bài, không phải máy dò AI:
bài không bị báo gì vẫn có thể do AI viết.
Mã thoát: 0 không thấy gì, 1 có chỗ cần xem, 2 lỗi đầu vào.
"""
import json
import os
import re
import sys
from collections import Counter
from statistics import mean, pstdev

import vanban as v

with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "luat.json"), encoding="utf-8") as _f:
    LUAT = json.load(_f)
THU_TU = {"kt": 0, "manh": 1, "vua": 2, "khung": 3, "yeu": 4, "bo": 5}
TEN_MUC = {"kt": "mạnh", "manh": "mạnh", "vua": "vừa", "khung": "khung", "yeu": "yếu", "bo": "không tính"}

# Mốc 1/10 (với cv, doi) và 9/10 (các cột khác) của bài người viết, trên 1.000 chữ
MOC = {
    "mxh": {"ten": "bài cá nhân", "cv": 0.35, "viec_su": 8.2, "nhung": 8.3, "nay": 15.5, "to": 3.2, "doi": 6.8},
    "bao": {"ten": "bài báo", "cv": 0.31, "viec_su": 14.8, "nhung": 18.1, "nay": 8.9, "to": 7.1, "doi": 0},
    "luan": {"ten": "khóa luận, báo cáo", "cv": 0.20, "viec_su": 17.0, "nhung": 10.0, "nay": 12.5, "to": 12.2, "doi": 0},
}
GIONG_MOC = {
    "mxh": "DS DT KT-07 GD-01 GD-03 GD-04 GD-07 DN-01 DN-03 DN-09 HC-10 HC-12 DG-06",
    "luan": "CN-05 GD-09 KT-09 KT-10",
    "khong": "HC DG KT GD-02 GD-08 DN-06 DN-07 DN-13 CN-02 CN-07",  # văn bản có khung: không đo nhịp
}
# Con số trên 100 chữ: 9/10 cao nhất của bài người viết (bài báo: tin tài chính), và số lần lặp đơn vị mà 99% bài người viết không tới
DON_SO, LAP_DON_VI = {"mxh": 8.7, "bao": 8.2, "luan": 12.5}, 4.5
CO_SO = re.compile(r"(?<![\w-])\d+(?:[.,:/]\d+)*")
DON_VI = re.compile(r"\busd\b|(?:\d|nghìn|ngàn|triệu|tỷ|tỉ) đồng\b|\bphần trăm\b|%")
# Từ đệm, từ nối kiểu nói: 99% bài người viết cùng thể loại, từ chừng ấy chữ trở lên, nằm dưới mức này (trên 1.000 chữ)
KHAU_NGU = re.compile(r"(?<!\w)(?:mà|rồi|thì|hẳn|chứ|đâu|mấy|luôn|đấy|ấy)(?!\w)")
TRAN_KHAU_NGU = {"mxh": ((250, 63), (150, 73), (80, 84)), "bao": ((150, 35),), "luan": ((150, 19), (80, 24))}
# K9, K10: chữ thường ngày người viết nào cũng dùng (trên 1.000 chữ). 98% bài người viết cùng thể loại, từ chừng ấy chữ trở lên, nằm trên mức này
CHU_THUONG = set("và các những của".split())
SAN_CHU_THUONG = {"mxh": ((250, 7.6),), "bao": ((250, 10.3), (150, 8.3)), "luan": ((250, 11.4), (150, 12.9), (80, 8.5)), "hc": ((250, 28.3),)}
# Tật của chính skill này: 99% bài người viết nằm dưới mức này; mốc giờ chính xác tới phút từ 3 lần thì chưa tới 1% bài
TAT = re.compile(r"(?<!\w)(?:chỗ|lúc|hôm|lần)(?!\w)")
TRAN_TAT = {"mxh": ((250, 20), (150, 31)), "bao": ((150, 16),), "luan": ((150, 13), (80, 14)), "hc": ((250, 6),)}
GIO_PHUT = re.compile(r"(?<!\d)\d{1,2} ?(?:giờ|h|:) ?\d{2}(?![\d/])")
TU_DEM = "hẳn|ngay|luôn|khá|cứ|đúng|thật|thực sự|hoàn toàn|cực kỳ|vô cùng|hết sức".split("|")
# Hai dòng đầu luôn đưa riêng ra đọc: người lướt chỉ thấy chừng này
DAU_BAI = 35
# Chặn ở mọi loại bài: từ xúc phạm trong lời người viết, và nền tảng làm việc của người ("Facebook chửi")
XUC_PHAM = re.compile(r"(?<!\w)(?:(?<!đại )ngu(?! ngơ| công| thuấn| cơ)|láo(?! liên)|mất dạy|mất nết|vô giáo dục|vô liêm sỉ|khốn nạn|khốn kiếp|mẹ kiếp|tiên sư|trơ trẽn|bỉ ổi|đểu cáng|hèn hạ|"
                      r"dốt nát|đần độn|não phẳng|não tôm|bại não|bã đậu|óc lợn|(?<!quả )(?<!hạt )(?<!cây )(?<!gỗ )(?<!vỏ )(?<!nhân )(?<!dầu )(?<!sữa )óc chó|chó má|xạo chó|như hạch|như hủi|rẻ rách|(?:bọn|lũ|đồ|thằng) khốn|"
                      r"đồ (?:điên|khùng|hâm|rác|chó)|(?:câm|im) (?:mồm|miệng)|cút xéo|(?<!bề )mặt dày(?! \d)|thằng cha|con mụ|đéo|địt|đcm|đkm|vcl|vkl|clgt)(?!\w)")
CHUI = re.compile(r"(?<!\w)chửi(?!\w)")
TRICH_DAN = re.compile(r"[\"“][^\"”\n]{0,300}[\"”]")
NEN_TANG = re.compile(r"(?<!\w)(?:facebook|fb|tiktok|youtube|instagram|zalo|threads|mạng xã hội|cõi mạng|cả mạng|internet)(?: (?:lại|đang|cũng|đã|vừa|bỗng|mấy hôm nay|hôm nay))* "
                      r"(?:chửi|mắng|chê|giận|cười|khen|bênh|ném đá|trách|lên án|tẩy chay|chế giễu|tức)(?!\w)")
QUA_NEN_TANG = re.compile(r"(?:đăng|lên|trên|vào|ở|dùng|lướt|bằng|(?<!hôm )(?<!tuần )(?<!tháng )(?<!năm )(?<!đêm )(?<!ngày )(?<!gian )qua) $")  # "đăng Facebook khen quán": người đăng mới là người khen
KHONG_CHAN = {"H7"}  # tên cơ quan cũ: giữ nguyên, chỉ ghi [cần kiểm tra]
# Khung cố định của bài nhận định thị trường do AI viết; người thật thường thiếu phần này phần kia
KHUNG_TRADE = (("mở bằng mốc giờ", r"\A\W*(?:lúc \d|(?:rạng |đầu giờ )?sáng nay|hôm nay|tối qua|đêm qua)"), ("tin, vĩ mô, tâm lý", r"\betf\b|fear (?:and|&) greed|lạm phát|lãi suất|\bfed\b"),
               ("phái sinh", r"\bfunding\b|long[ /-]?short|hợp đồng mở|\boi\b"), ("kế hoạch đủ điểm cắt, mục tiêu", r"(?s)(?:dừng lỗ|cắt lỗ|\bsl\b).*(?:mục tiêu|chốt lời|\btp\b)"))
DOI = set("thì vì nếu nhưng vậy chứ rồi nên".split())
TO = r"\b(?:nâng cao|quan trọng|hiệu quả|tối ưu|toàn diện|hiện đại|bền vững|đột phá|then chốt|khả năng|đáng kể)\b"
MO_TRUU = re.compile(r"(?:việc|sự|điều (?:này|đó))\b")
NOI_DAU = re.compile(r"(?:bên cạnh đó|ngoài ra|hơn (?:thế )?nữa|đồng thời|không những vậy|qua đó|từ đó|nhờ (?:vậy|đó)|do đó|"
                     r"chính vì (?:vậy|thế)|thêm vào đó|mặt khác|tuy nhiên|cuối cùng|trước hết|tiếp theo)\b")
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27BF\u2B50\u2B55]")
CHO_TRONG = re.compile(r"\[(?:cần|x\]|…|\.\.\.)[^\]\n]*\]?")


def chon_moc(giong, t):
    if giong:
        g = giong.upper()
        for loai in ("mxh", "luan", "khong"):
            ds = GIONG_MOC[loai].split()
            if g in ds:
                return loai
        for loai in ("mxh", "khong"):
            if g.split("-")[0] in GIONG_MOC[loai].split():
                return loai
        return "bao"
    return "mxh" if re.search(r"\b(?:mình|tụi|anh em|mọi người ơi)\b", t.lower()) or EMOJI.search(t) else "bao"


def _tim(luat, thap, md, nhom, goc=None):
    """Các chỗ khớp luật; một đoạn chữ chỉ tính cho một dấu hiệu, dấu hiệu mạnh được tính trước.
    khong: chữ quanh chỗ khớp cho thấy từ ấy dùng đúng nghĩa đen (ngọn lửa trong báo cáo cháy) thì bỏ qua."""
    da, ra = [], []
    for x in sorted(luat, key=lambda x: THU_TU[x["muc"]]):
        if not x["mau"] or (md and x.get("khong_md")) or any(nhom and (nhom == g or nhom.split("-")[0] == g) for g in x.get("tru", ())):
            continue
        if x.get("khi") and not re.search(x["khi"], thap):
            continue
        cho = []
        for p in x["mau"]:
            if isinstance(p, dict):  # mẫu này là quy ước ở vài giọng: số [4] trong luận văn là trích dẫn
                if nhom in p["tru"]:
                    continue
                p = p["p"]
            for m in re.finditer(p, thap):
                quanh = (goc or thap)[max(0, m.start() - 40):m.end() + 40]
                if m.end() > m.start() and all(m.end() <= a or m.start() >= b for a, b in da + cho) and not any(re.search(k, quanh) for k in x.get("khong", ())):
                    cho.append((m.start(), m.end()))
        if len(cho) >= x.get("nguong", 1):
            da += cho
            ra.append((x, sorted(cho)))
    return ra


def _trich(t, a, b):
    c = max(t.rfind("\n", 0, a) + 1, a - 18)
    d = t.find("\n", b)
    d = min(len(t) if d < 0 else d, max(b + 18, a + 40))
    return ("…" if c > t.rfind("\n", 0, a) + 1 else "") + t[c:d].strip() + ("…" if d < len(t) and t[d] != "\n" else "")


def dem(doan):
    cau = [c for d in doan for c in d]
    dai = [len(v.chu(c)) for c in cau]
    w = [x for c in cau for x in v.chu(c)]
    n, thap = len(w), " ".join(cau).lower()
    k = 1000 / max(1, n)
    c = Counter(w)
    return {
        "n": n, "cau": cau, "dai": dai, "cv": pstdev(dai) / mean(dai) if len(dai) > 1 else 0.0,
        "viec_su": (c["việc"] + c["sự"]) * k, "nhung": c["những"] * k, "nay": c["này"] * k,
        "to": len(re.findall(TO, thap)) * k,
        "doi": (sum(c[x] for x in DOI) + len(re.findall(r"\bmà\b(?! còn)", thap))) * k,
        "dem": c,
    }


def _khuon(doan):
    """Khuôn lặp trong chính bài: mở đoạn, đóng đoạn, mở câu, cụm từ."""
    ra, nhieu = [], [d for d in doan if len(d) >= 2]
    cau = [c for d in doan for c in d]
    k = len(nhieu)
    for ma, vi, ten in (("I13", 0, "MỞ ĐOẠN BẰNG CÂU NHÃN"), ("I3", -1, "ĐÓNG ĐOẠN BẰNG CÂU CHỐT NGẮN")):
        ngan = [d[vi] for d in nhieu if len(v.chu(d[vi])) <= 8]
        if len(ngan) >= 3 and len(ngan) / k >= 0.6:
            ra.append({"ma": ma, "mo_ta": f"{ten}: {len(ngan)}/{k} đoạn: " + " | ".join(ngan[:4])})
    dau = Counter(" ".join(v.chu(c)[:2]) for c in cau if len(v.chu(c)) >= 5)
    lap = [f"{w} ({n})" for w, n in dau.items() if n >= 3 and n / len(cau) >= 0.25]
    if lap:
        ra.append({"ma": "B2", "mo_ta": "MỞ CÂU GIỐNG NHAU: " + ", ".join(lap)})
    cum = Counter()
    for c in cau:
        w = [x for x in v.chu(c) if not x[0].isdigit()]
        cum.update({" ".join(w[i:i + 3]) for i in range(len(w) - 2)})
    lap = [f"{g} ({n})" for g, n in cum.most_common(5) if n >= 4]
    if lap:
        ra.append({"ma": "B2", "mo_ta": "CỤM LẶP TỪ 4 LẦN: " + ", ".join(lap)})
    chuoi, dai = 1, [len(v.chu(c)) for d in nhieu for c in d]
    for a, b in zip(dai, dai[1:]):
        chuoi = chuoi + 1 if min(a, b) >= 6 and abs(a - b) <= 0.15 * max(a, b) else 1
        if chuoi == 4:
            ra.append({"ma": "B3", "mo_ta": "BỐN CÂU LIỀN DÀI GẦN BẰNG NHAU"})
            break
    return ra


def _nhip_viet(f, moc):
    ra, m, n = [], MOC[moc], f["n"]
    d, k = f["dai"], n / 1000
    if len(d) >= 5 and f["cv"] < m["cv"]:
        ra.append({"ma": "B3", "mo_ta": f"NHỊP ĐỀU: câu dài {min(d)}–{max(d)} chữ, độ lệch {f['cv']:.2f}; 9/10 {m['ten']} người viết trên {m['cv']:.2f}"})
    if n >= 150 and max(d) < 30:
        ra.append({"ma": "I10", "mo_ta": f"KHÔNG CÓ CÂU DÀI: dài nhất {max(d)} chữ. Nối vài ý vốn dính nhau thành một câu"})
    if f["viec_su"] > m["viec_su"] and f["viec_su"] * k >= 3:
        ra.append({"ma": "C3", "mo_ta": f"DANH TỪ HÓA: {f['viec_su']:.0f} lần việc/sự trên 1.000 chữ (mốc {m['viec_su']:.0f}). Đưa về động từ, có người làm chủ ngữ"})
    if f["nhung"] > m["nhung"] and f["nhung"] * k >= 3:
        ra.append({"ma": "C3", "mo_ta": f"THỪA \"những\": {f['nhung']:.0f} trên 1.000 chữ (mốc {m['nhung']:.0f})"})
    if f["to"] > m["to"] and f["to"] * k >= 3:
        ra.append({"ma": "K4", "mo_ta": f"DÀY TỪ ĐÁNH GIÁ (nâng cao, hiệu quả, quan trọng…): {f['to']:.0f} trên 1.000 chữ (mốc {m['to']:.0f}). Đổi thành số liệu hoặc việc cụ thể"})
    if f["nay"] > m["nay"] and f["nay"] * k >= 4:
        ra.append({"ma": "K6", "mo_ta": f"LẶP \"này\": {f['nay']:.0f} trên 1.000 chữ (mốc {m['nay']:.0f}). Gọi tên lại, dùng đó, ấy, hoặc lược"})
    if n >= 120 and f["doi"] < m["doi"]:
        ra.append({"ma": "K5", "mo_ta": f"VẮNG TỪ NỐI ĐỜI THƯỜNG (thì, vì, nên, nếu, mà…): {f['doi']:.0f} trên 1.000 chữ; 19/20 {m['ten']} người viết trên {m['doi']:.0f}. Xem noi-y.md"})
    mo = [c for c in f["cau"] if MO_TRUU.match(c.lower())]
    if len(mo) >= 2:
        ra.append({"ma": "I8", "mo_ta": f"MỞ CÂU BẰNG Việc/Sự/Điều này: {len(mo)} câu: " + " | ".join(c[:42] + "…" for c in mo[:3])})
    noi = [c for c in f["cau"] if NOI_DAU.match(c.lower())]
    if len(noi) >= 3 or (len(noi) >= 2 and len(noi) / len(f["cau"]) >= 0.3):
        ra.append({"ma": "B4", "mo_ta": f"TỪ NỐI ĐẦU CÂU: {len(noi)}/{len(f['cau'])} câu: " + ", ".join(NOI_DAU.match(c.lower()).group(0) for c in noi[:5])})
    return ra


def _so_lieu(t, f, moc, giong):
    """Dồn số, lặp đơn vị (I11) và khung cố định của bài nhận định thị trường (I12)."""
    ra, thap, n = [], t.lower(), f["n"]
    if (giong or "").upper() == "DS-10":
        hoi = [c for c in f["cau"][-3:] if re.search(r"\bhay\b(?! không| chưa| là\b| ho\b)[^?]*\?", c.lower())]
        if hoi:
            ra.append({"ma": "I4", "mo_ta": f"KẾT BẰNG CÂU HỎI CHỌN A HAY B: {hoi[0]} Bỏ, hoặc hỏi một câu mình thật sự muốn biết"})
    if n < 120:
        return ra
    so, dv = len(CO_SO.findall(thap)), len(DON_VI.findall(thap))
    if 100 * so / n > DON_SO[moc]:
        ra.append({"ma": "I11", "mo_ta": f"DỒN SỐ LIỆU: {so} con số trong {n} chữ; 19/20 bài người viết dưới {DON_SO[moc]:.0f} số trên 100 chữ. Số nào không dẫn tới quyết định thì đề xuất bỏ"})
    if 100 * dv / n > LAP_DON_VI:
        ra.append({"ma": "I11", "mo_ta": f"LẶP ĐƠN VỊ: USD, đồng, phần trăm, % tới {dv} lần. Người trong nghề ghi gọn, nêu đơn vị một lần"})
    if (giong or "").upper() == "DS-10":
        co = [ten for ten, p in KHUNG_TRADE if re.search(p, thap)]
        if any(c.strip().endswith("?") for c in f["cau"][-3:]):
            co.append("kết bằng câu hỏi")
        if len(co) >= 4:
            ra.append({"ma": "I12", "mo_ta": "ĐỦ BỘ KHUNG QUEN CỦA BÀI TRADE: " + " → ".join(co) + ". Bỏ bớt phần không dẫn tới lệnh, đổi cửa vào"})
    return ra


def _de_hieu_lam(t, dau, dang):
    """Từ nặng (E5), nền tảng làm người (I8). dang: bài đăng cá nhân, hai dòng đầu xét cả chữ trong ngoặc kép."""
    thap, dau = t.lower(), dau.lower()
    loi, ra = TRICH_DAN.sub(" ", thap), []
    o_dau = CHUI.findall(dau) + XUC_PHAM.findall(dau) if dang else []
    nang = list(dict.fromkeys(o_dau + XUC_PHAM.findall(loi) + (["chửi"] if dang and len(CHUI.findall(loi)) >= 3 else [])))
    if nang:
        ra.append({"ma": "E5", "chan": f"từ nặng: {', '.join(nang)}", "mo_ta": f"TỪ NẶNG {'NGAY HAI DÒNG ĐẦU' if o_dau else 'TRONG LỜI NGƯỜI VIẾT'}: {', '.join(nang)}. "
                   "Người đọc dễ tưởng người viết đang chửi. Đổi từ khác; thuật lời người khác thì để đoạn sau, trong ngoặc kép, nói rõ ai nói"})
    for m in NEN_TANG.finditer(thap):
        if QUA_NEN_TANG.search(thap[max(0, m.start() - 12):m.start()]):
            continue
        c = t[m.start():m.end()]
        ra.append({"ma": "I8", "chan": f'"{c}"', "mo_ta": f'NỀN TẢNG LÀM NGƯỜI: "{c}". Viết rõ ai: nhiều người trên Facebook, mấy anh em trong nhóm…'})
    return ra


def mat_do_khau_ngu(t):
    """(số từ đệm, từ nối kiểu nói trên 1.000 chữ, [(từ, số lần), …] nhiều trước)."""
    dem_tu, n = Counter(KHAU_NGU.findall(t.lower())), len(t.split())
    return (1000 * sum(dem_tu.values()) / n if n else 0.0), dem_tu.most_common()


def _khau_ngu(t, f, moc):
    """Chiều ngược của giọng máy: nêm khẩu ngữ dày quá, hoặc một từ đệm lặp ba lần trong một đoạn (I9)."""
    ra = []
    tran = next((m for co, m in TRAN_KHAU_NGU[moc] if f["n"] >= co), None)
    d, ds = mat_do_khau_ngu(t)
    if tran and d > tran:
        ra.append({"ma": "I9", "mo_ta": f"KHẨU NGỮ DÀY: {', '.join(f'{k} {s}' for k, s in ds[:5])}; cả thảy {d:.0f} trên 1.000 chữ, 99/100 bài người viết cùng cỡ dưới {tran}. "
                   "Câu nào bỏ từ ấy đi mà ý vẫn liền thì bỏ"})
    for i, d in enumerate((x for x in t.split("\n") if x.strip()), 1):
        for k in TU_DEM:
            s = len(re.findall(r"(?<!\w)" + k + r"(?!\w)", d.lower())) if len(d.split()) <= 200 else 0
            if s >= 3:
                ra.append({"ma": "I9", "mo_ta": f'LẶP TỪ ĐỆM: "{k}" {s} lần trong đoạn {i}. Giữ một chỗ, còn lại bỏ hoặc nói cách khác'})
    return ra


def _san(t, f, moc, giong):
    """Sạch quá mức cũng lộ: thiếu chữ thường, và tật riêng của skill."""
    moc, n, ra = "hc" if (giong or "").upper()[:2] in ("HC", "DG") else moc, f["n"], []
    w = v.chu(t)
    if n >= 150 or moc == "luan":
        k = 1000 * sum(x in CHU_THUONG for x in w) / max(1, n)
        san = next((x for dai, x in SAN_CHU_THUONG.get(moc, ()) if n >= dai), 0)
        if k < san:
            khong = [x for x in ("và", "các", "những", "của") if x not in w]
            ra.append({"ma": "K9", "mo_ta": f"THIẾU CHỮ THƯỜNG: {k:.0f} chữ 'và, các, những, của' trên 1.000 chữ; 98% bài người viết trên {san:.0f}" + (f". Cả bài không có: {', '.join(khong)}" if khong else "")
                       + ". Nối lại hai ý vốn đi đôi, trả số nhiều về chỗ nói nhiều thứ; đừng rắc cho đủ số"})
    tat, tran = 1000 * len(TAT.findall(t.lower())) / max(1, n), next((x for dai, x in TRAN_TAT.get(moc, ()) if n >= dai), 1e9)
    gio = GIO_PHUT.findall(t.lower())
    if tat > tran or n >= 150 and len(gio) >= 3 and moc in ("mxh", "bao"):
        ly = ([f"{len(TAT.findall(t.lower()))} chữ 'chỗ, lúc, hôm, lần'"] if tat > tran else []) + ([f"{len(gio)} mốc giờ tới từng phút"] if len(gio) >= 3 else [])
        ra.append({"ma": "K10", "mo_ta": "TẬT CỦA CHÍNH SKILL: " + ", ".join(ly) + ". Gọi thẳng tên sự việc; giờ giấc không quyết định gì thì nói 'rạng sáng', 'sáng nay'"})
    return ra


# "not X. It's Y", "not because X. Because Y", "is X, not Y.": một lần thì người viết hay dùng, từ hai lần là khuôn
DOI_LAP_ANH = re.compile(r"\b(?:is|are|was|were|it's|that's|you're|we're|they're|he's|she's|i'm|isn't|aren't|wasn't|weren't)(?<=n't)? ?(?:(?<=n't )|not )[^.!?\n]{2,140}[.!]\s+(?:it|they|that|this|you|he|she|we)(?:'s|'re| is| are)\b(?! not\b|n't)"
                         r"|\bnot because [^.!?\n]{2,120}[.!]\s+because\b|\b(?:is|are|'s|'re) [^.!?,;\n]{2,70}, not (?:an? |the )?[a-z' -]{2,40}[.!](?=\s|$)")


def _doi_lap_anh(t):
    c = [" ".join(m.group(0).split())[:90] for m in DOI_LAP_ANH.finditer(re.sub("[‘’]", "'", t.lower()))]
    return [{"ma": "EN17", "mo_ta": f"NOT X, THEN Y {len(c)} lần, hai vế nằm ở hai câu: " + " | ".join(c[:3]) + ". Giữ nhiều nhất một, còn lại nói thẳng vế sau"}] if len(c) >= 2 else []


def _nhip_anh(f):
    ra, d, c = [], f["dai"], f["dem"]
    if len(d) >= 5 and f["cv"] < 0.20:
        ra.append({"ma": "EN16", "mo_ta": f"EVEN RHYTHM: câu dài {min(d)}–{max(d)} từ, độ lệch {f['cv']:.2f}; 9/10 bài người viết trên 0.20"})
    if f["n"] >= 150 and not any(c[x] for x in ("so", "because", "but", "very", "just", "quite")):
        ra.append({"ma": "EN15", "mo_ta": "Không có so, because, but, just, quite, very nào trong cả bài"})
    return ra


def _trinh_bay(t, md):
    ra = []
    if md:
        dam = [m.group(0) for d in t.split("\n") if not re.match(r"\s*(#|\|)", d) for m in re.finditer(r"(?<!^)\*\*[^*\n]+\*\*", d)]
        if len(dam) >= 3:
            ra.append({"ma": "D1", "mo_ta": f"IN ĐẬM {len(dam)} chỗ trong văn xuôi"})
    dong = [d for d in t.split("\n") if d.strip()]
    hoa = [d.strip("# *") for d in dong if not d.lstrip().startswith("|") and len(d.split()) >= 4 and len(d) < 90 and not d.isupper() and not re.search(r"[.,;:]\s*$", d)
           and all(w[0].isupper() for w in re.findall(r"[^\W\d_]+", d))]
    if hoa:
        ra.append({"ma": "D3", "mo_ta": "TIÊU ĐỀ VIẾT HOA TỪNG CHỮ: " + " | ".join(hoa[:3])})
    so = len(EMOJI.findall(t))
    if so >= 3:
        ra.append({"ma": "D3", "mo_ta": f"{so} EMOJI trong bài"})
    for a, b in zip(dong, dong[1:]):
        if a.startswith("#"):
            x, y = v.chu(a), v.chu(b)
            if len(x) >= 3 and x == y[:len(x)]:
                ra.append({"ma": "D5", "mo_ta": f"CÂU ĐẦU LẶP TIÊU ĐỀ: {a.strip('# ')}"})
    return ra


def nhat_quan(t, giong=None):
    """Không phải dấu hiệu AI: chỗ một bài dùng hai cách viết, hai vùng từ."""
    ra, thap = [], t.lower()
    for q in LUAT["nhat_quan"]:
        a, b = len(re.findall(q["a"], thap)), len(re.findall(q["b"], thap))
        if a and b:
            ra.append(f"{q['ten']}: có cả {q['an']} ({a}) và {q['bn']} ({b}), chọn một")
        elif b and not a and q.get("sgk") and (giong or "").upper().startswith("GD"):
            ra.append(f"{q['ten']}: bài viết {q['bn']}; chính tả sách giáo khoa (Quyết định 1989/QĐ-BGDĐT) viết {q['an']}")
    bac, nam = (sorted(set(re.findall(LUAT["vung_mien"][k], thap))) for k in ("bac", "nam"))
    if bac and nam:
        ra.append(f"từ hai miền trong một bài: {', '.join(bac[:3])} (Bắc) và {', '.join(nam[:3])} (Nam); theo quê người viết hoặc người đọc")
    return ra


def so_bai_truoc(t, truoc):
    """Bài mới có dùng lại khung của bài trước không (I12)."""
    ra, d = [], v.doan_xuoi(t)
    if not d:
        return ra
    hoi = lambda z: any(c.strip().endswith("?") for x in z[-2:] for c in x)
    for i, c in enumerate(truoc, 1):
        b, gi = v.doan_xuoi(c), []
        if not b:
            continue
        if len(b) == len(d) and len(d) >= 2:
            gi.append(f"cùng {len(d)} đoạn")
        if v.chu(b[0][0])[:2] == v.chu(d[0][0])[:2]:
            gi.append("câu mở giống nhau")
        if hoi(b) and hoi(d):
            gi.append("cùng kết bằng câu hỏi")
        if len(gi) >= 2:
            ra.append({"ma": "I12", "mo_ta": f"DÙNG LẠI KHUNG CỦA BÀI TRƯỚC {i}: " + ", ".join(gi)})
    return ra


def soat(t, giong=None, md=False, truoc=()):
    t = v.chuan(t)
    trong = CHO_TRONG.findall(t)
    sach = CHO_TRONG.sub(lambda m: " " * len(m.group(0)), t)
    viet = v.la_tieng_viet(sach)
    thap = sach.lower()
    if len(thap) != len(sach):  # vài ký tự hiếm đổi độ dài khi viết thường
        sach = t = thap
    doan = v.doan_xuoi(sach)
    f, moc = dem(doan), chon_moc(giong, t) if viet else "en"
    mo_dau = " ".join(" ".join(f["cau"]).split()[:DAU_BAI]) if viet else ""
    dau_hieu = []
    for x, cho in _tim(LUAT["vi" if viet else "en"], thap, md, (giong or "").upper(), sach):
        dau_hieu.append({"ma": x["ma"], "ten": x["ten"], "muc": x["muc"], "sua": x["sua"], "cho": [
            {"doan": len([d for d in sach[:a].split("\n") if d.strip()]) + (0 if sach[:a].split("\n")[-1].strip() else 1), "dau": a, "cuoi": b, "trich": _trich(t, a, b)} for a, b in cho]})
    lech = _trinh_bay(sach, md)
    if f["n"] and moc in MOC:
        lech = _nhip_viet(f, moc) + _khuon(doan) + _so_lieu(sach, f, moc, giong) + _khau_ngu(sach, f, moc) + lech
    elif f["n"] and moc == "en":
        lech = _nhip_anh(f) + _doi_lap_anh(sach) + lech
    if viet:
        lech += _san(sach, f, moc, giong)
        lech = _de_hieu_lam(sach, mo_dau, giong.upper().startswith("DS") if giong else moc == "mxh") + lech
    lech += so_bai_truoc(sach, truoc)
    chan = [f"{x['ma']} {x['ten'][0].lower() + x['ten'][1:]}" for x in dau_hieu if x["muc"] == "kt" and x["ma"] not in KHONG_CHAN]
    chan += [f"{x['ma']} {x['chan']}" for x in lech if x.get("chan")]
    diem = None
    if f["n"] >= 120:
        tho = sum(LUAT["diem"][x["muc"]] * len(x["cho"]) for x in dau_hieu)
        diem = min(100, round(tho * 300 / f["n"]) + (10 if any(x["ma"] in ("B3", "EN16") for x in lech) else 0))
    return {
        "ngon_ngu": "vi" if viet else "en", "so_chu": f["n"], "so_cau": len(f["dai"]), "so_doan": len(doan), "moc": moc,
        "chan": chan, "mo_dau": mo_dau, "dau_hieu": dau_hieu, "lech": lech, "nhat_quan": nhat_quan(sach, giong) if viet else [], "cho_bo_sung": trong, "diem_tu_ngu": diem,
        "loi_nguoi_viet": [] if viet else [{"sai": x["sai"], "dung": x["dung"]} for x in LUAT["en_loi_nguoi_viet"] if re.search(x["mau"], thap)],
    }


def in_ra(r):
    ten = MOC[r["moc"]]["ten"] if r["moc"] in MOC else {"khong": "văn bản có khung, không đo nhịp", "en": "tiếng Anh"}[r["moc"]]
    print(f"{r['so_chu']} chữ, {r['so_cau']} câu, {r['so_doan']} đoạn. So với: {ten}.")
    if r["chan"]:
        print("\nPHẢI SỬA TRƯỚC KHI TRẢ BÀI: " + "; ".join(r["chan"]) + ".\n   Dòng này còn hiện thì chưa trả. Đúng là lời trích, hoặc chính người dùng gõ chữ ấy, thì hỏi rồi hãy giữ.")
    if r["mo_dau"]:
        print(f"\nHAI DÒNG ĐẦU, đọc riêng như người chưa biết chuyện: “{r['mo_dau']}…”\n   Điền thử: ai, làm gì, với ai, vì sao. Ô nào phải đoán, hoặc ra thứ không biết làm việc ấy, thì viết lại câu.")
    if r["dau_hieu"]:
        print("\nDẤU HIỆU (mạnh trước)")
        for x in r["dau_hieu"]:
            print(f"{x['ma']} [{TEN_MUC[x['muc']]}] ×{len(x['cho'])} {x['ten']} → {x['sua']}")
            for c in x["cho"][:3]:
                print(f"   đoạn {c['doan']}: {c['trich']}")
    if r["lech"]:
        print("\nNHỊP, KHUÔN, TRÌNH BÀY")
        for x in r["lech"]:
            print(f"{x['ma']} {x['mo_ta']}")
    for nhan, ds in (("KHÔNG NHẤT QUÁN (không phải dấu hiệu AI)", r["nhat_quan"]), ("LỖI TIẾNG ANH NGƯỜI VIỆT HAY MẮC", [f"{x['sai']} → {x['dung']}" for x in r["loi_nguoi_viet"]]),
                     ("KHÁC HỒ SƠ GIỌNG", r.get("ho_so", []))):
        if ds:
            print("\n" + nhan)
            for x in ds:
                print("- " + x)
    if r["cho_bo_sung"]:
        print(f"\nChỗ chờ bổ sung: {len(r['cho_bo_sung'])}")
    if r["diem_tu_ngu"] is None:
        print("\nBài dưới 120 chữ: không cho điểm, đọc bằng mắt.")
    else:
        print(f"\nĐiểm từ ngữ, phần máy thấy: {r['diem_tu_ngu']}/100. Khung: {len({x['ma'] for x in r['lech'] if x['ma'][0] in 'IK'})} dấu hiệu máy đo được.")
    mat = [f"{x['ma']} {x['ten']}" for x in LUAT["vi"] if not x["mau"] and x.get("may") != "ham" and x["muc"] != "bo"]
    if r["ngon_ngu"] == "vi":
        print("Còn phải tự đọc: " + "; ".join(mat) + ".")


def main():
    a, giong, ho_so, truoc = sys.argv[1:], None, None, []
    js = "--json" in a
    a = [x for x in a if x != "--json"]
    try:
        for co in ("--giong", "--ho-so"):
            if co in a:
                i = a.index(co)
                if co == "--giong":
                    giong = a[i + 1]
                else:
                    ho_so = a[i + 1]
                del a[i:i + 2]
        if "--truoc" in a:
            i = a.index("--truoc")
            truoc = a[i + 1:]
            del a[i:]
        if len(a) != 1:
            raise IndexError
    except IndexError:
        print(__doc__)
        sys.exit(2)
    try:
        r = soat(v.doc(a[0]), giong, a[0].lower().endswith(".md"), [v.doc(p) for p in truoc])
        if ho_so:
            import ho_so as h
            r["ho_so"] = h.so(h.doc_ho_so(ho_so), v.doc(a[0]))
    except v.LoiDoc as e:
        print(e)
        sys.exit(2)
    if js:
        print(json.dumps(r, ensure_ascii=False, indent=1))
    else:
        in_ra(r)
    sys.exit(1 if r["dau_hieu"] or r["lech"] or r.get("ho_so") else 0)


if __name__ == "__main__":
    main()
