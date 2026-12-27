"""Mô hình dữ liệu toàn diện cho ứng dụng Xếp Thời khóa biểu nhà trường."""

from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any
import uuid


def new_id(prefix: str = "id") -> str:
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


DAY_LABELS: dict[str, str] = {
    "T2": "Thứ 2",
    "T3": "Thứ 3",
    "T4": "Thứ 4",
    "T5": "Thứ 5",
    "T6": "Thứ 6",
    "T7": "Thứ 7",
    "CN": "Chủ nhật",
}

ALL_DAYS: list[str] = ["T2", "T3", "T4", "T5", "T6", "T7"]

SESSION_LABELS: dict[str, str] = {
    "morning": "Sáng",
    "afternoon": "Chiều",
}

STUDY_MODE_LABELS: dict[str, str] = {
    "morning": "1 buổi Sáng",
    "afternoon": "1 buổi Chiều",
    "both": "2 buổi (Sáng + Chiều)",
}

SCHOOL_OPERATING_MODES: dict[str, str] = {
    "two_shifts": "Học ngày 2 ca (Mỗi lớp 1 buổi: Sáng hoặc Chiều)",
    "two_sessions": "Học ngày 2 buổi (Mỗi lớp học cả Sáng và Chiều)",
    "mixed": "Hỗn hợp (Cấu hình linh hoạt từng khối / từng lớp)",
}

CAMPUS_TRAVEL_POLICIES: dict[str, str] = {
    "forbid_same_session": "Cấm dạy 2 phân hiệu trong cùng 1 buổi (Chặt)",
    "min_gap": "Cho phép đổi phân hiệu trong buổi nếu có tiết trống đệm",
    "free": "Tự do di chuyển (Chỉ phạt mềm nhẹ)",
}

SESSION_PREF_LABELS: dict[str, str] = {
    "any": "Linh hoạt",
    "morning_only": "Chỉ buổi Sáng",
    "afternoon_only": "Chỉ buổi Chiều",
    "prefer_morning": "Ưu tiên Sáng",
    "prefer_afternoon": "Ưu tiên Chiều",
}

RULE_LEVEL_LABELS: dict[str, str] = {
    "hard": "🔒 Bắt buộc (Cứng)",
    "high": "⭐ Ưu tiên cao",
    "normal": "○ Bình thường",
    "off": "✕ Tắt",
}

DEFAULT_RULE_LEVELS: dict[str, str] = {
    "class_gap": "hard",
    "class_start_late": "hard",
    "class_afternoon_orphan": "high",
    "teacher_gap": "high",
    "teacher_orphan_session": "high",
    "teacher_leave_wish": "high",
    "teacher_cross_campus_day": "high",
    "teacher_extra_branch_day": "normal",
    "teacher_cross_lunch": "normal",
    "subject_split_same_session": "high",
    "subject_consecutive_days": "normal",
    "heavy_late_period": "normal",
}

LEAVE_PRIORITY_LABELS: dict[int, str] = {
    0: "0 - Bình thường",
    1: "1 - Ưu tiên nghỉ 1 ngày bất kỳ",
    2: "2 - Ưu tiên nghỉ đúng ngày/buổi chọn",
    3: "3 - Bắt buộc CỨNG (khóa trên lưới)",
}

DISTRIBUTION_PATTERNS: list[str] = [
    "",
    "1",
    "1+1",
    "2",
    "1+1+1",
    "2+1",
    "1+1+1+1",
    "2+1+1",
    "2+2",
    "2+2+1",
    "2+1+1+1",
]


