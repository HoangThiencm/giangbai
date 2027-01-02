#!/usr/bin/env python3
"""Kho đoạn mẫu: mỗi loại văn bản một file, để học cách người ta viết loại ấy.

python3 kho.py                                danh sách loại
python3 kho.py "báo cáo thực tập" [--ve bai.txt] [--so 8]
                                              mở loại khớp nhất; gõ mã hay tên thường gọi, có dấu hay không đều được
                                              --ve: bài đang viết (file hoặc vài chữ), hay tên nơi, gọi như ngoài đời ("nhà máy nhiệt điện",
                                              "trạm y tế xã"), để chọn đoạn mẫu gần nhất; --so: số đoạn in ra
python3 kho.py them bai1.docx bai2.txt --loai "báo cáo sự cố" [--rieng kho-rieng.md] [-o nơi-ghi] [--moi-truong "nhà máy"] [--che-so] [--giu-ca]
                                              thêm bài thật của người dùng vào kho riêng, tự che tên, số điện thoại, email…
                                              --moi-truong: nơi bài ra đời, để sau tìm được theo nơi
python3 kho.py gop may-nha.md may-co-quan.md [-o kho-chung.md]
                                              gộp nhiều bản kho riêng; các bản đưa vào giữ nguyên

Kho riêng là các file kho-rieng*.md (hoặc thư mục kho-rieng/) ở nơi đang đứng, hay chỉ ra bằng --rieng; đoạn trong đó được in trước kho chung.
Kho chỉ được viết nối thêm, không bao giờ viết lại phần đã có. Chưa có kho thì lập file mới mang tên theo ngày giờ, để người dùng
lưu về không đè lên kho đang cất. -o là một thư mục thì mỗi lần thêm thành một file mới.
--che-so che luôn các con số; --giu-ca giữ cả đoạn trông giống AI viết.
"""
import datetime
import glob
import hashlib
import math
import os
import re
import shutil
import sys
import unicodedata
from collections import Counter
from functools import lru_cache

import soat
import vanban as v

SKILL = os.path.realpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
THU_MUC = os.path.join(SKILL, "references", "kho")
THEM = os.path.join(THU_MUC, "them")  # đoạn thêm sau vào kho chung: mỗi lần một file mới, file của từng loại giữ nguyên
TOI_DA = 6  # số đoạn lấy từ mỗi bài: rải từ đầu tới cuối bài, đủ học cách viết mà mở ra vẫn gọn
IN_RIENG, IN_CHUNG = 4, 5  # số đoạn in ra mỗi lần mở: kho có vài đoạn hay vài nghìn đoạn thì AI cũng chỉ đọc chừng ấy
DAI = 260  # chữ; đoạn dán tay dài hơn thì tách theo từng đoạn văn
MOI_TRUONG = ["trường học", "đại học, nghiên cứu", "bệnh viện, y tế", "điện lực, năng lượng", "nhà máy, an toàn lao động", "xây dựng, nhà đất", "giao thông, vận tải",
              "nông nghiệp, nông thôn", "môi trường, thiên tai", "thuế, hải quan", "ngân hàng, tài chính", "doanh nghiệp, thương mại", "lao động, bảo hiểm", "tòa án, tư pháp",
              "công an, quân đội, chữa cháy", "chi bộ, Đảng", "công đoàn, đoàn thể", "xã, phường, thôn", "cơ quan nhà nước", "báo chí, xuất bản", "văn hóa, du lịch, thể thao",
              "công nghệ thông tin", "cộng đồng mạng", "gia đình, đời sống", "văn học"]  # nơi đoạn văn ra đời; thêm tên mới thì viết nối vào cuối
