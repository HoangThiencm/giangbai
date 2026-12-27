"""Khung chương trình GDPT 2018 (Tiểu học, THCS, THPT) & chuẩn hóa tên môn/lớp."""

from __future__ import annotations

import re
import unicodedata

from core.models import SubjectConfig


def strip_accents(text: str) -> str:
    s = unicodedata.normalize("NFD", str(text or ""))
    s = "".join(ch for ch in s if unicodedata.category(ch) != "Mn")
    return s.replace("đ", "d").replace("Đ", "D")


def norm_key(text: str) -> str:
    s = strip_accents(text).lower().strip()
    s = re.sub(r"[\s_\-/.,;:()]+", " ", s)
    return s.strip()


SUBJECT_COLORS: dict[str, str] = {
    "toan": "#DBEAFE",
    "ngu van": "#FCE7F3",
    "tieng viet": "#FCE7F3",
    "tieng anh": "#E0E7FF",
    "ngoai ngu": "#E0E7FF",
    "ngoai ngu 1": "#E0E7FF",
    "khoa hoc tu nhien": "#DCFCE7",
    "khtn": "#DCFCE7",
    "vat li": "#D1FAE5",
    "hoa hoc": "#CCFBF1",
    "sinh hoc": "#ECFCCB",
    "lich su va dia li": "#FEF3C7",
    "lich su": "#FFEDD5",
    "dia li": "#FEF9C3",
    "gdcd": "#F3E8FF",
    "giao duc cong dan": "#F3E8FF",
    "giao duc ktpl": "#F3E8FF",
    "dao duc": "#F3E8FF",
    "tin hoc": "#CFFAFE",
    "cong nghe": "#E0F2FE",
    "giao duc the chat": "#FEE2E2",
    "the duc": "#FEE2E2",
    "am nhac": "#FAE8FF",
    "my thuat": "#FFE4E6",
    "nghe thuat": "#FAE8FF",
    "hdtn": "#FEF3C7",
    "hdtn hn": "#FEF3C7",
    "hoat dong trai nghiem": "#FEF3C7",
    "gddp": "#F1F5F9",
    "giao duc dia phuong": "#F1F5F9",
    "sinh hoat": "#E2E8F0",
    "sinh hoat lop": "#E2E8F0",
    "gdqp": "#FEE2E2",
    "khoa hoc": "#DCFCE7",
    "tu nhien va xa hoi": "#DCFCE7",
}

SUBJECT_ALIASES: dict[str, str] = {
    "toan": "Toán",
    "toan hoc": "Toán",
    "dai so": "Đại số",
    "hinh hoc": "Hình học",
    "van": "Ngữ văn",
    "ngu van": "Ngữ văn",
    "tieng viet": "Tiếng Việt",
    "anh": "Tiếng Anh",
    "tieng anh": "Tiếng Anh",
    "ngoai ngu": "Tiếng Anh",
    "ngoai ngu 1": "Tiếng Anh",
    "nn1": "Tiếng Anh",
    "khtn": "KHTN",
    "khoa hoc tu nhien": "KHTN",
    "ly": "Vật lí",
    "vat ly": "Vật lí",
    "vat li": "Vật lí",
    "khtn ly": "KHTN (Lí)",
    "hoa": "Hóa học",
    "hoa hoc": "Hóa học",
    "khtn hoa": "KHTN (Hóa)",
    "sinh": "Sinh học",
    "sinh hoc": "Sinh học",
    "khtn sinh": "KHTN (Sinh)",
    "su": "Lịch sử",
    "lich su": "Lịch sử",
    "dia": "Địa lí",
    "dia ly": "Địa lí",
    "dia li": "Địa lí",
    "ls dl": "Lịch sử & Địa lí",
    "ls&dl": "Lịch sử & Địa lí",
    "lich su va dia li": "Lịch sử & Địa lí",
    "lich su va dia ly": "Lịch sử & Địa lí",
    "su dia": "Lịch sử & Địa lí",
    "gdcd": "GDCD",
    "giao duc cong dan": "GDCD",
    "ktpl": "GD KT&PL",
    "gdktpl": "GD KT&PL",
    "dao duc": "Đạo đức",
    "tin": "Tin học",
    "tin hoc": "Tin học",
    "cn": "Công nghệ",
    "cong nghe": "Công nghệ",
    "td": "GDTC",
    "the duc": "GDTC",
    "gdtc": "GDTC",
    "giao duc the chat": "GDTC",
    "an": "Âm nhạc",
    "am nhac": "Âm nhạc",
    "mt": "Mỹ thuật",
    "mi thuat": "Mỹ thuật",
    "my thuat": "Mỹ thuật",
    "nghe thuat": "Nghệ thuật",
    "hdtn": "HĐTN-HN",
    "hdtn hn": "HĐTN-HN",
    "hdtn&hn": "HĐTN-HN",
    "hoat dong trai nghiem": "HĐTN-HN",
    "hoat dong trai nghiem huong nghiep": "HĐTN-HN",
    "gddp": "GDĐP",
    "giao duc dia phuong": "GDĐP",
    "shl": "Sinh hoạt lớp",
    "sh": "Sinh hoạt lớp",
    "sinh hoat": "Sinh hoạt lớp",
    "sinh hoat lop": "Sinh hoạt lớp",
    "gdqp": "GDQP-AN",
    "gdqpan": "GDQP-AN",
    "tnxh": "TN&XH",
    "tu nhien va xa hoi": "TN&XH",
    "khoa hoc": "Khoa học",
}


