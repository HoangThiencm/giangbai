"""3 bộ dữ liệu mẫu chuẩn thực tế để thử nghiệm và kiểm chứng mọi kịch bản TKB."""

from __future__ import annotations

from core.curriculum import default_curriculum
from core.models import (
    Assignment,
    Campus,
    CampusTravelRule,
    ClassInfo,
    Department,
    FixedSlot,
    Room,
    ScheduleRules,
    SchoolConfig,
    Teacher,
    TimeGrid,
    TkbProject,
    slot_key,
)


def _assign_round_robin(
    classes: list[ClassInfo],
    teachers: list[Teacher],
    subject_plan_by_grade: dict[str, list[tuple[str, int, str, int]]],
) -> list[Assignment]:
    """Phân công cân tải cho GV theo môn và phân hiệu ưu tiên."""
    by_sub: dict[str, list[Teacher]] = {}
    for t in teachers:
        for s in t.subjects:
            by_sub.setdefault(s, []).append(t)

    load: dict[str, int] = {t.id: 0 for t in teachers}
    assignments: list[Assignment] = []
    idx = 0
    for cls in classes:
        plan = subject_plan_by_grade.get(cls.grade, subject_plan_by_grade.get("6", []))
        for sub, periods, room_need, dbl in plan:
            pool = by_sub.get(sub, [])
            if not pool:
                continue
            # Ưu tiên GV cùng phân hiệu hoặc cho phép phân hiệu này, tải thấp nhất
            eligible = [
                t for t in pool
                if (not t.allowed_campus_ids or cls.campus_id in t.allowed_campus_ids)
                and load[t.id] + periods <= t.max_periods_week
            ]
            if not eligible:
                eligible = [t for t in pool if not t.allowed_campus_ids or cls.campus_id in t.allowed_campus_ids] or pool
            eligible.sort(
                key=lambda t: (
                    0 if (t.primary_campus_id == cls.campus_id or not t.primary_campus_id) else 1,
                    load[t.id],
                )
            )
            chosen = eligible[0]
            load[chosen.id] += periods
            idx += 1
            assignments.append(
                Assignment(
                    id=f"pc_{idx:04d}",
                    class_id=cls.id,
                    teacher_id=chosen.id,
                    subject=sub,
                    periods=periods,
                    double_periods=dbl,
                    room_need=room_need,
                )
            )
    return assignments