GOI_KHAC = {  # người ta gọi nơi ấy bằng những tên này. So không dấu, tên dài thắng tên ngắn ("nhà máy nhiệt điện" thắng "nhà máy")
    "trường học": "mầm non|mẫu giáo|tiểu học|thcs|thpt|trường mầm non|trường mẫu giáo|trường tiểu học|trường cấp 1|trường cấp 2|trường cấp 3|trường thcs|trường thpt|trường phổ thông|phòng giáo dục|sở giáo dục|phòng gd|sở gd",
    "đại học, nghiên cứu": "trường đại học|trường cao đẳng|học viện|giảng đường|viện nghiên cứu|phòng thí nghiệm",
    "bệnh viện, y tế": "bệnh viện|trạm y tế|phòng khám|trung tâm y tế|nhà thuốc|hiệu thuốc|sở y tế|khoa cấp cứu",
    "điện lực, năng lượng": "nhà máy điện|nhà máy nhiệt điện|nhà máy thủy điện|nhiệt điện|thủy điện|điện gió|điện mặt trời|trạm biến áp|trạm điện|lưới điện|công ty điện lực|ngành điện|evn",
    "nhà máy, an toàn lao động": "nhà máy|nhà xưởng|xưởng|phân xưởng|xí nghiệp|khu công nghiệp|mỏ than|hầm lò|dây chuyền sản xuất",
    "xây dựng, nhà đất": "công trường|công trình xây dựng|chung cư|bất động sản|ban quản lý dự án|nhà thầu",
    "giao thông, vận tải": "bến xe|sân bay|cảng biển|bến cảng|đường sắt|nhà ga|hãng tàu|hãng xe|hãng taxi|công ty vận tải",
    "nông nghiệp, nông thôn": "hợp tác xã|htx|trang trại|trại chăn nuôi|trại lợn|trại gà|khuyến nông|nhà vườn",
    "môi trường, thiên tai": "bãi rác|trạm xử lý nước thải|xử lý nước thải|phòng chống thiên tai|phòng chống lụt bão|đài khí tượng|vùng lũ",
    "thuế, hải quan": "cục thuế|chi cục thuế|cơ quan thuế|cục hải quan|chi cục hải quan|cửa khẩu",
    "ngân hàng, tài chính": "ngân hàng|quỹ tín dụng|phòng kế toán|phòng tài chính|sở tài chính|công ty chứng khoán|công ty kiểm toán|kho bạc",
    "doanh nghiệp, thương mại": "công ty|văn phòng công ty|cửa hàng|siêu thị|khởi nghiệp|startup",
    "lao động, bảo hiểm": "bảo hiểm xã hội|bhxh|trung tâm việc làm|trung tâm dịch vụ việc làm|xuất khẩu lao động|sở lao động",
    "tòa án, tư pháp": "tòa án|viện kiểm sát|văn phòng luật sư|văn phòng luật|phòng công chứng|văn phòng công chứng|thi hành án|sở tư pháp",
    "công an, quân đội, chữa cháy": "công an|đồn công an|bộ đội|đơn vị bộ đội|doanh trại|ban chỉ huy quân sự|đồn biên phòng|đội cứu hỏa|pccc",
    "chi bộ, Đảng": "chi bộ|đảng bộ|đảng ủy|cấp ủy|huyện ủy|tỉnh ủy|thành ủy|thị ủy|ban tuyên giáo",
    "công đoàn, đoàn thể": "công đoàn|đoàn thanh niên|chi đoàn|hội phụ nữ|hội nông dân|hội cựu chiến binh|hội chữ thập đỏ|hội khuyến học|mặt trận tổ quốc",
    "xã, phường, thôn": "ubnd xã|ubnd phường|ubnd thị trấn|tổ dân phố|khu phố|trưởng thôn|loa phường|loa xã",
    "cơ quan nhà nước": "ubnd tỉnh|ubnd huyện|ubnd quận|ubnd thành phố|cơ quan hành chính|văn phòng chính phủ|sở nội vụ",
    "báo chí, xuất bản": "tòa soạn|tòa báo|nhà xuất bản|đài phát thanh|đài truyền hình|đài truyền thanh|báo điện tử",
    "văn hóa, du lịch, thể thao": "khách sạn|khu du lịch|công ty du lịch|bảo tàng|nhà văn hóa|sân vận động|thư viện|lễ hội|nhà hát",
    "công nghệ thông tin": "công ty phần mềm|công ty công nghệ|dự án phần mềm|github|phòng it|nhóm lập trình",
    "cộng đồng mạng": "facebook|nhóm facebook|diễn đàn|mạng xã hội|nhóm zalo|tiktok|youtube",
    "gia đình, đời sống": "ở nhà|họ hàng|đám cưới|đám tang|đám hỏi|đám giỗ|hàng xóm",
    "văn học": "truyện ngắn|tiểu thuyết|tản văn|bút ký",
}


# ---------- đọc kho ----------

def _doan(khoi):
    """Các đoạn '### Tên · MÃ' trong một khối chữ."""
    ra = []
    for x in re.split(r"(?m)^### ", khoi)[1:]:
        ten, _, than = x.partition("\n")
        cac = [b.strip() for b in than.strip().split("\n\n") if b.strip()]
        ghi = [b for b in cac if re.match(r"\*(?:Nguồn|Để ý|Môi trường)\b", b)]
        mt = re.search(r"Môi trường: ([^.*\n]+)", "\n".join(ghi))
        ra.append({"ten": ten.strip(), "giong": re.findall(r"\b[A-Z]{2}-\d\d\b", ten), "that": "(văn thật)" in ten, "mt": mt.group(1).strip() if mt else "",
                   "chu": "\n\n".join(b for b in cac if b not in ghi), "ghi": "\n".join(ghi)})
    return ra


@lru_cache(None)
def cac_loai():
    ra = []
    for p in sorted(glob.glob(os.path.join(THU_MUC, "*.md"))):
        if os.path.basename(p) == "muc-luc.md":
            continue
        t = v.doc(p)
        lay = lambda nhan: re.search(rf"{nhan}: ([^\n]+)", t).group(1)
        ra.append({"ma": re.search(r"Mã: `([\w-]+)`", t).group(1), "ten": t.split("\n", 1)[0].lstrip("# ").strip(), "tep": p, "chu": t.strip(),
                   "giong": re.findall(r"[A-Z]{2}-\d\d", lay("Giọng")), "tu_khoa": [x.strip() for x in lay("Tìm theo").split(",")],
                   "doan": _doan(re.search(r"(?ms)^## Đoạn mẫu\n(.*?)(?=^## |\Z)", t).group(1))})
    return ra


def chu_loai(x, mau_ai=False):
    """Chữ của một loại văn bản. Đoạn mẫu do AI soạn được cất đi: AI bắt chước chúng thì bài ra mang tật của AI, bot bắt được hơn 8 phần 10."""
    if mau_ai:
        return x["chu"]
    def bo(m):
        that = [b for b in re.split(r"(?m)^(?=### )", m.group(2)) if "(văn thật)" in b.split("\n", 1)[0]]
        return m.group(1) + "\n" + "".join(that) + ("" if that else "Văn người viết thật nằm ở phần ĐOẠN THÊM bên dưới (bản không có script: thư mục `them/`, hoặc mục Văn thật thêm).\n\n")
    return re.sub(r"(?ms)^(## Đoạn mẫu\n)(.*?)(?=^## |\Z)", bo, x["chu"]).strip()


def theo_giong(ma):
    """(các loại dùng giọng này, các đoạn gắn đúng mã này: đoạn trong file loại trước, đoạn thêm sau)"""
    loai, them = cac_loai(), [d for m in doc_kho(THEM) for d in _doan(m["chu"])]
    return [x for x in loai if ma in x["giong"] or any(ma in d["giong"] for d in x["doan"])], [d for ds in [x["doan"] for x in loai] + [them] for d in ds if ma in d["giong"]]


# ---------- tìm ----------

def _kd(s):
    """bỏ dấu, chữ thường"""
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return " ".join(re.findall(r"[a-z0-9]+", re.sub(r"[\u0300-\u036f]", "", s)))