def canonical_subject_name(raw: str) -> str:
    cleaned = re.sub(r"\s+", " ", str(raw or "").strip())
    if not cleaned:
        return ""
    k = norm_key(cleaned)
    if k in SUBJECT_ALIASES:
        return SUBJECT_ALIASES[k]
    return cleaned


def color_for_subject(name: str) -> str:
    k = norm_key(name)
    if k in SUBJECT_COLORS:
        return SUBJECT_COLORS[k]
    for pattern, hex_color in SUBJECT_COLORS.items():
        if pattern in k or k in pattern:
            return hex_color
    palette = ["#DBEAFE", "#DCFCE7", "#FEF3C7", "#FCE7F3", "#E0E7FF", "#CFFAFE", "#FFEDD5", "#F3E8FF"]
    return palette[sum(ord(c) for c in k) % len(palette)]


def detect_grade_from_class(class_name: str) -> str:
    s = str(class_name or "").strip()
    m = re.match(r"^(10|11|12|[1-9])", s)
    if m:
        return m.group(1)
    m2 = re.search(r"(10|11|12|[1-9])", s)
    return m2.group(1) if m2 else "6"


def room_matches_need(room_subjects: list[str], room_name: str, need: str) -> bool:
    nk = norm_key(need)
    if not nk:
        return False
    synonym_groups = [
        {"gdtc", "the duc", "giao duc the chat", "san", "san the duc"},
        {"tin", "tin hoc", "phong may"},
        {"khtn", "khoa hoc tu nhien", "vat li", "vat ly", "hoa hoc", "sinh hoc"},
        {"vat li", "vat ly", "li", "ly"},
        {"hoa", "hoa hoc"},
        {"sinh", "sinh hoc"},
        {"cong nghe", "cn"},
        {"am nhac", "nhac"},
        {"my thuat", "mi thuat"},
        {"tieng anh", "ngoai ngu", "ngoai ngu 1", "lab"},
    ]
    forms = {nk}
    for g in synonym_groups:
        if nk in g:
            forms.update(g)
    for rs in room_subjects:
        rk = norm_key(rs)
        if not rk:
            continue
        if rk in forms or any(f in rk or rk in f for f in forms):
            return True
    rnk = norm_key(room_name)
    return any(f in rnk for f in forms if len(f) >= 3)