def build_demo_two_shifts_16() -> TkbProject:
    """Demo 1: Trường THCS 16 lớp, 1 điểm trường, học 2 ca (Sáng 1-5, Chiều 1-5), dùng chung phòng."""
    grid = TimeGrid(
        days=["T2", "T3", "T4", "T5", "T6", "T7"],
        morning_from=1,
        morning_to=5,
        afternoon_from=1,
        afternoon_to=5,
        disabled_slots=[],
        fixed_slots=[
            FixedSlot(id="fx_cc_s", label="Chào cờ", day="T2", session="morning", period=1, scope="morning_classes", use_homeroom_teacher=False),
            FixedSlot(id="fx_cc_c", label="Chào cờ", day="T2", session="afternoon", period=1, scope="afternoon_classes", use_homeroom_teacher=False),
            FixedSlot(id="fx_sh_s", label="Sinh hoạt lớp", day="T7", session="morning", period=5, scope="morning_classes", use_homeroom_teacher=True),
            FixedSlot(id="fx_sh_c", label="Sinh hoạt lớp", day="T7", session="afternoon", period=5, scope="afternoon_classes", use_homeroom_teacher=True),
        ],
    )
    school = SchoolConfig(
        school_name="Trường THCS Trần Phú (Demo 2 ca - 16 lớp)",
        school_year="2026 - 2027",
        batch_name="Học kỳ I - Đợt 1",
        education_level="THCS",
        operating_mode="two_shifts",
        has_campuses=False,
        campuses=[Campus(id="cp_main", name="Điểm chính", short_name="ĐC", is_main=True)],
        time_grid=grid,
    )
    departments = [
        Department(id="dept_toan", name="Tổ Toán - Tin", meeting_slots=[slot_key("T4", "afternoon", 5)]),
        Department(id="dept_van", name="Tổ Văn - Sử - Địa", meeting_slots=[]),
        Department(id="dept_khtn", name="Tổ KHTN - CN", meeting_slots=[]),
        Department(id="dept_nn", name="Tổ Ngoại ngữ - Nghệ thuật - GDTC", meeting_slots=[]),
    ]
    rooms = [
        Room(id="rm_tin1", name="Phòng Tin 1", campus_id="cp_main", subjects=["Tin học"], capacity=1),
        Room(id="rm_tin2", name="Phòng Tin 2", campus_id="cp_main", subjects=["Tin học"], capacity=1),
        Room(id="rm_san1", name="Sân Thể dục", campus_id="cp_main", subjects=["GDTC"], capacity=2),
    ]

    classes: list[ClassInfo] = []
    # Khối 6, 9 học Sáng; Khối 7, 8 học Chiều (dùng chung 8 phòng P.101..P.108)
    for idx, name in enumerate(["6/1", "6/2", "6/3", "6/4", "9/1", "9/2", "9/3", "9/4"]):
        classes.append(
            ClassInfo(
                id=f"c_{name.replace('/', '_')}",
                name=name,
                grade=name.split("/")[0],
                campus_id="cp_main",
                home_room=f"P.{101 + idx}",
                study_mode="morning",
            )
        )
    for idx, name in enumerate(["7/1", "7/2", "7/3", "7/4", "8/1", "8/2", "8/3", "8/4"]):
        classes.append(
            ClassInfo(
                id=f"c_{name.replace('/', '_')}",
                name=name,
                grade=name.split("/")[0],
                campus_id="cp_main",
                home_room=f"P.{101 + idx}",  # dùng chung phòng với ca sáng
                study_mode="afternoon",
            )
        )

    teacher_specs = [
        ("Toán", "dept_toan", 4, 22),
        ("Tin học", "dept_toan", 1, 20),
        ("Ngữ văn", "dept_van", 4, 22),
        ("Lịch sử & Địa lí", "dept_van", 3, 22),
        ("GDCD", "dept_van", 1, 20),
        ("KHTN", "dept_khtn", 4, 22),
        ("Công nghệ", "dept_khtn", 1, 20),
        ("Tiếng Anh", "dept_nn", 3, 22),
        ("GDTC", "dept_nn", 2, 22),
        ("Âm nhạc", "dept_nn", 1, 20),
        ("Mỹ thuật", "dept_nn", 1, 20),
        ("HĐTN-HN", "dept_van", 2, 22),
        ("GDĐP", "dept_van", 1, 20),
    ]
    teachers: list[Teacher] = []
    t_idx = 0
    for sub, dept_id, count, max_p in teacher_specs:
        for i in range(1, count + 1):
            t_idx += 1
            unavail = [slot_key("T2", "morning", 1)] if (t_idx == 1) else []
            teachers.append(
                Teacher(
                    id=f"gv_{t_idx:03d}",
                    name=f"GV {sub} {i}",
                    short_name=f"{sub[:4]} {i}",
                    department_id=dept_id,
                    subjects=[sub],
                    primary_campus_id="cp_main",
                    max_periods_week=max_p,
                    unavailable_slots=unavail,
                )
            )
    # Gán GVCN cho 16 lớp
    # Gán GVCN đúng phân hiệu của từng lớp (tránh lỗi GVCN điểm chính chủ nhiệm lớp phân hiệu phụ)
    used_gvcn: set[str] = set()
    for cls in classes:
        same_cp = [t for t in teachers if t.primary_campus_id == cls.campus_id and t.id not in used_gvcn]
        pool_cn = same_cp or [t for t in teachers if t.id not in used_gvcn]
        if pool_cn:
            cls.homeroom_teacher_id = pool_cn[0].id
            used_gvcn.add(pool_cn[0].id)

    plan = [
        ("Toán", 4, "", 1),
        ("Ngữ văn", 4, "", 1),
        ("Tiếng Anh", 3, "", 0),
        ("KHTN", 4, "", 0),
        ("Lịch sử & Địa lí", 3, "", 0),
        ("GDCD", 1, "", 0),
        ("Tin học", 1, "Tin học", 0),
        ("Công nghệ", 1, "", 0),
        ("GDTC", 2, "GDTC", 0),
        ("Âm nhạc", 1, "", 0),
        ("Mỹ thuật", 1, "", 0),
        ("HĐTN-HN", 2, "", 0),
        ("GDĐP", 1, "", 0),
    ]  # 28 tiết + Chào cờ + SHL = 30 tiết
    assignments = _assign_round_robin(classes, teachers, {g: plan for g in ("6", "7", "8", "9")})
    rules = ScheduleRules(pack_class_from_start=True, time_limit_seconds=15, beautify_seconds=4)
    return TkbProject(
        school=school,
        departments=departments,
        rooms=rooms,
        subjects=default_curriculum("THCS"),
        classes=classes,
        teachers=teachers,
        assignments=assignments,
        rules=rules,
    )