def parse_distribution_pattern(pattern: str, total_periods: int, fallback_doubles: int = 0) -> tuple[int, int, int]:
    """Phân tích khuôn phân bổ tiết (VD '2+1+1') -> (so_cap_doi, so_tiet_don, max_moi_ngay)."""
    p = str(pattern or "").strip().replace(" ", "")
    if not p:
        dbl = max(0, min(fallback_doubles, total_periods // 2))
        return dbl, total_periods - dbl * 2, (2 if dbl > 0 else 0)
    parts = [int(x) for x in p.split("+") if x.isdigit() and int(x) > 0]
    if not parts or sum(parts) != total_periods:
        dbl = max(0, min(fallback_doubles, total_periods // 2))
        return dbl, total_periods - dbl * 2, (2 if dbl > 0 else 0)
    dbl = sum(x // 2 for x in parts if x >= 2)
    singles = total_periods - dbl * 2
    max_day = max(parts)
    return dbl, singles, max_day


def slot_key(day: str, session: str, period: int) -> str:
    return f"{day}|{session}|{int(period)}"


def parse_slot_key(key: str) -> tuple[str, str, int]:
    parts = str(key or "").split("|")
    if len(parts) != 3:
        raise ValueError(f"Invalid slot key: {key!r}")
    return parts[0], parts[1], int(parts[2])


def format_slot_short(day: str, session: str, period: int) -> str:
    s = "S" if session == "morning" else "C"
    return f"{day}-{s}{period}"


def format_slot_vn(day: str, session: str, period: int) -> str:
    d_lbl = DAY_LABELS.get(day, day)
    s_lbl = SESSION_LABELS.get(session, session)
    return f"{d_lbl} · {s_lbl} tiết {period}"


@dataclass
class Campus:
    id: str = field(default_factory=lambda: new_id("cp"))
    name: str = "Điểm chính"
    short_name: str = "ĐC"
    address: str = ""
    is_main: bool = True

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Campus":
        return cls(
            id=str(data.get("id") or new_id("cp")),
            name=str(data.get("name") or "Điểm chính"),
            short_name=str(data.get("short_name") or "ĐC"),
            address=str(data.get("address") or ""),
            is_main=bool(data.get("is_main", False)),
        )


@dataclass
class CampusTravelRule:
    policy: str = "forbid_same_session"  # forbid_same_session | min_gap | free
    min_gap_periods: int = 1
    forbid_cross_session_same_day: bool = False
    prefer_group_branch_days: bool = True
    pair_overrides: dict[str, dict[str, Any]] = field(default_factory=dict)

    def effective_policy(self, campus_a: str, campus_b: str) -> tuple[str, int]:
        if not campus_a or not campus_b or campus_a == campus_b:
            return "free", 0
        k1 = f"{campus_a}|{campus_b}"
        k2 = f"{campus_b}|{campus_a}"
        ov = self.pair_overrides.get(k1) or self.pair_overrides.get(k2)
        if ov:
            return str(ov.get("policy", self.policy)), int(ov.get("min_gap_periods", self.min_gap_periods))
        return self.policy, max(1, int(self.min_gap_periods))

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "CampusTravelRule":
        return cls(
            policy=str(data.get("policy") or "forbid_same_session"),
            min_gap_periods=max(0, int(data.get("min_gap_periods", 1))),
            forbid_cross_session_same_day=bool(data.get("forbid_cross_session_same_day", False)),
            prefer_group_branch_days=bool(data.get("prefer_group_branch_days", True)),
            pair_overrides=dict(data.get("pair_overrides") or {}),
        )


@dataclass
class FixedSlot:
    id: str = field(default_factory=lambda: new_id("fx"))
    label: str = "Chào cờ"
    day: str = "T2"
    session: str = "morning"
    period: int = 1
    scope: str = "all"  # all | morning_classes | afternoon_classes | two_session_classes | grade | class
    scope_value: str = ""
    use_homeroom_teacher: bool = False
    campus_id: str = ""  # "" = mọi phân hiệu

    @property
    def key(self) -> str:
        return slot_key(self.day, self.session, self.period)

    def applies_to_class(self, cls_info: "ClassInfo") -> bool:
        if self.campus_id and cls_info.campus_id != self.campus_id:
            return False
        if self.scope == "all":
            if cls_info.study_mode == "morning" and self.session != "morning":
                return False
            if cls_info.study_mode == "afternoon" and self.session != "afternoon":
                return False
            return True
        if self.scope == "morning_classes":
            return cls_info.study_mode == "morning"
        if self.scope == "afternoon_classes":
            return cls_info.study_mode == "afternoon"
        if self.scope == "two_session_classes":
            return cls_info.study_mode == "both"
        if self.scope == "grade":
            return str(cls_info.grade).strip() == str(self.scope_value).strip()
        if self.scope == "class":
            return cls_info.id == self.scope_value or cls_info.name == self.scope_value
        return False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "FixedSlot":
        return cls(
            id=str(data.get("id") or new_id("fx")),
            label=str(data.get("label") or "Tiết cố định"),
            day=str(data.get("day") or "T2"),
            session=str(data.get("session") or "morning"),
            period=int(data.get("period", 1)),
            scope=str(data.get("scope") or "all"),
            scope_value=str(data.get("scope_value") or ""),
            use_homeroom_teacher=bool(data.get("use_homeroom_teacher", False)),
            campus_id=str(data.get("campus_id") or ""),
        )


@dataclass
class TimeGrid:
    days: list[str] = field(default_factory=lambda: ["T2", "T3", "T4", "T5", "T6", "T7"])
    morning_from: int = 1
    morning_to: int = 5
    afternoon_from: int = 6
    afternoon_to: int = 10
    disabled_slots: list[str] = field(default_factory=list)
    fixed_slots: list[FixedSlot] = field(default_factory=list)
    break_after_morning_periods: list[int] = field(default_factory=list)
    break_after_afternoon_periods: list[int] = field(default_factory=list)

    def session_periods(self, session: str) -> list[int]:
        if session == "morning":
            if self.morning_to < self.morning_from:
                return []
            return list(range(int(self.morning_from), int(self.morning_to) + 1))
        if self.afternoon_to < self.afternoon_from:
            return []
        return list(range(int(self.afternoon_from), int(self.afternoon_to) + 1))

    def is_disabled(self, day: str, session: str, period: int) -> bool:
        return slot_key(day, session, period) in set(self.disabled_slots)

    def active_session_periods(self, day: str, session: str) -> list[int]:
        disabled = set(self.disabled_slots)
        return [p for p in self.session_periods(session) if slot_key(day, session, p) not in disabled]

    def all_defined_slots(self) -> list[tuple[str, str, int]]:
        out: list[tuple[str, str, int]] = []
        for d in self.days:
            for s in ("morning", "afternoon"):
                for p in self.session_periods(s):
                    out.append((d, s, p))
        return out

    def all_active_slots(self) -> list[tuple[str, str, int]]:
        disabled = set(self.disabled_slots)
        return [
            (d, s, p)
            for (d, s, p) in self.all_defined_slots()
            if slot_key(d, s, p) not in disabled
        ]

    def apply_preset(self, preset_id: str) -> None:
        self.disabled_slots = []
        if preset_id == "s1_4_c7_10":
            self.days = ["T2", "T3", "T4", "T5", "T6"]
            self.morning_from, self.morning_to = 1, 4
            self.afternoon_from, self.afternoon_to = 7, 10
        elif preset_id == "s1_4_c7_10_t7":
            self.days = ["T2", "T3", "T4", "T5", "T6", "T7"]
            self.morning_from, self.morning_to = 1, 4
            self.afternoon_from, self.afternoon_to = 7, 10
            self.disabled_slots = [slot_key("T7", "afternoon", p) for p in range(7, 11)]
        elif preset_id == "s1_5_c6_10":
            self.days = ["T2", "T3", "T4", "T5", "T6"]
            self.morning_from, self.morning_to = 1, 5
            self.afternoon_from, self.afternoon_to = 6, 10
        elif preset_id == "s1_5_c6_9":
            self.days = ["T2", "T3", "T4", "T5", "T6"]
            self.morning_from, self.morning_to = 1, 5
            self.afternoon_from, self.afternoon_to = 6, 9
        elif preset_id == "s1_5_c1_5_2ca":
            self.days = ["T2", "T3", "T4", "T5", "T6", "T7"]
            self.morning_from, self.morning_to = 1, 5
            self.afternoon_from, self.afternoon_to = 1, 5
        elif preset_id == "s1_5_c1_4":
            self.days = ["T2", "T3", "T4", "T5", "T6", "T7"]
            self.morning_from, self.morning_to = 1, 5
            self.afternoon_from, self.afternoon_to = 1, 4

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TimeGrid":
        return cls(
            days=list(data.get("days") or ["T2", "T3", "T4", "T5", "T6", "T7"]),
            morning_from=int(data.get("morning_from", 1)),
            morning_to=int(data.get("morning_to", 5)),
            afternoon_from=int(data.get("afternoon_from", 6)),
            afternoon_to=int(data.get("afternoon_to", 10)),
            disabled_slots=list(data.get("disabled_slots") or []),
            fixed_slots=[FixedSlot.from_dict(x) for x in (data.get("fixed_slots") or [])],
            break_after_morning_periods=[int(x) for x in (data.get("break_after_morning_periods") or [])],
            break_after_afternoon_periods=[int(x) for x in (data.get("break_after_afternoon_periods") or [])],
        )


@dataclass
class Department:
    id: str = field(default_factory=lambda: new_id("dept"))
    name: str = ""
    head_teacher_id: str = ""
    meeting_slots: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Department":
        return cls(
            id=str(data.get("id") or new_id("dept")),
            name=str(data.get("name") or ""),
            head_teacher_id=str(data.get("head_teacher_id") or ""),
            meeting_slots=list(data.get("meeting_slots") or []),
        )


@dataclass
class Room:
    id: str = field(default_factory=lambda: new_id("rm"))
    name: str = ""
    campus_id: str = ""
    is_shared_campus: bool = False
    subjects: list[str] = field(default_factory=list)
    capacity: int = 1
    note: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Room":
        subs = data.get("subjects") or []
        if isinstance(subs, str):
            subs = [x.strip() for x in subs.split(",") if x.strip()]
        return cls(
            id=str(data.get("id") or new_id("rm")),
            name=str(data.get("name") or ""),
            campus_id=str(data.get("campus_id") or ""),
            is_shared_campus=bool(data.get("is_shared_campus", False)),
            subjects=list(subs),
            capacity=max(1, int(data.get("capacity", 1))),
            note=str(data.get("note") or ""),
        )


@dataclass
class SubjectConfig:
    name: str = ""
    short_name: str = ""
    periods_by_grade: dict[str, int] = field(default_factory=dict)
    room_type: str = ""
    double_periods: int = 0
    max_per_day: int = 2
    session_pref: str = "any"  # any | morning_only | afternoon_only | prefer_morning | prefer_afternoon
    is_heavy: bool = False
    avoid_last_morning: bool = False
    avoid_first_afternoon: bool = False
    spread_days: bool = True
    color: str = "#E0F2FE"
    distribution_pattern: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SubjectConfig":
        pbg = {str(k): int(v) for k, v in (data.get("periods_by_grade") or {}).items()}
        return cls(
            name=str(data.get("name") or ""),
            short_name=str(data.get("short_name") or data.get("name") or "")[:12],
            periods_by_grade=pbg,
            room_type=str(data.get("room_type") or ""),
            double_periods=max(0, int(data.get("double_periods", 0))),
            distribution_pattern=str(data.get("distribution_pattern") or ""),
            max_per_day=max(1, int(data.get("max_per_day", 2))),
            session_pref=str(data.get("session_pref") or "any"),
            is_heavy=bool(data.get("is_heavy", False)),
            avoid_last_morning=bool(data.get("avoid_last_morning", False)),
            avoid_first_afternoon=bool(data.get("avoid_first_afternoon", False)),
            spread_days=bool(data.get("spread_days", True)),
            color=str(data.get("color") or "#E0F2FE"),
        )


@dataclass
class ClassInfo:
    id: str = field(default_factory=lambda: new_id("cls"))
    name: str = ""
    grade: str = "6"
    campus_id: str = ""
    home_room: str = ""
    study_mode: str = "morning"  # morning | afternoon | both
    homeroom_teacher_id: str = ""
    size: int = 40
    max_per_day: int = 0  # 0 = dùng mặc định trường
    min_afternoon_periods: int = 0  # 0 = dùng mặc định trường
    blocked_slots: list[str] = field(default_factory=list)  # Ô khóa cứng nghỉ/bồi dưỡng của riêng lớp/khối
    blocked_note: str = ""
    note: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ClassInfo":
        return cls(
            id=str(data.get("id") or new_id("cls")),
            name=str(data.get("name") or ""),
            grade=str(data.get("grade") or ""),
            campus_id=str(data.get("campus_id") or ""),
            home_room=str(data.get("home_room") or data.get("name") or ""),
            study_mode=str(data.get("study_mode") or "morning"),
            homeroom_teacher_id=str(data.get("homeroom_teacher_id") or ""),
            size=max(0, int(data.get("size", 40))),
            max_per_day=max(0, int(data.get("max_per_day", 0))),
            min_afternoon_periods=max(0, int(data.get("min_afternoon_periods", 0))),
            blocked_slots=list(data.get("blocked_slots") or []),
            blocked_note=str(data.get("blocked_note") or ""),
            note=str(data.get("note") or ""),
        )


@dataclass
class Teacher:
    id: str = field(default_factory=lambda: new_id("gv"))
    name: str = ""
    short_name: str = ""
    department_id: str = ""
    subjects: list[str] = field(default_factory=list)
    primary_campus_id: str = ""
    allowed_campus_ids: list[str] = field(default_factory=list)
    max_periods_week: int = 24
    reduction_periods: int = 0
    role: str = "GV"
    max_periods_day: int = 0
    max_periods_session: int = 0
    max_consecutive: int = 0
    target_days_week: int = 0  # Số ngày đi dạy mong muốn tối đa (0 = tự do)
    leave_priority: int = 0  # 0: bình thường | 1: ưu tiên nghỉ 1 ngày bất kỳ | 2: ưu tiên nghỉ ngày/buổi chọn | 3: khóa cứng
    preferred_off_days: list[str] = field(default_factory=list)  # VD ["T2", "T6"]
    max_gaps_session: int = 1
    max_gaps_week: int = 2
    min_periods_session: int = 2
    avoid_first_morning: bool = False
    avoid_last_period: bool = False
    max_campus_switches_week: int = 0
    unavailable_slots: list[str] = field(default_factory=list)
    avoid_slots: list[str] = field(default_factory=list)
    no_cross_lunch: bool = False
    note: str = ""

    def display_short(self) -> str:
        if self.short_name.strip():
            return self.short_name.strip()
        parts = [p for p in self.name.strip().split() if p]
        if len(parts) <= 2:
            return self.name.strip()
        return f"{parts[-2]} {parts[-1]}"

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Teacher":
        subs = data.get("subjects") or []
        if isinstance(subs, str):
            subs = [x.strip() for x in subs.split(",") if x.strip()]
        return cls(
            id=str(data.get("id") or new_id("gv")),
            name=str(data.get("name") or ""),
            short_name=str(data.get("short_name") or ""),
            department_id=str(data.get("department_id") or ""),
            subjects=list(subs),
            primary_campus_id=str(data.get("primary_campus_id") or ""),
            allowed_campus_ids=list(data.get("allowed_campus_ids") or []),
            max_periods_week=max(1, int(data.get("max_periods_week", 24))),
            reduction_periods=max(0, int(data.get("reduction_periods", 0))),
            role=str(data.get("role") or "GV"),
            max_periods_day=max(0, int(data.get("max_periods_day", 0))),
            max_periods_session=max(0, int(data.get("max_periods_session", 0))),
            max_consecutive=max(0, int(data.get("max_consecutive", 0))),
            target_days_week=max(0, int(data.get("target_days_week", 0))),
            leave_priority=max(0, min(3, int(data.get("leave_priority", 0)))),
            preferred_off_days=list(data.get("preferred_off_days") or []),
            max_gaps_session=max(0, int(data.get("max_gaps_session", 1))),
            max_gaps_week=max(0, int(data.get("max_gaps_week", 2))),
            min_periods_session=max(1, int(data.get("min_periods_session", 2))),
            avoid_first_morning=bool(data.get("avoid_first_morning", False)),
            avoid_last_period=bool(data.get("avoid_last_period", False)),
            max_campus_switches_week=max(0, int(data.get("max_campus_switches_week", 0))),
            unavailable_slots=list(data.get("unavailable_slots") or []),
            avoid_slots=list(data.get("avoid_slots") or []),
            no_cross_lunch=bool(data.get("no_cross_lunch", False)),
            note=str(data.get("note") or ""),
        )


@dataclass
class Assignment:
    id: str = field(default_factory=lambda: new_id("pc"))
    class_id: str = ""
    teacher_id: str = ""
    subject: str = ""
    periods: int = 1
    double_periods: int = -1  # -1 = theo cấu hình môn, >=0 = ghi đè
    distribution_pattern: str = ""  # VD "2+1+1", "2+2", "1+1+1+1"
    room_need: str = ""
    room_periods: int = 0  # 0 = mọi tiết đều cần phòng nếu room_need != ""
    session_pref: str = ""  # "" = theo môn/lớp
    max_per_day: int = 0  # 0 = theo môn/trường
    note: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Assignment":
        return cls(
            id=str(data.get("id") or new_id("pc")),
            class_id=str(data.get("class_id") or ""),
            teacher_id=str(data.get("teacher_id") or ""),
            subject=str(data.get("subject") or ""),
            periods=max(0, int(data.get("periods", 1))),
            double_periods=int(data.get("double_periods", -1)),
            distribution_pattern=str(data.get("distribution_pattern") or ""),
            room_need=str(data.get("room_need") or ""),
            room_periods=max(0, int(data.get("room_periods", 0))),
            session_pref=str(data.get("session_pref") or ""),
            max_per_day=max(0, int(data.get("max_per_day", 0))),
            note=str(data.get("note") or ""),
        )


@dataclass
class SubjectGroupRule:
    """Nhóm môn không học dồn cùng ngày (VD KHTN: Lý + Hóa + Sinh <= 2 tiết/ngày)."""

    id: str = field(default_factory=lambda: new_id("sg"))
    name: str = ""
    subjects: list[str] = field(default_factory=list)
    max_per_day: int = 2
    max_per_session: int = 2

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SubjectGroupRule":
        subs = data.get("subjects") or []
        if isinstance(subs, str):
            subs = [x.strip() for x in subs.split(",") if x.strip()]
        return cls(
            id=str(data.get("id") or new_id("sg")),
            name=str(data.get("name") or "Nhóm môn"),
            subjects=list(subs),
            max_per_day=max(1, int(data.get("max_per_day", 2))),
            max_per_session=max(1, int(data.get("max_per_session", 2))),
        )


@dataclass
class LinkedLessonGroup:
    """Nhóm tiết liên kết: ghép lớp chung GV (combined) hoặc học đồng thời (parallel)."""

    id: str = field(default_factory=lambda: new_id("lnk"))
    name: str = ""
    link_type: str = "parallel"  # parallel | combined
    assignment_ids: list[str] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "LinkedLessonGroup":
        return cls(
            id=str(data.get("id") or new_id("lnk")),
            name=str(data.get("name") or "Nhóm liên kết"),
            link_type=str(data.get("link_type") or "parallel"),
            assignment_ids=list(data.get("assignment_ids") or []),
        )


@dataclass
class PinnedLesson:
    id: str = field(default_factory=lambda: new_id("pin"))
    assignment_id: str = ""
    day: str = "T2"
    session: str = "morning"
    period: int = 1
    room: str = ""
    is_double_start: bool = False

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "PinnedLesson":
        return cls(
            id=str(data.get("id") or new_id("pin")),
            assignment_id=str(data.get("assignment_id") or ""),
            day=str(data.get("day") or "T2"),
            session=str(data.get("session") or "morning"),
            period=int(data.get("period", 1)),
            room=str(data.get("room") or ""),
            is_double_start=bool(data.get("is_double_start", False)),
        )


@dataclass
class BeautyWeights:
    class_gap: int = 500
    class_start_late: int = 450
    class_afternoon_orphan: int = 180
    class_day_imbalance: int = 25
    teacher_gap: int = 110
    teacher_orphan_session: int = 140
    teacher_cross_campus_day: int = 130
    teacher_extra_branch_day: int = 65
    teacher_cross_lunch: int = 45
    teacher_extra_days: int = 25
    teacher_avoid_slot: int = 75
    teacher_leave_wish: int = 220
    teacher_avoid_edge: int = 55
    subject_split_same_session: int = 85
    subject_consecutive_days: int = 35
    subject_group_overload: int = 70
    heavy_overload: int = 40
    heavy_late_period: int = 22
    session_preference: int = 30

    def apply_profile(self, profile: str) -> None:
        if profile == "balanced":
            defaults = BeautyWeights()
            for k, v in asdict(defaults).items():
                setattr(self, k, v)
        elif profile == "teacher_first":
            self.class_gap = 500
            self.class_start_late = 450
            self.teacher_gap = 180
            self.teacher_orphan_session = 210
            self.teacher_extra_days = 55
            self.teacher_leave_wish = 320
            self.teacher_cross_lunch = 80
            self.teacher_cross_campus_day = 180
        elif profile == "class_first":
            self.class_gap = 700
            self.class_start_late = 600
            self.class_afternoon_orphan = 260
            self.class_day_imbalance = 55
            self.subject_split_same_session = 140
            self.subject_consecutive_days = 65
            self.subject_group_overload = 120
            self.heavy_overload = 80
            self.heavy_late_period = 45
        elif profile == "campus_first":
            self.teacher_cross_campus_day = 260
            self.teacher_extra_branch_day = 150
            self.teacher_orphan_session = 170
            self.teacher_gap = 130

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "BeautyWeights":
        base = cls()
        for k in asdict(base).keys():
            if k in data:
                setattr(base, k, max(0, int(data[k])))
        return base


@dataclass
class ScheduleRules:
    pack_class_from_start: bool = True
    equal_periods_per_session_in_grade: bool = True  # Cùng 1 khối có số tiết mỗi buổi bằng nhau
    pack_empty_to_end_of_week: bool = True  # Dồn tiết/buổi trống về các ngày cuối tuần (T5, T6)
    always_prefer_teacher_day_off: bool = True  # Luôn ưu tiên mọi GV nghỉ ít nhất 1 ngày/tuần
    max_same_subject_per_day: int = 2
    max_class_periods_per_day: int = 8
    min_class_afternoon_periods: int = 2
    max_heavy_per_session: int = 3
    max_heavy_per_day: int = 5
    max_teacher_periods_per_day: int = 7
    max_teacher_periods_per_session: int = 5
    max_teacher_consecutive: int = 4
    require_same_subject_adjacent_in_session: bool = True
    forbid_teacher_cross_lunch: bool = False
    check_home_room_collision: bool = True
    time_limit_seconds: int = 18
    beautify_seconds: int = 6
    portfolio_runs: int = 3
    random_seed: int = 0  # 0 = tự động
    subject_groups: list[SubjectGroupRule] = field(default_factory=list)
    linked_groups: list[LinkedLessonGroup] = field(default_factory=list)
    rule_levels: dict[str, str] = field(default_factory=lambda: dict(DEFAULT_RULE_LEVELS))
    weights: BeautyWeights = field(default_factory=BeautyWeights)

    def sync_weights_from_levels(self) -> None:
        """Đồng bộ mức độ ràng buộc (hard/high/normal/off) sang trọng số nội bộ và cờ cứng."""
        lv = {**DEFAULT_RULE_LEVELS, **(self.rule_levels or {})}
        self.rule_levels = lv
        self.pack_class_from_start = lv.get("class_gap") != "off" or lv.get("class_start_late") != "off"
        self.forbid_teacher_cross_lunch = lv.get("teacher_cross_lunch") == "hard"
        self.require_same_subject_adjacent_in_session = lv.get("subject_split_same_session") in ("hard", "high")
        base_map = {
            "class_gap": (600, 400, 150),
            "class_start_late": (550, 350, 120),
            "class_afternoon_orphan": (400, 220, 80),
            "teacher_gap": (350, 180, 60),
            "teacher_orphan_session": (380, 200, 70),
            "teacher_leave_wish": (450, 260, 90),
            "teacher_cross_campus_day": (350, 180, 60),
            "teacher_extra_branch_day": (240, 120, 45),
            "teacher_cross_lunch": (300, 120, 40),
            "subject_split_same_session": (300, 140, 50),
            "subject_consecutive_days": (180, 80, 30),
            "heavy_late_period": (140, 60, 22),
        }
        for key, (v_hard, v_high, v_norm) in base_map.items():
            lvl = lv.get(key, "normal")
            val = v_hard if lvl == "hard" else (v_high if lvl == "high" else (v_norm if lvl == "normal" else 0))
            if hasattr(self.weights, key):
                setattr(self.weights, key, val)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ScheduleRules":
        r = cls(
            pack_class_from_start=bool(data.get("pack_class_from_start", True)),
            equal_periods_per_session_in_grade=bool(data.get("equal_periods_per_session_in_grade", True)),
            pack_empty_to_end_of_week=bool(data.get("pack_empty_to_end_of_week", True)),
            always_prefer_teacher_day_off=bool(data.get("always_prefer_teacher_day_off", True)),
            max_same_subject_per_day=max(1, int(data.get("max_same_subject_per_day", 2))),
            max_class_periods_per_day=max(1, int(data.get("max_class_periods_per_day", 8))),
            min_class_afternoon_periods=max(0, int(data.get("min_class_afternoon_periods", 2))),
            max_heavy_per_session=max(1, int(data.get("max_heavy_per_session", 3))),
            max_heavy_per_day=max(1, int(data.get("max_heavy_per_day", 5))),
            max_teacher_periods_per_day=max(1, int(data.get("max_teacher_periods_per_day", 7))),
            max_teacher_periods_per_session=max(1, int(data.get("max_teacher_periods_per_session", 5))),
            max_teacher_consecutive=max(1, int(data.get("max_teacher_consecutive", 4))),
            require_same_subject_adjacent_in_session=bool(data.get("require_same_subject_adjacent_in_session", True)),
            forbid_teacher_cross_lunch=bool(data.get("forbid_teacher_cross_lunch", False)),
            check_home_room_collision=bool(data.get("check_home_room_collision", True)),
            time_limit_seconds=max(2, int(data.get("time_limit_seconds", 18))),
            beautify_seconds=max(1, int(data.get("beautify_seconds", 6))),
            portfolio_runs=max(1, min(8, int(data.get("portfolio_runs", 3)))),
            random_seed=int(data.get("random_seed", 0)),
            subject_groups=[SubjectGroupRule.from_dict(x) for x in (data.get("subject_groups") or [])],
            linked_groups=[LinkedLessonGroup.from_dict(x) for x in (data.get("linked_groups") or [])],
            rule_levels={**DEFAULT_RULE_LEVELS, **(data.get("rule_levels") or {})},
            weights=BeautyWeights.from_dict(data.get("weights") or {}),
        )
        return r


@dataclass
class SchoolConfig:
    school_name: str = "Trường THCS Trần Phú"
    governing_body: str = ""  # Phòng GD&ĐT / Sở GD&ĐT / UBND
    school_year: str = "2026 - 2027"
    semester: str = "Học kỳ I"
    batch_name: str = "Học kỳ I - Đợt 1"
    effective_date: str = ""
    principal_name: str = ""
    education_level: str = "THCS"  # TieuHoc | THCS | THPT
    operating_mode: str = "two_shifts"  # two_shifts | two_sessions | mixed
    has_campuses: bool = False
    campuses: list[Campus] = field(default_factory=lambda: [Campus(id="cp_main", name="Điểm chính", short_name="ĐC", is_main=True)])
    campus_travel: CampusTravelRule = field(default_factory=CampusTravelRule)
    time_grid: TimeGrid = field(default_factory=TimeGrid)

    def __post_init__(self) -> None:
        self.sync_campus_flag()

    def sync_campus_flag(self) -> None:
        """Tự động xác định có phân hiệu hay không dựa trên số lượng Điểm trường đã khai báo."""
        if not self.campuses:
            self.campuses = [Campus(id="cp_main", name="Điểm chính", short_name="ĐC", is_main=True)]
        self.has_campuses = len(self.campuses) > 1

    def default_campus_id(self) -> str:
        if not self.campuses:
            self.campuses = [Campus(id="cp_main", name="Điểm chính", short_name="ĐC", is_main=True)]
        for c in self.campuses:
            if c.is_main:
                return c.id
        return self.campuses[0].id

    def campus_by_id(self, cid: str) -> Campus | None:
        for c in self.campuses:
            if c.id == cid:
                return c
        return self.campuses[0] if self.campuses else None

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "SchoolConfig":
        campuses = [Campus.from_dict(c) for c in (data.get("campuses") or [])]
        if not campuses:
            campuses = [Campus(id="cp_main", name="Điểm chính", short_name="ĐC", is_main=True)]
        return cls(
            school_name=str(data.get("school_name") or "Trường THCS"),
            governing_body=str(data.get("governing_body") or ""),
            school_year=str(data.get("school_year") or "2026 - 2027"),
            semester=str(data.get("semester") or "Học kỳ I"),
            batch_name=str(data.get("batch_name") or "Học kỳ I - Đợt 1"),
            effective_date=str(data.get("effective_date") or ""),
            principal_name=str(data.get("principal_name") or ""),
            education_level=str(data.get("education_level") or "THCS"),
            operating_mode=str(data.get("operating_mode") or "two_shifts"),
            has_campuses=len(campuses) > 1,
            campuses=campuses,
            campus_travel=CampusTravelRule.from_dict(data.get("campus_travel") or {}),
            time_grid=TimeGrid.from_dict(data.get("time_grid") or {}),
        )


@dataclass
class ScheduledLesson:
    lesson_uid: str
    assignment_id: str
    class_id: str
    teacher_id: str
    subject: str
    day: str
    session: str
    period: int
    room: str = ""
    campus_id: str = ""
    is_fixed: bool = False
    is_pinned: bool = False
    block_id: str = ""  # dùng để gắn cặp tiết đôi
    block_size: int = 1
    block_offset: int = 0
    label: str = ""  # dùng cho tiết cố định (Chào cờ / Sinh hoạt lớp)

    @property
    def slot(self) -> str:
        return slot_key(self.day, self.session, self.period)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ScheduledLesson":
        return cls(
            lesson_uid=str(data.get("lesson_uid") or new_id("ls")),
            assignment_id=str(data.get("assignment_id") or ""),
            class_id=str(data.get("class_id") or ""),
            teacher_id=str(data.get("teacher_id") or ""),
            subject=str(data.get("subject") or ""),
            day=str(data.get("day") or "T2"),
            session=str(data.get("session") or "morning"),
            period=int(data.get("period", 1)),
            room=str(data.get("room") or ""),
            campus_id=str(data.get("campus_id") or ""),
            is_fixed=bool(data.get("is_fixed", False)),
            is_pinned=bool(data.get("is_pinned", False)),
            block_id=str(data.get("block_id") or ""),
            block_size=max(1, int(data.get("block_size", 1))),
            block_offset=max(0, int(data.get("block_offset", 0))),
            label=str(data.get("label") or ""),
        )


@dataclass
class AuditItem:
    severity: str  # error | warn | info
    code: str
    message: str
    class_id: str = ""
    teacher_id: str = ""
    day: str = ""
    session: str = ""
    period: int = 0

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AuditItem":
        return cls(
            severity=str(data.get("severity") or "warn"),
            code=str(data.get("code") or ""),
            message=str(data.get("message") or ""),
            class_id=str(data.get("class_id") or ""),
            teacher_id=str(data.get("teacher_id") or ""),
            day=str(data.get("day") or ""),
            session=str(data.get("session") or ""),
            period=int(data.get("period", 0)),
        )


@dataclass
class QualityAudit:
    score: float = 0.0
    total_penalty: float = 0.0
    hard_violations: int = 0
    class_holes: int = 0
    class_start_late: int = 0
    class_afternoon_orphans: int = 0
    teacher_gaps: int = 0
    teacher_orphans: int = 0
    teacher_cross_campus_days: int = 0
    teacher_cross_lunch: int = 0
    subject_split_sessions: int = 0
    subject_consecutive_days: int = 0
    items: list[AuditItem] = field(default_factory=list)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "QualityAudit":
        return cls(
            score=float(data.get("score", 0.0)),
            total_penalty=float(data.get("total_penalty", 0.0)),
            hard_violations=int(data.get("hard_violations", 0)),
            class_holes=int(data.get("class_holes", 0)),
            class_start_late=int(data.get("class_start_late", 0)),
            class_afternoon_orphans=int(data.get("class_afternoon_orphans", 0)),
            teacher_gaps=int(data.get("teacher_gaps", 0)),
            teacher_orphans=int(data.get("teacher_orphans", 0)),
            teacher_cross_campus_days=int(data.get("teacher_cross_campus_days", 0)),
            teacher_cross_lunch=int(data.get("teacher_cross_lunch", 0)),
            subject_split_sessions=int(data.get("subject_split_sessions", 0)),
            subject_consecutive_days=int(data.get("subject_consecutive_days", 0)),
            items=[AuditItem.from_dict(x) for x in (data.get("items") or [])],
        )


@dataclass
class UnplacedLesson:
    assignment_id: str
    class_id: str
    teacher_id: str
    subject: str
    block_size: int = 1
    reason: str = ""

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "UnplacedLesson":
        return cls(
            assignment_id=str(data.get("assignment_id") or ""),
            class_id=str(data.get("class_id") or ""),
            teacher_id=str(data.get("teacher_id") or ""),
            subject=str(data.get("subject") or ""),
            block_size=max(1, int(data.get("block_size", 1))),
            reason=str(data.get("reason") or ""),
        )


@dataclass
class ScheduleResult:
    status: str = "empty"  # empty | complete | partial | infeasible
    lessons: list[ScheduledLesson] = field(default_factory=list)
    unplaced: list[UnplacedLesson] = field(default_factory=list)
    total_required_periods: int = 0
    placed_periods: int = 0
    elapsed_ms: int = 0
    iterations: int = 0
    beautify_moves: int = 0
    generated_at: str = ""
    audit: QualityAudit = field(default_factory=QualityAudit)

    @property
    def is_complete(self) -> bool:
        return self.status == "complete" and not self.unplaced and self.placed_periods >= self.total_required_periods

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ScheduleResult":
        return cls(
            status=str(data.get("status") or "empty"),
            lessons=[ScheduledLesson.from_dict(x) for x in (data.get("lessons") or [])],
            unplaced=[UnplacedLesson.from_dict(x) for x in (data.get("unplaced") or [])],
            total_required_periods=int(data.get("total_required_periods", 0)),
            placed_periods=int(data.get("placed_periods", 0)),
            elapsed_ms=int(data.get("elapsed_ms", 0)),
            iterations=int(data.get("iterations", 0)),
            beautify_moves=int(data.get("beautify_moves", 0)),
            generated_at=str(data.get("generated_at") or ""),
            audit=QualityAudit.from_dict(data.get("audit") or {}),
        )


@dataclass
class TkbProject:
    schema_version: int = 1
    updated_at: str = field(default_factory=lambda: datetime.now().isoformat(timespec="seconds"))
    school: SchoolConfig = field(default_factory=SchoolConfig)
    departments: list[Department] = field(default_factory=list)
    rooms: list[Room] = field(default_factory=list)
    subjects: list[SubjectConfig] = field(default_factory=list)
    classes: list[ClassInfo] = field(default_factory=list)
    teachers: list[Teacher] = field(default_factory=list)
    assignments: list[Assignment] = field(default_factory=list)
    pinned_lessons: list[PinnedLesson] = field(default_factory=list)
    rules: ScheduleRules = field(default_factory=ScheduleRules)
    result: ScheduleResult | None = None
    portfolio: list[ScheduleResult] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        self.school.sync_campus_flag()
        self.updated_at = datetime.now().isoformat(timespec="seconds")
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "TkbProject":
        res = data.get("result")
        port = [ScheduleResult.from_dict(x) for x in (data.get("portfolio") or []) if isinstance(x, dict)]
        return cls(
            schema_version=int(data.get("schema_version", 1)),
            updated_at=str(data.get("updated_at") or datetime.now().isoformat(timespec="seconds")),
            school=SchoolConfig.from_dict(data.get("school") or {}),
            departments=[Department.from_dict(x) for x in (data.get("departments") or [])],
            rooms=[Room.from_dict(x) for x in (data.get("rooms") or [])],
            subjects=[SubjectConfig.from_dict(x) for x in (data.get("subjects") or [])],
            classes=[ClassInfo.from_dict(x) for x in (data.get("classes") or [])],
            teachers=[Teacher.from_dict(x) for x in (data.get("teachers") or [])],
            assignments=[Assignment.from_dict(x) for x in (data.get("assignments") or [])],
            pinned_lessons=[PinnedLesson.from_dict(x) for x in (data.get("pinned_lessons") or [])],
            rules=ScheduleRules.from_dict(data.get("rules") or {}),
            result=ScheduleResult.from_dict(res) if isinstance(res, dict) else None,
            portfolio=port,
        )

    # ---- Lookup helpers ----
    def class_map(self) -> dict[str, ClassInfo]:
        return {c.id: c for c in self.classes}

    def teacher_map(self) -> dict[str, Teacher]:
        return {t.id: t for t in self.teachers}

    def department_map(self) -> dict[str, Department]:
        return {d.id: d for d in self.departments}

    def subject_map(self) -> dict[str, SubjectConfig]:
        return {s.name.strip().lower(): s for s in self.subjects}

    def get_subject_config(self, subject_name: str) -> SubjectConfig | None:
        key = subject_name.strip().lower()
        for s in self.subjects:
            if s.name.strip().lower() == key or s.short_name.strip().lower() == key:
                return s
        return None

    def teacher_unavailable_set(self, teacher: Teacher) -> set[str]:
        out = set(teacher.unavailable_slots)
        if teacher.department_id:
            dept = self.department_map().get(teacher.department_id)
            if dept:
                out.update(dept.meeting_slots)
        return out

    def class_blocked_set(self, cls: ClassInfo) -> set[str]:
        return set(cls.blocked_slots)

    def total_assigned_periods(self) -> int:
        return sum(max(0, a.periods) for a in self.assignments)