def default_curriculum(level: str = "THCS") -> list[SubjectConfig]:
    lvl = str(level or "THCS").strip().upper()
    if lvl in ("TIEUHOC", "TH", "PRIMARY"):
        return [
            SubjectConfig("Tiếng Việt", "TV", {"1": 12, "2": 10, "3": 7, "4": 7, "5": 7}, "", 1, 2, "prefer_morning", True, False, False, False, "#FCE7F3"),
            SubjectConfig("Toán", "Toán", {"1": 3, "2": 5, "3": 5, "4": 5, "5": 5}, "", 0, 1, "prefer_morning", True, False, False, True, "#DBEAFE"),
            SubjectConfig("Tiếng Anh", "Anh", {"1": 0, "2": 0, "3": 4, "4": 4, "5": 4}, "", 0, 2, "any", True, False, False, True, "#E0E7FF"),
            SubjectConfig("Đạo đức", "ĐĐ", {"1": 1, "2": 1, "3": 1, "4": 1, "5": 1}, "", 0, 1, "any", False, False, False, True, "#F3E8FF"),
            SubjectConfig("TN&XH", "TNXH", {"1": 2, "2": 2, "3": 2, "4": 0, "5": 0}, "", 0, 1, "any", False, False, False, True, "#DCFCE7"),
            SubjectConfig("Khoa học", "KH", {"1": 0, "2": 0, "3": 0, "4": 2, "5": 2}, "", 0, 1, "any", False, False, False, True, "#DCFCE7"),
            SubjectConfig("Lịch sử & Địa lí", "LS&ĐL", {"1": 0, "2": 0, "3": 0, "4": 2, "5": 2}, "", 0, 1, "any", False, False, False, True, "#FEF3C7"),
            SubjectConfig("Tin học", "Tin", {"1": 0, "2": 0, "3": 1, "4": 1, "5": 1}, "Tin học", 0, 1, "any", False, False, False, True, "#CFFAFE"),
            SubjectConfig("Công nghệ", "CN", {"1": 0, "2": 0, "3": 1, "4": 1, "5": 1}, "", 0, 1, "any", False, False, False, True, "#E0F2FE"),
            SubjectConfig("GDTC", "TD", {"1": 2, "2": 2, "3": 2, "4": 2, "5": 2}, "GDTC", 0, 1, "any", False, True, True, True, "#FEE2E2"),
            SubjectConfig("Âm nhạc", "ÂN", {"1": 1, "2": 1, "3": 1, "4": 1, "5": 1}, "", 0, 1, "prefer_afternoon", False, False, False, True, "#FAE8FF"),
            SubjectConfig("Mỹ thuật", "MT", {"1": 1, "2": 1, "3": 1, "4": 1, "5": 1}, "", 0, 1, "prefer_afternoon", False, False, False, True, "#FFE4E6"),
            SubjectConfig("HĐTN-HN", "HĐTN", {"1": 2, "2": 2, "3": 2, "4": 2, "5": 2}, "", 0, 1, "prefer_afternoon", False, False, False, True, "#FEF3C7"),
        ]
    if lvl in ("THPT", "HIGH"):
        return [
            SubjectConfig("Ngữ văn", "Văn", {"10": 3, "11": 3, "12": 3}, "", 1, 2, "prefer_morning", True, False, False, True, "#FCE7F3"),
            SubjectConfig("Toán", "Toán", {"10": 3, "11": 3, "12": 3}, "", 1, 2, "prefer_morning", True, False, False, True, "#DBEAFE"),
            SubjectConfig("Tiếng Anh", "Anh", {"10": 3, "11": 3, "12": 3}, "", 0, 2, "prefer_morning", True, False, False, True, "#E0E7FF"),
            SubjectConfig("Lịch sử", "Sử", {"10": 2, "11": 2, "12": 2}, "", 0, 1, "any", False, False, False, True, "#FFEDD5"),
            SubjectConfig("Vật lí", "Lí", {"10": 2, "11": 2, "12": 2}, "Vật lí", 0, 2, "prefer_morning", True, False, False, True, "#D1FAE5"),
            SubjectConfig("Hóa học", "Hóa", {"10": 2, "11": 2, "12": 2}, "Hóa học", 0, 2, "prefer_morning", True, False, False, True, "#CCFBF1"),
            SubjectConfig("Sinh học", "Sinh", {"10": 2, "11": 2, "12": 2}, "Sinh học", 0, 2, "any", True, False, False, True, "#ECFCCB"),
            SubjectConfig("Địa lí", "Địa", {"10": 2, "11": 2, "12": 2}, "", 0, 1, "any", False, False, False, True, "#FEF9C3"),
            SubjectConfig("GD KT&PL", "KTPL", {"10": 2, "11": 2, "12": 2}, "", 0, 1, "any", False, False, False, True, "#F3E8FF"),
            SubjectConfig("Tin học", "Tin", {"10": 2, "11": 2, "12": 2}, "Tin học", 0, 2, "any", False, False, False, True, "#CFFAFE"),
            SubjectConfig("Công nghệ", "CN", {"10": 2, "11": 2, "12": 2}, "", 0, 1, "any", False, False, False, True, "#E0F2FE"),
            SubjectConfig("GDTC", "TD", {"10": 2, "11": 2, "12": 2}, "GDTC", 0, 1, "any", False, True, True, True, "#FEE2E2"),
            SubjectConfig("GDQP-AN", "QP", {"10": 1, "11": 1, "12": 1}, "", 0, 1, "any", False, False, False, True, "#FEE2E2"),
            SubjectConfig("HĐTN-HN", "HĐTN", {"10": 2, "11": 2, "12": 2}, "", 0, 1, "prefer_afternoon", False, False, False, True, "#FEF3C7"),
            SubjectConfig("GDĐP", "GDĐP", {"10": 1, "11": 1, "12": 1}, "", 0, 1, "any", False, False, False, True, "#F1F5F9"),
        ]
    # Mặc định THCS CT GDPT 2018 (~28 tiết chính khóa + Chào cờ + Sinh hoạt lớp = 29-30 tiết)
    return [
        SubjectConfig("Toán", "Toán", {"6": 4, "7": 4, "8": 4, "9": 4}, "", 1, 2, "prefer_morning", True, False, False, True, "#DBEAFE"),
        SubjectConfig("Ngữ văn", "Văn", {"6": 4, "7": 4, "8": 4, "9": 4}, "", 1, 2, "prefer_morning", True, False, False, True, "#FCE7F3"),
        SubjectConfig("Tiếng Anh", "Anh", {"6": 3, "7": 3, "8": 3, "9": 3}, "", 0, 2, "prefer_morning", True, False, False, True, "#E0E7FF"),
        SubjectConfig("KHTN", "KHTN", {"6": 4, "7": 4, "8": 4, "9": 4}, "", 0, 2, "prefer_morning", True, False, False, True, "#DCFCE7"),
        SubjectConfig("Vật lí", "Lí", {"6": 1, "7": 1, "8": 1, "9": 1}, "Vật lí", 0, 1, "prefer_morning", True, False, False, True, "#D1FAE5"),
        SubjectConfig("Hóa học", "Hóa", {"6": 1, "7": 1, "8": 2, "9": 2}, "Hóa học", 0, 2, "prefer_morning", True, False, False, True, "#CCFBF1"),
        SubjectConfig("Sinh học", "Sinh", {"6": 1, "7": 1, "8": 1, "9": 1}, "Sinh học", 0, 1, "any", True, False, False, True, "#ECFCCB"),
        SubjectConfig("Lịch sử & Địa lí", "LS&ĐL", {"6": 3, "7": 3, "8": 3, "9": 3}, "", 0, 2, "any", False, False, False, True, "#FEF3C7"),
        SubjectConfig("Lịch sử", "Sử", {"6": 1, "7": 1, "8": 2, "9": 2}, "", 0, 1, "any", False, False, False, True, "#FFEDD5"),
        SubjectConfig("Địa lí", "Địa", {"6": 2, "7": 2, "8": 1, "9": 1}, "", 0, 1, "any", False, False, False, True, "#FEF9C3"),
        SubjectConfig("GDCD", "GDCD", {"6": 1, "7": 1, "8": 1, "9": 1}, "", 0, 1, "any", False, False, False, True, "#F3E8FF"),
        SubjectConfig("Tin học", "Tin", {"6": 1, "7": 1, "8": 1, "9": 1}, "Tin học", 0, 1, "any", False, False, False, True, "#CFFAFE"),
        SubjectConfig("Công nghệ", "CN", {"6": 1, "7": 1, "8": 1, "9": 1}, "", 0, 1, "any", False, False, False, True, "#E0F2FE"),
        SubjectConfig("GDTC", "TD", {"6": 2, "7": 2, "8": 2, "9": 2}, "GDTC", 0, 1, "any", False, True, True, True, "#FEE2E2"),
        SubjectConfig("Âm nhạc", "ÂN", {"6": 1, "7": 1, "8": 1, "9": 1}, "", 0, 1, "prefer_afternoon", False, False, False, True, "#FAE8FF"),
        SubjectConfig("Mỹ thuật", "MT", {"6": 1, "7": 1, "8": 1, "9": 1}, "", 0, 1, "prefer_afternoon", False, False, False, True, "#FFE4E6"),
        SubjectConfig("HĐTN-HN", "HĐTN", {"6": 2, "7": 2, "8": 2, "9": 2}, "", 0, 1, "prefer_afternoon", False, False, False, True, "#FEF3C7"),
        SubjectConfig("GDĐP", "GDĐP", {"6": 1, "7": 1, "8": 1, "9": 1}, "", 0, 1, "any", False, False, False, True, "#F1F5F9"),
    ]


def lookup_periods_for_subject(
    subjects: list[SubjectConfig],
    subject_name: str,
    grade: str,
    level: str = "THCS",
) -> int:
    canon = canonical_subject_name(subject_name)
    k = norm_key(canon)
    for pool in (subjects, default_curriculum(level)):
        for s in pool:
            if norm_key(s.name) == k or norm_key(s.short_name) == k:
                if str(grade) in s.periods_by_grade:
                    return max(1, int(s.periods_by_grade[str(grade)]))
                if s.periods_by_grade:
                    return max(1, next(iter(s.periods_by_grade.values())))
    return 1