def build_demo_two_sessions_branch_12() -> TkbProject:
    """Demo 2: Trường THCS 12 lớp, 2 phân hiệu, học 2 buổi/ngày (Sáng 1-4, Chiều 7-10), nghỉ chiều T4 họp CM."""
    grid = TimeGrid(
        days=["T2", "T3", "T4", "T5", "T6"],
        morning_from=1,
        morning_to=4,
        afternoon_from=7,
        afternoon_to=10,
        disabled_slots=[slot_key("T4", "afternoon", p) for p in range(7, 11)],  # Chiều T4 họp CM toàn trường
        fixed_slots=[
            FixedSlot(id="fx_cc", label="Chào cờ", day="T2", session="morning", period=1, scope="all", use_homeroom_teacher=False),
            FixedSlot(id="fx_sh", label="Sinh hoạt lớp", day="T6", session="afternoon", period=10, scope="all", use_homeroom_teacher=True),
        ],
    )
    campuses = [
        Campus(id="cp_main", name="Điểm chính (Trung tâm)", short_name="ĐC", is_main=True),
        Campus(id="cp_ph1", name="Phân hiệu 1 (Ấp Bắc)", short_name="PH1", is_main=False),
    ]
    school = SchoolConfig(
        school_name="Trường THCS Hòa Bình (Demo 2 buổi · 2 phân hiệu)",
        school_year="2026 - 2027",
        batch_name="Học kỳ I - Sáng T1-4, Chiều T7-10",
        education_level="THCS",
        operating_mode="two_sessions",
        has_campuses=True,
        campuses=campuses,
        campus_travel=CampusTravelRule(
            policy="forbid_same_session",
            min_gap_periods=1,
            forbid_cross_session_same_day=False,
            prefer_group_branch_days=True,
        ),
        time_grid=grid,
    )
    departments = [
        Department(id="dept_khtn", name="Tổ Toán - Tin - KHTN"),
        Department(id="dept_xh", name="Tổ Xã hội - Nghệ thuật"),
    ]
    rooms = [
        Room(id="rm_tin_dc", name="Phòng Tin ĐC", campus_id="cp_main", subjects=["Tin học"], capacity=1),
        Room(id="rm_tin_ph1", name="Phòng Tin PH1", campus_id="cp_ph1", subjects=["Tin học"], capacity=1),
        Room(id="rm_san_dc", name="Sân TD ĐC", campus_id="cp_main", subjects=["GDTC"], capacity=2),
        Room(id="rm_san_ph1", name="Sân TD PH1", campus_id="cp_ph1", subjects=["GDTC"], capacity=2),
    ]

    classes = [
        # 8 lớp điểm chính
        ClassInfo(id="c_6a1", name="6A1", grade="6", campus_id="cp_main", home_room="ĐC-P1", study_mode="both"),
        ClassInfo(id="c_6a2", name="6A2", grade="6", campus_id="cp_main", home_room="ĐC-P2", study_mode="both"),
        ClassInfo(id="c_7a1", name="7A1", grade="7", campus_id="cp_main", home_room="ĐC-P3", study_mode="both"),
        ClassInfo(id="c_7a2", name="7A2", grade="7", campus_id="cp_main", home_room="ĐC-P4", study_mode="both"),
        ClassInfo(id="c_8a1", name="8A1", grade="8", campus_id="cp_main", home_room="ĐC-P5", study_mode="both"),
        ClassInfo(id="c_8a2", name="8A2", grade="8", campus_id="cp_main", home_room="ĐC-P6", study_mode="both"),
        ClassInfo(id="c_9a1", name="9A1", grade="9", campus_id="cp_main", home_room="ĐC-P7", study_mode="both"),
        ClassInfo(id="c_9a2", name="9A2", grade="9", campus_id="cp_main", home_room="ĐC-P8", study_mode="both"),
        # 4 lớp phân hiệu 1
        ClassInfo(id="c_6b", name="6B", grade="6", campus_id="cp_ph1", home_room="PH1-P1", study_mode="both"),
        ClassInfo(id="c_7b", name="7B", grade="7", campus_id="cp_ph1", home_room="PH1-P2", study_mode="both"),
        ClassInfo(id="c_8b", name="8B", grade="8", campus_id="cp_ph1", home_room="PH1-P3", study_mode="both"),
        ClassInfo(id="c_9b", name="9B", grade="9", campus_id="cp_ph1", home_room="PH1-P4", study_mode="both"),
    ]

    # Giáo viên gồm cả GV dạy riêng từng điểm trường và GV dạy liên phân hiệu
    teachers = [
        Teacher(id="gv_t1", name="Nguyễn Văn An", short_name="V. An", department_id="dept_khtn", subjects=["Toán"], primary_campus_id="cp_main", max_periods_week=22),
        Teacher(id="gv_t2", name="Trần Thị Bình", short_name="T. Bình", department_id="dept_khtn", subjects=["Toán"], primary_campus_id="cp_main", max_periods_week=22),
        Teacher(id="gv_t3", name="Lê Hoàng Cường", short_name="H. Cường", department_id="dept_khtn", subjects=["Toán"], primary_campus_id="cp_ph1", max_periods_week=22),
        Teacher(id="gv_v1", name="Phạm Thu Dung", short_name="T. Dung", department_id="dept_xh", subjects=["Ngữ văn"], primary_campus_id="cp_main", max_periods_week=22),
        Teacher(id="gv_v2", name="Hoàng Minh Em", short_name="M. Em", department_id="dept_xh", subjects=["Ngữ văn"], primary_campus_id="cp_main", max_periods_week=22),
        Teacher(id="gv_v3", name="Vũ Thị Giang", short_name="T. Giang", department_id="dept_xh", subjects=["Ngữ văn"], primary_campus_id="cp_ph1", max_periods_week=22),
        Teacher(id="gv_a1", name="Đỗ Quốc Hải", short_name="Q. Hải", department_id="dept_xh", subjects=["Tiếng Anh"], primary_campus_id="cp_main", max_periods_week=22),
        Teacher(id="gv_a2", name="Ngô Thị Khánh", short_name="T. Khánh", department_id="dept_xh", subjects=["Tiếng Anh"], primary_campus_id="cp_ph1", max_periods_week=22),
        Teacher(id="gv_kh1", name="Bùi Văn Long", short_name="V. Long", department_id="dept_khtn", subjects=["KHTN"], primary_campus_id="cp_main", max_periods_week=22),
        Teacher(id="gv_kh2", name="Đặng Thị Mai", short_name="T. Mai", department_id="dept_khtn", subjects=["KHTN"], primary_campus_id="cp_main", max_periods_week=22),
        Teacher(id="gv_kh3", name="Dương Văn Nam", short_name="V. Nam", department_id="dept_khtn", subjects=["KHTN"], primary_campus_id="cp_ph1", max_periods_week=22),
        Teacher(id="gv_sd1", name="Lý Thị Oanh", short_name="T. Oanh", department_id="dept_xh", subjects=["Lịch sử & Địa lí"], primary_campus_id="cp_main", max_periods_week=22),
        Teacher(id="gv_sd2", name="Hồ Thanh Phong", short_name="T. Phong", department_id="dept_xh", subjects=["Lịch sử & Địa lí"], primary_campus_id="cp_ph1", max_periods_week=22),
        # Các GV dạy liên phân hiệu (cả ĐC và PH1)
        Teacher(id="gv_tin", name="Hoàng Tấn Thiên", short_name="T. Thiên", department_id="dept_khtn", subjects=["Tin học"], primary_campus_id="cp_main", max_periods_week=20),
        Teacher(id="gv_cn", name="Trương Minh Quân", short_name="M. Quân", department_id="dept_khtn", subjects=["Công nghệ"], primary_campus_id="cp_main", max_periods_week=20),
        Teacher(id="gv_gdcd", name="Võ Thị Sen", short_name="T. Sen", department_id="dept_xh", subjects=["GDCD", "GDĐP"], primary_campus_id="cp_main", max_periods_week=26),
        Teacher(id="gv_td1", name="Nguyễn Tiến Tài", short_name="T. Tài", department_id="dept_xh", subjects=["GDTC"], primary_campus_id="cp_main", max_periods_week=22),
        Teacher(id="gv_td2", name="Phan Văn Út", short_name="V. Út", department_id="dept_xh", subjects=["GDTC"], primary_campus_id="cp_ph1", max_periods_week=22),
        Teacher(id="gv_nt", name="Lâm Ngọc Vân", short_name="N. Vân", department_id="dept_xh", subjects=["Âm nhạc", "Mỹ thuật"], primary_campus_id="cp_main", max_periods_week=26),
        Teacher(id="gv_hd1", name="Mai Xuân Ý", short_name="X. Ý", department_id="dept_xh", subjects=["HĐTN-HN"], primary_campus_id="cp_main", max_periods_week=20),
        Teacher(id="gv_hd2", name="Châu Thị Xuân", short_name="T. Xuân", department_id="dept_xh", subjects=["HĐTN-HN"], primary_campus_id="cp_ph1", max_periods_week=20),
    ]
    # Gán GVCN đúng phân hiệu của từng lớp (tránh lỗi GVCN điểm chính chủ nhiệm lớp phân hiệu phụ)
    used_gvcn: set[str] = set()
    for cls in classes:
        same_cp = [t for t in teachers if t.primary_campus_id == cls.campus_id and t.id not in used_gvcn]
        pool_cn = same_cp or [t for t in teachers if t.id not in used_gvcn]
        if pool_cn:
            cls.homeroom_teacher_id = pool_cn[0].id
            used_gvcn.add(pool_cn[0].id)

    # Tổng 28 tiết + 2 cố định = 30 tiết/tuần trên 36 ô khả dụng (5 sáng×4 + 4 chiều×4)
    plan = [
        ("Toán", 4, "", 1),
        ("Ngữ văn", 4, "", 1),
        ("Tiếng Anh", 3, "", 0),
        ("KHTN", 4, "", 0),
        ("Lịch sử & Địa lí", 3, "", 0),
        ("GDCD", 1, "", 0),
        ("Tin học", 1, "Tin học", 0),
        ("Công nghệ", 1, "", 0),
        ("GDTC", 2, "GDTC", 0),
        ("Âm nhạc", 1, "", 0),
        ("Mỹ thuật", 1, "", 0),
        ("HĐTN-HN", 2, "", 0),
        ("GDĐP", 1, "", 0),
    ]
    assignments = _assign_round_robin(classes, teachers, {g: plan for g in ("6", "7", "8", "9")})
    rules = ScheduleRules(
        pack_class_from_start=True,
        max_class_periods_per_day=8,
        min_class_afternoon_periods=2,
        time_limit_seconds=18,
        beautify_seconds=5,
    )
    return TkbProject(
        school=school,
        departments=departments,
        rooms=rooms,
        subjects=default_curriculum("THCS"),
        classes=classes,
        teachers=teachers,
        assignments=assignments,
        rules=rules,
    )