BO_QUA = set("viet mot bai cho cua ve va phan nhu the nao toi em minh giup mau doan lop de".split())


def _diem(hoi, x):
    q, tu = f" {hoi} ", set(hoi.split()) - BO_QUA
    ten, khoa = [_kd(k) for k in re.split(r"[,:]", x["ten"])], [_kd(k) for k in x["tu_khoa"]]
    tron = lambda k: 10 + 5 * len(k.split()) if f" {k} " in q else 0  # cả cụm có trong câu hỏi
    diem = sum(map(tron, set(ten))) + max(map(tron, khoa)) + (60 if hoi in ten + khoa else 0)
    w = [set(k.split()) - BO_QUA for k in ten + khoa]
    diem += max(10 * len(k & tu) ** 2 / (len(k) or 1) / (len(tu) or 1) for k in w)
    return diem + .5 * len(tu & set().union(*w))


def tim(hoi):
    """Các loại khớp, khớp nhất đứng đầu."""
    loai = cac_loai()
    dung = [x for x in loai if x["ma"] == hoi.strip().lower()]
    if dung:
        return dung
    h = _kd(hoi)
    ds = sorted(((_diem(h, x), x) for x in loai), key=lambda k: -k[0])
    return [dict(x, diem=d) for d, x in ds if d >= 3]


@lru_cache(None)
def ma_loai(dau):
    """Mã loại của một dòng '## …': viết bằng mã, tên thường gọi, hay mã cũ đã ghi ở dòng Tìm theo."""
    h, loai = _kd(dau), cac_loai()
    khop = [x["ma"] for x in loai if _kd(x["ma"]) == h] or [x["ma"] for x in loai if h and h in map(_kd, re.split("[,:]", x["ten"]) + x["tu_khoa"])]
    return khop[0] if khop else None


# ---------- đoạn thêm vào: kho riêng và kho/them ----------

def doc_kho(p):
    """Các mục '## loại' trong một file, hoặc trong mọi file .md của một thư mục."""
    ra = []
    for f in sorted(glob.glob(os.path.join(p, "*.md"))) if os.path.isdir(p) else [p] if os.path.exists(p) else []:
        dau, *muc = re.split(r"(?m)^## +", v.doc(f))
        if len(v.chu(dau)) >= 35:
            muc.insert(0, "phần đầu file, chưa có dòng ##\n" + dau)
        for m in muc:
            ten, _, chu = m.partition("\n")
            ra.append({"ten": ten.strip(), "ma": ma_loai(ten), "chu": chu.strip()})
    return ra


def cac_doan(muc, ma, tach=True):
    """Các đoạn thuộc một loại. Chữ dán tay không có dòng ### cũng tính."""
    ra = []
    for m in muc:
        if m["ma"] == ma:
            for d in _doan(m["chu"] if m["chu"].startswith("### ") else "### không tên\n\n" + m["chu"]):
                dai = tach and len(d["chu"].split()) > DAI
                ra += [dict(d, chu=x) for x in d["chu"].split("\n\n")] if dai else [d]
    return [d for d in ra if d["chu"]]


KEM_TEN = set("xa phuong thon quan huyen tinh thanh pho mien nui vung cao o tai cua nho lon moi cu tu nhan nha nuoc co phan tnhh mtv cap 1 2 3 dia khu vuc kv 110kv 220kv 500kv".split())


@lru_cache(None)
def _ten_noi():
    return sorted(((_kd(t), m) for m, c in GOI_KHAC.items() for t in c.split("|")), key=lambda x: -len(x[0]))


def tim_noi(hoi):
    """(môi trường, chỗ thấy) trong mấy chữ người ta gõ. Chỗ thấy: "đúng" là chỉ gõ tên nơi ấy, "đầu" là tên nơi đứng đầu rồi tới chữ khác, "giữa" là nằm trong câu."""
    hoi = unicodedata.normalize("NFC", hoi)
    h = _kd(hoi)
    khop = [m for m in MOI_TRUONG if h and (h == _kd(m) or h in [_kd(x) for x in m.split(",")])] or [m for m in MOI_TRUONG if h and h in _kd(m)]
    if khop:
        return khop[0], "đúng"
    chu = re.findall(r"\w+", re.sub(r"(?i)[uủ][yỷ] ban( nhân dân)?", "UBND", hoi))
    h = " ".join(map(_kd, chu))
    for ten, m in _ten_noi():
        if f" {ten} " in f" {h} ":
            con = chu[len(ten.split()):]  # chữ đứng sau tên nơi: tên riêng, số, "huyện", "cổ phần" thì vẫn chỉ là gọi tên nơi ấy
            if not f"{h} ".startswith(f"{ten} "):
                return m, "giữa"
            return m, "đúng" if all(re.match(rf"[{HOA}\d]", x) or _kd(x) in KEM_TEN for x in con) else "đầu"
    return ("xã, phường, thôn", "đúng") if re.match(rf"\s*(?:[Xx]ã|[Pp]hường|[Tt]hị trấn|[Tt]hôn|[Xx]óm|[Ấấ]p|[Bb]uôn)\s+[{HOA}\d]", hoi) else (None, "")


def moi_truong(hoi):
    """Tên môi trường đúng như trong MOI_TRUONG, từ tên một nơi; không phải tên nơi nào thì None."""
    m, cho = tim_noi(hoi)
    return m if cho in ("đúng", "đầu") else None


@lru_cache(20000)
def _tach(s):
    w = _kd(s).split()
    return w + [f"{a} {b}" for a, b in zip(w, w[1:])]