def build_demo_large_30() -> TkbProject:
    """Demo 3: Trường THCS lớn 30 lớp CT2018 (2 ca: 15 lớp sáng + 15 lớp chiều, 58 GV)."""
    grid = TimeGrid(
        days=["T2", "T3", "T4", "T5", "T6", "T7"],
        morning_from=1,
        morning_to=5,
        afternoon_from=1,
        afternoon_to=5,
        fixed_slots=[
            FixedSlot(id="fx_cc_s", label="Chào cờ", day="T2", session="morning", period=1, scope="morning_classes", use_homeroom_teacher=False),
            FixedSlot(id="fx_cc_c", label="Chào cờ", day="T2", session="afternoon", period=1, scope="afternoon_classes", use_homeroom_teacher=False),
            FixedSlot(id="fx_sh_s", label="Sinh hoạt lớp", day="T7", session="morning", period=5, scope="morning_classes", use_homeroom_teacher=True),
            FixedSlot(id="fx_sh_c", label="Sinh hoạt lớp", day="T7", session="afternoon", period=5, scope="afternoon_classes", use_homeroom_teacher=True),
        ],
    )
    school = SchoolConfig(
        school_name="Trường THCS Quy Mô Lớn (Demo 30 lớp CT2018)",
        school_year="2026 - 2027",
        batch_name="Học kỳ I - 30 lớp",
        education_level="THCS",
        operating_mode="two_shifts",
        has_campuses=False,
        campuses=[Campus(id="cp_main", name="Điểm chính", short_name="ĐC", is_main=True)],
        time_grid=grid,
    )
    rooms = [
        Room(id="rm_tin1", name="Phòng Tin 1", campus_id="cp_main", subjects=["Tin học"], capacity=1),
        Room(id="rm_tin2", name="Phòng Tin 2", campus_id="cp_main", subjects=["Tin học"], capacity=1),
        Room(id="rm_san1", name="Sân Thể dục", campus_id="cp_main", subjects=["GDTC"], capacity=3),
    ]
    classes: list[ClassInfo] = []
    # 15 lớp sáng: 8 lớp K6 + 7 lớp K9
    s_names = [f"6/{i}" for i in range(1, 9)] + [f"9/{i}" for i in range(1, 8)]
    for idx, name in enumerate(s_names):
        classes.append(ClassInfo(id=f"c_{name.replace('/', '_')}", name=name, grade=name.split("/")[0], campus_id="cp_main", home_room=f"P.{idx+1:02d}", study_mode="morning"))
    # 15 lớp chiều: 8 lớp K7 + 7 lớp K8
    c_names = [f"7/{i}" for i in range(1, 9)] + [f"8/{i}" for i in range(1, 8)]
    for idx, name in enumerate(c_names):
        classes.append(ClassInfo(id=f"c_{name.replace('/', '_')}", name=name, grade=name.split("/")[0], campus_id="cp_main", home_room=f"P.{idx+1:02d}", study_mode="afternoon"))

    specs = [
        ("Toán", 7, 22),
        ("Ngữ văn", 7, 22),
        ("Tiếng Anh", 5, 22),
        ("KHTN", 7, 22),
        ("Lịch sử & Địa lí", 5, 22),
        ("GDCD", 2, 20),
        ("Tin học", 2, 20),
        ("Công nghệ", 2, 20),
        ("GDTC", 4, 22),
        ("Âm nhạc", 2, 20),
        ("Mỹ thuật", 2, 20),
        ("HĐTN-HN", 4, 22),
        ("GDĐP", 2, 20),
    ]
    teachers: list[Teacher] = []
    tid = 0
    for sub, cnt, max_p in specs:
        for i in range(1, cnt + 1):
            tid += 1
            teachers.append(Teacher(id=f"gv_{tid:03d}", name=f"GV {sub} {i}", short_name=f"{sub[:4]} {i}", subjects=[sub], primary_campus_id="cp_main", max_periods_week=max_p))
    # Gán GVCN đúng phân hiệu của từng lớp (tránh lỗi GVCN điểm chính chủ nhiệm lớp phân hiệu phụ)
    used_gvcn: set[str] = set()
    for cls in classes:
        same_cp = [t for t in teachers if t.primary_campus_id == cls.campus_id and t.id not in used_gvcn]
        pool_cn = same_cp or [t for t in teachers if t.id not in used_gvcn]
        if pool_cn:
            cls.homeroom_teacher_id = pool_cn[0].id
            used_gvcn.add(pool_cn[0].id)

    plan = [
        ("Toán", 4, "", 1),
        ("Ngữ văn", 4, "", 1),
        ("Tiếng Anh", 3, "", 0),
        ("KHTN", 4, "", 0),
        ("Lịch sử & Địa lí", 3, "", 0),
        ("GDCD", 1, "", 0),
        ("Tin học", 1, "Tin học", 0),
        ("Công nghệ", 1, "", 0),
        ("GDTC", 2, "GDTC", 0),
        ("Âm nhạc", 1, "", 0),
        ("Mỹ thuật", 1, "", 0),
        ("HĐTN-HN", 2, "", 0),
        ("GDĐP", 1, "", 0),
    ]
    assignments = _assign_round_robin(classes, teachers, {g: plan for g in ("6", "7", "8", "9")})
    rules = ScheduleRules(pack_class_from_start=True, time_limit_seconds=25, beautify_seconds=6)
    return TkbProject(
        school=school,
        rooms=rooms,
        subjects=default_curriculum("THCS"),
        classes=classes,
        teachers=teachers,
        assignments=assignments,
        rules=rules,
    )