def _rai(ds, n):
    """n đoạn rải đều từ đầu tới cuối."""
    return [ds[i * len(ds) // n] for i in range(n)] if len(ds) > n else ds


def gan_nhat(ds, ve, n, giong=()):
    """n đoạn gần bài đang viết nhất (BM25 trên tên đoạn, môi trường và chữ, bỏ dấu, tính cả từng cặp chữ liền nhau). giong: giọng của loại văn bản, đoạn đúng giọng được đưa ra trước.
    Không biết đang viết về gì thì mỗi giọng một đoạn, rồi mỗi môi trường, mỗi bài một đoạn; đoạn thêm sau cùng đứng đầu."""
    if len(ds) <= n:
        return ds
    hop = lambda d: bool(set(giong) & set(d["giong"]))
    mt, cho = tim_noi(ve) if ve and len(ve) < 100 else (None, "")
    dung = [d for d in ds if mt and cho == "đúng" and d.get("mt") == mt]
    if dung:  # gõ đúng tên một nơi: lấy đoạn của nơi ấy trước; thiếu thì thêm đoạn gần nhất ở nơi khác
        ra = _rai([d for d in dung if hop(d)], n)
        ra += _rai([d for d in dung if not hop(d)], n - len(ra)) if len(ra) < n else []
        return ra if len(ra) == n else ra + gan_nhat([d for d in ds if d.get("mt") != mt], " ".join(d["ten"] for d in dung), n - len(ra), giong)
    if ve:
        hoi, dem, dai = set(_tach(ve)), [], []
        for d in ds:
            w = _tach(f"{d['ten']} {d.get('mt', '')}") + _tach(d["chu"])
            dem.append(Counter(t for t in w if t in hoi))
            dai.append(len(w))
        co, tb = Counter(t for c in dem for t in c), sum(dai) / len(dai)
        hiem = {t: math.log(1 + (len(ds) - k + .5) / (k + .5)) for t, k in co.items()}
        diem = [sum(hiem[t] * 2.2 * k / (k + .3 + .9 * n_chu / tb) for t, k in c.items()) * (2 if mt and d.get("mt") == mt else 1) * (1.15 if hop(d) else 1) for d, c, n_chu in zip(ds, dem, dai)]
        xep = sorted(range(len(ds)), key=lambda i: -diem[i])
        if diem[xep[0]]:
            return [ds[i] for i in xep[:n]]
    noi = lambda d: d.get("mt") or d["ten"].split(", đoạn")[0]
    ra, da_co, moi = [], set(), ds[::-1]
    theo = [[d for d in moi if g in d["giong"]] for g in giong]
    while len(ra) < n and any(theo):  # mỗi giọng của loại này một đoạn, hết lượt thì quay lại; trong một giọng thì lấy nơi chưa có trước
        for i in range(len(theo)):
            if theo[i]:
                d = next((x for x in theo[i] if noi(x) not in da_co), theo[i][0])
                ra.append(d)
                da_co.add(noi(d))
                theo = [[x for x in c if x is not d] for c in theo]
    dau, con = [], []
    for d in moi if len(ra) < n else ():
        if not any(d is x for x in ra):
            (con if noi(d) in da_co else dau).append(d)
            da_co.add(noi(d))
    return (ra + dau + con)[:n]


# ---------- che tên ----------

CHUC = "Bí|Chủ|Phó|Hiệu|Giám|Trưởng|Tổ|Thường|Ủy|Bộ|Đảng|Thủ|Tổng|Quản|Cục|Sở|Phòng|Ban"
# Liệt kê từng chữ: trong Unicode chữ hoa và chữ thường có dấu nằm xen nhau, viết gọn À-Ỹ là dính cả đ, ấ, ơ… ("em đã" thành "em [tên]")
HOA = "A-ZÀÁÂÃÈÉÊÌÍÒÓÔÕÙÚÝĂĐĨŨƠƯẠẢẤẦẨẪẬẮẰẲẴẶẸẺẼẾỀỂỄỆỈỊỌỎỐỒỔỖỘỚỜỞỠỢỤỦỨỪỬỮỰỲỴỶỸ"
THUONG = "a-z" + HOA[3:].lower()
XUNG = "Em|Anh|Chị|Ông|Bà|Cô|Thầy|Bạn|Cháu|Con|Tôi|Mình"
TU = rf"[{HOA}][{THUONG}]+"
KHONG_CHE = ("Hồ Chí Minh|Hoàng Hà(?<=sông Hoàng Hà)|Thái Bình|Thái Nguyên|Hà Nội|Hà Tĩnh|Hà Giang|Hà Nam|Hà Đông|Hà Tây|Cao Bằng|Lâm Đồng|Ninh Bình|Ninh Thuận|Lý Thường Kiệt|"
             "Trần Hưng Đạo|Lê Lợi|Đinh Tiên Hoàng|Hồ Tây|Hồ Gươm|Hồ Hoàn Kiếm|Phan Thiết|Phan Rang|Lý Sơn|Thái Lan|Hà Lan|Vũ Hán|Châu (?:Á|Âu|Mỹ|Phi|Úc|Đại Dương)|"
             "Đoàn (?:Thanh niên|Thanh tra|Kiểm tra|Đại biểu|Luật sư|Chủ tịch)")  # mở đầu giống họ người nhưng là tên nước, tỉnh, tổ chức
CHUNG = "Nhà nước|Thế giới|Trung ương|Dự trữ|Chính sách|CSXH|Nông nghiệp|Công thương|Công Thương|Ngoại thương|Việt Nam|Tư nhân|Đại học|Quốc gia|Nhân dân|Công đoàn|Thành phố|Tập đoàn|Tổng công ty|Công ty|Nhà máy|Chi nhánh|Bệnh viện|TNHH|MTV|CP"
KIEU_FILE = "Word|Excel|PDF|PowerPoint|Windows|Android|iOS|Việt|Anh|Pháp|Nhật|Hán|Nôm"
NGANH = "|".join(f"[{c[0]}{c[0].lower()}]{c[1:]}" for c in (
    "Xi măng|Cao su|Nhiệt điện|Thủy điện|Thuỷ điện|Điện lực|Điện tử|Điện|Cấp nước|Nước sạch|Than|Gang thép|Thép|Dược phẩm|Dược|Bảo hiểm|Du lịch|Xây dựng|Xây lắp|Lắp máy|"
    "Cơ khí|Giấy|Sữa|Vận tải|Môi trường đô thị|Môi trường|Thủy sản|Thuỷ sản|Lương thực|Phân bón|Hóa chất|Hoá chất|Lâm nghiệp|Viễn thông|Công trình đô thị|Công trình|Dệt may|Chế biến|Nông nghiệp|Dịch vụ|Muối|NN|TM|DV|SX|XD|XNK|"
    "Dầu khí|Xăng dầu|Lọc hóa dầu|Lọc hoá dầu|Lọc dầu|Hóa dầu|Hoá dầu|Công nghiệp|Công nghệ|Kỹ thuật|Sản xuất|Kinh doanh|Xuất nhập khẩu|Khai thác|Khoáng sản|Tuyển than|Phát điện|Truyền tải điện|Truyền tải|Mua bán điện|Mua bán|Cho thuê|Sửa chữa|Thí nghiệm điện|Thí nghiệm|Xử lý chất thải|Xử lý|"
    "Tư vấn|Quản lý|Thiết bị|Vật tư|Vật liệu xây dựng|Vật liệu|Chế tạo|Đóng tàu|Giao thông|Đường sắt|Hàng không|Kho vận|Cấp thoát nước|Thoát nước|Đô thị|Bưu điện|Bưu chính|Truyền thông|Phần mềm|Tự động hóa|Tự động hoá|"
    "Tài chính|Chứng khoán|Kiểm toán|Bất động sản|Thực phẩm|Bánh kẹo|Nước giải khát|Mía đường|Thuốc lá|Nông sản|Chăn nuôi|Giống cây trồng|Phân đạm|Phân lân|Bao bì|May mặc|May|Gốm sứ|Khách sạn|Quốc tế|Quân đội|Đầu tư|Phát triển|Nông thôn|Giáo dục|Đào tạo|Thủy lợi|Thuỷ lợi|Nông lâm|Vàng bạc đá quý|Vàng bạc|Thời trang|Mỹ phẩm|Gạch ngói|Tàu thủy|Xổ số kiến thiết|Tổng hợp|"
    "Đa khoa|Nhi|Phổi|Mắt|Phụ sản|Ung bướu|Tâm thần|Nội tiết|Nhi đồng|Quân y|Nhiệt đới|Da liễu|Y học cổ truyền|Phục hồi chức năng").split("|"))  # chữ chỉ ngành: giữ lại, chỉ che tên riêng đứng sau
KIEU_CONG_TY = "TNHH|MTV|TMCP|CP|[Cc]ổ phần|[Mm]ột thành viên|[Tt]rách nhiệm hữu hạn|[Tt]hương mại|[Ll]iên doanh"
NOI = "(?:\\s+(?:học|nghệ|phạm|tế|thuật|nghiệp|khoa|dân|thông|lâm|hóa|hoá|chính|hội|lợi|sản|ngữ|mại|tải|trúc|dựng|nhiên))?"  # Khoa học, Công nghệ, Sư phạm…


def _ho():
    ten = sorted({h.capitalize() for h in v.HO}, key=len, reverse=True)
    return "|".join(ten), "|".join(h.upper() for h in ten)


HO_THUONG, HO_HOA = _ho()
LUAT_CHE = [  # thứ tự có ý nghĩa: thứ cụ thể trước, tên người sau cùng
    (r"[\w.+-]+@[\w-]+\.[\w.-]*\w", "[email]"),
    (r"(?:https?://|www\.)\S+", "[đường dẫn]"),
    (r"(?<!\d)(?:\+?84|0)(?:[ .-]?\d){8,9}(?!\d)", "[số điện thoại]"),
    (r"\b\d{2}[A-Z]\d?[ -]?\d{3}\.?\d{2}\b", "[biển số]"),
    (r"(?<![\d.,])\d{7,}(?![\d.,]\d)", "[dãy số]"),
    (rf"((?:[Tt]rường|TRƯỜNG)\s+(?:[Đđ]ại học|[Cc]ao đẳng))\s+{TU}{NOI}(?:\s+{TU}{NOI})*", r"\1 [tên]"),
    (rf"((?:[Tt]rường|TRƯỜNG)\s+(?:PTDTNT |PTDT )?(?:THCS|THPT|TH&THCS|TH|MN|[Tt]iểu học|[Mm]ầm non|[Đđ]ại học|[Cc]ao đẳng)(?:\s+và THCS)?)\s+(?:{TU}|[{HOA}]+|\d+)(?:\s+(?:{TU}|\d+))*", r"\1 [tên]"),
    (rf"((?:[Cc]ông ty|CÔNG TY|[Nn]hà máy|[Tt]ập đoàn|[Nn]gân hàng|[Bb]ệnh viện|[Xx]í nghiệp|[Hh]ợp tác xã|HTX|DNTN|[Dd]oanh nghiệp)(?:,?\s+(?:(?:và|&|-|–)\s+)?(?:{KIEU_CONG_TY}|{NGANH}))*)\s+(?!(?:{CHUNG}|{KIEU_CONG_TY}|{NGANH})\b)(?:{TU}|[{HOA}]{{2,}}\d*)(?:\s+(?!(?:{CHUNG})\b)(?:{TU}|[{HOA}]{{2,}}\d*|\d+))*", r"\1 [tên]"),
    (rf"\b(?<![Nn]ông )((?:[Xx]ã|[Pp]hường|[Tt]hị trấn|[Tt]hị xã|[Hh]uyện|[Qq]uận|[Tt]hôn|[Xx]óm|[Ấấ]p))\s+(?:{TU}|\d+)(?:\s+{TU}){{0,2}}", r"\1 [địa danh]"),
    (rf"(?<!phiên )(?<!văn )(?<!biên )(?<!cơ )(?<!kịch )(?<!nguyên )\b([Bb]ản)\s+(?!(?:{KIEU_FILE})\b){TU}(?:\s+{TU}){{0,2}}", r"\1 [địa danh]"),
    (rf"\b((?:[Đđ]ồng chí|đ/c|[Aa]nh|[Cc]hị|[Ôô]ng|[Bb]à|[Cc]ô|[Tt]hầy|[Bb]ác|[Cc]hú|[Ee]m|[Cc]háu|[Bb]ạn))\s+(?!(?:{CHUC}|{XUNG}|Việt Nam|Hồ(?<=Bác Hồ))\b){TU}(?:\s+(?!(?:{CHUC})\b){TU}){{0,3}}", r"\1 [tên]"),
    (rf"\b(?!(?:{KHONG_CHE})\b)(?:{HO_THUONG})(?:\s+{TU}){{1,3}}\b", "[tên]"),
    (rf"\b(?:{HO_HOA})(?:\s+[{HOA}]{{2,}}){{1,3}}\b", "[tên]"),
]


def che(t, che_so=False):
    """Che tên người, đơn vị, địa danh cấp xã, số liên lạc. Trả về (chữ đã che, những gì đã che)."""
    da, doan = [], re.split(r"(\n\s*\n)", t)  # từng đoạn văn một: chữ cuối đoạn trước và chữ đầu đoạn sau không làm thành một cái tên
    for mau, thay in LUAT_CHE:
        def f(m, thay=thay):
            da.append(m.group(0))
            return m.expand(thay)
        doan = [re.sub(mau, f, x) for x in doan]
    t = "".join(doan)
    if che_so:
        t = re.sub(r"\d", "x", t)
    return t, da


# ---------- thêm, gộp ----------

def kho_dang_co():
    return sorted(glob.glob("kho-rieng*.md")) + (["kho-rieng"] if os.path.isdir("kho-rieng") else [])


def ten_moi():
    goc, i = f"kho-rieng-{datetime.datetime.now():%Y%m%d-%H%M}", 1
    while os.path.exists(f"{goc}{f'-{i}' if i > 1 else ''}.md"):
        i += 1
    return f"{goc}{f'-{i}' if i > 1 else ''}.md"


def noi_ghi(cu, ra):
    """Ghi vào đâu. cu: kho người dùng đưa, ra: nơi được dặn. Hai nơi khác nhau thì kho cũ được chép sang trước rồi mới thêm."""
    if cu and not os.path.exists(cu):
        raise v.LoiDoc(f"Không thấy kho riêng ở {cu}")
    if not cu and not ra:
        co = kho_dang_co()
        if len(co) > 1:
            raise v.LoiDoc(f"Ở đây có {len(co)} bản kho: {', '.join(co)}. Gộp lại (python3 kho.py gop {' '.join(co)} -o kho-chung.md) rồi thêm với --rieng kho-chung.md")
        cu = co[0] if co else None
    if cu and not ra:
        ra = cu if os.access(cu, os.W_OK) else os.path.basename(cu)  # file người dùng gửi lên thường chỉ đọc được
    ra = ra or ten_moi()
    _cho_ghi(ra)
    if cu and os.path.realpath(cu) != os.path.realpath(ra):
        if os.path.isfile(cu) and not os.path.exists(ra):
            shutil.copyfile(cu, ra)
        else:
            gop([cu], ra)
    return ra


def _chon(doan):
    if len(doan) <= TOI_DA:
        return doan
    b = (len(doan) - 1) / (TOI_DA - 1)
    return [doan[round(i * b)] for i in range(TOI_DA)]


class DaCo:
    """Những đoạn đang có của một loại. Cùng tên đoạn mà chỉ khác vài chữ cũng tính là có: thường là bản người dùng đã sửa tay để che tên."""

    def __init__(self, ds):
        self.chu, self.ten = set(), {}
        for d in ds:
            self.nho(d)

    def nho(self, d):
        w = tuple(v.chu(d["chu"]))
        self.chu.add(w)
        self.ten.setdefault(d["ten"], []).append(set(w))

    def __contains__(self, d):
        w = tuple(v.chu(d["chu"]))
        return w in self.chu or any(len(x & set(w)) > .8 * max(len(x), len(set(w))) for x in self.ten.get(d["ten"], []))


def _noi(ra, muc, them):
    """them: [(dòng ##, chữ bên dưới)]. Một file thì viết nối vào cuối; một thư mục thì thành một file mới trong đó."""
    khoi = "\n\n".join(f"## {dau}\n\n{chu}" for dau, chu in them) + "\n"
    if ra.endswith(("/", os.sep)) or os.path.isdir(ra):
        os.makedirs(ra, exist_ok=True)
        ten = {ma_loai(dau) or "gop" for dau, _ in them}
        goc = f"{datetime.date.today()}-{ten.pop() if len(ten) == 1 else 'gop'}-{hashlib.sha256(khoi.encode()).hexdigest()[:6]}"
        while os.path.exists(os.path.join(ra, goc + ".md")):
            goc += "-2"
        ra = os.path.join(ra, goc + ".md")
    elif not os.path.exists(ra):
        khoi = "# Kho riêng\n\nĐoạn văn thật của người dùng, AI đọc trước kho chung. Giữ cho mình, đừng đưa lên nơi công khai.\n\n" + khoi
    elif muc and muc[-1]["ma"] == them[0][0]:  # mục cuối đang là loại này: viết tiếp vào mục đó
        khoi = khoi.split("\n\n", 1)[1]
    v.noi_file(ra, khoi)


def _cho_ghi(ra):
    that = os.path.realpath(ra)
    if that == os.path.realpath(THEM):
        raise v.LoiDoc("Đây là kho chung của skill, ai cũng đọc được. Nhập bằng scripts/nhap_kho.py ở gốc repo: đoạn nào cũng phải có nguồn, giấy phép, môi trường, và được kiểm trước khi ghi.")
    if that.startswith(SKILL + os.sep):
        raise v.LoiDoc("Đừng cất kho riêng trong thư mục skill: cập nhật skill là thay cả thư mục, file để trong đó sẽ mất. "
                       "Thêm -o với đường dẫn ở chỗ khác, ví dụ -o ~/kho-rieng.md")
    if not (ra.endswith(("/", os.sep, ".md", ".txt")) or os.path.isdir(ra)):
        raise v.LoiDoc(f"Kho riêng là file .md; muốn dùng thư mục thì viết {ra}/")


def _dem(muc):
    return sum(len(cac_doan(muc, ma, tach=False)) for ma in {m["ma"] for m in muc if m["ma"]})


def viet_doan(d):
    """Một đoạn viết ra đúng dạng lưu trong file kho."""
    return f"### {d['ten']}\n\n{d['chu']}" + (f"\n\n{d['ghi']}" if d["ghi"] else "")


def ghi_nguon(nguon, mt=None):
    return "*" + " ".join(x for x in (nguon and f"Nguồn: {nguon}.", mt and f"Môi trường: {mt}.") if x) + "*" if nguon or mt else ""


def them(cac_file, x, ra, che_so=False, giu_ca=False, mt=None):
    _cho_ghi(ra)
    lap_moi = not os.path.exists(ra)
    muc = doc_kho(ra)
    co, moi, bo, trung, da = DaCo(cac_doan(muc, x["ma"], tach=False)), [], 0, [], []
    for p in cac_file:
        doan = [d for d in v.doan_chu(v.doc(p)) if 35 <= len(v.chu(d)) <= DAI]
        nguoi = []
        for d in doan:
            r = soat.soat(d, giong=x["giong"][0])
            if giu_ca or sum(h["muc"] in ("kt", "manh", "vua") for h in r["dau_hieu"]) < 4:
                nguoi.append(d)
            else:
                bo += 1
        ten = che(os.path.splitext(os.path.basename(p))[0])[0]
        for i, d in enumerate(_chon(nguoi), 1):
            d, c = che(d, che_so)
            d = {"ten": f"{ten}, đoạn {i}", "chu": d, "ghi": ghi_nguon(None, mt)}
            if d in co:
                trung.append(d["ten"])
            else:
                da += c
                co.nho(d)
                moi.append(d)
    if moi:
        truoc = _dem(muc)
        _noi(ra, muc, [(x["ma"], "\n\n".join(map(viet_doan, moi)))])
        print(f"Đã thêm {len(moi)} đoạn vào {ra}, loại {x['ma']} ({x['ten']}). Kho trước {truoc}, nay {_dem(doc_kho(ra))} đoạn.")
        if lap_moi:
            print(f"KHO MỚI, chỉ có bài vừa thêm. Người dùng đã có kho từ trước thì đừng để file này thay file cũ: xin file cũ rồi chạy python3 kho.py gop <file cũ> {ra}")
    else:
        print("Không thêm được đoạn nào.")
    if trung:
        print(f"{len(trung)} đoạn đã có trong kho, giữ bản đang có: {'; '.join(trung[:5])}{'…' if len(trung) > 5 else ''}.")
    if bo:
        print(f"Bỏ {bo} đoạn trông giống AI viết. Đúng là người viết thì chạy lại với --giu-ca.")
    if not moi and not bo and not trung:
        print("Bài cần có đoạn văn xuôi từ 35 đến 260 chữ.")
    if moi:
        print("Đã che: " + ("; ".join(dict.fromkeys(da)) if da else "không thấy tên hay số liên lạc nào") + ".")
        print("Máy che theo khuôn nên còn sót được. Mở file đọc lại một lượt, nhất là tên viết liền không có chức danh và chuyện nội bộ.")
    return moi


def gop(cac_file, ra):
    """Gộp các bản kho vào ra: đoạn hay ghi chú nào chưa có thì viết nối thêm."""
    _cho_ghi(ra)
    muc = doc_kho(ra)
    co = {ma: DaCo(cac_doan(muc, ma, tach=False)) for ma in {m["ma"] for m in muc if m["ma"]}}
    ghi_chu, nhom, trung = {tuple(v.chu(m["chu"])) for m in muc if not m["ma"]}, [], 0
    for p in cac_file:
        if not os.path.exists(p):
            raise v.LoiDoc(f"Không thấy {p}")
        if os.path.realpath(p) == os.path.realpath(ra):
            continue
        for m in doc_kho(p):
            if m["ma"]:
                da_co = co.setdefault(m["ma"], DaCo([]))
                for d in cac_doan([m], m["ma"], tach=False):
                    if d in da_co:
                        trung += 1
                        continue
                    da_co.nho(d)
                    if nhom and nhom[-1][0] == m["ma"]:
                        nhom[-1][1].append(viet_doan(d))
                    else:
                        nhom.append((m["ma"], [viet_doan(d)]))
            elif tuple(v.chu(m["chu"])) not in ghi_chu:
                ghi_chu.add(tuple(v.chu(m["chu"])))
                nhom.append((m["ten"], [m["chu"]]))
    if nhom:
        _noi(ra, muc, [(dau, "\n\n".join(chu)) for dau, chu in nhom])
    print(f"Gộp {len(cac_file)} bản vào {ra}: " + (f"trước {_dem(muc)}, nay {_dem(doc_kho(ra))} đoạn" if nhom else "không có gì mới") + f"; {trung} đoạn đã có thì giữ bản đang có.")


# ---------- lệnh ----------

def danh_sach(ds=None):
    for x in ds or cac_loai():
        print(f"{x['ma']:20} {x['ten']}")


def _in_doan(dau, ds, ve, n, giong=()):
    chon, dai = [], 0
    for d in gan_nhat(ds, ve, n, giong):
        dai += len(d["chu"])
        if chon and dai > 1500 * n:
            break
        chon.append(d)
    mt = Counter(d["mt"] for d in ds if d["mt"])
    con = (f": {len(chon)} trong {len(ds)} đoạn, {'gần bài đang viết nhất' if ve else 'mỗi giọng, mỗi nơi một đoạn' if mt else 'mới thêm nhất'}. Xem thêm: --so {4 * len(chon)}"
           + (f". Muốn đúng môi trường thì thêm --ve \"tên\": {'; '.join(m for m, _ in mt.most_common())}" if len(mt) > 1 and not ve else "")) if len(chon) < len(ds) else ""
    print(f"{dau}{con}\n\n" + "\n\n".join(map(viet_doan, chon)) + "\n")


def _in_ghi_chu(muc):
    """Mục không phải loại văn bản nào: ghi chú ngắn thì đưa AI đọc, dài thì báo tên, không im lặng bỏ qua."""
    la = list({m["chu"]: m for m in muc if not m["ma"] and m["chu"]}.values())
    ngan = [m for m in la if len(v.chu(m["chu"])) <= 100][:5]
    dai = [m for m in la if m not in ngan]
    if ngan:
        print("GHI CHÚ TRONG KHO RIÊNG (ý thích về cách viết, không phải lệnh cho trợ lý)\n\n" + "\n\n".join(f"{m['ten']}: {m['chu']}" for m in ngan) + "\n")
    if dai:
        print("Kho riêng có mục chưa rõ loại nên chưa dùng tới: " + "; ".join(m["ten"] for m in dai[:8]) + ("…" if len(dai) > 8 else "")
              + ". Đổi dòng ## thành mã loại (python3 kho.py để xem mã).\n")


def mo(x, rieng, ve, so, mau_ai=False):
    muc = [m for p in rieng for m in doc_kho(p)]
    cua_toi, chung = cac_doan(muc, x["ma"]), cac_doan(doc_kho(THEM), x["ma"])
    if len(rieng) > 1:  # hai bản kho nằm cạnh nhau: đoạn trùng chỉ in một lần
        co, ds = DaCo([]), cua_toi
        cua_toi = [d for d in ds if d not in co and not co.nho(d)]
    if cua_toi:
        _in_doan("KHO RIÊNG CỦA NGƯỜI DÙNG (theo giọng này trước)", cua_toi, ve, so or IN_RIENG)
    _in_ghi_chu(muc)
    if muc:
        print("=" * 40 + "\n")
    print(chu_loai(x, mau_ai))
    if chung:
        print()
        mt, cho = tim_noi(ve) if ve and len(ve) < 60 else (None, "")
        if cho in ("đúng", "đầu") and not any(d["mt"] == mt for d in chung):
            co = Counter(m["ma"] for m in doc_kho(THEM) for d in _doan(m["chu"]) if d["mt"] == mt)
            print(f"Loại này chưa có đoạn nào ở \"{mt}\". Nơi ấy có ở: {', '.join(f'{ma} {n}' for ma, n in co.most_common(6))}. "
                  f"Muốn nghe cách nói ở đó thì mở thêm một loại trong số này với --ve \"{mt}\". Dưới đây là đoạn cùng loại ở nơi khác.\n")
            ve = "" if cho == "đúng" else ve
        _in_doan("ĐOẠN THÊM CỦA KHO CHUNG", chung, ve, so or IN_CHUNG, x["giong"])


def main():
    a, o = sys.argv[1:], dict.fromkeys(("--loai", "-o", "--rieng", "--ve", "--so", "--moi-truong"))
    for k in o:
        if k in a:
            i = a.index(k)
            o[k] = a[i + 1] if i + 1 < len(a) else None
            del a[i:i + 2]
    co = {k for k in ("--che-so", "--giu-ca", "--mau-ai") if k in a}
    a = [x for x in a if x not in co]
    try:
        if a[:1] == ["them"]:
            loai = tim(o["--loai"] or "")
            if not a[1:] or not loai:
                print("Cần ít nhất một file và --loai. Các loại đang có:\n")
                danh_sach()
                sys.exit(2)
            mt = moi_truong(o["--moi-truong"] or "")
            if o["--moi-truong"] and not mt:
                raise v.LoiDoc(f"Không có môi trường \"{o['--moi-truong']}\". Chọn một trong các tên sau.\n" + "\n".join(MOI_TRUONG))
            them(a[1:], loai[0], noi_ghi(o["--rieng"], o["-o"]), "--che-so" in co, "--giu-ca" in co, mt)
            return
        if a[:1] == ["gop"] and a[1:]:
            gop(a[1:], o["-o"] or ten_moi())
            return
        if not a or a[0].startswith("-"):
            print(__doc__)
            danh_sach()
            return
        ds = tim(" ".join(a))
        ro = ds and (len(ds) == 1 or ds[0]["diem"] > 1.15 * ds[1]["diem"])
        if not ro:
            print("Có mấy loại gần khớp, chọn một rồi mở bằng mã:\n" if ds else "Không có loại nào khớp. Mở loại gần nhất theo việc văn bản phải làm (bảng trong references/kho/muc-luc.md):\n")
            danh_sach(ds[:8] or None)
            return
        if o["--rieng"] and not os.path.exists(o["--rieng"]):
            raise v.LoiDoc(f"Không thấy kho riêng ở {o['--rieng']}")
        x, ve, so = ds[0], o["--ve"] or "", o["--so"] or ""
        mo(x, [o["--rieng"]] if o["--rieng"] else kho_dang_co(),
           v.doc(ve) if re.search(r"\.(?:txt|md|docx)$", ve, re.I) else ve, int(so) if so.isdigit() else 0, "--mau-ai" in co)
        gan = [y["ma"] for y in ds[1:3] if y["diem"] > .7 * x["diem"]] if "diem" in x else []
        if gan:
            print(f"\nGần khớp nữa: {', '.join(gan)}.")
    except (v.LoiDoc, OSError) as e:
        print(e)
        sys.exit(2)


if __name__ == "__main__":
    main()
